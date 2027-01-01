# Phase 39 · Constrained engineering optimization

**Adding compatibility warnings and counts to ranked examples had no clear
effect on engineering attainment.** The mean change was −0.14 percentage
points, with a paired 95% interval from −0.94 to +0.81. All 520 proposals
passed all three synthetic runs. Only 54 reached the best available utility.

Eight fresh same-model AI reviewers each designed for the 65 corrected public
tasks. Each condition received two proposals per task. The [protocol](protocol.md)
and [hidden fixtures](key.json) were frozen at commit 90301a6 before collection.
The [assignment](assignment.csv) used opaque tokens and shuffled order.
Each packet contained the same engineering instructions and only the assigned
earlier-season evidence for each brief. No POCs, saved projects, live retrieval,
shared index or peer submissions entered the designs.

## Results

Attainment is the percentage of the maximum mean utility possible on the same
three runs. The exhaustive [references](reference.json) cover 1,968 designs
per profile. A feasible run earns 40% for passing, up to 35% for reserve across
six constraints and up to 25% for resource economy. Reserve reaches its cap
at 25% minimum headroom. Economy rewards lower average budget use.

| Information | Attainment | Optimal / 130 | Reserve score | Economy score | Historical family / 130 |
|---|---:|---:|---:|---:|---:|
| A · Brief alone | 94.91% | 21 | 65.38% | 34.56% | 93 |
| B · Ranked examples | 94.09% | 13 | 63.59% | 34.35% | 93 |
| C · B plus compatibility | 93.95% | 12 | 63.78% | 33.87% | 96 |
| D · C plus available references | 94.07% | 8 | 63.66% | 34.48% | 89 |

| Attainment change, percentage points | Mean | 95% interval | Equal profile weights | Omit one reviewer | Higher / tied / lower tasks |
|---|---:|---:|---:|---:|---:|
| C − B, primary | −0.14 | −0.94 to +0.81 | −0.04 | −0.60 to +0.41 | 30 / 2 / 33 |
| D − C | +0.12 | −0.53 to +0.77 | −0.002 | −0.17 to +0.77 | 26 / 8 / 31 |
| B − A | −0.82 | −1.69 to −0.19 | −0.99 | −1.07 to −0.43 | 31 / 1 / 33 |

The B − A difference remained negative when dropping any one reviewer.
It is a secondary comparison among many, without multiplicity correction.
The intervals resample 38 task profiles in 10,000 paired draws, conditional
on these reviewers. Repeated tasks, exposure to other conditions within a
packet and shared training limit inference. These results cannot establish
that examples generally harm design quality. Historical family agreement
changed by +2.31 points for C − B (−3.91 to +9.43) and earned no utility.
[Individual results](scores.json) include numerical historical comparisons
on the nine sufficiently documented tasks. The [summary](summary.json)
includes confidence, calibration, failures and sensitivity for all metrics.

## Where designs lost points

| Arm | Cost used | Mass used | Volume used | Shared current used | Mean worst speed / target | Mean peak A per motor |
|---|---:|---:|---:|---:|---:|---:|
| A | 60.29% | 62.51% | 70.00% | 68.94% | 1.226 | 25.42 |
| B | 60.58% | 62.86% | 70.15% | 69.00% | 1.229 | 25.43 |
| C | 61.59% | 63.51% | 70.67% | 68.76% | 1.234 | 25.04 |
| D | 60.35% | 62.54% | 69.95% | 69.25% | 1.228 | 25.45 |

No hard limit failed. In an exploratory comparison against each reference,
the mean 5.74-point attainment gap split into 5.07 points from reserve and
0.68 from economy (rounded independently). For each component subtract the
proposal score from the reference score, multiply by its weight and divide by
reference utility before averaging. Relative to the first maximizing design,
454 proposals differed in gearing percentage, 189 in motor type, 104 in radius,
10 in companion package and none in count. Differences overlap and do not
isolate the effect of changing one part.

For example, [r06](raw/r06.txt) proposed a wide shaft with soft wheels for
the c01 ball intake (token 25627). A single L motor, 20 mm radius, 54% gearing
and companion P used 1.0 of 1.1 kg. Even the slowest run cleared target by
41%, but only 9.1% mass headroom remained. The optimum used S at the same
percentage, changing the actual ratio. It left 27.3% mass headroom and still
cleared speed by 28%. The original design attained 71.59% of optimum.
The reviewer proposed five captures at each of five lateral positions
under 64 N at 1.2 m/s to check for shaft bow. The model cannot test that.

The [preflight](preflight.py) found that a fixed configuration could pass
at most 26 profiles, while optimizing at public range midpoints passed 36
and averaged 97.47% attainment with equal profile weights. This computational
baseline had access to exhaustive search. Reviewers could use arithmetic
and formatting helpers only. Historical evidence could inform a layout or
suggest a tradeoff, but the scoring equations omit layout quality and
prototype validity. A stronger test would hold back measured loaded behavior
and assess proposed failure modes and tests blind to assistance.

## Audit and reproduction

All eight sessions reported full exposure to their assigned packets. They
recovered truncated displays and split tasks by rereading, in two sessions
after an initial draft. Shell startup diagnostics and creation of the output
directory did not change study inputs. Reviewers reported manual selection
and no isolation exceptions. This relies on self-report and task restrictions.
All [raw submissions](raw/) matched the [eight SHA-256 locks](locks.txt)
before scoring. No graded feedback was provided during collection.

From this directory with Python 3.14 or later, regenerate the references,
run the tests and rescore all 520 proposals.

~~~sh
python -B preflight.py
python -B -m unittest
python -B score.py
git diff --exit-code -- reference.json scores.json summary.json
~~~

For packet replay supply a clean agent-frc checkout at the revision in the
[protocol](protocol.md), Node.js and a fresh temporary output directory.
Compare its metadata files with this directory and check packet SHA-256
values against [freeze.json](freeze.json). The public validator checks only
structure, vocabulary and format bounds. Run it for each reviewer.

~~~sh
python -B packets.py /path/to/agent-frc /tmp/phase39
python -B validate.py /tmp/phase39/r01.txt raw/r01.txt
~~~
