"""Build and query a disposable local SQLite index of public design examples."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory

import compendium as catalog

DATABASE = catalog.ROOT / "local/discovery.sqlite"
TAGS = ("problem", "condition", "failure", "pattern", "metric")
FACETS = ("function", "type", "serves", "basis", "grade", *TAGS)
SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE robot(id TEXT PRIMARY KEY, season INTEGER, team TEXT);
CREATE TABLE example(id TEXT PRIMARY KEY, robot TEXT REFERENCES robot, kind TEXT, name TEXT);
CREATE TABLE facet(example TEXT REFERENCES example, key TEXT, value TEXT,
                   PRIMARY KEY(example,key,value));
CREATE INDEX by_value ON facet(key,value,example);
CREATE TABLE piece(id INTEGER PRIMARY KEY, season INTEGER, name TEXT, shape TEXT, material TEXT,
                   UNIQUE(season,name));
CREATE TABLE dimension(piece INTEGER REFERENCES piece, name TEXT, mm REAL, PRIMARY KEY(piece,name));
CREATE TABLE handles(example TEXT REFERENCES example, piece INTEGER REFERENCES piece,
                     PRIMARY KEY(example,piece));
CREATE TABLE claim(id INTEGER PRIMARY KEY, example TEXT REFERENCES example, part TEXT,
                   text TEXT, basis TEXT);
CREATE TABLE citation(claim INTEGER REFERENCES claim, url TEXT, PRIMARY KEY(claim,url));
CREATE VIRTUAL TABLE search USING fts5(title, problem, detail, tags, tokenize='porter unicode61');
-- Materialize the same JSON contract as the compendium CLI for fast retrieval.
CREATE TABLE result(example TEXT PRIMARY KEY REFERENCES example, payload TEXT);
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


def insert_example(db, robot, e, pieces):
    key = e["id"]
    row = db.execute("INSERT INTO example VALUES(?,?,?,?)", (key, robot, e["kind"], e["name"]))
    tags = []
    for field, values in facets(e):
        db.executemany("INSERT INTO facet VALUES(?,?,?)", [(key, field, v) for v in sorted(set(values))])
        if field in TAGS or field == "type":
            tags.extend(values)
    for p in e["pieces"]:
        db.execute("INSERT INTO handles VALUES(?,?)", (key, pieces[p["id"]]))
        tags.extend([p["id"], p["shape"]])
    for c in e["claims"]:
        claim = db.execute("INSERT INTO claim(example,part,text,basis) VALUES(?,?,?,?)",
                           (key, c["part"], c["text"], c["basis"])).lastrowid
        db.executemany("INSERT INTO citation VALUES(?,?)", [(claim, u) for u in sorted(set(c["sources"]))])
    _, detail = catalog.texts(e)
    db.execute("INSERT INTO search(rowid,title,problem,detail,tags) VALUES(?,?,?,?,?)", (row.lastrowid,
        e["name"] + " " + (e.get("type") or ""), " ".join(e["solves"]), detail, " ".join(tags)))
    db.execute("INSERT INTO result VALUES(?,?)", (key, json.dumps(e, ensure_ascii=False)))



def populate(db):
    db.executescript(SCHEMA)
    seasons = catalog.seasons()
    pieces = {}
    for year, season in seasons.items():
        pieces[year] = {}
        for p in season["pieces"]:
            physical = p.get("physical", {})
            pk = db.execute("INSERT INTO piece VALUES(NULL,?,?,?,?)", (
                year, p["id"], physical.get("shape"), physical.get("material"))).lastrowid
            pieces[year][p["id"]] = pk
            db.executemany("INSERT INTO dimension VALUES(?,?,?)", [
                (pk, k, v) for k, v in physical.get("dimensions_mm", {}).items()])
    for path, r in catalog.robots().items():
        if errors := catalog.check_robot(path, r, seasons):
            raise ValueError("\n".join(errors))
        year = r["season"]
        db.execute("INSERT INTO robot VALUES(?,?,?)", (r["id"], year, r["team"]))
        for e in catalog.examples(r, seasons[year]):
            insert_example(db, r["id"], e, pieces[year])
    return db.execute("SELECT count(*) FROM example").fetchone()[0]


def rebuild(path=DATABASE):
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as temp:
        fresh = Path(temp) / "new.sqlite"
        with closing(sqlite3.connect(fresh)) as db, db:
            count = populate(db)
        fresh.replace(path)
    return count


def find(db, *, text=None, limit=5, before=None, **filters):
    query = "SELECT e.id FROM example e JOIN robot r ON r.id=e.robot"
    order = "e.id"
    where, params = [], []
    if text:
        words = [w for w in dict.fromkeys(re.findall(r"[^\W_]+", text.lower())) if w not in catalog.STOP]
        if not words:
            raise ValueError("supply searchable words")
        query += " JOIN search ON search.rowid=e.rowid"
        where.append("search MATCH ?")
        params.append(" OR ".join(f'"{w}"' for w in words))
        order = "bm25(search, 5, 3, 1, 2), e.id"
    if before:
        where.append("r.season < ?")
        params.append(before)
    pieces = []
    for key, value in filters.items():
        if value is None:
            continue
        if key in FACETS:
            where.append("e.id IN (SELECT example FROM facet WHERE key=? AND value=?)")
            params.extend([key, value])
        elif key in ("piece", "shape", "material"):
            pieces.append("p." + ("name" if key == "piece" else key) + "=?")
        elif key in ("team", "season", "kind"):
            where.append(key + "=?")
            params.append(value)
        else:
            raise ValueError(f"unknown filter {key}")
    if pieces:
        where.append("e.id IN (SELECT h.example FROM handles h JOIN piece p ON h.piece=p.id WHERE "
                     + " AND ".join(pieces) + ")")
        params.extend(v for k, v in filters.items() if k in ("piece", "shape", "material") and v is not None)
    if where:
        query += " WHERE " + " AND ".join(where)
    for key, in db.execute(query + " ORDER BY " + order + " LIMIT ?", [*params, limit]):
        yield json.loads(db.execute("SELECT payload FROM result WHERE example=?", (key,)).fetchone()[0])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build")
    search = commands.add_parser("find")
    for key in (*FACETS, "kind", "team", "piece", "shape", "material", "text"):
        search.add_argument("--" + key)
    search.add_argument("--season", type=int)
    search.add_argument("--before", type=int)
    search.add_argument("--limit", default=5, type=int)
    args = vars(parser.parse_args())
    try:
        if args.pop("command") == "build":
            print(f"Indexed {rebuild()} examples")
            return
        if not DATABASE.exists():
            parser.error("run python tools/discovery.py build first")
        with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)) as db:
            for e in find(db, **args):
                print(json.dumps(e, ensure_ascii=False))
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
