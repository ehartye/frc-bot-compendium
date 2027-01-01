"""Public, format-only check. Reads one packet and one submission."""
from pathlib import Path
import re
import sys


def parse(text, tokens):
    lines = text.splitlines()
    if len(tokens) != 65 or len(set(tokens)) != 65 or len(lines) != 65:
        raise ValueError("Expected 65 ordered rows")
    rows = []
    for i, (line, token) in enumerate(zip(lines, tokens, strict=True), 1):
        parts = line.split("|")
        if len(parts) != 11 or parts[0] != token:
            raise ValueError(f"Row {i}: expected token {token} and 11 fields")
        _, family, motor, count, radius, pct, aux, confidence, why, risk, test = parts
        if not (all(re.fullmatch("[0-9]+", s) for s in (family, count, radius, pct, confidence))
                and 1 <= int(family) <= 62 and motor in ("S", "L") and aux in ("P", "E")
                and 1 <= int(count) <= 6 and int(confidence) <= 100
                and int(pct) in range(10, 91, 2) and 1 <= int(radius) <= 9999):
            raise ValueError(f"Row {i}: invalid ID, motor, count, radius, pct, aux or confidence")
        if not all(s.strip() for s in (why, risk, test)) or not re.search("[0-9]", test):
            raise ValueError(f"Row {i}: missing prose or numeric test")
        rows.append(dict(token=token, family=int(family), motor=motor, count=int(count),
                         radius=int(radius), pct=int(pct), aux=aux, confidence=int(confidence),
                         concept=why, failure=risk, test=test))
    return rows


if __name__ == "__main__":
    packet = Path(sys.argv[1]).read_text(encoding="utf8")
    parse(Path(sys.argv[2]).read_text(encoding="utf8"),
          re.findall(r"^([0-9]{5}) [0-9]{4} \(before ", packet, re.M))
    print("65 ordered rows, format OK")
