# Phase 41 · Choosing a robot before sizing it

**Earlier examples helped this panel at kickoff.** Designers with history
averaged 94.97 out of 100 on their initial architecture, compared with
87.24 without it. Engineers with sizing tools reported more revisions
(9 of 48 versus 3 of 48), but their architecture scores improved by
2.47 points versus 2.69 for manual review. Engineering analysis scored
94.50 versus 92.42. The small panel leaves considerable uncertainty about
the sizing effects.

Twelve AI designers each tackled [eight games](../architecture/games.json).
Three independent AI judges scored all 96 locked concepts before twelve
fresh engineers received one designer's proposals apiece. Each engineer had
the same history access as the designer and either manual mental arithmetic
or mandatory workbench sizing. Three new judges scored the standalone
final concepts and their engineering separately, without seeing the original
answers, private reasons, assignments or initial reviews. This study measures
written proposals. No hardware was built or tested.

## Scores and revisions

The [protocol](protocol.md) fixed the four groups, prompts, analysis and
stage order before launch. Each row covers three designer-engineer pairs
and 24 proposals. Scores average all judges, games and pairs equally.
Change is final minus initial architecture using unrounded scores.

| Group | History | Sizing | Initial | Final | Change | Engineering | Revised |
|---|---|---|---:|---:|---:|---:|---:|
| A | No | No | 86.89 | 90.97 | +4.08 | 89.93 | 3 |
| B | Yes | No | 94.27 | 95.57 | +1.30 | 94.91 | 0 |
| C | No | Yes | 87.59 | 90.97 | +3.39 | 92.71 | 6 |
| D | Yes | Yes | 95.66 | 97.22 | +1.56 | 96.30 | 3 |

The two primary comparisons are history on initial architecture and sizing
on architecture change. The last two rows are secondary. Ranges show the
effect after omitting one pair or one judge at a time. The revision rate
comes from engineers and is measured in percentage points.

| Comparison | Effect | Exact p | Omit one pair | Omit one judge |
|---|---:|---:|---:|---:|
| History on initial | +7.73 | .015 | +5.73 to +9.48 | +7.16 to +8.72 |
| Sizing on change | −0.22 | .895 | −0.72 to +0.59 | −0.65 to +0.26 |
| Sizing on engineering | +2.08 | .140 | +1.27 to +2.75 | +1.39 to +2.86 |
| Sizing on revision rate | +12.50 | .130 | +9.38 to +15.63 | Independent of judges |

Each effect averages two within-factor comparisons. Without history,
sizing added −0.69 to architecture change and +2.78 to engineering. With
history these differences were +0.26 and +1.39. The sizing groups started
1.04 points ahead before access and finished 0.82 ahead. Exact two-sided
tails count equally or more extreme effects among all 400 assignments
balanced within the other factor, under a sharp null of no effect.
These exploratory tails are unadjusted for multiple comparisons. Only
12 pairs received assignments. Repeated games and ratings share sessions.

| Game | History on initial | Sizing on change | Sizing on engineering | Sizing on revisions (pp) |
|---|---:|---:|---:|---:|
| 2022 Rapid React | +8.33 | −3.82 | +2.78 | 0 |
| 2023 Charged Up | +2.78 | +1.74 | −0.93 | +16.67 |
| 2024 Crescendo | +9.38 | +2.08 | +6.02 | 0 |
| 2025 Reefscape | +5.56 | 0 | +1.39 | +33.33 |
| **Historical** | **+6.51** | **0** | **+2.31** | **+12.50** |
| S1 Granary | +3.12 | +1.04 | +6.48 | +16.67 |
| S2 Mosaic | +7.99 | −1.74 | −2.31 | +16.67 |
| S3 Tide Clock | +11.46 | −2.43 | +3.70 | 0 |
| S4 Switchyard | +13.19 | +1.39 | −0.46 | +16.67 |
| **Fictional** | **+8.94** | **−0.43** | **+1.85** | **+12.50** |

## What changed

Engineers marked 84 architectures unchanged. Parameter tuning alone counted
as unchanged. Among 12 reported revisions, six involved role or strategy,
six mechanism type or piece path, four layout, four endgame, one autonomous
and none drive. Categories overlap. These are self-reports. The examples
and dimension breakdown below are exploratory readings after scoring.

- **A different lift on Reefscape.** [d02](raw/d02.txt) chose a latch
  around the cage's exterior bottom crossbar. [e02](raw/e02.txt) saw only
  79 mm below that bar and moved the catches to the upper corners, adding
  stabilizer pads and a sliding hoist. A [climber calculation](raw/e02.queries)
  used 60 kg and a 25 mm drum. The engineer estimated 14.7 Nm static,
  22.1 Nm with allowance and 29.25 Nm available under an assumed motor
  operating point. Architecture rose from 87.50 to 97.92. The stated reason
  was travel clearance. The calculation alone cannot explain the redesign
  or the score difference across panels.
- **A change without sizing.** On Switchyard [e12](raw/e12.txt) cut a low
  scoring trip because seven seconds left for the return threatened the
  final key delivery and shared parking.
- **A precedent at kickoff.** On Switchyard [d05](raw/d05.txt) credited
  2023-1756 assisted alignment for offset correction and proposed a camera
  crosshair and lateral slide above the key socket. A citation shows
  reported influence, without establishing what d05 would choose unaided.
  On Mosaic the same designer cited the coordination demands of
  2019-2056's platform lift when choosing to park and preserve practice
  time for the precision slot lift.

Of the 7.73 history points, integration and resilience contributed 2.73,
competitive role 2.69, mechanism chain 1.87 and choice between alternatives
0.43, rounded separately. Initial proposals averaged 143.0 words with
history and 139.6 without. Final architecture averaged 139.5–143.1 words
across groups and engineering 120.5–128.0. Mean absolute differences
between judges were 4.43 points initially, 3.99 for final architecture and
3.82 for engineering.

## Limits and replay

The four stages adapted Agent FRC 0.233.1 guidance. All historical games
came first in chronological order. Fictional games followed in shuffled
order, so practice or fatigue may affect comparisons. The history groups
saw up to three earlier mechanism examples per job from Phase 40 keyword
search in isolated in-memory indices. No extra searches were logged.
Season cutoffs cannot exclude retrospective publication or model memory.
No private projects, persistent indices or web research entered the packets.
The workbench group ran 55 successful calculations across all 48 assigned
games (28 shooter, 16 elevator, 8 climber, 3 arm). Effort and the manual
arithmetic restriction may affect differences. No compatibility or lesson
tools were included.

Different panels and new engineers at handoff complicate interpretation
of absolute gains. High initial scores leave little room for improvement.
Final judges could see engineering alongside architecture and infer tools
from style. Shared AI biases and simplified rules limit generalization.
Access restrictions relied on instructions. All 30 participant file hashes
matched submissions. Some reported unrelated shell startup warnings.
No accepted answers were replaced or excluded.

From this directory with Python 3.14 and Node 24, run offline:

~~~sh
python -B -X utf8 -m unittest -v test_staged
python -B -X utf8 score.py
~~~

[Replay](score.py) rebuilds all four packet sets, checks fingerprints, raw
hashes and cumulative seals, reruns logged tools and verifies the exact
[summary](summary.json), including individual results, domains, sensitivities
and game splits. AI opinions remain fixed. To inspect prompts, copy the
contents of [raw](raw/) to a scratch directory's outputs subfolder and
run `python -B -X utf8 packets.py d DEST` with that directory as DEST.
Substitute j for initial judges, e for engineering or k for final judges.
[Archive](archive.py) created the frozen records during collection.
