# Motion evidence from 2024 through 2026

Of 568 eligible functions across 74 robots, 104 gained numerical evidence on 45 robots. This screen left the previously reviewed grade D contact rollers alone. A mechanism counts once even where the sources describe several outputs or revisions.

| Season | Robots screened | Eligible functions | Robots updated | Functions updated | New numeric facts |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2024 | 25 | 190 | 16 | 34 | 66 |
| 2025 | 25 | 208 | 18 | 49 | 120 |
| 2026 | 24 | 170 | 11 | 21 | 73 |

The 259 new facts cover 136 ratios and diameters, 89 ideal unloaded speeds, 18 software limits, 14 drive specifications, one idle command and one reported drive test. Evidence grades stayed unchanged. The updated mechanisms include 2 A, 18 B, 56 C and 28 D. The 28 D examples require `--include-unverified` in motion search.

## What the sources establish

The review searched 41 public code archives linked to 39 robots for transmissions, motor identities, conversion factors, speed limits, geometry and commands. The records cite 48 revision-pinned code files supporting 98 new tags across 32 robots. Other tags draw on previously cited team binders, interviews and posts. See the [73 calculations](../examples/measure/newer) for the exact inputs. A code revision can include multiple hardware configurations. A controller parameter alone cannot establish which one ran in competition.

- **Drive.** [Team 341's 2025 code](https://github.com/Team341/FRC2025-Public/blob/d7687079da0d0863cf31604b7e9762059888b5a5/src/main/java/frc/robot/generated/TunerConstants.java#L90-L103) lists 5.284 m/s as its theoretical 12 V speed. Its test comment pairs 4.8 m/s with 10.9 V max during battery drain. Search the first as `drive-gear-spec` and the second as a bound under `drive-speed`. The load and test procedure remain unknown.
- **Elevator.** [Team 5940's 2024 BETA branch](https://github.com/BREAD5940/2024-Onseason/blob/72a8fd872f1e6f9de83fb1d200a3f1d9ab8dd47f/src/main/java/frc/robot/constants/Constants.java#L136-L224) uses a 1.463 in spool and a three-stage reduction of 10.37 motor turns per spool turn. Its alternate branch reverses the last stage. The [BETA calculation](../examples/measure/newer/2024-5940-elevator-spool.json) stops at cable speed. [Team 2056 in 2025](../examples/measure/newer/2025-2056-elevator-pulley.json) gives 30 teeth × 5 mm at 1200 rpm, or 3 m/s of belt travel. Carriage speed requires the routing.
- **Arm and wrist.** [Team 254's 2025 wrist](https://github.com/Team254/FRC-2025-Public/blob/ae1aa582b1cadb8462e6cb90718880d11a8f42b1/src/main/java/com/team254/frc2025/Constants.java#L609-L680) scales 80 rotor turns/s by (10/48)(14/32)(10/50) and 360 degrees/turn to give a 525 deg/s cruise limit. Its encoder is 1:1 at the output. The configured limit gives no settling time.
- **Launcher and intake.** The [2026 Team 4414 shooter](../data/robots/2026/4414.json) has separate flywheel, hood and turret ratios. Compare like shafts. A rim speed does not establish a ball's exit velocity. On [Team 1678's 2026 floor](../data/robots/2026/1678.json), 2 in rollers at 3:1 and 1 in rollers at 1.5:1 have equal nominal surface speeds despite different shaft speeds.
- **Climber.** [Team 341 in 2025](../data/robots/2025/341.json) gives incompatible reductions of 687.5:1 and 675:1. The screen left the speed unknown. For [Team 604](../examples/measure/newer/2025-604-climb-winch.json) the calculation stops at the winch before the separate 2:1 pulley.

[WestCoast Products](https://docs.wcproducts.com/welcome/frc-build-system/electronics-and-pneumatics/brushless-motors) lists trapezoidal free speeds of 6000 rpm for the Kraken X60 and 7758 rpm for the X44. [WPILib v2024.3.2](https://raw.githubusercontent.com/wpilibsuite/allwpilib/v2024.3.2/wpimath/src/main/java/edu/wpi/first/math/system/plant/DCMotor.java) supplies 12 V references of 6380 rpm for the standard Falcon 500, 5676 for NEO and 6784 for NEO Vortex. These reference modes leave actual commutation, voltage, losses and load unknown. No additional speed follows from parallel motor count.

## Coverage across the whole compendium

The table compares commit `8e6a24c` with both this review and the [2017–23 review](performance-earlier.md). Count a mechanism once when at least one tagged fact has an accepted unit and basis for a [motion query](../README.md#search-dimensions-and-units). Any motion includes performance, launch and lift with the applicable function filters. Counts include bounds, commands and partial leads. They exclude context-only designs with no comparable number. They cannot predict the number near a particular target.

| Season | Performance A–C | Any motion A–C | Performance including unverified | Any motion including unverified |
| --- | ---: | ---: | ---: | ---: |
| 2017 | 2 → 2 | 2 → 2 | 6 → 6 | 6 → 6 |
| 2018 | 1 → 1 | 1 → 1 | 1 → 4 | 1 → 4 |
| 2019 | 1 → 2 | 2 → 3 | 4 → 8 | 5 → 9 |
| 2020 | 2 → 3 | 2 → 3 | 3 → 5 | 3 → 5 |
| 2021 | 5 → 5 | 5 → 5 | 7 → 7 | 8 → 8 |
| 2022 | 34 → 47 | 35 → 48 | 44 → 58 | 45 → 59 |
| 2023 | 10 → 24 | 12 → 25 | 12 → 30 | 14 → 31 |
| 2024 | 16 → 38 | 19 → 39 | 25 → 53 | 29 → 55 |
| 2025 | 16 → 42 | 24 → 45 | 26 → 65 | 35 → 68 |
| 2026 | 16 → 31 | 16 → 31 | 28 → 47 | 29 → 47 |
| **Total** | **103 → 195** | **118 → 202** | **156 → 283** | **175 → 292** |

Both reviews added 396 tags across 157 mechanisms on 70 robots. Of these tags, 167 cite pinned team code. There are 203 dimensions or reductions, 144 ideal speeds, 33 limits, 14 specifications, one command and one reported test. The 157 mechanisms cover positioning (57), driving (40), delivery (31), acquisition (27), endgame (22), retention (18), structure (15), transfer (11) and sensing (1). Functions overlap. The evidence grades remain 3 A, 20 B, 90 C and 44 D.
