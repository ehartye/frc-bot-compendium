"""Keep the human-readable search reference aligned with the query vocabulary."""
import unittest

import compendium
import motion


class DimensionReferenceTests(unittest.TestCase):
    def test_readme_fields_and_units(self):
        readme = (compendium.ROOT / "README.md").read_text(encoding="utf-8")
        section = readme.split("## Search dimensions and units\n")[1].split("\n## ")[0]
        for group in compendium.ENGINEERING.values():
            for key in group:
                with self.subTest(key=key):
                    self.assertIn(f"`{key}`", section)
        for shape, names in compendium.DIMENSIONS.items():
            for name in names:
                with self.subTest(shape=shape, name=name):
                    self.assertIn(f"`{name}`", section)
        units = {key: spec[0] for key, spec in motion.PERFORMANCE.items()}
        units.update({"lift-travel": "m", "extension-time": "s", "shot-distance": "m",
                      "launch-speed": "m/s", "launch-angle": "deg"})
        self.assertEqual(set(units), set().union(*motion.FIELDS.values()))
        for key, factors in motion.FACTORS.items():
            with self.subTest(field=key):
                base = key.removesuffix("-min").removesuffix("-max")
                rows = [line.split("|") for line in section.splitlines()
                        if line.startswith("| `") and f"`{key}`" in line.split("|")[1]]
                self.assertEqual(len(rows), 1)
                self.assertIn(f"`{base}`", rows[0][1])
                self.assertEqual(rows[0][2].strip(), units[base])
                self.assertEqual(set(rows[0][3].strip().split(", ")), set(factors))
