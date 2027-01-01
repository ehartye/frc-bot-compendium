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
SEED = 3909197
PANEL = [f"r{i:02}" for i in range(1, 9)]
INSTRUCTIONS = """Independently design one mechanism per task using only this packet and judgment.
Local arithmetic and formatting only. No scripted selection, full-grid search, browsing, outside inputs or peers.
Earlier examples are leads. By position: ? unknown, ! outside tolerance, = compatible.
Tolerances concern earlier examples only. Pick the closest vocabulary ID for your concept.
Optimize its powered axis and a simultaneous fixed-duty companion axis on a synthetic bench.
Bench gives two nominal radii mm (pick one), load interval, target rate and shared limits
[cost points, mass in 100 g, volume in 100 mL, total A]. Resources add across both axes:
1-6 identical primary motors. S: 10000 rpm free, .95 Nm stall, 85 stall A, [3,4,3] each.
L: 5800 rpm free, 3.6 Nm stall, 185 stall A, [5,6,4] each. Larger radius adds [1,1,2] once.
Companion P: 42 A and [2,4,5], or efficient E: 23 A and [5,6,7]. Both meet companion duty.
Gear by choosing pct (even integer 10..90), nominal target motor rpm as % of 12 V free rpm.
Reduction G=(pct/100)*free_rad_s/nominal_output_rad_s. Fixed under perturbations.
Target output rad/s = target/radius_m (use actual radius for stress, nominal for gearing)
except arm and turret where target is deg/s so multiply by pi/180 instead.
Intake closure/roller and drive wheel: N resistance, m/s. Drive counts all propulsion motors.
Elevator and climber drum: lifted kg, m/s over 1.2 m. Arm: horizontal tip kg at reach radius.
For kg loads above, force F=9.81*kg. Turret: N tangential drag at ring. For N loads F=load.
Shooter: piece kg, rim m/s. F=.5*kg*(.8*target)^2/(.60*.30*target), mean restoring force.
Three equally weighted hidden runs (load fraction from low to high, friction factor,
companion current scale, radius error mm added to nominal, battery resistance milliohm):
typical .3-.6 .95-1.05 .7-.9 [-1,1] 10-14
stress+ .8-1 1.05-1.15 .9-1.1 [1,2] 14-18
stress- .7-1 1-1.15 1-1.2 [-2,-1] 16-20
Primary torque=F*(friction*actual_radius_m+.08*smaller_nominal_radius_m).
q=torque/(.82*G*count*stall_Nm). Each primary draws stall_A*q (40 A max each).
Total I=count*each+scaled companion A. V=12-I*milliohm/1000 (conservative current proxy).
Speed factor=max(0,V/12-q)*free_rad_s/G/actual_target_rad_s. Require >=1. Throttle allowed.
Any limit exceeded or wrong radius scores zero for that run. Otherwise earn
.40 + .35*reserve + .25*economy. For four shared limits compute fractions used u.
economy=1-mean(u); reserve=4*min(.25,1-max(u),1-each/40,speed_factor-1).
Maximize mean points. State confidence (integer 0-100%) all three pass.
Return exactly 65 ordered pipe-delimited lines, no header. Integer numbers only in numeric fields:
token|familyID|S_or_L|count|radiusMM|pct|P_or_E|confidence|layout and why including tradeoff|failure mode|loaded test with numeric acceptance criterion
Make prose concise, specific to each mission and design.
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
    meta = dest / "metadata"
    meta.mkdir(exist_ok=True)
    (meta / "key.json").write_bytes((json.dumps(keys, indent=2) + "\n").encode())
    manifest = {}
    for r, records in plan.items():
        parts = [render(token, prompts[k], full[k], arm) for token, k, arm in records]
        packet = INSTRUCTIONS + vocab + "\n\n" + "\n\n".join(parts) + "\n"
        (dest / f"{r}.txt").write_bytes(packet.encode())
        manifest[r] = digest(packet)
    (meta / "freeze.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode())
    (meta / "assignment.csv").write_bytes(("reviewer,token,case,condition\n" + "".join(
        f"{r},{token},{k},{arm}\n" for r, rows in plan.items()
        for token, k, arm in rows)).encode())


if __name__ == "__main__":
    generate(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
