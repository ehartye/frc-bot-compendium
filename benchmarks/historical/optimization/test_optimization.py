import json
import math
import unittest
from collections import Counter

from model import build, screen
from packets import HERE, PANEL, assignments, report
from score import grade
from preflight import scan
from validate import parse


class OptimizationTests(unittest.TestCase):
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
        text = "\n".join(t + "|1|L|1|20|48|E|89|layout|risk|pass 5 runs" for t in tokens)
        self.assertEqual(len(parse(text, tokens)), 65)
        for bad in ("|1|Z|1|20|48|E|", "|1|L|0|20|48|E|", "|1|L|1|20|49|E|",
                    "|63|L|1|20|48|E|", "|1|L|1|20|48|F|"):
            with self.assertRaises(ValueError):
                parse(text.replace("|1|L|1|20|48|E|", bad, 1), tokens)
        for bad in (text[:-6], text.replace("50000", "50001"), text + "\nextra"):
            with self.assertRaises(ValueError):
                parse(bad, tokens)

    def test_preflight(self):
        expected = json.loads((HERE / "reference.json").read_text())
        self.assertEqual(json.loads(json.dumps(scan())), expected)
        self.assertEqual(len(expected["profiles"]), 38)
        self.assertLess(expected["mostFixedPass"][1], 38)
        keys = json.loads((HERE / "key.json").read_text())
        self.assertEqual({c["id"]: build(c) for c in report()["cases"]}, keys)
        for p in expected["profiles"].values():
            self.assertTrue(0 < p["feasible"] < 1968)
            self.assertTrue(all(not s["failures"] for s in p["reference"]["screens"]))
            for i in p["cases"]:
                self.assertEqual(keys[i], keys[p["cases"][0]])

    def test_drive(self):
        data = report()
        c = next(c for c in data["cases"] if c["job"] == "drive")
        key = build(c)
        d = dict(motor="S", count=4, radius=50, pct=60, aux="P", family=1, confidence=90)
        result = grade(c, d, data["mechanismTypes"], key)
        self.assertAlmostEqual(result["ratio"], 2.5 * math.pi)
        s = screen(key, d, [0, 1, 1, 2, 15])
        self.assertEqual(s["resources"], [14, 20, 17])
        q = 85*.056 / (.82*result["ratio"]*4*.95)
        self.assertAlmostEqual(s["amps"], 85*q)
        self.assertAlmostEqual(s["voltage"], 12 - .015*(42 + 340*q))
        self.assertAlmostEqual(s["speedFactor"], (s["voltage"]/12-q)*1.04/.60)
        d.update(count=6, motor="L", radius=71, aux="E", pct=10)
        bad = screen(key, d, [1, 1.15, 1, 2, 15])
        self.assertTrue({"current", "bus", "radius"}.issubset(bad["failures"]))
        self.assertEqual(bad["utility"], 0)


if __name__ == "__main__":
    unittest.main()
