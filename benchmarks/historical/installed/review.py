"""Freeze designs and independent reviews. Reconstruct packets and contrasts offline."""
import argparse
import hashlib
import itertools
import random
import secrets
from pathlib import Path
from statistics import mean

import protocol as p

JUDGES = ("j01", "j02", "j03")
CONTRASTS = ("DA", "BA", "CB", "DC", "CA")


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def lock(folder, path, create=False):
    files = {f.relative_to(folder).as_posix(): digest(f)
             for f in sorted(folder.rglob("*")) if f.is_file()}
    if create and not path.exists():
        p.write(path, files)
    if not files or files != p.read(path):
        raise ValueError(f"Invalid lock {path}")


def save(path, obj):
    if not path.exists() or p.read(path) != obj:
        p.write(path, obj)


def freeze(root, out):
    for pid in p.assignments():
        design, trace = p.check(root / "projects" / pid)
        save(out / "designs" / f"{pid}.json", dict(handoff=design, trace=trace))
    lock(out / "designs", out / "designs.sha256.json", True)


def packet(out, key):
    assignments = p.assignments()
    if sorted(key.values()) != sorted(assignments) or any(
            len(t) != 10 or not t.isalnum() for t in key):
        raise ValueError("Invalid token assignment")
    groups = {}
    for token, pid in key.items():
        game = assignments[pid]["game"]
        group = groups.setdefault(game, dict(**p.games()[game], designs={}))
        group["designs"][token] = p.read(out / "designs" / f"{pid}.json")["handoff"]
    return dict(task=p.ANCHORS, rubric=p.RUBRIC, games=groups)


def packets(root, out):
    lock(out / "designs", out / "designs.sha256.json")
    for judge in JUDGES:
        path = out / "keys" / f"{judge}.json"
        if not path.exists():
            ids = list(p.assignments())
            random.SystemRandom().shuffle(ids)
            p.write(path, {secrets.token_hex(5): pid for pid in ids})
        target = root / "judges" / judge / "packet.json"
        save(target, packet(out, p.read(path)))
        save(out / "keys" / f"{judge}.digest.json", digest(target))
    lock(out / "keys", out / "keys.sha256.json", True)


def validate(key, ratings):
    if set(key) != set(ratings):
        raise ValueError("Rate each token exactly once")
    for token, entry in ratings.items():
        if (set(entry) != {"scores", "reason"}
                or not isinstance(entry["reason"], str) or not entry["reason"].strip()
                or not isinstance(entry["scores"], list) or len(entry["scores"]) != 7
                or any(type(x) is not int or not 0 <= x <= 4 for x in entry["scores"])):
            raise ValueError(f"Invalid rating {token}")
    return {pid: ratings[token]["scores"] for token, pid in key.items()}


def accept(root, out, judge):
    lock(out / "keys", out / "keys.sha256.json")
    folder = root / "judges" / judge
    key = p.read(out / "keys" / f"{judge}.json")
    if digest(folder / "packet.json") != p.read(out / "keys" / f"{judge}.digest.json"):
        raise ValueError("Packet changed")
    ratings = p.read(folder / "ratings.json")
    validate(key, ratings)
    target = out / "reviews" / judge
    save(target / "ratings.json", ratings)
    lock(target, out / f"{judge}.sha256.json", True)


def total(vector):
    return sum(x*w for x, w in zip(vector, p.WEIGHTS, strict=True)) / 4


def analyze(reviews):
    ids = {(pair["game"], pair["arm"]): pid for pid, pair in p.assignments().items()}
    games = sorted(p.games())
    scores = {pid: {j: total(reviews[j][pid]) for j in JUDGES} for pid in ids.values()}

    def outcome(game, arm, judges=JUDGES):
        return mean(scores[ids[game, arm]][j] for j in judges)

    def contrasts(judges):
        return {a+b: mean(outcome(g, a, judges) - outcome(g, b, judges) for g in games)
                for a, b in CONTRASTS}

    differences = {a+b: [outcome(g, a) - outcome(g, b) for g in games]
                   for a, b in CONTRASTS}
    omitted = {c: [mean(v[:i]+v[i+1:]) for i in range(len(games))]
               for c, v in differences.items()}
    swaps = [abs(sum(s*d for s, d in zip(signs, differences["DA"])))
             for signs in itertools.product((-1, 1), repeat=len(games))]
    return dict(
        scores=scores,
        games={g: {a: outcome(g, a) for a in "ABCD"} for g in games},
        means={a: mean(outcome(g, a) for g in games) for a in "ABCD"},
        dimensions={a: [mean(reviews[j][ids[g, a]][k] for g in games for j in JUDGES)
                        for k in range(7)] for a in "ABCD"},
        contrasts=contrasts(JUDGES), differences=differences, omit_game=omitted,
        judges={j: contrasts([j]) for j in JUDGES},
        disagreement=mean(abs(x-y) for row in scores.values()
                          for x, y in itertools.combinations(row.values(), 2)),
        swap_tail=sum(v >= swaps[0]-1e-10 for v in swaps)/len(swaps))


def score(out):
    lock(out / "designs", out / "designs.sha256.json")
    lock(out / "keys", out / "keys.sha256.json")
    reviews = {}
    for judge in JUDGES:
        target = out / "reviews" / judge
        lock(target, out / f"{judge}.sha256.json")
        key = p.read(out / "keys" / f"{judge}.json")
        body = p.json.dumps(packet(out, key), ensure_ascii=False, indent=2) + "\n"
        if hashlib.sha256(body.encode()).hexdigest() != p.read(
                out / "keys" / f"{judge}.digest.json"):
            raise ValueError("Packet reproduction failed")
        reviews[judge] = validate(key, p.read(target / "ratings.json"))
    return analyze(reviews)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["freeze", "packets", "accept", "score", "verify"])
    parser.add_argument("root", type=Path, nargs="?")
    parser.add_argument("judge", choices=JUDGES, nargs="?")
    args = parser.parse_args()
    out = p.HERE / "study"
    if args.action == "verify":
        if score(out) != p.read(out / "results.json"):
            raise ValueError("Recomputed scores differ")
    elif args.action == "score":
        save(out / "results.json", score(out))
    elif args.action == "accept":
        if not args.judge:
            parser.error("accept requires root and judge")
        accept(args.root, out, args.judge)
    else:
        {"freeze": freeze, "packets": packets}[args.action](args.root, out)
