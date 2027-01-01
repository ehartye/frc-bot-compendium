"""Verify the published benchmark offline, including the blind/evidence split."""
import json
import unittest
from unittest.mock import patch

import compendium
import design_fit
import historical as h


class Historical(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((h.ROOT / "report.json").read_text(encoding="utf8"))
        cls.cases = cls.report["cases"]
        cls.seasons = compendium.seasons()
        cls.robots = {r["id"]: r for r in compendium.robots().values()}

    def test_blind_tasks_and_evidence(self):
        self.assertEqual(self.report["schema"], "historical-benchmark/v1")
        self.assertEqual(len(self.cases), len(h.CHALLENGES))
        for i, case in enumerate(self.cases):
            task = h.brief(i, self.seasons)
            self.assertTrue(task.items() <= case.items())
            self.assertFalse(task.keys() & {"outcome", "scores", "rankings", "observations"})
            design_fit.validate(dict(schema="design-fit/v1", mechanism=case["job"],
                                     task=case["task"], tolerances=case["tolerances"]))
            self.assertEqual(case["before"], case["season"])
            self.assertTrue(case["outcome"]["sources"])
            self.assertEqual(set(case["rankings"]), set(h.MODES))
            for leads in case["rankings"].values():
                self.assertEqual(len({r["id"] for r in leads}), 5)
                for r in leads:
                    self.assertTrue(r["sources"])
                    self.assertLess(r["season"], case["before"])
                    self.assertTrue(r["id"].startswith(str(r["season"]) + "-"))
                    self.assertTrue(set(r["types"]) <= set(self.report["mechanismTypes"]))
            if case["prediction"]:
                for key in case["prediction"]["examples"]:
                    self.assertLess(int(key[:4]), case["before"])
                self.assertTrue(all(v["evidence"] == "observed" for v in case["observations"]))
            replay = task | {k: case[k] for k in ("prediction", "rankings", "eligible")}
            h.grade_case(replay, h.LABELS[i], self.seasons, self.robots, self.cases)
            self.assertEqual(replay, case)

    def test_motor_holdout(self):
        check = h.motor_check()
        self.assertEqual(check, self.report["motorCheck"])
        self.assertLess(check["season"], check["before"])
        fit = [r for r in check["trials"] if r["split"] == "fit"]
        tests = [r for r in check["trials"] if r["split"] == "test"]
        self.assertLess(max(r["end_us"] for r in fit), min(r["start_us"] for r in tests))
        self.assertEqual(sum(r["within"] for r in tests), 2)
        self.assertEqual(check["unit"], "rad/s")

    def test_no_semantic_fallback(self):
        with patch.object(h.discovery, "find", return_value=[]), patch.object(
                h.discovery, "hybrid", return_value=[{"match": {"mode": "bm25"}}]):
            with self.assertRaisesRegex(RuntimeError, "Semantic"):
                h.rank(self.cases[0], None, None, self.seasons)

    def test_paired_results(self):
        summary = h.summarize(self.cases)
        self.assertEqual(summary, self.report["summary"])
        self.assertEqual([s["first"] for s in summary.values()], [7, 7, 6, 6, 7])
        self.assertEqual([s["topFive"] for s in summary.values()], [7]*4 + [8])
        self.assertEqual(sum("absoluteError" in c for c in self.cases), 2)
        self.assertEqual(summary["pieceBaseline"]["confidentMisses"], 2)
        self.assertEqual(summary["piece"]["conflicts"], 7)
        self.assertEqual(summary["piece"]["diversity"], 2.5)
        self.assertEqual(summary["piece"]["brier"], .3091)
        raw = [(c["scores"]["piece"]["agreement"] - (c["scores"]["piece"]["rank"] == 1))**2
               for c in self.cases]
        self.assertAlmostEqual(sum(raw) / len(raw), .268)
        overlap = 0
        for c in self.cases:
            self.assertEqual(len({c["scores"][m]["rank"] is None for m in h.MODES[:-1]}), 1)
            overlap += len({r["id"] for r in c["rankings"]["lexical"]}
                           & {r["id"] for r in c["rankings"]["pieceBaseline"]})
        self.assertEqual(overlap, 25)

    def test_calibration_excludes_current_and_future_outcomes(self):
        case = dict(before=2025)
        hit = dict(season=2024, scores={"piece": dict(rank=1, calibration=dict(band="high"))})
        unseen = [dict(season=y) for y in (2025, 2026)]
        for agreement, probability, n in [(.8, 2/3, 1), (.6, .5, 0)]:
            p, meta = h.calibrate(case, [hit, *unseen], agreement)
            self.assertEqual((p, meta["samples"]), (probability, n))
