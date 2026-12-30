import {describe} from "./tips.mjs";
import {appendRecord,inspect,markdown,prompts,same} from "./engineering.mjs";
import {restore,validate,ranked} from "./state.mjs";

const hints=["Name the change and the trade-off.","Which load, loss or measurement could move the result?",
  "Describe a useful pattern or failure.","Specify the load, setup and exceptions.",
  "Name the concern, or say review pending.","Give an owner, test and measurable threshold."];
const topics=["Transmission","Geometry","Power budget","Timing","Sensing","Packaging"];
const actions=["Compare alternatives","Check a limiting assumption","Repeat loaded trials","Investigate a failure"];
function suggestion(topic,action,{lesson,conditions,source}) {
  const data={schema:"curation-suggestion/v1",status:"unverified",topic,action};
  if (lesson || conditions || source) {
    if (![lesson,conditions,source].every(s=>typeof s==="string" && s.trim() && s.length<=360 && !/[\x00-\x1f\x7f]/.test(s)))
      throw Error("Complete all three public fields or leave them all blank.");
    const url=URL.canParse(source) && new URL(source);
    if (!url || url.protocol!=="https:" || url.username || url.password || url.search || url.hash ||
        !url.hostname.includes(".") || /(?:\.local|\.internal|\.localhost|\.\d+)$/.test(url.hostname))
      throw Error("Use a public HTTPS source without credentials, query strings or fragments.");
    Object.assign(data,{lesson,conditions,source});
  }
  return data;
}
export function draft(topic,action,reviewed,consent,entry={}) {
  if (!topics.includes(topic) || !actions.includes(action) || reviewed!==true || consent!==true)
    throw Error("Review the preview and confirm permission first.");
  return suggestion(topic,action,entry);
}

export function journal(db,current,assembly,{el,button,select,download,load}) {
  const host=document.getElementById("journal");
  const checks={study:s=>restore(s,db),request:r=>validate(r,db)};
  let record,reports;
  const fields=el(host,"div",null,"trial-fields");
  const candidate=el(el(fields,"label","Candidate name"),"input");
  describe(candidate,"Name the design you’re tracking so you can recognize it across revisions.");
  candidate.maxLength=128;
  candidate.placeholder="Name this design";
  const stage=select(fields,"Design stage",[["conceptual","Conceptual"],["preliminary","Preliminary"]],"conceptual",()=>{});
  const notes=el(host,"div",null,"reflection");
  const answers=Object.entries(prompts).map(([key,prompt],i)=>{
    const input=el(el(notes,"label",prompt),"textarea");
    input.maxLength=360;
    input.placeholder=hints[i];
    describe(input,hints[i]);
    input.rows=3;
    return [key,input];
  });
  const toggle=(root,title)=>{
    const label=el(root,"label",null,"journal-toggle");
    const field=el(label,"input");
    field.type="checkbox";
    label.append(" "+title);
    describe(field,({
      "Include the current Robot estimates":"Save a snapshot of the current whole-robot estimates with this revision.",
      "I reviewed this exact draft.":"Check after reading the preview and removing any private details.",
      "I have permission and consent to prepare this draft for sharing.":"Confirm you may share this material. Downloading the suggestion saves a file locally."
    })[title]);
    return field;
  };
  const include=toggle(host,"Include the current Robot estimates");
  const actionsRow=el(host,"div",null,"wb-row");
  const message=el(host,"p");
  message.setAttribute("role","status");
  const history=el(host,"div");
  const snapshot=()=>{
    const state=current();
    const refs=state.pins.map(id=>({id,sources:db.rows.find(r=>r.id===id).sources.filter(u=>u.startsWith("https://"))})).filter(r=>r.sources.length);
    return {...state,study:{candidate:candidate.value.trim(),stage:stage.value},refs};
  };
  function resetFields() {
    for (const [,input] of answers) input.value="";
    include.checked=false;
  }
  function open(doc) {
    const results=inspect(doc,checks);
    const last=doc.revisions.at(-1);
    load(structuredClone(last.study));
    if (last.robot) assembly.open(structuredClone(last.robot));
    record=doc;
    reports=results;
    resetFields();
    include.checked=!!last.robot;
    candidate.value=last.study.study.candidate;
    stage.value=last.study.study.stage;
    refresh();
  }
  button(actionsRow,"Save revision",()=>{
    try {
      if (current().study && current().study.candidate!==candidate.value.trim())
        throw Error("Use the imported candidate name.");
      const values=Object.fromEntries(answers.map(([key,input])=>[key,input.value.trim()]));
      const robot=include.checked?assembly.snapshot():undefined;
      if (include.checked && !robot) throw Error("Load an assembly in Robot first.");
      const next=appendRecord(record,snapshot(),values,robot,checks);
      reports=inspect(next,checks);
      record=next;
      resetFields();
      include.checked=!!robot;
      refresh();
      message.textContent="Revision "+record.revisions.length+" saved in this tab. Export the record before leaving.";
    } catch(e) { message.textContent=e.message; }
  });
  const json=button(actionsRow,"Export record",()=>download(record,"engineering-record"));
  const md=button(actionsRow,"Export Markdown",()=>download(markdown(record,reports),"engineering-record","md"));
  const clear=button(actionsRow,"Start new record",()=>{
    if (confirm("Discard this tab’s record and reflections? Export first to keep them.")) {
      record=reports=undefined;
      resetFields();
      candidate.value="";
      stage.value="conceptual";
      refresh();
    }
  });
  function refresh() {
    history.replaceChildren();
    json.disabled=md.disabled=clear.disabled=!record;
    message.textContent="";
    const state=current();
    if (state.study && !record) {
      candidate.value=state.study.candidate;
      stage.value=state.study.stage;
    }
    if (!record) return;
    const last=record.revisions.at(-1);
    const matches=same(restore(last.study,db),restore(snapshot(),db)) &&
      (!state.study || state.study.candidate===last.study.study.candidate) &&
      same(last.robot,include.checked?assembly.snapshot():undefined);
    message.textContent=matches?"Latest revision matches this setup. Export saves recorded revisions only.":
      "Setup changed. Saved revisions are history only. Save a new revision before export.";
    const text=markdown(record,reports).split("\n## ").slice(1);
    for (let i=text.length-1;i>=0;i--) {
      const card=el(history,"details",null,"trial-card");
      card.open=i===text.length-1;
      const [title,...body]=text[i].split("\n\n");
      el(card,"summary",title.replace("Latest",matches?"Current":"History"));
      for (const section of body) {
        const [name,value]=section.split("\n");
        el(card,"strong",name.replaceAll("**",""));
        el(card,"p",value?.replace(/\\(.)/g,"$1"));
      }
      const {study}=record.revisions[i];
      for (const pin of study.pins) {
        const hit=ranked(study,db).find(h=>h.row.id===pin);
        el(card,"p",pin+" · "+(hit?"grade "+hit.row.grade+" · "+(hit.known??"metric search")+" known. Check original task and hardware.":"Outside current search or missing comparable evidence."));
      }
    }
    if (matches) contribution(history);
  }
  candidate.oninput=stage.onchange=include.onchange=refresh;
  function contribution(root) {
    const box=el(root,"details",null,"trial-card");
    el(box,"summary","Suggest a topic for future curation");
    el(box,"p","Start with a topic. Optionally write a public lesson from scratch with its conditions and supporting source. Exclude private information. Check the source is public and you have sharing rights. Nothing uploads or becomes evidence.");
    const choices=el(box,"div",null,"trial-fields");
    const pick=(name,items)=>select(choices,name,items.map(s=>[s,s]),items[0],preview);
    const topic=pick("Topic",topics), action=pick("Follow-up",actions);
    const entries=el(box,"div",null,"reflection");
    const inputs=["Public lesson","Conditions for reuse","Public HTTPS citation"].map(title=>{
      const input=el(el(entries,"label",title),"textarea");
      describe(input,({
        "Public lesson":"Summarize what another team can learn without including private team notes.",
        "Conditions for reuse":"Explain when this lesson applies and what could change the outcome.",
        "Public HTTPS citation":"Link to a public source another team can verify. Leave out private links and tracking parameters."
      })[title]);
      input.maxLength=360;
      input.rows=3;
      input.oninput=preview;
      return input;
    });
    const entry=()=>({lesson:inputs[0].value.trim(),conditions:inputs[1].value.trim(),source:inputs[2].value.trim()});
    const output=el(box,"pre");
    const reviewed=toggle(box,"I reviewed this exact draft.");
    const consent=toggle(box,"I have permission and consent to prepare this draft for sharing.");
    const save=button(box,"Download suggestion",()=>download(draft(topic.value,action.value,reviewed.checked,consent.checked,entry()),"curation-suggestion"));
    reviewed.onchange=consent.onchange=()=>{save.disabled=!reviewed.checked || !consent.checked;};
    function preview() {
      try {
        output.textContent=JSON.stringify(suggestion(topic.value,action.value,entry()),null,2);
        reviewed.disabled=consent.disabled=false;
      } catch(e) {
        output.textContent=e.message;
        reviewed.disabled=consent.disabled=true;
      }
      reviewed.checked=consent.checked=false;
      save.disabled=true;
    }
    preview();
  }
  function resume(doc) {
    reports=doc?inspect(doc,checks):undefined;
    record=doc;
    resetFields();
    candidate.value=doc?.revisions.at(-1).study.study.candidate??"";
    stage.value=doc?.revisions.at(-1).study.study.stage??"conceptual";
    include.checked=!!doc?.revisions.at(-1).robot;
    refresh();
  }
  return {refresh,open,resume,validate:doc=>inspect(doc,checks),snapshot:()=>structuredClone(record)};
}
