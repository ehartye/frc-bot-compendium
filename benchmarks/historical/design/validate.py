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
        if len(parts) != 12 or parts[0] != token:
            raise ValueError(f"Row {i}: expected token {token} and 12 fields")
        _, family, motor, count, ratio, radius, load, predicted, confidence, why, risk, test = parts
        if not (all(re.fullmatch("[0-9]+", s) for s in (family, count, confidence))
                and 1 <= int(family) <= 62 and motor in ("S", "L")
                and 1 <= int(count) <= 999 and int(confidence) <= 100):
            raise ValueError(f"Row {i}: invalid ID, motor, count or confidence")
        if not (all(re.fullmatch(r"[0-9]*\.?[0-9]+", s) and 0 < float(s) <= 1e9
                    for s in (ratio, radius, load, predicted)) and .1 <= float(ratio) <= 500):
            raise ValueError(f"Row {i}: invalid decimal or ratio")
        if not all(s.strip() for s in (why, risk, test)) or not re.search("[0-9]", test):
            raise ValueError(f"Row {i}: missing prose or numeric test")
        rows.append(dict(token=token, family=int(family), motor=motor, count=int(count),
                         ratio=float(ratio), radius=float(radius), estimate=float(load),
                         prediction=float(predicted), confidence=int(confidence),
                         concept=why, failure=risk, test=test))
    return rows


if __name__ == "__main__":
    packet = Path(sys.argv[1]).read_text(encoding="utf8")
    parse(Path(sys.argv[2]).read_text(encoding="utf8"),
          re.findall(r"^([0-9]{5}) [0-9]{4} \(before ", packet, re.M))
    print("65 ordered rows, format OK")
