import {checks, bandCounts, restore, ranked, compare, matchMetrics, metricMatch, defaultTolerance, hardware, siblings, bands, spans} from "./state.mjs";
import {calculate, mountPhysics} from "../physics.mjs";

const $ = id => document.getElementById(id);
const fmt = n => Number(n.toPrecision(5)).toString();
const words = key => key.replaceAll(/[-_]/g," ");
const metricName = k => k==="position-95-time" ? "Time to 95% position change" : words(k).replace(/^cad /,"CAD ");
const names = {
  mass_kg:"Mass (kg)", distance_m:"Range (m)", rise_m:"Rise (m)", diameter_mm:"Diameter (mm)",
  approach_m_s:"Approach (m/s)", throughput_per_s:"Shots/s", cycle_s:"Shot gap (s)", lift_m:"Lift (m)",
  drive_m_s:"Drive (m/s)", travel_deg:"Travel (°)", climb_s:"Climb (s)", opening_mm:"Opening (mm)"
};
const label = key => names[key] ?? words(key).replace(/^./, c=>c.toUpperCase()).replace(/ mm$/, " (mm)");
const basis = {team:"Team report", observer:"Observer report", inference:"Inference", record:"Record"};
const display = v => Array.isArray(v) ? v.map(display).join(typeof v[0] === "number" ? "–" : " / ") :
  typeof v === "number" ? fmt(v) : v;
let db, state;
function el(parent, tag, value, cls) {
  const node = document.createElement(tag);
  if (value != null) node.textContent = value;
  if (cls) node.className = cls;
  parent.append(node);
  return node;
}
function button(parent, text, action) {
  const b = el(parent,"button",text);
  b.type = "button";
  b.onclick = action;
  return b;
}
function link(parent,text,url) {
  const a = el(parent,"a",text);
  a.href = url;
  return a;
}
function cite(parent, urls) {
  urls.forEach((url,i) => {
    if (/^https?:\/\//i.test(url)) link(parent," ["+(i+1)+"]",url).title = url;
  });
}
function notify(message = "") {
  $("notice").textContent = message;
  $("url").hidden = true;
}
function download(value, name) {
  const blob = new Blob([JSON.stringify(value,null,2)+"\n"],{type:"application/json"});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name+".json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href),1000);
}
function load(input) {
  const next = restore(input,db);
  calculate(next.scenario);
  state = next;
  notify();
  render();
}
function preset(kind) {
  load(structuredClone(db.presets[kind]));
}
function render() {
  const {scenario:s,study} = state;
  for (const b of $("families").children) b.setAttribute("aria-pressed",b.textContent === s.mechanism);
  $("study").textContent = study ? study.candidate+" · "+study.stage : "Choose a mechanism to load a fresh example.";
  controls();
  physics();
  results();
}
function physics() {
  $("physics").replaceChildren();
  const s = state.scenario;
  if (!s.model) {
    el($("physics"),"p","Task only. Add example model assumptions to explore a calculated proposal.");
    button($("physics"),"Add example model",() => {
      const example = structuredClone(db.presets[s.mechanism]);
      const task = {...s.task};
      for (const field of db.needs[s.mechanism]) task[field] ??= example.task[field];
      load({...state,scenario:{...s,task,model:example.model}});
    });
    return;
  }
  mountPhysics($("physics"),structuredClone(s),(next,index) => {
    state.caseIndex = index;
    // Preserve independently edited search fields across slider changes.
    state.scenario = {...state.scenario,model:next.model,task:{...state.scenario.task,...next.task}};
    controls();
    results();
  },state.caseIndex);
}

function select(parent,title,options,value,action) {
  const wrap = el(parent,"label",title);
  const input = el(wrap,"select");
  for (const [k,v] of options) input.add(new Option(v,k));
  input.value = value ?? "";
  input.onchange = () => action(input.value);
  return input;
}
function field(parent,title,value,action,type="number") {
  const wrap = el(parent,"label",title);
  const input = el(wrap,"input");
  input.type = type;
  if (type === "number") input.step = "any";
  input.value = value ?? "";
  input.oninput = () => update(input,copy => {
    if (input.validity.badInput) throw Error("Enter a number.");
    action(copy,input.value === "" ? undefined : type === "number" ? input.valueAsNumber : input.value);
  });
  return input;
}
function update(input,action) {
  try {
    const copy = structuredClone(state);
    action(copy);
    state = restore(copy,db);
    input?.removeAttribute("aria-invalid");
    checkErrors();
    physics();
    results();
  } catch (err) {
    input?.setAttribute("aria-invalid","true");
    $("issue").textContent = err.message+" Keeping the last valid values.";
  }
}
function checkErrors() {
  $("issue").textContent = $("controls").querySelector('[aria-invalid="true"]') ? "Fix highlighted fields. Showing last valid values." : "";
}
function put(obj,key,v) {
  if (v === undefined || v === "") delete obj[key];
  else obj[key] = v;
}
function controls() {
  const {scenario:s,filters:f} = state;
  const root = $("controls");
  root.replaceChildren();
  const metric = f.metric;
  const opts = Object.entries(db.metrics).sort().map(([k,m])=>[k,metricName(k)+" ("+m.unit+")"]);
  select(root,"Compare by",[["","Task similarity · "+s.mechanism],...opts],metric,k=>{
    const f = state.filters;
    for (const key of ["metric","target","margin","extra"]) delete f[key];
    if (k) {
      const first = db.rows.flatMap(r=>r.observations[k] ?? [])[0];
      const target = first?.value_si_or_deg ?? 1;
      Object.assign(f,{metric:k,target,margin:Number(fmt(defaultTolerance(target)))});
    }
    controls();
    results();
  });
  const issue = el(root,"p",null,"wb-error");
  issue.id = "issue";
  issue.setAttribute("role","alert");
  if (metric) {
    const unit = db.metrics[metric].unit;
    const pair = el(root,"div",null,"wb-pair");
    field(pair,"Target ("+unit+")",f.target,(copy,v)=>copy.filters.target=v);
    field(pair,"± ("+unit+")",f.margin,(copy,v)=>copy.filters.margin=v);
    for (const key of siblings(metric)) {
      const row = el(root,"div",null,"wb-pair");
      const unit = db.metrics[key].unit;
      const target = field(row,"Optional "+metricName(key)+" ("+unit+")",f.extra?.[key]?.target,({filters},v)=>{
        const extra = filters.extra ??= {};
        if (v===undefined) delete extra[key];
        else extra[key] = {target:v,margin:margin.valueAsNumber};
      });
      const margin = field(row,"± ("+unit+")",f.extra?.[key]?.margin ?? 0,({filters},v)=>{
        if (filters.extra?.[key]) filters.extra[key].margin = v;
      });
      margin.disabled = !target.value;
      target.addEventListener("input",()=>{ margin.disabled = !target.value; });
    }
    el(root,"p",metric+" · Across all families. Starting values use an archive example where available. "+db.metrics[metric].note);
  }
  const scope = el(root,"div",null,"wb-pair");
  field(scope,"Before year",s.before,(copy,v)=>put(copy.scenario,"before",v)).placeholder = "All";
  field(scope,"Show up to",s.limit,(copy,v)=>put(copy.scenario,"limit",v)).placeholder = "5";
  const grades = el(root,"fieldset");
  el(grades,"legend","Evidence grade");
  for (const g of "ABCDE") {
    const wrap = el(grades,"label");
    const check = el(wrap,"input");
    check.type = "checkbox";
    check.checked = (s.grades ?? ["A","B","C"]).includes(g);
    wrap.append(g);
    check.onchange = () => {
      const list = [...grades.querySelectorAll("input:checked")].map(i=>i.parentNode.textContent);
      if (!list.length) {
        check.checked = true;
        issue.textContent = "Keep at least one grade selected.";
      } else update(check,copy=>copy.scenario.grades=list);
    };
  }
  const options = key => [...new Set(db.rows.flatMap(r=>r[key+"s"]))].sort().map(k=>[k,words(k)]);
  for (const [key,title,choices] of [["basis","Evidence basis",Object.entries(basis)],["piece","Game piece",options("piece")],["type","Design type",options("type")]]) {
    select(root,title,[["","Any"],...choices],f[key],v=>update(null,copy=>put(copy.filters,key,v)));
  }
  if (!metric) taskControls(root,s);
  button(root,"Clear filters",()=>{
    state.filters = {};
    delete state.scenario.before;
    delete state.scenario.grades;
    render();
  });
}
function taskControls(root,s) {
  el(root,"h3","Task & piece");
  el(root,"p","Blank fields are ignored. Numeric tolerance defaults to 10% or 0.01, whichever is larger.");
  const more = document.createElement("details");
  el(more,"summary","More task fields");
  for (const key of new Set([...Object.keys(s.task),...db.text,...db.numeric])) {
    const parent = key in s.task ? root : more;
    const isText = db.text.includes(key);
    const pair = el(parent,"div",null,isText ? "" : "wb-pair");
    const input = field(pair,label(key),s.task[key],({scenario},v)=>{
      put(scenario.task,key,v);
      if (v === undefined && scenario.tolerances) delete scenario.tolerances[key];
    },isText ? "text" : "number");
    if (isText) {
      const values = db.rows.flatMap(r=>r.tasks.flatMap(t=>t.fields[key]?.actual ?? []));
      const list = el(pair,"datalist");
      list.id = key+"-list";
      input.setAttribute("list",list.id);
      for (const value of [...new Set(values)].sort()) el(list,"option",value);
    } else {
      const tol = field(pair,"± "+label(key),s.tolerances?.[key],({scenario},v)=>put(scenario.tolerances ??= {},key,v));
      tol.placeholder = "Auto";
      input.addEventListener("input",()=>{ if (!input.value && !input.hasAttribute("aria-invalid")) tol.value = ""; });
    }
  }
  root.append(more);
}

function title(parent,row) {
  const head = el(parent,"div",null,"wb-row");
  el(head,"span",row.team,"bumper");
  const info = el(head,"div");
  link(info,row.season+" · "+row.name,"../"+row.season+"/"+row.team+"/#"+row.id.split("/")[1]);
  el(info,"div","Grade "+row.grade+" · "+(row.pieces.join(", ") || "No piece listed"),"muted");
  return head;
}
function togglePin(row) {
  const i = state.pins.indexOf(row.id);
  if (i === -1) state.pins.push(row.id);
  else state.pins.splice(i,1);
  results();
}
function evidence(parent,row) {
  const details = el(parent,"details");
  el(details,"summary","Grade "+row.grade+" · Check sources");
  cite(el(details,"p",row.reason),row.sources);
}
function observation(parent,o,unit,band,row) {
  const measured = /playback|95-time|peak-torque-current/.test(o.metric);
  const cad = o.fact.cad;
  const category = cad ? "CAD inference" : o.fact.basis === "inference" ? "Calculated or inferred" :
    measured ? "Measured · "+basis[o.fact.basis] : basis[o.fact.basis];
  const line = el(parent,"p");
  el(line,"strong",category+" · "+(o.approximate ? "≈ " : "")+fmt(o.value_si_or_deg)+" "+unit+
    (o.endpoint_or_bound ? " · bound" : ""));
  if (band) {
    const delta = o.value_si_or_deg-band.target;
    const near = metricMatch([o],band).order<=1;
    el(line,"span"," · Δ "+(delta>0?"+":"")+fmt(delta)+" "+unit+" · "+(near?"inside":"outside"),near?"within":"outside");
  }
  el(line,"br");
  line.append(o.fact.text);
  cite(line,o.fact.sources);
  if (cad) {
    const size = row && spans(row,cad);
    if (size) el(parent,"div","X × Y × Z · "+size.map(fmt).join(" × ")+" mm","wb-size");
    const details = el(parent,"details",null,"wb-cad");
    el(details,"summary","CAD source and method");
    el(details,"p",cad.member+" · "+cad.locator);
    el(details,"p",cad.frame);
    el(details,"p",cad.method);
    el(details,"p",cad.limit);
    el(details,"code","SHA-256 "+cad.sha256);
  }
}
function detail(parent,d) {
  if (!d) return el(parent,"span","Unknown","muted");
  const out = el(parent,"span",display(d.actual),d.within ? "within" : "outside");
  if (d.delta != null) out.append(" · Δ "+(d.delta>0?"+":"")+fmt(d.delta));
  out.append(d.within ? " · near" : " · outside");
  if (d.interval) out.append(" (interval only)");
  const note = el(parent,"small",Array.isArray(d.basis) ? d.basis.map(b=>basis[b]).join(", ") : d.basis);
  cite(note,d.sources);
}
function historicalChecks() {
  const {kind,grades,cases,gap} = checks(state,db);
  const {scenario:s,filters:f} = state;
  const root = $("check-cases");
  root.replaceChildren();
  $("check-scope").textContent = label(kind)+" · Grades "+grades.join(", ")+
    (s.before ? " · Before "+s.before : " · All seasons")+" · "+gap;
  if (!cases.length) {
    el(root,"p",db.calibration[kind].cases.length ? "No checks match your evidence filters." :
      "No paired model and observation yet. "+db.tests[kind],"muted");
  }
  for (const c of cases) {
    const sheet = el(root,"article",null,"sheet wb-card");
    sheet.id = "check-"+c.id.replace("/","-");
    title(sheet,db.rows.find(r=>r.id===c.id));
    const line = el(sheet,"p",c.conditions+" ");
    cite(line,c.sources);
    const counted = bandCounts(c,f);
    if (counted) {
      const scope = counted.split==="test" ? "Held-out trials" : "Checks";
      el(sheet,"h3",scope+" inside "+fmt(f.target)+" ± "+fmt(f.margin)+" "+c.unit);
      const bars = el(sheet,"div",null,"wb-bars");
      for (const [key,n] of Object.entries(counted.inside)) {
        const cell = el(bars,"div");
        el(cell,"strong",label(key)+" "+n+"/"+counted.n);
        const bar = el(cell,"meter");
        bar.max = counted.n;
        bar.value = n;
        bar.setAttribute("aria-label",key+" inside target band");
      }
      const mismatches = ["modeled","corrected"].filter(k=>k in counted.inside).map(k=>
        label(k)+" "+counted.decisions.filter(d=>d.observed!==d[k]).length+"/"+counted.n);
      el(sheet,"p","Band decisions that disagree with observation · "+mismatches.join(" · "));
      const edit = el(sheet,"div",null,"wb-row");
      for (const scale of [.5,2]) {
        const next = f.margin*scale;
        if (next>0 && next<=1e9) button(edit,"Try ±"+fmt(next),()=>{
          state.filters.margin = next;
          controls();
          results();
          $("checks").scrollIntoView();
        });
      }
      link(edit,"Edit target ↓","#search");
    }
    if (c.factor!=null) {
      const {test,fit} = c.summary;
      const delta = test.corrected_mae-test.mae;
      const note = el(sheet,"p",null,"wb-verdict");
      el(note,"strong",delta>0 ? "Higher error after fitting" : delta<0 ? "Lower error after fitting" : "Unchanged error",
        delta>0 ? "outside" : "within");
      note.append(" · Mean absolute error on "+test.n+" later windows changed from "+
        fmt(test.mae)+" to "+fmt(test.corrected_mae)+" "+c.unit+".");
      el(sheet,"p","Fitted ×"+fmt(c.factor)+" on "+fit.n+" earlier windows. Training error "+fmt(fit.mae)+
        " → "+fmt(fit.corrected_mae)+" "+c.unit+". The proposal stays unchanged.");
    } else if (c.summary.check) {
      el(sheet,"p",c.summary.check.n+" check"+(c.summary.check.n===1?"":"s")+" · Mean absolute difference "+
        fmt(c.summary.check.mae)+" "+c.unit+". No fitted factor.");
    }
    if (c.excluded) el(sheet,"p",c.excluded+" of "+c.trials.length+
      " windows excluded. At least one torque current reading was negative under positive voltage.","outside");
    el(sheet,"small",c.limitation);
    const audit = el(sheet,"details");
    el(audit,"summary","Trial values and model inputs");
    el(audit,"p",Object.entries(c.inputs).map(([k,v])=>words(k)+" "+fmt(v)).join(" · "));
    if (c.signals) {
      el(audit,"p",c.signals.join(" · "));
      el(audit,"small","Q17 SHA-256 "+c.sha256);
    }
    let trialIndex = 0;
    for (const r of c.trials) {
      const trial = el(audit,"div",null,"wb-trial");
      el(trial,"strong",label(r.split)+" · "+r.locator);
      if (r.voltage_v!=null) el(trial,"small",fmt(r.voltage_v)+" V · "+fmt(r.torque_a)+" A torque current");
      const entries = ["Observed "+fmt(r.observed)];
      if (r.modeled!=null) entries.push("Modeled "+fmt(r.modeled)+" (Δ "+fmt(r.error)+")");
      if (r.corrected!=null) entries.push("Corrected "+fmt(r.corrected)+" (Δ "+fmt(r.corrected_error)+")");
      el(trial,"div",entries.join(" · ")+" "+c.unit);
      if (r.split===counted?.split) {
        const decision = counted.decisions[trialIndex++];
        el(trial,"small",Object.entries(decision).map(([key,ok])=>label(key)+(ok?" inside":" outside")).join(" · "));
      }
    }
  }
  return cases;
}

function results() {
  const audited = historicalChecks();
  $("url").hidden = true;
  const {scenario:s,filters:f,pins} = state;
  const combined = f.metric?.startsWith("cad-") && bands(f).length>1;
  $("cad-handoff").hidden = !combined;
  if (combined) $("single-axis").textContent = "Export for Agent FRC · "+metricName(f.metric)+" only";
  const root = $("results");
  root.replaceChildren();
  const matches = ranked(state,db);
  const shown = matches.slice(0,s.limit ?? 5);
  $("summary").textContent = matches.length ? "Showing "+shown.length+" of "+matches.length+" references · "+pins.length+" pinned" :
    "No matching evidence. Try all seasons, remove a filter or widen the tolerance.";
  if (matches.length) {
    el(root,"p",f.metric?.startsWith("cad-") ?
      "Geometry leads only. Axis targets use one component and pose per reference. Inspect the frame and scale before checking physical fit." :
      f.metric ? "Each metric uses its nearest sample. More near values rank first in each group, then smaller gaps. Endpoints and intervals cannot verify performance between samples." :
      "Similarity rewards matching categories and small differences. Unknowns score zero. Ranges earn half credit. A similar rate may still fall short.","muted");
  }
  for (const hit of shown) {
    const row = hit.row;
    const card = el(root,"article",null,"sheet wb-card");
    const head = title(card,row);
    const pinned = pins.includes(row.id);
    const pin = button(head,pinned ? "Unpin" : "Pin",()=>{
      togglePin(row);
      document.getElementById("pin-"+row.id)?.focus({preventScroll:true});
    });
    pin.id = "pin-"+row.id;
    pin.disabled = pins.length === 3 && !pinned;
    if (f.metric) {
      el(card,"h3",hit.status);
      for (const trial of hit.trials) {
        const unit = db.metrics[trial.band.metric].unit;
        el(card,"p",metricName(trial.band.metric)+" · "+trial.status+
          (trial.rows.length ? " · gap "+fmt(trial.gap)+" "+unit : ""));
        for (const o of trial.rows) observation(card,o,unit,trial.band,trial.band.metric===f.metric ? row : null);
      }
    } else {
      const keys = Object.keys(s.task);
      el(card,"h3",(hit.score*100).toFixed(1)+"% similar · "+hit.known+"/"+keys.length+" known"+(hit.known < keys.length ? " · partial" : "")+(hit.option.piece ? " · "+hit.option.piece : ""));
      const bar = el(card,"meter");
      bar.value = hit.score;
      bar.setAttribute("aria-label","Task similarity");
      const list = el(card,"dl");
      for (const key of keys) {
        el(list,"dt",label(key)+" · "+display(s.task[key]));
        detail(el(list,"dd"),hit.details[key]);
      }
    }
    if (audited.some(c=>c.id===row.id && c.motion_metric===f.metric))
      link(card,"Check all trials against this band ↑","#check-"+row.id.replace("/","-"));
    evidence(card,row);
  }
  if (pins.length) link(root,"Compare pinned references ↓","#compare");
  comparison();
}
function compareHardware(body,rows,s,sample) {
  if (!["drive","intake"].includes(s.mechanism)) return;
  for (const [key,name,unit] of [["radius_m","Radius","m"],["reduction","Reduction","motor turns/output turn"]]) {
    const tr = el(body,"tr");
    const th = el(tr,"th",name+" · "+unit);
    el(th,"div",fmt(sample.inputs[key]));
    for (const row of rows) {
      const td = el(tr,"td");
      const match = hardware(row,s.mechanism,key,state.filters.metric);
      if (!match) {
        el(td,"span","No unambiguous compatible value","muted");
        continue;
      }
      const {value,metric,obs} = match;
      observation(td,obs,db.metrics[metric].unit);
      if (key === "radius_m") el(td,"div","Diameter ÷ 2 = "+fmt(value)+" m");
      const axis = s.model[key];
      if ([axis].flat().includes(value)) el(td,"small","Already in model");
      else button(td,"Try "+fmt(value)+(key==="radius_m" ? " m" : "∶1"),()=>{
        const replacement = Array.isArray(axis) ? axis.map(v=>v===sample.inputs[key] ? value : v) : value;
        load({...state,scenario:{...s,model:{...s.model,[key]:replacement}}});
        $("lab-"+key).focus();
      });
    }
  }
}
function comparison() {
  const {scenario:s,filters:f,pins} = state;
  const root = $("references");
  root.replaceChildren();
  $("jump").textContent = "Compare ("+pins.length+")";
  if (!pins.length) {
    el(root,"p","Pin up to three references from the archive to compare them with your proposal.");
    link(root,"Find evidence ↑","#search");
    return;
  }
  const rows = pins.map(id=>db.rows.find(r=>r.id===id));
  const fields = rows.map(r=>{
    const options = r.tasks.filter(t=>t.kind === s.mechanism && (!f.piece || t.piece===f.piece));
    return options.map(t=>({...compare(s.task,s.tolerances,t.fields),...t})).sort((a,b)=>b.score-a.score)[0];
  });
  el(root,"p","Pins stay visible outside filters. Adopt changes a task target. Try replaces a model input wherever the selected value is used. Check shaft, calibration and load before reuse.");
  const wrap = el(root,"div",null,"sheet scroll");
  wrap.tabIndex = 0;
  wrap.setAttribute("role","region");
  wrap.setAttribute("aria-label","Proposal and reference values");
  const table = el(wrap,"table");
  const header = el(el(table,"thead"),"tr");
  el(header,"th","Your proposal");
  for (const [i,row] of rows.entries()) {
    const th = el(header,"th");
    title(th,row);
    if (fields[i]?.piece) el(th,"div","Compared piece · "+fields[i].piece);
    button(th,"Remove",()=>togglePin(row));
  }
  const body = el(table,"tbody");
  const proposal = calculate(s);
  if (proposal) {
    const sample = proposal.samples[state.caseIndex] ?? proposal.samples.at(-1);
    compareHardware(body,rows,s,sample);
    const [field,metric,title] = {
      shooter:["speed_m_s","launch-speed","Required exit (m/s)"],
      intake:["surface_m_s","roller-speed","Loaded roller (m/s)"],
      drive:["free_m_s","free-speed","Free speed (m/s)"],
      climber:["lift_s","climb-time","Lift only (s)"],
      elevator:["lift_s","extension-time","Stroke from rest (s)"],
      arm:["loaded_deg_s","angular-free-speed","Horizontal speed (°/s)"],
      turret:["peak_deg_s","turret-speed","Peak slew (°/s)"]
    }[s.mechanism];
    const tr = el(body,"tr");
    const th = el(tr,"th","Calculated · "+title);
    el(th,"div",display(sample.outputs[field] ?? "Unavailable"));
    for (const gap of sample.gaps) el(th,"small",gap);
    for (const row of rows) {
      const td = el(tr,"td");
      el(td,"strong",words(metric));
      const obs = row.observations[metric];
      if (obs) {
        for (const o of obs) observation(td,o,db.metrics[metric].unit);
        el(td,"small","Context only. Check load, timing and reference point.");
      } else el(td,"div","Unknown");
    }
  }
  for (const [key,target] of Object.entries(s.task)) {
    const tr = el(body,"tr");
    const th = el(tr,"th",label(key));
    el(th,"div",display(target)+(typeof target==="number" ? " ± "+fmt(s.tolerances?.[key] ?? defaultTolerance(target)) : ""));
    for (const match of fields) {
      const td = el(tr,"td");
      const d = match?.details[key];
      detail(td,d);
      if (d && !Array.isArray(d.actual) && d.actual !== target) {
        button(td,"Adopt "+display(d.actual),()=>{
          load({...state,scenario:{...s,task:{...s.task,[key]:d.actual}}});
          $("compare").scrollIntoView();
        });
      }
    }
  }
  const jointCAD = f.metric?.startsWith("cad-") && bands(f).length>1;
  const pinned = jointCAD ? rows.map(row=>matchMetrics(row,{...f,basis:undefined})) : [];
  for (const band of bands(f)) {
    const tr = el(body,"tr");
    const unit = db.metrics[band.metric].unit;
    el(tr,"th",metricName(band.metric)+" · "+fmt(band.target)+" ± "+fmt(band.margin)+" "+unit);
    for (const [i,row] of rows.entries()) {
      const td = el(tr,"td");
      const obs = jointCAD ? pinned[i]?.trials.find(t=>t.band.metric===band.metric)?.rows : row.observations[band.metric];
      if (!obs?.length) td.textContent = "Unknown";
      else {
        el(td,"strong",metricMatch(obs,band).status);
        for (const o of obs) observation(td,o,unit,band,band.metric===f.metric ? row : null);
      }
    }
  }
  const tr = el(body,"tr");
  el(tr,"th","What to verify");
  rows.forEach((row,i)=>{
    const td = el(tr,"td");
    const gaps = Object.keys(s.task).filter(k=>!fields[i]?.details[k]?.within);
    el(td,"p",gaps.length ? "Check missing or outside values for "+gaps.map(label).join(", ")+"."
      : "Repeat at full load and check consistency.");
    evidence(td,row);
  });
  el(root,"p","Prototype test · "+db.tests[s.mechanism]);
  link(root,"Back to model ↑","#physics");
}

function shareURL() {
  const {schema,scenario,filters,pins,caseIndex} = state;
  const url = new URL(location.href);
  url.search = "";
  url.hash = "study="+encodeURIComponent(JSON.stringify({schema,scenario,filters,pins,caseIndex}));
  return url.href;
}
function fromURL() {
  if (!location.hash.startsWith("#study=")) return;
  try {
    if (location.hash.length > 64000) throw Error("Link too large. Import the study file.");
    load(JSON.parse(decodeURIComponent(location.hash.slice(7))));
    notify("Scenario restored. Calculations use this version of the workbench.");
  } catch (err) { notify("Could not restore link. "+err.message); }
}
async function start() {
  const response = await fetch("../data/workbench.json");
  if (!response.ok) throw Error("No evidence file.");
  db = await response.json();
  // Invalid inputs keep the last valid chart visible. Do not let users
  // save or share it as though it represented the unfinished edit.
  const guard = () => {
    const invalid = !!$("workspace").querySelector('[aria-invalid="true"]');
    for (const id of ["share","export","request","single-axis","example-check"]) $(id).disabled = invalid;
    $("validation").hidden = !invalid;
    if (invalid) $("url").hidden = true;
  };
  new MutationObserver(guard).observe($("workspace"),{
    attributes:true,attributeFilter:["aria-invalid"],childList:true,subtree:true
  });
  for (const kind in db.presets) button($("families"),kind,()=>preset(kind));
  $("example-check").onclick = ()=>{
    const filters = {...state.filters,metric:"roller-angular-speed",target:175,margin:5};
    delete filters.extra;
    load({...state,filters});
    $("checks").scrollIntoView();
  };
  $("open").onclick = ()=>$("file").click();
  $("file").onchange = async event=>{
    const file = event.target.files[0];
    event.target.value = "";
    if (!file) return;
    try {
      if (file.size > 4*1024*1024) throw Error("Use a JSON file under 4 MiB.");
      load(JSON.parse(await file.text()));
      notify("Loaded "+file.name+". Recomputed from inputs.");
    } catch (err) { notify("Import failed. "+err.message); }
  };
  function saveStudy(primaryOnly) {
    const refs = state.pins.map(id=>({id,sources:db.rows.find(r=>r.id===id).sources.filter(u=>u.startsWith("https://"))})).filter(r=>r.sources.length);
    if (!state.scenario.before) notify("Set Before year for Agent FRC. This file searches all seasons.");
    const filters = {...state.filters};
    if (primaryOnly) delete filters.extra;
    download({...state,filters,refs,results:calculate(state.scenario)},primaryOnly ? "workbench-primary" : "workbench");
  }
  $("export").onclick = ()=>saveStudy(false);
  $("single-axis").onclick = ()=>saveStudy(true);
  $("request").onclick = ()=>download(state.scenario,"design-fit");
  $("share").onclick = async ()=>{
    const url = shareURL();
    notify("Link contains task, model, filters and pins. Share only public assumptions.");
    try { await navigator.clipboard.writeText(url); $("notice").prepend("Copied. "); }
    catch {
      $("url").hidden = false;
      $("url").value = url;
      $("url").select();
    }
  };
  $("reset").onclick = ()=>preset(state.scenario.mechanism);
  const bar = document.querySelector(".bar");
  const menu = button(bar,"Menu",()=>menu.setAttribute("aria-expanded",bar.classList.toggle("expanded")));
  menu.className = "wb-menu";
  menu.setAttribute("aria-expanded","false");
  preset("shooter");
  $("workspace").hidden = false;
  fromURL();
  addEventListener("hashchange",fromURL);
}
start().catch(err=>notify("Workbench unavailable. Serve the built site over HTTP and reload. "+err.message));
