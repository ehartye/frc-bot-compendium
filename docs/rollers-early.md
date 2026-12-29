# Roller evidence, 2017–2023

Of the 28 grade D roller-contact mechanisms at `c9bbd27`, nine now have evidence of operation. Five have a searchable pickup interval. None of the logs reviewed resolved a loaded roller speed for these 28 mechanisms. The [measurement guide](measurements.md) explains how to search playback time.

## Timed pickups

Each row follows one piece in a continuous shot from first apparent contact. Times are playback seconds. Frame numbers start at zero. Allow two frames at each endpoint for blur, perspective and distance. That gives a worst-case timing allowance of about 0.134 s at 30 fps or 0.16 s at 25 fps, excluding retiming. Compare the same piece and capture landmark. The query filters mechanisms by the pieces they support, so read the fact to see which piece was timed.

| Season and mechanism | Grade | Playback window | Pickup and endpoint |
|---|---|---|---|
| [2021 1678 Clemen-Teeny intake](https://www.youtube.com/watch?v=Q0r_Sp2BkqA&t=3s) | B | 3.570–3.737, **0.167 s** | First Power Cell inside chassis outline, frames 107–112 at 30000/1001 fps. A second follows. [The team identifies the tank submission](https://www.chiefdelphi.com/t/1678-2021-skills-competition-submission/393660). |
| [2022 27 intake](https://www.youtube.com/watch?v=XhE2_MfHbiw&t=48s) | C | 48.133–48.367, **0.233 s** | Second red cargo behind outer roller, frames 1444–1451 at 30 fps. Duration uses frames before rounding. |
| [2023 1577 floor intake](https://www.youtube.com/watch?v=5U5oW3GQX6w&t=91s) | C | 91.68–92.08, **0.400 s** | Tipped cone held by base, clear of carpet, frames 2292–2302 at 25 fps. |
| [2023 1690 intake](https://www.youtube.com/watch?v=9n5jAUfXYtI&t=72s) | B | 72.60–73.20, **0.600 s** | Cone clears green cross roller, frames 1815–1830 at 25 fps. Another pickup at 32.56–33.68. Excludes arm handoff. |
| [2023 1731 intake](https://www.youtube.com/watch?v=Vnk96ijqEZw&t=125s) | C | 125.234–126.400, **1.166 s** | Cone gripped tip first, clear of carpet. Includes dwell before lifting. Presentation timestamps, about 33 ms per frame. |

## Operation without comparable timing

| Mechanism | Grade | Evidence and limit |
|---|---|---|
| [2022 1771 intake](https://www.youtube.com/watch?v=mBihobC-ijA&t=9s) | C | Red cargo enters at 9.15–10.83 s. The bumper hides final position. |
| [2022 7034 intake](https://www.youtube.com/watch?v=XQcVoFaHaCU&t=150s) | C | A person feeds red cargo through the green rollers at 150.85–152.05 s. The intake then stows. |
| [2023 1678 intake](https://youtube.com/watch?v=B4irVP8ofzM&t=5s) | B | Cube and cone pickups at 5.10–6.80 and 13.00–14.27 s. Foreground obstruction. [March test assembly](https://www.chiefdelphi.com/t/437632/161) only. |
| [2023 254 floor intake](https://www.chiefdelphi.com/t/443167/150) | C | Continued operation with rack misalignment. The team reports repair time separately from operation. |

## Nineteen remaining design leads

The robot records link to the designs and interviews. The following limits apply to the material reviewed.

| Season | Mechanisms still at D | What remains unresolved |
|---|---|---|
| 2017 | 254 fuel intake and gear manipulator | Binder performance comments concern prototypes. The field view does not isolate final pickup hardware. |
| 2019 | 33 and 971 cargo floor intakes | [33 pit walkthrough](https://www.youtube.com/watch?v=gk3XlDQy7Y4) shows hardware. [971 montage](https://www.youtube.com/watch?v=T2goz1ghXXk) shows cargo handling, with split views that do not establish floor pickup. |
| 2020 | 1912 ground intake | Robot history identifies the roller design only. |
| 2021 | 1912 Power Cell mechanisms and 691 intake assembly | Carryover and construction descriptions do not establish pickup on either 2021 robot. |
| 2022 | 118 feeder, 1577 cargo sorter, 4414 hopper and dead zone wheel, 624 feeder | External shots and robot overviews do not isolate those internal stages or sorter direction. |
| 2022 | 5940 intakes and 6328 hopper | The 5940 onboard inset shows incoming cargo without resolving the pickup side. The 6328 [edge-entry report](https://www.chiefdelphi.com/t/398645/51) describes a prototype. |
| 2023 | 1323 cube intake and tunnel | The match view shows cone handling. The cube path through each separate stage remains unresolved. |
| 2023 | 1756 intake/placer, 3314 cube shooter and 4414 cube intake | Wide shot and wrong-season interview for 1756. Unclear shooter revision for 3314. Drive footage for 4414. |

## Team log checks

The [1731 March log](https://github.com/team1731/FRC2023/blob/6217cb0ad13908604b34075d7165271cf103ee46/Datalogs/FRC_20230323_211243.wpilog) identifies wrist motion, with no isolated roller signal in the decoded channels. It cannot time the filmed cone pickup. The previous tree inventory also found no named robot log files for 2022 teams 27, 5940, 624, 6328 and 7034 or 2023 teams 1678 and 1756. On 2026-12-29 the release listings for all eight repositories plus Team 254's public 2017 and 2023 repositories yielded no attached log assets. Other branches, unnamed archives and external storage remain possible.
