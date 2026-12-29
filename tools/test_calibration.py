"""Regression tests for split integrity, units, exclusions and error accounting."""
import copy
import json
import unittest

import calibration as cal


class Calibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.families = cal.report(tolerances={"shaft_rad_s": 5})["families"]

    def test_inventory_and_filtering(self):
        self.assertEqual(set(self.families), set(cal.envelopes.FIELDS))
        self.assertTrue(all(v["inventory"] and v["gap"] for v in self.families.values()))
        filtered = cal.report(before=2025, grades=["B"])["families"]
        self.assertEqual({c["id"] for v in filtered.values() for c in v["cases"]},
                         {"2024-6328/intake", "2024-6328/arm-pivot", "2024-6328/climber"})
        self.assertFalse(any(v["cases"] for v in cal.report(before=2024)["families"].values()))

    def test_no_holdout_leakage(self):
        intake = self.families["intake"]["cases"][0]
        test = intake["summary"]["test"]
        self.assertEqual(test["n"], 3)
        self.assertEqual(test["passes"], 2)
        self.assertAlmostEqual(test["mae"], 3.64865702)
        self.assertGreater(test["corrected_mae"], test["mae"])
        rows = copy.deepcopy(intake["trials"])
        rows[-1]["observed"] += 100
        alternate = cal.score(rows, 5)
        self.assertEqual(alternate["factor"], intake["factor"])
        self.assertNotEqual(alternate["summary"]["test"], test)

    def test_exclusions_and_checks(self):
        cases = [c for v in self.families.values() for c in v["cases"]]
        self.assertEqual(sum(c["excluded"] for c in cases), 23)
        for c in cases:
            for row in c["trials"]:
                if row["split"] == "excluded":
                    self.assertGreater(row["invalid"], 0)
                    self.assertIsNone(row["error"])
                    self.assertIsNone(row["corrected"])
        drive = next(c for c in cases if c["robot"] == "2025-341")
        self.assertEqual(drive["unit"], "m/s")
        row, = drive["trials"]
        self.assertAlmostEqual(row["modeled"], cal.measure.motion(drive["inputs"])["linear_m_s"])
        self.assertAlmostEqual(row["error"], 0.475062769)
        self.assertIsNone(row["within"])
        self.assertIsNone(drive["factor"])

    def test_boundaries(self):
        rows = [dict(split="check", modeled=4, observed=5)]
        self.assertTrue(cal.score(rows, 1)["trials"][0]["within"])
        for kwargs in [dict(before=True), dict(grades="F"), dict(grades=[]), dict(tolerances={"rpm": 1}),
                       *(dict(tolerances={"shaft_rad_s": x}) for x in (-1, True, float("nan"), float("inf")))]:
            with self.assertRaises(ValueError):
                cal.report(**kwargs)
        with self.assertRaisesRegex(ValueError, "digest"):
            cal.replay(cal.DATA)
        rows = json.loads(cal.DATA.read_text())["intake"]
        with self.assertRaises(ValueError):
            cal.shaft("intake", [rows[0], rows[0]])


if __name__ == "__main__":
    unittest.main()
