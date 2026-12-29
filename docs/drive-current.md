# Roller drives from 2024 through 2026

Of 37 grade D mechanisms on 22 robots at `dda07e5`, 23 gained searchable numbers. Eighteen gained commands, specified rpm or ideal unloaded estimates. Five gained diameters alone. All remain D. Code establishes intended control, and a gear train establishes a speed ratio. Neither demonstrates a completed pickup or loaded speed.

## Follow one command to the shaft

On [604's gripper](../data/robots/2025/604.json), [Constants](https://github.com/frc604/2025-public/blob/f178f14f165da90f894d02db1130c483b80241e3/FRC-2025/src/main/java/frc/robot/Constants.java#L352) specifies 100 rad/s for L4. [GripperSubsystem](https://github.com/frc604/2025-public/blob/f178f14f165da90f894d02db1130c483b80241e3/FRC-2025/src/main/java/frc/robot/subsystems/GripperSubsystem.java#L25) applies it on both sides. [MechanismRatio](https://github.com/frc604/2025-public/blob/f178f14f165da90f894d02db1130c483b80241e3/FRC-2025/src/main/java/frc/quixlib/motorcontrol/MechanismRatio.java#L43) takes the driving tooth count first and defaults to radians. [QuixTalonFX](https://github.com/frc604/2025-public/blob/f178f14f165da90f894d02db1130c483b80241e3/FRC-2025/src/main/java/frc/quixlib/motorcontrol/QuixTalonFX.java#L515) converts the resulting rotor velocity to turns per second. The requested roller speed is 100 × 60 / (2π) = **955 rpm**. With 12 teeth driving 36, the motor request is three times as fast. L1 can use unequal 20 and 50 rad/s commands. Applying the reduction twice would incorrectly predict 318 rpm for L4.

```sh
python tools/measure.py examples/measure/current/2025-604-gripper.json
python tools/motion.py performance roller-rpm-command --target 955 --margin 1 --include-unverified
python tools/discovery.py motion performance roller-free-speed --target 8.23 --margin .03 --include-unverified
```

The last query returns 2026 team 1678 as a partial result. Its [configuration](https://github.com/frc1678/C2026-Public/blob/0f403dd8f3ad1f7d0dbe0c1bd23b24c210f41677/src/main/java/frc/robot/subsystems/intakerollers/IntakeRollersConstants.java#L19) sets 30/16 sensor turns per mechanism turn and three unity stages. The [voltage request builder](https://github.com/frc1678/C2026-Public/blob/0f403dd8f3ad1f7d0dbe0c1bd23b24c210f41677/src/main/java/frc/lib/io/MotorIOTalonFX.java#L268) asks for field-oriented control (FOC). At the 12 V Kraken X60 FOC reference speed, 5800 × 16 / 30 = 3093 rpm. Multiply by π × 0.0508 m and divide by 60 for **8.23 m/s** at the nominal carbon tube. Firmware status, cover thickness, compression, slip, voltage sag and load remain unknown. Two motors on the shaft share load without doubling rpm.

## Reproduce the estimates

Open a row for the calculation inputs and sources. Use [WPILib v2024.3.2 DCMotor](https://raw.githubusercontent.com/wpilibsuite/allwpilib/v2024.3.2/wpimath/src/main/java/edu/wpi/first/math/system/plant/DCMotor.java) at 12 V and [WCP's Kraken specifications](https://docs.wcproducts.com/welcome/frc-build-system/electronics-and-pneumatics/brushless-motors). Where Kraken commutation is unknown, the reference case uses trapezoidal commutation at 6000 rpm. The BAG is a brushed motor at 13180 rpm. Diameters are nominal and exclude added wrap. These rows model ideal unloaded motion.

| Recipe | Motor turns per roller turn | Diameter (in) | Roller rpm | Surface (m/s) |
| --- | ---: | ---: | ---: | ---: |
| [2024 2056 intake](../examples/measure/current/2024-2056-intake.json) | 2 | 1 | 3000 | 3.99 |
| [2024 3467 stage](../examples/measure/current/2024-3467-stage.json) | 3 | 1.125 | 4393 | 6.57 |
| [2026 1678 intake](../examples/measure/current/2026-1678-intake.json) | 30/16 | 2 | 3093 | 8.23 |
| [2026 1768 main](../examples/measure/current/2026-1768-main.json) | 1 | 1.125 | 6000 | 8.98 |
| [2026 1768 entry](../examples/measure/current/2026-1768-entry.json) | 2 | 2.25 | 3000 | 8.98 |
| [2026 2056 intake](../examples/measure/current/2026-2056-intake.json) | 30/12 | 2 | 2400 | 6.38 |
| [2026 2056 shooter feed](../examples/measure/current/2026-2056-feed.json) | 28/16 | 2 | 3429 | 9.12 |

Three checks matter before borrowing these numbers.

* [2056's 2024 post](https://www.chiefdelphi.com/t/465867/66) gives 25 ft/s on 1 in rollers. That [implies 5730 rpm](../examples/measure/current/2024-2056-spec.json), far above 3000 rpm from the same post's reduction. Confirm diameter and shaft before using either. The 2026 binder explicitly identifies the 12:30 belt and 16:28 spur reductions.
* [1768's slides](https://www.chiefdelphi.com/uploads/short-url/cSkTBJjJHHz68cz8b3rYZHDueja.pdf) describe three X60s. The larger entry wheel exactly offsets the lower shaft speed in the nominal model. The [two-motor code](https://github.com/Nashoba-Robotics/2026NashobaRobotics/blob/a5ed8b4dc20c851c750da72f90bad9e612e8436e/src/main/java/frc/robot/Constants.java#L74) uses a 1.33 feedback ratio and a [280 rad/s feed preset](https://github.com/Nashoba-Robotics/2026NashobaRobotics/blob/a5ed8b4dc20c851c750da72f90bad9e612e8436e/src/main/java/frc/robot/Presets.java#L16). Keep the 2674 rpm command separate from both slide estimates.
* [254's 2025 binder](https://media.team254.com/2025/09/985607eb-2025-Tech-Binder-254.pdf) gives 4 in wheels and about 30 ft/s, [implying 1719 rpm](../examples/measure/current/2025-254-spec.json). The [code](https://github.com/Team254/FRC-2025-Public/blob/ae1aa582b1cadb8462e6cb90718880d11a8f42b1/src/main/java/com/team254/frc2025/Constants.java#L686) uses a 0.0635 m radius, equivalent to a 5 in diameter, with a 12/48 conversion. Keep the two geometries separate.

## Disposition of every target

The record links give the original team interviews, posts and technical documents. Code links identify the exact commits examined on 2026-12-29. Negative findings apply to the reviewed sources. Percent and voltage entries are output requests, with signs shown here where useful.

| Record | Mechanisms and evidence limits |
| --- | --- |
| [2024-1323](../data/robots/2024/1323.json) | Cannon front and second rollers about 4 and 3 in. The under-bumper intake and tunnel and feeder description gives no complete drive path. |
| [2024-1706](../data/robots/2024/1706.json) | [Handoff](https://github.com/rr1706/2024-Riot/blob/d7ac5f4501526a11b7439f5572e217042b738975/src/main/java/frc/robot/commands/Handoff.java#L45) starts feeder at −50% and manipulator at −30%. The later current trigger provides no speed. |
| [2024-1796](../data/robots/2024/1796.json) | Intake and amp/trap rollers lack drive ratios. The 1:1 belt discussion at 5:02 concerns elevator motion. |
| [2024-2056](../data/robots/2024/2056.json) | Intake conflict above. |
| [2024-254](../data/robots/2024/254.json) | [Feeder intake](https://github.com/Team254/FRC-2024-Public/blob/040f653744c9b18182be5f6bc51a7e505e346e59/src/main/java/com/team254/frc2024/Constants.java#L216) requests 70 rps. [Conversion](https://github.com/Team254/FRC-2024-Public/blob/040f653744c9b18182be5f6bc51a7e505e346e59/src/main/java/com/team254/lib/subsystems/TalonFXIO.java#L60) divides by 15/18, giving [5040 motor rpm and 4200 roller rpm](../examples/measure/current/2024-254-feeder.json). Direction can change during unjamming. |
| [2024-2590](../data/robots/2024/2590.json) | [Roller intake](https://github.com/Team2590/FRC2024-Robot-Code/blob/42fb44115b2c957866c36bd62eca75441fc88967/src/main/java/frc/robot/subsystems/intake/Intake.java#L11) sends opposite signs at 65%. |
| [2024-3467](../data/robots/2024/3467.json) | [Stage](https://github.com/WHS-FRC-3467/Skip-5.14-Nocturne/blob/7b10c8e0278b82250e5a627d608a2c6d3c5903e0/src/main/java/frc/robot/Constants.java#L127) requests 30% intake and 100% shooter feed. The binder model assumes no further ratio after the VersaPlanetary. |
| [2024-3478](../data/robots/2024/3478.json) | Interview describes intake grip changes, four transfer rollers and shooter motion. No matched motor-to-roller conversion for any of the three. |
| [2024-4613](../data/robots/2024/4613.json) | [Scorpion](https://github.com/Team4613-BarkerRedbacks/Crescendo2024-Public/blob/96a41b27c00cda5a9f44eb55f2667b59299e9515/Robot/Scorpion/src/main/java/redbacks/robot/scorpion/subsystems/noteHandling/ScorpionIntakeConstants.java#L10) specifies −0.8. Regional intake predates a rebuild, so configuration match is uncertain. Excluded. |
| [2025-1323](../data/robots/2025/1323.json) | Algae intake has a 2 in tube. Its 64:1 ratio moves the pivot. End effector front and rear wheels are 3 and 2 in. Do not assign the vertical roller's 3:1 figure to these wheels. |
| [2025-1706](../data/robots/2025/1706.json) | [Algae intake](https://github.com/rr1706/konshu/blob/47dba2f2b57cf3b6d221c1cdd4cfbaa6f7669984/Konshu-2025/src/main/java/frc/robot/commands/AlgaeIntakeCommand.java#L30) sends −0.6 to a Nova. No final reduction verified. |
| [2025-254](../data/robots/2025/254.json) | Indexer requests 100% in opposite directions for normal and exhaust modes. See diameter discrepancy above. |
| [2025-5940](../data/robots/2025/5940.json) | [Indexer](https://github.com/BREAD5940/2025-Public/blob/b2bc1b5aa8d618fdc8a9eba3f2543d48cc522962/src/main/java/frc/robot/subsystems/indexer/Indexer.java#L74) requests 100% on spit. Feed wheels are 2 in. [L1 bar](https://github.com/BREAD5940/2025-Public/blob/b2bc1b5aa8d618fdc8a9eba3f2543d48cc522962/src/main/java/frc/robot/subsystems/intake/Intake.java#L231) homing and positioning control deployment. |
| [2025-604](../data/robots/2025/604.json) | Gripper calculation above. Contact diameter unknown. |
| [2026-1114](../data/robots/2026/1114.json) | [Intake and kicker bar](https://github.com/Simbotics/2026-Simbot-Tim/blob/b02f50832cc0ca7694798f61d41cf230edfd62b8/src/main/java/frc/robot/commands/intake/RunIntake.java#L49) has a 12 V intake request. No independent kicker ratio. |
| [2026-1678](../data/robots/2026/1678.json) | Slapdown intake uses the 12 V FOC request above. |
| [2026-1690](../data/robots/2026/1690.json) | Intake uses one X60. The passive kicker has no independent drive. [Post 75](https://www.chiefdelphi.com/t/520673/75) gives roller floor 75 and 85 rps for scoring and passing and vertical kicker 60 rps. Converted as reported, shaft reference uncertain. Belt speeds excluded. |
| [2026-1768](../data/robots/2026/1768.json) | Roller floor slide estimates and separate code preset above. |
| [2026-2056](../data/robots/2026/2056.json) | Intake and singulator shooter feed above. No speed assigned to the singulator's vertical kicker. |
| [2026-27](../data/robots/2026/27.json) | Intake motor model differs between interview and team page. Roller floor and indexer have 1 in rollers. Front 1:1 and rear 17:19 do not establish total rotor-to-roller paths. |
| [2026-6369](../data/robots/2026/6369.json) | [Bravo](https://github.com/MercsMavs-MSA/2026-FRC-6369-Bravo/blob/1088a2841d96d94154f2b1cc715deb3a97c897c6/src/main/java/frc/robot/subsystems/intake/Intake.java#L31) and [Charlie](https://github.com/MercsMavs-MSA/2026-FRC-6369-Charlie/blob/20527a373a1f4476c6bf4db4eac8b5852990ebeb/src/main/java/frc/robot/subsystems/intake/Intake.java#L48) intake goals differ at 25 and 8 rps. Both [Bravo](https://github.com/MercsMavs-MSA/2026-FRC-6369-Bravo/blob/1088a2841d96d94154f2b1cc715deb3a97c897c6/src/main/java/frc/robot/subsystems/intake/IntakeFlywheelConstants.java#L8) and [Charlie](https://github.com/MercsMavs-MSA/2026-FRC-6369-Charlie/blob/20527a373a1f4476c6bf4db4eac8b5852990ebeb/src/main/java/frc/robot/subsystems/intake/IntakeFlywheelConstants.java#L8) specify 100 motor turns per roller turn with untuned gains, implying implausible 150000 and 48000 motor rpm. Build match unclear. No verified rolling floor mapping. Transfer roller diameters 2 and 1.25 in, ratio direction uncertain. |
| [2026-9470](../data/robots/2026/9470.json) | [Alpha](https://github.com/frc9470/Alpha2026/blob/404fa75ad89752f44d13eb09474767ada8e6cf3a/src/main/java/com/team9470/subsystems/intake/IntakeConstants.java#L21) and [Beta](https://github.com/frc9470/Beta2026/blob/eb730dc7619911c614f40d1e26fc4468ee931467/src/main/java/com/team9470/subsystems/intake/IntakeConstants.java#L21) agree on 12 V deployed intake and [−12 V hopper floor at full feed scale](https://github.com/frc9470/Beta2026/blob/eb730dc7619911c614f40d1e26fc4468ee931467/src/main/java/com/team9470/subsystems/hopper/Hopper.java#L138). Intake wheel diameter 2 in after resizing. |
