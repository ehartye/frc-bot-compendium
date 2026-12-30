import {describe} from "./tips.mjs";
import {analyze,scopeFor} from './trials.mjs';
import {csv,wpilog,reduceRun} from './recording.mjs';
import {criteria} from './trade.mjs';

const fmt=x=>x===null?'—':String(Number(x.toPrecision(5)));
const equal=(a,b)=>a===b || (a && b && typeof a==='object' && typeof b==='object' &&
  Object.keys(a).length===Object.keys(b).length && Object.keys(a).every(k=>Object.hasOwn(b,k) && equal(a[k],b[k])));

export function notebook(state,test,decision,{el,button,select,save,validate}) {
  const {scenario,project,notebook:book}=state;
  const scope=project?.choice && scopeFor(scenario,project);
  const reports=book?analyze(book,validate):[];
  const host=el(test,'section',null,'notebook');
  host.id='notebook';
  el(host,'h3','Prototype notebook');
  el(host,'p','Private until you share the study file. Export before switching projects or closing this page. Raw files stay on this device.');
  if (!scope) el(host,'p','Choose a case in Compare to add measurements.');
  if (reports.length) el(decision,'h3','Prototype observations');
  let current;
  for (let i=reports.length-1;i>=0;i--) {
    const series=book.series[i], {conditions,runs}=series;
    const matches=equal(series.scope,scope);
    if (matches && current===undefined) current=i;
    const {prediction,range,measurements,average,bias,mae,spread,misses,outside,calibration:c}=reports[i];
    const {unit,mechanism,limit}=series.scope;
    const [,label,dir]=criteria[mechanism];
    for (const root of [host,decision]) {
      const card=el(root,'details',null,'trial-card');
      card.open=matches && current===i;
      el(card,'summary',(matches?'Matching setup':'History only')+' · '+mechanism+' · '+conditions+' · '+runs.length+' runs · '+misses+' limit misses'+(range?' · '+outside+' outside modeled range':''));
      el(card,'strong',label+(dir>0?' ≥ ':' ≤ ')+fmt(limit)+' · predicted '+fmt(prediction)+' '+unit+' · mean '+fmt(average)+' '+unit);
      el(card,'p','Mean error '+fmt(bias)+' · mean absolute error '+fmt(mae)+' · sample SD '+(spread===null?'needs repeats':fmt(spread))+' ('+unit+')');
      el(card,'p',range?'Sampled range '+range.map(fmt).join(' to ')+' '+unit+' · '+outside+' outside':'No stress range. Set bounds in Design before the next trial.');
      const detail=el(card,'details');
      el(detail,'summary','Inspect setup and sources');
      el(detail,'code',JSON.stringify(series.scope));
      for (const [j,m] of measurements.entries()) {
        const r=runs[j];
        el(card,'div',m.id+' · '+fmt(m.actual)+' '+unit+' · error '+fmt(m.error)+' '+unit+' · '+(m.meets?'meets limit':'misses limit')+(m.outside?' · outside range':''),'trial-line');
        el(detail,'p',r.id+' · '+r.role+' · '+r.source+' · '+r.instrument+' / '+r.channel+' · '+r.method+' of '+r.samples+' · '+fmt(r.raw)+' '+r.rawUnit+' × '+fmt(r.factor));
      }
      el(card,'p',c.offset===null?'Use two or more fit runs to estimate a local correction.':
        'This setup only · '+c.fit+' fit runs · offset '+fmt(c.offset)+' → estimate '+fmt(c.estimate)+' '+unit+'. '+
        (c.holdout?c.holdout+' independent checks · mean absolute error '+fmt(c.originalMAE)+' → '+fmt(c.correctedMAE)+
          (c.correctedMAE<c.originalMAE?' · smaller on these runs only.':' · no improvement. Revisit the model.'):'Freeze this estimate and check on fresh runs.'));
      el(card,'small',(misses || outside?'Inspect failures, units, supply and load. Repeat the limiting condition. ':'')+'No change to ranking or readiness.');
    }
  }
  if (!scope) return;
  const {unit,metric}=scope;
  const title=criteria[scenario.mechanism][1];
  el(host,'h4','Record one run · '+title);
  el(host,'p','Reset the fixture between runs. Isolate one run per file. Map a measured outcome, never a motor command. For video timing, use elapsed frames × seconds per frame.');
  const help=el(host,'details');
  el(help,'summary','Preparing encoder, motor and video data');
  el(help,'p','Use plain CSV with unique headers or WPILOG 1.0 numeric scalars. For speed, average the steady interval. For elapsed time, take last minus first across the event. Convert ms to seconds with 0.001. For a motor encoder, account for gearing and wheel circumference. Document the conversion in the source. Verify the same load, direction and endpoints.');
  const sample=el(help,'a','Download synthetic one-run CSV ('+unit+')');
  sample.href='data:text/csv;charset=utf-8,'+encodeURIComponent(metric+'\n1.1\n1.2\n1.3\n');
  sample.download='synthetic-'+metric+'.csv';
  const grid=el(host,'div',null,'trial-fields');
  function field(name,value='',type='text') {
    const input=el(el(grid,'label',name),'input');
    input.type=type;
    input.value=value;
    if (type==='number') input.step='any';
    return input;
  }
  const pick=(name,items,action=()=>{})=>select(grid,name,items.map(x=>Array.isArray(x)?x:[x,x]),Array.isArray(items[0])?items[0][0]:items[0],action);
  const conditions=field('Conditions · fixture, load, supply',book?.series[current]?.conditions);
  const id=field('Unique run ID');
  const source=field('Source · file, time or frame reference');
  const instrument=pick('Instrument',['manual','encoder','motor','video','sensor']);
  const file=field('Optional CSV or WPILOG','','file');
  file.accept='.csv,.wpilog';
  const manual=field('Measured value','','number');
  const channel=pick('Numeric channel',[['','Manual reading']]);
  const method=pick('Reduce samples',[['mean','Mean'],['delta','Last minus first'],['min','Minimum'],['max','Maximum']]);
  const rawUnit=field('Input unit',unit);
  const factor=field('Multiply by to get '+unit,'1','number');
  describe(conditions,"Describe the setup for this group of runs. Changing the conditions starts another series.");
  describe(id,"Give this run its own name, such as lift-03, so you can trace it back to one test.");
  describe(source,"Record where to find the original reading, such as a log filename or a timestamp in a video.");
  describe(file,"Choose a local recording to read a numeric signal instead of typing a single measurement.");
  describe(manual,"Enter the observed result from this run in the input unit. Use a measurement from the prototype.");
  describe(rawUnit,"Enter the unit used in your notes or log, such as ms for milliseconds.");
  describe(factor,"Multiply your reading by this number to convert it to "+unit+". Use 1 for matching units or 0.001 for milliseconds to seconds.");
  const role=pick('Use run for',[['fit','Fit offset'],['holdout','Independent check']]);
  if (reports[current]?.calibration.holdout) role.value='holdout';
  const status=el(host,'p');
  status.setAttribute('role','status');
  let columns;
  const preview=()=>{
    const data=columns?.get(channel.value);
    status.textContent=data?data.length+' samples → one outcome · '+fmt(reduceRun(data,method.value).raw*factor.valueAsNumber)+' '+unit:'';
  };
  channel.onchange=method.onchange=factor.oninput=preview;
  channel.disabled=method.disabled=true;
  file.onchange=async()=>{
    const f=file.files[0];
    columns=undefined;
    manual.disabled=!!f;
    channel.disabled=method.disabled=!f;
    channel.replaceChildren(new Option(f?'Select channel':'Manual reading',''));
    if (!f) return preview();
    try {
      if (f.size>16*1024*1024) throw Error('Trim to 16 MiB or less.');
      const data=/\.wpilog$/i.test(f.name)?wpilog(await f.arrayBuffer()):csv(await f.text());
      if (f!==file.files[0]) return;
      if (!data.size) throw Error('No complete numeric channel found.');
      columns=data;
      for (const name of data.keys()) channel.add(new Option(name,name));
      source.value=f.name;
      status.textContent='Select a channel and confirm its input unit.';
    } catch(err) { status.textContent=err.message; }
  };
  button(host,'Record trial',()=>{
    try {
      const outcome=file.files.length?reduceRun(columns?.get(channel.value),method.value):
        {raw:manual.valueAsNumber,samples:1,method:'single'};
      const run={...outcome,id:id.value.trim(),source:source.value.trim(),instrument:instrument.value,
        channel:channel.value || metric,rawUnit:rawUnit.value.trim(),factor:factor.valueAsNumber,role:role.value};
      const next=structuredClone(book??{schema:'prototype/v1',series:[]});
      const setup=conditions.value.trim();
      const group=next.series.findLast(s=>equal(s.scope,scope) && s.conditions===setup);
      if (group) group.runs.push(run);
      else next.series.push({scope,conditions:setup,runs:[run]});
      save(next);
    } catch(err) { status.textContent=err.message; }
  });
  el(host,'small','Change conditions or use a new session label to start another series. Use a fresh recording and ID for every run.');
}
