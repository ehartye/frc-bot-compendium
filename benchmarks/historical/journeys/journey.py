"""Lock free-form proposals, reconstruct blind review and replay Phase 43."""
import hashlib
import random
import secrets
import sys
from pathlib import Path
from statistics import mean

from kickoff import AUDIENCES, HERE, TASK, check, p
import counters
import review

STUDY = HERE / "study"
GUIDANCE = (
    p.ANCHORS.split("Write ratings.json")[0]
    + "Separately rate student explainability for the given audience. "
    "0 unusable, 1 hard to follow, 2 understandable with help, "
    "3 clear rationale and doable first step, 4 student could independently "
    "explain tradeoffs and run the first test. Write ratings.json keyed by token, "
    "each value an object with scores (seven quality integers in rubric order), "
    "explain (one separate integer 0-4) and reason (a concise specific justification covering both)."
)


def freeze(root, out):
    for pid in p.assignments():
        body = check(root / "projects" / pid / "proposal.md")
        target = out / "designs" / f"{pid}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists() or check(target) != body:
            with target.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(body)
    review.lock(out / "designs", out / "designs.sha256.json", True)


def packet(out, key):
    pairs = p.assignments()
    if sorted(key.values()) != sorted(pairs) or any(
            len(t) != 10 or not t.isalnum() for t in key):
        raise ValueError("Invalid token assignment")
    groups = {}
    for token, pid in key.items():
        game = pairs[pid]["game"]
        group = groups.setdefault(game, dict(**p.games()[game], audience=AUDIENCES[game], designs={}))
        group["designs"][token] = check(out / "designs" / f"{pid}.md")
    return dict(request=TASK, task=GUIDANCE, rubric=p.RUBRIC, games=groups)


def packets(root, out):
    review.lock(out / "designs", out / "designs.sha256.json")
    for judge in review.JUDGES:
        path = out / "keys" / f"{judge}.json"
        if not path.exists():
            ids = list(p.assignments())
            random.SystemRandom().shuffle(ids)
            p.write(path, {secrets.token_hex(5): pid for pid in ids})
        target = root / "judges" / judge / "packet.json"
        review.save(target, packet(out, p.read(path)))
        review.save(out / "keys" / f"{judge}.digest.json", review.digest(target))
    review.lock(out / "keys", out / "keys.sha256.json", True)


def validate(key, ratings):
    explanation = {}
    entries = {}
    for token, row in ratings.items():
        value = row.get("explain")
        if type(value) is not int or not 0 <= value <= 4 or token not in key:
            raise ValueError("Invalid explainability rating or token")
        explanation[key[token]] = value
        entries[token] = {k: v for k, v in row.items() if k != "explain"}
    return review.validate(key, entries), explanation


def accept(root, out, judge):
    review.lock(out / "keys", out / "keys.sha256.json")
    folder = root / "judges" / judge
    key = p.read(out / "keys" / f"{judge}.json")
    if review.digest(folder / "packet.json") != p.read(out / "keys" / f"{judge}.digest.json"):
        raise ValueError("Packet changed")
    ratings = p.read(folder / "ratings.json")
    validate(key, ratings)
    target = out / "reviews" / judge
    review.save(target / "ratings.json", ratings)
    review.lock(target, out / f"{judge}.sha256.json", True)


def score(out):
    review.lock(out / "designs", out / "designs.sha256.json")
    review.lock(out / "keys", out / "keys.sha256.json")
    quality, explain = {}, {}
    for judge in review.JUDGES:
        target = out / "reviews" / judge
        review.lock(target, out / f"{judge}.sha256.json")
        key = p.read(out / "keys" / f"{judge}.json")
        body = p.json.dumps(packet(out, key), ensure_ascii=False, indent=2) + "\n"
        if hashlib.sha256(body.encode()).hexdigest() != p.read(
                out / "keys" / f"{judge}.digest.json"):
            raise ValueError("Packet reproduction failed")
        quality[judge], explain[judge] = validate(key, p.read(target / "ratings.json"))
    pairs = p.assignments()
    means = {a: mean(row[pid] for row in explain.values() for pid, pair in pairs.items()
                     if pair["arm"] == a) for a in "ABCD"}
    return dict(**review.analyze(quality), explain=explain, explain_means=means)


def verify_submissions():
    """Restore original mixed line endings before checking designer receipts."""
    receipts = p.read(HERE / "evidence/submissions.json")
    if receipts.keys() != p.assignments().keys():
        raise ValueError("Missing submission receipts")
    for pid, receipt in receipts.items():
        lines = check(STUDY / "designs" / f"{pid}.md").encode().splitlines(keepends=True)
        for number in receipt["crlf"]:
            lines[number - 1] = lines[number - 1].replace(b"\n", b"\r\n")
        if hashlib.sha256(b"".join(lines)).hexdigest() != receipt["sha256"]:
            raise ValueError(f"Original proposal hash mismatch for {pid}")


def main(action, root="."):
    if action == "freeze":
        freeze(Path(root), STUDY)
        packets(Path(root), STUDY)
    elif action == "accept":
        for judge in review.JUDGES:
            accept(Path(root), STUDY, judge)
    elif action in ("score", "verify"):
        verify_submissions()
        create = action == "score"
        review.lock(HERE / "evidence", STUDY / "evidence.sha256.json", create)
        quality = score(STUDY)
        for name, data in (("results", quality), ("resources", counters.report(quality))):
            target = STUDY / (name + ".json")
            if create:
                review.save(target, data)
            if data != p.read(target):
                raise ValueError(f"Recomputed {name} differ")
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main(*sys.argv[1:])
