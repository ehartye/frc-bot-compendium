import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {guidance,outputs} from '../site/workbench/help.mjs';
import {restore} from '../site/workbench/state.mjs';
import {calculate} from '../site/physics.mjs';
import {compareTrade,criteria} from '../site/workbench/trade.mjs';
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

