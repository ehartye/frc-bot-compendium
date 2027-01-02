from pathlib import Path
import tempfile
import unittest

from packets import ARMS, DESIGNERS, GAMES, ORDER, packets, tokens
from validate import allowed, append, check, digest, progress, successful


class Study(unittest.TestCase):
    def test_assignment(self):
        self.assertEqual(sorted(ARMS.values()), list("AAABBBCCCDDD"))
        self.assertEqual(len({t for s in "jk" for row in tokens(s).values() for t in row.values()}), 192)
        for games in ORDER.values():
            self.assertEqual(games[:4], GAMES[:4])
            self.assertCountEqual(games, GAMES)

    def test_exposure(self):
        resources = ({g: g for g in GAMES}, {g: "example-sentinel" for g in GAMES})
        rows = {"d": {d: {g: ["draft"+d+g, "secret"] for g in GAMES} for d in DESIGNERS},
                "e": {"e"+d[1:]: {g: ["final"+d+g, "analysis", "N", "secret"] for g in GAMES}
                      for d in DESIGNERS}}
        for stage in "de":
            for who, packet in packets(stage, resources, rows).items():
                d = "d"+who[1:]
                for g, b in zip(ORDER[d], packet, strict=True):
                    self.assertEqual("example-sentinel" in b["prompt"], ARMS[d] in "BD")
                    self.assertEqual("draft"+d+g in b["prompt"], stage == "e")
                    self.assertNotIn("secret", b["prompt"])
                    self.assertEqual(allowed(b["scope"], ["size"]), stage == "e" and ARMS[d] in "CD")
                    self.assertFalse(allowed(b["scope"], ["pack"]))
        for stage in "jk":
            for packet in packets(stage, resources, rows).values():
                for b in packet:
                    self.assertNotIn("secret", b["prompt"])
                    self.assertFalse(allowed(b["scope"], ["size"]))
                    self.assertEqual(b["prompt"].count("draft"), 12 if stage=="j" else 0)
                    self.assertEqual(b["prompt"].count("finald"), 12 if stage=="k" else 0)

    def test_format(self):
        body = "word " * 105
        batch = dict(ids=["S1"], stage="e")
        check(batch, [f"S1|{body}|{body}|RM|a good reason"])
        with self.assertRaises(ValueError):
            check(batch, [f"S1|{body}|{body}|NM|a good reason"])
        self.assertFalse(successful(["size"], "Invalid inputs"))
        self.assertTrue(successful(["size"], '{"samples":[1]}'))

    def test_seal(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "panel.txt"
            batch = dict(ids=["12345"], stage="j")
            line = "12345|0123|a good reason"
            append(path, line)
            append(path.with_suffix(".locks"), digest([line]))
            self.assertEqual(progress([batch], path), ([line], 1))
            path.write_text(line.replace("0123", "4123"), encoding="utf-8")
            with self.assertRaises(ValueError):
                progress([batch], path)

    def test_inference(self):
        from score import contrasts, permutation, points
        self.assertEqual(points("4444"), 100)
        self.assertEqual(points("123"), 50)
        self.assertEqual(contrasts(dict(A=0, B=1, C=3, D=4))["history"], 1)
        self.assertEqual(contrasts(dict(A=0, B=1, C=3, D=4))["sizing"], 3)
        values = {d: int(a in "CD") for d, a in ARMS.items()}
        self.assertEqual(permutation(values, ["CA", "DB"]), 2/400)
        self.assertEqual(permutation(values, ["BA", "DC"]), 1)
