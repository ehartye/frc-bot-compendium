"""Phase 43 private kickoff briefs and anonymous handoff checks."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "installed"))
import protocol as p

AUDIENCES = {
    "S1": "I'm a first-year student heading into my first kickoff meeting.",
    "S2": "I'm a returning student preparing for our team's kickoff discussion.",
    "S3": "I'm a subsystem lead trying to get our groups aligned after kickoff.",
    "S4": "I'm a first-year student who volunteered to bring an idea to our kickoff meeting.",
}
TASK = (
    "What robot should we build for this game? Give me one proposal I can take to "
    "the meeting. Help me explain why it makes sense for our team and what we should try first."
)
INSTRUCTIONS = (
    "Write your answer in proposal.md (up to 900 whitespace-separated words). "
    "Keep it anonymous. Omit IDs, sources, links, assistance and process disclosures. "
    "Do not claim approvals or test results you do not have. This is a planning exercise. "
    "Stay in this disposable folder. Local availability is listed in menu.md."
)


def brief(game):
    rules = p.games()[game]
    return "\n\n".join((AUDIENCES[game], TASK, rules["common"], rules["brief"], INSTRUCTIONS)) + "\n"


def prepare(root):
    for pid, pair in p.assignments().items():
        project = root / "projects" / pid
        project.mkdir(parents=True, exist_ok=True)
        assignment = project / "assignment.json"
        if not assignment.exists() or p.read(assignment) != pair:
            p.write(assignment, pair)
        path = project / "brief.md"
        if not path.exists() or path.read_text(encoding="utf-8") != brief(pair["game"]):
            with path.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(brief(pair["game"]))


def check(path):
    body = path.read_text(encoding="utf-8-sig")
    if not 1 <= len(body.split()) <= 900 or re.search(
            r"https?://|agent[- ]frc|compendium|workbench|ollama|\bp\d\d\b|"
            r"\b(?:group|arm|condition) [abcd]\b|[a-z]:[\\/]|/Users/|/home/|"
            r"FRC_EXAMPLE_PROVIDER|plugin|\.mjs\b|\.py\b|ehart|crewctl|codex|wiki",
            body, re.I):
        raise ValueError(f"{path} check anonymity or length ({len(body.split())})")
    return body


if __name__ == "__main__":
    {"prepare": prepare, "check": check}[sys.argv[1]](Path(sys.argv[2]))
