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
        valid = "t,X,90,U,1,4,P,62,80"
        score.decode(valid, "t", 62)
        for i, value in enumerate(("x", "", "101", "B", "3", "5", "X", "63", "-1")):
            fields = valid.split(",")
            fields[i] = value
            with self.assertRaises(ValueError):
                score.decode(",".join(fields), "t", 62)
        self.assertEqual(score.metrics(False, 80)[:3], (0, 1, 1))
        self.assertEqual(score.metrics(True, 79)[:3], (1, 0, 0))

    def test_screen(self):
        data = packets.report()
        self.assertEqual(len(data["mechanismTypes"]), 62)
        keys = json.loads((packets.HERE / "key.json").read_text())
        self.assertEqual(keys, {c["id"]: packets.build(c)[1] for c in data["cases"]})
        self.assertEqual(set(keys), {f"c{i:02}" for i in range(1, 66)})
        for column, labels in zip(zip(*keys.values()), ["XYZD", "PFU", "12", "1234", "PFU"]):
            self.assertEqual(set(column), set(labels))


if __name__ == "__main__":
    unittest.main()
