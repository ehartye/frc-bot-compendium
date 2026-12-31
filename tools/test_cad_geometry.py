"""Analytic fixtures for the offline CAD tools. Native dependencies optional."""
from importlib.util import find_spec
import json
import math
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile

import cad_geometry as cad
import cad_replay
import cad_step


def triangle(datum=None):
    # The fourth vertex is deliberately unused. 90 degree rotation about Z,
    # translation on the parent, column-major translation on the child.
    model = dict(
        asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])],
        nodes=[dict(translation=[2, 3, 0], rotation=[0, 0, 2**-.5, 2**-.5],
                    scale=[2, 1, 1], children=[1]),
               dict(matrix=[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 1], mesh=0)],
        meshes=[dict(primitives=[dict(attributes=dict(POSITION=0), indices=1)])],
        accessors=[dict(componentType=5126, type="VEC3", bufferView=0, count=4),
                   dict(componentType=5121, type="SCALAR", bufferView=1, count=3)],
        bufferViews=[dict(buffer=0, byteLength=48), dict(buffer=0, byteOffset=48, byteLength=3)],
        buffers=[dict(byteLength=51)])
    if datum:
        model['nodes'][0]['children'].append(2)
        model['nodes'].append(dict(mesh=0, name=datum, translation=[100, 0, 0]))
    js = json.dumps(model).encode()
    js += b' '*(-len(js) % 4)
    data = struct.pack('<12f4B', 0, 0, 0, 1, 0, 0, 0, .5, .1, 99, 99, 99, 0, 1, 2, 0)
    return (struct.pack('<4sIII4s', b'glTF', 2, 28+len(js)+len(data), len(js), b'JSON') +
            js + struct.pack('<I4s', len(data), b'BIN\0') + data)


class GeometryTests(unittest.TestCase):
    def test_replay_gear_train(self):
        rows = {i: dict(name="gear", periodic_outer_arcs={50: teeth}, cylinders=[])
                for i, teeth in enumerate((16, 43, 18, 43))}
        locator = "#0 16T to #1 43T, #2 18T to #3 43T"
        self.assertAlmostEqual(cad_replay.reduction(locator, rows), 43**2/(16*18))
        for invalid in (locator + "?", locator.replace("16T", "15T")):
            with self.assertRaises(ValueError):
                cad_replay.reduction(invalid, rows)

    @unittest.skipUnless(find_spec('numpy'), 'optional GLB reader')
    def test_scene(self):
        data = triangle()
        rows = cad.glb(data)
        for row in rows.values():
            for a, b in zip(row['xyz_mm'], [500, 2000, 100]):
                self.assertAlmostEqual(a, b, places=4)
            self.assertAlmostEqual(row['center_mm'][1], 6000)
        for datum in ('Reference Cube', 'Origin Cube', 'ref cube'):
            self.assertEqual(cad.glb(triangle(datum)), rows)
        self.assertIn(2, cad.glb(triangle('Cube intake')))
        for bad in (data[:-1], data.replace(b'"children": [1]', b'"children": [0]'),
                    data.replace(b'5126', b'5124')):
            with self.assertRaises(ValueError):
                cad.glb(bad)

    @unittest.skipUnless(find_spec('OCP'), 'optional STEP reader')
    def test_inch_solid(self):
        from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
        from OCP.gp import gp_Pnt
        from OCP.Interface import Interface_Static
        from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
        writer = STEPControl_Writer()
        previous = Interface_Static.CVal_s('write.step.unit')
        with tempfile.TemporaryDirectory() as tmp:
            try:
                Interface_Static.SetCVal_s('write.step.unit', 'INCH')
                path = Path(tmp)/'box.stp'
                writer.Transfer(BRepPrimAPI_MakeBox(gp_Pnt(100, 0, 0), 25.4, 20, 10).Shape(),
                                STEPControl_AsIs)
                writer.Write(str(path))
                data = path.read_bytes()
            finally:
                Interface_Static.SetCVal_s('write.step.unit', previous)
        self.assertIn(b'INCH', data.upper())
        products = cad_step.step(data, None)
        key, = products
        row = cad_step.step(data, [key], density=1000)[key]
        self.assertAlmostEqual(row['xyz_mm'][0], 25.4, places=5)
        self.assertAlmostEqual(row['volume_cm3'], 5.08)
        estimate = row['uniform_estimate']
        self.assertAlmostEqual(estimate['mass_kg'], .00508)
        self.assertAlmostEqual(estimate['centroid_mm'][0], 112.7)
        self.assertAlmostEqual(estimate['centroidal_inertia_kg_m2'][0][0],
                               .00508*(.02**2+.01**2)/12, places=13)

    def test_rollers(self):
        a = dict(xyz_mm=[10, 20, 20], center_mm=[5, 0, 0])
        b = dict(xyz_mm=[10, 24, 24], center_mm=[6, 15, 20])
        result = cad.rollers([a, b], 0)
        self.assertEqual(result['spacing_mm'], 25)
        self.assertEqual(result['signed_gap_mm'], 3)
        with self.assertRaises(ValueError):
            cad.rollers([a, b], 1)
        with self.assertRaises(ValueError):
            cad.rollers([a, dict(b, center_mm=[15, 15, 20])], 0)

    def test_parallel_bores(self):
        a = dict(face=1, inner=True, axis=[0, 1, 0], origin_mm=[0, 0, 0])
        b = dict(a, face=2, axis=[0, -1, 0], origin_mm=[3, 7, 4])
        row = dict(cylinders=[a, b])
        self.assertEqual(cad.bore_spacing(row, [1, 2]), 5)
        b['axis'] = [1, 0, 0]
        with self.assertRaises(ValueError):
            cad.bore_spacing(row, [1, 2])

    def test_periodic_crests_and_labels(self):
        arcs = [dict(inner=False, axis=[0, 0, 1], origin_mm=[0, 0, 1],
                     mid_mm=[10*math.cos(i*math.pi/6), 10*math.sin(i*math.pi/6), 1],
                     sweep_rad=.1, diameter_mm=20) for i in range(12)]
        self.assertEqual(cad_step.crest_rings(arcs), {20: 12})
        self.assertFalse(cad_step.crest_rings(arcs[1:]))
        self.assertEqual(cad.labels('12T 9mm Wide 5mm HTD Pulley'),
                         dict(label_teeth=12, label_pitch_mm=5))
        self.assertFalse(cad.labels('12T 36T compound gear'))
        self.assertFalse(cad.labels('12T shaft'))

    def test_no_implicit_units_or_member_extraction(self):
        with self.assertRaises(ValueError):
            cad_step.step(b'solid unitless', None)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'study.zip'
            with zipfile.ZipFile(path, 'w') as z:
                z.writestr('../test.glb', triangle())
            self.assertEqual(cad.read_model(path, '../test.glb'), triangle())
            self.assertEqual(list(path.parent.iterdir()), [path])
            with self.assertRaises(ValueError):
                cad.read_model(path, 'test.glb')

    def test_replay_locators(self):
        for facts in cad_replay.reviewed().values():
            for _, fact in facts:
                self.assertGreaterEqual(cad_replay.identify(fact['cad']['locator']), 0)
