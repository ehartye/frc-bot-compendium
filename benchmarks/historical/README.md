# Historical design benchmark

Open **Historical benchmark** in the [workbench](https://ehartye.github.io/frc-bot-compendium/workbench/) or [local build](http://127.0.0.1:8765/workbench/historical/). The page uses only the checked-in [report](report.json). Choices live in the page until you change challenges or reload. A student can inspect the public answers, so use the facilitated procedure below for a blind exercise.

## What changed the recommendation?

Ten practice questions cover 2022–26. Each has one cited family from a team with a winning record. Its season record cannot tell us which part won matches. A hit means a matching design tag. Count a design once even if it has several tags.

| Order | First hit | Hit in five | Overlap with previous five across ten cases | First-choice Brier | High-support first misses | High-support conflicts |
|---|---:|---:|---:|---:|---:|---:|
| Keyword | 7/10 | 7/10 | — | .260 | 3/9 | 8/9 |
| Hybrid | 7/10 | 7/10 | 36/50 | .276 | 3/10 | 9/10 |
| Hybrid + numeric fit | 6/10 | 7/10 | 22/50 | .216 | 2/8 | 6/8 |
| Hybrid + piece fit | 6/10 | 7/10 | 34/50 | .232 | 2/7 | 6/7 |

The same three cases missed every top five. Keyword and piece fit shared only 25 of 50 leads, changing the first robot in four cases. There were zero family gains and one first-place loss (c02 dropped to second). The drive case has no piece and no comparable observed speed in its five numeric leads. Only 39 of 50 numeric leads supplied any requested number.

**Confidence check.** Use the share of five leads with any tag in common with the first as a simple confidence estimate for first-place family agreement. Score mean squared probability error against that binary event (Brier, lower is better). Piece fit averaged 76% support against 60% agreement. At 80% or more, check known category mismatches or numeric tolerance failures separately from family misses. Both can occur together. Missing values are unknown. A mismatched historical example may still inspire a useful redesign.

**Performance check.** For shooters predict the median of prior tagged delivery mechanisms’ median observed video shot gaps. Compare with the median held-out playback gap. c02 predicted 0.474 s versus 0.240 s observed. c10 predicted 0.500 s versus 0.105 s. These intervals include feed timing and possible edits. They cannot establish recovery under load. The other eight lack a scored comparison.

**Separate physics replay.** Before the 2025 cutoff, run the [DC motor check](../../docs/calibration.md) on team 6328’s public 2024 intake measurements. Voltage and torque current from each window, motor constants and gearing predict encoder speed. Fit one correction on three early windows and check three later ones. Both predictions landed within 5 rad/s twice, while mean absolute error increased from 3.65 to 3.83 rad/s after correction. Shared sensors and one match limit independence. This conditional speed check cannot validate pickup performance or rank the ten solutions.

## Facilitate a design review

From a checkout of [Agent FRC](https://github.com/ehartye/agent-frc), run `node scripts/historical-benchmark.mjs /absolute/path/to/benchmarks/historical/report.json`. A facilitator holds the answers. Pass only the emitted briefs to reviewers. Submit one JSON line per round following the [runner contract](https://github.com/ehartye/agent-frc/blob/main/scripts/historical-benchmark.mjs). Commit to conceptual alternatives and a preliminary selection with confidence, risk and a test before opening assistance. Repeat with earlier evidence. Keep any transcripts in a temporary benchmark directory outside robot projects.

One reviewer tried both rounds with two alternatives per task. Both rounds matched 8/10 families at each stage with zero gains or losses. One preliminary choice switched from jaws to rollers on c08. Both missed vacuum. Assisted confidence errors increased (conceptual Brier .12425 to .15881, preliminary .10404 to .15136). Repeated examples can raise confidence even when the surface seal is untested. Compare vacuum and rollers over ten alternating lifts at diameter limits. Record drops and reset time. Recall and prior knowledge of aggregate retrieval rates limit this demonstration.

## Reproduce

Use Python 3.14+ and the [local semantic model](../../README.md#optional-semantic-search). From the compendium root run `python tools/historical.py`. It needs Ollama on loopback, fails on semantic fallback and writes only this report. Run `python -m unittest discover -s tools -p test_historical.py` offline to verify the published cases and scores. Build with `python tools/build_site.py`.

Each cutoff rebuilds BM25 from strictly earlier seasons. Embeddings use only earlier examples with the selected functions. The model digest is in the report. This is a retrospective robot-season split with modern annotations and model knowledge. It cannot simulate exactly what was published at kickoff.

The brief uses season piece geometry, a practice constraint and illustrative tolerances. Search the constraint with the same function filter (acquire, deliver or drive), retaining tagged mechanisms with evidence. Hybrid uses the compendium’s keyword and semantic rank fusion. Numeric fit adds the mean design-fit score over requested numeric fields. Piece fit instead adds the mean over all requested fields including shape, material and orientation. Missing fields score zero. Pick the best single handled piece per design by full fit. Numeric comparisons decay as 1/(1 + absolute error/tolerance). Only observed performance values qualify. These scores compare physical attributes and tolerances. They do not simulate hardware. Outcomes enter only after ranking. The sample is too small and selective to justify changing default searches.
