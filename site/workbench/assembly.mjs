import {describe,fields as help} from "./tips.mjs";
import {families,integrate,proposal} from "./robot.mjs";
import {validate} from "./state.mjs";
import {calculate} from "../physics.mjs";

function snapshot({scenario,caseIndex}) {
  const sample=calculate(scenario)?.samples[caseIndex??0];
  if (!sample) throw Error("Choose a modeled case first.");
  return structuredClone({...scenario,model:sample.inputs});
}

function part(request) {
  const type=families[request.mechanism][0];
  const template={
    drive:[38,90,0,3,0,0,100,650,650,180],
    intake:[6,35,0,1,280,0,315,180,500,180],
    shooter:[10,60,2.5,1,-100,0,400,300,260,300]
  };
  const [kg,amps,start_s,duration_s,x,y,z,length,width,height]=
    template[request.mechanism]??[5,25,1,1,0,0,350,200,200,200];
  return {request,type,kg,amps,start_s,duration_s,x,y,z,length,width,height};
}

export function exampleRobot(db) {
  return {schema:"whole-robot/v1",candidate:"Relay",before:db.presets.drive.before,
    basis:"Synthetic estimates. Drive includes frame, battery and other hardware.",
    limits:{kg:60,amps:140,idle_A:8,cycle_s:4,length:800,width:750,height:900},
    parts:["drive","intake","shooter"].map(k=>part(snapshot({scenario:db.presets[k]})))};
}

export function history(robot,archive) {
  const {before,proposals:[{mechanisms}]}=proposal(robot);
  const prior=archive.filter(r=>r.season<before);
  const matches=prior.filter(r=>mechanisms.every(m=>r.tags.includes(m)));
  return {matches,missing:mechanisms.filter(m=>!prior.some(r=>r.tags.includes(m)))};
}

const $=id=>document.getElementById(id);
const colors=["#70ccff","#ffc762","#77ebbe","#fc9ac5","#d6acff","#ff9767","#bcc7d2"];
const labels={kg:"Mass · kg",amps:"Current · A",idle_A:"Idle · A",cycle_s:"Cycle · s",
  start_s:"Start · s",duration_s:"Run · s",length:"Length · mm",width:"Width · mm",height:"Height · mm",
  x:"X · mm",y:"Y · mm",z:"Z · mm",candidate:"Candidate",before:"Before year",basis:"Basis for estimates"};

export function assembly(db,current,{el,button,link,select,download,fmt}) {
  const inputs=$("robot-inputs"),report=$("robot-report"),capture=$("capture"),save=$("save-robot");
  const screen=doc=>integrate(doc,s=>validate(s,db));
  let robot;
  const signed=n=>(n>0?"+":"")+fmt(n);
  function field(host,obj,key) {
    const input=el(el(host,"label",labels[key]),key==="basis"?"textarea":"input");
    const shared=obj===robot.limits;
    const dimension={length:"front to back",width:"side to side",height:"bottom to top"}[key];
    describe(input,dimension ? (shared?"Maximum space available for the robot":"Space taken up by this mechanism")+", "+dimension+" in millimeters." : {
      candidate:"Name this whole-robot layout so you can compare it with another proposal.",
      before:help["Before year"],
      basis:"Record the sources and assumptions behind the mass, current, timing and size estimates.",
      kg:shared?"Maximum combined mass of the robot parts in this study.":"Mass of this mechanism including its motors, mounting and hardware.",
      amps:shared?"Maximum total current during the cycle, including idle draw.":"Estimated current drawn while this mechanism runs. Simultaneous draws add together.",
      idle_A:"Current used throughout the cycle, even when no mechanism is active.",
      cycle_s:"Time available to finish all actions in one scoring cycle.",
      start_s:"Seconds from the start of the cycle until this mechanism turns on.",
      duration_s:"How long this mechanism runs. Overlapping actions add to peak current.",
      x:"Center of the mechanism along the robot’s length, measured from the middle in millimeters.",
      y:"Center of the mechanism across the robot’s width, measured from the middle in millimeters.",
      z:"Height of the mechanism’s center above the floor in millimeters."
    }[key]);
    const numeric=!["candidate","basis"].includes(key);
    if (numeric) { input.type="number"; input.step="any"; }
    else input.maxLength=128;
    input.value=obj[key];
    input.oninput=()=>{
      obj[key]=numeric?input.valueAsNumber:input.value;
      update();
    };
  }
  function fields(host,obj,keys) {
    const grid=el(host,"div",null,"robot-fields");
    for (const key of keys) field(grid,obj,key);
  }
  function render(focus) {
    inputs.replaceChildren();
    if (robot) {
      el(inputs,"h3","Shared limits");
      el(inputs,"p","Open a mechanism below to edit its load, box and timing. All distances in mm.");
      fields(inputs,robot,["candidate","before"]);
      field(inputs,robot,"basis");
      fields(inputs,robot.limits,["kg","amps","idle_A","cycle_s","length","width","height"]);
      for (const [i,p] of robot.parts.entries()) {
        const box=el(inputs,"details"),kind=p.request.mechanism;
        box.open=p===focus;
        el(box,"summary",(i+1)+" · "+kind+" · "+p.request.model.motors+" motors at "+p.request.model.reduction+"∶1");
        select(box,"Archive design",families[kind].map(v=>[v,v]),p.type,v=>{p.type=v;update();});
        fields(box,p,["kg","amps","start_s","duration_s","x","y","z","length","width","height"]);
        const details=el(box,"details");
        el(details,"summary","Frozen task and model");
        el(details,"pre",JSON.stringify(p.request,null,2));
        button(box,"Remove "+kind,()=>{
          robot.parts.splice(i,1);
          if (!robot.parts.length) robot=undefined;
          render();
        });
      }
    }
    update();
  }
  function refresh() {
    const {scenario,caseIndex}=current();
    const replace=robot?.parts.some(p=>p.request.mechanism===scenario.mechanism);
    capture.textContent=(replace?"Replace ":"Capture ")+scenario.mechanism+" · case "+((caseIndex??0)+1);
    capture.disabled=!scenario.model || !!document.querySelector('[data-step]:not(#robot) :is([aria-invalid="true"],[data-pending])');
    $("capture-info").textContent=capture.disabled?"Fix the mechanism inputs or choose a model.":
      replace?"Review retained loads, box and timing after replacement.":"New rows use example estimates.";
  }
  capture.onclick=()=>{
    const request=snapshot(current());
    if (!robot) robot={...exampleRobot(db),candidate:"My robot",before:request.before??db.presets.drive.before,parts:[]};
    const prior=robot.parts.find(p=>p.request.mechanism===request.mechanism);
    const row=prior??part(request);
    if (prior) prior.request=request;
    else robot.parts.push(row);
    render(row);
  };
  function open(doc) {
    screen(doc);
    robot=doc;
    render();
  }
  $("demo-robot").onclick=()=>open(exampleRobot(db));
  save.onclick=()=>{screen(robot);download(robot,"whole-robot");};
  function update() {
    refresh();
    report.replaceChildren();
    save.disabled=true;
    $("robot-error").textContent="";
    if (!robot) {
      inputs.textContent="Capture the plotted mechanism to start a robot layout.";
      return;
    }
    let r;
    try {r=screen(robot);}
    catch (err) { $("robot-error").textContent=err.message;return; }
    save.disabled=false;
    const {limits,parts}=robot;
    el(report,"div",r.conflict?"Resolve conflicts · estimates":"Estimate · verify on hardware","wb-kicker");
    const stats=el(report,"div",null,"robot-stats");
    for (const [label,value,unit,margin] of [
      ["Total mass",r.kg,"kg",r.margins.kg],["Peak draw",r.peak_A,"A",r.margins.amps],
      ["Scoring cycle",r.cycle_s,"s",r.margins.cycle_s],["Wall clearance",r.margins.envelope_mm,"mm",null]]) {
      const cell=el(stats,"div",label);
      el(cell,"strong",fmt(value)+" "+unit);
      if (margin!==null) el(cell,"span",signed(margin)+" "+unit+" left");
      if ((margin??value)<0) cell.classList.add("deficit");
    }
    const shooter=parts.find(p=>p.request.mechanism==="shooter");
    const drive=parts.find(p=>p.request.mechanism==="drive");
    if (drive && shooter && shooter.start_s<drive.start_s+drive.duration_s) {
      const alternative=structuredClone(robot);
      const revised=alternative.parts[parts.indexOf(shooter)];
      revised.start_s=Number((drive.start_s+drive.duration_s).toFixed(9));
      if (revised.start_s<=1e6) {
        const stagger=screen(alternative);
        el(report,"p","Start shooter after drive at "+fmt(revised.start_s)+" s? Peak "+fmt(stagger.peak_A)+" A · cycle "+fmt(stagger.cycle_s)+" s. Verify the handoff.");
        button(report,"Use later start",()=>{robot=alternative;render(revised);});
      }
    }
    el(report,"h3","Static layout · mm");
    el(report,"div",parts.map((p,i)=>(i+1)+" "+p.request.mechanism).join(" · "));
    const views=el(report,"div",null,"robot-views");
    for (const side of [false,true]) {
      const view=el(views,"div");
      const h=side?"height":"width",axis=side?"z":"y";
      el(view,"b",side?"Side · Z ↑":"Plan · Y ↑");
      const frame=el(view,"div",null,"robot-frame");
      const scale=100/Math.max(limits.length,limits[h]);
      function rect(x,y,w,d,color,name) {
        const shape=el(frame,"div",name);
        const bottom=side?y:y+limits.width/2;
        Object.assign(shape.style,{left:(50+(x-w/2)*scale)+"%",bottom:((100-limits[h]*scale)/2+(bottom-d/2)*scale)+"%",
          width:w*scale+"%",height:d*scale+"%",color});
      }
      rect(0,side?limits.height/2:0,limits.length,limits[h],"#fff","");
      parts.forEach((p,i)=>rect(p.x,p[axis],p.length,p[h],colors[i],i+1));
      rect(r.cg_mm[0],r.cg_mm[side?2:1],0,0,"white","✛");
    }
    el(report,"p","X forward → · ✛ Center of gravity (X, Y, Z) = "+r.cg_mm.map(fmt).join(", ")+" mm. Outside portions may clip.");
    el(report,"h3","Scoring cycle · seconds");
    for (const [i,p] of parts.entries()) {
      const row=el(report,"div",null,"robot-lane");
      el(row,"b",(i+1)+" · "+p.request.mechanism+"  "+fmt(p.start_s)+"–"+fmt(p.start_s+p.duration_s)+" s");
      const bar=el(el(row,"div"),"span");
      Object.assign(bar.style,{marginLeft:100*p.start_s/r.cycle_s+"%",width:100*p.duration_s/r.cycle_s+"%",background:colors[i]});
      const c=r.cases[i];
      if (c.timing) el(row,"span",c.timing.replace("_s","")+" model "+fmt(c.modeled_s)+" s · "+signed(c.margin_s)+" s left");
    }
    for (const w of r.windows) el(report,"div",fmt(w.from_s)+"–"+fmt(w.to_s)+" s · "+(w.running.join(" + ")||"idle")+" · "+fmt(w.amps)+" A · "+signed(w.margin_A)+" A left",w.margin_A<0?"deficit":"");
    el(report,"h3","Clearance checks · mm");
    for (const b of r.bounds) el(report,"div",b.name+" · X/Y/Z wall margins "+b.margins_mm.map(signed).join(" / "),b.margins_mm.some(n=>n<0)?"deficit":"");
    for (const p of r.pairs) el(report,"div",p.names.join(" × ")+" · "+signed(p.gap_mm)+" mm "+(p.gap_mm>0?"axis gap":p.gap_mm===0?"touch":"overlap"),p.gap_mm<=0?"deficit":"");
    for (const gap of r.gaps) el(report,"p",gap,"deficit");
    el(report,"p",r.advisory);
    const {matches,missing}=history(robot,db.archive);
    el(report,"h3","Together before "+robot.before);
    el(report,"p",parts.map(p=>p.type).join(" + "));
    el(report,"p",missing.length?"No prior tag for "+missing.join(", "):!matches.length?"Split across robots. No single match.":matches.length+" single-robot matches. Tags span all grades and pieces. Check source context and actual fit.");
    if (matches.length && !matches.some(m=>m.sources.length)) el(report,"p","No linked examples. Inspect the archive manually.");
    for (const m of matches.filter(m=>m.sources.length).slice(0,4)) {
      const row=el(report,"p");
      link(row,m.id,"../"+m.id.replace("-","/")+"/");
      row.append(" · "+m.family+" ");
      link(row,"Source",m.sources[0]);
    }
  }
  render();
  return {refresh,open,validate:screen,reset(){robot=undefined;render();},snapshot:()=>structuredClone(robot)};
}
