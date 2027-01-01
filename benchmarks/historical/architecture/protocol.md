# Phase 40 preregistration

Can assistance improve an AI team's proposed architecture when it has to choose
the scoring strategy and the hardware together? The primary quantity is the
mean difference **D minus A** in blind weighted scores out of 100 over eight
games. B minus A, C minus B, D minus C and C minus A are secondary. Report
individual games, historical and synthetic strata separately. Treat the study
as exploratory. No threshold for declaring a winner, optional stopping,
substitutions based on score or post hoc changes to weights.

## Assignment and controls

Use eight fresh same-model designers. Each sees eight games in one fixed arm,
two designers per arm. Python 3.14 Random shuffles AABBCCDD with seed 4001.
Historical games run oldest first so earlier work cannot expose later records
to a designer about to answer for an earlier season. Shuffle synthetic games
within designer with 4100 plus zero-based designer index. Keep that order
even if learning or fatigue favors one stratum. Use one common team brief,
the same concept and preliminary prompts, word limits, rubric and output
rules. No direct project or web access, consultation, real CAD, simulations
of matches, coaching or score feedback. This adapts Agent FRC 0.233.1
conceptual and preliminary design guidance to a paper study. It cannot
authorize a design, certify safety or stand in for team reviews.

Use the public data and tools at 89ad6a7. Only the brief and common assumptions
enter every design prompt. Earlier means robot season strictly below the
given year (2027 for fiction). The cutoff does not date publications or
erase what a model already knows. No user projects, private providers,
persistent indices, network services, browser profiles or storage. The
facilitator creates each SQLite index in memory with discovery.populate and
reads the tracked catalog for whole-robot comparisons.

- A works from the brief alone.
- B also sees keyword search (SQLite BM25) on each predefined job, up to
  three distinct tag bundles in rank order per query, with a first fact.
  No semantic service. A search gap stays visible. Allow custom searches.
- C adds type counts, primary piece checks vs first handled piece, up to
  three whole-robot families and metric bands, on-demand co-packaging and
  all seven workbench sizing models including parameter sweeps. Require a
  custom calculation per game. This is command-line access to the engineering
  core. UI, saved projects, imported trials and external data are excluded.
- D also sees up to three team decisions and three failure annotations from
  the same earlier archive ranked by pooled job terms, with custom lesson
  lookup. Distinguish anticipated hazards from documented failures.

Designers may ignore advice. Log assigned projections, separate traces and
custom queries, including gaps. Analyze as assigned and report noncompliance.
Only format errors may be corrected before acceptance. The reader verifies
cumulative SHA-256 locks on each new submission before revealing the next
game. Access limits are instructions, not a secure enclave. Resume interrupted
work at the first unlocked batch, retain all accepted lines and document
exceptions. Freeze design files before preparing judging packets. Never
include arm, trace, author, queries, withheld outcomes or links in judging
material. If a disclosure slips through, disclose it and document any
necessary masking before judging. Do not improve content.

## Blind review and interpretation

Three fresh same-model judges independently grade every proposal. Seed 4002
assigns unique anonymous numeric tokens, with game and within-game order
shuffled for each judge (4200 + judge index, 4300 + 10 × judge index +
display position). Present all eight proposals per game, lock all eight
ratings as one batch. Freeze all three files before scoring. Use seven
integer ratings 0–4 in the order and with the anchors in packets.py.
Multiply by (25,20,15,15,10,10,5), sum and divide by four. Average judges
equally per design, then designers equally per game and games equally overall.
Report mean dimensions, designer means, each judge's contrasts, leave-one-judge
and leave-one-designer sensitivity, pairwise absolute score disagreement,
exact and within-one dimension agreement and correlations. Never discard a
judge due to disagreement. Self-consistency among AI judges cannot establish
external validity.

For each contrast compute a paired game bootstrap (20,000 replicates with
replacement using seed 4003 within each report, sorted indices 500 and
19499). These intervals describe variation across the selected tasks
conditional on this panel. Games were purposively selected. Assignment
is at designer level, with only two independent sessions per arm. Report
also the two-sided exact conditional permutation tail for the primary
contrast, splitting the four A/D designer means 2 vs 2 in all six ways
and counting absolute differences at least as large. Even fully separated
groups cannot yield a tail below 1/3. Neither 64 proposals nor 192 reviews
are independent replications of assignment.

After locks, compare architectures descriptively against withheld successful
historical examples, looking for both overlap and divergence in game-piece
flow, scoring and endgame. Do not feed historical resemblance into scores
or infer the robot caused an alliance's results. Shared training data,
recognition of historical games, prompt length, effort spent using tools,
session effects, correlated judges, limited budgets of words and incomplete
rules can all drive apparent differences. No inference of student performance,
measured robot capability or field success.
