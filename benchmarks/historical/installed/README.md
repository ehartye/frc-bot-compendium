# Phase 42 · Installed agent-frc benchmark

On 2027-01-01, 16 fresh AI designers each handled one synthetic game in one condition. Three independent AI judges scored the same anonymous planning handoffs. **The full workflow averaged 2.08 points below unaided design** across four games. Omitting Switchyard reverses the sign. This small panel provides no reliable ordering of the tools.

## Blind scores out of 100

| Game | A unaided | B installed plugin | C adds research | D also adds workbench | D − A |
|---|---:|---:|---:|---:|---:|
| S1 Granary | 81.25 | 82.50 | 82.50 | 75.00 | −6.25 |
| S2 Mosaic | 77.50 | 87.08 | 92.92 | 85.83 | +8.33 |
| S3 Tide Clock | 75.00 | 77.92 | 67.50 | 82.50 | +7.50 |
| S4 Switchyard | 89.58 | 80.42 | 85.83 | 71.67 | −17.92 |
| Mean | 80.83 | 81.98 | 82.19 | 78.75 | −2.08 |

| Contrast | Mean | Judge 1 | Judge 2 | Judge 3 | Omit one game, min to max |
|---|---:|---:|---:|---:|---:|
| D − A | −2.08 | −3.13 | −3.75 | +0.63 | −5.56 to +3.19 |
| B − A | +1.15 | +1.56 | −1.88 | +3.75 | −1.67 to +4.58 |
| C − B | +0.21 | −2.81 | −0.31 | +3.75 | −1.67 to +3.75 |
| D − C | −3.44 | −1.88 | −1.56 | −6.88 | −9.58 to +0.14 |
| C − A | +1.35 | −1.25 | −2.19 | +7.50 | −3.33 to +4.31 |

The [preregistered](protocol.md) two-sided D/A swap tail was 14/16 (.875). Judges differed by 5.26 points per proposal on average across pairs. See [full results](study/results.json) for dimension means on the 0–4 scale, individual scores and paired differences. Geometry averaged 2.83, 3.42, 3.33 and 2.58 in A through D. Each cell had one designer. The 48 reviews share designs, model biases and selected games. Style could reveal assistance. Tool effort varied. These estimates cannot predict student outcomes, physical performance or the effect of adding a tool to the same locked design.

## What the judges saw

* **Mosaic.** [D](study/designs/p10.json) compared five high deliveries with six low ones and specified a switch below 68% high completion. Judges credited the crossover and loaded drive or lift estimates. They wanted a loaded bounce test for the 60 mm tunnel margin. [C](study/designs/p03.json) refined elevator placement research toward cascade synchronization. Tensioner and crossbar examples informed service access and shaft packaging. Judges valued contact-controlled insertion and loaded brake tests.
* **Tide Clock.** [C](study/designs/p02.json) relied on seven recovered rebounds without establishing their supply. [D](study/designs/p15.json) accounted for flight time at window closure and proposed matched ground trials. Continued supply still constrained both plans.
* **Switchyard.** [D](study/designs/p16.json) shifted from positioning to retention after finding limited alignment evidence. Earlier grip failures motivated synchronized jaws. Its [workbench run](evidence/runtime/p16.json) screened 24 mast lift cases. The designer kept nominal leader 1 over reserve leader 7 for a small modeled gain from a second motor. All judges questioned how a 440 mm split floor could withdraw inside 740 mm without folding or nesting. [A](study/designs/p01.json) protected time for parking and priced a blocked reset. Pair each component sweep with a full motion clearance check and a timed fallback trial.

## What actually ran

The [assignments](assignments.json) used only the common text and S1–S4 briefs from [Phase 40](../architecture/games.json). Designers had separate working directories and instructions forbidding prior solutions, peers, POCs, external evidence and saved projects. Isolation was procedural. A used general reasoning only. B–D read installed project setup, conceptual and preliminary design guidance, scaffold instructions and gate status. The unmodified installed agent-frc 0.233.1 initialized twelve disposable robot repositories. All lacked CP1 approval. No checkpoint advanced. All twelve separate scratch concept@1 proposals compiled through the installed module, including [one corrected face name](evidence/runtime/p14.json). No official preliminary review, physical tests or fabricated approvals entered the scores.

The shared discovery index was stale at preflight. A private [index](evidence/runtime/index.json) used 2,569 embeddings and the pinned model digest. The harness cleared inherited FRC_EXAMPLE_PROVIDER and translated isolated TOML settings into that environment variable for C/D. This exercised the installed consumer with a configuration bridge. Native host settings discovery remains untested. All four B controls reported no provider.

C/D read the installed compendium skill and design-fit guide. Each made two targeted lookups with refinement plus a task-only fit before 2027. All 16 sandbox lookups returned keyword fallback when local Ollama was unavailable. Authorized identical retries returned hybrid results. All four D sessions additionally used installed design-fit suggestions and conceptual workbench searches with robustness bounds. They screened 6, 6, 16 and 24 cases in game order at 144 samples each. These are modeled scenarios. Research examples influenced proposals without establishing transfer. The [runtime evidence](evidence/runtime/) retains commands, selected installed hashes, inputs, output digests and redacted projections. Full raw outputs stayed private.

## Reproduce

From this directory, with Python 3.14 or newer, run `python -B test_protocol.py` and `python -B review.py verify`. Verification checks design, key and rating locks, reconstructs packet hashes and recomputes the stored analysis. [Raw handoff digests](handoffs.sha256.json) identify the original submissions before normalizing JSON. Judges recovered initial display truncation by rereading sections before locking ratings. No scores were excluded.

For a fresh run copy the Python scripts in this directory and assignments.json into an empty benchmarks/historical/installed directory in a separate workspace. Copy [games.json](../architecture/games.json) to the same relative location in that workspace. Leave study and evidence absent so the run creates new locks. To inspect the original preregistration (e257bf2) and pre-judging freeze (c8e1dda) after the squash merge, use `git fetch origin pull/75/head` and inspect the fetched history with `git log FETCH_HEAD`. Use Node 24.19.0, the installed plugin at its standard versioned cache path, and an empty private ROOT with a projects subfolder. Extract `git archive --format=zip fa0e449a083535a89ae0e5f0b22aac8dee6964c8 tools data` into ROOT/projects/provider. Run `python -B tools/discovery.py build --semantic` there with the recorded Ollama model.

1. From this directory run `python -B runtime.py prepare ROOT/projects PLUGIN` then `python -B protocol.py prepare ROOT`. Substitute absolute paths. Assign one clean session per PROJECT under ROOT/projects. Read only its UTF-8 brief and assigned resources.
2. Use `python -B runtime.py PROJECT` followed by the assigned action. C/D use `lookup JOB TASK PIECE CONSTRAINT` twice with inspection and refinement, then `fit plan.json`. D adds `suggest plan.json` and `sweep grid.json` using the inspected suggestion with justified edits. B–D use `compile scratch.json`. Inspect each numbered output before proceeding. Preserve failures and document retries. Submit handoff.json and trace.md, run `python -B protocol.py check PROJECT`, record hashes and freeze submissions.
3. Run `python -B runtime.py archive ROOT/projects evidence/runtime`, then `python -B review.py freeze ROOT` and `python -B review.py packets ROOT`. Give each fresh judge only its packet under ROOT/judges. Lock ratings.json with `python -B review.py accept ROOT j01` and repeat for j02 and j03 before `python -B review.py score`. New sessions and random packet orders will vary.
