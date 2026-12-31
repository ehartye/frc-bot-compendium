"""Integration checks for the disposable index and historical retrieval."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import discovery


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = sqlite3.connect(":memory:")
        cls.addClassCleanup(cls.db.close)
        cls.count = discovery.populate(cls.db)

    def test_integrity(self):
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])
        for name in ("search", "result"):
            self.assertEqual(self.db.execute(f"SELECT count(*) FROM {name}").fetchone()[0], self.count)
        self.assertEqual(self.db.execute("""
            SELECT count(*) FROM claim c WHERE NOT EXISTS
            (SELECT 1 FROM citation WHERE claim=c.id)""").fetchone()[0], 0)

    def test_narrow_to_cited_measurement(self):
        [hit] = discovery.find(self.db, function="acquire", grade="C", problem="reduce-turning",
                               shape="sphere", dimension=("diameter", 240, 242), condition="multi-side",
                               pattern="double-intake", metric="pickup-rotation", piece="cargo", season=2022)
        self.assertEqual(hit["id"], "2022-1706/double-intake")
        self.assertTrue(hit["manual"].startswith("https://"))
        index = hit["engineering"]["metrics"][0]["fact"]
        fact = [c for c in hit["claims"] if c["part"] == "fact"][index]
        self.assertEqual((fact["value"], fact["unit"]), (90, "deg"))
        self.assertTrue(fact["sources"])
        rows = self.db.execute("""
            SELECT m.value, m.unit, c.url FROM support s
            JOIN measurement m ON m.claim=s.claim JOIN citation c ON c.claim=s.claim
            WHERE s.example=? AND s.key='metric' AND s.value='pickup-rotation'""", (hit["id"],))
        self.assertIn((90, "deg", fact["sources"][0]), rows.fetchall())

    def test_evidence_is_on_one_tag_before_ranking(self):
        scope = dict(metric="drive-speed", season=2025, team="341", limit=1)
        for origin, index in (("reported", 6), ("unknown", 1)):
            hit, = discovery.find(self.db, **scope, evidence=origin)
            self.assertEqual(hit["value_evidence"], [dict(id="drive-speed", fact=index, evidence=origin)])
        self.assertEqual(list(discovery.find(self.db, **scope, evidence="command")), [])
        self.assertNotIn("value_evidence", next(discovery.find(self.db, **scope)))
        with patch.object(discovery.semantic, "similarities", return_value=("stub", {"2025-341/drivebase": 1})) as sim:
            hit, = discovery.hybrid(self.db, **scope, evidence="reported", text="drive")
            self.assertEqual(list(sim.call_args.args[-1]), [hit["id"]])
        with closing(sqlite3.connect(":memory:")) as old, self.assertRaisesRegex(ValueError, "Rebuild"):
            list(discovery.find(old, evidence="unknown"))

    def test_dimensions_must_belong_to_same_piece(self):
        self.assertEqual(list(discovery.find(self.db, season=2023, shape="cone", piece="cube")), [])
        self.assertEqual(list(discovery.find(self.db, season=2023, piece="cube", dimension=("height", 300, 400))), [])

    def test_decisions_do_not_inherit_mechanism_tags(self):
        filters = dict(kind="decision", text='intake " OR ***', team="67", season=2022)
        hits = list(discovery.find(self.db, **filters))
        self.assertTrue(hits and all(h["claims"][0]["sources"] for h in hits))
        self.assertEqual(list(discovery.find(self.db, **filters, pattern="double-intake")), [])

    def test_legacy_facets_and_validation(self):
        hits = list(discovery.find(self.db, type="guided-elevator", function="position", before=2025))
        self.assertTrue(hits and all(h["season"] < 2025 and "guided-elevator" in h["type_ids"] for h in hits))
        for args in ({"limit": -1}, {"text": "***"}, {"dimension": ("length", 20, 10)}):
            with self.assertRaises(ValueError):
                list(discovery.find(self.db, **args))

    def test_failed_rebuild_preserves_previous_index(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "index.sqlite"
            discovery.rebuild(path)
            with patch.object(discovery.catalog, "check_robot", return_value=["invalid record"]):
                with self.assertRaisesRegex(ValueError, "invalid record"):
                    discovery.rebuild(path)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("SELECT count(*) FROM example").fetchone()[0], self.count)

    def test_historical_queries(self):
        checks = list(discovery.evaluate())
        self.assertTrue(checks)
        for check in checks:
            with self.subTest(question=check["question"]):
                self.assertTrue(check["passed"], check)


if __name__ == "__main__":
    unittest.main()
