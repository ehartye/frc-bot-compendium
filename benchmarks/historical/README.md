# Historical design benchmark

Open **Historical benchmark** in the [workbench](https://ehartye.github.io/frc-bot-compendium/workbench/) or [local build](http://127.0.0.1:8765/workbench/historical/). The page uses only the checked-in [report](report.json). Choices live in the page until you change challenges or reload. A student can inspect the public answers, so use the facilitated procedure below for a blind exercise.

## What changed the recommendation?

The benchmark covers **65 challenges** from 2016–20 and 2022–26. Each uses a different robot season with a winning record. A hit means a design carries the one cited family tag. Other solutions can work. A team's record cannot identify which part won matches.

| Search order | First | In five | Families per five | First choices with conflicts | Brier ↓ |
|---|---:|---:|---:|---:|---:|
| Keyword | 36/65 | 48/65 | 1.54 | 47 | .2111 |
| Hybrid | 36/65 | 47/65 | 1.55 | 46 | .2498 |
| Hybrid + numeric fit | 34/65 | 47/65 | 1.58 | 46 | .2474 |
| Previous piece fit | 37/65 | 47/65 | 1.49 | 47 | .2406 |
| Earlier compatibility fit (`pieceV32`) | 45/65 | 58/65 | 2.58 | 41 | .2340 |
| Current fit (`piece`) | 45/65 | 58/65 | 2.58 | 40 | .2340 |

[Audit all 41 conflicts and seven confident review misses](audit.md). The current order improves two first choices without trading evidence for unknowns. All 65 cited-family ranks, diversity counts and confidence estimates held steady. Of the 65 current first choices, 40 conflict and 21 have no known values. Only two have partial matches without conflicts and two match the complete task on geometry alone. None establishes performance under load.

Against the previous piece order, the revised order gained eight first hits without losses. It gained 12 shortlist hits and lost one. In c39 the cited cascade elevator fell out of the five. Count each design once and average the number of distinct job families among five designs. A design may document multiple families. Count a first choice once if any category differs or a number falls outside tolerance. Missing values remain unknown.

| Challenges | Previous first → revised | Previous in five → revised | Families per five | Conflicts |
|---|---:|---:|---:|---:|
| Original ten, c01–10 | 6 → 7 | 7 → 8 | 1.20 → 2.50 | 9 → 7 |
| Added 55, c11–65 | 31 → 38 | 40 → 50 | 1.55 → 2.60 | 38 → 33 |

**Coverage and dependence.** The 40 teams contribute 17 reference families across 25 intake, nine climber, eight drive, seven elevator, seven arm, six shooter and three turret cases. Six come from the shortened 2020 season (c25–29 and c55). Both piece orders matched five first and all six in five there. Three turret cases have only one job-specific family in the vocabulary.

There are 50 distinct combinations of season, job, piece, task and tolerances, ignoring IDs and wording. The 38 distinct task and tolerance profiles repeat under different constraints. For example, c14–17 ask about retention, clearing a jam, wall pickup and hand feeding with the same cube geometry. Averaging hit rates within each profile and then giving the 38 profiles equal weight, first hits rise from 54.8% to 72.8% and shortlist hits from 72.4% to 90.0%. Shared teams, seasons and designs still limit independence.

**How we selected cases.** We reviewed public archive passages for a cited job-related family, checked function, piece, season and team record, and required five earlier examples per method. Practice prompts describe a design problem. Some details are hypothetical, such as impact resistance in c34. The source supports the family, with no guarantee the robot met the full brief. A photo can establish visible hardware and code can show intended behavior without demonstrating performance. We froze the five ranking rules before expanding. After scoring 50 cases we added 15 to reach 50 distinct structured briefs. This curated retrospective sample cannot measure field success.

**Experimental confidence.** Brier error averages the squared difference between confidence and a first-place family hit. Lower is better. The first four methods use the fraction of leads sharing any tag with the first. For both compatibility orders count only shared job families. On identical revised first choices, raw agreement scored .2431 and calibrated confidence scored .2340. Keyword scored lower still. The previous piece order had 41 estimates of at least 80%, with 13 misses and 29 conflicts. The revised order had none, so confident error rates cannot be compared.

For each case split agreement into at least four of five versus fewer. In that band use `(prior first hits + 1) / (prior cases + 2)` from strictly earlier seasons across both cohorts. Two cases lacked history and used .5 for scoring. All 250 original ranking positions reproduced. Added earlier seasons changed the original ten's revised Brier from .3091 in the [ten-only run](https://github.com/ehartye/frc-bot-compendium/tree/54e69b1/benchmarks/historical) to .2418. The report's `cohorts.original` and `cohorts.added` group scores after calibration.

**Performance check.** For shooters predict the median of prior tagged delivery mechanisms’ median observed video shot gaps. Compare with the median held-out playback gap. c02 predicted 0.474 s versus 0.240 s observed. c10 predicted 0.500 s versus 0.105 s. These intervals include feed timing and possible edits. They cannot establish recovery under load. The other 63 lack a scored comparison.

**Separate physics replay.** Before the 2025 cutoff, run the [DC motor check](../../docs/calibration.md) on team 6328’s public 2024 intake measurements. Voltage and torque current from each window, motor constants and gearing predict encoder speed. Fit one correction on three early windows and check three later ones. Both predictions landed within 5 rad/s twice, while mean absolute error increased from 3.65 to 3.83 rad/s after correction. Shared sensors and one match limit independence. This conditional speed check cannot validate pickup performance or rank the 65 solutions.

## Facilitate a design review

From a checkout of [Agent FRC](https://github.com/ehartye/agent-frc), run `node scripts/historical-benchmark.mjs /absolute/path/to/benchmarks/historical/report.json`. A facilitator holds the answers. Pass only the emitted briefs to reviewers. Submit one JSON line per round following the [runner contract](https://github.com/ehartye/agent-frc/blob/main/scripts/historical-benchmark.mjs). Commit to conceptual alternatives and a preliminary selection with confidence, risk and a test before opening assistance. Repeat with earlier evidence. Keep any transcripts in a temporary benchmark directory outside robot projects.

**Earlier pilot.** One AI reviewer completed each pair in order. The first 50 outcomes became visible after both choices were locked and before the extra 15. We verified that both sets of briefs and choices for the first 50 stayed unchanged. This is a sequential demonstration with potential recall, archive familiarity and order effects.

| Stage | Unaided → assisted hits | Changed | Gained / lost | Brier ↓ | Misses at ≥80% confidence |
|---|---:|---:|---:|---:|---:|
| Conceptual shortlist | 60 → 61 | 49 | 1 / 0 | .070706 → .058211 | 5 → 4 |
| Preliminary selection | 47 → 54 | 10 | 8 / 1 | .166271 → .157323 | 0 → 7 |

Conceptual change includes reordering. Mean list length rose from 3.05 to 3.46, making coverage easier. The original ten stayed at eight hits at each stage. The added 55 rose from 52 to 53 conceptual and 39 to 46 preliminary hits. Within the last 15, coverage stayed at 14 and selections rose from 12 to 14. Preliminary Brier worsened on the first 50 (.179642 → .186984) even though it improved overall. These are reviewer estimates, separate from search confidence. A single reviewer cannot establish causal impact.

### Fresh paired review

One AI reviewer locked all unaided decisions before receiving examples, then locked the assisted decisions before scoring. Each conceptual list has three families. Both arms used the same 65 tasks. The reviewer estimated agreement with a cited family, using at least 90% for a near-direct implication and 80–89% for a strong match. Criteria were recorded after the unaided choices and before opening assistance.

| Stage | Hits | Changed | Gained / lost | Brier ↓ | At least 80% | Misses among those |
|---|---:|---:|---:|---:|---:|---:|
| Conceptual | 58 → 61 | 47 | 3 / 0 | .093683 → .057209 | 65 → 64 | 7 → 4 |
| Preliminary | 45 → 50 | 11 | 7 / 2 | .185843 → .167255 | 26 → 40 | 2 → 8 |

Preliminary gains were c12, c41, c47, c49, c50, c58 and c65. Losses were c14 and c39. The runner shows only names, IDs, seasons, types and sources. It omits physical comparisons, coverage and warnings. The two updated example lists (c04 and c56) explain none of these gains or losses. All seven original confident errors repeated, six still confident. Different reviewers or choices, fixed order and prior familiarity can affect results. This exercise cannot establish whether the new workbench guidance helps students.

## Reproduce

Use Python 3.14+ and the [local semantic model](../../README.md#optional-semantic-search). From the compendium root run `python tools/historical.py`. It requests an 8,192-token context with truncation disabled because a shorter server default rejected a batch. It needs Ollama on loopback, fails on semantic fallback and writes only this report. Run `python -m unittest discover -s tools -p test_historical.py` offline to verify the published cases and scores. Build with `python tools/build_site.py`.

Each cutoff rebuilds BM25 from strictly earlier seasons. Embeddings use only earlier examples with the selected functions. The model digest is in the report. This is a retrospective robot-season split with modern annotations and model knowledge. It cannot simulate exactly what was published at kickoff.

The brief uses season piece geometry, a practice constraint and illustrative tolerances. Search the constraint with the same function filter (acquire, deliver, drive, position or endgame), retaining tagged mechanisms with evidence. Hybrid uses the compendium’s keyword and semantic rank fusion. Numeric fit adds the mean design-fit score over requested numeric fields. Previous piece fit (`pieceBaseline`) instead adds the mean over all requested fields including shape, material and orientation. Missing fields score zero. Pick the best single handled piece per design by full fit. Numeric comparisons decay as 1/(1 + absolute error/tolerance). Only observed performance values qualify. These scores compare physical attributes and tolerances. They do not simulate hardware.

Earlier `pieceV32` and current `piece` add hybrid relevance to [the compatibility and diversity order](../../docs/fit/README.md#recommendation-order). Only the current order applies the first-choice conflict check. The historical pool retains tagged function matches even when no piece field matches, so sparse comparisons stay visible. Ties use ID because hybrid already considers grade. Labels enter only after ranking. Development reused the original ten cases, including an initial trial where requiring zero conflicts suppressed diversity when every candidate conflicted. Treat the measured gains as exploratory until independently tested.
