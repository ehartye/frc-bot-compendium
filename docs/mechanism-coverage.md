# Mechanism coverage from recordings and team reports

**Latest review.** The [207-mechanism evidence index](mechanism-evidence.md) adds 150 values on 108 mechanisms beyond the controller review. Performance search now covers 820 of 932 grade A–C mechanisms.

**Controller follow-up.** The [controller and sensor review](controller-evidence.md) and archive follow-up added 89 searchable values on 43 of the 56 controls gaps below. The second pass contributed five team-reported energy results, three settings, two log analysis criteria and seven simulation values on six mechanisms. Six mechanisms have team-reported outcomes. The tables on this page preserve the earlier baseline.

**110 of 373 previously unmeasured mechanisms now appear in default performance search.** Frame review supplied 124 playback intervals on 84 mechanisms. Indexing quantitative team reports supplied 44 values on 28 mechanisms. Two entries have both kinds of evidence, `2024-1690/shooter` and `2025-254/elevator`. The index below gives the reason each of the remaining 263 entries is still unmeasured.

The baseline is `79a8789`, after the [drive-only review](performance-coverage.md). We compared the same 932 grade A–C mechanism IDs with `motion.measurements(example, "performance")` on 2026-12-31. A mechanism counts once if any performance value is searchable. We kept every grade. Of 36 entries tagged only `drive` in the gap list, 4 gained values. The other 106 newly measured entries have functions beyond driving.

## Coverage by season

**Measured** counts IDs before and after. **Timed** and **Reported** count previously unmeasured IDs. An entry with both kinds counts in both columns. **Values** counts individual searchable facts across the whole season. The site total also includes 7 newly searchable extension times on entries that already had other performance data.

| Season | Eligible | Measured | Gaps before | Timed | Reported | Gaps left | Values |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [2014](#2014) | 45 | 44 → 45 | 1 | 1 | 0 | 0 | 49 → 50 |
| 2015 | 38 | 38 → 38 | 0 | 0 | 0 | 0 | 47 → 47 |
| [2016](#2016) | 53 | 52 → 52 | 1 | 0 | 0 | 1 | 56 → 56 |
| [2017](#2017) | 44 | 31 → 34 | 13 | 3 | 0 | 10 | 40 → 43 |
| [2018](#2018) | 56 | 42 → 49 | 14 | 7 | 0 | 7 | 43 → 51 |
| [2019](#2019) | 48 | 38 → 41 | 10 | 3 | 0 | 7 | 42 → 46 |
| [2020](#2020) | 40 | 29 → 32 | 11 | 3 | 0 | 8 | 55 → 59 |
| [2021](#2021) | 16 | 8 → 12 | 8 | 4 | 0 | 4 | 16 → 25 |
| [2022](#2022) | 136 | 55 → 75 | 81 | 17 | 3 | 61 | 153 → 181 |
| [2023](#2023) | 112 | 51 → 71 | 61 | 17 | 3 | 41 | 142 → 166 |
| [2024](#2024) | 112 | 60 → 75 | 52 | 12 | 4 | 37 | 155 → 186 |
| [2025](#2025) | 119 | 64 → 81 | 55 | 14 | 4 | 38 | 248 → 277 |
| [2026](#2026) | 113 | 47 → 64 | 66 | 3 | 14 | 49 | 174 → 208 |
| **All** | 932 | 559 → 669 | 373 | 84 | 28 | 263 | 1,220 → 1,395 |

## Where another recording could help

Three recurring gaps account for much of the remaining work. We found at least 56 entries where the video or profile could not isolate the action of a controller or sensor, 41 without a clear drive benchmark and 31 without both endpoints of a pickup or collector deployment. The drive group includes chassis that also serve structural or positioning functions.

- For controls, synchronize the frame clock with command, state and sensor logs. A chassis turning toward a target does not establish tracking accuracy.
- For drives, keep both bumper edges and a fixed transverse line in view during a straight pass. A turn during the crossing changes the reference distance.
- For collectors, keep the first contact, final capture and any handoff in one view. A side camera can reveal the internal transfer hidden in a field broadcast.

## How to compare observations

- Follow the ID to the robot profile for the exact mechanism, grade rationale, recording identity and landmarks. Follow a timestamp to the source just before the action. Times are minutes and seconds on the recording clock. Each ± allowance covers frame selection and perspective. Editing speed and variation between attempts remain unknown.
- Compare matching payloads, directions and endpoints. We excluded the 2016 clip of 225 because it starts with the bumper already rising. The 2018 measurement for 1986 uses an off-season lift with a partner aboard. For 1690 in 2022 the clock stops at the first high point of the swing. It excludes any subsequent settling or latch verification. A hand-fed pit test such as 7034 in 2022 omits the approach. Consecutive observations can share frames. Their sum may double-count motion.
- Team values come from the cited profiles. They include estimates, settings and bounds. The two endpoints for 7769 in 2026 describe one capacity range. The two lower bounds for 4414 depend on the configuration. A nominal match does not establish a guaranteed capacity, accuracy or rate.
- Every gap was screened against the profile and available evidence. Some have only a report, unavailable footage or a view of a different component. A gap is a limit of this review. The profile links preserve leads for further investigation. A candidate list or match roster alone cannot identify the robot in a shot. For example, in 2019 Curie qualification 80 the upper-right camera shows the blue 1023 number at 2:22. Follow that chassis between 2056 and 303 to the step.

## Source and gap index

### 2014

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2014-118/ball-catch](../data/robots/2014/118.json) | C | `playback-transfer-time` | [1:56.32–1:56.85](https://www.youtube.com/watch?v=PtRewwr59d8&t=114s) | 0.53 ± 0.1 |


### 2016

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2016-225/scaling-mechanism](../data/robots/2016/225.json) | C | The Westtown recording cuts in with 225 already rising. The other match does not resolve a complete climb. |

### 2017

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2017-1114/climb-shaft](../data/robots/2017/1114.json) | C | `playback-climb-time` | [2:10.53–2:11.53](https://www.youtube.com/watch?v=NwnvXdT-Ha8&t=128s) | 1.0 ± 0.18 |
| [2017-118/fuel-collection](../data/robots/2017/118.json) | C | `playback-transfer-time` | [2:04.69–2:04.79](https://www.youtube.com/watch?v=x6CtdZ91qzI&t=122s) | 0.1 ± 0.05 |
| [2017-1986/climber](../data/robots/2017/1986.json) | C | `playback-climb-time` | [2:34.42–2:37.76](https://www.youtube.com/watch?v=e0Eg9DcyV4E&t=152s) | 3.34 ± 0.25 |

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2017-1678/fuel-magazine-and-feed](../data/robots/2017/1678.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2017-1678/gear-camera](../data/robots/2017/1678.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2017-1678/gear-pickup](../data/robots/2017/1678.json) | C | No continuous floor pickup from first contact to secure hold of the flat piece. |
| [2017-1678/shooter](../data/robots/2017/1678.json) | C | No clear launch separation or consecutive exits attributable to this shooter. |
| [2017-1678/west-coast-drivetrain](../data/robots/2017/1678.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2017-195/floor-gear-mechanism](../data/robots/2017/195.json) | C | No continuous floor pickup from first contact to secure hold of the flat piece. |
| [2017-195/fuel-turret](../data/robots/2017/195.json) | C | No clear launch separation or consecutive exits attributable to this shooter. |
| [2017-1986/mecanum-drive](../data/robots/2017/1986.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2017-2122/ground-gear-pickup](../data/robots/2017/2122.json) | C | No continuous floor pickup from first contact to secure hold of the flat piece. |
| [2017-973/fuel-intake](../data/robots/2017/973.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |

### 2018

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2018-118/partner-lift-demonstration](../data/robots/2018/118.json) | C | `playback-climb-time` | [0:54.99–0:55.92](https://www.youtube.com/watch?v=0fRt6sdKN7Y&t=52s) | 0.93 ± 0.13 |
| [2018-148/cube-elevator](../data/robots/2018/148.json) | C | `playback-lift-time` | [1:45.70–1:46.71](https://www.youtube.com/watch?v=cwLyksdgTMA&t=103s) | 1.01 ± 0.12 |
| [2018-148/rung-climber](../data/robots/2018/148.json) | C | `playback-climb-time` | [1:20.21–1:21.11](https://www.youtube.com/watch?v=cwLyksdgTMA&t=78s) | 0.9 ± 0.14 |
| [2018-1678/wrist-and-lift](../data/robots/2018/1678.json) | C | `playback-lift-time` | [0:32.31–0:33.72](https://www.youtube.com/watch?v=rAy0k4jT36E&t=30s) | 1.41 ± 0.21 |
| [2018-1690/cube-elevation](../data/robots/2018/1690.json) | C | `playback-lift-time` | [0:42.62–0:44.01](https://www.youtube.com/watch?v=6ILGf7JqYxU&t=40s) | 1.39 ± 0.15 |
| [2018-1986/scale-suspension](../data/robots/2018/1986.json) | C | `playback-climb-time` | [2:37.99–2:39.59](https://www.youtube.com/watch?v=r3Ri84cSi2U&t=155s) | 1.6 ± 0.22 |
| [2018-3538/side-elevator](../data/robots/2018/3538.json) | C | `playback-lift-time` | [1:38.30–1:39.50](https://www.youtube.com/watch?v=UiSh-nYHAug&t=96s) | 1.2 ± 0.17 |
| [2018-3538/side-elevator](../data/robots/2018/3538.json) | C | `playback-lift-time` | [1:42.60–1:43.73](https://www.youtube.com/watch?v=UiSh-nYHAug&t=100s) | 1.13 ± 0.17 |

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2018-1323/switch-approach](../data/robots/2018/1323.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2018-1678/buddy-lift](../data/robots/2018/1678.json) | C | No clear start and end of the named support or lift action. Suspension alone cannot time a climb. |
| [2018-1678/cube-intake](../data/robots/2018/1678.json) | A | Team reports cubes per game. That count combines opportunities and execution across the match. |
| [2018-1690/championship-climber](../data/robots/2018/1690.json) | C | No clear start and end of the named support or lift action. Suspension alone cannot time a climb. |
| [2018-3309/switch-delivery](../data/robots/2018/3309.json) | C | Another ejection is measured separately. The identified approach does not show a second clear release. |
| [2018-6579/low-cube-carry](../data/robots/2018/6579.json) | C | A visible load does not establish full capacity or show a distinct internal transfer. |
| [2018-694/cube-transport](../data/robots/2018/694.json) | C | A visible load does not establish full capacity or show a distinct internal transfer. |

### 2019

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2019-1023/hab-lift](../data/robots/2019/1023.json) | C | `playback-climb-time` | [2:27.40–2:29.17](https://www.youtube.com/watch?v=Q-u8nUK4HEY&t=145s) | 1.77 ± 0.19 |
| [2019-2910/cargo-rollers](../data/robots/2019/2910.json) | C | `playback-transfer-time` | [0:39.91–0:40.12](https://www.youtube.com/watch?v=zaXGIL_q7R8&t=37s) | 0.21 ± 0.07 |
| [2019-2910/hab-kickstands](../data/robots/2019/2910.json) | C | `playback-climb-time` | [1:07.82–1:08.32](https://www.youtube.com/watch?v=zaXGIL_q7R8&t=65s) | 0.5 ± 0.14 |

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2019-1114/floor-cargo-intake](../data/robots/2019/1114.json) | C | No usable recording located for this action. Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2019-1325/floor-hatch-pickup](../data/robots/2019/1325.json) | C | No continuous floor pickup from first contact to secure hold of the flat piece. |
| [2019-1678/elevator-and-wrist](../data/robots/2019/1678.json) | C | No complete loaded lift with the wrist and piece visible to a distinct stop or placement. |
| [2019-225/reach-and-wrist](../data/robots/2019/225.json) | C | No complete loaded lift with the wrist and piece visible to a distinct stop or placement. |
| [2019-3707/drivetrain](../data/robots/2019/3707.json) | B | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2019-5460/side-mounted-elevator-and-wrist](../data/robots/2019/5460.json) | C | No complete loaded lift with the wrist and piece visible to a distinct stop or placement. |
| [2019-5687/cargo-intake](../data/robots/2019/5687.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |

### 2020

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2020-1540/cell-firing-demonstration](../data/robots/2020/1540.json) | C | `playback-shot-gap` | [0:40.65–0:40.78](https://www.youtube.com/watch?v=iNo_8aDyXyc&t=38s) | 0.13 ± 0.06 |
| [2020-1540/cell-firing-demonstration](../data/robots/2020/1540.json) | C | `playback-shot-gap` | [0:40.78–0:40.88](https://www.youtube.com/watch?v=iNo_8aDyXyc&t=38s) | 0.1 ± 0.06 |
| [2020-1540/climb-demonstration](../data/robots/2020/1540.json) | C | `playback-climb-time` | [0:43.15–0:43.90](https://www.youtube.com/watch?v=iNo_8aDyXyc&t=41s) | 0.75 ± 0.19 |
| [2020-176/bar-suspension](../data/robots/2020/176.json) | C | `playback-climb-time` | [2:19.60–2:20.90](https://www.youtube.com/watch?v=TMAY0d6kNLc&t=137s) | 1.3 ± 0.17 |

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2020-148/cell-retention](../data/robots/2020/148.json) | C | A visible load does not establish full capacity or show a distinct internal transfer. |
| [2020-1690/drivetrain](../data/robots/2020/1690.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2020-3255/drive](../data/robots/2020/3255.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2020-4414/revised-hopper-stop](../data/robots/2020/4414.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2020-67/cell-staging](../data/robots/2020/67.json) | C | A visible load does not establish full capacity or show a distinct internal transfer. |
| [2020-7457/approach-and-pickup](../data/robots/2020/7457.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2020-973/control-panel-approach](../data/robots/2020/973.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2020-987/truss-pickup](../data/robots/2020/987.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |

### 2021

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2021-1574/drive](../data/robots/2021/1574.json) | C | `playback-line-time` | [0:28.36–0:28.89](https://www.youtube.com/watch?v=mIUmvVOGrT0&t=26s) | 0.53 ± 0.07 |
| [2021-1574/intake](../data/robots/2021/1574.json) | B | `playback-transfer-time` | [0:28.09–0:28.30](https://www.youtube.com/watch?v=mIUmvVOGrT0&t=26s) | 0.21 ± 0.09 |
| [2021-1574/intake](../data/robots/2021/1574.json) | B | `playback-transfer-time` | [0:28.30–0:28.50](https://www.youtube.com/watch?v=mIUmvVOGrT0&t=26s) | 0.2 ± 0.09 |
| [2021-1574/intake](../data/robots/2021/1574.json) | B | `playback-transfer-time` | [0:28.50–0:28.70](https://www.youtube.com/watch?v=mIUmvVOGrT0&t=26s) | 0.2 ± 0.09 |
| [2021-1574/intake](../data/robots/2021/1574.json) | B | `playback-transfer-time` | [0:28.70–0:28.89](https://www.youtube.com/watch?v=mIUmvVOGrT0&t=26s) | 0.19 ± 0.09 |
| [2021-5813/brushed-hopper-and-feeder-tower](../data/robots/2021/5813.json) | C | `playback-feed-time` | [0:52.50–0:52.57](https://www.youtube.com/watch?v=2ngeJPTF5w4&t=50s) | 0.07 ± 0.04 |
| [2021-5813/brushed-hopper-and-feeder-tower](../data/robots/2021/5813.json) | C | `playback-feed-time` | [0:53.07–0:53.13](https://www.youtube.com/watch?v=2ngeJPTF5w4&t=51s) | 0.06 ± 0.04 |
| [2021-5813/brushed-hopper-and-feeder-tower](../data/robots/2021/5813.json) | C | `playback-feed-time` | [0:53.60–0:53.67](https://www.youtube.com/watch?v=2ngeJPTF5w4&t=51s) | 0.07 ± 0.04 |
| [2021-5813/intake](../data/robots/2021/5813.json) | C | `playback-transfer-time` | [0:37.30–0:37.57](https://www.youtube.com/watch?v=2ngeJPTF5w4&t=35s) | 0.27 ± 0.07 |

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2021-2910/swerve-drive](../data/robots/2021/2910.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2021-6328/separate-accelerator-wheels](../data/robots/2021/6328.json) | C | The volley is timed on the launcher. The internal accelerator contact is obscured. |
| [2021-971/drivetrain](../data/robots/2021/971.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2021-971/localizer](../data/robots/2021/971.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |

### 2022

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2022-148/climber](../data/robots/2022/148.json) | C | `playback-climb-time` | [1:21.55–1:22.95](https://www.youtube.com/watch?v=tVhXE8RNocU&t=79s) | 1.4 ± 0.19 |
| [2022-148/intake](../data/robots/2022/148.json) | C | `playback-transfer-time` | [1:31.12–1:31.29](https://www.youtube.com/watch?v=tVhXE8RNocU&t=89s) | 0.17 ± 0.06 |
| [2022-1577/intake](../data/robots/2022/1577.json) | C | `playback-transfer-time` | [0:04.80–0:05.08](https://www.youtube.com/watch?v=-61gXj3da-o&t=2s) | 0.28 ± 0.1 |
| [2022-1619/shooter](../data/robots/2022/1619.json) | C | `playback-release-time` | [0:32.43–0:32.50](https://www.youtube.com/watch?v=n00526sB2JI&t=30s) | 0.07 ± 0.04 |
| [2022-1678/indexer-or-pooper](../data/robots/2022/1678.json) | C | `playback-release-time` | [0:29.70–0:29.83](https://www.youtube.com/watch?v=RiUaItTKomU&t=27s) | 0.13 ± 0.06 |
| [2022-1678/indexer-or-pooper](../data/robots/2022/1678.json) | C | `playback-release-time` | [0:30.33–0:30.46](https://www.youtube.com/watch?v=RiUaItTKomU&t=28s) | 0.13 ± 0.06 |
| [2022-1690/shooter-and-hood](../data/robots/2022/1690.json) | C | `playback-shot-gap` | [1:13.21–1:14.41](https://www.youtube.com/watch?v=9s7zUlTgnDc&t=71s) | 1.2 ± 0.07 |
| [2022-1690/shooter-and-hood](../data/robots/2022/1690.json) | C | `playback-shot-gap` | [1:14.41–1:15.78](https://www.youtube.com/watch?v=9s7zUlTgnDc&t=72s) | 1.37 ± 0.07 |
| [2022-1690/truss-reactor-climber](../data/robots/2022/1690.json) | C | `playback-climb-time` | [2:27.53–2:30.65](https://www.youtube.com/watch?v=7jxxmzWwlZY&t=145s) | 3.12 ± 0.19 |
| [2022-1771/intake](../data/robots/2022/1771.json) | C | `playback-transfer-time` | [0:10.12–0:10.46](https://www.youtube.com/watch?v=mBihobC-ijA&t=8s) | 0.34 ± 0.1 |
| [2022-254/dual-intakes](../data/robots/2022/254.json) | C | `playback-transfer-time` | [1:00.83–1:01.13](https://www.youtube.com/watch?v=onkTq9ga6Xc&t=58s) | 0.3 ± 0.08 |
| [2022-254/dual-intakes](../data/robots/2022/254.json) | C | `playback-transfer-time` | [1:01.46–1:01.63](https://www.youtube.com/watch?v=onkTq9ga6Xc&t=59s) | 0.17 ± 0.08 |
| [2022-254/dual-intakes](../data/robots/2022/254.json) | C | `playback-transfer-time` | [1:01.63–1:01.83](https://www.youtube.com/watch?v=onkTq9ga6Xc&t=59s) | 0.2 ± 0.08 |
| [2022-254/dual-intakes](../data/robots/2022/254.json) | C | `playback-transfer-time` | [1:01.90–1:02.23](https://www.youtube.com/watch?v=onkTq9ga6Xc&t=59s) | 0.33 ± 0.08 |
| [2022-5172/shooter](../data/robots/2022/5172.json) | C | `playback-release-time` | [0:07.60–0:07.67](https://www.youtube.com/watch?v=PULGf4Zvps0&t=5s) | 0.07 ± 0.04 |
| [2022-5172/shooter](../data/robots/2022/5172.json) | C | `playback-shot-gap` | [0:13.00–0:14.63](https://www.youtube.com/watch?v=PULGf4Zvps0&t=11s) | 1.63 ± 0.07 |
| [2022-5940/gut](../data/robots/2022/5940.json) | C | `playback-feed-time` | [0:05.30–0:05.81](https://www.youtube.com/watch?v=Yx3drL6_gKI&t=3s) | 0.51 ± 0.08 |
| [2022-5940/gut](../data/robots/2022/5940.json) | C | `playback-feed-time` | [0:06.61–0:07.11](https://www.youtube.com/watch?v=Yx3drL6_gKI&t=4s) | 0.5 ± 0.08 |
| [2022-624/shooter](../data/robots/2022/624.json) | C | `playback-shot-gap` | [0:54.04–0:54.25](https://www.youtube.com/watch?v=UUrBm5_JU9w&t=52s) | 0.21 ± 0.06 |
| [2022-624/vector-intake](../data/robots/2022/624.json) | C | `playback-transfer-time` | [0:46.71–0:47.00](https://www.youtube.com/watch?v=UUrBm5_JU9w&t=44s) | 0.29 ± 0.07 |
| [2022-67/indexer](../data/robots/2022/67.json) | C | `playback-feed-time` | [0:24.19–0:24.39](https://www.youtube.com/watch?v=NiX7I3RAyLg&t=22s) | 0.2 ± 0.07 |
| [2022-67/shooter](../data/robots/2022/67.json) | B | `playback-release-time` | [0:24.39–0:24.46](https://www.youtube.com/watch?v=NiX7I3RAyLg&t=22s) | 0.07 ± 0.04 |
| [2022-6800/flywheel](../data/robots/2022/6800.json) | C | `playback-release-time` | [1:48.20–1:48.27](https://www.youtube.com/watch?v=i4QskCG2ttc&t=106s) | 0.07 ± 0.04 |
| [2022-7034/intake](../data/robots/2022/7034.json) | C | `playback-retract-time` | [2:31.82–2:32.02](https://www.youtube.com/watch?v=XQcVoFaHaCU&t=149s) | 0.2 ± 0.08 |
| [2022-7034/intake](../data/robots/2022/7034.json) | C | `playback-transfer-time` | [2:31.32–2:31.62](https://www.youtube.com/watch?v=XQcVoFaHaCU&t=149s) | 0.3 ± 0.08 |

**Newly indexed team reports**

| Mechanism | Grade | Metric | Reported value and context |
| --- | :---: | --- | --- |
| [2022-1706/climber](../data/robots/2022/1706.json) | C | `climb-time` | [The team estimates the pull to high, excluding approach, at about 12 s](https://www.youtube.com/watch?v=MyxAfBOeiJ4) |
| [2022-4499/feeder](../data/robots/2022/4499.json) | C | `feed-time` | [Two balls reach the shooter in under 1 s](https://highlandersfrc.com/wp-content/uploads/2026/01/2022_SpecSheet_Maverick.pdf) |
| [2022-6328/vision-and-odometry](../data/robots/2022/6328.json) | A | `localization-error` | [Median odometry error while shooting on Einstein, against Zebra tracking 47 cm](https://www.chiefdelphi.com/t/398645/134) |

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2022-111/auto-path-follower](../data/robots/2022/111.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2022-111/climber](../data/robots/2022/111.json) | B | No usable recording located for this action. No clear start and end of the named support or lift action. Suspension alone cannot time a climb. |
| [2022-111/feed-system](../data/robots/2022/111.json) | C | No usable recording located for this action. Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2022-111/limelight-aiming](../data/robots/2022/111.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2022-111/shooter-with-adjustable-hood](../data/robots/2022/111.json) | C | No usable recording located for this action. No clear launch separation or consecutive exits attributable to this shooter. |
| [2022-111/swerve-drive](../data/robots/2022/111.json) | C | No usable recording located for this action. No usable continuous view for a chassis or turret measurement. |
| [2022-118/narrow-upper-structure](../data/robots/2022/118.json) | C | Structural description only. Motion of the robot cannot measure this structure in isolation. |
| [2022-118/over-centering-hooks](../data/robots/2022/118.json) | C | No clear start and end of the named support or lift action. Suspension alone cannot time a climb. |
| [2022-118/swerve-drive](../data/robots/2022/118.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-1323/intake](../data/robots/2022/1323.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2022-1323/swerve-drive](../data/robots/2022/1323.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-1323/turret-shooter](../data/robots/2022/1323.json) | C | No clear launch separation or consecutive exits attributable to this shooter. |
| [2022-148/inverted-swerve](../data/robots/2022/148.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-1577/drivetrain](../data/robots/2022/1577.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-1619/collector](../data/robots/2022/1619.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2022-1619/swerve-drive](../data/robots/2022/1619.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-1678/singulator](../data/robots/2022/1678.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2022-1678/vision-align-and-snaps](../data/robots/2022/1678.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2022-1690/position-tracker-and-skid-detection](../data/robots/2022/1690.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2022-1690/shooting-simulation](../data/robots/2022/1690.json) | B | No synchronized command trace or reported response that isolates the named control behavior. |
| [2022-1690/swerve-drive](../data/robots/2022/1690.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-1706/double-intake](../data/robots/2022/1706.json) | C | No usable recording located for this action. Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2022-1706/indexer](../data/robots/2022/1706.json) | C | No usable recording located for this action. Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2022-1706/limelight-pose](../data/robots/2022/1706.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2022-1706/shooter](../data/robots/2022/1706.json) | A | No usable recording located for this action. No clear launch separation or consecutive exits attributable to this shooter. |
| [2022-1706/turret](../data/robots/2022/1706.json) | C | No usable recording located for this action. No usable continuous view for a chassis or turret measurement. |
| [2022-176/four-bar-intake](../data/robots/2022/176.json) | C | No usable recording located for this action. Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2022-176/shooter](../data/robots/2022/176.json) | C | No usable recording located for this action. No clear launch separation or consecutive exits attributable to this shooter. |
| [2022-1771/climber](../data/robots/2022/1771.json) | C | No clear start and end of the named support or lift action. Suspension alone cannot time a climb. |
| [2022-1771/drivetrain](../data/robots/2022/1771.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-1771/odometry-and-paths](../data/robots/2022/1771.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2022-1771/wooden-structure](../data/robots/2022/1771.json) | C | Structural description only. Motion of the robot cannot measure this structure in isolation. |
| [2022-2056/elevator-and-color-sorting](../data/robots/2022/2056.json) | C | No usable recording located for this action. Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2022-2056/intake](../data/robots/2022/2056.json) | C | No usable recording located for this action. Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2022-254/goal-tracking](../data/robots/2022/254.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2022-254/serializer](../data/robots/2022/254.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2022-254/stinger](../data/robots/2022/254.json) | C | No clear start and end of the named support or lift action. Suspension alone cannot time a climb. |
| [2022-254/wrong-ball-rejection](../data/robots/2022/254.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2022-27/hopper-with-clutch](../data/robots/2022/27.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2022-27/status-lights](../data/robots/2022/27.json) | C | The demonstration shows colors changing without a trigger tied to a known robot state. |
| [2022-27/swerve-drive](../data/robots/2022/27.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-2910/swerve-drivetrain](../data/robots/2022/2910.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-3310/drivetrain](../data/robots/2022/3310.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-3310/indexer-and-s-curve](../data/robots/2022/3310.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2022-3310/intake](../data/robots/2022/3310.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2022-3310/shooter-and-hood](../data/robots/2022/3310.json) | C | No clear launch separation or consecutive exits attributable to this shooter. |
| [2022-4414/drive-frame](../data/robots/2022/4414.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-4414/intake](../data/robots/2022/4414.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2022-4414/outer-box-frame](../data/robots/2022/4414.json) | C | Structural description only. Motion of the robot cannot measure this structure in isolation. |
| [2022-5172/swerve-drive](../data/robots/2022/5172.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-624/autonomous-system](../data/robots/2022/624.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2022-624/swerve-drive](../data/robots/2022/624.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2022-624/vision](../data/robots/2022/624.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2022-6328/color-sensor](../data/robots/2022/6328.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2022-6328/intake](../data/robots/2022/6328.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2022-67/double-intake](../data/robots/2022/67.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2022-6800/limelight-hub-tracking](../data/robots/2022/6800.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2022-7034/indexer](../data/robots/2022/7034.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2022-7034/shooter](../data/robots/2022/7034.json) | C | No clear launch separation or consecutive exits attributable to this shooter. |
| [2022-973/conveyor](../data/robots/2022/973.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2022-973/shooter](../data/robots/2022/973.json) | C | No clear launch separation or consecutive exits attributable to this shooter. |

### 2023

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2023-111/gripper](../data/robots/2023/111.json) | C | `playback-transfer-time` | [0:05.28–0:05.74](https://www.youtube.com/watch?v=Owx0vMR-j-A&t=3s) | 0.46 ± 0.12 |
| [2023-118/swiper](../data/robots/2023/118.json) | C | `playback-release-time` | [0:05.73–0:05.87](https://www.youtube.com/watch?v=S5eLsYXQAIY&t=3s) | 0.14 ± 0.07 |
| [2023-1323/horizontal-and-vertical-elevators](../data/robots/2023/1323.json) | B | `playback-retract-time` | [0:09.78–0:10.21](https://www.youtube.com/watch?v=v9LpGpjBBas&t=7s) | 0.43 ± 0.13 |
| [2023-1577/arm](../data/robots/2023/1577.json) | C | `playback-lift-time` | [1:35.04–1:36.00](https://www.youtube.com/watch?v=5U5oW3GQX6w&t=93s) | 0.96 ± 0.14 |
| [2023-1690/arm-with-differential-wrist](../data/robots/2023/1690.json) | C | `playback-deploy-time` | [1:17.32–1:18.52](https://www.youtube.com/watch?v=9n5jAUfXYtI&t=75s) | 1.2 ± 0.14 |
| [2023-1690/claw](../data/robots/2023/1690.json) | C | `playback-release-time` | [2:04.12–2:04.28](https://www.youtube.com/watch?v=9n5jAUfXYtI&t=122s) | 0.16 ± 0.07 |
| [2023-1690/handoff-to-the-arm](../data/robots/2023/1690.json) | C | `playback-feed-time` | [0:40.92–0:41.52](https://www.youtube.com/watch?v=9n5jAUfXYtI&t=38s) | 0.6 ± 0.12 |
| [2023-2046/claw](../data/robots/2023/2046.json) | C | `playback-release-time` | [5:40.84–5:41.01](https://www.youtube.com/watch?v=2NLt-NnRgAo&t=338s) | 0.17 ± 0.09 |
| [2023-2056/intake](../data/robots/2023/2056.json) | C | `playback-transfer-time` | [0:23.92–0:24.26](https://www.youtube.com/watch?v=IfX5bYZahtg&t=21s) | 0.34 ± 0.13 |
| [2023-2910/intake](../data/robots/2023/2910.json) | B | `playback-transfer-time` | [0:05.40–0:05.63](https://www.youtube.com/watch?v=GRmIriirBhg&t=3s) | 0.23 ± 0.1 |
| [2023-4414/continuous-belt-elevator](../data/robots/2023/4414.json) | C | `playback-deploy-time` | [0:04.83–0:05.42](https://www.youtube.com/watch?v=yemH1sbKSQ4&t=2s) | 0.59 ± 0.12 |
| [2023-4414/continuous-belt-elevator](../data/robots/2023/4414.json) | C | `playback-retract-time` | [0:05.50–0:05.92](https://www.youtube.com/watch?v=yemH1sbKSQ4&t=3s) | 0.42 ± 0.1 |
| [2023-5460/drivetrain](../data/robots/2023/5460.json) | C | `playback-ascent-time` | [0:02.30–0:03.60](https://www.youtube.com/watch?v=ff1TQMWaZ9M&t=0s) | 1.3 ± 0.16 |
| [2023-5940/swerve](../data/robots/2023/5940.json) | B | `playback-line-time` | [0:08.54–0:09.04](https://www.youtube.com/watch?v=9lz-ed8U4ps&t=6s) | 0.5 ± 0.14 |
| [2023-5940/swerve](../data/robots/2023/5940.json) | B | `playback-line-time` | [0:14.62–0:15.08](https://www.youtube.com/watch?v=9lz-ed8U4ps&t=12s) | 0.46 ± 0.14 |
| [2023-6036/rollers](../data/robots/2023/6036.json) | B | `playback-transfer-time` | [0:23.39–0:24.59](https://www.youtube.com/watch?v=JjuG2zb0xWs&t=21s) | 1.2 ± 0.2 |
| [2023-7407/drivetrain](../data/robots/2023/7407.json) | C | `playback-ascent-time` | [1:06.03–1:07.80](https://www.youtube.com/watch?v=-HpeQnS88Is&t=64s) | 1.77 ± 0.18 |
| [2023-7407/floor-intake](../data/robots/2023/7407.json) | C | `playback-deploy-time` | [1:03.60–1:03.76](https://www.youtube.com/watch?v=-HpeQnS88Is&t=61s) | 0.16 ± 0.07 |
| [2023-930/belt-manipulator](../data/robots/2023/930.json) | C | `playback-deploy-time` | [6:27.32–6:27.62](https://www.youtube.com/watch?v=wzWFWZzy9C8&t=385s) | 0.3 ± 0.12 |

**Newly indexed team reports**

| Mechanism | Grade | Metric | Reported value and context |
| --- | :---: | --- | --- |
| [2023-111/apriltag-auto-align](../data/robots/2023/111.json) | C | `localization-error` | [Position error at Midwest with one Limelight and odometry, about 12 in](https://www.chiefdelphi.com/t/420243/245) |
| [2023-111/apriltag-auto-align](../data/robots/2023/111.json) | C | `localization-error` | [Position error on the practice field with one Limelight and odometry, about 3 in](https://www.chiefdelphi.com/t/420243/245) |
| [2023-254/laterator](../data/robots/2023/254.json) | C | `extension-time` | [Full 49.875 in inclined stroke in 0.18 s. V6 technical binder, page 13. Load and timing method unspecified.](https://media.team254.com/2023/10/90bc07c6-2023-Tech-Binder-V6.pdf) |
| [2023-7407/photonvision-odometry](../data/robots/2023/7407.json) | C | `localization-error` | [Accuracy seen in February, about 2 cm](https://www.chiefdelphi.com/t/421571/92) |

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2023-111/maxswerve-base](../data/robots/2023/111.json) | B | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2023-111/wrist](../data/robots/2023/111.json) | C | Joint motion overlaps carriage or chassis motion and its own endpoints are unclear. |
| [2023-118/edgewalker](../data/robots/2023/118.json) | C | No clear view ties both ends of a loaded ascent or hook stroke to this mechanism. |
| [2023-1323/object-detection](../data/robots/2023/1323.json) | C | No synchronized detection and ground truth for the game piece. |
| [2023-1678/alignment-without-vision](../data/robots/2023/1678.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2023-1690/game-piece-detection-camera](../data/robots/2023/1690.json) | C | No synchronized detection and ground truth for the game piece. |
| [2023-1690/swerve-drive](../data/robots/2023/1690.json) | C | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2023-1731/arm](../data/robots/2023/1731.json) | C | Arm, bar or carriage motion lacks a visible stroke endpoint. |
| [2023-1731/wrist](../data/robots/2023/1731.json) | C | Joint motion overlaps carriage or chassis motion and its own endpoints are unclear. |
| [2023-2046/swerve-drive](../data/robots/2023/2046.json) | B | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2023-2056/auto-aim](../data/robots/2023/2056.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2023-2056/autonomous-driving](../data/robots/2023/2056.json) | C | No verified start and finish for the stated routine or synchronized tracking logs. |
| [2023-2056/swerve-module-covers](../data/robots/2023/2056.json) | C | No controlled test isolates this packaging or structural feature from the full robot. |
| [2023-2468/arm-and-wrist](../data/robots/2023/2468.json) | C | Joint motion overlaps carriage or chassis motion and its own endpoints are unclear. |
| [2023-2468/cascade](../data/robots/2023/2468.json) | B | Arm, bar or carriage motion lacks a visible stroke endpoint. |
| [2023-254/articulating-roller-claw](../data/robots/2023/254.json) | C | Cannot track first piece motion through separation or two uninterrupted releases. |
| [2023-254/floor-intake](../data/robots/2023/254.json) | C | Contact or capture is obscured or outside the shot. |
| [2023-254/localization](../data/robots/2023/254.json) | C | No synchronized pose estimate and independent position reference. |
| [2023-2767/frame](../data/robots/2023/2767.json) | C | No controlled test isolates this packaging or structural feature from the full robot. |
| [2023-2767/health-check](../data/robots/2023/2767.json) | C | No synchronized readout or test result isolates the response of this subsystem. |
| [2023-2767/swerve](../data/robots/2023/2767.json) | C | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2023-2910/autonomous-software](../data/robots/2023/2910.json) | C | No verified start and finish for the stated routine or synchronized tracking logs. |
| [2023-2910/vision-and-automatic-cone-scoring](../data/robots/2023/2910.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2023-3538/elbow-control](../data/robots/2023/3538.json) | A | Joint motion overlaps carriage or chassis motion and its own endpoints are unclear. |
| [2023-3538/intake](../data/robots/2023/3538.json) | C | Contact or capture is obscured or outside the shot. |
| [2023-3538/swerve-on-custom-colson-wheels](../data/robots/2023/3538.json) | C | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2023-4414/12-motor-swerve](../data/robots/2023/4414.json) | C | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2023-4414/button-board-and-auto-drive](../data/robots/2023/4414.json) | B | No visible control activation or independent on-target indication isolates assisted motion. |
| [2023-5460/node-targeting](../data/robots/2023/5460.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2023-5727/autonomous-routines](../data/robots/2023/5727.json) | C | No verified start and finish for the stated routine or synchronized tracking logs. |
| [2023-5727/swerve-base](../data/robots/2023/5727.json) | C | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2023-5940/auto-placement](../data/robots/2023/5940.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2023-5940/cone-intake](../data/robots/2023/5940.json) | C | Contact or capture is obscured or outside the shot. |
| [2023-5940/end-effector](../data/robots/2023/5940.json) | B | Cannot track first piece motion through separation or two uninterrupted releases. |
| [2023-5940/forks](../data/robots/2023/5940.json) | C | No clear view ties both ends of a loaded ascent or hook stroke to this mechanism. |
| [2023-6036/arm-trajectories](../data/robots/2023/6036.json) | B | No synchronized readout or test result isolates the response of this subsystem. |
| [2023-6036/automatic-placement](../data/robots/2023/6036.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2023-6036/swerve](../data/robots/2023/6036.json) | B | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2023-6329/drivetrain](../data/robots/2023/6329.json) | C | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2023-7407/arm-rotary-joint](../data/robots/2023/7407.json) | C | Joint motion overlaps carriage or chassis motion and its own endpoints are unclear. |
| [2023-7407/elevator](../data/robots/2023/7407.json) | C | Arm, bar or carriage motion lacks a visible stroke endpoint. |

### 2024

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2024-103/under-bumper-intake-and-transfer](../data/robots/2024/103.json) | C | `playback-transfer-time` | [0:11.26–0:11.51](https://www.youtube.com/watch?v=ihsEKGrrbzc&t=9s) | 0.25 ± 0.09 |
| [2024-103/under-bumper-intake-and-transfer](../data/robots/2024/103.json) | C | `playback-transfer-time` | [0:16.07–0:16.47](https://www.youtube.com/watch?v=ihsEKGrrbzc&t=14s) | 0.4 ± 0.1 |
| [2024-1678/climber](../data/robots/2024/1678.json) | C | `playback-climb-time` | [1:21.80–1:22.50](https://www.youtube.com/watch?v=RTVF_EQf5AA&t=79s) | 0.7 ± 0.17 |
| [2024-1678/over-the-bumper-intake](../data/robots/2024/1678.json) | C | `playback-transfer-time` | [0:55.10–0:55.30](https://www.youtube.com/watch?v=RTVF_EQf5AA&t=53s) | 0.2 ± 0.09 |
| [2024-1678/over-the-bumper-intake](../data/robots/2024/1678.json) | C | `playback-transfer-time` | [0:55.90–0:56.10](https://www.youtube.com/watch?v=RTVF_EQf5AA&t=53s) | 0.2 ± 0.09 |
| [2024-1678/over-the-bumper-intake](../data/robots/2024/1678.json) | C | `playback-transfer-time` | [0:56.83–0:57.10](https://www.youtube.com/watch?v=RTVF_EQf5AA&t=54s) | 0.27 ± 0.09 |
| [2024-1678/over-the-bumper-intake](../data/robots/2024/1678.json) | C | `playback-transfer-time` | [0:57.83–0:58.03](https://www.youtube.com/watch?v=RTVF_EQf5AA&t=55s) | 0.2 ± 0.09 |
| [2024-1678/over-the-bumper-intake](../data/robots/2024/1678.json) | C | `playback-transfer-time` | [0:58.97–0:59.17](https://www.youtube.com/watch?v=RTVF_EQf5AA&t=56s) | 0.2 ± 0.09 |
| [2024-1678/over-the-bumper-intake](../data/robots/2024/1678.json) | C | `playback-transfer-time` | [1:00.10–1:00.37](https://www.youtube.com/watch?v=RTVF_EQf5AA&t=58s) | 0.27 ± 0.09 |
| [2024-1678/over-the-bumper-intake](../data/robots/2024/1678.json) | C | `playback-transfer-time` | [1:01.07–1:01.27](https://www.youtube.com/watch?v=RTVF_EQf5AA&t=59s) | 0.2 ± 0.09 |
| [2024-1690/arm-pivot](../data/robots/2024/1690.json) | C | `playback-deploy-time` | [0:52.28–0:52.64](https://www.youtube.com/watch?v=1iyUdlndgBE&t=50s) | 0.36 ± 0.11 |
| [2024-1690/climb](../data/robots/2024/1690.json) | C | `playback-climb-time` | [1:18.96–1:19.52](https://www.youtube.com/watch?v=1iyUdlndgBE&t=76s) | 0.56 ± 0.12 |
| [2024-1690/shooter](../data/robots/2024/1690.json) | C | `playback-release-time` | [0:23.76–0:24.00](https://www.youtube.com/watch?v=1iyUdlndgBE&t=21s) | 0.24 ± 0.08 |
| [2024-1690/shooter](../data/robots/2024/1690.json) | C | `playback-release-time` | [0:53.40–0:53.64](https://www.youtube.com/watch?v=1iyUdlndgBE&t=51s) | 0.24 ± 0.08 |
| [2024-1706/front-and-back-intakes](../data/robots/2024/1706.json) | C | `playback-transfer-time` | [1:21.60–1:21.80](https://www.youtube.com/watch?v=s1pZHbQDQNk&t=79s) | 0.2 ± 0.09 |
| [2024-1706/front-and-back-intakes](../data/robots/2024/1706.json) | C | `playback-transfer-time` | [1:23.20–1:23.40](https://www.youtube.com/watch?v=s1pZHbQDQNk&t=81s) | 0.2 ± 0.09 |
| [2024-1771/chameleon-climber](../data/robots/2024/1771.json) | C | `playback-climb-time` | [2:34.49–2:35.62](https://www.youtube.com/watch?v=wtvGQUI3g_A&t=152s) | 1.13 ± 0.14 |
| [2024-1778/intake](../data/robots/2024/1778.json) | C | `playback-transfer-time` | [0:11.50–0:11.79](https://www.youtube.com/watch?v=A6M1BSTaMFw&t=9s) | 0.29 ± 0.08 |
| [2024-2974/intake](../data/robots/2024/2974.json) | C | `playback-transfer-time` | [0:21.17–0:21.33](https://www.youtube.com/watch?v=ohGKEKJsuFs&t=19s) | 0.16 ± 0.09 |
| [2024-359/shooter](../data/robots/2024/359.json) | C | `playback-shot-gap` | [0:41.27–0:43.71](https://www.youtube.com/watch?v=_hxATpue968&t=39s) | 2.44 ± 0.09 |
| [2024-359/shooter](../data/robots/2024/359.json) | C | `playback-shot-gap` | [0:43.71–0:46.21](https://www.youtube.com/watch?v=_hxATpue968&t=41s) | 2.5 ± 0.09 |
| [2024-359/shooter](../data/robots/2024/359.json) | C | `playback-shot-gap` | [0:46.21–0:48.28](https://www.youtube.com/watch?v=_hxATpue968&t=44s) | 2.07 ± 0.09 |
| [2024-359/shooter](../data/robots/2024/359.json) | C | `playback-shot-gap` | [0:48.28–0:54.39](https://www.youtube.com/watch?v=_hxATpue968&t=46s) | 6.11 ± 0.09 |
| [2024-4613/fixed-shooter-reveal-and-regional-robot](../data/robots/2024/4613.json) | C | `playback-shot-gap` | [0:29.08–0:31.67](https://www.youtube.com/watch?v=AaAfX_DwbJ0&t=27s) | 2.59 ± 0.09 |
| [2024-4613/fixed-shooter-reveal-and-regional-robot](../data/robots/2024/4613.json) | C | `playback-shot-gap` | [0:31.67–0:35.00](https://www.youtube.com/watch?v=AaAfX_DwbJ0&t=29s) | 3.33 ± 0.09 |
| [2024-4613/fixed-shooter-reveal-and-regional-robot](../data/robots/2024/4613.json) | C | `playback-shot-gap` | [0:35.00–0:40.38](https://www.youtube.com/watch?v=AaAfX_DwbJ0&t=33s) | 5.38 ± 0.09 |

**Newly indexed team reports**

| Mechanism | Grade | Metric | Reported value and context |
| --- | :---: | --- | --- |
| [2024-1690/shooter](../data/robots/2024/1690.json) | C | `shooter-speed-spec` | [Rollers are geared up 60:36 to a maximum of roughly 8500 rpm](https://www.chiefdelphi.com/t/455350/38) |
| [2024-1690/trigger](../data/robots/2024/1690.json) | B | `sensor-loop-period` | [The 20 ms robot loop sometimes missed a sensor reading, so the intake code runs at 5 ms](https://www.youtube.com/watch?v=jB7OqueRYf0) |
| [2024-254/amplifier](../data/robots/2024/254.json) | C | `extension-time` | [The elevator covers its 17 in range in under 1 s](https://media.team254.com/2024/10/8f2607a0-2024-Tech-Binder.pdf) |
| [2024-254/localization](../data/robots/2024/254.json) | C | `localization-error` | [Pinhole position error from the wing line and beyond, one camera, with a very accurate camera height and pitch, generally under 10 cm](https://www.chiefdelphi.com/t/472576/76) |

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2024-103/amp-bar](../data/robots/2024/103.json) | C | Arm, bar or carriage motion lacks a visible stroke endpoint. |
| [2024-1323/vision](../data/robots/2024/1323.json) | C | No synchronized pose estimate and independent position reference. |
| [2024-1678/localization](../data/robots/2024/1678.json) | C | No synchronized pose estimate and independent position reference. |
| [2024-1678/shooter-pivot](../data/robots/2024/1678.json) | C | Joint motion overlaps carriage or chassis motion and its own endpoints are unclear. |
| [2024-1678/shot-table](../data/robots/2024/1678.json) | C | No synchronized readout or test result isolates the response of this subsystem. |
| [2024-1690/low-packaging](../data/robots/2024/1690.json) | C | No controlled test isolates this packaging or structural feature from the full robot. |
| [2024-1690/trap-mechanism](../data/robots/2024/1690.json) | C | Cannot track first piece motion through separation or two uninterrupted releases. |
| [2024-1706/plate-structure](../data/robots/2024/1706.json) | B | No controlled test isolates this packaging or structural feature from the full robot. |
| [2024-1706/vision-and-odometry](../data/robots/2024/1706.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2024-1756/intake](../data/robots/2024/1756.json) | C | Contact or capture is obscured or outside the shot. |
| [2024-1771/swerve-drive](../data/robots/2024/1771.json) | C | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2024-1796/shooter](../data/robots/2024/1796.json) | C | Cannot track first piece motion through separation or two uninterrupted releases. |
| [2024-1796/vision](../data/robots/2024/1796.json) | C | No synchronized pose estimate and independent position reference. |
| [2024-2056/after-buzzer-climber](../data/robots/2024/2056.json) | C | No clear view ties both ends of a loaded ascent or hook stroke to this mechanism. |
| [2024-2056/driver-feedback](../data/robots/2024/2056.json) | C | No synchronized readout or test result isolates the response of this subsystem. |
| [2024-2910/load-from-any-angle-feed](../data/robots/2024/2910.json) | C | Contact or capture is obscured or outside the shot. |
| [2024-2910/turret-tracking](../data/robots/2024/2910.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2024-2974/auto-path-following](../data/robots/2024/2974.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2024-2974/conveyor](../data/robots/2024/2974.json) | C | The internal path is hidden at a transfer landmark. |
| [2024-2974/note-cover](../data/robots/2024/2974.json) | C | No controlled test isolates this packaging or structural feature from the full robot. |
| [2024-3005/launcher](../data/robots/2024/3005.json) | A | Cannot track first piece motion through separation or two uninterrupted releases. |
| [2024-3005/pivot](../data/robots/2024/3005.json) | C | Joint motion overlaps carriage or chassis motion and its own endpoints are unclear. |
| [2024-3005/swerve-drive-with-tpu-wheels](../data/robots/2024/3005.json) | C | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2024-33/intake](../data/robots/2024/33.json) | B | Contact or capture is obscured or outside the shot. |
| [2024-33/vision](../data/robots/2024/33.json) | C | No synchronized pose estimate and independent position reference. |
| [2024-3467/auto-note-pickup](../data/robots/2024/3467.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2024-3467/harmony-hooks](../data/robots/2024/3467.json) | C | No clear view ties both ends of a loaded ascent or hook stroke to this mechanism. |
| [2024-3467/trap-blower](../data/robots/2024/3467.json) | C | No isolated blower action in the trap sequence. |
| [2024-3467/under-bumper-intake](../data/robots/2024/3467.json) | C | Contact or capture is obscured or outside the shot. |
| [2024-3478/climbing-hooks](../data/robots/2024/3478.json) | C | No clear view ties both ends of a loaded ascent or hook stroke to this mechanism. |
| [2024-604/launcher](../data/robots/2024/604.json) | C | Cannot track first piece motion through separation or two uninterrupted releases. |
| [2024-604/particle-filter-localization](../data/robots/2024/604.json) | C | No synchronized pose estimate and independent position reference. |
| [2024-6328/auto-align-for-amp-and-climb](../data/robots/2024/6328.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2024-6328/dead-axle-rollers](../data/robots/2024/6328.json) | C | Contact or capture is obscured or outside the shot. |
| [2024-6328/fangs](../data/robots/2024/6328.json) | C | No clear view ties both ends of a loaded ascent or hook stroke to this mechanism. |
| [2024-6328/trajectory-following](../data/robots/2024/6328.json) | C | No verified start and finish for the stated routine or synchronized tracking logs. |
| [2024-9483/amp-scoring-from-the-intake](../data/robots/2024/9483.json) | C | Contact or capture is obscured or outside the shot. |

### 2025

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2025-111/algae-gripper](../data/robots/2025/111.json) | B | `playback-transfer-time` | [0:14.27–0:14.60](https://www.youtube.com/watch?v=FIfwP9b8D7s&t=12s) | 0.33 ± 0.1 |
| [2025-118/end-effector](../data/robots/2025/118.json) | C | `playback-release-time` | [1:38.43–1:38.56](https://www.youtube.com/watch?v=ndos8iP0w88&t=96s) | 0.13 ± 0.07 |
| [2025-118/end-effector](../data/robots/2025/118.json) | C | `playback-transfer-time` | [0:40.74–0:41.74](https://www.youtube.com/watch?v=ndos8iP0w88&t=38s) | 1.0 ± 0.16 |
| [2025-118/end-effector](../data/robots/2025/118.json) | C | `playback-transfer-time` | [1:44.50–1:45.81](https://www.youtube.com/watch?v=ndos8iP0w88&t=102s) | 1.31 ± 0.21 |
| [2025-1771/elevator](../data/robots/2025/1771.json) | C | `playback-lift-time` | [0:23.00–0:23.13](https://www.youtube.com/watch?v=uqmYobZdajo&t=21s) | 0.13 ± 0.07 |
| [2025-1771/elevator](../data/robots/2025/1771.json) | C | `playback-retract-time` | [0:18.47–0:18.83](https://www.youtube.com/watch?v=uqmYobZdajo&t=16s) | 0.36 ± 0.12 |
| [2025-1778/arm-and-manipulator](../data/robots/2025/1778.json) | C | `playback-deploy-time` | [0:06.87–0:07.57](https://www.youtube.com/watch?v=6BC1oIhyX-A&t=4s) | 0.7 ± 0.15 |
| [2025-1778/arm-and-manipulator](../data/robots/2025/1778.json) | C | `playback-deploy-time` | [0:11.20–0:11.80](https://www.youtube.com/watch?v=6BC1oIhyX-A&t=9s) | 0.6 ± 0.13 |
| [2025-1796/coral-end-effector](../data/robots/2025/1796.json) | C | `playback-release-time` | [0:08.94–0:09.11](https://www.youtube.com/watch?v=SOMal4HY_-A&t=6s) | 0.17 ± 0.09 |
| [2025-2481/climber](../data/robots/2025/2481.json) | C | `playback-climb-time` | [2:31.33–2:32.79](https://www.youtube.com/watch?v=NxCZMjOX7qA&t=149s) | 1.46 ± 0.22 |
| [2025-254/elevator](../data/robots/2025/254.json) | C | `playback-lift-time` | [0:09.98–0:10.41](https://www.youtube.com/watch?v=lIte-HVJZgY&t=7s) | 0.43 ± 0.12 |
| [2025-2910/one-bolt-arm](../data/robots/2025/2910.json) | C | `playback-deploy-time` | [1:55.77–1:56.17](https://www.youtube.com/watch?v=OcYb_mau730&t=113s) | 0.4 ± 0.12 |
| [2025-2910/one-bolt-arm](../data/robots/2025/2910.json) | C | `playback-retract-time` | [1:57.00–1:57.27](https://www.youtube.com/watch?v=OcYb_mau730&t=115s) | 0.27 ± 0.09 |
| [2025-341/handoff](../data/robots/2025/341.json) | C | `playback-transfer-time` | [0:27.63–0:28.16](https://www.youtube.com/watch?v=6DlGywSMCS4&t=25s) | 0.53 ± 0.09 |
| [2025-3683/gantry](../data/robots/2025/3683.json) | C | `playback-release-time` | [1:40.12–1:40.33](https://www.youtube.com/watch?v=g7N1Je1avWc&t=98s) | 0.21 ± 0.1 |
| [2025-4391/climber](../data/robots/2025/4391.json) | B | `playback-climb-time` | [2:25.63–2:26.23](https://www.youtube.com/watch?v=78j8oS4OfxY&t=143s) | 0.6 ± 0.16 |
| [2025-4391/shooter](../data/robots/2025/4391.json) | B | `playback-release-time` | [0:09.64–0:09.74](https://www.youtube.com/watch?v=mrBfbZyPJqE&t=7s) | 0.1 ± 0.06 |
| [2025-4678/end-effector](../data/robots/2025/4678.json) | C | `playback-release-time` | [0:48.81–0:48.98](https://www.youtube.com/watch?v=-5fMrgzJu8o&t=46s) | 0.17 ± 0.07 |
| [2025-4678/end-effector](../data/robots/2025/4678.json) | C | `playback-release-time` | [0:52.85–0:52.95](https://www.youtube.com/watch?v=-5fMrgzJu8o&t=50s) | 0.1 ± 0.06 |
| [2025-694/elevator](../data/robots/2025/694.json) | B | `playback-retract-time` | [1:10.60–1:11.10](https://www.youtube.com/watch?v=oewXodMP0-0&t=68s) | 0.5 ± 0.14 |
| [2025-694/elevator](../data/robots/2025/694.json) | B | `playback-retract-time` | [1:15.21–1:15.71](https://www.youtube.com/watch?v=oewXodMP0-0&t=73s) | 0.5 ± 0.14 |

**Newly indexed team reports**

| Mechanism | Grade | Metric | Reported value and context |
| --- | :---: | --- | --- |
| [2025-111/reef-localization](../data/robots/2025/111.json) | C | `localization-error` | [Accuracy at the reef when stationary, with vision, around +/- 0.25 in](https://www.chiefdelphi.com/t/477716/382) |
| [2025-1690/suction-cup](../data/robots/2025/1690.json) | C | `vacuum-ready-time` | [Early-season time from conveyor sensor detection to enough vacuum to move the coral, 240 ms](https://www.chiefdelphi.com/t/501057/65) |
| [2025-254/elevator](../data/robots/2025/254.json) | C | `extension-time` | [Full travel in about 0.3 s](https://media.team254.com/2025/09/985607eb-2025-Tech-Binder-254.pdf) |
| [2025-4678/cantilevered-arm](../data/robots/2025/4678.json) | C | `extension-time` | [Rest to L4 in about 0.5 s](https://www.youtube.com/watch?v=r0WVD0loIB8) |

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2025-111/climber](../data/robots/2025/111.json) | C | No clear view ties both ends of a loaded ascent or hook stroke to this mechanism. |
| [2025-111/coral-detection](../data/robots/2025/111.json) | C | No synchronized detection and ground truth for the game piece. |
| [2025-111/coral-gripper](../data/robots/2025/111.json) | B | Cannot track first piece motion through separation or two uninterrupted releases. |
| [2025-118/algae-intake](../data/robots/2025/118.json) | C | Reef removals show the end effector and do not establish floor pickup. |
| [2025-118/chassis](../data/robots/2025/118.json) | B | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2025-118/lift](../data/robots/2025/118.json) | C | Arm, bar or carriage motion lacks a visible stroke endpoint. |
| [2025-118/lua-configuration](../data/robots/2025/118.json) | C | No synchronized readout or test result isolates the response of this subsystem. |
| [2025-1323/coral-intake](../data/robots/2025/1323.json) | C | Contact or capture is obscured or outside the shot. |
| [2025-1323/vision-and-automation](../data/robots/2025/1323.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2025-1690/climber](../data/robots/2025/1690.json) | A | No clear view ties both ends of a loaded ascent or hook stroke to this mechanism. |
| [2025-1690/conveyor](../data/robots/2025/1690.json) | C | The internal path is hidden at a transfer landmark. |
| [2025-1690/coral-detection](../data/robots/2025/1690.json) | C | No synchronized detection and ground truth for the game piece. |
| [2025-1690/designed-failure-point](../data/robots/2025/1690.json) | B | No controlled test isolates this packaging or structural feature from the full robot. |
| [2025-1690/vacuum-pump](../data/robots/2025/1690.json) | C | The suction timing combines sensor, pump and seal effects. |
| [2025-1690/weight-distribution](../data/robots/2025/1690.json) | C | No controlled test isolates this packaging or structural feature from the full robot. |
| [2025-1771/coral-centering](../data/robots/2025/1771.json) | C | The internal path is hidden at a transfer landmark. |
| [2025-1778/ground-intake](../data/robots/2025/1778.json) | C | Contact or capture is obscured or outside the shot. |
| [2025-2056/auto-aim-and-vision](../data/robots/2025/2056.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2025-2231/autopilot](../data/robots/2025/2231.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2025-254/autonomous-and-auto-align-paths](../data/robots/2025/254.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2025-2910/automated-scoring](../data/robots/2025/2910.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2025-2910/coral-intake](../data/robots/2025/2910.json) | C | Contact or capture is obscured or outside the shot. |
| [2025-2910/drivebase](../data/robots/2025/2910.json) | B | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2025-3005/carpet-characterization](../data/robots/2025/3005.json) | C | No synchronized readout or test result isolates the response of this subsystem. |
| [2025-3005/coral-serializer](../data/robots/2025/3005.json) | C | The internal path is hidden at a transfer landmark. |
| [2025-3683/deep-cage-climb](../data/robots/2025/3683.json) | C | No clear view ties both ends of a loaded ascent or hook stroke to this mechanism. |
| [2025-3683/four-coral-auto](../data/robots/2025/3683.json) | B | No verified start and finish for the stated routine or synchronized tracking logs. |
| [2025-3683/ramp](../data/robots/2025/3683.json) | B | The internal path is hidden at a transfer landmark. |
| [2025-3683/swerve-base](../data/robots/2025/3683.json) | C | The available runs lack a clear straight bumper crossing or a complete obstacle transition at identifiable landmarks. |
| [2025-422/batteries](../data/robots/2025/422.json) | C | No battery voltage and current under a known load. |
| [2025-422/pose-estimation](../data/robots/2025/422.json) | C | No synchronized pose estimate and independent position reference. |
| [2025-4391/climb-camera](../data/robots/2025/4391.json) | C | No synchronized readout or test result isolates the response of this subsystem. |
| [2025-4414/ground-intake](../data/robots/2025/4414.json) | C | Contact or capture is obscured or outside the shot. |
| [2025-5940/intake](../data/robots/2025/5940.json) | C | Contact or capture is obscured or outside the shot. |
| [2025-604/auto-scoring](../data/robots/2025/604.json) | A | No visible control activation or independent on-target indication isolates assisted motion. |
| [2025-604/game-piece-sensing](../data/robots/2025/604.json) | C | No synchronized detection and ground truth for the game piece. |
| [2025-694/score-routines](../data/robots/2025/694.json) | C | No visible control activation or independent on-target indication isolates assisted motion. |
| [2025-694/vision](../data/robots/2025/694.json) | C | No synchronized pose estimate and independent position reference. |

### 2026

**Playback observations**

| Mechanism | Grade | Metric | Recording interval | Seconds |
| --- | :---: | --- | --- | --- |
| [2026-1768/4-bar-intake](../data/robots/2026/1768.json) | C | `playback-transfer-time` | [0:17.07–0:17.20](https://www.youtube.com/watch?v=nvv9AfdpOD4&t=15s) | 0.13 ± 0.05 |
| [2026-1768/4-bar-intake](../data/robots/2026/1768.json) | C | `playback-transfer-time` | [0:17.20–0:17.33](https://www.youtube.com/watch?v=nvv9AfdpOD4&t=15s) | 0.13 ± 0.05 |
| [2026-5687/drum-shooter](../data/robots/2026/5687.json) | B | `playback-shot-group-gap` | [0:16.40–0:16.53](https://www.youtube.com/watch?v=DgCb8kHfmTk&t=14s) | 0.13 ± 0.05 |
| [2026-5687/drum-shooter](../data/robots/2026/5687.json) | B | `playback-shot-group-gap` | [0:16.53–0:16.67](https://www.youtube.com/watch?v=DgCb8kHfmTk&t=14s) | 0.14 ± 0.05 |
| [2026-6800/indexer](../data/robots/2026/6800.json) | C | `playback-feed-time` | [11:07.83–11:08.07](https://www.youtube.com/watch?v=mPNj9xn-3dk&t=665s) | 0.24 ± 0.05 |

**Newly indexed team reports**

| Mechanism | Grade | Metric | Reported value and context |
| --- | :---: | --- | --- |
| [2026-1114/extending-hopper](../data/robots/2026/1114.json) | C | `hopper-capacity` | [Holds around 80 fuel](https://www.youtube.com/watch?v=ksvuenS2gGY) |
| [2026-1690/active-ramp](../data/robots/2026/1690.json) | C | `piece-speed` | [Ball speed 8 m/s](https://www.youtube.com/watch?v=n5HWLSWU4eg) |
| [2026-1690/hopper](../data/robots/2026/1690.json) | C | `hopper-capacity` | [Student estimate for the hopper with netting, about 60 fuel](https://www.youtube.com/watch?v=n5HWLSWU4eg) |
| [2026-1768/hopper](../data/robots/2026/1768.json) | C | `hopper-capacity` | [Hopper capacity in the reveal, roughly 65 fuel](https://www.chiefdelphi.com/t/team-1768-nashoba-robotics-2026-robot-reveal-nightshift/519386) |
| [2026-1768/hopper](../data/robots/2026/1768.json) | C | `hopper-capacity` | [Hopper capacity in the later technical slides, roughly 60 fuel](https://www.chiefdelphi.com/uploads/short-url/cSkTBJjJHHz68cz8b3rYZHDueja.pdf) |
| [2026-2046/hopper](../data/robots/2026/2046.json) | C | `hopper-capacity` | [Technical binder capacity for trench clearance 60 fuel](https://drive.google.com/file/d/1YBlY312kMTiV29boVv6xRt87foDIU9lk/view) |
| [2026-2046/hopper](../data/robots/2026/2046.json) | C | `hopper-capacity` | [Technical binder capacity range for crossing the bump, at least 75 fuel](https://drive.google.com/file/d/1YBlY312kMTiV29boVv6xRt87foDIU9lk/view) |
| [2026-2046/hopper](../data/robots/2026/2046.json) | C | `hopper-capacity` | [Technical binder capacity range for crossing the bump, at most 80 fuel](https://drive.google.com/file/d/1YBlY312kMTiV29boVv6xRt87foDIU9lk/view) |
| [2026-2046/hopper](../data/robots/2026/2046.json) | C | `hopper-capacity` | [Interview estimate for a full hopper, at least 70 fuel](https://www.youtube.com/watch?v=HD-UhOpBiZ0) |
| [2026-2046/hopper](../data/robots/2026/2046.json) | C | `hopper-capacity` | [Interview estimate for a full hopper, at most 80 fuel](https://www.youtube.com/watch?v=HD-UhOpBiZ0) |
| [2026-2046/hopper](../data/robots/2026/2046.json) | C | `hopper-capacity` | [Interview estimate for trench clearance, at least 50 fuel](https://www.youtube.com/watch?v=HD-UhOpBiZ0) |
| [2026-2046/hopper](../data/robots/2026/2046.json) | C | `hopper-capacity` | [Interview estimate for trench clearance, at most 60 fuel](https://www.youtube.com/watch?v=HD-UhOpBiZ0) |
| [2026-2056/hopper](../data/robots/2026/2056.json) | C | `hopper-capacity` | [Capacity, about 62 balls](https://www.youtube.com/watch?v=iruLnDDMKRs) |
| [2026-254/hopper](../data/robots/2026/254.json) | C | `hopper-capacity` | [Team site hopper capacity, at least 70 fuel](https://www.team254.com/frc/2026/) |
| [2026-254/hopper](../data/robots/2026/254.json) | C | `hopper-capacity` | [Interview estimate with the net fitted, at least 75 fuel](https://www.youtube.com/watch?v=TTjfNHw9jxM) |
| [2026-254/hopper](../data/robots/2026/254.json) | C | `hopper-capacity` | [Interview estimate with the net fitted, at most 80 fuel](https://www.youtube.com/watch?v=TTjfNHw9jxM) |
| [2026-2910/feeder](../data/robots/2026/2910.json) | C | `feed-rate` | [With the front backing board fitted, the team reports throughput of more than 30 pieces/s](https://www.chiefdelphi.com/t/521705/24) |
| [2026-2910/hopper](../data/robots/2026/2910.json) | C | `hopper-capacity` | [Capacity given in the team's championship interview (captioned), about 55 balls](https://www.youtube.com/watch?v=tKCFKqK_sXs) |
| [2026-4414/extending-hopper-and-net](../data/robots/2026/4414.json) | C | `hopper-capacity` | [Holds over the bump with the net, at least 100 balls](https://2026.team4414.com/) |
| [2026-4414/extending-hopper-and-net](../data/robots/2026/4414.json) | C | `hopper-capacity` | [Holds under the trench, at least 85 balls](https://2026.team4414.com/) |
| [2026-5687/c-code](../data/robots/2026/5687.json) | A | `loop-runtime` | [Average loop time 1.5 ms](https://www.chiefdelphi.com/t/524737) |
| [2026-5687/c-code](../data/robots/2026/5687.json) | A | `odometry-rate` | [Odometry thread 250 Hz](https://www.chiefdelphi.com/t/524737) |
| [2026-6329/net-hopper](../data/robots/2026/6329.json) | C | `hopper-capacity` | [Approximate total capacity with the new intake and net, at least 60 fuel](https://www.youtube.com/watch?v=GMLfgvYYfnU) |
| [2026-6329/net-hopper](../data/robots/2026/6329.json) | C | `hopper-capacity` | [Approximate total capacity with the new intake and net, at most 70 fuel](https://www.youtube.com/watch?v=GMLfgvYYfnU) |
| [2026-6369/hopper](../data/robots/2026/6369.json) | C | `hopper-capacity` | [Approximate capacity with the net down, at least 50 fuel](https://www.youtube.com/watch?v=FpoHvjmMULY) |
| [2026-6369/hopper](../data/robots/2026/6369.json) | C | `hopper-capacity` | [Approximate capacity with the net down, at most 55 fuel](https://www.youtube.com/watch?v=FpoHvjmMULY) |
| [2026-6369/hopper](../data/robots/2026/6369.json) | C | `hopper-capacity` | [Capacity with the net raised, up to 78 fuel](https://www.youtube.com/watch?v=FpoHvjmMULY) |
| [2026-7769/hopper](../data/robots/2026/7769.json) | C | `hopper-capacity` | [Approximate capacity range with the rack intake, at least 65 fuel](https://www.youtube.com/watch?v=6BrndIrOmgU) |
| [2026-7769/hopper](../data/robots/2026/7769.json) | C | `hopper-capacity` | [Approximate capacity range with the rack intake, at most 70 fuel](https://www.youtube.com/watch?v=6BrndIrOmgU) |

**Remaining gaps**

| Mechanism | Grade | Evidence limit |
| --- | :---: | --- |
| [2026-1114/localization](../data/robots/2026/1114.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-125/hopper](../data/robots/2026/125.json) | C | A visible load does not establish full capacity or show a distinct internal transfer. |
| [2026-125/intake](../data/robots/2026/125.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2026-125/trapezoidal-drive-base](../data/robots/2026/125.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2026-1323/four-bar-intake](../data/robots/2026/1323.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2026-1323/netted-hopper](../data/robots/2026/1323.json) | C | A visible load does not establish full capacity or show a distinct internal transfer. |
| [2026-1678/climber](../data/robots/2026/1678.json) | C | No clear start and end of the named support or lift action. Suspension alone cannot time a climb. |
| [2026-1678/localization](../data/robots/2026/1678.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-1678/shot-readiness-check](../data/robots/2026/1678.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2026-1690/drive-base](../data/robots/2026/1690.json) | B | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2026-1690/shoot-on-the-move-simulation](../data/robots/2026/1690.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2026-1690/turret-camera](../data/robots/2026/1690.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-1690/turret-zeroing](../data/robots/2026/1690.json) | B | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-1706/intake](../data/robots/2026/1706.json) | C | No usable recording located for this action. Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2026-1706/shooters](../data/robots/2026/1706.json) | B | No usable recording located for this action. No clear launch separation or consecutive exits attributable to this shooter. |
| [2026-1706/spindexer](../data/robots/2026/1706.json) | C | No usable recording located for this action. Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2026-1768/entry-roller](../data/robots/2026/1768.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2026-1768/hood](../data/robots/2026/1768.json) | C | Shot footage does not resolve hood movement relative to its support. |
| [2026-1768/swerve-drive](../data/robots/2026/1768.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2026-2046/chassis](../data/robots/2026/2046.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2026-2046/localization](../data/robots/2026/2046.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-2046/subsystem-commands-and-match-logs](../data/robots/2026/2046.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2026-2056/auto-aim-and-vision](../data/robots/2026/2056.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-254/autonomous-routines](../data/robots/2026/254.json) | B | No synchronized command trace or reported response that isolates the named control behavior. |
| [2026-254/current-limits-and-battery-charge](../data/robots/2026/254.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2026-254/hopper-floor](../data/robots/2026/254.json) | C | Visible intake extension does not isolate motion of the linked belt floor. |
| [2026-254/intake](../data/robots/2026/254.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2026-27/intake-agitation](../data/robots/2026/27.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2026-2910/base-subsystems-and-state-machine](../data/robots/2026/2910.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2026-2910/vision-relocalization](../data/robots/2026/2910.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-4414/drivetrain](../data/robots/2026/4414.json) | C | No clear straight run with both bumper edges crossing one fixed line, or complete obstacle crossing. |
| [2026-4414/software](../data/robots/2026/4414.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2026-5687/belt-floor](../data/robots/2026/5687.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2026-6329/double-roller-feed](../data/robots/2026/6329.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2026-6329/four-bar-intake](../data/robots/2026/6329.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2026-6329/roller-floor](../data/robots/2026/6329.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2026-6800/valkyrie-software-library](../data/robots/2026/6800.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2026-7558/indexer](../data/robots/2026/7558.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2026-7558/localization](../data/robots/2026/7558.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-7558/shot-lookup-table](../data/robots/2026/7558.json) | C | No synchronized command trace or reported response that isolates the named control behavior. |
| [2026-7769/auto-aim](../data/robots/2026/7769.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-7769/injector](../data/robots/2026/7769.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2026-7769/rack-intake](../data/robots/2026/7769.json) | B | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2026-8044/dye-rotor](../data/robots/2026/8044.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
| [2026-9470/autoaim](../data/robots/2026/9470.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-9496/automatic-aiming](../data/robots/2026/9496.json) | C | Footage cannot separate sensing, estimation and driver response. No matching update or accuracy data identified. |
| [2026-9496/hopper](../data/robots/2026/9496.json) | C | A visible load does not establish full capacity or show a distinct internal transfer. |
| [2026-9496/intake](../data/robots/2026/9496.json) | C | Pickup or deployment lacks a clear pair of endpoints on this collector. |
| [2026-9496/roller-floor-and-indexer](../data/robots/2026/9496.json) | C | Exterior shots do not show a single piece entering and leaving this internal stage. |
