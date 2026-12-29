"""First-order candidate calculations. All dimensions use SI except explicit suffixes."""
from itertools import product
from math import degrees, expm1, log1p, pi, radians, sqrt

from motion import G, trajectory

COMMON = "free_rpm stall_nm motors reduction efficiency"
FIELDS = {
    "shooter": "radius_m angle_deg transfer inertia_kg_m2",
    "intake": "radius_m gap_mm load_nm",
    "elevator": "radius_m carriage_kg travel_m",
    "climber": "radius_m travel_m",
    "arm": "length_m arm_kg",
    "drive": "radius_m friction",
    "turret": "inertia_kg_m2 sweep_deg latency_s",
}
NEEDS = {
    "shooter": "distance_m rise_m mass_kg", "intake": "diameter_mm approach_m_s",
    "elevator": "mass_kg", "climber": "mass_kg", "arm": "mass_kg",
    "drive": "mass_kg", "turret": "",
}
NOTES = {
    "shooter": "Point projectile in vacuum. Speed transfer uses wheel rim speed. Ideal energy exchange excludes spin and feed losses.",
    "intake": "Constant resisting torque. Geometric interference and speed ratio cannot establish grip or jam resistance.",
    "elevator": "Fixed effective radius and vertical load. Time from rest excludes braking, friction and stage inertia.",
    "climber": "Direct vertical hoist. Static torque is a requirement only. Verify brake, hook, rigging and structure independently.",
    "arm": "Horizontal uniform link with tip load. Speed is equilibrium at this pose. No counterbalance.",
    "drive": "All weight on driven wheels on level ground. No weight transfer or rolling resistance.",
    "turret": "Symmetric half-stall torque profile capped at half free speed. No backlash, tracking error or settling.",
}
TESTS = {
    "shooter": "Film repeated shots through the actual opening. Measure exit speed, angle, wheel sag and recovery between feeds.",
    "intake": "Sweep gap, orientation and approach speed. Count misses, jams, damage and current peaks.",
    "elevator": "Time repeated loaded strokes including braking. Log carriage speed, current and drift.",
    "climber": "Verify lift time and independent holding on a restrained test fixture with an approved load.",
    "arm": "Check horizontal holding current and timed loaded moves over the full joint range.",
    "drive": "Measure sustained push and timed acceleration on representative carpet. Record slip and current.",
    "turret": "Time randomized target steps to settled aim. Record latency, overshoot and reacquisition.",
}


def number(key, value):
    if type(value) not in (int, float) or not 1e-9 <= value <= 1e9:
        if type(value) in (int, float) and (
            (key == "rise_m" and -1e9 <= value <= 0) or
            (key in ("load_nm", "latency_s", "compression_mm", "gap_mm") and value == 0)
        ):
            return
        raise ValueError(f"invalid {key}")
    if ((key in ("efficiency", "transfer") and value > 1)
            or (key == "angle_deg" and value >= 90)
            or (key == "motors" and type(value) is not int)):
        raise ValueError(f"invalid {key}")


def lift_time(travel, speed, acceleration):
    # Integral of v_inf * (1 - exp(-t/tau)), without braking at the destination.
    tau = speed / acceleration
    lo, hi = 0, travel / speed + tau
    for _ in range(90):
        t = (lo + hi) / 2
        if speed * (t + tau * expm1(-t / tau)) < travel:
            lo = t
        else:
            hi = t
    return hi


def shaft_speed(free_rpm, reduction):
    """Output rad/s for a specified motor rpm and motor turns per output turn."""
    return free_rpm * pi / 30 / reduction


def sample(kind, task, p):
    w = shaft_speed(p["free_rpm"], p["reduction"])
    torque = p["motors"] * p["stall_nm"] * p["reduction"] * p["efficiency"]
    out = dict(free_rad_s=w, stall_nm=torque, peak_power_w=torque*w/4)
    gaps = []
    mass = task.get("mass_kg")
    radius = p.get("radius_m")
    if kind == "shooter":
        a = p["angle_deg"]
        shots = trajectory(task["distance_m"], 0, task["rise_m"], (a, a))
        if not shots:
            gaps.append("Target is on or above the launch ray.")
        else:
            shot = shots[0]
            if shot["entry_down_deg"] <= 1e-8:
                gaps.append("Arrival at or before apex. A top opening needs descending entry.")
            if "opening_mm" in task and "diameter_mm" in task:
                out["clearance_mm"] = task["opening_mm"] - task["diameter_mm"]
                if out["clearance_mm"] <= 0:
                    gaps.append("No nominal diameter clearance.")
            speed = shot["speed_m_s"]
            required = speed / radius / p["transfer"]
            energy = mass * speed**2 / 2
            inertia = p["inertia_kg_m2"]
            stored = inertia * required**2 / 2
            out.update(shot, required_rad_s=required, projectile_j=energy, stored_j=stored,
                       speed_margin_m_s=w*radius*p["transfer"]-speed)
            if required >= w:
                gaps.append("Required speed meets or exceeds free speed.")
            if stored <= energy:
                gaps.append("Flywheel energy is insufficient for a positive residual speed.")
            if required < w and stored > energy:
                after = sqrt(2*(stored-energy)/inertia)
                drop = 2*energy/inertia/(required+after)
                recovery = inertia*w/torque * log1p(drop/(w-required))
                out.update(after_rad_s=after, recovery_s=recovery)
                if "throughput_per_s" in task:
                    margin = 1/task["throughput_per_s"] - recovery
                    out["recovery_margin_s"] = margin
                    if margin < 0:
                        gaps.append("Recovery exceeds feed interval.")
    elif kind == "intake":
        interference = task["diameter_mm"] - p["gap_mm"]
        speed = radius*w*max(0, 1-p["load_nm"]/torque)
        out.update(compression_mm=max(0, interference), interference_mm=interference,
                   surface_m_s=speed, approach_ratio=speed/task["approach_m_s"])
        if interference <= 0:
            gaps.append("No positive compression.")
        if speed <= task["approach_m_s"]:
            gaps.append("No surface speed margin over approach.")
        if "compression_mm" in task:
            out["compression_delta_mm"] = max(0, interference) - task["compression_mm"]
    elif kind in ("elevator", "climber"):
        carriage = p.get("carriage_kg", 0)
        load = mass + carriage
        force = torque/radius
        out.update(stall_force_n=force, hold_nm=load*G*radius, hold_margin_nm=torque-load*G*radius,
                   stall_payload_kg=force/G-carriage, initial_accel_m_s2=force/load-G)
        if kind == "elevator" and p["travel_m"] < task.get("lift_m", 0):
            gaps.append("Modeled stroke is shorter than requested lift. Time covers modeled travel only.")
        if force <= load*G:
            gaps.append("Cannot lift this load.")
        else:
            velocity = w*radius*(1-load*G/force)
            out.update(loaded_m_s=velocity, lift_s=lift_time(p["travel_m"], velocity, force/load-G))
            if kind == "climber" and "climb_s" in task and out["lift_s"] > task["climb_s"]:
                gaps.append("Lift alone exceeds the requested climb time.")
    elif kind == "arm":
        hold = G*p["length_m"]*(mass+p["arm_kg"]/2)
        out.update(hold_nm=hold, hold_margin_nm=torque-hold,
                   stall_payload_kg=torque/G/p["length_m"]-p["arm_kg"]/2,
                   loaded_deg_s=degrees(w)*max(0, 1-hold/torque))
        if torque <= hold:
            gaps.append("Insufficient horizontal lifting torque.")
        if "travel_deg" in task:
            gaps.append("Single-pose calculation cannot verify the requested arm travel.")
    elif kind == "drive":
        traction = mass*G*p["friction"]
        push = min(traction, torque/radius)
        out.update(traction_n=traction, stall_force_n=torque/radius, push_n=push,
                   initial_accel_m_s2=push/mass, free_m_s=w*radius)
        if task.get("drive_m_s", 0) >= w*radius:
            gaps.append("Requested drive speed meets or exceeds the unloaded ceiling.")
    else:
        alpha = torque/(2*p["inertia_kg_m2"])
        travel = radians(p["sweep_deg"])
        peak = min(w/2, sqrt(alpha*travel))
        slew = travel/peak + peak/alpha
        out.update(peak_deg_s=degrees(peak), slew_s=slew, acquisition_s=slew+p["latency_s"])
        if p["sweep_deg"] < task.get("travel_deg", 0):
            gaps.append("Modeled sweep is shorter than requested travel. Time covers modeled sweep only.")
    return dict(inputs=p, outputs=out, gaps=gaps)


def envelope(kind, task, model):
    fields = (COMMON + " " + FIELDS[kind]).split()
    if not isinstance(model, dict) or set(model) != set(fields):
        raise ValueError(f"{kind} model requires exactly {fields}")
    missing = set(NEEDS[kind].split()) - task.keys()
    if missing:
        raise ValueError(f"missing task fields {sorted(missing)}")
    axes = []
    size = 1
    for key in fields:
        values = model[key] if isinstance(model[key], list) else [model[key]]
        size *= len(values)
        if not 1 <= size <= 256:
            raise ValueError("sweep requires 1 to 256 combinations")
        for value in values:
            number(key, value)
        if len(set(values)) != len(values):
            raise ValueError(f"duplicate sweep values for {key}")
        axes.append(values)
    samples = [sample(kind, task, dict(zip(fields, row))) for row in product(*axes)]
    ranges = {}
    for row in samples:
        for key, value in row["outputs"].items():
            lo, hi = ranges.get(key, (value, value))
            ranges[key] = [min(lo, value), max(hi, value)]
    return dict(samples=samples, ranges=ranges, limitations=[
        "Calculated candidate only. Linear torque-speed curve at assumed supply, constant efficiency. "
        "No current limit, battery sag or thermal model. Stall is instantaneous.", NOTES[kind]])
