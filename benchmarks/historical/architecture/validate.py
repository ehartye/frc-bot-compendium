"""Sequential packet reader. Only checks format. UTF-8, one sealed batch per call."""
import hashlib
import json
from pathlib import Path
import re
import sys


def check(batch, lines):
    if len(lines) != len(batch["ids"]):
        raise ValueError(f"Expected {len(batch['ids'])} lines")
    for key, line in zip(batch["ids"], lines, strict=True):
        cells = [part.strip() for part in line.split("|")]
        if len(cells) != 3 or cells[0] != key:
            raise ValueError(f"Expected {key}|body or digits|trace or rationale")
        _, body, note = cells
        if not 3 <= len(note.split()) <= 65:
            raise ValueError(f"{key} needs 3-65 words after second pipe")
        if len(lines) == 1:
            if not 140 <= len(body.split()) <= 340:
                raise ValueError(f"{key} design requires 140-340 words, got {len(body.split())}")
            if re.search(r"(?i)https?://|compendium|workbench|archetypes?|BM25|agent-frc|designer \d", body):
                raise ValueError("Remove attribution from design")
        elif not re.fullmatch("[0-4]{7}", body):
            raise ValueError(f"{key} needs seven digits 0-4 in rubric order")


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
            append(output, "\n".join(new))
            append(output.with_suffix(".locks"), digest(lines + new))
            step += 1
        else:
            root = Path(__file__).resolve().parent
            if (root / "location.txt").exists():
                sys.path.insert(0, (root / "location.txt").read_text(encoding="utf-8").strip())
            from evidence import query
            result = query(batch["scope"], args)
            append(output.with_suffix(".queries"), json.dumps([step, args, result], sort_keys=True))
            print(result)
            return
    print(packet[step]["prompt"] if step < len(packet) else "COMPLETE")


if __name__ == "__main__":
    try:
        run(*sys.argv[1:])
    except ValueError as error:
        sys.exit(str(error))
