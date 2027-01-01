"""Freeze and independently regenerate the controlled panel's masked inputs."""
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent / "report.json"
REPORT_HASH = "80362ecbe1c4e80c215b11629800d07565edd59bdfdcad50981d28001dd84b1c"
REV = "e6227bcc9def69e3ed10c6f3b6da40e933d602aa"
SEED = 3601729
PANEL = [f"r{i:02}" for i in range(1, 9)]
INSTRUCTIONS = """Predict the family tag of a held-out documented solution of the stated season.
Consider each brief independently, using only its supplied evidence and your judgment.
Do not browse, consult outside data, compare answers or automate judgments.
Rank exactly three distinct plausible families per task. First is your preliminary design.
Estimate separate integer percentages for any of three matching and first matching,
0 <= first <= any <= 100. Output CSV in order, no header or prose, one line per task:
token,firstID,secondID,thirdID,anyPct,firstPct
Use numeric vocabulary IDs. All examples precede the exclusive cutoff.
Warnings refer to examples by position. ? unknown, ! outside tolerance, = compatible.
Additional references are leads only. Do not follow links.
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
    if subprocess.check_output(["git", "-C", agent, "rev-parse", "HEAD"], text=True).strip() != REV:
        raise ValueError("Wrong agent-frc revision")
    runner = "scripts/historical-benchmark.mjs"
    subprocess.run(["git", "-C", agent, "diff", "--exit-code", "HEAD", "--",
                    runner, "scripts/compatibility.mjs"], check=True)
    return json.loads(subprocess.check_output(["node", HERE / "project.mjs", agent / runner, REPORT]))


def generate(agent, dest):
    data = project(agent)
    prompts = {c["id"]: c for c in data["cases"]}
    full = {c["id"]: c for c in data["assisted"]}
    vocab = " ".join(f"{i}:{name}" for i, name in enumerate(data["mechanismTypes"], 1))
    plan = assignments(prompts)
    dest.mkdir(exist_ok=True)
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
