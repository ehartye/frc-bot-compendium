"""Regression checks for stable IDs, citation export and type filtering."""

import contextlib
import io
import json
import unittest

from compendium import ROOT, examples, find, load, seasons, type_errors


class DesignTypeContract(unittest.TestCase):
    def setUp(self):
        self.robot = load(ROOT / "data/robots/2019/254.json")
        self.season = seasons()[2019]

    def test_example_preserves_description_and_exposes_type_evidence(self):
        mechanism = self.robot["functions"][0]
        example = next(examples(self.robot, self.season))
        self.assertEqual(example["id"], "2019-254/drivetrain")
        self.assertEqual(example["type"], mechanism["type"])
        self.assertEqual(example["type_ids"], ["differential-drive"])
        [design_type] = example["design_types"]
        [evidence] = design_type["evidence"]
        fact = mechanism["facts"][0]
        self.assertEqual(evidence["text"], fact["text"])
        self.assertEqual(evidence["basis"], fact["basis"])
        self.assertEqual(evidence["sources"], [self.robot["sources"][sid]["url"] for sid in fact["src"]])

    def test_empty_type_array_remains_discoverable_by_job(self):
        self.robot["functions"][0]["design_types"] = []
        example = next(examples(self.robot, self.season))
        self.assertEqual(example["functions"], ["drive"])
        self.assertEqual(example["type_ids"], [])

    def test_existing_unclassified_record_can_still_compile(self):
        self.robot["functions"][0].pop("design_types")
        self.assertEqual(next(examples(self.robot, self.season))["type_ids"], [])

    def test_validation_rejects_unknown_type_and_invalid_evidence(self):
        mechanism = self.robot["functions"][0]
        mechanism["design_types"] = [
            {"id": "unknown-type", "facts": [0]},
            {"id": "differential-drive", "facts": [True]},
            {"id": "differential-drive", "facts": [5]},
        ]
        errors = list(type_errors(mechanism))
        self.assertTrue(any("unknown design type" in error for error in errors))
        self.assertTrue(any("duplicate design type" in error for error in errors))
        self.assertEqual(sum("valid zero-based" in error for error in errors), 2)

    def test_cli_combines_type_season_and_job(self):
        output = io.StringIO()
        args = ["--type", "differential-drive", "--function", "drive", "--season", "2019", "--limit", "30"]
        with contextlib.redirect_stdout(output):
            find(args)
        rows = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertIn("2019-254/drivetrain", {row["id"] for row in rows})
        for row in rows:
            self.assertIn("differential-drive", row["type_ids"])
            self.assertIn("drive", row["functions"])
            self.assertEqual(row["season"], 2019)


if __name__ == "__main__":
    unittest.main()
