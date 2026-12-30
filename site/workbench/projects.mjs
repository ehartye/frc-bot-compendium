import {describe} from "./tips.mjs";
import {restore} from "./state.mjs";
import {exampleProject} from "./project.mjs";

const schema="workbench-project/v1";
const prefix="frc-compendium/project/v1/";
const keyFor=name=>prefix+name.trim().toLowerCase();
const $=id=>document.getElementById(id);
function validName(name) {
  if (typeof name!=="string" || !name.trim() || name.length>80 || /[\x00-\x1f]/.test(name))
    throw Error("Enter a project name of up to 80 characters.");
  return name.trim();
}
export function projectBrowser(db,{current,load,robot,journal,jumpTo,download,notify,button,el,label,preset}) {
  const dialog=$("library"),name=$("project-name"),kind=$("project-kind"),error=$("project-error");
  const bench=document.querySelector(".bench");
  let active="",version=null,baseline;
  const snapshot=()=>({study:current(),robot:robot.snapshot(),record:journal.snapshot()});
  function identify(title,raw=null) {
    active=title;
    version=raw;
    bench.classList.toggle("personal",!!title);
    $("project-title").textContent=title || "Engineering";
    for (const d of document.querySelectorAll(".routes details")) d.open=false;
    baseline=JSON.stringify(snapshot());
  }
  function maySwitch() {
    return (baseline===JSON.stringify(snapshot()) && $("validation").hidden) ||
      confirm("Leave without saving your changes? Cancel to save this project first.");
  }
  function validateParts(doc) {
    if (doc.robot!==undefined) robot.validate(doc.robot);
    if (doc.record!==undefined) journal.validate(doc.record);
  }
  function activate(doc,raw=null) {
    if (doc.schema!==schema || !doc.study) throw Error("Choose a workbench project.");
    const title=validName(doc.name);
    const study=restore(doc.study,db);
    validateParts(doc);
    if (!maySwitch()) return;
    load(study);
    if (doc.robot) robot.open(doc.robot); else robot.reset();
    journal.resume(doc.record);
    identify(title,raw);
    dialog.close();
    jumpTo($("define"));
  }
  function pack(title) {
    if (!$("validation").hidden) throw Error("Apply or undo edits and correct highlighted fields before saving.");
    const doc={schema,name:validName(title),updated:new Date().toISOString(),...snapshot()};
    validateParts(doc);
    return doc;
  }
  function report(err) {
    const message=err.name==="QuotaExceededError" || err.name==="SecurityError" ?
      "Browser storage is full or unavailable. Use Download project to keep a file." : err.message;
    if (dialog.open) error.textContent=message; else notify(message);
  }
  function write(doc,expected=null) {
    const key=keyFor(doc.name), raw=JSON.stringify(doc);
    if (localStorage.getItem(key)!==expected)
      throw Error("This name is already saved or has changed in another tab. Choose a different name or reload it.");
    localStorage.setItem(key,raw);
    return raw;
  }
  function save(title,copy=false) {
    try {
      const doc=pack(title);
      const raw=write(doc,copy?null:version);
      identify(doc.name,raw);
      dialog.close();
      notify("Saved "+doc.name+" in this browser.");
    } catch(err) { report(err); }
  }
  function list() {
    const host=$("project-list");
    host.replaceChildren();
    try {
      const entries=[];
      for (const key of Object.keys(localStorage).filter(k=>k.startsWith(prefix))) {
        const raw=localStorage.getItem(key);
        try {
          const doc=JSON.parse(raw);
          if (doc.schema!==schema || key!==keyFor(validName(doc.name))) throw Error();
          entries.push({doc,raw,key});
        } catch { el(host,"p","Unreadable project · "+key.slice(prefix.length)); }
      }
      for (const {doc,raw,key} of entries.sort((a,b)=>String(b.doc.updated).localeCompare(String(a.doc.updated)))) {
        const row=el(host,"div",null,"wb-row");
        button(row,doc.name,()=>{try {activate(doc,raw);} catch(err) {report(err);}});
        el(row,"small",String(doc.study?.scenario?.mechanism??"")+" · "+new Date(doc.updated).toLocaleDateString());
        const remove=button(row,"Delete",()=>{
          if (!confirm("Delete "+doc.name+" from this browser?")) return;
          try {
            if (localStorage.getItem(key)!==raw) throw Error("This project changed. Reopen Projects to refresh.");
            localStorage.removeItem(key);
            if (active && keyFor(active)===key) version=null;
            list();
          } catch(err) {report(err);}
        });
        remove.setAttribute("aria-label","Delete "+doc.name);
      }
      if (!entries.length) el(host,"p","No saved projects yet.");
    } catch(err) {report(err);}
  }
  function show() {
    error.textContent="";
    name.value="";
    kind.value=current().scenario.mechanism;
    $("samples").hidden=!active;
    $("keep-layout").checked=false;
    $("keep-layout").parentElement.hidden=!robot.snapshot();
    dialog.showModal();
    list();
    if (!$("project-list").querySelector("button")) name.focus();
  }
  for (const k of Object.keys(db.presets)) kind.add(new Option(label(k),k));
  name.dataset.tipTrigger="hover";
  describe(name,"Choose a unique name for a new project or a copy of your current work.");
  describe(kind,"Choose the mechanism for a new project. Saving a copy keeps the current mechanism.");
  describe($("keep-layout"),"Keep the current robot so you can add the mechanism from a study file. Full project backups always load their own layout.");
  $("projects").onclick=show;
  $("close-library").onclick=()=>dialog.close();
  $("save-project").onclick=()=>active?save(active):show();
  $("save-copy").onclick=()=>save(name.value,true);
  $("new-project").onsubmit=e=>{
    e.preventDefault();
    try {
      const title=validName(name.value);
      const scenario=structuredClone(db.presets[kind.value]);
      delete scenario.tolerances;
      delete scenario.before;
      delete scenario.grades;
      const study=restore({schema:"workbench/v1",scenario,project:exampleProject(scenario)},db);
      if (!maySwitch()) return;
      const next={schema,name:title,updated:new Date().toISOString(),study};
      let raw=null;
      try {raw=write(next);}
      catch(err) {
        if (!["QuotaExceededError","SecurityError"].includes(err.name)) throw err;
      }
      load(study);
      robot.reset();
      journal.resume();
      identify(title,raw);
      dialog.close();
      jumpTo($("define"));
      notify(raw?"Created "+title+". Review the starting values and use Save project after editing.":
        "Browser storage is unavailable. Use Projects → Download project to keep a copy.");
    } catch(err) {report(err);}
  };
  $("samples").onclick=()=>{
    if (!maySwitch()) return;
    preset("shooter");
    robot.reset();
    journal.resume();
    identify("");
    dialog.close();
    jumpTo($("define"));
  };
  $("backup").onclick=()=>{
    try {download(pack(active||name.value||label(current().scenario.mechanism)),"workbench-project");}
    catch(err) {report(err);}
  };
  $("open").onclick=()=>$("file").click();
  $("file").onchange=async e=>{
    const file=e.target.files[0];
    e.target.value="";
    if (!file) return;
    try {
      if (file.size>12*1024*1024) throw Error("Use a project file under 12 MiB.");
      const doc=JSON.parse(await file.text());
      if (doc?.schema===schema) return activate(doc);
      if (file.size>4*1024*1024) throw Error("Use a study, robot or record under 4 MiB.");
      const title=file.name.replace(/\.json$/i,"").slice(0,80)||"Imported";
      if (doc?.schema==="whole-robot/v1") {
        if (robot.snapshot() && !confirm("Replace this project's robot layout?")) return;
        robot.open(doc);
        dialog.close();
        jumpTo($("robot"));
      } else if (doc?.schema==="engineering-record/v1") {
        const last=doc.revisions?.at(-1);
        activate({schema,name:title,study:last?.study,record:doc,robot:last?.robot});
        if (!dialog.open) jumpTo($("decide"));
      } else {
        activate({schema,name:title,study:doc,robot:$("keep-layout").checked?robot.snapshot():undefined});
      }
    } catch(err) {report(err);}
  };
  identify("");
  return {shared:()=>identify("Shared study")};
}
