"""Whole-robot historical archetype clustering and co-packaging check (no index or network)."""
from collections import Counter, defaultdict
import math
import re
from urllib.parse import urlparse

import compendium
import motion

SCHEMA = "archetype-search/v1"
REQUEST_KEYS = {"schema", "before", "grades", "limit", "piece", "tolerances", "conditions", "knees", "proposals"}
PIECE_TEXT_KEYS = {"shape", "compliance", "material"}
PIECE_NUMERIC_KEYS = {"diameter_mm", "outer_diameter_mm", "inner_diameter_mm", "length_mm", "width_mm", "height_mm", "thickness_mm", "mass_kg"}
KNEE_KEYS = {"drive_m_s", "throughput_per_s", "intake_s_per_piece", "unload_s_per_piece", "hopper_capacity", "climb_s", "lift_m", "max_height_m", "mass_kg"}
PROPOSAL_KEYS = {"id", "mechanisms", "patterns", "targets"}
GRADE_BONUS = {"A": 1.0, "B": 0.8, "C": 0.6, "D": 0.3, "E": 0.1}
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MASS_TO_KG = {"kg": 1.0, "lb": 0.45359237, "lbs": 0.45359237}
SPEED_TO_MS = {"m/s": 1.0, "ft/s": 0.3048}
TIME_TO_S = {"s": 1.0, "ms": 0.001}
METRIC_UNITS = {"mass_kg": "kg", "hopper_capacity": "pieces", "drive_m_s": "m/s", "drive_spec_m_s": "m/s",
                "throughput_per_s": "pieces/s", "transfer_s": "s", "climb_s": "s", "lift_m": "m", "cad_z_m": "m"}
TARGET_SPECS = {"drive_m_s": (">=", 0.95, "m/s"), "throughput_per_s": (">=", 0.90, "pieces/s"), "hopper_capacity": (">=", 0.90, "pieces"),
                "climb_s": ("<=", 1.10, "s"), "mass_kg": ("<=", 1.05, "kg"), "lift_m": (">=", 0.95, "m")}
HIGHER_BETTER = {"drive_m_s", "throughput_per_s", "hopper_capacity", "lift_m", "max_height_m"}
LOWER_BETTER = {"climb_s", "mass_kg", "intake_s_per_piece", "unload_s_per_piece"}
SLOT_LABELS = {"dual-intake": "dual intake", "roller-intake": "roller intake", "gripper-intake": "gripper intake", "passive-or-station": "passive or station intake",
               "bulk-hopper": "bulk hopper", "serial-path": "serial path", "direct-hold": "direct hold", "turret-launcher": "turret launcher",
               "fixed-or-hood-launcher": "fixed or hood launcher", "elevator-placer": "elevator placer", "arm-linkage-placer": "arm or linkage placer",
               "low-dump-or-push": "low dump or push", "multi-stage-climb": "multi-stage climb", "winch-or-hook-climb": "winch or hook climb", "no-climb-or-park": "no climb or park"}
DIRECT_METRICS = {"robot-weight": ("mass_kg", MASS_TO_KG, {}), "drive-speed": ("drive_m_s", SPEED_TO_MS, {}),
                  "free-speed": ("drive_spec_m_s", SPEED_TO_MS, {"spec_only": True}), "drive-gear-spec": ("drive_spec_m_s", SPEED_TO_MS, {"spec_only": True}),
                  "shot-rate": ("throughput_per_s", {"balls/s": 1.0, "pieces/s": 1.0}, {}), "shot-rate-max": ("throughput_per_s", {"balls/s": 1.0, "pieces/s": 1.0}, {}),
                  "playback-transfer-time": ("transfer_s", TIME_TO_S, {}), "climb-time": ("climb_s", TIME_TO_S, {}), "climb-time-min": ("climb_s", TIME_TO_S, {}),
                  "climb-time-max": ("climb_s", TIME_TO_S, {}), "lift-travel": ("lift_m", motion.LENGTH, {}), "cad-z": ("cad_z_m", motion.LENGTH, {"cad_component_only": True})}


def _pos_num(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a finite positive number")
    return float(value)


def _slug_list(name, value, max_len=None):
    if not isinstance(value, list) or (max_len is not None and len(value) > max_len):
        raise ValueError(f"invalid {name}")
    if any(not isinstance(x, str) or not SLUG_RE.fullmatch(x) for x in value):
        raise ValueError(f"invalid slug in {name}")
    return list(value)


def _num_map(name, raw, allowed):
    if not isinstance(raw, dict) or raw.keys() - allowed:
        raise ValueError(f"{name} contains invalid keys")
    return {k: _pos_num(f"{name}.{k}", v) for k, v in raw.items()}


def _http_urls(robot, src_ids):
    sources, urls = robot.get("sources", {}), set()
    for sid in src_ids:
        url = sources.get(sid, {}).get("url")
        if isinstance(url, str) and (p := urlparse(url)).scheme in ("http", "https") and p.netloc and not p.username and not p.password:
            urls.add(url)
    return sorted(urls)


def validate(raw):
    if not isinstance(raw, dict) or raw.get("schema") != SCHEMA or raw.keys() - REQUEST_KEYS:
        raise ValueError(f"expected {SCHEMA} request with allowed keys {sorted(REQUEST_KEYS)}")
    before = raw.get("before")
    if isinstance(before, bool) or type(before) is not int or not 1000 <= before <= 9999:
        raise ValueError("before must be an integer year in 1000..9999")
    grades = raw.get("grades", ["A", "B", "C"])
    if not isinstance(grades, list) or not grades or any(not isinstance(g, str) or len(g) != 1 or g not in "ABCDE" for g in grades):
        raise ValueError("grades must be a nonempty list of A-E")
    limit = raw.get("limit", 5)
    if isinstance(limit, bool) or type(limit) is not int or not 1 <= limit <= 12:
        raise ValueError("limit must be an integer in 1..12")
    piece = raw.get("piece")
    if not isinstance(piece, dict) or not piece or piece.keys() - PIECE_TEXT_KEYS - PIECE_NUMERIC_KEYS:
        raise ValueError("piece must be a nonempty dict with valid keys")
    for k in PIECE_TEXT_KEYS & piece.keys():
        if not isinstance(piece[k], str) or not piece[k].strip():
            raise ValueError(f"piece.{k} must be nonblank text")
    norm_piece = {k: (v.strip() if k in PIECE_TEXT_KEYS else _pos_num(f"piece.{k}", v)) for k, v in piece.items()}
    norm = {"schema": SCHEMA, "before": before, "grades": list(grades), "limit": limit, "piece": norm_piece}
    if "tolerances" in raw: norm["tolerances"] = _num_map("tolerances", raw["tolerances"], PIECE_NUMERIC_KEYS & norm_piece.keys())
    if "conditions" in raw: norm["conditions"] = _slug_list("conditions", raw["conditions"], max_len=16)
    if "knees" in raw: norm["knees"] = _num_map("knees", raw["knees"], KNEE_KEYS)
    if "proposals" in raw:
        props = raw["proposals"]
        if not isinstance(props, list) or len(props) > 10: raise ValueError("proposals must be a list of at most 10 items")
        seen_ids, norm_props = set(), []
        for idx, p in enumerate(props):
            if not isinstance(p, dict) or p.keys() - PROPOSAL_KEYS: raise ValueError(f"proposals[{idx}] has invalid keys")
            pid = p.get("id")
            if not isinstance(pid, str) or not pid.strip() or pid.strip() in seen_ids:
                raise ValueError(f"proposals[{idx}].id must be a unique nonblank string")
            pid = pid.strip(); seen_ids.add(pid); entry = {"id": pid}
            if "mechanisms" in p: entry["mechanisms"] = _slug_list(f"proposals[{idx}].mechanisms", p["mechanisms"])
            if "patterns" in p: entry["patterns"] = _slug_list(f"proposals[{idx}].patterns", p["patterns"])
            if "targets" in p: entry["targets"] = _num_map(f"proposals[{idx}].targets", p["targets"], KNEE_KEYS)
            if not (entry.get("mechanisms") or entry.get("patterns") or entry.get("targets")):
                raise ValueError(f"proposals[{idx}] must specify mechanisms, patterns, or targets")
            norm_props.append(entry)
        norm["proposals"] = norm_props
    return norm


def _extract_metrics(robot, grades):
    grade_set, metrics = set(grades), defaultdict(list)
    for fn in robot.get("functions", []):
        eng = fn.get("engineering", {})
        if eng.get("evidence", {}).get("grade") not in grade_set: continue
        facts = fn.get("facts", [])
        for m in eng.get("metrics", []):
            mid, fidx = m.get("id"), m.get("fact")
            if not isinstance(fidx, int) or not 0 <= fidx < len(facts): continue
            fact = facts[fidx]
            urls, val, unit = _http_urls(robot, fact.get("src", [])), fact.get("value"), fact.get("unit")
            if not urls or isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val <= 0: continue
            if mid == "hopper-capacity": metrics["hopper_capacity"].append({"value": float(val), "sources": urls})
            elif mid == "playback-shot-gap" and unit in TIME_TO_S:
                metrics["throughput_per_s"].append({"value": 1.0 / (float(val) * TIME_TO_S[unit]), "sources": urls, "source_metric": "playback-shot-gap"})
            elif mid in DIRECT_METRICS and unit in DIRECT_METRICS[mid][1]:
                out_key, table, flags = DIRECT_METRICS[mid]
                metrics[out_key].append({"value": float(val) * table[unit], "sources": urls, **flags})
    return dict(metrics)


def _signature(robot, metrics):
    all_t, acq_t, end_t, pats, conds = set(), set(), set(), set(), set()
    for fn in robot.get("functions", []):
        does, types = set(fn.get("does", [])), {t["id"] for t in fn.get("design_types", [])}
        all_t |= types
        if "acquire" in does: acq_t |= types
        if "endgame" in does: end_t |= types
        eng = fn.get("engineering", {})
        pats |= {p["id"] for p in eng.get("patterns", [])}
        conds |= {c["id"] for c in eng.get("conditions", [])}
    hopper_vals = [e["value"] for e in metrics.get("hopper_capacity", [])]
    acq = ("dual-intake" if "double-intake" in pats else "roller-intake" if "roller-contact" in acq_t
           else "gripper-intake" if acq_t & {"jaw-gripper", "vacuum-gripper", "hook-and-loop-gripper"} else "passive-or-station")
    sto = ("bulk-hopper" if (all_t & {"roller-hopper-floor", "rotary-agitator"}) or "bulk-storage" in conds or any(v >= 3 for v in hopper_vals)
           else "serial-path" if (all_t & {"rotary-indexer", "belt-conveyor", "gravity-chute"}) or "parallel-paths" in pats else "direct-hold")
    dlv = ("turret-launcher" if "rotary-turret" in all_t and (all_t & {"flywheel-launcher", "catapult"})
           else "fixed-or-hood-launcher" if all_t & {"flywheel-launcher", "catapult", "adjustable-hood"}
           else "elevator-placer" if all_t & {"guided-elevator", "cascade-elevator", "continuous-elevator"}
           else "arm-linkage-placer" if all_t & {"pivoting-arm", "articulated-arm", "four-bar-linkage"} else "low-dump-or-push")
    end = ("multi-stage-climb" if end_t & {"telescoping-slide", "climbing-stilt", "guided-elevator", "cascade-elevator", "continuous-elevator"}
           else "winch-or-hook-climb" if end_t & {"winch", "hook-engagement"} else "no-climb-or-park")
    sig = {"acquire": acq, "storage": sto, "deliver": dlv, "endgame": end}
    return sig, f"{acq}+{sto}+{dlv}+{end}", ", ".join(SLOT_LABELS[v] for v in sig.values()).capitalize()


def _piece_score(piece_req, tolerances, piece):
    phys = piece.get("physical", {})
    known = {f"{k}_mm": v for k, v in phys.get("dimensions_mm", {}).items()} | {k: phys[k] for k in ("shape", "material") if k in phys}
    if "compliance" in piece: known["compliance"] = piece["compliance"]
    if (mass := piece.get("mass_range_kg", piece.get("mass_kg"))) is not None: known["mass_kg"] = mass
    total = 0.0
    for key, target in piece_req.items():
        if key not in known: continue
        actual = known[key]
        if key in PIECE_TEXT_KEYS: total += float(isinstance(actual, str) and actual.strip().casefold() == target.casefold())
        else:
            tol = tolerances.get(key, max(0.1 * abs(target), 0.01))
            if isinstance(actual, list) and len(actual) == 2: total += 0.5 / (1.0 + abs(max(actual[0], min(actual[1], target)) - target) / tol)
            elif isinstance(actual, (int, float)) and not isinstance(actual, bool): total += 1.0 / (1.0 + abs(actual - target) / tol)
    return total / len(piece_req)


def _robot_record(robot, season, req, grades):
    metrics = _extract_metrics(robot, grades)
    sig, fid, label = _signature(robot, metrics)
    all_t, all_f, pats, cp, fails, urls, h_ids, g_bonus = set(), set(), set(), set(), set(), set(), set(), 0.0
    for fn in robot.get("functions", []):
        all_f.update(fn.get("does", [])); all_t.update(t["id"] for t in fn.get("design_types", [])); h_ids.update(fn.get("pieces", []))
        eng = fn.get("engineering", {})
        pats.update(p["id"] for p in eng.get("patterns", []))
        cp.update(x["id"] for k in ("conditions", "problems") for x in eng.get(k, []))
        fails.update(f["id"] for f in eng.get("failures", []))
        if (g := eng.get("evidence", {}).get("grade")) in grades: g_bonus = max(g_bonus, GRADE_BONUS[g])
        for fact in fn.get("facts", []): urls.update(_http_urls(robot, fact.get("src", [])))
    for entries in metrics.values():
        for e in entries: urls.update(e["sources"])
    pmap = {p["id"]: p for p in season.get("pieces", [])}
    handled = [pmap[pid] for pid in h_ids if pid in pmap]
    tols, rshape = req.get("tolerances", {}), req["piece"].get("shape")
    exact = [p for p in handled if rshape and p.get("physical", {}).get("shape", "").casefold() == rshape.casefold()]
    tradeoffs = {b: [{"text": x["text"], "basis": x.get("basis", "unknown"), "sources": u}
                     for x in robot.get("story", {}).get(b, []) if x.get("text") and (u := _http_urls(robot, x.get("src", [])))]
                 for b in ("bet", "gave_up", "fallback")}
    rconds = set(req.get("conditions", []))
    return {
        "id": robot["id"], "season": robot["season"], "opr_rank": robot.get("results", {}).get("opr_rank"),
        "signature": sig, "family_id": fid, "label": label, "metrics": metrics, "all_types": all_t,
        "all_functions": all_f, "all_patterns": pats, "failures": fails, "sources": sorted(urls), "tradeoffs": tradeoffs,
        "exact_piece_score": max((_piece_score(req["piece"], tols, p) for p in exact), default=None),
        "any_piece_score": max((_piece_score(req["piece"], tols, p) for p in handled), default=None),
        "cond_overlap": (len(rconds & cp) / len(rconds)) if rconds else 0.0, "grade_bonus": g_bonus,
    }


def archive_tags(robots, seasons):
    """Public projection for type-only proposals, independent of piece and grade filters."""
    for robot in robots:
        row = _robot_record(robot, seasons[robot["season"]], {"piece": {"shape": "unspecified"}}, set("ABC"))
        yield dict(id=row["id"], season=row["season"], tags=sorted(row["all_types"] | row["all_functions"]),
                   family=row["label"], sources=row["sources"][:2])


def _flags(entries):
    extra = {f: True for f in ("spec_only", "cad_component_only") if any(e.get(f) for e in entries)}
    if srcs := sorted({e["source_metric"] for e in entries if e.get("source_metric")}):
        extra["source_metric"] = srcs[0] if len(srcs) == 1 else srcs
    return extra


def _metric_bands(members):
    grouped = defaultdict(list)
    for rec in members:
        for key, entries in rec["metrics"].items(): grouped[key].extend(entries)
    return {key: {"min": round(min(v), 4), "max": round(max(v), 4), "count": len(v), "unit": METRIC_UNITS[key],
                  "sources": sorted({u for e in entries for u in e["sources"]}), **_flags(entries)}
            for key, entries in sorted(grouped.items()) if (v := [e["value"] for e in entries])}


def _knee_comparisons(knees, bands):
    if not knees: return {}
    eff, derived = dict(knees), {}
    if "unload_s_per_piece" in knees and "throughput_per_s" not in knees:
        eff["throughput_per_s"], derived["throughput_per_s"] = 1.0 / knees["unload_s_per_piece"], "unload_s_per_piece"
    out = {}
    for key, target in sorted(eff.items()):
        band = bands.get(key)
        if not band or key == "max_height_m": status = "unknown_in_family"
        elif key in HIGHER_BETTER: status = "more_demanding_than_band" if target > band["max"] else ("less_demanding_than_band" if target < band["min"] else "within_band")
        elif key in LOWER_BETTER: status = "more_demanding_than_band" if target < band["min"] else ("less_demanding_than_band" if target > band["max"] else "within_band")
        else: status = "unknown_in_family"
        out[key] = {"target": round(target, 4), "status": status, **({"derived_from": derived[key]} if key in derived else {})}
    return out


def _exemplar_metrics(metrics):
    out = {}
    for key, entries in sorted(metrics.items()):
        vals = [e["value"] for e in entries]
        val = max(vals) if key in HIGHER_BETTER else (min(vals) if key in LOWER_BETTER else vals[0])
        out[key] = {"value": round(val, 4), "unit": METRIC_UNITS[key], **_flags(entries)}
    return out


def _check_proposal(prop, records, before):
    req_m, req_p, req_t = set(prop.get("mechanisms", [])), set(prop.get("patterns", [])), dict(prop.get("targets", {}))
    if "unload_s_per_piece" in req_t and "throughput_per_s" not in req_t:
        req_t["throughput_per_s"] = 1.0 / req_t.pop("unload_s_per_piece")
    has_m = lambda r, m: m in r["all_types"] or m in r["all_functions"]
    has_p = lambda r, p: p in r["all_patterns"] or p in r["signature"].values()
    matches = [r for r in records if all(has_m(r, m) for m in req_m) and all(has_p(r, p) for p in req_p)]
    sup = lambda pool: [{"id": r["id"], "season": r["season"], "sources": r["sources"]} for r in pool[:5] if r["sources"]]
    if (req_m or req_p) and not matches:
        unseen = sorted(m for m in req_m if not any(has_m(r, m) for r in records)) + sorted(p for p in req_p if not any(has_p(r, p) for r in records))
        status = "insufficient_historical_metrics" if unseen else "split_across_robots"
        warn = (f"Never observed before {before}: {', '.join(unseen)}." if unseen
                else f"Every requested mechanism/pattern appeared before {before}, but never co-installed on a single robot.")
        test = (f"Prototype and bench-test unseen elements ({', '.join(unseen)}) independently." if unseen
                else "Build a packaging mockup verifying volume, mass, and power co-existence of all requested mechanisms.")
        contrib = [r for r in records if any(has_m(r, m) for m in req_m) or any(has_p(r, p) for r in req_p)]
        return {"id": prop["id"], "co_packaging_status": status, "single_robot_mechanism_matches": 0, "warnings": [warn],
                "supporting_robots": sup(contrib), "missing_metrics": sorted(req_t), "recommended_tests": [test]}
    if not req_t:
        return {"id": prop["id"], "co_packaging_status": "supported_single_robot", "single_robot_mechanism_matches": len(matches),
                "warnings": [], "supporting_robots": sup(matches), "missing_metrics": [],
                "recommended_tests": ["Validate target performance metrics on the integrated prototype."]}
    present, missing, exceeded, sat_by, warnings = [], [], [], {}, []
    for key, target in sorted(req_t.items()):
        vals = [(r, e["value"]) for r in matches for e in r["metrics"].get(key, [])] if key in TARGET_SPECS else []
        if not vals: missing.append(key); continue
        present.append(key)
        op, factor, unit = TARGET_SPECS[key]
        passing = {r["id"] for r, v in vals if (v >= factor * target if op == ">=" else v <= factor * target)}
        sat_by[key] = passing
        if not passing:
            best = max(v for _, v in vals) if op == ">=" else min(v for _, v in vals)
            exceeded.append(key)
            warnings.append(f"Target {key}={target:g} {unit} exceeds historical band on matching robots (best {best:.3g} {unit}).")
    single_all = set.intersection(*(sat_by[k] for k in present)) if present and not exceeded else set()
    if exceeded:
        status, tests, pool = "exceeds_historical_band", [f"Run a dedicated load/cycle test for {', '.join(exceeded)} before committing."], matches
    elif missing:
        status = "split_across_robots" if len(present) >= 2 and not single_all else "insufficient_historical_metrics"
        if status == "split_across_robots": warnings.append("Present target metrics were met individually on different robots, never on one single robot.")
        warnings.append(f"Missing historical metrics on matching robots: {', '.join(missing)}.")
        tests, pool = [f"Measure {', '.join(missing)} on a bench rig or prototype before finalizing targets."], [r for r in matches if r["id"] in single_all] or matches
    elif single_all:
        status, tests, pool = "supported_single_robot", ["Confirm target repeatability under match-like defense and battery sag."], [r for r in matches if r["id"] in single_all]
    else:
        status = "split_across_robots"
        warnings.append(f"Every requested target was met individually before {before}, but never co-achieved on a single matching robot.")
        tests = ["Run an integrated mass, packaging, and cycle-time test combining all targets at once."]
        pool = [r for r in matches if r["id"] in set().union(*sat_by.values())]
    return {"id": prop["id"], "co_packaging_status": status, "single_robot_mechanism_matches": len(matches),
            "warnings": warnings, "supporting_robots": sup(pool), "missing_metrics": sorted(missing), "recommended_tests": tests}


def report(raw_request):
    req = validate(raw_request)
    before, grades, limit = req["before"], req["grades"], req["limit"]
    seasons = {y: s for y, s in compendium.seasons().items() if y < before}
    records = [_robot_record(r, seasons[r["season"]], req, grades)
               for r in compendium.robots().values() if r["season"] < before and r["season"] in seasons]
    req_shape = req["piece"].get("shape")
    exact_robots = [r for r in records if r["exact_piece_score"] is not None]
    gaps = []
    if not records:
        matching, shape_matched, fallback_used = [], False, False
        gaps.append(f"No robots found in the corpus before {before}.")
    elif req_shape and exact_robots:
        matching, shape_matched, fallback_used = exact_robots, True, False
    elif req_shape:
        matching, shape_matched, fallback_used = [r for r in records if r["any_piece_score"] is not None], False, True
        gaps.append(f"exact_shape_matches: 0 for '{req_shape}' before {before}; fell back to dimensional/mass/compliance similarity")
    else:
        matching, shape_matched, fallback_used = [r for r in records if r["any_piece_score"] is not None], False, False
    for r in matching:
        r["score"] = 0.65 * (r["exact_piece_score"] if shape_matched else r["any_piece_score"]) + 0.20 * r["cond_overlap"] + 0.15 * r["grade_bonus"]
    groups = defaultdict(list)
    for r in matching: groups[r["family_id"]].append(r)
    top_keys = lambda items: [k for k, _ in sorted(Counter(items).items(), key=lambda kv: (-kv[1], kv[0]))[:8]]
    families = []
    for fid, members in groups.items():
        ordered = sorted(members, key=lambda r: (-r["score"], r["opr_rank"] if isinstance(r["opr_rank"], int) else 999, r["id"]))
        bands = _metric_bands(members)
        families.append({
            "family_id": fid, "label": members[0]["label"], "signature": members[0]["signature"], "shape_matched": shape_matched,
            "robot_count": len(members), "seasons": sorted({r["season"] for r in members}), "score": round(ordered[0]["score"], 4),
            "common_mechanisms": top_keys(m for r in members for m in r["all_types"]),
            "common_patterns": top_keys(p for r in members for p in r["all_patterns"]),
            "reported_failures": top_keys(f for r in members for f in r["failures"]),
            "metric_bands": bands, "knee_comparisons": _knee_comparisons(req.get("knees"), bands),
            "exemplars": [{"id": r["id"], "season": r["season"], "opr_rank": r["opr_rank"], "mechanisms": sorted(r["all_types"]),
                           "patterns": sorted(r["all_patterns"]), "metrics": _exemplar_metrics(r["metrics"]),
                           "tradeoffs": r["tradeoffs"], "sources": r["sources"]} for r in ordered[:3]],
        })
    families = sorted(families, key=lambda f: (-f["score"], -f["robot_count"], f["family_id"]))[:limit]
    if matching and all(not f["metric_bands"] for f in families):
        gaps.append(f"Sparse verified metrics for grades {''.join(grades)} across matched archetype families.")
    checks = [_check_proposal(p, records, before) for p in req.get("proposals", [])]
    tests = ["Build a representative mock game piece matching target mass, compliance, and dimensions before testing acquisition.",
             "Measure real chassis speed under load, piece throughput over a sustained burst, and climb duration with battery sag."]
    if fallback_used: tests.append(f"Because no exact '{req_shape}' precedent exists before {before}, run a first-principles intake and retention bench test early.")
    if any(p["co_packaging_status"] in ("split_across_robots", "exceeds_historical_band") for p in checks):
        tests.append("Validate co-packaging volume, mass budget, and cycle interference in a single integrated mockup.")
    return {"schema": SCHEMA, "request": req, "corpus": {"robots_considered": len(records), "matching_robots": len(matching),
            "seasons_matched": sorted({r["season"] for r in matching}), "exact_shape_matches": len(exact_robots),
            "shape_fallback_used": fallback_used}, "families": families, "proposal_checks": checks, "gaps": gaps, "tests": tests}
