# Motion evidence from 2017 through 2022

The review covered 103 robot records and 345 mechanisms. Of those mechanisms, 59 have searchable numeric motion tags and 45 meet the default grade cutoff. The earlier counts were 47 and 36. The new tags cover team reports and **playback intervals**. No projectile exit speeds were measured.

```sh
python tools/motion.py performance shooter-speed --target 2500 --margin 0 --before 2023
python tools/motion.py performance turret-speed --target 600 --margin 0 --include-unverified
python tools/motion.py performance playback-shot-gap --target .25 --margin .03
```

- 2022 Team 1678 reports a shooter table from 2050 rpm at 1 m to 3150 rpm at 7 m. Team 1771 gives an approximate operating range of 2000 to 2900 rpm. A request for 2500 rpm overlaps both intervals. Neither source establishes loaded performance at that point.
- Team 118's roughly 600°/s is turret free speed. Team 1706 reports shooting while driving at over 3 m/s. Both are bounds.
- Seven demonstrations give eight playback gaps. The last query finds 1577 at 0.240 s and 1771 at 0.269 s. Each gap follows consecutive pieces past the same landmark in a continuous view. Allow at least one frame of uncertainty per crossing, roughly 33 to 40 ms here. Repeated frames, editing and slow motion can add more. Keep these results separate from `shot-rate`.

## Reproduce the projections

```sh
python tools/measure.py examples/measure/classic/2022-1771-video.json
```

Each recipe links its footage and season manual, identifies the local video by SHA-256 and records presentation seconds and pixel centers from the upper left. Use the stated image dimensions. Scale comes from the nominal piece diameter, or the nominal crate width for the cube. Each result uses the straight displacement between endpoints after subtracting reference motion. The sensitivity columns vary apparent width and endpoint placement only.

| Recipe | Tracked motion | Projected m per playback second | Sensitivity |
| --- | --- | ---: | ---: |
| [2017-1986](../examples/measure/classic/2017-1986-video.json) | Fuel rising beside the boiler | 3.51 | 2.45–5.42 |
| [2018-148](../examples/measure/classic/2018-148-video.json) | Cube rising relative to bumper | 2.87 | 2.12–4.06 |
| [2019-971](../examples/measure/classic/2019-971-video.json) | Cargo rising in the middle pane | 3.25 | 2.66–3.96 |
| [2019-3310](../examples/measure/classic/2019-3310-video.json) | Cargo approaching the rocket | 3.50 | 2.96–4.19 |
| [2020-3255](../examples/measure/classic/2020-3255-video.json) | Power cell approaching the target | 6.32 | 4.63–9.13 |
| [2020-4414](../examples/measure/classic/2020-4414-video.json) | Power cell approaching the camera | 2.20 | 1.48–3.35 |
| [2021-2910](../examples/measure/classic/2021-2910-video.json) | Leading power cell | 4.52 | 3.26–6.62 |
| [2022-1577](../examples/measure/classic/2022-1577-video.json) | First blue cargo | 5.92 | 4.88–7.31 |
| [2022-1771](../examples/measure/classic/2022-1771-video.json) | First blue cargo | 7.26 | 5.88–9.16 |
| [2022-6800](../examples/measure/classic/2022-6800-video.json) | Red cargo leaving Diablo | 6.80 | 5.64–8.33 |

Depth, changing scale, camera rotation and retiming can dominate those ranges. In particular, 3310 also drives during the lift, and 971's manipulator sweeps the ball sideways. These are partial piece tracks. Avoid using them as elevator stroke times or launch speeds.

## Compare eleven launcher models

```sh
python tools/measure.py examples/measure/classic/2022-6800-model.json
```

The [model recipes](../examples/measure/classic/) sweep three shaft speeds and three transfer factors at 50° and a 3 m test plane. Start with 6800. Equal shaft rpm gives its 2-inch roller half the surface speed of its 4-inch main wheel. At 2500 rpm and 90% transfer, the model gives 8.98 m/s. Team 5940 instead matches surface speeds. Its separate brass inertia wheel does not touch the ball in the model.

For [2017 Team 254](../examples/measure/classic/2017-254-model.json), a 4:1 reduction maps 14,000 motor rpm to the [binder's specified wheel speed](https://media.team254.com/2017/09/964207d8-technicalBinder2017.pdf) of 3500 rpm. Its feeder rollers and hopper floor run at different specified surface speeds of 26 and 14 ft/s. Neither figure describes the intake's 40 ft/s surface speed. The shooter model uses the 4-inch wheel and keeps the release angle independent of the hood's reference angle.

Each recipe separates documented geometry from assumptions. Review the assumed reduction for 2017-1114, diameter for 2020-4414, drive ratios for 2021-5813 and 2022-254, and opposing speeds for 2022-176, 1678 and 6328. The 1690 case uses the original 2022 hood before the top roller rebuild. Never use a projected track to tune these models without checking revision, time base, depth and release conditions.

## Evidence limits

The cache contained 65 video files from 63 URLs for 48 robots. Six mechanisms moved from D to C on direct review. The 2019-5687 recap shows cargo retention during a drop. The 2020-4414 and 2022-6800 reveals show launches. [5813's At Home demonstration](https://www.youtube.com/watch?v=2ngeJPTF5w4&t=52s) shows both feeding and launching. The 2022-5940 inset shows internal transfer. These observations establish only the actions named. They leave roller controls, hood adjustment, color sorting and scoring consistency open.

A seventh grade C update comes from [6328's account of its accelerator wheels](https://www.chiefdelphi.com/t/frc-6328-mechanical-advantage-2020-2021-build-thread/370409?page=15). The team reports that isolating each ball helped maintain flywheel speed. The post gives no controlled comparison. Team 254's 2017 intake and gear roller remain D because its prototype comments leave the final configuration unclear.

The review also checked the 22 distinct GitHub repositories linked from team sources. No WPILOG candidates appeared in the default-branch trees checked on 2026-12-29. Team 1678's 2022 match spreadsheet reports counts. Sensor streams may exist elsewhere.
