# Motion evidence from 2023 through 2026

The screen covered 100 robots, 139 cached clips associated with 85 records and 60 complete public GitHub repository trees linked from the records. The video count includes duplicates and wrong-season leads. Two repositories contained WPILOG files. The review sampled one file from each, alongside the [existing Q17 log](measurements.md). Additional team reports about logging do not supply the readings themselves.

## Replay sensor responses

Save the [1731 file](https://github.com/team1731/FRC2023/blob/6217cb0ad13908604b34075d7165271cf103ee46/Datalogs/FRC_20230323_211243.wpilog) and [111 file](https://github.com/wildstang/2025_111_robot_software/blob/4cb46cedf183a41e9f00d44f76bebf23d385d195/competition%20logs/Champs%20Logs/FRC_20250417_134942_JOHNSON_Q4.wpilog) under the short local filenames below. Use the actual Git LFS download for Team 111 (56,790,409 bytes). The recipes reject a pointer file or a different download by SHA-256.

```sh
python tools/measure.py examples/measure/modern/wrist.json --log local/1731.wpilog
python tools/measure.py examples/measure/modern/intake-arm.json --log local/6328.wpilog
python tools/measure.py examples/measure/modern/johnson-q4.json --log local/111.wpilog
python tools/motion.py performance position-95-time --target .30 --margin .03
```

**2023 Team 1731.** The [wrist encoder](../data/robots/2023/1731.json) changed from 0.557 to 0.306 in six samples and later moved from 0.298 to 0.541 in five. The published code logs absolute position. Gaps reach 207 ms and the file has no match identifier. These windows show motion only. Keep the readings in encoder units.

**2024 Team 6328.** The [Q17 intake](../data/robots/2024/6328.json) slowed as torque current rose to 72.31 A. Median speed was 258.58 rad/s over 31 samples. The staging signal changed later. A separate tracking segment covers 15.72° of net arm rotation. The log cannot identify the detection algorithm or establish the deployed long-distance calibration.

**2025 Team 111.** [SuperstructureSubsystem.java](https://github.com/wildstang/2025_111_robot_software/blob/4cb46cedf183a41e9f00d44f76bebf23d385d195/src/main/java/org/wildstang/sample/subsystems/Superstructure/SuperstructureSubsystem.java#L333-L363) compares dashboard goals and position sensors in a common coordinate system for each axis. The public code explains the channels. Exact match firmware is unknown.

| Johnson Q4 axis | Goal time (s) | Start → goal in sensor units | Last sample before crossing (ms after goal) | First crossing (ms after goal) |
| --- | ---: | ---: | ---: | ---: |
| Arm | 153.362929 | 56.048 → 79.5 | 279.382 | 299.323 |
| Lift | 153.363374 | 17.163 → 45.611 | 539.286 | 560.711 |
| Arm | 157.521932 | 58.001 → 79.5 | 300.788 | 320.711 |
| Lift | 157.521969 | 21.945 → 45.611 | 461.431 | 480.222 |
| Lift | 158.702880 | 45.405 → 0 | 605.881 | 624.449 |
| Arm | 165.929923 | 45.000 → 85.9 | 561.138 | 583.268 |

Each `position_responses` window begins at a single target update and ends before another. Use the first sensor reading at or after the update as the baseline. These examples require that reading within 1 ms. The threshold is `initial + 0.95 × (target − initial)`. Check for a crossing in the direction of motion. This also works on the descending lift. Time runs from the dashboard target update and includes sequencing. The mechanism may already be moving. Sampling, sensor latency, unknown payload and controller offsets limit comparisons. The result gives no settling or scoring guarantee.

## Inspect the footage

- [6036, Arizona East Q5](https://www.youtube.com/watch?v=JjuG2zb0xWs&t=25s). The cube moves from clear of the floor beyond the right bumper to above the chassis on the left in 0.534 playback seconds (25.392–25.926). This covers part of a transfer.
- [1756, St Louis playoffs](https://www.youtube.com/watch?v=VNQ4Rfli3XM&t=6s). Follow the black robot with red 1756 bumpers at midfield. The note disappears under its bumper, the spot is empty on reversal, and a note is airborne by 10.000 s. The four playback seconds include driving. Other red robots at the stage complicate endgame identification, so the climb remains unverified.
- [1323, 2026 practice](https://www.youtube.com/watch?v=f4sY5EUBoZg&t=8s). Two ball centers clear row 120 at 8.767 and 8.867 s. Allow at least one frame per crossing (about 33 ms). The [track](../examples/measure/modern/madtown.json) follows the first ball in seven frames at 640 × 360 using the hub tag as a translation reference. A nominal 5.91-inch ball at 17 pixels gives 4.68 projected metres per playback second. Varying width by 3 pixels and endpoints by 4 gives 3.68–6.11. Depth, camera rotation and retiming remain unknown. Search `playback-shot-gap` for the spacing. The projection stays outside launch speed search.

## Compare two launcher models

```sh
python tools/measure.py examples/measure/modern/madtown.json
python tools/measure.py examples/measure/modern/nocturne.json
python tools/measure.py examples/measure/modern/bravo.json
```

At 4000 assumed loaded rpm and 90% transfer, [3467](../data/robots/2024/3467.json) gives 28.01 m/s with 4-inch wheels, 1.625× speed increase and an assumed 80% opposite-side speed. [6369](../data/robots/2026/6369.json) gives 10.77 m/s with a 3-inch direct drum and an assumed half-speed back surface. The latter ratio is unknown. The two game pieces have different contact geometry. These are hypothetical no-drag calculations. Use loaded speed, slip and spin measurements to test either design.
