"""Private offline mechanism shape search. Distances are leads, never evidence."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import random
import struct
import zipfile

import artifacts
import compendium

HOME = compendium.ROOT / "local/phase8/geometry"
UNITS = {"mm": 1, "cm": 10, "m": 1000, "in": 25.4}
MAX_BYTES = 12_000_000
VIEWS = ((0, 0), (90, 0), (0, 90))
VERSION = "pair-distance-v1"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_asset(path, member=None):
    if member is not None:
        with zipfile.ZipFile(path) as archive:
            matches = [i for i in archive.infolist() if i.filename == member]
            if len(matches) != 1 or matches[0].file_size > MAX_BYTES:
                raise ValueError("missing, ambiguous or oversized ZIP member")
            with archive.open(matches[0]) as stream:
                return stream.read(MAX_BYTES + 1)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("oversized input")
    return path.read_bytes()


def binary_stl(data, units):
    if units not in UNITS:
        raise ValueError("declare STL units explicitly")
    if len(data) < 134 or len(data) != 84 + 50 * struct.unpack_from("<I", data, 80)[0]:
        raise ValueError("expected nonempty binary STL")
    triangles = []
    for row in struct.iter_unpack("<12x9f2x", memoryview(data)[84:]):
        if not all(math.isfinite(x) for x in row):
            raise ValueError("invalid coordinate")
        triangles.append(tuple(tuple(x * UNITS[units] for x in row[i:i+3]) for i in (0, 3, 6)))
    return triangles


def signature(points):
    # Quantiles approximate the distribution without tying axes to a CAD frame.
    rng = random.Random(37)
    left, right = rng.choices(points, k=8192), rng.choices(points, k=8192)
    distances = sorted(map(math.dist, left, right))
    scale = math.fsum(distances) / len(distances)
    if not scale:
        raise ValueError("empty or degenerate shape")
    return [round(d / scale, 6) for d in distances[32::64]]


def geometry(triangles):
    def area2(a, b, c):
        x, y, z = map(lambda i, j: i-j, b, a)
        u, v, w = map(lambda i, j: i-j, c, a)
        return math.hypot(y*w-z*v, z*u-x*w, x*v-y*u)

    rng = random.Random(17)
    weights = [area2(*t) for t in triangles]
    points = []
    for a, b, c in rng.choices(triangles, weights=weights, k=4096):
        u, v = rng.random(), rng.random()
        if u + v > 1:
            u, v = 1-u, 1-v
        points.append(tuple(x + u*(y-x) + v*(z-x) for x, y, z in zip(a, b, c)))
    return signature(points)


def visual(image):
    from PIL import Image
    mask = image.convert("L").point(lambda v: 255 if v >= 128 else 0)
    box = mask.getbbox()
    if not box:
        raise ValueError("missing white foreground")
    mask = mask.crop(box)
    mask.thumbnail((160, 160), Image.Resampling.NEAREST)
    points = [(x, y) for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x, y))]
    if len(points) < 16:
        raise ValueError("insufficient foreground")
    return signature(points)


def render(triangles, view):
    from PIL import Image, ImageDraw
    a, b = map(math.radians, view)

    def project(x, y, z):
        return (x*math.cos(a) - y*math.sin(a),
                (x*math.sin(a) + y*math.cos(a))*math.sin(b) - z*math.cos(b))

    flat = [[project(*p) for p in triangle] for triangle in triangles]
    xs, ys = zip(*(p for t in flat for p in t))
    x0, y0 = min(xs), min(ys)
    size = max(max(xs)-x0, max(ys)-y0)
    if not size:
        raise ValueError("degenerate projection")
    mask = Image.new("L", (164, 164))
    draw = ImageDraw.Draw(mask)
    for triangle in flat:
        draw.polygon([(2+158*(x-x0)/size, 2+158*(y-y0)/size) for x, y in triangle], fill=255)
    return mask


def describe(data, kind, units=None):
    if kind == "mask":
        from PIL import Image
        with Image.open(io.BytesIO(data), formats=["PNG", "JPEG"]) as image:
            if image.width * image.height > 8_000_000:
                raise ValueError("oversized mask")
            return {"visual": [visual(image)]}
    if kind != "stl":
        raise ValueError("expected stl or mask")
    triangles = binary_stl(data, units)
    return {"geometry": [geometry(triangles)],
            "visual": [visual(render(triangles, view)) for view in VIEWS]}


def rank(records, query, channel):
    best = {}
    for row in records:
        if channel not in row:
            continue
        key = row["id"]
        distance, view = min((math.dist(q, vector), i) for i, vector in enumerate(row[channel])
                             for q in query[channel])
        if key not in best or best[key]["distance"] > distance:
            best[key] = dict(id=key, distance=distance, view=view, source=row["source"])
    return sorted(best.values(), key=lambda r: (r["distance"], r["id"]))


def build(ledger, examples):
    records = []
    for line in ledger.read_text(encoding="utf-8-sig").splitlines():
        row = json.loads(line)
        example = examples[row["id"]]
        if example["kind"] != "mechanism" or row["url"] not in example["sources"]:
            raise ValueError("expected a mechanism and a cited source URL")
        if not row["rights_review"].strip() or not row["locator"].strip():
            raise ValueError("document private-use review and exact locator")
        path = (ledger.parent / row["file"]).resolve()
        if not path.is_relative_to(ledger.parent.resolve()) or artifacts.digest(path) != row["sha256"]:
            raise ValueError("external or changed input")
        data = read_asset(path, row.get("member"))
        source = dict(row, asset_sha256=digest(data))
        records.append(dict(id=row["id"], functions=example["functions"], source=source,
                            **describe(data, row["kind"], row.get("units"))))
    if not records:
        raise ValueError("empty ledger")
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build").add_argument("ledger", type=Path)
    search = sub.add_parser("find")
    search.add_argument("file", type=Path)
    search.add_argument("--kind", choices=["stl", "mask"], required=True)
    search.add_argument("--member")
    search.add_argument("--units", choices=UNITS)
    search.add_argument("--visual", action="store_true")
    search.add_argument("--function", choices=compendium.FUNCTIONS)
    args = parser.parse_args()
    target = HOME / "index.json"
    if args.command == "build":
        seasons = compendium.seasons()
        examples = {e["id"]: e for r in compendium.robots().values()
                    for e in compendium.examples(r, seasons[r["season"]])}
        records = build(args.ledger, examples)
        HOME.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(dict(version=VERSION, records=records)), encoding="utf-8")
        print(len(records), "assets indexed")
    else:
        index = json.loads(target.read_bytes())
        if index["version"] != VERSION:
            raise ValueError("rebuild the private index")
        query = describe(read_asset(args.file, args.member), args.kind, args.units)
        channel = "visual" if args.visual or args.kind == "mask" else "geometry"
        candidates = [r for r in index["records"] if not args.function or args.function in r["functions"]]
        matches = rank(candidates, query, channel)
        print(json.dumps(dict(channel=channel, matches=matches[:5])))


if __name__ == "__main__":
    main()
