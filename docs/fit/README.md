# Candidate envelopes and task similarity

Start with the [request fields](../../README.md#compare-a-task-and-size-a-candidate). For each [shooter](shooter.json), [intake](intake.json), [arm](arm.json), [elevator](elevator.json), [climber](climber.json), [drive](drive.json) or [turret](turret.json) example, run `python -B tools/discovery.py fit --json < docs/fit/NAME.json` from the repository root. Replace NAME with the mechanism. Reports echo the input. Keep candidate assumptions and reports private.

## Filter value evidence

Pass a request like this to `python -B tools/discovery.py fit --json` on standard input.

```json
{"schema":"design-fit/v1","mechanism":"intake","before":2026,
 "task":{"shape":"torus"},"evidence":"observed","evidence_metrics":["playback-feed-time"]}
```

This asks for an intake handling a ring with a timed feed on the same mechanism. Inspect `matches[].value_evidence` for facts and citations. A feed time alone cannot establish pickup speed. With just [`evidence`](../../README.md#filter-individual-values), any qualifying Workbench measurement on the mechanism suffices. Add `evidence_metrics` to require every listed metric. Use distinct base IDs, such as `shot-distance` for an interval. Multiple CAD spans require the same archive, member, locator and frame. Omit both fields for the original search.

The score still compares the task. Each mapped performance field uses only qualifying samples, even when it is outside the list. Missing fields earn zero. Piece properties, season context and model calculations keep their original meaning. Zero matches leave the envelope available. The filter alone never guarantees a task match or simultaneous performance.

## Read a result

The shooter and intake examples explore one synthetic task before 2026. They ask about a 152.4 mm sphere of 0.3 kg, a 3 m/s approach, 4 m range, 2 m rise and 3 shots/s. The launch comparison puts [2022 team 1678](../../data/robots/2022/1678.json) first with one known conflict. Set `limit` to 20 to inspect [2022 team 27](../../data/robots/2022/27.json) with two. Five of seven fields can be compared. Its spherical cargo matches shape. [Season specifications](../../data/seasons/2022.json) give 241.3 mm diameter and approximately 0.27 kg. The diameter is outside the 30 mm tolerance. The reported 0.3048–4.8768 m interval covers 4 m, while the reported 2/s is outside the 0.3/s tolerance. Neither release-relative rise nor approach speed is established. The score is about 0.355.

[2022 team 5172](../../data/robots/2022/5172.json) is an intake lead with just the three piece properties. Prototype with the real piece and vary approach, gap and load. The example's 155 mm gap gives no interference. The arm example provides only one pose, even when a historical arm reports the requested travel.

## How records rank

1. The provider reads the existing season and robot JSON directly. It screens grade and year before scoring. Intake uses acquire functions, climber uses endgame functions and other families use the design types in [design_fit.py](../../tools/design_fit.py). Treat these as broad candidate sets. Mechanism contact tags describe the tool, and need verification for each piece.
2. Each handled piece is evaluated separately. Each category contributes one for a case-insensitive match and zero otherwise. Numeric fields contribute `1 / (1 + abs(actual - target) / tolerance)`. Ranges use the closest point and half credit. Only paired, ordered metric endpoints sharing citations qualify as an interval. Isolated bounds and ambiguous repeated measurements remain unscored in observations. An interval gives no evidence of success at its interior.
3. Missing values contribute zero. Divide by the number of requested fields. Require at least one matching category or numeric field within tolerance. Preserve this raw similarity as `score`. Subtract `(conflicts + 0.2 × missing) / requested fields` for selection. Keep the best eligible piece per mechanism. Proximity to a nominal shot rate is independent of meeting a minimum rate. A 15/s example can exceed a 3/s minimum and still be dissimilar.
4. Inspect `comparisons`, `outside`, `missing`, `observations`, `grade_facts`, cited URLs and `tests`. Grade describes the cited mechanism. Scores are heuristics. A positive match does not certify transfer, and no matches means no eligible comparison under these constraints. Invalid input exits with code 2.

For grades A–C through 2026, 54 shooters and 141 intake mechanisms have shape data. Among these, 48 and 95 respectively have nominal mass or an interval, 5 and 7 have annotated compression, and 8 intakes have pickup orientation. Forty shooters have opening context, three have usable distance, six have shot rate and six have single playback gaps. Count each mechanism once per field across all its pieces. These fields rarely co-occur. No comparable approach speed or release-relative rise was found. The season manuals supply piece specifications and opening context. Reviewed fact pointers supply orientation and compression. A carpet-referenced goal height cannot supply launch rise. The model never fills in historical unknowns.

## How samples are calculated

All seven models assume a linear torque-speed curve at the specified operating voltage. At the output, free angular speed is `w = free_rpm × π / (30 × reduction)`, stall torque is `T = motors × stall_nm × reduction × efficiency`, and available torque at angular speed u is `T × (1 − u/w)`. Ideal peak power is Tw/4. Gravity is 9.80665 m/s². The model ignores battery sag, current limits and thermal duty. Stall is a brief limit. It cannot establish a continuous operating point or safe hold.

- **Shooter.** The existing vacuum trajectory solver intersects a point at the specified rise. At 45° the example reaches the apex at the target, requiring 8.86 m/s and 11.77 J. A top opening needs descending entry. Required wheel speed u is exit speed divided by radius and speed transfer. Subtract projectile energy from ½Iu² for residual speed v. Full-drive recovery to u takes `Iw/T × ln((w − v)/(w − u))`. A negative recovery margin exceeds the feed period. Spin, drag, compression loss and feeder timing require measurement. Nominal clearance cannot establish passage through a tilted opening.
- **Intake.** Surface speed uses shaft speed under constant resisting torque. Divide by approach speed for the ratio. Compression is positive diameter minus gap, floored at zero. No stiffness, slip or capture probability is inferred.
- **Elevator and climber.** With effective radius r and total moving mass m, starting acceleration is `a = T/(rm) − g`, loaded equilibrium speed is `V = wr(1 − mgr/T)`, and static holding requires mgr at the shaft. For positive acceleration, solve `travel = V[t − τ(1 − exp(−t/τ))]` with τ = V/a. Braking and deployment add time. A negative stall payload means even the unloaded carriage exceeds the limit.
- **Arm.** At horizontal, gravity acts on the uniform link at half length and the payload at full length. Subtract this load from stall torque for static margin. Loaded speed applies only at this pose.
- **Drive.** Starting push is the smaller of T/r and friction times total weight. Divide by mass for initial acceleration. Free speed is an unloaded ceiling.
- **Turret.** Assume symmetric acceleration and braking at half stall torque, limited to half free speed. For angular travel θ and acceleration α = T/(2I), peak speed p is the lesser of w/2 and √(αθ). Slew takes θ/p + p/α. Acquisition adds latency and excludes settling.

A range contains extrema of the outputs that exist, including samples with warnings. Different extrema can come from different inputs. Inspect each sample and its gaps, then repeat the limiting cases under representative load. The sweep bounds reflect your inputs only.

## Recommendation order

The CLI and workbench use the same [job families](../../tools/design_fit.py). A new sensor on the same roller intake does not add another handling strategy. A mechanism with no documented family for the job loses 0.5 points but remains available. Start with the highest adjusted score. Before selecting the first lead, look for a candidate that resolves at least one conflict, adds no new conflict, keeps every previously known field and retains a relevant family if the original lead had one. Among those candidates choose the fewest conflicts, then the usual score and tie order. The score stays visible even when this puts a lower score first. After each choice, award 0.5 points for any unseen job family only if the lead has no more conflicts than the best remaining example before that bonus. Break ties by better grade, then ID. Inspect `recommendation` for families, counts, the novelty flag and the adjusted score at selection. Scores can be negative. Metric searches still order by measured proximity.

Use `comparable` for the number of eligible leads with a matching field and no conflict. Inspect `family_examples` for one source per available family from this same filtered pool, including families outside the shortlist. Check `family_coverage` across all eligible mechanisms before the output limit. Zero means no qualifying example under the current filters. Keep plausible alternatives open. For elevators, `rigging` returns a sourced example per available subtype. Trace cable paths and measure stage displacement under the same load. Guided travel can accompany either subtype. The raw tags and counts overlap. When either subtype is documented, the variety bonus counts that subtype and drops the redundant guidance tag. `guidance_only` counts guided mechanisms without either rigging tag. [See the case audit](../../benchmarks/historical/audit.md).

An unknown costs less than a known conflict but cannot establish compatibility. The bonus compares conflict counts, so always check which fields failed. Study [historical replay](../../benchmarks/historical/README.md) for the separate experiment with hybrid relevance and confidence.
