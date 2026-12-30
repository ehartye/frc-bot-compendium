import {valid} from "./scalar.mjs";
import {guidance,explain} from "./help.mjs";
import {describe as addTip,fields as tips} from "./tips.mjs";

const labels = {
  profiles:"Motor types", motors:"Motor counts", reduction:"Gear ratio (motor turns per output turn)",
  efficiency:"Gear efficiency (fraction)", radius_m:"Radius (m)", angle_deg:"Launch angle (°)",
  transfer:"Speed transfer (fraction)", inertia_kg_m2:"Rotational inertia (kg·m²)",
  gap_mm:"Roller gap (mm)", load_nm:"Roller load (N·m)", carriage_kg:"Carriage mass (kg)",
  travel_m:"Lift distance (m)", arm_kg:"Arm mass (kg)", length_m:"Arm length (m)",
  friction:"Tire friction coefficient", sweep_deg:"Turret sweep (°)", latency_s:"Start delay (s)"
};
export const choiceName = key=>labels[key] ?? key;
const pair = ["Free speed (rpm)","Stall torque (N·m)"];
const decimal = /^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i;
const number = text=>decimal.test(text.trim()) ? Number(text) : NaN;

export function checkChoices(key,values) {
  if (!values.length) return "Check at least one choice or add a value.";
  if (key==="profiles") {
    if (values.length>4) return "Choose up to four motor types.";
    if (values.some(v=>v.length!==2 || !v.every(n=>valid("free_rpm",n))))
      return "Pair a positive speed with a positive torque for each motor.";
  } else if (values.some(v=>!valid(key,v) || (v>0 && v<1e-9))) {
    if (key==="motors") return "Enter whole motor counts of 1 or more.";
    if (key==="angle_deg") return "Use angles above 0° and below 90°.";
    if (["efficiency","transfer"].includes(key)) return "Use a fraction above 0 and up to 1, such as 0.8.";
    return valid(key,0) ? "Enter a number of zero or more." : "Enter a positive number.";
  }
  return new Set(values.map(String)).size===values.length ? "" : "Change or uncheck repeated choices.";
}

export function parseSheet(key,text) {
  const lines=text.trim().split(/\r?\n/);
  const cells=line=>line.split(/ *[,\t;] *| +/).map(number);
  return key==="profiles"
    ? text.includes("/") ? text.trim().split(/[,;\n]+/).map(v=>v.split("/").map(number)) : lines.map(cells)
    : lines.flatMap(cells);
}

// Keep the draft in the controls. Only checked, validated numbers reach the study.
export function choices(panel,axes,maxMotors,{el,button},pending) {
  const guided=maxMotors!==undefined, limit=guided?256:64;
  const layout=el(panel,"div",null,"choice-layout");
  const meter=el(layout,"aside",null,"case-meter");
  const tiles=el(meter,"div",null,"case-tiles");
  tiles.setAttribute("aria-hidden","true");
  for (let i=0;i<limit;i++) el(tiles,"i");
  const readout=el(meter,"div");
  const total=el(readout,"strong");
  total.setAttribute("role","status");
  const equation=el(readout,"div",null,"case-product");
  const warning=el(meter,"div",null,"case-warning");
  warning.setAttribute("role","status");
  const why=explain(meter,"How does this add up?","One square represents one combination. Multiply the checked counts below. "+(guided?
    "Each motor type counts once. We try one motor through your cap for every type.":
    "Try every checked gear ratio with every checked motor count. Choose 2–64 combinations."));
  const breakdown=el(why,"div");
  // A sticky phone preview expands in the normal flow to leave the controls accessible.
  why.ontoggle=()=>{
    if (why.open) meter.scrollIntoView({block:"nearest",behavior:"instant"});
  };
  const editor=el(layout,"div",null,"choice-editor");
  let cap;
  if (guided) {
    cap=el(el(editor,"label","Motor cap"),"input");
    Object.assign(cap,{type:"number",min:1,max:8,step:1,value:maxMotors,oninput:changed});
    addTip(cap,tips["Motor cap"]);
  }
  const fields=[];
  editor.addEventListener("focusin",event=>{
    if (getComputedStyle(meter).position==="sticky" &&
        event.target.getBoundingClientRect().top<meter.getBoundingClientRect().bottom &&
        editor.getBoundingClientRect().left===meter.getBoundingClientRect().left)
      event.target.scrollIntoView({block:"center",behavior:"instant"});
  });

  function refresh() {
    if (cap) {
      maxMotors=cap.valueAsNumber;
      if (!Number.isInteger(maxMotors) || maxMotors<1 || maxMotors>8) {
        cap.setAttribute("aria-invalid","true");
        maxMotors=0;
      } else cap.removeAttribute("aria-invalid");
    }
    const factors=guided?[maxMotors]:[];
    const names=guided?["Motor counts ("+maxMotors+")"]:[];
    let first=guided && !maxMotors ? cap : undefined;
    const data=guided?{maxMotors}:{};
    for (const {key,list,error,counter,paste} of fields) {
      const rows=Array.from(list.children).filter(row=>row.firstChild.checked);
      const values=rows.map(row=>{
        const nums=Array.from(row.querySelectorAll("input[type=text]"),x=>number(x.value));
        return key==="profiles"?nums:nums[0];
      });
      data[key]=values;
      factors.push(values.length);
      names.push(choiceName(key).split(" (")[0]+" ("+values.length+")");
      counter.textContent=values.length+" selected";
      error.textContent=checkChoices(key,values);
      list.toggleAttribute("data-error",!!error.textContent);
      if (paste.value.trim()) first??=paste;
      if (error.textContent) first??=list.querySelector("input:checked") ?? list.querySelector("input") ?? list.parentElement.querySelector("button");
    }
    const size=factors.reduce((a,b)=>a*b,1);
    const range=size>limit?"Over by "+(size-limit)+". Uncheck a choice to reduce the total.":
      !guided && size===1?"Select at least two combinations.":"";
    total.textContent="Preview · "+size+" / "+limit+" combinations";
    equation.textContent=factors.join(" × ")+" = "+size;
    breakdown.textContent=names.join(" × ");
    warning.textContent=first ? (first===cap?"Enter a whole motor count from 1 to 8.":first.tagName==="TEXTAREA"?"Use the pasted values or clear them.":"Check the highlighted choices.") : range;
    meter.toggleAttribute("data-error",!!warning.textContent);
    let i=0;
    for (const tile of tiles.children) tile.toggleAttribute("data-on",i++<size);
    return {data,first:first || (range && fields[0].list.querySelector("input"))};
  }
  function changed() { refresh(); pending(); }
  for (const [key,initial] of Object.entries(axes)) {
    const motor=key==="profiles", name=choiceName(key);
    const field=el(editor,"fieldset",null,"choice-field");
    const legend=el(field,"legend",name);
    const counter=el(legend,"span");
    if (motor) el(field,"small","Each row is one motor. Replace synthetic examples with ratings at the same voltage.");
    const list=el(field,"div",null,"choice-list"+(motor?" motor-list":""));
    const error=el(field,"div",null,"wb-error");
    error.id=(guided?"guided-":"trade-")+key+"-error";
    error.setAttribute("role","status");
    function append(value) {
      const row=el(list,"div",null,"choice-row");
      const check=el(row,"input");
      check.type="checkbox";
      addTip(check,"Include this "+(motor?"motor type":"value")+" in the hardware search. Unchecked choices are dropped when you apply.");
      check.checked=true;
      const inputs=(motor?value:[value]).map((n,i)=>{
        const label=motor?el(row,"label",pair[i]):row;
        const input=el(label,"input");
        input.type="text";
        input.inputMode=key==="motors"?"numeric":"decimal";
        input.value=n;
        input.setAttribute("aria-describedby",error.id);
        addTip(input,motor?(i?guidance.stall_nm:guidance.free_rpm):guidance[key]);
        return input;
      });
      const remove=button(row,"×",()=>{
        const focus=(row.nextSibling??row.previousSibling)?.firstChild??add;
        row.remove();
        renumber();
        changed();
        focus.focus();
      });
      const describe=()=>{
        const v=inputs.map(input=>input.value||"blank").join(" / ");
        check.setAttribute("aria-label","Include "+name+" "+v);
        remove.setAttribute("aria-label","Remove "+name+" "+v);
      };
      row.oninput=()=>{
        for (const input of inputs) input.disabled=!check.checked;
        describe();
        changed();
      };
      describe();
      return inputs[0];
    }
    function renumber() {
      Array.from(list.children).forEach((row,i)=>{
        row.querySelectorAll("input[type=text]").forEach((input,j)=>
          input.setAttribute("aria-label",(motor?pair[j]:name)+" choice "+(i+1)));
      });
    }
    for (const value of initial) append(value);
    renumber();
    const tools=el(field,"div",null,"choice-tools");
    const add=button(tools,motor?"+ Add motor":"+ Add",()=>{
      const input=append(motor?["",""]:"");
      renumber();
      changed();
      input.focus();
    });
    add.setAttribute("aria-label","Add "+(motor?"motor":name));
    const advanced=el(tools,"details",null,"choice-paste");
    el(advanced,"summary","Paste from spreadsheet");
    const paste=el(el(advanced,"label",motor?"One motor per row. Paste rpm and N·m in two columns or use 6000/3, 5000/4.":"Paste a row, column or comma-separated list."),"textarea");
    paste.maxLength=12000;
    addTip(paste,motor?"Paste one motor per line with free speed in rpm first and stall torque in N·m second. Replace choices updates this motor list.":"Paste values for "+name+". Replace choices swaps this list for the pasted values.");
    const problem=el(advanced,"div",null,"wb-error");
    problem.setAttribute("role","status");
    paste.oninput=()=>{
      const values=parseSheet(key,paste.value);
      problem.textContent=paste.value.trim()?checkChoices(key,values) || (values.length>limit?"Paste up to "+limit+" choices.":""):"";
      changed();
    };
    button(advanced,"Replace choices",()=>{
      paste.oninput();
      if (problem.textContent || !paste.value.trim()) { paste.focus(); return; }
      list.replaceChildren();
      for (const value of parseSheet(key,paste.value)) append(value);
      renumber();
      paste.value="";
      advanced.open=false;
      changed();
      list.firstChild.firstChild.focus();
    });
    button(advanced,"Clear paste",()=>{paste.value="";paste.oninput();paste.focus();});
    fields.push({key,list,error,counter,paste});
  }
  refresh();
  return ()=>{
    const {first,data}=refresh();
    if (!first) return data;
    if (first.closest("details")) first.closest("details").open=true;
    first.focus();
    first.scrollIntoView({block:"center",behavior:"instant"});
    return null;
  };
}
