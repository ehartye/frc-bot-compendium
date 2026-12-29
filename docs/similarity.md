# Private shape search pilot

Start with [motion requirements](motion.md) or text. Use shape to inspect nearby forms. Neither distance nor a plausible outline changes evidence grades.

## Run locally

Use Python 3.14+ with Pillow (tested with 13.0.0). Only this experiment requires Pillow. Reproduce the controlled benchmark without downloads or private files using `python tools/compare_shapes.py`.

For a private index, place reviewed binary STLs, PNG or JPEG masks, or their ZIP archives beside a UTF-8 JSON Lines ledger under ignored `local/phase8/geometry/`. Each row names an existing mechanism and one of its exact cited URLs. Supply your own reviewed inputs and replace the example digest and locator. A review string records a human decision. The tool cannot grant permissions.

```jsonl
{"id":"2023-2056/swerve-module-covers","url":"https://www.chiefdelphi.com/t/437553/12","file":"covers.zip","sha256":"replace with lowercase archive SHA-256","member":"cover.stl","kind":"stl","units":"mm","locator":"record actual archive URL, part, revision and unit basis","rights_review":"record verified use and restrictions"}
```

Use `kind` of `mask` for a white foreground on black, with a frame timestamp or viewpoint in `locator`. Omit `member` for a direct file. Retain original source URL, attribution and version digest as extra fields for derived exports. Do not include credentials. The index preserves the ledger and the decoded member digest privately.

```sh
python tools/similarity.py build local/phase8/geometry/inputs.jsonl
python tools/similarity.py find local/phase8/geometry/query.stl --kind stl --units mm
python tools/similarity.py find local/phase8/geometry/query.png --kind mask --function acquire
```

The build replaces one disposable index. Rebuild after input, permissions or catalog changes. ZIP queries need `--member` with the exact name. Only reviewed archives are appropriate. Members are read in memory, never extracted or executed. Files or selected members are limited to 12 MB and images to 8 megapixels. For STEP assemblies isolate a reviewed component in a trusted CAD application, verify its source product ID, validity and units, and export binary STL. Keep the original digest, exporter revision and tessellation settings. An isolated part cannot represent the whole assembly.

STL requires explicit mm, cm, m or in. Geometry uses 4,096 area-weighted surface samples. Each channel takes 128 quantiles from 8,192 random point-pair distances normalized by their mean. Seeds are fixed. This suppresses scale, rotation and translation. Different triangulations, masks and projections still change the sample. Visual search compares foreground pixels against masks and three orthographic projections. Use `--visual` on an STL to compare projections. Lower Euclidean distance ranks first, with one best result per mechanism. View indices 0, 1 and 2 correspond to front, side and top for CAD, and 0 to an input mask. `--function` filters by the parent mechanism's known job. Exact copies can self-match in ordinary queries.

## What the pilot established

The benchmark builds original simplified cylinder arrangements for 18 cited roller concepts across ten teams. Only the roller idea and selected facts come from the records. Assumed widths, spacing, counts and alignments make these synthetic sketches unsuitable for fabrication. Their rendered silhouettes are synthetic too. Each query withholds its team across seasons and excludes identical geometry vectors from other teams (zero observed). Shared design families and nearly identical outlines can still leak similarity.

Relevance means the same first catalog function among acquire, transfer and deliver. Each query has five relevant peers. Precision at five counts unfilled slots as misses. The baseline queries the existing BM25 index by mechanism name and retains only eligible gallery IDs. Names can reveal function, an advantage unavailable to visual queries. The shape rankers use no labels. The two oblique query viewpoints never enter the gallery.

| Query | Mean precision at five |
|---|---:|
| BM25 name | 73.3% |
| CAD geometry | 43.3% |
| Silhouette at 30°, 25° | 34.4% |
| Silhouette at 65°, 40° | 38.9% |

One local run took 0.49 s to build 99,461 bytes of descriptors and citations, then 0.68 s to evaluate, excluding text indexing. Timings and citation sizes vary. The 2022-254 dual intake retrieved the 2026-6800 indexer third by shape. Similar cylinders transfer pieces as well as collect them.

A separate private smoke test indexed nine isolated Team 118 STEP parts exported as STLs, two Team 2056 covers and one manually traced intake. A second team's intake outline ranked a spring mount and covers ahead of the intake. Restricting to acquisition placed the intake first among two candidates. This tiny sample cannot estimate real-world accuracy. No team models, masks or index are distributed. Keep text as default. Expansion requires a rights review and reproducible improvement on independently labelled, held-out real assets.
