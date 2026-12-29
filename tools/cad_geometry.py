"""Offline measurements from selected STEP solids and static GLB subtrees."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import zipfile


def read_model(path, member=None):
    limit = 1_200_000_000
    if member is None:
        if path.stat().st_size > limit:
            raise ValueError("file too large")
        return path.read_bytes()
    with zipfile.ZipFile(path) as archive:
        matches = [e for e in archive.infolist() if e.filename == member]
        if len(matches) != 1 or matches[0].file_size > limit:
            raise ValueError("need one bounded ZIP member")
        return archive.read(matches[0])


def transform(node):
    import numpy as np
    if 'matrix' in node:
        mat = np.array(node['matrix'], dtype=float).reshape((4, 4), order='F')
        if set(node) & {'rotation', 'translation', 'scale'} or list(mat[3]) != [0, 0, 0, 1]:
            raise ValueError("invalid affine matrix")
        return mat
    x, y, z, w = node.get('rotation', [0, 0, 0, 1])
    if not math.isclose(math.hypot(x, y, z, w), 1, abs_tol=1e-6):
        raise ValueError("invalid quaternion")
    mat = np.eye(4)
    mat[:3, :3] = np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]
    ]) * node.get('scale', [1, 1, 1])
    mat[:3, 3] = node.get('translation', [0, 0, 0])
    return mat


def glb(data):
    """Default scene in metres, with indexed triangle vertices in world space."""
    import numpy as np
    magic, version, size, length, tag = struct.unpack_from('<4sIII4s', data)
    n, binary = struct.unpack_from('<I4s', data, 20 + length)
    if (magic, version, size, tag, binary) != (b'glTF', 2, len(data), b'JSON', b'BIN\0'):
        raise ValueError("expected GLB 2")
    model = json.loads(data[20:20+length])
    buf = memoryview(data)[28+length:]
    if (len(buf) != n or model['asset']['version'] != '2.0' or len(model['buffers']) != 1
            or 'uri' in model['buffers'][0] or model['buffers'][0]['byteLength'] > n
            or model.get('extensionsRequired') or model.get('animations') or model.get('skins')):
        raise ValueError("expected uncompressed, embedded, static GLB")
    buf = buf[:model['buffers'][0]['byteLength']]

    def item(name, index):
        if type(index) is not int or not 0 <= index < len(model[name]):
            raise ValueError(f"invalid {name} reference")
        return model[name][index]

    def array(index, positions):
        a = item('accessors', index)
        view = item('bufferViews', a['bufferView'])
        dtype = {5126: '<f4'} if positions else {5121: 'u1', 5123: '<u2', 5125: '<u4'}
        if (a['type'] != ('VEC3' if positions else 'SCALAR') or a['componentType'] not in dtype
                or view['buffer'] != 0 or 'sparse' in a or a.get('normalized') or view.get('extensions')):
            raise ValueError("unsupported accessor")
        kind = np.dtype(dtype[a['componentType']])
        dim = 3 if positions else 1
        start, off = view.get('byteOffset', 0), a.get('byteOffset', 0)
        stride = view.get('byteStride', dim * kind.itemsize)
        end = start + view['byteLength']
        if min(start, off) < 0 or a['count'] <= 0 or stride < dim * kind.itemsize or end > len(buf):
            raise ValueError("invalid buffer range")
        return np.ndarray((a['count'], dim), kind, buf[start:end], off, (stride, kind.itemsize))

    seen = set()
    rows = {}

    def visit(i, parent, path):
        if i in seen or not 0 <= i < len(model['nodes']):
            raise ValueError("invalid node tree")
        seen.add(i)
        node = model['nodes'][i]
        if node.get('extensions') or 'skin' in node:
            raise ValueError("unsupported node")
        mat = parent @ transform(node)
        bounds = []
        datum = node.get('name', '').casefold() in ('reference cube', 'ref cube', 'origin cube')
        if datum and not node.get('children'):
            return []
        if 'mesh' in node:
            for prim in item('meshes', node['mesh'])['primitives']:
                if prim.get('targets') or prim.get('extensions') or prim.get('mode', 4) != 4:
                    raise ValueError("expected static triangles")
                xyz = array(prim['attributes']['POSITION'], True)
                if 'indices' in prim:
                    xyz = xyz[array(prim['indices'], False).ravel()]
                points = (xyz @ mat[:3, :3].T + mat[:3, 3]) * 1000
                if len(points) % 3 or not np.isfinite(points).all():
                    raise ValueError("invalid triangle coordinates")
                bounds.append((points.min(axis=0), points.max(axis=0)))
        for child in node.get('children', []):
            bounds.extend(visit(child, mat, path+[i]))
        if not bounds:
            return []
        low, high = np.min(bounds, axis=0)[0], np.max(bounds, axis=0)[1]
        name = node.get('name', '')
        rows[i] = dict(name=name, ancestors=path, xyz_mm=(high-low).tolist(),
                       center_mm=((high+low)/2).tolist(), matrix_m=mat.tolist(), **labels(name))
        return [(low, high)]

    for root in item('scenes', model['scene'])['nodes']:
        visit(root, np.eye(4), [])
    if not rows:
        raise ValueError("empty scene")
    return rows


def labels(name):
    """Nominal annotations, deliberately distinct from measured geometry."""
    if not re.search(r'(?i)(gear|pulley|sprocket)', name):
        return {}
    teeth = re.findall(r'(?i)(?<![a-z0-9.])(\d+)\s*T(?:eeth|ooth)?(?![a-z])', name)
    pitch = re.findall(r'(?i)(\d+(?:\.\d+)?)\s*mm[ _-]*(?:pitch|HTD|GT2)', name)
    pitch.extend(re.findall(r'(?i)HTD[ _-]*(\d+(?:\.\d+)?)\s*mm', name))
    out = {}
    if len(teeth) == 1:
        out['label_teeth'] = int(teeth[0])
    if len(pitch) == 1:
        out['label_pitch_mm'] = float(pitch[0])
    return out


def rollers(rows, axis):
    """User identifies parallel, axis-aligned cylindrical envelopes in one scene."""
    if not 1 <= len(rows) <= 2:
        raise ValueError("select one or two roller nodes")
    radial = [i for i in range(3) if i != axis]
    centers, sizes, intervals = [], [], []
    for row in rows:
        xyz, center = row['xyz_mm'], row['center_mm']
        a, b = (xyz[i] for i in radial)
        if min(xyz) <= 0 or not math.isclose(a, b, rel_tol=.005):
            raise ValueError("radial spans disagree")
        sizes.append((a+b)/2)
        centers.append([center[i] for i in radial])
        intervals.append((center[axis]-xyz[axis]/2, center[axis]+xyz[axis]/2))
    out = dict(diameters_mm=sizes)
    if len(rows) == 2:
        if max(i[0] for i in intervals) >= min(i[1] for i in intervals):
            raise ValueError("no axial overlap")
        spacing = math.dist(*centers)
        out.update(spacing_mm=spacing, signed_gap_mm=spacing-sum(sizes)/2)
    return out


def bore_spacing(row, faces):
    a, b = (next(c for c in row['cylinders'] if c['face'] == f) for f in faces)
    if not (a['inner'] and b['inner']) or abs(math.sumprod(a['axis'], b['axis'])) < 1-1e-9:
        raise ValueError("expected two parallel bore axes")
    delta = [x-y for x, y in zip(a['origin_mm'], b['origin_mm'])]
    axial = math.sumprod(delta, a['axis'])
    return math.hypot(*(d-axial*u for d, u in zip(delta, a['axis'])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    parser.add_argument('--member')
    parser.add_argument('--sha256')
    parser.add_argument('--select', type=int, nargs='+', help="node or STEP PRODUCT IDs")
    parser.add_argument('--rollers', choices='xyz', help="GLB roller axis in scene")
    parser.add_argument('--bores', type=int, nargs=2, help="two STEP cylindrical face IDs")
    parser.add_argument('--density', type=float, help='assumed uniform STEP material density in kg/m3')
    args = parser.parse_args()
    if args.density is not None and not args.select:
        parser.error('select a STEP product to estimate mass')
    data = read_model(args.path, args.member)
    digest = hashlib.sha256(data).hexdigest()
    if args.sha256 and args.sha256 != digest:
        parser.error("model hash mismatch")
    result = dict(sha256=digest, member=args.member or args.path.name)
    if data.startswith(b'glTF') and not args.bores and args.density is None:
        rows = glb(data)
        if args.select:
            rows = {i: rows[i] for i in args.select}
        if args.rollers:
            result.update(rollers(list(rows.values()), 'xyz'.index(args.rollers)))
    elif data.startswith(b'ISO-10303-21;') and not args.rollers:
        from cad_step import step
        rows = step(data, args.select, args.density)
        if args.bores:
            if not args.select or len(rows) != 1:
                parser.error("select one part for bore spacing")
            result['spacing_mm'] = bore_spacing(next(iter(rows.values())), args.bores)
    else:
        parser.error("expected GLB 2 or STEP and matching options")
    print(json.dumps(dict(result, rows=rows), allow_nan=False, indent=2))


if __name__ == '__main__':
    main()
