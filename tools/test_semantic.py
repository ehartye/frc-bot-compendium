"""Exercise semantic retrieval without a model server or private inventory."""
from contextlib import redirect_stderr
from io import StringIO
import sqlite3
import unittest
from unittest.mock import patch

import discovery
import semantic


class SemanticSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = sqlite3.connect(":memory:")
        cls.addClassCleanup(cls.db.close)
        discovery.populate(cls.db, before=2023)
        with patch.object(semantic, "revision", return_value="stub"), patch.object(
                semantic, "request", side_effect=lambda _, p: {"embeddings": [[3, 4]] * len(p["input"])}):
            semantic.build(cls.db)

    def test_public_projection(self):
        e = dict(name="pickup", pieces=[dict(shape="sphere")], outcome=["rank one"], study=["cad"],
                 claims=[dict(text="deploy", sources=["url"]), dict(text="uncited", sources=[])])
        self.assertEqual(semantic.document(e).split(), ["search_document:", "pickup", "sphere", "deploy"])
        versions = [dict(match=m, path="private", sha256="hash") for m in ("url", "same-topic")]
        url = "https://example.org/"
        self.assertEqual(discovery.provenance(dict(sources=[url]), {url: dict(versions=versions)}),
                         [dict(url=url, versions=[dict(match="url", sha256="hash")])])

    def test_numeric_inference_in_embedding(self):
        estimate = dict(text="ideal rim speed", sources=["url"], basis="inference", value=8)
        example = dict(name="feeder", pieces=[], claims=[estimate])
        self.assertIn("ideal rim speed", semantic.document(example))
        example["claims"].extend([
            dict(text="reported speed", sources=["url"], basis="team", value=7),
            dict(text="possible jam", sources=["url"], basis="inference"),
        ])
        text = semantic.document(example)
        self.assertEqual(text.split(), "search_document: feeder reported speed possible jam".split())
        self.assertIn(estimate, example["claims"])
        estimate["text"] = "updated calculation"
        self.assertEqual(semantic.fingerprint(text), semantic.fingerprint(semantic.document(example)))

    def test_semantic_only_and_constraints(self):
        with patch.object(semantic, "revision", return_value="stub"), patch.object(
                semantic, "request", return_value={"embeddings": [[3, 4]]}):
            query = dict(text="nonlexical", season=2022, function="acquire",
                         dimension=("diameter", 240, 242), problem="reduce-turning")
            hits = list(discovery.hybrid(self.db, **query))
            self.assertEqual({e["id"] for e in hits}, {"2022-67/double-intake", "2022-1706/double-intake"})
            for e in hits:
                self.assertAlmostEqual(e["match"]["cosine"], 1)
                self.assertIsNone(e["match"]["lexical_rank"])
                self.assertGreater(e["match"]["score"], e["match"]["relevance"])
            self.assertEqual(list(discovery.hybrid(self.db, before=2022, **query)), [])

    def test_offline_and_model_change_preserve_exact_lexical_order(self):
        query = dict(text="floor intake", function="acquire", before=2022)
        baseline = list(discovery.find(self.db, **query))
        self.assertTrue(baseline)
        for error in (semantic.Unavailable("offline"), None):
            with patch.object(semantic, "revision", side_effect=error, return_value="changed"), redirect_stderr(StringIO()):
                hits = list(discovery.hybrid(self.db, **query))
                for e in hits:
                    self.assertEqual(e.pop("match")["mode"], "bm25")
                self.assertEqual(hits, baseline)

    def test_historical_word_index_excludes_later_seasons(self):
        with self.assertRaisesRegex(ValueError, "before"):
            list(discovery.historical(self.db, before=None, text="floor"))

        def inspect(db, *, index, text):
            self.assertIs(index, self.db)
            self.assertTrue(list(discovery.find(index, season=2022)))
            self.assertFalse(list(discovery.find(db, season=2022)))
            return discovery.find(db, text=text)

        with patch.object(discovery, "hybrid", side_effect=inspect):
            self.assertTrue(list(discovery.historical(self.db, before=2022, text="floor")))

    def test_context_does_not_depend_on_server_default(self):
        with patch.object(semantic, "request", return_value={"embeddings": [[1]]}) as call:
            semantic.encode(["sample"])
        call.assert_called_once_with("/api/embed", dict(model=semantic.MODEL, input=["sample"],
                                                        truncate=False, options={"num_ctx": 8192}))

    def test_stale_projection_and_invalid_embeddings(self):
        with patch.object(semantic, "revision", return_value="stub"), patch.object(
                semantic, "request", return_value={"embeddings": [[1, 0]]}):
            [e] = discovery.find(self.db, limit=1)
            with self.assertRaisesRegex(semantic.Unavailable, "stale"):
                semantic.similarities(self.db, "query", {e["id"]: dict(e, name="changed")})
        for vector in ([], [0], [float("nan")]):
            with patch.object(semantic, "request", return_value={"embeddings": [vector]}):
                with self.assertRaises(semantic.Unavailable):
                    semantic.encode(["bad"])
