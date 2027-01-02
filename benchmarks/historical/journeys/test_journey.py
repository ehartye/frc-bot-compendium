import tempfile
import unittest
from pathlib import Path

import journey as j
from kickoff import prepare


class TestJourney(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            out = root / "study"
            prepare(root)
            pairs = j.p.assignments()
            for game in j.p.games():
                projects = [root / "projects" / pid for pid, pair in pairs.items() if pair["game"] == game]
                self.assertEqual(len(projects), 4)
                self.assertEqual(len({(f / "brief.md").read_bytes() for f in projects}), 1)
                for f in projects:
                    (f / "proposal.md").write_text("sample")
            j.freeze(root, out)
            j.packets(root, out)
            for judge in j.review.JUDGES:
                target = root / "judges" / judge
                self.assertNotIn("arm", j.p.read(target / "packet.json")["games"]["S1"])
                key = j.p.read(out / "keys" / f"{judge}.json")
                ratings = {k: dict(scores=[3]*7, explain=1, reason="sample") for k in key}
                j.p.write(target / "ratings.json", ratings)
                j.accept(root, out, judge)
            scores = j.score(out)
            self.assertEqual(scores["means"]["A"], 75)
            self.assertEqual(scores["explain_means"]["A"], 1)
            (out / "designs" / "p01.md").write_text("changed")
            with self.assertRaises(ValueError):
                j.score(out)

    def test_ratings(self):
        for invalid in (True, -1, 5, 2.0, None):
            with self.assertRaises(ValueError):
                j.validate({"a": "p01"}, {"a": dict(scores=[4]*7, reason="good", explain=invalid)})

    def test_scope(self):
        rows = j.p.read(j.HERE.parent / "metered/evidence/designers.json")
        with self.assertRaises(ValueError):
            j.counters.sessions(rows, j.p.assignments())
        rows = [row | {"agent": row["agent"].replace("m42", "m43")} for row in rows]
        j.counters.sessions(rows, j.p.assignments())
        for key in ("elapsed_ms", "uncached_input_tokens", "total_tokens", "tool_calls"):
            with self.assertRaises(ValueError):
                j.counters.sessions([rows[0] | {key: -1}, *rows[1:]], j.p.assignments())
