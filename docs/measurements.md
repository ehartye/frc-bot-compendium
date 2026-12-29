# Measuring robot motion

Start with a requirement you can test. If both flywheels must reach 95% of their commanded speeds in 0.80 ± 0.05 seconds, try these searches after [building the local index](motion.md).

```sh
python tools/discovery.py motion performance prespin-95-time --target 0.8 --margin 0.05
python tools/discovery.py motion performance roller-angular-speed --target 195 --margin 5
```

Team 6328's first example falls inside the time band. Its second takes 0.96 seconds. Budget time for variation and test with your own load. The roller query compares encoder readings in rad/s. Check gearing and effective radius before comparing surface speeds.

## Replay a match log

Extract the [Q17 archive](https://www.chiefdelphi.com/uploads/short-url/2DIC52Csd2890Lxe8fELFb6iVBY.zip) from [Team 6328's post](https://www.chiefdelphi.com/t/442736/283) into `local/`. Run from the repository root with Python 3.14 or later.

```sh
python tools/measure.py examples/measure/q17.json --log local/Log_24-03-01_14-25-22_q17.wpilog
```

The [recipe](../examples/measure/q17.json) pins the extracted file by SHA-256. For another WPILOG 1.0 file, replace the hash, case-sensitive channels and inclusive microsecond windows. Use scalar samples. Window medians weight each logged sample equally, so inspect counts and gaps for sparse or change-only streams.

For each pre-spin, select one positive goal update per wheel at the start and end before the next command. Pair goals with actual velocity sensors in matching units. The tool requires a below-threshold paired reading and reports the first simultaneous sample meeting both thresholds (4275 and 2850 rpm), plus the previous paired timestamp. The two observed delays are 0.780 and 0.960 s at roughly 20 ms sampling resolution. Neither establishes settling time, shot accuracy or projectile speed.

The indexer and backpack windows each contain 16 velocity samples with medians of 194.52 and 549.68 rad/s respectively. Position changes support roller operation. A staging switch alone cannot establish successful scoring.

## Compare a commanded position change

Save the raw [2025 Team 111 Johnson Q4 log](https://github.com/wildstang/2025_111_robot_software/blob/4cb46cedf183a41e9f00d44f76bebf23d385d195/competition%20logs/Champs%20Logs/FRC_20250417_134942_JOHNSON_Q4.wpilog) as `local/111.wpilog`.

```sh
python tools/measure.py examples/measure/modern/johnson-q4.json --log local/111.wpilog
python tools/discovery.py motion performance position-95-time --target 0.30 --margin 0.03
```

For each dashboard target, start at the adjacent sensor reading and move 95% of the way toward the target. For example, a change from 56.048 to 79.500 crosses the threshold at 78.3274. On a downward move, use the first sample at or below the threshold. Check for intervening goals and gaps in sampling.

The three arm delays were 0.299, 0.321 and 0.583 s. Only the first two meet the requested window. The lift took 0.561, 0.480 and 0.624 s. These delays can include control sequencing before the motor starts. Inspect the preceding sample for timing resolution and allow extra time for settling.

## Estimate projected speed from video

```sh
python tools/measure.py examples/measure/flight.json
```

The [manual annotations](../examples/measure/flight.json) follow the leading ball of the lower pair in [9496's reveal](https://www.youtube.com/watch?v=Tbclswg5LmA&t=28s), frames 859 through 864 at 854 × 480. Record presentation seconds and center coordinates from the top left for the object and a fixed landmark. Subtracting the lamp's motion corrects simple camera translation. Check the per-segment speeds for tracking errors.

The endpoints span 172.86 pixels in 1/6 playback second. Scaling by a nominal 5.91-inch ball at 28 pixels gives **5.56 m per playback second** in projection. Varying apparent width by ±4 pixels and each corrected endpoint by 5 pixels gives 4.58–6.86. This sensitivity range excludes depth, zoom, perspective and retiming. To measure release speed, verify real time and scale in the plane of motion at release and resolve any out-of-plane motion.

## Explore a launcher design

```sh
python tools/measure.py examples/measure/launcher.json
```

The [sweep](../examples/measure/launcher.json) uses [4414's documented geometry](https://2026.team4414.com/). Multiply loaded shaft rev/s by wheel revolutions per motor revolution and circumference. Average the two forward contact speeds, then apply an assumed transfer factor. Four motors share the load. Motor count does not multiply rim speed.

At an assumed 4000 rpm and 90% transfer, the model gives 10.77 m/s. At 55° it predicts a rise of 3.66 m above release after 4 m horizontally. Compare the nine cases to your target height minus release height. The model assumes stationary release and gravity alone, ignoring drag, spin, obstacles and ground impact. Verify loaded rpm and transfer on a prototype.

All recipes emit JSON with inputs and results. Only reviewed, sourced measurements enter [tolerance search](motion.md). The projection and model remain separate from exit-speed evidence. Keep raw media and logs under ignored `local/`.

## Estimate roller speed from a drive

```sh
python tools/measure.py examples/measure/legacy/2019-33-cargo-floor-intake.json
python tools/discovery.py motion performance roller-free-speed --target 8.30 --margin .01 --include-unverified
python tools/discovery.py motion performance roller-duty-command --target 70 --margin 0 --include-unverified
```

The [2019 Team 33 binder](https://www.chiefdelphi.com/uploads/default/original/3X/c/4/c42425a92e455df2d1ca3f2b90c3f4cbd2711a23.pdf) specifies 3 motor turns per gearbox output turn and a 12-tooth pulley driving 24 teeth. The roller turns once per 6 motor turns. At the 775pro model’s 18,730 rpm free speed, the shaft would turn at 3,122 rpm. Multiply by π × 0.0508 m and divide by 60 to get **8.303 m/s** unloaded. This estimate appears as a partial lead. Measure the loaded roller and the piece separately.

Use the [earlier](drive-legacy.md) and [recent](drive-current.md) team reviews to check revisions. Copy a `roller` recipe and supply one positive speed magnitude.

| Recipe input | Required companion | Interpretation |
| --- | --- | --- |
| `motor_free_rpm` or `motor_command_rpm` | `motor_rev_per_roller_rev` | Divide motor rpm by this ratio. Values below one increase output speed. |
| `roller_command_rpm` or `roller_spec_rpm` | None | Already at the roller shaft. |
| `surface_speed_mps` | `diameter_m` | Convert a surface specification to shaft rpm using the same roller. |

For rpm inputs add `diameter_m` for the rim speed. Where diameter is unknown, try `assumed_diameter_m` in a local copy. The result is labeled `hypothetical_rim_m_s` and stays out of the index.

Search `roller-free-rpm` and `roller-free-speed` (m/s) for ideal estimates, `roller-spec-rpm` for specifications and `roller-speed` for reported surface speeds. Use `roller-rpm-command`, `roller-speed-command` (m/s) and `roller-motor-rpm-command` for requests at the specified reference. A match on `roller-duty-command` (%) or `roller-voltage-command` (V) compares request magnitudes only. Read the sign and control state in the fact. Neither establishes rpm. Search `roller-diameter` in metres and `roller-reduction` in motor turns per roller turn.

## Convert a motor speed to output motion

Use `method: "motion"` with the positive magnitudes `motor_free_rpm` and
`motor_rev_per_output_rev`. Include the robot/function ID in `robot`, source
URLs in `sources`, and identify the output, calculation and uncertainties in
`documented`. For each gear stage use driven teeth divided by driving teeth.
Multiply stage reductions together, or use a documented total once. A value
below one increases speed. Several motors on the same shaft do not multiply
its speed.

The tool divides free rpm by the reduction for `output_rpm` and multiplies the
result by six for `angular_deg_s`. Either of two optional inputs adds
`linear_m_s` by multiplying output revolutions per second by travel per turn.

- Use `diameter_m` for circular contact. Travel per turn is π times diameter.
  Label a drive code calibration as effective diameter. With a drum, identify
  the winding layer and search `cable-free-speed`. Changing layers change speed.
- Use `travel_m_per_output_rev` when travel is known directly. A timing pulley
  advances its tooth count times belt pitch. Include a rigging factor for tool
  motion only when supported by the source. A stage count alone is insufficient.

For example, the 2023 Team 2910 arm encoder conversion doubles travel at a
1.504 in pulley. At the modeled 6380 rpm and 64/15 motor turns per pulley
turn, the arm estimate is 5.982 m/s. The 2022 Team 2910 code instead supplies
a 0.90 in climber pulley radius. Its 1.980 m/s result describes pulley travel.

```sh
python tools/measure.py examples/measure/earlier/2023-2910-arm-extension.json
python tools/measure.py examples/measure/earlier/2022-2910-code-pulley.json
python tools/discovery.py motion performance linear-free-speed --target 5.982 --margin .001
python tools/discovery.py motion performance cable-free-speed --target 1.98 --margin .01 --include-unverified
```

Free speeds and software limits remain partial leads, even on a mechanism with
match footage. A profile may never reach cruise on a short stroke. Battery sag,
current limits, friction, payload and control mode all affect actual motion.
Check the [earlier seasons](performance-earlier.md) and [later seasons](performance-newer.md)
for coverage and unresolved references.

## Find other examples

The [2017–2022 guide](classic-motion.md) covers cube and ball tracking, shot gaps and launcher models. The [2023–2026 guide](modern-motion.md) covers additional logs, video and models. Choose the metric that matches your evidence.

```sh
python tools/discovery.py motion performance playback-shot-gap --target .25 --margin .03
python tools/discovery.py motion performance playback-transfer-time --target .3 --margin .1
python tools/discovery.py motion performance intake-peak-torque-current --target 30 --margin 5
python tools/discovery.py motion performance free-speed --target 5.49 --margin .01
python tools/discovery.py motion performance drive-gear-spec --target 6 --margin .05 --include-unverified
python tools/discovery.py motion performance shooter-speed-spec --target 3500 --margin 100
```

Playback gaps are measured between consecutive pieces at a landmark in the video. Use playback seconds even if the footage appears to run at normal speed. Free speed is an unloaded ceiling in m/s, so even an exact match gives a partial lead. Compare gearbox specifications in m/s and shooter wheel specifications in rpm. Check loaded speed separately.

For intake torque current, compare the largest positive sample in the cited window in amperes. Check motor identity, sign convention, load, logging rate and window length. A brief peak can fall between samples. Supply current and current limits answer different questions.

For a single piece, time the uninterrupted view from first visible contact to full capture or release. Match the direction, piece and endpoint landmark in the cited facts before comparing results. Subtract presentation timestamps, or divide the frame difference by the confirmed constant frame rate. If each endpoint is uncertain by one frame, allow two frames of timing error in the margin. Retiming can change the entire interval. These observations give neither shaft speed nor sustained throughput.
