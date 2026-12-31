"""Build and query a disposable local SQLite index of public design examples."""
import argparse
from collections import defaultdict
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory

import compendium as catalog
import artifacts
import motion
import design_fit
import archetypes
import semantic

DATABASE = catalog.ROOT / "local/discovery.sqlite"
TAGS = ("problem", "condition", "failure", "pattern", "metric")
FACETS = ("function", "type", "serves", "basis", "grade", *TAGS)
SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE robot(id TEXT PRIMARY KEY, season INTEGER, team TEXT);
CREATE TABLE example(pk INTEGER PRIMARY KEY, id TEXT UNIQUE, robot TEXT REFERENCES robot, kind TEXT, name TEXT);
CREATE TABLE facet(example TEXT REFERENCES example(id), key TEXT, value TEXT,
                   PRIMARY KEY(example,key,value));
CREATE INDEX by_value ON facet(key,value,example);
CREATE TABLE value_evidence(example TEXT REFERENCES example(id), metric TEXT, fact INTEGER, origin TEXT,
                            PRIMARY KEY(example,metric,fact));
CREATE INDEX by_origin ON value_evidence(origin,metric,example);
CREATE TABLE piece(id INTEGER PRIMARY KEY, season INTEGER, name TEXT, shape TEXT, material TEXT,
                   UNIQUE(season,name));
CREATE TABLE dimension(piece INTEGER REFERENCES piece, name TEXT, mm REAL, PRIMARY KEY(piece,name));
CREATE TABLE handles(example TEXT REFERENCES example(id), piece INTEGER REFERENCES piece,
                     PRIMARY KEY(example,piece));
CREATE TABLE claim(id INTEGER PRIMARY KEY, example TEXT REFERENCES example(id), part TEXT,
                   text TEXT, basis TEXT);
CREATE TABLE citation(claim INTEGER REFERENCES claim, url TEXT, PRIMARY KEY(claim,url));
CREATE TABLE support(example TEXT, key TEXT, value TEXT, claim INTEGER REFERENCES claim,
                     FOREIGN KEY(example,key,value) REFERENCES facet,
                     PRIMARY KEY(example,key,value,claim));
CREATE TABLE measurement(claim INTEGER PRIMARY KEY REFERENCES claim, value REAL, unit TEXT);
CREATE VIRTUAL TABLE search USING fts5(title, problem, detail, tags, tokenize='porter unicode61');
-- Materialize the same JSON contract as the compendium CLI for fast retrieval.
CREATE TABLE result(example TEXT PRIMARY KEY REFERENCES example(id), payload TEXT);
"""


def facets(e):
    eng = e.get("engineering", {})
    yield "function", e["functions"]
    yield "type", e.get("type_ids", [])
    yield "serves", e["serves"]
    yield "basis", e["basis"]
    if eng.get("evidence"):
        yield "grade", [eng["evidence"]["grade"]]
    for key in TAGS:
        yield key, [t["id"] for t in eng.get(key + "s", [])]


def insert_example(db, robot, e, pieces, mechanism):
    key = e["id"]
    row = db.execute("INSERT INTO example VALUES(NULL,?,?,?,?)", (key, robot, e["kind"], e["name"]))
    tags = []
    for field, values in facets(e):
        db.executemany("INSERT INTO facet VALUES(?,?,?)", [(key, field, v) for v in sorted(set(values))])
        if field in TAGS or field == "type":
            tags.extend(values)
    for p in e["pieces"]:
        db.execute("INSERT INTO handles VALUES(?,?)", (key, pieces[p["id"]]))
        tags.extend([p["id"], p["shape"]])
    fact_ids = []
    for c in e["claims"]:
        claim = db.execute("INSERT INTO claim(example,part,text,basis) VALUES(?,?,?,?)",
                           (key, c["part"], c["text"], c["basis"])).lastrowid
        db.executemany("INSERT INTO citation VALUES(?,?)", [(claim, u) for u in sorted(set(c["sources"]))])
        if c["part"] == "fact":
            fact_ids.append(claim)
            if "value" in c:
                db.execute("INSERT INTO measurement VALUES(?,?,?)", (claim, c["value"], c["unit"]))
    eng = e.get("engineering", {})
    facts = [c for c in e["claims"] if c["part"] == "fact"]
    for tag in eng.get("metrics", []):
        field = tag["id"].removesuffix("-min").removesuffix("-max")
        origin = motion.evidence_kind(field, tag, facts[tag["fact"]])
        db.execute("INSERT INTO value_evidence VALUES(?,?,?,?)", (key, tag["id"], tag["fact"], origin))
    for field in (*TAGS, "type"):
        assignments = mechanism.get("design_types", []) if field == "type" else eng.get(field + "s", [])
        for tag in assignments:
            refs = [tag["fact"]] if field == "metric" else tag["facts"]
            db.executemany("INSERT INTO support VALUES(?,?,?,?)",
                           [(key, field, tag["id"], fact_ids[i]) for i in refs])
    if grade := eng.get("evidence"):
        db.executemany("INSERT INTO support VALUES(?,?,?,?)",
                       [(key, "grade", grade["grade"], fact_ids[i]) for i in grade["facts"]])
    _, detail = catalog.texts(e)
    db.execute("INSERT INTO search(rowid,title,problem,detail,tags) VALUES(?,?,?,?,?)", (
        row.lastrowid, e["name"] + " " + (e.get("type") or ""), " ".join(e["solves"]), detail, " ".join(tags)))
    db.execute("INSERT INTO result VALUES(?,?)", (key, json.dumps(e, ensure_ascii=False)))


def populate(db, before=None):
    db.executescript(SCHEMA)
    if errors := catalog.check_types() + list(catalog.vocabulary_errors(catalog.ENGINEERING)):
        raise ValueError("\n".join(errors))
    seasons = catalog.seasons()
    pieces = {}
    for year, season in seasons.items():
        if before is not None and year >= before:
            continue
        pieces[year] = {}
        for p in season["pieces"]:
            if errors := list(catalog.physical_errors(p)):
                raise ValueError(f"{year} {p['id']}: {errors}")
            physical = p.get("physical", {})
            pk = db.execute("INSERT INTO piece VALUES(NULL,?,?,?,?)", (
                year, p["id"], physical.get("shape"), physical.get("material"))).lastrowid
            pieces[year][p["id"]] = pk
            db.executemany("INSERT INTO dimension VALUES(?,?,?)", [
                (pk, k, v) for k, v in physical.get("dimensions_mm", {}).items()])
    for path, r in catalog.robots().items():
        year = r["season"]
        if before is not None and year >= before:
            continue
        if errors := catalog.check_robot(path, r, seasons):
            raise ValueError("\n".join(errors))
        db.execute("INSERT INTO robot VALUES(?,?,?)", (r["id"], year, r["team"]))
        mechanisms = {f["name"]: f for f in r["functions"]}
        for e in catalog.examples(r, seasons[year]):
            if e["pieces"]:
                e["manual"] = seasons[year]["manual"]["url"]
            mechanism = mechanisms[e["name"]] if e["kind"] == "mechanism" else {}
            insert_example(db, r["id"], e, pieces[year], mechanism)
    return db.execute("SELECT count(*) FROM example").fetchone()[0]


def rebuild(path=DATABASE, *, embeddings=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as temp:
        fresh = Path(temp) / "new.sqlite"
        with closing(sqlite3.connect(fresh)) as db, db:
            count = populate(db)
            if embeddings:
                semantic.build(db)
        fresh.replace(path)
    return count


def find(db, *, text=None, limit=5, before=None, dimension=None, evidence=None, **filters):
    if limit < 1:
        raise ValueError("limit must be positive")
    if evidence is not None and evidence not in motion.EVIDENCE:
        raise ValueError("invalid evidence")
    query = "SELECT payload FROM example e JOIN robot r ON r.id=e.robot JOIN result ON result.example=e.id"
    order = "e.id"
    where, params = [], []
    if evidence is not None:
        if not db.execute("PRAGMA table_info(value_evidence)").fetchone():
            raise ValueError("Rebuild the index for value evidence: python tools/discovery.py build "
                             "(add --semantic to retain hybrid search)")
        condition = "origin=?"
        values = [evidence]
        if filters.get("metric") is not None:
            condition += " AND metric=?"
            values.append(filters.pop("metric"))
        where.append("e.id IN (SELECT example FROM value_evidence WHERE " + condition + ")")
        params.extend(values)
    if text is not None:
        words = [w for w in dict.fromkeys(re.findall(r"[^\W_]+", text.lower())) if w not in catalog.STOP]
        if not words:
            raise ValueError("supply searchable words")
        query += " JOIN search ON search.rowid=e.pk"
        where.append("search MATCH ?")
        params.append(" OR ".join(f'"{w}"' for w in words))
        order = "bm25(search, 5, 3, 1, 2), e.id"
    if before is not None:
        where.append("r.season < ?")
        params.append(before)
    pieces, piece_params = [], []
    for key, value in filters.items():
        if value is None:
            continue
        if key in FACETS:
            where.append("e.id IN (SELECT example FROM facet WHERE key=? AND value=?)")
            params.extend([key, value])
        elif key in ("piece", "shape", "material"):
            pieces.append("p." + ("name" if key == "piece" else key) + "=?")
            piece_params.append(value)
        elif key in ("team", "season", "kind"):
            where.append(key + "=?")
            params.append(value)
        else:
            raise ValueError(f"unknown filter {key}")
    if dimension:
        name, lo, hi = dimension
        if not 0 <= float(lo) <= float(hi):
            raise ValueError("invalid dimension range")
        pieces.append("p.id IN (SELECT piece FROM dimension WHERE name=? AND mm BETWEEN ? AND ?)")
        piece_params.extend([name, float(lo), float(hi)])
    if pieces:
        where.append("e.id IN (SELECT h.example FROM handles h JOIN piece p ON h.piece=p.id WHERE "
                     + " AND ".join(pieces) + ")")
        params.extend(piece_params)
    if where:
        query += " WHERE " + " AND ".join(where)
    for payload, in db.execute(query + " ORDER BY " + order + " LIMIT ?", [*params, limit]):
        example = json.loads(payload)
        if evidence is not None:
            matches = db.execute("SELECT metric,fact FROM value_evidence WHERE example=? AND " +
                                 condition + " ORDER BY metric,fact", [example["id"], *values])
            example["value_evidence"] = [dict(id=key, fact=index, evidence=evidence) for key, index in matches]
        yield example


def provenance(example, manifest):
    """Link citations to phase 5 metadata without reading or exporting private bodies."""
    links = []
    for url in example["sources"]:
        entry = manifest.get(artifacts.canonical(url), {})
        versions = [{"match": v["match"], "sha256": v["sha256"]}
                    for v in entry.get("versions", []) if v["match"] in ("url", "file")]
        if versions:
            links.append({"url": url, "versions": versions})
    return links


def hybrid(db, *, text, limit=5, index=None, manifest=None, **filters):
    if not text or limit < 1:
        raise ValueError("hybrid search requires text and a positive limit")
    count = max(1, db.execute("SELECT count(*) FROM example").fetchone()[0])
    lexical = {e["id"]: i for i, e in enumerate(find(db, text=text, limit=count, **filters), 1)}
    candidates = {e["id"]: e for e in find(db, limit=count, **filters)}
    if not candidates:
        return
    try:
        digest, scores = semantic.similarities(index or db, text, candidates)
    except semantic.Unavailable as exc:
        print(f"Using filtered BM25: {exc}", file=sys.stderr)
        for key in list(lexical)[:limit]:
            yield dict(candidates[key], match=dict(mode="bm25", lexical_rank=lexical[key],
                                                   fallback=str(exc)))
        return
    ordered = sorted(scores, key=lambda k: (-scores[k], k))
    ranked = []
    for rank, key in enumerate(ordered, 1):
        example = candidates[key]
        grade = example.get("engineering", {}).get("evidence", {}).get("grade")
        relevance = 1 / (2 + rank)
        if key in lexical:
            relevance += 1.2 / (2 + lexical[key])
        bonus = {"A": .06, "B": .04, "C": .02}.get(grade, 0)
        score = relevance * (1 + bonus)
        match = dict(mode="hybrid", model=semantic.MODEL, digest=digest, lexical_rank=lexical.get(key),
                     semantic_rank=rank, cosine=scores[key], relevance=relevance,
                     grade=grade, evidence_bonus=bonus, score=score)
        ranked.append((-score, key, match))
    for _, key, match in sorted(ranked)[:limit]:
        if manifest is not None:
            match["captures"] = provenance(candidates[key], manifest)
        yield dict(candidates[key], match=match)


def historical(index, *, before, **query):
    """Keep later documents out of both candidate selection and BM25 statistics."""
    if before is None:
        raise ValueError("historical lookup requires --before")
    with closing(sqlite3.connect(":memory:")) as db:
        populate(db, before=before)
        yield from hybrid(db, index=index, **query)


def evaluate():
    """Rebuild each historical corpus so future terms cannot affect BM25 weights."""
    groups = defaultdict(list)
    for case in catalog.load(Path(__file__).with_name("evaluation.json")):
        groups[case["before"]].append(case)
    for year, cases in groups.items():
        with closing(sqlite3.connect(":memory:")) as db:
            populate(db, before=year)
            for case in cases:
                query = case["query"]
                hits = list(find(db, **query))
                ids = [e["id"] for e in hits]
                baseline = [e["id"] for e in find(db, text=query["text"])]
                expected = set(case["expected"])
                cited = all(e["season"] < year and e["claims"] and
                            all(c["sources"] for c in e["claims"]) for e in hits)
                yield {"before": year, "question": case["question"], "ids": ids,
                       "expected": sorted(expected), "text_only_hits": len(expected.intersection(baseline)),
                       "filtered_hits": len(expected.intersection(ids)),
                       "passed": cited and (expected <= set(ids) if expected else not ids)}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build").add_argument("--semantic", action="store_true")
    commands.add_parser("evaluate")
    fit = commands.add_parser("fit", help=design_fit.__doc__)
    fit.add_argument("--json", action="store_true", required=True, help="read one UTF-8 JSON request on stdin")
    arch = commands.add_parser("archetypes", help=archetypes.__doc__)
    arch.add_argument("--json", action="store_true", required=True, help="read one UTF-8 JSON request on stdin")
    motion.add_commands(commands.add_parser("motion", help=motion.__doc__))
    search = commands.add_parser("find")
    motion.add_evidence(search)
    search.add_argument("--hybrid", action="store_true")
    search.add_argument("--historical", action="store_true",
                        help="rebuild hybrid search candidates and word statistics before the cutoff")
    for key in (*FACETS, "kind", "team", "piece", "shape", "material", "text"):
        search.add_argument("--" + key)
    search.add_argument("--season", type=int)
    search.add_argument("--dimension", nargs=3, metavar=("NAME", "MIN_MM", "MAX_MM"))
    search.add_argument("--before", type=int)
    search.add_argument("--limit", default=5, type=int)
    args = vars(parser.parse_args())
    try:
        command = args.pop("command")
        if command == "fit":
            request = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
            print(json.dumps(design_fit.report(request), allow_nan=False))
            return
        if command == "archetypes":
            request = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
            print(json.dumps(archetypes.report(request), allow_nan=False))
            return
        if command == "motion":
            return motion.run(argparse.Namespace(**args))
        if command == "evaluate":
            checks = list(evaluate())
            for check in checks:
                print(json.dumps(check, ensure_ascii=False))
            raise SystemExit(0 if checks and all(c["passed"] for c in checks) else 1)
        if command == "build":
            print(f"Indexed {rebuild(embeddings=args['semantic'])} examples")
            return
        if not DATABASE.exists():
            parser.error("run python tools/discovery.py build first")
        with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)) as db:
            use_hybrid = args.pop("hybrid")
            if args.pop("historical"):
                if not use_hybrid:
                    parser.error("--historical requires --hybrid")
                hits = historical(db, **args)
            elif use_hybrid:
                path = artifacts.HOME / "manifest.json"
                hits = hybrid(db, manifest=catalog.load(path) if path.exists() else None, **args)
            else:
                hits = find(db, **args)
            for e in hits:
                print(json.dumps(e, ensure_ascii=False))
    except (ValueError, OSError, sqlite3.Error, semantic.Unavailable) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
