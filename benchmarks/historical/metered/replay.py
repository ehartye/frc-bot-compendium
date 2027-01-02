"""Reuse the frozen Phase 42 review code with a separate output folder."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE / "study"
sys.path.insert(0, str(HERE.parent / "installed"))
import review
import protocol as p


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
    elif args.action == "score":
        review.save(STUDY / "results.json", review.score(STUDY))
    elif review.score(STUDY) != p.read(STUDY / "results.json"):
        raise ValueError("Results differ")


if __name__ == "__main__":
    main()
