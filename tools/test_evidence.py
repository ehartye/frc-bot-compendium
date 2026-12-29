"""Review anchors across the ten published seasons."""
import unittest

from compendium import ROOT, load


def mechanism(year, team, name):
    robot = load(ROOT / "data/robots" / str(year) / f"{team}.json")
    return next(m for m in robot["functions"] if m["name"] == name)


class EvidenceReviewTest(unittest.TestCase):
    def test_grades_still_point_to_the_reviewed_observation(self):
        # If a new source changes a grade, review its scope and update this sample.
        for year, team, name, grade, detail in [
            (2017, 1986, "Climber", "C", "wound it onto a winch"),
            (2018, 2046, "Cube intake", "E", "chain is visible"),
            (2019, 1114, "Drivebase", "D", "Six-wheel tank drive"),
            (2019, 3707, "Drivetrain", "B", "0:39–0:44 and 0:48–0:53"),
            (2020, 1912, "Shooter mount", "D", "built on a Greyt turret"),
            (2021, 971, "Drivetrain", "C", "inconsistent autonomous driving on concrete"),
            (2021, 254, "West Coast drive", "D", "two-speed gearbox"),
            (2021, 1574, "Drive", "C", "turns in place on the gym floor"),
            (2022, 6328, "Climber", "C", "Greater Boston recap"),
            (2022, 67, "Shooter", "B", "0:12–0:14 and 0:24–0:26"),
            (2022, 624, "Ball rejection", "D", "Added after the first district"),
            (2022, 6328, "Vision and odometry", "A", "rotation-corrected Zebra"),
            (2022, 1706, "Shooter", "A", "33 scored and 4 missed in teleop of one match"),
            (2023, 5727, "Arm", "B", "9 or more cycles a match"),
            (2024, 1778, "Climbers", "B", "climbed for three matches"),
            (2024, 6328, "Auto align for amp and climb", "C", "climb auto-align demonstration"),
            (2025, 3683, "Deep cage climb", "C", "helped secure the barge ranking point"),
            (2025, 111, "Reef localization", "C", "stationary at the reef"),
            (2026, 7769, "Harpoon climber", "D", "hook was off"),
            (2026, 6329, "Drum shooter", "B", "Roman II on the practice field"),
        ]:
            with self.subTest(year=year, team=team, name=name):
                m = mechanism(year, team, name)
                assessment = m["engineering"]["evidence"]
                self.assertEqual(assessment["grade"], grade)
                linked = [m["facts"][i] for i in assessment["facts"]]
                self.assertTrue(any(detail in f["text"] and f["src"] for f in linked))

    def test_design_limits_and_observations_have_separate_citations(self):
        m = mechanism(2024, 254, "Shooter")
        e = m["engineering"]
        limits = {metric["id"]: m["facts"][metric["fact"]] for metric in e["metrics"]
                  if metric["id"].startswith("launch-angle-")}
        self.assertEqual({key: (x["value"], x["unit"]) for key, x in limits.items()},
                         {"launch-angle-min": (10, "deg"), "launch-angle-max": (50, "deg")})
        self.assertTrue(all(x["basis"] == "team" and x["src"] for x in limits.values()))
        observations = [m["facts"][i] for i in e["evidence"]["facts"]]
        self.assertTrue(any("Newton finals" in x["text"] for x in observations))
        self.assertFalse(any(x in observations for x in limits.values()))

    def test_climb_estimates_retain_both_configurations(self):
        m = mechanism(2025, 1678, "Climber")
        times = [m["facts"][metric["fact"]] for metric in m["engineering"]["metrics"]
                 if metric["id"] == "climb-time"]
        self.assertEqual({(f["value"], f["unit"]) for f in times}, {(10, "s"), (20, "s")})
        self.assertIn("championship", next(f["text"] for f in times if f["value"] == 10))
        self.assertIn("first version", next(f["text"] for f in times if f["value"] == 20))
        self.assertEqual(m["engineering"]["evidence"]["grade"], "C")

    def test_double_intakes_do_not_imply_a_measured_turn(self):
        robot = load(ROOT / "data/robots/2022/67.json")
        self.assertFalse(any(metric["id"] == "pickup-rotation" for m in robot["functions"]
                             for metric in m.get("engineering", {}).get("metrics", [])))
