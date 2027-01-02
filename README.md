# FRC bot compendium

Site: https://ehartye.github.io/frc-bot-compendium/

[Engineering workbench](#engineering-workbench) · [Run locally](#run-the-local-compendium) · [CAD geometry](#cad-geometry) · [Whole-robot archetypes](#whole-robot-archetypes) · [Search dimensions and units](#search-dimensions-and-units) · [Performance by function](#performance-by-function) · [Lift and launch requirements](#lift-and-launch-requirements)

FRC robot design examples from 2014 through 2026. Browse [Aerial Assist](https://ehartye.github.io/frc-bot-compendium/2014/), [Recycle Rush](https://ehartye.github.io/frc-bot-compendium/2015/) and [Stronghold](https://ehartye.github.io/frc-bot-compendium/2016/) for early examples of ball launchers, tote stackers and drivetrains built to cross defenses.

The archive covers **336 robots from 161 teams**. Each ranked season starts with the top 20 by pooled championship division OPR. [Also strong all season](https://ehartye.github.io/frc-bot-compendium/2018/#also) adds 56 robots from 2014–2019 and 26 from 2022–2026. Of the 56 earlier additions, 50 reached the blended top 20 and six reached the season top 20 without playing a championship division qualification. [Selection method](https://ehartye.github.io/frc-bot-compendium/about/#added)

[2020](https://ehartye.github.io/frc-bot-compendium/2020/) keeps eight curated examples. Three also made the early top 20, so [Shortened-season standouts](https://ehartye.github.io/frc-bot-compendium/2020/#also) shows the other 17. Play stopped after 52 events. A single event could supply the eight qualifying matches, making the estimates sensitive to partners and schedules. [2021](https://ehartye.github.io/frc-bot-compendium/2021/) keeps nine At Home examples.

To compare layouts, open the [workbench](https://ehartye.github.io/frc-bot-compendium/workbench/), select a mechanism and go to **Research → Task similarity → Evidence filters**. Include grade E and open **Layout references**. Use the linked pictures to inspect the hardware. A still can show where a roller sits. It cannot establish pickup time or success rate. The workbench keeps these unscored references separate from ranked matches.

The default evidence grades (A–C) return at least one performance value for **334 of 336 robot seasons**. All 334 now have a measurement beyond driving. That includes all 73 robots in the [historical evidence review](docs/historical-evidence.md) and 261 of the [remaining 263](docs/performance-coverage.md). The [review of 373 mechanisms](docs/mechanism-coverage.md) lists new frame timings, team reports and the evidence still missing for individual mechanisms.

In **Research**, choose **playback retract time** and enter **0.60 ± 0.01 s**. Open **Other samples** on [Team 1678’s 2023 intake](data/robots/2023/1678.json) to compare the [cube](https://youtube.com/watch?v=B4irVP8ofzM&t=4s) and [cone](https://youtube.com/watch?v=B4irVP8ofzM&t=11s) folds. The 0.60 s and 0.54 s readings each have a ±0.10 s frame allowance. The difference is too small to establish which piece folds faster.

For a stacker example, choose **Research → playback lift time** and enter **0.80 ± 0.01 s**. Open **Other samples** for [Team 1678 in 2015](data/robots/2015/1678.json). With one, two and three totes beneath the container, the visible lifts took about 0.80, 0.80 and 0.81 seconds of playback. The search margin selects nearby samples. Each reading has a separate ±0.14 s frame allowance, so the footage cannot resolve a one-hundredth-second difference.

In **Research**, choose **playback lift time** and enter **0.77 ± 0.05 s**. Open **Other samples** for Team 3005’s 2025 elevator. Its two loaded practice lifts took about 0.77 and 0.73 seconds of playback. Each estimate has a ±0.11 s frame allowance, so the difference alone cannot establish which lift was faster. The tube releases have separate timings under **playback release time**.

To compare control settings, open **Research**, include grade D and choose **lift height command** under **Compare by**. Enter **1.54 ± 0.001 m**. Team 1323’s 2018 balanced-scale preset is 5.05 ft (1.53924 m) above its elevator encoder starting position. Tighten the tolerance to 0.0001 m and the preset falls outside the band. The code documents a requested position. It leaves actual stroke and time to reach the target unverified.

```sh
python -B tools/motion.py performance lift-height-command --target 1.54 --margin 0.001 --include-unverified
```

For a match example, search **playback shot gap** for **0.125 ± 0.01 s** and open **Other samples** on [Team 5172’s onboard volley](https://www.youtube.com/watch?v=AdzT63PTd1c&t=102s). The four gaps in this five-cell burst range from about 0.13 to 0.56 playback seconds. The narrow search finds one sample. Allow about 0.05 s per gap for frame spacing and blur. Editing speed is unknown. The separate playback climb and deployment filters also use video time. Check the start and end landmarks before comparing clips.

- `data/robots/<year>/<team>.json`: one record per robot. `data/seasons/<year>.json`: the game.
- `data/roster.json` stores the championship OPR ranking. [Season scoring](tools/roster/season.py) produces the [whole-season additions](data/added.json) and the separate [2020 early top 20](data/shortened.json), including the three curated overlaps.
- `data/mechanism-types.json` lists design type IDs and their definitions. The site's **By design type** pages show examples across seasons and link to evidence.
- `docs/robot-model.md`: what a record holds and the evidence rules.
- `python tools/compendium.py find --function deliver --text "shoot on the move"`: search the examples (functions: drive, acquire, retain, transfer, position, deliver, endgame, sense, structure). It matches words, so use the terms teams use.
- `python tools/compendium.py types` lists design types. `python tools/compendium.py find --type guided-elevator --function position --limit 10` finds examples across seasons.
- `python tools/compendium.py check`: check every record.
- `python tools/build_site.py`: build the site into `dist/`.

Python 3.14 or newer, standard library only.

## Engineering workbench

**[Replay a historical challenge](https://ehartye.github.io/frc-bot-compendium/workbench/historical/)**. Choose among 65 practice problems across ten seasons and seven jobs. Filter by season or job, inspect earlier designs and choose a family before revealing the cited evidence. Try c04 to see why a closer height still leaves a shape conflict, or c39 to compare elevator rigging. The separate tab never loads or saves projects.

The [recommendation audit](benchmarks/historical/audit.md) found earlier examples for 205 of 258 requested family and task combinations, up from 188. Open **Earlier family counts and confidence** to find the 2015 closing jaws or the 2019 suction pickup, including conflicts. A guided lift can use different cable paths. Check the axis, source and loaded stage motion before choosing rigging. **Team reports outside the fit score** keeps specifications separate from observations.

On the same 65 tasks, the cited family appeared **44 times first and 61 times in five**, previously 45 and 58. First choices now include 41 conflicts and 20 with every field unknown. Only four match any field without a conflict. No ranking establishes loaded performance.

In the [controlled review](benchmarks/historical/controlled/), eight AI reviewers judged the corrected briefs. First-choice matches were 102/130 unaided, 104 with examples, 100 with compatibility warnings and counts added, and 103 with secondary references as well. Adding warnings raised confident errors from 8 to 10 while confident choices rose from 72 to 78. The difference in accuracy was −3.08 percentage points (95% profile bootstrap interval −6.33 to 0.00). Historical agreement cannot establish engineering success. The [earlier pilot](benchmarks/historical/README.md#three-stage-review) used briefs from before the geometry correction.

In the [engineering feasibility repeat](benchmarks/historical/feasibility/), eight fresh AI reviewers got all five checks right on all 520 judgments, including 184 justified deferrals. Even without named examples, reviewers had the equations and inputs needed to solve the screens. This ceiling leaves the value of the evidence unresolved. The study retains a separate pilot with incomplete exposure and includes a [worked intake example](benchmarks/historical/feasibility/#worked-intake-example). Neither round tested hardware.

In the [open-ended design study](benchmarks/historical/design/), eight fresh AI reviewers chose mechanisms, motors, gearing and geometry and estimated missing loads. All 520 proposals passed both synthetic loads. One configuration per job could cover every stated load range, so the study could not tell whether assistance improved feasibility. Adding warnings and counts to examples raised average headroom by 1.82 percentage points (95% interval −0.36 to +3.86) and budget use by 2.05 points. The [worked proposals](benchmarks/historical/design/#worked-proposals) show what still needs a physical test.

The [constrained optimization study](benchmarks/historical/optimization/) added shared budgets, simultaneous loads and three hidden stress scenarios. All 520 designs passed, but only 54 reached the best utility among 1,968 configurations per task. Adding warnings and counts to ranked examples changed average attainment by −0.14 percentage points (95% interval −0.94 to +0.81). Most of the gap to the optimum came from limited reserve. The [intake example](benchmarks/historical/optimization/#where-designs-lost-points) shows how a larger motor can leave less room in the mass budget.

In the [game-to-architecture study](benchmarks/historical/architecture/), eight AI designers chose a strategy and robot for each of four historical and four invented games. Three blind AI judges scored 64 proposals. Mean scores out of 100 were 79.22 unaided, 80.34 with earlier examples, 90.76 with compatibility checks and workbench sizing added, and 90.96 with lessons added too. The full package led unaided by 11.74 points on this panel. Only two designers received each treatment, so designer differences remain a plausible explanation. [Compare two key lifts](benchmarks/historical/architecture/#the-last-20-mm) to see how the same role produced different scores. No robot was built or tested.

The [staged follow-up](benchmarks/historical/staged/) locked 96 proposals from 12 AI designers before engineering review. Earlier examples raised initial ratings by 7.73 points on this panel. Engineers using workbench sizing reported 9 revisions in 48 proposals versus 3 in 48 with mental arithmetic. Their architecture scores improved by 0.22 points less and their engineering scores averaged 2.08 points higher. Both sizing comparisons remain uncertain. [See why a cage latch moved](benchmarks/historical/staged/#what-changed).

The [Phase 42 installed plugin benchmark](benchmarks/historical/installed/) compared 16 proposals on four synthetic games in disposable projects isolated from our POCs. Blind AI scores out of 100 averaged **80.83 unaided, 81.98 with installed agent-frc 0.233.1, 82.19 with research added and 78.75 with the workbench added**. The full workflow gained on two games and lost on two. All 12 plugin proposals compiled as scratch concepts while approval remained pending. [See why sizing a lift left a packaging risk unresolved](benchmarks/historical/installed/#what-the-judges-saw).

The [metered Phase 42 repeat](benchmarks/historical/metered/) used 16 fresh designers and three new blind judges in isolated projects. Adding research to the installed plugin raised the mean score by 0.42 points and added 106 seconds per design. The full workflow scored 5.83 points above unaided design this time. Its average advantage changed sign between runs, and each run had just one designer per game and condition.

| Condition | Blind score / 100 | Mean tokens including cached input | Mean elapsed seconds |
|---|---:|---:|---:|
| Unaided | 81.56 | 222,574 | 111.43 |
| Installed agent-frc | 89.06 | 422,256 | 130.40 |
| With compendium research | 89.48 | 1,287,325 | 236.80 |
| With research and workbench | 87.40 | 1,372,818 | 246.51 |

The [Phase 43 student kickoff benchmark](benchmarks/historical/journeys/) let 16 AI designers choose how to answer a student's question in disposable projects. Of those with access, **11 of 12 opened guidance, 4 of 8 searched examples, 0 of 8 used the workbench and 4 of 4 searched the restricted wiki**. Full access averaged 85.42 versus 81.56 points for general AI, with two wins and two losses. It added 18.55 seconds and about 79,470 tokens per design including cached input. Actual student behavior remains untested.

**What did the robot actually do?** In **Research → Compare by**, choose a metric. Set **Value evidence** to **Observed** for a timed video interval or a reading from a robot log. Check what starts and ends the interval. **Reported result** shows outcomes described by a team. Keep **Command or setting**, **Estimate** and **Unverified** separate when deciding what to test. [Read the five labels](docs/workbench.md#read-the-evidence-for-a-number).

The 334 robot seasons above count coverage of the performance search at grades A–C. A robot can qualify with a setting alone. The workbench labels individual values across all grades, including launch and lift metrics. A single mechanism can have several kinds of evidence.

To compare [controller and sensor evidence](docs/controller-evidence.md), try **alignment tolerance** at **0.0254 m** with zero margin in Research. Team 604’s 2025 scoring command uses that setting for Y and 0.0381 m for X in the target frame. **Scoring success** shows a different result for the same mechanism. The team reported 547 successes in 549 attempts at levels two through four across two events. That count includes the entire scoring sequence.

**Source** tells you who supplied the fact. Choose **Team source** to see what a team published, including both settings and results. A controller can signal completion even when its position estimate is wrong. Check the source for the test conditions and the reference used to measure error.

Open the [workbench on GitHub Pages](https://ehartye.github.io/frc-bot-compendium/workbench/) or serve the same files locally from the repository root.

```sh
python -B tools/build_site.py
python -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Visit [the local workbench](http://127.0.0.1:8765/workbench/). All calculations and searches run in the browser. The local build needs HTTP for modules and JSON. Only serve `dist/`. Keep private studies outside it.

**[Learn how it works](docs/workbench.md#learn-how-it-works).** Predict what happens if you leave out a launch angle. Run the Shooter experiment, inspect a failed check and slide the piece along its flight path. Try another mix and open it in **Design** or **Compare** in a new tab. Your study and pending edits stay in the original tab.

**[Review a decision](docs/workbench.md#review-a-decision).** Shortlist three cases in Compare. Use **Compare motors** to vary just the count. Inspect the first rejection and return directly. Before changing a decision, cancel or save the original study and apply the edit. Check `node scripts/design-fit.mjs capabilities` before exchanging private studies. Look for `value-evidence` in Agent FRC 0.228.0 or newer for filtered studies.

**Research a design question.** Start with a measurable requirement such as recovery within 0.33 seconds. [Find evidence, compare hardware and plan a test](docs/workbench.md#design-inputs). Keep a private **Export study** file for [Agent FRC review](docs/workbench.md#guided-hardware-search).

**Start your own project.** Open **Projects**, name your project, choose a mechanism and select **Create project**. Check the editable starting values against your game. Your own workspace hides the sample switcher, guided experiment and example searches. To build on an example, enter a name and choose **Save current as**. Return through **Projects → Browse samples**.

| Workspace | What to enter | Example |
| --- | --- | --- |
| **Define** | Task, piece and performance requirements | Shoot from 4 m and recover within 0.33 s |
| **Research** | Historical search targets, ± tolerances and evidence filters | Look for shots around 3.5 ± 0.5 m while keeping the 4 m requirement |
| **Design** | Motor cap, available motors, gearing, geometry, ranking weight and stress bounds | Try one or two motors, then **Apply and compare** |

Task similarity follows the numeric values in Define until you edit a target in Research. Clear that target to follow Define again. Leave ± blank for the automatic tolerance. **Compare** checks pinned examples against your actual requirements. **Test** records measurements, **Decide** captures trade-offs and **Robot** combines mechanisms.

**Save project** writes the applied study, robot layout and saved revisions to this browser on this site. Save after editing. Localhost, LAN and GitHub Pages have separate libraries. Clearing browser data removes local copies. Use **Projects → Download project** for a portable backup, then **Projects → Load file** to reopen it. See [project files and search behavior](docs/workbench.md#projects-and-files).

In sample mode, **Help** offers example searches. **Intake calibration** opens historical model checks. **Arm response** and **Elevator base** open matching evidence. These searches keep your design and pins.

**[Keep an engineering record](docs/workbench.md#engineering-record).** In Decide, save the concept, assumptions, student lesson and next test. Export private JSON for [Agent FRC review](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#engineering-record) or Markdown to read together. Reopen the record to append preliminary findings. A separately reviewed suggestion stays local.

**Designing for a ring?** In Define, choose **Shape → Torus · ring / Note**. Check mass, clear any old sphere diameter and enter the outer and inner diameters. These fields help find examples. Flight uses a point model.

**[Validate a prototype](docs/workbench.md#prototype-notebook).** Choose an eligible case, then use Test to record independent runs by hand or from CSV and WPILOG files. Compare the measured result with both the design limit and the stress range. Check a proposed offset on fresh runs in Decide. Export the study to keep your private observations for conceptual review and preliminary sizing.

**[Try a guided hardware search](docs/workbench.md#guided-hardware-search).** The shooter sends a 0.3 kg piece 4 m with a 2 m rise. Require descending entry, at most two motors and recovery within 0.33 s. The example screens 52 of 192 configurations. Inspect rejections and select an eligible case with a reason. Export a private study for [Agent FRC conceptual and preliminary review](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#guided-hardware-search). The motor profiles are synthetic.

**[Stress-test that design](docs/workbench.md#robustness-and-sensitivity).** In Design, expand **Robustness**, enable **Run combined stresses** and choose **Apply and compare**. With the example bounds, 44 of 192 configurations clear all 144 sampled conditions. Inspect the largest remaining margin and the leading sensitivity before planning a prototype. [Agent FRC 0.210.0](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#robustness-and-sensitivity) repeats the screen at conceptual and preliminary design.

In **Design**, expand **Adjust a model** to use the original model controls. Open **?** beside an input for units and effects. Each section has help for interpreting results and recovering from errors.

1. **Model a shot.** In Shooter, compare the 45° and 55° cases at 4 m range and 2 m rise. At 45° the shot reaches the apex at the target. Inspect descending entry, wheel recovery and the warning for each case. Change inputs with sliders, arrow keys or numbers. Choosing another family starts a fresh example.
2. **[Run a trade study](docs/workbench.md#mechanism-trade-studies).** From the default 55° shooter case, generate nine gearing and motor alternatives. Six clear the modeled limits. Inspect the three Pareto options and the rejected 4∶1 cases. Change the recovery limit and the priority given to performance. Select a prototype with a reason. Export the study for [Agent FRC conceptual and preliminary review](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#mechanism-trade-studies).
3. **Check historical fit.** Open **Find evidence**. The initial request finds 2022 team 1678 with four of seven fields known. Pin it. Compare the 241.3 mm cargo with the proposed 152.4 mm sphere. Try a wider diameter tolerance or change shape, material and other [task fields](#request-fields-for-design-fitv1). A matching season property alone cannot establish mechanism performance.
4. **Find measured trials.** Under **Compare by** choose **Time to 95% position change** (`position-95-time`). Enter 0.30 s and ±0.03 s. Check 2025 team 111’s arm. The 0.299 s trial fits, while 0.583 s falls outside. Narrow the margin. Explore any of the [performance metrics and units](#search-dimensions-and-units), or combine launch range, speed and angle or lift travel and extension time.
5. **Try a design.** Choose Drive, select wheel diameter and enter 0.0963676 m ±0. Pin the 2025 team 254 drivebase. In **Compare**, use **Try** for its effective radius and reduction. Inspect the revised free speed. Encoder calibration and unloaded speed both need verification under load.
6. **Save the study.** **Export study** keeps your model, filters, case and pins. **Projects → Save fit JSON** produces a CLI request. **Projects → Load file** accepts either file and Agent FRC reports. With custom search targets or multiple CAD axes, use **Projects → Export for Agent FRC** for a compatible copy. **Copy link** exposes assumptions in the URL. Use private files for team work. See the [round-trip guide](docs/workbench.md) and [model equations](docs/fit/README.md).
7. **[Assemble the robot](docs/workbench.md#whole-robot).** Open Robot and load the example. Drive and shooter overlap at 158 A against a 140 A budget. Choose **Use later start** to see the cost of reducing peak draw to 133 A. Inspect mass, center of gravity, box clearances and same-robot archive leads. Capture your own plotted cases and **Export robot** for private conceptual and preliminary review.

## Historical model checks

In the [workbench](https://ehartye.github.io/frc-bot-compendium/workbench/), open **Help** and choose **Intake calibration** (175 ± 5 rad/s). Two of three later readings from team 6328 fall inside the band. The raw estimate places one inside and the fitted estimate places two inside. Narrow the margin to 1 rad/s and inspect each decision. Even though the fit gets the original band decisions right, its average speed error increased.

```sh
python -B tools/calibration.py --before 2026 --grades ABC
python -B tools/motion.py performance roller-angular-speed --target 175 --margin 5 --json
```

The [reproduction guide](docs/calibration.md) covers all seven families, 43 telemetry windows and a separate team 341 drive check. Neither fitted factor improved mean absolute error on later events. Both remain local to the historical comparison. No independent robot test supports changing proposal calculations or evidence grades.

## CAD geometry

Search the [workbench](https://ehartye.github.io/frc-bot-compendium/workbench/) by **CAD x**. Enter **355.6 ±1 mm** and set the optional Y and Z targets to **990.6** and **50.8 mm** with the same margin. Inspect team 1778’s 2025 elevator base in **CAD source and method**. The spans describe one visualization component in its file frame. They cannot establish lift stroke, installed clearance or the size of the whole robot.

For a model input, choose **Drive**, select **CAD wheel diameter** and include grade D. Search for **101.6 ±1 mm** and pin team 1678’s 2025 drivetrain. Under **Compare**, **Try 0.0508 m** sets the wheel radius. That wheel comes from the Beta visualization. Verify the actual wheel and loaded radius before using the estimate.

For a single-axis search from the repository checkout, run

```sh
python tools/discovery.py motion performance cad-x --target 355.6 --margin 1 --include-unverified
```

For a gearbox comparison, select **CAD reduction** or run

```sh
python tools/motion.py performance cad-reduction --target 4 --margin 2
```

The band includes Team 118’s 2022 swerve spur stages (2.041 motor turns per intermediate shaft turn) and its 2025 drive through the bevel pair (5.903 motor turns per wheel turn with steering held fixed). **Check the output shaft before comparing ratios.** Select **6.42 ± 0.001** to find the 2025 elevator gearbox instead. The [frame and CAD review](docs/frame-review.md) separates the modeled ratios from actions timed on video.

Each CAD result carries a model hash, member, selection, frame, extraction method, limits and source. For reductions, replay checks the model digest, counts teeth on the selected solids and multiplies the named ratios. Inspect the assembly to verify which gears mesh, share a shaft or turn at right angles. Always verify the part revision, coordinate axes and physical fit. See [extraction and replay](docs/cad-geometry.md), [units](#search-dimensions-and-units) and [comparison and handoff](docs/workbench.md#cad-geometry).

## Compare mechanisms on the site

In [Find a design example](https://ehartye.github.io/frc-bot-compendium/#find), choose **acquire**, then open **Engineering filters** and select **reduce turning** and **double intake**. Under **Game piece & size**, choose **diameter** and enter 240 to 242 mm. Pin the 2022 examples from teams 67 and 1706 and select **Compare**. Only 1706 reports a pickup rotation. Expand **Check facts** to see the basis and source of a label. Unknown means there is no matching evidence in this record.

Pins stay on the page while you clear filters or switch seasons. Pin up to three mechanisms. On a narrow screen, scroll the comparison sideways. Decisions appear in search and link to the robot page.

The static site loads `data/search.json` on demand and fetches the selected seasons' public examples for comparisons. Its exact filters use the same categories and inclusive dimensions as local search. Browser keyword ranking differs from SQLite. Run `python -m unittest discover -s tools` to check the data and exports. With Node.js installed, the suite also compares browser filters with SQLite.

## Run the local compendium

The [online workbench](https://ehartye.github.io/frc-bot-compendium/workbench/) already models mechanisms, ranks hardware and compares evidence. On the [public homepage](https://ehartye.github.io/frc-bot-compendium/#local) and [workbench](https://ehartye.github.io/frc-bot-compendium/workbench/#local), **More features with local install** lists command-line tools and links to a sample. Local and LAN copies omit this prompt.

To try the whole-robot search on your computer, [download the repository](https://github.com/ehartye/frc-bot-compendium/archive/refs/heads/main.zip), unzip it and open a terminal in the folder containing `tools`. With Python 3.14 or newer, run this command in a POSIX shell or Command Prompt. No database build or additional packages are needed.

```sh
python -B -X utf8 tools/discovery.py archetypes --json < docs/pickup-shot.json
```

PowerShell uses a pipeline instead of input redirection.

```powershell
Get-Content -Raw docs/pickup-shot.json | python -B -X utf8 tools/discovery.py archetypes --json
```

Look for `proposal_checks[0].single_robot_mechanism_matches`. In the [sample request](docs/pickup-shot.json), the proposal checks for a roller intake and a flywheel launcher on the same robot across all seasons before 2026. The sphere query ranks families separately. Follow the supporting robot IDs back to the archive. A matching pair cannot establish packaging or performance on a new robot. Edit a copy of the request to [try your own combination](docs/archetypes.md).

For other local tools, build the search database below, add [optional semantic search](#optional-semantic-search) or [connect Agent FRC](#compare-a-task-and-size-a-candidate) for private design review.

## Search locally by engineering problem

### Filter individual values

Use `--evidence` (alias `--value-evidence`) with `find`, `motion launch`, `motion lift` or `motion performance`. Choose `observed` (video or telemetry), `reported` (team outcome), `command` (setting or limit), `estimate` (including simulations and CAD) or `unknown` (unverified or unclear). Omit the flag for all values. Mechanism grade and claim basis remain separate.

Rebuild older indexes before filtering `find`. **To retain hybrid search, use `build --semantic` in the first command.** A plain build replaces the embedding index.

```sh
python -B tools/discovery.py build
python -B tools/discovery.py find --team 341 --season 2025 --metric drive-speed --evidence reported
python -B tools/motion.py performance drive-speed --target 4.8 --margin 0.01 --evidence reported
python -B tools/discovery.py motion performance playback-feed-time --target 0.3 --evidence observed
```

With `--metric`, the same tagged fact must qualify. Without it, any qualifying metric suffices. Read `value_evidence` for the matching metric IDs and zero-based indexes among fact claims. The complete example keeps other claims for context. Four additional indexed metrics (`gear-ratio`, `robot-weight`, `plate-thickness` and `pickup-rotation`) have no motion or Workbench comparison. Their unclassified values appear under `unknown` in `find`. In 2025 team 341’s drivebase, only the 4.8 m/s result qualifies as reported. The 19.4 ft/s maximum is unverified. Both still need a loaded test.

[Motion](docs/motion.md) reads records directly and requires a qualifying sample for every requested metric before comparison. [Design-fit](docs/fit/README.md#filter-value-evidence) accepts `evidence` and optional `evidence_metrics` in JSON. [Workbench](docs/workbench.md#read-the-evidence-for-a-number) carries that scope through Agent FRC conceptual and preliminary review.

### Build the local index

Use Python with SQLite FTS5 enabled. Run the first command after changing the records. It builds a fresh database in the ignored `local/` directory and replaces `local/discovery.sqlite` only after a successful build.

```sh
python tools/discovery.py build
python tools/discovery.py find --function acquire --shape sphere --text "pick up balls from floor while driving" --before 2026
python tools/discovery.py find --function acquire --problem reduce-turning --pattern double-intake --dimension diameter 240 242
python tools/discovery.py find --kind decision --text "acceleration compensation" --limit 3
python tools/discovery.py evaluate
```

The first search finds candidates for a prototype. Add `--condition driving` to require explicit evidence of collecting on the move. The second search includes teams 67 and 1706 from 2022. Adding `--metric pickup-rotation` finds team 1706's description of turning about 90 degrees at most. That number says nothing about pickup speed.

- Combine exact filters with `--text` or omit the words to browse by ID. FTS5 ranks matches to any stemmed search term using BM25, weighting names and problem statements most heavily. Ties use the stable example ID.
- Use `--problem`, `--condition`, `--failure`, `--pattern` and `--metric` with IDs from [the engineering vocabulary](data/engineering.json). See [the record model](docs/robot-model.md) for evidence grades. A missing tag means unknown. Decisions have no mechanism tags.
- `--piece` accepts the season's piece ID. Shape, material and inclusive dimension bounds in millimetres must match the same piece. `--before YEAR` excludes that season and later ones. Run `python tools/discovery.py find --help` for all filters.
- Each line is one JSON example, up to five by default. No output means no matches. Follow the source URLs on each claim. Engineering fact indexes count only claims with `part` equal to `fact`, starting at zero.

The evaluation command rebuilds an in-memory index for each cutoff in [the historical questions](tools/evaluation.json), excluding later records even from word statistics. It reports how many named precedents appear in the top five with and without filters. A missing expected ID, an uncited claim, a leaked season or a failed empty-result check makes the command fail. These examples test retrieval on a small set of questions. They do not measure performance on the field.

### Optional semantic search

Use Python 3.14 or newer and a running local Ollama with `nomic-embed-text:latest` already installed. Embedding requests specify an 8,192-token context and disable truncation to accommodate long examples. The tools never pull a model. Rebuild after editing records or changing models. A failed build leaves your last index in place.

```sh
python tools/discovery.py build --semantic
python tools/discovery.py find --hybrid --function acquire --shape sphere --text "gather loose spherical game pieces off the carpet" --before 2022
python tools/compare_search.py
```

Only the query and public example names, types, piece shapes and cited claim text go to the loopback model. Vectors stay in the local database. Both rankings obey every exact filter. A semantic result can have no keyword match. Check its cited claims before relying on it. If the service or embeddings are unavailable, the search warns on stderr and returns filtered BM25 in the original order. A plain `build` removes embeddings.

To keep repeated calculations from overshadowing a short mechanism description, the embedding omits inferred numeric claims unless they are the only cited claims. Directly reported values stay in the embedding text. Keyword search and returned records retain all claims. Use the motion filters for numeric comparisons and rebuild with `build --semantic` after updating the records or embedding format.

Read `match` for the model digest, cosine similarity, keyword and semantic ranks, and evidence adjustment. Relevance is `1.2 / (2 + keyword rank) + 1 / (2 + semantic rank)`, counting from one and omitting an absent keyword term. The final score adds 6%, 4% or 2% for grades A, B or C respectively, with no boost for other examples. Robot ranking and capture availability carry no weight. If a phase 5 manifest exists, local results include matching URL or file digests for provenance. Keep those results private.

The comparison requires embeddings. It rebuilds the word index at each historical cutoff and reuses only independently embedded, fingerprint-matched examples from earlier seasons. It compares the original questions and [seven paraphrases](tools/paraphrases.json) against text alone and the same filtered BM25. It checks claim text and URLs against the records, without verifying live links or source accuracy. It fails on leakage, broken claim references, lost original targets or no improvement over both baselines on paraphrases. Ordinary `find --before` excludes future hits but uses full-index word statistics.

### Use examples during conceptual design

Agent FRC 0.198.0 adds a lookup before the student candidate review. In a trusted checkout of this repository, run `python tools/discovery.py build` with Python 3.14 or newer. For hybrid ranking use `build --semantic` instead. Set `FRC_EXAMPLE_PROVIDER` in the agent's environment to the absolute path of this checkout's `tools/discovery.py`. This setting authorizes executing the script. Keep it outside robot projects. From the plugin root, try this kickoff replay with Node 22 or newer.

```sh
node scripts/concept-examples.mjs --job acquire --task "intake loose pieces" --piece "foam ball" --shape sphere --constraint "floor pickup" --before 2026
```

The adapter invokes `find --hybrid --historical`. With `--before`, historical mode rebuilds candidates and keyword statistics in memory from earlier robot seasons and uses the local index for matching embeddings. It excludes later robots, though accounts about earlier robots can be retrospective. The job and optional shape are exact filters. Check dimensions, compliance and constraints against the returned examples. Keep query text public and generic.

Use the returned IDs, grades and claim-level source links to compare alternatives. Separate observed behavior from inference and weak leads. Check reported costs and failures, identify unknowns, propose a measured prototype test and verify current rules independently. An unavailable provider or empty result gives a visible gap. With a plain index the provider can still return keyword matches. See the [conceptual design guide](https://github.com/ehartye/agent-frc/blob/main/docs/concept-examples.md).

## From a concept to a mechanism

Start with a rough stroke and time budget, or a shot distance. Agent FRC preliminary design uses the same trusted `FRC_EXAMPLE_PROVIDER` as conceptual design. Motion search reads the public records directly, so it works without an index or embeddings. To replay a search from this checkout, run either command with Python 3.14 or newer.

```sh
python tools/discovery.py motion performance shot-rate --target 2 --margin 0.2 --piece cargo
python tools/discovery.py motion performance position-95-time --target 0.30 --margin 0.03
python tools/discovery.py motion performance playback-release-time --target 0.24 --margin 0.01
python tools/discovery.py motion launch --range-m 4 --range-tol-m 0.5 --shape sphere --before 2026
python tools/discovery.py motion lift --travel-m 1.05 --travel-tol-m 0.05 --time-s 0.4 --time-tol-s 0.05 --before 2026
```

The position query finds two arm responses within the requested window and a third that took 0.583 s. See [how to measure motion](docs/measurements.md) for the log replay. The release query finds two 0.24 s samples on 2024 team 1690’s shooter. The ±0.01 s search margin filters stored values. Each clip has ±0.08 s of frame and perspective uncertainty. Browse [2017–2022](docs/classic-motion.md) and [2023–2026](docs/modern-motion.md) for more examples. Video timing uses playback seconds. Use the separate `simulated-*` metrics for the shot map example. They do not contribute to measured launch metrics.

Add `--json` for a structured report. See [preliminary design setup, trajectory constraints, lift and performance examples](docs/motion.md). The optional [private CAD and silhouette pilot](docs/similarity.md) retrieved fewer functionally relevant mechanisms than text. Treat shape matches as leads.

## Compare a task and size a candidate

Use Python 3.14+ from the repository root. No index, network or package installation is needed. Both commands read one UTF-8 JSON object on standard input and emit a single report.

```sh
python -B tools/discovery.py fit --json < docs/fit/intake.json
python -B tools/discovery.py fit --json < docs/fit/shooter.json
```

In PowerShell use `Get-Content -Raw docs/fit/intake.json | python -B tools/discovery.py fit --json`. See [all seven requests](docs/fit/) and the [calculation and evidence guide](docs/fit/README.md). Each example uses invented design inputs and retrieves real records. Omit `model` to compare tasks alone.

For [Agent FRC conceptual and preliminary design](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md), set `FRC_EXAMPLE_PROVIDER` to this checkout's trusted absolute `tools/discovery.py` path. From the plugin root, use a private directory for the illustrated files. Put the intake request without its model under `request` alongside `"candidate":"roller-a"` in `plan.json`. Put the same candidate and the model under `model` in `refinement.json`. Use the active season as `before`.

```sh
node scripts/design-fit.mjs conceptual plan.json > concept-report.json
node scripts/design-fit.mjs preliminary concept-report.json refinement.json > sizing-report.json
```

### Request fields for design-fit/v1

Supply `schema` as `design-fit/v1`, one `mechanism` below and a nonempty `task`. Optional `before` excludes that season and later records. Omit it locally for all seasons. Optional `grades` defaults to A, B and C. Opt into D or E explicitly. Set `limit` from 1 to 20 (local default 5, plugin default 3). Give positive absolute `tolerances` keyed by numeric task fields. The default for each is 10% of target magnitude or 0.01 in the field's unit, whichever is greater.

| Task fields | Meaning and evidence |
|---|---|
| `shape`, `material`, `compliance` | Exact season descriptions ignoring case, for example sphere or foam. Compliance is descriptive. |
| `diameter_mm`, `outer_diameter_mm`, `inner_diameter_mm`, `length_mm`, `width_mm`, `height_mm`, `thickness_mm` | Same named piece dimensions in mm. Keep ring and sphere diameters distinct. |
| `mass_kg` | Piece mass for intake and shooting. For other models supply elevator or arm payload, suspended climber load or total drive mass. Historical mass comparisons use only documented piece specifications. |
| `orientation`, `contact`, `compression_mm`, `approach_m_s` | Pickup orientation (upright or tipped), mechanism type ID such as roller-contact, interference in mm, closing speed in m/s. |
| `distance_m`, `rise_m`, `opening_mm` | Horizontal range, signed height above release, nominal opening width or diameter. Read the goal geometry in the source. |
| `throughput_per_s`, `cycle_s` | Nominal reported shots per second and playback time between shots in seconds, compared independently. Neither describes a whole field cycle. |
| `drive_m_s`, `travel_deg`, `lift_m`, `climb_s` | Reported drive speed, arm or turret travel, elevator travel and climb time. Check reference points and load. |

For `model`, supply `free_rpm` and `stall_nm` per motor at assumed supply, integer `motors`, `reduction` in motor turns per output turn and mechanical `efficiency` in (0,1]. Add the mechanism inputs below. Each model number may be a list of distinct alternatives. Up to 256 combinations are evaluated. Task values stay fixed.

| Mechanism | Required task fields for calculation | Additional model fields |
|---|---|---|
| [shooter](docs/fit/shooter.json) | `mass_kg`, `distance_m`, `rise_m` | `radius_m`, `angle_deg` above horizontal (0–90 exclusive), `transfer` exit/rim speed in (0,1], `inertia_kg_m2` at wheel |
| [intake](docs/fit/intake.json) | `diameter_mm`, `approach_m_s` | `radius_m`, `gap_mm`, `load_nm` resisting output torque |
| [elevator](docs/fit/elevator.json) | `mass_kg` | effective `radius_m`, `carriage_kg`, `travel_m` |
| [climber](docs/fit/climber.json) | `mass_kg` | effective `radius_m`, `travel_m` |
| [arm](docs/fit/arm.json) | `mass_kg` | `length_m`, `arm_kg` for a uniform link |
| [drive](docs/fit/drive.json) | `mass_kg` | `radius_m`, `friction` coefficient |
| [turret](docs/fit/turret.json) | Any task field | `inertia_kg_m2`, `sweep_deg`, `latency_s` |

Read `matches` as leads. Inspect coverage, `outside`, missing fields, cited facts and tests. Read each calculated sample's gaps before using its range. A season specification, playback interval or calculation cannot establish measured performance.

## Whole-robot archetypes

Group historical robots into four-slot morphological families (`acquire+storage+deliver+endgame`) and check whether proposed mechanism combinations and targets were co-packaged on a single robot before a cutoff year. No index or network access is needed.

```sh
python -B -X utf8 tools/discovery.py archetypes --json < request.json
```

See [whole-robot archetypes](docs/archetypes.md) for the `archetype-search/v1` request contract, novel-shape fallback, grade-filtered SI metrics (`drive_spec_m_s` separated from `drive_m_s`, `cad_z_m` flagged component-only), and co-packaging checks.

## Search dimensions and units

Choose the search that answers your question.

| Question | Local command | What counts |
|---|---|---|
| What did a team build? | `compendium.py find` | Records directly, by function, design type, season, piece, objective or words. |
| Which designs have a particular fact? | `discovery.py find --metric ID` | Indexed examples tagged with that exact ID, including bounds, estimates and unverified designs. No target value required. The site also supports engineering filters and side-by-side comparison. |
| Will a game piece fit? | `discovery.py find --dimension NAME MIN_MM MAX_MM` | Inclusive limits on a recorded piece dimension. Check clearances separately. |
| How close is the performance? | `discovery.py motion performance ID --target VALUE` | One comparable field in the query units below, read directly from records. |
| Which lifts or launchers might work? | `discovery.py motion lift` or `discovery.py motion launch` | Several requirements at once, with context for relevant designs missing measurements. |

For example, compare an elevator's cable speed with its actual travel time in separate searches. Follow the linked facts to see which shaft, stage and revision each value describes.

```sh
python tools/discovery.py find --metric output-reduction --function position --limit 3
python tools/discovery.py motion performance cable-free-speed --target 4 --margin 0.1 --include-unverified
python tools/measure.py examples/measure/newer/2025-341-elevator-spool.json
python tools/discovery.py motion performance angular-speed-limit --target 525 --margin 20
python tools/discovery.py motion lift --travel-m 1.05 --time-s 0.4 --tolerance 0.1
python tools/discovery.py motion launch --range-m 3 --release-m 1 --height-m 2 --angle-deg 35 65 --entry-deg 30 40 --max-speed-m-s 7
```

### Reading a result

Every metric points to a numbered fact with its original value, unit, basis and citations. Read the grade's own supporting facts too. **A** requires measured performance under stated conditions, **B** repeated success, **C** demonstrated operation, **D** design documentation and **E** an interpretation based on inference. The grade covers the mechanism and version. A calculation on a grade A robot remains a calculation.

- Motion defaults to A–C. `--include-unverified` also admits D, E and ungraded records. Restrict by `--type`, `--piece`, `--shape` or exclusive `--before`. Use `--limit` per group and `--json` for reported values, sources, assumptions and gaps.
- Targets use **±15%** unless you set `--tolerance` from 0 to 1. An absolute `--margin` overrides it for performance. Lift and launch have their own absolute overrides below. A zero margin requires equality within conversion roundoff. The launch angle band has no extra margin.
- **Near** requires a point within tolerance on every requested field. For multiple trials the closest one wins, so inspect the others. Approximate values can match. A command can match another command target. Neither establishes a loaded result.
- **Partial** covers a matching subset with unknowns, a nearby endpoint or bound, or overlap with a range. Limits and ideal free speeds count as bounds even on grade A. A range requires exactly two ordered endpoints with the same source list. Overlap alone establishes no successful test inside the range.
- **Outside** takes precedence if a point misses its window. **Context** includes relevant designs with no usable values or only distant bounds. Missing fields stay unknown. Performance omits examples lacking the requested comparable metric.
- Motion skips unsupported units and usually skips inferred facts. It accepts inference for validated `cad-*` geometry, free-speed estimates, command and limit conversions, `output-reduction`, `roller-reduction`, `roller-spec-rpm` and `wheel-diameter`. A number in prose alone does not make a searchable metric.

### Categorical and game-piece filters

Use `discovery.py find` with `--kind` (mechanism or decision), `--season`, `--before`, `--team`, `--function` (drive, acquire, retain, transfer, position, deliver, endgame, sense, structure), `--type` ([design ID](data/mechanism-types.json)), `--serves` (season objective ID), `--grade` or `--basis` (team, observer, record, inference). Basis matches any claim in the example. Decisions lack mechanism tags. The [engineering vocabulary](data/engineering.json) defines the following exact IDs.

- Design goal (`--problem`) — `reduce-turning`, `floor-pickup`, `center-piece`, `hold-piece`, `meter-feed`, `vary-shot`, `raise-tool`, `protect-motion`, `assist-lift`, `support-robot`, `share-space`, `track-position`, `change-speed`, `ease-turns`, `reuse-actuator`, `increase-throughput`, `stabilize-drive`, `recover-state`, `driver-visibility`.
- Operating condition (`--condition`) — `floor`, `multi-side`, `off-center`, `limited-clearance`, `shared-climb`, `variable-range`, `under-defense`, `after-disable`, `bulk-storage`, `bumper-crossing`, `turning`, `driving`, `bouncing`.
- Failure mode (`--failure`) — `position-error`, `retraction-failure`, `driver-confusion`, `piece-escape`, `interference`, `backdrive`, `stall`, `tip-over`, `jam`, `drive-skip`, `structural-damage`.
- Design pattern (`--pattern`) — `double-intake`, `roller-intake`, `passive-alignment`, `parallel-paths`, `guided-lift`, `counterbalance`, `rotating-tool`, `adjustable-hood`, `rotary-feed`, `one-way-hold`, `partner-support`, `shared-drive`, `feedback-control`, `motion-sequence`, `two-speed`, `load-spreading`, `compliant-mount`, `offset-mount`, `hook-lift`, `ground-support`.

`--piece`, `--shape`, `--material` and `--dimension` must describe a single piece. Indexed search uses the physical shape below. Motion also accepts the season's own shape term. Look up the season's [piece IDs, materials and dimensions](data/seasons). All size values are in millimetres. Diameter tolerance is its own recorded allowance. Searching the nominal diameter does not expand the bounds by that allowance.

| Physical shape | Allowed dimension names |
|---|---|
| `sphere` | `diameter`, `diameter_tolerance` |
| `bin` | `diameter`, `height` |
| `gear` | `outer_diameter`, `thickness` |
| `box` | `height`, `length`, `width` |
| `annulus` | `inner_diameter`, `outer_diameter`, `thickness` |
| `torus` | `inner_diameter`, `outer_diameter`, `thickness` |
| `cone` | `diameter`, `height` |
| `cube` | `length` |
| `tube` | `inner_diameter`, `length`, `outer_diameter` |

### Performance by function

Use the first ID in each row for `motion performance`. Additional `-min` and `-max` IDs are lower and upper endpoints of the same quantity. Use the exact endpoint ID with `find --metric`. For shooter speed, only the two endpoint IDs are stored. The source column lists unit spellings that motion can convert. Enter targets and margins as numbers in the query unit.

#### Drive and steering

| Metric IDs | Query | Source | Reference and interpretation |
|---|---|---|---|
| `drive-speed` | m/s | m/s, ft/s | Reported chassis speed. Check the fact for measurement method and maximum speed claims. |
| `drive-gear-spec` | m/s | m/s, ft/s | Nominal chassis speed for a particular gear in a drivetrain specification. Load and test method may be unknown. |
| `free-speed` | m/s | m/s, ft/s | Theoretical unloaded drive speed. |
| `wheel-diameter` | m | m, ft, in, cm, mm | Contact wheel diameter. Code may use twice an effective calibration radius. Check against physical size. |

#### Lift, arm, turret, climb and other outputs

| Metric IDs | Query | Source | Reference and interpretation |
|---|---|---|---|
| `output-reduction` | motor rev/output rev | motor rev/output rev | Motor turns per output turn at the named shaft. Below one means overdrive. Check the selected gear. |
| `output-free-rpm` | rpm | rpm | Ideal unloaded output shaft speed in rpm. |
| `angular-free-speed` | deg/s | deg/s, rad/s | Ideal unloaded joint or steering speed. |
| `linear-free-speed` | m/s | m/s, ft/s, in/s | Ideal unloaded travel at the stated stage, tool or wheel rim. Check the reference point before comparing. |
| `cable-free-speed` | m/s | m/s, ft/s, in/s | Ideal cable, chain or belt speed at a drum or sprocket. Rigging can change carriage travel. |
| `angle-travel` | deg | deg, degrees | Angular travel. Check whether the figure covers the full arc or one direction. |
| `turret-speed` | deg/s | deg/s | Reported turret angular speed. Distinguish unloaded free speed from tracking performance. |
| `drive-ramp-command` | s | s, ms | Configured duration for a drivetrain output ramp. Compare like controller modes and output spans. |
| `output-rpm-command` | rpm | rpm | Speed request at the named output. Check controller scaling and shaft reference. |
| `linear-speed-command` | m/s | m/s, ft/s, in/s | Requested linear speed magnitude. |
| `angular-speed-command` | deg/s | deg/s, rad/s | Requested angular speed magnitude. |
| `linear-speed-limit` | m/s | m/s, ft/s, in/s | Linear velocity limit in the selected software profile. Check units and operating mode. |
| `angular-speed-limit` | deg/s | deg/s, rad/s | Angular velocity limit for the stated software profile. Check for alternate modes. |

#### Pickup, transfer and contact rollers

| Metric IDs | Query | Source | Reference and interpretation |
|---|---|---|---|
| `cad-x` | mm | mm | X span of the selected model in its stated frame and pose. |
| `cad-y` | mm | mm | Y span of the selected model in its stated frame and pose. |
| `cad-z` | mm | mm | Z span of the selected model in its stated frame and pose. |
| `cad-volume` | cm3 | cm3 | Solid volume of the selected closed geometry. Check voids and overlapping parts. |
| `cad-diameter` | mm | mm | Outside diameter of the indicated circular feature. |
| `cad-link-length` | mm | mm | Distance between the pivot centers on one link. |
| `cad-pivot-spacing` | mm | mm | Center distance between the indicated pivots. |
| `cad-bore` | mm | mm | Inside diameter of the indicated bore. |
| `cad-spacing` | mm | mm | Center distance between the indicated axes. |
| `cad-wheel-diameter` | mm | mm | Modeled drive wheel outside diameter before compression. |
| `cad-roller-diameter` | mm | mm | Modeled roller outside diameter. Check for omitted tread, sleeves and compression. |
| `cad-teeth` | count | count | Gear or pulley tooth count. Check the method for a nominal label or geometric count. |
| `cad-reduction` | motor rev/output rev | motor rev/output rev | Modeled motor turns per output turn. Check the named shafts and assumed coupling. Loaded speed needs a separate measurement. |
| `cad-pitch` | mm | mm | Nominal tooth pitch from the indicated product label. |
| `cad-gap` | mm | mm | Projected gap between modeled envelopes in the stated pose. Check covers and compression. |
| `roller-diameter` | m | m, ft, in, cm, mm | Diameter of a contact roller. |
| `roller-reduction` | motor rev/roller rev | motor rev/roller rev | Motor revolutions per contact roller revolution. |
| `lift-height-command` | m | m, ft, in, cm, mm | Requested lift position relative to the specified zero. Check the encoder and stage before comparing presets. |
| `drive-duty-command` | % | % | Drive motor duty request magnitude during a named maneuver. Verify mode and direction. |
| `output-duty-command` | % | % | Non-roller actuator duty request magnitude during a named action. Verify mode and direction. |
| `joint-angle-command` | deg | deg, degrees | Requested joint angle. Verify zero, offset and mode before comparing. This is independent of projectile exit angle. |
| `shooter-rpm-command` | rpm | rpm, RPM | Requested shooter speed. Check shaft, mode and calibration revision. Reachability needs a loaded test. |
| `roller-duty-command` | % | % | Magnitude of a roller motor percent output request. |
| `roller-voltage-command` | V | V | Magnitude of a roller motor voltage request. |
| `roller-motor-rpm-command` | rpm | rpm | Motor shaft speed request for a roller drive. |
| `roller-rpm-command` | rpm | rpm | Commanded roller shaft speed magnitude. |
| `roller-speed-command` | m/s | m/s, ft/s | Requested surface speed at the roller. Check effective diameter and compression. |
| `roller-spec-rpm` | rpm | rpm | Specified roller shaft speed, including conversions from nominal surface speed. |
| `roller-speed` | m/s | m/s, ft/s | Reported surface speed at the roller. Slip can change piece speed. |
| `roller-free-rpm` | rpm | rpm | Ideal unloaded roller rpm from motor free speed and reduction. |
| `roller-free-speed` | m/s | m/s, ft/s | Ideal unloaded roller surface speed from motor free speed, reduction and diameter. |
| `roller-angular-speed` | rad/s | rad/s | Sample median encoder angular speed for a stated roller subsystem and window. Check shaft reference and gearing before comparing. |
| `intake-peak-torque-current` | A | A | Largest positive intake motor torque current sample (A) in a stated window. Sampling rate and window affect the peak. Excludes supply current. |

#### Shooting and sensing

| Metric IDs | Query | Source | Reference and interpretation |
|---|---|---|---|
| `shooter-speed`, `shooter-speed-min`, `shooter-speed-max` | rpm | rpm | Shooter rotational speed range. Check wheel versus motor shaft and whether these are calibration targets. |
| `shooter-speed-spec` | rpm | rpm | Shooter wheel rotational speed in a design specification. Loaded speed may differ. |
| `shot-rate`, `shot-rate-min`, `shot-rate-max` | pieces/s | balls/s, pieces/s | Number of pieces launched per unit time. |
| `vision-rate`, `vision-rate-min`, `vision-rate-max` | fps | fps | Reported imaging or processing rate in frames per second. |

#### Timing across functions

| Metric IDs | Query | Source | Reference and interpretation |
|---|---|---|---|
| `deploy-time` | s | s, ms | Time to deploy a mechanism to the stated position. |
| `extension-time` | s | s, ms | Reported stroke time or upper bound. Use lift search to require travel too. |
| `localization-error` | m | m, ft, in, cm, mm | Reported position error or accuracy allowance. Match pose, reference and error statistic. |
| `ekf-prediction-cutoff` | s | s, ms | Elapsed time at which the extended Kalman filter skips prediction. Check whether correction still runs. |
| `current-update-rate` | Hz | Hz | Requested motor current signal update rate. A trace is needed to verify sample timing and gaps. |
| `simulated-launch-angle` | deg | deg, degrees | Optimal ball launch angle in one simulated shot. Check model inputs before comparing with field data. |
| `simulated-launch-speed` | m/s | m/s, ft/s | Optimal ball launch speed in one simulated shot. Check model inputs before comparing with field data. |
| `simulated-flight-time` | s | s, ms | Ball flight time at the optimum in one simulated shot. Check model inputs before comparing with field data. |
| `simulated-speed-margin` | m/s | m/s, ft/s | Speed margin in either direction at the optimal launch angle in one simulated shot. Check model inputs before comparing with field data. |
| `simulated-angle-decrease` | deg | deg, degrees | Permitted decrease in launch angle at the optimal speed in one simulated shot. Check model inputs before comparing with field data. |
| `simulated-angle-increase` | deg | deg, degrees | Permitted increase in launch angle at the optimal speed in one simulated shot. Check model inputs before comparing with field data. |
| `shot-simulation-step` | s | s, ms | Time increment for offline trajectory integration. Wall-clock computation and ball flight times are separate quantities. |
| `shot-window-energy` | kJ | kJ, J | Motor energy summed across the logged shooting windows. Compare counts, durations and channels. |
| `shot-flywheel-share` | % | % | Flywheel share of the combined flywheel, feeder and hopper motor energy during shooting windows. |
| `shot-feeder-share` | % | % | Feeder share of the combined flywheel, feeder and hopper motor energy during shooting windows. |
| `shot-hopper-share` | % | % | Hopper share of the combined flywheel, feeder and hopper motor energy during shooting windows. |
| `shuttling-energy-increase` | % | % | Increase in mean motor energy per shuttling window relative to scoring. Window length and ball count can differ. |
| `log-heading-tolerance` | deg | deg, degrees, rad | Heading error threshold used to time alignment in a recorded log. Actual latency remains unknown. |
| `log-shoot-window-cutoff` | s | s, ms | Shortest completed shooting window retained for log analysis. Check how the script handles an unfinished window. |
| `camera-startup-wait` | s | s, ms | Programmed delay before camera discovery. Time to first frame and streaming latency require measurements. |
| `shooter-tolerance` | rpm | rpm, RPM | Allowed shooter speed error for a ready check. Match shaft and operating state. |
| `feed-delay` | s | s, ms | Programmed wait in a feed sequence. Match trigger and stage before comparing. |
| `joint-tolerance` | deg | deg, degrees | Allowed angular position error in a joint controller. Check reference axis and state. |
| `joint-error-limit` | deg | deg, degrees | Reported upper edge of joint position error. Match test pose, load and sample scope. |
| `climb-success` | % | % | Climb success reported by the team. Check event, attempts and scoring definition. |
| `cycle-time-saved` | s | s, ms | Estimated time saved per cycle. Check the previous mechanism and cycle endpoints. |
| `auto-time-saved` | s | s, ms | Reported autonomous time saved after a change. Check route, setup and comparison run. |
| `brownouts-per-match-limit` | events/match | events/match | Reported lower bound on brownouts per match. Check event and battery population. |
| `motor-rpm-limit` | rpm | rpm, RPM | Motor controller velocity limit in RPM. Verify feedback source, scaling and overrides. |
| `current-trigger` | A | A | Motor current level for a detector. Check current channel, comparison direction and dwell. |
| `sensor-debounce` | s | s, ms | Debounce duration for a sensor condition. Actual response also depends on sampling and scheduling. |
| `filter-reset-count` | updates | updates | Count threshold for resetting a filter. Check comparison direction, consecutiveness and startup allowance. |
| `possession-clear-delay` | s | s, ms | Sustained sensor condition required to clear possession. Verify reset logic and sample period. |
| `vision-speed-limit` | m/s | m/s, ft/s, in/s | Robot translation speed cutoff for accepting vision updates. Check frame and startup exceptions. |
| `pickups-per-match` | pieces/match | pieces/match | Reported average pieces picked up per match. Check sample and repeat handling. This does not establish throughput. |
| `playback-turn-time` | s | s, ms | Playback time from the first visible chassis rotation to the stated orientation landmark. Check camera motion, retiming and turn arc. |
| `retraction-force` | N | N, lbf | Specified actuator retraction force. Verify pressure and number of cylinders. Hook load depends on linkage geometry. |
| `alignment-tolerance` | m | m, ft, in, cm, mm | Controller position tolerance. Match the axis or radial distance, frame and stage. Actual error requires measurement. |
| `heading-tolerance` | deg | deg, degrees, rad | Chassis heading tolerance setting. Check the sign convention and other release conditions. Actual yaw error is unknown. |
| `alignment-dwell` | s | s, ms | Required time in the alignment window. Check which axes and mechanisms restart the timer. Approach time is excluded. |
| `turret-tolerance` | deg | deg, degrees, rad | Turret controller tolerance around its setpoint. Check encoder units and compensation. Target tracking error requires a separate test. |
| `track-switch-delay` | s | s, ms | Minimum interval for changing selected targets. Check the operator input or tracker mode. |
| `path-step-period` | s | s, ms | Time step in the path configuration. Check resampling and scheduler rate before comparing. |
| `zeroing-window-half-angle` | deg | deg, degrees, rad | Half width of the accepted angle window during homing. Operating accuracy requires a separate test. |
| `vision-range-limit` | m | m, ft, in, cm, mm | Configured range cutoff for a vision observation. Detection range depends on scene and optics. |
| `vision-ambiguity-limit` | ratio | ratio | Configured ambiguity cutoff for a pose solution. Match the ambiguity definition. |
| `vision-capture-offset` | s | s, ms | Time offset used to timestamp camera observations. Verify the clock, sign and included processing stages. |
| `track-association-limit` | m | m, ft, in, cm, mm | Distance cutoff for assigning an observation to a track. Match coordinate frames. |
| `track-smoothing-window` | s | s, ms | Observation history interval used to smooth a track. Actual lag depends on the filter. |
| `color-ratio-threshold` | ratio | ratio | Configured color classification ratio. Check the signal channels and comparison direction. |
| `color-pwm-threshold` | % | % | PWM duty cycle threshold for classifying color. Check sensor calibration and channel. |
| `shot-lead-time` | s | s, ms | Prediction horizon used for aiming. Check when the interval starts and what motion it includes. |
| `first-shot-offset` | rpm | rpm, RPM | Speed adjustment for the first shot. Check sign and shaft reference. |
| `battery-screen-threshold` | V | V | Voltage threshold for a battery check. Match the applied load and test duration. |
| `vision-calibration-near` | m | m, ft, in, cm, mm | Near endpoint of the vision calibration. Check camera pose and reference point. |
| `vision-calibration-far` | m | m, ft, in, cm, mm | Far endpoint of the vision calibration. Check camera pose and reference point. |
| `tilt-tolerance` | deg | deg, degrees, rad | Tilt angle setting for a control decision. Check axis and reference attitude. |
| `pose-agreement-tolerance` | m | m, ft, in, cm, mm | Allowed position difference between pose solutions. Agreement alone cannot establish accuracy. |
| `pose-agreement-count` | updates | updates | Required count of agreeing updates. Check continuity and sampling interval. |
| `aim-deadband` | % | % | Aim control deadband. Match the input scale and signal. |
| `path-abort-distance` | m | m, ft, in, cm, mm | Distance threshold for aborting a path. Match the reference and direction of comparison. |
| `vision-yaw-rate-limit` | deg/s | deg/s, rad/s | Robot yaw rate cutoff for accepting vision. Check signed versus absolute rate. |
| `vision-offset-tolerance` | deg | deg, degrees, rad | Controller tolerance on camera target offset. Check the image axis and camera mounting. |
| `path-planning-time-saved` | s | s, ms | Team estimate of planning time saved per path. Check cache state. Driving time is separate. |
| `pickup-position-allowance` | m | m, ft, in, cm, mm | Reported position error a pickup could tolerate. This describes the task, not achieved accuracy. |
| `approach-time-saved`, `approach-time-saved-min`, `approach-time-saved-max` | s | s, ms | Team-reported approach time improvement. Match landmarks, path variant and baseline. Other changes may contribute. |
| `scoring-success` | % | % | Team-reported successful scores per hundred attempts. Match levels, events and denominator. Includes the full scoring system. |
| `sensor-loop-period` | s | s, ms | Time between sensor processing iterations. Response latency requires a separate test. |
| `vacuum-ready-time` | s | s, ms | From sensor trigger to sufficient vacuum for transport. |
| `hopper-capacity` | pieces | pieces, balls, fuel | Stored pieces. Check the configuration and whether the feed path counts. |
| `odometry-rate` | Hz | Hz | Reported odometry update rate. Check configured versus achieved rate. |
| `loop-runtime` | s | s, ms | Execution time for one control loop, excluding idle time. |
| `feed-rate` | pieces/s | pieces/s, balls/s | Reported feed throughput. Scoring rate can differ. |
| `feed-time` | s | s, ms | Reported transit time. Match the load and path. |
| `piece-speed` | m/s | m/s, ft/s | Game piece speed at the specified location. |
| `playback-feed-time` | s | s, ms | Playback seconds between two landmarks on an internal feed path. Track the same part of one piece. |
| `rotation-time` | s | s, ms | Time to rotate through the stated arc. |
| `climb-time`, `climb-time-min`, `climb-time-max` | s | s, ms | Reported duration of the climb. |
| `spinup-time` | s | s, ms | Time to accelerate a wheel to the stated operating speed. |
| `trigger-delay` | s | s, ms | Delay from a trigger to the stated response. |
| `position-95-time` | s | s, ms | Delay from a position command to the first sensor reading crossing 95% of the change from the initial position toward the goal. |
| `prespin-95-time` | s | s, ms | From the pre-spin goal change to the first paired wheel readings at or above 95% of their respective goals. Not a settled-speed test. |
| `playback-climb-time` | s | s, ms | Playback seconds from first visible chassis rise to the stated climb landmark in one continuous shot. Check the endpoint, camera motion and editing speed. |
| `playback-retract-time` | s | s, ms | Playback seconds from first visible retraction to the stated stowed position in one continuous shot. Match load, direction and landmarks. |
| `playback-deploy-time` | s | s, ms | Playback seconds from first visible mechanism motion to the stated deployed position in one continuous shot. Check load, camera motion and editing speed. |
| `playback-lift-time` | s | s, ms | Playback seconds from first visible loaded lift motion to the next stop or placement in one shot. Match payload, direction and stroke endpoints. |
| `playback-release-time` | s | s, ms | Playback seconds from first visible piece motion relative to its holder to visible separation in one shot. Excludes approach, tool positioning and flight. |
| `playback-descent-time` | s | s, ms | Playback seconds from first visible forward pitch off a platform to chassis leveling in one shot. Match platform height and landmarks. |
| `playback-ascent-time` | s | s, ms | Playback seconds from first visible upward pitch against an obstacle to the stated crest landmark in one shot. Match obstacle and approach. Excludes descent. |
| `playback-crossing-time` | s | s, ms | Playback seconds from first visible chassis pitch on an obstacle through return to level beyond it in one shot. Match obstacle and direction. |
| `playback-line-time` | s | s, ms | Playback seconds between leading and trailing bumper edges passing the same fixed line in one straight run. Match headings, line and bumper dimensions. |
| `playback-clearance-time` | s | s, ms | Playback seconds from first visible chassis withdrawal at a scoring interface to stated separation in one shot. Match separation landmarks. |
| `playback-shot-group-gap` | s | s, ms | Playback seconds between successive visible groups crossing one landmark. Side-by-side balls count together. Group size and individual throughput remain unknown. |
| `playback-shot-gap` | s | s, ms | Playback seconds between successive visible projectiles at a common landmark. Editing or slow motion can change this interval. |
| `playback-transfer-time` | s | s, ms | Playback seconds from first visible mechanism contact to full capture or release of one piece in a continuous shot. Compare like directions and endpoint landmarks only. |

**How to reproduce an estimate.** Divide motor free rpm by motor turns per output turn. Multiply output rpm by six for deg/s or by travel per turn in metres and divide by 60 for m/s. For a circular contact surface use π × effective diameter. For a toothed belt use tooth count × pitch. Parallel motors do not multiply speed. For example, Team 341's 2025 elevator gives 6000 ÷ 3 = 2000 spool rpm. At 1.5 in nominal diameter that gives 3.99 m/s at the cable. Check the [recipe](examples/measure/newer/2025-341-elevator-spool.json) for the motor reference.

Motor variant, commutation mode, supply voltage, current limiting, drag, load, wheel compression, slip and cable buildup can change the result. A published reference mode such as trapezoidal commutation does not establish the mode used at an event. Check the source before combining stages or comparing outputs. Duty and voltage are request magnitudes. Check sign, overrides and control mode. See [measurement methods](docs/measurements.md), [2017–23 coverage](docs/performance-earlier.md) and [2024–26 coverage](docs/performance-newer.md).

### Lift and launch requirements

Lift searches positioning mechanisms with tagged values or guided, continuous or cascade elevators. Set `--travel-m` and optionally `--time-s`. Use `--travel-tol-m` and `--time-tol-s` for absolute margins. Travel divided by time gives the requested mean speed. A free-speed estimate alone cannot establish time under load.

| Metric IDs | Query | Source | Reference and interpretation |
|---|---|---|---|
| `lift-travel` | m | m, ft, in, cm, mm | Reported lift stroke or extension. Check the stage, load and design revision. |

Launch searches delivery mechanisms with tagged values or flywheel launcher or adjustable hood designs, plus positioning mechanisms with shot distance. Set `--range-m`, optionally `--speed-m-s` and `--angle-deg LOW HIGH`. Use `--range-tol-m` and `--speed-tol-m-s` for absolute margins. Release angle is positive upward. Confirm that reported distance, angle and speed refer to the same trial.

| Metric IDs | Query | Source | Reference and interpretation |
|---|---|---|---|
| `shot-distance`, `shot-distance-min`, `shot-distance-max` | m | m, ft, in, cm, mm | Reported horizontal shot distance. Check the reference points, variant and trial. |
| `launch-angle`, `launch-angle-min`, `launch-angle-max` | deg | deg, degrees | Reported game piece angle above horizontal at release. Excludes hood travel. |
| `launch-speed` | m/s | m/s, ft/s | Reported game piece speed at release. Excludes wheel and chassis speeds. |

For an ideal trajectory supply both `--release-m` and `--height-m` on a common datum. Optional `--entry-deg LOW HIGH` is positive downward at the target and `--max-speed-m-s` caps the model. The comparison speed target does not cap it. The model assumes stationary point release, gravity of 9.80665 m/s² and a default angle window of 0–89.9°. It omits drag, spin, obstacles and clearance. Heights, entry and cap constrain the model only.

### Presence filters without motion tolerances

Use `find --metric` for these fields. Read the original units on the cited fact. The units shown are those currently recorded.

| ID | Recorded units | Meaning |
|---|---|---|
| `pickup-rotation` | deg | Approximate maximum chassis rotation needed to collect a piece. |
| `plate-thickness` | in | Thickness of a reinforcement plate. |
| `robot-weight` | kg, lb | Whole robot weight. Check whether the battery, bumpers and ballast were included. |
| `gear-ratio` | :1 | Reported transmission ratio. Check which stage, direction and revision it describes. |

## Inventory private study materials

Run `python tools/artifacts.py` to build an offline inventory of every robot's citations, assets and image previews. Use `python tools/artifacts.py --find 2022-67/double-intake` to look up supporting sources by example ID. The manifest and any imported files stay under the ignored `local/phase5/library/` directory. Treat the output as private. The public build does not need this directory.

See [the private inventory guide](docs/artifacts.md) to import downloads, check file versions and record access failures.

Robots belong to the teams that built them. Pictures load from their original public hosts, with source links on each robot page. This project is independent of FIRST. To have something changed or removed, open an issue.

Fonts in `site/fonts` are Anybody, Hanken Grotesk, JetBrains Mono and Sofia Sans Extra Condensed, under the SIL Open Font License 1.1 (`site/fonts/OFL.txt`).

The code and text in this repository are under the MIT License (see `LICENSE`). It does not cover the robots, or the pictures, CAD, code and documents that teams published and this site links to.
