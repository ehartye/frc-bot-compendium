import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import compendium
import motion


class MotionTest(unittest.TestCase):
    def test_filter_mixed_samples_and_require_companion(self):
        robot = compendium.load(compendium.ROOT / "data/robots/2025/341.json")
        examples = list(compendium.examples(robot, compendium.seasons()[2025]))
        for origin, speed in (("unknown", 5.91312), ("reported", 4.8)):
            args = motion.parser().parse_args(["performance", "drive-speed", "--target", "4.8",
                                               "--value-evidence", origin])
            groups = motion.search(examples, args, motion.requirements(args)[0])
            hit, = [h for rows in groups.values() for h in rows]
            sample, = hit["reported"]["drive-speed"]
            self.assertEqual((sample["evidence"], sample["value_si_or_deg"]), (origin, speed))
            self.assertEqual(hit["comparison"]["drive-speed"]["nearest"], sample)
        robot = compendium.load(compendium.ROOT / "data/robots/2024/6328.json")
        examples = list(compendium.examples(robot, compendium.seasons()[2024]))
        for extra, expected in (([], True), (["--speed-m-s", "12"], False)):
            args = motion.parser().parse_args(["launch", "--range-m", "3", "--evidence", "reported",
                                               "--include-unverified", *extra])
            self.assertEqual(any(motion.search(examples, args, motion.requirements(args)[0]).values()), expected)

    def test_controller_name_and_load_are_not_command_bounds(self):
        for text, bound in [("Spark MAX velocity request. Speed under load unknown.", False),
                            ("Speed under compression is unknown.", False),
                            ("Spark MAX maximum request", True), ("Under 1000 rpm", True)]:
            with self.subTest(text=text):
                key = "roller-motor-rpm-command"
                fact = dict(text=text, part="fact", basis="team", unit="rpm", value=1000)
                e = dict(engineering=dict(metrics=[dict(id=key, fact=0)]), claims=[fact])
                self.assertEqual(motion.measurements(e, "performance")[key][0]["endpoint_or_bound"], bound)

    def test_cad_provenance_and_tolerance(self):
        cad = dict(sha256="a"*64, member="models/test.glb", locator="node 4",
                   frame="scene axes", method="vertex span", limit="mesh only")
        fact = dict(text="Maximum X span", value=100, unit="mm", basis="inference", cad=cad, src=["model"])
        mechanism = dict(facts=[fact], engineering=dict(metrics=[dict(id="cad-x", fact=0)]))
        self.assertEqual(list(compendium.engineering_errors(mechanism)), [])
        claim = compendium.example_claim(fact, "fact", {"model": {"url": "https://example.org/model"}})
        self.assertEqual(claim["cad"], cad)
        values = motion.measurements(dict(claims=[claim], **mechanism), "performance")
        self.assertFalse(values["cad-x"][0]["endpoint_or_bound"])
        self.assertEqual(motion.compare("cad-x", (105, 105), values["cad-x"], 5)["status"], "near")
        for field, bad in (("sha256", "abc"), ("member", "../test"), ("member", "C:/test"),
                           ("frame", ""), ("limit", None)):
            self.assertTrue(list(compendium.cad_errors("cad-x", fact | {"cad": cad | {field: bad}})))
        for bad in ({"unit": "m"}, {"value": -1}, {"basis": "team"}, {"cad": None}):
            self.assertTrue(list(compendium.cad_errors("cad-x", fact | bad)))
        self.assertTrue(list(compendium.cad_errors("cad-teeth", fact | {"unit": "count", "value": 1.5})))

    def test_joint_limits_and_free_speed_are_partial(self):
        for key, unit, value, target in [
            ("angular-speed-limit", "rad/s", math.pi, 180),
            ("angular-free-speed", "deg/s", 180, 180),
            ("linear-speed-limit", "in/s", 10, .254),
            ("linear-free-speed", "m/s", 2, 2),
            ("cable-free-speed", "m/s", 2, 2),
            ("free-speed", "ft/s", 10, 3.048),
            ("output-free-rpm", "rpm", 100, 100),
        ]:
            e = dict(id="2022-1/test", season=2022, type="test", type_ids=[], pieces=[], kind="mechanism",
                     claims=[dict(part="fact", text="Model", value=value, unit=unit, basis="inference")],
                     engineering=dict(evidence=dict(grade="A"), metrics=[
                         dict(id=key, fact=0), dict(id="drive-speed", fact=0)]))
            args = motion.parser().parse_args(["performance", key, "--target", str(target), "--margin", "0"])
            targets, _ = motion.requirements(args)
            hit, = motion.search([e], args, targets)["partial"]
            self.assertEqual(list(motion.measurements(e, "performance")), [key])
            self.assertEqual(list(hit["reported"]), [key])

    def test_roller_estimate_stays_separate(self):
        e = {"claims": [dict(part="fact", text="Unloaded", value=3, unit="m/s", basis="inference")],
             "engineering": {"metrics": [dict(id="roller-free-speed", fact=0), dict(id="roller-speed", fact=0)]}}
        values = motion.measurements(e, "performance")
        self.assertEqual(list(values), ["roller-free-speed"])
        comparison = motion.compare("roller-free-speed", (3, 3), values["roller-free-speed"], 0)
        self.assertEqual(comparison["status"], "endpoint near")
        e.update(id="2022-1/roller", season=2022, type="roller", type_ids=[], pieces=[], kind="mechanism")
        e["engineering"]["evidence"] = dict(grade="D")
        e["engineering"]["metrics"].append(dict(id="roller-speed-command", fact=0))
        for key, group in (("roller-free-speed", "partial"), ("roller-speed-command", "near")):
            args = motion.parser().parse_args(["performance", key, "--target", "3", "--margin", "0"])
            targets, _ = motion.requirements(args)
            self.assertFalse(any(motion.search([e], args, targets).values()))
            args.include_unverified = True
            hit, = motion.search([e], args, targets)[group]
            self.assertEqual(list(hit["reported"]), [key])

    def test_discovery_provider_matches_standalone_from_another_directory(self):
        tools = Path(__file__).resolve().parent
        with TemporaryDirectory() as cwd:
            def run(*command):
                return subprocess.run([sys.executable, *command], cwd=cwd, capture_output=True, encoding="utf-8")

            for query in ("performance climb-time --target 7 --margin 0",
                          "lift --travel-m 1.05 --time-s .4 --time-tol-s .05 --travel-tol-m .05",
                          "launch --range-m 4 --range-tol-m .5 --shape sphere --angle-deg 30 60 "
                          "--type flywheel-launcher"):
                flags = [*query.split(), "--before", "2024", "--limit", "1", "--json"]
                direct = run(tools / "motion.py", *flags)
                provider = run(tools / "discovery.py", "motion", *flags)
                self.assertEqual(provider.returncode, 0, provider.stderr)
                self.assertEqual(json.loads(provider.stdout), json.loads(direct.stdout))
                report = json.loads(provider.stdout)
                self.assertNotIn("command", report["request"])
                groups = report["precedents"]
                self.assertTrue(all(len(rows) <= 1 for rows in groups.values()))
                self.assertTrue(all(int(row["id"][:4]) < 2024 for rows in groups.values() for row in rows))
                hit = (groups["near"] or groups["partial"])[0]
                self.assertEqual(hit["season"], int(hit["id"][:4]))
                self.assertIsInstance(hit["type_ids"], list)
                if report["request"]["type"]:
                    self.assertIn(report["request"]["type"], hit["type_ids"])
                self.assertTrue(hit["grade_facts"][0]["sources"])

            invalid = run(tools / "discovery.py", "motion", "lift", "--travel-m", "1", "--before", "0", "--json")
            self.assertEqual((invalid.returncode, invalid.stdout), (2, ""))
            self.assertIn("positive season", invalid.stderr)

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
        self.assertNotIn("2023-254/elevator", find("lift --travel-m 1.05 --time-s .41 --time-tol-s 0")["near"])
        self.assertIn("2023-254/elevator", find(lift+" --piece cube --shape cube")["near"])
        self.assertFalse(any(find(lift+" --piece cube --shape cone").values()))
        self.assertNotIn("2023-254/elevator", find(lift+" --travel-tol-m .001")["near"])

    def test_performance_and_control_tables(self):
        seasons = compendium.seasons()
        examples = [e for r in compendium.robots().values() for e in compendium.examples(r, seasons[r["season"]])]

        def find(command):
            args = motion.parser().parse_args((command+" --limit 100").split())
            motion.validate(args)
            hits = motion.search(examples, args, motion.requirements(args)[0])
            return {key: {hit["id"]: hit for hit in group} for key, group in hits.items()}

        self.assertIn("2022-6800/climber", find("performance climb-time --target 7 --margin 0")["near"])
        self.assertIn("2024-1690/swerve-drive", find("performance drive-speed --target 5.6")["partial"])
        self.assertIn("2024-254/intake", find("performance roller-speed --target 4.572 --margin 0")["near"])
        self.assertIn("2026-2910/shooter", find("performance shot-rate --target 34")["partial"])
        self.assertIn("2022-254/shooter", find("performance angle-travel --target 35")["near"])
        spec = find("performance drive-gear-spec --target 5.97408 --margin 0 --include-unverified")
        self.assertEqual(len(spec["near"]["2017-254/drivetrain"]["reported"]["drive-gear-spec"]), 2)
        self.assertIn("2017-254/dual-shooters", find("performance shooter-speed-spec --target 3500")["near"])
        free = find("performance free-speed --target 5.4864 --margin 0 --include-unverified")
        self.assertIn("2022-254/drivebase", free["partial"])
        self.assertIn("2024-3467/drivebase", free["partial"])
        self.assertFalse(free["near"])
        playback = find("performance playback-shot-gap --target .54 --margin .01")
        pair = playback["near"]["2021-5813/two-position-shooter"]
        self.assertEqual(len(pair["reported"]["playback-shot-gap"]), 2)
        self.assertNotIn("2021-5813/two-position-shooter", find("performance shot-rate --target 2")["near"])
        volley = "2020-4910/power-cell-volley"
        burst = find("performance playback-shot-gap --target .38 --margin .02")["near"][volley]
        samples = burst["reported"]["playback-shot-gap"]
        self.assertEqual([v["value_si_or_deg"] for v in samples], [.367, .4])
        self.assertTrue(all(v["approximate"] and "&t=44s" in v["fact"]["sources"][0]
                            for v in samples))
        self.assertNotIn(volley, find("performance shot-rate --target 2.5")["near"])
        for key, example, target, marker in [
            ("deploy-time", "2020-188/climber-deployment", .5, "&t=131s"),
            ("climb-time", "2020-2338/chassis-lift", 1.8, "&t=143s"),
        ]:
            playback = "playback-" + key
            hit = find(f"performance {playback} --target {target} --margin 0")["near"][example]
            sample, = hit["reported"][playback]
            self.assertTrue(sample["approximate"])
            self.assertIn(marker, sample["fact"]["sources"][0])
            self.assertEqual(hit["evidence"]["grade"], "C")
            real = find(f"performance {key} --target {target} --margin 0")
            self.assertFalse(any(example in group for group in real.values()))
        gaps = find("performance playback-shot-gap --target .125 --margin 0")
        onboard = gaps["near"]["2020-5172/onboard-volley"]["reported"]["playback-shot-gap"]
        self.assertEqual([v["value_si_or_deg"] for v in onboard], [.125, .438, .167, .563])
        self.assertTrue(all(v["approximate"] and "AdzT63PTd1c&t=102s" in v["fact"]["sources"][0]
                            for v in onboard))
        pickup = find("performance playback-transfer-time --target .7 --margin 0")["near"]
        self.assertEqual(pickup["2018-2590/cube-pickup"]["evidence"]["grade"], "C")
        release = find("performance playback-release-time --target .25 --margin 0")
        sample, = release["near"]["2018-1796/switch-release"]["reported"]["playback-release-time"]
        self.assertTrue(sample["approximate"])
        self.assertIn("9rER1JJaBig&t=44s", sample["fact"]["sources"][0])
        self.assertNotIn("2018-1796/switch-release", pickup)
        line = find("performance playback-line-time --target .56 --margin 0")
        exit_hit = line["near"]["2019-254/platform-exit"]
        sample, = exit_hit["reported"]["playback-line-time"]
        self.assertTrue(sample["approximate"] and not sample["endpoint_or_bound"])
        self.assertIn("&t=9s", sample["fact"]["sources"][0])
        speed = find("performance drive-speed --target .56")
        self.assertFalse(any(exit_hit["id"] in group for group in speed.values()))
        for key, mechanism, expected in (
            ("playback-lift-time", "2015-1678/stack-lift", [.80, .80, .81]),
            ("playback-release-time", "2016-1241/boulder-release", [.07, .05]),
            ("playback-lift-time", "2019-1325/cargo-lift", [.40, .60]),
            ("playback-retract-time", "2023-1678/intake", [.60, .54]),
            ("playback-lift-time", "2023-2056/arm", [.50, .40]),
            ("playback-lift-time", "2024-1706/elevator-and-carriage", [.66]),
            ("playback-retract-time", "2024-1706/elevator-and-carriage", [.70]),
            ("playback-deploy-time", "2025-1690/intake", [.27]),
            ("playback-retract-time", "2025-1690/intake", [.20]),
            ("playback-shot-group-gap", "2026-1114/roller-elevator-and-drum-shooter", [.24, .06]),
            ("playback-shot-gap", "2026-7769/shooter", [.08, .13]),
            ("playback-release-time", "2023-5727/intake", [.24, .17]),
            ("playback-lift-time", "2025-3005/elevator", [.77, .73]),
            ("playback-shot-gap", "2026-6329/drum-shooter", [.07, .06, .10]),
        ):
            hit = find(f"performance {key} --target {expected[0]} --margin 0")["near"][mechanism]
            samples = hit["reported"][key]
            self.assertEqual([s["value_si_or_deg"] for s in samples], expected)
            self.assertTrue(all(s["approximate"] and not s["endpoint_or_bound"]
                                and "&t=" in s["fact"]["sources"][0] for s in samples))
            if mechanism in {"2023-5727/intake", "2015-1678/stack-lift", "2023-1678/intake",
                             "2023-2056/arm", "2016-1241/boulder-release"}:
                self.assertEqual(len({s["fact"]["sources"][0] for s in samples}), len(expected))
        individual = find("performance playback-shot-gap --target .24 --margin 0")
        self.assertNotIn("2026-1114/roller-elevator-and-drum-shooter", individual["near"])
        for metric, excluded, target, example in (
            ("ascent", "crossing", 1, "2016-1241/ramp-crossing"),
            ("retract", "deploy", .53, "2020-4911/intake-stow"),
            ("release", "transfer", .18, "2018-1114/switch-ejections"),
        ):
            key = f"playback-{metric}-time"
            match = find(f"performance {key} --target {target} --margin 0")["near"][example]
            self.assertEqual(match["evidence"]["grade"], "C")
            samples = match["reported"][key]
            self.assertTrue(all(s["approximate"] and not s["endpoint_or_bound"] for s in samples))
            if metric == "release":
                self.assertEqual([s["fact"]["sources"][0].split("&t=")[1] for s in samples],
                                 ["5s", "14s"])
            other = find(f"performance playback-{excluded}-time --target {target}")
            self.assertFalse(any(example in group for group in other.values()))
        for metric, target, example, group, expected in (
            ("drive-ramp-command", .25, "2015-624/drivebase", "near", [.25, .25]),
            ("linear-speed-limit", 3, "2018-2767/drive", "partial", [3.5, 3.0]),
        ):
            query = f"performance {metric} --target {target} --margin 0"
            self.assertFalse(any(example in hits for hits in find(query).values()))
            hit = find(query + " --include-unverified")[group][example]
            self.assertEqual(hit["evidence"]["grade"], "D")
            self.assertEqual([s["value_si_or_deg"] for s in hit["reported"][metric]], expected)
        rpm = find("performance shooter-speed --target 2500 --margin 0")
        self.assertEqual(rpm["partial"]["2022-1678/shooter"]["comparison"]["shooter-speed"]["interval"],
                         [2050, 3150])
        self.assertTrue(rpm["partial"]["2022-1771/turreted-shooter"]["reported"]["shooter-speed"][0]["approximate"])
        turret = find("performance turret-speed --target 600 --margin 0 --include-unverified")
        self.assertIn("2022-118/turret", turret["partial"])
        self.assertIn("2022-1706/move-and-shoot", find("performance drive-speed --target 3 --margin 0")["partial"])
        burst = find("performance shot-rate --target 2 --margin 0 --before 2023")
        self.assertIn("2022-27/launcher-with-automatic-aim", burst["near"])
        self.assertIn("2017-254/dual-shooters", burst["outside"])
        climb = find("performance climb-time --target 5.5 --margin 0")
        hit = climb["partial"]["2022-118/climb-rotary-joint"]
        self.assertEqual(hit["comparison"]["climb-time"]["interval"], [5, 6])
        self.assertTrue(hit["reported"]["climb-time"][0]["approximate"])
        control = "2024-6328/arm-angle-by-distance"
        launch = "launch --range-m 9 --range-tol-m 0"
        self.assertNotIn(control, find(launch)["partial"])
        leads = find(launch+" --include-unverified")
        self.assertIn(control, leads["partial"])
        self.assertIn("2024-6328/shooter", leads["outside"])
        self.assertFalse(leads["near"])

    def test_performance_units_and_interval_sources(self):
        e = {"claims": [dict(part="fact", text="Deployment", value=250, unit="ms", basis="team")],
             "engineering": {"metrics": [dict(id="deploy-time", fact=0)]}}
        self.assertEqual(motion.measurements(e, "performance")["deploy-time"][0]["value_si_or_deg"], .25)
        e["engineering"]["metrics"][0]["id"] = "position-95-time"
        self.assertEqual(motion.measurements(e, "performance")["position-95-time"][0]["value_si_or_deg"], .25)
        e["engineering"]["metrics"][0]["id"] = "deploy-time"
        e["claims"][0]["unit"] = "rpm"
        self.assertFalse(motion.measurements(e, "performance"))
        e["engineering"]["metrics"] = [dict(id="vision-rate-"+end, fact=i)
                                         for i, end in enumerate(("min", "max"))]
        e["claims"] = [dict(part="fact", text="Processing", value=n, unit="fps", basis="team", sources=["A"])
                       for n in (20, 30)]
        def compare():
            observations = motion.measurements(e, "performance")["vision-rate"]
            return motion.compare("vision-rate", (25, 25), observations, 0)["status"]
        self.assertEqual(compare(), "interval overlap")
        e["claims"][1]["sources"] = ["B"]
        self.assertEqual(compare(), "bound only")

    def test_combined_targets_have_a_single_citation_and_unambiguous_values(self):
        # A new combination needs human review for common load, variant and operating point.
        seasons = compendium.seasons()
        for robot in compendium.robots().values():
            for e in compendium.examples(robot, seasons[robot["season"]]):
                if e["kind"] != "mechanism":
                    continue
                for mode in ("lift", "launch"):
                    values = motion.measurements(e, mode)
                    if len(values) > 1:
                        points = [row for rows in values.values() for row in rows if not row["endpoint_or_bound"]]
                        if len(points) > 1:
                            self.assertEqual(len({tuple(p["fact"]["sources"]) for p in points}), 1, e["id"])
                            self.assertEqual(len({p["metric"] for p in points}), len(points), e["id"])

    def test_observation_punctuation_is_display_only(self):
        fact = dict(text="At full power.: 7 s", value=7, unit="s")
        self.assertEqual(motion.observation_text(fact), "At full power: 7 s")
        self.assertEqual(fact["text"], "At full power.: 7 s")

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
        for command in ["performance climb-time --target 1 --margin -1", "lift --travel-m nan", "lift --travel-m 0", "launch --range-m 1 --angle-deg 40 20",
                        "launch --range-m 1 --height-m 2", "launch --range-m 1 --entry-deg 15 30",
                        "launch --range-m 1 --speed-tol-m-s 0", "lift --travel-m 1 --time-tol-s .1",
                        "launch --range-m 1 --range-tol-m inf", "lift --travel-m 1 --travel-tol-m -.1",
                        "lift --travel-m 1 --limit 0", "launch --range-m 1 --angle-deg 0 90"]:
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

    def test_playback_transfer_is_separate_from_speed_and_cadence(self):
        example = {"claims": [dict(part="fact", text="Capture", value=250, unit="ms", basis="observation")],
                   "engineering": {"metrics": [dict(id="playback-transfer-time", fact=0)]}}
        values = motion.measurements(example, "performance")
        self.assertEqual(list(values), ["playback-transfer-time"])
        self.assertEqual(values["playback-transfer-time"][0]["value_si_or_deg"], .25)
        example["claims"][0]["unit"] = "m/s"
        self.assertFalse(motion.measurements(example, "performance"))

    def test_intake_torque_current_accepts_amperes(self):
        example = {"claims": [dict(part="fact", text="Window peak", value=25, unit="A", basis="observer")],
                   "engineering": {"metrics": [dict(id="intake-peak-torque-current", fact=0)]}}
        values = motion.measurements(example, "performance")
        self.assertEqual(values["intake-peak-torque-current"][0]["value_si_or_deg"], 25)
        example["claims"][0]["unit"] = "V"
        self.assertFalse(motion.measurements(example, "performance"))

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
        self.assertEqual(motion.compare("shot-distance", (3.048, 3.048), obs, 0)["status"], "near")
        self.assertEqual(motion.compare("shot-distance", (3.0480000001,)*2, obs, 0)["status"], "outside")
        e["claims"][0]["basis"] = "inference"
        self.assertEqual(motion.measurements(e, "launch"), {})
