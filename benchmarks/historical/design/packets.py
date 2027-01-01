"""Freeze and independently regenerate the controlled panel's masked inputs."""
import hashlib
import json
import random
import subprocess
import sys
from model import build, brief
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent / "report.json"
REPORT_HASH = "80362ecbe1c4e80c215b11629800d07565edd59bdfdcad50981d28001dd84b1c"
REV = "e6227bcc9def69e3ed10c6f3b6da40e933d602aa"
SEED = 3809193
PANEL = [f"r{i:02}" for i in range(1, 9)]
INSTRUCTIONS = """Design one preliminary concept per task independently. Use only this packet and judgment.
Local arithmetic allowed, no browsing, outside data, peer answers or automated design selection.
Examples predate cutoff. Warnings by position: ? unknown, ! outside tolerance, = compatible.
References are leads only. Tolerances describe earlier examples, not bench limits.
Address the mission in words. Size its primary powered axis on a synthetic bench. Pick one
closest mechanism vocabulary ID and describe your layout and tradeoff. No candidate list.
Bench lists inclusive effective radius range (mm), motor budget (points), unknown load range
and minimum loaded rate. Estimate the unknown and predict the maximum motor-curve rate at
that estimate (ignore current cap for prediction only). State confidence 0-100 integer percent
your design passes geometry, cost, speed and current at BOTH unseen typical and harsh loads
inside the range. Design for margin. No acceleration or transient losses. Identical motors,
equal sharing. S: 10000 free rpm, 1.2 Nm stall, 100 stall A, 2 points each.
L: 5800 free rpm, 3 Nm stall, 150 stall A, 3 points each. Linear torque-speed and torque-current
(zero idle current), limit 40 A EACH at load, speed can be throttled. Overall transmission
80% efficient. Ratio = motor turns/output turn (0.1-500 inclusive). g=9.81 m/s^2.
Intake: powered draw-in or closure at equivalent roller or pinion radius, opposing N, m/s.
Drive: wheel radius, total resistance N, m/s. Count all propulsion motors only.
Elevator/climber: equivalent direct drum radius, total lifted kg, m/s (1.2 m travel).
Arm: horizontal reach radius, equivalent tip kg, deg/s at shoulder against gravity.
Turret: ring radius, tangential drag N at rim, deg/s.
Shooter: launch wheel radius, piece kg, rim m/s. Replace piece kinetic energy every 0.30 s
at target rim speed. Exit speed 80% of target, wheel transfers 60% of work. Treat resulting
mean rim resistance as constant even when predicting rate. Ignore auxiliary axes throughout.
Output exactly 65 ordered pipe-delimited lines, no header, one per task:
token|familyID|S_or_L|motorCount|ratio|radiusMM|loadEstimate|predictedRate|confidence|layout and why|failure mode|loaded test with numeric acceptance criterion
Use plain positive decimal numbers, integer ID and count. Keep prose concise and task-specific.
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
                sources = ["[retrospective URL withheld]" if "4414-hightide-2022" in url
                           else url for url in e["sources"]]
                lines.append(f"{key} {e['id']} {detail} " + " ".join(sources))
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
        p["screen"] = brief(build(originals[k]))
    full = {c["id"]: c for c in data["assisted"]}
    vocab = " ".join(f"{i}:{name}" for i, name in enumerate(data["mechanismTypes"], 1))
    plan = assignments(prompts)
    dest.mkdir(exist_ok=True)
    keys = {k: build(p) for k, p in sorted(originals.items())}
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
