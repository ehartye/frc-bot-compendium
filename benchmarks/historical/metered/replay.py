"""Reuse the frozen Phase 42 review code with a separate output folder."""
import argparse
from datetime import datetime
from pathlib import Path
from statistics import mean, median
import sys

import meter
HERE = Path(__file__).resolve().parent
STUDY = HERE / "study"
sys.path.insert(0, str(HERE.parent / "installed"))
import review
import protocol as p


def sessions(rows, ids):
    result = {row["agent"]: row for row in rows}
    if len(result) != len(rows) or set(result) != {"m42" + k for k in ids}:
        raise ValueError("Missing, duplicated or unexpected sessions")
    for row in rows:
        meter.validate(row)
        duration = datetime.fromisoformat(row["completed_at"]) - datetime.fromisoformat(row["started_at"])
        if row["elapsed_ms"] <= 0 or row["elapsed_ms"] != round(duration.total_seconds()*1000):
            raise ValueError("Invalid duration")
        if row["uncached_input_tokens"] != row["input_tokens"] - row["cached_input_tokens"]:
            raise ValueError("Invalid cache split")
    return {k: result["m42" + k] for k in ids}


def summarize(rows):
    span = max(datetime.fromisoformat(r["completed_at"]) for r in rows) - min(
        datetime.fromisoformat(r["started_at"]) for r in rows)
    report = dict(span_ms=round(span.total_seconds() * 1000), sessions=len(rows))
    for field in (*meter.FIELDS, "uncached_input_tokens", "elapsed_ms", "tool_calls",
                  "uncached_plus_output"):
        values = [r["uncached_input_tokens"] + r["output_tokens"]
                  if field == "uncached_plus_output" else r[field] for r in rows]
        report[field] = dict(total=sum(values), mean=mean(values), median=median(values))
    return report


def resource_report(results):
    pairs = p.assignments()
    designers = sessions(p.read(HERE / "evidence/designers.json"), pairs)
    judges = sessions(p.read(HERE / "evidence/judges.json"), review.JUDGES)
    arms = {}
    for arm in "ABCD":
        ids = [pid for pid in pairs if pairs[pid]["arm"] == arm]
        group = summarize([designers[k] for k in ids])
        points = sum(mean(results["scores"][k].values()) for k in ids)
        minutes = group["elapsed_ms"]["total"] / 60000
        arms[arm] = dict(**group, quality=points / len(ids),
                         points_per_minute=points / minutes,
                         points_per_1k=points * 1000 / group["total_tokens"]["total"],
                         designs_per_hour=len(ids) * 60 / minutes)
    return dict(groups=arms, designers=summarize(list(designers.values())),
                judges=summarize(list(judges.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["freeze", "accept", "score", "verify"])
    parser.add_argument("root", type=Path, nargs="?")
    args = parser.parse_args()
    if args.action == "freeze":
        import hashlib
        hashes = {pid: hashlib.sha256((args.root / "projects" / pid / "handoff.json")
                                     .read_bytes()).hexdigest() for pid in p.assignments()}
        if hashes != p.read(HERE / "handoffs.sha256.json"):
            raise ValueError("Submission hash mismatch")
        review.freeze(args.root, STUDY)
        review.packets(args.root, STUDY)
    elif args.action == "accept":
        for judge in review.JUDGES:
            review.accept(args.root, STUDY, judge)
    else:
        create = args.action == "score"
        review.lock(HERE / "evidence", STUDY / "evidence.sha256.json", create)
        quality = review.score(STUDY)
        for name, data in (("results", quality), ("resources", resource_report(quality))):
            target = STUDY / (name + ".json")
            if create:
                review.save(target, data)
            if data != p.read(target):
                raise ValueError(f"Recomputed {name} differ")


if __name__ == "__main__":
    main()
