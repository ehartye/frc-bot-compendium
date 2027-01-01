"""Check the frozen panel and reproduce scores offline."""
import csv
import hashlib
import json
import random
import sys
from collections import defaultdict
from statistics import fmean

from scenarios import build
from packets import HERE, PANEL, assignments, report

METRICS = ("accuracy", "confidentErrorRate", "coverage", "brier")


def decode(line, token, size):
    fields = line.split(",")
    if len(fields) != 9 or fields[0] != token:
        raise ValueError("Invalid row or task order")
    _, pick, pct, audit, risk, test, analog, family, confidence = fields
    if any(len(v) != 1 or v not in choices for v, choices in zip(
            (pick, audit, risk, test, analog), ("XYZD", "PFU", "12", "1234", "PFU"))):
        raise ValueError("Invalid judgment")
    if not all(v.isascii() and v.isdecimal() for v in (pct, family, confidence)):
        raise ValueError("Invalid integer")
    if max(int(pct), int(confidence)) > 100 or not 1 <= int(family) <= size:
        raise ValueError("Invalid probability or family ID")
    return [pick, audit, risk, test, analog], int(pct), int(family), int(confidence)


def validate(r, path, plan, size):
    return [(r, case, arm, *decode(line, token, size))
            for (token, case, arm), line in zip(plan[r], path.read_bytes().decode().splitlines(), strict=True)]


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


def contrast(cells, clusters, a, b, draws, names):
    def differences(skip=None):
        def value(task, arm):
            return fmean(v[m] for r, v in cells[arm][task].items() if r != skip)
        return {t: value(t, a) - value(t, b) for t in cells[a]}

    result = {}
    for m, name in enumerate(names):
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
    rng = random.Random(3701924)
    draws = []
    for _ in range(10000):
        idx = rng.choices(range(len(clusters)), k=len(clusters))
        draws.append((idx, sum(len(clusters[i]) for i in idx)))
    results = {"profiles": len(clusters)}
    keys = {c["id"]: build(c)[1] for c in data["cases"]}
    if keys != json.loads((HERE / "key.json").read_text()):
        raise ValueError("Key drift")
    components = ("audit", "risk", "test", "analog", "allFive", "falseApproval", "falseDeferral",
                  "unsupportedPass", "unknownRecognized")
    for stage in ("screen", "historical", "components"):
        cells = {arm: defaultdict(dict) for arm in "ABCD"}
        for r, case, arm, answers, pct, family, confidence in rows:
            key = keys[case]
            if stage == "screen":
                values = metrics(answers[0] == key[0], pct)
            elif stage == "historical":
                values = metrics(family in targets[case], confidence)
            else:
                values = tuple(map(int, (
                    *(answers[i] == key[i] for i in (1, 2, 3, 4)), answers == key,
                    answers[0] != "D" and answers[0] != key[0],
                    answers[0] == "D" and key[0] != "D",
                    answers[1] == "P" and key[1] != "P",
                    answers[1] == key[1] == "U")))
            cells[arm][case][r] = values

        def summarize(items):
            if stage != "components":
                return summary(items)
            return dict(n=len(items), **dict(zip(components, map(sum, zip(*items)))))

        names = components if stage == "components" else METRICS
        results[stage] = {
            "arms": {a: summarize([v for cell in tasks.values() for v in cell.values()])
                     for a, tasks in cells.items()},
            "reviewers": {r: {a: summarize([cell[r] for cell in tasks.values() if r in cell])
                              for a, tasks in cells.items()} for r in PANEL},
            "contrasts": {f"{a}-{b}": contrast(cells, clusters, a, b, draws, names)
                          for a, b in ("CB", "DC", "BA")},
        }
    return results


if __name__ == "__main__":
    if sys.argv[1:2] == ["--validate"]:
        plan = assignments(f"c{i:02}" for i in range(1, 66))
        from pathlib import Path
        validate(sys.argv[2], Path(sys.argv[3]), plan, 62)
        print("Format valid")
        sys.exit()
    scores = analyze()
    dest = HERE / "scores.json"
    if sys.argv[1:] == ["--write"]:
        dest.write_text(json.dumps(scores, indent=2) + "\n", encoding="utf8")
    elif scores != json.loads(dest.read_text(encoding="utf8")):
        raise SystemExit("Published results differ")
    print(json.dumps(scores["screen"]["arms"], indent=2))
