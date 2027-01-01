import {analyze} from "./trials.mjs";
import {synthesis} from "./project.mjs";
import {validateTrade,compareTrade} from "./trade.mjs";
import {calculate} from "../physics.mjs";
// Browser boundary for public catalog lookups and private, untrusted input.
const record = obj => !!obj && typeof obj === "object" && !Array.isArray(obj);
function check(condition, message) { if (!condition) throw Error(message); }
function keys(obj, allowed, name) {
  check(record(obj) && Object.keys(obj).every(k => allowed.includes(k)), "Unexpected fields in " + name + ".");
}
function text(s) {
  return typeof s === "string" && s.trim() && s.length <= 128 && !/[\x00-\x1f\x7f]/.test(s);
}
function number(key, v) {
  const zero = ["load_nm", "latency_s", "compression_mm", "gap_mm"].includes(key);
  check(Number.isFinite(v) && v <= 1e9 && (v >= 1e-9 || (zero && v === 0) ||
    (key === "rise_m" && v >= -1e9 && v <= 0)) &&
    (!["efficiency", "transfer"].includes(key) || v <= 1) &&
    (key !== "motors" || Number.isInteger(v)) && (key !== "angle_deg" || v < 90),
    "Check " + key + " and its units.");
}

export function validate(s, db) {
  keys(s, ["schema","mechanism","task","tolerances","grades","limit","before","model","evidence","evidence_metrics"], "request");
  if ("evidence" in s) check(typeof s.evidence==="string" && Object.hasOwn(evidenceLabels,s.evidence),
    "Choose a valid value evidence filter.");
  if ("evidence_metrics" in s) check(s.evidence && Array.isArray(s.evidence_metrics) && s.evidence_metrics.length &&
    new Set(s.evidence_metrics).size===s.evidence_metrics.length &&
    s.evidence_metrics.every(k=>typeof k==="string" && Object.hasOwn(db.metrics,k)),
    "Value evidence needs distinct known metrics.");
  check(s.schema === "design-fit/v1" && typeof s.mechanism === "string" && Object.hasOwn(db.presets,s.mechanism),
    "Choose a design-fit/v1 request for one of the seven mechanisms.");
  keys(s.task, [...db.text,...db.numeric], "task");
  check(Object.keys(s.task).length, "Supply at least one task field.");
  for (const [key,v] of Object.entries(s.task)) {
    if (db.text.includes(key)) check(text(v), "Enter a short value for " + key + ".");
    else number(key,v);
  }
  if ("tolerances" in s) {
    keys(s.tolerances,db.numeric.filter(k => k in s.task),"tolerances");
    for (const n of Object.values(s.tolerances)) number("tolerance",n);
  }
  if ("grades" in s) check(Array.isArray(s.grades) && s.grades.length &&
    s.grades.every(g => typeof g === "string" && /^[A-E]$/.test(g)), "Choose at least one evidence grade.");
  if ("before" in s) check(Number.isInteger(s.before) && s.before >= 1000 && s.before <= 9999, "Use a four-digit year.");
  if ("limit" in s) check(Number.isInteger(s.limit) && s.limit >= 1 && s.limit <= 20, "Choose 1–20 results.");
  if ("model" in s) {
    const fields = Object.keys(db.presets[s.mechanism].model);
    keys(s.model,fields,"model");
    let size = 1;
    for (const key of fields) {
      const values = Array.isArray(s.model[key]) ? s.model[key] : [s.model[key]];
      size *= values.length;
      check(size > 0 && size <= 256 && new Set(values).size === values.length,
        "Use distinct inputs and 1–256 total sweep cases.");
      for (const value of values) number(key,value);
    }
    for (const key of db.needs[s.mechanism]) check(key in s.task, "This model requires " + key + ".");
  }
  return s;
}

export const evidenceLabels = {
  observed:"Observed",
  reported:"Reported result",
  command:"Command or setting",
  estimate:"Estimate",
  unknown:"Unverified"
};
export function evidenceOf(obs) {
  return typeof obs.evidence==="string" && Object.hasOwn(evidenceLabels,obs.evidence) ? obs.evidence : "unknown";
}

export function siblings(metric) {
  const groups = [["cad-x","cad-y","cad-z"],["shot-distance","launch-angle","launch-speed"],["lift-travel","extension-time"]];
  return groups.find(g=>g.includes(metric))?.filter(m=>m!==metric) ?? [];
}
export const exampleQueries = [
  {name:"Intake calibration", detail:"Did the model predict roller speed?", section:"checks",
    band:{metric:"roller-angular-speed",target:175,margin:5}},
  {name:"Arm response", detail:"Which arms reached 95% of a move?", section:"search",
    band:{metric:"position-95-time",target:0.30,margin:0.03}},
  {name:"Elevator base", detail:"Which CAD parts match all three spans?", section:"search",
    band:{metric:"cad-x",target:355.6,margin:1,extra:{
      "cad-y":{target:990.6,margin:1},"cad-z":{target:50.8,margin:1}}}}
];

export function exampleFilters(filters,example) {
  const next = {...filters};
  delete next.extra;
  return Object.assign(next,structuredClone(example.band));
}

function validBand({target,margin}) {
  return [target,margin].every(v=>Number.isFinite(v) && v >= 0 && v <= 1e9);
}
export function fitRequest(scenario,filters) {
  if (!filters.evidence) return scenario;
  return {...scenario,evidence:filters.evidence,evidence_metrics:[filters.metric,...Object.keys(filters.extra??{}).sort()]};
}

export function restore(input, db) {
  check(record(input),"Choose a JSON object.");
  let scenario, study, filters = {}, pins = [];
  if (input.schema === "workbench/v1") {
    keys(input, ["schema","scenario","filters","pins","study","results","refs","caseIndex","trade","project","notebook"], "study");
    ({scenario,study,filters = {},pins = []} = input);
  } else if (input.request) {
    scenario = input.request;
    if ("candidate" in input || "stage" in input) study = {candidate:input.candidate,stage:input.stage ?? "conceptual",...(input.conceptRevision && {conceptRevision:input.conceptRevision})};
    if ("workbench" in input) {
      check(record(input.workbench), "Invalid workbench data.");
      ({filters = {},pins = []} = input.workbench);
    }
  } else scenario = input;
  validate(scenario,db);
  if (study !== undefined) {
    keys(study,["candidate","stage","conceptRevision"],"candidate");
    if ("conceptRevision" in study) check(study.stage==="preliminary" && typeof study.conceptRevision==="string" &&
      /^[a-f0-9]{64}$/.test(study.conceptRevision),"Invalid conceptual revision.");
    check(text(study.candidate) && ["conceptual","preliminary"].includes(study.stage),"Check candidate name and stage.");
  }
  check(Array.isArray(pins) && pins.length <= 3 && new Set(pins).size === pins.length &&
    pins.every(id => db.rows.some(r => r.id === id)), "Choose up to three distinct references in this archive.");
  keys(filters,["metric","target","margin","basis","evidence","piece","type","extra","targets"],"filters");
  if ("evidence" in filters) check(filters.metric && typeof filters.evidence === "string" &&
    Object.hasOwn(evidenceLabels,filters.evidence),"Choose a metric and a valid value evidence filter.");
  if ("targets" in filters) {
    keys(filters.targets,db.numeric.filter(k=>k in scenario.task),"search targets");
    for (const [key,value] of Object.entries(filters.targets)) number(key,value);
  }
  if ("metric" in filters || "target" in filters || "margin" in filters) {
    check(typeof filters.metric === "string" && Object.hasOwn(db.metrics,filters.metric) && validBand(filters),
      "Choose a metric, nonnegative target and absolute tolerance.");
  }
  if ("extra" in filters) {
    keys(filters.extra,siblings(filters.metric),"motion criteria");
    for (const band of Object.values(filters.extra)) {
      keys(band,["target","margin"],"motion tolerance");
      check(validBand(band),"Enter a nonnegative target and tolerance.");
    }
  }
  if ("basis" in filters) check(["team","record","observer","inference"].includes(filters.basis),"Unknown evidence basis.");
  if (filters.evidence) {
    const request=fitRequest(scenario,filters);
    check((!scenario.evidence || scenario.evidence===request.evidence) &&
      (!scenario.evidence_metrics || JSON.stringify(scenario.evidence_metrics)===JSON.stringify(request.evidence_metrics)),
      "The study and design request disagree about value evidence. Check the original concept.");
    scenario=request;
  }
  for (const key of ["type","piece"]) if (key in filters) {
    check(db.rows.some(r => r[key+"s"].includes(filters[key])), "Unknown " + key + ".");
  }
  const caseIndex = input.request ? input.workbench?.caseIndex : input.caseIndex;
  if (caseIndex !== undefined) {
    const size = scenario.model && Object.values(scenario.model).reduce((n,v)=>n*(Array.isArray(v)?v.length:1),1);
    check(Number.isInteger(caseIndex) && caseIndex >= 0 && caseIndex < size, "Unknown sweep case.");
  }
  const trade = input.request ? input.trade : input.schema === "workbench/v1" ? input.trade : undefined;
  if (trade !== undefined) {
    validateTrade(scenario.model,trade);
    compareTrade(scenario,trade,calculate(scenario).samples);
  }
  const project = input.project;
  if (project !== undefined) {
    check(!trade,"Choose one search at a time.");
    synthesis(scenario,project,calculate);
  }
  const {notebook}=input;
  if (notebook!==undefined) analyze(notebook,s=>validate({schema:"design-fit/v1",...s},db));
  return {schema:"workbench/v1",...(notebook && {notebook}),...(project && {project}),...(trade && {trade}),scenario,filters,pins,...(study ? {study} : {}),
    ...(caseIndex === undefined ? {} : {caseIndex})};
}

// Restrict reuse to like shafts. Generic output gearing on an intake
// may drive deployment. A multi-roller observation may refer to either shaft.
export function hardware(row,kind,key,selected) {
  const compatible = row.tasks.some(t=>!t.layoutOnly && t.kind===kind);
  const metric = {
    drive:{radius_m:"wheel-diameter",reduction:"output-reduction"},
    intake:{radius_m:"roller-diameter",reduction:"roller-reduction"}
  }[kind]?.[key];
  if (!metric) return;
  const cadMetric = "cad-"+metric;
  const modeled = key==="radius_m" && row.observations[cadMetric];
  if (modeled?.length && (selected===cadMetric || !row.observations[metric])) {
    // One modeled shaft only. Keep independent hardware values out of this conversion.
    if (!compatible && !(kind==="drive" && row.functions?.includes("drive"))) return;
    if (modeled.length!==1 || modeled[0].endpoint_or_bound || !modeled[0].fact.cad) return;
    const value = modeled[0].value_si_or_deg / 2000;
    if (value>0) return {value,metric:cadMetric,obs:modeled[0]};
    return;
  }
  if (!compatible) return;
  const obs = row.observations[metric];
  if (obs?.length !== 1 || obs[0].endpoint_or_bound) return;
  if (kind === "intake" && ["roller-reduction","roller-diameter"].some(m=>row.observations[m]?.length > 1)) return;
  const value = obs[0].value_si_or_deg / (key==="radius_m" ? 2 : 1);
  if (value > 0) return {value,metric,obs:obs[0]};
}

export const defaultTolerance = v => Math.max(.01, Math.abs(v)*.1);
export function compare(task, tolerances, fields) {
  let score = 0, hits = 0, known = 0;
  const details = {};
  for (const [key,target] of Object.entries(task)) {
    const field = fields[key];
    if (!field) continue;
    known++;
    const actual = field.actual;
    if (typeof target === "string") {
      const within = [actual].flat().some(x => x.toLowerCase() === target.trim().toLowerCase());
      score += Number(within);
      hits += Number(within);
      details[key] = {...field,within};
    } else {
      const interval = Array.isArray(actual);
      const delta = (interval ? Math.max(actual[0],Math.min(target,actual[1])) : actual) - target;
      const tolerance = tolerances?.[key] ?? defaultTolerance(target);
      const within = Math.abs(delta) <= tolerance * (1+1e-12);
      score += (interval ? .5 : 1)/(1+Math.abs(delta)/tolerance);
      hits += Number(within);
      details[key] = {...field,within,delta,tolerance,interval};
    }
  }
  return {score:score/Object.keys(task).length,hits,known,details};
}

export function metricMatch(rows,{metric,target,margin}) {
  const low = rows.find(r => r.metric === metric+"-min"), high = rows.find(r => r.metric === metric+"-max");
  if (rows.length === 2 && low && high && evidenceOf(low)===evidenceOf(high) &&
      JSON.stringify(low.fact.sources) === JSON.stringify(high.fact.sources) &&
      low.value_si_or_deg <= target && target <= high.value_si_or_deg)
    return {status:"Interval overlap",order:1,gap:0,rows};
  const gap = Math.min(...rows.map(r => Math.abs(r.value_si_or_deg-target)));
  const nearest = rows.find(r => Math.abs(r.value_si_or_deg-target) === gap);
  const near = gap <= margin + 2*Number.EPSILON*Math.max(target,Math.abs(nearest.value_si_or_deg),margin);
  const bound = nearest.endpoint_or_bound;
  return {status: bound ? (near ? "Endpoint near" : "Bound only") : (near ? "Near" : "Outside"),
    order:bound ? (near ? 1 : 3) : (near ? 0 : 2),gap,rows,nearest};
}

export function bands(f) {
  return f.metric ? [f,...Object.entries(f.extra ?? {}).map(([metric,v])=>({metric,...v}))] : [];
}

function compareMetrics(a,b) {
  return a.order-b.order || (b.count ?? 0)-(a.count ?? 0) || a.gap-b.gap;
}

function cadSelection({sha256,member,locator,frame}) {
  return JSON.stringify([sha256,member,locator,frame]);
}

export function spans(row,selection) {
  const values = [];
  for (const axis of ["cad-x","cad-y","cad-z"]) {
    const obs = row.observations[axis]?.filter(o=>cadSelection(o.fact.cad)===cadSelection(selection));
    if (obs?.length!==1) return;
    values.push(obs[0].value_si_or_deg);
  }
  return values;
}

export function matchMetrics(row,f) {
  const criteria = bands(f);
  const jointCAD = criteria.length>1 && f.metric.startsWith("cad-");
  const groups = new Map();
  for (const {metric} of criteria) {
    for (const obs of row.observations[metric] ?? []) {
      if (f.basis && obs.fact.basis!==f.basis) continue;
      if (f.evidence && evidenceOf(obs)!==f.evidence) continue;
      const id = jointCAD ? cadSelection(obs.fact.cad) : "";
      if (!groups.has(id)) groups.set(id,new Map());
      const samples = groups.get(id);
      if (!samples.has(metric)) samples.set(metric,[]);
      samples.get(metric).push(obs);
    }
  }
  return [...groups.values()].filter(samples=>!f.evidence || samples.size===criteria.length).map(samples=>{
    const trials = criteria.map(band=>{
      const rows = samples.get(band.metric);
      return rows ? {...metricMatch(rows,band),band} : {band,status:"Unknown",rows:[]};
    });
    if (trials.length===1) return {row,trials,...trials[0]};
    const order = trials.some(t=>t.order===2) ? 2 : trials.every(t=>t.order===0) ? 0 :
      trials.some(t=>t.order<=1) ? 1 : 3;
    const gap = trials.reduce((sum,t)=>sum+(t.gap ?? 0)/Math.max(1e-9,t.band.target),0);
    const count = trials.filter(t=>t.order===0).length;
    return {row,trials,order,gap,count,status:["Near","Partial","Outside","Context only"][order]};
  }).sort(compareMetrics)[0];
}

// Store only overrides. Linked targets follow later edits to the engineering task.
export function searchTask(s,f) {
  return {...s.task,...f.targets};
}

// Photos can show useful packaging even when no measured fields overlap.
export function layouts({scenario:s,filters:f},db) {
  if (s.evidence || f.metric || !s.grades?.includes("E") || f.basis && f.basis!=="inference") return [];
  return db.rows.filter(row=>row.grade==="E" && row.layout && row.season < (s.before ?? 10000) &&
    (!f.type || row.types.includes(f.type)) &&
    row.tasks.some(t=>t.kind===s.mechanism && (!f.piece || t.piece===f.piece)));
}

function eligible(row,s) {
  const keys=s.evidence_metrics??Object.keys(row.observations);
  const values=k=>(row.observations[k]??[]).filter(v=>evidenceOf(v)===s.evidence);
  if (!s.evidence_metrics) return keys.some(k=>values(k).length);
  if (!keys.every(k=>values(k).length)) return false;
  const axes=keys.filter(k=>["cad-x","cad-y","cad-z"].includes(k));
  return axes.length<2 || values(axes[0]).some(v=>axes.every(k=>
    values(k).some(other=>cadSelection(v.fact.cad)===cadSelection(other.fact.cad))));
}

function scopedFields(row,option,s,db) {
  if (!s.evidence) return option.fields;
  const fields={...option.fields};
  for (const [field,key] of Object.entries(db.taskMetrics[option.kind]??{})) {
    delete fields[field];
    const rows=(row.observations[key]??[]).filter(v=>evidenceOf(v)===s.evidence);
    const low=rows.find(r=>r.metric===key+"-min"),high=rows.find(r=>r.metric===key+"-max");
    let actual;
    if (rows.length===1 && !rows[0].endpoint_or_bound) actual=rows[0].value_si_or_deg;
    else if (rows.length===2 && low && high && low.value_si_or_deg<=high.value_si_or_deg &&
      JSON.stringify(low.fact.sources)===JSON.stringify(high.fact.sources)) actual=[low.value_si_or_deg,high.value_si_or_deg];
    else continue;
    fields[field]={actual,basis:[...new Set(rows.map(r=>r.fact.basis))],sources:[...new Set(rows.flatMap(r=>r.fact.sources))]};
  }
  return fields;
}

function assess(match,row,families,count) {
  const conflicts = match.known-match.hits, unknowns = count-match.known;
  const rigged = row.types.some(t=>t==="continuous-elevator" || t==="cascade-elevator");
  const relevant = families.filter(t=>row.types.includes(t) && !(rigged && t==="guided-elevator"));
  const score = match.score-(conflicts+.2*unknowns)/count-(relevant.length ? 0 : .5);
  return {score,conflicts,unknowns,families:relevant,novelty:0};
}

function firstPick(pool) {
  const leader = pool[0];
  let best = 0;
  for (const [i,hit] of pool.entries()) {
    if (hit.recommendation.conflicts >= pool[best].recommendation.conflicts) continue;
    if (leader.recommendation.families.length && !hit.recommendation.families.length) continue;
    // Preserve each known field and each match, even if other fields improve.
    if (Object.keys(leader.details).every(key=>hit.details[key]) &&
        Object.entries(hit.details).every(([key,d])=>d.within || leader.details[key]?.within===false)) best = i;
  }
  return best;
}

const tie = (a,b)=>a.row.grade.localeCompare(b.row.grade) || (a.row.id < b.row.id ? -1 : 1);
const byScore = (a,b)=>b.recommendation.score-a.recommendation.score || tie(a,b);

// Re-score only filtered matches so a shortlist variety bonus cannot select the rigging example.
export function riggingExample(matches,type,families,task) {
  const pool = matches.filter(hit=>hit.row.types.includes(type)).map(hit=>({
    ...hit,recommendation:assess(hit,hit.row,families,Object.keys(task).length)
  })).sort(byScore);
  return pool[firstPick(pool)];
}

function recommend(pool) {
  const seen = new Set(), ordered = [];
  // The first remaining row is the leader before any variety bonus.
  pool.sort(byScore);
  while (pool.length) {
    let best = ordered.length ? 0 : firstPick(pool), score = pool[best].recommendation.score;
    if (ordered.length) {
      for (const [i,hit] of pool.entries()) {
        const r = hit.recommendation;
        r.novelty = Number(r.conflicts<=pool[0].recommendation.conflicts &&
          r.families.some(t=>!seen.has(t)));
        const adjusted = r.score+.5*r.novelty;
        if (adjusted>score || adjusted===score && tie(hit,pool[best])<0) {
          best = i;
          score = adjusted;
        }
      }
    }
    const [hit] = pool.splice(best,1);
    hit.recommendation.score = score;
    for (const type of hit.recommendation.families) seen.add(type);
    ordered.push(hit);
  }
  return ordered;
}

export function ranked({scenario:s,filters:f}, db) {
  const task=searchTask(s,f);
  const results = [];
  for (const row of db.rows) {
    if (row.season >= (s.before ?? 10000) || !(s.grades ?? ["A","B","C"]).includes(row.grade) ||
        f.type && !row.types.includes(f.type) || f.piece && !row.pieces.includes(f.piece)) continue;
    if (s.evidence && !f.evidence && !eligible(row,s)) continue;
    if (f.metric) {
      const hit = matchMetrics(row,s.evidence ? {...f,evidence:s.evidence} : f);
      if (hit) results.push(hit);
    } else {
      let best;
      for (const option of row.tasks) {
        if (option.layoutOnly || option.kind !== s.mechanism || f.piece && f.piece !== option.piece) continue;
        const match = compare(task,s.tolerances,scopedFields(row,option,s,db));
        if (f.basis && !Object.values(match.details).some(d => d.basis.includes(f.basis))) continue;
        if (!match.hits) continue;
        const recommendation = assess(match,row,db.families[s.mechanism],Object.keys(task).length);
        if (!best || recommendation.score > best.recommendation.score)
          best = {row,option,...match,recommendation};
      }
      if (best) results.push(best);
    }
  }
  return f.metric ? results.sort((a,b)=>compareMetrics(a,b) || tie(a,b)) : recommend(results);
}

export function bandCounts(c,band) {
  if (!band.metric || c.motion_metric!==band.metric) return;
  const split = c.factor==null ? "check" : "test";
  const rows = c.trials.filter(r=>r.split===split);
  const inside = {}, decisions = rows.map(()=>({}));
  for (const key of ["observed","modeled","corrected"]) {
    if (rows[0]?.[key]==null) continue;
    rows.forEach((r,i)=>{
      decisions[i][key] = Math.abs(r[key]-band.target)<=band.margin+
        2*Number.EPSILON*Math.max(band.target,Math.abs(r[key]),band.margin);
    });
    inside[key] = decisions.filter(d=>d[key]).length;
  }
  return {n:rows.length,split,inside,decisions};
}

export function checks({scenario:s,filters:f},db) {
  const kind = f.metric==="roller-angular-speed" ? "intake" : f.metric==="drive-speed" ? "drive" : s.mechanism;
  const grades = s.grades ?? ["A","B","C"];
  const family = db.calibration[kind];
  const cases = family.cases.filter(c=>{
    const row = db.rows.find(r=>r.id===c.id);
    return grades.includes(c.grade) && c.season < (s.before ?? 10000) &&
      (!f.type || row.types.includes(f.type)) && (!f.piece || row.pieces.includes(f.piece)) &&
      (!f.basis || f.basis===(c.metric==="shaft_rad_s" ? "observer" : "team"));
  });
  return {kind,grades,cases,gap:family.gap};
}
