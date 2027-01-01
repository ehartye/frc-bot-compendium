"""Cross-runtime tests for the static evidence projection and study reader."""
import json
import shutil
import subprocess
import unittest

import archetypes
import build_site
import compendium
import design_fit
import motion
import workbench


class Workbench(unittest.TestCase):
    def test_value_evidence_across_catalog(self):
        kinds = set()
        for row in self.db["rows"]:
            for field, samples in row["observations"].items():
                for sample in samples:
                    kind = sample["evidence"]
                    kinds.add(kind)
                    if kind == "observed":
                        self.assertEqual(sample["fact"]["basis"], "observer")
                        self.assertTrue(field.startswith("playback-") or field in motion.LOG_METRICS)
                    if kind == "reported":
                        self.assertEqual(sample["fact"]["basis"], "team")
                    if field in motion.COMMANDS or field in motion.LIMITS:
                        self.assertEqual(kind, "command")
                    if field in compendium.CAD_UNITS or field in motion.ESTIMATES:
                        self.assertEqual(kind, "estimate")
        self.assertEqual(kinds, {"command", "estimate", "observed", "reported", "unknown"})

    def test_evidence_survives_mixed_values_and_endpoints(self):
        rows = {row["id"]: row["observations"] for row in self.db["rows"]}
        for example, field, expected in [
            ("2025-341/drivebase", "drive-speed", ["unknown", "reported"]),
            ("2025-341/drivebase", "drive-gear-spec", ["command"]),
            ("2025-604/auto-scoring", "alignment-tolerance", ["command", "command"]),
            ("2025-604/auto-scoring", "scoring-success", ["reported"]),
            ("2026-4414/software", "simulated-launch-speed", ["estimate"]),
            ("2022-118/climb-rotary-joint", "climb-time", ["estimate", "estimate"]),
            ("2022-1678/shooter", "shot-distance", ["command", "command"]),
            ("2024-6328/shooter", "shot-distance", ["reported"]),
            ("2024-2056/after-buzzer-climber", "retraction-force", ["unknown"]),
            ("2025-3005/coral-serializer", "cycle-time-saved", ["estimate"]),
            ("2026-2046/fuel-shooter", "shot-rate", ["estimate", "estimate"]),
        ]:
            with self.subTest(example=example, field=field):
                self.assertEqual([o["evidence"] for o in rows[example][field]], expected)

    def test_reviewed_value_validation_and_unknown_fallback(self):
        fact = dict(part="fact", text="Measured top speed", value=2, unit="m/s", basis="team")
        tag = dict(id="drive-speed", fact=0)
        example = dict(facts=[fact], claims=[fact], engineering=dict(metrics=[tag]))
        self.assertEqual(motion.evidence_kind("drive-speed", tag, fact), "unknown")
        tag["evidence"] = "reported"
        self.assertFalse(list(compendium.engineering_errors(example)))
        self.assertNotIn("evidence", motion.measurements(example, "performance")["drive-speed"][0])
        for metric, label, basis in [
            ("drive-speed", "observed", "team"), ("drive-speed", "reported", "inference"),
            ("drive-speed", [], "team"), ("linear-speed-command", "reported", "team"),
            ("simulated-launch-speed", "reported", "team"), ("cad-x", "observed", "observer"),
        ]:
            with self.subTest(metric=metric, label=label, basis=basis):
                tag.update(id=metric, evidence=label)
                fact["basis"] = basis
                self.assertIn("invalid evidence", " ".join(compendium.engineering_errors(example)))
                self.assertNotIn(motion.evidence_kind(metric, tag, fact), ("reported", "observed"))

    def test_mechanism_evidence_categories(self):
        for metric in motion.COMMANDS:
            self.assertEqual(self.db["metrics"][metric]["category"], "Command")
        for metric in motion.PERFORMANCE:
            if metric.startswith("playback-"):
                self.assertEqual(self.db["metrics"][metric]["category"], "Playback")
        self.assertEqual(self.db["metrics"]["climb-success"]["category"], "Reported")
        self.assertEqual(self.db["metrics"]["sensor-debounce"]["category"], "Setting")

    @classmethod
    def setUpClass(cls):
        cls.db = workbench.catalog(build_site.EXAMPLES, build_site.SS)

    def test_display_numeric_facts_without_double_punctuation(self):
        example = "2018-1114/switch-ejections"
        row = next(r for r in self.db["rows"] if r["id"] == example)
        for sample in row["observations"]["playback-release-time"]:
            self.assertTrue(sample["fact"]["text"].endswith("visibility: 0.18 s"))
        raw = next(e for e in build_site.EXAMPLES if e["id"] == example)
        self.assertTrue(raw["claims"][-1]["text"].endswith("visibility.: 0.18 s"))
        fact = dict(text="A sentence.", basis="team", src=[])
        self.assertEqual(build_site.fact(fact), "A sentence.")
        self.assertEqual(build_site.fact(dict(fact, value=1, unit="s")),
                         "A sentence: <strong>1 s</strong>")

    def test_lesson_opens_only_public_shooter_combinations(self):
        self.browser("""
            import {lessonRequest} from "./site/workbench/learn.mjs";
            import {synthesis} from "./site/workbench/project.mjs";
            import {calculate} from "./site/workbench/envelope.mjs";
            const original=structuredClone(db.presets.shooter);
            const open=query=>lessonRequest(query,db.presets.shooter);
            for (const section of ["design","compare"]) {
              for (const [angles,eligible] of [["55,65",52],["40",0],["40,65",26]]) {
                const request=open("?open="+section+"&angles="+angles+"&candidate=PRIVATE&pins=1");
                assert.equal(request.section,section);
                const {scenario,project,pins,study}=restore(request.study,db);
                assert.deepEqual(pins,[]);
                assert.equal(study,undefined);
                assert.deepEqual(project.axes.angle_deg,angles.split(",").map(Number));
                assert.equal(synthesis(scenario,project,calculate).eligible,eligible);
                scenario.task.rise_m=9;
              }
            }
            assert.deepEqual(db.presets.shooter,original);
            for (const angles of ["","40,40","40,50","-1","55,65,","99","<script>"])
              assert.equal(open("?open=design&angles="+angles),undefined);
            assert.equal(open("?open=decide&angles=40"),undefined);
        """)

    def test_shortlist_tracks_hardware_across_grid_changes(self):
        self.browser("""
            import {exampleProject,synthesis} from "./site/workbench/project.mjs";
            import {calculate} from "./site/workbench/envelope.mjs";
            const scenario=db.presets.shooter, project=exampleProject(scenario);
            Object.assign(project.axes,{reduction:[1,3,2],angle_deg:[55,65],transfer:[.7]});
            const report=synthesis(scenario,project,calculate);
            assert.equal(report.eligible,44);
            const pair=[49,73].map(index=>report.rows.find(r=>r.index===index));
            assert.deepEqual({...pair[0].inputs,motors:2},pair[1].inputs);
            assert.equal(((pair[1].margin-pair[0].margin)*1000).toFixed(3),"11.547");
            const doc={schema:"workbench/v1",scenario,project};
            project.shortlist=pair.map(r=>r.inputs);
            project.profiles.reverse();
            assert.deepEqual(restore(doc,db).project.shortlist,project.shortlist);
            project.shortlist.push(pair[0].inputs);
            assert.throws(()=>restore(doc,db),/Shortlist/);
            project.shortlist.pop();
            project.maxMotors=1;
            assert.throws(()=>restore(doc,db),/Shortlist/);
        """)

    def test_private_record_shape_scope_and_consent(self):
        self.browser("""
            import {inspect,appendRecord,markdown,prompts} from "./site/workbench/engineering.mjs";
            import {draft} from "./site/workbench/journal.mjs";
            import {validate} from "./site/workbench/state.mjs";
            import {calculate} from "./site/physics.mjs";
            const checks={study:s=>restore(s,db),request:s=>validate(s,db)};
            const scenario=structuredClone(db.presets.shooter);
            const before=calculate(scenario);
            scenario.task.shape="torus";
            const study={schema:"workbench/v1",scenario,study:{candidate:"PRIVATE",stage:"conceptual"},
              filters:{},pins:[],refs:[]};
            assert(ranked(study,db).some(hit=>hit.details.shape?.within));
            assert.deepEqual(before,calculate(scenario));
            const notes=Object.fromEntries(Object.keys(prompts).map(k=>[k,"PRIVATE"]));
            const first=appendRecord(null,study,notes,undefined,checks);
            study.study.stage="preliminary";
            const second=appendRecord(first,study,notes,undefined,checks);
            const doc=JSON.parse(JSON.stringify(second));
            assert.match(markdown(doc,inspect(doc,checks)),/Ring fit/);
            doc.revisions[1].study.scenario.task.shape="sphere";
            assert.throws(()=>inspect(doc,checks),/Keep its candidate/);
            assert.throws(()=>inspect({...first,approval:true},checks));
            const input=["Geometry","Compare alternatives"];
            assert.throws(()=>draft(...input,true,false));
            assert.throws(()=>draft(...input,false,true));
            const fields={lesson:"Check projected width",conditions:"Foam rings",source:"https://example.org/test",notes};
            const result=draft(...input,true,true,fields);
            assert(!JSON.stringify(result).includes("PRIVATE"));
            assert.equal(result.status,"unverified");
            for(const source of ["file:///private","https://user@example.org","https://127.0.0.1","https://a.org/?token=x"])
              assert.throws(()=>draft(...input,true,true,{...fields,source}));
        """)

    def test_assembly_and_earlier_robot_tags(self):
        self.db["archive"] = list(archetypes.archive_tags(build_site.RS.values(), build_site.SS))
        query = self.browser("""
            import {exampleRobot,history} from "./site/workbench/assembly.mjs";
            import {integrate,proposal} from "./site/workbench/robot.mjs";
            import {validate} from "./site/workbench/state.mjs";
            const doc=exampleRobot(db), screen=()=>integrate(doc,s=>validate(s,db));
            assert.equal(screen().peak_A,158);
            doc.parts[2].start_s=3;
            assert.equal(screen().peak_A,133);
            assert.equal(screen().cycle_s,4);
            doc.parts[2].duration_s=.001;
            assert(screen().cases[2].margin_s<0);
            const report=history(doc,db.archive);
            assert(report.matches.length>0);
            assert(report.matches.every(m=>m.season<doc.before && m.sources.length));
            assert.equal(history({...doc,before:2014},db.archive).matches.length,0);
            const tags=proposal(doc).proposals[0].mechanisms;
            const split=tags.map(t=>({season:2000,tags:[t]}));
            assert.deepEqual(history(doc,split),{matches:[],missing:[]});
            console.log(JSON.stringify({request:proposal(doc),count:report.matches.length}));
        """)
        check = archetypes.report(query["request"])["proposal_checks"][0]
        self.assertEqual(check["single_robot_mechanism_matches"], query["count"])

    def test_example_queries(self):
        self.browser("""
            import {exampleQueries, exampleFilters} from "./site/workbench/state.mjs";
            const ids = ["2024-6328/intake", "2025-111/arm", "2025-1778/elevator"];
            assert.equal(exampleQueries.length, ids.length);
            for (const [i, query] of exampleQueries.entries()) {
                const filters = exampleFilters({},query);
                const s = restore({schema:"workbench/v1",scenario:db.presets.shooter,filters},db);
                assert(ranked(s,db).some(r=>r.row.id===ids[i] && r.status==="Near"));
            }
            const cad = exampleFilters({basis:"team"}, exampleQueries[2]);
            cad.extra["cad-y"].target = 1;
            assert.equal(exampleQueries[2].band.extra["cad-y"].target,990.6);
            const intake = exampleFilters(cad, exampleQueries[0]);
            assert.equal(intake.basis,"team");
            assert.equal(intake.extra,undefined);
        """)

    def test_public_fields_and_units(self):
        self.assertFalse(build_site.PRIVATE.search(json.dumps(self.db)))
        self.assertEqual(set(self.db["metrics"]), set().union(*motion.FIELDS.values()))
        for metric, (unit, _) in motion.PERFORMANCE.items():
            self.assertEqual(self.db["metrics"][metric]["unit"], unit)
        self.assertEqual(set(self.db["numeric"]), design_fit.NUMERIC)
        self.assertEqual(set(self.db["text"]), design_fit.TEXT)
        for row in self.db["rows"]:
            self.assertRegex(row["id"], r"^\d{4}-\d+/[a-z0-9-]+$")
            for option in row["tasks"]:
                for field in option["fields"].values():
                    self.assertTrue(field["sources"])
                    self.assertTrue(field["basis"])

    def browser(self, source):
        if not shutil.which("node"):
            self.skipTest("Node needed for browser parity")
        script = """
            import {ranked, restore, hardware, metricMatch, spans} from "./site/workbench/state.mjs";
            import {readFileSync} from "node:fs";
            import assert from "node:assert/strict";
            const db = JSON.parse(readFileSync(0,"utf8"));
        """ + source
        result = subprocess.run(["node", "--input-type=module", "-e", script], cwd=build_site.ROOT,
                                input=json.dumps(self.db), text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout or "null")

    def test_evidence_roundtrip_and_fit(self):
        request = dict(schema="design-fit/v1", mechanism="intake", task=dict(shape="torus"),
                       evidence="observed", evidence_metrics=["playback-feed-time"], before=2026)
        report = design_fit.report(request)
        self.assertTrue(report["matches"])
        for row in report["matches"]:
            self.assertEqual(list(row["value_evidence"]), request["evidence_metrics"])
            self.assertTrue(all(r["evidence"] == "observed" for r in row["value_evidence"]["playback-feed-time"]))
        ids = self.browser("const request=" + json.dumps(request) + """;
            const filters={metric:"playback-feed-time",target:.3,margin:.1,evidence:"observed"};
            const {evidence,evidence_metrics,...scenario}=request;
            const study={schema:"workbench/v1",scenario,filters};
            assert.deepEqual(restore(study,db).scenario,request);
            assert.deepEqual(restore({request,workbench:{filters}},db).filters,filters);
            assert.throws(()=>restore({...study,scenario:{...request,evidence:"unknown"}},db));
            assert.throws(()=>restore({...request,evidence_metrics:["unknown"]},db));
            console.log(JSON.stringify(ranked(restore(request,db),db).slice(0,5).map(h=>h.row.id)));
        """)
        self.assertEqual(ids, [r["id"] for r in report["matches"]])
        self.assertFalse(design_fit.report(dict(request, evidence="command"))["matches"])
        for patch in (dict(evidence=None), dict(evidence="all"), dict(evidence_metrics=[]),
                      dict(evidence_metrics=["lift-travel"]*2), dict(evidence_metrics=[{}])):
            with self.assertRaises(ValueError):
                design_fit.report(request | patch)

    def test_mechanism_timing_units_and_bounds_match_cli(self):
        cases = [
            ("2026-6800/valkyrie-software-library", "shot-window-energy", 33.7, "Near"),
            ("2026-6800/valkyrie-software-library", "log-shoot-window-cutoff", .2, "Endpoint near"),
            ("2022-1690/shooting-simulation", "shot-simulation-step", .01, "Near"),
            ("2026-4414/software", "simulated-flight-time", 1.165, "Near"),
            ("2026-4414/software", "simulated-speed-margin", .31, "Endpoint near"),
            ("2026-4414/software", "simulated-angle-decrease", 13, "Endpoint near"),
            ("2026-4414/software", "simulated-angle-increase", 6, "Endpoint near"),
            ("2021-971/localizer", "ekf-prediction-cutoff", .02, "Endpoint near"),
            ("2026-2046/subsystem-commands-and-match-logs", "current-update-rate", 50, "Near"),
            ("2026-2046/subsystem-commands-and-match-logs", "current-update-rate", 49, "Outside"),
            ("2023-6036/automatic-placement", "heading-tolerance", 1.1459155902616465, "Near"),
            ("2024-1706/vision-and-odometry", "vision-yaw-rate-limit", 720, "Endpoint near"),
            ("2024-3467/auto-note-pickup", "approach-time-saved", .75, "Interval overlap"),
            ("2025-2231/autopilot", "localization-error", .02, "Endpoint near"),
            ("2025-254/autonomous-and-auto-align-paths", "path-planning-time-saved", .1, "Endpoint near"),
            ("2025-604/auto-scoring", "alignment-tolerance", .0254, "Near"),
            ("2025-604/auto-scoring", "alignment-tolerance", .0381, "Near"),
            ("2025-604/auto-scoring", "alignment-tolerance", .03, "Outside"),
            ("2025-604/auto-scoring", "scoring-success", 99.6, "Near"),
            ("2023-1690/handoff-to-the-arm", "playback-feed-time", .6, "Near"),
            ("2024-1690/shooter", "playback-release-time", .24, "Near"),
            ("2024-1690/trigger", "sensor-loop-period", .005, "Near"),
            ("2024-254/amplifier", "extension-time", 1, "Endpoint near"),
            ("2025-111/reef-localization", "localization-error", .00635, "Near"),
            ("2026-7769/hopper", "hopper-capacity", 65, "Endpoint near"),
            ("2026-7769/hopper", "hopper-capacity", 67, "Bound only"),
            ("2026-1114/extending-hopper", "hopper-capacity", 78, "Outside"),
        ]
        actual = self.browser("const cases = " + json.dumps(cases) + """;
            console.log(JSON.stringify(cases.map(([id,metric,target]) => {
              const samples = db.rows.find(r => r.id === id).observations[metric];
              return metricMatch(samples,{metric,target,margin:0}).status;
            })));
        """)
        examples = {e["id"]: e for e in build_site.EXAMPLES}
        for (key, metric, target, expected), status in zip(cases, actual, strict=True):
            with self.subTest(key=key, target=target):
                self.assertEqual(status, expected)
                args = motion.parser().parse_args(["performance", metric, "--target", str(target), "--margin", "0"])
                group = {"Endpoint near": "partial", "Interval overlap": "partial",
                         "Bound only": "context"}.get(status, status.lower())
                hit, = motion.search([examples[key]], args, motion.requirements(args)[0])[group]
                self.assertEqual(hit["comparison"][metric]["status"], status.lower())

    def test_simulated_shot_is_separate_from_physical_launch(self):
        row = next(r for r in self.db["rows"] if r["id"] == "2026-4414/software")
        for field in ("launch-angle", "launch-speed"):
            self.assertNotIn(field, row["observations"])
            metric = "simulated-" + field
            self.assertEqual(self.db["metrics"][metric]["category"], "Simulation")
            sample, = row["observations"][metric]
            self.assertTrue(any(url.endswith("/software.webp") for url in sample["fact"]["sources"]))

    def test_controller_settings_and_reports_keep_their_sources(self):
        for metric in ("current-update-rate", "ekf-prediction-cutoff"):
            self.assertEqual(self.db["metrics"][metric]["category"], "Setting")
        self.assertEqual(self.db["metrics"]["zeroing-window-half-angle"]["category"], "Allowance")
        row = next(r for r in self.db["rows"] if r["id"] == "2025-604/auto-scoring")
        self.assertEqual(row["grade"], "A")
        for metric, label, domain in [
            ("alignment-tolerance", "Setting", "github.com/frc604/2025-public/blob/"),
            ("scoring-success", "Reported", "chiefdelphi.com/t/502824"),
        ]:
            self.assertEqual(self.db["metrics"][metric]["category"], label)
            for sample in row["observations"][metric]:
                self.assertEqual(sample["fact"]["basis"], "team")
                self.assertTrue(any(domain in url for url in sample["fact"]["sources"]))

    def test_search_targets_follow_requirements_without_changing_the_model(self):
        self.browser("""
            import {searchTask} from "./site/workbench/state.mjs";
            import {calculate} from "./site/workbench/envelope.mjs";
            const scenario=structuredClone(db.presets.shooter);
            const original=structuredClone(scenario);
            const doc={schema:"workbench/v1",scenario,filters:{targets:{distance_m:3}}};
            const recovered=restore(JSON.parse(JSON.stringify(doc)),db);
            assert.equal(searchTask(scenario,{}).distance_m,scenario.task.distance_m);
            assert.equal(searchTask(scenario,recovered.filters).distance_m,3);
            const effective={...scenario,task:{...scenario.task,distance_m:3}};
            const scores=state=>ranked(state,db).map(h=>[h.row.id,h.score]);
            assert.deepEqual(scores(recovered),scores({scenario:effective,filters:{}}));
            assert.deepEqual(scenario,original);
            assert.deepEqual(calculate(recovered.scenario),calculate(original));
            scenario.task.distance_m=5;
            assert.equal(searchTask(scenario,recovered.filters).distance_m,3);
            assert.equal(searchTask(scenario,{}).distance_m,5);
            for (const targets of [{shape:2},{distance_m:-1},{distance_m:"3"},{bogus:1},null])
              assert.throws(()=>restore({...doc,filters:{targets}},db));
        """)

    def test_field_help_covers_catalog_and_preserves_error_descriptions(self):
        self.browser("""
            import {guidance} from "./site/workbench/help.mjs";
            import {describe,goals} from "./site/workbench/tips.mjs";
            for (const key of [...db.text,...db.numeric]) assert.ok(guidance[key],key);
            for (const [kind,preset] of Object.entries(db.presets)) {
              assert.ok(goals[kind],kind);
              for (const key of Object.keys(preset.model)) assert.ok(guidance[key],key);
            }
            assert.match(goals.turret,/start delay.*time to turn/);
            const nodes=[];
            globalThis.document={createElement:()=>({setAttribute(){}}),body:{append:n=>nodes.push(n)}};
            const input=()=>({dataset:{},refs:"error",closest(){return null},
              getAttribute(){return this.refs},setAttribute(k,v){this.refs=v}});
            const a=input(), b=input();
            describe(a,goals.turret);
            describe(a,goals.turret);
            describe(b,goals.turret);
            assert.equal(nodes.length,1);
            assert.equal(a.refs,"error "+nodes[0].id);
            assert.equal(a.refs,b.refs);
        """)

    def test_hover_only_hint_suppresses_focus_and_touch(self):
        self.browser("""
            import {describe,installTips} from "./site/workbench/tips.mjs";
            const listeners={};
            const root={addEventListener(k,fn){listeners[k]=fn;},append(t){this.tip=t;}};
            globalThis.window=globalThis.document={...root,documentElement:{clientWidth:500},
              createElement:()=>({setAttribute(){},style:{},offsetWidth:200,offsetHeight:80}),
              getElementById:()=>root.tip};
            globalThis.innerHeight=500;
            const name={dataset:{tipTrigger:"hover"},isConnected:true,closest:s=>s==="dialog"?root:name,
              getBoundingClientRect:()=>({top:150,left:20}),getClientRects:()=>[{}],
              getAttribute(){},setAttribute(k,v){this[k]=v;}};
            const mouse={target:name,pointerType:"mouse"};
            const tick=()=>new Promise(resolve=>setTimeout(resolve,5));
            describe(name,"Choose a project name.");
            assert.equal(name["aria-describedby"],root.tip.id);
            installTips(root);
            document.activeElement=name;
            listeners.focusin(mouse);
            listeners.pointerup({...mouse,pointerType:"touch"});
            listeners.pointerover(mouse);
            await new Promise(resolve=>setTimeout(resolve,390));
            assert(root.tip.hidden);
            listeners.pointermove(mouse);
            await new Promise(resolve=>setTimeout(resolve,390));
            assert(!root.tip.hidden);
            assert.equal(root.tip.style.top,"64px");
            listeners.pointerout(mouse);
            assert(root.tip.hidden);
            delete name.dataset.tipTrigger;
            listeners.focusin(mouse);
            await tick();
            assert(!root.tip.hidden);
            let prevented=0;
            const escape=()=>listeners.keydown({key:"Escape",preventDefault(){prevented++;}});
            escape();
            assert(root.tip.hidden);
            escape();
            assert.equal(prevented,1);
        """)

    def test_calibration_bands_and_filters(self):
        data = self.browser("""
            import {checks, bandCounts} from "./site/workbench/state.mjs";
            const filters = {metric:"roller-angular-speed",target:175,margin:5};
            const state = restore({schema:"workbench/v1",scenario:db.presets.intake,filters},db);
            const [c] = checks(state, db).cases;
            assert.equal(c.id, "2024-6328/intake");
            assert.equal(bandCounts(c, {...filters,metric:"drive-speed"}),undefined);
            for(const f of [{basis:"team"},{piece:"cargo"}])
              assert.deepEqual(checks({...state,filters:{...filters,...f}},db).cases,[]);
            for(const s of [{before:2024},{grades:["A"]}])
              assert.deepEqual(checks({...state,scenario:{...state.scenario,...s}},db).cases,[]);
            console.log(JSON.stringify([5,1].map(margin=>bandCounts(c,{...filters,margin}).inside)));
        """)
        for margin, expected in zip((5, 1), data, strict=True):
            args = motion.parser().parse_args(["performance", "roller-angular-speed", "--target", "175",
                                               "--margin", str(margin)])
            hits = motion.search(build_site.EXAMPLES, args, motion.requirements(args)[0])
            audit, = [row["calibration"] for rows in hits.values() for row in rows if "calibration" in row]
            self.assertEqual(audit["inside"], expected)
        self.assertEqual(data[0], {"observed": 2, "modeled": 1, "corrected": 2})
        self.assertEqual(data[1]["observed"], 0)

    def test_historical_layouts_require_opt_in_and_keep_unknowns_unscored(self):
        ids = self.browser("""
            import {layouts} from "./site/workbench/state.mjs";
            const teams = new Set();
            for (const preset of Object.values(db.presets)) {
                const s = restore(preset,db);
                delete s.scenario.grades;
                assert.deepEqual(layouts(s,db),[]);
                s.scenario.grades = ["E"];
                for (const row of layouts(s,db)) {
                    assert(row.layout && row.sources.length && row.grade==="E");
                    teams.add(row.id.split("/")[0]);
                }
                assert(!ranked(s,db).some(hit=>hit.option.layoutOnly));
                s.filters.basis = "team";
                assert.deepEqual(layouts(s,db),[]);
            }
            console.log(JSON.stringify([...teams]));
        """)
        added = {r["id"] for year in range(2014, 2021) for r in build_site.split(year)[1]}
        self.assertEqual(len(added), 73)
        self.assertFalse(added - set(ids), added - set(ids))

    def test_historical_lift_presets_are_commands_only(self):
        target = "2018-1323/elevator-control"
        key = "lift-height-command"
        example = next(e for e in build_site.EXAMPLES if e["id"] == target)
        self.assertNotIn("lift-travel", motion.measurements(example, "lift"))
        for margin, group in [("0.001", "near"), ("0.0001", "outside")]:
            args = motion.parser().parse_args(["performance", key, "--target", "1.54",
                                               "--margin", margin, "--include-unverified"])
            hits = motion.search([example], args, motion.requirements(args)[0])
            nearest = hits[group][0]["comparison"][key]["nearest"]
            self.assertAlmostEqual(nearest["value_si_or_deg"], 5.05 * .3048)
            self.assertEqual(nearest["fact"]["unit"], "ft")
            self.assertTrue(all("/blob/" in url and "#L" in url for url in nearest["fact"]["sources"]))
        self.browser("""
            const s = restore(db.presets.elevator,db);
            const hit = () => ranked(s,db).find(h=>h.row.id==="2018-1323/elevator-control");
            s.filters = {metric:"lift-height-command",target:1.54,margin:.001};
            delete s.scenario.grades;
            assert(!hit());
            s.scenario.grades = ["D"];
            assert.equal(hit().status,"Near");
            assert.equal(hit().nearest.fact.value,5.05);
            s.filters.margin = .0001;
            assert.equal(hit().status,"Outside");
            s.filters.metric = "lift-travel";
            assert(!hit());
            s.filters = {metric:"linear-speed-limit",target:17*.3048,margin:0};
            assert.equal(ranked(s,db).find(h=>h.row.id==="2018-3310/drive").status,"Endpoint near");
        """)

    def test_first_pick_preserves_fields_and_family(self):
        task = dict.fromkeys(("length_mm", "width_mm", "height_mm", "mass_kg"), 10)
        samples, pool = [], []
        for key, values, tag in [
            ("lead", task | {"height_mm": 12}, "roller-contact"),
            ("unknown", dict(length_mm=11, width_mm=11, mass_kg=11), "roller-contact"),
            ("unrelated", task, "encoder-feedback"),
            ("resolved", dict.fromkeys(task, 11), "jaw-gripper"),
        ]:
            option = dict(kind="intake", fields={k: dict(actual=v) for k, v in values.items()})
            row = dict(id=key, grade="A", season=2020, types=[tag], tasks=[option])
            samples.append(row)
            data = design_fit.compare(task, {}, values)
            pool.append(row | dict(score=sum(d["score"] for d in data.values())/len(task),
                                   outside=[k for k in data if not data[k]["within"]],
                                   missing=list(task.keys()-values.keys()), comparisons=data))
        orders = self.browser("db.rows=" + json.dumps(samples) + "; const task=" + json.dumps(task) + """;
            const state={scenario:{mechanism:"intake",task},filters:{}};
            console.log(JSON.stringify([3,4].map(n=>
              ranked(state,{...db,rows:db.rows.slice(0,n)}).map(h=>h.row.id))));
        """)
        for order, n, leader in zip(orders, (3, 4), ("lead", "resolved"), strict=True):
            self.assertEqual(order, [r["id"] for r in design_fit.recommend("intake", pool[:n], n)])
            self.assertEqual(order[0], leader)

    def test_rigging_examples_precede_display_limit(self):
        request = dict(schema="design-fit/v1", mechanism="elevator", task=dict(shape="sphere"),
                       before=2025, limit=1)
        result = design_fit.report(request)
        actual = self.browser("const request=" + json.dumps(request) + """;
            import {riggingExample} from "./site/workbench/state.mjs";
            const hits=ranked(restore(request,db),db), families=db.families.elevator;
            console.log(JSON.stringify({
              counts:Object.fromEntries(families.map(t=>[t,hits.filter(h=>h.row.types.includes(t)).length])),
              only:hits.filter(h=>h.recommendation.families.includes("guided-elevator")).length,
              comparable:hits.filter(h=>!h.recommendation.conflicts).length,
              refs:Object.fromEntries(families.map(t=>
                [t,riggingExample(hits,t,families,request.task)?.row.id]))
            }));
        """)
        self.assertEqual(actual["counts"], result["family_coverage"])
        self.assertEqual(actual["only"], result["guidance_only"])
        self.assertEqual(actual["comparable"], result["comparable"])
        self.assertEqual(actual["refs"], {k: v["id"] for k, v in result["family_examples"].items()})

    def test_all_presets_match_design_fit(self):
        results = self.browser("""
            console.log(JSON.stringify(Object.values(db.presets).map(s =>
              ranked(restore(s,db),db).slice(0,s.limit).map(h=>
                [h.row.id,h.score,h.known,h.option.piece,h.recommendation]))));
        """)
        for s, actual in zip(self.db["presets"].values(), results, strict=True):
            expected = design_fit.report(s)["matches"]
            for row, (key, score, count, piece, reason) in zip(expected, actual, strict=True):
                self.assertEqual((key, count, piece), (row["id"], len(row["comparisons"]), row["piece"]))
                self.assertAlmostEqual(score, row["score"])
                self.assertAlmostEqual(reason["score"], row["recommendation"]["score"])
                self.assertEqual(sorted(reason["families"]), row["recommendation"]["families"])
                for field in ("conflicts", "unknowns", "novelty"):
                    self.assertEqual(reason[field], row["recommendation"][field])

    def test_joint_geometry_and_safe_radius_conversion(self):
        self.browser("""
            const sample = (metric,value,locator="A",frame="one")=>({
              metric,value_si_or_deg:value,fact:{basis:"inference",cad:{sha256:"a",member:"b",locator,frame}}
            });
            const row = {id:"part",season:2024,grade:"C",tasks:[{kind:"intake"}],observations:{
              "cad-x":[sample("cad-x",10)], "cad-y":[sample("cad-y",20,"B"),sample("cad-y",20,"A","two")],
              "cad-diameter":[sample("cad-diameter",50)]
            }};
            db.rows=[row];
            const state = restore({schema:"workbench/v1",scenario:db.presets.intake,filters:{
              metric:"cad-x",target:10,margin:0,extra:{"cad-y":{target:20,margin:0}}}},db);
            assert.equal(ranked(state,db)[0].status,"Partial");
            row.observations["cad-y"].push(sample("cad-y",20));
            assert.equal(ranked(state,db)[0].status,"Near");
            const selected = row.observations["cad-x"][0].fact.cad;
            assert.equal(spans(row,selected),undefined);
            row.observations["cad-z"]=[sample("cad-z",30)];
            assert.deepEqual(spans(row,selected),[10,20,30]);
            state.filters.basis="team";
            assert.equal(ranked(state,db).length,0);
            assert.equal(hardware(row,"intake","radius_m"),undefined);
            row.observations["cad-roller-diameter"]=[sample("cad-roller-diameter",100)];
            assert.equal(hardware(row,"intake","radius_m").value,.05);
            assert.equal(hardware(row,"drive","radius_m"),undefined);
            row.observations["cad-roller-diameter"].push(sample("cad-roller-diameter",120));
            assert.equal(hardware(row,"intake","radius_m"),undefined);
        """)

    def test_actual_cad_component_identity_and_hardware_roles(self):
        self.browser("""
            const find = id=>db.rows.find(r=>r.id===id);
            const state = restore(db.presets.elevator,db);
            state.filters={metric:"cad-x",target:355.6,margin:1,extra:{
              "cad-y":{target:990.6,margin:1},"cad-z":{target:50.8,margin:1}
            }};
            const team = ()=>ranked(state,db).find(h=>h.row.id==="2025-1778/elevator");
            assert.equal(team().status,"Near");
            state.filters.extra["cad-y"].target=254; // carriage Y, base X and Z
            assert.equal(team().status,"Outside");
            const drive = find("2025-1678/drivetrain");
            const key = "cad-wheel-diameter";
            assert.equal(hardware(drive,"drive","radius_m",key).value,
              drive.observations[key][0].value_si_or_deg/2000);
            assert.equal(hardware(drive,"intake","radius_m",key),undefined);
            assert.equal(hardware(find("2024-6328/shooter"),"intake","gap_mm","cad-gap"),undefined);
            assert.equal(hardware(find("2025-1678/algae-intake"),"intake","radius_m").value,.0254);
        """)

    def test_reference_adoption_and_filtering(self):
        self.browser("""
            const find = id=>db.rows.find(r=>r.id===id);
            const drive = find("2025-254/drivebase");
            assert.ok(Math.abs(hardware(drive,"drive","radius_m").value - 1.897*.0254) < 1e-9);
            assert.equal(hardware(drive,"drive","reduction").value,7.673684);
            assert.equal(hardware(drive,"intake","reduction"),undefined);
            assert.equal(hardware(find("2026-4414/intake"),"intake","reduction"),undefined);
            const s = restore(db.presets.shooter,db);
            s.filters = {metric:"shot-distance",target:4,margin:0,basis:"team",piece:"cargo"};
            const hit = ranked(s,db).find(h=>h.row.team==="27");
            assert.equal(hit.status,"Interval overlap");
            s.filters.extra = {"launch-speed":{target:9,margin:1}};
            const joint = ranked(restore(s,db),db).find(h=>h.row.team==="27");
            assert.equal(joint.status,"Partial");
            assert.equal(joint.trials[1].status,"Unknown");
            s.filters.extra = {"lift-travel":{target:1,margin:0}};
            assert.throws(()=>restore(s,db));
            s.filters = {metric:"position-95-time",target:.3,margin:.03};
            const [arm,lift] = ranked(s,db);
            assert.equal(arm.row.id,"2025-111/arm");
            assert.equal(arm.status,"Near");
            assert.equal(lift.status,"Outside");
            assert.equal(metricMatch([arm.rows.at(-1)],s.filters).status,"Outside");
            s.filters = {metric:"shot-rate",target:2,margin:0};
            assert.equal(ranked(s,db)[0].status,"Near");
            s.filters.target = 1.01;
            assert.equal(ranked(s,db).find(h=>h.row.team==="27").status,"Outside");
            s.scenario.before = 2014;
            assert.equal(ranked(s,db).length,0);
        """)

    def test_import_bounds_and_recomputation_boundary(self):
        self.browser("""
            const s = restore(db.presets.shooter,db);
            const id = db.rows[0].id;
            for (const patch of [{pins:[id,id]},{pins:["javascript:bad"]},{caseIndex:9},
                {filters:{metric:"constructor",target:4,margin:1}},{filters:{margin:-1}}])
              assert.throws(()=>restore({...s,...patch},db));
            for (const patch of [{task:{bad:1}},{mechanism:"__proto__"},{grades:[]},
                {limit:21},{model:{...s.scenario.model,motors:[1,1]}},
                {model:{...s.scenario.model,free_rpm:Array.from({length:257},(_,i)=>i+1)}}])
              assert.throws(()=>restore({...s.scenario,...patch},db));
            const report = {stage:"preliminary",candidate:"test",request:s.scenario,
              workbench:{pins:[id],caseIndex:1,refs:[{sources:["javascript:bad"]}]}};
            const clean = restore(report,db);
            assert.equal(clean.caseIndex,1);
            assert.equal(clean.study.candidate,"test");
            assert.deepEqual(clean.pins,[id]);
            assert.deepEqual(restore({...clean,results:{bogus:true},refs:[{}]},db),clean);
        """)
