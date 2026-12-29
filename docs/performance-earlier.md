# Motion evidence from 2017 through 2023

The screen covered 129 robot records and 521 functions after excluding the
grade D contact rollers already reviewed in the previous pass. It added 137
numeric facts to 53 functions on 25 robots. The [55 recipes](../examples/measure/earlier)
reproduce unloaded estimates. None changes the evidence grade. A function
counts once even when it has several outputs or configurations.

| Season | Robots screened | Eligible functions | Robots updated | Functions updated | New numeric facts |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2017 | 20 | 33 | 1 | 1 | 2 |
| 2018 | 20 | 28 | 1 | 3 | 3 |
| 2019 | 20 | 42 | 1 | 3 | 6 |
| 2020 | 8 | 17 | 2 | 2 | 3 |
| 2021 | 9 | 21 | 1 | 1 | 4 |
| 2022 | 26 | 190 | 11 | 23 | 63 |
| 2023 | 26 | 190 | 8 | 20 | 56 |

## From source to search

The screen identified hardware descriptions in existing facts and looked
for gearing, wheel sizes, encoder conversions, rpm and profile settings in
40 public code archives. It used 28 source files at pinned revisions.
Individual facts link to their evidence. Code source titles include line
numbers. The team may have deployed a different build.

For 2018 Team 254, [Constants.java lines 80–94](https://github.com/Team254/FRC-2018-Public/blob/2c06c1ea5c81b6ed970fa8bc2611f69467a08075/src/main/java/com/team254/frc2018/Constants.java#L80-L94)
sets high gear cruise to 12500 ticks per 100 ms.
[Elevator.java lines 25 and 114–116](https://github.com/Team254/FRC-2018-Public/blob/2c06c1ea5c81b6ed970fa8bc2611f69467a08075/src/main/java/com/team254/frc2018/subsystems/Elevator.java#L25)
gives −1271 ticks per inch and applies the cruise velocity.
The speed magnitude is 12500 × 10 ÷ 1271 × 0.0254 = 2.498 m/s.
Search for that software limit separately from a timed lift.

```sh
python tools/discovery.py motion performance linear-speed-limit --target 2.498 --margin .002 --include-unverified
python tools/discovery.py motion performance angular-free-speed --target 319 --margin 1 --include-unverified
```

The second search finds the 2022 Team 118 climb joint. Its 120 motor turns
per joint turn already include the final chain stage. Three Falcons share
the load. The ideal speed is 6380 ÷ 120 × 6 = 319 deg/s.
The [WPILib v2024.3.2 motor models](https://raw.githubusercontent.com/wpilibsuite/allwpilib/v2024.3.2/wpimath/src/main/java/edu/wpi/first/math/system/plant/DCMotor.java)
give 12 V free speeds of 5676 rpm for NEO, 11000 for NEO 550, 6380 for
standard Falcon 500 and 6080 for Falcon 500 with field-oriented control
(lines 148–150 and 218–241). The standard model is a reference where
commutation is unknown. Team 1678's 2023 drive code requests field-oriented
control, so that recipe uses 6080 rpm. Activation is unverified.

## Gaps and conflicting revisions

- In 2017–21, many descriptions and videos identify the mechanism without a
  complete transmission. Team 2910's 2021 repository retains a 2020 package
  name. The hood and flywheel estimates describe its code, with no verified
  match to the filmed build.
- Team 2910's 2022 climber code implies about 7.71 motor turns per pulley
  turn. The team's separate description gives 13.2. The calculation keeps
  the code ratio and radius together. Its 2023 arm explicitly doubles pulley
  travel in the extension conversion. See the [worked examples](measurements.md#convert-a-motor-speed-to-output-motion).
- Team 6800's 2022 competition code uses a drive reduction of 5.12 and
  a 0.1016 m wheel. The separately published 5.14 ratio and the code comment
  about black tread describe other inputs. Search the code estimate alongside
  the published figure and verify which hardware applies.
- For the 2023 Team 7407 wrist, the published overall 80:1 supports angular
  speed. The arm's mixed tooth-pair notation leaves direction unclear.
  For Team 5940's angled elevator, the 5:1 reduction supports spool rpm.
  Cable travel still needs the winding diameter.

Missing data stays unknown. The estimates omit loaded torque, acceleration,
traction and controller constraints. Do not use them to infer cycle time or
projectile speed.
