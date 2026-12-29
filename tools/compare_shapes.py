"""Controlled study with original roller sketches, never authoritative CAD."""
from contextlib import closing
import json
import math
import sqlite3
from statistics import mean
import time

import discovery
import similarity as shape

# Original illustrative cylinders, in inches, arranged in one straight line.
# Span, diameters, zero-based fact references for the roller concept only.
# Guessed dimensions, counts and spacing are deliberate, never robot measurements.
SKETCHES = {
    "2022-254/dual-intakes": (28, [3, 1], [0, 1]),
    "2022-5940/intakes": (30.5, [3, 2], [1]),
    "2024-1690/intake": (16, [1]*6, [2]),
    "2026-1768/4-bar-intake": (23, [2, 2], [0]),
    "2026-2481/intake": (25, [3], [0]),
    "2026-6800/intake": (25.5, [2, 1], [0, 1]),
    "2022-118/feeder": (3, [2], [0]),
    "2022-254/serializer": (2, [6, 6, 1], [0]),
    "2026-1768/roller-floor": (21, [2, 2, 2], [0]),
    "2026-27/roller-floor-and-indexer": (19, [1]*5, [1]),
    "2026-6800/indexer": (20, [2, 1.25], [0]),
    "2026-9470/hopper-floor": (24, [1.5]*3, [0]),
    "2022-254/shooter": (2, [9]+[1.75]*5, [0, 1]),
    "2022-5940/dual-flywheel-launcher": (2, [4, 2, 2], [0, 1]),
    "2022-6328/shooter": (2, [6, 2, 2, 2], [0, 1]),
    "2026-27/shooter": (18, [3, 1, 1], [0, 1]),
    "2026-6800/feeder-and-shooter": (22, [4, 2], [0, 1]),
    "2026-9470/drum-shooter": (24, [3, 1, 1], [0, 1]),
}
HELD_OUT = [(30, 25), (65, 40)]


def rollers(span, diameters):
    y = 0
    for diameter in diameters:
        radius = diameter/2
        y += radius
        for i in range(24):
            a, b = i*math.pi/12, (i+1)*math.pi/12
            p, q, r, s = [(x*25.4, (y+radius*math.cos(t))*25.4, radius*math.sin(t)*25.4)
                          for x, t in [(0, a), (0, b), (span, a), (span, b)]]
            yield p, q, r
            yield q, s, r
            yield (0, y*25.4, 0), q, p
            yield (span*25.4, y*25.4, 0), r, s
        y += radius + .5


def build(examples):
    records, meshes = [], {}
    for key, (span, diameters, refs) in SKETCHES.items():
        facts = [c for c in examples[key]["claims"] if c["part"] == "fact"]
        mesh = list(rollers(span, diameters))
        meshes[key] = mesh
        records.append(dict(id=key, source=dict(concept=[facts[i] for i in refs],
                                               synthetic_inches=[span, diameters]),
                            geometry=[shape.geometry(mesh)],
                            visual=[shape.visual(shape.render(mesh, view)) for view in shape.VIEWS]))
    return records, meshes


def evaluate(db):
    discovery.populate(db)
    examples = {e["id"]: e for e in discovery.find(db, limit=100000) if e["id"] in SKETCHES}
    start = time.perf_counter()
    records, meshes = build(examples)
    cost = dict(index_seconds=time.perf_counter()-start, index_bytes=len(json.dumps(records).encode()))
    start = time.perf_counter()
    results, duplicates = [], []
    for query in records:
        key = query["id"]
        e = examples[key]
        gallery = []
        for item in records:
            if examples[item["id"]]["team"] == e["team"]:
                continue
            if item["geometry"] == query["geometry"]:
                duplicates.append([key, item["id"]])
                continue
            gallery.append(item)
        ids = {r["id"] for r in gallery}
        relevant = {k for k in ids if examples[k]["functions"][0] == e["functions"][0]}
        text = [r["id"] for r in discovery.find(db, text=e["name"], limit=100000) if r["id"] in ids]
        rankings = {"bm25": text, "geometry": [r["id"] for r in shape.rank(gallery, query, "geometry")]}
        for view in HELD_OUT:
            descriptor = shape.visual(shape.render(meshes[key], view))
            rankings[str(view)] = [r["id"] for r in shape.rank(gallery, {"visual": [descriptor]}, "visual")]
        for method, hits in rankings.items():
            results.append(dict(query=key, method=method, relevant=sorted(relevant), top=hits[:5],
                                p5=len(set(hits[:5]) & relevant)/5,
                                false_matches=[k for k in hits[:5] if k not in relevant]))
    cost["evaluation_seconds"] = time.perf_counter()-start
    return dict(cost=cost, exact_geometry_exclusions=duplicates, teams=len({e["team"] for e in examples.values()}),
                precision_at_5={method: mean(r["p5"] for r in results if r["method"] == method)
                                for method in rankings}, results=results)


if __name__ == "__main__":
    with closing(sqlite3.connect(":memory:")) as db:
        print(json.dumps(evaluate(db), indent=2))
