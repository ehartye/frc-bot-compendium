# Performance coverage from match footage and demonstrations

This page records the review ending at `79a8789`. See [mechanism coverage](mechanism-coverage.md) for the subsequent review and updated totals.

**All 14 robots that had only drivetrain measurements at `37b860d` now have a measured action beyond driving.** Frame review of 14 recordings added 36 playback intervals across 19 mechanism entries. Nine robots contributed multiple intervals. The 24 original drivetrain values remain searchable.

| Scope | Robots | Beyond drive | Drive only | Measured entries | Eligible entries | Values |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Remaining group | 14 | 0 → 14 | 14 → 0 | 14 → 33 | 46 → 56 | 24 → 60 |
| Whole site | 336 | 320 → 334 | 14 → 0 | 540 → 559 | 922 → 932 | 1,184 → 1,220 |

The table compares `37b860d` with this review using the default grade A–C performance search. **Beyond drive** counts robots with a measured mechanism whose function list differs from `[drive]`. **Measured entries** counts each mechanism once. **Eligible entries** includes unmeasured mechanisms. Ten newly observed entries qualify at grade C and nine existing entries gained measurements. All previous mechanism IDs and grades remain unchanged.

[2021-691](../data/robots/2021/691.json) and [2021-1912](../data/robots/2021/1912.json) still have no eligible performance values. They fall outside the drive-only group. At the end of that review, 373 eligible mechanisms lacked a performance value. The [mechanism follow-up](mechanism-coverage.md) tracks each one, including new measurements and remaining gaps.

## What the footage shows

- **Lift and release.** In 2015, 624 raises a container in two steps of about 0.40 and 0.47 s. In 2016, 1241’s two visible boulder releases take about 0.07 and 0.05 s. The orange hood hides the start of ball motion. These short intervals exclude flight and reloading.
- **Camera changes.** The first match reviewed for 6579 cuts into an ongoing cube lift. Another match shows the cube move and settle over 0.70 s before the broadcast switches angles. The following side view confirms the number and raised cube.
- **Repeated shots.** Eleven of the 36 values come from three sequences in 2910’s 2020 reveal. The gaps range from 0.23 to 0.44 s. Adjacent measurements share an endpoint. The edited demo shows multiple builds and contains strobe lighting. It cannot establish sustained match throughput.
- **Overlapping balls.** For 1114 in 2026, one pair crosses a rail side by side. The two intervals between visible groups use `playback-shot-group-gap`. Keep them separate from `playback-shot-gap`, which times individual balls.
- **Competition configuration.** For 973, the Newton qualification match shows the chassis rising in the hangar. An off-season demonstration shows a rebuilt robot. The measured climb belongs to the competition robot.

All 36 observations match their nominal values in default performance search with a 0.001 s margin. For example, this query finds the 6579 lift.

```sh
python -B tools/motion.py performance playback-lift-time --target 0.70 --margin 0.001 --limit 100
```

### Source index for the final 14

Times use minutes and seconds from the recording start. Links open just before the action. Each profile gives the landmarks. The ± allowance estimates frame selection and perspective uncertainty. It excludes playback edits and variation between attempts. Some actions overlap in time, so adding them together can overstate cycle time.

| Robot | Mechanism | Metric | Playback interval | Seconds |
| --- | --- | --- | --- | ---: |
| [2015-624](../data/robots/2015/624.json) | Stack lift | Lift | [0:50.98–0:51.38](https://www.youtube.com/watch?v=-q5Yj_8dUQQ&t=48s) | 0.40 ± 0.13 |
| [2015-624](../data/robots/2015/624.json) | Stack lift | Lift | [0:54.69–0:55.16](https://www.youtube.com/watch?v=-q5Yj_8dUQQ&t=52s) | 0.47 ± 0.13 |
| [2016-987](../data/robots/2016/987.json) | Launcher deployment | Deploy | [2:48.37–2:48.84](https://www.youtube.com/watch?v=Pwt9qeWAJSc&t=166s) | 0.47 ± 0.13 |
| [2016-1241](../data/robots/2016/1241.json) | Boulder release | Release | [1:50.36–1:50.43](https://www.youtube.com/watch?v=DUNAMLOl0ms&t=108s) | 0.07 ± 0.04 |
| [2016-1241](../data/robots/2016/1241.json) | Boulder release | Release | [2:07.69–2:07.74](https://www.youtube.com/watch?v=DUNAMLOl0ms&t=125s) | 0.05 ± 0.04 |
| [2016-1501](../data/robots/2016/1501.json) | Turret rotation | Deploy | [0:08.03–0:08.60](https://www.youtube.com/watch?v=A1tSdP6zuzw&t=6s) | 0.57 ± 0.10 |
| [2018-6579](../data/robots/2018/6579.json) | Cube lift | Lift | [0:10.51–0:11.21](https://www.youtube.com/watch?v=b59bem4UDpk&t=8s) | 0.70 ± 0.13 |
| [2020-2910](../data/robots/2020/2910.json) | Ball pickup | Transfer | [0:52.75–0:53.05](https://www.youtube.com/watch?v=MrewC-tz3x8&t=50s) | 0.30 ± 0.08 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:18.78–1:19.01](https://www.youtube.com/watch?v=MrewC-tz3x8&t=76s) | 0.23 ± 0.07 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:19.01–1:19.45](https://www.youtube.com/watch?v=MrewC-tz3x8&t=77s) | 0.44 ± 0.07 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:20.25–1:20.48](https://www.youtube.com/watch?v=MrewC-tz3x8&t=78s) | 0.23 ± 0.07 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:20.48–1:20.75](https://www.youtube.com/watch?v=MrewC-tz3x8&t=78s) | 0.27 ± 0.07 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:20.75–1:21.01](https://www.youtube.com/watch?v=MrewC-tz3x8&t=78s) | 0.26 ± 0.07 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:21.01–1:21.28](https://www.youtube.com/watch?v=MrewC-tz3x8&t=79s) | 0.27 ± 0.07 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:21.75–1:21.98](https://www.youtube.com/watch?v=MrewC-tz3x8&t=79s) | 0.23 ± 0.07 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:21.98–1:22.22](https://www.youtube.com/watch?v=MrewC-tz3x8&t=79s) | 0.24 ± 0.07 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:22.22–1:22.48](https://www.youtube.com/watch?v=MrewC-tz3x8&t=80s) | 0.26 ± 0.07 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:22.48–1:22.75](https://www.youtube.com/watch?v=MrewC-tz3x8&t=80s) | 0.27 ± 0.07 |
| [2020-2910](../data/robots/2020/2910.json) | Shot spacing | Shot gap | [1:22.75–1:23.02](https://www.youtube.com/watch?v=MrewC-tz3x8&t=80s) | 0.27 ± 0.07 |
| [2022-973](../data/robots/2022/973.json) | Hangar ascent | Climb | [2:30.32–2:31.92](https://www.youtube.com/watch?v=8koYdiTi4R8&t=148s) | 1.60 ± 0.17 |
| [2023-1678](../data/robots/2023/1678.json) | Cone lift | Lift | [0:00.10–0:01.50](https://youtube.com/watch?v=B4irVP8ofzM&t=0s) | 1.40 ± 0.12 |
| [2023-1678](../data/robots/2023/1678.json) | Intake | Retract | [0:06.20–0:06.80](https://youtube.com/watch?v=B4irVP8ofzM&t=4s) | 0.60 ± 0.10 |
| [2023-1678](../data/robots/2023/1678.json) | Intake | Retract | [0:13.73–0:14.27](https://youtube.com/watch?v=B4irVP8ofzM&t=11s) | 0.54 ± 0.10 |
| [2023-2056](../data/robots/2023/2056.json) | Arm | Lift | [0:24.43–0:24.93](https://www.youtube.com/watch?v=IfX5bYZahtg&t=22s) | 0.50 ± 0.10 |
| [2023-2056](../data/robots/2023/2056.json) | Arm | Lift | [0:30.03–0:30.43](https://www.youtube.com/watch?v=IfX5bYZahtg&t=28s) | 0.40 ± 0.10 |
| [2024-1706](../data/robots/2024/1706.json) | Climber | Climb | [1:10.40–1:11.10](https://www.youtube.com/watch?v=s1pZHbQDQNk&t=68s) | 0.70 ± 0.12 |
| [2024-1706](../data/robots/2024/1706.json) | Elevator and carriage | Lift | [1:10.87–1:11.53](https://www.youtube.com/watch?v=s1pZHbQDQNk&t=68s) | 0.66 ± 0.10 |
| [2024-1706](../data/robots/2024/1706.json) | Elevator and carriage | Retract | [1:13.73–1:14.43](https://www.youtube.com/watch?v=s1pZHbQDQNk&t=71s) | 0.70 ± 0.10 |
| [2024-1756](../data/robots/2024/1756.json) | Stage ascent | Climb | [7:38.49–7:39.36](https://www.youtube.com/watch?v=Vnbv20qEBwQ&t=456s) | 0.87 ± 0.12 |
| [2024-1756](../data/robots/2024/1756.json) | Launcher | Lift | [7:39.89–7:40.29](https://www.youtube.com/watch?v=Vnbv20qEBwQ&t=457s) | 0.40 ± 0.10 |
| [2024-2056](../data/robots/2024/2056.json) | Shooter | Deploy | [1:58.55–1:58.82](https://www.youtube.com/watch?v=H5Jgxo5VBJE&t=116s) | 0.27 ± 0.07 |
| [2025-1690](../data/robots/2025/1690.json) | Intake | Deploy | [0:22.32–0:22.59](https://www.youtube.com/watch?v=cR4SveW2Rjc&t=20s) | 0.27 ± 0.08 |
| [2025-1690](../data/robots/2025/1690.json) | Intake | Retract | [0:23.79–0:23.99](https://www.youtube.com/watch?v=cR4SveW2Rjc&t=21s) | 0.20 ± 0.07 |
| [2025-1690](../data/robots/2025/1690.json) | Differential elevator and arm | Deploy | [4:59.30–4:59.63](https://www.youtube.com/watch?v=cR4SveW2Rjc&t=297s) | 0.33 ± 0.09 |
| [2026-1114](../data/robots/2026/1114.json) | Roller elevator and drum shooter | Shot group gap | [5:17.03–5:17.27](https://www.youtube.com/watch?v=ksvuenS2gGY&t=315s) | 0.24 ± 0.06 |
| [2026-1114](../data/robots/2026/1114.json) | Roller elevator and drum shooter | Shot group gap | [5:17.27–5:17.33](https://www.youtube.com/watch?v=ksvuenS2gGY&t=315s) | 0.06 ± 0.05 |

## Previous follow-up at `37b860d`

**All 50 robots that gained only drive measurements in the previous review had a measurement for another mechanism.** Frame review of 39 recordings added 73 playback intervals on 57 mechanism entries. Eighteen robots contributed more than one interval. The 51 original drive measurements remain available.

## What the follow-up added

The [previous review](#previous-review-at-3056d43) identified 50 robot seasons with no grade A–C performance measurement at `d2d7921` and only drive measurements at `3056d43`. The table compares `3056d43` with the follow-up. **Beyond drive** counts robots with at least one measured mechanism whose function list differs from `[drive]`. **Drive only** excludes robots with no measurements. **Measured entries** counts mechanisms once regardless of the number of samples. **Eligible entries** includes all grade A–C mechanisms, even those without measurements.

| Season | Robots | Beyond drive | Drive only | Measured entries | Eligible entries | Values |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014 | 4 | 0 → 4 | 4 → 0 | 4 → 9 | 4 → 9 | 4 → 12 |
| 2015 | 12 | 0 → 12 | 12 → 0 | 12 → 24 | 12 → 24 | 12 → 30 |
| 2016 | 18 | 0 → 18 | 18 → 0 | 18 → 41 | 18 → 41 | 19 → 43 |
| 2019 | 8 | 0 → 8 | 8 → 0 | 8 → 16 | 11 → 19 | 8 → 17 |
| 2023 | 2 | 0 → 2 | 2 → 0 | 2 → 4 | 2 → 4 | 2 → 4 |
| 2024 | 3 | 0 → 3 | 3 → 0 | 3 → 7 | 7 → 11 | 3 → 7 |
| 2026 | 3 | 0 → 3 | 3 → 0 | 3 → 6 | 11 → 13 | 3 → 11 |
| Group | 50 | 0 → 50 | 50 → 0 | 50 → 107 | 65 → 121 | 51 → 124 |
| Whole site | 336 | 270 → 320 | 64 → 14 | 483 → 540 | 866 → 922 | 1,111 → 1,184 |

The count of measured entries grew by 57 and the eligible count by 56 because [7769’s shooter](../data/robots/2026/7769.json) already qualified. Across the site, 334 of 336 robot seasons still have at least one searchable measurement. [2021-691](../data/robots/2021/691.json) and [2021-1912](../data/robots/2021/1912.json) still have none. The 14 robots below already had drive-only coverage at `d2d7921`. These 14 fell outside the 50-robot group and are covered in the [final review](#source-index-for-the-final-14).

[2015-624](../data/robots/2015/624.json), [2016-1241](../data/robots/2016/1241.json), [2016-1501](../data/robots/2016/1501.json), [2016-987](../data/robots/2016/987.json), [2018-6579](../data/robots/2018/6579.json), [2020-2910](../data/robots/2020/2910.json), [2022-973](../data/robots/2022/973.json), [2023-1678](../data/robots/2023/1678.json), [2023-2056](../data/robots/2023/2056.json), [2024-1706](../data/robots/2024/1706.json), [2024-1756](../data/robots/2024/1756.json), [2024-2056](../data/robots/2024/2056.json), [2025-1690](../data/robots/2025/1690.json), [2026-1114](../data/robots/2026/1114.json).

### Reading the intervals

The additions comprise 21 lifts, 13 releases, 12 deployments, 11 retractions, eight gaps between shots, six climbs and two transfers. All 73 are approximate playback intervals and match their nominal values in grade A–C performance search with a margin of 0.001 s. Each linked profile gives the visible landmarks and an allowance for choosing frames. The source links start shortly before the action. These allowances do not account for retiming, variation between runs or changes in game conditions.

- **Launch and feed are different actions.** [254 in 2014](../data/robots/2014/254.json) shows three releases around 0.10 s each. Moving the left ball into the middle took about 0.97 s including a pause. A release ends at visible separation, before flight.
- **Check where a stroke begins.** [3478 in 2024](../data/robots/2024/3478.json) rises into view during a match insert. Only the visible part is timed. [1796](../data/robots/2024/1796.json) lifts the note and then the robot, which drops again. A timed ascent alone does not establish a successful climb.
- **Compare consecutive exits within a burst.** [7769 in 2026](../data/robots/2026/7769.json) shows gaps of 0.08 and 0.13 s with ±0.03 s allowances. The ranges overlap. Neither gap establishes sustained throughput. To find the shorter sample, run the following search and inspect the cited sequence.

```sh
python -B tools/motion.py performance playback-shot-gap --target 0.08 --margin 0.001 --limit 100
```

### Follow-up source index

Times use minutes and seconds from the beginning of each recording. Compare the action and load before comparing numbers.

#### 2014 follow-up

| Robot | Mechanism | Metric | Playback interval | Seconds |
| --- | --- | --- | --- | ---: |
| [2014-254](../data/robots/2014/254.json) | Ball launch | Release | [0:06.24–0:06.34](https://www.youtube.com/watch?v=qlROKvXr-gE&t=4s) | 0.10 ± 0.05 |
| [2014-254](../data/robots/2014/254.json) | Side ball transfer | Transfer | [0:06.44–0:07.41](https://www.youtube.com/watch?v=qlROKvXr-gE&t=4s) | 0.97 ± 0.12 |
| [2014-254](../data/robots/2014/254.json) | Ball launch | Release | [0:08.22–0:08.32](https://www.youtube.com/watch?v=qlROKvXr-gE&t=6s) | 0.10 ± 0.05 |
| [2014-254](../data/robots/2014/254.json) | Ball launch | Release | [0:10.38–0:10.48](https://www.youtube.com/watch?v=qlROKvXr-gE&t=8s) | 0.10 ± 0.05 |
| [2014-341](../data/robots/2014/341.json) | Loaded guide swing | Deploy | [0:19.79–0:19.99](https://www.youtube.com/watch?v=KNAYsoKdUSg&t=17s) | 0.20 ± 0.08 |
| [2014-469](../data/robots/2014/469.json) | Ball launch | Release | [1:34.46–1:34.63](https://www.youtube.com/watch?v=vyckOB3oYDY&t=92s) | 0.17 ± 0.06 |
| [2014-2056](../data/robots/2014/2056.json) | Ball launch | Release | [0:07.31–0:07.44](https://www.youtube.com/watch?v=vyckOB3oYDY&t=5s) | 0.13 ± 0.07 |
| [2014-2056](../data/robots/2014/2056.json) | Ball launch | Release | [0:11.31–0:11.44](https://www.youtube.com/watch?v=vyckOB3oYDY&t=9s) | 0.13 ± 0.07 |

#### 2015 follow-up

| Robot | Mechanism | Metric | Playback interval | Seconds |
| --- | --- | --- | --- | ---: |
| [2015-525](../data/robots/2015/525.json) | Stack lift | Lift | [1:42.70–1:43.27](https://www.youtube.com/watch?v=u2o0ZD1tBuo&t=100s) | 0.57 ± 0.13 |
| [2015-548](../data/robots/2015/548.json) | Stack lift | Lift | [1:13.01–1:13.54](https://www.youtube.com/watch?v=vSLSM9TB8FQ&t=71s) | 0.53 ± 0.14 |
| [2015-876](../data/robots/2015/876.json) | Stack lift | Lift | [0:53.70–0:54.50](https://www.youtube.com/watch?v=ivRUx-saqpg&t=51s) | 0.80 ± 0.19 |
| [2015-971](../data/robots/2015/971.json) | Stack lift | Lift | [3:02.22–3:02.62](https://www.youtube.com/watch?v=Wnvd6hD95hc&t=180s) | 0.40 ± 0.15 |
| [2015-971](../data/robots/2015/971.json) | Stack lift | Lift | [3:08.22–3:08.72](https://www.youtube.com/watch?v=Wnvd6hD95hc&t=186s) | 0.50 ± 0.15 |
| [2015-1114](../data/robots/2015/1114.json) | Stack lift | Lift | [2:51.91–2:52.41](https://www.youtube.com/watch?v=dROw-S8hG9w&t=169s) | 0.50 ± 0.18 |
| [2015-1114](../data/robots/2015/1114.json) | Stack lift | Lift | [2:54.11–2:54.57](https://www.youtube.com/watch?v=dROw-S8hG9w&t=172s) | 0.46 ± 0.18 |
| [2015-1678](../data/robots/2015/1678.json) | Stack lift | Lift | [0:30.21–0:31.01](https://www.youtube.com/watch?v=FMHQVwCFzHY&t=28s) | 0.80 ± 0.14 |
| [2015-1678](../data/robots/2015/1678.json) | Stack lift | Lift | [0:33.80–0:34.60](https://www.youtube.com/watch?v=FMHQVwCFzHY&t=31s) | 0.80 ± 0.14 |
| [2015-1678](../data/robots/2015/1678.json) | Stack lift | Lift | [0:38.00–0:38.81](https://www.youtube.com/watch?v=FMHQVwCFzHY&t=36s) | 0.81 ± 0.14 |
| [2015-1730](../data/robots/2015/1730.json) | Stack lift | Lift | [2:15.47–2:15.97](https://www.youtube.com/watch?v=dROw-S8hG9w&t=133s) | 0.50 ± 0.16 |
| [2015-2056](../data/robots/2015/2056.json) | Stack lift | Lift | [2:08.26–2:08.73](https://www.youtube.com/watch?v=dROw-S8hG9w&t=126s) | 0.47 ± 0.15 |
| [2015-2122](../data/robots/2015/2122.json) | Stack lift | Lift | [3:47.33–3:47.79](https://www.youtube.com/watch?v=UncAuUakOz4&t=225s) | 0.46 ± 0.17 |
| [2015-2122](../data/robots/2015/2122.json) | Stack lift | Lift | [3:52.90–3:53.47](https://www.youtube.com/watch?v=UncAuUakOz4&t=230s) | 0.57 ± 0.17 |
| [2015-2481](../data/robots/2015/2481.json) | Container placement | Transfer | [2:39.20–2:41.90](https://www.youtube.com/watch?v=ct-OoW3QmCw&t=157s) | 2.70 ± 0.24 |
| [2015-2836](../data/robots/2015/2836.json) | Stack lift | Lift | [0:44.40–0:45.40](https://www.youtube.com/watch?v=FaiUPX2uQHE&t=42s) | 1.00 ± 0.15 |
| [2015-2836](../data/robots/2015/2836.json) | Stack lift | Lift | [0:52.60–0:53.60](https://www.youtube.com/watch?v=FaiUPX2uQHE&t=50s) | 1.00 ± 0.15 |
| [2015-3130](../data/robots/2015/3130.json) | Stack lift | Lift | [0:52.23–0:52.70](https://www.youtube.com/watch?v=ybCm6GeEyDo&t=50s) | 0.47 ± 0.16 |

#### 2016 follow-up

| Robot | Mechanism | Metric | Playback interval | Seconds |
| --- | --- | --- | --- | ---: |
| [2016-67](../data/robots/2016/67.json) | Loaded arm deployment | Deploy | [0:10.74–0:11.44](https://www.youtube.com/watch?v=rW_qtkGeaX4&t=8s) | 0.70 ± 0.14 |
| [2016-67](../data/robots/2016/67.json) | Arm deployment | Deploy | [2:26.01–2:26.51](https://www.youtube.com/watch?v=rW_qtkGeaX4&t=144s) | 0.50 ± 0.13 |
| [2016-118](../data/robots/2016/118.json) | Boulder launch | Release | [0:13.25–0:13.38](https://www.youtube.com/watch?v=IWlHJCjMaaY&t=11s) | 0.13 ± 0.07 |
| [2016-133](../data/robots/2016/133.json) | Boulder launch | Release | [1:06.80–1:06.90](https://www.youtube.com/watch?v=IWlHJCjMaaY&t=64s) | 0.10 ± 0.05 |
| [2016-148](../data/robots/2016/148.json) | Boulder launch | Release | [0:23.06–0:23.19](https://www.youtube.com/watch?v=oXgF9xvqnXk&t=21s) | 0.13 ± 0.06 |
| [2016-179](../data/robots/2016/179.json) | Loaded arm stow | Retract | [0:05.34–0:05.67](https://www.youtube.com/watch?v=Dbi-ustBNXA&t=3s) | 0.33 ± 0.08 |
| [2016-195](../data/robots/2016/195.json) | Roller deployment | Deploy | [0:06.97–0:07.44](https://www.youtube.com/watch?v=rW_qtkGeaX4&t=4s) | 0.47 ± 0.09 |
| [2016-195](../data/robots/2016/195.json) | Frame stow | Retract | [0:14.71–0:14.95](https://www.youtube.com/watch?v=rW_qtkGeaX4&t=12s) | 0.24 ± 0.08 |
| [2016-254](../data/robots/2016/254.json) | Upper assembly stow | Retract | [0:04.34–0:04.87](https://www.youtube.com/watch?v=MdWC2Th7_hA&t=2s) | 0.53 ± 0.11 |
| [2016-365](../data/robots/2016/365.json) | Belt frame stow | Retract | [0:03.14–0:04.61](https://www.youtube.com/watch?v=DXS8h4Xynoc&t=1s) | 1.47 ± 0.17 |
| [2016-558](../data/robots/2016/558.json) | Loaded arm deployment | Deploy | [1:34.56–1:35.36](https://www.youtube.com/watch?v=DXS8h4Xynoc&t=92s) | 0.80 ± 0.12 |
| [2016-842](../data/robots/2016/842.json) | Outer frame deployment | Deploy | [0:04.77–0:05.30](https://www.youtube.com/watch?v=H2-GEUc5uE0&t=2s) | 0.53 ± 0.09 |
| [2016-842](../data/robots/2016/842.json) | Boulder launch | Release | [0:12.24–0:12.38](https://www.youtube.com/watch?v=H2-GEUc5uE0&t=10s) | 0.14 ± 0.06 |
| [2016-868](../data/robots/2016/868.json) | Tower ascent | Climb | [2:30.75–2:32.82](https://www.youtube.com/watch?v=YKXZ2bRqEkk&t=148s) | 2.07 ± 0.22 |
| [2016-971](../data/robots/2016/971.json) | Roller frame stow | Retract | [0:17.92–0:18.39](https://www.youtube.com/watch?v=oXgF9xvqnXk&t=15s) | 0.47 ± 0.10 |
| [2016-1024](../data/robots/2016/1024.json) | Twin rod stow | Retract | [0:27.16–0:27.83](https://www.youtube.com/watch?v=YKXZ2bRqEkk&t=25s) | 0.67 ± 0.10 |
| [2016-1024](../data/robots/2016/1024.json) | Boulder launch | Release | [0:28.76–0:28.90](https://www.youtube.com/watch?v=YKXZ2bRqEkk&t=26s) | 0.14 ± 0.06 |
| [2016-1678](../data/robots/2016/1678.json) | Tower ascent | Climb | [2:38.29–2:39.96](https://www.youtube.com/watch?v=oXgF9xvqnXk&t=156s) | 1.67 ± 0.21 |
| [2016-1690](../data/robots/2016/1690.json) | Loaded frame deployment | Deploy | [2:21.34–2:22.24](https://www.youtube.com/watch?v=i1repWTe0j0&t=139s) | 0.90 ± 0.12 |
| [2016-1690](../data/robots/2016/1690.json) | Boulder launch | Release | [2:25.04–2:25.11](https://www.youtube.com/watch?v=i1repWTe0j0&t=143s) | 0.07 ± 0.04 |
| [2016-2056](../data/robots/2016/2056.json) | Tower ascent | Climb | [2:27.11–2:29.25](https://www.youtube.com/watch?v=IWlHJCjMaaY&t=145s) | 2.14 ± 0.25 |
| [2016-3620](../data/robots/2016/3620.json) | Loaded arm deployment | Deploy | [0:07.71–0:08.04](https://www.youtube.com/watch?v=Dbi-ustBNXA&t=5s) | 0.33 ± 0.09 |
| [2016-5172](../data/robots/2016/5172.json) | Guide return | Retract | [1:17.34–1:18.44](https://www.youtube.com/watch?v=335aqTPBVDY&t=75s) | 1.10 ± 0.15 |
| [2016-5172](../data/robots/2016/5172.json) | Guide return | Retract | [1:42.70–1:43.97](https://www.youtube.com/watch?v=335aqTPBVDY&t=100s) | 1.27 ± 0.16 |

#### 2019 follow-up

| Robot | Mechanism | Metric | Playback interval | Seconds |
| --- | --- | --- | --- | ---: |
| [2019-33](../data/robots/2019/33.json) | Carriage return | Retract | [1:46.51–1:46.84](https://www.youtube.com/watch?v=BMziqo-dgyM&t=104s) | 0.33 ± 0.10 |
| [2019-107](../data/robots/2019/107.json) | Cargo lift | Lift | [2:19.53–2:20.03](https://www.youtube.com/watch?v=a-IT3ajpED8&t=137s) | 0.50 ± 0.13 |
| [2019-254](../data/robots/2019/254.json) | Hatch orientation | Deploy | [0:09.93–0:10.13](https://www.youtube.com/watch?v=FZx3LH8MkGo&t=7s) | 0.20 ± 0.07 |
| [2019-1323](../data/robots/2019/1323.json) | Cargo delivery | Release | [2:30.80–2:31.03](https://www.youtube.com/watch?v=FG_XEdBjD48&t=148s) | 0.23 ± 0.07 |
| [2019-1325](../data/robots/2019/1325.json) | Cargo lift | Lift | [2:23.80–2:24.20](https://www.youtube.com/watch?v=Je6dUeQuhNU&t=141s) | 0.40 ± 0.13 |
| [2019-1325](../data/robots/2019/1325.json) | Cargo lift | Lift | [2:26.80–2:27.40](https://www.youtube.com/watch?v=Je6dUeQuhNU&t=144s) | 0.60 ± 0.13 |
| [2019-2767](../data/robots/2019/2767.json) | Hatch deployment | Deploy | [0:08.73–0:09.13](https://www.youtube.com/watch?v=BE0jhOpeuOg&t=6s) | 0.40 ± 0.10 |
| [2019-2910](../data/robots/2019/2910.json) | Hatch presentation | Deploy | [0:10.73–0:10.93](https://www.youtube.com/watch?v=QBMRJoMwO84&t=8s) | 0.20 ± 0.08 |
| [2019-4911](../data/robots/2019/4911.json) | Platform lift | Climb | [2:35.87–2:36.93](https://www.youtube.com/watch?v=-tUxAt6jjYE&t=153s) | 1.06 ± 0.18 |

#### 2023 follow-up

| Robot | Mechanism | Metric | Playback interval | Seconds |
| --- | --- | --- | --- | ---: |
| [2023-1756](../data/robots/2023/1756.json) | Cone presentation | Deploy | [0:07.21–0:07.41](https://www.youtube.com/watch?v=ntWNDah7gbI&t=5s) | 0.20 ± 0.08 |
| [2023-3314](../data/robots/2023/3314.json) | Cone arm return | Retract | [0:06.67–0:07.11](https://www.youtube.com/watch?v=Y-NB_TYNjgQ&t=4s) | 0.44 ± 0.12 |

#### 2024 follow-up

| Robot | Mechanism | Metric | Playback interval | Seconds |
| --- | --- | --- | --- | ---: |
| [2024-1323](../data/robots/2024/1323.json) | Shooter return | Retract | [0:09.68–0:10.01](https://www.youtube.com/watch?v=Fxur0juooxw&t=7s) | 0.33 ± 0.09 |
| [2024-1796](../data/robots/2024/1796.json) | Note lift | Lift | [2:21.21–2:21.71](https://www.youtube.com/watch?v=5Up4wVfukVw&t=139s) | 0.50 ± 0.10 |
| [2024-1796](../data/robots/2024/1796.json) | Stage lift | Climb | [2:22.81–2:23.31](https://www.youtube.com/watch?v=5Up4wVfukVw&t=140s) | 0.50 ± 0.15 |
| [2024-3478](../data/robots/2024/3478.json) | Stage lift | Climb | [3:01.70–3:02.70](https://www.youtube.com/watch?v=cXPduxI0fCU&t=179s) | 1.00 ± 0.16 |

#### 2026 follow-up

| Robot | Mechanism | Metric | Playback interval | Seconds |
| --- | --- | --- | --- | ---: |
| [2026-2056](../data/robots/2026/2056.json) | Fuel launch | Shot gap | [0:10.05–0:10.14](https://www.youtube.com/watch?v=p2Aa7W_PfRo&t=8s) | 0.09 ± 0.04 |
| [2026-2056](../data/robots/2026/2056.json) | Fuel launch | Shot gap | [0:10.14–0:10.21](https://www.youtube.com/watch?v=p2Aa7W_PfRo&t=8s) | 0.07 ± 0.04 |
| [2026-2056](../data/robots/2026/2056.json) | Fuel launch | Shot gap | [0:10.21–0:10.27](https://www.youtube.com/watch?v=p2Aa7W_PfRo&t=8s) | 0.06 ± 0.04 |
| [2026-7769](../data/robots/2026/7769.json) | Shooter | Shot gap | [0:12.77–0:12.85](https://www.youtube.com/watch?v=o-1cUdZYucI&t=10s) | 0.08 ± 0.03 |
| [2026-7769](../data/robots/2026/7769.json) | Shooter | Shot gap | [0:12.85–0:12.98](https://www.youtube.com/watch?v=o-1cUdZYucI&t=10s) | 0.13 ± 0.03 |
| [2026-8044](../data/robots/2026/8044.json) | Fuel launch | Shot gap | [0:09.60–0:09.70](https://www.youtube.com/watch?v=hVcbIKYUVYg&t=7s) | 0.10 ± 0.04 |
| [2026-8044](../data/robots/2026/8044.json) | Fuel launch | Shot gap | [0:09.70–0:09.80](https://www.youtube.com/watch?v=hVcbIKYUVYg&t=7s) | 0.10 ± 0.04 |
| [2026-8044](../data/robots/2026/8044.json) | Fuel launch | Shot gap | [0:09.80–0:09.90](https://www.youtube.com/watch?v=hVcbIKYUVYg&t=7s) | 0.10 ± 0.04 |

## Previous review at `3056d43`

The counts and source index below describe the earlier review before the follow-up.

**334 of 336 robot seasons had a searchable performance value at grades A–C**, up from 175 at `d2d7921`. The [previous review](historical-evidence.md) covered 73 of them. That pass covered the other 263, adding 227 playback intervals from 149 recordings.

- **159 robot seasons gained their first searchable value.** They account for 192 intervals. Of those robots, 109 have at least one observation outside driving. The other 50 have drive observations alone, including seven with only a line transit.
- **19 already covered robot seasons gained 35 more samples.** Across both groups, 194 mechanism entries gained observations. Of those, 187 entered default performance search for the first time.
- **Two 2021 gaps remain.** The review found no usable footage of [691](../data/robots/2021/691.json) in motion. The Red Stick Rumble semifinal reviewed for [1912](../data/robots/2021/1912.json) lacked a complete unobstructed action.

## What changed by season

Season rows exclude the 73 prior additions. Arrows compare the baseline with the completed review. **Drive only** counts newly covered robots for which every added measurement belongs to a drive function. **Videos** counts distinct recordings used for the added intervals, ignoring timestamp differences.

| Season | Robots | Covered robots | Drive only | Covered mechanisms | All A–C mechanisms | Values | Videos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014 | 20 | 0 → 20 | 4 | 0 → 29 | 0 → 29 | 0 → 31 | 9 |
| 2015 | 20 | 0 → 20 | 12 | 0 → 20 | 0 → 20 | 0 → 22 | 13 |
| 2016 | 20 | 0 → 20 | 18 | 0 → 20 | 0 → 20 | 0 → 21 | 12 |
| 2017 | 20 | 2 → 20 | 0 | 2 → 22 | 14 → 34 | 3 → 23 | 19 |
| 2018 | 20 | 1 → 20 | 0 | 1 → 22 | 9 → 30 | 1 → 22 | 18 |
| 2019 | 20 | 3 → 20 | 8 | 3 → 22 | 19 → 32 | 6 → 25 | 17 |
| 2020 | 8 | 3 → 8 | 0 | 3 → 8 | 8 → 11 | 5 → 10 | 5 |
| 2021 | 9 | 4 → 7 | 0 | 5 → 8 | 14 → 16 | 10 → 16 | 3 |
| 2022 | 26 | 24 → 26 | 0 | 49 → 54 | 135 | 146 → 152 | 5 |
| 2023 | 26 | 15 → 26 | 2 | 31 → 46 | 108 → 109 | 114 → 135 | 13 |
| 2024 | 25 | 15 → 25 | 3 | 39 → 51 | 100 → 107 | 124 → 145 | 15 |
| 2025 | 25 | 18 → 25 | 0 | 51 → 62 | 116 → 119 | 226 → 245 | 11 |
| 2026 | 24 | 17 → 24 | 3 | 36 → 43 | 107 → 111 | 149 → 164 | 9 |
| Review | 263 | 102 → 261 | 50 | 220 → 407 | 630 → 773 | 784 → 1011 | 149 |
| Prior | 73 | 73 | 0 | 76 | 93 | 100 | 0 |
| All | 336 | 175 → 334 | 50 | 296 → 483 | 723 → 866 | 884 → 1111 | 149 |

Count a team separately in each season. To reproduce the counts, iterate the robot records and expand each with `compendium.examples`. Keep mechanism entries whose evidence grade is A, B or C. Count each sample returned by `motion.measurements(example, "performance")` once, each mechanism with any sample once, and each robot with any covered mechanism once. Keep robots with no eligible mechanisms in the denominator. The total number of eligible mechanisms also grew because observers documented additional actions separately.

## Reading the measurements

Each interval follows one identifiable action in a continuous shot. The linked robot records give the start and end landmarks, source and allowance for choosing frames. All 227 new samples match at their nominal values in default search as approximate observations. The evidence grade describes the mechanism. A playback observation on a tested mechanism is still a video estimate. Playback speed, repeatability and full-cycle duration remain unknown unless established separately.

Of the 58 drive samples, 19 time withdrawal from a scoring interface, 18 time obstacle crossings, nine time a bumper passing a line, seven time ascents and five time descents. Compare like approaches and endpoints. A line transit alone cannot establish speed without the projected bumper length and playback rate.

### Try three searches

```sh
python -B tools/motion.py performance playback-release-time --target 0.13 --margin 0.001 --limit 100
python -B tools/motion.py performance playback-lift-time --target 0.68 --margin 0.12 --limit 100
python -B tools/motion.py performance playback-transfer-time --target 0.16 --margin 0.01 --limit 100
```

1. [Team 624 in 2014](../data/robots/2014/624.json) released two balls in about 0.13 and 0.15 playback seconds. The narrow window finds only the first. Each estimate allows ±0.06 s, so the apparent difference is smaller than the frame uncertainty.
2. The 2018 scale lifts for [148](../data/robots/2018/148.json) and [254](../data/robots/2018/254.json) took about 0.79 and 0.57 playback seconds. Check the starting carriage heights before comparing the strokes.
3. [Team 1690 in 2024](../data/robots/2024/1690.json) took about 0.16 s from bumper contact to the trailing edge of the note clearing the bumper on the practice robot. This interval ends before any downstream feed.

## Source index

Times are minutes and seconds from the start of each recording. The video links include lead-in time. Use the robot links to check the exact action and uncertainty before comparing samples.

### 2014

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2014-27](../data/robots/2014/27.json) | Deploy | [0:03.07–0:03.57](https://www.youtube.com/watch?v=DA7udGjvFp8&t=1s) | 0.5 ± 0.08 |
| [2014-27](../data/robots/2014/27.json) | Release | [0:07.31–0:07.41](https://www.youtube.com/watch?v=DA7udGjvFp8&t=5s) | 0.1 ± 0.07 |
| [2014-33](../data/robots/2014/33.json) | Release | [0:09.68–0:09.78](https://www.youtube.com/watch?v=DA7udGjvFp8&t=7s) | 0.1 ± 0.07 |
| [2014-68](../data/robots/2014/68.json) | Release | [0:08.53–0:08.70](https://www.youtube.com/watch?v=oXR2J946tSw&t=6s) | 0.17 ± 0.08 |
| [2014-195](../data/robots/2014/195.json) | Release | [0:06.34–0:06.44](https://www.youtube.com/watch?v=3YZgHmII4zE&t=4s) | 0.1 ± 0.05 |
| [2014-195](../data/robots/2014/195.json) | Retract | [0:06.71–0:06.94](https://www.youtube.com/watch?v=3YZgHmII4zE&t=4s) | 0.23 ± 0.05 |
| [2014-254](../data/robots/2014/254.json) | Line | [0:03.19–0:03.49](https://www.youtube.com/watch?v=qlROKvXr-gE&t=1s) | 0.3 ± 0.07 |
| [2014-341](../data/robots/2014/341.json) | Line | [0:06.11–0:06.54](https://www.youtube.com/watch?v=KNAYsoKdUSg&t=4s) | 0.43 ± 0.1 |
| [2014-359](../data/robots/2014/359.json) | Transfer | [0:04.80–0:05.41](https://www.youtube.com/watch?v=qlROKvXr-gE&t=2s) | 0.61 ± 0.14 |
| [2014-359](../data/robots/2014/359.json) | Release | [0:03.04–0:03.20](https://www.youtube.com/watch?v=qlROKvXr-gE&t=1s) | 0.16 ± 0.08 |
| [2014-399](../data/robots/2014/399.json) | Release | [2:29.28–2:29.42](https://www.youtube.com/watch?v=NqvoWSEOLbQ&t=147s) | 0.14 ± 0.07 |
| [2014-469](../data/robots/2014/469.json) | Line | [0:25.06–0:25.39](https://www.youtube.com/watch?v=vyckOB3oYDY&t=23s) | 0.33 ± 0.08 |
| [2014-624](../data/robots/2014/624.json) | Release | [0:04.49–0:04.62](https://www.youtube.com/watch?v=3YZgHmII4zE&t=2s) | 0.13 ± 0.06 |
| [2014-624](../data/robots/2014/624.json) | Release | [0:09.61–0:09.76](https://www.youtube.com/watch?v=3YZgHmII4zE&t=7s) | 0.15 ± 0.06 |
| [2014-624](../data/robots/2014/624.json) | Line | [0:03.19–0:03.74](https://www.youtube.com/watch?v=3YZgHmII4zE&t=1s) | 0.55 ± 0.08 |
| [2014-836](../data/robots/2014/836.json) | Transfer | [0:10.18–0:10.76](https://www.youtube.com/watch?v=x1OjpLHBgZw&t=8s) | 0.58 ± 0.12 |
| [2014-836](../data/robots/2014/836.json) | Release | [0:08.63–0:08.80](https://www.youtube.com/watch?v=x1OjpLHBgZw&t=6s) | 0.17 ± 0.09 |
| [2014-846](../data/robots/2014/846.json) | Release | [2:27.21–2:27.35](https://www.youtube.com/watch?v=NqvoWSEOLbQ&t=145s) | 0.14 ± 0.07 |
| [2014-1023](../data/robots/2014/1023.json) | Deploy | [0:08.24–0:08.51](https://www.youtube.com/watch?v=DA7udGjvFp8&t=6s) | 0.27 ± 0.08 |
| [2014-1625](../data/robots/2014/1625.json) | Transfer | [0:07.11–0:07.67](https://www.youtube.com/watch?v=vyckOB3oYDY&t=5s) | 0.56 ± 0.1 |
| [2014-1625](../data/robots/2014/1625.json) | Release | [0:04.54–0:04.67](https://www.youtube.com/watch?v=vyckOB3oYDY&t=2s) | 0.13 ± 0.07 |
| [2014-1625](../data/robots/2014/1625.json) | Release | [0:10.34–0:10.48](https://www.youtube.com/watch?v=vyckOB3oYDY&t=8s) | 0.14 ± 0.07 |
| [2014-1718](../data/robots/2014/1718.json) | Release | [0:04.55–0:04.70](https://www.youtube.com/watch?v=3YZgHmII4zE&t=2s) | 0.15 ± 0.07 |
| [2014-2056](../data/robots/2014/2056.json) | Line | [1:24.12–1:24.62](https://www.youtube.com/watch?v=vyckOB3oYDY&t=82s) | 0.5 ± 0.11 |
| [2014-2451](../data/robots/2014/2451.json) | Transfer | [0:06.44–0:07.06](https://www.youtube.com/watch?v=3YZgHmII4zE&t=4s) | 0.62 ± 0.1 |
| [2014-2451](../data/robots/2014/2451.json) | Release | [0:05.74–0:05.89](https://www.youtube.com/watch?v=3YZgHmII4zE&t=3s) | 0.15 ± 0.07 |
| [2014-2485](../data/robots/2014/2485.json) | Release | [2:27.85–2:27.98](https://www.youtube.com/watch?v=NqvoWSEOLbQ&t=145s) | 0.13 ± 0.07 |
| [2014-2590](../data/robots/2014/2590.json) | Transfer | [0:26.83–0:27.33](https://www.youtube.com/watch?v=eumnKFaVZuA&t=24s) | 0.5 ± 0.12 |
| [2014-2590](../data/robots/2014/2590.json) | Release | [0:24.06–0:24.19](https://www.youtube.com/watch?v=eumnKFaVZuA&t=22s) | 0.13 ± 0.07 |
| [2014-3539](../data/robots/2014/3539.json) | Release | [0:05.74–0:05.87](https://www.youtube.com/watch?v=DA7udGjvFp8&t=3s) | 0.13 ± 0.07 |
| [2014-3539](../data/robots/2014/3539.json) | Line | [0:04.61–0:05.11](https://www.youtube.com/watch?v=DA7udGjvFp8&t=2s) | 0.5 ± 0.1 |

### 2015

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2015-118](../data/robots/2015/118.json) | Retract | [2:25.55–2:25.98](https://www.youtube.com/watch?v=Xem97fUWh2I&t=143s) | 0.43 ± 0.1 |
| [2015-148](../data/robots/2015/148.json) | Lift | [0:00.22–0:00.85](https://www.youtube.com/watch?v=FMHQVwCFzHY&t=0s) | 0.63 ± 0.16 |
| [2015-254](../data/robots/2015/254.json) | Deploy | [2:42.50–2:42.90](https://www.youtube.com/watch?v=Wnvd6hD95hc&t=160s) | 0.4 ± 0.1 |
| [2015-525](../data/robots/2015/525.json) | Clearance | [1:55.67–1:56.50](https://www.youtube.com/watch?v=u2o0ZD1tBuo&t=113s) | 0.83 ± 0.16 |
| [2015-548](../data/robots/2015/548.json) | Clearance | [1:34.53–1:35.26](https://www.youtube.com/watch?v=vSLSM9TB8FQ&t=92s) | 0.73 ± 0.18 |
| [2015-876](../data/robots/2015/876.json) | Clearance | [1:23.03–1:23.63](https://www.youtube.com/watch?v=ivRUx-saqpg&t=81s) | 0.6 ± 0.15 |
| [2015-971](../data/robots/2015/971.json) | Clearance | [3:28.74–3:29.38](https://www.youtube.com/watch?v=Wnvd6hD95hc&t=206s) | 0.64 ± 0.15 |
| [2015-987](../data/robots/2015/987.json) | Lift | [2:57.81–2:58.68](https://www.youtube.com/watch?v=Xem97fUWh2I&t=175s) | 0.87 ± 0.13 |
| [2015-1023](../data/robots/2015/1023.json) | Lift | [1:39.57–1:40.87](https://www.youtube.com/watch?v=dROw-S8hG9w&t=97s) | 1.3 ± 0.2 |
| [2015-1114](../data/robots/2015/1114.json) | Clearance | [3:07.89–3:08.69](https://www.youtube.com/watch?v=dROw-S8hG9w&t=185s) | 0.8 ± 0.21 |
| [2015-1678](../data/robots/2015/1678.json) | Clearance | [0:57.01–0:57.61](https://www.youtube.com/watch?v=FMHQVwCFzHY&t=55s) | 0.6 ± 0.16 |
| [2015-1730](../data/robots/2015/1730.json) | Clearance | [2:29.38–2:29.88](https://www.youtube.com/watch?v=dROw-S8hG9w&t=147s) | 0.5 ± 0.15 |
| [2015-1806](../data/robots/2015/1806.json) | Lift | [2:08.36–2:08.93](https://www.youtube.com/watch?v=dROw-S8hG9w&t=126s) | 0.57 ± 0.16 |
| [2015-2056](../data/robots/2015/2056.json) | Clearance | [2:29.25–2:29.95](https://www.youtube.com/watch?v=dROw-S8hG9w&t=147s) | 0.7 ± 0.16 |
| [2015-2122](../data/robots/2015/2122.json) | Clearance | [4:04.71–4:05.31](https://www.youtube.com/watch?v=UncAuUakOz4&t=242s) | 0.6 ± 0.14 |
| [2015-2481](../data/robots/2015/2481.json) | Clearance | [3:15.77–3:16.50](https://www.youtube.com/watch?v=ct-OoW3QmCw&t=193s) | 0.73 ± 0.18 |
| [2015-2826](../data/robots/2015/2826.json) | Lift | [0:36.20–0:37.44](https://www.youtube.com/watch?v=GK2XC0OLkSQ&t=34s) | 1.24 ± 0.1 |
| [2015-2826](../data/robots/2015/2826.json) | Lift | [0:39.57–0:40.81](https://www.youtube.com/watch?v=GK2XC0OLkSQ&t=37s) | 1.24 ± 0.1 |
| [2015-2826](../data/robots/2015/2826.json) | Lift | [0:43.01–0:44.38](https://www.youtube.com/watch?v=GK2XC0OLkSQ&t=41s) | 1.37 ± 0.13 |
| [2015-2836](../data/robots/2015/2836.json) | Clearance | [1:43.60–1:44.80](https://www.youtube.com/watch?v=FaiUPX2uQHE&t=101s) | 1.2 ± 0.26 |
| [2015-2959](../data/robots/2015/2959.json) | Lift | [0:32.97–0:36.04](https://www.youtube.com/watch?v=F_N8SnPPY3I&t=30s) | 3.07 ± 0.18 |
| [2015-3130](../data/robots/2015/3130.json) | Clearance | [1:21.07–1:21.60](https://www.youtube.com/watch?v=ybCm6GeEyDo&t=79s) | 0.53 ± 0.16 |

### 2016

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2016-67](../data/robots/2016/67.json) | Crossing | [0:08.31–0:09.31](https://www.youtube.com/watch?v=rW_qtkGeaX4&t=6s) | 1.0 ± 0.28 |
| [2016-118](../data/robots/2016/118.json) | Crossing | [0:09.35–0:10.51](https://www.youtube.com/watch?v=k43JgcmpujM&t=7s) | 1.16 ± 0.18 |
| [2016-118](../data/robots/2016/118.json) | Crossing | [0:06.97–0:08.27](https://www.youtube.com/watch?v=IWlHJCjMaaY&t=4s) | 1.3 ± 0.23 |
| [2016-133](../data/robots/2016/133.json) | Crossing | [0:06.41–0:07.41](https://www.youtube.com/watch?v=IWlHJCjMaaY&t=4s) | 1.0 ± 0.24 |
| [2016-148](../data/robots/2016/148.json) | Crossing | [0:14.36–0:17.36](https://www.youtube.com/watch?v=oXgF9xvqnXk&t=12s) | 3.0 ± 0.24 |
| [2016-179](../data/robots/2016/179.json) | Crossing | [0:06.57–0:07.17](https://www.youtube.com/watch?v=Dbi-ustBNXA&t=4s) | 0.6 ± 0.16 |
| [2016-195](../data/robots/2016/195.json) | Crossing | [0:10.11–0:10.88](https://www.youtube.com/watch?v=rW_qtkGeaX4&t=8s) | 0.77 ± 0.16 |
| [2016-230](../data/robots/2016/230.json) | Retract | [0:32.62–0:33.10](https://www.youtube.com/watch?v=0lwiy_eiUBc&t=30s) | 0.48 ± 0.14 |
| [2016-254](../data/robots/2016/254.json) | Crossing | [0:00.84–0:02.00](https://www.youtube.com/watch?v=MdWC2Th7_hA&t=0s) | 1.16 ± 0.16 |
| [2016-365](../data/robots/2016/365.json) | Crossing | [0:06.04–0:07.16](https://www.youtube.com/watch?v=DXS8h4Xynoc&t=4s) | 1.12 ± 0.18 |
| [2016-558](../data/robots/2016/558.json) | Crossing | [1:35.71–1:36.78](https://www.youtube.com/watch?v=DXS8h4Xynoc&t=93s) | 1.07 ± 0.19 |
| [2016-842](../data/robots/2016/842.json) | Crossing | [0:07.03–0:08.70](https://www.youtube.com/watch?v=H2-GEUc5uE0&t=5s) | 1.67 ± 0.21 |
| [2016-868](../data/robots/2016/868.json) | Ascent | [0:07.38–0:07.84](https://www.youtube.com/watch?v=YKXZ2bRqEkk&t=5s) | 0.46 ± 0.16 |
| [2016-971](../data/robots/2016/971.json) | Crossing | [0:14.81–0:15.58](https://www.youtube.com/watch?v=oXgF9xvqnXk&t=12s) | 0.77 ± 0.18 |
| [2016-1024](../data/robots/2016/1024.json) | Crossing | [0:07.31–0:08.61](https://www.youtube.com/watch?v=k43JgcmpujM&t=5s) | 1.3 ± 0.19 |
| [2016-1519](../data/robots/2016/1519.json) | Deploy | [0:04.56–0:05.23](https://www.youtube.com/watch?v=0lwiy_eiUBc&t=2s) | 0.67 ± 0.13 |
| [2016-1678](../data/robots/2016/1678.json) | Crossing | [0:14.58–0:15.48](https://www.youtube.com/watch?v=oXgF9xvqnXk&t=12s) | 0.9 ± 0.17 |
| [2016-1690](../data/robots/2016/1690.json) | Crossing | [0:09.04–0:09.90](https://www.youtube.com/watch?v=i1repWTe0j0&t=7s) | 0.86 ± 0.15 |
| [2016-2056](../data/robots/2016/2056.json) | Crossing | [0:08.28–0:09.78](https://www.youtube.com/watch?v=IWlHJCjMaaY&t=6s) | 1.5 ± 0.21 |
| [2016-3620](../data/robots/2016/3620.json) | Crossing | [0:09.21–0:10.81](https://www.youtube.com/watch?v=Dbi-ustBNXA&t=7s) | 1.6 ± 0.16 |
| [2016-5172](../data/robots/2016/5172.json) | Ascent | [0:04.35–0:05.02](https://www.youtube.com/watch?v=ERZoWFB3kK4&t=2s) | 0.67 ± 0.19 |

### 2017

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2017-33](../data/robots/2017/33.json) | Climb | [2:12.19–2:16.33](https://www.youtube.com/watch?v=q4RU3FJPgQ4&t=130s) | 4.14 ± 0.34 |
| [2017-195](../data/robots/2017/195.json) | Climb | [2:21.93–2:24.39](https://www.youtube.com/watch?v=8RYTPwXG_bY&t=139s) | 2.46 ± 0.25 |
| [2017-254](../data/robots/2017/254.json) | Climb | [2:24.51–2:26.48](https://www.youtube.com/watch?v=19SWoSCdzVs&t=142s) | 1.97 ± 0.23 |
| [2017-386](../data/robots/2017/386.json) | Climb | [2:21.63–2:26.78](https://www.youtube.com/watch?v=cSTf5n8BGXw&t=139s) | 5.15 ± 0.32 |
| [2017-971](../data/robots/2017/971.json) | Climb | [2:21.15–2:31.39](https://www.youtube.com/watch?v=1lvBKxFAqRA&t=139s) | 10.24 ± 0.41 |
| [2017-973](../data/robots/2017/973.json) | Climb | [2:20.65–2:21.31](https://www.youtube.com/watch?v=YospWNCFqD8&t=138s) | 0.66 ± 0.13 |
| [2017-987](../data/robots/2017/987.json) | Climb | [2:22.61–2:25.91](https://www.youtube.com/watch?v=j88V7GJZ4B8&t=140s) | 3.3 ± 0.36 |
| [2017-1058](../data/robots/2017/1058.json) | Climb | [2:29.05–2:34.48](https://www.youtube.com/watch?v=h8DktUwzP_Y&t=147s) | 5.43 ± 0.33 |
| [2017-1114](../data/robots/2017/1114.json) | Climb | [2:17.55–2:18.97](https://www.youtube.com/watch?v=McBSkc-mtXg&t=135s) | 1.42 ± 0.22 |
| [2017-1296](../data/robots/2017/1296.json) | Climb | [2:12.05–2:14.14](https://www.youtube.com/watch?v=Z5TmbNvuh4U&t=130s) | 2.09 ± 0.31 |
| [2017-1305](../data/robots/2017/1305.json) | Climb | [2:48.39–2:50.57](https://www.youtube.com/watch?v=o60PGftb8ug&t=166s) | 2.18 ± 0.2 |
| [2017-1678](../data/robots/2017/1678.json) | Climb | [5:44.56–5:47.50](https://www.youtube.com/watch?v=osXstUYz4Bc&t=342s) | 2.94 ± 0.25 |
| [2017-1690](../data/robots/2017/1690.json) | Climb | [2:32.53–2:34.94](https://www.youtube.com/watch?v=BFJ9CV9cqWY&t=150s) | 2.41 ± 0.3 |
| [2017-1986](../data/robots/2017/1986.json) | Climb | [2:15.52–2:19.82](https://www.youtube.com/watch?v=1qYQWPyCoec&t=133s) | 4.3 ± 0.33 |
| [2017-2056](../data/robots/2017/2056.json) | Climb | [2:23.82–2:25.18](https://www.youtube.com/watch?v=8RYTPwXG_bY&t=141s) | 1.36 ± 0.19 |
| [2017-2122](../data/robots/2017/2122.json) | Climb | [2:13.83–2:20.28](https://www.youtube.com/watch?v=jvKWIYbJtwQ&t=131s) | 6.45 ± 0.24 |
| [2017-3310](../data/robots/2017/3310.json) | Climb | [2:17.84–2:21.88](https://www.youtube.com/watch?v=qUrg0HXcsLk&t=135s) | 4.04 ± 0.24 |
| [2017-4003](../data/robots/2017/4003.json) | Climb | [2:08.22–2:14.36](https://www.youtube.com/watch?v=Cv73IDR0XkE&t=126s) | 6.14 ± 0.32 |
| [2017-4961](../data/robots/2017/4961.json) | Climb | [2:19.24–2:23.53](https://www.youtube.com/watch?v=tr1bCPRJJRI&t=137s) | 4.29 ± 0.35 |
| [2017-4976](../data/robots/2017/4976.json) | Climb | [2:24.18–2:26.34](https://www.youtube.com/watch?v=AzspR00UYSU&t=142s) | 2.16 ± 0.23 |

### 2018

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2018-141](../data/robots/2018/141.json) | Lift | [0:07.31–0:08.62](https://www.youtube.com/watch?v=upuTDOcBvr8&t=5s) | 1.31 ± 0.23 |
| [2018-148](../data/robots/2018/148.json) | Lift | [0:31.98–0:32.77](https://www.youtube.com/watch?v=2-x3dW7XMGI&t=29s) | 0.79 ± 0.13 |
| [2018-254](../data/robots/2018/254.json) | Lift | [0:20.04–0:20.61](https://www.youtube.com/watch?v=jBldNzxTI3c&t=18s) | 0.57 ± 0.11 |
| [2018-399](../data/robots/2018/399.json) | Release | [0:35.47–0:35.70](https://www.youtube.com/watch?v=C4mwQ6g-8Rs&t=33s) | 0.23 ± 0.09 |
| [2018-1325](../data/robots/2018/1325.json) | Lift | [0:09.28–0:10.55](https://www.youtube.com/watch?v=Ja9kM8ocM2M&t=7s) | 1.27 ± 0.19 |
| [2018-1619](../data/robots/2018/1619.json) | Lift | [0:28.23–0:28.51](https://www.youtube.com/watch?v=lCJSDaif2fM&t=26s) | 0.28 ± 0.08 |
| [2018-1648](../data/robots/2018/1648.json) | Lift | [0:34.48–0:36.04](https://www.youtube.com/watch?v=uyunURgapgo&t=32s) | 1.56 ± 0.18 |
| [2018-1678](../data/robots/2018/1678.json) | Retract | [0:34.71–0:35.53](https://www.youtube.com/watch?v=rAy0k4jT36E&t=32s) | 0.82 ± 0.13 |
| [2018-1690](../data/robots/2018/1690.json) | Lift | [0:25.49–0:26.43](https://www.youtube.com/watch?v=6ILGf7JqYxU&t=23s) | 0.94 ± 0.18 |
| [2018-1712](../data/robots/2018/1712.json) | Lift | [0:12.85–0:13.92](https://www.youtube.com/watch?v=muLNu-9B-60&t=10s) | 1.07 ± 0.16 |
| [2018-2046](../data/robots/2018/2046.json) | Lift | [6:12.78–6:14.21](https://www.youtube.com/watch?v=8uT8nZ1oRKc&t=370s) | 1.43 ± 0.19 |
| [2018-2056](../data/robots/2018/2056.json) | Lift | [0:06.14–0:07.16](https://www.youtube.com/watch?v=F3MGNl82pt4&t=4s) | 1.02 ± 0.2 |
| [2018-3098](../data/robots/2018/3098.json) | Lift | [0:08.03–0:09.87](https://www.youtube.com/watch?v=9KhvDR-ZMcA&t=6s) | 1.84 ± 0.19 |
| [2018-3512](../data/robots/2018/3512.json) | Lift | [6:08.37–6:10.19](https://www.youtube.com/watch?v=8uT8nZ1oRKc&t=366s) | 1.82 ± 0.23 |
| [2018-3538](../data/robots/2018/3538.json) | Lift | [0:52.28–0:53.71](https://www.youtube.com/watch?v=uWu1MIFc95w&t=50s) | 1.43 ± 0.21 |
| [2018-3707](../data/robots/2018/3707.json) | Release | [0:11.48–0:11.79](https://www.youtube.com/watch?v=GBYdUsWzRso&t=9s) | 0.31 ± 0.1 |
| [2018-4488](../data/robots/2018/4488.json) | Lift | [0:38.69–0:39.79](https://www.youtube.com/watch?v=gfVaj6xvAPE&t=36s) | 1.1 ± 0.18 |
| [2018-4539](../data/robots/2018/4539.json) | Release | [0:08.35–0:08.59](https://www.youtube.com/watch?v=kfMHhqCPY-o&t=6s) | 0.24 ± 0.1 |
| [2018-4911](../data/robots/2018/4911.json) | Retract | [0:07.48–0:08.09](https://www.youtube.com/watch?v=gfVaj6xvAPE&t=5s) | 0.61 ± 0.12 |
| [2018-4911](../data/robots/2018/4911.json) | Lift | [0:03.81–0:05.03](https://www.youtube.com/watch?v=gfVaj6xvAPE&t=1s) | 1.22 ± 0.18 |
| [2018-5050](../data/robots/2018/5050.json) | Lift | [0:12.65–0:13.96](https://www.youtube.com/watch?v=Gk6D49Jy_Q4&t=10s) | 1.31 ± 0.19 |

### 2019

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2019-33](../data/robots/2019/33.json) | Descent | [0:01.00–0:01.40](https://www.youtube.com/watch?v=BMziqo-dgyM&t=0s) | 0.4 ± 0.12 |
| [2019-107](../data/robots/2019/107.json) | Clearance | [2:24.20–2:24.53](https://www.youtube.com/watch?v=a-IT3ajpED8&t=143s) | 0.33 ± 0.1 |
| [2019-254](../data/robots/2019/254.json) | Line | [0:10.37–0:10.93](https://www.youtube.com/watch?v=FZx3LH8MkGo&t=9s) | 0.56 ± 0.11 |
| [2019-364](../data/robots/2019/364.json) | Deploy | [0:08.63–0:09.20](https://www.youtube.com/watch?v=CRI5VSA1ppI&t=7s) | 0.57 ± 0.1 |
| [2019-910](../data/robots/2019/910.json) | Deploy | [0:02.37–0:02.67](https://www.youtube.com/watch?v=r1RwrwjUHG4&t=1s) | 0.3 ± 0.1 |
| [2019-1023](../data/robots/2019/1023.json) | Deploy | [0:09.50–0:09.73](https://www.youtube.com/watch?v=8ZmxHMNZBSw&t=8s) | 0.23 ± 0.1 |
| [2019-1323](../data/robots/2019/1323.json) | Clearance | [0:12.27–0:12.83](https://www.youtube.com/watch?v=FG_XEdBjD48&t=11s) | 0.56 ± 0.11 |
| [2019-1325](../data/robots/2019/1325.json) | Descent | [0:08.47–0:09.00](https://www.youtube.com/watch?v=Je6dUeQuhNU&t=7s) | 0.53 ± 0.11 |
| [2019-1678](../data/robots/2019/1678.json) | Deploy | [0:09.03–0:09.53](https://www.youtube.com/watch?v=EvEmLI0Yz20&t=8s) | 0.5 ± 0.1 |
| [2019-2481](../data/robots/2019/2481.json) | Climb | [2:18.40–2:20.53](https://www.youtube.com/watch?v=8qbN7ixq7y8&t=137s) | 2.13 ± 0.15 |
| [2019-2767](../data/robots/2019/2767.json) | Line | [0:09.97–0:10.47](https://www.youtube.com/watch?v=BE0jhOpeuOg&t=8s) | 0.5 ± 0.12 |
| [2019-2910](../data/robots/2019/2910.json) | Line | [0:08.33–0:08.73](https://www.youtube.com/watch?v=QBMRJoMwO84&t=7s) | 0.4 ± 0.1 |
| [2019-3310](../data/robots/2019/3310.json) | Lift | [2:17.71–2:18.44](https://www.youtube.com/watch?v=ZwkTMX3YrLg&t=136s) | 0.73 ± 0.11 |
| [2019-3707](../data/robots/2019/3707.json) | Lift | [0:48.50–0:48.92](https://www.youtube.com/watch?v=cgKF0w3puug&t=47s) | 0.42 ± 0.13 |
| [2019-4911](../data/robots/2019/4911.json) | Descent | [0:09.10–0:09.57](https://www.youtube.com/watch?v=-tUxAt6jjYE&t=8s) | 0.47 ± 0.13 |
| [2019-5460](../data/robots/2019/5460.json) | Deploy | [0:14.40–0:15.00](https://www.youtube.com/watch?v=Je6dUeQuhNU&t=13s) | 0.6 ± 0.1 |
| [2019-5460](../data/robots/2019/5460.json) | Descent | [0:07.24–0:07.87](https://www.youtube.com/watch?v=t3w1vKjR9bs&t=6s) | 0.63 ± 0.13 |
| [2019-5687](../data/robots/2019/5687.json) | Climb | [0:23.08–0:23.80](https://www.youtube.com/watch?v=2vaVqdO8R_Q&t=22s) | 0.72 ± 0.12 |
| [2019-5687](../data/robots/2019/5687.json) | Descent | [0:24.80–0:25.28](https://www.youtube.com/watch?v=2vaVqdO8R_Q&t=23s) | 0.48 ± 0.12 |

### 2020

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2020-1678](../data/robots/2020/1678.json) | Transfer | [0:16.33–0:16.60](https://www.youtube.com/watch?v=qoP7XocwR-M&t=15s) | 0.27 ± 0.07 |
| [2020-1690](../data/robots/2020/1690.json) | Transfer | [0:25.33–0:25.59](https://www.youtube.com/watch?v=7EPv0gfnSEw&t=24s) | 0.26 ± 0.07 |
| [2020-1912](../data/robots/2020/1912.json) | Climb | [2:27.10–2:28.70](https://www.youtube.com/watch?v=OPpCOjd0L9E&t=146s) | 1.6 ± 0.17 |
| [2020-2337](../data/robots/2020/2337.json) | Climb | [3:25.67–3:26.44](https://www.youtube.com/watch?v=dxrf5FvfXxo&t=204s) | 0.77 ± 0.11 |
| [2020-4488](../data/robots/2020/4488.json) | Climb | [2:32.73–2:33.67](https://www.youtube.com/watch?v=DTYx6ldnc3w&t=151s) | 0.94 ± 0.1 |

### 2021

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2021-254](../data/robots/2021/254.json) | Shot gap | [0:05.97–0:06.20](https://www.youtube.com/watch?v=p7kIs5LfQRY&t=4s) | 0.23 ± 0.067 |
| [2021-254](../data/robots/2021/254.json) | Shot gap | [0:06.20–0:06.30](https://www.youtube.com/watch?v=p7kIs5LfQRY&t=5s) | 0.1 ± 0.067 |
| [2021-971](../data/robots/2021/971.json) | Shot gap | [0:06.36–0:07.07](https://www.youtube.com/watch?v=-anN-TDVbgk&t=5s) | 0.71 ± 0.05 |
| [2021-971](../data/robots/2021/971.json) | Shot gap | [0:07.07–0:07.77](https://www.youtube.com/watch?v=-anN-TDVbgk&t=6s) | 0.7 ± 0.05 |
| [2021-6328](../data/robots/2021/6328.json) | Shot gap | [0:04.00–0:04.67](https://www.youtube.com/watch?v=FUQem7N3r1I&t=3s) | 0.67 ± 0.07 |
| [2021-6328](../data/robots/2021/6328.json) | Shot gap | [0:04.67–0:05.03](https://www.youtube.com/watch?v=FUQem7N3r1I&t=3s) | 0.36 ± 0.07 |

### 2022

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2022-1323](../data/robots/2022/1323.json) | Climb | [2:32.19–2:33.79](https://www.youtube.com/watch?v=pSQX5c7G8yg&t=151s) | 1.6 ± 0.16 |
| [2022-1690](../data/robots/2022/1690.json) | Transfer | [1:13.41–1:13.77](https://www.youtube.com/watch?v=9s7zUlTgnDc&t=72s) | 0.36 ± 0.08 |
| [2022-2910](../data/robots/2022/2910.json) | Transfer | [0:30.20–0:30.53](https://www.youtube.com/watch?v=G1mpWFiLv7M&t=29s) | 0.33 ± 0.09 |
| [2022-5172](../data/robots/2022/5172.json) | Transfer | [0:10.93–0:11.17](https://www.youtube.com/watch?v=PULGf4Zvps0&t=9s) | 0.24 ± 0.07 |
| [2022-5172](../data/robots/2022/5172.json) | Transfer | [0:57.07–0:57.50](https://www.youtube.com/watch?v=PULGf4Zvps0&t=56s) | 0.43 ± 0.07 |
| [2022-6800](../data/robots/2022/6800.json) | Transfer | [1:17.97–1:18.27](https://www.youtube.com/watch?v=i4QskCG2ttc&t=76s) | 0.3 ± 0.08 |

### 2023

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2023-111](../data/robots/2023/111.json) | Lift | [0:12.22–0:12.92](https://www.youtube.com/watch?v=Owx0vMR-j-A&t=11s) | 0.7 ± 0.12 |
| [2023-1323](../data/robots/2023/1323.json) | Release | [0:16.32–0:16.58](https://www.youtube.com/watch?v=v9LpGpjBBas&t=15s) | 0.26 ± 0.07 |
| [2023-1756](../data/robots/2023/1756.json) | Clearance | [0:07.97–0:08.24](https://www.youtube.com/watch?v=ntWNDah7gbI&t=6s) | 0.27 ± 0.08 |
| [2023-2046](../data/robots/2023/2046.json) | Retract | [5:41.41–5:42.81](https://www.youtube.com/watch?v=2NLt-NnRgAo&t=340s) | 1.4 ± 0.14 |
| [2023-2468](../data/robots/2023/2468.json) | Release | [1:08.83–1:09.03](https://www.youtube.com/watch?v=RAFjZgB_72w&t=67s) | 0.2 ± 0.1 |
| [2023-2767](../data/robots/2023/2767.json) | Transfer | [0:33.17–0:35.13](https://www.youtube.com/watch?v=GA9Gb1CZZx4&t=32s) | 1.96 ± 0.16 |
| [2023-3005](../data/robots/2023/3005.json) | Lift | [0:35.97–0:36.83](https://www.youtube.com/watch?v=63VciN6goR8&t=34s) | 0.86 ± 0.12 |
| [2023-3005](../data/robots/2023/3005.json) | Lift | [0:47.03–0:47.80](https://www.youtube.com/watch?v=63VciN6goR8&t=46s) | 0.77 ± 0.12 |
| [2023-3005](../data/robots/2023/3005.json) | Crossing | [0:43.93–0:46.93](https://www.youtube.com/watch?v=63VciN6goR8&t=42s) | 3.0 ± 0.15 |
| [2023-3314](../data/robots/2023/3314.json) | Clearance | [0:07.41–0:07.74](https://www.youtube.com/watch?v=Y-NB_TYNjgQ&t=6s) | 0.33 ± 0.1 |
| [2023-4414](../data/robots/2023/4414.json) | Deploy | [0:03.62–0:03.88](https://www.youtube.com/watch?v=yemH1sbKSQ4&t=2s) | 0.26 ± 0.09 |
| [2023-4414](../data/robots/2023/4414.json) | Retract | [0:04.25–0:04.50](https://www.youtube.com/watch?v=yemH1sbKSQ4&t=3s) | 0.25 ± 0.09 |
| [2023-4522](../data/robots/2023/4522.json) | Release | [0:50.08–0:50.42](https://www.youtube.com/watch?v=BCpUeEkbm6k&t=49s) | 0.34 ± 0.07 |
| [2023-5727](../data/robots/2023/5727.json) | Retract | [0:08.74–0:09.24](https://www.youtube.com/watch?v=PfbiC1LrU_g&t=7s) | 0.5 ± 0.1 |
| [2023-5727](../data/robots/2023/5727.json) | Release | [0:08.07–0:08.31](https://www.youtube.com/watch?v=PfbiC1LrU_g&t=7s) | 0.24 ± 0.07 |
| [2023-5727](../data/robots/2023/5727.json) | Release | [0:08.44–0:08.61](https://www.youtube.com/watch?v=ntWNDah7gbI&t=7s) | 0.17 ± 0.07 |
| [2023-5940](../data/robots/2023/5940.json) | Transfer | [0:06.67–0:07.07](https://www.youtube.com/watch?v=9lz-ed8U4ps&t=5s) | 0.4 ± 0.09 |
| [2023-5940](../data/robots/2023/5940.json) | Transfer | [0:12.61–0:13.05](https://www.youtube.com/watch?v=9lz-ed8U4ps&t=11s) | 0.44 ± 0.09 |
| [2023-6329](../data/robots/2023/6329.json) | Transfer | [1:03.76–1:04.16](https://www.youtube.com/watch?v=0AOR5bi8PvY&t=62s) | 0.4 ± 0.1 |
| [2023-6329](../data/robots/2023/6329.json) | Release | [1:07.60–1:07.94](https://www.youtube.com/watch?v=0AOR5bi8PvY&t=66s) | 0.34 ± 0.11 |
| [2023-6329](../data/robots/2023/6329.json) | Deploy | [1:06.30–1:06.90](https://www.youtube.com/watch?v=0AOR5bi8PvY&t=65s) | 0.6 ± 0.14 |

### 2024

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2024-33](../data/robots/2024/33.json) | Retract | [1:13.50–1:13.95](https://www.youtube.com/watch?v=VWIdoYRSscY&t=72s) | 0.45 ± 0.08 |
| [2024-103](../data/robots/2024/103.json) | Release | [0:07.54–0:07.67](https://www.youtube.com/watch?v=CFmEF6SYsHw&t=6s) | 0.13 ± 0.07 |
| [2024-1323](../data/robots/2024/1323.json) | Clearance | [0:09.81–0:10.14](https://www.youtube.com/watch?v=Fxur0juooxw&t=8s) | 0.33 ± 0.1 |
| [2024-1690](../data/robots/2024/1690.json) | Transfer | [0:03.64–0:03.80](https://www.youtube.com/watch?v=5Tr1hTOGwac&t=2s) | 0.16 ± 0.07 |
| [2024-1771](../data/robots/2024/1771.json) | Lift | [0:40.07–0:40.41](https://www.youtube.com/watch?v=wtljHREIG9I&t=39s) | 0.34 ± 0.07 |
| [2024-1771](../data/robots/2024/1771.json) | Retract | [0:41.04–0:41.31](https://www.youtube.com/watch?v=wtljHREIG9I&t=40s) | 0.27 ± 0.08 |
| [2024-1796](../data/robots/2024/1796.json) | Clearance | [0:09.44–0:09.71](https://www.youtube.com/watch?v=5Up4wVfukVw&t=8s) | 0.27 ± 0.12 |
| [2024-2590](../data/robots/2024/2590.json) | Climb | [2:34.25–2:35.10](https://www.youtube.com/watch?v=ihsEKGrrbzc&t=153s) | 0.85 ± 0.14 |
| [2024-2642](../data/robots/2024/2642.json) | Deploy | [0:09.41–0:09.98](https://www.youtube.com/watch?v=5Up4wVfukVw&t=8s) | 0.57 ± 0.08 |
| [2024-2910](../data/robots/2024/2910.json) | Transfer | [0:06.21–0:06.41](https://www.youtube.com/watch?v=xP2E3VtpTvo&t=5s) | 0.2 ± 0.07 |
| [2024-3005](../data/robots/2024/3005.json) | Transfer | [0:45.97–0:46.17](https://www.youtube.com/watch?v=8Q35zErAfHI&t=44s) | 0.2 ± 0.08 |
| [2024-3005](../data/robots/2024/3005.json) | Transfer | [0:50.07–0:50.23](https://www.youtube.com/watch?v=8Q35zErAfHI&t=49s) | 0.16 ± 0.08 |
| [2024-3467](../data/robots/2024/3467.json) | Climb | [0:02.93–0:03.37](https://www.youtube.com/watch?v=2M0SuMmesZM&t=1s) | 0.44 ± 0.1 |
| [2024-3478](../data/robots/2024/3478.json) | Clearance | [0:09.28–0:09.58](https://www.youtube.com/watch?v=H8koPln3vg8&t=8s) | 0.3 ± 0.1 |
| [2024-5940](../data/robots/2024/5940.json) | Transfer | [0:13.11–0:13.31](https://www.youtube.com/watch?v=vGajw5-vbo8&t=12s) | 0.2 ± 0.07 |
| [2024-5940](../data/robots/2024/5940.json) | Transfer | [0:16.65–0:16.82](https://www.youtube.com/watch?v=vGajw5-vbo8&t=15s) | 0.17 ± 0.07 |
| [2024-6328](../data/robots/2024/6328.json) | Transfer | [0:04.34–0:04.51](https://www.youtube.com/watch?v=s0m1r5LaLZg&t=3s) | 0.17 ± 0.07 |
| [2024-6328](../data/robots/2024/6328.json) | Transfer | [0:06.81–0:07.01](https://www.youtube.com/watch?v=s0m1r5LaLZg&t=5s) | 0.2 ± 0.07 |
| [2024-6328](../data/robots/2024/6328.json) | Transfer | [0:04.80–0:05.03](https://www.youtube.com/watch?v=8YzjC43fl3Y&t=3s) | 0.23 ± 0.09 |
| [2024-9483](../data/robots/2024/9483.json) | Transfer | [0:10.64–0:10.81](https://www.youtube.com/watch?v=8yha1qAHkDs&t=9s) | 0.17 ± 0.07 |
| [2024-9483](../data/robots/2024/9483.json) | Transfer | [0:13.61–0:13.81](https://www.youtube.com/watch?v=8yha1qAHkDs&t=12s) | 0.2 ± 0.07 |

### 2025

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2025-341](../data/robots/2025/341.json) | Transfer | [0:26.96–0:27.63](https://www.youtube.com/watch?v=6DlGywSMCS4&t=25s) | 0.67 ± 0.09 |
| [2025-341](../data/robots/2025/341.json) | Retract | [0:28.63–0:29.03](https://www.youtube.com/watch?v=6DlGywSMCS4&t=27s) | 0.4 ± 0.08 |
| [2025-422](../data/robots/2025/422.json) | Lift | [0:08.84–0:09.27](https://www.youtube.com/watch?v=S_wzvfLN-_8&t=7s) | 0.43 ± 0.09 |
| [2025-694](../data/robots/2025/694.json) | Deploy | [1:07.93–1:08.53](https://www.youtube.com/watch?v=oewXodMP0-0&t=66s) | 0.6 ± 0.11 |
| [2025-694](../data/robots/2025/694.json) | Deploy | [1:12.87–1:13.44](https://www.youtube.com/watch?v=oewXodMP0-0&t=71s) | 0.57 ± 0.11 |
| [2025-1771](../data/robots/2025/1771.json) | Transfer | [0:22.23–0:22.40](https://www.youtube.com/watch?v=uqmYobZdajo&t=21s) | 0.17 ± 0.07 |
| [2025-1771](../data/robots/2025/1771.json) | Release | [0:19.27–0:19.37](https://www.youtube.com/watch?v=uqmYobZdajo&t=18s) | 0.1 ± 0.07 |
| [2025-1796](../data/robots/2025/1796.json) | Lift | [0:08.17–0:08.74](https://www.youtube.com/watch?v=SOMal4HY_-A&t=7s) | 0.57 ± 0.09 |
| [2025-1796](../data/robots/2025/1796.json) | Retract | [0:09.31–0:09.77](https://www.youtube.com/watch?v=SOMal4HY_-A&t=8s) | 0.46 ± 0.1 |
| [2025-2481](../data/robots/2025/2481.json) | Transfer | [1:03.12–1:04.33](https://www.youtube.com/watch?v=NxCZMjOX7qA&t=62s) | 1.21 ± 0.12 |
| [2025-3005](../data/robots/2025/3005.json) | Release | [0:31.97–0:32.50](https://www.youtube.com/watch?v=kVqYEoLIWE0&t=30s) | 0.53 ± 0.08 |
| [2025-3005](../data/robots/2025/3005.json) | Release | [0:40.50–0:40.93](https://www.youtube.com/watch?v=kVqYEoLIWE0&t=39s) | 0.43 ± 0.08 |
| [2025-3005](../data/robots/2025/3005.json) | Lift | [0:31.00–0:31.77](https://www.youtube.com/watch?v=kVqYEoLIWE0&t=30s) | 0.77 ± 0.11 |
| [2025-3005](../data/robots/2025/3005.json) | Lift | [0:39.30–0:40.03](https://www.youtube.com/watch?v=kVqYEoLIWE0&t=38s) | 0.73 ± 0.11 |
| [2025-3005](../data/robots/2025/3005.json) | Retract | [0:32.97–0:33.63](https://www.youtube.com/watch?v=kVqYEoLIWE0&t=31s) | 0.66 ± 0.11 |
| [2025-4391](../data/robots/2025/4391.json) | Lift | [0:07.87–0:08.41](https://www.youtube.com/watch?v=mrBfbZyPJqE&t=6s) | 0.54 ± 0.09 |
| [2025-4414](../data/robots/2025/4414.json) | Lift | [0:07.81–0:08.38](https://www.youtube.com/watch?v=xkoS9GvIrYI&t=6s) | 0.57 ± 0.13 |
| [2025-4678](../data/robots/2025/4678.json) | Climb | [1:09.57–1:09.90](https://www.youtube.com/watch?v=-5fMrgzJu8o&t=68s) | 0.33 ± 0.13 |
| [2025-7457](../data/robots/2025/7457.json) | Lift | [0:07.71–0:08.14](https://www.youtube.com/watch?v=dNtO_XsFhTg&t=6s) | 0.43 ± 0.09 |

### 2026

| Robot | Action | Playback interval | Seconds |
| --- | --- | --- | ---: |
| [2026-125](../data/robots/2026/125.json) | Shot gap | [0:18.72–0:18.82](https://www.youtube.com/watch?v=Lau18b6xAIs&t=17s) | 0.1 ± 0.07 |
| [2026-125](../data/robots/2026/125.json) | Shot gap | [0:18.82–0:18.95](https://www.youtube.com/watch?v=Lau18b6xAIs&t=17s) | 0.13 ± 0.07 |
| [2026-125](../data/robots/2026/125.json) | Shot gap | [0:18.95–0:19.05](https://www.youtube.com/watch?v=Lau18b6xAIs&t=17s) | 0.1 ± 0.07 |
| [2026-1768](../data/robots/2026/1768.json) | Shot gap | [0:28.83–0:28.97](https://www.youtube.com/watch?v=nvv9AfdpOD4&t=27s) | 0.14 ± 0.07 |
| [2026-1768](../data/robots/2026/1768.json) | Shot gap | [0:28.97–0:29.10](https://www.youtube.com/watch?v=nvv9AfdpOD4&t=27s) | 0.13 ± 0.07 |
| [2026-2056](../data/robots/2026/2056.json) | Ascent | [0:08.88–0:09.13](https://www.youtube.com/watch?v=p2Aa7W_PfRo&t=7s) | 0.25 ± 0.11 |
| [2026-5687](../data/robots/2026/5687.json) | Deploy | [0:07.31–0:07.57](https://www.youtube.com/watch?v=zP88Q9ESqm8&t=6s) | 0.26 ± 0.1 |
| [2026-6329](../data/robots/2026/6329.json) | Shot gap | [0:20.62–0:20.69](https://www.youtube.com/watch?v=YicqSVNQHUs&t=19s) | 0.07 ± 0.05 |
| [2026-6329](../data/robots/2026/6329.json) | Shot gap | [0:20.69–0:20.75](https://www.youtube.com/watch?v=YicqSVNQHUs&t=19s) | 0.06 ± 0.05 |
| [2026-6329](../data/robots/2026/6329.json) | Shot gap | [0:20.75–0:20.85](https://www.youtube.com/watch?v=YicqSVNQHUs&t=19s) | 0.1 ± 0.05 |
| [2026-6369](../data/robots/2026/6369.json) | Ascent | [8:06.73–8:07.13](https://www.youtube.com/watch?v=FpoHvjmMULY&t=485s) | 0.4 ± 0.1 |
| [2026-6369](../data/robots/2026/6369.json) | Ascent | [8:17.13–8:17.47](https://www.youtube.com/watch?v=FpoHvjmMULY&t=496s) | 0.34 ± 0.1 |
| [2026-7769](../data/robots/2026/7769.json) | Ascent | [0:09.17–0:09.47](https://www.youtube.com/watch?v=o-1cUdZYucI&t=8s) | 0.3 ± 0.11 |
| [2026-8044](../data/robots/2026/8044.json) | Ascent | [0:07.97–0:08.53](https://www.youtube.com/watch?v=hVcbIKYUVYg&t=6s) | 0.56 ± 0.13 |
| [2026-9785](../data/robots/2026/9785.json) | Deploy | [0:07.08–0:07.33](https://www.youtube.com/watch?v=YS0vz70vVKM&t=6s) | 0.25 ± 0.1 |
