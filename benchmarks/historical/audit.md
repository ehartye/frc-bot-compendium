# Recommendation audit

## Phase 35 evidence and taxonomy

Compare the [prior release](https://github.com/ehartye/frc-bot-compendium/tree/91e4e45/benchmarks/historical) with the [corrected report](report.json). The 65 tasks, thresholds, cited answers, model digest and exclusive robot-season cutoffs stayed fixed. Every search method reran on the updated archive. Earlier accounts can be retrospective. The pilot used the new evidence before a geometry correction.

| Current method across snapshots | First / in five | Conflicting leads | All unknown | Conflict / unknown fields | Brier |
|---|---:|---:|---:|---:|---:|
| Phase 34 | 45 / 58 | 40 | 21 | 57 / 108 | .2340 |
| Locked pilot | 42 / 61 | 33 | 28 | 42 / 124 | .2127 |
| Corrected release | 44 / 61 | 41 | 20 | 57 / 108 | .2125 |

In every snapshot just four first leads matched at least one field without a conflict. Two matched all requested fields on geometry alone. The pilot exchanged seven conflicts for unknowns. Its lower count did not improve fit. The previous leads stayed in the pilot five at positions 2, 2, 2, 2, 2, 4 and 2 for c12, c13, c14, c16, c17, c19 and c36. They finish at 2, 1, 1, 1, 1, 4 and 1 after the correction.

### What changed in the evidence

* [Team 4488’s reveal at 0:41](https://www.youtube.com/watch?v=VpZazV3wP1s&t=41s) documents closing jaws. Its existing playback lift interval is about 1.7 ± 0.2 s. The bin dimensions had only appeared in prose. [FIRST 2015 §2.3.2](https://firstfrc.blob.core.windows.net/frcarchive/2015/2015-game-manual.pdf#page=14) gives 21.9 in diameter and 28.8 in lidded height. Multiplying by 25.4 gives 556.26 and 731.52 mm. The bin label avoids assuming a uniform circular cross section. Material and combined mass stay out of physical fit. This correction changed 20 ordered shortlists and 28 warning briefs after the [review](README.md#three-stage-review).
* A new [Team 971 mechanism](../../data/robots/2019/971.json) links its [suction controls](https://github.com/frc971/971-Robot-Code/blob/fce615bd7ce3134e532799449e22402f45492dcf/y2019/joystick_reader.cc), [vacuum interface](https://github.com/frc971/971-Robot-Code/blob/fce615bd7ce3134e532799449e22402f45492dcf/y2019/wpilib_interface.cc) and an existing account of unreliable cargo pickup. The calibration endpoints document sensor scaling only. The original binder link has previously failed. Grade D marks documentation. No new test or external URL was added.
* Nine existing mechanisms gained cited tags. These include the jaws, 2015 Team 624 rollers, 2014 Teams 27 and 1023 and 2016 Team 1519 pivots, 2023 Team 254 and 2025 Teams 604 and 694 guided lifts, and [2023 Team 1323’s horizontal cascade](https://www.chiefdelphi.com/t/436042/4). The vertical belt loop does not settle stage sequencing. A swinging arm alone cannot establish two driven joints.
* The archive now identifies 32 existing team angle or lift travel figures as reported. Thirteen challenges show earlier team specifications across 30 mechanisms, including climb times. Check limits, axes and observation conditions. A lateral extension, one-sided arc or best time cannot establish loaded vertical travel, total sweep or repeatability. Only observed performance enters historical fit.

### Family coverage and ranking

Across 258 task and job-family combinations, 205 have an eligible earlier example, up from 188. Count each represented family once per task before selecting five. New shortlist hits were c03 and c08 (vacuum) and c14 (jaws), each second. The 2019 suction mechanism cannot establish a cube seal. A bin jaw cannot establish covered cube retention. The c12 lead changed from a roller to jaws, moving the cited family to second. Other first-place hit statuses held.

The earlier arm and climbing jaw gaps remain for c22 and c30. In c39, 39 of 44 guided examples have no specific rigging tag. The three cascade examples remain outside five but accessible through a cited family reference. Continuous ranks second in c18 and cascade third in c21. In the locked three-stage pilot only c39 recovered a correct answer from examples alone to the warning stage. The reviewer changed from guided at 80% to cascade at 45%. The other six final answers missed.

Raw coverage retains overlapping tags. Current novelty and agreement omit a redundant guided tag where rigging is documented. No change to weights or the first-lead conflict check. With identical release evidence, earlier compatibility and current fit have the same cited-family ranks. Only c04 and c56 change first examples. Twelve of 41 conflicts have a lower-conflict candidate, eight within the job. None of those job alternatives preserves even one match. No conflict-free positive alternative exists. Current calibrated estimates missed c31 and c39 among 11 at or above 80%. These exploratory results measure historical family retrieval, separate from reviewer judgment and loaded suitability.

## Phase 34 archive

The remainder describes the [Phase 34 report](https://github.com/ehartye/frc-bot-compendium/blob/91e4e45/benchmarks/historical/report.json) before the new evidence.

Each earlier case includes the practice task, earlier robot IDs, field values and citations. Compare `pieceV32` (previous compatibility ranking) with `piece` (current). We used the same 65 cases, model digest, source pool, labels, exclusive cutoffs, confidence threshold and tolerances. All earlier rankings and scores reproduced. This audit uses the same cases that informed the change.

## Seven confident preliminary misses

In the [earlier review](https://github.com/ehartye/frc-bot-compendium/tree/2e5baec/benchmarks/historical), 19 unaided and 37 assisted selections reached 80% confidence. They included zero and seven misses respectively. Five of the seven had a conflicting first lead. For c30 and c39 every requested value on that lead was unknown. Counts below refer to earlier eligible mechanisms with the cited family tag before selecting five. A missing tag can reflect archive coverage. The cited family is one historical answer.

| Case | Earlier unaided → assisted selection | Cited family and availability | What to test before deciding |
|---|---|---|---|
| c03 | roller 77% → roller 82% | vacuum, absent | A ball gives no cube seal evidence. Compare suction and rollers on offset, corner-first pickups. |
| c14 | roller 74% → roller 84% | jaw, absent | Shape and cover differ. Brake with a loose cover and compare retention by jaws and rollers. |
| c18 | cascade 56% → guided 86% | continuous, 4 examples, rank 2 | Guides constrain motion. Trace the cable and measure each stage under the same offset load. |
| c21 | guided 54% → guided 88% | cascade, 2 examples, rank 3 | Tote guidance says little about annular piece support. Compare staged motion and deflection at extension. |
| c22 | pivot 64% → pivot 80% | articulated, absent | Compare one and two joints by sweeping a loaded mock-up past the lip. Measure minimum clearance. |
| c30 | hook 74% → hook 80% | jaw, absent | Engagement differs from capture. Compare hooks and clamps on a restrained fixture with offset approaches. |
| c39 | cascade 61% → guided 90% | cascade, 3 examples, outside five | Guides alone cannot select rigging. Trace stage motion with an offset cone. The earlier cascade examples conflict on shape. |

Five of seven cited tags were already on the assisted conceptual lists, all except c03 and c30. In the first review, only c39 lost a correct preliminary answer among these seven. All seven assisted selections repeated in the fresh review, with confidence of 81%, 76%, 84%, 86%, 83%, 86% and 85% in table order. Only c14 dropped below the threshold. New confident misses were c13 and c28. A broad family can coexist with the scored subtype. The cited tag is scored exactly even in that case.

## Forty-one conflicting first choices

Shape differed 25 times, diameter 15, material 14, height and length twice each and width once. These 59 field conflicts overlapped on 41 leads. Of those leads, 33 also had unknown fields and 21 matched no requested field. A first lead can be useful for studying a mechanism without being evidence for transfer.

* **c04** changed from the 279.4 mm cube handler to a 307.34 mm tote intake for a 330 ± 25 mm cone. Height now fits. Shape still differs and orientation remains unknown.
* **c56** changed from a 177.8 mm ball to a 254 mm ball for a 241.3 ± 25 mm target. Diameter now fits. Travel remains unknown, so measure the turret sweep.

Across 65 first choices the change reduced conflict fields from 59 to 57 and kept 108 unknown fields. Across 325 shortlist positions both orders had 205 conflicting rows, 292 conflict fields and 562 unknown fields. No case changed its cited-family rank, family count or confidence. Of the current first choices, 40 conflict, 21 have all fields unknown, two have partial matches without conflict (c02 and c56), and two match every requested field (c01 and c34, geometry only).

**Alternative check.** Among those 40 conflicts, none had an earlier option matching a requested field without a conflict. Seven had lower conflict counts inside the job vocabulary, all without a single matching field. Six more had a lower count only outside that vocabulary. In c40 some non-lifts match material but provide no lift evidence. The other 27 had no lower count. Counts use one selected piece per eligible mechanism, before truncation. The benchmark keeps broad function matches including rows with no comparable values. Live design fit requires a positive match.

The following table shows the original first lead, conflicting fields, unknown fields and the current result. **Fewer** counts alternatives with fewer conflicts than the current first lead across the full function pool and, after the slash, within the job families. **Rank** is the cited family's current position within five. A dash means none. Use the case ID in [Historical benchmark](https://ehartye.github.io/frc-bot-compendium/workbench/historical/) to inspect sources. Recheck mismatched geometry at the tightest clearance, compare new and worn surfaces for material differences, and measure missing motion under representative load.

| Case | Earlier first lead | Conflicts | Unknowns | Current conflicts | Fewer | Rank |
|---|---|---|---|---|---|---|
| c03 | 2016-133/boulder-intake | shape | length | shape | 0 / 0 | – |
| c04 | 2018-6579/cube-handler | height, shape | orientation | shape | 0 / 0 | 3 |
| c05 | 2020-1678/ground-intake | shape | inner_diameter, outer_diameter, thickness | shape | 0 / 0 | 1 |
| c07 | 2014-33/roller-assembly | shape | length, outer_diameter | shape | 0 / 0 | 1 |
| c08 | 2022-118/intake | diameter | – | diameter | 0 / 0 | – |
| c09 | 2020-1678/ground-intake | diameter | – | diameter | 0 / 0 | 1 |
| c10 | 2022-1577/shooter | diameter | material | diameter | 0 / 0 | 1 |
| c11 | 2014-27/ball-intake | diameter, material | – | diameter, material | 0 / 0 | 1 |
| c12 | 2014-1678/two-sided-intake | material, shape | outer_diameter, thickness | material, shape | 0 / 0 | 1 |
| c13 | 2016-118/front-roller | material, shape | outer_diameter, thickness | material, shape | 0 / 0 | 2 |
| c14 | 2017-254/fuel-intake | material, shape | height, length, width | material, shape | 0 / 0 | – |
| c15 | 2014-1678/two-sided-intake | material, shape | height, length, width | material, shape | 0 / 0 | 1 |
| c16 | 2015-971/tote-guides | height, length, material, width | – | height, length, material, width | 20 / 19 | 1 |
| c17 | 2014-1678/two-sided-intake | material, shape | height, length, width | material, shape | 0 / 0 | 1 |
| c18 | 2019-1678/elevator-and-wrist | diameter | lift_m | diameter | 22 / 14 | 2 |
| c19 | 2018-1678/cube-intake | material, shape | inner_diameter, outer_diameter, thickness | material, shape | 0 / 0 | 1 |
| c20 | 2014-1678/two-sided-intake | diameter, material | – | diameter, material | 0 / 0 | 1 |
| c21 | 2015-1519/tote-elevator | material, shape | inner_diameter, lift_m, outer_diameter, thickness | material, shape | 1 / 1 | 3 |
| c22 | 2016-1241/front-arm | diameter, material | travel_deg | diameter, material | 1 / 0 | – |
| c25 | 2016-971/intake | diameter | – | diameter | 0 / 0 | 1 |
| c26 | 2016-179/front-roller-assembly | diameter | – | diameter | 0 / 0 | 1 |
| c27 | 2016-254/shooter | diameter | cycle_s | diameter | 0 / 0 | 1 |
| c28 | 2016-254/shooter | diameter | cycle_s | diameter | 0 / 0 | 1 |
| c35 | 2022-2056/intake | shape | length | shape | 0 / 0 | 1 |
| c36 | 2022-118/intake | shape | length | shape | 0 / 0 | 1 |
| c37 | 2019-254/elevator-and-arm | shape | length, travel_deg | shape | 11 / 0 | 1 |
| c38 | 2017-254/gear-manipulator | shape | height, orientation, travel_deg | shape | 11 / 0 | 1 |
| c40 | 2019-33/scoring-elevator | material, shape | inner_diameter, lift_m, outer_diameter, thickness | material, shape | 93 / 23 | 1 |
| c41 | 2021-1574/intake | shape | inner_diameter, outer_diameter, thickness, travel_deg | shape | 16 / 0 | 2 |
| c42 | 2022-176/shooter | shape | cycle_s, inner_diameter, material, outer_diameter, thickness | shape | 0 / 0 | 1 |
| c43 | 2021-1574/shooter | shape | cycle_s, inner_diameter, outer_diameter, thickness | shape | 0 / 0 | 1 |
| c46 | 2014-1678/two-sided-intake | shape | length, outer_diameter | shape | 0 / 0 | 2 |
| c47 | 2023-1577/floor-intake | shape | length, outer_diameter | shape | 0 / 0 | 1 |
| c48 | 2016-254/turret | diameter | travel_deg | diameter | 22 / 4 | 4 |
| c51 | 2014-27/ball-intake | diameter, material | – | diameter, material | 0 / 0 | 1 |
| c53 | 2016-1241/front-arm | material, shape | height, length, travel_deg, width | material, shape | 1 / 0 | 1 |
| c56 | 2020-4414/turret | diameter | travel_deg | – | 0 / 0 | 1 |
| c58 | 2018-2590/cube-lift | length, shape | lift_m | length, shape | 71 / 17 | 1 |
| c59 | 2016-254/turret | shape | inner_diameter, outer_diameter, thickness, travel_deg | shape | 16 / 0 | 1 |
| c62 | 2021-1574/shooter | diameter | travel_deg | diameter | 32 / 1 | 1 |
| c64 | 2022-2056/intake | shape | height, orientation | shape | 0 / 0 | 1 |
