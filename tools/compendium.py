"""Check compendium records and render a robot's story.

Usage: python tools/compendium.py check
       python tools/compendium.py story 2023-254
       python tools/compendium.py types
       python tools/compendium.py find [--type ID] [--function F] [--season Y] [--piece P] [--serves O] [--text WORDS] [--limit N]
"""
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FUNCTIONS = ["drive", "acquire", "retain", "transfer", "position", "deliver", "endgame", "sense", "structure"]
BASES = {"team", "observer", "record", "inference"}
ASSET_STATES = {"opened", "listed", "withheld"}
BEATS = {"bet": 35, "demand": 70, "auto": 60, "cycle": 60, "endgame": 60, "fallback": 60,
         "gave_up": 70, "changed": 70, "outcome": 50}
TITLES = {"bet": "The bet", "demand": "The demand", "auto": "Auto", "cycle": "Cycle", "endgame": "Endgame",
          "fallback": "Fallback", "gave_up": "What it gave up", "changed": "What changed", "outcome": "The outcome"}
ADDED = {(x["season"], x["team"]): x for x in json.loads((ROOT / "data/added.json").read_text(encoding="utf-8"))}
MATCH = ("auto", "cycle", "endgame", "fallback")
PRIVATE = re.compile(r"\[\[|wiki/(?:sources|authored|concepts)|raw/clippings|(?<![A-Za-z])[A-Za-z]:\\\\|wiki-vault|\.wiki-\w+|[\w.+-]+@[\w-]+\.(?:com|org|net|edu|us)\b")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


SHORTENED = {x["team"]: {"rank": x["rank"], "count": x["count"]} for x in load(ROOT / "data/shortened.json")}
MECHANISM_TYPES = load(ROOT / "data/mechanism-types.json")
ENGINEERING = load(ROOT / "data/engineering.json")
CAD_UNITS = {key: {"cad-volume": "cm3", "cad-teeth": "count",
                   "cad-reduction": "motor rev/output rev"}.get(key, "mm")
             for key in ENGINEERING["metrics"] if key.startswith("cad-")}
FACETS = ("problems", "conditions", "failures", "patterns")
# Only ambiguous metric families take editorial labels. Direct observations
# are reserved for the playback and telemetry measurements in motion.py.
REVIEWABLE_METRICS = {
    "command": {"drive-gear-spec", "output-reduction", "roller-reduction", "wheel-diameter",
                "shot-distance", "shooter-speed"},
    "estimate": {"angle-travel", "approach-time-saved", "climb-time", "cycle-time-saved",
                 "extension-time", "hopper-capacity", "rotation-time", "trigger-delay",
                 "localization-error", "path-planning-time-saved", "pickup-position-allowance",
                 "roller-spec-rpm", "shot-rate", "spinup-time", "turret-speed"},
    "reported": {"angle-travel", "lift-travel", "auto-time-saved", "brownouts-per-match-limit", "climb-success", "climb-time",
                 "cycle-time-saved", "deploy-time", "drive-speed", "extension-time", "feed-rate",
                 "feed-time", "joint-error-limit", "localization-error", "loop-runtime",
                 "pickups-per-match", "rotation-time", "scoring-success",
                 "shot-distance", "shot-feeder-share", "shot-flywheel-share", "shot-hopper-share",
                 "shot-rate", "shot-window-energy", "shuttling-energy-increase", "spinup-time",
                 "trigger-delay", "vacuum-ready-time", "vision-rate", "zeroing-window-half-angle"},
}
DIMENSIONS = {
    "bin": {"diameter", "height"},
    "sphere": {"diameter", "diameter_tolerance"},
    "gear": {"outer_diameter", "thickness"},
    "box": {"length", "width", "height"},
    "annulus": {"outer_diameter", "inner_diameter", "thickness"},
    "torus": {"outer_diameter", "inner_diameter", "thickness"},
    "cone": {"height", "diameter"},
    "cube": {"length"},
    "tube": {"length", "outer_diameter", "inner_diameter"},
}


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def vocabulary_errors(vocab):
    if not isinstance(vocab, dict) or set(vocab) != {*FACETS, "metrics"}:
        yield "engineering vocabulary needs problems, conditions, failures, patterns and metrics"
        return
    for group, entries in vocab.items():
        if not isinstance(entries, dict) or not entries:
            yield f"{group} needs a dictionary of terms"
            continue
        for term, definition in entries.items():
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", term) or not nonblank(definition):
                yield f"invalid {group} term or definition for {term!r}"
    if PRIVATE.search(json.dumps(vocab, ensure_ascii=False)):
        yield "private reference in engineering vocabulary"


def number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def physical_errors(piece):
    if "physical" not in piece:
        return
    p = piece["physical"]
    if not isinstance(p, dict) or p.keys() - {"shape", "material", "dimensions_mm"}:
        yield "invalid physical description"
        return
    shape = p.get("shape")
    if not nonblank(shape) or shape not in DIMENSIONS:
        yield "unknown physical shape"
        return
    if "material" in p and not nonblank(p["material"]):
        yield "material must be nonempty text"
    dims = p.get("dimensions_mm", {})
    if not isinstance(dims, dict) or any(
        key not in DIMENSIONS[shape] or not number(value) or value <= 0 for key, value in dims.items()
    ):
        yield f"invalid dimensions_mm for {shape}"
        return
    for small, large in (("inner_diameter", "outer_diameter"), ("diameter_tolerance", "diameter")):
        if small in dims and (large not in dims or dims[small] >= dims[large]):
            yield f"{small} requires a larger {large}"


def check_types():
    errors = []
    names = set()
    for type_id, kind in MECHANISM_TYPES.items():
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", type_id):
            errors.append(f"mechanism type {type_id!r} needs a lowercase hyphenated ID")
        if not isinstance(kind, dict) or not all(
            isinstance(kind.get(key), str) and kind[key].strip() for key in ("name", "group", "description")
        ):
            errors.append(f"mechanism type {type_id!r} needs a name, group and description")
            continue
        name = kind["name"].casefold()
        if name in names:
            errors.append(f"mechanism type name {kind['name']!r} is repeated")
        names.add(name)
    return errors


def type_errors(mechanism):
    yield from tag_errors(mechanism, mechanism.get("design_types", []), "design type", MECHANISM_TYPES)


def valid_refs(refs, mechanism):
    return isinstance(refs, list) and bool(refs) and all(
        type(i) is int and 0 <= i < len(mechanism["facts"]) for i in refs
    )


def tag_errors(mechanism, assigned, label, vocabulary):
    if not isinstance(assigned, list):
        yield f"{label} tags must be an array"
        return
    seen = set()
    for tag in assigned:
        if not isinstance(tag, dict) or set(tag) != {"id", "facts"} or not isinstance(tag["id"], str):
            yield f"each {label} needs an ID and fact indexes"
            continue
        type_id, facts = tag["id"], tag["facts"]
        if type_id not in vocabulary:
            yield f"unknown {label} {type_id!r}"
        if type_id in seen:
            yield f"duplicate {label} {type_id!r}"
        seen.add(type_id)
        if not valid_refs(facts, mechanism):
            yield f"{label} {type_id!r} needs valid zero-based mechanism fact indexes"
        elif len(facts) != len(set(facts)):
            yield f"{label} {type_id!r} repeats a fact index"


def cad_errors(key, fact):
    cad = fact.get("cad")
    if (not isinstance(cad, dict) or set(cad) != {"sha256", "member", "frame", "method", "locator", "limit"}
            or not all(nonblank(v) and v.isprintable() for v in cad.values())
            or not re.fullmatch("[0-9a-f]{64}", cad["sha256"])):
        yield f"{key} needs CAD provenance and file SHA-256"
        return
    if (re.search(r"(^/|:|\\|(?:^|/)\.\.?(?:/|$))", cad["member"])
            or any(re.search(r"(?i)(?:file:|[a-z]:[/\\]|/users/|/home/|\\\\)", v) for v in cad.values())):
        yield f"{key} needs public relative CAD locators"
    value = fact.get("value")
    if (fact.get("basis") != "inference" or fact.get("unit") != CAD_UNITS[key]
            or not number(value) or value < 0 or value == 0 and key != "cad-gap"
            or key == "cad-teeth" and int(value) != value):
        yield f"{key} needs a CAD inference in {CAD_UNITS[key]}"


def reviewed_evidence(tag, fact):
    kind = tag.get("evidence")
    field = tag["id"].removesuffix("-min").removesuffix("-max")
    if not isinstance(kind, str) or field not in REVIEWABLE_METRICS.get(kind, ()):
        return "unknown"
    if kind == "reported" and fact.get("basis") != "team":
        return "unknown"
    return kind


def engineering_errors(mechanism):
    eng = mechanism.get("engineering", {})
    if not isinstance(eng, dict) or eng.keys() - {*FACETS, "metrics", "evidence"}:
        yield "invalid engineering fields"
        return
    for group in FACETS:
        yield from tag_errors(mechanism, eng.get(group, []), group, ENGINEERING[group])
    if "evidence" in eng:
        e = eng["evidence"]
        if (not isinstance(e, dict) or set(e) != {"grade", "facts", "reason"}
                or e["grade"] not in tuple("ABCDE") or not nonblank(e["reason"])
                or not valid_refs(e["facts"], mechanism) or len(set(e["facts"])) != len(e["facts"])):
            yield "evidence needs a grade A-E, unique fact indexes and a reason"
        elif e["grade"] != "E" and all(mechanism["facts"][i]["basis"] == "inference" for i in e["facts"]):
            yield "inference alone supports only grade E"
    metrics = eng.get("metrics", [])
    if not isinstance(metrics, list):
        yield "metrics must be an array"
        return
    seen = set()
    for m in metrics:
        if (not isinstance(m, dict) or m.keys() - {"id", "fact", "evidence"}
                or "fact" not in m or not nonblank(m.get("id"))
                or m["id"] not in ENGINEERING["metrics"] or not valid_refs([m["fact"]], mechanism)):
            yield "metric needs a known id and a valid fact index"
            continue
        key = m["id"], m["fact"]
        if key in seen:
            yield f"duplicate metric reference {key}"
        seen.add(key)
        fact = mechanism["facts"][m["fact"]]
        if "evidence" in m and reviewed_evidence(m, fact) == "unknown":
            yield f"invalid evidence for metric {m['id']} and its fact basis"
        if m["id"] in CAD_UNITS:
            if not isinstance(fact.get("src"), list) or len(fact["src"]) != 1:
                yield f"{m['id']} needs one model source"
            yield from cad_errors(m["id"], fact)
        elif "cad" in fact:
            yield "CAD facts need dedicated CAD metrics"
        if not number(fact.get("value")) or not nonblank(fact.get("unit")):
            yield f"metric {m['id']} needs a numeric fact with a unit"
    for i, fact in enumerate(mechanism["facts"]):
        if "cad" in fact and not any(index == i for _, index in seen):
            yield f"CAD fact {i} needs a metric"


def seasons():
    return {s["year"]: s for s in map(load, sorted((ROOT / "data/seasons").glob("*.json")))}


def robots():
    return {p: load(p) for p in sorted((ROOT / "data/robots").glob("*/*.json"))}


def claims(rec):
    for beat, items in rec["story"].items():
        for c in items:
            yield f"story.{beat}", c
    for f in rec["functions"]:
        for c in f["facts"] + f.get("solves", []) + f.get("cost", []):
            yield f"functions.{f['name']}", c
    for d in rec["decisions"]:
        yield f"decisions.{d['choice'][:30]}", d


def check_robot(path, rec, all_seasons):
    errs = []
    say = lambda m: errs.append(f"{path.relative_to(ROOT).as_posix()}: {m}")
    if rec["id"] != f"{rec['season']}-{rec['team']}" or path.parent.name != str(rec["season"]) or path.stem != rec["team"]:
        say("id, season, team and path disagree")
    season = all_seasons.get(rec["season"])
    if not season:
        say(f"no season record for {rec['season']}")
        return errs
    objectives = {o["id"] for o in season["objectives"]}
    pieces = {x["id"] for x in season["pieces"]}
    ids = [slug(f["name"]) for f in rec["functions"]]
    ids += ["decision-" + slug(d["choice"]) for d in rec["decisions"]]
    if len(ids) != len(set(ids)):
        say("two examples share an id")
    src = rec["sources"]
    for sid, s in src.items():
        if not all(s.get(k) for k in ("title", "url", "publisher", "read")) or not s["url"].startswith("https://"):
            say(f"source {sid} needs title, https url, publisher, read")
    used = set()
    for where, c in claims(rec):
        if c.get("basis") not in BASES:
            say(f"{where}: basis missing or unknown")
        if not c.get("src"):
            say(f"{where}: no sources")
        for sid in c.get("src", []):
            used.add(sid)
            if sid not in src:
                say(f"{where}: unknown source {sid}")
        if "value" in c and not c.get("unit"):
            say(f"{where}: value without unit")
    res = rec.get("results") or {}
    if not all(k in res for k in ("division", "division_opr", "opr_rank", "record", "src")):
        say("results incomplete")
    else:
        a, rank = ADDED.get((rec["season"], rec["team"])), res["opr_rank"]
        if "shortened" in res and (rec["season"] != 2020 or rec["team"] not in SHORTENED
                                   or res["shortened"] != SHORTENED[rec["team"]]):
            say("shortened-season selection disagrees with data/shortened.json")
        if season.get("ranking"):
            selection = res.get("selection")
            if not isinstance(selection, str) or not selection.strip() or not res["src"]:
                say("curated selection needs an explanation and sources")
            if a or res.get("added") or any(res[k] is not None for k in ("division", "division_opr", "opr_rank")):
                say("curated selection cannot carry championship or blended ranks")
        elif a:
            if (res.get("added") != {"why": a["why"], "rank": a["blended_rank"] or a["season_rank"]}
                    or not res.get("note") or any(res[k] != a[k] for k in ("division", "division_opr", "opr_rank"))):
                say("results disagree with data/added.json")
        elif res.get("added") or type(rank) is not int or not 1 <= rank <= 20:
            say("neither in the championship top 20 nor in data/added.json")
    for sid in res.get("src", []):
        used.add(sid)
        if sid not in src:
            say(f"results cite unknown source {sid}")
    for beat, items in rec["story"].items():
        if beat not in BEATS:
            say(f"unknown beat {beat}")
            continue
        words = sum(len(c["text"].split()) for c in items)
        if words > BEATS[beat]:
            say(f"beat {beat} has {words} words, limit {BEATS[beat]}")
    for f in rec["functions"]:
        for error in type_errors(f):
            say(f"{f['name']}: {error}")
        for error in engineering_errors(f):
            say(f"{f['name']}: {error}")
        for x in f["does"]:
            if x not in FUNCTIONS:
                say(f"unknown function {x}")
        for o in f.get("serves", []):
            if o not in objectives:
                say(f"{f['name']} serves unknown objective {o}")
        for x in f.get("pieces", []):
            if x not in pieces:
                say(f"{f['name']} handles unknown piece {x}")
    for kind in ("cad", "graphics", "documents", "code"):
        for a in rec["assets"].get(kind, []):
            if a["state"] not in ASSET_STATES:
                say(f"asset state {a['state']}")
            if a["src"] not in src:
                say(f"asset cites unknown source {a['src']}")
            used.add(a["src"])
            if a.get("format") == "Fusion" and not re.search(r"a360\.co|autodesk360\.com", a.get("url", "")):
                say("Fusion format without an Autodesk link")
    if missing_searches(rec):
        say("beats without evidence but no searches listed")
    for sid in set(src) - used:
        say(f"source {sid} is never cited")
    if PRIVATE.search(json.dumps(rec, ensure_ascii=False)):
        say("contains a vault path, wikilink or machine path")
    return errs


def empty_beats(rec):
    return [b for b in BEATS if not rec["story"].get(b)]


def missing_searches(rec):
    return bool(empty_beats(rec)) and not rec.get("searched")


def cite(c):
    tag = {"team": "team says", "observer": "observer", "record": "record", "inference": "our inference"}[c["basis"]]
    return f" _({tag}; {', '.join(c['src'])})_"


def story(rec, season):
    out = [f"# {rec['season']} {season['name']}: {rec['team']} {rec['team_name']}" + (f" - {rec['robot_name']}" if rec.get("robot_name") else ""), ""]
    for b in BEATS:
        items = rec["story"].get(b)
        if b == "auto":
            out += (["## The match", ""] if any(rec["story"].get(m) for m in MATCH) else [])
        if not items:
            continue
        head = "###" if b in MATCH else "##"
        out += [f"{head} {TITLES[b]}", "", " ".join(c["text"] + cite(c) for c in items), ""]
    if rec["functions"]:
        out += ["## How it works", "", "| Function | Mechanism | Description | Design types | Facts |", "|---|---|---|---|---|"]
        for fn in FUNCTIONS:
            for f in rec["functions"]:
                if fn == f["does"][0]:
                    facts = "; ".join(c["text"] + (f" ({c['value']} {c['unit']})" if "value" in c else "") + cite(c) for c in f["facts"])
                    kinds = ", ".join(MECHANISM_TYPES[t["id"]]["name"] for t in f.get("design_types", []))
                    out.append(f"| {', '.join(f['does'])} | {f['name']} | {f['type']} | {kinds or 'Unclassified'} | {facts} |")
        out.append("")
    if rec["decisions"]:
        out += ["## Decisions", ""]
        for d in rec["decisions"]:
            out.append(f"- **{d['choice']}** because {d['because']}" + (f", instead of {d['instead_of']}" if d.get("instead_of") else "")
                       + (f". Cost: {d['cost']}" if d.get("cost") else "") + cite(d))
        out.append("")
    rows = [(k, a) for k in ("cad", "graphics", "documents", "code") for a in rec["assets"].get(k, [])]
    if rows:
        out += ["## Where to find it", "", "| Kind | Format | Location | State | Source |", "|---|---|---|---|---|"]
        for k, a in rows:
            loc = f"[{a['what']}]({a['url']})" if a.get("url") else a["what"]
            out.append(f"| {k} | {a.get('format', 'not stated')} | {loc} | {a['state']} | {a['src']} |")
        out.append("")
    if empty_beats(rec):
        out += ["## What isn't public", "", "No source found for: " + ", ".join(TITLES[b].lower() for b in empty_beats(rec)) + ". Searched: " + "; ".join(rec["searched"]) + ".", ""]
    out += ["## Sources", ""] + [f"- {sid}: [{s['title']}]({s['url']}), {s['publisher']}, read {s['read']}" for sid, s in rec["sources"].items()]
    return "\n".join(out)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def example_claim(claim, part, sources):
    value = f": {claim['value']} {claim['unit']}" if "value" in claim else ""
    return {"part": part, "text": claim["text"] + value, "basis": claim["basis"],
            **{k: claim[k] for k in ("value", "unit") if k in claim},
            **({"cad": claim["cad"]} if part == "fact" and "cad" in claim else {}),
            "sources": [sources[s]["url"] for s in claim["src"]]}


def examples(rec, season):
    """Every mechanism and decision in a robot record, as one retrievable design example."""
    piece = {x["id"]: x for x in season["pieces"]}
    outcome = [c["text"] for c in rec["story"].get("outcome", [])]
    study = [{"kind": k, **{x: a[x] for x in ("what", "format", "url", "state") if x in a}}
             for k in ("cad", "documents", "code", "graphics") for a in rec["assets"].get(k, [])]
    base = {"season": rec["season"], "game": season["name"], "team": rec["team"], "team_name": rec["team_name"],
            "robot": rec.get("robot_name"), "outcome": outcome, "study": study}
    for f in rec["functions"]:
        stated = f.get("solves", []) + f["facts"] + f.get("cost", [])
        design_types = [
            {"id": tag["id"], "name": MECHANISM_TYPES[tag["id"]]["name"],
             "evidence": [example_claim(f["facts"][i], "fact", rec["sources"]) for i in tag["facts"]]}
            for tag in f.get("design_types", [])
        ]
        yield {"id": f"{rec['id']}/{slug(f['name'])}", "kind": "mechanism", "name": f["name"], "type": f["type"],
               "type_ids": [tag["id"] for tag in design_types], "design_types": design_types, "functions": f["does"],
               "engineering": f.get("engineering", {}),
               "pieces": [piece[x] for x in f.get("pieces", []) if x in piece], "serves": f.get("serves", []),
               "solves": [c["text"] for c in f.get("solves", [])],
               "facts": [c["text"] + (f": {c['value']} {c['unit']}" if "value" in c else "") for c in f["facts"]],
               "cost": [c["text"] for c in f.get("cost", [])],
               "claims": [example_claim(c, p, rec["sources"])
                          for p, cs in (("solves", f.get("solves", [])), ("fact", f["facts"]), ("cost", f.get("cost", []))) for c in cs],
               "basis": sorted({c["basis"] for c in stated}),
               "sources": sorted({rec["sources"][s]["url"] for c in stated for s in c["src"]}), **base}
    for d in rec["decisions"]:
        yield {"id": f"{rec['id']}/decision-{slug(d['choice'])}", "kind": "decision", "name": d["choice"], "functions": [], "pieces": [], "serves": [],
               "solves": [d["because"]], "instead_of": d.get("instead_of"), "cost": [d["cost"]] if d.get("cost") else [],
               "claims": [{"part": "decision", "text": d["choice"] + " because " + d["because"], "basis": d["basis"],
                           "sources": [rec["sources"][s]["url"] for s in d["src"]]}],
               "basis": [d["basis"]], "sources": sorted({rec["sources"][s]["url"] for s in d["src"]}), **base}


STOP = set("a an the of to and or in for without with while from at on by how it its is".split())


def stem(w):
    for s in ("ing", "ed", "es", "s", "e"):
        if w.endswith(s) and len(w) - len(s) >= 3:
            return w[: -len(s)]
    return w


def hit(w, text):
    return re.search(rf"\b{re.escape(stem(w))}(?:s|es|ed|ing|e|er|ers|ning|ming)?\b", text)


def texts(e):
    """What an example is about (name, type, problem) and everything else it says."""
    strong = " ".join([e["name"], e.get("type") or "", *e["solves"]]).lower()
    return strong, " ".join([*e.get("facts", []), *e["cost"], e.get("instead_of") or ""]).lower()


def find(args):
    opts = dict(zip(args[::2], args[1::2]))
    unknown = set(opts) - {"--type", "--function", "--season", "--piece", "--serves", "--text", "--limit"}
    if unknown or len(args) % 2 or opts.get("--function", FUNCTIONS[0]) not in FUNCTIONS:
        raise SystemExit(f"bad options {sorted(unknown) or args}; functions: {', '.join(FUNCTIONS)}")
    if "--type" in opts and opts["--type"] not in MECHANISM_TYPES:
        raise SystemExit(f"unknown design type {opts['--type']!r}; run python tools/compendium.py types")
    words = [w for w in dict.fromkeys(re.findall(r"[a-z0-9]+", opts.get("--text", "").lower())) if w not in STOP]
    phrase = " ".join(opts.get("--text", "").lower().split())
    ss, pool = seasons(), []
    for rec in robots().values():
        pool += examples(rec, ss[rec["season"]])
    docs = [(e, *texts(e)) for e in pool]
    idf = {w: math.log(1 + len(docs) / (1 + sum(bool(hit(w, strong) or hit(w, weak)) for _, strong, weak in docs))) for w in words}
    hits = []
    for e, strong, weak in docs:
        if "--type" in opts and opts["--type"] not in e.get("type_ids", []):
            continue
        if "--function" in opts and opts["--function"] not in e["functions"]:
            continue
        if "--season" in opts and str(e["season"]) != opts["--season"]:
            continue
        if "--piece" in opts and not any(opts["--piece"] in (x["id"], *x["shape"].split()) for x in e["pieces"]):
            continue
        if "--serves" in opts and opts["--serves"] not in e["serves"]:
            continue
        found = [w for w in words if hit(w, strong) or hit(w, weak)]
        if words and not found:
            continue
        name = f"{e['name']} {e.get('type') or ''}".lower()
        score = sum(idf[w] * (4 if hit(w, name) else 3 if hit(w, strong) else 1) for w in found) * (len(found) / len(words) if words else 1)
        if len(words) > 1 and phrase in f"{strong} {weak}":
            score *= 3
        hits.append((score, "team" in e["basis"], bool(e["cost"]), e))
    hits.sort(key=lambda h: h[:3], reverse=True)
    for *_, e in hits[: int(opts.get("--limit", 5))]:
        print(json.dumps(e, ensure_ascii=False))
    if not hits:
        print(json.dumps({"none": "no example matches", "records": len(robots())}))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] not in ("check", "story", "find", "types"):
        raise SystemExit(__doc__)
    if sys.argv[1] == "types":
        print(json.dumps(MECHANISM_TYPES, ensure_ascii=False, indent=2))
        return
    ss = seasons()
    if sys.argv[1] == "check":
        invalid = list(vocabulary_errors(ENGINEERING))
        if invalid:
            raise SystemExit("\n".join(invalid))
        errs = check_types()
        for year, season in ss.items():
            for piece in season["pieces"]:
                errs.extend(f"{year} {piece['id']}: {error}" for error in physical_errors(piece))
            if "ranking" in season:
                ranking = season["ranking"]
                source = ranking.get("source", {})
                if not all(ranking.get(k) for k in ("method", "note")) or not all(
                    source.get(k) for k in ("title", "url", "publisher", "read")
                ) or not source["url"].startswith("https://"):
                    errs.append(f"data/seasons/{year}.json: curated ranking needs a method, note and HTTPS source")
        records = robots()
        selected = set(ADDED) | {(2020, t) for t in SHORTENED}
        for year, team in sorted(selected - {(r["season"], r["team"]) for r in records.values()}):
            errs.append(f"Missing selection {year}-{team}")
        for p, rec in records.items():
            errs += check_robot(p, rec, ss)
            n = len(BEATS) - len(empty_beats(rec))
            print(f"{rec['id']}: {n}/{len(BEATS)} beats, {len(rec['functions'])} mechanisms, {len(rec['decisions'])} decisions")
        print("\n".join(errs) or "all records pass")
        raise SystemExit(1 if errs else 0)
    if sys.argv[1] == "find":
        return find(sys.argv[2:])
    for rec in robots().values():
        if rec["id"] == sys.argv[2]:
            print(story(rec, ss[rec["season"]]))
            return
    raise SystemExit(f"no record {sys.argv[2]}")


if __name__ == "__main__":
    main()
