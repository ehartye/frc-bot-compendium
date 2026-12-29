# Historical physics checks

**Keep both proposed corrections out of the design models.** On 2024 team 6328's Q17 intake and arm, a local fit reduced training error but increased error on later events. These are retrospective component checks. They establish neither full task accuracy nor transfer to a different match, season or robot.

## Reproduce the results

Use Python 3.14 or later at the repository root.

```sh
python -B tools/calibration.py --grades ABC --before 2026 --shaft-rad-s 5 --free-m-s 0.25
python -B tools/discovery.py motion performance roller-angular-speed --target 175 --margin 5 --json
python -B tools/motion.py performance drive-speed --target 4.8 --margin 0.25 --type swerve-drive --limit 20 --json
```

The first command reads [public window summaries](../data/calibration.json) and robot records. It reports absolute **error budgets** in rad/s and m/s. Signed error is prediction minus observation. The inclusive budget compares its magnitude with zero as the ideal. Missing budgets produce null decisions. Select earlier seasons with an exclusive cutoff and opt into D or E explicitly. The year refers to the robot season. The analysis and source publications can be retrospective.

The motion commands compare **values** with a target ± margin. Search still ranks by the nearest cited reading. Each returned matching mechanism with a comparable measurement gains a separate `calibration` field containing the later trials or uncorrected checks, trial decisions and source links. Search does not replace the nearest sample with a prediction. For example, intake facts use medians of recorded changes. The replay uses grid means over the same events.

The [workbench](workbench.md) example uses 175 ± 5 rad/s. Read each pair of decisions before trusting a count.

| Q17 window start (s) | Observed rad/s | Model rad/s | After fit rad/s |
| ---: | ---: | ---: | ---: |
| 345.218452 | 173.59 inside | 176.93 inside | 171.57 inside |
| 359.186788 | 244.92 outside | 243.43 outside | 236.04 outside |
| 384.253903 | 176.09 inside | 182.20 outside | 176.68 inside |

The fit gets all three band decisions right but makes the second speed estimate worse. At ±1 rad/s no observed window falls inside. Neither threshold measures pickup success.

## Inventory and exclusions

Counts use the [design-fit](fit/README.md) family rules and grades A–C with no year cutoff. They count matching mechanism records, including partial evidence. Family memberships can overlap. No evidence grade changes.

| Family | Inventory | Cases and gaps |
| --- | ---: | --- |
| Intake | 142 | Six Q17 windows. Three fit, three later tests. Encoder speed cannot resolve grip. |
| Arm | 55 | Ten Q17 windows. Three fit, six later tests, one excluded. No known horizontal load. |
| Drive | 82 | Four Q17 module checks, ten excluded. Mean absolute error 2.527 rad/s. Separate 341 chassis comparison below. |
| Climber | 70 | One positive Q17 extension. Absolute error 0.145 rad/s. No verified suspended load. |
| Shooter | 54 | All twelve right-wheel pre-spin windows excluded. No paired projectile exit data. The 2026 team 9496 [video](../examples/measure/flight.json) gives projected playback speed only. |
| Elevator | 33 | Team 111 dashboard lift position and current lack paired motor voltage and verified load. Team 341's spool calculation cannot supply another robot's rigging. |
| Turret | 15 | [Team 254 gearing](../examples/measure/earlier/2022-254-turret.json) lacks paired inertia, sweep and settling. |

The reviewed team 1731 dashboard channels include actual and trajectory velocities but lack matched motor voltage and torque current. The [position-response approach](measurements.md) remains useful for timing. Different mechanisms, control targets and estimates cannot substitute for matched physical inputs.

## Replay Q17

Download the [team attachment](https://www.chiefdelphi.com/t/442736/283) and extract the member identified in [the Q17 recipe](../examples/measure/q17.json) outside the public site. Supply its local path in place of `q17.wpilog`.

```sh
python -B tools/calibration.py --replay q17.wpilog
```

Replay verifies SHA-256 before decoding and checks all 43 derived windows against the public file. The [implementation](../tools/calibration.py) names the exact channels, gearing and source lines for each [team code](https://github.com/Mechanical-Advantage/RobotCode2024Public/tree/45144b3daefaca93a54de1d5c5e163c29d9ad378) assumption. Published code may differ from deployed code.

1. Take the six 400 ms intake windows ending on the previously cited staged events in the [robot record](../data/robots/2024/6328.json). For the shooter take 200–500 ms after each zero to 4500 rpm left-goal change, examining the right wheel. The goal selects time only. For drive module 0, arm leader and climber take the first enabled upward crossing of 3 V sustained on a 160 ms grid window per ten-second clock bin.
2. Align change records on a 20 ms grid including both ends, carrying the last logged value forward. Arm arrays use leader index zero. Convert rpm by π/30. The grid does not recover missing sensor updates. Controller time alignment and internal dependence of the voltage, torque current and velocity estimates are unknown. These are conditional consistency checks using shared electronics.
3. The forward-motoring model requires positive voltage, nonnegative torque current and positive back EMF throughout. Exclude the entire window on violation. All 23 rejected windows include negative torque current under positive voltage. The published shooter code inverts the left motor and leaves the right uninverted. Even the right-side samples conflict with this model. Regeneration, sign conventions, transients or mismatched deployment could matter. Taking absolute current would conceal those possibilities. This screen was developed after inspecting the traces. It uses inputs only and preserves rejected readings.
4. Assume the [WPILib v2024.3.2 Kraken X60 FOC](https://raw.githubusercontent.com/wpilibsuite/allwpilib/v2024.3.2/wpimath/src/main/java/edu/wpi/first/math/system/plant/DCMotor.java) reference. Take resistance R = 12/483 Ω and motor speed 5800 rpm at 12 V and 2 A. Divide motor speed by motor turns per output turn through the [shared shaft conversion](../tools/envelopes.py). Multiply by (V − IR)/(12 − 2R) using motor voltage and torque current, never supply current. This linear calculation on aligned means equals the mean of paired predictions before rounding. It checks the speed conversion and motor assumption only. It does not validate load, inertia or the whole candidate envelope.
5. Use windows ending before 344 s for fitting and later windows for testing. Require at least two eligible windows on each side or report checks only. Per shaft, multiply predictions by Σ(prediction × observation)/Σ(prediction²) from fitting windows only. Each window has equal weight. The holdout is chronological within one match, with no independent robot, instrument or prospective trial. No model receives an automatic correction.

| Shaft | Factor | Fit MAE raw → corrected | Later MAE raw → corrected | Later bias raw → corrected |
| --- | ---: | ---: | ---: | ---: |
| Intake | 0.96966 | 6.264 → 5.240 | 3.649 → 3.827 | +2.654 → −3.440 |
| Arm | 1.06411 | 0.148 → 0.073 | 0.128 → 0.198 | +0.031 → +0.163 |

All errors are in rad/s. MAE is mean absolute error. Neither factor improves it on later events.

## 2025 team 341 drive

The [team test comment](https://github.com/Team341/FRC2025-Public/blob/d7687079da0d0863cf31604b7e9762059888b5a5/src/main/java/frc/robot/generated/TunerConstants.java#L92) pairs 4.8 m/s with 10.9 V maximum. Using the 1.965 in effective radius, 5.4 reduction and an assumed 6000 rpm X60 scaled by 10.9/12 gives a 5.275 m/s unloaded ceiling. The 0.475 m/s gap combines unknown applied voltage, load, slip, motor mode and measurement method. A ceiling above road speed does not establish model bias. The 12 V configured speed and team maximum specification are separate claims. Test with synchronized wheel and independent chassis speed, voltage, current, load and surface measurements before considering any correction.
