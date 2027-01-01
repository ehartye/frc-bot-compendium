"""Score only after all eight submissions are locked."""
from collections import defaultdict
import csv
import hashlib
import json
import random
from statistics import fmean

from model import build, evaluate, reduction, reference
from packets import HERE, PANEL, assignments, report
from validate import parse

# Directly comparable details transcribed from report.cases[].outcome.evidence.
# Radius is half the physical diameter in inches converted to millimetres.
DETAIL = {
    "c01": ("count", 1), "c27": ("radius", 76.2), "c29": ("count", 1),
    "c31": ("count", 2), "c33": ("radius", 50.8), "c37": ("count", 2),
    "c52": ("radius", 50.8), "c55": ("radius", 49.149), "c65": ("ratio", 64.5),
}


def grade(case, row, types, key):
    utility, screens = evaluate(key, row)
    best = reference(key)
    failures = {name for s in screens for name in s["failures"]}
    success = not failures
    confidence = row["confidence"] / 100
    family = types[row["family"] - 1]
    detail = None
    ratio = reduction(key, row)
    if case["id"] in DETAIL:
        field, value = DETAIL[case["id"]]
        proposed = ratio if field == "ratio" else row[field]
        detail = dict(field=field, historical=value, proposed=proposed,
                      relativeDifference=(proposed - value) / value)
    metrics = dict(attainment=utility/best["utility"], utility=utility,
                   passed=int(success), typical=int(not screens[0]["failures"]),
                   reserve=fmean(s["reserve"] if not s["failures"] else 0 for s in screens),
                   economy=fmean(s["economy"] if not s["failures"] else 0 for s in screens),
                   confidence=confidence, confident=int(confidence >= .8),
                   confidentMiss=int(confidence >= .8 and not success),
                   brier=(confidence-success)**2,
                   familyHit=int(family in case["outcome"]["types"]))
    for mode in ("radius", "cost", "mass", "space", "bus", "current", "speed"):
        metrics[mode] = int(mode in failures)
    for i, metric in enumerate(("costUsed", "massUsed", "spaceUsed", "busUsed")):
        metrics[metric] = fmean([*s["resources"], s["total"]][i] / key["limits"][i] for s in screens)
    metrics["worstSpeedFactor"] = min(s["speedFactor"] for s in screens)
    metrics["peakMotorAmps"] = max(s["amps"] for s in screens)
    return dict(job=case["job"], familyName=family, ratio=ratio, screens=screens,
                historicalDetail=detail, metrics=metrics)


def load():
    files = {r: (HERE / "raw" / f"{r}.txt").read_bytes() for r in PANEL}
    if (HERE / "locks.txt").read_text().splitlines() != [
            f"{r} {hashlib.sha256(files[r]).hexdigest()}" for r in PANEL]:
        raise ValueError("Response lock mismatch")
    data = report()
    cases = {c["id"]: c for c in data["cases"]}
    plan = assignments(cases)
    with (HERE / "assignment.csv").open(encoding="utf8") as src:
        if list(csv.reader(src))[1:] != [[r, *item] for r in PANEL for item in plan[r]]:
            raise ValueError("Assignment drift")
    keys = {i: build(c) for i, c in cases.items()}
    if keys != json.loads((HERE / "key.json").read_text()):
        raise ValueError("Key drift")
    parsed = {r: parse(files[r].decode(), [t for t, _, _ in plan[r]]) for r in PANEL}
    rows = []
    for r in PANEL:
        for row, (_, i, arm) in zip(parsed[r], plan[r], strict=True):
            detail = grade(cases[i], row, data["mechanismTypes"], keys[i])
            rows.append(dict(reviewer=r, case=i, arm=arm, **row, **detail))
    return cases, rows


def summarize(cases, rows):
    groups = defaultdict(list)
    for i, case in cases.items():
        groups[json.dumps(case["task"], sort_keys=True)].append(i)
    clusters = [groups[k] for k in sorted(groups)]
    rng = random.Random(3901947)
    draws = []
    for _ in range(10000):
        idx = rng.choices(range(len(clusters)), k=len(clusters))
        draws.append((idx, sum(len(clusters[i]) for i in idx)))
    cells = {a: defaultdict(dict) for a in "ABCD"}
    for row in rows:
        cells[row["arm"]][row["case"]][row["reviewer"]] = row["metrics"]

    def contrast(a, b, metric):
        def mean(arm, i, skip):
            return fmean(m[metric] for r, m in cells[arm][i].items() if r != skip)

        def differences(skip=None):
            return {i: mean(a, i, skip) - mean(b, i, skip) for i in cases}

        d = differences()
        totals = [sum(d[i] for i in group) for group in clusters]
        samples = sorted(sum(totals[i] for i in idx) / n for idx, n in draws)
        return dict(delta=fmean(d.values()), interval=[samples[250], samples[9749]],
                    equalProfile=fmean(s/len(g) for s, g in zip(totals, clusters, strict=True)),
                    higherSameLower=[sum((x > 0)-(x < 0) == sign for x in d.values())
                                     for sign in (1, 0, -1)],
                    omitReviewer={r: fmean(differences(r).values()) for r in PANEL})

    metrics = rows[0]["metrics"].keys()
    return dict(profiles=len(clusters), arms={
        a: {m: fmean(row["metrics"][m] for row in rows if row["arm"] == a)
            for m in metrics} for a in cells}, contrasts={
                pair: {m: contrast(*pair, m) for m in metrics} for pair in ("CB", "DC", "BA")})


if __name__ == "__main__":
    cases, rows = load()
    for name, data in (("scores", rows), ("summary", summarize(cases, rows))):
        (HERE / f"{name}.json").write_bytes((json.dumps(data, indent=2) + "\n").encode())
