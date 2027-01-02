"""Offline checks for Phase 43 resource boundaries and archived uptake."""
from collections import Counter
from tempfile import TemporaryDirectory
import unittest

import resources as r


class ResourceTests(unittest.TestCase):
    def test_boundary(self):
        for arm in "ABCD":
            for action, args, groups in [
                ("guide", ["conceptual-design"], "BCD"), ("lookup", [], "CD"),
                ("guide", ["compendium"], "CD"), ("fit", [], "CD"),
                ("guide", ["studies"], "CD"), ("wiki", [], "D"), ("page", [], "D"),
                ("guide", ["../secret"], ""),
            ]:
                self.assertEqual(r.family(arm, action, args) != "unavailable", arm in groups)

    def test_incomplete_receipts(self):
        with TemporaryDirectory() as directory:
            folder = r.Path(directory)
            out = folder / "runtime"
            out.mkdir()
            r.save(out / "raw.json", {})
            with self.assertRaises(ValueError):
                r.project_runs(folder, "B")
            r.save(out / "raw.receipt.json", dict(action="gate", args=[], output="wrong"))
            with self.assertRaises(ValueError):
                r.project_runs(folder, "B")

    def test_observed_calls(self):
        counts, users = Counter(), Counter()
        base = r.HERE / "evidence/runtime"
        pages = r.read(base / "index.json")["pages"]
        self.assertEqual(set(pages), set(r.PAGES))
        for name, row in r.read(r.ASSIGNMENTS).items():
            data = r.read(base / f"{name}.json")
            arm = row["arm"]
            self.assertEqual(data["arm"], arm)
            users.update((arm, f) for f in {x["family"] for x in data["runs"]})
            for call in data["runs"]:
                action = call["action"]
                self.assertEqual(call["family"], r.family(arm, action, call["args"]))
                counts[action, call["ok"]] += 1
                if action == "wiki":
                    hits = call["result"]["hits"]
                    self.assertTrue(all(h["page"] in pages for h in hits))
                    counts["wiki", "empty"] += int(not hits)
                if action == "lookup" and call["ok"]:
                    hits = call["result"]["hits"]
                    self.assertEqual(len(hits), 5)
                    self.assertTrue(all(h["retrieval"] == "bm25" for h in hits))
        self.assertEqual(users, {("B", "plugin"): 4, ("C", "plugin"): 3,
                                 ("C", "compendium"): 1, ("D", "plugin"): 4,
                                 ("D", "compendium"): 3, ("D", "wiki"): 4})
        self.assertEqual(counts, {("guide", True): 13, ("wiki", True): 5,
                                  ("lookup", False): 4, ("lookup", True): 4,
                                  ("wiki", "empty"): 3})
