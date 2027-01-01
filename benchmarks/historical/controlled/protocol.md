# Controlled review protocol

Freeze before dispatch. Python 3.14, assignment seed 3601729. The only data input is the
[corrected report](../report.json) at compendium 8382732, UTF-8 with LF line endings,
SHA-256 `80362ecbe1c4e80c215b11629800d07565edd59bdfdcad50981d28001dd84b1c`.
Use the two prompt yields of [Agent FRC](https://github.com/ehartye/agent-frc/tree/e6227bcc9def69e3ed10c6f3b6da40e933d602aa/scripts)
offline. No saved projects, POCs, shared search index, external browsing or retrieval.
Recreate inputs with `python -B benchmarks/historical/controlled/packets.py ../agent-frc SCRATCH`
from the compendium root. Compare [hashes](freeze.json) and [map](assignment.csv).
Each packet starts with identical instructions and a one-based vocabulary.

Eight isolated AI sessions each judge all 65 tasks once. Randomize sorted case IDs
into blocks of four, drawing two random four-reviewer groups per block. Within each
group use random arm and row permutations of a cyclic Latin square. The final singleton
gives each reviewer a seventeenth task in one condition. Each task receives two
judgments per condition. Shuffle each packet independently and mask IDs with unique
five-digit tokens. Reviewers see only their own packet, with visible differences in
support, no arm labels, target identity, labels of held-out solutions, scores or peers.

- A supplies season, exclusive cutoff, job, piece, constraint, physical task and tolerances.
- B adds the five ranked earlier examples by season, name and tags.
- C adds each lead’s matches, conflicts, gaps, rigging where relevant and suggested
  checks, plus prior family counts including zeros, comparable count, caution and
  counter-test. This estimates the whole warning package including frequency cues.
- D adds available secondary family and rigging examples and reported team claims
  with identifiers and citations. Retain D assignments even where identical to C.

Use judgment only. Lock each complete ordered six-column response by file SHA-256,
allowing format checks before lock. Require three different in-vocabulary IDs and integer
0–100 probabilities with first ≤ any. No grading before all eight locks. No replacements
based on performance, post-lock changes, omissions or exclusions. Report deviations.

## Estimands

A match means agreement with a documented family tag, never proof of engineering
success. Primary comparison C minus B for the preliminary (first) choice. Report
accuracy, confident errors divided by **all** decisions, coverage at ≥80%, and mean
squared probability error (Brier). Also show misses among confident decisions,
mean confidence versus hit rate and reviewer variation. Secondary comparisons D minus
C and B minus A, and the same metrics for conceptual inclusion (any of three).
Do not treat differences as within-person revisions.

For each contrast and metric among the four primary measures, average two reviews
per task per arm and difference within task. Report equal-task means and descriptive
95% percentile intervals, resampling the 38 clusters of identical sorted physical
`task` objects with replacement 10,000 times (Python random.Random seed 3601730,
sorted cluster keys, choices, shared draws, sorted indices 250 and 9749). Keep all
tasks and reviews in each draw and weight by resulting task count. Show gains,
ties and losses in task hit rates and leave-one-reviewer-out sensitivity with equal
task weights. No significance or population claims. These intervals condition on this
panel and ignore residual correlations across profiles. Agents can share training,
prior knowledge and biases. Despite the independent-brief instruction, seeing multiple
conditions, repeated profiles and examples in one packet permits carryover. Some designs
held out for earlier tasks become valid precedents in later seasons. Packet randomization
does not recreate historical knowledge or blind the visible support.
