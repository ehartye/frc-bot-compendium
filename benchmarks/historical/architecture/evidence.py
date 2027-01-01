"""Season-filtered evidence and workbench access. No shared index or project."""
from collections import Counter
from contextlib import closing
from pathlib import Path
import json
import re
import sqlite3
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import archetypes
import design_fit
import discovery

SEARCH = """
Earlier robot keyword examples (grade and first fact where available, relevance only, settings are not measured performance). Optional command after input and output paths: search JOB free words (JOB acquire/retain/transfer/position/deliver/endgame/drive)."""
BENCH = """
Whole-robot analogs for primary piece, prior grade A-C bands where known. Counts describe documentation only. Piece checks show conflicts outside 10% numeric tolerance or text mismatch. Unknowns need tests.
Additional commands after paths:
pack TYPE TYPE ... (co-installation, use exact type tags or job verbs)
size KIND TASK free_rpm stall_nm motors reduction efficiency DETAILS (plain numbers, optional comma-separated reduction sweep, SI)
KIND TASK / DETAILS: climber loadKg / radius travel; elevator payloadKg / radius carriageKg travel; arm payloadKg / length armKg; drive massKg / radius friction; intake diameterMm approachMps / radius gapMm loadNm; shooter distance rise massKg / radius angleDeg transferFraction inertiaKgM2; turret (no task) / inertiaKgM2 sweepDeg latencyS.
Run at least one size calculation this game, e.g. size drive 55 5600 3 4 6,8 0.8 0.05 1.1 . Use own assumptions. Treat as idealized bounds."""
LESSONS = """
Lessons from earlier team decisions and failure annotations (risk tags need not indicate actual failures). Optional: lesson free words. Consider when each lesson fails to transfer."""


def clean(value, before):
    if re.search(r"https?://|www\.|rapid react|charged up|crescendo|reefscape|rebuilt", value, re.I):
        return False
    return all(int(y) < before for y in re.findall(r"\b20[12]\d\b", value))


def search(db, scope, job, words):
    rows = list(discovery.find(db, kind="mechanism", function=job, text=words, limit=9999))
    counts = Counter(tag for e in rows for tag in e["type_ids"])
    more = scope["arm"] in "CD"
    results = [job + (" top tags (#hits) " + str(counts.most_common(5)) if more else "")]
    seen = set()
    for e in rows:
        assert e["season"] < scope["before"]
        tags = ",".join(sorted(e["type_ids"])) or e["type"]
        grade = e["engineering"].get("evidence", {}).get("grade", "?")
        line = f"{e['id']} {tags} {grade} " + next(iter(e["facts"]), e["name"])
        if tags in seen or not clean(line, scope["before"]):
            continue
        seen.add(tags)
        if more and e["pieces"]:
            p = e["pieces"][0]
            physical = p.get("physical", {})
            known = {k + "_mm": v for k, v in physical.get("dimensions_mm", {}).items()}
            known.update({k: p[k] for k in ("mass_kg", "compliance") if k in p})
            known.update(physical)
            comparisons = design_fit.compare(scope["piece"], {}, known)
            conflict = [k for k, v in comparisons.items() if not v.get("within", v["score"])]
            line += f" (piece1 conflict={','.join(conflict) or '-'} unknown={','.join(sorted(scope['piece'].keys()-comparisons.keys())) or '-'})"
        results.append(line)
        if len(seen) >= 3:
            break
    return "\n".join(results) if seen else job + " no suitable hits"


def lessons(db, scope, words):
    out = []
    for kind in ("decision", "mechanism"):
        n = 0
        for e in discovery.find(db, kind=kind, text=words, limit=9999):
            assert e["season"] < scope["before"]
            if kind == "decision":
                lesson = e["claims"][0]["text"]
            else:
                risks = e["engineering"].get("failures", [])
                if not risks:
                    continue
                risk = risks[0]
                lesson = risk["id"] + " " + e["facts"][risk["facts"][0]]
            line = f"{e['id']} {lesson}"
            if clean(line, scope["before"]):
                out.append(line)
                n += 1
                if n == 3:
                    break
    return "\n".join(out) or "No suitable lessons"


def families(scope, tags=()):
    request = dict(schema=archetypes.SCHEMA, before=scope["before"], piece=scope["piece"], limit=3)
    if tags:
        request["proposals"] = [dict(id="candidate", mechanisms=list(tags))]
    result = archetypes.report(request)
    if tags:
        check = result["proposal_checks"][0]
        del check["supporting_robots"]
        return json.dumps(check, sort_keys=True)
    lines = [f"Primary {scope['piece']}. " + " ".join(result["gaps"])]
    for f in result["families"]:
        assert max(f["seasons"]) < scope["before"]
        bands = [f"{k}={v['min']}-{v['max']}{v['unit']} n={v['count']}"
                 for k, v in f["metric_bands"].items()]
        lines.append(f"{f['label']} n={f['robot_count']} e.g. {f['exemplars'][0]['id']} " + " ".join(bands))
    return "\n".join(lines)


def assistance(scope, jobs):
    arm = scope["arm"]
    if arm == "A":
        return ""
    with closing(sqlite3.connect(":memory:")) as db:
        discovery.populate(db, before=scope["before"])
        texts = [job["task"] + " " + job["piece"] for job in jobs]
        parts = [SEARCH] + [search(db, scope, job["job"], words) for job, words in zip(jobs, texts, strict=True)]
        if arm in "CD":
            parts.extend([BENCH, families(scope)])
        if arm == "D":
            parts.extend([LESSONS, lessons(db, scope, " ".join(texts))])
        return "\n".join(parts)


def query(scope, args):
    verb, *terms = args
    arm = scope.get("arm")
    if arm in ("C", "D"):
        if verb == "size":
            return subprocess.check_output(["node", HERE / "size.mjs", *terms], text=True).strip()
        if verb == "pack" and terms:
            return families(scope, terms)
    if arm in ("B", "C", "D"):
        with closing(sqlite3.connect(":memory:")) as db:
            discovery.populate(db, before=scope["before"])
            if verb == "search" and len(terms) > 1:
                return search(db, scope, terms[0], " ".join(terms[1:]))
            if verb == "lesson" and terms and arm == "D":
                return lessons(db, scope, " ".join(terms))
    raise ValueError("Unknown or unavailable command")
