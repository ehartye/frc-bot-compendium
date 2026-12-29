# Roller evidence from 2024–26

Of 57 grade D mechanisms on 35 robots at `c9bbd27`, two now have repeated pickups (B), 18 have evidence of operation (C) and 37 remain D. Four mechanisms gained searchable playback timings. Two others gained engineering specifications, the 6328 reduction and 7558 roller diameter. No individual target has an attributable roller encoder trace.

## Recheck the footage

Use the linked videos at the indicated presentation timestamps. Frame numbers start at zero. Values below use the difference in frame times before rounding. Allow the listed uncertainty **at each endpoint**. Editing, perspective and blur can add error. Compare like endpoints before setting a tolerance. These are playback seconds.

| Robot and test | Frames | Playback interval (s) | Difference (s) | Endpoint allowance |
| --- | ---: | --- | ---: | --- |
| [359](https://www.youtube.com/watch?v=_hxATpue968&t=42s) first floor note | 1266–1284 | 42.242–42.843 | 0.601 | 2 frames |
| [359](https://www.youtube.com/watch?v=_hxATpue968&t=46s) near rail | 1406–1424 | 46.914–47.514 | 0.601 | 2 frames |
| [2481](https://www.youtube.com/watch?v=NxCZMjOX7qA&t=18s) end first | 434–454 | 18.083–18.917 | 0.833 | 1 frame |
| [2481](https://www.youtube.com/watch?v=NxCZMjOX7qA&t=25s) oblique | 613–627 | 25.542–26.125 | 0.583 | 1 frame |
| [27](https://www.youtube.com/watch?v=VXgU9GQKOjM&t=115s) pair to next ball | 3469–3475 | 115.749–115.949 | 0.200 | 1 frame |
| [27](https://www.youtube.com/watch?v=VXgU9GQKOjM&t=115s) left to right | 3475–3477 | 115.949–116.016 | 0.067 | 1 frame |
| [9470](https://www.youtube.com/watch?v=XGmvdWVnzsw&t=19s) first two balls | 596–599 | 19.867–19.967 | 0.100 | 1 frame |

For 359, follow first apparent contact through the fold until the note is upright above the bumper. For 2481, follow contact through the ramp until the trailing edge enters the receiver at the mast. At 24 fps the second tube travels through in 14 frames versus 20 for the first. These two observations cannot establish an effect of orientation.

For shot spacing, follow rising centers at 854 × 480. Use row 100 for 27 and row 180 for 9470, measured from the top. Two balls can cross together on a wide shooter. Neither gap predicts sustained throughput. The [6800 pit test](https://www.youtube.com/watch?v=mPNj9xn-3dk&t=667s) shows the ball crossing the bed, but the folding bar hides first contact.

```sh
python tools/discovery.py motion performance playback-transfer-time --target .60 --margin .03
python tools/motion.py performance playback-shot-gap --target .10 --margin .02
python tools/motion.py performance intake-peak-torque-current --target 75 --margin 5
```

## Match telemetry on the associated intake

[6328's dead-axle report](https://www.chiefdelphi.com/t/442736/307) describes wobble in a 26-inch roller with 12:18 reduction. The [Q17 log](https://www.chiefdelphi.com/t/442736/283) records the intake motor. Search those readings on [Intake](../data/robots/2024/6328.json), outside the 57, without assigning that shaft speed or current to a particular roller.

Extract the WPILOG from the post and replay the [recipe](../examples/measure/rollers/intake-q17.json). It verifies the file hash. Use the 400 ms ending at each indicated rising edge of `/RollersSensors/ShooterStaged`. After the previously examined 312.271414 s edge, these are the enabled windows containing exactly 20 samples each for intake position, velocity and torque current. The sampling restriction excludes sparse windows. The stage flag supplies a common reference point. Load, actual contact and scoring remain unverified.

```sh
python tools/measure.py examples/measure/rollers/intake-q17.json --log local/q17.wpilog
```

| Edge (s) | Median encoder (rad/s) | Peak torque current (A) | Peak supply (A) | Supply samples | Median applied (V) | Largest torque sample gap (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 316.419769 | 239.52 | 70.67 | 52.62 | 19 | 8.89 | 28.3 |
| 336.771753 | 167.13 | 111.08 | 56.18 | 20 | 6.29 | 20.1 |
| 341.077653 | 128.66 | 82.88 | 54.12 | 20 | 5.33 | 22.7 |
| 345.618452 | 174.96 | 79.44 | 52.94 | 20 | 6.61 | 20.9 |
| 359.586788 | 247.19 | 61.35 | 53.50 | 20 | 8.63 | 40.0 |
| 384.653903 | 167.16 | 66.36 | 52.76 | 20 | 6.08 | 20.1 |

Read `/Intake/VelocityRadsPerSec`, `PositionRads`, `TorqueCurrentAmps`, `SupplyCurrentAmps` and `AppliedVoltage` under the same prefix. Peaks are the largest positive samples in each window. They can occur at different times and miss faster transients. The 111.08 A torque sample would overstate the corresponding supply peak by nearly a factor of two. Neither quantity is a continuous rating.

## Disposition by team

The table covers the original targets only. Follow the record links for the cited team reports and video locators. Review on 2026-12-29 included the [prior repository screen](modern-motion.md), the cached videos, five additional videos for 5940, 9470, 7558 and 6800, and GitHub code searches for `extension:wpilog` across 19 cited organizations. No additional log surfaced there. GitHub search can omit large or binary files. The public logs from 111 and 1731 describe other robots.

| Season and team | Upgraded | Still D and reason |
| --- | --- | --- |
| [2024 1323](../data/robots/2024/1323.json) | — | Under-bumper intake, tunnel and feeder, cannon. The Newton wide shot does not isolate their paths. |
| [2024 1706](../data/robots/2024/1706.json) | Front and back intakes C, one end only | The wall pickup hides the internal handoff. |
| [2024 1778](../data/robots/2024/1778.json) | Shooter C | — |
| [2024 1796](../data/robots/2024/1796.json) | Shooter C | Field wall obscures the intake and amp/trap rollers. |
| [2024 2056](../data/robots/2024/2056.json) | — | Under-bumper intake. Surface speed specification alone cannot show capture. |
| [2024 254](../data/robots/2024/254.json) | — | Feeder hidden below turret. |
| [2024 2590](../data/robots/2024/2590.json) | — | Roller intake. Team montage lacks a clear pickup. |
| [2024 2910](../data/robots/2024/2910.json) | Load-from-any-angle feed C | — |
| [2024 3467](../data/robots/2024/3467.json) | — | Stage. Shooter footage hides the beam break and internal transfer. |
| [2024 3478](../data/robots/2024/3478.json) | — | Intake, transfer and shooter. Referee and field structure obstruct the interview insert. |
| [2024 359](../data/robots/2024/359.json) | Intake B | — |
| [2024 4613](../data/robots/2024/4613.json) | Fixed shooter C | Regional intake. The reveal predates the longer chassis. |
| [2024 604](../data/robots/2024/604.json) | Launcher C | — |
| [2024 6328](../data/robots/2024/6328.json) | Dead-axle rollers C | — |
| [2025 1323](../data/robots/2025/1323.json) | — | Algae intake and end effector. Wide match views cannot isolate grip. |
| [2025 1678](../data/robots/2025/1678.json) | End effector C, coral | — |
| [2025 1706](../data/robots/2025/1706.json) | — | Algae intake. Match view cannot resolve entry at the roller. |
| [2025 2481](../data/robots/2025/2481.json) | Coral ground intake B | — |
| [2025 254](../data/robots/2025/254.json) | — | Indexer. Beam breaks and interior wheels hidden. |
| [2025 3683](../data/robots/2025/3683.json) | Gantry C, coral | — |
| [2025 5940](../data/robots/2025/5940.json) | — | L1 bar and indexer. Commentary inset does not isolate either. |
| [2025 604](../data/robots/2025/604.json) | — | Gripper. Clip follows loose coral in a funnel. |
| [2026 1114](../data/robots/2026/1114.json) | — | Intake and kicker bar. Field view obscures entry. |
| [2026 125](../data/robots/2026/125.json) | Championship drum intake C | — |
| [2026 1678](../data/robots/2026/1678.json) | — | Slapdown intake. Collision reports span revisions. |
| [2026 1690](../data/robots/2026/1690.json) | — | Intake, passive kicker, roller floor and vertical kicker. The inset shows a sweep but hides the pickup interface and interior. |
| [2026 1768](../data/robots/2026/1768.json) | — | Roller floor. Balls block the onboard view. |
| [2026 2046](../data/robots/2026/2046.json) | Revised indexer C | — |
| [2026 2056](../data/robots/2026/2056.json) | Hopper C, retention | Intake and singulator. The jam report predates tubing and the model view gives no transfer. |
| [2026 2481](../data/robots/2026/2481.json) | Intake C | — |
| [2026 27](../data/robots/2026/27.json) | Shooter C | Intake and roller floor/indexer. Onboard view begins inside and the path disappears beneath the pile. |
| [2026 6369](../data/robots/2026/6369.json) | — | Intake, rolling floor and transfer. The identifiable robot enters the shot loaded. |
| [2026 6800](../data/robots/2026/6800.json) | Indexer C | — |
| [2026 7558](../data/robots/2026/7558.json) | Indexer C and feeder C | — |
| [2026 9470](../data/robots/2026/9470.json) | Drum shooter C | Intake and hopper floor. The packed hopper obscures the feed path. |
