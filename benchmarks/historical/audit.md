# Recommendation audit

Each [report](report.json) case includes the practice task, earlier robot IDs, field values and citations. Compare `pieceV32` (previous compatibility ranking) with `piece` (current). We used the same 65 cases, model digest, source pool, labels, exclusive cutoffs, confidence threshold and tolerances. All earlier rankings and scores reproduced. This audit uses the same cases that informed the change.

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
