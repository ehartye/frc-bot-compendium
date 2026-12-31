"""Evidence links and physical descriptions in the public example contract."""
import unittest

from compendium import (ENGINEERING, ROOT, engineering_errors, examples, load,
                        physical_errors, seasons, vocabulary_errors)


class EngineeringTest(unittest.TestCase):
    def setUp(self):
        self.robot = load(ROOT / "data/robots/2022/1706.json")
        self.mechanism = self.robot["functions"][1]
        self.eng = self.mechanism["engineering"]

    def test_metric_resolves_to_numeric_cited_fact_after_solves(self):
        e = list(examples(self.robot, seasons()[2022]))[1]
        self.assertEqual(e["claims"][0]["part"], "solves")
        metric, command = e["engineering"]["metrics"]
        setting = [c for c in e["claims"] if c["part"] == "fact"][command["fact"]]
        self.assertEqual((command["id"], setting["value"], setting["unit"], setting["basis"]),
                         ("roller-motor-rpm-command", 11000, "rpm", "inference"))
        self.assertEqual(setting["sources"], [self.robot["sources"][k]["url"]
                                              for k in ("action36", "action37", "action38")])
        fact = [c for c in e["claims"] if c["part"] == "fact"][metric["fact"]]
        self.assertEqual((metric["id"], fact["value"], fact["unit"]), ("pickup-rotation", 90, "deg"))
        self.assertEqual(fact["sources"], [self.robot["sources"]["s6"]["url"]])
        self.assertIn("about", fact["text"])
        self.assertEqual(e["engineering"]["evidence"]["grade"], "C")

    def test_unknown_is_optional(self):
        self.mechanism.pop("engineering")
        self.assertFalse(list(engineering_errors(self.mechanism)))
        self.assertFalse(list(physical_errors({})))

    def test_reject_invalid_engineering(self):
        for field, value in [
            ("conditions", [{"id": "floor", "facts": [0, 0]}]),
            ("problems", [{"id": "floor", "facts": [0]}]),
            ("patterns", self.eng["patterns"] * 2),
            ("evidence", dict(grade="F", reason="test", facts=[0])),
            ("evidence", dict(grade="C", reason=" ", facts=[0])),
            ("evidence", dict(grade="C", reason="test", facts=[-1])),
            ("metrics", [{"id": "pickup-rotation", "fact": True}]),
            ("metrics", [{"id": "pickup-rotation", "fact": 1}]),
            ("metrics", [{"id": "unknown", "fact": 0}]),
            ("extra", []),
        ]:
            with self.subTest(field=field, value=value):
                m = self.mechanism | {"engineering": self.eng | {field: value}}
                self.assertTrue(list(engineering_errors(m)))

    def test_inference_cannot_support_operation(self):
        for fact in self.mechanism["facts"]:
            fact["basis"] = "inference"
        self.assertTrue(list(engineering_errors(self.mechanism)))
        self.eng["evidence"]["grade"] = "E"
        self.assertFalse(list(engineering_errors(self.mechanism)))

    def test_physical_dimensions(self):
        cargo = seasons()[2019]["pieces"][0]
        dims = cargo["physical"]["dimensions_mm"]
        self.assertAlmostEqual(dims["diameter"], 13 * 25.4)
        self.assertEqual(dims["diameter_tolerance"], 12.7)
        for value in (0, -1, True, float("inf"), "13 in"):
            cargo["physical"]["dimensions_mm"]["diameter"] = value
            self.assertTrue(list(physical_errors(cargo)))
        self.assertTrue(list(physical_errors({"physical": {"shape": "torus", "dimensions_mm":
                                                           {"inner_diameter": 50, "outer_diameter": 40}}})))

    def test_vocabulary(self):
        self.assertFalse(list(vocabulary_errors(ENGINEERING)))
        for invalid in ({"bad id": "defined"}, {"valid": ""}, []):
            self.assertTrue(list(vocabulary_errors(ENGINEERING | {"metrics": invalid})))
