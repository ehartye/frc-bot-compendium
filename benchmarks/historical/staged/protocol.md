# Phase 41 preregistration

Can earlier robot examples improve an initial concept? Once that concept
is locked and independently reviewed, does engineering with sizing tools
change the architecture or improve preliminary analysis?

## Design and isolation

Use the eight simplified briefs, common team, job queries and public Phase
40 evidence modules at b6f115e. The study adapts Agent FRC 0.233.1 conceptual
and preliminary workflows to paper proposals. No real projects, private
providers, shared databases, web, extra calculators or participant scripts.
Only literal answer submission and assigned sequential reader commands.
No historical outcome comparisons or previous study answers in prompts.
Treat historical memory and retrospective publications as residual risks.

Randomly assign twelve fresh same-model designer sessions in equal cells
(Python 3.14 shuffle AAABBBCCCDDD, seed 41001). Each designer hands all eight
proposals to one fresh same-model engineer matched by index. A gets neither
intervention, B history only, C sizing only, D both. This gives six sessions
at each level of each factor, three per combination. No optional stopping,
replacement by score, score feedback or outcome-based exclusions.

1. Designers see no sizing, future assignment or later proposals. Lock all
   96 choices, including strategy, mechanisms, layout and fallback.
2. Three fresh independent same-model judges rate every initial architecture.
   Lock the entire panel before releasing any engineering prompt.
3. Engineers see only their corresponding locked architecture for the current
   brief, with the same history access. Fresh sessions prevent later-season
   exposure on revisit. All must check the concept quantitatively and restate
   a standalone architecture. Private change codes and reasons are self-reports.
   Manual review for A/B. C/D must run at least one successful live calculation
   per game using the site's envelope module via the Phase 40 size adapter.
   Tool access includes its limitations and extra effort. No compatibility,
   packaging, family or lessons tools.
4. Three new independent same-model judges rate every standalone architecture
   using the identical rubric and separately grade engineering. Never show
   initial records, changes, trace, queries, assignment or authorship. Final
   reviewers see both scored fields, so engineering quality may influence
   architecture ratings. Freeze before analysis.

Historical games always run 2022 through 2025 in order, then fictional games
shuffled with seed 41100 + zero-based designer index, same order at handoff.
History means Phase 40 B access in both stages. Use isolated in-memory SQLite
keyword search for the predefined jobs and optional participant queries,
up to three distinct mechanism tag bundles per query. Only robots strictly
earlier than the target year (2027 for fiction). No semantic service.

Use packets.py prompts, token generation and independent panel shuffles.
Each judge locks twelve ratings per game. The reader checks format and
cumulative seals before releasing the next batch. Allow corrections before
acceptance and resume interrupted sessions at first unlocked batch. Retain
accepted answers. Document deviations, any necessary redactions before
judging, and noncompliance. Access controls rely on instructions. Archive
packet hashes, raw files, seals, queries and output hashes at stage boundaries.

## Analysis

Use equal-weight 0–4 dimensions from packets.py, scaled to 100 separately
for architecture (first four) and engineering (last three). Average judges,
games and designer-engineer pairs equally. Analyze as assigned.

- Primary history effect on initial architecture, (B + D − A − C)/2.
- Primary sizing effect on architecture change (final minus initial),
  (C + D − A − B)/2 applied to paired changes.
- Secondary sizing effect on final engineering and share of architectures
  changed (any code except N). Report counts by domain and inspect reasons.
  Also show final architecture and simple effects within the other factor.

Report cell means and contrasts overall, by game and by historical/fictional
stratum. For overall contrasts enumerate all 20 × 20 balanced reallocations
of six pairs split three per level within each of the other factor's strata.
Compare absolute effects including ties under the sharp null. Assignment
units are sessions, never games or ratings. Show leave-one-pair and
leave-one-judge sensitivity with equal cell weights. Treat all comparisons
as exploratory with unadjusted two-sided tails. No winner threshold.
Discuss disagreement, length, practice, model dependence, panel drift,
engineer differences and possible attribution through style. These are
judgments of proposals, with no evidence of measured performance, approval,
safety, student outcomes or causal claims about real robots.
