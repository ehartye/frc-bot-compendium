# Engineering evidence for the 73 historical additions

The December 2026 review found new evidence for **52 of 73** robot seasons. With all grades enabled, **28 robots now have 148 values in performance search**, up from one robot with two values. Fourteen values pass the default A–C grade filter. All fourteen are video playback intervals. To compare a design setting or isolated component, include D or E and read the source beside the value.

## Try a tolerance search

In [Workbench](workbench.md), open **Research** and select a metric under **Compare by**. The CLI uses the same metric keys. For example, [Team 1323’s 2018 lift](../data/robots/2018/1323.json) has a balanced scale target 5.05 ft above the encoder starting position. That converts to 1.53924 m and falls inside **1.54 ± 0.001 m**. Change the margin to 0.0001 m and the same reference falls outside. The requested position alone cannot establish physical stroke or time under load.

```sh
python tools/motion.py performance lift-height-command --target 1.54 --margin .001 --include-unverified
python tools/motion.py performance output-rpm-command --target 7000 --margin 0 --include-unverified
python tools/motion.py performance cad-wheel-diameter --target 88.9 --margin .1 --include-unverified
python tools/motion.py performance playback-shot-gap --target .14 --margin .01 --limit 15
```

- [2016 Team 4334](../data/robots/2016/4334.json) requests 7,000 rpm at the batter and 8,500 rpm for the obstacle shot. Dashboard overrides are possible. A measured flywheel speed would require separate evidence.
- [2014 Team 118](../data/robots/2014/118.json) modeled an 88.9 mm Colson wheel. The outside diameter comes from a cylindrical face in the STEP file. The effective diameter used for wheel odometry can differ from the unloaded solid.
- [2017 Team 3309](../data/robots/2017/3309.json) has seven gaps from one burst. A narrow search can locate a particular gap even when sampling uncertainty exceeds the requested tolerance.

## Coverage and counting

The baseline is the original 73 additions at `a0ec305`. The same team and season count once across all source types. Each function gets one evidence grade. Original photo layouts retain their IDs and grade E so saved pins still resolve. Separate entries describe actions seen in footage or documented in code. A numeric fact is a function fact with a value and unit. A metric reference links a fact to a named engineering metric. Performance values are the individual observations returned by `motion.measurements` in performance mode, including commands, limits, CAD and separate presets. The count excludes search hits based only on game piece dimensions.

| Across the 73 records | Before | After |
| --- | ---: | ---: |
| Functions | 85 | 171 |
| Grade C / D / E functions | 0 / 12 / 73 | 40 / 55 / 76 |
| Robots with numeric facts | 2 | 30 |
| Numeric facts | 3 | 163 |
| Engineering metric references / distinct keys | 2 / 2 | 155 / 25 |
| Robots / functions in performance search, all grades | 1 / 1 | 28 / 48 |
| Performance values / distinct keys | 2 / 2 | 148 / 20 |
| Performance values, default grades | 0 | 14 |
| Robots with code / code links | 0 / 0 | 25 / 76 |

| Season | Screened | Updated | Robots with numeric facts | Robots in performance search | Performance values | C / D / E functions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014 | 10 | 9 | 5 | 5 | 28 | 6 / 6 / 12 |
| 2015 | 5 | 3 | 2 | 1 | 2 | 2 / 2 / 5 |
| 2016 | 6 | 4 | 3 | 2 | 6 | 3 / 8 / 6 |
| 2017 | 8 | 7 | 3 | 3 | 14 | 7 / 3 / 8 |
| 2018 | 19 | 16 | 8 | 8 | 30 | 11 / 19 / 19 |
| 2019 | 8 | 5 | 3 | 3 | 31 | 5 / 5 / 9 |
| 2020 | 17 | 8 | 6 | 6 | 37 | 6 / 12 / 17 |

The seven references outside the performance count cover two gearbox ratios, two robot weights, a hopper capacity and two shot distance endpoints. The shot endpoints remain useful in launch searches. [Team 624’s 2015 roller values](../data/robots/2015/624.json) retain the original script and dashboard scales because the available files do not establish a motor duty conversion.

## How to interpret a result

**Code and team reports.** Follow the commit and line links on each robot. Compare the active constants with the commands that use them, including direction, selected gear and encoder zero. [Team 973 in 2019](../data/robots/2019/973.json) switches from full intake to 70% holding output when filtered current exceeds 25 A. The 25 A threshold is distinct from either configured current limit. [Team 1619’s 2014 build discussion](https://www.chiefdelphi.com/t/pic-team-1619-presents-compositron/135965/6) explains selecting gearing for roughly 20-foot runs and losing a tread in Utah. Its approximate 12 ft/s high gear specification has no documented load or timing method.

**CAD.** The [2014 Team 118](../data/robots/2014/118.json) and [2019 Team 148](../data/robots/2019/148.json) STEP archives yielded 41 values from nine isolated solids. Use [CAD replay](cad-geometry.md) with the original ZIPs to verify the member hashes, product and B-rep identifiers, face orientation and dimensions. Dimensions use product coordinates. The three spans of a part say nothing about its location in the assembly. An invalid solid or ambiguous assembly reference was excluded. A bare roller component may have additional tread in service.

**Footage.** Match and demonstration claims link to the reviewed windows. An observation supports only the visible action, including assisted or incomplete motion when identified. A close-up of a mechanism in use can support grade C while its exact speed remains unknown. A photo, thumbnail, video title or alliance score alone cannot establish that action.

| Playback observation | Sample and landmark | Approximate uncertainty |
| --- | --- | --- |
| [2014 Team 148](https://www.youtube.com/watch?v=oRwvQ2D_B-c&t=72s) | One pickup, 1.26 s from initial contact to seating after the bounce | 0.1 s for perspective and settling |
| [2014 Team 1678](https://www.youtube.com/watch?v=F66odMTrepU&t=2s) | One shot gap, 3.53 s between balls clearing the roller line | One frame per end, about 0.07 s total |
| [2014 Team 842](https://www.youtube.com/watch?v=cgk_jnu2tD0&t=113s) | One shot gap, 3.0 s between ball centers passing the plywood corner height | About 0.07 s per crossing |
| [2017 Team 3309](https://www.youtube.com/watch?v=B0lfGajszXc&t=80s) | Eight emerging balls, seven gaps of 0.06–0.20 s at the opening beside the green light | About 0.07 s per gap |
| [2018 Team 2590](https://www.youtube.com/watch?v=IxdsVWQnUkk&t=31s) | One cube pickup, 0.7 s from contact to the rear stop | About 0.2 s |
| [2018 Team 2791](https://www.youtube.com/watch?v=7eR7xefRmTY&t=42s) | One hand-assisted cube capture, 1.3 s to seating with hands clear | About 0.2 s |
| [2020 Team 4910](https://www.youtube.com/watch?v=T_v4KuAsP8I&t=44s) | Three ball centers passing the same doorjamb, gaps of 0.367 and 0.400 s | About 0.07 s per gap |

Timestamps preserve frame locations for replay. The uncertainty allowances cover sampling or landmark choice. Editing and playback speed can add unknown error. Neither a short burst nor one transfer establishes sustained throughput or a success rate.

## Where the evidence ran out

The screen used team-season pages, linked GitHub accounts, team archives and discussions, available model files and video leads. Some repositories contained only images, scripts or incomplete code. Some match views could not isolate a robot. [2014 Team 1507](../data/robots/2014/1507.json) retains grade E because its distinctive guide colors are visible but the bumper number is unresolved.

These 21 records kept their previous evidence. A missing value means the screen did not establish a defensible new claim.

| Season | Unchanged teams | Limits encountered |
| --- | --- | --- |
| 2014 | 1114 | Wide Einstein finals view and a CAD listing without a reviewed solid |
| 2015 | 1519, 195 | Distant playoff views, an award video and an archive without readable control settings |
| 2016 | 1241, 33 | Integrated prototype distinct from the competition configuration, limited match visibility |
| 2017 | 71 | Photo gallery and unavailable match playback |
| 2018 | 1986, 3005, 2996 | No verified new settings, model dimensions or attributable action |
| 2019 | 2056, 2478, 2851 | Championship camera angles too distant to tie a new mechanism claim to a particular robot |
| 2020 | 2338, 7498, 987, 67, 1619, 1986, 5172, 188, 176 | No verified new settings, model dimensions or attributable action |
