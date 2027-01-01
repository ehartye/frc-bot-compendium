import tempfile
import unittest

from packets import HERE, Path, assignment, judge_packets, read
from score import agreement, bootstrap, permutation, weighted
from validate import append, check, digest, progress


class Architecture(unittest.TestCase):
    def test_blind(self):
        data = read(HERE / "games.json")
        arms, order, keys, _ = assignment(data["games"])
        self.assertEqual(sorted(arms.values()), list("AABBCCDD"))
        self.assertEqual(len(set(t for row in keys.values() for t in row.values())), 64)
        for games in order.values():
            self.assertEqual(games[:4], ["2022", "2023", "2024", "2025"])
        designs = {d: {g: ("proposal"+d, "sentinel") for g in order[d]} for d in arms}
        for panel in judge_packets(data, designs).values():
            self.assertEqual(len(panel), 8)
            for batch in panel:
                self.assertNotIn("sentinel", batch["prompt"])
                for d in arms:
                    self.assertEqual(batch["prompt"].count("proposal"+d), 1)

    def test_seal(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "panel.txt"
            ids = list("12345678")
            lines = [f"{i}|0123432|brief rationale here" for i in ids]
            append(path, "\n".join(lines))
            append(path.with_suffix(".locks"), digest(lines))
            batch = dict(ids=ids)
            self.assertEqual(progress([batch], path), (lines, 1))
            with self.assertRaises(ValueError):
                check(batch, lines[::-1])
            path.write_text("\n".join(lines).replace("012", "013"), encoding="utf-8")
            with self.assertRaises(ValueError):
                progress([batch], path)

    def test_math(self):
        self.assertEqual(weighted("4000000"), 25)
        self.assertEqual(weighted("4444444"), 100)
        self.assertEqual(bootstrap([2, 2, 2]), [2, 2])
        self.assertEqual(permutation([1, 2], [3, 4]), 1/3)
        panel = dict(a=["0000000", "2222222"], b=["1111111", "2222222"])
        self.assertEqual(agreement(panel)["a-b"]["meanAbsolutePoints"], 12.5)


if __name__ == "__main__":
    unittest.main()
