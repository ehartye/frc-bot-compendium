"""Offline replay and designer-level analysis of the staged benchmark."""
from itertools import combinations, product
from statistics import mean
import sys

from packets import ARMS, DESIGNERS, GAMES, HERE, encode, rebuild, save, tokens


def points(digits):
    return mean(map(int, digits)) * 25


def permutation(values, strata):
    """Exact two-sided conditional randomization over two 3:3 splits."""
    distributions = []
    for pair in strata:
        pool = [values[d] for d in DESIGNERS if ARMS[d] in pair]
        distributions.append([2*sum(group)-sum(pool) for group in combinations(pool, 3)])
    observed = sum(values[d]*(1 if ARMS[d] in [p[0] for p in strata] else -1)
                   for d in DESIGNERS)
    return mean(abs(a+b) >= abs(observed)-1e-9 for a, b in product(*distributions))


def contrasts(values):
    a, b, c, d = (values[x] for x in "ABCD")
    return dict(history=(b+d-a-c)/2, sizing=(c+d-a-b)/2,
                BA=b-a, DC=d-c, CA=c-a, DB=d-b)


def analyze(rows):
    ratings = {}
    for stage in "jk":
        blind = tokens(stage)
        for d in DESIGNERS:
            for g in GAMES:
                ratings[stage, d, g] = {j: panel[blind[g][d]][0] for j, panel in rows[stage].items()}

    def outcomes(d, g, omit=None):
        start = mean(points(x) for j, x in ratings["j", d, g].items() if j != omit)
        final = [x for j, x in ratings["k", d, g].items() if j != omit]
        end = mean(points(x[:4]) for x in final)
        change = rows["e"]["e"+d[1:]][g][2]
        return dict(initial=start, final=end, delta=end-start,
                    engineering=mean(points(x[4:]) for x in final), changed=100*int(change != "N"))

    def aggregate(games, omit=None):
        metrics = {(d, g): outcomes(d, g, omit) for d in DESIGNERS for g in games}
        results = {}
        for name in next(iter(metrics.values())):
            values = {d: mean(metrics[d, g][name] for g in games) for d in DESIGNERS}

            def cells(drop=None):
                return {a: mean(values[d] for d in DESIGNERS if d != drop and ARMS[d] == a)
                        for a in "ABCD"}

            report = dict(means=cells(), effects=contrasts(cells()))
            if games == GAMES and omit is None:
                report.update(designers=values, pHistory=permutation(values, ["BA", "DC"]),
                              pSizing=permutation(values, ["CA", "DB"]),
                              omitPair={d: contrasts(cells(d)) for d in DESIGNERS})
            results[name] = report
        return results

    overall = aggregate(GAMES)
    for judge in [*rows["j"], *rows["k"]]:
        for name, data in aggregate(GAMES, judge).items():
            overall[name].setdefault("omitJudge", {})[judge] = data["effects"]

    details = {}
    for a in "ABCD":
        entries = [(d, g) for d in DESIGNERS if ARMS[d] == a for g in GAMES]
        reviews = [rows["e"]["e"+d[1:]][g] for d, g in entries]
        details[a] = dict(
            initialDimensions=[mean(int(row[i]) for d, g in entries
                                    for row in ratings["j", d, g].values()) for i in range(4)],
            domains={c: sum(c in r[2] for r in reviews) for c in "NRDMLAE"},
            words=[mean(len(text.split()) for text in texts) for texts in (
                [rows["d"][d][g][0] for d, g in entries],
                [r[0] for r in reviews], [r[1] for r in reviews])])

    def disagreement(stage, section):
        return mean(abs(points(left[section])-points(right[section]))
                    for d in DESIGNERS for g in GAMES
                    for left, right in combinations(ratings[stage, d, g].values(), 2))

    return dict(overall=overall, historical=aggregate(GAMES[:4]), synthetic=aggregate(GAMES[4:]),
                games={g: aggregate([g]) for g in GAMES}, assignment=ARMS, details=details,
                meanAbsoluteGap=dict(initial=disagreement("j", slice(None)),
                                     final=disagreement("k", slice(4)),
                                     engineering=disagreement("k", slice(4, None))),
                records={d: {g: outcomes(d, g) for g in GAMES} for d in DESIGNERS})


if __name__ == "__main__":
    summary = HERE / "summary.json"
    result = encode(analyze(rebuild(HERE / "raw")))
    if sys.argv[1:] == ["--write"]:
        save(summary, result)
    if summary.read_bytes() != result.encode():
        raise SystemExit("Summary mismatch")
    print("Verified four stages, tool replay and summary.")
