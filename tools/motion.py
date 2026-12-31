"""Find cited mechanisms for a motion requirement. No index or network needed."""
import argparse
import json
import math
import re
import sys

import compendium

G = 9.80665
LENGTH = {"m": 1, "ft": .3048, "in": .0254, "cm": .01, "mm": .001}
ANGLE = {"deg": 1, "degrees": 1}
ESTIMATES = {"roller-free-rpm", "roller-free-speed", "free-speed", "output-free-rpm",
             "linear-free-speed", "angular-free-speed", "cable-free-speed"}
LIMITS = {
    "linear-speed-limit": ("m/s", {"m/s": 1, "ft/s": .3048, "in/s": .0254}),
    "angular-speed-limit": ("deg/s", {"deg/s": 1, "rad/s": 180/math.pi}),
}
COMMANDS = {
    "drive-ramp-command": ("s", {"s": 1, "ms": .001}),
    "output-rpm-command": ("rpm", {"rpm": 1}),
    "linear-speed-command": LIMITS["linear-speed-limit"],
    "lift-height-command": ("m", LENGTH),
    "angular-speed-command": LIMITS["angular-speed-limit"],
    "drive-duty-command": ("%", {"%": 1}),
    "output-duty-command": ("%", {"%": 1}),
    "joint-angle-command": ("deg", ANGLE),
    "shooter-rpm-command": ("rpm", {"rpm": 1, "RPM": 1}),
    "roller-duty-command": ("%", {"%": 1}),
    "roller-voltage-command": ("V", {"V": 1}),
    "roller-motor-rpm-command": ("rpm", {"rpm": 1}),
    "roller-rpm-command": ("rpm", {"rpm": 1}),
    "roller-speed-command": ("m/s", {"m/s": 1, "ft/s": .3048}),
}
CONTROL_METRICS = {
    "ekf-prediction-cutoff": ("s", {"s": 1, "ms": .001}),
    "current-update-rate": ("Hz", {"Hz": 1}),
    "simulated-launch-angle": ("deg", ANGLE),
    "simulated-launch-speed": ("m/s", {"m/s": 1, "ft/s": 0.3048}),
    "simulated-flight-time": ("s", {"s": 1, "ms": 0.001}),
    "simulated-speed-margin": ("m/s", {"m/s": 1, "ft/s": 0.3048}),
    "simulated-angle-decrease": ("deg", ANGLE),
    "simulated-angle-increase": ("deg", ANGLE),
    "shot-simulation-step": ("s", {"s": 1, "ms": .001}),
    "shot-window-energy": ("kJ", {"kJ": 1, "J": .001}),
    "shot-flywheel-share": ("%", {"%": 1}),
    "shot-feeder-share": ("%", {"%": 1}),
    "shot-hopper-share": ("%", {"%": 1}),
    "shuttling-energy-increase": ("%", {"%": 1}),
    "log-heading-tolerance": ("deg", {**ANGLE, "rad": 180/math.pi}),
    "log-shoot-window-cutoff": ("s", {"s": 1, "ms": .001}),
    "camera-startup-wait": ("s", {"s": 1, "ms": .001}),
    "shooter-tolerance": ("rpm", {"rpm": 1, "RPM": 1}),
    "feed-delay": ("s", {"s": 1, "ms": .001}),
    "joint-tolerance": ("deg", ANGLE),
    "joint-error-limit": ("deg", ANGLE),
    "climb-success": ("%", {"%": 1}),
    "cycle-time-saved": ("s", {"s": 1, "ms": .001}),
    "auto-time-saved": ("s", {"s": 1, "ms": .001}),
    "brownouts-per-match-limit": ("events/match", {"events/match": 1}),
    "motor-rpm-limit": ("rpm", {"rpm": 1, "RPM": 1}),
    "current-trigger": ("A", {"A": 1}),
    "sensor-debounce": ("s", {"s": 1, "ms": .001}),
    "filter-reset-count": ("updates", {"updates": 1}),
    "possession-clear-delay": ("s", {"s": 1, "ms": .001}),
    "vision-speed-limit": LIMITS["linear-speed-limit"],
    "pickups-per-match": ("pieces/match", {"pieces/match": 1}),
    "playback-turn-time": ("s", {"s": 1, "ms": .001}),
    "retraction-force": ("N", {"N": 1, "lbf": 4.4482216152605}),
    "alignment-tolerance": ("m", LENGTH),
    "heading-tolerance": ("deg", {**ANGLE, "rad": 180/math.pi}),
    "alignment-dwell": ("s", {"s": 1, "ms": .001}),
    "turret-tolerance": ("deg", {**ANGLE, "rad": 180/math.pi}),
    "track-switch-delay": ("s", {"s": 1, "ms": .001}),
    "path-step-period": ("s", {"s": 1, "ms": .001}),
    "zeroing-window-half-angle": ("deg", {**ANGLE, "rad": 180/math.pi}),
    "vision-range-limit": ("m", LENGTH),
    "vision-ambiguity-limit": ("ratio", {"ratio": 1}),
    "vision-capture-offset": ("s", {"s": 1, "ms": .001}),
    "track-association-limit": ("m", LENGTH),
    "track-smoothing-window": ("s", {"s": 1, "ms": .001}),
    "color-ratio-threshold": ("ratio", {"ratio": 1}),
    "color-pwm-threshold": ("%", {"%": 1}),
    "shot-lead-time": ("s", {"s": 1, "ms": .001}),
    "first-shot-offset": ("rpm", {"rpm": 1, "RPM": 1}),
    "battery-screen-threshold": ("V", {"V": 1}),
    "vision-calibration-near": ("m", LENGTH),
    "vision-calibration-far": ("m", LENGTH),
    "tilt-tolerance": ("deg", {**ANGLE, "rad": 180/math.pi}),
    "pose-agreement-tolerance": ("m", LENGTH),
    "pose-agreement-count": ("updates", {"updates": 1}),
    "aim-deadband": ("%", {"%": 1}),
    "path-abort-distance": ("m", LENGTH),
    "vision-yaw-rate-limit": LIMITS["angular-speed-limit"],
    "vision-offset-tolerance": ("deg", {**ANGLE, "rad": 180/math.pi}),
    "path-planning-time-saved": ("s", {"s": 1, "ms": .001}),
    "pickup-position-allowance": ("m", LENGTH),
    "approach-time-saved": ("s", {"s": 1, "ms": .001}),
    "scoring-success": ("%", {"%": 1}),
}
CONTROL_BOUNDS = {
    key for key in CONTROL_METRICS
    if key.endswith(("-limit", "-cutoff")) or key.startswith(("vision-calibration-", "simulated-angle-"))
    or key in ("simulated-speed-margin", "filter-reset-count", "current-trigger")
}
CONTROL_LABELS = {
    **dict.fromkeys(CONTROL_METRICS, "Setting"),
    **dict.fromkeys(("log-heading-tolerance", "log-shoot-window-cutoff"), "Log criterion"),
    **dict.fromkeys(("shot-window-energy", "shot-flywheel-share", "shot-feeder-share",
                     "shot-hopper-share", "shuttling-energy-increase"), "Reported"),
    "pickups-per-match": "Reported",
    **dict.fromkeys(COMMANDS, "Command"),
    "retraction-force": "Reported",
    "shot-simulation-step": "Simulation",
    **{key: "Simulation" for key in CONTROL_METRICS if key.startswith("simulated-")},
    **dict.fromkeys(("sensor-loop-period", "linear-speed-limit"), "Setting"),
    **dict.fromkeys(("path-planning-time-saved", "approach-time-saved", "localization-error",
                     "scoring-success"), "Reported"),
    **dict.fromkeys(("joint-error-limit", "climb-success", "cycle-time-saved", "auto-time-saved",
                     "brownouts-per-match-limit"), "Reported"),
    "pickup-position-allowance": "Allowance",
    "zeroing-window-half-angle": "Allowance",
}
PERFORMANCE = {
    **CONTROL_METRICS,
    **{key: (unit, {unit: 1}) for key, unit in compendium.CAD_UNITS.items()},
    **COMMANDS,
    **LIMITS,
    "output-reduction": ("motor rev/output rev", {"motor rev/output rev": 1}),
    "output-free-rpm": ("rpm", {"rpm": 1}),
    "angular-free-speed": LIMITS["angular-speed-limit"],
    "linear-free-speed": LIMITS["linear-speed-limit"],
    "cable-free-speed": LIMITS["linear-speed-limit"],
    "wheel-diameter": ("m", LENGTH),
    "roller-spec-rpm": ("rpm", {"rpm": 1}),
    "roller-free-rpm": ("rpm", {"rpm": 1}),
    "roller-free-speed": ("m/s", {"m/s": 1, "ft/s": .3048}),
    "roller-diameter": ("m", LENGTH),
    "roller-reduction": ("motor rev/roller rev", {"motor rev/roller rev": 1}),
    "prespin-95-time": ("s", {"s": 1, "ms": .001}),
    "roller-angular-speed": ("rad/s", {"rad/s": 1}),
    "intake-peak-torque-current": ("A", {"A": 1}),
    **{key: ("s", {"s": 1, "ms": .001}) for key in (
        "playback-climb-time", "playback-deploy-time", "playback-shot-gap", "playback-retract-time",
        "playback-shot-group-gap", "playback-crossing-time", "playback-ascent-time", "playback-line-time",
        "playback-lift-time", "playback-clearance-time", "playback-descent-time", "playback-release-time",
        "playback-transfer-time", "playback-feed-time", "position-95-time", "climb-time",
        "deploy-time", "rotation-time", "extension-time", "sensor-loop-period", "vacuum-ready-time",
        "spinup-time", "trigger-delay")},
    "vision-rate": ("fps", {"fps": 1}),
    "localization-error": ("m", LENGTH),
    "hopper-capacity": ("pieces", {"pieces": 1, "balls": 1, "fuel": 1}),
    "odometry-rate": ("Hz", {"Hz": 1}),
    "loop-runtime": ("s", {"s": 1, "ms": .001}),
    "feed-rate": ("pieces/s", {"pieces/s": 1, "balls/s": 1}),
    "feed-time": ("s", {"s": 1, "ms": .001}),
    "piece-speed": ("m/s", {"m/s": 1, "ft/s": .3048}),
    "shooter-speed": ("rpm", {"rpm": 1}),
    "turret-speed": ("deg/s", {"deg/s": 1}),
    "shot-rate": ("pieces/s", {"balls/s": 1, "pieces/s": 1}),
    "free-speed": ("m/s", {"m/s": 1, "ft/s": .3048}),
    "drive-gear-spec": ("m/s", {"m/s": 1, "ft/s": .3048}),
    "shooter-speed-spec": ("rpm", {"rpm": 1}),
    "drive-speed": ("m/s", {"m/s": 1, "ft/s": .3048}),
    "roller-speed": ("m/s", {"m/s": 1, "ft/s": .3048}),
    "angle-travel": ("deg", ANGLE),
}
CONTROL_LABELS.update({key: "Playback" for key in PERFORMANCE if key.startswith("playback-")})
FACTORS = {
    **{key: factors for key, (_, factors) in PERFORMANCE.items()},
    **{f"{key}-{end}": PERFORMANCE[key][1]
       for key in ("climb-time", "vision-rate", "shot-rate", "shooter-speed", "approach-time-saved")
       for end in ("min", "max")},
    "shot-distance": LENGTH, "shot-distance-min": LENGTH, "shot-distance-max": LENGTH,
    "lift-travel": LENGTH,
    "launch-speed": {"m/s": 1, "ft/s": .3048}, "launch-angle": ANGLE,
    "launch-angle-min": ANGLE, "launch-angle-max": ANGLE,
}
TYPES = {"performance": set(), "launch": {"flywheel-launcher", "adjustable-hood"},
         "lift": {"guided-elevator", "continuous-elevator", "cascade-elevator"}}
FIELDS = {"performance": tuple(PERFORMANCE), "launch": ("shot-distance", "launch-speed", "launch-angle"),
          "lift": ("lift-travel", "extension-time")}


def trajectory(distance, release, height, angles, speed_cap=None, entry=None):
    """Solve in tan(angle), intersecting the target plane at x=distance."""
    rise = height - release
    low, high = (math.tan(math.radians(a)) for a in angles)
    if entry:
        # The downward slope on arrival is tan(launch) - 2*rise/distance.
        lo, hi = (math.tan(math.radians(a)) + 2*rise/distance for a in entry)
        low, high = max(low, lo), min(high, hi)
    low = max(low, rise / distance)
    if speed_cap:
        v2 = speed_cap ** 2
        disc = v2**2 - G*(G*distance**2 + 2*rise*v2)
        if disc < -1e-12 * v2**2:
            return []
        delta = math.sqrt(max(0, disc))
        low = max(low, (v2-delta)/(G*distance))
        high = min(high, (v2+delta)/(G*distance))
    if high <= rise / distance or high < low and not math.isclose(high, low, abs_tol=1e-12):
        return []
    # Endpoints and minimum-speed solution. The line of sight needs infinite speed.
    optimum = (rise + math.hypot(distance, rise)) / distance
    samples = []
    for slope in sorted({low, high, max(low, min(high, optimum))}):
        drop = distance*slope - rise
        if drop <= 0:
            continue
        time = math.sqrt(2*drop/G)
        vx = distance/time
        peak_t = min(time, max(0, slope*vx/G))
        samples.append(dict(angle_deg=math.degrees(math.atan(slope)),
                            speed_m_s=math.hypot(vx, slope*vx), flight_s=time,
                            entry_down_deg=math.degrees(math.atan(slope-2*rise/distance)),
                            max_height_to_target_m=release+slope*vx*peak_t-G*peak_t**2/2))
    return samples


def requirements(args):
    if args.motion == "performance":
        context = {
            **{key: compendium.ENGINEERING["metrics"][key] +
               " CAD inference only. Check the revision, units, frame and pose. Mesh bounds may omit hardware."
               for key in compendium.CAD_UNITS},
            **dict.fromkeys(COMMANDS, "Command magnitude only. Check sign, mode, shaft and overrides. Duty or voltage cannot establish speed."),
            "drive-ramp-command": "Configured output ramp duration. Check controller mode and span. Loaded acceleration is unknown.",
            "playback-lift-time": "Playback seconds only. Match direction, payload and stroke endpoints. Check retiming and frame uncertainty.",
            "playback-release-time": "Playback seconds only. Check first relative motion, separation and frame uncertainty. Excludes flight.",
            "playback-ascent-time": "Playback seconds only. Match obstacle, approach and crest landmark. Excludes descent.",
            "playback-crossing-time": "Playback seconds only. Match obstacle and pitch landmarks. Check approach speed and perspective.",
            "playback-line-time": "Playback seconds only. Match line, heading and bumper dimensions. Perspective and retiming affect apparent transit.",
            "playback-clearance-time": "Playback seconds only. Match withdrawal and separation landmarks. Check perspective and retiming.",
            "playback-descent-time": "Playback seconds only. Match platform height, pitch and leveling landmarks. Check perspective and retiming.",
            **{key: compendium.ENGINEERING["metrics"][key] for key in ("joint-angle-command", "shooter-rpm-command")},
            "lift-height-command": "Requested lift position only. Match the encoder zero and stage before comparing. Stroke and achieved height remain unknown.",
            **dict.fromkeys(ESTIMATES, "Ideal unloaded estimate only. Verify motor version, voltage and gearing. Measure speed under load."),
            **dict.fromkeys(LIMITS, "Software limit. Verify the selected mode and actual speed under load."),
            "output-reduction": "Motor revolutions per output turn. Check shaft and gear selection.",
            "wheel-diameter": "Check nominal versus effective rolling diameter.",
            "roller-diameter": "Nominal outside diameter. Compression can change the effective radius.",
            "roller-spec-rpm": "Roller specification. Check surface speed, contact diameter and load.",
            "roller-reduction": "Motor revolutions per roller revolution. Values below one indicate overdrive.",
            "angle-travel": "Check whether the arc is total or per side.",
            "vision-rate": "Distinguish camera capture, processed frames and accepted detections.",
            "shooter-speed": "Check shaft reference, load and whether the range describes calibration commands.",
            "turret-speed": "Free speed is a ceiling. Check tracking speed under load.",
            "playback-climb-time": "Playback seconds only. Match rise and end landmarks. Check retiming and camera motion. Approach and attachment excluded.",
            "playback-retract-time": "Playback seconds only. Match load and stow landmarks. Check retiming and camera motion.",
            "playback-deploy-time": "Playback seconds only. Match load and deployment landmarks. Check retiming and camera motion.",
            "playback-shot-group-gap": "Playback seconds only. Compare like landmarks and grouping rules. Overlap hides the ball count and precludes a throughput estimate.",
            "playback-shot-gap": "Playback seconds only. Check retiming, frame resolution and the landmark before comparing cadence.",
            "playback-feed-time": "Playback seconds only. Compare the same visible part of one piece along matching internal paths. Check endpoints, direction and editing speed.",
            "extension-time": "Reported stroke time. Match travel, direction, payload and endpoints. Treat upper bounds separately.",
            "localization-error": "Check reference position, motion, camera setup and error statistic. A stated accuracy may be approximate or a bound.",
            **{key: compendium.ENGINEERING["metrics"][key] for key in CONTROL_METRICS},
            "sensor-loop-period": "Reported polling interval only. Check the sensor, loop and controller. It does not establish response latency.",
            "vacuum-ready-time": "Match trigger, seal, vacuum threshold and game piece. Excludes the subsequent transport stroke.",
            "hopper-capacity": "Match game piece and hopper configuration. Check whether the feed path is included and whether this is a range endpoint.",
            "odometry-rate": "Match sensor source and check whether this is the configured or observed update rate.",
            "loop-runtime": "Check processor, workload and timing statistic. Execution time differs from loop period.",
            "feed-rate": "Match piece, path and sample window. A feeder rate does not establish scoring throughput.",
            "feed-time": "Check the number of pieces, path and timing endpoints. Match the same load.",
            "piece-speed": "Match game piece and position along the path. Check whether the speed was measured or estimated.",
            "playback-transfer-time": "Playback seconds only. Match direction and capture or release landmarks. Check retiming and frame uncertainty.",
            "position-95-time": "First crossing of 95% of the commanded change. Check stroke, direction, load and sampling. Settling may take longer.",
            "shot-rate": "Check burst length and whether the count covers makes or attempts.",
            "free-speed": "Unloaded drivetrain ceiling. Use drive-speed for reported chassis travel.",
            "drive-gear-spec": "Compare gear specifications only. Verify loaded speed with the intended payload.",
            "shooter-speed-spec": "Wheel speed specification only. Check speed drop during feeding.",
            "drive-speed": "Check gear, traction and whether the value is a ceiling.",
            "roller-speed": "Surface speed can differ from piece speed under load.",
            "roller-angular-speed": "Compare shaft references and sample windows. Angular velocity is not piece velocity.",
            "intake-peak-torque-current": "Largest positive torque current sample in the cited window. Check sample rate, load and motor identity. Excludes supply current.",
            "prespin-95-time": "A match means at least one paired first crossing falls in the band. Check all trials and goal RPM. This is not time to settle.",
        }.get(args.metric, "Check the timing window, mechanism revision and load.")
        if args.metric in CONTROL_LABELS:
            context = CONTROL_LABELS[args.metric] + " · " + context
        return {args.metric: (args.target, args.target)}, {
            "unit": PERFORMANCE[args.metric][0],
            "assumptions": context}
    if args.motion == "lift":
        if not args.time_s:
            return {"lift-travel": (args.travel_m, args.travel_m)}, {"assumptions": "Stroke only. No time specified."}
        return {"lift-travel": (args.travel_m, args.travel_m),
                "extension-time": (args.time_s, args.time_s)}, {
                    "mean_speed_m_s": args.travel_m / args.time_s,
                    "assumptions": "Straight stroke over the requested time. Peak speed, load and gearing unknown."}
    targets = {"shot-distance": (args.range_m, args.range_m)}
    if args.angle_deg:
        targets["launch-angle"] = args.angle_deg
    if args.speed_m_s:
        targets["launch-speed"] = (args.speed_m_s, args.speed_m_s)
    if args.release_m is None and args.height_m is None:
        if args.entry_deg or args.max_speed_m_s:
            raise ValueError("entry and speed cap require both heights")
        return targets, {"assumptions": "Release and target heights unknown. No trajectory calculated."}
    if args.release_m is None or args.height_m is None:
        raise ValueError("provide both heights or neither")
    arcs = trajectory(args.range_m, args.release_m, args.height_m,
                      args.angle_deg or (0, 89.9), args.max_speed_m_s, args.entry_deg)
    return targets, dict(samples=arcs, status="ideal solutions" if arcs else "no ideal solution within constraints",
                         assumptions="Stationary point release. Gravity 9.80665 m/s², no drag, spin, obstacles or clearance. "
                                     "Default angle window 0 to 89.9 deg. Reported speed target is for comparison only.")


LOG_METRICS = {"position-95-time", "prespin-95-time", "roller-angular-speed",
               "intake-peak-torque-current", "angle-travel"}


EVIDENCE = ("observed", "reported", "command", "estimate", "unknown")


def add_evidence(parser):
    parser.add_argument("--evidence", "--value-evidence", choices=EVIDENCE, default=argparse.SUPPRESS,
                        help="require this value origin for each requested metric (default: all origins)")


def evidence_kind(field, tag, fact):
    """Grade and approximation describe different questions from a value's origin."""
    category = CONTROL_LABELS.get(field)
    if field in COMMANDS or field in LIMITS or category in ("Setting", "Log criterion"):
        return "command"
    if field in ESTIMATES or field in compendium.CAD_UNITS or category == "Simulation":
        return "estimate"
    if fact["basis"] == "observer" and (category == "Playback" or field in LOG_METRICS):
        return "observed"
    return compendium.reviewed_evidence(tag, fact)


def measurements(example, motion, *, include_evidence=False, evidence=None):
    facts = [c for c in example["claims"] if c["part"] == "fact"]
    values = {}
    for tag in example["engineering"].get("metrics", []):
        key = tag["id"]
        field = key.removesuffix("-min").removesuffix("-max")
        if field not in FIELDS[motion]:
            continue
        fact = facts[tag["fact"]]
        cad = key in compendium.CAD_UNITS
        if cad != ("cad" in fact) or (cad and any(compendium.cad_errors(key, fact))):
            continue
        factor = FACTORS[key].get(fact["unit"])
        if not factor or (fact["basis"] == "inference" and not cad and key not in ESTIMATES
                          and key not in COMMANDS and key not in LIMITS
                          and key not in ("roller-reduction", "roller-spec-rpm", "output-reduction", "wheel-diameter")):
            continue
        number = fact["value"] * factor
        # The preliminary launch/lift consumer validates this exact set of bounds independently.
        bound = key.endswith(("-min", "-max")) or re.search(
            r"\b(under|less than|at most|at least|up to|over|more than)\b", fact["text"], re.I)
        if motion == "performance":
            # Controller names and operating conditions are not numeric limits.
            description = fact["text"]
            if key in COMMANDS:
                description = re.sub(r"\b(?:spark max|under (?:load|compression))\b", "", description, flags=re.I)
            bound = key in ESTIMATES or key in LIMITS or key in CONTROL_BOUNDS or key.endswith(("-min", "-max")) or re.search(
                r"\b(under|less than|at most|at least|lower bound|up to|(?<!-)over|more than|maximum|max|top speed|"
                r"each way|either side|each direction|both directions|below|fastest|free speed)\b", description, re.I)
        approximate = re.search(r"\b(?:about|roughly|approx\w*|estimate\w*)\b|~", fact["text"], re.I)
        if field in ("hopper-capacity", "localization-error"):
            approximate = approximate or re.search(r"\baround\b", fact["text"], re.I)
        sample = dict(metric=key, value_si_or_deg=number, endpoint_or_bound=bool(bound) and not cad,
                      approximate=bool(approximate), fact=fact)
        if include_evidence or evidence is not None:
            sample["evidence"] = evidence_kind(field, tag, fact)
            if evidence is not None and sample["evidence"] != evidence:
                continue
        values.setdefault(field, []).append(sample)
    return values


def observations(example, evidence=None):
    """Mechanism values eligible for Workbench and design-fit evidence checks."""
    for mode in FIELDS:
        for key, values in measurements(example, mode, include_evidence=True, evidence=evidence).items():
            if mode == "launch" and "deliver" not in example["functions"] and not (
                    "position" in example["functions"] and key == "shot-distance"):
                continue
            if mode == "lift" and "position" not in example["functions"]:
                continue
            yield key, values


def tolerances(args, targets):
    keys = {"shot-distance": "range_tol_m", "lift-travel": "travel_tol_m",
            "extension-time": "time_tol_s", "launch-speed": "speed_tol_m_s"}
    if args.motion == "performance":
        keys.update(dict.fromkeys(PERFORMANCE, "margin"))
    result = {}
    for field, (_, high) in targets.items():
        absolute = getattr(args, keys.get(field, ""), None)
        result[field] = (absolute if absolute is not None else
                         0 if field == "launch-angle" else args.tolerance*high)
    return result


def compare(field, target, observations, slack):
    lo, hi = target
    if not observations:
        return {"status": "unknown"}
    # One reviewed interval per mechanism/metric. Never infer success between endpoints.
    ends = {o["metric"]: o for o in observations}
    lower, upper = ends.get(field+"-min"), ends.get(field+"-max")
    if len(observations) == 2 and lower and upper and lower["fact"]["sources"] == upper["fact"]["sources"]:
        start, stop = lower["value_si_or_deg"], upper["value_si_or_deg"]
        if start <= stop and lo <= stop and hi >= start:
            return dict(status="interval overlap", gap_si_or_deg=0, interval=[start, stop])

    def gap(row):
        value = row["value_si_or_deg"]
        return max(0, lo-value, value-hi)

    nearest = min(observations, key=gap)
    delta = gap(nearest)
    # Allow only conversion roundoff at the boundary, including zero tolerance.
    rounding = 2 * math.ulp(1.0) * max(abs(lo), abs(hi), abs(nearest["value_si_or_deg"]), slack)
    status = "near" if delta <= slack + rounding else "outside"
    if nearest["endpoint_or_bound"]:
        status = "endpoint near" if status == "near" else "bound only"
    return dict(status=status, gap_si_or_deg=delta, nearest=nearest)


def search(examples, args, targets):
    results = []
    margins = tolerances(args, targets)
    for e in examples:
        if e["kind"] != "mechanism" or (args.before and e["season"] >= args.before):
            continue
        if args.type and args.type not in e["type_ids"]:
            continue
        if (args.piece or args.shape) and not any(
                (not args.piece or args.piece == p["id"]) and
                (not args.shape or args.shape in (p["shape"], p.get("physical", {}).get("shape")))
                for p in e["pieces"]):
            continue
        evidence = e["engineering"].get("evidence", {})
        grade = evidence.get("grade")
        if grade not in ("A", "B", "C") and not args.include_unverified:
            continue
        origin = getattr(args, "evidence", None)
        metrics = measurements(e, args.motion, evidence=origin)
        if origin is not None and not targets.keys() <= metrics.keys():
            continue
        if args.motion == "performance":
            if args.metric not in metrics:
                continue
            metrics = {args.metric: metrics[args.metric]}
        if not metrics and not TYPES[args.motion].intersection(e["type_ids"]):
            continue
        if (args.motion == "launch" and "deliver" not in e["functions"]
                and not ("position" in e["functions"] and "shot-distance" in metrics)):
            continue
        if args.motion == "lift" and "position" not in e["functions"]:
            continue
        comparisons = {field: compare(field, target, metrics.get(field), margins[field])
                       for field, target in targets.items()}
        statuses = [c["status"] for c in comparisons.values()]
        if "outside" in statuses:
            group = "outside"
        elif all(s == "near" for s in statuses):
            group = "near"
        elif any(s in ("near", "endpoint near", "interval overlap") for s in statuses):
            group = "partial"
        else:
            group = "context"
        facts = [c for c in e["claims"] if c["part"] == "fact"]
        robot, slug = e["id"].split("/")
        page = f"https://ehartye.github.io/frc-bot-compendium/{robot.replace('-', '/')}/#{slug}"
        result = dict(id=e["id"], page=page, season=e["season"], type=e["type"], type_ids=e["type_ids"],
                      pieces=e["pieces"], comparison=comparisons,
                      reported=metrics, evidence=evidence,
                      grade_facts=[facts[i] for i in evidence.get("facts", [])])
        gap = sum(c.get("gap_si_or_deg", 0)/max(abs(targets[k][1]), 1e-9) for k, c in comparisons.items())
        results.append(((group, grade or "Z", -statuses.count("near"), gap, e["id"]), result))
    output = {key: [] for key in ("near", "partial", "outside", "context")}
    for (group, *_), result in sorted(results):
        if len(output[group]) < args.limit:
            output[group].append(result)
    if args.motion == "performance" and args.metric in ("roller-angular-speed", "drive-speed"):
        # Join after ranking. Calibration must never move a precedent or change its grade.
        import calibration
        families = calibration.report(grades="ABCDE")["families"]
        cases = {c["id"]: c for family in families.values() for c in family["cases"]
                 if c["motion_metric"] == args.metric}
        for group in output.values():
            for hit in group:
                if case := cases.get(hit["id"]):
                    hit["calibration"] = band_check(case, args.target, margins[args.metric])
    return output


def band_check(case, target, margin):
    split = "test" if case["factor"] is not None else "check"
    rows = [dict(r, inside_band={}) for r in case["trials"] if r["split"] == split]
    inside = {}
    for key in ("observed", "modeled", "corrected"):
        if rows and rows[0][key] is not None:
            for r in rows:
                rounding = 2*math.ulp(1.)*max(target, abs(r[key]), margin)
                r["inside_band"][key] = abs(r[key]-target) <= margin + rounding
            inside[key] = sum(r["inside_band"][key] for r in rows)
    return dict(split=split, n=len(rows), inside=inside, unit=case["unit"], summary=case["summary"][split],
                conditions=case["conditions"], limitation=case["limitation"], sources=case["sources"],
                trials=rows, factor=case["factor"])


def add_commands(cli):
    commands = cli.add_subparsers(dest="motion", required=True)
    launch = commands.add_parser("launch")
    launch.add_argument("--range-m", type=float, required=True)
    launch.add_argument("--range-tol-m", type=float)
    launch.add_argument("--speed-tol-m-s", type=float)
    for key in ("release-m", "height-m", "speed-m-s", "max-speed-m-s"):
        launch.add_argument("--"+key, type=float)
    launch.add_argument("--angle-deg", type=float, nargs=2, metavar=("LOW", "HIGH"))
    launch.add_argument("--entry-deg", type=float, nargs=2, help="downward positive at target")
    lift = commands.add_parser("lift")
    lift.add_argument("--travel-m", type=float, required=True)
    lift.add_argument("--travel-tol-m", type=float)
    lift.add_argument("--time-s", type=float)
    lift.add_argument("--time-tol-s", type=float)
    performance = commands.add_parser("performance")
    performance.add_argument("metric", choices=PERFORMANCE)
    performance.add_argument("--target", type=float, required=True,
                             help=", ".join(f"{key} in {unit}" for key, (unit, _) in PERFORMANCE.items()).replace("%", "%%"))
    performance.add_argument("--margin", type=float, help="absolute target units")
    for command in (launch, lift, performance):
        for key in ("shape", "piece", "type"):
            command.add_argument("--"+key)
        command.add_argument("--tolerance", type=float, default=.15, help="relative difference, except launch angle")
        add_evidence(command)
        command.add_argument("--include-unverified", action="store_true")
        command.add_argument("--json", action="store_true")
        command.add_argument("--limit", type=int, default=3, help="per comparison group")
        command.add_argument("--before", type=int, help="exclusive season")


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    add_commands(cli)
    return cli


def validate(args):
    for key, value in vars(args).items():
        if isinstance(value, float):
            if not math.isfinite(value) or value < 0 or value > 1e6 or (
                    "_tol_" not in key and key not in ("margin", "tolerance", "release_m", "height_m") and value < 1e-6):
                raise ValueError(f"invalid {key}")
        elif isinstance(value, list) and not -90 < value[0] <= value[1] < 90:
            raise ValueError(f"invalid {key} band")
    if args.limit < 1 or args.tolerance > 1:
        raise ValueError("positive limit and tolerance from 0 to 1 required")
    if args.before is not None and args.before < 1:
        raise ValueError("before must be a positive season")
    for key in ("shape", "piece", "type"):
        value = getattr(args, key)
        if value is not None and not value.strip():
            raise ValueError(f"empty {key} filter")
    if args.motion == "launch" and args.speed_tol_m_s is not None and args.speed_m_s is None:
        raise ValueError("provide speed before its tolerance")
    if args.motion == "lift" and args.time_tol_s is not None and args.time_s is None:
        raise ValueError("provide time before its tolerance")


def observation_text(fact):
    """Keep the provider's original claim intact, including punctuation."""
    suffix = f": {fact['value']} {fact['unit']}"
    text = fact["text"]
    if text.endswith("."+suffix):
        return text.removesuffix("."+suffix) + suffix
    return text


def display(report):
    model = report["model"]
    if origin := report["request"].get("evidence"):
        print(f"Value evidence: {origin} for each requested metric.")
    print(f"Exploratory search, relative tolerance {report['request']['tolerance']:.1%} unless overridden.")
    units = {"extension-time": "s", "launch-speed": "m/s", "launch-angle": "deg"}
    units.update({k: unit for k, (unit, _) in PERFORMANCE.items()})
    for field, (low, high) in report["targets"].items():
        target = f"{low:g} to {high:g}" if low != high else f"{low:g}"
        print(f"  {field} {target} +/- {report['tolerances'][field]:g} {units.get(field, 'm')}")
    print(model["assumptions"])
    if "mean_speed_m_s" in model:
        print(f"Required average speed {model['mean_speed_m_s']:.2f} m/s")
    if "samples" in model:
        print(model["status"])
        for arc in model["samples"]:
            print("  {angle_deg:.1f} deg at {speed_m_s:.2f} m/s, flight {flight_s:.2f} s, "
                  "entry {entry_down_deg:.1f} deg down, peak to target {max_height_to_target_m:.2f} m".format(**arc))
    print(report["caution"])
    labels = {"near": "Within tolerance on all requested metrics", "partial": "Partial or interval leads",
              "outside": "Outside tolerance", "context": "Related designs without a close measurement"}
    for group, hits in report["precedents"].items():
        if not hits:
            if group == "near":
                print("No direct numeric match.")
            continue
        print("\n"+labels[group])
        for hit in hits:
            evidence = hit["evidence"]
            print(f"  {hit['id']}  [{evidence.get('grade', '?')}]  {hit['type']}")
            print("    "+hit["page"])
            print("    "+", ".join(k+" "+v["status"] for k, v in hit["comparison"].items()))
            if audit := hit.get("calibration"):
                counts = ", ".join(f"{k} {v}/{audit['n']}" for k, v in audit["inside"].items())
                print(f"    Historical {audit['split']} inside target band · {counts}")
                print("    "+audit["conditions"]+" "+audit["limitation"])
            links = set(hit.get("calibration", {}).get("sources", []))
            for field in hit["comparison"]:
                for obs in hit["reported"].get(field, []):
                    actual = obs["value_si_or_deg"]
                    lo, hi = report["targets"][field]
                    unit = units.get(field, "m")
                    delta = f" ({actual-lo:+.5g} {unit})" if lo == hi else ""
                    print(f"    {actual:g} {unit}{delta}  "+observation_text(obs["fact"]))
                    if cad := obs["fact"].get("cad"):
                        print("    CAD inference · {member} · {locator} · {frame}\n"
                              "    {method} · {limit}\n    SHA-256 {sha256}".format(**cad))
                    links.update(obs["fact"]["sources"])
            print("    "+evidence.get("reason", "No evidence review."))
            for fact in hit["grade_facts"]:
                links.update(fact["sources"])
            for source in sorted(links):
                print("    "+source)
    print("\nNext test  "+report["prototype"])


def run(args):
    validate(args)
    targets, model = requirements(args)
    seasons = compendium.seasons()
    examples = (e for r in compendium.robots().values() for e in compendium.examples(r, seasons[r["season"]]))
    checks = ("Measure exit speed, release angle and height, then film repeated shots with the actual piece "
              "at both ends of the range. Record entry angle, misses and recovery." if args.motion == "launch" else
              "Verify the revision and load. Time repeated loaded strokes and check peak current and holding.")
    if args.motion == "performance":
        checks = "Repeat loaded trials over a defined interval. Record starting conditions and variation."
        if args.metric in compendium.CAD_UNITS:
            checks = "Check scale and pose against the original design, then measure a built part and verify clearances."
    report = dict(request=vars(args), model=model, targets=targets, tolerances=tolerances(args, targets),
                  precedents=search(examples, args, targets),
                  caution="Grades apply to the cited mechanism only. Verify revision and reference points. "
                          "The comparisons do not test trajectory feasibility or prove fit.",
                  prototype=checks)
    if args.json:
        print(json.dumps(report, allow_nan=False))
    else:
        display(report)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cli = parser()
    try:
        run(cli.parse_args())
    except ValueError as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
