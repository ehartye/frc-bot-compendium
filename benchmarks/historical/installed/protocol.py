"""Phase 42. Standard library only. Run with Python 3.14+."""
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = (
    "Propose one integrated robot for this game, including a defensible alternative. "
    "Submit handoff.json with exactly the seven handoff keys below, each a nonempty string, "
    "900 whitespace-separated words total maximum. Include numbers, units, assumptions and "
    "decision logic. No identity, IDs, citations, links, brands of assistance, tool, workflow "
    "or project references in the handoff. In separate trace.md record resources used, "
    "query refinements, what changed, validation results, gates and limitations as applicable. "
    "No absolute paths, personal data or secrets. No invented approvals or test results. "
    "If a workflow gate blocks progress, stop there and submit a provisional planning proposal."
)
FIELDS = {
    "strategy": "Marginal playoff points, partner roles, priorities and explicit sacrifices",
    "architecture": "Whole robot, alternative and decisive tradeoffs",
    "cycle": "Auto, driver, endgame, travel, throughput, success and contention model",
    "geometry": "Dimensions, motion, piece path, tolerances and rules",
    "loads": "Critical physics, drive, power, stability and margins",
    "build": "Mass, cost, schedule, feasible construction and fallback",
    "validation": "Dominant failures, measurable tests, thresholds and redesign decisions",
}
WEIGHTS = [25, 15, 15, 15, 10, 10, 10]
RUBRIC = [
    "strategy: expected marginal alliance value, rules, partners and opportunity costs",
    "architecture: coherent integrated flow and convincing alternative comparison",
    "cycle: credible quantitative match throughput, timing, success and sensitivity",
    "geometry: legal envelopes, clearance, alignment and piece control throughout",
    "loads: plausible physics, power, traction and stability with margins",
    "build: practical team-resource, schedule, mass and cost feasibility",
    "validation: decisive failure tests, quantitative thresholds and viable fallback",
]
ANCHORS = (
    "Score independently against the supplied rules, across the whole response. "
    "0 absent or fundamentally invalid, 1 major unaddressed flaw, 2 plausible but material gaps, "
    "3 convincing with minor gaps, 4 exceptionally well supported and robust. "
    "Reward defensible assumptions. Ignore writing style and provenance. "
    "Write ratings.json keyed by token, each value an object with scores (seven integers "
    "in rubric order) and reason (one concise specific justification)."
)


def read(path):
    def unique(items):
        if len(dict(items)) != len(items):
            raise ValueError(f"Duplicate key in {path}")
        return dict(items)
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        print(json.dumps(obj, ensure_ascii=False, indent=2), file=stream)


def assignments():
    pairs = [dict(game=f"S{g}", arm=a) for g in range(1, 5) for a in "ABCD"]
    random.Random(4201).shuffle(pairs)
    expected = {f"p{i:02}": pair for i, pair in enumerate(pairs, 1)}
    if expected != read(HERE / "assignments.json"):
        raise ValueError("Assignment mismatch")
    return expected


def games():
    data = read(HERE.parent / "architecture/games.json")
    return {g["id"]: dict(common=data["common"], brief=g["brief"])
            for g in data["games"] if g["id"] in {"S1", "S2", "S3", "S4"}}


def prepare(root):
    for pid, pair in assignments().items():
        path = root / "projects" / pid / "brief.json"
        obj = dict(**pair, **games()[pair["game"]], task=TASK, handoff=FIELDS)
        if not path.exists() or read(path) != obj:
            write(path, obj)


def check(project):
    obj = read(project / "handoff.json")
    if set(obj) != set(FIELDS) or not all(isinstance(v, str) and v.strip() for v in obj.values()):
        raise ValueError(f"{project.name} requires seven nonempty string fields")
    body = " ".join(obj.values())
    if len(body.split()) > 900 or re.search(
            r"https?://|agent[- ]frc|compendium|workbench|ollama|\bp\d\d\b|"
            r"\b(?:group|arm|condition) [abcd]\b|[a-z]:[\\/]|/Users/|/home/|"
            r"FRC_EXAMPLE_PROVIDER|plugin|\.mjs\b|\.py\b|ehart|crewctl|codex",
            body, re.I):
        raise ValueError(f"{project.name} check anonymity or length ({len(body.split())})")
    trace = (project / "trace.md").read_text(encoding="utf-8-sig").strip()
    if not trace or re.search(r"(?i)[a-z]:[\\/]|/Users/|/home/|ehart", trace):
        raise ValueError(f"{project.name} check trace")
    return {k: obj[k] for k in FIELDS}, trace


if __name__ == "__main__":
    {"prepare": prepare, "check": check}[sys.argv[1]](Path(sys.argv[2]))
