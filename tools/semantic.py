"""Optional, loopback-only embeddings of the public example projection."""
from array import array
import hashlib
from http.client import HTTPConnection, HTTPException
import json
import math

MODEL = "nomic-embed-text:latest"


class Unavailable(Exception):
    pass


def request(path, payload=None):
    conn = HTTPConnection("127.0.0.1", 11434, timeout=30)
    try:
        conn.request("GET" if payload is None else "POST", path,
                     None if payload is None else json.dumps(payload),
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise Unavailable(f"local Ollama HTTP {response.status}")
        return json.load(response)
    except (OSError, HTTPException, ValueError) as exc:
        raise Unavailable("local Ollama unavailable") from exc
    finally:
        conn.close()


def revision():
    for entry in request("/api/tags").get("models", []):
        if entry.get("name") == MODEL and entry.get("digest"):
            return entry["digest"]
    raise Unavailable(f"missing local model {MODEL}")


def encode(inputs):
    # Pin the model context. Short server defaults reject longer public mechanisms.
    response = request("/api/embed", dict(model=MODEL, input=inputs, truncate=False, options={"num_ctx": 8192}))
    vectors = response.get("embeddings", [])
    if len(vectors) != len(inputs):
        raise Unavailable("incomplete embedding batch")
    result = []
    for values in vectors:
        norm = math.hypot(*values)
        if not math.isfinite(norm) or norm == 0:
            raise Unavailable("invalid embedding")
        result.append(array("f", (v / norm for v in values)))
    return result


def document(example):
    # Repeated calculations can outweigh a short description of the mechanism.
    # Keep model-only examples searchable and leave all claims in the result and BM25.
    cited = [c for c in example["claims"] if c["sources"]]
    descriptions = [c for c in cited if c.get("basis") != "inference" or "value" not in c]
    return "search_document: " + " ".join([
        example["name"], example.get("type") or "",
        *(p["shape"] for p in example["pieces"]),
        *(c["text"] for c in descriptions or cited),
    ])


def fingerprint(text):
    return hashlib.sha256(text.encode()).hexdigest()


def build(db):
    """The index is staged by discovery.rebuild, so any failure preserves the old one."""
    digest = revision()
    db.execute("CREATE TABLE model(name TEXT, digest TEXT)")
    db.execute("INSERT INTO model VALUES(?,?)", (MODEL, digest))
    db.execute("CREATE TABLE embedding(example TEXT PRIMARY KEY REFERENCES example(id), "
               "fingerprint TEXT, vector BLOB)")
    rows = db.execute("SELECT example,payload FROM result ORDER BY example")
    while batch := rows.fetchmany(32):
        texts = [document(json.loads(payload)) for _, payload in batch]
        db.executemany("INSERT INTO embedding VALUES(?,?,?)",
                       [(key, fingerprint(text), vector.tobytes())
                        for (key, _), text, vector in zip(batch, texts, encode(texts), strict=True)])
    if digest != revision():
        raise Unavailable("model changed during build")


def similarities(index, text, candidates):
    if not index.execute("SELECT 1 FROM sqlite_master WHERE name='model'").fetchone():
        raise Unavailable("run build --semantic first")
    name, digest = index.execute("SELECT name,digest FROM model").fetchone()
    if name != MODEL or digest != revision():
        raise Unavailable("model changed, rebuild embeddings")
    [query] = encode(["search_query: " + text])
    scores = {}
    for key, example in candidates.items():
        row = index.execute("SELECT fingerprint,vector FROM embedding WHERE example=?", (key,)).fetchone()
        if not row or row[0] != fingerprint(document(example)):
            raise Unavailable("missing or stale document, rebuild embeddings")
        vector = array("f", row[1])
        if len(vector) != len(query):
            raise Unavailable("embedding dimension mismatch")
        scores[key] = math.sumprod(query, vector)
    return digest, scores
