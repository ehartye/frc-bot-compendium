"""Select independent B-reps from line-oriented STEP physical files."""
from array import array
from collections import defaultdict
import math
from pathlib import Path
import re
import tempfile


def refs(entity):
    return [int(x) for x in re.findall(rb"#(\d+)", re.sub(rb"'[^']*'", b"", entity.split(b'=', 1)[1]))]


class Products:
    """Index simple product/definition chains only. Never follow assembly placements."""
    def __init__(self, data):
        if not data.startswith(b"ISO-10303-21;"):
            raise ValueError("expected STEP physical file")
        self.data = data
        self.header = data[:data.index(b"DATA;")+5]
        self.offsets = array("I", [0]) * 1000000
        self.reps = defaultdict(list)
        self.links = defaultdict(list)
        self.names = {}
        definitions = []
        for m in re.finditer(rb"\n[ \t]*#(\d+)\s*=\s*", data):
            i = int(m[1])
            if i > 40000000 or i == 0:
                raise ValueError("unsupported STEP entity ID")
            if i >= len(self.offsets):
                self.offsets.extend(array("I", [0]) * (i+1000000-len(self.offsets)))
            if self.offsets[i]:
                raise ValueError("duplicate STEP entity ID")
            self.offsets[i] = m.start()+1
            pos = m.end()
            if data.startswith(b'PRODUCT', pos) and data[pos+7] != 95:
                name = re.match(rb"PRODUCT\s*\(\s*'((?:[^']|'')*)'", self[i].split(b'=', 1)[1].strip())
                if name:
                    self.names[i] = name[1].decode('ascii', 'replace')
            elif data.startswith(b'SHAPE_DEFINITION_REPRESENTATION', pos):
                definitions.append(i)
            elif data.startswith(b'SHAPE_REPRESENTATION_RELATIONSHIP', pos):
                a, b = refs(self[i])
                self.links[a].append(b)
        for d in definitions:
            shape, rep = refs(self[d])
            current = shape
            for key in (b'PRODUCT_DEFINITION_SHAPE', b'PRODUCT_DEFINITION(', b'PRODUCT_DEFINITION_FORMATION'):
                e = self[current]
                if not re.sub(rb'\s+', b'', e.split(b'=', 1)[1]).startswith(key) or not refs(e):
                    break
                current = refs(e)[0]
            else:
                if current in self.names:
                    self.reps[current].append((d, rep))

    def __getitem__(self, i):
        if i >= len(self.offsets) or not (pos := self.offsets[i]):
            raise ValueError(f"missing reference #{i}")
        return self.data[pos:self.data.index(b';', pos)+1]

    def isolate(self, product):
        candidates = []
        for d, r in self.reps[product]:
            for rep in [r, *self.links.get(r, [])]:
                if b'ADVANCED_BREP_SHAPE_REPRESENTATION' in self[rep]:
                    candidates.append((d, r, rep))
        if len(candidates) != 1:
            raise ValueError(f"expected one B-rep for PRODUCT #{product}")
        d, r, rep = candidates[0]
        found = {d: re.sub(rb'#'+str(r).encode()+rb'(?=\s*\))', b'#'+str(rep).encode(), self[d])}
        pending = refs(found[d])
        while pending:
            k = pending.pop()
            if k not in found:
                found[k] = self[k]
                pending.extend(refs(found[k]))
        return rep, b'\n'.join([self.header, *(found[k] for k in sorted(found)), b'ENDSEC;\nEND-ISO-10303-21;'])


def crest_rings(cylinders):
    """Candidates only. Require a reviewed gear and independent tooth label."""
    groups = defaultdict(list)
    for c in cylinders:
        x, y, _ = c['origin_mm']
        if (c['inner'] or abs(c['axis'][2]) < 1-1e-9 or math.hypot(x, y) > 1e-4
                or c['sweep_rad'] >= math.pi/2):
            continue
        x, y, _ = c['mid_mm']
        groups[round(c['diameter_mm'], 4)].append(math.atan2(y, x))
    result = {}
    for diameter, angles in groups.items():
        angles.sort()
        n = len(angles)
        if n >= 6 and all(abs((b-a) % math.tau - math.tau/n) < 2e-5
                          for a, b in zip(angles, angles[1:] + angles[:1])):
            result[diameter] = n
    return result


def measure(data, density=None):
    from OCP.collections import Sequence_TCollection_AsciiString as Strings
    from OCP.Bnd import Bnd_Box
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.BRepBndLib import BRepBndLib
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.BRepGProp import BRepGProp
    from OCP.GeomAbs import GeomAbs_Cylinder
    from OCP.GProp import GProp_GProps
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPControl import STEPControl_Reader
    from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS

    reader = STEPControl_Reader()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'part.step'
        path.write_bytes(data)
        if reader.ReadFile(str(path)) != IFSelect_RetDone:
            raise ValueError("STEP read failed")
        lengths = Strings()
        reader.FileUnits(lengths, Strings(), Strings())
        if lengths.Length() != 1:
            raise ValueError("expected one explicit length context")
        unit = lengths.Value(1).ToCString()
        if unit.upper() not in {"INCH", "MILLIMETRE", "MILLIMETER", "METRE", "METER", "CENTIMETRE", "CENTIMETER", "MM"}:
            raise ValueError(f"unsupported length unit {unit!r}")
        reader.SetSystemLengthUnit(1.0)
        if reader.TransferRoots() != 1:
            raise ValueError("expected one STEP root")
    shape = reader.OneShape()
    solids = TopExp_Explorer(shape, TopAbs_SOLID)
    if not solids.More():
        raise ValueError("missing solid")
    solid = solids.Current()
    solids.Next()
    if solids.More() or not BRepCheck_Analyzer(solid).IsValid():
        raise ValueError("requires one valid solid")
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(solid, box, False, False)
    bounds = box.CornerMin().Coord() + box.CornerMax().Coord()
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(solid, props, True)
    if not math.isfinite(props.Mass()) or props.Mass() <= 0:
        raise ValueError("invalid closed volume")
    faces = TopExp_Explorer(solid, TopAbs_FACE)
    cylinders = []
    index = 0
    while faces.More():
        face = TopoDS.Face(faces.Current())
        surface = BRepAdaptor_Surface(face)
        if surface.GetType() == GeomAbs_Cylinder:
            cyl = surface.Cylinder()
            cylinders.append(dict(face=index, inner=face.Orientation() == TopAbs_REVERSED,
                                  diameter_mm=cyl.Radius()*2, origin_mm=cyl.Location().Coord(),
                                  axis=cyl.Axis().Direction().Coord(),
                                  mid_mm=surface.Value((surface.FirstUParameter()+surface.LastUParameter())/2,
                                                       (surface.FirstVParameter()+surface.LastVParameter())/2).Coord(),
                                  sweep_rad=surface.LastUParameter()-surface.FirstUParameter()))
        faces.Next()
        index += 1
    row = dict(source_unit=unit, xyz_mm=[b-a for a, b in zip(bounds[:3], bounds[3:])],
               volume_cm3=props.Mass()/1000, cylinders=cylinders,
               periodic_outer_arcs=crest_rings(cylinders))
    if density is not None:
        if not math.isfinite(density) or density <= 0:
            raise ValueError("expected positive density in kg/m3")
        matrix = props.MatrixOfInertia()
        row['uniform_estimate'] = dict(
            density_kg_m3=density, mass_kg=props.Mass()*density*1e-9,
            centroid_mm=props.CentreOfMass().Coord(),
            centroidal_inertia_kg_m2=[
                [matrix.Value(i, j)*density*1e-15 for j in (1, 2, 3)] for i in (1, 2, 3)])
    return row


def step(data, selection, density=None):
    products = Products(data)
    if not selection:
        return products.names
    rows = {}
    for i in selection:
        rep, subset = products.isolate(i)
        rows[i] = dict(name=products.names[i], representation=rep, **measure(subset, density))
    return rows
