"""Rebuild the isolated public benchmark with a local semantic model."""
from contextlib import closing
import json
from statistics import median, mean
import sqlite3
import sys

import calibration
import compendium
import design_fit
import discovery
import motion
import semantic

ROOT = compendium.ROOT / "benchmarks/historical"
# Labels and teams are deliberately separate from the search briefs.
CHALLENGES = [
    (2022, "intake", "cargo", "Collect balls from the floor across the width of the robot."),
    (2022, "shooter", "cargo", "Launch consecutive balls into the upper hub."),
    (2023, "intake", "cube", "Grab a cube at floor level inside a bumper cutout."),
    (2023, "intake", "cone", "Secure an upright cone at the loading station."),
    (2024, "intake", "note", "Pick up a flat ring and pass it under the bumper."),
    (2024, "drive", "none", "Cross the field quickly and change direction while aiming."),
    (2025, "intake", "coral", "Collect a horizontal pipe lying across the driving path."),
    (2025, "intake", "algae", "Hold a large ball on a tool that also handles pipe."),
    (2026, "intake", "fuel", "Gather small foam balls and move them into storage."),
    (2026, "shooter", "fuel", "Launch a rapid sequence of small balls into the hub."),
    (2017, "intake", "fuel", "Collect loose balls from the floor and carry them over the bumper."),
    (2017, "intake", "gear", "Use the intake to lift a gear from the floor and retain it for the airship."),
    (2017, "intake", "gear", "Draw a gear through a narrow front opening below a bin."),
    (2018, "intake", "power-cube", "Secure a cube during travel after drawing it into the robot."),
    (2018, "intake", "power-cube", "Free a jammed cube without ejecting it from the intake."),
    (2018, "intake", "power-cube", "Bring a cube against the wall into the center of the robot for lifting."),
    (2018, "intake", "power-cube", "Accept a hand-fed cube and hold it after both hands withdraw."),
    (2025, "elevator", "algae", "Raise a large ball for scoring from a low pickup with limited frame height."),
    (2019, "intake", "hatch-panel", "Center a hatch panel on its opening during pickup at the portal."),
    (2019, "intake", "cargo", "Center a ball off the floor and limit force when the intake stalls."),
    (2019, "elevator", "hatch-panel", "Position a panel at all three rocket levels and the cargo ship."),
    (2019, "arm", "cargo", "Reach out to place cargo from a carriage without driving closer."),
    (2019, "climber", "none", "Lift the robot onto a platform and clear the edge as it drives forward."),
    (2019, "drive", "none", "Drive along the cargo ship while keeping the robot facing the ports."),
    (2020, "intake", "power-cell", "Collect a line of balls off the floor without stopping between pickups."),
    (2020, "intake", "power-cell", "Stop collecting automatically once the robot holds five balls."),
    (2020, "shooter", "power-cell", "Send a stored volley of balls into the high goal before leaving the firing zone."),
    (2020, "shooter", "power-cell", "Shoot balls at different ranges while controlling the exit angle."),
    (2020, "climber", "none", "Engage the overhead switch bar with a detachable connection for the climb."),
    (2022, "climber", "none", "Keep the robot attached at the corners while transferring between bars."),
    (2022, "climber", "none", "Reach the next rung from a short stowed height with spring assistance."),
    (2022, "climber", "none", "Lift the robot without tangling the line under repeated climb cycles."),
    (2022, "drive", "none", "Drive through defense with traction across the full wheelbase."),
    (2022, "intake", "cargo", "Pull cargo into the robot with a deployable pickup that tolerates impacts."),
    (2023, "intake", "cube", "Center a cube before sending it through a tunnel."),
    (2023, "intake", "cube", "Prevent a cube bouncing out when the robot hits it at speed."),
    (2023, "arm", "cube", "Place a cube on a high shelf and fold the tool inside the frame."),
    (2023, "arm", "cone", "Raise an upright cone and delay outward reach until clear of the bumper."),
    (2023, "elevator", "cone", "Lift an upright cone to a high node from a compact starting height."),
    (2024, "elevator", "note", "Move a ring to different heights for both amp and trap scoring."),
    (2024, "arm", "note", "Turn the ring path downward to deposit a note from above."),
    (2024, "shooter", "note", "Launch a ring into the speaker with deliberate spin."),
    (2024, "shooter", "note", "Fire a ring forward but allow reverse feeding for trap scoring."),
    (2024, "climber", "none", "Level the suspended robot when one side lifts faster on the chain."),
    (2024, "climber", "none", "Hang from the chain alone or share it with a partner."),
    (2025, "intake", "coral", "Accept pipe at mixed angles and turn it sideways before transfer."),
    (2025, "intake", "coral", "Catch a pipe sliding down the station ramp without changing tool angle."),
    (2025, "arm", "algae", "Reach up for a large ball while keeping the stowed mass low."),
    (2025, "climber", "none", "Pull the robot up inside a swinging cage and steady the chain."),
    (2026, "drive", "none", "Cross the bump without exposing drive motors to ground strikes."),
    (2016, "intake", "boulder", "Hold a boulder in the intake opening between the bumpers as the robot crosses a defense."),
    (2018, "drive", "none", "Drive quickly between zones and shift for pushing power near a cube pile."),
    (2018, "arm", "power-cube", "Position the arm to reach a low cube in front of the robot from a high mounting point."),
    (2019, "elevator", "cargo", "Raise cargo while controlling the wrist independently of the vertical motion."),
    (2020, "drive", "none", "Drive an autonomous pickup path while compensating for errors in wheel distance."),
    (2022, "turret", "cargo", "Track the hub through most of a turn without winding up the wiring."),
    (2023, "drive", "none", "Align sideways at the grid and allow a damaged wheel assembly to swap quickly."),
    (2023, "elevator", "cube", "Carry a cube above the top of the extended support frame for placement."),
    (2024, "turret", "note", "Support the ring launcher on a compact mount and aim independently of chassis heading."),
    (2025, "elevator", "coral", "Extend the vertical reach for high pipe placement without excessive flex."),
    (2025, "drive", "none", "Support the lift frame at the wheel mounts while maneuvering around the reef."),
    (2026, "turret", "fuel", "Aim at the hub through a full turn while protecting the moving cable path."),
    (2026, "climber", "none", "Catch a tower rung and stow the climbing tool clear of the ball path."),
    (2023, "intake", "cone", "Take a fallen cone from the floor by its base and center it for transfer."),
    (2025, "arm", "coral", "Rotate the pipe tool into scoring position and retain the pipe until release."),
]
LABELS = [
    ("2022-254/dual-intakes", "roller-contact"),
    ("2022-1577/shooter", "flywheel-launcher"),
    ("2023-118/swiper", "vacuum-gripper"),
    ("2023-2767/end-effector", "jaw-gripper"),
    ("2024-103/under-bumper-intake-and-transfer", "roller-contact"),
    ("2024-254/drivebase", "swerve-drive"),
    ("2025-111/ground-intake", "roller-contact"),
    ("2025-1690/suction-cup", "vacuum-gripper"),
    ("2026-1114/intake-and-kicker-bar", "roller-contact"),
    ("2026-7769/shooter", "flywheel-launcher"),
    ("2017-254/fuel-intake", "roller-contact"),
    ("2017-1678/gear-pickup", "roller-contact"),
    ("2017-3238/gear-intake", "belt-conveyor"),
    ("2018-1678/cube-intake", "jaw-gripper"),
    ("2018-1114/intake-controls", "roller-contact"),
    ("2018-2590/cube-pickup", "roller-contact"),
    ("2018-2791/hand-fed-cube-capture", "roller-contact"),
    ("2025-1771/elevator", "continuous-elevator"),
    ("2019-33/hatch-claws-and-slide", "jaw-gripper"),
    ("2019-971/cargo-floor-intake", "roller-contact"),
    ("2019-1114/cascade-elevator", "cascade-elevator"),
    ("2019-254/elevator-and-arm", "articulated-arm"),
    ("2019-5687/climb-sequence", "climbing-stilt"),
    ("2019-3707/drivetrain", "swerve-drive"),
    ("2020-7457/approach-and-pickup", "roller-contact"),
    ("2020-4201/intake-controls", "roller-contact"),
    ("2020-1540/shooter", "flywheel-launcher"),
    ("2020-1678/shooter-hood", "flywheel-launcher"),
    ("2020-3255/climber", "hook-engagement"),
    ("2022-27/monkey-bar-climber", "jaw-gripper"),
    ("2022-6328/climber", "telescoping-slide"),
    ("2022-2910/climber", "winch"),
    ("2022-2056/drive-train", "differential-drive"),
    ("2022-1678/intake", "roller-contact"),
    ("2023-1323/cube-intake", "roller-contact"),
    ("2023-1690/intake", "roller-contact"),
    ("2023-2046/arm", "articulated-arm"),
    ("2023-2910/telescoping-arm", "pivoting-arm"),
    ("2023-2468/cascade", "cascade-elevator"),
    ("2024-3478/elevator", "guided-elevator"),
    ("2024-2590/shoulder", "pivoting-arm"),
    ("2024-3467/shooter", "flywheel-launcher"),
    ("2024-1756/launcher", "flywheel-launcher"),
    ("2024-1690/climb", "winch"),
    ("2024-2056/after-buzzer-climber", "hook-engagement"),
    ("2025-118/coral-intake", "belt-conveyor"),
    ("2025-3683/gantry", "roller-contact"),
    ("2025-2910/pivot", "pivoting-arm"),
    ("2025-3005/climber", "hook-engagement"),
    ("2026-27/swerve-chassis", "swerve-drive"),
    ("2016-1690/boulder-rollers", "roller-contact"),
    ("2018-2056/drivetrain", "differential-drive"),
    ("2018-4911/cube-arm", "pivoting-arm"),
    ("2019-1678/elevator-and-wrist", "guided-elevator"),
    ("2020-4911/drive", "swerve-drive"),
    ("2022-1706/turret", "rotary-turret"),
    ("2023-111/maxswerve-base", "swerve-drive"),
    ("2023-5940/angled-elevator", "guided-elevator"),
    ("2024-2910/turret", "rotary-turret"),
    ("2025-1796/elevator", "guided-elevator"),
    ("2025-1323/drivetrain", "swerve-drive"),
    ("2026-2056/turret", "rotary-turret"),
    ("2026-6800/climber", "hook-engagement"),
    ("2023-1577/floor-intake", "roller-contact"),
    ("2025-1778/arm-and-manipulator", "pivoting-arm"),
]
ORIGINAL = 10
FUNCTION = {"intake": "acquire", "drive": "drive", "shooter": "deliver",
            "climber": "endgame", "arm": "position", "elevator": "position", "turret": "position"}
MODES = ("lexical", "hybrid", "physics", "pieceBaseline", "pieceV32", "piece")


def brief(i, seasons):
    year, job, piece, question = CHALLENGES[i]
    task, tolerances = {}, {}
    if piece != "none":
        physical = next(p["physical"] for p in seasons[year]["pieces"] if p["id"] == piece)
        task.update(shape=physical["shape"])
        if "material" in physical:
            task["material"] = physical["material"]
        for field, number in physical["dimensions_mm"].items():
            if field.endswith("_tolerance"):
                continue  # Manufacturing variation is not a separate design target.
            task[field + "_mm"] = number
            tolerances[field + "_mm"] = 25
    if job == "drive":
        task["drive_m_s"], tolerances["drive_m_s"] = 4, 0.5
    if job == "shooter":
        task["cycle_s"], tolerances["cycle_s"] = 0.3, 0.1
    if job == "climber":
        task["climb_s"], tolerances["climb_s"] = 8, 2
    if job == "arm":
        task["travel_deg"], tolerances["travel_deg"] = 90, 15
    if job == "elevator":
        task["lift_m"], tolerances["lift_m"] = 1.2, 0.2
    if job == "turret":
        task["travel_deg"], tolerances["travel_deg"] = 360, 30
    if piece == "cone":
        task["orientation"] = "fallen" if "fallen cone" in question else "upright"
    return dict(id=f"c{i+1:02}", season=year, before=year, job=job, piece=piece,
                constraint=question, task=task, tolerances=tolerances,
                manual=seasons[year]["manual"]["url"])


def observed(e):
    return [v for v in dict(motion.observations(e, "observed")).get("playback-shot-gap", [])
            if not v["endpoint_or_bound"]]


def calibrate(case, prior, agreement, mode="piece"):
    band = "high" if agreement >= .8 else "low"
    history = [c["scores"][mode] for c in prior if c["season"] < case["before"]]
    peers = [s for s in history if s["calibration"]["band"] == band]
    hits = sum(s["rank"] == 1 for s in peers)
    return (hits + 1) / (len(peers) + 2), dict(samples=len(peers), hits=hits, band=band)


def grade_case(case, label, seasons, robots, prior):
    key, family = label
    robot = robots[key.split("/")[0]]
    assert robot["season"] == case["before"]
    e = next(e for e in compendium.examples(robot, seasons[robot["season"]]) if e["id"] == key)
    assert FUNCTION[case["job"]] in e["functions"]
    assert case["piece"] == "none" or case["piece"] in [p["id"] for p in e["pieces"]]
    fact = next(t for t in e["design_types"] if t["id"] == family)["evidence"][0]
    result = robot["results"]
    case["outcome"] = dict(id=key, types=[family], sources=fact["sources"], evidence=fact["text"],
                           record=result["record"], recordSource=robot["sources"][result["src"][0]]["url"])
    case["observations"] = observed(e) if case["job"] == "shooter" else []
    case["scores"] = {}
    for mode, leads in case["rankings"].items():
        hit = next((i for i, row in enumerate(leads, 1) if family in row["types"]), None)
        families = [design_fit.FAMILIES[case["job"]].intersection(r["types"]) for r in leads]
        if mode == "piece":
            families = [design_fit.families_for(case["job"], r["types"]) for r in leads]
        tags = families if mode in ("pieceV32", "piece") else [set(r["types"]) for r in leads]
        agreement = sum(bool(tags[0] & t) for t in tags) / len(tags)
        outside = [k for k, v in leads[0]["comparisons"].items() if not v.get("within", v["score"])]
        score = dict(rank=hit, confidence=agreement, agreement=agreement, outside=outside,
                     diversity=len(set.union(*families)))
        if mode in ("pieceV32", "piece"):
            score["confidence"], score["calibration"] = calibrate(case, prior, agreement, mode)
        case["scores"][mode] = score
    if case["prediction"] and case["observations"]:
        actual = median(v["value_si_or_deg"] for v in case["observations"])
        case["observedSeconds"] = actual
        case["absoluteError"] = round(abs(case["prediction"]["seconds"] - actual), 6)


def summarize(cases):
    summary = {}
    for mode in MODES:
        scores = [case["scores"][mode] for case in cases]
        high = [s for s in scores if s["confidence"] >= .8]
        summary[mode] = dict(
            count=len(scores), first=sum(s["rank"] == 1 for s in scores),
            topFive=sum(s["rank"] is not None for s in scores),
            confidence=round(mean(s["confidence"] for s in scores), 4),
            diversity=mean(s["diversity"] for s in scores),
            conflicts=sum(bool(s["outside"]) for s in scores),
            brier=round(mean((s["confidence"] - (s["rank"] == 1))**2 for s in scores), 4),
            high=len(high), confidentMisses=sum(s["rank"] != 1 for s in high),
            confidentConflicts=sum(bool(s["outside"]) for s in high),
        )
    return summary


def fit(case, e, seasons):
    grade = e["engineering"]["evidence"]["grade"]
    rows = [design_fit.candidate(case["job"], e, p, seasons[e["season"]], case["task"],
                                 case["tolerances"], grade, origin="observed")
            for p in e["pieces"] or [{}]]
    return max(rows, key=lambda row: row["score"])["comparisons"], max(rows, key=design_fit.compatibility)


def alternatives(kind, pool, lead):
    """Count lower conflict totals before truncation, separating missing evidence."""
    fewer = [r for r in pool if len(r["outside"]) < len(lead["outside"])]
    related = [r for r in fewer if design_fit.FAMILIES[kind].intersection(r["types"])]
    return dict(fewer=len(fewer), job=len(related),
                jobWithMatch=sum(len(r["comparisons"]) > len(r["outside"]) for r in related),
                cleanWithMatch=sum(not r["outside"] and bool(r["comparisons"]) for r in fewer))


def reported_references(job, examples):
    """Keep team statements and their original qualifiers separate from observed fit."""
    if job not in {"elevator", "arm", "turret", "climber"}:
        return []
    mode, metric = next(iter(design_fit.METRICS[job].values()))
    references = []
    for e in examples:
        if not design_fit.families_for(job, e["type_ids"]):
            continue
        for sample in motion.measurements(e, mode, evidence="reported").get(metric, []):
            fact = sample["fact"]
            references.append(dict(id=e["id"], season=e["season"], metric=metric,
                                   **{k: fact[k] for k in ("text", "value", "unit", "sources")}))
    return references


def rank(case, db, index, seasons):
    query = dict(kind="mechanism", function=FUNCTION[case["job"]], text=case["constraint"], limit=sys.maxsize)
    lexical = list(discovery.find(db, **query))
    hybrid = list(discovery.hybrid(db, index=index, **query))
    if not hybrid or hybrid[0]["match"]["mode"] != "hybrid":
        raise RuntimeError("Semantic search required. Rebuild the isolated embeddings.")
    candidates = {}
    pool = []
    for e in hybrid:
        if not e["type_ids"] or not e["engineering"].get("evidence"):
            continue
        assert e["season"] < case["before"]
        comparisons, option = fit(case, e, seasons)
        scores = {"hybrid": e["match"]["score"]}
        for mode, fields in [("physics", case["tolerances"]), ("pieceBaseline", case["task"])]:
            similarity = sum(comparisons[k]["score"] for k in fields if k in comparisons)
            scores[mode] = scores["hybrid"] + similarity / max(1, len(fields))
        sources = sorted({u for t in e["design_types"] for c in t["evidence"] for u in c["sources"]})
        candidates[e["id"]] = dict(id=e["id"], season=e["season"], types=e["type_ids"], name=e["name"],
                                   comparisons=comparisons, sources=sources, weights=scores)
        pool.append(candidates[e["id"]] | dict(comparisons=option["comparisons"], score=option["score"],
                    missing=option["missing"], outside=option["outside"], relevance=scores["hybrid"],
                    piece=option["piece"]))
    case["eligible"] = len(candidates)
    case["rankings"] = {"lexical": [candidates[e["id"]] for e in lexical if e["id"] in candidates][:5]}
    for mode in MODES[1:-2]:
        case["rankings"][mode] = sorted(candidates.values(), key=lambda r: (-r["weights"][mode], r["id"]))[:5]
    case["rankings"]["pieceV32"] = design_fit.recommend(case["job"], pool, 5, legacy=True)
    case["rankings"]["piece"] = design_fit.recommend(case["job"], pool, 5)
    case["familyCoverage"] = design_fit.family_coverage(case["job"], pool)
    if case["job"] == "elevator":
        case["guidanceOnly"] = design_fit.guidance_only(pool)
    case["comparable"] = sum(not r["outside"] and bool(r["comparisons"]) for r in pool)
    case["references"] = reported_references(case["job"], (e for e in hybrid if e["id"] in candidates))
    case["familyExamples"] = design_fit.family_examples(case["job"], pool)
    for tag, row in case["familyExamples"].items():
        e = next(e for e in hybrid if e["id"] == row["id"])
        row["name"] = e["name"]
        row["sources"] = sorted({u for t in e["design_types"] if t["id"] == tag
                                 for claim in t["evidence"] for u in claim["sources"]})
    case["rigging"] = {tag: row for tag, row in case["familyExamples"].items() if tag in design_fit.RIGGING}
    case["alternatives"] = alternatives(case["job"], pool, case["rankings"]["piece"][0])
    case["prediction"] = None
    if case["job"] == "shooter":
        gaps = [(e["id"], rows) for e in hybrid if e["id"] in candidates and (rows := observed(e))]
        if gaps:
            case["prediction"] = dict(metric="playback-shot-gap", unit="s",
                                      seconds=median(median(v["value_si_or_deg"] for v in rows) for _, rows in gaps),
                                      examples=[key for key, _ in gaps])


def motor_check():
    """Independent pre-2025 speed check, never projected into review briefs."""
    baseline = calibration.report(before=2025, tolerances={"shaft_rad_s": 5})
    reference = next(c for c in baseline["families"]["intake"]["cases"] if c["id"] == "2024-6328/intake")
    return dict(before=baseline["before"], **reference)


def report():
    seasons = compendium.seasons()
    robots = {r["id"]: r for r in compendium.robots().values()}
    cases = [brief(i, seasons) for i in range(len(CHALLENGES))]
    digest = semantic.revision()
    with closing(sqlite3.connect(":memory:")) as index:
        index.execute("CREATE TABLE result(example TEXT PRIMARY KEY, payload TEXT)")
        for year in sorted({c["season"] for c in cases}):
            print(f"Ranking {year}", flush=True)
            with closing(sqlite3.connect(":memory:")) as db:
                discovery.populate(db, before=year)
                year_cases = [c for c in cases if c["season"] == year]
                for function in sorted({FUNCTION[c["job"]] for c in year_cases}):
                    for e in discovery.find(db, kind="mechanism", function=function, limit=sys.maxsize):
                        index.execute("INSERT OR IGNORE INTO result VALUES(?,?)", (e["id"], json.dumps(e)))
                index.execute("DROP TABLE IF EXISTS model")
                index.execute("DROP TABLE IF EXISTS embedding")
                semantic.build(index)
                for case in year_cases:
                    rank(case, db, index, seasons)
    if semantic.revision() != digest:
        raise RuntimeError("Model changed during benchmark")
    for case, label in sorted(zip(cases, LABELS, strict=True), key=lambda pair: pair[0]["season"]):
        grade_case(case, label, seasons, robots, cases)
    cohorts = dict(original=summarize(cases[:ORIGINAL]), added=summarize(cases[ORIGINAL:]))
    return dict(schema="historical-benchmark/v1", cohorts=cohorts, mechanismTypes=sorted(json.loads(
        (compendium.ROOT / "data/mechanism-types.json").read_text(encoding="utf-8"))),
        model=semantic.MODEL, digest=digest, summary=summarize(cases), cases=cases, motorCheck=motor_check())


if __name__ == "__main__":
    (ROOT / "report.json").write_text(json.dumps(report(), indent=2, ensure_ascii=False) + "\n", encoding="utf8")
