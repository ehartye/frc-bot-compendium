# Phase 37 engineering feasibility protocol

Freeze before dispatch. Python 3.14, assignment seed 3701923. The only data input is the
[corrected report](../report.json) at compendium 8382732, UTF-8 with LF line endings,
SHA-256 `80362ecbe1c4e80c215b11629800d07565edd59bdfdcad50981d28001dd84b1c`.
Use the two prompt yields of [Agent FRC](https://github.com/ehartye/agent-frc/tree/e6227bcc9def69e3ed10c6f3b6da40e933d602aa/scripts)
offline. No saved projects, POCs, shared search index, external browsing or retrieval.
Recreate inputs with `python -B benchmarks/historical/feasibility/packets.py ../agent-frc SCRATCH`
from the compendium root. Compare [hashes](freeze.json), [key](key.json) and [map](assignment.csv).
Each packet starts with identical instructions and a one-based vocabulary.

Eight isolated AI sessions each judge all 65 tasks once. Randomize sorted case IDs
into blocks of four, drawing two random four-reviewer groups per block. Within each
group use random arm and row permutations of a cyclic Latin square. The final singleton
gives each reviewer a seventeenth task in one condition. Each task receives two
judgments per condition. Shuffle each packet independently and mask IDs with unique
five-digit tokens. Reviewers see only their own packet, with visible differences in
support, no arm labels, target identity, labels of held-out solutions, scores or peers.

- A supplies season, exclusive cutoff, job, piece, constraint, physical task and tolerances.
  All conditions also include the identical task-specific screen, separate prototype,
  and one anonymous prior dimension (or gap). A has no named examples or guidance.
- B adds the five ranked earlier examples by season, name and tags.
- C adds each lead’s matches, conflicts, gaps, rigging where relevant and suggested
  checks, plus prior family counts including zeros, comparable count, caution and
  counter-test. This estimates the whole warning package including frequency cues.
- D adds available secondary family and rigging examples and reported team claims
  with identifiers and citations. Retain D assignments even where identical to C.

Allow calculation aids for individual quantities but no automated judgment. Lock each
ordered UTF-8 CSV response with SHA-256 after format validation. Nine fields per row,
no header. See [instructions](packets.py). Reject omissions, substitutions, invalid
categories, probabilities outside integer 0–100 or vocabulary IDs outside 1–62.
No grading before all eight locks. No replacements based on performance, post-lock
changes or exclusions. Report deviations.

## Engineering assumptions and key

The [generator](scenarios.py) uses case-specific seeds independent of arm assignments.
No solution tags enter the engineering key. Screen synthetic catalog operating points
against exactly two simultaneous constraints at constant load. Idealize acceleration,
available travel, duty cycle and structural capacity. Ignore the retrieval tolerances
except for the analogy. Treat presented width and loads as benchmark assumptions.
The qualitative mission provides context and may impose further untested constraints.

- Intake requires net throat width after rail losses and minimum feed speed after slip.
  Cone presentation uses a synthetic 205 mm base upright or the length fallen.
- Shooter recovery includes fixed dead time plus energy divided by net recharge power.
  Exit speed includes a rim transfer loss.
- Arm and turret require output torque including efficiency and angular rate for travel.
- Elevator and climber require line pull after losses and drum speed for loaded travel.
- Drive requires thrust per wheel after losses and ground speed after slip.

Read [key](key.json) in order. Each entry is independently binary scored.

1. Choose the sole demonstrated pass or defer when none pass. A missing value never
   establishes a pass. Any known violation suffices to fail. No partial credit.
2. Audit the specified option as pass, fail or unresolved under these same rules.
3. Identify the smaller capacity/demand ratio on another rig. Use clear width over
   span and allowed over total required time for deadlines.
4. Select the test measuring that limiting quantity with the exact specified threshold.
5. Judge one anonymous earlier field against the target with inclusive tolerance.
   Sample one available numeric comparison from the five earlier leads, or an
   unknown if none available. This is a narrow transfer check, not validation of
   the full mechanism. C and D can explicitly reveal the comparison in context.

## Estimands

Primary comparison C minus B on correct prototype choice/defer. Report confident
errors divided by all decisions, coverage at ≥80%, mean squared probability error
(Brier), conditional errors among confident decisions, confidence and reviewer variation.
Count false approvals (wrong nondefer), false deferrals, unsupported audit passes,
correct unknown audits, component hits and joint five-part success over all 130
decisions per arm. The historical family prediction receives independent credit only
for agreement with a documented tag, with the same confidence measures. All other
outcomes and comparisons (D minus C and B minus A) are secondary. Never interpret
tag agreement as engineering success or differences as within-person revisions.

For each contrast and rate, including component counts divided by 130, or Brier score,, average two reviews
per task per arm and difference within task. Report equal-task means and descriptive
95% percentile intervals, resampling the 38 clusters of identical sorted physical
`task` objects with replacement 10,000 times (Python random.Random seed 3701924,
sorted cluster keys, choices, shared draws, sorted indices 250 and 9749). Keep all
tasks and reviews in each draw and weight by resulting task count. Show gains,
ties and losses in task hit rates and leave-one-reviewer-out sensitivity with equal
task weights. No significance or population claims. These intervals condition on this
panel and ignore residual correlations across profiles. Agents can share training,
prior knowledge and biases. Despite the independent-brief instruction, seeing multiple
conditions, repeated profiles and examples in one packet permits carryover. Some designs
held out for earlier tasks become valid precedents in later seasons. Packet randomization
does not recreate historical knowledge or blind the visible support.
