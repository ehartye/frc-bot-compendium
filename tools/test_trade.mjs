import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {guidance,outputs} from '../site/workbench/help.mjs';
import {restore,ranked,metricMatch,evidenceOf} from '../site/workbench/state.mjs';
import {calculate} from '../site/physics.mjs';
import {compareTrade,criteria} from '../site/workbench/trade.mjs';
import {checkChoices,choiceName,parseSheet} from '../site/workbench/choices.mjs';

{
  const scenario={schema:'design-fit/v1',mechanism:'shooter',task:{distance_m:3}};
  const sample=(value_si_or_deg,evidence,basis='team')=>({value_si_or_deg,evidence,fact:{basis,sources:['test']}});
  const row={id:'2025-1/shooter',season:2025,grade:'A',observations:{
    'shot-distance':[sample(3,'command'),sample(2,'observed','observer'),sample(5)],
    'launch-angle':[sample(45,'estimate')]}};
  const db={presets:{shooter:{}},numeric:['distance_m'],text:[],rows:[row],
    metrics:{'shot-distance':{},'launch-angle':{},'launch-speed':{}}};
  const band={metric:'shot-distance',target:3,margin:0};
  const load=filters=>restore({schema:'workbench/v1',scenario,pins:[row.id],filters},db);
  const search=extra=>ranked(load({...band,...extra}),db);
  assert.equal(search({})[0].nearest.evidence,'command');
  assert.equal(search({evidence:'observed'})[0].status,'Outside');
  assert.equal(search({evidence:'observed',basis:'team'}).length,0);
  assert.equal(search({evidence:'unknown'})[0].nearest.value_si_or_deg,5);
  assert.equal(evidenceOf(sample(3,'future')),'unknown');
  const filters={...band,evidence:'command',extra:{'launch-angle':{target:45,margin:1}}};
  const study=load(filters);
  assert.deepEqual(restore(JSON.parse(JSON.stringify(study)),db),study);
  assert.deepEqual(study.scenario.evidence_metrics,['shot-distance','launch-angle']);
  assert.equal(search(filters).length,0);
  const missing={extra:{'launch-speed':{target:7,margin:0}}};
  assert.equal(search(missing)[0].status,'Partial');
  assert.equal(search(missing)[0].trials[1].status,'Unknown');
  assert.equal(search({...missing,evidence:'command'}).length,0);
  row.observations['launch-angle'].push(sample(44,'command'));
  const joined=search(filters)[0];
  assert.equal(joined.status,'Near');
  assert.deepEqual(joined.trials.map(t=>t.rows.map(o=>o.evidence)),[['command'],['command']]);
  assert.throws(()=>restore({...study,scenario:{...study.scenario,evidence_metrics:['shot-distance']}},db));
  assert.equal(search({})[0].rows.length,3);
  for (const evidence of ['constructor','',null,['observed']]) assert.throws(()=>load({...band,evidence}));
  assert.throws(()=>load({evidence:'observed'}));
  const bounds=[{...sample(1,'observed'),metric:'shot-distance-min'},{...sample(5,'command'),metric:'shot-distance-max'}];
  assert.equal(metricMatch(bounds,band).status,'Outside');
}

for (const text of ['6000/3, 5000/4','6000\t3\r\n5000\t4','6000,3\n5000,4'])
  assert.deepEqual(parseSheet('profiles',text),[[6000,3],[5000,4]]);
for (const text of ['40, 55, 65','40\t55\t65','40\n55\n65'])
  assert.deepEqual(parseSheet('angle_deg',text),[40,55,65]);
for (const [key,text] of [['profiles','6000/3,5000/'],['profiles','5000/3,5000/3'],
  ['profiles','1/1,2/1,3/1,4/1,5/1'],['angle_deg','90'],['load_nm','1,,2'],
  ['motors','1.5'],['reduction','1,1.0'],['transfer','1.2'],['efficiency','0']])
  assert(checkChoices(key,parseSheet(key,text)),text);
assert(checkChoices('motors',[]));
for (const key of ['gap_mm','latency_s','load_nm']) assert.equal(checkChoices(key,[0]),'');

for (const [kind,[,,direction,limit]] of Object.entries(criteria)) {
  const s = JSON.parse(readFileSync('docs/fit/'+kind+'.json'));
  const inputs = calculate(s).samples.at(-1).inputs;
  for (const k of [...Object.keys(inputs),...Object.keys(s.task)]) assert(guidance[k],k);
  for (const row of calculate(s).samples) for (const k of Object.keys(row.outputs)) assert(outputs[k],k);
  s.model = {...inputs,motors:[1,2,4],reduction:[1,3,6,12,24,48]};
  const samples = calculate(s).samples;
  const trade = {schema:'trade-study/v1',weight:60,limit};
  const compare = overrides=>compareTrade(s,{...trade,...overrides},samples);
  const result = compare({});
  const db = {presets:{[kind]:s},needs:{[kind]:[]},text:['shape'],numeric:Object.keys(s.task),rows:[]};
  const legacy = {schema:'workbench/v1',scenario:s};
  assert.equal(restore(legacy,db).trade,undefined);
  assert.deepEqual(restore({...legacy,trade},db).trade,trade);
  assert.throws(()=>restore({...legacy,trade:{...trade,schema:'trade-study/v2'}},db));
  assert.throws(()=>restore({...legacy,trade,scenario:{...s,model:{...s.model,reduction:Array.from({length:22},(_,i)=>i+1)}}},db));
  assert.equal(result.rows.length,18);
  assert.equal(compare({limit:direction===1 ? 1e9 : 1e-9}).eligible,0);
  assert.throws(()=>compare({weight:101}));
  assert.throws(()=>compare({winner:true}));
  assert.throws(()=>compare({choice:{motors:9,reduction:1,reason:'test'}}));
  assert(result.rows.filter(r=>r.failed.length).every(r=>r.score===undefined));
  if (kind==='drive') {
    assert.equal(compare({weight:0}).rows[0].motors,1);
    const top = compare({weight:100}).rows[0];
    assert(top.frontier);
    const choice = {motors:top.motors,reduction:top.reduction,reason:'Minimum count at top speed'};
    assert.equal(compare({choice}).chosen.index,top.index);
    assert.throws(()=>compare({choice,limit:1e9}));
  }
  if (kind==='arm') assert(result.rows.some(r=>r.status==='conditional'));
}


import {exampleProject,synthesis,grids,descending,rejectionGroups} from '../site/workbench/project.mjs';
import {shotHeight} from '../site/workbench/scalar.mjs';
for (const kind of Object.keys(criteria)) {
  const scenario = JSON.parse(readFileSync('docs/fit/'+kind+'.json'));
  const project = exampleProject(scenario);
  for (const [key,values] of Object.entries(project.axes)) {
    assert.notEqual(choiceName(key),key);
    assert.equal(checkChoices(key,values),'');
  }
  const report = synthesis(scenario,project,calculate);
  const best = report.rows[0];
  assert(report.eligible>0,kind);
  assert(report.rows.length<=256);
  assert(report.rows.every(r=>r.inputs.motors<=project.maxMotors &&
    project.profiles.some(([rpm,nm])=>r.inputs.free_rpm===rpm && r.inputs.stall_nm===nm)));
  assert(report.rows.every(r=>r.score===undefined || r.margin>=0 && !r.failed.length));
  assert.throws(()=>grids(scenario,{...project,profiles:[[10,2],[10,2]]}));
  assert.throws(()=>grids(scenario,{...project,axes:{...project.axes,reduction:Array.from({length:256},(_,i)=>i+1)}}));
  const choice = {...project,choice:{reason:'Test the strongest margin'}};
  assert.throws(()=>synthesis(scenario,choice,calculate));
  assert.equal(synthesis({...scenario,model:best.inputs},choice,calculate).chosen.index,best.index);
  if (kind==='shooter') {
    const angles=angle_deg=>synthesis(scenario,{...project,axes:{...project.axes,angle_deg}},calculate);
    assert.equal(report.rows.length,192);
    assert.equal(report.eligible,52);
    assert.equal(angles([55,65]).rows.length,128);
    assert.equal(angles([55,65]).eligible,52);
    for (const [sample,total,down,energy,speed] of [[report,140,64,72,68],[angles([55,65]),76,0,48,40]]) {
      const {rejected,reasons}=rejectionGroups(kind,sample.rows);
      assert.equal(rejected.length,total);
      assert.equal(reasons.get(descending).size,down);
      assert.equal([...reasons].find(([key])=>key.startsWith('Flywheel'))[1].size,energy);
      assert.equal([...reasons].find(([key])=>key.startsWith('Required speed'))[1].size,speed);
      for (const row of sample.rows) {
        const angle=row.inputs.angle_deg, {distance_m:d,rise_m:h}=scenario.task;
        assert.equal(reasons.get(descending).has(row),angle===40);
        assert.equal(shotHeight(scenario.task,angle,d),h);
        assert.equal(shotHeight(scenario.task,angle,d-.01)>h,row.outputs.entry_down_deg>0);
      }
    }
    assert.equal(angles([40,50,55,65]).rows.length,256);
    assert.throws(()=>angles([40,50,55,65,75]),/320 combinations/);
    assert(report.rows.some(r=>r.outputs.entry_down_deg<0 && r.status==='rejected'));
    assert(report.rows.every(r=>r.score===undefined || r.outputs.entry_down_deg>0 && r.outputs.recovery_s<=.33));
    assert.equal(synthesis(scenario,{...project,limit:1e-8},calculate).eligible,0);
    assert.equal(synthesis({...scenario,task:{...scenario.task,opening_mm:100}},project,calculate).eligible,0);
  }
  console.log(kind,report.eligible,report.rows.length,best.status);
}

import {exampleBounds} from '../site/workbench/project.mjs';
for (const kind of Object.keys(criteria)) {
  const s=JSON.parse(readFileSync('docs/fit/'+kind+'.json'));
  const p=exampleProject(s);
  const base=synthesis(s,p,calculate);
  p.robustness=exampleBounds(kind);
  const run=()=>synthesis(s,p,calculate);
  const result=run();
  assert.deepEqual(result,run());
  assert.deepEqual(result.rows.map(r=>r.score),base.rows.map(r=>r.score));
  const n=kind==='turret'?48:144;
  assert.equal(result.robustness.samplesPerCase,n);
  for (const {stress,score} of result.rows) {
    assert.equal(Object.values(stress.counts).reduce((a,b)=>a+b),n);
    assert.equal(stress.sensitivity.length,kind==='turret'?5:6);
    if (stress.status==='screened') {
      assert.equal(stress.counts.screened,n);
      assert(score!==undefined && stress.minimum>=0);
    } else assert(stress.reasons.length);
    if (kind==='arm') assert.notEqual(stress.status,'screened');
  }
  const db={presets:{[kind]:s},needs:{[kind]:[]},text:['shape'],numeric:Object.keys(s.task),rows:[]};
  const study={schema:'workbench/v1',scenario:s,project:p};
  assert.deepEqual(restore(study,db).project,p);
  for (const change of [{schema:'robustness/v2'},{voltage:-1},{wear:51},{control:null},{load:'5'},{screened:true}])
    assert.throws(()=>grids(s,{...p,robustness:{...p.robustness,...change}}));
  console.log(kind,result.robustness.screened,'screened under stress');
  if (kind==='drive') {
    p.profiles=[[6000,3]];
    p.maxMotors=1;
    p.axes.reduction=[6];
    p.axes.radius_m=[.05];
    p.limit=4.5;
    s.task.drive_m_s=3;
    p.robustness={schema:'robustness/v1',voltage:10,control:10,wear:0,tolerance:0,efficiency:0,load:0};
    const row=run().rows[0];
    assert.equal(row.stress.status,'fragile');
    assert.deepEqual(row.stress.worst.change,{voltage:-10,control:-10});
    assert(row.stress.sensitivity.every(t=>t.margin>0));
    assert(Math.abs(row.stress.minimum-(row.value*.81-4.5))<1e-10);
    p.robustness.voltage=p.robustness.control=0;
    assert.throws(run);
    p.robustness.efficiency=10;
    p.axes.efficiency=[1e-9];
    assert.equal(run().rows[0].stress.status,'unknown');
  }
}

import {analyze,scopeFor} from '../site/workbench/trials.mjs';
import {csv,wpilog,reduceRun} from '../site/workbench/recording.mjs';

for (const kind of Object.keys(criteria)) {
  const s=JSON.parse(readFileSync('docs/fit/'+kind+'.json'));
  const p={...exampleProject(s),robustness:exampleBounds(kind)};
  const best=synthesis(s,p,calculate).rows[0];
  const scope=scopeFor({...s,model:best.inputs},p);
  const runs=[1,3,2].map((raw,i)=>({id:String(i),instrument:'encoder',source:'synthetic',
    channel:'speed',rawUnit:scope.unit,raw,samples:10,method:'mean',role:i===2?'holdout':'fit',factor:1}));
  const notebook={schema:'prototype/v1',series:[{scope,conditions:'dry',runs}]};
  const db={presets:{[kind]:s},needs:{[kind]:[]},text:['shape'],numeric:Object.keys(s.task),rows:[]};
  const load=()=>restore({schema:'workbench/v1',scenario:s,notebook},db);
  const [summary]=analyze(load().notebook,()=>{});
  assert.equal(summary.prediction,best.value);
  assert.deepEqual(summary.range,best.stress.ranges[scope.metric]);
  assert(Math.abs(summary.calibration.correctedMAE)<1e-12);
  assert.equal(summary.spread,1);
  assert.equal(summary.measurements.length,3);
  assert.equal(summary.misses,runs.filter(r=>criteria[kind][2]*(r.raw-p.limit)<0).length);
  const first=runs[0];
  for (const change of [{id:'1'},{raw:null},{raw:-1},{factor:0},{samples:1},{role:'holdout'},
      {source:' '},{method:'median'},{ready:true}]) {
    runs[0]={...first,...change};
    assert.throws(load);
  }
  runs[0]=first;
  scope.unit='bogus';
  assert.throws(load);
}
const columns=csv('time,speed,missing\n0,20,\n1,24,10');
assert.deepEqual(reduceRun(columns.get('speed'),'mean'),{raw:22,method:'mean',samples:2});
assert(!columns.has('missing'));
assert.throws(()=>csv('v,v\n1,2'));
assert.throws(()=>csv('v,t\n1'));

// Synthetic WPILOG with a clock inversion, a finished entry and reused ID.
const little=n=>[n,0,0,0];
const text=value=>[...little(value.length),...Buffer.from(value)];
const record=(id,time,body)=>[0,id,body.length,time,...body];
const start=type=>record(0,0,[0,...little(1),...text('motor'),...text(type),...text('')]);
const binary=Uint8Array.from([...Buffer.from('WPILOG'),0,1,...little(0),...start('double'),
  ...record(1,3,new Uint8Array(new Float64Array([9]).buffer)),
  ...record(1,1,new Uint8Array(new Float64Array([5]).buffer)),
  ...record(0,4,[1,...little(1)]),...start('int64'),...record(1,5,[...little(2),...little(0)])]);
const log=wpilog(binary.buffer);
assert.deepEqual(reduceRun(log.get('#1 motor'),'delta'),{raw:4,method:'delta',samples:2});
assert.deepEqual(log.get('#2 motor'),[2]);
assert.throws(()=>wpilog(binary.slice(0,-1).buffer));
binary[7]=2;
assert.throws(()=>wpilog(binary.buffer));
