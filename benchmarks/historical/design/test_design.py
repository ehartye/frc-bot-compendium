import json
import unittest
from collections import Counter

from model import build, screen
from packets import HERE, PANEL, assignments, report
from score import evaluate
from validate import parse


class DesignTests(unittest.TestCase):
    def test_balance(self):
        ids = [c["id"] for c in report()["cases"]]
        plan = assignments(ids)
        self.assertEqual(len({t for r in PANEL for t, _, _ in plan[r]}), 520)
        for rows in plan.values():
            self.assertCountEqual([k for _, k, _ in rows], ids)
            self.assertEqual(sorted(Counter(a for _, _, a in rows).values()), [16, 16, 16, 17])
        for i in ids:
            self.assertCountEqual([a for rows in plan.values() for _, k, a in rows if k == i],
                                  "AABBCCDD")

    def test_format(self):
        tokens = [str(50000+i) for i in range(65)]
        text = "\n".join(t + "|1|L|1|5|20|48|1.3|89|layout|risk|pass 5 runs" for t in tokens)
        self.assertEqual(len(parse(text, tokens)), 65)
        for bad in ("|1|Z|", "|1|L|0|", "|1|L|1|nan|", "|63|L|", "|1|L|1|501|"):
            with self.assertRaises(ValueError):
                parse(text.replace("|1|L|1|5|", bad, 1), tokens)
        for bad in (text[:-6], text.replace("50000", "50001"), text + "\nextra"):
            with self.assertRaises(ValueError):
                parse(bad, tokens)

    def test_keys_and_feasibility(self):
        keys = json.loads((HERE / "key.json").read_text())
        self.assertEqual({c["id"]: build(c) for c in report()["cases"]}, keys)
        for c in report()["cases"]:
            k = keys[c["id"]]
            row = dict(motor="L", count=k["budget"]//3, ratio=1, radius=k["radius"][0])
            load = k["load"][1]
            row["ratio"] = screen(c["job"], k, row, load)["ampsPerMotor"] / 39
            self.assertTrue(.1 <= row["ratio"] <= 500)
            self.assertEqual(screen(c["job"], k, row, load)["failures"], [])

    def test_gravity_and_adverse(self):
        d = report()
        c = next(c for c in d["cases"] if c["job"] == "climber")
        key = build(c)
        row = dict(motor="L", count=1, ratio=20, radius=20, estimate=50,
                   family=62, confidence=90, prediction=.3)
        result = evaluate(c, row, d["mechanismTypes"], key)
        self.assertAlmostEqual(result["estimatedLoadScreen"]["ampsPerMotor"], 30.65625)
        self.assertEqual(result["adverse"]["failures"], ["current"])
        self.assertEqual(result["metrics"]["passed"], 0)
        self.assertAlmostEqual(result["metrics"]["brier"], .81)
        row.update(ratio=500, radius=40, count=2)
        self.assertCountEqual(screen("climber", key, row, 75)["failures"],
                              ["speed", "geometry", "budget"])

    def test_energy_and_rotation(self):
        row = dict(motor="S", count=1, ratio=1, radius=50)
        key = dict(radius=[35, 90], budget=6, target=18)
        self.assertAlmostEqual(screen("shooter", key, row, .3)["torqueNm"], .48)
        key["target"] = 240
        row.update(radius=100, ratio=50)
        result = screen("turret", key, row, 120)
        self.assertAlmostEqual(result["requiredMotorRPM"], 2000)
        self.assertAlmostEqual(result["rateCeiling"], 900)


if __name__ == "__main__":
    unittest.main()
