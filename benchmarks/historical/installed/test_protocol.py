import tempfile
import unittest
from pathlib import Path

import protocol as p
import review as r


class Study(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "archive"
        p.prepare(self.root)
        for pid, pair in p.assignments().items():
            project = self.root / "projects" / pid
            brief = p.read(project / "brief.json")
            self.assertEqual(brief["brief"], p.games()[pair["game"]]["brief"])
            self.assertNotIn("outcome", brief)
            p.write(project / "handoff.json", dict.fromkeys(p.FIELDS, "provisional"))
            (project / "trace.md").write_text("private", encoding="utf-8")

    def test_disclosures(self):
        project = self.root / "projects" / "p01"
        for text in ["C:/Users/Someone/project", "design-fit.mjs", "My group D",
                     "FRC_EXAMPLE_PROVIDER", "Our plugin suggested", "x " * 900]:
            (project / "handoff.json").write_text(
                p.json.dumps(dict.fromkeys(p.FIELDS, text)), encoding="utf-8")
            with self.assertRaises(ValueError):
                p.check(project)

    def test_trial(self):
        r.freeze(self.root, self.out)
        r.packets(self.root, self.out)
        for judge in r.JUDGES:
            folder = self.root / "judges" / judge
            packet = p.read(folder / "packet.json")
            self.assertNotIn("private", str(packet))
            self.assertEqual([len(g["designs"]) for g in packet["games"].values()], [4]*4)
            key = p.read(self.out / "keys" / f"{judge}.json")
            mock = {token: dict(scores=["ABCD".index(p.assignments()[pid]["arm"])]*7,
                                reason="fixture") for token, pid in key.items()}
            p.write(folder / "ratings.json", mock)
            r.accept(self.root, self.out, judge)
            for bad in (True, 4.5, -1, 5):
                next(iter(mock.values()))["scores"][0] = bad
                with self.assertRaises(ValueError):
                    r.validate(key, mock)
        result = r.score(self.out)
        self.assertEqual(result["means"], dict(A=0, B=25, C=50, D=75))
        self.assertEqual(result["swap_tail"], .125)
        self.assertEqual(result["omit_game"]["DA"], [75]*4)
        self.assertEqual(result["disagreement"], 0)
        for path in ("designs/p01.json", "keys/j01.json", "reviews/j03/ratings.json"):
            file = self.out / path
            original = file.read_bytes()
            file.write_bytes(original + b" ")
            with self.assertRaises(ValueError):
                r.score(self.out)
            file.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
