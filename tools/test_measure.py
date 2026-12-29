import json
import math
from pathlib import Path
import struct
import unittest

import measure


def recipe(name):
    return json.loads((Path(__file__).resolve().parents[1] / "examples" / "measure"
                       / (name + ".json")).read_text(encoding="utf-8"))


class Measurements(unittest.TestCase):
    def test_ideal_motion(self):
        r = dict(motor_free_rpm=6000, motor_rev_per_output_rev=10)
        self.assertEqual(measure.motion(r), dict(basis="ideal unloaded estimate",
                                                 output_rpm=600, angular_deg_s=3600))
        self.assertAlmostEqual(measure.motion(dict(r, diameter_m=.1))["linear_m_s"], math.pi)
        self.assertAlmostEqual(measure.motion(dict(r, travel_m_per_output_rev=.4))["linear_m_s"], 4)
        for invalid in [dict(diameter_m=.1, travel_m_per_output_rev=.4), dict(motor_command_rpm=100),
                        dict(motor_rev_per_output_rev=0), dict(motor_free_rpm=True), dict(diameter_m=-1)]:
            with self.assertRaises(ValueError):
                measure.motion(r | invalid)

    def test_cargo_intake_two_reductions(self):
        result = measure.roller(recipe("legacy/2019-33-cargo-floor-intake"))
        self.assertAlmostEqual(result["roller_rpm"], 18730 / 3 * 12 / 24)
        self.assertAlmostEqual(result["rim_m_s"], 8.303, places=3)

    def test_roller_shaft_reference(self):
        r = dict(motor_free_rpm=6000, motor_rev_per_roller_rev=5)
        self.assertEqual(measure.roller(r), dict(basis="ideal unloaded estimate", roller_rpm=1200))
        self.assertAlmostEqual(measure.roller(dict(r, diameter_m=.05))["rim_m_s"], math.pi)
        self.assertAlmostEqual(measure.roller(dict(surface_speed_mps=math.pi, diameter_m=.05))["roller_rpm"], 1200)
        command = measure.roller(dict(motor_command_rpm=600, motor_rev_per_roller_rev=.5,
                                      assumed_diameter_m=.05))
        self.assertAlmostEqual(command["hypothetical_rim_m_s"], math.pi)
        self.assertNotIn("rim_m_s", command)
        self.assertEqual(command["basis"], "command")
        for bad in (dict(r, roller_command_rpm=1), dict(r, diameter_m=0), dict(r, motor_rev_per_roller_rev=True),
                    dict(roller_command_rpm=1, motor_rev_per_roller_rev=2), dict(duty=.5),
                    dict(r, assumed_diameter_m=.02, diameter_m=.02)):
            with self.assertRaises(ValueError):
                measure.roller(bad)

    def test_log(self):
        # Two-byte times, little-endian double and a finish marker.
        start = struct.pack("<BII", 0, 1, 1) + b"x" + struct.pack("<I", 6) + b"double" + bytes(4)
        header = b"WPILOG\x00\x01" + bytes(4)
        log = header + bytes([0, 0, len(start), 0]) + start
        for t, value in ((700, -1.), (300, 7.)):
            log += struct.pack("<BBBHd", 16, 1, 8, t, value)
        log += bytes([0, 0, 5, 0, 1, 1, 0, 0, 0])
        series = measure.channels(log, ["x"])["x"]
        self.assertEqual(series, [(300, 7.), (700, -1.)])
        self.assertEqual(measure.window(series, 300, 700)["sample_median"], 3)
        for bad in (log[:-1], b"", log[2:]):
            with self.assertRaises(ValueError):
                measure.channels(bad, ["x"])
        with self.assertRaises(ValueError):
            measure.channels(log, ["bad"])

    def test_paired_not_individual_peaks(self):
        series = {"a": [(100, 100)], "b": [(100, 200)],
                  "x": [(110, 100), (120, 50), (130, 95)],
                  "y": [(110, 20), (120, 200), (130, 190)]}
        q = dict(pairs=[["a", "x"], ["b", "y"]], fraction=.95, window_us=[100, 130])
        self.assertEqual(measure.spinup(series, q)["first_us"], 130)
        with self.assertRaises(ValueError):
            measure.spinup(dict(series, x=[(110, False), (130, True)]), q)
        with self.assertRaises(ValueError):
            measure.spinup(series, dict(q, window_us=[100, 120]))
        series["a"].append((118, 99))
        with self.assertRaises(ValueError):
            measure.spinup(series, q)

    def test_position_response(self):
        q = dict(window_us=[100, 160], goal="g", sensor="x", max_initial_lag_us=2)
        series = {"g": [(100, 100)], "x": [(102, 60), (120, 96), (140, 98), (160, 90)]}
        up = measure.position_response(series, q)
        self.assertEqual((up["threshold"], up["preceding"], up["first"]),
                         (98, (120, 96), (140, 98)))
        down = measure.position_response({"g": [(100, 0)], "x": [(100, 60), (150, 2)]}, q)
        self.assertEqual((down["threshold"], down["seconds"]), (3, .00005))
        for override in (dict(g=[]), dict(g=[(100, 100), (110, 98)]),
                         dict(g=[(100, 60)]), dict(g=[(100, 130)]), dict(x=[]),
                         dict(x=[(103, 60), (110, 99)]), dict(x=[(100, True), (120, 100)])):
            with self.assertRaises(ValueError):
                measure.position_response(dict(series, **override), q)

    def test_video(self):
        r = recipe("flight")
        self.assertAlmostEqual(measure.video(r)["projected_m_s"], 5.56, places=2)
        samples = [[0, 0, 0, 0, 0], [.5, 10, 10, 4, 2], [1, 20, 20, 8, 4]]
        v = measure.video(dict(r, samples=samples, reference_px=10, reference_m=1))
        self.assertEqual(v["projected_m_s"], 2)
        self.assertLess(v["sensitivity_m_s"][0], 2)
        self.assertGreater(v["sensitivity_m_s"][1], 2)
        for override in (dict(width_error_px=28), dict(samples=samples[::-1]),
                         dict(reference_m=float("nan"))):
            with self.assertRaises(ValueError):
                measure.video(dict(r, **override))

    def test_simulation(self):
        r = recipe("launcher")
        cases = measure.simulate(r)["cases"]
        self.assertEqual(len(cases), 9)
        self.assertAlmostEqual(cases[4]["modeled_exit_m_s"], 10.77252, places=5)
        # Static hood, ideal contact gives half the rim speed.
        at_half = measure.simulate(dict(r, opposed_surface_ratio=0, transfer=[1]))["cases"][0]
        self.assertEqual(at_half["modeled_exit_m_s"], at_half["rim_m_s"]/2)
        with self.assertRaises(ValueError):
            measure.simulate(dict(r, motor_rpm=[math.inf]))

    def test_public_examples(self):
        import compendium
        import motion
        robot = next(r for r in compendium.robots().values() if r["id"] == "2024-6328")
        examples = list(compendium.examples(robot, compendium.seasons()[2024]))
        shooter = next(e for e in examples if e["id"] == "2024-6328/shooter")
        values = motion.measurements(shooter, "performance")
        self.assertEqual([o["value_si_or_deg"] for o in values["prespin-95-time"]], [.78, .96])
        self.assertNotIn("launch-speed", motion.measurements(shooter, "launch"))
