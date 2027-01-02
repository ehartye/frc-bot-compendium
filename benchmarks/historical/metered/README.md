# Phase 42 metered replication

**Adding research to the installed plugin changed the mean score by +0.42 points and added 106 seconds per proposal.** Adding workbench sizing then changed it by −2.08 points and added 10 seconds. Each comparison covers just four synthetic games. This run gives a clearer picture of resource use than of any quality advantage.

Sixteen new AI designers each received one game under the [frozen protocol](protocol.md). Three new blind AI judges independently scored all 16 handoffs. All 19 used gpt-6.3-astra at medium effort. The run took place January 1, 2027 local time (January 2 UTC). [Original Phase 42](../installed/) remains separate.

## Resource use per design

| Condition | Blind /100 | Mean tokens | Median tokens | Mean seconds | Median seconds | Calls |
|---|---:|---:|---:|---:|---:|---:|
| A unaided | 81.56 | 222,574 | 220,023.5 | 111.43 | 110.51 | 7.50 |
| B agent-frc 0.233.1 | 89.06 | 422,256 | 413,963 | 130.40 | 135.07 | 9.75 |
| C adds compendium research | 89.48 | 1,287,325 | 1,287,738.5 | 236.80 | 238.99 | 22.75 |
| D adds workbench sizing | 87.40 | 1,372,818 | 1,363,071 | 246.51 | 247.07 | 24.00 |

| Mean tokens | Input | Cached subset | Uncached input | Output | Uncached + output |
|---|---:|---:|---:|---:|---:|
| A | 219,862.75 | 210,675.50 | 9,187.25 | 2,711.25 | 11,898.50 |
| B | 418,823.50 | 387,641.25 | 31,182.25 | 3,432.75 | 34,615.00 |
| C | 1,282,536.75 | 1,226,017.75 | 56,519.00 | 4,788.25 | 61,307.25 |
| D | 1,367,467.25 | 1,312,108.50 | 55,358.75 | 5,350.50 | 60,709.25 |

[Session counters](evidence/designers.json) include repeated context, instructions, tools, retries and reporting. Calls count dispatched wrappers on average, including administrative calls. Each session's final cumulative input plus output matched its thread total. Cached input counts once and reasoning counts within output. Of 13,219,892 designer tokens, 12,545,772 were cached input. **D used 6.17 times A's total tokens and 2.21 times the time.** Excluding cached input narrows the token ratio to 5.10. D even used slightly less uncached input plus output than C. Neither measure estimates price.

| Four designs | Total tokens | Session seconds | Wall span (s) | Points/min | Points/1k tokens | Designs/hour |
|---|---:|---:|---:|---:|---:|---:|
| A | 890,296 | 445.739 | 609.968 | 43.92 | 0.366 | 32.31 |
| B | 1,689,025 | 521.606 | 609.745 | 40.98 | 0.211 | 27.61 |
| C | 5,149,300 | 947.201 | 892.517 | 22.67 | 0.070 | 15.20 |
| D | 5,491,271 | 986.058 | 710.229 | 21.27 | 0.064 | 14.60 |

[Rates](study/resources.json) divide summed scores or counts by total tokens or summed task durations. They favor short sessions and depend on the rubric. Start through completion includes in-session waiting. Up to three sessions ran concurrently across conditions. Their 2,900.604 seconds covered 1,125.394 wall seconds from first start to last finish. Group spans include scheduling gaps and overlap. They cannot be added.

Separate [judges](evidence/judges.json) consumed 1,073,294 tokens and 215.900 session seconds over 89.318 wall seconds. Preparing projects took about 17 seconds and building the index about 29 seconds. Setup, pilots, coordination, verification and publication are outside the designer and judge counts. No whole-operation token total was measured.

## Quality and uncertainty

| Game | A | B | C | D | D − A |
|---|---:|---:|---:|---:|---:|
| Granary | 78.75 | 93.33 | 84.17 | 92.92 | +14.17 |
| Mosaic | 92.92 | 86.25 | 92.92 | 90.42 | −2.50 |
| Tide Clock | 88.33 | 91.25 | 88.75 | 82.50 | −5.83 |
| Switchyard | 66.25 | 85.42 | 92.08 | 83.75 | +17.50 |
| Mean | 81.56 | 89.06 | 89.48 | 87.40 | +5.83 |
| Original mean | 80.83 | 81.98 | 82.19 | 78.75 | −2.08 |

The full workflow's advantage reversed direction between runs, including on each individual game. In this run judges estimated +6.56, +6.25 and +4.69 for D minus A. Leaving one game out gives +1.94 to +9.72. Eight of 16 paired swaps were at least as extreme in magnitude. Average absolute pairwise judge disagreement was 4.48 points. [Results](study/results.json) include every contrast and rubric dimension. Fresh judges, one designer per cell, shared model biases, differences in effort and recognizable styles limit comparisons across runs. No physical performance was measured.

On Switchyard, judges questioned how [A](study/designs/p01.json) could lower an extended key while requiring the carriage to retract during vertical motion. [C](study/designs/p14.json) accounted for partner opportunities, a retry and three sequential parks. Its second reset still depended on partners filling the first batch. This single game contributed 25.83 points to C's four-game sum of differences over A.

## Isolation and replay

Each session had a disposable directory and instructions excluding POCs, saved projects, peers, earlier solutions and outside research. Isolation relied on compliance. [Runtime receipts](evidence/runtime/) show twelve blocked CP1 gates and twelve successful provisional scratch compiles, including corrected face names for p14 and p16. No approvals advanced. The private 2,569-embedding index matched the original digest. Four B controls saw no provider. C/D used a private TOML-to-environment bridge. Native provider discovery remains untested. All 16 local keyword fallbacks required identical retries to get hybrid results. Timing includes those retries. All three judges reported complete exposure, including a UTF-8 reread by judge 2. No submissions were dropped.

From this directory run with Python 3.14 or newer, offline.

    python -B meter_test.py
    python -B test_replay.py
    python -B replay.py verify

Verification checks evidence and study locks, rebuilds packets and recomputes scores and usage from archived projections. It cannot independently authenticate private host logs. For a new run use the [original preparation steps](../installed/#reproduce) in a separate workspace. Keep the installed scripts in place and copy this directory's Python files to a fresh sibling metered directory. Record original submission hashes keyed by participant in handoffs.sha256.json. Run the original runtime archive command with destination metered/evidence/runtime. From metered run `python -B replay.py freeze ROOT` before review and `python -B replay.py accept ROOT` after all three submissions.

With single-turn child names m42p01 through m42p16 and m42j01 through m42j03, run `python -B meter.py --parent UUID --agents NAMES --out FILE` separately for each cohort. Supply the actual parent UUID and space-separated names. Write evidence/designers.json and evidence/judges.json. Collection depends on the local Codex schema. Run `python -B replay.py score` then verify. New results will vary.
