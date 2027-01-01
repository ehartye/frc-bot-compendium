"""Rebuild report from sealed designs and blind judgments, offline."""
from itertools import combinations
from statistics import correlation, mean
import json
import random
import sys

from packets import (HERE, DESIGNERS, JUDGES, WEIGHTS, assignment, collect,
                     design_packets, encode, fingerprints, judge_packets, read, save)
from evidence import query

CONTRASTS = ("DA", "BA", "CB", "DC", "CA")


def weighted(digits):
    return sum(int(x)*weight for x, weight in zip(digits, WEIGHTS, strict=True)) / 4


def bootstrap(values):
    rng = random.Random(4003)
    n = len(values)
    draws = sorted(sum(rng.choices(values, k=n))/n for _ in range(20000))
    return [draws[500], draws[19499]]


def permutation(left, right):
    pool = left + right
    observed = abs(sum(left)-sum(right))
    return mean(abs(2*sum(group)-sum(pool)) >= observed - 1e-9
                for group in combinations(pool, len(left)))


def agreement(panel):
    result = {}
    for a, b in combinations(panel, 2):
        x, y = panel[a], panel[b]
        diffs = [abs(int(i)-int(j)) for i, j in zip("".join(x), "".join(y), strict=True)]
        u, v = list(map(weighted, x)), list(map(weighted, y))
        result[a + "-" + b] = dict(exact=mean(d == 0 for d in diffs),
                                    withinOne=mean(d <= 1 for d in diffs),
                                    meanAbsolutePoints=mean(abs(i-j) for i, j in zip(u, v, strict=True)),
                                    pearson=correlation(u, v) if min(len(set(u)), len(set(v))) > 1 else None)
    return result


def analyze(data, reviews):
    arms, _, blind, _ = assignment(data["games"])
    games = list(blind)
    by_arm = {a: [d for d in DESIGNERS if arms[d] == a] for a in "ABCD"}
    digits = {(g, d, j): reviews[j][blind[g][d]][0] for g in games for d in DESIGNERS for j in JUDGES}
    scores = {k: weighted(row) for k, row in digits.items()}

    def arm_score(a, subset=games, judges=JUDGES, omit=None):
        return mean(scores[g, d, j] for g in subset for d in by_arm[a] if d != omit for j in judges)

    def contrasts(**kwargs):
        return {a+b: arm_score(a, **kwargs)-arm_score(b, **kwargs) for a, b in CONTRASTS}

    strata = {}
    for name, subset in [("overall", games), ("historical", games[:4]), ("synthetic", games[4:])]:
        intervals = {}
        for a, b in CONTRASTS:
            diffs = [arm_score(a, [g])-arm_score(b, [g]) for g in subset]
            intervals[a+b] = dict(delta=mean(diffs), interval=bootstrap(diffs))
        strata[name] = dict(means={a: arm_score(a, subset) for a in by_arm}, contrasts=intervals)
    designers = {d: mean(scores[g, d, j] for g in games for j in JUDGES) for d in DESIGNERS}
    return dict(
        strata=strata, designers=designers, assignment=arms,
        primaryPermutationTail=permutation(*[[designers[d] for d in by_arm[a]] for a in "DA"]),
        byGame={g: {a: arm_score(a, [g]) for a in by_arm} for g in games},
        dimensions={a: [mean(int(digits[g, d, j][i]) for d in by_arm[a] for g in games for j in JUDGES)
                        for i in range(7)] for a in by_arm},
        byJudge={j: contrasts(judges=[j]) for j in JUDGES},
        omitJudge={j: contrasts(judges=set(JUDGES)-{j}) for j in JUDGES},
        omitDesigner={d: contrasts(omit=d) for d in DESIGNERS},
        agreement=agreement({j: [digits[g, d, j] for g in games for d in DESIGNERS] for j in JUDGES}),
        proposals={g: {d: dict(token=blind[g][d], ratings=[digits[g, d, j] for j in JUDGES],
                                mean=mean(scores[g, d, j] for j in JUDGES)) for d in DESIGNERS}
                   for g in games})


def exposure(packets, raw):
    usage = {}
    for d, packet in packets.items():
        usage[d] = {batch["ids"][0]: [] for batch in packet}
        path = raw / f"{d}.queries"
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                step, args, result = json.loads(line)
                batch = packet[step]
                actual = query(batch["scope"], args)
                if actual != result:
                    raise ValueError(f"Query drift for {d} {step} {args}")
                usage[d][batch["ids"][0]].append(args if not result.startswith("Invalid") else ["invalid", *args])
    return usage


def rebuild():
    raw = HERE / "raw"
    data = read(HERE / "games.json")
    packets = design_packets(data)
    if fingerprints(packets) != read(HERE / "freeze.json"):
        raise ValueError("Design packet drift")
    designs = collect(packets, raw)
    judges = judge_packets(data, designs)
    if fingerprints(judges) != read(HERE / "blind.json"):
        raise ValueError("Judge packet drift")
    result = analyze(data, collect(judges, raw))
    result["usage"] = exposure(packets, raw)
    return encode(result)


if __name__ == "__main__":
    result = rebuild()
    if sys.argv[1:] == ["--write"]:
        save(HERE / "summary.json", result)
    elif (HERE / "summary.json").read_text(encoding="utf-8") != result:
        raise SystemExit("Summary drift")
    print("Verified 64 proposals, 192 blind scores, query logs and summary")
