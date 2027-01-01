"""Scan the public grid and hidden fixtures before reviewers see the packets."""
from collections import Counter
import json
from statistics import fmean

from model import BANDS, build, designs, evaluate, reference
from packets import HERE, report


def scan():
    profiles = {}
    for case in report()["cases"]:
        profile = json.dumps(case["task"], sort_keys=True)
        profiles.setdefault(profile, []).append(case)
    out = {}
    pooled = Counter()
    passes = Counter()
    for group in profiles.values():
        case = group[0]
        key = build(case)
        best = reference(key)
        midpoint = dict(key, scenarios=[[fmean(interval) for interval in band] for band in BANDS])
        naive = reference(midpoint)["design"]
        value, screens = evaluate(key, naive)
        feasible = 0
        for d in designs(key):
            u, runs = evaluate(key, d)
            policy = (d["motor"], d["count"], key["radii"].index(d["radius"]), d["pct"], d["aux"])
            okay = all(not s["failures"] for s in runs)
            feasible += okay
            pooled[policy] += u / best["utility"] / len(profiles)
            passes[policy] += okay
        out[case["id"]] = dict(cases=[c["id"] for c in group], reference=best,
                               feasible=feasible, midpoint=naive, midpointScore=value/best["utility"],
                               midpointPass=all(not s["failures"] for s in screens))
    return dict(profiles=out, bestFixedMean=pooled.most_common(1)[0], mostFixedPass=passes.most_common(1)[0])


if __name__ == "__main__":
    (HERE / "reference.json").write_bytes((json.dumps(scan(), indent=2) + "\n").encode())
