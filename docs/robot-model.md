# Robot model and story format

The owner approved the original record model on 2026-11-25. Every robot gets a page, including robots with limited public evidence. Design types and curated season selections extend the model.

## Who this is for

The main reader is a model helping a student design a robot with agent-frc. At some step it needs to ask "who has solved this before, how, what did it cost them, and where can I look at it?" The compendium answers with **design examples**. People can browse the same records as a website, organized by season.

An example is a precedent to study, not a design to copy. It shows what one team did under one season's rules. A model must check its own season's rules and requirements before using an idea.

## Two records

**Season record** (`data/seasons/<year>.json`): the game pieces with their shape and size, the phases of a match, and the scoring objectives, each with an id. FIRST manuals are cited by link and restated in our words.

**Robot record** (`data/robots/<year>/<team>.json`): one robot in one season.

| Part | What it holds |
|---|---|
| Identity and results | Team, robot name, variant, championship rank and record. A robot outside the championship top 20 carries `results.added` (why and rank) and a note; one that did not play in a championship division has no division or rank. Curated seasons carry a `ranking` method, note and source on the season and cited `results.selection` explanations on each robot. The separate 2020 supplement also records `results.shortened` with a season-only rank and qualification count. See [selection and reproduction](selection.md) |
| Story | Six beats, the same for every robot |
| Mechanisms | Each filed under the functions it performs, with the problem it solves, its facts and its cost |
| Decisions | What the team chose, why, instead of what, and what it cost |
| Assets | Where CAD, graphics, documents and code are, with format and whether we opened it |

## Functions

Function names follow the stages agent-frc already uses to walk one game piece through a match, so a model can search with the words of the step it is on.

| Function | Question it answers |
|---|---|
| `drive` | How does the robot move? |
| `acquire` | How does it get a piece, and from where? |
| `retain` | How does it hold a piece securely? |
| `transfer` | How does a piece move or turn between acquire and deliver? |
| `position` | How does it reach or aim? |
| `deliver` | How does the piece leave and score? |
| `endgame` | How does it earn endgame points? |
| `sense` | How does it know where it and the piece are, and what is automated? |
| `structure` | What packaging, frame or weight choice makes the rest possible? |

## Design types

The free-text `type` describes the team's design. The controlled vocabulary in [mechanism-types.json](../data/mechanism-types.json) describes the mechanism's physical, sensing or control principle. A guided elevator can position a gripper in one game and help lift the robot in another.

A mechanism's `design_types` array can include multiple types. Each assignment is an object with an `id` and one or more zero-based indexes into that mechanism's `facts` list. For example, `{"id": "cascade-elevator", "facts": [0]}` says that the first fact supports the cascade elevator label. The compiled index exports `type_ids` for filtering and `design_types` with the cited text, basis and source URLs. Keep the type assignments current when editing or reordering facts.

Use an empty array when the cited facts do not identify a type in the vocabulary. All mechanisms remain searchable by their functions and free text. The type pages show only examples that carry the selected ID.

## Design examples

Every mechanism and every decision is one example with a stable id, such as `2025-254/end-effector`. An example carries:

- the function, season, game pieces and objectives it serves
- the problem it solves and the solution, in the team's terms
- its numbers, with units
- what it cost
- how good the evidence is, and how the robot placed
- where to study it: CAD, binder, code, video

A model can find examples with the CLI or the published index.

1. Run `python tools/compendium.py find --function deliver --text "align without stopping"`. Results are JSON, best match first. It matches words, with more weight on rare words and on a mechanism's name and the problem it solves; it does not know that two phrases mean the same thing, so try the terms teams use.
2. Run `python tools/compendium.py find --type guided-elevator --function position` to find the same design principle in multiple seasons. Use `python tools/compendium.py types` to list the IDs and definitions.
3. Fetch the published index by URL when it has no checkout: https://ehartye.github.io/frc-bot-compendium/llms.txt lists the files.

## The story: six beats, in this order

Word limits keep robots comparable.

| Beat | Question | Limit (words) |
|---|---|---|
| 1. The bet | What one idea was this robot built around? | 35 |
| 2. The demand | Which of the season's objectives did the team put first, and why? | 70 |
| 3. The match | Auto, one full cycle from acquire to reset, endgame, and the fallback | 60 each |
| 4. What it gave up | What the bet cost: capability, time, weight, risk | 70 |
| 5. What changed | Redesigns, removed mechanisms, lessons during or after the season | 70 |
| 6. The outcome | What happened on the field, from the record | 50 |

A beat with no evidence gets no heading. The page lists those beats once, in "What isn't public", with the searches that were run.

## Evidence rules

Every statement carries a basis and its sources.

| Basis | Meaning |
|---|---|
| `team` | The team said it |
| `observer` | Someone else said it (a commenter, interviewer or reporter) |
| `record` | A results service or rules document records it |
| `inference` | Our reading. It must name the sources it rests on |

- A fact with a number carries its unit.
- "The team says it does not publish this" is different from "we did not find it", and each is recorded as what it is.
- An asset is a location, a format, and one of: `opened`, `listed` (seen on a page, not opened) or `withheld` (the team says it does not publish it). Nothing is downloaded or rehosted.
- Fusion is claimed only when the link is an Autodesk share link.

## Engineering search

Each season piece keeps the original shape, size and compliance from the season manual. The optional `physical` object supplies a normalized `shape`, named `dimensions_mm` and, when stated, `material`. Convert inches at 25.4 mm per inch. Preserve tolerances separately and keep qualifiers in the original size text. A converted nominal or approximate value carries no additional precision. For example, 2019 cargo has a 330.2 mm diameter with a ±12.7 mm tolerance. Compare pieces by season as well as ID.

An optional mechanism `engineering` object uses [controlled terms](../data/engineering.json). Each of these arrays holds entries such as `{"id":"double-intake","facts":[0,2]}`.

| Field | Question |
|---|---|
| `problems` | What job or constraint motivated the design? |
| `conditions` | Under what circumstances does it operate? |
| `patterns` | What reusable approach addresses the problem? |
| `failures` | What can go wrong, including hazards explicitly guarded against? |

These tags are editorial interpretations. Read the linked facts to distinguish an observed failure from a preventive design feature. A missing field means unclassified or unknown. Existing `design_types` identify physical or control principles. Keep specific problem and tradeoff statements in `solves` and `cost`, with their own sources and basis. Mark a derived interpretation as `inference`.

`metrics` entries such as `{"id":"pickup-rotation","fact":0}` point to one numeric fact with a unit. Read its text for bounds, test conditions, estimates and whether the number is theoretical. For all engineering fields, indexes start at zero within the same mechanism's `facts`. In exported examples use `[c for c in example["claims"] if c["part"] == "fact"]` to resolve them to statements, bases and source URLs. Check references after reordering or editing facts.

For metrics with several possible origins, review the cited fact and add an optional `evidence` field to its metric entry. For example, Team 341’s 2025 drivebase has `{"id":"drive-speed","fact":6,"evidence":"reported"}` for a battery test. Its nominal maximum has no label and appears as Unverified. Use `reported` only for a team outcome, `command` for a setting or calibration, and `estimate` for an explicit estimate or model. Leave ambiguous claims untagged. Review both endpoints of a range. The allowed combinations live in `tools/compendium.py` under `REVIEWABLE_METRICS`.

The workbench derives labels for dedicated command, setting, simulation, CAD and free-speed metrics. Only an observer fact from a playback or supported telemetry metric can receive `observed`. Recheck the [value evidence](workbench.md#read-the-evidence-for-a-number) when editing a fact. Run `python tools/compendium.py check` to validate the assignments.

### Evidence grades

`evidence` records a `grade`, a nonempty `reason` and supporting `facts` indexes. Grade only the documented mechanism and version. Separate later experiments from competition results. A robot's ranking or an available CAD file cannot establish reliability.

| Grade | Support required |
|---|---|
| A | Measured performance under stated conditions. Preserve who reported it and the test limits. |
| B | Demonstrated repeated success, without a sufficiently specified performance measurement. |
| C | The mechanism operated. A single demonstration can qualify. |
| D | Documentation establishes the design. Operation remains unverified. |
| E | The interpretation depends on inference, for example from a still photo. |

For example, 2022 team 1706's competition controls establish operation of both intakes. Its off-season one-button change is a separate fact. The approximate 90° maximum pickup turn says nothing about pickup success rate. An ungraded record remains searchable. Validation checks structure and references. Reviewers must check that the cited facts support the tags and grade.

### Comparing evidence

Read the grade together with its reason and linked facts. The grade describes what the evidence can establish. A failed attempt can show that a mechanism operated. A team can also report a precise dimension, design target or free speed without demonstrating operation. A measurement of one subsystem applies only to that subsystem.

- [2022 team 1706](../data/robots/2022/1706.json) counted shooter makes and misses during teleop in one match. The grade applies to that sample. It does not predict a season average.
- [2024 team 1778](../data/robots/2024/1778.json) climbed in three matches with one climber removed. This supports repeated operation in that configuration.
- [2025 team 1678](../data/robots/2025/1678.json) gives two approximate climb times. Compare the championship configuration with the earlier version separately. Keep both metric references and read their timing limits before comparing them to another team.
- [2026 team 7769](../data/robots/2026/7769.json) describes a detachable climbing hook that was absent at Worlds. The hook design remains searchable even though that event cannot demonstrate its use.

The 2017–2026 review uses the cited facts already in the records. Additional sources may change a grade or fill gaps in the engineering tags. When adding facts, review the affected assessment and keep prototype, competition and off-season evidence distinguishable.

## Sources

A statement cites a source id from the record's own source table: title, public URL, publisher and date read. Records never contain private paths or notes.

The records in this repository are the originals, and the website is rendered from them.

## Still open

- Whether partner and alliance roles need their own field or stay in the match beat.
- How to show one robot that was rebuilt mid-season: version 1 uses the "what changed" beat and a `variant` field.
- How agent-frc reaches the index: a pointer in its design skills is a change to that plugin, not to this repository.
