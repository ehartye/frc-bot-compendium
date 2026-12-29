"""Offline WPILOG, calibrated frame and model analysis. Never edits evidence grades."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics
import struct


def records(data):
    """Yield WPILOG 1.0 records with the active name and type at each sample."""
    if data[:8] != b"WPILOG\x00\x01":
        raise ValueError("expected WPILOG 1.0")
    pos = 8
    entries = {}

    def take(n):
        nonlocal pos
        pos += n
        if pos > len(data):
            raise ValueError("truncated WPILOG")
        return data[pos-n:pos]

    def uint(n):
        return int.from_bytes(take(n), "little")

    take(uint(4))
    while pos < len(data):
        bits = uint(1)
        key = uint(1 + (bits & 3))
        size = uint(1 + ((bits >> 2) & 3))
        timestamp = uint(1 + ((bits >> 4) & 7))
        payload = take(size)
        if key:
            if key not in entries:
                raise ValueError("sample without an active entry")
            name, kind = entries[key]
            yield timestamp, name, kind, payload
            continue
        if size < 5:
            raise ValueError("truncated control")
        code, key = struct.unpack_from("<BI", payload)
        if code == 1:
            if key not in entries:
                raise ValueError("finish without an active entry")
            entries.pop(key)
        elif code == 0:
            offset = 5
            fields = []
            for _ in range(3):
                n, = struct.unpack_from("<I", payload, offset)
                offset += 4
                if offset+n > size:
                    raise ValueError("truncated field")
                fields.append(payload[offset:offset+n].decode())
                offset += n
            if key in entries or not key:
                raise ValueError("invalid entry ID")
            entries[key] = fields[:2]


SCALARS = {"double": "<d", "float": "<f", "int64": "<q", "boolean": "<?"}


def number(value, minimum=None):
    if type(value) not in (int, float) or not math.isfinite(value) or (
        minimum is not None and value < minimum
    ):
        raise ValueError(f"invalid number {value!r}")
    return value


def positive(value):
    if number(value) <= 0:
        raise ValueError("expected positive value")
    return value


def channels(data, names):
    """Read only requested scalar series. WPILOG permits out-of-order records."""
    series = {name: [] for name in names}
    for stamp, name, kind, payload in records(data):
        if name not in series:
            continue
        fmt = SCALARS.get(kind)
        if not fmt:
            raise ValueError(f"unsupported channel type: {kind}")
        value, = struct.unpack(fmt, payload)
        if not math.isfinite(value):
            raise ValueError(f"nonfinite reading: {name}")
        series[name].append((stamp, value))
    for name, rows in series.items():
        if not rows:
            raise ValueError(f"missing channel: {name}")
        rows.sort(key=lambda pair: pair[0])
    return series


def window(series, start_us, end_us):
    if type(start_us) is not int or type(end_us) is not int or not 0 <= start_us < end_us:
        raise ValueError("invalid time window")
    rows = [(t, x) for t, x in series if start_us <= t <= end_us]
    if len(rows) < 2:
        raise ValueError("insufficient readings in window")
    gaps = [b[0]-a[0] for a, b in zip(rows, rows[1:])]
    if min(gaps) <= 0:
        raise ValueError("ambiguous timestamps")
    values = [v for _, v in rows]
    return dict(first=rows[0], last=rows[-1], count=len(rows), maximum_gap_us=max(gaps),
                minimum=min(values), maximum=max(values), sample_median=statistics.median(values))


def spinup(series, spec):
    """First observed simultaneous threshold, never claim steady state or a scored shot."""
    start, end = spec["window_us"]
    pairs = spec["pairs"]
    fraction = positive(spec["fraction"])
    if fraction > 1 or not pairs or start >= end:
        raise ValueError("invalid threshold or window")
    wheels = []
    for goal, sensor in pairs:
        commands = [(t, v) for t, v in series[goal] if start <= t <= end]
        if not commands or commands[0][0] != start or len(commands) != 1:
            raise ValueError("require a single goal at the window start")
        target = positive(commands[0][1])
        wheels.append((sensor, target * fraction))
    if len(set(k for k, _ in wheels)) != len(wheels) or set(dict(wheels)).intersection(dict(pairs)):
        raise ValueError("sensors must be distinct from each other and from commands")
    readings = {}
    for key, _ in wheels:
        window(series[key], start, end)
        for t, v in series[key]:
            if start <= t <= end:
                number(v)
                readings.setdefault(t, {})[key] = v
    below = None
    for t, values in sorted(readings.items()):
        if len(values) != len(wheels):
            continue
        if all(values[k] >= limit for k, limit in wheels):
            if below is None:
                raise ValueError("no paired below-threshold reading")
            return dict(first_us=t, preceding_paired_us=below, seconds=(t-start)/1e6,
                        thresholds=dict(wheels), readings=values)
        below = t
    raise ValueError("threshold not observed in simultaneous samples")


def position_response(series, spec):
    """First observed crossing of 95% of the signed move in sensor coordinates."""
    start, end = spec["window_us"]
    goal, sensor = spec["goal"], spec["sensor"]
    lag = number(spec["max_initial_lag_us"], 0)
    if goal == sensor or type(lag) is not int:
        raise ValueError("require distinct channels and integer initial lag")
    window(series[sensor], start, end)
    commands = [(t, v) for t, v in series[goal] if start <= t <= end]
    if len(commands) != 1 or commands[0][0] != start:
        raise ValueError("require a single goal at the window start")
    target = number(commands[0][1])
    readings = [(t, number(x)) for t, x in series[sensor] if start <= t <= end]
    initial_us, initial = readings[0]
    if initial_us - start > lag or initial == target:
        raise ValueError("missing timely baseline or zero change")
    threshold = number(initial + .95 * (target - initial))
    for previous, current in zip(readings, readings[1:]):
        if (current[1] >= threshold if target > initial else current[1] <= threshold):
            return dict(initial_us=initial_us, initial=initial, target=target, threshold=threshold,
                        preceding=previous, first=current, seconds=(current[0]-start)/1e6)
    raise ValueError("position threshold not observed")


def telemetry(recipe, path):
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if recipe.get("sha256", digest) != digest:
        raise ValueError("wrong log hash")
    names = {q["signal"] for q in recipe.get("windows", [])}
    for q in recipe.get("position_responses", []):
        names.update((q["goal"], q["sensor"]))
    for q in recipe.get("spinups", []):
        for pair in q["pairs"]:
            names.update(pair)
    if not names:
        raise ValueError("supply windows, position responses or spinups")
    series = channels(data, names)
    return dict(sha256=digest, basis="logged samples, not scoring outcomes",
                windows=[dict(signal=q["signal"], **window(series[q["signal"]], *q["window_us"]))
                         for q in recipe.get("windows", [])],
                spinups=[spinup(series, q) for q in recipe.get("spinups", [])],
                position_responses=[position_response(series, q)
                                    for q in recipe.get("position_responses", [])])


def video(recipe):
    """Secant speed after subtracting apparent translation of a fixed landmark."""
    points = recipe["samples"]
    if len(points) < 3:
        raise ValueError("at least three timed centers required")
    xy = []
    for timestamp, x, y, refx, refy in points:
        xy.append((number(timestamp, 0), number(x)-number(refx), number(y)-number(refy)))
    if any(a[0] >= b[0] for a, b in zip(xy, xy[1:])):
        raise ValueError("timestamps must increase")
    duration = xy[-1][0]-xy[0][0]
    displacement = math.dist(xy[0][1:], xy[-1][1:])
    width = positive(recipe["reference_px"])
    span = positive(recipe["reference_m"])
    error = number(recipe["endpoint_error_px"], 0)
    scale_error = number(recipe["width_error_px"], 0)
    if width <= scale_error:
        raise ValueError("scale uncertainty too large")
    return dict(basis="projected displacement per playback second, not launch speed",
                duration_s=duration, displacement_px=displacement,
                projected_m_s=displacement*span/width/duration,
                sensitivity_m_s=[max(0, displacement-2*error)*span/(width+scale_error)/duration,
                                 (displacement+2*error)*span/(width-scale_error)/duration],
                segment_m_s=[math.dist(a[1:], b[1:])*span/width/(b[0]-a[0])
                             for a,b in zip(xy, xy[1:])])


def simulate(recipe):
    """Opposed surfaces, assumed transfer, stationary release, gravity-only flight."""
    diameter = positive(recipe["wheel_diameter_m"])
    ratio = positive(recipe["wheel_rev_per_motor_rev"])
    other = number(recipe["opposed_surface_ratio"], 0)
    angle = math.radians(number(recipe["angle_deg"]))
    if not 0 < angle < math.pi/2:
        raise ValueError("launch angle must be inside (0,90)")
    distance = positive(recipe["range_m"])
    cases = []
    for rpm in recipe["motor_rpm"]:
        rim = math.pi*diameter*positive(rpm)*ratio/60
        for transfer in recipe["transfer"]:
            if positive(transfer) > 1:
                raise ValueError("transfer must be <= 1")
            speed = rim*(1+other)/2*transfer
            seconds = distance/(speed*math.cos(angle))
            rise = speed*math.sin(angle)*seconds - 9.80665*seconds**2/2
            cases.append(dict(motor_rpm=rpm, transfer=transfer, rim_m_s=rim, modeled_exit_m_s=speed,
                              plane_time_s=seconds, rise_at_plane_m=rise))
    if not cases:
        raise ValueError("empty sweep")
    return dict(basis="hypothetical, no slip at transfer=1; no drag, impact or spin effects",
                cases=cases)


def roller(recipe):
    """Propagate just one shaft speed through a documented drive."""
    speeds = {"motor_free_rpm", "motor_command_rpm", "roller_command_rpm",
              "surface_speed_mps", "roller_spec_rpm"} & recipe.keys()
    if len(speeds) != 1:
        raise ValueError("provide exactly one motor or roller speed input")
    key = speeds.pop()
    speed_input = positive(recipe[key])
    rpm = speed_input
    if key.startswith("motor_"):
        rpm = positive(rpm / positive(recipe["motor_rev_per_roller_rev"]))
    elif "motor_rev_per_roller_rev" in recipe:
        raise ValueError("omit reduction for a roller input")
    basis = "ideal unloaded estimate" if key == "motor_free_rpm" else "command"
    if key in ("surface_speed_mps", "roller_spec_rpm"):
        basis = "roller specification"
    if key == "surface_speed_mps":
        rpm = positive(speed_input * 60 / (math.pi * positive(recipe["diameter_m"])))
    result = dict(basis=basis, roller_rpm=rpm)
    if "diameter_m" in recipe and "assumed_diameter_m" in recipe:
        raise ValueError("choose documented or assumed diameter")
    for diameter in ("diameter_m", "assumed_diameter_m"):
        if diameter in recipe:
            speed = positive(math.pi * positive(recipe[diameter]) * rpm / 60)
            result["rim_m_s" if diameter == "diameter_m" else "hypothetical_rim_m_s"] = speed
    return result


def motion(recipe):
    """Ideal output speed at motor free speed, with optional known travel."""
    unknown = recipe.keys() - {
        "method", "robot", "sources", "documented", "motor_free_rpm",
        "motor_rev_per_output_rev", "diameter_m", "travel_m_per_output_rev",
    }
    if unknown:
        raise ValueError(f"unexpected motion inputs: {sorted(unknown)}")
    rpm = positive(positive(recipe["motor_free_rpm"]) / positive(recipe["motor_rev_per_output_rev"]))
    result = dict(basis="ideal unloaded estimate", output_rpm=rpm, angular_deg_s=positive(rpm * 6))
    if "diameter_m" in recipe:
        if "travel_m_per_output_rev" in recipe:
            raise ValueError("choose diameter or travel per turn")
        travel = math.pi * positive(recipe["diameter_m"])
    elif "travel_m_per_output_rev" in recipe:
        travel = positive(recipe["travel_m_per_output_rev"])
    else:
        return result
    result["linear_m_s"] = positive(travel * rpm / 60)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipe", type=Path)
    parser.add_argument("--log", type=Path, help="uncompressed WPILOG for telemetry")
    args = parser.parse_args()
    try:
        r = json.loads(args.recipe.read_text(encoding="utf-8-sig"))
        if r["method"] == "telemetry":
            if not args.log:
                parser.error("telemetry requires --log")
            output = telemetry(r, args.log)
        else:
            output = {"video": video, "simulate": simulate, "roller": roller, "motion": motion}[r["method"]](r)
        print(json.dumps(dict(inputs=r, result=output), indent=2, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, struct.error, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
