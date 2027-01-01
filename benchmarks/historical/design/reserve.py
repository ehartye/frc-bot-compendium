"""Exploratory analysis after seeing the ceiling. Run separately from score.py."""
from collections import Counter
import json

from model import MOTORS, build, screen
from score import HERE, load, summarize


def reserve(cases, rows):
    details = {}
    limits = Counter()
    for row in rows:
        k = build(cases[row["case"]])
        adverse = row["adverse"]
        free, _, stall_current, _ = MOTORS[row["motor"]]
        current = adverse["ampsPerMotor"]
        bounds = dict(current=40 / current,
                      speed=(1 - adverse["requiredMotorRPM"]/free) * stall_current / current)
        mode = min(bounds, key=bounds.get)
        factor = bounds[mode]
        limits[mode] += 1
        max_load = k["load"][1]
        job = row["job"]
        if screen(job, k, row, max_load)["failures"]:
            raise ValueError("Public upper bound failed")
        for scale in (.999999, 1.000001):
            failures = screen(job, k, row, k["adverse"] * factor * scale)["failures"]
            if (scale < 1 and failures) or (scale > 1 and mode not in failures):
                raise ValueError("Boundary check failed")
        details[row["token"]] = dict(limit=mode, adverseMultiplier=factor)
    stats = summarize(cases, [dict(row, metrics=dict(
        multiplier=details[row["token"]]["adverseMultiplier"])) for row in rows])
    return dict(**stats, limits=limits, details=details)


if __name__ == "__main__":
    result = reserve(*load())
    (HERE / "reserve.json").write_bytes((json.dumps(result, indent=2) + "\n").encode())
