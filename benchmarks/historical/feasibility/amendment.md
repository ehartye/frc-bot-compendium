# Phase 37 amendment before fresh dispatch

The first eight sessions form a **pilot with incomplete exposure**. Preserve every
pilot response in [raw](raw/), [locks](locks.txt) and [scores](scores.json).
The pilot cannot estimate the effect of reading the assigned material. No pooling,
selective replacement or deletion. The repeat will live under `full/`.

## Pilot audit

After lock and initial scoring, each reviewer reported choosing decisions and
historical confidence manually. All used 99% for every screen, including deferrals,
to signal uniformly high confidence without individual calibration. Six used a
formatter for that constant and two entered it explicitly. This value was absent
from the instructions. Reviewers reported arithmetic aids and no automated
judgments. The following exposure limits are self-reports, not access logs.

| Session | Information shown during review |
|---|---|
| r01 | Reported reading prompts and tests with ratio displays. Full support exposure unconfirmed. |
| r02 | Omitted numbered warnings and truncated longer context. |
| r03 | Examples truncated to 160 characters. Warnings and references omitted. |
| r04 | One full supported brief, then batch views without warnings or references. |
| r05 | Included available counts, omitted individual examples, warnings and references in batches. |
| r06 | Example names and tags, partial preview of warnings. Batches omitted years, warnings and references. |
| r07 | Examples and truncated counts, preview of warnings. Batches omitted numbered warnings and references. |
| r08 | Initial examples and a supported preview, then counts or short snippets. Batch views omitted warnings and references. |

## Corrective replication

Use eight new isolated sessions of the same model on a separate board. Give no
access to pilot scores, keys, other packets, responses or project code. Keep
the [frozen protocol](protocol.md), packets, seeds, assignment, rubric, analyses
and scorer of commit 2da9bbb unchanged. Retain the same ordered token assignments
for reproducibility. This is a repeat on the same problems, not independent new tasks.

Each reviewer must read their entire unmodified packet, including every example,
warning, count, caveat, secondary reference and citation text before judging its
corresponding row. No browsing. Display five batches of 13 briefs with header on
the first batch. Split on double LF with Python universal newlines. The header is
block 0. Read slices [0:14], [14:27], [27:40], [40:53], [53:66] with an output
limit of 40,000 tokens per call (maximum batch size 28,795 UTF-8 bytes). Re-read
smaller intact blocks if any output truncates. Never substitute condensed views.
Only arithmetic aids for quantities, literal response formatting and format checks
are allowed. No automated selections, confidence defaults or pattern shortcuts.
Assess confidence separately for every decision. Repeated estimates are allowed.

Before grading, require a written attestation per reviewer of full reading and
method, alongside the response digest. Disclose omissions. Keep all locked rows
regardless of outcome. No grading until all eight files are locked. Interpret
effects as assignment to displayed evidence under self-reported exposure.
Reading does not establish use or understanding. A saturated screen cannot
establish the value or equivalence of the assistance packages.
