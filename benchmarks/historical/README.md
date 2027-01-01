# Historical design benchmark

Open **Historical benchmark** in the [workbench](https://ehartye.github.io/frc-bot-compendium/workbench/) or [local build](http://127.0.0.1:8765/workbench/historical/). The page uses only the checked-in [report](report.json). Choices live in the page until you change challenges or reload. A student can inspect the public answers, so use the facilitated procedure below for a blind exercise.

## What changed the recommendation?

Ten practice questions cover 2022–26. Each has one cited family from a team with a winning record. Its season record cannot tell us which part won matches. A hit means a matching design tag. Count a design once even if it has several tags.

| Order | First hit | Hit in five | Families per five | First choices with conflicts | Brier |
|---|---:|---:|---:|---:|---:|
| Keyword | 7/10 | 7/10 | 1.3 | 9/10 | .260 |
| Hybrid | 7/10 | 7/10 | 1.2 | 9/10 | .276 |
| Hybrid + numeric fit | 6/10 | 7/10 | 1.4 | 8/10 | .216 |
| Previous piece fit | 6/10 | 7/10 | 1.2 | 9/10 | .232 |
| Revised piece fit | 7/10 | 8/10 | 2.5 | 7/10 | .3091 |

All 200 original positions reproduced. The revised and previous piece lists shared 24 of 50 leads. The revised order gained the first hit on c02 and a shortlist hit on c04, with no losses. Both missed c03 and c08. Count the distinct job families across five designs for each task, then average those ten counts. A design may document several families. Count a first choice once if any category mismatches or any number falls outside tolerance. Missing values are unknown. Even the drive case without a known conflict lacks comparable speed evidence in its numeric shortlist.

**Experimental confidence.** Brier error is the mean squared difference between confidence and a first-place family hit. Lower is better. The four original methods use the fraction of leads sharing any design tag with the first. For the revised order count only shared job families. Raw agreement averaged 76% against 70% hits and scored .2680. On those **same first choices**, calibration reduced mean confidence to 56.1% and increased error to .3091.

For each case split agreement into at least four of five versus fewer. In that band use `(prior first hits + 1) / (prior cases + 2)` from strictly earlier seasons. Four cases had no history and used .5 for scoring only. No band had more than five prior cases at prediction time. The previous piece method had seven estimates of at least 80%, including two misses and six conflicts. The revised method had none, so high-confidence error rates cannot be compared. This experiment estimates agreement with one historical example. It cannot establish physical suitability.

**Performance check.** For shooters predict the median of prior tagged delivery mechanisms’ median observed video shot gaps. Compare with the median held-out playback gap. c02 predicted 0.474 s versus 0.240 s observed. c10 predicted 0.500 s versus 0.105 s. These intervals include feed timing and possible edits. They cannot establish recovery under load. The other eight lack a scored comparison.

**Separate physics replay.** Before the 2025 cutoff, run the [DC motor check](../../docs/calibration.md) on team 6328’s public 2024 intake measurements. Voltage and torque current from each window, motor constants and gearing predict encoder speed. Fit one correction on three early windows and check three later ones. Both predictions landed within 5 rad/s twice, while mean absolute error increased from 3.65 to 3.83 rad/s after correction. Shared sensors and one match limit independence. This conditional speed check cannot validate pickup performance or rank the ten solutions.

## Facilitate a design review

From a checkout of [Agent FRC](https://github.com/ehartye/agent-frc), run `node scripts/historical-benchmark.mjs /absolute/path/to/benchmarks/historical/report.json`. A facilitator holds the answers. Pass only the emitted briefs to reviewers. Submit one JSON line per round following the [runner contract](https://github.com/ehartye/agent-frc/blob/main/scripts/historical-benchmark.mjs). Commit to conceptual alternatives and a preliminary selection with confidence, risk and a test before opening assistance. Repeat with earlier evidence. Keep any transcripts in a temporary benchmark directory outside robot projects.

One AI reviewer completed both rounds sequentially with three concepts per task. Assistance changed eight ordered lists while coverage stayed at 8/10. Two preliminary choices changed, gaining one hit without losses (7/10 to 8/10). Reviewer Brier errors rose from .14084 to .16334 for conceptual coverage and .13735 to .14053 for preliminary agreement. Confident conceptual misses increased from one to two. Neither round had a confident preliminary miss. These are reviewer estimates, separate from search confidence. Recall, one reviewer and reused questions limit interpretation.

## Reproduce

Use Python 3.14+ and the [local semantic model](../../README.md#optional-semantic-search). From the compendium root run `python tools/historical.py`. It needs Ollama on loopback, fails on semantic fallback and writes only this report. Run `python -m unittest discover -s tools -p test_historical.py` offline to verify the published cases and scores. Build with `python tools/build_site.py`.

Each cutoff rebuilds BM25 from strictly earlier seasons. Embeddings use only earlier examples with the selected functions. The model digest is in the report. This is a retrospective robot-season split with modern annotations and model knowledge. It cannot simulate exactly what was published at kickoff.

The brief uses season piece geometry, a practice constraint and illustrative tolerances. Search the constraint with the same function filter (acquire, deliver or drive), retaining tagged mechanisms with evidence. Hybrid uses the compendium’s keyword and semantic rank fusion. Numeric fit adds the mean design-fit score over requested numeric fields. Previous piece fit (`pieceBaseline`) instead adds the mean over all requested fields including shape, material and orientation. Missing fields score zero. Pick the best single handled piece per design by full fit. Numeric comparisons decay as 1/(1 + absolute error/tolerance). Only observed performance values qualify. These scores compare physical attributes and tolerances. They do not simulate hardware.

Revised `piece` adds hybrid relevance to [the compatibility and diversity order](../../docs/fit/README.md#recommendation-order). The historical pool retains tagged function matches even when no piece field matches, so sparse comparisons stay visible. Ties use ID because hybrid already considers grade. Labels enter only after ranking. Development reused these cases, including an initial trial where requiring zero conflicts suppressed diversity when every candidate conflicted. Treat the measured gains as exploratory until independently tested.
