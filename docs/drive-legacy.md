# Roller drives from 2017 through 2023

Of the 19 earlier grade D roller-contact mechanisms remaining after the [transfer review](rollers-early.md), nine have a drive command or ideal speed estimate. Seven have commands, five have unloaded shaft estimates and four have nominal rim estimates. These sets overlap. None of these sources measures loaded operation, so all 19 retain grade D.

## Follow the drive

The [replay instructions](measurements.md#estimate-roller-speed-from-a-drive) use [WPILib v2024.3.2](https://raw.githubusercontent.com/wpilibsuite/allwpilib/v2024.3.2/wpimath/src/main/java/edu/wpi/first/math/system/plant/DCMotor.java) getVex775Pro and getBag for the 12 V brushed motor models, and [REV-21-1651](https://www.revrobotics.com/content/docs/REV-21-1651-DS.pdf) Specifications for NEO 550 at 12 V on default SPARK MAX settings. Each linked recipe names the original source and the drive it models.

| Season, team and recipe | Evidence and calculation | Ideal result |
| --- | --- | --- |
| [2017 254 fuel intake](../examples/measure/legacy/2017-254-fuel-intake.json) | Fuel Intake, surgical tubing rollers. The binder calls the 36T and 12T pair a 3:1 reduction. Two 775pro motors share the load. Divide 18,730 by three. | 6,243 rpm and 12.455 m/s on the **bare** 1.5 in tube. The binder separately specifies 40 ft/s (12.192 m/s). Wrap thickness and voltage matter. |
| [2017 254 gear manipulator](../examples/measure/legacy/2017-254-gear-manipulator.json) | Gear Grabber, pivoting roller. BAG at 13,180 rpm divided by 2.4 on 2 in conforming wheels. | 5,492 rpm and 14.607 m/s before deformation. |
| [2019 33 cargo floor intake](../examples/measure/legacy/2019-33-cargo-floor-intake.json) | Cargo Intake, Roller. Divide 18,730 by three, then multiply by 12/24 for the GT2 stage. | 3,122 rpm and 8.303 m/s at 2 in. |
| [2022 118 feeder](../examples/measure/legacy/2022-118.json) | Post 4, Feeder. The team tentatively recalls a 12 to 40 tooth reduction. Multiply 11,000 by 12/40. | Conditional 3,300 rpm and 8.778 m/s at 2 in. The team ran below full power. The [Horizon archive](https://www.118robonauts.org/_files/archives/209e0c_3a2eb56c5e1e4b529090cc92b3325f5c.zip?dn=FRC118-Robonauts-2022-Horizon-SourceCode.zip) allows XML overrides in 2022-Horizon/Shooter/src/Feeder.cpp lines 20–58. |
| [2022 6328 hopper](../examples/measure/legacy/2022-6328.json) | Build post 51 lists a NEO 550. The ROBOT_2022C encoder conversion divides by 9 × 48/24. | 611 rpm using the nominal software ratio. The 12 in omni spacing is no substitute for wheel diameter. |

## Trace the requests

These are magnitudes in search. For polarity, operating state and overrides, use the source. Signed values describe the software convention. A motor inversion can change physical direction.

| Season and mechanism | Request and limit |
| --- | --- |
| 2017 254 fuel intake | [Constants](https://github.com/Team254/FRC-2017-Public/blob/ab2b7a0c40a76d64e4be4f1c0471d8f2b3a4bcd4/src/com/team254/frc2017/Constants.java#L53-L57) and [Intake](https://github.com/Team254/FRC-2017-Public/blob/ab2b7a0c40a76d64e4be4f1c0471d8f2b3a4bcd4/src/com/team254/frc2017/subsystems/Intake.java#L86-L121) request opposing 4 V outputs while shooting. Normal intake instead scales with throttle. |
| 2017 254 gear manipulator | [MotorGearGrabber](https://github.com/Team254/FRC-2017-Public/blob/ab2b7a0c40a76d64e4be4f1c0471d8f2b3a4bcd4/src/com/team254/frc2017/subsystems/MotorGearGrabber.java#L28-L30) defines −12 V pickup, +12 V exhaust and +8 V clearing. See voltage mode at line 72 and uses at 154, 175 and 200. |
| 2019 971 cargo floor intake | [Joystick goals](https://github.com/frc971/971-Robot-Code/blob/fce615bd7ce3134e532799449e22402f45492dcf/y2019/joystick_reader.cc#L498-L506) of +9 V pickup and −6 V outtake pass an [angle gate](https://github.com/frc971/971-Robot-Code/blob/fce615bd7ce3134e532799449e22402f45492dcf/y2019/control_loops/superstructure/superstructure.cc#L112-L118). The [interface](https://github.com/frc971/971-Robot-Code/blob/fce615bd7ce3134e532799449e22402f45492dcf/y2019/wpilib_interface.cc#L590-L616) clips at ±12 V and divides by 12 for percent output. Pickup requests 75% before the 10 A continuous limit. |
| 2022 5940 intakes | [Intake](https://github.com/BREAD5940/2022-Onseason/blob/0a322ca98a559c411e19f7ac19c5a8149b4a4c8b/src/main/java/frc/robot/subsystems/statemachines/Intake.java#L93-L108) requests +100% pickup and −30% or −100% reverse. The 3 in compliant and 2 in mecanum wheels have distinct roles. Their individual reductions remain unresolved. |
| 2022 624 feeder | [Feeder constants](https://github.com/Team624/2022Robot/blob/587cc16e255be375c3edc4a19f0c53b93f40dddd/src/main/java/frc/robot/Constants.java#L160-L172) and [Tower](https://github.com/Team624/2022Robot/blob/587cc16e255be375c3edc4a19f0c53b93f40dddd/src/main/java/frc/robot/subsystems/Tower.java#L316-L323) give 2 × 5,700 = 11,400 rpm forward and −3,800 rpm reverse. Lines 155–161 select onboard brushless motor feedback. Forward exceeds the code’s speed scale. Neither value gives shaft speed at the roughly 2 in green rollers. |
| 2022 6328 hopper | [Feeder](https://github.com/Mechanical-Advantage/RobotCode2022/blob/422866cc2bca6434aeef52874537bddad0f9a7f2/src/main/java/frc/robot/subsystems/feeder/Feeder.java#L41-L54) defaults to +1 forward and −1 backward. Line 327 multiplies by 12 V. [Motor interface](https://github.com/Mechanical-Advantage/RobotCode2022/blob/422866cc2bca6434aeef52874537bddad0f9a7f2/src/main/java/frc/robot/subsystems/feeder/FeederIOSparkMAX.java#L42-L46) lines 113–118 and 148–149 distinguish scaled feedback from voltage requests. |
| 2023 1756 intake/placer | [Intake subsystem](https://github.com/FRC1756-Argos/2023-Robot/blob/6375116c9331d3840823979990460ac4b9a83bfb/src/main/cpp/subsystems/intake_subsystem.cpp#L59-L88) requests +100% cone and −70% cube intake. Cone eject has −20% and −100% methods. The known wrist gearing belongs to a separate axis. |

## What is still missing

| Season and mechanism | Source checked and gap |
| --- | --- |
| 2020 1912 ground intake | [12 Parsecs, 2020](https://team1912.org/robots.html) lists the roller without a drive ratio or setpoint. |
| 2021 1912 Power Cell mechanisms | [12 Parsecs, 2021](https://team1912.org/robots.html) confirms reuse and trajectory changes. No intake command identified for this revision. |
| 2021 691 intake assembly | [Team description](https://team691.org/project/2021/) distinguishes the pivot and belt-driven PVC roller in the record. The cached page lacks usable pulley counts. |
| 2022 1577 cargo sorter | [4:13–4:31](https://www.youtube.com/watch?v=WrTNg9g2tJ4&t=253s) establishes direction but no motor speed for the black wheel. |
| 2022 4414 hopper | [6:29 and 14:02](https://www.youtube.com/watch?v=eaLhQbCd6_I&t=389s) describe flex wheels and chambers. Shooter rpm cannot stand in for this stage. |
| 2022 4414 dead zone wheel | [Post 25](https://www.chiefdelphi.com/t/404398/25) explains packaging without an independent wheel drive ratio. |
| 2023 1323 cube intake | [1:50](https://www.youtube.com/watch?v=hz3MolcRe2M&t=110s) shows how the roller and star wheels cooperate. No individual ratio confirmed. |
| 2023 1323 tunnel | [1:50 onward](https://www.youtube.com/watch?v=hz3MolcRe2M&t=110s) identifies downstream rollers without a shaft mapping. |
| 2023 3314 cube shooter | [3:20 and 4:06](https://www.youtube.com/watch?v=0wM5AB82ATA&t=200s) identify independent Falcons and a revised lower roller. No matched gearing or targets. |
| 2023 4414 cube intake | [4:17 onward](https://www.youtube.com/watch?v=URZEkOANGHQ&t=257s) and [post 91](https://www.chiefdelphi.com/t/428584/91) separate the pivot and roller motors. Neither supplies roller gearing. |
