# Phase 38 preregistration

**Primary question.** Does adding compatibility information to ranked examples
improve the fraction of reviewer-designed primary axes that pass a synthetic bench?
Use C minus B. D minus C, B minus A and every other measure are secondary.

## Assignment and collection

Use the [corrected report](../report.json) at the SHA-256 in packets.py, with LF
line endings, and the [two-yield projection](../controlled/project.mjs) against
the two scripts at e6227bcc9def69e3ed10c6f3b6da40e933d602aa in agent-frc.
All eight fresh same-model AI sessions receive their own shuffled 65-task packet.
The randomized schedule (seed 3809193) balances each case twice per arm, each
reviewer 16–17 per arm, using two random Latin squares per four shuffled tasks
and a truncated final block. Use opaque assignment tokens. Each packet includes
the full instructions, vocabulary, common brief, synthetic bench and any assistance.

- A provides no historical examples.
- B adds five ranked earlier examples.
- C adds compatibility warnings, counts, guidance where available and checks.
- D also includes available alternatives, rigging examples and reported claims.
  Retain assignments even when this adds nothing. Suppress the 4414 retrospective
  link naming a 2022 robot. The cutoff concerns robot seasons, not publication
  dates. Earlier robots can be described retrospectively.

No POCs, saved projects, shared index, peer responses, browsing or live retrieval.
Reviewers may calculate locally but must choose their own configurations. Require
all fields in packet order. Only format repairs before locking are permitted.
Record SHA-256 over original response bytes. Score only after all eight locks.
No outcome feedback. Technical failures and deviations must be disclosed.

## Engineering endpoint

Reviewers choose their mechanism, identical motors, count, effective radius and
continuous ratio. They estimate missing load, forecast the uncapped rate at that
estimate, give a probability of passing both checks, defend the approach,
identify a failure and specify a measurable prototype test. These prose fields
remain available for audit. They receive no subjective points.

[model.py](model.py) defines synthetic duties. Intake size sets load band, rate
and allowable radius. Arm reach depends on piece size. Each job and sorted task
has fixed withheld typical and harsh loads drawn from fractions 0.32–0.65 and
0.82–1 of the stated band, rounded to three decimals. These are constructed
stress cases, not measured demands. Historical outcomes and reviewer estimates
cannot change either load. [key.json](key.json) freezes the fixtures.

Use the packet's idealized motor curves and units. At constant resisting force F
and radius r in metres, output torque is Fr. Divide by 0.8 times reduction times
motor count to get per-motor torque. Gravity supplies F for arms and lifting.
Shooters require mean work per shot of 0.5 m (0.8 v)² / 0.60 at target rim rate v.
Divide by 0.30 v to get equivalent mean resistance, held fixed for prediction.
Multiply stall current by fraction of stall torque. Multiply free speed by one
minus this fraction (floor zero), divide by reduction and convert to output
units. Passing requires radius in range, cost within budget, ≤40 A per motor
and rate at least target at **both** loads. Higher reduction trades speed for
current margin. The adverse case dominates in this monotone model.

Also report typical pass, overlapping violation rates, fraction of budget used,
minimum adverse headroom (lesser of fractional current reserve and rate surplus),
absolute estimate error vs typical in load-band widths, in-band estimate frequency,
absolute prediction error in target-rate units, mean confidence, ≥80% coverage,
confident failures over all decisions and Brier score. No tolerance for rounded
near misses on physical limits. A passing axis cannot establish mission fit,
transient response, thermal durability, safety, manufacturability or game legality.

## Historical checks and analysis

Score whether the primary family matches any documented outcome type. Separately
report signed relative differences on the nine cases listed in score.DETAIL.
These use explicit primary motor counts, physical wheel radii or pivot ratio in
outcome evidence. For c52 use the main 4-inch wheels, for c55 the physical diameter,
and for c01 one intake. Other cases stay unknown, including unspecified layouts,
ambiguous total counts and playback timing. Agreement earns no engineering credit.
Different synthetic constraints can make agreement undesirable.

Average each pair per arm per case then contrast within case with equal case
weights. Report higher/same/lower counts, equal-profile sensitivity and omit
each reviewer in turn, preserving equal case weights. Resample 38 clusters of
identical sorted task JSON with replacement, retaining all constituent cases
and their weights, for descriptive 95% intervals. Use Python random.Random
seed 3801947, choices over sorted cluster keys, 10,000 shared draws and sorted
indices 250 and 9749. The intervals condition on this panel. They omit shared
model bias, correlations across profiles, training exposure and possible carryover
from seeing multiple arms, repeated tasks or later-season briefs. This tests
information packages on a constructed screen, without independent human replication.
