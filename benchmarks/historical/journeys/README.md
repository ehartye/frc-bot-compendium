# Phase 43 · What would we build at kickoff?

Each designer answered a student's question about one synthetic FRC game.
They could choose any available resources or work independently. All 12
designers offered resources tried at least one. **Four searched examples.
Every one of those four had to correct the job category. None of the eight
with workbench access tried it.** The clearest next test is whether students
can find useful evidence and explain a design tradeoff without coaching.

These are single-turn AI responses. No students participated. We matched the
[student role](kickoff.py) and game across groups and used fresh disposable
folders, separate from POCs, saved designs and shared indexes. The inventory
listed available actions. No sequence, lookup or trace was required.
Isolation relied on instructions and restricted interfaces, without OS-level
separation. Designers reported no isolation exceptions. Some reported shell
profile startup errors. All sessions and their overhead remain included.

## What designers chose

Counts are distinct designers with at least one attempt out of those with
access. A dash means unavailable. Each successive group retained prior access.

| Group | Installed guidance | Examples | Workbench | Wiki |
|---|---:|---:|---:|---:|
| A general AI | — | — | — | — |
| B adds agent-frc 0.233.1 | 4/4 | — | — | — |
| C adds compendium and workbench | 3/4 | 1/4 | 0/4 | — |
| D adds restricted FRC wiki | 4/4 | 3/4 | 0/4 | 4/4 |

The first recorded actions were 10 guide reads, one lookup and one wiki
search. The [26 receipts](evidence/runtime/) exclude inventory exposure.
Some actions ran in batches. Later actions can follow guidance or an error,
so counting each as an independent choice would overstate uptake.

* **Guidance.** All 13 reads succeeded. Nine opened conceptual design, three
  game-to-robot strategy and one mechanical readiness. No compendium guide,
  project gate, compilation or workbench command ran. These sessions sampled
  installed materials through a local interface. They do not test native
  plugin discovery or completion of a gated design workflow.
* **Examples.** The menu said JOB without listing the accepted categories.
  First calls failed with exit 2. The error named the choices. Designers
  changed scoring to deliver, balls to transfer, launcher to deliver and
  vertical to position. Each retry returned five BM25 hits. Local Ollama
  was unavailable to these calls. No hybrid retry was observed.
* **Wiki.** Five lexical searches through wiki-master 0.110.0 succeeded
  against [nine engineering pages](evidence/runtime/index.json). Three
  elevator searches returned nothing. Only [S1](evidence/runtime/p13.json)
  and [S3](evidence/runtime/p15.json) found passages, three and four
  respectively. S1's [compression trials and speed checks](study/designs/p13.md)
  and S3's [feed readiness checks](study/designs/p15.md) align with returned
  material. The receipts cannot establish what changed or whether a
  particular example informed the design.

Show the job choices in the next study inventory. Check the restricted set
for elevator coverage before interpreting missed searches. Before adding
features, pilot with consenting students and measure discovery, time to
useful evidence, independent explanation and ability to run a first test.

## What the judges saw

Three fresh AI judges each saw 16 proposals grouped by game in independent
random orders, without group labels, assignments or receipts. The
[protocol](protocol.md) kept the seven weighted quality dimensions separate
from student explainability. Each cell below averages three scores out of 100.

| Game and student | A | B | C | D | D − A |
|---|---:|---:|---:|---:|---:|
| S1 first-year | 84.17 | 84.17 | 82.92 | 96.67 | +12.50 |
| S2 returning | 91.25 | 79.58 | 85.00 | 84.17 | −7.08 |
| S3 subsystem lead | 84.17 | 87.92 | 87.50 | 76.25 | −7.92 |
| S4 first-year | 66.67 | 88.75 | 79.17 | 84.58 | +17.92 |
| **Quality / 100** | **81.56** | **85.10** | **83.65** | **85.42** | **+3.85** |
| Explainability / 4 | 3.92 | 4.00 | 3.92 | 3.83 | −0.08 |

On Switchyard, [A](study/designs/p01.md) planned two resets. After the first,
two high deliveries leave a third slot open, so the next reset needs another
partner delivery. [D](study/designs/p16.md) priced one useful reset but left
two seconds to park after a 34-second run against a four-second allowance.
A mentor could test both plans with a match clock and three bin markers.

Omitting Switchyard reverses D minus A to −0.83. Across omissions the range
was −0.83 to +7.78. Ten of 16 paired sign swaps gave at least as large an
absolute difference. Judges' D minus A estimates were +6.56, +4.69 and +0.31.
Mean absolute pairwise disagreement was 5.36 points. Secondary contrasts were
B − A +3.54, C − B −1.46, D − C +1.77 and C − A +2.08. See
[dimensions and sensitivity](study/results.json) and [reasons](study/reviews/).

Explainability hit a ceiling with 44 of 48 ratings at four. One judge gave
S1 D full quality marks but thought a rookie might need help interpreting
wheel recovery. One design per game and condition, confounded game and
audience, possible style cues and same-model judges limit inference. The
results cannot isolate tool effects or establish learning or physical success.

## Time and tokens

Per-designer means, rounded independently. Total includes all input plus
output. Cached tokens are part of input. Fresh counts uncached input plus
output. The last two columns divide summed quality points by session minutes
or thousands of total tokens. These descriptive ratios do not measure price.

| Group | Seconds | Total | Cached | Fresh | Points/min | Points/1k |
|---|---:|---:|---:|---:|---:|---:|
| A | 94.93 | 197,255 | 187,795 | 9,461 | 51.55 | 0.413 |
| B | 102.35 | 249,616 | 236,471 | 13,145 | 49.89 | 0.341 |
| C | 103.94 | 250,911 | 238,526 | 12,385 | 48.28 | 0.333 |
| D | 113.48 | 276,725 | 263,062 | 13,663 | 45.16 | 0.309 |

[Designers](evidence/designers.json) used 3,898,026 total tokens including
3,703,414 cached and 194,612 fresh. Sessions summed to 1,658.829 seconds
across 646.550 wall seconds with up to three concurrent. Measurement includes
repeated context, coordination calls inside each turn, retries and reporting.
External setup and orchestration are excluded. [Judges](evidence/judges.json)
used 998,073 tokens and 293.674 session seconds separately. See
[sums, medians, spans and throughput](study/resources.json). Sessions used
gpt-6.3-astra at medium effort. No resumed or missing sessions.

The [Phase 42 repeat](../metered/) required specific workflows and structured
handoffs. C now includes workbench access and D adds the wiki. Same games
and provider hashes do not make cross-run differences causal.

## Offline replay

From this directory with Python 3.14 or newer, run both commands.

~~~sh
python -B -m unittest discover
python -B journey.py verify
~~~

Replay uses only committed data. It restores mixed submission line endings
for the original receipt hashes, checks normalized locks, reconstructs judge
packets, validates all ratings and counters and recomputes both reports.
Tests check access boundaries and receipt counts. Private project files,
wiki bodies and session logs are excluded.

For a fresh study use a separate checkout and empty output locations.
[kickoff.py](kickoff.py) prepares briefs under ROOT/projects. The command
`python -B resources.py prepare ROOT/projects FRC_VAULT` requires the pinned
installed plugins, a local provider build and the selected FRC reference
pages. Archive with `python -B resources.py archive ROOT/projects` after
checking all submitted hashes. Record each original hash and CRLF line
numbers in evidence/submissions.json. Run `python -B journey.py freeze ROOT`
before releasing each private judges/jNN/packet.json. After all ratings
are locked run `python -B journey.py accept ROOT`. Capture scoped counters
using `python -B counters.py PARENT_UUID designers` and the same command
with judges. Run `python -B journey.py score` once before verification.
These collection steps depend on local host integrations. Existing archives
are protected against replacement.
