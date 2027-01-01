# Phase 39 preregistration

Does adding compatibility information to ranked examples improve engineering
utility relative to the best attainable design for each task? The primary
contrast is C minus B on attainment. D minus C, B minus A, historical agreement
and every other measure are secondary.

## Assignment and collection

Use the [corrected report](../report.json) at the SHA-256 in packets.py, with LF
line endings, and the [two-yield projection](../controlled/project.mjs) against
the two scripts at e6227bcc9def69e3ed10c6f3b6da40e933d602aa in agent-frc.
All eight fresh same-model AI sessions receive their own shuffled 65-task packet.
The randomized schedule (seed 3909197) balances each case twice per arm, each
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

The instructions in [packets.py](packets.py) specify all constants available
to reviewers, equations, units, stress ranges and output format. Reviewers can
use arithmetic and formatting helpers. Scripted design selection and full-grid
search are excluded. They select a mechanism family and explain the mission
layout, tradeoff, failure mode and a loaded test with numeric acceptance.
These are auditable but earn no subjective credit. Earlier evidence may suggest
a layout, effective radius, count or reason to budget margin. It cannot reveal
synthetic loads or determine the best gearing. The score covers sizing and
shared resources only. A superficially plausible but unbuildable concept can
score well. The study cannot measure the full value of historical information.

[model.py](model.py) freezes fictional duties and budgets by job and task.
The Python random.Random seed concatenates 39083/, job and sorted task JSON.
Draw independent uniform values in packet band order, rounded to four decimals,
for a typical scenario and two stresses with opposite manufacturing errors.
Then tighten one random resource limit and vary target rate except for drive
and climb, whose briefs already imply speeds. [key.json](key.json) contains
these fixtures. Neither outcomes nor reviewer estimates enter generation.

For each axis choose one of two motor types, count 1–6, either nominal radius,
one of 41 even gearing percentages and one of two companion packages. Nominal
gearing stays fixed during stress. The synthetic friction multiplier scales
resistance at the perturbed radius plus a separate constant bearing moment
equal to force times 8% of the smaller nominal radius. Angular rates for
turrets and arms are independent of radius. Lifting is direct, the arm load
acts at full horizontal reach and launcher work replaces kinetic energy at
the requested cycle. Transmission efficiency is 82%. Summing winding currents
and simultaneous companion demand estimates shared current and battery sag
conservatively without modeling PWM, dynamics or heating. Cost, mass and
volume are additive proxies with a surcharge for larger hardware. Both
companion packages meet the same duty. Ignore transients, packaging shape,
structure, safety and legality. These tests cannot certify a robot.

Score zero per run for a wrong radius, exceeded shared budget, winding
current above 40 A or speed below target. No rounding allowance. Otherwise
award 40% for feasibility, 35% for reserve and 25% for economy. Reserve is
the smallest fractional headroom across four budgets, winding current and
speed, divided by .25 and capped at one. Economy is one minus mean utilization
of cost, mass, volume and total current. Equal-weight the three run utilities.
Divide by the maximum such mean over all 1,968 designs on those same runs.
This attainment ranges from zero to one. Prioritize meeting requirements,
then weak links, then economy. These weights are judgment calls.

[preflight.py](preflight.py) records exhaustive references in [reference.json](reference.json).
Break ties in model.designs order. There are 14–367 all-run feasible designs
per profile and 30 distinct winning configurations. A fixed policy choosing
the same relative radius, motor, count, percentage and package passes at most
26 of 38 profiles. For context, optimizing instead at public band midpoints
and evaluating those choices on hidden runs passes 36 profiles and averages
97.47% attainment with equal profile weights. This non-panel computational
baseline uses more search than reviewers are allowed. A ceiling remains
possible even though universal designs struggle. During preflight we varied
synthetic duties and constraints to avoid trivial or infeasible tasks.

Also report raw utility, all-run and typical pass, overlapping violation rates,
reserve and economy with failed runs zeroed, resource fractions including
failures, worst speed factor, peak winding amps, confidence of passing all
three runs, coverage at 80% confidence, confident misses over all decisions
and Brier score. Use the derived fixed ratio for historical comparisons.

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
seed 3901947, choices over sorted cluster keys, 10,000 shared draws and sorted
indices 250 and 9749. The intervals condition on this panel. They omit shared
model bias, correlations across profiles, training exposure and possible carryover
from seeing multiple arms, repeated tasks or later-season briefs. This tests
information packages on a constructed screen, without independent human replication.
