# Phase 40 · From game requirements to robot architecture

Eight AI designers each chose an alliance role, scoring plan, mechanisms and
integration tests for eight games. Three blind AI judges each reviewed all
64 proposals. The largest difference appeared when compatibility checks and
workbench calculations joined earlier examples. Adding lessons made little
difference on average. **These are scores for written proposals.** No field
results, team approvals or measured robot performance came from this study.

## Scores out of 100

Each column averages two designers across the same games and judges.
[Game briefs and held-out records](games.json) use simplified rules, one team
budget and no starting robot. See the [frozen protocol](protocol.md) for
assignment, scoring anchors, exposure and limitations.

| Game | A unaided | B examples | C + checks and sizing | D + lessons |
|---|---:|---:|---:|---:|
| 2022 Rapid React | 78.96 | 84.17 | 86.25 | 94.17 |
| 2023 Charged Up | 77.08 | 81.88 | 88.96 | 88.54 |
| 2024 Crescendo | 78.54 | 79.79 | 91.88 | 87.71 |
| 2025 Reefscape | 78.96 | 81.88 | 90.83 | 95.42 |
| Historical | 78.39 | 81.93 | 89.48 | 91.46 |
| S1 Granary | 77.92 | 78.13 | 91.67 | 87.71 |
| S2 Mosaic | 83.33 | 80.21 | 93.54 | 90.63 |
| S3 Tide Clock | 83.96 | 82.29 | 92.92 | 92.29 |
| S4 Switchyard | 75.00 | 74.38 | 90.00 | 91.25 |
| Synthetic | 80.05 | 78.75 | 92.03 | 90.47 |
| **All** | **79.22** | **80.34** | **90.76** | **90.96** |

Differences use unrounded scores. Parentheses give the middle 95% of 20,000
paired game resamples, conditional on these designers and judges.

| Contrast | All | Historical | Synthetic |
|---|---:|---:|---:|
| **D − A, primary** | **11.74 (9.40, 14.22)** | 13.07 (10.31, 15.83) | 10.42 (7.81, 14.27) |
| B − A | 1.12 (−0.81, 3.07) | 3.54 (2.08, 5.00) | −1.30 (−2.50, −0.21) |
| C − B | 10.42 (7.42, 12.97) | 7.55 (3.80, 10.83) | 13.28 (11.35, 15.05) |
| D − C | 0.21 (−2.34, 3.07) | 1.98 (−2.29, 6.25) | −1.56 (−3.44, 0.31) |
| C − A | 11.54 (9.79, 13.13) | 11.09 (8.44, 12.97) | 11.98 (9.58, 14.38) |

**The assignment unit was the designer.** Among the six ways to divide the
four A and D designers into pairs, two gave an absolute gap at least as large
as observed (exact two-sided p = 1/3). Repeating games within those sessions
cannot resolve designer differences. The tasks were selected deliberately.
Blind judges may share training biases and recognize writing styles. All
historical games came first, so practice or fatigue could affect the comparison
with fictional games. The data cannot separate arithmetic, retrieval, effort
and architecture selection.

| Group | Designer means | Mean words | Performance | Mechanics | Selection | Integration | Build | Recovery | Tests |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | d01 81.46, d06 76.98 | 285.19 | 3.10 | 3.00 | 3.48 | 2.90 | 3.27 | 3.42 | 3.35 |
| B | d02 79.06, d05 81.61 | 292.75 | 2.96 | 2.90 | 3.67 | 3.15 | 3.44 | 3.50 | 3.58 |
| C | d03 87.60, d07 93.91 | 267.88 | 3.77 | 3.33 | 3.90 | 3.48 | 3.71 | 3.58 | 3.71 |
| D | d04 88.33, d08 93.59 | 267.50 | 3.63 | 3.56 | 3.90 | 3.69 | 3.48 | 3.56 | 3.56 |

The seven columns at right are mean ratings out of four. D proposals were
shorter than A by 17.69 whitespace words on average, excluding traces.
Performance, integration and mechanics contributed 3.26, 2.97 and 2.81
weighted points of the primary gap. Length is a descriptive check added
after scoring. The [complete results](summary.json) include all omissions,
proposal tokens, ratings and query usage. D − A ranged from 9.11 to 14.38
when dropping one designer and 11.25 to 12.42 when dropping one judge.
Individual judges gave D − A of 10.39, 12.11 and 12.73. D − C changed sign
across judges and when omitting individual designers.

| Judges | Exact dimension agreement | Within one | Mean absolute total gap | Pearson r |
|---|---:|---:|---:|---:|
| 1 and 2 | 59.82% | 99.33% | 8.55 | .641 |
| 1 and 3 | 62.28% | 100% | 7.34 | .665 |
| 2 and 3 | 67.63% | 99.78% | 4.61 | .729 |

## What designers chose

Each cell summarizes the pair in the designer order above. A single entry
denotes a shared priority. The notes below are post-review examples. The
historical robots were excluded for their own game and could appear as
earlier examples on later tasks. Outcome narratives stayed out of all
design and judging prompts. The robots' presence
on successful teams cannot establish that their design caused those results.

| Game | A | B | C | D |
|---|---|---|---|---|
| 2022 | Upper pairs, mid hang | Upper pairs, mid hang | Upper pairs, mid hang | Upper pairs, mid hang |
| 2023 | High cones and balance | Cubes and balance | Cubes and balance | Cubes and balance |
| 2024 | Amp support after auto / speaker and chain | Speaker and chain | Speaker and park | Speaker and chain / speaker and park |
| 2025 | Branches and park / L4 and deep cage | L4 and deep cage | Algae clearance and deep cage | Algae and deep cage / trough and deep cage |
| S1 | Six-ball upper bursts | Six-ball upper bursts | Six-ball upper bursts | Six-ball upper bursts |
| S2 | Shelf to high slots | Shelf to high slots | Shelf to high slots | Shelf to high slots |
| S3 | Paired shots and pad | Paired shots and pad | Paired shots and pad | Paired shots and pad |
| S4 | High preload and key duty | Keys and low pouches | Keys and low pouches | Keys and low pouches |

- **2022.** Team 254 combined two-ended pickup and moving turret shots.
  d08 scored 93.75 with a fixed hood and a simpler preload plan. Judges
  credited stored energy and hang torque, while one flagged the lost second
  auto shot.
- **2023.** Team 6036 paired cone station handling with a separate cube
  intake. d04 scored 87.50 specializing in cubes. Its short slide depended
  on shallow shelves, and stall margin left loaded lift speed uncertain.
- **2024.** Team 6328 routed notes to two exits and carried chain hooks.
  d07 scored 96.25 by focusing on the speaker and parking. Its six trips
  consumed roughly 123 seconds, leaving little time to wait for boosts.
- **2025.** Team 118 combined coral orientation, algae handling and climbing.
  d08 scored 97.92 with a trough conveyor and captive cage hooks, leaving
  branches to partners. A 65 kg robot at 0.45 m offset gave a double-static
  pitch moment near 574 Nm. Blocked trough access remained a major risk.
- **Granary.** d02 scored 69.58. Six indexed pockets on a telescoping belt
  needed a way to maintain tension and spacing as the path changed length.
  Testing the gate would leave magazine reliability unresolved.
- **Mosaic.** d08 scored 93.75. Swerve enabled lateral docking corrections,
  but integrating it alongside two lift drives competed with practice time.
- **Tide Clock.** d07 scored 97.08. Separating waiting, alignment and
  defense made five pairs credible. A single-shot fallback reduced the cost
  of a skewed cylinder. Sustained pad pressure still needed testing.

### The last 20 mm

Switchyard required a 150 mm key insertion. Both d05 (B, 64.17) and d07
(C, 95.42) cited the same earlier alignment example, 2023-1756. d05's grip
was 1.39 m high and 240 mm above the key bottom. Against a 1.10 m socket
that left a 50 mm gap. Lowering 180 mm gave only **130 mm** before release.
Two judges flagged this and one accepted the depth. d07 started 60 mm above
the socket and lowered 225 mm for **165 mm** of engagement. It also budgeted
waiting time and required 17 of 20 offset attempts within eight seconds.
The contrast illustrates why a reviewer should check final geometry, even
when two proposals share a strategy and a precedent.

## Exposure and replay

The paper workflow adapted Agent FRC 0.233.1 concept and preliminary guidance.
Designers used the same role, trade, budget and test prompts. They did not
run independent plugin projects or the interactive workbench. The study
read the public catalog at 89ad6a7, built isolated SQLite indices in memory
and used no POCs, personal storage or shared search databases. The cutoff
excludes robots from the target season and later, with 2027 for fiction.
Retrospective publications and model memory remain possible.

- Each assisted game preloaded three distinct mechanism bundles for each of
  four job queries, ranked by keyword BM25. C and D added piece conflicts,
  unknowns, counts and whole-robot family summaries. Every C and D proposal
  ran a sizing calculation using the site's actual envelope module. Logs
  contain 36 successful calls across 32 proposals. No designer requested
  extra search, co-packaging or lesson queries.
- D also saw three earlier team decisions and three mechanism failure
  annotations per game. These came from the catalog's indexed decision claims
  and risk-linked facts. An annotation can describe prevention. The traces
  report selective use. On Tide Clock d04 cited the 2021-6328 separately
  powered accelerator decision for independent recovery. On Mosaic d08
  borrowed 2025-2056 jam sensing but avoided twisting a rigid tile.
  Exposure does not prove that an example changed a design.
- Participants reported unrelated PowerShell profile errors on initial
  startup, then used profile-free commands. No revisions or excluded
  proposals. All eleven response file hashes matched the submitted records.
  [Raw lines, cumulative seals and queries](raw/) retain design traces
  separately from the text sent to judges. Each judge line identifies an
  anonymous token, seven ratings and a short explanation.

Use Python 3.14 and Node 24 from this directory. The tests and replay require
no network. The replay rebuilds both packet sets against [design](freeze.json)
and [judge](blind.json) fingerprints, verifies seals, reruns tool calls and
checks the archived summary. It does not regenerate AI opinions.

~~~sh
python -B -X utf8 -m unittest -v test_architecture
python -B -X utf8 score.py
~~~

To inspect an exact prompt, run python -B -X utf8 packets.py designers DEST
with a new scratch directory. Copy raw/d* into DEST/outputs and use the same
command with judges in place of designers to regenerate blind packets. See
[packets.py](packets.py) for randomized order and [evidence.py](evidence.py)
for tool access. The sequential reader enforces cumulative seals, while
participant instructions restrict access to the reader and assigned files.
