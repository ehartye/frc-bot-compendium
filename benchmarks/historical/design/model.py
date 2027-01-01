"""Synthetic steady-state acceptance tests. No reviewer inputs enter the fixtures."""
import json
import math
import random

# no-load RPM, stall Nm, stall A, cost. Same short-duty 40 A limit per motor.
MOTORS = {"S": (10000, 1.2, 100, 2), "L": (5800, 3, 150, 3)}
# minimum/maximum radius mm, budget, low/high unknown, requested rate
JOBS = {
    "intake": (15, 60, 3, 28, 78, 1.6),
    "drive": (40, 80, 12, 85, 145, 4),
    "arm": (400, 700, 6, 4, 10, 120),
    "turret": (80, 220, 3, 50, 120, 240),
    "elevator": (15, 45, 6, 9, 19, 1.5),
    "climber": (10, 35, 3, 50, 75, .15),
    "shooter": (35, 90, 6, .15, .32, 18),
}


def build(case):
    job = case["job"]
    lo, hi, budget, low, high, target = JOBS[job]
    task = case["task"]
    # Vary fabricated design duties by geometry. Keep repeated physical profiles identical.
    if job == "intake":
        size = max(v for k, v in task.items() if k.endswith("_mm"))
        low, high = round(14 + size / 20), round(44 + size / 12)
        target = round(1 + size / 500, 2)
        hi = min(60, round(size / 4))
    if job == "arm":
        lo = 350 + round(max(v for k, v in task.items() if k.endswith("_mm")) / 2)
    rng = random.Random("38091/" + job + json.dumps(task, sort_keys=True))
    nominal = round(low + (high-low) * rng.uniform(.32, .65), 3)
    adverse = round(low + (high-low) * rng.uniform(.82, 1), 3)
    return dict(radius=[lo, hi], budget=budget, load=[low, high], target=target,
                nominal=nominal, adverse=adverse)


def brief(key):
    return "Bench " + " ".join(f"{k}={v}" for k, v in list(key.items())[:4])


def screen(job, key, row, load):
    rpm, stall, amps, cost = MOTORS[row["motor"]]
    ratio, n, radius = row["ratio"], row["count"], row["radius"] / 1000
    rate = key["target"]
    angular = job in ("arm", "turret")
    speed = radius * math.radians(rate) if angular else rate
    if job == "shooter":
        # Average restoring work over one cycle at set speed, 60% transfer efficiency.
        force = .5 * load * (.8 * rate)**2 / (.60 * .30 * rate)
    elif job in ("elevator", "arm", "climber"):
        force = load * 9.81
    else:
        force = load
    fraction = force * radius / (.8 * ratio * n * stall)
    current = amps * fraction
    available = max(0, 1 - fraction) * rpm * math.tau / 60 / ratio
    capacity = math.degrees(available) if angular else available * radius
    failures = []
    if not key["radius"][0] <= row["radius"] <= key["radius"][1]:
        failures.append("geometry")
    if cost * n > key["budget"]:
        failures.append("budget")
    if current > 40:
        failures.append("current")
    if capacity < rate:
        failures.append("speed")
    return dict(load=load, torqueNm=force * radius, requiredMotorRPM=speed / radius * ratio * 60 / math.tau,
                ampsPerMotor=current, rateCeiling=capacity, failures=failures)
