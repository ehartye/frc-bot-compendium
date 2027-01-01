"""Finite coupled steady-state design problem. All units and constants are synthetic."""
import itertools
import json
import math
import random
from functools import cache
from statistics import fmean

# rpm, Nm, A at 12 V, resource vector (cost units, mass in 100 g, volume in 100 mL)
MOTORS = {"S": (10000, .95, 85, (3, 4, 3)), "L": (5800, 3.6, 185, (5, 6, 4))}
# simultaneous auxiliary package: peak A before scaling, cost, mass, volume
AUX = {"P": (42, (2, 4, 5)), "E": (23, (5, 6, 7))}
# small/large effective radii (mm), low/high unknown, rate, capacity class
JOBS = {
    "intake": (20, 31, 28, 78, 1.6, 2),
    "drive": (50, 70, 85, 145, 4, 6),
    "arm": (400, 670, 4, 10, 120, 2),
    "turret": (90, 170, 50, 120, 240, 1),
    "elevator": (20, 32, 9, 19, 1.5, 3),
    "climber": (15, 28, 50, 75, .15, 2),
    "shooter": (45, 72, .15, .32, 18, 2),
}
# load position, drag multiplier, auxiliary scale, radius offset (mm), resistance (mOhm)
BANDS = [
    ((.3, .6), (.95, 1.05), (.7, .9), (-1, 1), (10, 14)),
    ((.8, 1), (1.05, 1.15), (.9, 1.1), (1, 2), (14, 18)),
    ((.7, 1), (1, 1.15), (1, 1.2), (-2, -1), (16, 20)),
]


def build(case):
    job, task = case["job"], case["task"]
    a, b, lo, hi, rate, size = JOBS[job]
    span = max((v for k, v in task.items() if k.endswith("_mm")), default=0)
    if job == "intake":
        lo, hi = round(14 + span / 20), round(44 + span / 12)
        rate, b = round(1 + span / 500, 2), min(55, round(span / 4))
    if job == "arm":
        a = 350 + round(span / 2)
    rng = random.Random("39083/" + job + json.dumps(task, sort_keys=True))
    scenarios = [[round(rng.uniform(x, y), 4) for x, y in band] for band in BANDS]
    limits = [5*size + 5, 6*size + 7, 4*size + 8, 28*size + 36]
    index = rng.randrange(4)
    limits[index] -= (7, 8, 6, 32)[index] if size >= 2 else (3, 4, 3, 13)[index]
    if job not in ("climber", "drive"):
        rate = round(rate * rng.uniform(.75, 1.07 if job == "shooter" else 1.25), 2)
    return dict(job=job, radii=[a, b], load=[lo, hi], target=rate, limits=limits,
                scenarios=scenarios)


def brief(key):
    return "Bench " + " ".join(f"{k}={key[k]}" for k in ("radii", "load", "target", "limits"))


def omega(job, rate, r):
    return math.radians(rate) if job in ("arm", "turret") else rate / r


def reduction(k, d):
    free = MOTORS[d["motor"]][0] * math.tau / 60
    return d["pct"] * .01 * free / omega(k["job"], k["target"], d["radius"]/1000)


def screen(k, d, scenario):
    job, rate = k["job"], k["target"]
    rpm, stall, amps, motor = MOTORS[d["motor"]]
    n, nominal = d["count"], d["radius"]
    base, aux = AUX[d["aux"]]
    pos, drag, scale, offset, resistance = scenario
    lo, hi = k["load"]
    load = lo + pos*(hi-lo)
    r = (nominal + offset)/1000
    force = load
    if job in ("arm", "climber", "elevator"):
        force *= 9.81
    if job == "shooter":
        force *= .5*(.8*rate)**2 / (.60*.30*rate)
    ratio = reduction(k, d)
    torque = force*(drag*r + .08*k["radii"][0]/1000)
    fraction = torque / (.82 * ratio * n * stall)
    per = amps * fraction
    total = per*n + base*scale
    voltage = 12 - resistance*total/1000
    capacity = max(0, voltage/12 - fraction)*rpm*math.tau/60/ratio
    speed = capacity / omega(job, rate, r)
    large = nominal == k["radii"][1]
    usage = [x*n + y + z*large for x, y, z in zip(motor, aux, (1, 1, 2))]
    fractions = [x/y for x, y in zip([*usage, total], k["limits"])]
    margins = [1-x for x in fractions] + [1-per/40, speed-1]
    failures = [name for name, m in zip(
        ("cost", "mass", "space", "bus", "current", "speed"), margins) if m < 0]
    if nominal not in k["radii"]:
        failures.append("radius")
    reserve = max(0, min(.25, *margins)) * 4
    economy = 1 - fmean(fractions)
    utility = 0 if failures else .40 + .35*reserve + .25*economy
    return dict(load=load, resources=usage, amps=per, total=total, voltage=voltage,
                speedFactor=speed, failures=failures, reserve=reserve, economy=economy,
                utility=utility)


def evaluate(k, d):
    screens = [screen(k, d, s) for s in k["scenarios"]]
    return fmean(s["utility"] for s in screens), screens


def designs(k):
    for m, n, r, p, a in itertools.product(MOTORS, range(1, 7), k["radii"], range(10, 91, 2), AUX):
        yield dict(motor=m, count=n, radius=r, pct=p, aux=a)


@cache
def optimum(serialized):
    key = json.loads(serialized)
    best = max(designs(key), key=lambda d: evaluate(key, d)[0])
    utility, tests = evaluate(key, best)
    return dict(design=best, utility=utility, screens=tests)


def reference(k):
    return optimum(json.dumps(k, sort_keys=True))
