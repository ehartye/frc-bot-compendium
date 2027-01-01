import json
import unittest
from collections import Counter

from unittest.mock import patch

import replication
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


    def test_both_locks_and_scores(self):
        for folder, analyze in ((packets.HERE, score.analyze), (replication.FULL, replication.analyze)):
            self.assertEqual(analyze(), json.loads((folder / "scores.json").read_text()))

    def test_negative_controls(self):
        # Mutate validated decisions in memory only. All engineering fields
        # should now miss. Force every historical choice outside its tag set.
        data = packets.report()
        rows = score.load(data)
        outside = {c["id"]: next(i for i, t in enumerate(data["mechanismTypes"], 1)
                                 if t not in c["outcome"]["types"]) for c in data["cases"]}
        altered = []
        for r, case, arm, answers, _, _, _ in rows:
            pick, audit, risk, test, analog = answers
            wrong = ["X" if pick == "D" else "D", "F" if audit == "P" else "P",
                     str(3-int(risk)), str(5-int(test)), "F" if analog == "P" else "P"]
            altered.append((r, case, arm, wrong, 80, outside[case], 79))
        with patch.object(score, "load", return_value=altered):
            result = score.analyze()
        for arm in "ABCD":
            self.assertEqual(result["screen"]["arms"][arm]["confidentErrors"], 130)
            self.assertEqual(result["historical"]["arms"][arm]["hits"], 0)
            self.assertEqual(result["historical"]["arms"][arm]["confidentErrors"], 0)
            counts = result["components"]["arms"][arm]
            self.assertEqual(counts["falseApproval"], 46)
            self.assertEqual(counts["falseDeferral"], 84)
            self.assertEqual(counts["unsupportedPass"], 96)
            for field in ("audit", "risk", "test", "analog", "allFive", "unknownRecognized"):
                self.assertEqual(counts[field], 0)


if __name__ == "__main__":
    unittest.main()
