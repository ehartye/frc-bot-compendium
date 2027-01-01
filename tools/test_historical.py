"""Verify the published benchmark offline, including the blind/evidence split."""
import hashlib
import json
from statistics import mean
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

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
        examples = {e["id"]: e for r in self.robots.values()
                    for e in compendium.examples(r, self.seasons[r["season"]])}
        self.assertEqual(self.report["schema"], "historical-benchmark/v1")
        self.assertEqual(len(self.cases), len(h.CHALLENGES))
        structured = {json.dumps({k: v for k, v in h.brief(i, self.seasons).items()
                                  if k not in {"id", "constraint", "manual"}}, sort_keys=True)
                      for i in range(len(self.cases))}
        self.assertGreaterEqual(len(structured), 50)
        self.assertEqual(len({c["constraint"].casefold() for c in self.cases}), len(self.cases))
        self.assertEqual(len({c["outcome"]["id"].split("/")[0] for c in self.cases}), len(self.cases))
        self.assertEqual(set(h.FUNCTION), {c["job"] for c in self.cases})
        for i, case in enumerate(self.cases):
            task = h.brief(i, self.seasons)
            self.assertTrue(task.items() <= case.items())
            self.assertFalse(task.keys() & {"outcome", "scores", "rankings", "observations"})
            self.assertEqual(set(task), {"id", "season", "before", "job", "piece", "constraint",
                                         "manual", "task", "tolerances"})
            design_fit.validate(dict(schema="design-fit/v1", mechanism=case["job"],
                                     task=case["task"], tolerances=case["tolerances"]))
            self.assertEqual(case["before"], case["season"])
            outcome = case["outcome"]
            self.assertIn(h.LABELS[i][1], design_fit.FAMILIES[case["job"]])
            wins, losses, _ = map(int, outcome["record"].split("-"))
            self.assertGreater(wins, losses)
            self.assertTrue(outcome["sources"] and outcome["evidence"].strip())
            urls = [case["manual"], outcome["recordSource"], *outcome["sources"]]
            self.assertEqual(set(case["rankings"]), set(h.MODES))
            for leads in case["rankings"].values():
                self.assertEqual(len({r["id"] for r in leads}), 5)
                for r in leads:
                    source = examples[r["id"]]
                    self.assertEqual(source["kind"], "mechanism")
                    self.assertIn(h.FUNCTION[case["job"]], source["functions"])
                    self.assertEqual(source["type_ids"], r["types"])
                    self.assertEqual(sorted({url for tag in source["design_types"]
                                             for claim in tag["evidence"] for url in claim["sources"]}),
                                     r["sources"])
                    self.assertTrue(r["sources"])
                    urls.extend(r["sources"])
                    self.assertLess(r["season"], case["before"])
                    self.assertTrue(r["id"].startswith(str(r["season"]) + "-"))
                    self.assertTrue(set(r["types"]) <= set(self.report["mechanismTypes"]))
            for url in urls:
                self.assertIn(urlsplit(url).scheme, {"http", "https"})
                self.assertTrue(urlsplit(url).hostname)
            if case["prediction"]:
                for key in case["prediction"]["examples"]:
                    self.assertLess(int(key[:4]), case["before"])
                self.assertTrue(all(v["evidence"] == "observed" for v in case["observations"]))
            replay = task | {k: case[k] for k in ("prediction", "rankings", "eligible", "familyCoverage",
                                                 "rigging", "alternatives", "comparable", "references",
                                                 "familyExamples")}
            if task["job"] == "elevator":
                replay["guidanceOnly"] = case["guidanceOnly"]
            h.grade_case(replay, h.LABELS[i], self.seasons, self.robots, self.cases)
            self.assertEqual(replay, case)

    def test_prior_evidence_and_tradeoffs(self):
        examples = [e for robot in self.robots.values()
                    for e in compendium.examples(robot, self.seasons[robot["season"]])
                    if e["kind"] == "mechanism" and e["type_ids"] and e["engineering"].get("evidence")]
        for case in self.cases:
            job = case["job"]
            eligible = {e["id"]: e for e in examples if e["season"] < case["before"]
                        and h.FUNCTION[job] in e["functions"]}
            self.assertEqual(len(eligible), case["eligible"])
            counts = {tag: sum(tag in e["type_ids"] for e in eligible.values())
                      for tag in design_fit.FAMILIES[job]}
            self.assertEqual(counts, case["familyCoverage"])
            self.assertEqual(set(case["rigging"]), {tag for tag in ("continuous-elevator", "cascade-elevator")
                                                  if counts.get(tag)})
            self.assertEqual(set(case["familyExamples"]), {k for k, n in counts.items() if n})
            self.assertEqual(case["rigging"], {k: r for k, r in case["familyExamples"].items()
                                               if k in design_fit.RIGGING})
            if job == "elevator":
                self.assertEqual(case["guidanceOnly"], sum("guided-elevator" in e["type_ids"] and
                    not set(e["type_ids"]).intersection(design_fit.RIGGING) for e in eligible.values()))
            else:
                self.assertNotIn("guidanceOnly", case)
            for ref in case["references"]:
                e = eligible[ref["id"]]
                self.assertEqual(ref["season"], e["season"])
                self.assertTrue(set(e["type_ids"]).intersection(counts))
                facts = [claim for claim in e["claims"] if claim["part"] == "fact"]
                self.assertTrue(any(tag.get("evidence") == "reported" and
                    tag["id"].removesuffix("-min").removesuffix("-max") == ref["metric"] and
                    all(facts[tag["fact"]][k] == ref[k] for k in ("value","unit","text","sources"))
                    for tag in e["engineering"]["metrics"]))
            for tag, row in case["familyExamples"].items():
                self.assertEqual(row["season"], eligible[row["id"]]["season"])
                self.assertEqual(set(row["comparisons"]) | set(row["missing"]), set(case["task"]))
                self.assertEqual(set(row["outside"]), {k for k,v in row["comparisons"].items()
                                                       if not v.get("within", v["score"])})
                e = eligible[row["id"]]
                self.assertIn(tag, e["type_ids"])
                self.assertEqual(row["sources"], sorted({url for t in e["design_types"] if t["id"] == tag
                                                         for claim in t["evidence"] for url in claim["sources"]}))
        conflicts = [c["alternatives"] for c in self.cases if c["scores"]["piece"]["outside"]]
        self.assertEqual([sum(bool(c[k]) for c in conflicts)
                          for k in ("fewer", "job", "jobWithMatch", "cleanWithMatch")], [12, 8, 0, 0])

    def test_shared_profiles(self):
        profiles = {}
        for case in self.cases:
            key = json.dumps([case["task"], case["tolerances"]], sort_keys=True)
            profiles.setdefault(key, []).append(case)
        self.assertEqual(len(profiles), 38)

        def balanced(mode):
            return mean(mean(c["scores"][mode]["rank"] is not None for c in group)
                        for group in profiles.values())

        self.assertEqual(round(balanced("piece"), 4), .9415)
        self.assertEqual(round(balanced("pieceBaseline"), 4), .8030)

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
        self.assertEqual([s["first"] for s in summary.values()], [36, 36, 35, 37, 44, 44])
        self.assertEqual([s["topFive"] for s in summary.values()], [51, 49, 50, 50, 61, 61])
        self.assertEqual(summary["piece"]["brier"], .2125)
        self.assertEqual(sum("absoluteError" in c for c in self.cases), 2)
        for cohort, cases in (("original", self.cases[:10]), ("added", self.cases[10:])):
            self.assertEqual(h.summarize(cases), self.report["cohorts"][cohort])
        for case in self.cases:
            score = case["scores"]["piece"]
            # Independently reconstruct each prediction from the full, unsorted report.
            prior = [c["scores"]["piece"] for c in self.cases if c["season"] < case["before"]
                     and (c["scores"]["piece"]["agreement"] >= .8) == (score["agreement"] >= .8)]
            hits = sum(s["rank"] == 1 for s in prior)
            self.assertEqual(score["calibration"]["samples"], len(prior))
            self.assertEqual(score["confidence"], (hits + 1) / (len(prior) + 2))

    def test_frozen_tasks_and_enriched_replay(self):
        # Phase 34 tasks and labels persist. Re-indexing changes all six methods.
        fixed = [[c[k] for k in ("id","season","job","task","tolerances","constraint","outcome")]
                 for c in self.cases]
        self.assertEqual(hashlib.sha256(json.dumps(fixed, sort_keys=True).encode()).hexdigest(),
                         "8ac475eff00d0991df3631618412dbf0fe68cfaec2faebbdc891b4f77c8f7762")
        replay = [[c["rankings"], c["scores"]] for c in self.cases]
        self.assertEqual(hashlib.sha256(json.dumps(replay, sort_keys=True).encode()).hexdigest(),
                         "6907c96e349fa880884705f1d1e162565c91b0cb82d8205738f1680d283e662a")
        self.assertEqual(self.report["summary"]["piece"]["conflicts"], 41)
        for case in self.cases:
            current = case["rankings"]["piece"]
            for row in current:
                tags = set(row["recommendation"]["families"])
                if tags.intersection(design_fit.RIGGING):
                    self.assertNotIn("guided-elevator", tags)
            first, revised = case["rankings"]["pieceV32"][0], current[0]
            if first["id"] != revised["id"]:
                self.assertLess(set(revised["outside"]), set(first["outside"]))
                self.assertLessEqual(set(revised["missing"]), set(first["missing"]))
                self.assertTrue(revised["recommendation"]["families"])

    def test_original_ten_without_added_calibration(self):
        original = self.cases[:10]
        replay = []
        for i in range(10):
            case = original[i].copy()
            h.grade_case(case, h.LABELS[i], self.seasons, self.robots, replay)
            replay.append(case)
        summary = h.summarize(replay)
        self.assertEqual([s["first"] for s in summary.values()], [7, 7, 6, 6, 7, 7])
        self.assertEqual([s["topFive"] for s in summary.values()], [9, 8, 8, 8, 10, 10])
        self.assertEqual(sum("absoluteError" in c for c in replay), 2)
        self.assertEqual(summary["pieceBaseline"]["confidentMisses"], 2)
        self.assertEqual(summary["piece"]["conflicts"], 7)
        self.assertEqual(summary["piece"]["diversity"], 2.9)
        self.assertEqual(summary["piece"]["brier"], .275)
        raw = [(c["scores"]["piece"]["agreement"] - (c["scores"]["piece"]["rank"] == 1))**2
               for c in replay]
        self.assertAlmostEqual(sum(raw) / len(raw), .204)
        overlap = 0
        for c in replay:
            overlap += len({r["id"] for r in c["rankings"]["lexical"]}
                           & {r["id"] for r in c["rankings"]["pieceBaseline"]})
        self.assertEqual(overlap, 26)

    def test_calibration_excludes_current_and_future_outcomes(self):
        case = dict(before=2025)
        hit = dict(season=2024, scores={"piece": dict(rank=1, calibration=dict(band="high"))})
        unseen = [dict(season=y) for y in (2025, 2026)]
        for agreement, probability, n in [(.8, 2/3, 1), (.6, .5, 0)]:
            p, meta = h.calibrate(case, [hit, *unseen], agreement)
            self.assertEqual((p, meta["samples"]), (probability, n))
