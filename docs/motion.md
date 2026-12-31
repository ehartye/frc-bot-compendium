# From a motion requirement to a prototype

Use Python 3.14 or newer from this checkout. The search reads the cited records offline. Begin with the input you actually know. Try the examples below with `--limit 1` for a short list or `--json` for structured results. Each limit applies per group.

## Filter the values

Run `python -B tools/discovery.py motion launch --range-m 3 --evidence reported --json`. Use [one value origin](../README.md#filter-individual-values) or omit the flag for all values. The standalone `tools/motion.py` accepts the same option. In an Agent FRC 0.228.0 or newer launch or lift request, add `"evidence":"reported"` alongside `"motion"`.

Filtered results echo `request.evidence`. Each sample in `reported` carries its own `evidence`, even when the origin is a command or estimate. The separate `evidence.grade` describes the mechanism. Every requested metric needs at least one eligible sample. Requiring both range and speed can leave no precedents even when range alone matches. Check original trial conditions. A matching endpoint remains a bound, and a model can still run without historical matches.

## Connect a preliminary design

Set `FRC_EXAMPLE_PROVIDER` in the agent environment to the absolute path of this checkout’s `tools/discovery.py`. This authorizes executing Python code, so use a checkout you trust. No database build is required for motion. The separate conceptual search still needs its index.

For a lift, save the following as `request.json`. Here the sketch sets the travel and the cycle plan sets the time. Use your active season for `before` and choose the margins before reviewing candidates.

```json
{
  "motion": "lift",
  "basis": "Sketch stroke and cycle time budget",
  "before": 2026,
  "travelM": 1.05, "travelTolM": 0.05,
  "timeS": 0.4, "timeTolS": 0.05
}
```

From an Agent FRC checkout with the preliminary motion script, run `node scripts/preliminary-motion.mjs request.json` with Node 22 or newer. To reuse a calculated dimension, place `design.json` containing `{"parameters":{"strokeMm":1050}}` beside the request and replace `1.05` with `{"file":"design.json","path":["parameters","strokeMm"],"unit":"mm"}`. Both give the same 1.05 m target. Check the cited stroke and time together, then have students choose which candidate to test under load.

To inspect the provider response directly from the compendium checkout, run

```sh
python tools/discovery.py motion lift --travel-m 1.05 --travel-tol-m 0.05 --time-s 0.4 --time-tol-s 0.05 --before 2026 --json
```

`discovery.py motion` and `motion.py` share the options below. JSON output is one object. Inspect `request`, `targets` and `tolerances` to check the inputs, `model` for calculated values, and `precedents` for grouped comparisons. Each hit includes `reported` observations with original facts and source URLs. Read `caution` and `prototype` before choosing a test. Invalid input exits with code 2 and a diagnostic on stderr. A valid query can return four empty groups. If the provider is unavailable, keep the requirement and record the evidence gap.

## Can we reach the target?

```sh
python tools/motion.py launch --range-m 4 --range-tol-m 0.5 --shape sphere
python tools/motion.py launch --range-m 3 --release-m 1 --height-m 2 --angle-deg 35 65 --max-speed-m-s 7 --entry-deg 30 40 --shape sphere
python tools/motion.py launch --range-m 4.5 --shape torus --before 2025
```

The first search finds [1678’s 2022 shooter](https://ehartye.github.io/frc-bot-compendium/2022/1678/#shooter). Its speed table spans 1 to 7 m. A 4 m shot lies inside that interval. Its success rate there is unknown. [2231’s 2025 end effector](https://ehartye.github.io/frc-bot-compendium/2025/2231/#end-effector) has a reported 2.3 m net shot outside this band. The mechanisms handled different balls. Compare diameter, mass, compliance and the points used to measure distance before selecting a design.

The second search supplies the horizontal distance and both center heights above the same floor. Gravity alone gives a minimum exit speed of about 6.39 m/s at 54.2° above horizontal, arriving 35.8° downward. The model solves

```text
rise = x tan(angle) - g x² / (2 speed² cos²(angle))
tan(entry down) = tan(angle) - 2 rise / x
```

It intersects the launch and entry bands with the speed cap and returns finite endpoints and the minimum-speed solution. Angles are in degrees strictly between −90 and 90. The default launch window is 0 to 89.9. A negative entry means rising. The model assumes a stationary release, a point projectile and g = 9.80665 m/s². It ignores drag, spin, obstacles, piece clearance and target geometry. An empty solution means the ideal constraints conflict. Historical leads remain visible for reconsidering the design. A tolerance changes retrieval only. It does not vary the model inputs.

The third search finds [6328’s 2024 shooter](https://ehartye.github.io/frc-bot-compendium/2024/6328/#shooter). Its hand-loaded prototype test at about 15 ft (4.572 m) is close to 4.5 m and outside 4 ± 0.5 m. Verify feed, launch conditions and variant. The mechanism’s operation grade covers separate evidence. No cited exit-speed measurement is currently tagged. Wheel RPM, surface speed, robot speed, hood travel and shots per second cannot substitute for it. Use `--speed-m-s` to compare an independently specified release speed against reported facts, and `--max-speed-m-s` to constrain the ideal solution.

## Can the lift cover the stroke in time?

```sh
python tools/motion.py lift --travel-m 1.05 --travel-tol-m 0.05 --time-s 0.4 --time-tol-s 0.05
```

[254’s 2023 elevator](https://ehartye.github.io/frc-bot-compendium/2023/254/#elevator) reports 41.5 in (1.0541 m) and 0.4 s. The requested average is 2.625 m/s. Check load, available acceleration, current, holding and repeated cycle times on a prototype. The broader extension search also includes arms. Use `--type guided-elevator` to require that exact annotation. This removes untagged elevators too.

## Compare a single performance figure

Run these directly through either Python command. The Agent FRC v0.200.0 preliminary request format accepts launch and lift only.

```sh
python tools/discovery.py motion performance shot-rate --target 2 --margin 0.2 --piece cargo
python tools/motion.py performance climb-time --target 5.5 --margin 0 --before 2023
python tools/motion.py performance vision-rate --target 25 --margin 2 --json
python tools/motion.py performance roller-speed --target 12.2 --margin 0.1 --before 2018 --include-unverified
```

| Metric | Unit for both target and margin | What to check |
| --- | --- | --- |
| `shot-rate` | pieces/s | Burst length, pauses, ball wear and whether the count covers makes or attempts |
| `vision-rate` | frames/s | Camera capture, pipeline throughput or accepted detections, resolution and processor |
| `drive-speed`, `roller-speed` | m/s | Chassis travel or roller surface speed, gear, load and reported ceilings |
| `angle-travel` | degrees | Joint, reference direction and whether the figure covers a full arc or one side |
| `climb-time`, `deploy-time`, `rotation-time`, `spinup-time`, `trigger-delay` | seconds | Start and stop events, mechanism revision, load and target speed |

`--margin` overrides the default relative tolerance for this metric. One metric per query keeps unrelated operating points separate. The result includes all cited observations of that metric on the mechanism. The closest is used for ranking. A near result can be an estimate. Read the source language alongside the JSON flags `approximate` and `endpoint_or_bound`, which use explicit qualifiers in the text. Absence of a qualifier does not establish a measurement method.

For example, [27�s launcher](https://ehartye.github.io/frc-bot-compendium/2022/27/#launcher-with-automatic-aim) claims two cargo in one second. Test repeated bursts before projecting a sustained rate. [118�s revised climb](https://ehartye.github.io/frc-bot-compendium/2022/118/#climb-rotary-joint) spans roughly five to six seconds. A 5.5 s query returns interval overlap, even with a zero margin. [254�s 2017 intake](https://ehartye.github.io/frc-bot-compendium/2017/254/#fuel-intake) specifies 40 ft/s (12.192 m/s) at the roller. Use the unverified switch to inspect that grade D specification.

For launch research, `launch --range-m 9 --include-unverified` also surfaces [6328�s long-distance control table](https://ehartye.github.io/frc-bot-compendium/2024/6328/#arm-angle-by-distance). Its predicted robot position and separate target define a calibration interval. Keep it separate from the shorter hand-loaded shooter trial.

## Reading a shortlist

- The default tolerance is 15% of each requested scalar. Change it with `--tolerance 0.1` or override individual margins with `--range-tol-m`, `--speed-tol-m-s`, `--travel-tol-m` and `--time-tol-s`. Launch angle uses the explicit band. Signed differences are reported minus requested.
- Near means all requested comparable measurements fall within tolerance. Partial includes a close value alongside missing data, a nearby bound or an overlapping reported interval. Outside means a reported point misses tolerance. Context includes related types and inconclusive bounds. Read each cited qualifier. A time under 1 s does not establish 0.4 s. Targets at different heights, loads or revisions can share the same numeric values.
- Within each group, prioritize stronger evidence grades, then more close measurements, smaller relative gaps and stable IDs. The default includes grades A through C. Use `--include-unverified` to inspect weaker leads. Grades describe the cited mechanism, never the new proposal. Check the linked observation before claiming operation.
- `--piece cargo`, `--shape sphere`, `--type flywheel-launcher` and `--before 2026` are strict filters. The cutoff excludes the named season and later robots. A retrospective source can postdate kickoff. No matches means insufficient indexed evidence under these filters.
- Compare controlled trials with the actual piece or payload. Record failures as well as successes, and check season rules independently.
