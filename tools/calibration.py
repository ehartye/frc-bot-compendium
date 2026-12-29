"""Historical shaft-speed checks. Run without network access or an index."""
import argparse
from bisect import bisect_right
import hashlib
import json
from math import isfinite, pi
from statistics import mean
from pathlib import Path
import struct

import compendium
import design_fit
import envelopes
import measure

ROOT = compendium.ROOT
DATA = ROOT / "data/calibration.json"
LOG = json.loads((ROOT / "examples/measure/q17.json").read_text(encoding="utf8"))
MOTOR = "https://raw.githubusercontent.com/wpilibsuite/allwpilib/v2024.3.2/wpimath/src/main/java/edu/wpi/first/math/system/plant/DCMotor.java"
CODE = ("https://github.com/Mechanical-Advantage/RobotCode2024Public/blob/"
        "45144b3daefaca93a54de1d5c5e163c29d9ad378/src/main/java/org/littletonrobotics/frc2024/subsystems/")
# ID suffix, voltage/current/speed prefix, motor turns/output turn, code locator, IO.
SHAFTS = {
    "intake": ("intake", "/Intake/", 1.5, "rollers/intake/IntakeIOKrakenFOC.java#L19",
               "rollers/GenericRollerSystemIOKrakenFOC.java"),
    "shooter": ("shooter", "/Flywheels/Right", 0.5, "flywheels/FlywheelConstants.java#L15",
                "flywheels/FlywheelsIOKrakenFOC.java#L137"),
    "arm": ("arm-pivot", "/Arm/", 62/12*60/18*65/12, "superstructure/arm/ArmConstants.java#L16",
            "superstructure/arm/ArmIOKrakenFOC.java#L139"),
    "drive": ("swerve-drive", "/Drive/Module0/Drive", 50/14*16/28*45/15, "drive/DriveConstants.java#L248",
              "drive/ModuleIOKrakenFOC.java#L164"),
    "climber": ("climber", "/Climber/", 60, "superstructure/climber/ClimberIOKrakenFOC.java#L17",
                "superstructure/GenericSlamElevatorIOKrakenFOC.java#L84"),
}
GAPS = {
    "intake": "Encoder speed cannot resolve individual rollers, grip or pickup rate.",
    "shooter": "Right flywheel only. No paired exit speed, angle and transfer measurement.",
    "drive": "Module speed does not measure carpet slip. A chassis test lacks load and current.",
    "arm": "Leader channels only. No independent horizontal load or hold torque.",
    "climber": "One extension only. No verified mass, drum radius or load-bearing interval.",
    "elevator": "No matched load, rigging and lift timing. Team 111's dashboard position and 341's spool are different robots.",
    "turret": "No paired inertia, sweep and settling record. Team 254's 2022 gearing alone gives no acquisition time.",
}
UNITS = {"shaft_rad_s": "rad/s", "free_m_s": "m/s"}
GOAL = "/RealOutputs/Flywheels/GoalLeftRpm"
ENABLED = "/DriverStation/Enabled"


def signals(kind):
    prefix = SHAFTS[kind][1]
    return (prefix + ("AppliedVoltage" if kind in ("intake", "climber") else "AppliedVolts"),
            prefix + "TorqueCurrentAmps",
            prefix + ("VelocityRpm" if kind == "shooter" else "VelocityRadsPerSec"))


def at(rows, t):
    """WPILOG change records. Hold the last reported value, never look ahead."""
    i = bisect_right(rows, t, key=lambda row: row[0])
    if not i:
        raise ValueError("no value at window start")
    return rows[i-1][1]


def windows(kind, series):
    if kind == "intake":
        for end in (316419769, 336771753, 341077653, 345618452, 359586788, 384653903):
            yield end-400000, end
    elif kind == "shooter":
        goals = series[GOAL]
        for (_, old), (t, new) in zip(goals, goals[1:]):
            if old == 0 and new == 4500:
                yield t+200000, t+500000
    else:
        # One positive-voltage bout per 10 s bin. Never select by measured speed.
        volts = series[signals(kind)[0]]
        used = set()
        for (_, v0), (t, v) in zip(volts, volts[1:]):
            bucket = t // 10000000
            if bucket in used or not v0 < 3 <= v or not at(series[ENABLED], t):
                continue
            if all(at(volts, t+dt) >= 3 for dt in range(20000, 160001, 20000)):
                used.add(bucket)
                yield t, t+160000


def replay(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != LOG["sha256"]:
        raise ValueError("Q17 digest mismatch")
    series = {key: [] for k in SHAFTS for key in signals(k)}
    series.update({GOAL: [], ENABLED: []})
    for t, key, dtype, payload in measure.records(data):
        if key in series:
            fmt = "<dd" if dtype == "double[]" else measure.SCALARS[dtype]
            value = struct.unpack(fmt, payload)[0]  # arm leader is index zero
            series[key].append((t, value))
    for rows in series.values():
        rows.sort()
    result = {}
    for kind in SHAFTS:
        result[kind] = []
        for start, end in windows(kind, series):
            stamps = range(start, end+1, 20000)
            if not all(at(series[ENABLED], t) for t in stamps):
                raise ValueError("disabled interval")
            grid = [[at(series[key], t) for t in stamps] for key in signals(kind)]
            voltage, amps, speed = map(mean, grid)
            invalid = sum(v <= 0 or i < 0 or v <= i*12/483 for v, i in zip(*grid[:2]))
            if kind == "shooter":
                speed *= pi/30
            result[kind].append(dict(start_us=start, end_us=end, voltage_v=round(voltage, 8),
                                     invalid=invalid, torque_a=round(amps, 8), observed=round(speed, 8)))
    return result


def score(trials, tolerance):
    fit = [r for r in trials if r["split"] == "fit"]
    factor = None
    if fit:
        # Constrained through the origin, fit observations only.
        factor = sum(r["modeled"]*r["observed"] for r in fit) / sum(r["modeled"]**2 for r in fit)
    for r in trials:
        if r["split"] == "excluded":
            for key in ("corrected", "error", "absolute_error", "within", "corrected_error",
                        "corrected_absolute_error", "corrected_within"):
                r[key] = None
            continue
        r["corrected"] = None if factor is None else factor*r["modeled"]
        for key, prefix in [("modeled", ""), ("corrected", "corrected_")]:
            error = None if r[key] is None else r[key]-r["observed"]
            r[prefix+"error"] = error
            r[prefix+"absolute_error"] = None if error is None else abs(error)
            r[prefix+"within"] = None if error is None or tolerance is None else abs(error) <= tolerance
    summary = {}
    for split in ("check", "fit", "test"):
        rows = [r for r in trials if r["split"] == split]
        if rows:
            stats = summary[split] = dict(n=len(rows))
            for prefix in ("", "corrected_"):
                errors = [r[prefix+"error"] for r in rows if r[prefix+"error"] is not None]
                stats[prefix+"mae"] = mean(map(abs, errors)) if errors else None
                stats[prefix+"bias"] = mean(errors) if errors else None
                stats[prefix+"passes"] = (sum(abs(x) <= tolerance for x in errors)
                                          if errors and tolerance is not None else None)
    return dict(trials=trials, excluded=sum(r["split"] == "excluded" for r in trials), summary=summary, factor=factor, tolerance=tolerance)


def shaft(kind, records):
    _, prefix, reduction, code, io = SHAFTS[kind]
    resistance = 12/483
    kv = envelopes.shaft_speed(5800, reduction)/(12-2*resistance)
    trials = []
    previous = 0
    for row in records:
        start, end = row["start_us"], row["end_us"]
        if (type(start) != int or type(end) != int or not previous < start < end
                or any(type(v) not in (int, float) or not isfinite(v) for v in row.values())):
            raise ValueError("invalid or overlapping window")
        previous = end
        speed = kv*(row["voltage_v"]-resistance*row["torque_a"])
        if type(row["invalid"]) != int or not 0 <= row["invalid"] <= (end-start)//20000+1:
            raise ValueError("invalid sample count")
        split = "excluded" if row["invalid"] else "fit" if end < 344000000 else "test"
        trials.append(dict(**row, locator=f"{prefix} {start}–{end} µs", split=split, modeled=None if row["invalid"] else speed))
    if not trials:
        raise ValueError("missing windows")
    if any(sum(r["split"] == split for r in trials) < 2 for split in ("fit", "test")):
        for row in trials:
            if row["split"] != "excluded":
                row["split"] = "check"
    return dict(metric="shaft_rad_s", motion_metric="roller-angular-speed" if kind == "intake" else None,
                source=LOG["source"], sources=[LOG["source"], CODE+code, CODE+io, MOTOR],
                inputs=dict(reduction=reduction, free_rpm=5800, nominal_v=12, stall_a=483, free_a=2),
                signals=list(signals(kind)), sha256=LOG["sha256"], trials=trials,
                conditions=f"Q17 {prefix} · enabled, 20 ms grid means. Assumed X60 FOC with published gearing.",
                limitation="Controller signals may share estimates. Current sign and deployment unverified. "
                           "Later windows are from the same match. "+GAPS[kind])


def chassis(robot):
    facts = next(m["facts"] for m in robot["functions"] if m["name"] == "Drivebase")
    diameter, test, reduction = facts[5:8]
    if [f["unit"] for f in (diameter, test, reduction)] != ["in", "m/s", "motor rev/output rev"] or "10.9 V" not in test["text"]:
        raise ValueError("recheck 341 test inputs")
    inputs = dict(motor_free_rpm=6000*10.9/12, diameter_m=diameter["value"]*0.0254,
                  motor_rev_per_output_rev=reduction["value"])
    source = robot["sources"]["s31"]["url"]
    return dict(metric="free_m_s", motion_metric="drive-speed", inputs=inputs, source=source,
                sources=[source, MOTOR, robot["sources"]["s5"]["url"]],
                conditions="341 battery drain test. Assume X60 at 6000 rpm scaled linearly from 12 to 10.9 V.",
                limitation="Unloaded ceiling vs reported chassis speed. Load, applied voltage and test method unknown.",
                trials=[dict(locator="TunerConstants.java L92–103, test comment", split="check",
                             observed=test["value"], modeled=envelopes.shaft_speed(inputs["motor_free_rpm"], reduction["value"])*inputs["diameter_m"]/2)])


def report(before=9999, grades="ABC", tolerances=None):
    if type(before) != int or not 1000 <= before <= 9999:
        raise ValueError("invalid before")
    if not isinstance(grades, (list, str)) or not grades or any(g not in list("ABCDE") for g in grades):
        raise ValueError("invalid grades")
    tolerances = {} if tolerances is None else tolerances
    if (not isinstance(tolerances, dict) or tolerances.keys() - UNITS.keys()
            or any(type(v) not in (int, float) or not isfinite(v) or v < 0 for v in tolerances.values())):
        raise ValueError("invalid tolerances")
    data = json.loads(DATA.read_text(encoding="utf8"))
    families = {kind: dict(inventory=0, gap=GAPS[kind], cases=[]) for kind in envelopes.FIELDS}
    seasons = compendium.seasons()
    for robot in compendium.robots().values():
        if robot["season"] >= before:
            continue
        for e in compendium.examples(robot, seasons[robot["season"]]):
            grade = e.get("engineering", {}).get("evidence", {}).get("grade")
            if e["kind"] != "mechanism" or grade not in grades:
                continue
            for kind, family in families.items():
                if kind in design_fit.FUNCTIONS:
                    eligible = design_fit.FUNCTIONS[kind] in e["functions"]
                else:
                    eligible = design_fit.TYPES[kind].intersection(e["type_ids"])
                if not eligible:
                    continue
                family["inventory"] += 1
                if kind in SHAFTS and e["id"] == "2024-6328/"+SHAFTS[kind][0]:
                    case = shaft(kind, data[kind])
                elif kind == "drive" and e["id"] == "2025-341/drivebase":
                    case = chassis(robot)
                else:
                    continue
                metric = case["metric"]
                case.update(score(case["trials"], tolerances.get(metric)))
                family["cases"].append(dict(**case, id=e["id"], grade=grade, season=e["season"],
                                            name=e["name"], robot=robot["id"], unit=UNITS[metric]))
    return dict(schema="calibration/v1", before=before, grades=list(grades), families=families)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=int, default=9999)
    parser.add_argument("--grades", default="ABC")
    parser.add_argument("--replay", type=Path, help="verify Q17 summaries against a private WPILOG")
    for metric in UNITS:
        parser.add_argument("--"+metric.replace("_", "-"), type=float, help="absolute error tolerance")
    args = parser.parse_args()
    try:
        if args.replay and replay(args.replay) != json.loads(DATA.read_text(encoding="utf8")):
            parser.error("replayed measurements differ")
        print(json.dumps(report(args.before, args.grades, {m: vars(args)[m] for m in UNITS if vars(args)[m] is not None}),
                         indent=2, ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
