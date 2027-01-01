"""Build the static site from data/ into dist/. Standard library only.

Usage: python tools/build_site.py
"""
import html
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path

from compendium import (
    BEATS, FUNCTIONS, MATCH, MECHANISM_TYPES, PRIVATE, ROOT, TITLES,
    ENGINEERING, empty_beats, examples, robots, seasons, slug, texts,
)
from discovery import facets
import archetypes
import workbench

DIST = ROOT / "dist"
E = html.escape
SS = dict(sorted(seasons().items(), reverse=True))  # newest season first everywhere
RS = {r["id"]: r for r in sorted(robots().values(), key=lambda r: -r["season"])}
EXAMPLES = [e for r in RS.values() for e in examples(r, SS[r["season"]])]
TEAMS = defaultdict(list)
for r in RS.values():
    TEAMS[r["team"]].append(r)
QUESTION = {"drive": "How does the robot move?", "acquire": "How does it get a piece, and from where?", "retain": "How does it hold a piece securely?",
            "transfer": "How does a piece move or turn between acquire and deliver?", "position": "How does it reach or aim?", "deliver": "How does the piece leave and score?",
            "endgame": "How does it earn endgame points?", "sense": "How does it know where it and the piece are, and what is automated?",
            "structure": "What packaging, frame or weight choice makes the rest possible?"}
SAY = {"team": "team says", "observer": "observer says", "record": "on record", "inference": "our reading"}
KINDS = {"cad": "CAD", "documents": "Binders, notebooks and documents", "code": "Code", "graphics": "Video and photo pages"}
ALSO = "Also strong all season"
WHY = "These robots made the blended top 20 or reached the season top 20 without playing a championship division qualification."
SHORT = "Shortened-season standouts"
SAMPLE = ("We rated 3,806 qualifications across 52 events before play stopped. Of 1,998 teams with at least eight matches, "
          "three of the top 20 already appear above (1690, 2910 and 1678). These are the other 17. "
          "A single event could qualify a team, so the estimates are sensitive to partners and schedules.")
ART = {  # each season's game piece, drawn
    2014: '<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="35" cy="39" r="32" fill="#3784df"/><path d="M9 21q30 9 37 48M42 8Q19 29 18 65" stroke="#1d519e" stroke-width="3" fill="none"/><circle cx="59" cy="58" r="36" fill="#ed424b"/><path d="M25 47q37 2 53 41M60 23Q32 53 46 91" stroke="#ac2536" stroke-width="3" fill="none"/><path d="M62 31q12 1 19 12" fill="none" stroke="#ff9290" stroke-width="5" stroke-linecap="round"/></svg>',
    2015: '<svg viewBox="0 0 100 100" aria-hidden="true"><path d="M52 25 76 6" stroke="#88d94a" stroke-width="9" stroke-linecap="round"/><path fill="#268756" d="M27 24h46l-6 39H33z"/><rect x="23" y="19" width="54" height="10" rx="3" fill="#45bd76"/><path d="M41 36h18l-2 15H43z" fill="#d9f3d4"/><path fill="#e6b921" d="M12 63h76l-6 30H18z"/><rect x="8" y="58" width="84" height="10" rx="3" fill="#ffde45"/><path d="M30 68v20m40-20v20" stroke="#b18812" stroke-width="5"/></svg>',
    2016: '<svg viewBox="0 0 100 100" aria-hidden="true"><path fill="#94a6bd" d="M9 13h14v12h12V13h14v12h12V13h14v25l-6 6 5 44H10l5-44-6-6z"/><path d="M15 44h54M20 84h52" stroke="#627790" stroke-width="7"/><path d="M28 88V66a12 12 0 0 1 24 0v22" fill="#354961"/><circle cx="73" cy="71" r="23" fill="#d0d4d7" stroke="#697888" stroke-width="3"/><path d="M60 66q3-8 12-9" stroke="#fafafa" stroke-width="5" stroke-linecap="round" fill="none"/></svg>',
    2017: '<svg viewBox="0 0 100 100" aria-hidden="true"><g fill="none" stroke="#f2a62b"><circle cx="44" cy="44" r="32" stroke-width="12" pathLength="100" stroke-dasharray="6 4"/><circle cx="44" cy="44" r="22" stroke-width="14"/></g><circle cx="77" cy="77" r="17" fill="#cce344"/></svg>',
    2018: '<svg viewBox="0 0 100 100" aria-hidden="true"><path d="M10 24 36 9h54L64 24z" fill="#ffe683"/><path d="M64 24 90 9v56L64 82z" fill="#db8e14"/><path d="M10 24h54v58H10z" fill="#f4d03a"/><path d="M32 35h10v8h8v8h6v8H44v12H30V59H18v-8h6v-8h8z" fill="#221a63"/></svg>',
    2019: '<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="40" cy="40" r="33" fill="#f0691c"/><path d="M17 37q2-15 18-20" fill="none" stroke="#ffac62" stroke-width="5" stroke-linecap="round"/><circle cx="64" cy="64" r="23" fill="none" stroke="#f4d03a" stroke-width="16"/></svg>',
    2020: '<svg viewBox="0 0 100 100" aria-hidden="true"><path d="M29 13h42l21 37-21 37H29L8 50z" fill="none" stroke="#55c8ef" stroke-width="9"/><circle cx="50" cy="50" r="25" fill="#f4d03a"/><path d="M51 31 36 54h12l-3 15 19-24H52l5-14z" fill="#221a63"/></svg>',
    2021: '<svg viewBox="0 0 100 100" aria-hidden="true"><path d="M8 46 50 10l42 36M19 37v51h62V37" fill="none" stroke="#55c8ef" stroke-width="9" stroke-linejoin="round"/><circle cx="50" cy="56" r="22" fill="#f4d03a"/><path d="M51 37 36 60h12l-3 15 19-24H52l5-14z" fill="#221a63"/></svg>',
    2022: '<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="36" cy="38" r="26" fill="#c8102e"/><path d="M16 22q20 14 8 40M56 20q-22 16-6 41" fill="none" stroke="#fdfdfb" stroke-width="3.5"/><circle cx="66" cy="68" r="26" fill="#1c5fae"/><path d="M46 52q20 14 8 40M86 50q-22 16-6 41" fill="none" stroke="#fdfdfb" stroke-width="3.5"/></svg>',
    2023: '<svg viewBox="0 0 100 100" aria-hidden="true"><path d="M33 12h14l17 62H16z" fill="#f2c230"/><path d="M10 74h60v10H10z" fill="#f2c230"/><rect x="60" y="52" width="34" height="32" rx="9" fill="#6a3fa0"/></svg>',
    2024: '<svg viewBox="0 0 100 100" aria-hidden="true"><ellipse cx="50" cy="52" rx="40" ry="26" fill="none" stroke="#f0691c" stroke-width="15"/></svg>',
    2025: '<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="66" cy="60" r="28" fill="#00a08f"/><rect x="8" y="14" width="64" height="26" rx="4" fill="#fdfdfb" stroke="#14181c" stroke-width="2" transform="rotate(-14 40 27)"/><ellipse cx="13" cy="35" rx="6" ry="13" fill="#aeb3b6" stroke="#14181c" stroke-width="2" transform="rotate(-14 13 35)"/></svg>',
    2026: '<svg viewBox="0 0 100 100" aria-hidden="true"><g fill="#f4d03a" stroke="#8a6a00" stroke-width="1.5"><circle cx="30" cy="66" r="19"/><circle cx="68" cy="68" r="19"/><circle cx="50" cy="35" r="19"/></g></svg>',
}


def art(year):
    return ART.get(year, f'<span class="year-art" aria-hidden="true">’{str(year)[-2:]}</span>')


def page(path, title, body, depth, season=None, desc=""):
    b = "../" * depth
    nav = "".join(f'<a href="{b}{y}/">{y}</a>' for y in SS)
    out = f"""<!doctype html>
<html lang="en" data-alliance="red"{f' data-season="{season}"' if season else ''}>
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#2b2180">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="stylesheet" href="{b}site.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect y='8' width='32' height='16' rx='5' fill='%23c3142d'/%3E%3C/svg%3E">
<script>try{{document.documentElement.dataset.alliance=localStorage.getItem("alliance")||"red"}}catch{{}}</script></head>
<body><a class="skip" href="#main">Skip to content</a>
<div class="wrap"><div class="bar"><a class="home" href="{b}">FRC bot compendium</a><nav aria-label="Seasons">{nav}</nav><nav aria-label="Browse"><a href="{b}workbench/">Workbench</a><a href="{b}functions/">By job</a><a href="{b}types/">By design type</a><a href="{b}teams/">Teams</a><a href="{b}about/">About</a></nav><button class="flip" type="button">Flip bumpers to blue</button></div></div>
<main id="main" class="wrap">
{body}
</main>
<footer><div class="wrap"><p>Robots belong to the teams that built them. Pictures load from their original public hosts, with source links on each robot page. This site is not affiliated with or endorsed by FIRST. An example is something to study: check it against your own season's rules before you use the idea.</p><p>For programs: <a href="{b}data/examples.json">examples.json</a>, <a href="{b}data/mechanism-types.json">mechanism-types.json</a>, <a href="{b}data/index.json">index.json</a>, <a href="{b}llms.txt">llms.txt</a>.</p></div></footer>
<script type="module" src="{b}site.js"></script></body></html>
"""
    f = DIST / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out, encoding="utf-8", newline="\n")


UNSIGNED = re.compile(r"^(?:An?|One|The)? ?(?:unsigned )?(?:thread )?(?:reply|replies|post)(?: that)? reads? as the team's (?:says|say|said)(?: that)?,? ", re.I)


def say(c):
    t = UNSIGNED.sub("", c["text"])
    return t[0].upper() + t[1:] if t != c["text"] else t


def cite(c):
    refs = "".join(f'<sup><a href="#src-{s}">[{s[1:]}]</a></sup>' for s in c["src"])
    if UNSIGNED.match(c.get("text", "")):
        return f'{refs} <span class="tag observer">unsigned reply, likely the team</span>'
    return refs if c["basis"] == "team" else f'{refs} <span class="tag {c["basis"]}">{SAY[c["basis"]]}</span>'


def para(items):
    return "".join(f"<p>{E(say(c))}{cite(c)}</p>" for c in items)


def fact(c):
    text = E(say(c))
    if "value" in c:
        text = text.removesuffix(".") + f": <strong>{c['value']} {E(c['unit'])}</strong>"
    return text + cite(c)


def pictures(rec):
    return [g for g in rec["assets"].get("graphics", []) if g.get("img")]


def hero(rec):
    ps = pictures(rec)
    return next((p for p in ps if p.get("hero")), None) or next((p for p in ps if p.get("kind") in ("robot-photo", "cad")), None)


def label(rec):
    return f"{rec['team']} {rec['team_name']}"


def has(rec):
    a = rec["assets"]
    fus = any(x.get("format") == "Fusion" for x in a.get("cad", []))
    tags = []
    if fus:
        tags.append('<span class="tag fusion">Fusion CAD</span>')
    elif any(x["state"] != "withheld" for x in a.get("cad", [])):
        tags.append('<span class="tag">CAD</span>')
    for k, t in (("documents", "documents"), ("code", "code")):
        if a.get(k):
            tags.append(f'<span class="tag">{t}</span>')
    count = len(pictures(rec))
    if count:
        tags.append(f'<span class="tag">{count} {"picture" if count == 1 else "pictures"}</span>')
    return "".join(tags)


def list_name(r):
    res = r["results"]
    if "shortened" in res:
        return "shortened"
    if res.get("selection"):
        return "curated"
    return "added" if res.get("added") else "top20"


def ranked(y):
    """Keep each original selection first, then its supplement in rating order."""
    def key(r):
        if "shortened" in r["results"]:
            return True, False, r["results"]["shortened"]["rank"]
        a = r["results"].get("added")
        return (bool(a), a["why"] == "season", a["rank"]) if a else (False, False, r["results"]["opr_rank"] or int(r["team"]))
    return sorted((r for r in RS.values() if r["season"] == y), key=key)


def split(y):
    rs = ranked(y)
    primary, extra = [], []
    for r in rs:
        (extra if list_name(r) in {"shortened", "added"} else primary).append(r)
    return primary, extra


def seat(r):
    h, name = hero(r), r.get("robot_name") or r["team_name"]
    img = f'<img data-hot loading="lazy" referrerpolicy="no-referrer" src="{E(h["img"])}" alt="">' if h else ""
    return f'<a class="seat" href="{r["season"]}/{r["team"]}/" aria-label="{E(label(r))}{": " + E(r["robot_name"]) if r.get("robot_name") else ""}, {r["season"]}"><figure class="keep">{art(r["season"])}{img}</figure><span class="bumper">{r["team"]}</span><small>{E(name)}</small></a>'


GRADES = dict(A="Measured performance", B="Repeated success", C="Operated",
              D="Design documented", E="Inference")


def search_index():
    """Keep search text and exact filters. Load full claims only for pinned seasons."""
    rows = []
    for e in EXAMPLES:
        row = {key: e[key] for key in ("id", "name", "team", "season", "kind")}
        row.update({k: sorted(set(v)) for k, v in facets(e) if v})
        row["pieces"] = [p["id"] for p in e["pieces"]]
        row["robot"] = e["robot"] or e["team_name"]
        row["title"] = e["name"] + " " + e.get("type", "")
        row["goal"] = " ".join(e["solves"])
        row["text"] = texts(e)[1]
        if e["claims"]:
            row["preview"] = e["claims"][0]["text"]
            row["by"] = e["claims"][0]["basis"]
        if e["cost"]:
            row["costCount"] = len(e["cost"])
        rows.append(row)
    return dict(rows=rows, labels=ENGINEERING, grades=GRADES, say=SAY,
                pieces={y: {p["id"]: p for p in s["pieces"]} for y, s in SS.items()},
                manuals={y: s["manual"]["url"] for y, s in SS.items()})


def filters():
    def select(name, label, options):
        if not isinstance(options, dict):
            options = {v: str(v).replace("-", " ").replace("_", " ") for v in sorted(options)}
        items = "".join(f'<option value="{E(str(k))}">{E(v)}</option>' for k, v in options.items())
        return f'<label>{label}<select name="{name}"><option value="">Any</option>{items}</select></label>'

    pieces = [p for s in SS.values() for p in s["pieces"]]
    physical = [p["physical"] for p in pieces if "physical" in p]
    labels = {"problems": "Problem", "patterns": "Design pattern", "conditions": "Operating condition",
              "failures": "Failure mode", "metrics": "Reported metric"}
    tags = "".join(select(k[:-1], label, {v: v.replace("-", " ") + " · " + ENGINEERING[k][v]
                                        for v in sorted(ENGINEERING[k])}) for k, label in labels.items())
    return f"""<details><summary>Engineering filters</summary><div class="criteria">{tags}
{select("grade", "Evidence grade", {k: f"{k} · {v}" for k, v in GRADES.items()})}</div></details>
<details><summary>Game piece &amp; size</summary><div class="criteria">
{select("piece", "Game piece", {p["id"] for p in pieces})}
{select("shape", "Shape", {p["shape"] for p in physical})}
{select("material", "Material", {p["material"] for p in physical if "material" in p})}
{select("dimension", "Dimension", {d for p in physical for d in p.get("dimensions_mm", {})})}
<label>Minimum (mm)<input name="low" type="number" min="0" step="any"></label>
<label>Maximum (mm)<input name="high" type="number" min="0" step="any"></label>
</div></details>
<details><summary>Team &amp; evidence</summary><div class="criteria">
{select("team", "Team", {r["team"]: label(r) for r in sorted(RS.values(), key=lambda r: int(r["team"]))})}
{select("before", "Before season", set(SS))}
{select("example", "Example", ["mechanism", "decision"])}
{select("serves", "Game objective", {o for e in EXAMPLES for o in e["serves"]})}
{select("basis", "Claim source", SAY)}
</div></details>"""


def local_preview(base=""):
    # Proposal checks span the full pre-cutoff archive, independent of the
    # game-piece query used for family ranking. Show only public robot links.
    request = json.loads((ROOT / "docs" / "pickup-shot.json").read_text(encoding="utf-8"))
    report = archetypes.report(request)
    check = report["proposal_checks"][0]
    count = check["single_robot_mechanism_matches"]
    references = []
    if count:
        for item in check["supporting_robots"][:3]:
            robot = RS[item["id"]]
            year, team = robot["season"], robot["team"]
            references.append(f'<a href="{base}{year}/{team}/">{year} · {team}</a>')
    links = " ".join(references)
    return f"""<button type="button" id="local" popovertarget="local-tools" hidden>
<span aria-hidden="true">&gt;_</span> More features with local install</button>
<aside id="local-tools" popover aria-labelledby="local-heading" hidden>
<button type="button" popovertarget="local-tools" popovertargetaction="hide" autofocus>Close</button>
<h2 id="local-heading">Local tools</h2>
<ul>
<li>Run custom whole-robot searches by game piece and mechanism combination.</li>
<li>Search an offline SQLite index or add semantic search.</li>
<li>Measure STEP and GLB files with optional CAD packages.</li>
</ul>
<a class="local-readme" href="https://github.com/ehartye/frc-bot-compendium#run-the-local-compendium">Setup instructions in the README →</a>
<p>Try the roller intake and flywheel launcher example with Python 3.14+. Of {report["corpus"]["robots_considered"]} robots before {request["before"]}, {count} list both mechanisms. Check fit and performance separately.</p>
<div class="local-examples">{links}</div>
</aside>"""


def steps(label):
    return (f'<div class="steps" hidden><button type="button" aria-label="Earlier {label}">←</button>'
            f'<button type="button" aria-label="More {label}">→</button></div>')


def home():
    lanes = ""
    for y, s in SS.items():
        top, also = ("".join(seat(r) for r in rs) for rs in split(y))
        heading = SHORT if y == 2020 else ALSO
        also = f'<header><h3 class="also">{heading}</h3>{steps(f"{y} {heading}")}</header><div class="lineup also" tabindex="0" role="region" aria-label="{y} robots, {heading}">{also}</div>' if also else ""
        classification = E(s["ranking"]["method"]) if s.get("ranking") else "Ranked 1 to 20"
        lanes += f'<section class="lane" data-season="{y}"><header><a href="{y}/">{art(y)}<div><h2>{y} {s["name"].title()}</h2><span>{classification}</span></div></a>{steps(f"{y} robots")}</header><div class="lineup" tabindex="0" role="region" aria-label="{y} robots, {classification.lower()}">{top}</div>{also}</section>'
    opts = "".join(f'<option value="{f}">{f}</option>' for f in FUNCTIONS)
    ys = "".join(f'<option value="{y}">{y}</option>' for y in SS)
    available = {type_id for e in EXAMPLES for type_id in e.get("type_ids", [])}
    kinds = "".join(f'<option value="{type_id}">{E(kind["name"])}</option>'
                    for type_id, kind in sorted(MECHANISM_TYPES.items(), key=lambda item: item[1]["name"])
                    if type_id in available)
    span = f"{min(SS)} to {max(SS)}"
    body = f"""<div class="lead"><h1>Pick a bumper</h1><p>Explore FRC robots from {span}. See what teams built, what they gave up, and where they published CAD, pictures, binders, and code. <a href="types/">Browse by design type</a> to find similar designs across seasons.</p></div>
<div class="home-tools">
<a class="bench-link" href="workbench/">Open the engineering workbench → <span>Model a mechanism, rank hardware and compare team evidence in your browser.</span></a>
{local_preview()}
</div>
<h2 id="find">Find a design example</h2>
<p>Pin up to three mechanisms across seasons to compare their evidence and tradeoffs.</p>
<form class="finder"><input name="q" type="search" placeholder="align without stopping" aria-label="What are you trying to do?"><select name="fn" aria-label="Job"><option value="">Any job</option>{opts}</select><select name="kind" aria-label="Design type"><option value="">Any design type</option>{kinds}</select><select name="season" aria-label="Season"><option value="">Any season</option>{ys}</select>
<div class="refine">{filters()}<button type="reset">Clear filters</button></div></form>
<div id="pins" hidden></div>
<p id="matches" role="status"></p><ul class="hits"></ul>
<button id="more" hidden>Show more</button>
<noscript><p>Search needs JavaScript. Browse <a href="functions/">by job</a> or <a href="types/">by design type</a>.</p></noscript>
{lanes}"""
    page("index.html", "FRC bot compendium", body, 0, desc=f"Robot design examples from FRC seasons {span}.")


def card(r, base):
    h = hero(r)
    pic = f'<figure class="pic keep">{art(r["season"])}<img data-hot loading="lazy" referrerpolicy="no-referrer" src="{E(h["img"])}" alt="{E(h["what"])}"></figure>' if h else f'<div class="pic">{art(r["season"])}</div>'
    bet = (r["story"].get("bet") or [{}])[0].get("text", "")
    return f'<a class="card" href="{base}{r["season"]}/{r["team"]}/">{pic}<span class="bumper">{r["team"]}</span><strong>{E(r["team_name"])}{": " + E(r["robot_name"]) if r.get("robot_name") else ""}</strong><p>{E(bet)}</p><span class="have">{has(r)}</span></a>'


def result_row(r):
    x = r["results"]
    div, opr = (x["division"], f'{x["division_opr"]:.2f}') if x["division"] else ("did not play", "")
    return f'<tr><td class="n">{x["opr_rank"] or ""}</td><td><a href="{r["team"]}/">{E(label(r))}</a></td><td>{div}</td><td class="n">{opr}</td><td class="n">{x["record"]}</td></tr>'


def season_page(y, s):
    rows = "".join(f'<tr><td>{E(o["label"])}</td><td class="n">{o.get("auto_points", "")}</td><td class="n">{o.get("teleop_points", "")}</td><td>{E(o.get("note", ""))}</td></tr>' for o in s["objectives"])
    pieces = ", ".join(f'{E(p["id"])} ({E(p["shape"])}, {E(p["size"])}, {E(p["compliance"])})' for p in s["pieces"])
    top, also = split(y)
    cards = "".join(card(r, "../") for r in top)
    heading, why, anchor = (SHORT, SAMPLE, "shortened") if y == 2020 else (ALSO, WHY, "added")
    more = f'<h2 id="also">{heading}</h2><p>{why} <a href="../about/#{anchor}">How these were chosen</a>.</p><div class="cards">{"".join(card(r, "../") for r in also)}</div>' if also else ""
    by = ""
    for f in FUNCTIONS:
        ms = [(r, m) for r in ranked(y) for m in r["functions"] if m["does"][0] == f]
        if ms:
            by += f'<h3 id="{f}">{f.title()}</h3><p class="muted">{QUESTION[f]}</p><div class="scroll"><table><tr><th>Robot</th><th>Mechanism</th><th>Type</th></tr>' + "".join(
                f'<tr><td><a href="{r["team"]}/">{r["team"]}</a></td><td><a href="{r["team"]}/#{slug(m["name"])}">{E(m["name"])}</a></td><td>{E(m["type"])}</td></tr>' for r, m in ms) + "</table></div>"
    res = "".join(result_row(r) for r in top) + (f'<tr><th colspan="5">{ALSO}</th></tr>' + "".join(result_row(r) for r in also) if also else "")
    ranking = s.get("ranking")
    if ranking:
        source = ranking["source"]
        method = f'<p>{E(ranking["note"])} <a href="{E(source["url"])}">{E(source["title"])}</a>.</p>'
        selection = "".join(f'<li><a href="{r["team"]}/">{E(label(r))}</a> · {E(r["results"]["selection"])}</li>' for r in top)
        results = f'<h2>Selection</h2><ul class="selection-list">{selection}</ul>'
        if also:
            details = "".join(f'<li><a href="{r["team"]}/">{E(label(r))}</a> · {E(r["results"]["selection"])}</li>' for r in also)
            results += f'<h3>{heading}</h3><ul class="selection-list">{details}</ul>'
    else:
        results = f"""<h2>Results</h2><div class="sheet scroll"><table><tr><th>Rank</th><th>Team</th><th>Division</th><th>OPR</th><th>{E(s.get("record_label", "Record"))}</th></tr>{res}</table></div><p class="muted" style="margin-top:1rem">Rank is by OPR in the championship division qualification matches. OPR credits points partners scored, so close ranks mean little. <a href="../about/">How the 20 were chosen</a>.</p>"""
        method = f'<p>{E(s["ranking_note"])}</p>' if s.get("ranking_note") else ""
    body = f"""<div class="season-head">{art(y)}<h1><span>{y}</span>{E(s["name"].title())}</h1></div>
<h2>The game</h2><p>Pieces: {pieces}. Scoring is restated from the <a href="{E(s["manual"]["url"])}">official manual</a>.</p>
<div class="sheet scroll"><table><tr><th>Objective</th><th>Auto</th><th>Later</th><th></th></tr>{rows}</table></div>
<h2>{E(ranking["method"]) if ranking else "The robots"}</h2>{method}<div class="cards">{cards}</div>
{more}
{f'<h2>Compared by job</h2><div class="sheet">{by}</div>' if by else ''}
{results}"""
    page(f"{y}/index.html", f"{y} {s['name'].title()} - FRC bot compendium", body, 1, y, f"Robot design examples from {y} {s['name'].title()}.")


def robot_page(r):
    y, s = r["season"], SS[r["season"]]
    h, res, st = hero(r), r["results"], r["story"]
    name = r.get("robot_name")
    if h:
        pic = f'<figure><a class="pic" href="{E(h["url"])}"><img data-hot referrerpolicy="no-referrer" src="{E(h["img"])}" alt="{E(h["what"])}"></a></figure>'
        credit = f'<p class="credit">{E(h["what"])}. Picture: <a href="{E(h["url"])}">{E(r["sources"][h["src"]]["publisher"])}</a></p>'
    else:
        pic = f'<figure><div class="pic">{art(y)}</div></figure>'
        credit = '<p class="credit">No picture of this robot is cleared to show. Try the video and photo pages below.</p>'
    ein = f'{res["einstein"]["role"].capitalize()}, {res["einstein"]["division"]} alliance' if res.get("einstein") else "No"
    facts = [(s.get("record_label", "Season record"), res["record"]), ("Division", f'{res["division"]}, OPR {res["division_opr"]:.2f}' if res["division"] else "Did not play at the championship"), ("On Einstein", ein)]
    if res.get("selection"):
        facts = [("Selection", res["selection"]), ("Season record", res["record"])]
    elif res.get("added"):
        facts.insert(2, ("Listed for", f"Rank {res['added']['rank']} in our {'season' if res['added']['why'] == 'season' else 'season and championship'} rating"))
        if res["opr_rank"]:
            facts.insert(3, ("Championship OPR rank", str(res["opr_rank"])))
    else:
        facts.insert(2, ("Top 20 rank", str(res["opr_rank"])))
    if r.get("variant"):
        facts.append(("Variant", r["variant"]))
    body = f"""<div class="robot-head"><div class="stand">{pic}<span class="bumper">{r["team"]}</span></div><div><h1>{E(name or label(r))}<span>{E(label(r)) + ', ' if name else ''}<a href="../">{y} {s["name"].title()}</a></span></h1><dl class="facts">{"".join(f"<dt>{E(a)}</dt><dd>{E(b)}</dd>" for a, b in facts)}</dl><p style="margin-top:1rem"><a href="../../teams/{r["team"]}/">Team {r["team"]} in other seasons</a></p>{credit}</div></div>"""
    if res.get("note"):
        body += f'<p class="muted" style="margin-top:1.2rem">{E(res["note"])}</p>'
    if st.get("bet"):
        body += f'<p class="bet">{E(" ".join(c["text"] for c in st["bet"]))}</p><p style="margin-top:.5rem">{"".join(cite(c) for c in st["bet"])}</p>'
    if any(st.get(b) for b in MATCH):
        cells = [b for b in ("auto", "cycle", "endgame") if st.get(b)]
        body += '<h2>The match</h2>'
        if len(cells) == 3:
            body += '<div class="match">' + "".join(f"<div><h3>{TITLES[b]}</h3>{para(st[b])}</div>" for b in cells) + "</div>"
        else:
            body += "".join(f'<div class="sheet" style="margin-bottom:.5rem"><h3>{TITLES[b]}</h3>{para(st[b])}</div>' for b in cells)
        if st.get("fallback"):
            body += f'<div class="sheet"><h3>{TITLES["fallback"]}</h3>{para(st["fallback"])}</div>'
    if r["functions"] or st.get("bet"):
        body += '<p class="muted">Unmarked statements are the team\'s own claims. Tags mark anything else.</p>'
    rest = [b for b in ("demand", "gave_up", "changed", "outcome") if st.get(b)]
    body += f'<h2>The story</h2><div class="beats">' + "".join(f"<div><h3>{TITLES[b]}</h3>{para(st[b])}</div>" for b in rest) + "</div>"
    if r["functions"]:
        done = {f: next((m for m in r["functions"] if f in m["does"]), None) for f in FUNCTIONS}
        path = "".join(f'<li class="on"><a href="#{slug(m["name"])}">{f}</a></li>' if m else f"<li>{f}</li>" for f, m in done.items())
        body += f'<h2>How it works</h2><ol class="path" aria-label="Jobs with a described mechanism">{path}</ol><div class="mechs">'
        for m in r["functions"]:
            body += f'<section class="sheet mech" id="{slug(m["name"])}"><div class="does">{", ".join(m["does"])}</div><h3>{E(m["name"])}</h3><p class="muted">{E(m["type"])}</p>'
            body += type_links([tag["id"] for tag in m.get("design_types", [])], "../../")
            body += "".join(f"<p>{E(say(c))}{cite(c)}</p>" for c in m.get("solves", []))
            body += "<ul>" + "".join(f"<li>{fact(c)}</li>" for c in m["facts"]) + "</ul>" if m["facts"] else ""
            body += "".join(f"<p><strong>Cost:</strong> {E(say(c))}{cite(c)}</p>" for c in m.get("cost", []))
            body += "</section>"
        body += "</div>"
    if r["decisions"]:
        body += "<h2>Decisions</h2>"
        for d in r["decisions"]:
            rows = [("Because", d["because"]), ("Instead of", d.get("instead_of")), ("Cost", d.get("cost"))]
            body += f'<div class="decision" id="decision-{slug(d["choice"])}"><h3>{E(d["choice"])}</h3><div><dl>' + "".join(f"<dt>{a}</dt><dd>{E(b)}</dd>" for a, b in rows if b) + f"</dl>{cite(d)}</div></div>"
    ps = [p for p in pictures(r) if p is not h]
    if ps:
        body += f'<h2>Pictures</h2><div class="gallery">' + "".join(
            f'<figure><a href="{E(p["url"])}"><img data-hot loading="lazy" referrerpolicy="no-referrer" src="{E(p["img"])}" alt="{E(p["what"])}"></a><figcaption>{E(p["what"])}. <a href="{E(p["url"])}">{E(r["sources"][p["src"]]["publisher"])}</a></figcaption></figure>' for p in ps) + "</div>"
    rows = ""
    for k, t in KINDS.items():
        for a in r["assets"].get(k, []):
            if a.get("img"):
                continue
            f = a.get("format", "not stated")
            fmt = f'<span class="tag{" fusion" if f == "Fusion" else ""}">{E(f)}</span>' + (f'<br><span class="muted">holds {E(a["holds"])}</span>' if a.get("holds") else "")
            loc = f'<a href="{E(a["url"])}">{E(a["what"])}</a>' if a.get("url") else E(a["what"])
            state = {"opened": "read for this page", "listed": "not opened by us", "withheld": "not published"}[a["state"]]
            rows += f"<tr><td>{t}</td><td>{fmt}</td><td>{loc}</td><td class='muted'>{state}</td></tr>"
    body += "<h2>Files and links</h2>" + (f'<div class="sheet scroll"><table class="files"><tr><th>Kind</th><th>Format</th><th>Link</th><th>Checked</th></tr>{rows}</table></div>' if rows else "<p>No files or links found.</p>")
    miss = empty_beats(r)
    if miss or not r["functions"]:
        what = [TITLES[b].lower() for b in miss] + ([] if r["functions"] else ["mechanisms"])
        body += f'<h2>What isn\'t public</h2><p>Public evidence not found for: {E(", ".join(what))}.</p><p class="muted">Searched: {E("; ".join(r["searched"]))}. Know of one? The team\'s own page is the best place to ask.</p>'
    body += '<h2>Sources</h2><ol class="sources">' + "".join(f'<li id="src-{k}" value="{k[1:]}"><a href="{E(x["url"])}">{E(x["title"])}</a>, {E(x["publisher"])}, read {x["read"]}</li>' for k, x in r["sources"].items()) + "</ol>"
    page(f"{y}/{r['team']}/index.html", f"{r['team']} {name or r['team_name']} ({y}) - FRC bot compendium", body, 2, y, f"{label(r)}'s {y} robot: story, mechanisms, pictures and files.")


def type_links(ids, base):
    if not ids:
        return '<p class="type-empty">No design type assigned</p>'
    links = "".join(f'<li><a href="{base}types/{type_id}/">{E(MECHANISM_TYPES[type_id]["name"])} <span aria-hidden="true">→</span></a></li>'
                    for type_id in ids)
    return f'<ul class="type-links" aria-label="Explore similar design types">{links}</ul>'


def type_example(example, evidence):
    claim_rows = []
    for claim in evidence:
        refs = " ".join(f'<a href="{E(url)}">Source {i}</a>' for i, url in enumerate(claim["sources"], 1))
        claim_rows.append(f'<p class="type-proof">{E(claim["text"])} <span class="tag {claim["basis"]}">{SAY[claim["basis"]]}</span> {refs}</p>')
    year, team = example["season"], example["team"]
    dest = f'../../{year}/{team}/#{example["id"].split("/", 1)[1]}'
    return (f'<li class="sheet type-example" data-season="{year}"><span class="type-team">{team}</span><div>'
            f'<a class="t" href="{dest}">{E(example["name"])}</a><p class="type-team-name">'
            f'{E(example["robot"] or example["team_name"])} · {", ".join(example["functions"])}</p>'
            f'{"".join(claim_rows)}</div></li>')


def type_pages():
    matches = defaultdict(lambda: defaultdict(list))
    for example in EXAMPLES:
        for tag in example.get("design_types", []):
            matches[tag["id"]][example["season"]].append(type_example(example, tag["evidence"]))
    groups = defaultdict(list)
    for type_id, kind in MECHANISM_TYPES.items():
        years = matches[type_id]
        n = sum(map(len, years.values()))
        name, description = E(kind["name"]), E(kind["description"])
        count = f'{n} {"example" if n == 1 else "examples"}'
        groups[kind["group"]].append(
            f'<li><a href="{type_id}/"><strong>{name}</strong><span>{description}</span><small>{count}</small></a></li>'
        )
        jumps = "".join(f'<li><a href="#year-{year}">{year} <small>{len(rows)}</small></a></li>' for year, rows in years.items())
        sections = "".join(f'<section class="type-season" data-season="{year}"><h2 id="year-{year}">'
                           f'{year} {E(SS[year]["name"].title())}</h2><ul class="hits">{"".join(rows)}</ul></section>'
                           for year, rows in years.items())
        seasons_nav = f'<nav aria-label="Jump to a season"><ul class="type-years">{jumps}</ul></nav>' if years else ""
        body = (f'<p class="type-back"><a href="../">All design types</a></p><div class="type-head"><h1>{name}</h1>'
                f'<p>{description}</p><p class="muted">{count} across {len(years)} {"season" if len(years) == 1 else "seasons"}.</p></div>'
                f'{seasons_nav}{sections or "<p>No cited examples for this design type yet.</p>"}')
        page(f"types/{type_id}/index.html", f"{kind['name']} - FRC bot compendium", body, 2, desc=kind["description"])
    classified = sum(bool(e.get("type_ids")) for e in EXAMPLES)
    total = sum(e["kind"] == "mechanism" for e in EXAMPLES)
    groups_html = "".join(f'<section><h2>{E(group)}</h2><ul class="type-grid">{"".join(items)}</ul></section>'
                          for group, items in groups.items())
    body = ('<div class="type-head"><h1>By design type</h1><p>Find robots that used the same principle for different games. '
            f'Each example links to the mechanism and the source behind its label.</p><p class="muted">'
            f'{classified} of {total} described mechanisms have a design type. The other mechanisms are still browsable '
            f'<a href="../functions/">by job</a>.</p></div>{groups_html}')
    page("types/index.html", "By design type - FRC bot compendium", body, 1, desc="Compare cited robot mechanisms across FRC seasons.")


def function_pages():
    body = '<div class="season-head" style="grid-template-columns:1fr"><h1>By job</h1></div><p>Pick the job your robot needs to do. To compare how teams did it, <a href="../types/">browse design types</a>.</p>'
    for f in FUNCTIONS:
        n = sum(f in m["does"] for r in RS.values() for m in r["functions"])
        body += f'<div class="decision"><h3><a href="{f}/">{f.title()}</a></h3><p>{QUESTION[f]} <span class="muted">{n} examples</span></p></div>'
        rows = ""
        for y in SS:
            es = [e for r in ranked(y) for e in examples(r, SS[y]) if f in e["functions"]]
            if es:
                rows += f"<h2>{y} {SS[y]['name'].title()}</h2><ul class='hits'>" + "".join(
                    f'<li class="sheet" data-season="{y}"><a class="t" href="../../{y}/{e["team"]}/#{e["id"].split("/")[1]}">{E(e["name"])}</a> <span class="muted">{e["team"]} {E(e["robot"] or e["team_name"])}. {E(e["type"])}</span>' + "".join(f"<p>{E(x['text'])}{'' if x['basis'] == 'team' else ' <span class=tag>' + SAY[x['basis']] + '</span>'}</p>" for x in [c for c in e["claims"] if c["part"] == "solves"] + [c for c in e["claims"] if c["part"] == "fact"][:3]) + "".join(f"<p><strong>Cost:</strong> {E(x['text'])}{'' if x['basis'] == 'team' else ' <span class=tag>' + SAY[x['basis']] + '</span>'}</p>" for x in e["claims"] if x["part"] == "cost") + "</li>" for e in es) + "</ul>"
        page(f"functions/{f}/index.html", f"{f.title()} - FRC bot compendium", f'<div class="season-head" style="grid-template-columns:1fr"><h1>{f.title()}</h1></div><p>{QUESTION[f]}</p>{rows or "<p>No examples yet.</p>"}', 2, desc=QUESTION[f])
    page("functions/index.html", "By job - FRC bot compendium", body, 1, desc="Design examples filed by the job they do.")


def team_pages():
    lst = "".join(f'<li><a href="{t}/">{E(label(rs[0]))}</a></li>' for t, rs in sorted(TEAMS.items(), key=lambda kv: int(kv[0])))
    page("teams/index.html", "Teams - FRC bot compendium", f'<div class="season-head" style="grid-template-columns:1fr"><h1>Teams</h1></div><ul class="chips">{lst}</ul>', 1, desc="All teams in the compendium.")
    for t, rs in TEAMS.items():
        page(f"teams/{t}/index.html", f"{label(rs[0])} - FRC bot compendium", f'<div class="season-head" style="grid-template-columns:1fr"><h1><span>Team {t}</span>{E(rs[0]["team_name"])}</h1></div><div class="cards">{"".join(card(r, "../../") for r in rs)}</div><p class="muted" style="margin-top:2rem">Only seasons when this team is in the compendium are listed.</p>', 2, desc=f"{label(rs[0])}'s robots in the compendium.")


def about():
    n_added = sum(bool(r["results"].get("added")) for r in RS.values())
    body = """<div class="season-head" style="grid-template-columns:1fr"><h1>About</h1></div>
<p>The compendium helps people, and programs that help them, find how other teams solved a step of robot design: what they built, why, what it cost, and where to study it.</p>
<h2>How the 20 were chosen</h2><p>For 2014–2019 and 2022–2026, we pooled championship division OPR tables from The Blue Alliance and kept the 20 highest. We recomputed OPR from the divisions’ qualification scores and matched to two decimals in all 94 divisions. OPR credits partners' points to a robot, and teams that missed the championship cannot appear. The cut is close: the 20th and 21st robots differ by 0.03 in 2022, 0.01 in 2024 and 0.04 in 2026.</p>
<h2 id="shortened">2020 and 2021</h2><p><a href="../2020/">2020</a> includes examples from official events that took place before the championship was canceled. The first eight are curated examples. A separate group adds 17 more from the top 20 by estimated scoring contribution in qualifying matches played before the shutdown. Teams needed at least eight matches. The sample is short and there was no championship to blend in. <a href="../2021/">2021</a> includes examples from INFINITE RECHARGE at Home. Both pages explain why each robot was selected.</p>
<h2 id="added">The added robots</h2><p>Each robot plays about ten championship qualification matches, so luck with partners moves the cut. For each ranked year, we estimated each robot’s scoring contribution from qualification scores. We used scores before the championship to predict division OPR, then blended that prediction with observed OPR, weighting both by uncertainty. The separate season rating includes division qualifications and requires eight matches. Robots in the top 20 of that blended rating that the OPR list misses are added after the 20, and so are robots in the season's top 20 that did not play in a championship division. That adds {n_added} robots. The 20 keep their places.</p><p>The blended rating is good enough to add a robot, not to rank one. On 658 championship playoff matches from 2022–2026 that neither rating had used, it picked the winner 64.1% of the time and OPR 62.5%. A gap that size could be chance (95% range -1.4 to +4.9 points). Both ratings see scoring only, so a strong defender can be missed. The code is <code>tools/roster/season.py</code>.</p>
<h2>How to read a page</h2><p>A statement with only a source number is the team's own claim, not a measurement. Others are tagged. <span class="tag observer">observer says</span> is someone else. <span class="tag record">on record</span> comes from results or rules. <span class="tag inference">our reading</span> is our inference, with its sources.</p><p>Coverage depends on what teams published and what is still accessible. Some older pages have only an event photograph or a short reveal, while others have binders and detailed design discussions.</p><p>Parts of the story with no source are listed once under "What isn't public", with where we looked. Not found does not mean it does not exist.</p>
<h2>Pictures and files</h2><p>Pictures load from the sites where they were published and link back there. We reviewed each picture and preferred robot-only views. Some team and competition photos also show people. If your team wants something changed or removed, say so and it will be.</p><p>CAD and files are links only. Fusion is marked only when the link is an Autodesk share link. "Not opened by us" means we saw the link on a page but did not open the file.</p>
<h2>Fonts</h2><p>Anybody, Hanken Grotesk, JetBrains Mono and Sofia Sans Extra Condensed, under the <a href="../fonts/OFL.txt">SIL Open Font License 1.1</a>.</p>""".replace("{n_added}", str(n_added))
    page("about/index.html", "About - FRC bot compendium", body, 1, desc="How robots were chosen and how to read a page.")
    page("404.html", "Not found - FRC bot compendium", '<div class="lead"><h1>Wrong pit</h1><p>That page is not here. Start from the <a href="/frc-bot-compendium/">wall of bumpers</a>.</p></div>', 0)


def data():
    d = DIST / "data"
    (d / "robots").mkdir(parents=True, exist_ok=True)

    def w(p, o):
        p.write_text(json.dumps(o, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    w(d / "workbench.json", dict(workbench.catalog(EXAMPLES, SS),
                                archive=list(archetypes.archive_tags(RS.values(), SS))))
    w(d / "examples.json", EXAMPLES)
    w(d / "search.json", search_index())
    w(d / "mechanism-types.json", MECHANISM_TYPES)
    w(d / "seasons.json", list(SS.values()))
    w(d / "index.json", [{"id": r["id"], "season": r["season"], "team": r["team"], "team_name": r["team_name"], "robot": r.get("robot_name"), "list": list_name(r), "page": f"{r['season']}/{r['team']}/", "record": f"data/robots/{r['id']}.json", "mechanisms": len(r["functions"]), "decisions": len(r["decisions"])} for r in RS.values()])
    for y in SS:
        w(d / f"{y}.json", [e for e in EXAMPLES if e["season"] == y])
    for r in RS.values():
        w(d / f"robots/{r['id']}.json", r)
    (DIST / "llms.txt").write_text("# FRC bot compendium\n\nFRC robot design examples grouped by season, job and design type. Ranked seasons show the championship top 20 and added robots that were strong all season. Disrupted seasons have curated selections, with a separate shortened-season sample in 2020. An example is a precedent to study under its own season's rules, not a design to copy.\n\n## Data\n- data/examples.json: every mechanism and decision. Fields: id, kind, name, type, functions, pieces, serves, solves, facts, cost, basis, sources, season, team, outcome, study (CAD, documents, code, graphics links). claims lists every statement with its part, basis and source URLs. Mechanisms have type_ids and design_types with cited evidence for each assigned type. An empty type_ids array means no type is assigned.\n- data/mechanism-types.json: design type IDs and their names, groups and descriptions. See types/ for cited examples.\n- data/<year>.json: the same for one season. data/seasons.json: pieces and objectives.\n- data/index.json: all robots; list is top20, added, curated or shortened (2020 only). data/robots/<year>-<team>.json: one full record.\n\n## Functions\n" + "".join(f"- {f}: {QUESTION[f]}\n" for f in FUNCTIONS) + "\n## Basis\nteam = the team's claim; observer = someone else; record = results or rules; inference = this site's reading.\n", encoding="utf-8")
    with (DIST / "llms.txt").open("a", encoding="utf-8") as guide:
        guide.write("""
## From a rough motion requirement
In a trusted local checkout with Python 3.14+, try python tools/motion.py launch --range-m 3 --shape sphere --json
or python tools/motion.py lift --travel-m 1.05 --time-s 0.4 --json. See docs/motion.md for trajectory constraints.
Keep team reports, design limits, operation grades and ideal calculations distinct. Follow each fact's sources.
Use the results to select prototype tests. A similar motion or shape cannot establish fit or scoring reliability.
""")
    (DIST / ".nojekyll").write_text("")


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "site", DIST)
    home()
    bench = DIST / "workbench"
    page("workbench/index.html", "Engineering workbench - FRC bot compendium",
         (bench / "layout.html").read_text(encoding="utf-8").replace("<!-- local-preview -->", local_preview("../")), 1,
         desc="Model seven FRC mechanisms and compare your targets with historical evidence.")
    (bench / "layout.html").unlink()
    historical = bench / "historical"
    page("workbench/historical/index.html", "Historical benchmark - FRC bot compendium",
         (historical / "layout.html").read_text(encoding="utf-8"), 2,
         desc="Try a past FRC challenge with earlier mechanisms and check the evidence.")
    (historical / "layout.html").unlink()
    shutil.copyfile(ROOT / "benchmarks/historical/report.json", historical / "report.json")
    for y, s in SS.items():
        season_page(y, s)
    for r in RS.values():
        robot_page(r)
    function_pages()
    type_pages()
    team_pages()
    about()
    data()
    files = [p for p in DIST.rglob("*") if p.suffix in (".html", ".json", ".txt")]
    bad = [(p.relative_to(DIST).as_posix(), m[0]) for p in files for m in [PRIVATE.search(p.read_text(encoding="utf-8"))] if m]
    links = sum(len(re.findall(r'href="(?!https?:|#|data:)', p.read_text(encoding="utf-8"))) for p in files if p.suffix == ".html")
    missing = set()
    for p in files:
        if p.suffix != ".html" or p.name == "404.html":
            continue
        for u in re.findall(r'(?:href|src)="(?!https?:|#|data:)([^"#]+)', p.read_text(encoding="utf-8")):
            t = (p.parent / u).resolve()
            if not (t / "index.html" if t.is_dir() else t).exists():
                missing.add(f"{p.relative_to(DIST).as_posix()} -> {u}")
    print(f"{len(files)} files, {links} internal links, {len(missing)} broken, {len(bad)} private matches")
    for x in list(missing)[:5] + bad[:5]:
        print("  ", x)
    raise SystemExit(1 if bad or missing else 0)


if __name__ == "__main__":
    main()
