# Controlled historical review

Adding compatibility warnings and family counts to five examples produced **four fewer first-choice matches** and **two more confident errors**. All four primary intervals include zero. These results give little support for relying on the warning package to improve historical agreement. Its engineering value still needs a performance test.

Eight separate AI sessions judged the corrected 65 challenges once each. Each task received two judgments per condition, 130 per column of evidence and 520 total. The [protocol](protocol.md) and packet hashes were frozen in [3dd0b79](https://github.com/ehartye/frc-bot-compendium/commit/3dd0b79dea8256a5e710fe4f6490de65cc7db95d) before dispatch. All eight files locked before scoring. No exclusions. The run used offline prompts and isolated files outside robot projects, without POCs, saved studies or a shared search index.

## First choice

| Evidence | Hits | Accuracy | Mean confidence | ≥80% | Errors ≥80% / all | Errors among ≥80% | Brier ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|
| A Unassisted | 102 | 78.5% | 73.4% | 46 | 0/130 | 0/46 | .14667 |
| B Five examples | 104 | 80.0% | 78.9% | 72 | 8/130 | 8/72 | .15734 |
| C B plus warnings and counts | 100 | 76.9% | 80.7% | 78 | 10/130 | 10/78 | .15180 |
| D C plus secondary references | 103 | 79.2% | 80.9% | 80 | 10/130 | 10/80 | .15135 |

The warning group averaged 3.8 points more confidence than accuracy. Its slightly lower Brier means smaller average squared probability errors across all decisions, even with fewer correct picks. **Exploratory matched coverage** gives 8 errors in each group's top 72 choices. Sorting by first probability, B includes everyone at ≥80%. C includes the 70 above 82% plus two of three tied at 82%, all three correct.

Changes are percentage points except Brier. Brackets give descriptive 95% intervals from 10,000 paired resamples of 38 physical profiles. Task counts compare two-reviewer hit rates across conditions.

| Comparison | Accuracy | Confident error rate | Coverage ≥80% | Brier | Better / tied / worse tasks |
|---|---:|---:|---:|---:|---:|
| C − B | −3.08 [−6.33, 0.00] | +1.54 [−1.52, 4.48] | +4.62 [−0.89, 10.13] | −.00554 [−.01558, .00248] | 0 / 62 / 3 |
| D − C | +2.31 [−1.09, 5.93] | 0 [−2.82, 3.19] | +1.54 [−1.89, 5.77] | −.00045 [−.00828, .00824] | 3 / 61 / 1 |
| B − A | +1.54 [−1.47, 4.81] | +6.15 [1.30, 13.73] | +20.00 [10.42, 33.64] | +.01067 [−.00752, .03261] | 4 / 59 / 2 |

C trailed B on c04 (roller versus jaw), c38 (articulated versus pivoting arm) and c49 (both selected winch instead of hook engagement). Different reviewers judged each side. Secondary references sometimes repeat the five examples. Only 27 tasks add an off-list example or team claim.

## Three-family inclusion

| Evidence | Hits | Mean confidence | Errors ≥80% / confident | Brier ↓ |
|---|---:|---:|---:|---:|
| A | 126 | 93.5% | 4/130 | .03148 |
| B | 128 | 95.5% | 2/130 | .01685 |
| C | 128 | 96.4% | 2/130 | .01580 |
| D | 128 | 96.5% | 2/130 | .01615 |

All lists had three distinct choices and ≥80% confidence. C versus B gained one task and lost one, with 63 ties. The difference was 0 points [−2.38, 2.17].

## Limits and checks

The two reviewers assigned to each task and condition agreed on the first pick in 61/65 tasks for A, 63/65 for B, 63/65 for C and 64/65 for D (251/260 overall). Shared model biases can produce agreement even on wrong answers. All eight reviewers picked the same first family on 58 tasks. All 56 elevator choices were guided-elevator, missing the more specific labels on c18, c21 and c39. Exact vocabulary IDs get no synonym or parent-tag credit. The result measures agreement with a cited design among many plausible solutions. It cannot establish mechanical success, student benefit or a causal effect of warnings alone.

First-choice totals ranged from 49 to 53 per reviewer out of 65. Omitting each reviewer in turn left C − B accuracy between −3.85 and −1.54 points. Weighting each physical profile equally as an exploratory check gave −2.92 points. Reviewers may share model knowledge and biases. Seeing mixed assistance in one packet permits transfer across tasks even with independent-brief instructions. Precedents satisfy each task's cutoff, though a later task can cite an earlier held-out design. Intervals describe this panel only.

## Reproduce offline

Use Python 3.14 from the repository root. No model, network or robot database is needed for scoring.

```sh
python -B benchmarks/historical/controlled/score.py
python -B -m unittest discover -s benchmarks/historical/controlled
```

The scorer checks [byte locks](locks.txt), [raw judgments](raw), [assignments](assignment.csv) and all [published results](scores.json), including per-reviewer scores, sensitivity and secondary intervals. Add `--write` to regenerate scores. Each raw row holds token, three ranked one-based IDs from the report's mechanismTypes, inclusion percent and first-choice percent. Join reviewer and token to the map. See the [protocol](protocol.md) for separate packet regeneration using Node and pinned Agent FRC.
