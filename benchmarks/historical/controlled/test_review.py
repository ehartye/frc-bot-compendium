import json
import unittest
from collections import Counter

import packets
import score


class ReviewTests(unittest.TestCase):
    def test_balance_and_cutoffs(self):
        cases = packets.report()["cases"]
        plan = packets.assignments(c["id"] for c in cases)
        self.assertEqual(len({tuple(row[1] for row in rows) for rows in plan.values()}), 8)
        self.assertEqual(len({row[0] for rows in plan.values() for row in rows}), 520)
        for rows in plan.values():
            self.assertEqual(len({row[1] for row in rows}), 65)
            self.assertEqual(sorted(Counter(row[2] for row in rows).values()), [16, 16, 16, 17])
        for c in cases:
            arms = [a for rows in plan.values() for _, k, a in rows if k == c["id"]]
            self.assertEqual(sorted(arms), list("AABBCCDD"))
            examples = c["rankings"]["piece"]
            self.assertEqual(len(examples), 5)
            for e in examples + list(c["familyExamples"].values()) + list(c["rigging"].values()) + c["references"]:
                self.assertLess(e["season"], c["before"])

    def test_validation_and_threshold(self):
        for row in ("t,1,1,3,99,80", "t,1,2,4,99,80", "t,1,2,3,80,81",
                    "x,1,2,3,99,80", "t,1,2,3,101,80", "t,0,1,2,99,80"):
            with self.assertRaises(ValueError):
                score.decode(row, "t", 3)
        self.assertEqual(score.metrics(False, 80)[:3], (0, 1, 1))
        self.assertEqual(score.metrics(True, 79)[:3], (1, 0, 0))

    def test_reproduction(self):
        results = score.analyze()
        self.assertEqual(results, json.loads((packets.HERE / "scores.json").read_text()))
        self.assertEqual(results["profiles"], 38)
        self.assertEqual(results["preliminary"]["contrasts"]["C-B"]["gainedTiedLost"], [0, 62, 3])

    def test_matched_coverage(self):
        data = packets.report()
        targets = {c["id"]: c["outcome"]["types"] for c in data["cases"]}
        rows = score.load(data)
        for arm in "BC":
            ranked = sorted((p, data["mechanismTypes"][ids[0]-1] not in targets[k])
                            for _, k, a, ids, _, p in rows if a == arm)
            cutoff = ranked[-72][0]
            self.assertFalse(any(error for p, error in ranked if p == cutoff))
            self.assertEqual(sum(error for _, error in ranked[-72:]), 8)
