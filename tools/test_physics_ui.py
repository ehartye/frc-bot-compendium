"""Cross-runtime checks for the static workbench."""
import json
import subprocess
import unittest
from pathlib import Path

import envelopes

ROOT = Path(__file__).resolve().parents[1]


class PhysicsTests(unittest.TestCase):
    def test_examples_and_limits(self):
        cases = [json.loads(path.read_text()) for path in sorted((ROOT / "docs/fit").glob("*.json"))]
        self.assertEqual({c["mechanism"] for c in cases}, envelopes.FIELDS.keys())
        for case in cases.copy():
            edge = json.loads(json.dumps(case))
            edge["model"].update(free_rpm=10, stall_nm=.01)
            if case["mechanism"] == "shooter":
                edge["task"].update(opening_mm=80)
                edge["model"].update(angle_deg=[5, 80], inertia_kg_m2=.000001)
            cases.append(edge)
        script = """
          import {calculate} from './site/physics.mjs';
          import {readFileSync} from 'node:fs';
          console.log(JSON.stringify(JSON.parse(readFileSync(0,'utf8')).map(calculate)));
        """
        raw = subprocess.run(["node", "--input-type=module", "-e", script], cwd=ROOT,
                             input=json.dumps(cases), text=True, capture_output=True, check=True)
        for case, actual in zip(cases, json.loads(raw.stdout), strict=True):
            with self.subTest(mechanism=case["mechanism"]):
                expected = envelopes.envelope(case["mechanism"], case["task"], case["model"])
                self.assertEqual(actual["limitations"], expected["limitations"])
                for a, e in zip(actual["samples"], expected["samples"], strict=True):
                    self.assertEqual(a["inputs"], e["inputs"])
                    self.assertEqual(a["gaps"], e["gaps"])
                    self.assertEqual(a["outputs"].keys(), e["outputs"].keys())
                    for k, v in e["outputs"].items():
                        self.assertAlmostEqual(a["outputs"][k], v, delta=1e-9*max(1, abs(v)))
                self.assertEqual(actual["ranges"].keys(), expected["ranges"].keys())
                for k, bounds in expected["ranges"].items():
                    for i, v in enumerate(bounds):
                        self.assertAlmostEqual(actual["ranges"][k][i], v, delta=1e-9*max(1, abs(v)))


if __name__ == "__main__":
    unittest.main()
