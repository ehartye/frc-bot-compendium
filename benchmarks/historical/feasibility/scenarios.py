"""Synthetic design screens. Inputs are brief fields only, never outcomes or support."""
import math
import random


def model(job, task):
    # Each screen returns two dimensionless capacities relative to demand.
    if job == "intake":
        span = task.get("length_mm", task.get("outer_diameter_mm", task.get("diameter_mm")))
        if task["shape"] == "cone":
            span = 205 if task["orientation"] == "upright" else task["height_mm"]
        return (f"Guide width W mm, roller surface speed V m/s. Presented span {span} mm. "
                "Use net clear width W-12 vs span. Require W-12 >= span and 0.8V >= 1.5 m/s.",
                (span+12, 1.875), ("rail interference", "feed slip"),
                (f"gauge clear throat mm >= {span}", "time loaded 1.5m feed s <= 1"),
                (f"gauge clear throat mm >= {span-6}", "time loaded 1.5m feed s <= 1.2"))
    if job == "shooter":
        cycle = task["cycle_s"]
        return (f"Net recharge P watts, rim V m/s. Replace 45 J after 0.04 s dead time "
                f"within {cycle} s. Require 0.72V >= 12 m/s exit.",
                (45/(cycle-.04), 12/.72), ("recovery lag", "launch slip"),
                (f"log shot-ready interval s <= {cycle}", "gate exit m/s >= 12"),
                ("log shot-ready interval s <= 0.34", "gate exit m/s >= 10"))
    if job in ("arm", "turret"):
        angle = task["travel_deg"]
        demand, time = (36, 1) if job == "arm" else (6, 1.5)
        return (f"Reduction G:1, loaded input N rpm at 0.6 Nm. Require 0.8*0.6*G >= "
                f"{demand} Nm and {angle} deg in <= {time} s at 6N/G deg/s. "
                "Assume sufficient hard travel.",
                (demand/.48, angle/(6*time)), ("torque shortfall", "late sweep"),
                (f"dyno output Nm >= {demand}", f"log loaded {angle}deg s <= {time}"),
                (f"dyno output Nm >= {demand*.9:g}", f"log loaded {angle}deg s <= {time+.2}"))
    if job == "drive":
        speed = task["drive_m_s"]
        return (f"Reduction G:1, loaded input N rpm at 1 Nm per wheel. Radius .05 m. "
                f"Require .85G/.05 >= 100 N per wheel and .95*2*pi*.05*N/(60G) >= {speed} m/s.",
                (100*.05/.85, speed*60/(.95*2*math.pi*.05)), ("low thrust", "speed loss"),
                ("measure loaded thrust N/wheel >= 100", f"gate loaded m/s >= {speed}"),
                ("measure loaded thrust N/wheel >= 85", "gate loaded m/s >= 3.8"))
    if job == "elevator":
        load, travel, time, torque = 160, task["lift_m"], 2, .5
    else:
        assert job == "climber"
        load, travel, time, torque = 800, .8, task["climb_s"], 1
    return (f"Reduction G:1, loaded input N rpm at {torque} Nm. Drum radius .02 m, 1:1 reeving. "
            f"Require .8*{torque}*G/.02 >= {load} N and 2*pi*.02*N/(60G) >= "
            f"{travel} m / {time} s. Assume enough stroke.",
            (load*.02/(.8*torque), travel/time*60/(2*math.pi*.02)), ("insufficient pull", "slow lift"),
            (f"measure loaded pull N >= {load}", f"log loaded {travel}m s <= {time}"),
            (f"measure loaded pull N >= {load*.8:g}", f"log loaded {travel}m s <= {time+1}"))


def transfer(case):
    """Anonymous one-field analogy from an earlier lead. No label or provenance cues."""
    rng = random.Random("transfer-37-" + case["id"])
    candidates = [(k, lead["comparisons"].get(k, {}).get("actual"))
                  for lead in case["rankings"]["piece"] for k in case["tolerances"]]
    known = [pair for pair in candidates if pair[1] is not None]
    field, value = rng.choice(known or candidates)
    label = "U" if value is None else (
        "P" if abs(value-case["task"][field]) <= case["tolerances"][field] else "F")
    return f"Analog {field}={value if value is not None else '?'}", label


def build(case):
    rng = random.Random("screen-37-" + case["id"])
    job = case["job"]
    geared = job not in ("intake", "shooter")
    brief, minima, hazards, tests, loose = model(job, case["task"])
    low = lambda: rng.uniform(.84, .975)
    high = lambda: rng.uniform(1.025, 1.16)

    def candidate():
        x = round(minima[0]*rng.choice((low, high))(), 2)
        y = round(minima[1]*rng.choice((low, high))()*(x if geared else 1), 2)
        return [x, y]

    def margins(pair):
        x, y = pair
        return (x/minima[0], y/((x if geared else 1)*minima[1]) if y else None)

    def status(pair):
        a, b = margins(pair)
        if a < 1 or (b and b < 1):
            return "F"
        return "U" if b is None else "P"

    while True:
        options = [candidate() for _ in range(3)]
        if rng.random() < .7:
            rng.choice(options)[1] = None
        states = list(map(status, options))
        if states.count("P") <= 1 and "F" in states and ("P" in states or rng.random() < .55):
            break
    decision = "XYZ"[states.index("P")] if "P" in states else "D"
    audit = rng.randrange(3)
    while True:
        rig = candidate()
        a, b = margins(rig)
        if job == 'shooter':
            a = case['task']['cycle_s'] / (.04 + 45/rig[0])
        if abs(a-b) > .05:
            break
    critical = int(b < a)
    risks = list(hazards)
    rng.shuffle(risks)
    menu = list(tests + loose)
    rng.shuffle(menu)

    def show(pair):
        return "/".join("?" if x is None else str(x) for x in pair)

    text = (brief + "\n" + " ".join(label+"="+show(pair) for label, pair in zip("XYZ", options))
            + f" Audit {'XYZ'[audit]}. Separate rig={show(rig)}. "
            + "Risks " + " | ".join(risks) + ". Tests " + " | ".join(menu))
    key = [decision, states[audit], str(1+risks.index(hazards[critical])),
           str(1+menu.index(tests[critical]))]
    analogy, label = transfer(case)
    return text + ". " + analogy, key + [label]



