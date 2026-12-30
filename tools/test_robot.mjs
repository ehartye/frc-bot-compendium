import assert from "node:assert/strict";
import {integrate,proposal} from "../site/workbench/robot.mjs";
import {calculate} from "../site/physics.mjs";
import {readFileSync} from "node:fs";

const parts=["drive","intake","shooter"].map((mechanism,i)=>{
  const request=JSON.parse(readFileSync("docs/fit/"+mechanism+".json"));
  request.model=calculate(request).samples[0].inputs;
  return {request,type:["swerve-drive","roller-contact","flywheel-launcher"][i],
    kg:[30,5,15][i],amps:[70,30,60][i],start_s:[0,1,2][i],duration_s:2,
    x:[0,100,-100][i],y:[0,100,100][i],z:[100,300,300][i],length:100,width:100,height:100};
});
const robot={schema:"whole-robot/v1",candidate:"A",before:2026,basis:"example",parts,
  limits:{kg:55,amps:120,idle_A:5,cycle_s:3,length:700,width:700,height:500}};
const r=integrate(robot,calculate);
assert.deepEqual(r.cg_mm,[-20,40,180]);
assert.deepEqual(r.margins,{kg:5,amps:120-105,cycle_s:-1,envelope_mm:50});
assert.deepEqual(r.windows.map(w=>w.amps),[75,105,95,65]);
assert.equal(r.conflict,true);
assert.equal(r.pairs[2].gap_mm,100);
assert.equal(proposal(robot).proposals[0].mechanisms.length,3);
parts[2].start_s=1;
parts[2].x=95;
parts[2].z=500;
const over=integrate(robot,calculate);
assert.equal(over.margins.amps,-45);
assert.equal(over.margins.envelope_mm,-50);
assert.equal(over.pairs[2].gap_mm,100);
parts[2].z=300;
assert.equal(integrate(robot,calculate).pairs[2].gap_mm,-95);
for(const patch of [{amps:NaN},{width:0},{type:"winch"},{start_s:-1},{kg:"2"},{report:{}}])
  assert.throws(()=>integrate({...robot,parts:[{...parts[0],...patch}]},calculate));
assert.throws(()=>integrate({...robot,parts:[parts[0],parts[0]]},calculate));
