import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile

from compare_shapes import rollers
import similarity as s


def stl(triangles):
    return (bytes(80) + struct.pack("<I", len(triangles)) +
            b"".join(struct.pack("<12x9f2x", *(x for p in tri for x in p)) for tri in triangles))


class SimilarityTest(unittest.TestCase):
    def test_unit_scale_pose_and_bad_coordinates(self):
        mesh = list(rollers(2, [1, 1]))
        posed = [[(3*y-1, 3*z, 3*x+2) for x, y, z in t] for t in mesh]
        self.assertEqual(s.geometry(mesh), s.geometry(posed))
        self.assertEqual(s.geometry(s.binary_stl(stl(mesh), "in")),
                         s.geometry(s.binary_stl(stl(mesh), "mm")))
        for data, unit in [(stl(mesh)[:-1], "mm"), (stl(mesh), None),
                           (stl([[(float("nan"), 0, 1)]*3]), "in")]:
            with self.assertRaises(ValueError):
                s.binary_stl(data, unit)

    def test_zip_in_memory_and_hash_check(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "sample.zip"
            data = stl(list(rollers(10, [2])))
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("../test.stl", data)
            self.assertEqual(s.read_asset(archive, "../test.stl"), data)
            with self.assertRaises(ValueError):
                s.read_asset(archive, "absent.stl")
            ledger = archive.with_suffix(".jsonl")
            row = dict(id="x", url="cited", file=archive.name, member="../test.stl", sha256="changed",
                       rights_review="original", locator="example", kind="stl", units="mm")
            ledger.write_text(json.dumps(row))
            examples = {"x": dict(kind="mechanism", functions=["drive"], sources=["cited"])}
            with self.assertRaisesRegex(ValueError, "changed"):
                s.build(ledger, examples)
            if importlib.util.find_spec("PIL"):
                ledger.write_text(json.dumps(dict(row, sha256=s.artifacts.digest(archive))))
                [hit] = s.build(ledger, examples)
                self.assertEqual(hit["source"]["asset_sha256"], s.digest(data))
                self.assertEqual(len(hit["visual"]), 3)

    def test_distinct_ids_and_no_label_scoring(self):
        records = [dict(id=key, geometry=[[v]], source={}) for key, v in [("a", 2), ("z", 3), ("z", 0)]]
        records.append(dict(id="b", visual=[[0]], source={}))
        ranked = s.rank(records, {"geometry": [[0]]}, "geometry")
        self.assertEqual([r["id"] for r in ranked], ["z", "a"])

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "optional Pillow")
    def test_novel_view(self):
        mesh = list(rollers(15, [2, 1]))
        mask = s.render(mesh, (31, 28))
        self.assertEqual(len(s.visual(mask)), 128)
        with self.assertRaises(ValueError):
            s.visual(mask.point(lambda _: 0))
