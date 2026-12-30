"""The public search projection must agree with local exact filters."""
from contextlib import closing
import json
import shutil
import sqlite3
import subprocess
import unittest

import build_site
import discovery
from roster import opr, season
import compendium


class PublicSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = build_site.search_index()

    def test_legacy_division_tables_stop_before_other_ratings(self):
        table = ('<abbr title="Offensive Power Ratings">OPRs</abbr><table>'
                 '<td><a href="/team/254/2014">254</a></td>\n<td>132.22</td>'
                 '<td><a href="/team/33/2014">33</a></td> <td>-0.10</td></table>'
                 '<table><td><a href="/team/33/2014">33</a></td><td>45.12</td></table>')
        self.assertEqual(opr.ratings(table), [("254", "132.22"), ("33", "-0.10")])
        self.assertEqual(opr.ratings("""const coprs = JSON.parse('{"OPR":[["254",168.46]]}')"""),
                         [["254", 168.46]])
        with self.assertRaises(ValueError):
            opr.ratings("<table></table>")

    def test_st_louis_archive_rosters_images_and_search(self):
        rosters = json.loads((build_site.ROOT / "data/roster.json").read_text(encoding="utf-8"))
        for year, divisions in [(2014, 4), (2015, 8), (2016, 8)]:
            self.assertEqual(len(opr.divisions(year)), divisions)
            self.assertIn("<svg", build_site.art(year))
            selected, extras = build_site.split(year)
            self.assertEqual(len(selected), 20)
            self.assertEqual({row["team"] for row in self.index["rows"] if row["season"] == year},
                             {robot["team"] for robot in selected + extras})
            for robot, row in zip(selected, rosters[str(year)][:20], strict=True):
                result = robot["results"]
                self.assertEqual((robot["team"], result["division_opr"], result["opr_rank"]),
                                 (row["team"], row["opr"], row["rank"]))
                self.assertIn(row["event"][4:], opr.divisions(year))
                self.assertTrue(build_site.hero(robot)["img"].startswith("https://"))
                if year == 2015:
                    self.assertRegex(result["record"], r"^\d+\.\d{2}$")

    def test_historical_supplements_keep_primary_rosters_and_evidence(self):
        rosters = compendium.load(build_site.ROOT / "data/roster.json")
        indexed = {r["id"].split("/")[0] for r in self.index["rows"]}
        for year, count in enumerate([10, 5, 6, 8, 19, 8, 17], 2014):
            primary, extra = build_site.split(year)
            self.assertEqual(len(extra), count)
            if year == 2020:
                self.assertEqual({r["team"] for r in primary}, {"1678", "1690", "1912", "2337", "2910", "3255", "4414", "4488"})
                self.assertEqual([r["team"] for r in extra],
                                 [t for t in compendium.SHORTENED if t not in {"1690", "2910", "1678"}])
                for r in extra:
                    self.assertIsNone(r["results"]["opr_rank"])
                    self.assertGreaterEqual(r["results"]["shortened"]["count"], 8)
            else:
                self.assertEqual([r["team"] for r in primary], [r["team"] for r in rosters[str(year)][:20]])
                self.assertEqual([r["team"] for r in extra], [t for y, t in compendium.ADDED if year == y])
            for r in extra:
                self.assertEqual(build_site.list_name(r), "shortened" if year == 2020 else "added")
                self.assertIn(r["id"], indexed)
                photo = build_site.hero(r)
                self.assertTrue(photo["img"].startswith("https://"))
                self.assertIn(photo["src"], r["sources"])
                self.assertTrue(any(m["facts"] and m["engineering"]["evidence"]["facts"] for m in r["functions"]))
        self.assertFalse(build_site.split(2021)[1])

    def test_historical_qualification_inputs(self):
        self.assertEqual(season.YEARS, opr.YEARS)
        self.assertTrue({"Darwin", "Tesla", "Carson"} <= {season.NAMES[k] for k in season.divisions(2018)})
        self.assertEqual([len(season.divisions(y)) for y in range(2014, 2020)], [4, 8, 8, 12, 12, 12])
        rows = [[key, [], score, [], 0] for key, score in [("qm10", 0), ("f1m1", 1), ("qm2", 2), ("qm3", -1)]]
        self.assertEqual([m[0] for m in season.quals({"rows": rows})], ["qm2", "qm10"])

    def test_local_preview_uses_the_whole_robot_proposal(self):
        query = json.loads((build_site.ROOT / "docs/pickup-shot.json").read_text(encoding="utf-8"))
        result = build_site.archetypes.report(query)
        check = result["proposal_checks"][0]
        self.assertEqual(check["co_packaging_status"], "supported_single_robot")
        html = build_site.local_preview()
        nested = build_site.local_preview("../")
        layout = (build_site.ROOT / "site/workbench/layout.html").read_text(encoding="utf-8")
        self.assertEqual(layout.count("<!-- local-preview -->"), 1)
        self.assertIn('id="local" popovertarget="local-tools" hidden', html)
        self.assertIn('id="local-tools" popover aria-labelledby="local-heading"', html)
        self.assertIn('More features with local install', html)
        self.assertIn(f'{check["single_robot_mechanism_matches"]} list both mechanisms', html)
        for item in check["supporting_robots"][:3]:
            self.assertIn('href="' + item["id"].replace("-", "/") + '/"', html)
            self.assertIn('href="../' + item["id"].replace("-", "/") + '/"', nested)
        self.assertIn("#run-the-local-compendium", html)

    def test_projection_retains_all_ids_and_facets_without_study_payloads(self):
        rows = self.index["rows"]
        for e, row in zip(build_site.EXAMPLES, rows, strict=True):
            self.assertEqual(row["id"], e["id"])
            self.assertNotIn("study", row)
            self.assertNotIn("claims", row)
            for facet, values in discovery.facets(e):
                self.assertEqual(set(values), set(row.get(facet, [])))
            for piece in e["pieces"]:
                self.assertEqual(piece, self.index["pieces"][e["season"]][piece["id"]])

    @unittest.skipUnless(shutil.which("node"), "Node needed to run browser filter logic")
    def test_browser_matches_sqlite(self):
        intakes = dict(function="acquire", season=2022, problem="reduce-turning",
                       pattern="double-intake", dimension=("diameter", 240, 242))
        queries = [
            intakes, dict(intakes, metric="pickup-rotation"), dict(intakes, condition="multi-side"),
            dict(season=2023, piece="cube", shape="cone"),
            dict(season=2023, piece="cube", dimension=("height", 300, 400)),
            dict(team="254", before=2022, type="differential-drive"),
            dict(piece="cargo", shape="sphere", dimension=("diameter", 241.3, 241.3)),
            dict(kind="decision", basis="team"), dict(grade="C", failure="retraction-failure"),
            dict(serves="speaker"), dict(material="foam"),
        ]
        with closing(sqlite3.connect(":memory:")) as db:
            count = discovery.populate(db)
            expected = [sorted(e["id"] for e in discovery.find(db, limit=count, **q)) for q in queries]
        self.assertEqual(expected[0], ["2022-1706/double-intake", "2022-67/double-intake"])
        self.assertEqual(expected[1], ["2022-1706/double-intake"])
        source = """
            import {matches} from "./site/filters.mjs";
            import {readFileSync} from "node:fs";
            const [{rows,pieces},queries] = JSON.parse(readFileSync(0, "utf8"));
            console.log(JSON.stringify(queries.map(query => {
              const f = {...query, example: query.kind};
              if (query.dimension) [f.dimension, f.low, f.high] = query.dimension.map(String);
              return rows.filter(e => matches(e, f, pieces)).map(e => e.id).sort();
            })));
        """
        result = subprocess.run(["node", "--input-type=module", "-e", source], cwd=build_site.ROOT,
                                input=json.dumps([self.index, queries]), text=True, check=True,
                                capture_output=True, timeout=30)
        self.assertEqual(json.loads(result.stdout), expected)
