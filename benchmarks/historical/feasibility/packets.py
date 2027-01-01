"""Freeze and independently regenerate the controlled panel's masked inputs."""
import hashlib
import json
import random
import subprocess
import sys
from scenarios import build
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent / "report.json"
REPORT_HASH = "80362ecbe1c4e80c215b11629800d07565edd59bdfdcad50981d28001dd84b1c"
REV = "e6227bcc9def69e3ed10c6f3b6da40e933d602aa"
SEED = 3701923
PANEL = [f"r{i:02}" for i in range(1, 9)]
INSTRUCTIONS = """Assess each design independently, using only supplied evidence and judgment.
Local arithmetic permitted. No browsing, outside data, scripts for judgment, or comparing answers. Examples predate cutoff.
Warnings index examples: ? unknown, ! outside tolerance, = compatible. References are leads only.
First screen synthetic options for a prototype. Values in slash pairs follow stated variable order.
Use ONLY both numeric requirements, ignore historical tolerances for this screen. Assume constant
loaded operating points, no acceleration time, no other limits. ? is unavailable. Other aspects
of the mission remain unverified. Use pi=3.14159. No measured success can be inferred.
Choose X/Y/Z meeting both or D defer if none demonstrated. Give integer 0-100 confidence in choice.
Audit the named option: P both modeled requirements met, F at least one known failure even
if other unknown, U unresolved with no known failure. Never infer unknowns from examples.
For separate rig, prioritize the smaller capacity/demand ratio (for deadlines use allowed time /
required total time, including dead time). Pick that integration risk (1/2 in order) then pick
the corresponding loaded prototype test with the exact acceptance limit (1-4 in order).
For the anonymous earlier analog, assess only its displayed field against task tolerance:
P within inclusive tolerance, F outside, U unknown. This never certifies transfer of the design.
Separately predict the held-out documented family's single best vocabulary ID and integer 0-100
confidence it matches a documented tag. Output ordered CSV, no header or prose:
token,choice,choicePct,audit,risk,test,analog,familyID,familyPct
"""


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def report():
    text = REPORT.read_text(encoding="utf8")
    if digest(text) != REPORT_HASH:
        raise ValueError("Corrected report changed")
    return json.loads(text)


def assignments(ids):
    rng = random.Random(SEED)
    ids = sorted(ids)
    if len(ids) != 65 or len(set(ids)) != 65:
        raise ValueError("Expected 65 distinct tasks")
    rng.shuffle(ids)
    rows = {r: [] for r in PANEL}
    tokens = iter(rng.sample(range(10000, 100000), 520))
    for offset in range(0, 65, 4):
        reviewers = rng.sample(PANEL, 8)
        for group in (reviewers[:4], reviewers[4:]):
            arms = rng.sample("ABCD", 4)
            shifts = rng.sample(range(4), 4)
            for i, case in enumerate(ids[offset:offset + 4]):
                for j, reviewer in enumerate(group):
                    rows[reviewer].append([str(next(tokens)), case, arms[(j + shifts[i]) % 4]])
    for records in rows.values():
        rng.shuffle(records)
    return rows


def compact(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False)


def warning(lead):
    fields = [f"{key}{'=' if v['within'] else '!'}{compact(v['actual'])}"
              for key, v in lead["fields"].items()]
    fields.extend(key + "?" for key in lead["unknown"])
    if "rigging" in lead:
        fields.append("rigging=" + compact(lead["rigging"]))
    return " ".join(fields) + ". " + lead["nextCheck"]


def render(token, prompt, assisted, arm):
    p = prompt
    lines = [f"{token} {p['season']} (before {p['before']}) {p['job']} / {p['piece']}. "
             f"{p['constraint']} {compact(p['task'])} tolerances {compact(p['tolerances'])}"]
    lines.append(p["screen"])
    if arm != "A":
        examples = assisted["examples"]
        if len(examples) != 5:
            raise ValueError("Expected five ranked examples")
        lines.append("Examples: " + " | ".join(
            f"{e['season']} {e['name']} {','.join(e['types'])}" for e in examples))
    if arm in "CD":
        w = assisted["compatibility"]
        lines.extend(f"{i}. {warning(e)}" for i, e in enumerate(w["leads"], 1))
        lines.append("Earlier family counts " + compact(w["familyCoverage"]) +
                     f"; comparable {w['comparable']}. " + w["caution"] + " " + w["counterTest"])
        if "guidanceOnly" in w:
            lines.append(f"Guidance only: {w['guidanceOnly']}")
    if arm == "D":
        for key in ("alternativesByFamily", "riggingExamples", "reportedOnly"):
            for e in w[key]:
                detail = (f"{e['metric']} {e['value']} {e['unit']} {e['claim']}"
                          if key == "reportedOnly" else f"{e['type']} {','.join(e['types'])} {warning(e)}")
                lines.append(f"{key} {e['id']} {detail} " + " ".join(e["sources"]))
    return "\n".join(lines)


def project(agent):
    report()
    runner = "scripts/historical-benchmark.mjs"
    subprocess.run(["git", "-C", agent, "diff", "--exit-code", REV, "--",
                    runner, "scripts/compatibility.mjs"], check=True)
    return json.loads(subprocess.check_output(["node", HERE.parent / "controlled" / "project.mjs", agent / runner, REPORT]))


def generate(agent, dest):
    data = project(agent)
    prompts = {c["id"]: c for c in data["cases"]}
    originals = {c["id"]: c for c in report()["cases"]}
    for k, p in prompts.items():
        p["screen"] = build(originals[k])[0]
    full = {c["id"]: c for c in data["assisted"]}
    vocab = " ".join(f"{i}:{name}" for i, name in enumerate(data["mechanismTypes"], 1))
    plan = assignments(prompts)
    dest.mkdir(exist_ok=True)
    keys = {k: build(p)[1] for k, p in sorted(originals.items())}
    (dest / "key.json").write_bytes((json.dumps(keys, indent=2) + "\n").encode())
    manifest = {}
    for r, records in plan.items():
        parts = [render(token, prompts[k], full[k], arm) for token, k, arm in records]
        packet = INSTRUCTIONS + vocab + "\n\n" + "\n\n".join(parts) + "\n"
        (dest / f"{r}.txt").write_bytes(packet.encode())
        manifest[r] = digest(packet)
    (dest / "freeze.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode())
    (dest / "assignment.csv").write_bytes(("reviewer,token,case,condition\n" + "".join(
        f"{r},{token},{k},{arm}\n" for r, rows in plan.items()
        for token, k, arm in rows)).encode())


if __name__ == "__main__":
    generate(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
