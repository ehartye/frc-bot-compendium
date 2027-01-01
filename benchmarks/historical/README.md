# Historical design benchmark

Open **Historical benchmark** in the [workbench](https://ehartye.github.io/frc-bot-compendium/workbench/) or [local build](http://127.0.0.1:8765/workbench/historical/). The page uses only the checked-in [report](report.json). Choices live in the page until you change challenges or reload. A student can inspect the public answers, so use the facilitated procedure below for a blind exercise.

## What changed the recommendation?

The benchmark covers **65 challenges** from 2016–20 and 2022–26. Each uses a different robot season with a winning record. A hit means a design carries the one cited family tag. Other solutions can work. A team's record cannot identify which part won matches.

| Search order | First | In five | Families per five | First choices with conflicts | Brier ↓ |
|---|---:|---:|---:|---:|---:|
| Keyword | 36/65 | 51/65 | 1.65 | 47 | .2012 |
| Hybrid | 36/65 | 49/65 | 1.65 | 46 | .2320 |
| Hybrid + numeric fit | 35/65 | 50/65 | 1.66 | 46 | .2320 |
| Previous piece fit | 37/65 | 50/65 | 1.55 | 47 | .2240 |
| Earlier compatibility fit (`pieceV32`) | 44/65 | 61/65 | 2.83 | 42 | .2180 |
| Current fit (`piece`) | 44/65 | 61/65 | 2.83 | 41 | .2125 |

All methods use the corrected archive. [Compare the preceding release and pilot](audit.md). The current rule changes the first leads in c04 and c56 while preserving every cited-family rank against the earlier compatibility method. Do not credit the ranking rule for the additional shortlist hits from archive changes.

| Challenges | Previous piece first → current | Previous in five → current | Families per five | Conflicts |
|---|---:|---:|---:|---:|
| Original ten, c01–10 | 6 → 7 | 8 → 10 | 1.30 → 2.90 | 9 → 7 |
| Added 55, c11–65 | 31 → 37 | 42 → 51 | 1.60 → 2.82 | 38 → 34 |

**Coverage and dependence.** The 40 teams contribute 17 reference families across 25 intake, nine climber, eight drive, seven elevator, seven arm, six shooter and three turret cases. Six come from the shortened 2020 season (c25–29 and c55). Both piece orders matched five first and all six in five there. Three turret cases have only one job-specific family in the vocabulary.

There are 50 distinct combinations of season, job, piece, task and tolerances, ignoring IDs and wording. The 38 distinct task and tolerance profiles repeat under different constraints. For example, c14–17 ask about retention, clearing a jam, wall pickup and hand feeding with the same cube geometry. Averaging hit rates within each profile and then giving the 38 profiles equal weight, first hits rise from 54.8% to 71.5% and shortlist hits from 80.3% to 94.2%. Shared teams, seasons and designs still limit independence.

**How we selected cases.** We reviewed public archive passages for a cited job-related family, checked function, piece, season and team record, and required five earlier examples per method. Practice prompts describe a design problem. Some details are hypothetical, such as impact resistance in c34. The source supports the family, with no guarantee the robot met the full brief. A photo can establish visible hardware and code can show intended behavior without demonstrating performance. We froze the five ranking rules before expanding. After scoring 50 cases we added 15 to reach 50 distinct structured briefs. This curated retrospective sample cannot measure field success.

**Experimental confidence.** Brier error averages the squared difference between confidence and a first-place family hit. Lower is better. The first four methods use the fraction of leads sharing any tag with the first. For both compatibility orders count only shared job families. Current family agreement excludes a redundant guidance tag on mechanisms with specific rigging. Raw agreement scored .2209 and calibrated confidence scored .2125. Among 11 current estimates at least 80%, c31 and c39 missed. Four had a field conflict.

For each case split agreement into at least four of five versus fewer. In that band use `(prior first hits + 1) / (prior cases + 2)` from strictly earlier seasons across both cohorts. Four cases lacked history and used .5 for scoring. The original ten scored .2750 alone and .1437 with earlier seasons from both cohorts.

**Performance check.** For shooters predict the median of prior tagged delivery mechanisms’ median observed video shot gaps. Compare with the median held-out playback gap. c02 predicted 0.474 s versus 0.240 s observed. c10 predicted 0.500 s versus 0.105 s. These intervals include feed timing and possible edits. They cannot establish recovery under load. The other 63 lack a scored comparison.

**Separate physics replay.** Before the 2025 cutoff, run the [DC motor check](../../docs/calibration.md) on team 6328’s public 2024 intake measurements. Voltage and torque current from each window, motor constants and gearing predict encoder speed. Fit one correction on three early windows and check three later ones. Both predictions landed within 5 rad/s twice, while mean absolute error increased from 3.65 to 3.83 rad/s after correction. Shared sensors and one match limit independence. This conditional speed check cannot validate pickup performance or rank the 65 solutions.

## Facilitate a design review

From a checkout of [Agent FRC](https://github.com/ehartye/agent-frc), run `node scripts/historical-benchmark.mjs /absolute/path/to/benchmarks/historical/report.json`. A facilitator holds the answers. Pass only the emitted briefs to reviewers. Submit one JSON line per round following the [runner contract](https://github.com/ehartye/agent-frc/blob/main/scripts/historical-benchmark.mjs). Commit to conceptual alternatives and a preliminary selection with confidence, risk and a test before opening assistance. Repeat with earlier evidence. Keep any transcripts in a temporary benchmark directory outside robot projects.

### Controlled review

[Eight reviewers completed 520 judgments](controlled/) on the corrected evidence. Examples alone matched 104/130 first choices. Adding warnings and family counts matched 100/130, with ten confident misses versus eight. Both included the cited family in 128/130 three-choice lists. See the [frozen protocol](controlled/protocol.md) and [paired comparisons](controlled/#first-choice).

### Three-stage review

One AI reviewer locked all 65 unaided responses, then all examples-only responses, then all responses with compatibility warnings and additional references before scoring. Each conceptual list contained three families with the preferred choice first. The last stage included off-list family examples on 13 tasks and team specifications on 13. The reviewer saw summaries without opening links. See [prior reviews](https://github.com/ehartye/frc-bot-compendium/tree/91e4e45/benchmarks/historical) for the different earlier protocols.

| Stage | Hits | Brier ↓ | Confident choices (≥80%) | Confident misses |
|---|---:|---:|---:|---:|
| Conceptual | 60 → 61 → 61 | .06823 → .05846 → .06000 | 65 → 64 → 63 | 5 → 4 → 4 |
| Preliminary | 43 → 52 → 48 | .18408 → .15795 → .16715 | 22 → 26 → 15 | 2 → 4 → 0 |

Nine preliminary picks changed at the last step. Two became hits and six lost a hit. Of the seven original confident misses, only c39 recovered the cited family at the final step, at 45% confidence. Zero confident errors coincided with 11 fewer confident choices and lower overall accuracy than examples alone. The extra references, fixed order and single reviewer prevent a causal claim.

**Release correction.** After locking, [bin geometry](audit.md) changed zero unaided briefs, 20 examples-only briefs and 28 full briefs. Rescoring the same answers reproduced all scores because the labels stayed fixed. No fresh reviewer saw those revised inputs during this pilot.

| Identical inputs in all three stages (37/65) | Hits | Brier ↓ | Confident choices | Confident misses |
|---|---:|---:|---:|---:|
| Conceptual | 35 → 36 → 36 | .05108 → .03030 → .03400 | 37 → 36 → 36 | 2 → 1 → 1 |
| Preliminary | 28 → 33 → 30 | .16257 → .12274 → .14554 | 14 → 16 → 11 | 1 → 2 → 0 |

This selected subset covers 56.9% of the tasks. It excludes every changed brief and cannot stand in for an independent trial.

## Reproduce

Use Python 3.14+ and the [local semantic model](../../README.md#optional-semantic-search). From the compendium root run `python tools/historical.py`. It requests an 8,192-token context with truncation disabled because a shorter server default rejected a batch. It needs Ollama on loopback, fails on semantic fallback and writes only this report. Run `python -m unittest discover -s tools -p test_historical.py` offline to verify the published cases and scores. Build with `python tools/build_site.py`.

Each cutoff rebuilds BM25 from strictly earlier seasons. Embeddings use only earlier examples with the selected functions. The model digest is in the report. This is a retrospective robot-season split with modern annotations and model knowledge. It cannot simulate exactly what was published at kickoff.

The brief uses season piece geometry, a practice constraint and illustrative tolerances. Search the constraint with the same function filter (acquire, deliver, drive, position or endgame), retaining tagged mechanisms with evidence. Hybrid uses the compendium’s keyword and semantic rank fusion. Numeric fit adds the mean design-fit score over requested numeric fields. Previous piece fit (`pieceBaseline`) instead adds the mean over all requested fields including shape, material and orientation. Missing fields score zero. Pick the best single handled piece per design by full fit. Numeric comparisons decay as 1/(1 + absolute error/tolerance). Only observed performance values qualify. These scores compare physical attributes and tolerances. They do not simulate hardware.

Earlier `pieceV32` and current `piece` add hybrid relevance to [the compatibility and diversity order](../../docs/fit/README.md#recommendation-order). Only the current order applies the first-choice conflict check. The historical pool retains tagged function matches even when no piece field matches, so sparse comparisons stay visible. Ties use ID because hybrid already considers grade. Labels enter only after ranking. Development reused the original ten cases, including an initial trial where requiring zero conflicts suppressed diversity when every candidate conflicted. Treat the measured gains as exploratory until independently tested.
