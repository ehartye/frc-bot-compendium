"""Replay reviewed CAD measurements by file digest, without fetching sources."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import zipfile

from cad_geometry import bore_spacing, glb, labels, read_model, rollers
from cad_step import step


def reviewed():
    by_digest = defaultdict(list)
    for path in sorted((Path(__file__).resolve().parents[1]/'data/robots').glob('*/*.json')):
        robot = json.loads(path.read_bytes())
        for fn in robot['functions']:
            for tag in fn.get('engineering', {}).get('metrics', []):
                if tag['id'].startswith('cad-'):
                    fact = fn['facts'][tag['fact']]
                    by_digest[fact['cad']['sha256']].append((tag['id'][4:], fact))
    return by_digest


def identify(locator):
    if locator.startswith("#"):
        return gear_pairs(locator)[0][0]
    m = re.match(r'(?:PRODUCT #|node )(\d+) ', locator)
    if not m:
        raise ValueError(f"unknown CAD locator {locator}")
    return int(m[1])


def scalar(key, locator, rows):
    i = identify(locator)
    row = rows[i]
    solid = 'representation' in row
    expected = (f"PRODUCT #{i} {row['name']}, B-rep #{row['representation']}" if solid
                else f"node {i} {row['name']}")
    if not locator.startswith(expected):
        raise ValueError(f"wrong component for {locator}")
    if key in ('x', 'y', 'z'):
        return row['xyz_mm']['xyz'.index(key)]
    if key == 'volume':
        return row['volume_cm3']
    if key in ('teeth', 'pitch'):
        value = labels(row['name'])['label_teeth' if key == 'teeth' else 'label_pitch_mm']
        if solid and key == 'teeth' and value not in row['periodic_outer_arcs'].values():
            raise ValueError(f"crest count does not confirm {locator}")
        return value
    if solid:
        if key in ('pivot-spacing', 'link-length'):
            m = re.search(r', faces (\d+) and (\d+)$', locator)
            return bore_spacing(row, list(map(int, m.groups())))
        if key not in ('diameter', 'roller-diameter', 'bore', 'wheel-diameter'):
            raise ValueError(key)
        face = int(re.search(r', face (\d+)$', locator)[1])
        cylinder = next(c for c in row['cylinders'] if c['face'] == face)
        if cylinder['inner'] != (key == 'bore'):
            raise ValueError(f"unexpected face orientation {locator}")
        return cylinder['diameter_mm']
    axis = 'xyz'.index(re.search(r', axis ([xyz])$', locator)[1])
    if key in ('spacing', 'gap'):
        j = int(re.search(r' and node (\d+) ', locator)[1])
        if f" and node {j} {rows[j]['name']}, axis " not in locator:
            raise ValueError(f"wrong second component for {locator}")
        return rollers([row, rows[j]], axis)['spacing_mm' if key == 'spacing' else 'signed_gap_mm']
    if key not in ('diameter', 'roller-diameter', 'wheel-diameter'):
        raise ValueError(key)
    return rollers([row], axis)['diameters_mm'][0]


def gear_pairs(locator):
    """Reviewed STEP products in mesh order. Adjacent stages share a shaft."""
    token = r"#(\d+) (\d+)T"
    pair = token + " to " + token
    if not re.fullmatch(pair + "(?:, " + pair + ")*", locator):
        raise ValueError(f"invalid gear train {locator}")
    return [(int(a), int(n), int(b), int(m)) for a, n, b, m in re.findall(pair, locator)]


def check_teeth(row, count):
    """Confirm reviewed spur crests or the two root fillets per bevel tooth."""
    if count in row["periodic_outer_arcs"].values():
        return
    if row["name"].startswith("BEVEL_GEAR__"):
        # These two inch-model bevel solids have Y shafts and inclined root fillets.
        faces = [c for c in row["cylinders"] if c["inner"] and 0.9 < c["diameter_mm"] < 1.2
                 and 0.3 < abs(c["axis"][1]) < 0.99]
        if count > 0 and len(faces) == 2 * count:
            return
    else:
        # Some spur solids use local X for the shaft. Check one crest per tooth.
        crests = [c for c in row["cylinders"] if not c["inner"] and abs(c["axis"][0]) > .999999
                  and math.hypot(*c["origin_mm"][1:]) < .005]
        if crests:
            diameter = max(c["diameter_mm"] for c in crests)
            arcs = sorted((math.atan2(*c["mid_mm"][1:]), c["sweep_rad"]) for c in crests
                          if abs(c["diameter_mm"] - diameter) < .001)
            # A STEP seam at zero can divide a single crest into two half arcs.
            if len(arcs) == count + 1:
                for i, ((a, u), (b, v)) in enumerate(zip(arcs, arcs[1:])):
                    if abs(a + u/2) < 1e-6 and abs(b - v/2) < 1e-6:
                        arcs[i:i+2] = [((v-u)/2, u+v)]
                        break
            angles = [angle for angle, sweep in arcs]
            if len(angles) == count >= 6 and all(
                    abs((b - a) % math.tau - math.tau/count) < 5e-5
                    for a, b in zip(angles, angles[1:] + angles[:1])):
                return
    raise ValueError(f"cannot confirm {count} teeth on {row['name']}")


def reduction(locator, rows):
    ratio = 1
    for driver, n, driven, m in gear_pairs(locator):
        check_teeth(rows[driver], n)
        check_teeth(rows[driven], m)
        ratio *= m / n
    return ratio


def verify(data, facts):
    ids = set()
    for key, fact in facts:
        locator = fact['cad']['locator']
        if key == "reduction":
            for a, _, b, _ in gear_pairs(locator):
                ids.update((a, b))
        else:
            ids.add(identify(locator))
    mesh = data.startswith(b'glTF')
    rows = glb(data) if mesh else step(data, sorted(ids))
    for key, fact in facts:
        locator = fact['cad']['locator']
        value = reduction(locator, rows) if key == "reduction" else scalar(key, locator, rows)
        actual = round(value, 1 if mesh else 3)
        if actual != fact['value']:
            raise ValueError(f"{locator} {key}: expected {fact['value']}, got {actual}")


def models(path, members):
    if not zipfile.is_zipfile(path):
        yield read_model(path)
        return
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if name in members:
                yield read_model(path, name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', type=Path, nargs='+')
    parser.add_argument('--all', action='store_true', help="require every published model")
    args = parser.parse_args()
    cases = reviewed()
    members = {f['cad']['member'] for facts in cases.values() for _, f in facts}
    seen = set()
    for path in args.paths:
        matched = False
        for data in models(path, members):
            matched = True
            digest = hashlib.sha256(data).hexdigest()
            if digest not in cases:
                parser.error(f"unrecognized model digest {digest}")
            if digest not in seen:
                verify(data, cases[digest])
                seen.add(digest)
                print(digest, len(cases[digest]), "metric references verified", flush=True)
            del data
        if not matched:
            parser.error(f"no reviewed members in {path}")
    if args.all and seen != cases.keys():
        parser.error(f"{len(cases)-len(seen)} models missing")
    print(len(seen), 'models verified')


if __name__ == '__main__':
    main()
