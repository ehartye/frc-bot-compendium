# Engineering feasibility under four evidence conditions

**The screen was too easy to measure an assistance benefit.** Eight fresh AI reviewers
each assessed 65 briefs. All 520 judgments passed all five engineering checks, even
without named examples. The reviewers could solve the screens with the stated
constraints alone. A zero difference here cannot establish that the packages are
equivalent for design work.

## What changed

The [previous panel](../controlled/) tested agreement with a historical family tag.
Here the primary question is whether to advance a synthetic configuration to a
prototype. The [protocol](protocol.md) and [key](key.json) were frozen before dispatch.
The corrected public briefs cover intake, shooter, arm, elevator, drive, turret and
climber tasks. No POCs, saved projects, shared index, browsing or live retrieval
entered either panel. The offline projection uses only the pinned benchmark and
compatibility scripts. The key uses synthetic loads and operating points, with one
anonymous earlier measurement or gap for a separate compatibility question.

Two reviews per task per arm give 130 judgments per condition. Every reviewer sees
each task once. Each arm adds to the one above it. A includes the anonymous comparison
and all engineering data. C includes frequency information as well as warnings.
D retains assignments even when no extra references exist.

| Assigned information | All five correct | Mean choice confidence | Historical hits | Historical misses among ≥80% confident |
|---|---:|---:|---:|---:|
| A · common brief | 130/130 | 99.55% | 98/130 | 14/90 |
| B · five earlier examples | 130/130 | 99.57% | 100/130 | 15/96 |
| C · compatibility warnings and counts | 130/130 | 99.53% | 101/130 | 18/102 |
| D · secondary references | 130/130 | 99.57% | 102/130 | 18/102 |

All eight fresh sessions attested at lock to reading all five complete packet batches
including examples, warnings and references, using mental arithmetic and making
individual judgments and confidence estimates without exceptions. These are
self-reports. Display does not ensure attention. Choice confidence was 99% on 232
rows and 100% on 288. No errors occurred at any confidence level. The
[locked responses](full/raw/), [hashes](full/locks.txt) and [scores](full/scores.json)
preserve every row, reviewer summaries, Brier scores and contrasts. Each repeat CSV retains its original final CRLF after 64 LF separators to preserve the lock.

## What each arm got right

- **Choice** — 84 recommended configurations cleared both requirements. Of 46
  deferrals, 24 had a remaining unknown and 22 had three known failures. Zero
  false approvals and zero false deferrals. The 65 sets included 29 passes paired
  with two failures, 13 passes paired with a failure and an unresolved option,
  12 unresolved sets and 11 all-failure sets.
- **Audit** — 34 modeled passes, 82 failures and 14 unresolved. No unsupported
  passes. Known violations override missing data. Passing both equations says
  nothing about unmodeled constraints.
- **Integration risk and test** — 130 correct identifications of the smaller
  capacity/demand ratio on a separate rig and 130 corresponding tests with
  the exact acceptance threshold. Those two answers are linked by construction.
- **Analog** — 8 within tolerance, 46 outside and 76 unknown, all correctly
  classified. One field cannot establish transfer of a whole mechanism.

C minus B on prototype decisions was **0 percentage points** (95% descriptive
profile bootstrap interval 0 to 0). All 65 tasks tied, as did the other arm
comparisons. Each reviewer scored 65/65. With no observed variation, resampling
cannot reveal uncertainty about harder tasks. The protocol resamples 38 original
physical profiles 10,000 times. It conditions on this panel.

Historical matches are secondary. C minus B was +0.77 points (−3.41 to +4.35),
B minus A +1.54 (−1.45 to +5.00), and D minus C +0.77 (0 to +2.08). Giving each
profile equal weight reverses C minus B to −1.02 points. Omitting one reviewer at
a time yields 0 to +2.31 points with equal task weights. Reviewers matched 49–51
of 65. Shared model training, repeated profiles and within-packet carryover limit
generalization. The panels used the same tasks and assignments.

## Worked intake example

In c01, the presented span is 241.3 mm. The rails consume 12 mm. Loaded feed must
reach 1.5 m/s after multiplying roller speed by 0.8. X clears 264.77 mm but lacks
speed data. Y and Z clear the span but deliver only 1.264 and 1.32 m/s. **Defer**
and classify X as unresolved. On the separate rig, 206.6/241.3 is below 1.6/1.5.
Rail interference takes priority. Gauge the clear throat and require at least
241.3 mm. The earlier 254 mm diameter is within the ±25 mm comparison tolerance,
yet that fact cannot resolve X's missing speed.

## Pilot and next test

Seven initial reviewers reported incomplete exposure. The eighth did not confirm
full exposure. The [amendment](amendment.md) records methods and the corrective
replication plan. Keep the [pilot responses](raw/), [hashes](locks.txt) and
[scores](scores.json) separate. All pilot engineering counts matched the repeat,
with constant 99% choice confidence. Pilot historical hits were 99, 100, 102 and
102 of 130 in A through D. Incomplete exposure prevents attributing those differences
to reading the evidence. Neither round establishes physical success.

The fixed formulas, separated margins, single possible pass, multiple-choice limits
and explicit missing values simplify engineering judgment. The model omits
acceleration, structural checks and many mission constraints. A stronger follow-up
would use unseen designs with multiple viable tradeoffs and missing quantities that
reviewers must identify. Have independent human reviewers specify measurements,
predict failure modes and lock pass limits before seeing comparable loaded tests.

## Offline replay

Use Python 3.14 or newer from this directory. The first two commands verify both
sets of locks and reproduce the complete published results. The tests also invert
every engineering decision in memory and force historical misses.

```sh
python -B score.py
python -B replication.py
python -B -m unittest
```

To recreate reviewer material, use the [protocol command](protocol.md) with Node
and a local Agent FRC checkout whose two relevant scripts match e6227bc.
Compare the regenerated packet hashes, assignment and key with the frozen files.
The identical packet IDs in the two rounds identify positions, not shared reviewers.
The replication wrapper stages its own responses beside copies of the frozen map
and key in a temporary directory and uses the original scorer unchanged.
