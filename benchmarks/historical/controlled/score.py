"""Check the frozen panel and reproduce scores offline."""
import csv
import hashlib
import json
import random
import sys
from collections import defaultdict
from statistics import fmean

from packets import HERE, PANEL, assignments, report

METRICS = ("accuracy", "confidentErrorRate", "coverage", "brier")


def decode(line, token, size):
    fields = line.split(",")
    if len(fields) != 6 or fields[0] != token or not all(s.isdecimal() for s in fields[1:]):
        raise ValueError("Invalid row or task order")
    *ids, any_pct, first_pct = map(int, fields[1:])
    if len(set(ids)) != 3 or min(ids) < 1 or max(ids) > size or not 0 <= first_pct <= any_pct <= 100:
        raise ValueError("Invalid family choices or probabilities")
    return ids, any_pct, first_pct


def load(data):
    plan = assignments(c["id"] for c in data["cases"])
    with (HERE / "assignment.csv").open(encoding="utf8") as src:
        if list(csv.reader(src))[1:] != [[r, *item] for r in PANEL for item in plan[r]]:
            raise ValueError("Assignment drift")
    locks = dict(line.split() for line in (HERE / "locks.txt").read_text().splitlines())
    files = {r: (HERE / "raw" / f"{r}.csv").read_bytes() for r in PANEL}
    if {r: hashlib.sha256(b).hexdigest() for r, b in files.items()} != locks:
        raise ValueError("Response lock mismatch")
    rows = []
    for r, content in files.items():
        for (token, case, arm), line in zip(plan[r], content.decode().splitlines(), strict=True):
            rows.append((r, case, arm, *decode(line, token, len(data["mechanismTypes"]))))
    return rows


def metrics(hit, pct):
    p = pct / 100
    return (int(hit), int(not hit and pct >= 80), int(pct >= 80), (p - hit)**2, p)


def summary(values):
    hits, errors, confident, loss, probability = map(sum, zip(*values))
    n = len(values)
    return dict(n=n, hits=hits, confidentErrors=errors, confident=confident,
                conditionalError=errors / confident if confident else None,
                accuracy=hits/n, confidentErrorRate=errors/n, coverage=confident/n,
                brier=loss/n, confidence=probability/n)


def contrast(cells, clusters, a, b, draws):
    def differences(skip=None):
        def value(task, arm):
            return fmean(v[m] for r, v in cells[arm][task].items() if r != skip)
        return {t: value(t, a) - value(t, b) for t in cells[a]}

    result = {}
    for m, name in enumerate(METRICS):
        delta = differences()
        if name == "accuracy":
            result["gainedTiedLost"] = [sum((x > 0) - (x < 0) == sign for x in delta.values())
                                        for sign in (1, 0, -1)]
        totals = [sum(delta[t] for t in group) for group in clusters]
        samples = sorted(sum(totals[i] for i in idx) / n for idx, n in draws)
        result[name] = dict(delta=fmean(delta.values()), interval=[samples[250], samples[9749]],
                            equalProfile=fmean(s/len(g) for s, g in zip(totals, clusters)),
                            omitReviewer={r: fmean(differences(r).values()) for r in PANEL})
    return result


def analyze():
    data = report()
    rows = load(data)
    groups = defaultdict(list)
    targets = {}
    for c in data["cases"]:
        groups[json.dumps(c["task"], sort_keys=True)].append(c["id"])
        targets[c["id"]] = {data["mechanismTypes"].index(t)+1 for t in c["outcome"]["types"]}
    clusters = [groups[key] for key in sorted(groups)]
    rng = random.Random(3601730)
    draws = []
    for _ in range(10000):
        idx = rng.choices(range(len(clusters)), k=len(clusters))
        draws.append((idx, sum(len(clusters[i]) for i in idx)))
    results = {"profiles": len(clusters)}
    for stage in ("preliminary", "conceptual"):
        cells = {arm: defaultdict(dict) for arm in "ABCD"}
        for r, case, arm, ids, inclusion, first in rows:
            hit = ids[0] in targets[case] if stage == "preliminary" else bool(targets[case].intersection(ids))
            cells[arm][case][r] = metrics(hit, first if stage == "preliminary" else inclusion)
        results[stage] = {
            "arms": {a: summary([v for cell in tasks.values() for v in cell.values()])
                     for a, tasks in cells.items()},
            "reviewers": {r: {a: summary([cell[r] for cell in tasks.values() if r in cell])
                              for a, tasks in cells.items()} for r in PANEL},
            "contrasts": {f"{a}-{b}": contrast(cells, clusters, a, b, draws)
                          for a, b in ("CB", "DC", "BA")},
        }
    return results


if __name__ == "__main__":
    scores = analyze()
    dest = HERE / "scores.json"
    if sys.argv[1:] == ["--write"]:
        dest.write_text(json.dumps(scores, indent=2) + "\n", encoding="utf8")
    elif scores != json.loads(dest.read_text(encoding="utf8")):
        raise SystemExit("Published results differ")
    print(json.dumps(scores["preliminary"]["arms"], indent=2))
