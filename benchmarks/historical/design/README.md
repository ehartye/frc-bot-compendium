# Open-ended engineering design under four evidence conditions

**Every proposal passed both synthetic loads, including all 130 unaided designs.**
Reviewers chose their own mechanisms, motors, reductions and dimensions, estimated
a missing load, predicted performance and proposed a test. Those choices produced
414 distinct combinations of job, motor type, count, ratio and radius. Yet one
configuration per job could handle every stated load band. The screen left no
room to measure a gain in pass rate from historical examples or warnings.

## Results

Each of eight fresh AI reviewers received all 65 [corrected briefs](../report.json)
once, in randomized order. Two reviewers per task received each condition.
All conditions included the same motor curves, budget and load ranges.
Each successive condition included the preceding material. D kept its assignment
even when no further references were available.

| Information | Pass | Historical family match | Budget used | Adverse headroom | Load error¹ | Prediction error² |
|---|---:|---:|---:|---:|---:|---:|
| A · common brief | 130/130 | 87/130 | 96.67% | 44.39% | 12.61% | 2.87 |
| B · five earlier examples | 130/130 | 89/130 | 94.62% | 41.93% | 12.55% | 1.79 |
| C · compatibility warnings and counts | 130/130 | 89/130 | 96.67% | 43.75% | 11.83% | 2.70 |
| D · secondary references | 130/130 | 87/130 | 96.15% | 43.89% | 12.39% | 3.31 |

Headroom is the smaller of the current reserve and rate surplus, each divided
by its limit. ¹ Mean absolute difference from the hidden typical load as a
percentage of the stated band width. Every estimate fell within its band.
² Mean absolute difference from the calculated speed at the reviewer's estimated
load in parts per million of target rate. Reviewers could use arithmetic helpers.
This checks calculation consistency, without establishing prediction accuracy
against a real mechanism.

Mean confidence in A through D was 98.74%, 98.70%, 98.68% and 98.72%.
Brier scores were 0.000208, 0.000233, 0.000225 and 0.000213. Every proposal
had ≥80% confidence. There were zero violations of radius, cost, speed or
current at either load and zero confident failures. With only successes, the
study cannot assess how reviewers recognize infeasible designs.

### Differences in percentage points

The [preregistered](protocol.md) primary comparison was C minus B on passing
both loads. All 65 tasks tied on pass rate in every comparison. The differences
and 95% intervals were all zero, including when omitting any reviewer. A
bootstrap of all successes cannot estimate how new problems might fail.

| Contrast | Budget used | Adverse headroom | Load error | Family match |
|---|---:|---:|---:|---:|
| C − B | +2.05 [0.27, 4.44] | +1.82 [−0.36, 3.86] | −0.72 [−1.78, 0.59] | 0 [−7.55, 6.82] |
| D − C | −0.51 [−2.54, 1.39] | +0.13 [−1.72, 1.76] | +0.57 [−0.48, 1.65] | −1.54 [−8.04, 4.62] |
| B − A | −2.05 [−4.24, −0.25] | −2.45 [−4.97, −0.28] | −0.07 [−1.56, 1.08] | +1.54 [−4.24, 6.56] |

The [summary](summary.json) gives all contrasts and sensitivities. Intervals
resample 38 physical task profiles 10,000 times with equal task weighting.
These secondary comparisons are descriptive, with no multiplicity correction.
C used more of the budget than B. Its headroom was higher on 39 tasks and lower
on 26, with a mean difference of +1.54 to +2.16 points when dropping one reviewer
at a time. Across individual reviewers mean headroom ranged from 38.33% to
47.26%. Family matches ranged from 41 to 49 of 65. C gained seven tasks and
lost seven on family agreement. Giving each profile equal weight changed its
family difference from zero to −3.03 points.

### Exploratory load increase after seeing the ceiling

All 520 designs also passed at the public upper load bound. To see where each
would first run out of capacity, [increase load](reserve.py) from its adverse
value while holding target rate fixed. Motor current grows linearly with load.
The multiplier is the lesser of 40 A divided by adverse current and the motor
current available at target speed divided by adverse current. The script checks
both sides of each boundary. Current bound 509 designs first and speed bound 11.

[Mean multipliers](reserve.json) were 2.025×, 1.969×, 2.032× and 2.003×.
C minus B was +0.063× [−0.009, +0.135], D minus C −0.029× [−0.112, +0.035]
and B minus A −0.056× [−0.126, +0.008]. The same profile bootstrap applies.
These extrapolations reward use of spare motor budget and ignore mass,
packaging and structural limits. They cannot justify operating above rated loads.

## Worked proposals

- **Elevator c40, [r06](raw/r06.txt), token 47587.** The tightest adverse
  headroom came from a continuous elevator with a 24 mm effective radius,
  two L motors and 4:1 reduction. Its 13.5 kg estimate gave 3.041 m/s.
  At the withheld 18.733 kg the drum needed 4.410 Nm. Dividing by 4, two
  motors and 0.8 efficiency gives 0.689 Nm each, or 34.46 A of 40 A.
  The 2.807 m/s ceiling clears 1.5 m/s, leaving current as the tighter limit
  at 13.86% reserve. The reviewer flagged cable slack and proposed 20 cycles
  with 6 mm placement repeatability. The screen says nothing about slack.
- **Climber c31, [r01](raw/r01.txt), token 54925.** A spring-deployed
  telescoping hook matched the historical family. One L motor at 25:1 on a
  16 mm drum gave 0.317 m/s at 70.594 kg, drawing 27.70 A. The reviewer
  proposed ten consecutive engagements and 1.2 m within eight seconds under
  75 kg. A stuck spring detent could still defeat this design. The recorded
  robot used two motors, impossible under this three-point synthetic budget.

### Numerical historical evidence

These nine tasks had comparable details in the outcome descriptions. The
[scored rows](scores.json) include signed relative differences. Unknown details
on the other 56 remain unscored. Physical radii use half the stated diameter.

| Case | Quantity | Historical | Proposed range across eight |
|---|---|---:|---:|
| c01 | Motors per intake | 1 | 1 |
| c27 | Launcher radius, mm | 76.2 | 52–74 |
| c29 | Climb motors | 1 | 1 |
| c31 | Winch motors | 2 | 1 |
| c33 | Wheel radius, mm | 50.8 | 60–65 |
| c37 | Shoulder motors | 2 | 2–3 |
| c52 | Main wheel radius, mm | 50.8 | 52–65 |
| c55 | Physical wheel radius, mm | 49.149 | 50–63 |
| c65 | Pivot reduction | 64.5 | 85–180 |

## Scope and audit

The [protocol](protocol.md), scorer, [fixtures](key.json), [assignment](assignment.csv)
and [packet hashes](freeze.json) were frozen before dispatch. All eight same-model
sessions reported reading their complete packets, independently choosing designs
and using helpers only for arithmetic and formatting. Some shells emitted
unrelated startup errors. No substantive deviation was reported. All eight
[response hashes](locks.txt) matched before scoring. The study excluded POCs,
saved projects, shared indexes, browsing and live retrieval. Attestations cannot
verify comprehension. Mixed conditions, repeated profiles and shared training
permit carryover and correlated choices.

An independent reviewer checked lines 1, 33 and 65 of each submission before
seeing arm labels or results. All 24 contained an identifiable layout rationale,
a plausible failure and a numeric loaded test. Explicit discussion of tradeoffs
varied. This exploratory check establishes neither the quality of all 520
responses nor the ability of each test to expose the stated failure.

The model checks one steady-state axis. Choosing enough motors and gearing to
cover the upper bound can bypass the need for an accurate estimate. Different
jobs have disjoint geometry limits, but individual tasks within each job need
no special adaptation to pass. A stronger trial would pilot conflicting
constraints within jobs and compare designs against independent loaded
measurements, with blinded assessment of mission fit and prototype tests.

## Offline replay

Run from this directory with Python 3.14 or newer. The scorer validates all
locks and the assignment before writing the results. The last analysis is
separate from the frozen endpoints.

~~~sh
python -B -m unittest
python -B score.py
python -B reserve.py
~~~

To regenerate packets independently, run
`python -B packets.py /path/to/agent-frc /path/to/new-directory` with Node
and the local scripts pinned in the protocol. Compare assignment.csv, key.json
and freeze.json against this directory. Only r01.txt through r08.txt went to
reviewers, one per session. To check format alone, run
`python -B validate.py /path/to/new-directory/r01.txt raw/r01.txt`.
