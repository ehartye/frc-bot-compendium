import unittest
import replay as r


class TestReplay(unittest.TestCase):
    def setUp(self):
        self.rows = r.p.read(r.HERE / "evidence/designers.json")

    def test_membership(self):
        for rows in (self.rows[:-1], self.rows + self.rows[:1]):
            with self.assertRaises(ValueError):
                r.sessions(rows, r.p.assignments())

    def test_subsets_and_time(self):
        for field in ("elapsed_ms", "uncached_input_tokens", "total_tokens"):
            rows = [self.rows[0] | {field: 0}, *self.rows[1:]]
            with self.assertRaises(ValueError):
                r.sessions(rows, r.p.assignments())

    def test_overlap_and_rates(self):
        data = r.resource_report(r.review.score(r.STUDY))
        self.assertEqual(data["designers"]["span_ms"], 1125394)
        self.assertEqual(data["designers"]["elapsed_ms"]["total"], 2900604)
        self.assertEqual(data["designers"]["total_tokens"]["total"], 13219892)
        self.assertEqual(data["judges"]["total_tokens"]["total"], 1073294)
        group = data["groups"]["A"]
        self.assertAlmostEqual(group["points_per_minute"], 326.25 * 60000 / 445739)
        self.assertAlmostEqual(group["points_per_1k"], 326.25 * 1000 / 890296)


if __name__ == "__main__":
    unittest.main()
