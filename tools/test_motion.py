import math
import unittest

import compendium
import motion


class MotionTest(unittest.TestCase):
    def test_real_launch_and_lift(self):
        seasons = compendium.seasons()
        examples = [e for r in compendium.robots().values() for e in compendium.examples(r, seasons[r["season"]])]

        def find(command):
            args = motion.parser().parse_args(command.split())
            motion.validate(args)
            hits = motion.search(examples, args, motion.requirements(args)[0])
            return {key: [hit["id"] for hit in group] for key, group in hits.items()}

        launch = "launch --range-m 4 --range-tol-m 0.5"
        self.assertIn("2022-1678/shooter", find(launch+" --shape sphere")["partial"])
        self.assertNotIn("2022-1678/shooter", find(launch+" --shape torus")["partial"])
        self.assertIn("2024-6328/shooter", find(launch+" --shape torus")["outside"])
        self.assertIn("2024-6328/shooter", find("launch --range-m 4.5 --shape torus")["near"])
        self.assertFalse(any(find(launch+" --before 2000").values()))
        lift = "lift --travel-m 1.05 --time-s 0.4 --time-tol-s 0"
        self.assertIn("2023-254/elevator", find(lift+" --travel-tol-m .05")["near"])
        self.assertNotIn("2023-254/elevator", find(lift+" --travel-tol-m .001")["near"])

    def test_projectile(self):
        [arc] = motion.trajectory(4, 1, 1, (45, 45))
        self.assertAlmostEqual(arc["speed_m_s"], math.sqrt(4*motion.G))
        self.assertAlmostEqual(arc["entry_down_deg"], 45)
        self.assertAlmostEqual(arc["max_height_to_target_m"], 2)
        self.assertEqual(motion.trajectory(4, 1, 1, (20, 80), 5), [])
        self.assertEqual(motion.trajectory(2, 0, 3, (10, 45)), [])
        arcs = motion.trajectory(3, 1, 2, (10, 80), 7, (30, 40))
        self.assertEqual(len(arcs), 3)
        for arc in arcs:
            self.assertLessEqual(arc["speed_m_s"], 7)
            self.assertTrue(29.999 <= arc["entry_down_deg"] <= 40.001)
            t = arc["flight_s"]
            vy = arc["speed_m_s"]*math.sin(math.radians(arc["angle_deg"]))
            self.assertAlmostEqual(vy*t-motion.G*t*t/2, 1)

    def test_reject_invalid(self):
        for command in ["lift --travel-m nan", "lift --travel-m 0", "launch --range-m 1 --angle-deg 40 20",
                        "launch --range-m 1 --height-m 2", "launch --range-m 1 --entry-deg 15 30"]:
            with self.subTest(command=command), self.assertRaises(ValueError):
                args = motion.parser().parse_args(command.split())
                motion.validate(args)
                motion.requirements(args)

    def test_bounds_and_intervals(self):
        lower, upper = [dict(metric="shot-distance-"+end, fact=dict(sources=["same"]),
                             value_si_or_deg=n, endpoint_or_bound=True)
                        for end, n in [("min", 1), ("max", 7)]]
        def status(*observations):
            return motion.compare("shot-distance", (3, 3), observations, .15)["status"]
        self.assertEqual(status(lower, upper), "interval overlap")
        self.assertEqual(status(upper), "bound only")
        upper["fact"]["sources"] = ["other"]
        self.assertEqual(status(lower, upper), "bound only")
        self.assertEqual(status(), "unknown")

    def test_real_elevator_upper_bound_and_grade(self):
        robot = compendium.load(compendium.ROOT / "data/robots/2019/971.json")
        examples = list(compendium.examples(robot, compendium.seasons()[2019]))
        args = motion.parser().parse_args("lift --travel-m 1 --time-s 0.5".split())
        targets, model = motion.requirements(args)
        self.assertEqual(model["mean_speed_m_s"], 2)
        hits = motion.search(examples, args, targets)
        [hit] = hits["partial"]
        self.assertEqual(hit["id"], "2019-971/scoring-elevator")
        self.assertEqual(hit["comparison"]["extension-time"]["status"], "endpoint near")
        self.assertEqual(hit["comparison"]["lift-travel"]["status"], "unknown")
        self.assertTrue(hit["grade_facts"][0]["sources"])
        args.before = 2019
        self.assertFalse(any(motion.search(examples, args, targets).values()))

    def test_units_and_exclusions(self):
        e = {"claims": [dict(part="fact", text="Shot", value=10, unit="ft", basis="team"),
                        dict(part="fact", text="Hood", value=45, unit="deg", basis="team")],
             "engineering": {"metrics": [dict(id="shot-distance", fact=0), dict(id="angle-travel", fact=1)]}}
        values = motion.measurements(e, "launch")
        self.assertEqual(set(values), {"shot-distance"})
        obs = values["shot-distance"]
        self.assertAlmostEqual(obs[0]["value_si_or_deg"], 3.048)
        self.assertEqual(motion.compare("shot-distance", (3, 3), obs, .1)["status"], "near")
        self.assertEqual(motion.compare("shot-distance", (2, 2), obs, .1)["status"], "outside")
        e["claims"][0]["basis"] = "inference"
        self.assertEqual(motion.measurements(e, "launch"), {})
