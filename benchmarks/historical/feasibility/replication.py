"""Run the frozen scorer against the repeated panel without touching pilot data."""
import json
import shutil
import sys
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

import score

FULL = score.HERE / "full"


def analyze():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in ("assignment.csv", "key.json"):
            shutil.copyfile(score.HERE / name, root / name)
        shutil.copyfile(FULL / "locks.txt", root / "locks.txt")
        shutil.copytree(FULL / "raw", root / "raw")
        with patch.object(score, "HERE", root):
            return score.analyze()


if __name__ == "__main__":
    scores = analyze()
    dest = FULL / "scores.json"
    if sys.argv[1:] == ["--write"]:
        dest.write_text(json.dumps(scores, indent=2) + "\n", encoding="utf8")
    elif scores != json.loads(dest.read_text(encoding="utf8")):
        raise SystemExit("Published replication differs")
    print("Replication checked")
