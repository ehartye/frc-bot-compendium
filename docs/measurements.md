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
