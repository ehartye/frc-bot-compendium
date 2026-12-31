# Engineering workbench

Start with the [browser walkthrough](../README.md#engineering-workbench). The public site and local build run the same static modules. No calculation server, account or installation is needed to use the published page. The workbench downloads one public catalog. Following a source link leaves the workbench.

## Projects and files

Choose **Projects → Create project** after naming a project and choosing its mechanism. The workbench supplies editable starting values, including illustrative motor profiles. Review these assumptions before trusting a calculation. To keep an existing setup under a new name, type the name and select **Save current as**. The mechanism selector applies only to creation.

- **Save project** updates the named copy in browser storage. Save after applying changes and before reloading. Open **Projects** and select a saved name to resume. Saving refuses to overwrite a different copy saved by another tab. Use another name to keep both.
- **Projects → Download project** saves a private `workbench-project/v1` JSON file with the project name, applied study, current robot layout and saved decision revisions. Apply Design edits, record notebook runs and save revisions first. Unsubmitted form drafts are excluded. **Load file** accepts backups up to 12 MiB. Save the loaded project to add it to this browser.
- Browser storage belongs to this origin and browser profile. Anyone sharing that profile can open saved projects. Clearing site data removes them. If storage is unavailable, download a file before leaving. Deleting a named save leaves downloaded files alone.
- **Projects → Browse samples** returns to the sample picker, lesson and example searches. Personal projects hide these controls. **Export study** still creates a standalone mechanism study. **Load file** also accepts studies, requests, reports, robots and engineering records up to 4 MiB each. To combine mechanisms, check **Keep this robot layout** before loading a mechanism study.
- **Define** holds engineering requirements. **Research** starts each numeric task search at its Define value. Edit a target to explore a different value without changing the design. Clear it to follow Define again. A blank ± uses 10% of the absolute target or 0.01, whichever is larger. **Use task values and auto tolerances** resets the search ranges. Metric searches use their own measurements. **Design** holds the motor cap and hardware choices. Its combination preview updates before **Apply and compare**.
- A full study stores search-only overrides in `filters.targets`. Existing studies without overrides follow Define. Tolerances remain in `scenario.tolerances`. Pinned comparisons use the engineering task. With overrides or combined CAD axes, **Projects → Export for Agent FRC** preserves the engineering task and drops search-only overrides and secondary CAD axes. The full study retains them.

## Explore and compare

### Read the evidence for a number

In **Research**, choose a metric under **Compare by**. **Mechanism grade** describes the support for the whole mechanism. **Source** tells you who supplied a fact. **Value evidence** tells you what a particular number can support.

| Value evidence | What to check |
| --- | --- |
| **Observed** | A video interval or robot log shows an event. Check playback speed, camera angle, sample spacing and timing landmarks. One crossing of 95% can precede settling. |
| **Reported result** | A team describes an outcome. Look for the load, trial count, start and end conditions and unsuccessful attempts. |
| **Command or setting** | A setpoint, limit, calibration or software rule describes what the controller requests or assumes. Look for feedback showing what happened. |
| **Estimate** | A calculation, simulation, CAD measurement or stated estimate depends on assumptions. A free speed can fall under load. |
| **Unverified** | A specification or unclear source leaves the performance question open. Use the citation to plan a check. |

Try **Arm response** with **Observed**. Open the source and ask what happened between samples. Then try **Elevator base** with **Estimate**. Its three spans describe one CAD pose. They cannot show how quickly the loaded elevator rose.

For a mixed example, search **Drive speed** at 4.8 m/s with zero tolerance and include all grades. Team 341 in 2025 gave a test speed at 10.9 V and a separate maximum of 19.4 ft/s. **Reported result** keeps the test speed. Switch to **Unverified** to inspect the maximum. The test comment leaves load and method open.

**All values** is the default. The filter applies to each requested metric before ranking. With a specific origin, every requested metric needs a qualifying value. Without an origin, a missing companion can leave a partial match. Pins keep their context in **Compare**.

**Export study** and **Export for Agent FRC** keep `filters.evidence`. **Save fit JSON** and both study exports bind the origin and selected metrics to [the fit request](fit/README.md#filter-value-evidence) as `evidence` and `evidence_metrics`. A primary-axis copy binds only that axis. Fit compares Define requirements, so Research targets, source filters and pins stay separate. When opening a fit request alone, check **Design evidence** under Research. Clear it explicitly to change scope. Changing the origin or required metrics after selection requires a new conceptual review.

### Inspect a historical layout

Choose an intake project and open **Research**. Set **Compare by** to **Task similarity**, enable **E** under **Evidence filters → Mechanism grade**, then expand **Grade E · Layout references**. For example, filter by the 2017 gear to inspect how a robot holds one. The visible holder may tell you where a gear fits even if no source shows the pickup. Select the robot name for the complete evidence or follow its source link.

These references respect year, type and piece filters. They appear separately from scores and disappear in metric searches. The intake view can include guides, storage and transfer paths. Drive can include chassis packaging. These extra layouts supply no comparable task fields and cannot supply hardware values. A mechanism with a documented task can also appear in the usual comparison when it has a matching field. The default still selects grades A–C.

Hover over a field, tab to it or tap it for a short explanation. Press Escape to dismiss the tip. For example, turret **Acquisition time** includes the delay before motion and the time to turn. A 0.1 s delay and a 0.4 s turn take 0.5 s. Check settling time separately.

**Define** loads sample projects. **Help** groups archive searches, file instructions and Agent FRC compatibility. The project summary above the section menu shows the mechanism, limits, pins and scope warnings. **Compare** shows how many hardware combinations meet the modeled limits. Only the menu stays in view as you scroll.

**Arm response** looks for a 95% move time of 0.30 ± 0.03 s. **Elevator base** compares three spans of one component in the same CAD pose (355.6 × 990.6 × 50.8 mm, ±1 mm per axis). Both open **Find evidence**. Try pinning a result, switching searches and checking **Compare**. A search preserves the model and filters, so a cutoff or grade can hide an example.

Each family button loads the corresponding [example request](fit/). Export before switching or resetting. The default cutoff of 2026 excludes 2026 itself. Clear the cutoff to include every season. Choose evidence grades explicitly to include D or E. The grade describes the mechanism's documented operation. Each number still needs its own source and interpretation.

- **Task similarity** compares one handled piece at a time. Enter categories such as shape and material, dimensions in mm, mass in kg and motion targets. Open **More task fields** for fields outside the preset. Categories match exactly ignoring case. Require a shared category or one numeric value inside tolerance. A missing field scores zero. Ranges earn half credit. See [ranking and evidence caveats](fit/README.md). **Source** requires at least one comparable field from that source.
- **Metric search** spans families. Select a [metric](../README.md#search-dimensions-and-units), enter a target and an absolute tolerance in the displayed unit. Starting numbers illustrate available records. Change them to your requirement. **Source** restricts observations. Design type and game piece filter records. No results can mean no usable readings under those filters. Launch speed, for example, can be unknown even with cited range evidence.
- **Joint requirements** use optional companion fields for launch distance, angle and speed or lift travel and time. Blank companions are ignored. A target of 50° ±5° represents 45–55°. Review near, partial, outside and context-only results. Each metric uses its nearest observation. An isolated bound only supports endpoint comparison. Overlapping a documented interval cannot verify interior performance. A missing companion can leave a partial lead. Joint rows need a value for at least one criterion. They may combine separate trials, so check the revision and conditions. For explicit trajectory constraints such as release height and a speed cap, see the [motion CLI](motion.md).
- **Compare** keeps up to three pins while filters change. Compare targets, selected-case calculations and cited readings with units and signed differences. Use **Adopt** to set a task target from a single known value. On drive and intake examples, **Try** applies a compatible wheel or roller diameter divided by two, or a motor-to-output ratio. A sweep edit changes all cases that share that input. Multiple candidate readings, isolated bounds and other shaft types are excluded from this action. Verify whether an effective calibration diameter represents the physical part.
- **Prototype** the limiting case. Check repeatability, current limits, voltage, load, timing and required clearance. First-order predictions do not prove safety, performance, legality or suitability for competition.

## Learn how it works

Open **Learn how it works** (**Learn** on a phone). You can work through the Shooter example without loading a new family or changing your private study.

1. **Predict** how removing 40° might affect the number of passing designs. A 0.3 kg piece must travel 4 m across and 2 m up into a top opening.
2. **Experiment** by unchecking 40°. Check the live product and run the experiment.
3. **Observe** the passing and rejected cases. Expand a failed check to compare the wheel's energy in joules or speed in radians per second against the requirement. A case can fail several checks.
4. **Explain** what happens at the opening. Trace each angle and use the distance slider to inspect the last metre. Try an explanation and use the feedback to revise it.
5. **Explore** a different mix. Try to keep the number of cases fixed while changing the pass count. **Open Design** and **Open Compare** start a fresh Shooter example in a new tab with just the angles you chose. Your original tab keeps its study, pins and pending edits. **Start over** restarts only the lesson.

### Check your explanation after the experiment

Each of three angles gets the same 64 hardware setups. Removing 40° cuts the search from 192 to 128. All 52 passes remain. Distinct rejects fall from 140 to 76. At 40° the piece is still rising at the target. That accounts for all 64 descending-entry failures. At 55° and 65° it arrives falling. Drag, spin, opening clearance and repeatability still need a loaded trial.

## Design inputs

**Research a design question** (**Research guide** on a phone) starts with a limit in Define and a search in Research. Pin relevant examples and check the original source, year, units and test conditions. In Design, substitute dimensions and motors you can obtain. Try only one change at first. Each yellow square represents one combination. **Apply and compare** runs the new search.

- Check a value to include it. Edit the number, use **+ Add** or remove it with **×**. Hover over or focus a field for units and effects. Open **How does this add up?** to trace the product. Keep at least one distinct value checked in each group.
- Enter each motor’s free speed and stall torque together at one voltage. Two types and a motor cap of two yield four possibilities, one or two of each type. The search keeps motors of the same type together.
- **Paste from spreadsheet** accepts a row, column or comma-separated values. Use two columns per motor, rpm first and N·m second, or paste `6000/3, 5000/4`. Choose **Replace choices** to replace just that group in the draft. **Clear paste** leaves choices alone.
- Four shooter angles give 256 cases. A fifth gives 320. Uncheck one to return to the limit. Fix any highlighted group or use **Undo edits** to restore the applied inputs. Apply or undo before changing other settings or exporting. Applying drops unchecked choices and clears any prototype selection and trial notes. Export the original study before editing to keep it.
- Compare one rejection with an eligible case. Explain your choice and plan a test with a numeric threshold. Export the study privately with a four-digit **Before year** for Agent FRC. It repeats the search with the configured provider. Keep its conceptual report for preliminary review.

## Review a decision

Open **Compare**. Shortlist up to three proposed cases. Their input differences, screen, estimates, margins and motor counts appear together above the cards. Review historical pins separately as evidence. **First rejection** opens the failed case. **Check rejection** starts from a specific card. Use **Return** to go back. **Compare motors** adds the nearest other motor count with all other inputs fixed. Remove a case first if the list is full.

For a synthetic Shooter exercise set Before year to 2026 and keep the 4 m range, 2 m rise and 0.3 kg mass. Assume 12 V. Add ratio 2 after 1 and 3, uncheck 40° and uncheck transfer 0.85. Apply to get 44 passes in 96 cases. Compare motors for Case 50. The second motor in Case 74 gains 11.547 ms of recovery margin using unrounded estimates. Decide whether that is worth the space. Specify a loaded trial and a reason to reconsider.

Changing the cutoff, grades, task or hardware can clear the choice, rationale, plan, trial notes, risks and shortlist. Review the impact before applying. **Cancel** returns to the applied study. **Export then apply** downloads that study before changing it. Import the file to recover it. Recorded observations keep their original conditions. Pins excluded by grade or cutoff are context only. The shortlist travels privately by full inputs. Copy link omits it and any conceptual revision.

Before browser-first or agent-first exchange, run `node scripts/design-fit.mjs capabilities` in the trusted plugin. Use [Agent FRC 0.216.0 or later](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#decision-handoff) with guided-project/v1, concept-revision, shortlist, template and recover. Filtered studies require `value-evidence` from 0.228.0 or newer. Check plugin.json if unavailable. Version 0.205.0 lacks guided exchange and 0.215.0 lacks revision binding. Keep the exact conceptual report, generate `template selected.json`, revise both scalar and grid, and import the tuned preliminary study with selected.json. A different scope requires a fresh concept. For legacy files verify both decisions manually before `recover tuned.json selected.json`.

## Guided hardware search

1. **Define** the requested task and numeric limit. Search tolerances only affect archive similarity. The diagram shows the leading case or the student’s choice, with separate axis scales for flight and a schematic speed ratio for other mechanisms. Load another family to try a different worked problem.
2. **Research** the task under the correct year and grades. Pin up to three leads. Search targets remain independent of the design. Compare and Decide also use the closest task leads within the study year, grade and result limit, independent of exploratory filters. Where available, inspect the nearest cited shot angle, wheel or roller diameter or lift travel among those leads. Check bounds, revisions, conditions and missing facts.
3. **Design** the search. Pair each motor’s unloaded rpm with its stall torque in N·m. All default profiles are synthetic. Supply one to four pairs and a cap of one to eight identical motors. The search multiplies every count through the cap by every profile and every value list, up to 256 cases. Edit the illustrated ranges and rerun. Compare equal loads and rerun adverse friction, transfer or inertia assumptions separately. A favorable assumption can improve a ranking without improving hardware.
4. **Compare** margins and scores using the trade policy below. The shooter varies launch angle, wheel radius, inertia, transfer, gearing, count and motor profile. At 4 m range and 2 m rise, the 40° options arrive before the apex. Require descending entry, wheel speed and energy headroom, clearance when specified, and recovery within both the feed interval and the 0.33 s limit. Of 192 cases, 52 clear these screens. A pass only covers modeled checks. Arm travel remains conditional. Rejections never earn points. Select a prototype with your reason to apply its scalar inputs to the model.
5. **Test** the loaded prototype against the indicated limit. Record your plan and measured evidence. Historical calibration remains separate. **Decide** shows the selection, rationale, evidence and risks. Changing the task, scope, model or applied search clears the choice and trial evidence. Plans and risk notes remain for review.
6. **Export study** privately before resetting or changing search modes. Optional `project` in `workbench/v1` uses `guided-project/v1` with `axes`, paired `profiles`, `maxMotors`, `limit`, `weight`, optional `choice.reason` and optional `plan`, `evidence`, `risk` notes. Notes and reason allow 1–360 characters each. Rankings regenerate locally. **Copy link** omits project, candidate and decision, but exposes the active model, task, filters and pins. **Save fit JSON** omits the guided search. Agent FRC 0.208.0 adds [suggestion, review and refinement](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#guided-hardware-search). Keep the original conceptual report for preliminary import.

## Mechanism trade studies

The sticky section links show the active design and any separate archive search target. In **Design**, expand **Adjust a model** to return to the sliders. Open **?** beside a slider by touch or keyboard for units and effects. The page header holds file controls. Narrow screens show one pin at a time. Use **Compare with** to switch pins.

1. Pick a case under **Adjust a model**. Export first because generating a gearing trade replaces the guided project and its notes. **Trade study** takes its geometry, motor type, efficiency and load as fixed. Check the gear ratios and whole motor counts to try. Edit or add values with the same [Design inputs](#design-inputs) controls. **Generate alternatives** replaces the model sweep with their Cartesian product, limited to 2–64 combinations. The starting lists illustrate a range around your case. Check availability and packaging independently.
2. Enter a positive performance limit. Require a minimum surface-to-approach speed ratio for intake, horizontal speed in °/s for arm or unloaded speed in m/s for drive. Set maximum seconds for shooter recovery, elevator or climber lift, or turret acquisition. Margin is predicted minus minimum or maximum minus predicted. A negative margin fails. The model also checks its own gaps. Arm travel stays an explicit unknown even when horizontal speed passes. A missing metric never earns points.
3. Inspect every rejection. The default shooter case at 55° produces nine options. Three 4∶1 options cannot reach the required wheel speed. At 2∶1 two motors recover in about 13.3 ms and three in 8.9 ms. Decide if a 4.4 ms saving warrants another motor. A Pareto option has no eligible competitor that improves either performance or motor count without worsening the other. Equal points can coexist.
4. Give performance 0–100 points and the remainder to fewer motors. Both criteria scale linearly from worst (0) to best (1) across eligible options. A constant criterion earns 1 for each. The grid therefore affects scores. Motor count only approximates build complexity. Try 0 and 100 and inspect ties. Neither rankings nor historical evidence select hardware.
5. Open a case, record a reason and select it for a prototype. The model and comparison move to that case. Verify the threshold in a matched trial with independent instruments. Check current, heat, mass, structure, rules and packaging separately. Changing the model, task, scope or trade settings clears the decision. **Undo edits** discards pending trade form changes.

**Export study** adds optional `trade` with schema `trade-study/v1`, `weight`, `limit` and optional `choice` carrying `motors`, `reduction` and `reason`. The model holds the full grid. **Copy link** keeps trade settings and the displayed case but omits the decision and candidate. **Save fit JSON** keeps the sweep without the trade criteria. Earlier studies without trades remain readable.

Agent FRC 0.206.0 adds [review and refinement](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#mechanism-trade-studies). Use the handoff below and inspect `comparison` for fresh results. The adapter recomputes with the configured provider. No provider leaves the choice unverified. A revised preliminary model carries `conceptTrade` as context. Explicitly supply trade settings again for a new grid. Both repositories implement the same versioned policy in `trade.mjs`. Run `node tools/test_trade.mjs` and replay a private browser export through both stages when changing it.

## Robustness and sensitivity

1. Open **Design → Robustness · stress-test hardware**. Enable **Run combined stresses**. Enter percent deviations from nominal, 0–50 per input. Zero holds a factor fixed. Keep at least one active. These are synthetic assumptions. Replace them with measured bounds and record their origin.
2. Choose **Apply and compare**. This clears the selection and free-text trial notes. Notebook observations remain as history. Compare the nominal leader with **Show largest reserve**. The nominal score and Pareto labels still describe the original trade. The reserve comparison uses the smallest signed performance margin among samples of each fully screened design. Larger is better.
3. Expand **Worst case and sensitivity**. A fragile design clears the nominal selection screen and fails at least one sample. Rejections take priority over unknown, conditional and screened cases. Within a status inspect the smallest margin, including unavailable results first. A positive margin can coexist with a clearance failure. Ranges include available values only. Arm travel remains conditional.
4. Inspect and select a prototype with a reason. In **Test**, reproduce the worst combination and vary the top factor separately. In **Decide**, record your trade, risks and repeated measurements. A sampled screen cannot establish reliability between points.

The worked shooter has 52 nominal passes among 192 designs and 44 clear all 144 conditions per design. Case 102 leads the nominal score with 0.28735 s of recovery margin left under stress. Case 152 retains 0.31156 s. Check the motor cost before choosing.

The grid crosses nominal and adverse losses with both ends and the center of each tolerance. Relative losses multiply. Supply drop reduces both free speed and stall torque. Efficiency loss reduces transmission efficiency. Speed command error reduces free speed. Wear reduces friction on drive, transfer on shooter and available torque elsewhere. Check drive push separately because friction has no effect on unloaded speed. Build tolerance varies intake gap, arm length, turret inertia or effective radius. Piece or carried load varies intake diameter or mass. Turret has no modeled piece. These proxies exclude dynamic battery, controller, thermal and material behavior.

Sensitivity ranks one factor at a time with others nominal. Failure status comes first, then largest absolute margin shift across its endpoints. The listed signed margin is for the adverse endpoint. Zero individual failures can hide a combined failure. Counts are deterministic, never probabilities.

**Export study** keeps `project.robustness` privately. **Copy link** omits the entire hardware search, including stress bounds. **Save fit JSON** keeps the nominal request. [Agent FRC 0.210.0](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#robustness-and-sensitivity) generates `robustness/v1` with `suggest`. Review `search.rows[].stress` after importing. In preliminary design provide the revised project and replacement model together to repeat the screen. A missing provider leaves the search unverified.

## Historical checks

**Check models** shows paired observations for the selected family. Roller angular speed and drive speed searches select their own family here. Before year, grades, source, piece and design type constrain the checks. The search result limit applies to ranked cards. A family without an eligible case shows its evidence gap.

Under **Help**, **Intake calibration** opens **Check models** and sets the roller angular speed band to 175 ± 5 rad/s and clears companion bands. It preserves the model, pins and other filters. Use **Try ±2.5** to halve the margin or **Edit target** to enter a new band. The matching search card links back to the historical check. Open **Trial values and model inputs** to see which observations crossed the threshold. Saved studies retain the search inputs and recompute counts on load.

A fit uses earlier windows only. The bars compare later observations with raw and corrected predictions, or show uncorrected checks where no fit was possible. Search and model error answer different questions. See [the paired trials, rejection criteria and replay commands](calibration.md).

## CAD geometry

Choose **CAD x**, **CAD y** or **CAD z** under **Compare by**. Add optional axes to compare one selected part in one pose. The best matching group shares a file hash, member, locator and frame. The comparison never rotates the part to fit a target. A missing axis stays unknown. Clear **Before year** for all seasons and include D and E for design leads. Set **Source** to **Inference** to isolate calculated and inferred readings.

The X × Y × Z line summarizes the selected geometry when all three axes are known. Expand **CAD source and method** to check whether the number comes from a solid, visualization mesh or nominal label. Match the file hash and selection before [replaying a measurement](cad-geometry.md). A static pose cannot establish travel, collision clearance through a sweep, loaded dimensions or manufacturing tolerances.

Pin a compatible drive or intake. **Try** converts a single modeled drive wheel or contact roller diameter from millimeters to radius in meters by dividing by 2,000. Generic cylindrical features, bores and axis spans never supply a radius. Check the indicated shaft against the design before trying the value.

For combined axes, **Export study** and **Copy link** retain every tolerance. Agent FRC 0.203.0 can import one CAD axis per study. Set **Before year** and use **Projects → Export for Agent FRC** to save a separate `workbench-primary.json` with the primary axis, pins, scenario and model. The optional axis filters remain in your browser and full study.

## Exchange private JSON

Use **Projects → Load file** for a [design-fit/v1 request](../README.md#request-fields-for-design-fitv1), its report, a conceptual or preliminary Agent FRC report, or a saved `workbench/v1` file. The browser validates request fields, combinations and public pin IDs. It computes results from inputs and resolves sources from the local catalog. Imported links and calculations have no authority. Use files under 4 MiB. An incomplete or invalid edit leaves the last valid values active. Check the warning before exporting.

**Projects → Save fit JSON** writes only the request. In PowerShell, run `Get-Content -Raw design-fit.json | python -B tools/discovery.py fit --json` from the compendium root with the correct file path. **Export study** adds pins, public reference URLs, browser filters, the selected sweep index when changed, optional candidate identity and advisory calculations. **Copy link** uses the URL fragment for inputs, case, filters and pin IDs. Candidate identity, report bodies and citations are omitted. Anyone with the link can read the inputs. Browser history and clipboard managers can retain them.

### Agent FRC handoff

Run these commands from the [Agent FRC checkout](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md) with a trusted absolute path to this repository’s `tools/discovery.py` in `FRC_EXAMPLE_PROVIDER`. Substitute private paths for filenames. Set **Before year** to the active season. For a new browser study without a candidate, assign a name on import.

```sh
node scripts/design-fit.mjs import workbench.json roller-a > concept-report.json
node scripts/design-fit.mjs export concept-report.json > study.json
```

Alternatively start from the [conceptual plan and refinement](../README.md#compare-a-task-and-size-a-candidate). Import `study.json` in the browser, pin references, edit assumptions and export as `edited.json`. Use the same candidate in the refinement.

```sh
node scripts/design-fit.mjs import edited.json > reviewed.json
node scripts/design-fit.mjs preliminary reviewed.json refinement.json > sizing-report.json
node scripts/design-fit.mjs export sizing-report.json > sizing-study.json
```

Import `sizing-study.json`, tune only the model, and export as `tuned.json`. Keep the original concept report for the scope check.

```sh
node scripts/design-fit.mjs import tuned.json reviewed.json > revised-sizing.json
```

Changing a task, mechanism, tolerance or evidence scope requires a new conceptual review. Check `result` for fresh provider evidence. Browser-only filters and pinned leads travel under `workbench` and can differ from the returned matches. A missing provider leaves a gap. Preserve student judgment and record trial outcomes separately.

## Prototype notebook

1. Choose an eligible prototype in **Compare**. Enable stress bounds before choosing if you want to check the range. In **Test**, plan the fixture, load, supply, stop condition and repetitions. Match the displayed quantity and units. For example, driving under load does not measure unloaded wheel speed.
2. Give the session a conditions label, record a unique run ID and cite the source. Enter one measurement or open **Preparing encoder, motor and video data** for a synthetic CSV. Record a fresh independent trial after resetting. Never count samples in one recording as separate trials.
3. Use one isolated event or interval per file, up to 16 MiB. For CSV use distinct unquoted headers, equal row lengths and complete numeric columns in time order. For WPILOG 1.0 use uncompressed scalar double, float or int64 channels. The reader sorts by timestamp and separates restarted entries. Limit the recording to 500,000 numeric WPILOG samples or 500,000 CSV rows. Other log formats need conversion first.
4. Select the measured channel. Use the mean of a steady speed interval, a minimum or maximum for a matching endpoint, or last minus first across a timed event. For elapsed milliseconds use input unit ms and factor 0.001. For video use frame difference and multiply by seconds per frame. For motor rpm at steady unloaded drive speed multiply by wheel circumference in metres divided by 60 and the motor-to-wheel reduction. Retain the file, endpoints and conversion basis. Verify slip and timing independently. The browser does not extract video frames.
5. Compare actual minus predicted with zero and inspect each run against the limit and sampled range. A run can meet the limit but disagree with the model. Sample standard deviation describes repeatability under the same conditions. Mean absolute error ignores error direction. Check for unit errors, changes in load or voltage, and missing losses.
6. Use two or more **Fit offset** runs for a local estimate equal to the nominal prediction plus mean fit error. Freeze it and record fresh **Independent check** runs. Compare mean absolute errors on those checks alone. The software cannot prove independence or identify mislabeled recordings. Revisit the relevant physical input and run a new series for a changed setup. No adjustment changes ranking or establishes readiness.

**Export study** stores a private `prototype/v1` notebook with up to 24 series of 64 outcomes. It contains original scalar inputs, limit, optional bounds, conditions, source names, channels, conversions and reduced observations. Keep the raw recordings separately. A changed setup shows the previous comparison as history. Export before closing, resetting or switching projects. Links and fit requests omit the notebook. [Agent FRC 0.211.0](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#prototype-trials) recalculates each original comparison and preserves it through preliminary refinement. Retest replacement hardware. Run `node tools/test_trade.mjs` to check all seven families and synthetic log cases.

## Whole robot

In **Robot**, load the worked example. Drive runs from 0 to 3 s at 90 A, intake from 0 to 1 s at 35 A and shooter from 2.5 to 3.5 s at 60 A. Add 8 A throughout for electronics and other idle loads. Peak draw is 158 A, an 18 A deficit. **Use later start** moves the shooter to 3 s. Peak falls to 133 A during intake, leaving 7 A. The 4 s cycle now consumes the entire time allowance. Check that the sequence can really move and score a piece and return to the starting state.

**Make your own.** Start with an empty Robot tab, import a mechanism study or choose a case under Design, then capture it in Robot. Repeat across families. Remove example rows you do not need. Each capture freezes the plotted case as one scalar design-fit/v1 request. Later mechanism edits stay separate. Replace explicitly to pick them up and recheck the retained integration estimates. Open each row to inspect the frozen inputs, select the historical design tag and replace the synthetic estimates. Export before loading another robot or leaving the page.

**Read the margins.** The 38 kg drive includes frame, battery and ancillary hardware. Intake adds 6 kg and shooter 10 kg. Total mass is 54 kg. Multiplying each center coordinate by mass, summing and dividing by 54 gives (12.59, 0, 179.44) mm. Recompute the drive case at that load. Boxes use length along forward X, width along left Y and height along upward Z. The origin is on the floor under the center of the allowed footprint. Box centers approximate mass centers. Wall clearance uses the closer face. Pair clearance takes the largest of the three axis gaps, each equal to absolute center separation minus the two half-spans. Zero is contact, a negative value is penetration. Check actual swept motion and wiring in CAD.

Active currents are assumed battery-side increments over idle, constant during each half-open interval. Include holding loads in idle and allow for transit and reset in timing. Compare the modeled lift, acquisition or recovery time against its scheduled window when available. Gaps and margins are advisory. Verify actual loads, motion, stability, battery sag and repeatability independently.

**Check history.** In the example, 20 robots before 2026 carry all three selected design tags. The archetype check looks for every tag on one earlier robot across all grades and pieces. Check robot pages and sources. Co-occurrence does not demonstrate space, identical hardware or performance. An unseen tag differs from tags split across robots.

**Keep files private.** Export robot writes whole-robot/v1 inputs only. Import that file to recalculate. Export study keeps the separate mechanism project, decisions and trial history. Copy link excludes the assembly but reveals the active mechanism inputs. For [Agent FRC review](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#whole-robot-review), keep the conceptual review alongside the revised robot file. Use the same candidate, tasks, families and evidence scope. Reopen conceptual design when these change.

## Engineering record

1. In Define, choose a candidate task. Set **Before year** in Research and pin earlier sources. Explain any missing comparable measurement. In Design and Compare, review alternatives and give a reason for a prototype choice. Test keeps measured runs and separates them by setup.
2. In Decide, name the candidate, select **Conceptual** and complete the six reflection prompts. If nobody has reviewed the design yet, say so. Write a specific condition under which a lesson holds and assign a measurable follow-up. To include Robot estimates, first capture the exact plotted case with the same candidate and cutoff.
3. Choose **Save revision**. Read the estimates, assumptions, limits, stress results, relevant trials and open gaps. Compare recorded lessons with the actual sources. A pinned URL is an unverified lead. Review the search in Research for the applicable grade and missing fields. History stays tied to each saved setup.
4. **Export record** saves private `engineering-record/v1` JSON. **Export Markdown** writes a private reading copy with the last saved revision labeled Latest. Unsaved edits stay out of both exports. The ordinary study file excludes the record and the share URL excludes the candidate, notebook, reflections and robot. Share links still carry the task, model, filters and pins. Review them before sharing.
5. Open the record from Files. Adjust the model, append runs and select **Preliminary**. Preserve the candidate, task, cutoff, grades, tolerances and result count. For a changed task, export first and start a new record. Each file holds 1–12 revisions within 4 MiB. Keep previous files separately. This editable history cannot authenticate the author or establish readiness.

[Agent FRC 0.215.0](https://github.com/ehartye/agent-frc/blob/main/docs/design-fit.md#engineering-record) reads and updates the same record. Run `node scripts/design-fit.mjs read record.json` for recomputed Markdown or `node scripts/design-fit.mjs resume record.json` to rerun the review. The provider receives only mechanism requests. Reviewed citations and observed results still need human verification.

To propose future curation, expand **Suggest a topic** below a matching revision. Choose a topic and follow-up. Optionally type a new public lesson, conditions and public HTTPS source. Verify ownership, permissions and the exact preview. Both review and consent are required and reset after edits. The unverified draft downloads locally. Nothing uploads or enters the archive automatically.

### Piece shape

Choose a shape in Define, including **Torus · ring / Note** or **Annulus · flat ring**. Other uses identifies shapes found in other families. Type a custom shape when needed. Shape affects task similarity. Use the Game piece filter in Research to narrow by piece. The selector retains existing measurements. For a ring shooter, review the mass and clear or replace any old sphere diameter. Enter outer and inner diameters for search. Only Diameter enters the simple opening check. Flight assumes a point without drag or spin. Test actual passage separately.
