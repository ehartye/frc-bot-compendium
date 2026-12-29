# From a motion requirement to a prototype

Use Python 3.14 or newer from this checkout. The search reads the cited records offline. Begin with the input you actually know. Try the examples below with `--limit 1` for a short list or `--json` for structured results. Each limit applies per group.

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

## Reading a shortlist

- The default tolerance is 15% of each requested scalar. Change it with `--tolerance 0.1` or override individual margins with `--range-tol-m`, `--speed-tol-m-s`, `--travel-tol-m` and `--time-tol-s`. Launch angle uses the explicit band. Signed differences are reported minus requested.
- Near means all requested comparable measurements fall within tolerance. Partial includes a close value alongside missing data, a nearby bound or an overlapping reported interval. Outside means a reported point misses tolerance. Context includes related types and inconclusive bounds. Read each cited qualifier. A time under 1 s does not establish 0.4 s. Targets at different heights, loads or revisions can share the same numeric values.
- Within each group, prioritize stronger evidence grades, then more close measurements, smaller relative gaps and stable IDs. The default includes grades A through C. Use `--include-unverified` to inspect weaker leads. Grades describe the cited mechanism, never the new proposal. Check the linked observation before claiming operation.
- `--piece cargo`, `--shape sphere`, `--type flywheel-launcher` and `--before 2026` are strict filters. The cutoff excludes the named season and later robots. A retrospective source can postdate kickoff. No matches means insufficient indexed evidence under these filters.
- Compare controlled trials with the actual piece or payload. Record failures as well as successes, and check season rules independently.
