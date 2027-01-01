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
]
FUNCTION = {"intake": "acquire", "drive": "drive", "shooter": "deliver"}
MODES = ("lexical", "hybrid", "physics", "pieceBaseline", "piece")


def brief(i, seasons):
    year, job, piece, question = CHALLENGES[i]
    task, tolerances = {}, {}
    if piece != "none":
        physical = next(p["physical"] for p in seasons[year]["pieces"] if p["id"] == piece)
        task.update(shape=physical["shape"])
        if "material" in physical:
            task["material"] = physical["material"]
        for field, number in physical["dimensions_mm"].items():
            task[field + "_mm"] = number
            tolerances[field + "_mm"] = 25
    if job == "drive":
        task["drive_m_s"], tolerances["drive_m_s"] = 4, 0.5
    if job == "shooter":
        task["cycle_s"], tolerances["cycle_s"] = 0.3, 0.1
    if piece == "cone":
        task["orientation"] = "upright"
    return dict(id=f"c{i+1:02}", season=year, before=year, job=job, piece=piece,
                constraint=question, task=task, tolerances=tolerances,
                manual=seasons[year]["manual"]["url"])


def observed(e):
    return [v for v in dict(motion.observations(e, "observed")).get("playback-shot-gap", [])
            if not v["endpoint_or_bound"]]


def calibrate(case, prior, agreement):
    band = "high" if agreement >= .8 else "low"
    history = [c["scores"]["piece"] for c in prior if c["season"] < case["before"]]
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
        tags = families if mode == "piece" else [set(r["types"]) for r in leads]
        agreement = sum(bool(tags[0] & t) for t in tags) / len(tags)
        outside = [k for k, v in leads[0]["comparisons"].items() if not v.get("within", v["score"])]
        score = dict(rank=hit, confidence=agreement, agreement=agreement, outside=outside,
                     diversity=len(set.union(*families)))
        if mode == "piece":
            score["confidence"], score["calibration"] = calibrate(case, prior, agreement)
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
    for mode in MODES[1:-1]:
        case["rankings"][mode] = sorted(candidates.values(), key=lambda r: (-r["weights"][mode], r["id"]))[:5]
    case["rankings"]["piece"] = design_fit.recommend(case["job"], pool, 5)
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
    return dict(schema="historical-benchmark/v1", mechanismTypes=sorted(json.loads(
        (compendium.ROOT / "data/mechanism-types.json").read_text(encoding="utf-8"))),
        model=semantic.MODEL, digest=digest, summary=summarize(cases), cases=cases, motorCheck=motor_check())


if __name__ == "__main__":
    (ROOT / "report.json").write_text(json.dumps(report(), indent=2, ensure_ascii=False) + "\n", encoding="utf8")
