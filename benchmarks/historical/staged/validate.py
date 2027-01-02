"""Sequential packet reader. UTF-8, one sealed batch per call."""
import hashlib
import json
from pathlib import Path
import re
import sys


def allowed(scope, args):
    return bool((args[0] == "size" and scope.get("size")) or
                (args[0] == "search" and scope.get("arm") == "B"))


def successful(args, result):
    return args[0] == "size" and result.startswith("{") and bool(json.loads(result).get("samples"))


def check(batch, lines):
    stage = batch["stage"]
    if len(lines) != len(batch["ids"]):
        raise ValueError(f"Expected {len(batch['ids'])} lines")
    for key, line in zip(batch["ids"], lines, strict=True):
        cells = [part.strip() for part in line.split("|")]
        if len(cells) != (5 if stage == "e" else 3) or cells[0] != key:
            raise ValueError(f"Expected {key} and correct number of fields")
        limit = dict(j=40, k=40, d=50, e=65)[stage]
        if not 3 <= len(cells[-1].split()) <= limit:
            raise ValueError(f"{key} needs 3-{limit} words in last field")
        if stage in "jk":
            n = 4 if stage == "j" else 7
            if not re.fullmatch("[0-4]"*n, cells[1]):
                raise ValueError(f"{key} needs {n} digits 0-4 in rubric order")
            continue
        if stage == "e" and not (cells[3] and re.fullmatch("N|R?D?M?L?A?E?", cells[3])):
            raise ValueError("Use N or changed codes in RDMLAE order")
        for body in cells[1:3 if stage == "e" else 2]:
            if not 85 <= len(body.split()) <= 155:
                raise ValueError(f"{key} needs 85-155 words per scored field, got {len(body.split())}")
            if re.search(r"(?i)//|compendium|workbench|archetypes?|BM25|agent-frc|designer \d|20\d\d-\d{2,}", body):
                raise ValueError("Remove attribution from scored text")


def digest(lines):
    return hashlib.sha256(("\n".join(lines) + "\n").encode()).hexdigest()


def append(path, line):
    with path.open("a", encoding="utf-8", newline="\n") as file:
        file.write(line + "\n")


def progress(packet, output):
    lines = output.read_text(encoding="utf-8").splitlines() if output.exists() else []
    locks = output.with_suffix(".locks")
    seals = locks.read_text(encoding="utf-8").splitlines() if locks.exists() else []
    if len(seals) > len(packet):
        raise ValueError("Extra locks")
    pos = 0
    for batch, seal in zip(packet, seals):
        end = pos + len(batch["ids"])
        check(batch, lines[pos:end])
        if digest(lines[:end]) != seal:
            raise ValueError("Changed submission")
        pos = end
    if pos != len(lines):
        raise ValueError("Unsealed lines")
    return lines, len(seals)


def run(source, output, *args):
    source, output = Path(source), Path(output)
    packet = json.loads(source.read_text(encoding="utf-8"))
    lines, step = progress(packet, output)
    if step < len(packet) and args:
        batch = packet[step]
        if args == ("submit",):
            new = sys.stdin.read().strip().splitlines()
            check(batch, new)
            if batch["scope"].get("size"):
                log = output.with_suffix(".queries")
                entries = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
                if not any(i == step and successful(args, result)
                           for i, args, result in map(json.loads, entries)):
                    raise ValueError("Run one successful size calculation for this game first")
            append(output, "\n".join(new))
            append(output.with_suffix(".locks"), digest(lines + new))
            step += 1
        else:
            root = Path(__file__).resolve().parent
            if (root / "location.txt").exists():
                sys.path.insert(0, (root / "location.txt").read_text(encoding="utf-8").strip())
            from evidence import query
            scope = batch["scope"]
            if not allowed(scope, args):
                raise ValueError("Unavailable command")
            result = query(dict(scope, arm="C" if args[0] == "size" else "B"), args)
            append(output.with_suffix(".queries"), json.dumps([step, args, result], sort_keys=True))
            print(result)
            return
    print(packet[step]["prompt"] if step < len(packet) else "COMPLETE")


if __name__ == "__main__":
    try:
        run(*sys.argv[1:])
    except ValueError as error:
        sys.exit(str(error))
