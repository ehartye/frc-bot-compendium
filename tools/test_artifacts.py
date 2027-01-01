"""Two-pass private inventory acceptance checks with synthetic, offline inputs."""
import hashlib
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import artifacts
import build_site


class ArtifactTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.home = self.root / "local/phase5/library"
        self.ledger = self.root / "downloads.jsonl"
        self.urls = ["https://team.example/" + name for name in ("cad", "binder", "code", "video")]
        self.refs = [(url, {"robot": "2024-1"}) for url in self.urls]
        self.refs.append((self.urls[0] + "#page=5", {"robot": "2025-1"}))

    def run_import(self, data):
        rows = []
        for i, url in enumerate(self.urls):
            row = dict(url=url, publisher="Team", accessed="2026-01-02", format="opaque")
            if i == 3:
                row.update(error="access denied")
            else:
                row.update(file=str(i))
                (self.root / str(i)).write_bytes(data[i])
            rows.append(json.dumps(row))
        self.ledger.write_text("\n".join(rows))
        path = self.home / "manifest.json"
        manifest = json.loads(path.read_bytes()) if path.exists() else {}
        artifacts.inventory(manifest, self.refs)
        artifacts.ingest(manifest, self.ledger, self.home)
        artifacts.save(manifest, self.home)
        return manifest

    def test_duplicate_changed_release_and_failure_history(self):
        self.run_import([b"original", b"original", b"code"])
        data = [b"revision", b"original", b"code"]
        second = self.run_import(data)
        self.assertEqual(second, self.run_import(data))
        cad, binder, code, video = (second[url] for url in self.urls)
        self.assertEqual([r["robot"] for r in cad["refs"]], ["2024-1", "2025-1"])
        self.assertEqual(len(cad["versions"]), 2)
        self.assertEqual(cad["versions"][0]["path"], binder["versions"][0]["path"])
        self.assertEqual(len(list((self.home / "objects").iterdir())), 3)
        self.assertEqual(artifacts.verify(second), 3)
        self.assertEqual(video["failures"], [dict(accessed="2026-01-02", error="access denied")])
        self.assertEqual(code["redistribution"], "link-only")
        Path(code["versions"][0]["path"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            artifacts.verify(second)

    def test_clipping_is_related_material_not_a_post_capture(self):
        url = "https://www.chiefdelphi.com/t/456789/10"
        manifest = {}
        artifacts.inventory(manifest, [(url, {"robot": "2022-1"})])
        path = self.root / "topic.md"
        body = "---\nsource: https://www.chiefdelphi.com/t/title/456789\nsource-hash: " + "1" * 64
        path.write_text(body + "\ncitation-status: restricted\n---\n")
        artifacts.link_clippings(manifest, self.root)
        self.assertFalse(manifest[url]["versions"])
        path.write_text(body + "\n---\n")
        artifacts.link_clippings(manifest, self.root)
        v, = manifest[url]["versions"]
        self.assertEqual(v["match"], "same-topic")
        self.assertEqual(v["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        alias = self.urls[1]
        artifacts.inventory(manifest, [(url, {"robot": "2022-1"}), (alias, {"robot": "2022-2"})])
        self.ledger.write_text(json.dumps(dict(url=alias, accessed="2026-01-01", source_hash="1" * 64)))
        artifacts.ingest(manifest, self.ledger, self.home)
        artifacts.resolve_duplicates(manifest)
        duplicate, = manifest[alias]["versions"]
        self.assertEqual(duplicate["match"], "source-hash")
        self.assertEqual(duplicate["path"], v["path"])
        path.write_text(body + "\ncitation-status: retired\n---\n")
        artifacts.link_clippings(manifest, self.root)
        artifacts.resolve_duplicates(manifest)
        self.assertFalse(manifest[alias]["versions"])

    def test_site_omits_private_data(self):
        marker = b"synthetic-private-archive-sentinel"
        self.run_import([marker, marker, marker])
        dist = self.root / "dist"
        shutil.copytree(build_site.ROOT / "site", self.root / "site")
        public = Path("benchmarks/historical/report.json")
        (self.root / public.parent).mkdir(parents=True)
        shutil.copy(build_site.ROOT / public, self.root / public)
        (self.root / "docs").mkdir()
        shutil.copy(build_site.ROOT / "docs/pickup-shot.json", self.root / "docs")
        with (patch.object(build_site, "ROOT", self.root), patch.object(build_site, "DIST", dist),
              self.assertRaises(SystemExit) as done):
            build_site.main()
        self.assertEqual(done.exception.code, 0)
        self.assertTrue((dist / "index.html").is_file())
        for path in dist.rglob("*"):
            if path.is_file():
                self.assertNotIn(path.name, ("manifest.json", hashlib.sha256(marker).hexdigest()))
                self.assertFalse(marker in path.read_bytes(), path)
