import {projectBrowser} from "./projects.mjs";
import {fitGaps,nextCheck,familyCheck} from "./fit-check.mjs";
import {same} from "./engineering.mjs";
import {investigation,lessonRequest} from "./learn.mjs";
import {choices,choiceName} from "./choices.mjs";
import {journal} from "./journal.mjs";
import {assembly} from "./assembly.mjs";
import {notebook} from "./notebook.mjs";
import {validate,searchTask,layouts,riggingExample} from "./state.mjs";
import {exampleBounds,factors,exampleProject,synthesis,descending,rejectionGroups} from "./project.mjs";
import {guidance,outputs,explain} from "./help.mjs";
import {describe,fields,goals,installTips,tolerance} from "./tips.mjs";
import {criteria,compareTrade} from "./trade.mjs";
import {checks, bandCounts, restore, ranked, compare, matchMetrics, metricMatch, defaultTolerance, hardware, siblings, bands, spans, exampleQueries, exampleFilters, evidenceLabels, evidenceOf, fitRequest} from "./state.mjs";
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
const basis = {team:"Team source", observer:"Observer", inference:"Inference", record:"Record"};
// The archive's "Reported" category also includes specs and estimates.
const metricNote = key => db.metrics[key].note.replace(/^Reported · (Reported )?/,"");
const display = v => Array.isArray(v) ? v.map(display).join(typeof v[0] === "number" ? "–" : " / ") :
  typeof v === "number" ? fmt(v) : v;
let db, state, robot, journalPanel, projects;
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
function download(value, name, extension="json") {
  const blob = new Blob(extension==="md"?[value]:[JSON.stringify(value,null,2)+"\n"],{type:extension==="md"?"text/markdown":"application/json"});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name+"."+extension;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href),1000);
}
function saveStudy(primaryOnly) {
  const refs = state.pins.map(id=>({id,sources:db.rows.find(r=>r.id===id).sources.filter(u=>u.startsWith("https://"))})).filter(r=>r.sources.length);
  if (!state.scenario.before) notify("Set Before year for Agent FRC. This file searches all seasons.");
  const filters = {...state.filters};
  if (primaryOnly) {
    delete filters.targets;
    if (filters.metric?.startsWith("cad-")) delete filters.extra;
  }
  const scenario=fitRequest(state.scenario,filters);
  download({...state,scenario,filters,refs,results:calculate(scenario)},primaryOnly ? "workbench-primary" : "workbench");
}

function excluded(row,s=state.scenario) {
  return row.season >= (s.before??10000) || !(s.grades??["A","B","C"]).includes(row.grade);
}
function pinLabel(id,s=state.scenario) {
  return id+(excluded(db.rows.find(row=>row.id===id),s)?" · Outside scope":"");
}
function hasDecision() {
  const p=state.project;
  return state.trade?.choice || p?.choice || p?.risk || p?.plan || p?.evidence || p?.shortlist?.length;
}
function differences(a,b) {
  return [...new Set([...Object.keys(a),...Object.keys(b)])].filter(k=>!same(a[k],b[k]))
    .map(k=>label(k)+" "+(display(a[k])??"none")+" → "+(display(b[k])??"none"));
}

// Keep applied inputs intact until the student authorizes the change.
function propose(input,after=()=>{}) {
  const next=restore(input,db);
  const old=state.project, revised=next.project;
  const choice=old?.choice??state.trade?.choice;
  const clears=[];
  if (choice && !same(choice,revised?.choice??next.trade?.choice)) {
    const row=old && synthesis(state.scenario,old,calculate).chosen;
    clears.push(row?"Case "+(row.index+1)+" and its reason":"trade decision and reason");
  }
  for (const [key,name] of [["plan","prototype plan"],["evidence","trial notes"],["risk","risks"],["shortlist","shortlist"]])
    if (old?.[key] && !revised?.[key]) clears.push(name);
  const pins=next.pins.filter(id=>excluded(db.rows.find(row=>row.id===id),next.scenario));
  const {model,task,tolerances,...scope}=state.scenario;
  const {model:m,task:t,tolerances:tol,...other}=next.scenario;
  const changes=[...differences(scope,other),...differences(task,t),...differences(tolerances??{},tol??{}),
    ...differences(model??{},m??{}),...differences(old?.axes??{},revised?.axes??{}),
    ...differences(old?.robustness??{},revised?.robustness??{})];
  if (old && revised) {
    const settings=({profiles,maxMotors,limit,weight})=>({profiles,maxMotors,limit,weight});
    changes.push(...differences(settings(old),settings(revised)));
  }
  if (next.trade?.choice) changes.push("New trade · "+next.trade.choice.motors+" motors · "+next.trade.choice.reduction+"∶1");
  const apply=()=>{
    load(next);
    after();
    if (clears.length) {
      const message="Cleared "+clears.join(", ")+".";
      notify(message);
      const panel=document.querySelector("[data-step]:not([hidden])");
      const status=el(panel,"p",message,"decision-status");
      status.setAttribute("role","status");
      panel.prepend(status);
    }
  };
  if (!clears.length && !pins.some(id=>!excluded(db.rows.find(row=>row.id===id)))) return apply();
  const modal=el(document.querySelector(".bench"),"dialog",null,"sheet trade-box impact");
  modal.setAttribute("aria-labelledby","impact-title");
  el(modal,"h2","Review this change").id="impact-title";
  el(modal,"p",changes.join(" · ")||"Replace the current decision.");
  if (clears.length) el(modal,"strong","Will clear "+clears.join(", ")+".");
  if (choice) el(modal,"p",choice.reason);
  if (next.project?.choice) el(modal,"p","New reason · "+next.project.choice.reason);
  if (pins.length) el(modal,"p","Outside scope · "+pins.join(", ")+". Kept for context only.","outside");
  if (state.notebook) el(modal,"p","Recorded runs remain under their original conditions.");
  if (state.study?.stage==="preliminary" && (!same(scope,other)||!same(task,t)||!same(tolerances,tol)))
    el(modal,"p","Changing scope requires a new conceptual review.");
  const actions=el(modal,"div",null,"wb-row");
  button(actions,"Cancel",()=>modal.close());
  button(actions,"Export then apply",()=>{saveStudy(false); modal.close("apply");});
  button(actions,"Apply change",()=>modal.close("apply"));
  modal.onclose=()=>{
    modal.remove();
    if (modal.returnValue==="apply") apply();
    else render();
  };
  modal.showModal();
  modal.scrollTop=0;
}

function load(input) {
  const next = restore(input,db);
  calculate(next.scenario);
  state = next;
  $("generator").replaceChildren();
  notify();
  render();
}
let sampleSnapshot;
function preset(kind) {
  const scenario = structuredClone(db.presets[kind]);
  load({schema:"workbench/v1",scenario,project:exampleProject(scenario)});
  sampleSnapshot = JSON.stringify(state);
}
function chooseSample(kind) {
  const pending = $("workspace").querySelector('[aria-invalid="true"],[data-pending]');
  if (!pending && JSON.stringify(state) === sampleSnapshot) return preset(kind);
  const modal=el(document.querySelector(".bench"),"dialog",null,"sheet trade-box impact");
  modal.setAttribute("aria-labelledby","sample-title");
  el(modal,"h2","Load the "+label(kind)+" sample?").id="sample-title";
  el(modal,"p","This replaces your current project, including your edits and pinned robots.");
  if (pending) el(modal,"p","To keep your changes, cancel and finish editing before you export.");
  const actions=el(modal,"div",null,"wb-row");
  button(actions,"Cancel",()=>modal.close());
  if (!pending) button(actions,"Export study and load sample",()=>{saveStudy(false); modal.close("load");});
  button(actions,"Replace project",()=>modal.close("load"));
  modal.onclose=()=>{
    modal.remove();
    if (modal.returnValue==="load") preset(kind);
  };
  modal.showModal();
}
function render() {
  document.querySelector(".decision-status")?.remove();
  const s = state.scenario;
  for (const b of $("families").children) b.setAttribute("aria-pressed",b.textContent === s.mechanism);
  controls();
  define();
  physics();
  results();
}
function physics() {
  tradePanel();
  $("physics").replaceChildren();
  const s = state.scenario;
  if (!s.model) {
    el($("physics"),"p","Task only. Add example model assumptions to explore a calculated proposal.");
    button($("physics"),"Add model",() => {
      const example = structuredClone(db.presets[s.mechanism]);
      const task = {...s.task};
      for (const field of db.needs[s.mechanism]) task[field] ??= example.task[field];
      propose({...withoutChoice(),scenario:{...s,task,model:example.model}});
    });
    return;
  }
  mountPhysics($("physics"),structuredClone(s),(next,index) => {
    if (hasDecision() && !same(next,state.scenario)) {
      propose({...withoutChoice(),scenario:next,caseIndex:index});
      return;
    }
    state.caseIndex = index;
    inputHelp();
    // Preserve independently edited search fields across slider changes.
    state.scenario = {...state.scenario,model:next.model,task:{...state.scenario.task,...next.task}};
    controls();
    define();
    tradePanel();
    results();
  },state.caseIndex);
  inputHelp();
}

function inputHelp() {
  if ($("physics").querySelector(".lab-control input[data-tip]")) return;
  describe($("physics").querySelector("select"),"Choose one combination of model inputs to inspect its predicted motion and performance.");
  for (const label of $("physics").querySelectorAll("label[for]")) {
    const key = label.htmlFor.slice(4);
    $(label.htmlFor).setAttribute("aria-describedby","lab-error");
    for (const input of label.parentElement.querySelectorAll("input")) describe(input,guidance[key]);
  }
  if (!$("physics").querySelector(".lab-title .wb-help")) explain($("physics").querySelector(".lab-title"),"How do cases work?",
    "Each case combines one value per input. Gaps flag a failed or unverified requirement. See the notes below the chart. A dot marks a sweep. Editing a marked value changes every case using it. Type a precise value or drag the slider. Required inputs are positive except for permitted zero values and signed rise. The plots are predictions. Inspect gaps before choosing a prototype.");

}

function select(parent,title,options,value,action) {
  const wrap = el(parent,"label",title);
  const input = el(wrap,"select");
  describe(input,fields[title]);
  for (const [k,v] of options) input.add(new Option(v,k));
  input.value = value ?? "";
  input.onchange = () => action(input.value);
  return input;
}
function field(parent,title,value,action,type="number") {
  const wrap = el(parent,"label",title);
  const input = el(wrap,"input");
  describe(input,title.startsWith("±") ? tolerance : fields[title]);
  input.type = type;
  if (type === "number") input.step = "any";
  input.value = value ?? "";
  const commit=() => update(input,copy => {
    if (input.validity.badInput) throw Error("Enter a number.");
    action(copy,input.value === "" ? undefined : type === "number" ? input.valueAsNumber : input.value);
  });
  input.oninput=()=>{
    if ((hasDecision() || state.pins.length) && (input.closest("#brief") || ["Before year","Show up to"].includes(title)))
      input.dataset.pending="yes";
    else commit();
  };
  input.onchange=()=>{
    if (input.dataset.pending) {
      delete input.dataset.pending;
      commit();
    }
  };
  return input;
}
function clearScope(s) {
  delete s.evidence;
  delete s.evidence_metrics;
}
function update(input,action) {
  try {
    const copy = structuredClone(state);
    action(copy);
    if (state.filters.evidence) clearScope(copy.scenario);
    copy.scenario=fitRequest(copy.scenario,copy.filters);
    if (same(copy,state)) { input?.removeAttribute("aria-invalid"); checkErrors(); notify(); return; }
    const taskChanged=!same(copy.scenario.task,state.scenario.task);
    const scopeChanged=copy.scenario.evidence!==state.scenario.evidence ||
      !same(copy.scenario.evidence_metrics,state.scenario.evidence_metrics);
    if (taskChanged || scopeChanged) {
      if (copy.trade) delete copy.trade.choice;
      clearProjectChoice(copy);
      for (const key of Object.keys(copy.filters.targets??{}))
        if (!(key in copy.scenario.task)) delete copy.filters.targets[key];
    }
    if (!same(copy.scenario,state.scenario) || !same(copy.project,state.project)) {
      if ((hasDecision() && (taskChanged || scopeChanged || !same(copy.project,state.project))) || state.pins.some(id=>{
        const row=db.rows.find(row=>row.id===id);
        return excluded(row,copy.scenario) && !excluded(row);
      })) return propose(copy);
    }
    state = restore(copy,db);
    input?.removeAttribute("aria-invalid"); notify();
    checkErrors();
    if (taskChanged || scopeChanged) controls();
    if (input?.closest("#brief") || taskChanged) physics();
    results();
  } catch (err) {
    input?.setAttribute("aria-invalid","true");
    if (input?.closest("#brief")) notify(err.message);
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
function taskSearch(root,s,f) {
  const numbers=Object.entries(s.task).filter(([,v])=>typeof v==="number");
  if (!numbers.length) return;
  el(root,"h3","Search targets");
  el(root,"p","Values follow Define until you edit them here. Changing the search leaves your requirements alone.");
  explain(root,"How do tolerances work?","For 100 mm ± 5 mm, look for 95–105 mm. Leave ± blank for 10% of the search target or 0.01, whichever is larger. Clear a target to follow Define again.");
  for (const [key,value] of numbers) {
    const pair=el(root,"div",null,"wb-pair");
    const target=field(pair,label(key),f.targets?.[key]??value,({filters},v)=>{
      if (v===undefined || v===value) {
        if (filters.targets) delete filters.targets[key];
        if (!Object.keys(filters.targets??{}).length) delete filters.targets;
      } else (filters.targets??={})[key]=v;
    });
    describe(target,"Look for this value in past robots. Clear it to follow Define. "+guidance[key]);
    const tol=field(pair,"± Tolerance",s.tolerances?.[key],({scenario},v)=>{
      put(scenario.tolerances??={},key,v);
      if (!Object.keys(scenario.tolerances).length) delete scenario.tolerances;
    });
    tol.setAttribute("aria-label","± "+label(key));
    const note=el(root,"small",null,"target-source");
    function sync() {
      const override=state.filters.targets?.[key];
      note.textContent=override===undefined?"":"Search only · Define uses "+value;
      tol.placeholder="Auto · "+fmt(defaultTolerance(override??value));
    }
    target.addEventListener("input",sync);
    target.addEventListener("blur",()=>{
      if (!target.value && !target.hasAttribute("aria-invalid")) target.value=value;
    });
    sync();
  }
  button(root,"Use task values and auto tolerances",()=>{
    delete state.filters.targets;
    delete state.scenario.tolerances;
    controls();
    results();
  });
}
function controls() {
  const {scenario:s,filters:f} = state;
  const root = $("controls");
  root.replaceChildren();
  const metric = f.metric;
  const opts = Object.entries(db.metrics).sort().map(([k,m])=>
    [k,metricName(k)+" ("+m.unit+")"+(m.category && m.category!=="Reported" ? " · "+m.category : "")]);
  select(root,"Compare by",[["","Task similarity · "+s.mechanism],...opts],metric,k=>{
    update(null,copy=>{
      const f = copy.filters;
      for (const key of ["metric","target","margin","extra"]) delete f[key];
      if (k) {
        const first = db.rows.flatMap(r=>r.observations[k] ?? [])[0];
        const target = first?.value_si_or_deg ?? 1;
        Object.assign(f,{metric:k,target,margin:Number(fmt(defaultTolerance(target)))});
      } else delete f.evidence;
    });
    controls();
  });
  const issue = el(root,"p",null,"wb-error");
  issue.id = "issue";
  issue.setAttribute("role","alert");
  if (metric) {
    const unit = db.metrics[metric].unit;
    const pair = el(root,"div",null,"wb-pair");
    describe(field(pair,"Target ("+unit+")",f.target,(copy,v)=>copy.filters.target=v),
      "The "+metricName(metric)+" you want to find in past robots. "+metricNote(metric));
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
      describe(target,"Also compare "+metricName(key)+". Leave blank to skip this measurement. "+metricNote(key));
      margin.disabled = !target.value;
      target.addEventListener("input",()=>{ margin.disabled = !target.value; });
    }
    el(root,"p",metric+" · Across all families. Starting values use an archive example where available. "+metricNote(metric));
  } else {
    el(root,"p","Task similarity compares requirements. Choose a metric under Compare by to find observed results, commands or estimates.");
    taskSearch(root,s,f);
  }
  el(root,"h3","Evidence filters");
  if (s.evidence && !f.evidence) {
    el(root,"p","Design evidence · "+evidenceLabels[s.evidence]+" · "+(s.evidence_metrics?.join(", ")??"any metric")+". Clear this scope to choose a new filter.");
    button(root,"Clear design evidence",()=>update(null,copy=>clearScope(copy.scenario)));
  } else if (metric) select(root,"Value evidence",[["","All values"],...Object.entries(evidenceLabels)],f.evidence,
    v=>update(null,copy=>put(copy.filters,"evidence",v)));
  if (s.evidence) el(root,"p","Fit requires matching values for each selected metric. Changing evidence requires a fresh conceptual review.");
  const scope = el(root,"div",null,"wb-pair");
  field(scope,"Before year",s.before,(copy,v)=>put(copy.scenario,"before",v)).placeholder = "All";
  field(scope,"Show up to",s.limit,(copy,v)=>put(copy.scenario,"limit",v)).placeholder = "5";
  const grades = el(root,"fieldset");
  el(grades,"legend","Mechanism grade");
  for (const g of "ABCDE") {
    const wrap = el(grades,"label");
    const check = el(wrap,"input");
    check.type = "checkbox";
    describe(check,"Include grade "+g+" mechanisms with "+({A:"measured performance under stated conditions",B:"repeated success",C:"demonstrated operation",D:"design documentation",E:"inferred evidence"})[g]+". Keep at least one grade checked.");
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
  for (const [key,title,choices] of [["basis","Source",Object.entries(basis)],["piece","Game piece",options("piece")],["type","Design type",options("type")]]) {
    select(root,title,[["","Any"],...choices],f[key],v=>update(null,copy=>put(copy.filters,key,v)));
  }
  const actions=el(root,"div",null,"wb-row");
  link(actions,"Edit requirements in Define","#define");
  button(actions,"Clear filters",()=>{
    const next=structuredClone(state);
    next.filters={};
    clearScope(next.scenario);
    if (s.evidence) {
      clearProjectChoice(next);
      if (next.trade) delete next.trade.choice;
    }
    delete next.scenario.tolerances;
    delete next.scenario.before;
    delete next.scenario.grades;
    propose(next);
  });
}
function shapeControl(parent,s) {
  const tasks=db.rows.flatMap(row=>row.tasks);
  const shapes=[...new Set(tasks.flatMap(t=>t.fields.shape?.actual??[]))].sort();
  const relevant=shapes.filter(k=>tasks.some(t=>t.kind===s.mechanism && [t.fields.shape?.actual].flat().includes(k)));
  const name=k=>k==="torus"?"Torus · ring / Note":k==="annulus"?"Annulus · flat ring":label(k);
  const choices=[["","Any shape"],...relevant.map(k=>[k,name(k)]),
    ...shapes.filter(k=>!relevant.includes(k)).map(k=>[k,name(k)+" · other uses"]),["custom","Other · type a shape"]];
  const selected=s.task.shape??"";
  const pick=select(parent,"Shape",choices,selected && !shapes.includes(selected)?"custom":selected,v=>{
    custom.parentElement.hidden=v!=="custom";
    custom.value=v==="custom"?"":v;
    if (v==="custom") custom.focus();
    ring.hidden=!isRing(v);
    custom.dispatchEvent(new Event("input"));
    custom.dispatchEvent(new Event("change"));
  });
  pick.id="piece-shape";
  const custom=field(parent,"Custom shape",selected,({scenario},v)=>put(scenario.task,"shape",v),"text");
  custom.parentElement.hidden=pick.value!=="custom";
  el(parent,"small",(relevant.length?"Archive shapes for "+s.mechanism+" · "+relevant.map(name).join(", ")+".":"No shape recorded for this family.")+
    " Shape affects task similarity. Update mass and dimensions separately."+
    (s.mechanism==="shooter"?" Flight assumes a point with no drag or spin.":""));
  const isRing=v=>s.mechanism==="shooter" && ["torus","annulus"].includes(v);
  const ring=el(parent,"div",null,"ring-help");
  ring.hidden=!isRing(selected);
  el(ring,"p","Review any old sphere diameter. Enter the ring’s outer and inner diameters below for search. Only Diameter affects the simple opening check. Clear it or replace it with a justified projected width. Test actual fit.");
  button(ring,"Clear diameter and tolerance",()=>{
    update(null,copy=>{
      delete copy.scenario.task.diameter_mm;
      if (copy.scenario.tolerances) delete copy.scenario.tolerances.diameter_mm;
    });
    define();
  });
}
function taskControls(root,s) {
  el(root,"h3","Task & piece");
  const more = document.createElement("details");
  el(more,"summary","More task fields");
  const first=s.mechanism==="shooter"?["shape","diameter_mm","outer_diameter_mm","inner_diameter_mm"]:[];
  for (const key of new Set([...first,...Object.keys(s.task),...db.text,...db.numeric])) {
    const parent = key in s.task || first.includes(key) ? root : more;
    if (key==="shape") {
      shapeControl(parent,s);
      continue;
    }
    const isText = db.text.includes(key);
    const pair = el(parent,"div");
    const input = field(pair,label(key),s.task[key],({scenario},v)=>{
      put(scenario.task,key,v);
      if (v === undefined && scenario.tolerances) delete scenario.tolerances[key];
    },isText ? "text" : "number");
    describe(input,guidance[key]);
    if (isText) {
      const values = db.rows.flatMap(r=>r.tasks.flatMap(t=>t.fields[key]?.actual ?? []));
      const list = el(pair,"datalist");
      list.id = key+"-list";
      input.setAttribute("list",list.id);
      for (const value of [...new Set(values)].sort()) el(list,"option",value);
    }
  }
  root.append(more);
}

function title(parent,row) {
  const head = el(parent,"div",null,"wb-row");
  el(head,"span",row.team,"bumper");
  const info = el(head,"div");
  link(info,row.season+" · "+row.name,"../"+row.season+"/"+row.team+"/#"+row.id.split("/")[1]);
  el(info,"div","Mechanism grade "+row.grade+" · "+(row.pieces.join(", ") || "No piece listed"),"muted");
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
function valueLabel(parent,o) {
  const key = evidenceOf(o);
  el(parent,"span",evidenceLabels[key],"wb-evidence "+key);
}
function observation(parent,o,unit,band,row) {
  const cad = o.fact.cad;
  const kind = db.metrics[o.metric]?.category;
  const category = cad ? "CAD inference" : (kind && kind !== "Reported" ? kind+" · " : "")+basis[o.fact.basis];
  const line = el(parent,"p");
  valueLabel(line,o);
  el(line,"strong",(o.approximate ? "≈ " : "")+fmt(o.value_si_or_deg)+" "+unit+
    (o.endpoint_or_bound ? " · bound" : ""));
  if (band) {
    const delta = o.value_si_or_deg-band.target;
    const near = metricMatch([o],band).order<=1;
    el(line,"span"," · Δ "+(delta>0?"+":"")+fmt(delta)+" "+unit+" · "+(near?"inside":"outside"),near?"within":"outside");
  }
  el(line,"br");
  el(line,"small",category);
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
  $("check-scope").textContent = "Design · "+s.mechanism+" / Archive check · "+label(kind)+" · Grades "+grades.join(", ")+
    (s.before ? " · Before "+s.before : " · All seasons")+" · "+gap;
  if (kind!==s.mechanism) button(root,"Return to "+s.mechanism+" task search",()=>{
    update(null,copy=>{
      for (const k of ["metric","target","margin","extra","evidence"]) delete copy.filters[k];
    });
    controls();
    jumpTo($("checks"));
  });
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
  projectPanels();
  $("url").hidden = true;
  const {scenario:s,filters:f,pins} = state;
  const combined = f.metric?.startsWith("cad-") && bands(f).length>1;
  const custom=Object.keys(f.targets??{}).length>0;
  $("cad-handoff").hidden = !combined && !custom && !s.evidence;
  const changes=[custom&&"the requirements from Define",combined&&"only the primary CAD axis"].filter(Boolean);
  $("handoff-note").textContent="Export study keeps your full search. "+
    (changes.length?"The Agent FRC copy uses "+changes.join(" and ")+". ":"")+
    (s.evidence?"Both files keep "+evidenceLabels[s.evidence]+" (requires value-evidence support). ":"")+
    "Set Before year in Research for handoff.";
  const root = $("results");
  root.replaceChildren();
  const task=searchTask(s,f);
  const matches = ranked(state,db);
  const shown = matches.slice(0,s.limit ?? 5);
  const references = layouts(state,db);
  $("summary").textContent = matches.length ? "Showing "+shown.length+" of "+matches.length+" references · "+pins.length+" pinned" :
    references.length ? "No ranked matches. Layout references are available below." :
    f.evidence ? "No matching values under “"+evidenceLabels[f.evidence]+"”. Try All values or change the metric." :
    "No matching evidence. Try all seasons or remove a filter.";
  if (f.evidence && matches.length) $("summary").textContent+=" · "+evidenceLabels[f.evidence];
  if (f.metric) el(root,"p","Observed comes from logs or video. Reported results describe what a source says happened. Commands and estimates don’t prove performance. Grades cover the whole mechanism.");
  if (references.length) {
    const box = el(root,"details",null,"sheet");
    el(box,"summary","Grade E · Layout references ("+references.length+")");
    el(box,"p","Grouped by mechanism, without similarity scores. Check the linked sources before using a layout."+
      (s.mechanism==="intake" ? " Guides and storage show piece handling. Pickup may be unverified." : ""));
    for (const row of references) {
      const item = el(box,"article",null,"wb-card");
      title(item,row);
      cite(el(item,"p",row.layout),row.sources);
    }
  }
  if (!f.metric) {
    const counts = Object.fromEntries(db.families[s.mechanism].map(type=>
      [type,matches.filter(hit=>hit.row.types.includes(type)).length]));
    const check = familyCheck(s.mechanism,counts,
      matches.filter(hit=>hit.recommendation.families.includes("guided-elevator")).length);
    const advice = el(root,"div",null,"sheet fit-advice");
    const clean = matches.find(hit=>!hit.recommendation.conflicts);
    if (!clean) el(advice,"strong","Research only. No filtered lead matches a field without a conflict.","outside");
    else if (matches[0]!==clean) {
      el(advice,"strong","The first pick has conflicts. Compare this alternative with "+clean.recommendation.unknowns+" unknown fields.");
      title(advice,clean.row);
    }
    el(advice,"p",check.advice);
    const coverage = el(advice,"details");
    el(coverage,"summary","Family counts across all filtered matches");
    el(coverage,"p",check.counts);
    for (const type of Object.keys(counts)) {
        const example = riggingExample(matches,type,db.families[s.mechanism],task);
        if (!example) continue;
        const {row,recommendation:r} = example;
        const parent = ["cascade-elevator","continuous-elevator"].includes(type) ? advice : coverage;
        const line = el(parent,"p",words(type)+" · "+r.conflicts+" conflicts · "+r.unknowns+" unknown · ");
        link(line,row.season+" "+row.team+" "+row.name,"../"+row.season+"/"+row.team+"/#"+row.id.split("/")[1]);
    }
  }
  if (matches.length) {
    el(root,"p",f.metric?.startsWith("cad-") ?
      "Geometry leads only. Axis targets use one component and pose per reference. Inspect the frame and scale before checking physical fit." :
      f.metric ? "Near means within tolerance. More near values rank first, then smaller gaps. Bounds leave intermediate values unverified. Check load and video timing." :
      "Ranges earn half credit. Base scores deduct one point per conflict and 0.2 per unknown before averaging, then 0.5 for no job family. A lead can move up by resolving conflicts without losing evidence or job coverage. Later picks get 0.5 for a new job family if they have no more conflicts than the remaining leader. A shared tag can hide different designs. Test two alternatives under the same load.","muted");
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
    evidence(card,row);
    pin.id = "pin-"+row.id;
    pin.disabled = pins.length === 3 && !pinned;
    if (f.metric) {
      el(card,"h3",hit.status);
      for (const trial of hit.trials) {
        const unit = db.metrics[trial.band.metric].unit;
        el(card,"p",metricName(trial.band.metric)+" · "+trial.status+
          (trial.rows.length ? " · gap "+fmt(trial.gap)+" "+unit : ""));
        const ordered = trial.nearest ? [trial.nearest,...trial.rows.filter(o=>o!==trial.nearest)] : trial.rows;
        const more = ordered.length>1 && trial.nearest ? el(card,"details") : null;
        if (more) {
          const kinds = new Set(ordered.slice(1).map(evidenceOf));
          const hint = kinds.size===1 && kinds.has(evidenceOf(ordered[0])) ? "" :
            " · "+[...kinds].map(k=>evidenceLabels[k]).join(", ");
          el(more,"summary","Other samples ("+(ordered.length-1)+")"+hint);
        }
        for (const [i,o] of ordered.entries()) observation(i && more ? more : card,o,unit,trial.band,trial.band.metric===f.metric ? row : null);
        if (more) card.append(more);
      }
    } else {
      const keys = Object.keys(task);
      el(card,"h3",(hit.score*100).toFixed(1)+"% similar · "+hit.known+"/"+keys.length+" known"+(hit.known < keys.length ? " · partial" : "")+(hit.option.piece ? " · "+hit.option.piece : ""));
      const bar = el(card,"meter");
      bar.value = hit.score;
      bar.setAttribute("aria-label","Task similarity");
      const r = hit.recommendation;
      el(card,"p","Rank score "+r.score.toFixed(2)+" · "+r.conflicts+" outside · "+r.unknowns+" unknown"+
        (r.novelty ? " · +0.5 for variety" : "")+
        (r.families.length ? " · "+r.families.join(" / ").replaceAll("-"," ") : " · −0.5 for no job family"));
      el(card,"p",nextCheck(fitGaps(task,hit.details),label),r.conflicts ? "outside" : "");
      const list = el(card,"dl");
      for (const key of keys) {
        el(list,"dt",label(key)+" · "+display(task[key]));
        detail(el(list,"dd"),hit.details[key]);
      }
    }
    if (audited.some(c=>c.id===row.id && c.motion_metric===f.metric))
      link(card,"Check all trials against this band ↑","#check-"+row.id.replace("/","-"));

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
      else if (!excluded(row)) button(td,"Try "+fmt(value)+(key==="radius_m" ? " m" : "∶1"),()=>{
        const replacement = Array.isArray(axis) ? axis.map(v=>v===sample.inputs[key] ? value : v) : value;
        propose({...withoutChoice(),scenario:{...s,model:{...s.model,[key]:replacement}}});
        $("lab-"+key).focus();
      });
    }
  }
}
function comparison() {
  const {scenario:s,filters:f,pins} = state;
  const root = $("references");
  root.replaceChildren();
  if (!pins.length) {
    el(root,"p","Pin up to three references from the archive to compare them with your proposal.");
    link(root,"Find evidence ↑","#search");
    return;
  }
  const rows = pins.map(id=>db.rows.find(r=>r.id===id));
  if (Object.keys(f.targets??{}).length) el(root,"p","This comparison uses your requirements from Define. Search-only targets apply in Research.");
  const fields = rows.map(r=>{
    const options = r.tasks.filter(t=>t.kind === s.mechanism && (!f.piece || t.piece===f.piece));
    return options.map(t=>({...compare(s.task,s.tolerances,t.fields),...t})).sort((a,b)=>b.score-a.score)[0];
  });
  el(root,"p","Pins stay visible outside filters. Adopt changes a task target. Try replaces a model input wherever the selected value is used. Check shaft, calibration and load before reuse.");
  const wrap = el(root,"div",null,"sheet scroll");
  if (rows.length>1) {
    const picker = el(root,"div",null,"pin-picker");
    const pick = select(picker,"Compare with",rows.map((row,i)=>[i,row.season+" · "+row.team+" · "+row.name+(excluded(row)?" · Outside scope":"")]),0,
      value=>wrap.dataset.pin=value);
    wrap.dataset.pin = pick.value;
    root.insertBefore(picker,wrap);
  } else wrap.dataset.pin = "0";
  wrap.tabIndex = 0;
  wrap.setAttribute("role","region");
  wrap.setAttribute("aria-label","Proposal and reference values");
  const table = el(wrap,"table");
  const header = el(el(table,"thead"),"tr");
  el(header,"th","Your proposal");
  for (const [i,row] of rows.entries()) {
    const th = el(header,"th");
    title(th,row);
    if (excluded(row)) el(th,"strong","Outside scope · context only","outside");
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
    for (const [index,match] of fields.entries()) {
      const td = el(tr,"td");
      const d = match?.details[key];
      detail(td,d);
      if (!excluded(rows[index]) && d && !Array.isArray(d.actual) && d.actual !== target) {
        button(td,"Adopt "+display(d.actual),()=>{
          propose({...withoutChoice(),scenario:{...s,task:{...s.task,[key]:d.actual}}});
          $("compare").scrollIntoView();
        });
      }
    }
  }
  const jointCAD = f.metric?.startsWith("cad-") && bands(f).length>1;
  const pinned = jointCAD ? rows.map(row=>matchMetrics(row,{...f,basis:undefined,evidence:undefined})) : [];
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

function withoutChoice() {
  const next = structuredClone(state);
  if (next.trade) delete next.trade.choice;
  clearProjectChoice(next);
  return next;
}

function settingError(inputs,message) {
  let first;
  for (const input of inputs) {
    input.removeAttribute("aria-invalid");
    if (!input.disabled && (!input.value || !input.validity.valid)) {
      input.setAttribute("aria-invalid","true");
      first??=input;
    }
  }
  if (first) message.textContent=first.min==="0" ? "Enter a percentage from 0 to "+first.max+"." : "Enter a positive performance limit.";
  return first;
}

function tradePanel() {
  const host = $("trade-panel");
  host.replaceChildren();
  const {scenario:s,trade} = state;
  const env = calculate(s);
  if (!env) return el(host,"p","Add a model above to generate alternatives.");
  const base = (env.samples[state.caseIndex] ?? env.samples.at(-1)).inputs;
  const [metric,title,dir,defaultLimit] = criteria[s.mechanism];
  const panel = el(host,"div",null,"sheet trade-box");
  el(panel,"p","Export first. Generating replaces the hardware search, notes and model sweep. Geometry, motor type and load stay fixed.");
  const ratio = base.reduction;
  const readTrade=choices(panel,{
    reduction:trade?[].concat(s.model.reduction):[...new Set([Number(fmt(ratio/2)),ratio,Number(fmt(ratio*2))])],
    motors:trade?[].concat(s.model.motors):[...new Set([Math.max(1,Math.floor(base.motors/2)),base.motors,base.motors+1])]
  },undefined,{el,button},pending);
  function pending(){
    panel.dataset.pending="";
    output.hidden=true;
    message.textContent="Generate alternatives or undo edits to keep the current study.";
  }
  const grid = el(panel,"div",null,"trade-inputs");
  function entry(name,value,type="text") {
    const label = el(grid,"label",name);
    const input = el(label,"input");
    input.type = type;
    input.value = value;
    input.oninput = ()=>{
      pending();
      validateSettings();
    };
    return input;
  }
  const limit = entry(title+(dir>0 ? " ≥" : " ≤"),trade?.limit ?? (s.mechanism==="climber" ? s.task.climb_s : s.mechanism==="drive" ? s.task.drive_m_s : null) ?? defaultLimit,"number");
  const weight = entry("Performance weight (%)",trade?.weight ?? 60,"number");
  describe(limit,goals[s.mechanism]);
  describe(weight,fields["Performance weight (%)"]);
  limit.step = weight.step = "any";
  limit.min=Number.MIN_VALUE;
  limit.max=1e9;
  weight.min=0;
  weight.max=100;
  const validateSettings=()=>settingError([limit,weight],message);
  const actions = el(panel,"div",null,"wb-row");
  button(actions,"Generate alternatives",()=>{
    const data=readTrade();
    if (!data) return;
    const invalid=validateSettings();
    if (invalid) { invalid.focus(); return; }
    try {
      const model = {...base,...data};
      const trade = {schema:"trade-study/v1",limit:limit.valueAsNumber,weight:weight.valueAsNumber};
      propose({...state,project:undefined,scenario:{...s,model},trade,caseIndex:0},()=>jumpTo($("trade-panel").querySelector("h3")));
    } catch (err) {
      message.textContent = err.message;
      message.tabIndex = -1;
      message.focus();
    }
  });
  button(actions,"Undo edits",()=>{ tradePanel(); jumpTo(host); });
  const message = el(panel,"p",null,"wb-error");
  message.setAttribute("role","status");
  const output = el(host,"div");
  output.className = "trade-output";
  if (!trade) return;
  const {rows,eligible,chosen} = compareTrade(s,trade,env.samples);
  el(output,"h3",eligible+" of "+rows.length+" clear the modeled limits · "+rows.filter(r=>r.frontier).length+" Pareto");
  el(output,"p",eligible ? "Pareto means no other passing option improves performance or reduces motor count without a sacrifice. Conditional rows need extra checks." :
    "No eligible configuration. Check the reasons below and revisit hardware or requirements.");
  const info = el(output,"details");
  el(info,"summary","How margins and scores work");
  el(info,"p","Positive margin means room to spare. Each passing metric scales from worst (0) to best (1), with ties across the whole group worth 1. Score = "+trade.weight+" × performance + "+fmt(100-trade.weight)+" × fewer motors. Motor count is only a proxy for complexity. Scores depend on the candidate set. No automatic winner.");
  el(info,"p",env.limitations.join(" ")+" Historical matches and calibration do not change these calculations.");
  const decision = el(output,"div",null,"trade-decision");
  el(decision,"strong",chosen ? "Selected · "+chosen.motors+" motors at "+chosen.reduction+"∶1 · "+trade.choice.reason : "No configuration selected");
  el(decision,"p","Prototype · "+db.tests[s.mechanism]+" Check "+title+" "+(dir>0?"≥ ":"≤ ")+trade.limit+" under the modeled conditions.");
  if (chosen) button(decision,"Clear decision",()=>propose(withoutChoice()));
  const list = el(output,"div",null,"trade-list");
  for (const row of rows) {
    const card = el(list,"article",null,"sheet trade-box");
    const pass = row.score !== undefined;
    el(card,"strong",row.motors+" motor"+(row.motors===1?"":"s")+" · "+row.reduction+"∶1");
    el(card,"div",(row===chosen ? "Selected · " : "")+(row.frontier?"Pareto · ":"")+row.status+(pass?" · "+fmt(row.score)+"/100":""),pass?"within":"outside");
    el(card,"p",title+" · "+(row.value===null?"unknown":fmt(row.value)+" · margin "+(row.margin>0?"+":"")+fmt(row.margin)));
    for (const gap of [...row.failed,...row.unknown]) el(card,"small",gap);
    if (row.failed.length) el(card,"small",{
      shooter:"Check the launch angle and clearance. Try a lower reduction if wheel speed falls short.",
      intake:"Check the gap and approach speed. Try changing the gear ratio under load.",
      arm:"Check the horizontal load and try a larger reduction for more torque.",
      elevator:"Check the full stroke and compare lifting torque with the required hold.",
      climber:"Check load and lift time. Compare more motors and different reductions.",
      drive:"Try a lower reduction for speed. Recheck available push.",
      turret:"Check sweep and latency before changing gearing."
    }[s.mechanism]);
    const details = el(card,"details");
    el(details,"summary","Case "+(row.index+1)+" · inspect"+(pass?" or select":""));
    if (pass) el(details,"p","Performance "+fmt(row.performance)+" · fewer motors "+fmt(row.economy));
    const values = env.samples[row.index].outputs;
    for (const [key,value] of Object.entries(values)) if (key!==metric) el(details,"small",(outputs[key] ?? key)+" · "+fmt(value));
    if (!pass) continue;
    el(details,"small","Record what you gain and give up. Selecting moves the plotted case to this option. Export study to keep the decision.");
    const reason = el(el(details,"label","Why this option?"),"input");
    reason.maxLength = 240;
    reason.value = row===chosen ? trade.choice.reason : "";
    const warning = el(details,"small",null,"outside");
    warning.id = "why-"+row.index;
    reason.setAttribute("aria-describedby",warning.id);
    describe(reason,"Explain why this gear ratio and motor count are worth trying and what you give up.");
    reason.oninput = ()=>{ warning.textContent = ""; };
    button(details,"Select for prototype",()=>{
      if (!reason.value.trim()) { warning.textContent = "Record the trade-off first."; reason.focus(); return; }
      const choice = {motors:row.motors,reduction:row.reduction,reason:reason.value.trim()};
      propose({...state,trade:{...trade,choice},caseIndex:row.index});
      jumpTo(document.querySelector(".trade-decision"));
    });
  }
}

function clearProjectChoice(doc) {
  if (!doc.project) return;
  delete doc.project.choice;
  delete doc.project.evidence;
  delete doc.project.plan;
  delete doc.project.risk;
  delete doc.project.shortlist;
}

function define() {
  const root = $("brief");
  root.replaceChildren();
  const {project:p,scenario:s} = state;
  if (p) {
    const [,title,dir] = criteria[s.mechanism];
    el(root,"h3","Performance requirement");
    const input=field(root,title+(dir>0?" ≥":" ≤"),p.limit,(copy,v)=>{
      if (copy.project.limit!==v) clearProjectChoice(copy);
      copy.project.limit=v;
    });
    describe(input,goals[s.mechanism]);
  } else button(root,"Start hardware search",()=>propose({...state,trade:undefined,project:exampleProject(s)}));
  taskControls(root,s);
}

function sketch(s,report) {
  const host = $("drawing");
  host.replaceChildren();
  const row = report.chosen ?? report.rows[0];
  const i = row.inputs;
  const shot = s.mechanism==="shooter" && row.outputs.flight_s;
  const svg = document.createElementNS("http://www.w3.org/2000/svg","svg");
  svg.setAttribute("viewBox","0 0 440 180");
  svg.setAttribute("aria-hidden","true");
  host.append(svg);
  function mark(tag,attrs) {
    const node = document.createElementNS(svg.namespaceURI,tag);
    for (const [k,v] of Object.entries(attrs)) node.setAttribute(k,v);
    svg.append(node);
    return node;
  }
  if (shot) {
    const rise = s.task.rise_m, height = row.outputs.max_height_to_target_m;
    const scale = 125/Math.max(.001,height-Math.min(0,rise));
    const y = 30+height*scale;
    const end = y-rise*scale;
    mark("path",{d:"M35 "+y+" Q215 "+(y-s.task.distance_m*Math.tan(i.angle_deg*Math.PI/180)*scale/2)+" 395 "+end});
    mark("path",{d:"M370 "+end+"h50 M35 169h360",class:"witness"});
    for (let j=0;j<=10;j++) {
      const t = j/10;
      mark("circle",{cx:35+t*360,cy:y-scale*t*(s.task.distance_m*Math.tan(i.angle_deg*Math.PI/180)*(1-t)+rise*t),r:4});
    }
    el(host,"strong",fmt(s.task.distance_m)+" m range · "+fmt(rise)+" m rise · "+i.angle_deg+"° launch");
    el(host,"small","Flight in equal time steps · independent axis scales");
  } else {
    const radius = 65*Math.min(1,i.reduction), inner = radius/i.reduction;
    for (const [cx,r] of [[220-inner,inner],[220+radius,radius]]) {
      mark("circle",{cx,cy:90,r,class:"gear"});
      mark("circle",{cx,cy:90,r:4});
      mark("path",{d:"M"+cx+" 90v-"+r});
    }
    el(host,"strong",i.motors+" × "+i.free_rpm+" rpm · "+i.reduction+"∶1 reduction");
    el(host,"small","Equivalent speed ratio · schematic only");
  }
}

function notes(root,key,name,hint) {
  const input = el(el(root,"label",name),"input");
  input.maxLength=360;
  input.placeholder=hint;
  describe(input,hint);
  input.value=state.project[key] ?? "";
  input.oninput=()=>{
    put(state.project,key,input.value.trim() || undefined);
    if (root.closest("#decide")) journalPanel.refresh();
  };
}

const signed = x=>x===null?"unknown":(x>0?"+":"")+fmt(x);

function stressRecord(host,row,report,expanded=false) {
  const t=row.stress;
  if (!t) return;
  const info=report.robustness;
  const range=t.ranges[report.metric];
  const unit=report.label.match(/\((.+)\)$/)?.[1]??"ratio";
  const marginText=x=>signed(x)+(x===null?"":" "+unit);
  const summary=el(host,"div",null,"stress");
  el(summary,"strong","Stress · "+t.status+" · smallest known margin "+marginText(t.minimum),
    t.status==="screened"?"within":"outside");
  el(summary,"small",report.label+" · "+(range?range.map(fmt).join(" to "):"unavailable"));
  const box=el(summary,"details");
  box.open=expanded;
  el(box,"summary","Worst case and sensitivity");
  const names=Object.entries(t.worst.change).map(([key,x])=>info.factors[key].label+" "+signed(x)+"%");
  el(box,"p","Worst sampled case · "+(names.join(", ")||"nominal")+" · margin "+marginText(t.worst.margin));
  el(box,"small",Object.entries(t.counts).map(([k,n])=>n+" "+k).join(" · "));
  for (const reason of t.reasons) el(box,"small",reason,"outside");
  el(box,"p","Isolate one factor at a time. Start with "+info.factors[t.sensitivity[0].key].label.toLowerCase()+".");
  const peak=Math.max(...t.sensitivity.map(item=>item.impact))||1;
  for (const {key,impact,status,percent,margin} of t.sensitivity) {
    const line=el(box,"div",null,"effect");
    el(line,"small",info.factors[key].label+" · "+(impact===null?"unknown shift":"shift "+fmt(impact)+" "+unit));
    if (impact!==null) {
      const bar=el(line,"meter");
      bar.max=peak;
      bar.value=impact;
      bar.setAttribute("aria-label",info.factors[key].label+" margin shift");
    }
    el(line,"small",signed(percent)+"% · "+status+" · margin "+marginText(margin));
  }
  const other=el(box,"details");
  el(other,"summary","Available output ranges");
  for (const [k,v] of Object.entries(t.ranges)) el(other,"small",(outputs[k]??k)+" · "+v.map(fmt).join(" to "));
}

function designInputs(grid,p,s) {
  const panel = el(grid,"div",null,"sheet trade-box");
  el(panel,"p","Check the values to try together. Edit or add numbers, then apply to compare. Unchecked choices drop out when you apply.");
  const readDesign=choices(panel,{profiles:p.profiles,...p.axes},p.maxMotors,{el,button},pending);
  function pending(){
    panel.dataset.pending="";
    message.textContent="The design count and results still use your previous inputs. Apply or undo your edits.";
  }
  const form = el(panel,"div",null,"trade-inputs");
  function entry(name,value) {
    const wrap = el(form,"label",name);
    const input = el(wrap,"input");
    input.value=value;
    input.oninput=()=>{
      pending();
      validateSettings();
    };
    return input;
  }
  const weight=entry("Performance weight (%)",p.weight);
  describe(weight,fields["Performance weight (%)"]);
  weight.type="number";
  weight.step="any";
  weight.min=0;
  weight.max=100;
  el(weight.parentElement,"small","Give performance 0–100 points. The rest reward fewer motors.");
  const bounds=el(panel,"details",null,"bounds");
  bounds.open=!!p.robustness;
  el(bounds,"summary","Robustness · stress-test hardware");
  const enable=el(el(bounds,"label","Run combined stresses"),"input");
  enable.type="checkbox";
  enable.checked=!!p.robustness;
  describe(enable,"Try several changes together to see which hardware still meets your limits when conditions get worse.");
  el(bounds,"p","Enter relative changes from nominal (0–50%). Zero holds a factor fixed. Replace the example bounds with measurements. Review the impact before applying. Recorded runs stay in history.");
  const defaults=p.robustness??exampleBounds(s.mechanism);
  const group=el(bounds,"div",null,"trade-inputs");
  const limits=Object.entries(factors(s.mechanism)).map(([key,f])=>{
    const input=entry(f.label+(f.both?" ±%":" · loss %"),defaults[key]);
    const change={
      voltage:"Reduce both motor speed and torque to approximate a lower supply voltage.",
      efficiency:"Reduce the fraction of torque that reaches the mechanism.",
      load:s.mechanism==="intake"?"Try larger and smaller pieces against the same roller gap.":"Try heavier and lighter loads.",
      tolerance:"Vary "+choiceName(f.fields[0])+" above and below its design value.",
      wear:s.mechanism==="drive"?"Reduce tire grip to estimate lost pushing force.":s.mechanism==="shooter"?"Reduce the speed transferred to the piece.":"Reduce motor torque to approximate wear.",
      control:"Reduce motor speed to model a command below full power."
    };
    describe(input,change[key]+" Enter a percentage from 0 to 50. Zero keeps the original value.");
    group.append(input.parentElement);
    el(input.parentElement,"small",f.fields.map(words).join(" + "));
    input.type="number";
    input.step="any";
    input.min=0;
    input.max=50;
    input.disabled=!enable.checked;
    return [key,input];
  });
  const validateSettings=()=>settingError([weight,...limits.map(([,input])=>input)],message);
  enable.onchange=()=>{
    for (const [,input] of limits) input.disabled=!enable.checked;
    pending();
    validateSettings();
  };
  explain(bounds,"How do these proxies work?","Supply scales motor speed and torque together. Control reduces free speed. Wear reduces traction on a drive, transfer on a shooter and available torque elsewhere. Losses multiply. Tolerance varies the listed dimension or inertia. A turret has no modeled piece load. No dynamic battery, controller or wear model. Drive traction affects push, not the unloaded speed score.");
  el(panel,"p","Review any decision and notes that will be cleared before applying.");
  const message=el(panel,"p",null,"wb-error");
  message.setAttribute("role","status");
  button(panel,"Apply and compare",()=>{
    const data=readDesign();
    if (!data) return;
    const invalid=validateSettings();
    if (invalid) { invalid.focus(); return; }
    const {profiles,maxMotors,...axes}=data;
    try {
      const next=structuredClone(state);
      clearProjectChoice(next);
      if (enable.checked) next.project.robustness={schema:"robustness/v1",
        ...Object.fromEntries(limits.map(([k,input])=>[k,input.valueAsNumber]))};
      else delete next.project.robustness;
      Object.assign(next.project,{weight:weight.valueAsNumber,profiles,maxMotors,axes});
      propose(next,()=>jumpTo($("compare")));
    } catch(err) { message.textContent=err.message; }
  });
  button(panel,"Undo edits",()=>{ grid.replaceChildren(); projectPanels(); jumpTo(grid); });
}

function projectPanels() {
  const {scenario:s,project:p} = state;
  const lesson=$("lesson"), grid=$("generator"), list=$("shortlist"), test=$("protocol"), decision=$("record");
  const keepDraft=p && grid.querySelector("[data-pending]");
  if (!keepDraft) grid.replaceChildren();
  for (const host of [lesson,list,test,decision,$("drawing")]) host.replaceChildren();
  const [metric,titleText,dir] = criteria[s.mechanism];
  const f = state.filters;
  const projectSummary=$("active-design");
  projectSummary.replaceChildren();
  if (state.study) el(projectSummary,"div",state.study.candidate+" · "+state.study.stage,"wb-candidate");
  el(projectSummary,"strong",label(s.mechanism));
  if (f.metric) el(projectSummary,"span","Search "+fmt(f.target)+" ± "+fmt(f.margin)+" "+db.metrics[f.metric].unit);
  el(projectSummary,"span",state.pins.length+" pinned");
  for (const id of state.pins) if (pinLabel(id)!==id) el(projectSummary,"span",pinLabel(id),"wb-excluded");
  const testText=db.tests[s.mechanism];
  function lab(record) {
    notebook(state,test,record,{el,button,select,validate:s=>validate({schema:"design-fit/v1",...s},db),
      save:notebook=>{
        load({...state,notebook});
        jumpTo($("notebook"));
      }});
  }
  if (!p) {
    lab(decision);
    el(test,"p",testText);
    el(decision,"p",state.trade?.choice?.reason ?? "Select a trade option in Design or start a hardware search.");
    for (const host of [lesson,grid,decision]) button(host,"Start hardware search · replaces trade",()=>{
      propose({...state,trade:undefined,project:exampleProject(s)});
    });
    return;
  }
  const report = synthesis(s,p,calculate);
  const {rows,eligible,chosen} = report;
  const requirement = titleText+(dir>0?" ≥ ":" ≤ ")+fmt(p.limit);
  const conditional = rows.filter(r=>r.status==="conditional").length;
  const count = (eligible-conditional)+" of "+rows.length+" hardware combinations meet the modeled limits"+
    (p.robustness?" before stress checks":"")+(conditional?" · "+conditional+" more need extra checks":"");
  el(projectSummary,"span",requirement+" · ≤ "+p.maxMotors+" motors");
  if (chosen) el(projectSummary,"strong","Prototype selected","wb-result");
  sketch(s,report);
  el(lesson,"h3",(chosen?"Your prototype":eligible?"Leading estimate":"First rejected case")+" · "+label(s.mechanism));
  el(lesson,"p",{
    shooter:"Compare 40° and 55° shots. Both can reach the target. Which enters from above? Check recovery before the next feed.",
    intake:"Compare gaps above and below the piece diameter. Which grips are worth testing at approach speed?",
    elevator:"Change the drum radius. Can a smaller drum lift the same payload within the time limit?",
    climber:"Try a smaller reduction. Does the hoist still have enough torque to start?",
    arm:"Lengthen the link. Which ratios keep the tip load moving at horizontal?",
    turret:"Double the inertia. How much of the acquisition budget remains after latency?",
    drive:"Try a larger wheel. What push do you sacrifice for free speed?"
  }[s.mechanism],"sample-only");
  el(lesson,"p","Motor profiles are assumptions. Research similar tasks, change the hardware in Design and inspect the ranking in Compare. Test and Decide keep your private notes.");
  link(lesson,"Find precedents →","#research");
  if (!keepDraft) designInputs(grid,p,s);
  const lead = ranked({scenario:s,filters:{}},db).slice(0,s.limit ?? 5);
  el(list,"h2",count);
  el(list,"p",requirement+" · "+rows.filter(r=>r.frontier).length+" Pareto options · "+(eligible?"Select a prototype, then compare it with pins below.":"Check rejection reasons. Revisit the task or try other hardware."));
  explain(list,"How are these ranked?","Positive margin means room to spare. Score scales margin and motor savings from worst to best within eligible cases. A tied criterion earns full credit. Performance earns up to "+p.weight+" points and fewer motors the rest. Pareto means no other case improves either without a loss. Conditional rows have open checks. Historical grades never affect the score.");
  if (report.robustness) {
    const {samplesPerCase,screened,largestReserve,advisory}=report.robustness;
    el(list,"h3",screened+" of "+rows.length+" clear all "+samplesPerCase+" sampled conditions");
    el(list,"p",(eligible?"Nominal leader · case "+(rows[0].index+1)+" is "+rows[0].stress.status+". ":"")+
      (largestReserve===null?"No fully screened alternative. Revisit hardware or open checks.":"Largest reserve · case "+(largestReserve+1)+" among fully screened alternatives."));
    explain(list,"What can I conclude?",advisory+" The grid combines nominal and every active endpoint. Worst prioritizes rejection, unknowns, then conditional cases and smallest margin. Ranges omit unavailable values. Fragile means an eligible design fails under stress. Bars show the largest absolute one-factor margin shift, with failures first. Check the adverse endpoint beside each bar. Scores and Pareto labels remain nominal.");
    if (largestReserve!==null) button(list,"Show largest reserve",()=>{
      const pos=rows.findIndex(r=>r.index===largestReserve);
      show(Math.floor(pos/6)*6);
      jumpTo(cards.children[pos%6]);
    });
  } else link(list,"Set stress bounds in Design","#design");
  const {rejected,reasons}=rejectionGroups(s.mechanism,rows);
  if (rejected.length) {
    const log=el(list,"details",null,"wb-help");
    el(log,"summary","Rejection counts · "+rejected.length+" distinct rejected cases");
    el(log,"p","A case can miss several requirements. Counts overlap.");
    for (const [reason,group] of reasons) {
      el(log,"p",group.size+" × "+reason);
      if (reason===descending && group.size) {
        const angles=[...new Set([...group].map(row=>row.inputs.angle_deg+"°"))];
        const diagnostic=el(log,"details");
        el(diagnostic,"summary","Inspect launch angles · "+angles.join(", "));
        for (const message of new Set([...group].flatMap(row=>row.failed.filter(g=>g.includes("descending entry")))))
          el(diagnostic,"p",message);
      }
    }
  }
  const inputName=k=>({free_rpm:"Free speed (rpm)",stall_nm:"Stall torque (N·m)"}[k]??choiceName(k));
  const caseName=row=>"Case "+(row.index+1);
  const saved=(p.shortlist??[]).map(model=>rows.find(row=>same(model,row.inputs)));
  const comparison=el(list,"div",null,"case-compare");
  const actions=el(list,"div",null,"wb-row");
  const first=rejected[0];
  let back, current=chosen??rows[0];
  const visit=row=>{
    const pos=rows.indexOf(row);
    show(Math.floor(pos/6)*6);
    current=row;
    jumpTo(cards.children[pos%6]);
  };
  const reject=row=>{
    back=row;
    visit(first);
  };
  if (first) button(actions,"First rejection",()=>reject(current));
  if (chosen) button(actions,"Review "+caseName(chosen),()=>visit(chosen));
  link(actions,"Compare with pins","#references");
  const refresh=()=>{
    comparison.replaceChildren();
    if (!saved.length) {
      el(comparison,"p","Shortlist up to three cases. Choose Compare motors to vary only motor count. Remove cases to make room.");
      return;
    }
    const box=el(comparison,"div",null,"sheet trade-box");
    el(box,"strong","Private shortlist · "+titleText);
    const table=el(el(box,"div",null,"scroll"),"table");
    const head=el(el(table,"thead"),"tr");
    el(head,"th","Inputs");
    for (const row of saved) {
      const th=el(head,"th");
      button(th,caseName(row),()=>visit(row));
      if (row===chosen) el(th,"small","Selected");
    }
    const body=el(table,"tbody");
    const line=(name,read)=>{
      const tr=el(body,"tr");
      el(tr,"th",name).scope="row";
      for (const row of saved) el(tr,"td",read(row));
    };
    line("Screen",row=>row.status);
    line("Motors",row=>row.motors);
    for (const k of Object.keys(saved[0].inputs)) if (k!=="motors" && saved.some(r=>r.inputs[k]!==saved[0].inputs[k]))
      line(inputName(k),row=>fmt(row.inputs[k]));
    line("Estimate",row=>row.value===null?"unknown":fmt(row.value));
    line("Margin",row=>signed(row.margin));
    if (report.robustness) line("Min. sampled",row=>signed(row.stress?.minimum??null));
    const base=saved[0];
    for (const row of saved.slice(1)) {
      const time=["recovery_s","lift_s","acquisition_s"].includes(metric);
      const delta=row.margin===null || base.margin===null ? "unknown margin change" :
        time ? signed((row.margin-base.margin)*1000)+" ms "+titleText.split(" (")[0].toLowerCase()+" margin" :
          signed(row.margin-base.margin)+" margin";
      el(box,"p",caseName(row)+" vs "+caseName(base)+" · "+signed(row.motors-base.motors)+(Math.abs(row.motors-base.motors)===1?" motor":" motors")+" · "+delta);
    }
    for (const row of saved) if (row.failed.length) el(box,"small",caseName(row)+" · "+row.failed.join(" "),"outside");
    const common=Object.keys(base.inputs).filter(k=>k!=="motors" && saved.every(r=>r.inputs[k]===base.inputs[k]));
    if (common.length) el(box,"small","Fixed · "+common.map(k=>inputName(k)+" "+fmt(base.inputs[k])).join(" · "));
    el(box,"p","Historical pins · "+(state.pins.map(id=>pinLabel(id)).join(", ")||"None")+" · evidence only");
    link(box,"Check sources and unknowns","#references");
    const controls=el(box,"div",null,"wb-row");
    for (const row of saved) button(controls,"Remove "+caseName(row),()=>toggle(row));
  };
  const toggle=row=>{
    if (saved.includes(row)) saved.splice(saved.indexOf(row),1);
    else if (saved.length<3) saved.push(row);
    saveCases();
  };
  const buttons=[];
  function saveCases() {
    if (saved.length) p.shortlist=saved.map(r=>r.inputs);
    else delete p.shortlist;
    refresh();
    for (const update of buttons) update();
    jumpTo(comparison);
  }
  refresh();
  const cards=el(list,"div",null,"trade-list");
  const page=el(list,"div",null,"wb-row");
  const show=(offset=0)=>{
    buttons.length=0;
    current=rows[offset];
    cards.replaceChildren();
    page.replaceChildren();
    for (const row of rows.slice(offset,offset+6)) {
      const i=row.inputs;
      const card=el(cards,"article",null,"sheet trade-box");
      card.dataset.case=row.index+1;
      card.onfocusin=()=>current=row;
      el(card,"div",caseName(row),"case-label");
      if (row===first && back) {
        button(card,"Return to "+caseName(back),()=>visit(back));
      }
      for (const gap of [...row.failed,...row.unknown]) el(card,"small",gap,"outside");
      el(card,"strong",(row===chosen?"Selected · ":"")+i.motors+" × "+i.free_rpm+" rpm / "+i.stall_nm+" N·m · "+i.reduction+"∶1");
      el(card,"div",row.status+(row.frontier?" · Pareto":"")+(row.score===undefined?"":" · "+fmt(row.score)+"/100"),row.failed.length?"outside":"within");
      el(card,"p",titleText+" · "+(row.value===null?"unknown":fmt(row.value)+" · margin "+fmt(row.margin)));
      for (const k of Object.keys(p.axes)) if (k!=="reduction") el(card,"small",words(k)+" · "+fmt(i[k]));
      if (row.index===report.robustness?.largestReserve) el(card,"strong","Largest sampled reserve");
      stressRecord(card,row,report);
      const tools=el(card,"div",null,"wb-row");
      const mark=button(tools,"",()=>toggle(row));
      const counterpart=rows.filter(other=>other!==row && Object.entries(i).every(([k,v])=>k==="motors" || v===other.inputs[k]))
        .sort((a,b)=>Math.abs(a.motors-row.motors)-Math.abs(b.motors-row.motors) || a.motors-b.motors)[0];
      const pair=counterpart && button(tools,"Compare motors",()=>{
        if (!saved.includes(row)) saved.push(row);
        if (!saved.includes(counterpart)) saved.push(counterpart);
        saveCases();
      });
      const update=()=>{
        mark.textContent=saved.includes(row)?"Unlist":"Shortlist";
        mark.setAttribute("aria-label",mark.textContent+" "+caseName(row));
        mark.disabled=saved.length===3 && !saved.includes(row);
        if (pair) {
          pair.disabled=new Set([...saved,row,counterpart]).size>3;
          pair.title=pair.disabled?"Remove a case from the shortlist first":"Compare with "+caseName(counterpart);
        }
      };
      buttons.push(update);
      update();
      if (first && row!==first) button(tools,"Check rejection",()=>reject(row));
      const detail=el(card,"details");
      el(detail,"summary","Case "+(row.index+1)+" · inspect"+(row.score===undefined?"":" or select"));
      for (const [k,v] of Object.entries(row.outputs)) if (k!==metric) el(detail,"small",(outputs[k]??k)+" · "+fmt(v));
      precedents(detail,row,lead);
      if (row.score===undefined) continue;
      const why=el(el(detail,"label","Why this hardware? What do you give up?"),"input");
      describe(why,"Record why you want to prototype this combination and one trade-off compared with another option.");
      why.maxLength=360;
      if (row===chosen) why.value=p.choice.reason;
      button(detail,"Select for prototype",()=>{
        if (!why.value.trim()) { why.placeholder="Enter your reason first"; why.focus(); return; }
        const next=structuredClone(state);
        clearProjectChoice(next);
        next.project.choice={reason:why.value.trim()};
        next.scenario.model=i;
        next.caseIndex=0;
        if (p.shortlist) next.project.shortlist=p.shortlist;
        propose(next,()=>jumpTo($("test")));
      });
    }
    if (offset) button(page,"Previous",()=>show(offset-6));
    el(page,"span",(offset+1)+"–"+Math.min(rows.length,offset+6)+" of "+rows.length);
    if (offset+6<rows.length) button(page,"Next",()=>show(offset+6));

    link(page,"Compare with pins","#references");
    if (page.dataset.started) jumpTo(cards);
    page.dataset.started="yes";
  };
  show();
  current=chosen??rows[0];
  const summary=chosen?"Case "+(chosen.index+1)+" · "+chosen.status+" · "+requirement+" · predicted "+fmt(chosen.value):"No prototype selected. Inspect an eligible case in Compare.";
  el(test,"strong",summary);
  el(test,"p",testText+" Check "+requirement+" at the requested load. Record repeated measurements, instrumentation and failure conditions.");
  if (chosen?.stress) {
    el(test,"p","Reproduce the worst sampled combination, then isolate each factor. Compare repeated measurements with "+requirement+".");
    stressRecord(test,chosen,report,true);
  }
  notes(test,"plan","Prototype plan","Fixture, load, repetitions and stop conditions");
  notes(test,"evidence","Trial evidence","Results and source, or what remains unmeasured");
  link(test,"Review decision →","#decide");
  const record=el(decision,"div",null,"sheet trade-box");
  lab(record);
  el(record,"strong",summary);
  if (chosen) {
    el(record,"p",Object.entries(chosen.inputs).map(([k,v])=>words(k)+" "+fmt(v)).join(" · "));
    stressRecord(record,chosen,report,true);
    el(record,"p","Trade-off · "+p.choice.reason);
    precedents(record,chosen,lead);
    for (const gap of chosen.unknown) el(record,"p",gap);
    button(record,"Clear choice",()=>propose(withoutChoice()));
  } else link(record,"Review cases","#compare");
  el(record,"p","Motor pairs are assumed. Check the exact catalog revision, voltage and current limits.");
  el(record,"p","Pins · "+(state.pins.map(id=>pinLabel(id)).join(", ")||"None. Check sources in Research."));
  el(record,"p","Plan · "+(p.plan||testText));
  el(record,"p","Trial notes · "+(p.evidence||"No extra notes."));
  el(record,"p",calculate({...s,model:rows[0].inputs}).limitations.join(" "));
  notes(record,"risk","Open risks","Unverified loads, clearance, heat or manufacturing limits");
  el(record,"p","Export study keeps this private record. A model screen does not establish readiness.");
  link(record,"Combine cases in Robot →","#robot");
  link(record,"Files ↑","#files");
}

function precedents(host,row,lead) {
  const key = {shooter:"launch-angle",intake:"roller-diameter",drive:"wheel-diameter",elevator:"lift-travel"}[state.scenario.mechanism];
  const target=key==="launch-angle"?row.inputs.angle_deg:key==="lift-travel"?row.inputs.travel_m:row.inputs.radius_m*2;
  const near=lead.flatMap(hit=>(hit.row.observations[key]??[]).filter(o=>Number.isFinite(o.value_si_or_deg))
    .map(o=>({hit,o,delta:Math.abs(o.value_si_or_deg-target)}))).sort((a,b)=>a.delta-b.delta)[0];
  const hit=near?.hit??lead[0];
  if (!hit) return el(host,"p","No scoped task precedent. Test independently.");
  el(host,"p","Task lead · "+hit.known+"/"+Object.keys(state.scenario.task).length+" fields known. Hardware and performance unverified.");
  title(host,hit.row);
  if (near) {
    const line=el(host,"small");
    valueLabel(line,near.o);
    line.append(metricName(key)+" · nearest value "+fmt(near.o.value_si_or_deg)+" · calculated target "+fmt(target)+" "+db.metrics[key].unit+" · verify bounds and conditions");
    el(host,"small",(near.o.endpoint_or_bound?"Bound · ":"")+basis[near.o.fact.basis]+" · "+near.o.fact.text);
    cite(host,near.o.fact.sources);
  }
  evidence(host,hit.row);
}


function shareURL() {
  const {schema,scenario,filters,pins,caseIndex,trade} = state;
  const url = new URL(location.href);
  url.search = "";
  url.hash = "study="+encodeURIComponent(JSON.stringify({schema,scenario,filters,pins,caseIndex,trade:trade && {...trade,choice:undefined}}));
  return url.href;
}
function fromURL() {
  if (!location.hash.startsWith("#study=")) return;
  try {
    if (location.hash.length > 64000) throw Error("Link too large. Import the study file.");
    load(JSON.parse(decodeURIComponent(location.hash.slice(7))));
    robot.reset();
    journalPanel.resume();
    projects.shared();
    notify("Scenario restored. Calculations use this version of the workbench.");
  } catch (err) { notify("Could not restore link. "+err.message); }
}
function jumpTo(target) {
  if (target.id==="decide" && !$("generator").querySelector("[aria-invalid],[data-pending]")) projectPanels();
  if (target.id==="robot") robot.refresh();
  if (target.closest("#decide")) journalPanel.refresh();
  const step = target.closest('[data-step]');
  if (step) {
    for (const panel of document.querySelectorAll('[data-step]')) panel.hidden = panel!==step;
    for (const a of document.querySelectorAll('.wb-nav a')) {
      if (a.hash==='#'+step.id) a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    }
    if (target.closest('#manual')) $('manual').open=true;
  }
  // Account for the sticky menu even before ResizeObserver runs.
  document.documentElement.style.setProperty("--tool-height",document.querySelector(".wb-nav").offsetHeight+"px");
  target.tabIndex = -1;
  target.focus({preventScroll:true});
  target.scrollIntoView({behavior:"instant"});
}

function navigation() {
  const nav = document.querySelector(".wb-nav");
  document.querySelector(".bench").addEventListener("click",event=>{
    const a = event.target.closest('a[href^="#"]');
    if (!a || !$(a.hash.slice(1))) return;
    event.preventDefault();
    if (a.hash==="#queries") $("start-here").open = true;
    jumpTo($(a.hash.slice(1)));
  });
  new ResizeObserver(()=>{
    document.documentElement.style.setProperty("--tool-height",nav.offsetHeight+"px");

  }).observe(nav);

}

async function start() {
  installTips(document.querySelector(".bench"));
  describe($("url"),"Copy this link to share the inputs, filters and pins. Anyone with the link can read those values.");
  const response = await fetch("../data/workbench.json");
  if (!response.ok) throw Error("No evidence file.");
  db = await response.json();
  // Invalid inputs keep the last valid chart visible. Do not let users
  // save or share it as though it represented the unfinished edit.
  const guard = () => {
    const invalid = !!$("workspace").querySelector('[aria-invalid="true"],[data-pending]');
    for (const id of ["share","export","request","single-axis","save-project","save-copy","backup"]) $(id).disabled = invalid;
    for (const b of $("queries").children) b.disabled = invalid;
    $("validation").hidden = !invalid;
    if (invalid) $("url").hidden = true;
  };
  new MutationObserver(guard).observe($("workspace"),{
    attributes:true,attributeFilter:["aria-invalid","data-pending"],childList:true,subtree:true
  });
  for (const kind in db.presets) button($("families"),kind,()=>chooseSample(kind));
  for (const query of exampleQueries) {
    const b = button($("queries"),query.name,()=>{
      $("start-here").open = false;
      update(null,copy=>copy.filters=exampleFilters(copy.filters,query));
      notify();
      controls();
      jumpTo($(query.section));
    });
    const {metric,target,margin,extra} = query.band;
    const values = [target,...Object.values(extra ?? {}).map(axis=>axis.target)];
    el(b,"span",values.join(" × ")+" ± "+margin+" "+db.metrics[metric].unit);
    el(b,"small",query.detail);
  }
  $("export").onclick = ()=>saveStudy(false);
  $("single-axis").onclick = ()=>saveStudy(true);
  $("request").onclick = ()=>download(state.scenario,"design-fit");
  $("share").onclick = async ()=>{
    const url = shareURL();
    notify("Link contains task, model, filters, trade limits and pins. Candidate, project search, notes and decision omitted. Share only public assumptions.");
    try { await navigator.clipboard.writeText(url); $("notice").prepend("Copied. "); }
    catch {
      $("url").hidden = false;
      $("url").value = url;
      $("url").select();
    }
  };
  $("reset").onclick = ()=>chooseSample(state.scenario.mechanism);
  const bar = document.querySelector(".bar");
  const menu = button(bar,"Menu",()=>menu.setAttribute("aria-expanded",bar.classList.toggle("expanded")));
  menu.className = "wb-menu";
  menu.setAttribute("aria-expanded","false");
  preset("shooter");
  robot=assembly(db,()=>state,{el,button,link,select,download,fmt});
  journalPanel=journal(db,()=>state,robot,{el,button,select,download,load});
  projects=projectBrowser(db,{current:()=>state,load,robot,journal:journalPanel,jumpTo,download,notify,button,el,label,preset});
  $("workspace").hidden = false;
  navigation();
  investigation($("investigation"),db.presets.shooter,{el,button,link});
  const lesson=lessonRequest(location.search,db.presets.shooter);
  if (!location.hash && lesson) {
    load(lesson.study);
    jumpTo($(lesson.section));
    $("active-design").scrollIntoView({behavior:"instant"});
  } else fromURL();
  addEventListener("hashchange",fromURL);
}
start().catch(err=>notify("Workbench unavailable. Serve the built site over HTTP and reload. "+err.message));
