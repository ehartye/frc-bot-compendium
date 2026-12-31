"""Tests for archetype-search/v1 clustering, cutoff, metric separation, and co-packaging checks."""
import json
import subprocess
import sys
import unittest

import archetypes
import compendium


class ValidationTest(unittest.TestCase):
    def test_defaults_and_echoed_request(self):
        """Defaults for grades and limit are echoed while knees are never mutated with derived fields."""
        raw = {
            "schema": archetypes.SCHEMA,
            "before": 2026,
            "piece": {"shape": "sphere", "diameter_mm": 150},
            "knees": {"unload_s_per_piece": 0.5},
        }
        rep = archetypes.report(raw)
        self.assertEqual(rep["request"]["grades"], ["A", "B", "C"])
        self.assertEqual(rep["request"]["limit"], 5)
        self.assertEqual(rep["request"]["knees"], {"unload_s_per_piece": 0.5})
        self.assertNotIn("throughput_per_s", rep["request"]["knees"])

    def test_invalid_requests_rejected(self):
        """Schema validation rejects unknown keys, bad cutoffs, booleans, non-slugs, and duplicate proposal IDs."""
        base = {"schema": archetypes.SCHEMA, "before": 2026, "piece": {"shape": "sphere"}}
        bad_cases = [
            base | {"schema": "design-fit/v1"},
            base | {"extra": 1},
            base | {"before": True},
            base | {"before": 999},
            base | {"grades": []},
            base | {"grades": ["Z"]},
            base | {"limit": 0},
            base | {"limit": 13},
            base | {"piece": {}},
            base | {"piece": {"diameter_mm": -5}},
            base | {"piece": {"shape": "   "}},
            base | {"piece": {"diameter_mm": float("nan")}},
            base | {"tolerances": {"diameter_mm": 10}},
            base | {"conditions": ["Bad Slug"]},
            base | {"conditions": [f"c-{i}" for i in range(17)]},
            base | {"knees": {"unknown": 1}},
            base | {"proposals": [{"id": "a"}]},
            base | {"proposals": [{"id": "a", "mechanisms": ["winch"]}, {"id": "a", "mechanisms": ["winch"]}]},
            base | {"proposals": [{"id": f"p-{i}", "mechanisms": ["winch"]} for i in range(11)]},
        ]
        for case in bad_cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                archetypes.report(case)


class ArchetypeSearchTest(unittest.TestCase):
    def test_cli_json_roundtrip_and_private_clean(self):
        """CLI reads UTF-8 JSON on stdin, emits valid JSON without NaN, and stays free of private paths."""
        req = {
            "schema": archetypes.SCHEMA,
            "before": 2026,
            "piece": {"shape": "sphere", "diameter_mm": 241.3},
            "conditions": ["floor", "driving"],
            "knees": {"drive_m_s": 4.2, "unload_s_per_piece": 0.5, "max_height_m": 1.2},
            "limit": 3,
        }
        proc = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(compendium.ROOT / "tools/discovery.py"), "archetypes", "--json"],
            input=json.dumps(req), capture_output=True, text=True, check=True,
        )
        rep = json.loads(proc.stdout)
        self.assertEqual(rep["schema"], archetypes.SCHEMA)
        self.assertLessEqual(len(rep["families"]), 3)
        self.assertTrue(rep["tests"])
        self.assertIsNone(compendium.PRIVATE.search(proc.stdout))
        for fam in rep["families"]:
            self.assertEqual(fam["knee_comparisons"]["throughput_per_s"]["derived_from"], "unload_s_per_piece")
            self.assertEqual(fam["knee_comparisons"]["max_height_m"]["status"], "unknown_in_family")
            for season in fam["seasons"]:
                self.assertLess(season, 2026)
            for band in fam["metric_bands"].values():
                self.assertTrue(band["sources"])
                self.assertTrue(all(u.startswith(("http://", "https://")) for u in band["sources"]))
            for ex in fam["exemplars"]:
                self.assertLess(ex["season"], 2026)
                for items in ex["tradeoffs"].values():
                    for item in items:
                        self.assertTrue(item["sources"])
                        self.assertTrue(all(u.startswith(("http://", "https://")) for u in item["sources"]))

    def test_cutoff_excludes_future_seasons_and_empty_2000(self):
        """Strict season < before filtering hides 2024 torus before 2024 and returns empty corpus for before=2000."""
        empty = archetypes.report({"schema": archetypes.SCHEMA, "before": 2000, "piece": {"shape": "sphere", "diameter_mm": 180}})
        self.assertEqual(empty["corpus"]["robots_considered"], 0)
        self.assertEqual(empty["families"], [])
        self.assertFalse(empty["corpus"]["shape_fallback_used"])
        self.assertTrue(empty["gaps"])

        before_2024 = archetypes.report({"schema": archetypes.SCHEMA, "before": 2024, "piece": {"shape": "torus", "outer_diameter_mm": 355}})
        self.assertEqual(before_2024["corpus"]["exact_shape_matches"], 0)
        self.assertTrue(before_2024["corpus"]["shape_fallback_used"])
        self.assertTrue(all(y < 2024 for y in before_2024["corpus"]["seasons_matched"]))
        self.assertTrue(all(not f["shape_matched"] for f in before_2024["families"]))
        self.assertTrue(any("exact_shape_matches: 0 for 'torus' before 2024" in g for g in before_2024["gaps"]))

        before_2025 = archetypes.report({"schema": archetypes.SCHEMA, "before": 2025, "piece": {"shape": "torus", "outer_diameter_mm": 355}})
        self.assertGreater(before_2025["corpus"]["exact_shape_matches"], 0)
        self.assertFalse(before_2025["corpus"]["shape_fallback_used"])
        self.assertEqual(before_2025["corpus"]["seasons_matched"], [2024])
        self.assertTrue(all(f["shape_matched"] for f in before_2025["families"]))

    def test_spec_and_measured_drive_speed_stay_separate(self):
        """free-speed and drive-gear-spec populate drive_spec_m_s (spec_only) and never leak into drive_m_s."""
        rec = next(r for r in compendium.robots().values() if r["id"] == "2022-254")
        metrics = archetypes._extract_metrics(rec, ["A", "B", "C"])
        self.assertNotIn("drive_m_s", metrics)
        self.assertIn("drive_spec_m_s", metrics)
        self.assertTrue(all(e.get("spec_only") for e in metrics["drive_spec_m_s"]))

        gap_rec = next(r for r in compendium.robots().values() if r["id"] == "2017-1986")
        gap_metrics = archetypes._extract_metrics(gap_rec, ["A", "B", "C"])
        self.assertTrue(any(e.get("source_metric") == "playback-shot-gap" for e in gap_metrics["throughput_per_s"]))

    def test_group_spacing_cannot_establish_ball_throughput(self):
        robot = next(r for r in compendium.robots().values() if r["id"] == "2026-1114")
        metrics = archetypes._extract_metrics(robot, ["A", "B", "C"])
        self.assertNotIn("throughput_per_s", metrics)

    def test_proposal_co_packaging_statuses(self):
        """Checks supported_single_robot, split_across_robots (Frankenstein), exceeds_historical_band, and unseen elements."""
        rep = archetypes.report({
            "schema": archetypes.SCHEMA,
            "before": 2026,
            "piece": {"shape": "sphere", "diameter_mm": 240},
            "proposals": [
                {"id": "ok", "mechanisms": ["roller-contact", "flywheel-launcher"], "targets": {"drive_m_s": 3.0}},
                {"id": "too-fast", "mechanisms": ["roller-contact", "flywheel-launcher"], "targets": {"drive_m_s": 12.0}},
                {"id": "frankenstein", "mechanisms": ["vacuum-gripper", "flywheel-launcher"]},
                {"id": "unseen", "mechanisms": ["nonexistent-mechanism"]},
            ],
        })
        by_id = {p["id"]: p for p in rep["proposal_checks"]}
        self.assertEqual(by_id["ok"]["co_packaging_status"], "supported_single_robot")
        self.assertGreater(by_id["ok"]["single_robot_mechanism_matches"], 0)
        self.assertTrue(by_id["ok"]["supporting_robots"])
        self.assertEqual(by_id["too-fast"]["co_packaging_status"], "exceeds_historical_band")
        self.assertTrue(by_id["too-fast"]["warnings"])
        self.assertEqual(by_id["frankenstein"]["co_packaging_status"], "split_across_robots")
        self.assertEqual(by_id["frankenstein"]["single_robot_mechanism_matches"], 0)
        self.assertTrue(by_id["frankenstein"]["supporting_robots"])
        self.assertEqual(by_id["unseen"]["co_packaging_status"], "insufficient_historical_metrics")
        self.assertEqual(by_id["unseen"]["single_robot_mechanism_matches"], 0)

    def test_grade_filtering_excludes_unverified_metrics(self):
        """Hopper capacities graded D are omitted when request grades are A/B/C."""
        rec_d = next(r for r in compendium.robots().values() if r["id"] == "2026-2481")
        self.assertNotIn("hopper_capacity", archetypes._extract_metrics(rec_d, ["A", "B", "C"]))
        self.assertIn("hopper_capacity", archetypes._extract_metrics(rec_d, ["A", "B", "C", "D"]))

    def test_private_regex_clean_on_source_files(self):
        """New module, tests, and docs contain no private vault or local machine patterns."""
        for rel in ("tools/archetypes.py", "tools/test_archetypes.py", "docs/archetypes.md"):
            text = (compendium.ROOT / rel).read_text(encoding="utf-8")
            self.assertIsNone(compendium.PRIVATE.search(text), rel)


if __name__ == "__main__":
    unittest.main()
