import json
import math
import subprocess
import sys
import unittest

import compendium
import design_fit as fit
import envelopes


def request(kind):
    return compendium.load(compendium.ROOT / "docs/fit" / f"{kind}.json")


def calculate(kind, **changes):
    q = request(kind)
    model = {k: v[0] if isinstance(v, list) else v for k, v in q["model"].items()}
    return envelopes.envelope(kind, q["task"], model | changes)["samples"][0]


class CandidateTest(unittest.TestCase):
    def test_rigging_is_not_a_second_vote_for_guidance(self):
        rows = [{"types": ["guided-elevator", "cascade-elevator"]},
                {"types": ["guided-elevator", "continuous-elevator"]},
                {"types": ["guided-elevator"]}]
        self.assertEqual(fit.guidance_only(rows), 1)
        self.assertEqual(fit.family_coverage("elevator", rows)["guided-elevator"], 3)
        self.assertEqual(fit.families_for("elevator", rows[0]["types"]), {"cascade-elevator"})
        self.assertEqual(fit.families_for("elevator", rows[1]["types"]), {"continuous-elevator"})

    def test_earlier_pickups_keep_evidence_limits(self):
        request = dict(schema="design-fit/v1", mechanism="intake", task=dict(contact="jaw-gripper"),
                       before=2018, limit=1)
        result = fit.report(request)
        self.assertEqual(result["matches"][0]["id"], "2015-4488/container-pickup")
        self.assertEqual(result["comparable"], 1)
        suction = request | dict(task=dict(contact="vacuum-gripper"), before=2020, grades=["D"])
        self.assertEqual(fit.report(suction)["family_examples"]["vacuum-gripper"]["id"],
                         "2019-971/suction-pickup")
        self.assertFalse(fit.report(suction | {"before": 2019})["matches"])
        dims = next(p["physical"] for p in compendium.seasons()[2015]["pieces"] if p["id"] == "container")
        self.assertEqual(dims["shape"], "bin")
        self.assertAlmostEqual(dims["dimensions_mm"]["diameter"], 21.9 * 25.4)
        self.assertAlmostEqual(dims["dimensions_mm"]["height"], 28.8 * 25.4)

    def test_projectile_energy_and_recovery(self):
        row = calculate("shooter")
        out = row["outputs"]
        self.assertIn("apex", row["gaps"][0])
        self.assertAlmostEqual(out["speed_m_s"]**2, 8*9.80665)
        self.assertAlmostEqual(out["projectile_j"], 11.76798)
        self.assertAlmostEqual(out["stored_j"]-.001*out["after_rad_s"]**2, out["projectile_j"])
        self.assertAlmostEqual(out["recovery_s"], .017659169, places=7)
        self.assertGreater(out["recovery_margin_s"], 0)
        self.assertFalse(calculate("shooter", angle_deg=55)["gaps"])
        for changes in (dict(reduction=10), dict(angle_deg=20), dict(inertia_kg_m2=.00001)):
            bad = calculate("shooter", **changes)
            self.assertTrue(bad["gaps"])
            self.assertNotIn("recovery_s", bad["outputs"])
        self.assertLess(calculate("shooter", stall_nm=.01)["outputs"]["recovery_margin_s"], 0)

    def test_intake_loaded_speed_and_gap(self):
        row = calculate("intake", load_nm=2.4)
        out = row["outputs"]
        self.assertAlmostEqual(out["surface_m_s"], 5*math.pi)
        self.assertAlmostEqual(out["approach_ratio"], 5*math.pi/3)
        self.assertAlmostEqual(out["compression_mm"], 17.4)
        self.assertTrue(calculate("intake", gap_mm=152.4)["gaps"])
        self.assertEqual(calculate("intake", load_nm=10)["outputs"]["surface_m_s"], 0)

    def test_lift_dynamics_and_hold(self):
        for kind, mass, travel in (("climber", 60, .4), ("elevator", 7, 1)):
            out = calculate(kind, reduction=10)["outputs"]
            self.assertAlmostEqual(out["hold_nm"], mass*9.80665*.04)
            self.assertGreater(out["hold_margin_nm"], 0)
            self.assertAlmostEqual(out["initial_accel_m_s2"], 1200/mass-9.80665)
            speed = .8*math.pi*(1-mass*9.80665/1200)
            self.assertAlmostEqual(out["loaded_m_s"], speed)
            t = out["lift_s"]
            tau = mass*.8*math.pi/1200
            self.assertAlmostEqual(speed*(t-tau+tau*math.exp(-t/tau)), travel)
            bad = calculate(kind, reduction=.1)
            self.assertTrue(bad["gaps"])
            self.assertLess(bad["outputs"]["hold_margin_nm"], 0)
            self.assertNotIn("lift_s", bad["outputs"])

    def test_arm_drive_turret(self):
        arm = calculate("arm", reduction=50)["outputs"]
        self.assertAlmostEqual(arm["hold_nm"], 3.5*9.80665*.6)
        self.assertAlmostEqual(arm["loaded_deg_s"], 720*(1-arm["hold_nm"]/240))
        self.assertTrue(calculate("arm", reduction=1)["gaps"])
        self.assertAlmostEqual(calculate("drive")["outputs"]["push_n"], 60*9.80665*.6)
        self.assertAlmostEqual(calculate("drive", reduction=1)["outputs"]["push_n"], 192)
        turret = calculate("turret")["outputs"]
        self.assertAlmostEqual(turret["slew_s"], 2*math.sqrt(math.pi/120))
        self.assertAlmostEqual(turret["acquisition_s"]-turret["slew_s"], .06)
        self.assertAlmostEqual(calculate("turret", sweep_deg=720)["outputs"]["peak_deg_s"], 1800)

    def test_invalid(self):
        q = request("shooter")
        for change in ({"grades": []}, {"before": True}, {"limit": -1}, {"task": {}},
                       {"task": {"rise_m": float("nan")}}, {"task": {"diameter": "6 in"}},
                       {"tolerances": {"mass_kg": 0}}, {"model": {}}, {"task": {"mass_kg": 1}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                fit.report(q | change)
        for change in ({"motors": 1.1}, {"angle_deg": 90}, {"extra": 0}, {"transfer": 2},
                       {"reduction": [1, 1]}, {"radius_m": 0}, {"efficiency": False},
                       {"reduction": []}, {"reduction": list(range(1, 258))}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                fit.report(q | {"model": q["model"] | change})

    def test_shortfalls(self):
        for kind, key, value in (("drive", "drive_m_s", 10), ("elevator", "lift_m", 2),
                                 ("turret", "travel_deg", 360), ("climber", "climb_s", .001)):
            q = request(kind)
            rows = envelopes.envelope(kind, q["task"] | {key: value}, q["model"])["samples"]
            self.assertTrue(all(row["gaps"] for row in rows), kind)


class CatalogTest(unittest.TestCase):
    def test_real_cli(self):
        for kind in envelopes.FIELDS:
            q = request(kind)
            result = subprocess.run([sys.executable, "-B", compendium.ROOT / "tools/discovery.py", "fit", "--json"],
                                    input=json.dumps(q), capture_output=True, text=True, check=True)
            r = json.loads(result.stdout)
            self.assertEqual(q, r["request"])
            self.assertTrue(r["tests"])
            samples = r["envelope"]["samples"]
            self.assertEqual(len(samples), 4 if kind in ("intake", "shooter") else 2)
            speeds = [s["outputs"]["free_rad_s"] for s in samples]
            self.assertEqual(r["envelope"]["ranges"]["free_rad_s"], [min(speeds), max(speeds)])
            self.assertTrue(r["matches"], kind)
            for hit in r["matches"]:
                self.assertLess(hit["season"], 2026)
                self.assertIn(hit["grade"], "ABC")
                self.assertTrue(hit["sources"] and hit["grade_facts"])
            if kind == "shooter":
                self.assertEqual(r["matches"][0]["id"], "2022-1678/shooter")
                self.assertEqual(r["matches"][0]["outside"], ["diameter_mm"])
                lead = next(r for r in fit.report(q | {"limit": 20})["matches"]
                            if r["id"] == "2022-27/launcher-with-automatic-aim")
                self.assertEqual(lead["recommendation"]["conflicts"], 2)
                self.assertEqual(lead["id"], "2022-27/launcher-with-automatic-aim")
                self.assertEqual(lead["coverage"], "5/7")
                self.assertEqual(lead["missing"], ["approach_m_s", "rise_m"])
                self.assertEqual(lead["comparisons"]["mass_kg"]["basis"], "season context")
                self.assertTrue(all(v["sources"] for v in lead["comparisons"].values()))
                self.assertTrue(lead["comparisons"]["distance_m"]["interval_only"])
                self.assertAlmostEqual(lead["score"], (1+30/118.9+.5+.5+.3/1.3)/7)

    def test_coverage_precedes_limit_and_preserves_filters(self):
        q = dict(schema="design-fit/v1", mechanism="elevator", task=dict(shape="sphere"),
                 before=2025, limit=1)
        result = fit.report(q)
        self.assertEqual(result["family_coverage"], fit.report(q | {"limit": 20})["family_coverage"])
        self.assertTrue(result["rigging"])
        self.assertTrue(any("rigging" in gap for gap in result["gaps"]))
        for tag, row in result["rigging"].items():
            self.assertIn(tag, row["types"])
            self.assertLess(row["season"], 2025)
        empty = fit.report(q | {"before": 2014})
        self.assertFalse(any(empty["family_coverage"].values()))
        self.assertFalse(empty["rigging"])
        self.assertTrue(any("alternatives" in gap for gap in empty["gaps"]))

    def test_diversity_with_compatibility_guard(self):
        def row(key, family, score, outside=(), missing=()):
            return dict(id=key, types=[family], score=score, comparisons={"shape": {}, "mass_kg": {}},
                        outside=outside, missing=missing)

        a = row("a", "roller-contact", 1)
        b = row("b", "roller-contact", .9)
        c = row("c", "jaw-gripper", .8)
        d = row("d", "encoder-feedback", 1)
        ranked = fit.recommend("intake", [d, b, a, c], 4)
        self.assertEqual([r["id"] for r in ranked], list("acbd"))
        self.assertEqual([r["recommendation"]["novelty"] for r in ranked], [0, 1, 0, 0])
        self.assertEqual(ranked[-1]["recommendation"]["families"], [])
        c["outside"] = ["shape"]
        b["score"] = .6
        self.assertEqual(fit.recommend("intake", [a, b, c], 2)[1]["id"], "b")
        b["outside"] = ["shape"]
        self.assertEqual(fit.recommend("intake", [a, b, c], 2)[1]["id"], "c")
        self.assertLess(fit.compatibility(c), fit.compatibility(c | {"outside": [], "missing": ["x"]}))

    def test_grades_cutoff_and_no_evidence(self):
        q = dict(schema=fit.SCHEMA, mechanism="intake", task={"orientation": "tipped"}, grades=["B"])
        self.assertFalse(fit.report(q | {"before": 2023})["matches"])
        r = fit.report(q | {"before": 2024})
        self.assertIsNone(r["envelope"])
        self.assertEqual({(e["piece"], e["grade"]) for e in r["matches"]}, {("cone", "B")})
        self.assertFalse(fit.report(q | {"task": {"approach_m_s": 3}})["matches"])
        self.assertFalse(fit.report(q | {"task": {"diameter_mm": 9999}})["matches"])

    def test_annotations_and_tolerance(self):
        ss = compendium.seasons()
        examples = {e["id"]: e for r in compendium.robots().values()
                    for e in compendium.examples(r, ss[r["season"]]) if e["kind"] == "mechanism"}
        for key, (piece, n, *_) in (fit.COMPRESSION | fit.ORIENTATION).items():
            e = examples[key]
            self.assertIn(piece, {p["id"] for p in e["pieces"]})
            fact = [c for c in e["claims"] if c["part"] == "fact"][n]
            self.assertTrue(fact["sources"])
            self.assertRegex(fact["text"].lower(), "compression" if key in fit.COMPRESSION
                             else "upright|tipped|standing")
        q = dict(schema=fit.SCHEMA, mechanism="shooter", task={"mass_kg": .21, "opening_mm": 1060})
        self.assertFalse(fit.report(q | {"before": 2014})["matches"])
        hit = fit.report(q)["matches"][0]
        self.assertEqual(hit["comparisons"]["mass_kg"]["actual"], [.203, .227])
        self.assertIn("5.4", hit["observations"]["opening_mm"])
        row = fit.compare({"diameter_mm": 152.4}, {"diameter_mm": 25.4}, {"diameter_mm": 127})
        self.assertTrue(row["diameter_mm"]["within"])
        self.assertAlmostEqual(row["diameter_mm"]["score"], .5)
