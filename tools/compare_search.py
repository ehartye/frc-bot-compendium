"""Check frozen historical retrieval and paraphrases against the public records."""
from collections import Counter, defaultdict
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import compendium as catalog
import discovery


def compare(index):
    seasons = catalog.seasons()
    originals = {e["id"]: e for robot in catalog.robots().values()
                 for e in catalog.examples(robot, seasons[robot["season"]])}
    groups = defaultdict(list)
    cases = catalog.load(Path(__file__).with_name("evaluation.json"))
    variants = iter(catalog.load(Path(__file__).with_name("paraphrases.json")))
    for case in cases:
        groups[case["before"]].append(("original", case, case["query"]))
        if case["expected"]:
            groups[case["before"]].append(("paraphrase", case, dict(case["query"], text=next(variants))))
    if next(variants, None) is not None:
        raise ValueError("unexpected extra paraphrase")

    for year, queries in groups.items():
        with closing(sqlite3.connect(":memory:")) as db:
            discovery.populate(db, before=year)
            for group, case, query in queries:
                expected = set(case["expected"])
                result = dict(group=group, before=year, query=query, expected=sorted(expected))
                methods = dict(text=discovery.find(db, text=query["text"]),
                               filtered=discovery.find(db, **query),
                               hybrid=discovery.hybrid(db, index=index, **query))
                for method, results in methods.items():
                    hits = list(results)
                    ids = [e["id"] for e in hits]
                    if any(e["season"] >= year or e["season"] != originals[e["id"]]["season"] for e in hits):
                        raise ValueError("season leakage")
                    if method == "hybrid" and any(e["match"]["mode"] != "hybrid" for e in hits):
                        raise ValueError("semantic service required for comparison")
                    correct = sum(bool(c["sources"]) and c in originals[e["id"]]["claims"]
                                  for e in hits for c in e["claims"])
                    if (any(not e["claims"] or e["claims"] != originals[e["id"]]["claims"] for e in hits)
                            or correct != sum(len(e["claims"]) for e in hits)):
                        raise ValueError("citation mismatch")
                    result[method] = dict(ids=ids, hits=len(expected.intersection(ids)), claims=correct)
                yield result


def main():
    totals = defaultdict(Counter)
    passed = True
    with closing(sqlite3.connect(discovery.DATABASE.as_uri() + "?mode=ro", uri=True)) as index:
        for row in compare(index):
            print(json.dumps(row))
            stats = totals[row["group"]]
            stats.update(cases=1, required=len(row["expected"]))
            for method in ("text", "filtered", "hybrid"):
                stats[method] += row[method]["hits"]
                stats[method + "_claims"] += row[method]["claims"]
            if row["group"] == "original":
                passed &= row["hybrid"]["hits"] == len(row["expected"])
                if not row["expected"]:
                    passed &= not row["hybrid"]["ids"]
    print(json.dumps(dict(summary=totals)))
    p = totals["paraphrase"]
    raise SystemExit(0 if passed and p["hybrid"] > max(p["text"], p["filtered"]) else 1)


if __name__ == "__main__":
    main()
