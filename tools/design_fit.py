"""Compare historical tasks and calculate an optional candidate performance envelope."""
from math import isclose

import compendium
import envelopes
import motion

SCHEMA = "design-fit/v1"
TYPES = {
    "shooter": {"flywheel-launcher", "catapult", "adjustable-hood"},
    "drive": {"swerve-drive", "differential-drive", "mecanum-drive"},
    "arm": {"pivoting-arm", "articulated-arm", "four-bar-linkage"},
    "elevator": motion.TYPES["lift"],
    "turret": {"rotary-turret"},
}
FUNCTIONS = {"intake": "acquire", "climber": "endgame"}
# A new sensor or transmission on the same tool is not another handling strategy.
FAMILIES = TYPES | {
    "shooter": {"flywheel-launcher", "catapult"},
    "intake": {"roller-contact", "jaw-gripper", "vacuum-gripper", "hook-and-loop-gripper", "belt-conveyor"},
    "climber": {"hook-engagement", "winch", "climbing-stilt", "jaw-gripper", "telescoping-slide"},
    "elevator": TYPES["elevator"] | {"telescoping-slide"},
}
TEXT = {"shape", "compliance", "material", "orientation", "contact"}
NUMERIC = {"mass_kg", "distance_m", "rise_m", "throughput_per_s", "approach_m_s", "cycle_s",
           "drive_m_s", "travel_deg", "lift_m", "climb_s", "compression_mm", "opening_mm", "diameter_mm", "outer_diameter_mm", "inner_diameter_mm",
           "length_mm", "width_mm", "height_mm", "thickness_mm"}


# Each annotation addresses a specific piece and zero-based fact, including multi-piece tools.
ORIENTATION = {
    "2023-1323/claw": ("cone", 1, ["upright", "tipped"]),
    "2023-1577/floor-intake": ("cone", 3, ["tipped"]),
    "2023-1678/intake": ("cone", 1, ["upright"]),
    "2023-1690/intake": ("cone", 4, ["tipped"]),
    "2023-2046/claw": ("cone", 0, ["upright"]),
    "2023-2767/end-effector": ("cone", 4, ["tipped"]),
    "2023-3005/intake-and-wrist": ("cone", 1, ["upright", "tipped"]),
    "2025-1690/intake": ("coral", 5, ["upright"]),
}
COMPRESSION = {
    "2022-1678/shooter": ("cargo", 1),
    "2022-254/dual-intakes": ("cargo", 3),
    "2022-2910/shooter-and-hood": ("cargo", 1),
    "2022-3310/shooter-and-hood": ("cargo", 3),
    "2024-1690/shooter": ("note", 3),
    "2024-1778/intake": ("note", 1),
    "2024-1778/shooter": ("note", 5),
    "2024-2056/shooter": ("note", 0),
    "2024-2974/intake": ("note", 0),
    "2024-359/shooter": ("note", 0),
    "2025-1323/coral-intake": ("coral", 1),
    "2025-341/claw": ("coral", 1),
    "2026-5687/intake": ("fuel", 2),
}
METRICS = {
    "shooter": {"distance_m": ("launch", "shot-distance"),
                "throughput_per_s": ("performance", "shot-rate"),
                "cycle_s": ("performance", "playback-shot-gap")},
    "arm": {"travel_deg": ("performance", "angle-travel")},
    "turret": {"travel_deg": ("performance", "angle-travel")},
    "drive": {"drive_m_s": ("performance", "drive-speed")},
    "climber": {"climb_s": ("performance", "climb-time")},
    "elevator": {"lift_m": ("lift", "lift-travel")},
}


def validate(request):
    if not isinstance(request, dict) or request.get("schema") != SCHEMA or request.keys() - {
        "schema", "mechanism", "task", "model", "grades", "before", "limit", "tolerances",
        "evidence", "evidence_metrics"
    }:
        raise ValueError("expected design-fit/v1 request")
    kind = request.get("mechanism")
    if not isinstance(kind, str) or kind not in envelopes.FIELDS:
        raise ValueError("unknown mechanism")
    if "evidence" in request and request["evidence"] not in motion.EVIDENCE:
        raise ValueError("invalid evidence")
    if "evidence_metrics" in request:
        metrics = request["evidence_metrics"]
        known = set().union(*motion.FIELDS.values())
        if ("evidence" not in request or not isinstance(metrics, list) or not metrics
                or not all(isinstance(key, str) and key in known for key in metrics)
                or len(set(metrics)) != len(metrics)):
            raise ValueError("evidence_metrics requires evidence and distinct known metrics")
    task = request.get("task")
    if not isinstance(task, dict) or not task or task.keys() - TEXT - NUMERIC:
        raise ValueError("expected nonempty task with known fields")
    for key, value in task.items():
        if key in TEXT:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"invalid {key}")
        else:
            envelopes.number(key, value)
    tolerances = request.get("tolerances", {})
    if not isinstance(tolerances, dict) or tolerances.keys() - (NUMERIC & task.keys()):
        raise ValueError("tolerances require numeric task fields")
    for value in tolerances.values():
        envelopes.number("tolerance", value)
    for key, high in (("limit", 20), ("before", 9999)):
        if key in request and (type(request[key]) is not int or not (1000 if key == "before" else 1) <= request[key] <= high):
            raise ValueError(f"invalid {key}")
    grades = request.get("grades", ["A", "B", "C"])
    if not isinstance(grades, list) or not grades or any(g not in list("ABCDE") for g in grades):
        raise ValueError("invalid grades")
    return kind, task, grades, tolerances


def compare(task, tolerances, known):
    comparisons = {}
    for field, target in task.items():
        if field not in known:
            continue
        actual = known[field]
        if field in TEXT:
            choices = actual if isinstance(actual, list) else [actual]
            score = float(any(x.casefold() == target.strip().casefold() for x in choices))
            row = {}
        else:
            tolerance = tolerances.get(field, max(.1*abs(target), .01))
            if isinstance(actual, list):
                # Discount overlap with a reported range. Interior performance is unverified.
                delta = max(actual[0], min(actual[1], target))-target
            else:
                delta = actual-target
            score = 1/(1+abs(delta)/tolerance)
            row = dict(tolerance=tolerance, delta=delta,
                       within=abs(delta) <= tolerance or isclose(abs(delta), tolerance, rel_tol=1e-12))
            if isinstance(actual, list):
                row["interval_only"] = True
                score *= .5
            if field == "throughput_per_s":
                row["nominal_rate_only"] = True
        comparisons[field] = dict(row, target=target, actual=actual, score=score)
    return comparisons


def candidate(kind, example, piece, season, task, tolerances, grade, *, origin=None):
    physical = piece.get("physical", {})
    known = {k + "_mm": v for k, v in physical.get("dimensions_mm", {}).items()}
    known.update({k: physical[k] for k in ("shape", "material") if k in physical})
    if "compliance" in piece:
        known["compliance"] = piece["compliance"]
    observations = {}
    facts = [c for c in example["claims"] if c["part"] == "fact"]
    if "mass_reference" in piece and kind in ("intake", "shooter"):
        known["mass_kg"] = piece.get("mass_range_kg", piece.get("mass_kg"))
        observations["mass_kg"] = piece["mass_reference"]
    for goal in season["objectives"]:
        if kind == "shooter" and goal["id"] in example["serves"] and "opening_mm" in goal:
            known["opening_mm"] = goal["opening_mm"]
            observations["opening_mm"] = goal["opening_reference"]
    for tag in example["design_types"] if piece else []:
        if tag["id"] in ("roller-contact", "jaw-gripper", "vacuum-gripper", "hook-and-loop-gripper"):
            known["contact"] = tag["id"]
            observations["contact"] = tag["evidence"]
            break
    key = example["id"]
    if key in ORIENTATION:
        piece_id, index, choices = ORIENTATION[key]
        if piece_id == piece.get("id"):
            known["orientation"] = choices
            observations["orientation"] = facts[index]
    if key in COMPRESSION:
        piece_id, index = COMPRESSION[key]
        if piece_id == piece.get("id"):
            fact = facts[index]
            known["compression_mm"] = fact["value"] * {"in": 25.4, "mm": 1}[fact["unit"]]
            observations["compression_mm"] = fact
    for field, (mode, metric) in METRICS.get(kind, {}).items():
        if field not in task:
            continue
        rows = motion.measurements(example, mode, evidence=origin).get(metric, [])
        if rows:
            observations[field] = rows
            if len(rows) == 1 and not rows[0]["endpoint_or_bound"]:
                known[field] = rows[0]["value_si_or_deg"]
            elif len(rows) == 2:
                interval = motion.compare(metric, (0, float("inf")), rows, 0).get("interval")
                if interval:
                    known[field] = interval
    comparisons = compare(task, tolerances, known)
    for field, comparison in comparisons.items():
        if field not in observations or field in ("mass_kg", "opening_mm"):
            comparison.update(basis="season context", sources=[season["manual"]["url"]])
        else:
            evidence = observations[field]
            entries = evidence if isinstance(evidence, list) else [evidence]
            claims = [entry.get("fact", entry) for entry in entries]
            comparison.update(basis=sorted({fact["basis"] for fact in claims}),
                              sources=sorted({url for fact in claims for url in fact["sources"]}))
    score = sum(row["score"] for row in comparisons.values()) / len(task)
    grade_facts = [facts[i] for i in example["engineering"]["evidence"]["facts"]]
    sources = set(example["sources"])
    if piece:
        sources.add(season["manual"]["url"])
    outside = sorted(k for k, v in comparisons.items() if not v.get("within", v["score"]))
    return dict(id=example["id"], season=example["season"], grade=grade, score=score,
                piece=piece.get("id"), sources=sorted(sources), grade_facts=grade_facts,
                coverage=f"{len(comparisons)}/{len(task)}",
                outside=outside, assessment="partial lead" if len(comparisons) < len(task) else "similarity only",
                comparisons=comparisons, observations={k: v for k, v in observations.items() if k in task},
                missing=sorted(task.keys()-comparisons.keys()))


def matching_values(example, origin, metrics):
    values = {key: rows for key, rows in motion.observations(example, origin)
              if not metrics or key in metrics}
    if not values.keys() >= set(metrics):
        return {}
    axes = set(metrics) & {"cad-x", "cad-y", "cad-z"}
    if len(axes) > 1:
        def selection(row):
            cad = row["fact"]["cad"]
            return tuple(cad[k] for k in ("sha256", "member", "locator", "frame"))

        common = set.intersection(*({selection(r) for r in values[k]} for k in axes))
        if not common:
            return {}
        for key in axes:
            values[key] = [r for r in values[key] if selection(r) in common]
    return values


def compatibility(row, relevance=0):
    conflicts, unknowns = len(row["outside"]), len(row["missing"])
    fields = len(row["comparisons"]) + unknowns
    penalty = (conflicts + .2 * unknowns) / max(1, fields)
    return relevance + row["score"] - penalty


def improves_fit(lead, other):
    """Resolve a conflict without losing any known field or moving the mismatch."""
    return (set(other["outside"]) < set(lead["outside"])
            and set(other["missing"]) <= set(lead["missing"]))


RIGGING = ("continuous-elevator", "cascade-elevator")


def families_for(kind, types):
    """Count a documented transmission once, without a second vote for its guides."""
    families = FAMILIES[kind].intersection(types)
    if kind == "elevator" and not families.isdisjoint(RIGGING):
        families.discard("guided-elevator")
    return families


def guidance_only(rows):
    return sum("guided-elevator" in families_for("elevator", row["types"]) for row in rows)


def recommend(kind, rows, limit, *, legacy=False):
    """Select incrementally, keeping raw fit separate from ranking utility."""
    pool = []
    for row in rows:
        families = sorted(FAMILIES[kind].intersection(row["types"]) if legacy else families_for(kind, row["types"]))
        base = compatibility(row, row.get("relevance", 0))
        pool.append((row, families, base if families else base - .5))
    pool.sort(key=lambda item: (-item[2], item[0].get("grade", ""), item[0]["id"]))
    seen, selected = set(), []
    while pool and len(selected) < limit:
        # Compare with the best remaining unboosted option even when all conflict.
        budget = len(pool[0][0]["outside"])

        def utility(item):
            row, families, base = item
            novel = int(bool(selected and len(row["outside"]) <= budget
                             and not seen.issuperset(families)))
            return base + .5 * novel, novel

        best = min(pool, key=lambda item: (-utility(item)[0], item[0].get("grade", ""), item[0]["id"]))
        if not selected and not legacy and best[0]["outside"]:
            lead, tags, _ = best
            better = (item for item in pool if (item[1] or not tags) and improves_fit(lead, item[0]))
            best = min(better, key=lambda item: len(item[0]["outside"]), default=best)
        row, families, base = best
        score, novelty = utility(best)
        reason = dict(families=families, conflicts=len(row["outside"]), unknowns=len(row["missing"]),
                      score=score, novelty=novelty)
        selected.append(row | {"recommendation": reason})
        seen.update(families)
        pool.remove(best)
    return selected


def search(kind, task, grades, tolerances, before, *, evidence=None, evidence_metrics=()):
    seasons = compendium.seasons()
    for robot in compendium.robots().values():
        if robot["season"] >= before:
            continue
        season = seasons[robot["season"]]
        for e in compendium.examples(robot, season):
            grade = e.get("engineering", {}).get("evidence", {}).get("grade")
            if grade not in grades:
                continue
            if kind in FUNCTIONS:
                if FUNCTIONS[kind] not in e["functions"]:
                    continue
            elif not TYPES[kind].intersection(e["type_ids"]):
                continue
            if evidence is not None:
                values = matching_values(e, evidence, evidence_metrics)
                if not values:
                    continue
            pieces = [] if kind in ("drive", "climber") else e["pieces"]
            options = [candidate(kind, e, p, season, task, tolerances, grade, origin=evidence)
                       for p in pieces or [{}]]
            eligible = [row for row in options if len(row["comparisons"]) > len(row["outside"])]
            if eligible:
                best = max(eligible, key=compatibility)
                best["types"] = e["type_ids"]
                if evidence is not None:
                    best["value_evidence"] = values
                yield best


def family_coverage(kind, rows):
    return {tag: sum(tag in r["types"] for r in rows) for tag in sorted(FAMILIES[kind])}


def family_examples(kind, rows):
    """One reference per documented tag from the same pool, independent of shortlist novelty."""
    results = {}
    for tag in sorted(FAMILIES[kind]):
        candidates = [r for r in rows if tag in r["types"]]
        if candidates:
            best = recommend(kind, candidates, 1)[0]
            results[tag] = {k: best[k] for k in ("id", "season", "types", "piece", "comparisons",
                                                  "outside", "missing", "sources")}
    return results


def rigging(kind, rows):
    return {tag: row for tag, row in family_examples(kind, rows).items() if tag in RIGGING}


def report(request):
    kind, task, grades, tolerances = validate(request)
    envelope = envelopes.envelope(kind, task, request["model"]) if "model" in request else None
    hits = list(search(kind, task, grades, tolerances, request.get("before", 10000),
                       evidence=request.get("evidence"), evidence_metrics=request.get("evidence_metrics", ())))
    coverage = family_coverage(kind, hits)
    examples = family_examples(kind, hits)
    matches = recommend(kind, hits, request.get("limit", 5))
    gaps = []
    if not matches:
        gaps.append("No eligible historical example with a shared category or value within tolerance.")
    elif any(row["missing"] for row in matches):
        gaps.append("Incomplete historical evidence. Check missing fields and revision before transfer.")
    if matches and matches[0]["outside"]:
        gaps.append("First lead conflicts on " + ", ".join(matches[0]["outside"]) +
                    ". Test those conditions against another design before choosing.")
    if matches and all(row["outside"] for row in hits):
        gaps.append("All eligible examples conflict. Use them for ideas only and prototype the disputed fit.")
    if matches and kind == "elevator":
        gaps.append(f"{guidance_only(hits)} guided examples lack a specific rigging tag. "
                    "Guided travel alone cannot distinguish continuous from cascade rigging. "
                    "Trace the cable path and compare stage motion on the same loaded stroke.")
    absent = [tag for tag, count in coverage.items() if not count]
    if absent:
        gaps.append("No eligible examples for " + ", ".join(absent) +
                    ". Keep plausible alternatives open and repeat the same test on each.")
    if envelope is None:
        gaps.append("No candidate model supplied.")
    elif any(row["gaps"] for row in envelope["samples"]):
        gaps.append("Some sweep cases have gaps. Check individual samples.")
    return dict(schema=SCHEMA, request=request, mechanism=kind, matches=matches, envelope=envelope,
                comparable=sum(not row["outside"] for row in hits),
                **({"guidance_only": guidance_only(hits)} if kind == "elevator" else {}),
                family_coverage=coverage, family_examples=examples,
                rigging={tag: row for tag, row in examples.items() if tag in RIGGING},
                tests=[envelopes.TESTS[kind]], gaps=gaps,
                caution="Similarity to nominal tasks only. Rates are not minimum checks. "
                        "Season specifications and calculated samples do not establish robot performance.")
