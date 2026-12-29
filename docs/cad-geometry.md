# CAD measurements and replay

Use a measured part as a design reference. A robot's evidence grade describes the existing mechanism record. Every new CAD fact has basis `inference` and its own model, frame, locator and limitations. Verify the robot revision and installed pose separately.

## Reproduce two measurements

Python 3.14 or newer runs the catalogue. Only local extraction and native fixture tests need these optional packages. These versions were exercised with Python 3.14 on Windows.

```sh
python -m pip install numpy==2.6.0 cadquery-ocp-novtk==8.0.1.2.0
python -B -m unittest discover -s tools -p test_cad_geometry.py
```

1. Save [971's 2019 championship STEP file](https://drive.google.com/file/d/15uidvXHQ3VIanO0loUZjGLo0wPPWoyRn/view) from the [team archive](https://www.spartanrobotics.org/cad) as `local/971.step`.
2. Save the raw [6328 Presto visualization mesh](https://github.com/Mechanical-Advantage/RobotCode2024Public/blob/45144b3daefaca93a54de1d5c5e163c29d9ad378/ascope_assets/Robot_Presto/model_0.glb) as `local/presto.glb`.
3. Run these commands from the repository root. The tools work offline. Keep models and any raw output in ignored storage.

```sh
python -B tools/cad_geometry.py local/971.step --sha256 d482655c97e944b3a3ddbf65bba12d73141c1dd00c6fae45e99cc042d786ac79 --select 670067 --bores 0 1
python -B tools/cad_geometry.py local/presto.glb --sha256 b54dcb85ae32e44d46e988e4a2be4f7782d28a454ba22d079b97837c8a2b22d0 --select 230 314 --rollers x
python -B tools/cad_replay.py local/971.step local/presto.glb
```

The four-bar link spans 292.1 × 38.1 × 6.35 mm. The two 12.7 mm bores are parallel to local Z. Their centers projected onto XY are (254, 0) and (0, 0) mm. **254 mm** is the effective pivot distance. Both link length and pivot spacing index this one observation.

The shooter wheel nodes each span about 76.2 mm across Y and Z. The projected center distance in YZ is 114.3 mm. Subtracting both modeled radii leaves a **38.1 mm envelope gap**. That result assumes aligned circular envelopes and the file's pose. Compliance, compression, surrounding interference and part tolerances are unknown.

## Repeat against a different model

- Omit `--select` to list STEP product IDs or GLB scene nodes with names, ancestors, bounds and transforms. Select one or more numeric IDs after confirming the mechanism, season, revision, units and role of each part. Inspect the result before assigning a search metric. A CAD product can represent stock, a simplified body, an alternate configuration or a part that never reached competition.
- Supply a ZIP as the input path and `--member "exact/path/in/archive"` to read a single member in memory. For example, [118's 2022 release](https://www.118robonauts.org/_files/archives/209e0c_69c363af81614cc58d96d0406c72146d.zip?dn=00_top_robot_2022_asm.zip) uses `--member 00_top_robot_2022_asm.stp --select 3933732` for its 230-tooth turret gear. SHA-256 always covers the uncompressed model. Leave memory for the full file, entity offsets and native translation. Files over 1.2 GB are rejected.
- For STEP, inspect the zero-based face numbers shown by the pinned Open Cascade reader. Review cylindrical sweep, orientation and center before selecting a bore pair. A fillet, counterbore or pocket can share a cylinder's diameter. For mesh rollers, supply one axis-aligned part or two overlapping axial intervals and their common scene axis. Check visually or against the component description that the two radial spans represent the actual outside surface. Agreement within 0.5% is only a screening test. A negative signed gap means model overlap.
- Add `--density 2700` to a selected STEP product only for an explicit uniform-density scenario in kg/m³. This example input is hypothetical. Output includes mass in kg, centroid in mm and the centroidal tensor in product axes in kg·m². The conversion from unit-density mm⁵ uses the factor 10⁻¹⁵. Validate composition and voids independently. Printed infill, mixed materials, unmodeled fasteners and simplified internals can change these results substantially.
- The robot JSON files are the replay manifest. `tools/cad_replay.py` accepts multiple model files or ZIPs, matches decoded bytes by hash, re-extracts the reviewed selections and fails on unmatched files or different rounded values. Add `--all` to require every published digest. If a repository ZIP uses a different root folder, supply the exact raw GLB instead. The cited commit and path identify that file. Replay verifies numerical reproducibility. Semantic mapping remains a review step.

## Method and evidence limits

**STEP.** The reader indexes line-oriented ISO 10303-21 product definitions and isolates one advanced B-rep by its representation graph. Open Cascade converts the file length context to millimeters, checks a single valid solid, computes axis-aligned bounds and integrates closed volume in cm³. Assembly placements are excluded. The charted X, Y and Z spans follow product axes. Cylindrical face radii yield component OD and bore. Only identified contact surfaces use the roller-diameter metric. A bare tube dimension can omit coverings. Six Team 118 tooth labels were corroborated by equally spaced outer cylindrical crest arcs around the product's Z axis. Periodic features elsewhere need independent identification. Public STEP values are rounded to three decimal places for replay.

**GLB.** The reader traverses the static glTF 2 default scene, composes parent and child matrices or translation, quaternion rotation and scale, and transforms referenced triangle vertices from meters to millimeters. Named leaf datums `Reference Cube`, `Ref Cube` and `Origin Cube` are excluded case-insensitively. Review other construction objects and the contributors to each extreme. Some chassis bounds include bumpers as indicated in the facts. Values rounded to 0.1 mm describe visualization geometry in each file's own pose. No AdvantageScope animation, external robot transform or cross-file placement is applied. Pulley tooth and pitch annotations are nominal component labels. Pitch is taken from explicit millimeter pitch notation, independent of belt width. No pitch-circle measurement is claimed.

**Coverage.** The Phase 19 review screened 238 CAD asset references, existing cached releases and team code archives. It examined 15 STEP files and 38 GLBs. The published subset links 64 STEP solids from 12 files and 30 mesh subtree bounds plus selected component features from 17 GLBs. The 18 robots contribute 484 distinct facts and 490 metric references across 60 mechanisms. Six link facts each have two search tags. Geometry did not change evidence grades. No material assumptions, mass, inertia, elevator stroke or measured competition performance were published.

The 2974 Pigeon mount failed the single valid solid check. The 2056 strain-relief release spans ambiguous season attribution, and the 118 X44 adapter was excluded from final-robot measurements. Unitless STL covers, Parasolid and native design archives, authenticated exports, compressed or animated scenes and unsupported STEP representation graphs remain outside this workflow. A public document link alone supplies no measurements. The tools read model data without running scripts or macros. Process only reviewed inputs in an isolated environment. Keep raw models, rights notes, caches and intermediate geometry private.
