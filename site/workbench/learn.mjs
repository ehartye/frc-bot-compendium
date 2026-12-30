import {describe} from "./tips.mjs";
import {exampleProject,synthesis,rejectionGroups,descending} from "./project.mjs";
import {calculate} from "./envelope.mjs";
import {shotHeight,rad} from "./scalar.mjs";

// A new tab receives only a subset of the public preset's angles. Never
// serialize the active workbench, copy its URL or replace a student's edits.
export function lessonRequest(search,scenario) {
  const params=new URLSearchParams(search);
  const section=params.get("open");
  if (!["design","compare"].includes(section)) return;
  const project=exampleProject(scenario);
  const value=params.get("angles");
  const selected=project.axes.angle_deg.filter(a=>value?.split(",").includes(String(a)));
  if (!selected.length || selected.join(",")!==value) return;
  project.axes.angle_deg=selected;
  return {section,study:{schema:"workbench/v1",scenario:structuredClone(scenario),project}};
}

const fmt=value=>String(+value.toFixed(2));
const degrees=angles=>angles.map(a=>a+"°").join(" / ");
const stages=["Predict","Experiment","Observe","Explain","Explore"];

function run(scenario,project) {
  const {rows,eligible}=synthesis(scenario,project,calculate);
  const {rejected,reasons}=rejectionGroups(scenario.mechanism,rows);
  return {rows,eligible,rejected,reasons,angles:project.axes.angle_deg};
}

export function investigation(host,scenario,{el,button,link}) {
  const original=exampleProject(scenario);
  const {task}=scenario, angles=original.axes.angle_deg;
  const baseline=run(scenario,original);
  const perAngle=baseline.rows.length/angles.length;
  const trial=angle_deg=>run(scenario,{...original,axes:{...original.axes,angle_deg}});
  const predictions=["Fewer passes","Same number","More passes"];
  let prediction, after;
  const steps=el(host,"ol");
  steps.setAttribute("aria-label","Shooter investigation");
  stages.forEach(name=>el(steps,"li",name));
  const spread=el(host,"div",null,"shot-spread");
  const left=el(spread,"div"), right=el(spread,"div"), follow=el(spread,"div");
  const foot=el(host,"div",null,"wb-row shot-foot");
  const text=(parent,s)=>el(parent,"p",s);
  const actions=parent=>el(parent,"div",null,"wb-row");
  const primary=(parent,name,fn)=>{
    const b=button(parent,name,fn);
    b.className="shot-next";
    return b;
  };

  function stage(index,title) {
    for (const [i,item] of [...steps.children].entries()) {
      if (i===index) item.setAttribute("aria-current","step");
      else item.removeAttribute("aria-current");
    }
    for (const panel of [left,right,follow,foot]) panel.replaceChildren();
    const heading=el(left,"h2",title);
    heading.tabIndex=-1;
    heading.setAttribute("aria-label",stages[index]+". "+title);
    if (host.parentElement.open) {
      heading.focus({preventScroll:true});
      host.scrollIntoView({behavior:"instant"});
    }
    el(foot,"small","Shooter example only · Your work stays in place.");
    if (index) button(foot,"Start over",predict);
  }

  function predict() {
    stage(0,"Which shots make it in?");
    text(left,"Launch a "+task.mass_kg+" kg piece "+task.distance_m+" m across and "+task.rise_m+" m up. It must enter a top opening on the way down. Each case pairs one angle with a hardware setup.");
    text(left,"We’ll try "+degrees(angles)+". If we leave out 40°, how many designs will pass compared with all three angles?");
    const row=actions(left);
    for (const answer of predictions) button(row,answer,()=>{prediction=answer; experiment();});
    sight(right,task,angles);
  }

  function experiment() {
    stage(1,"Leave out one angle");
    text(left,"Your prediction · "+prediction+". Uncheck 40°. Keep the same motors, gearing and wheels.");
    const box=el(left,"fieldset");
    el(box,"legend","Launch angles to try");
    const toggle=angleChoices(box,angles,angles,update);
    const count=el(left,"p",null,"shot-readout");
    count.setAttribute("role","status");
    const launch=primary(left,"Run experiment",()=>{
      after=trial(toggle());
      observe();
    });
    const info=el(left,"details");
    el(info,"summary","Where do the cases come from?");
    text(info,original.profiles.length+" motor profiles × "+original.maxMotors+" motor counts × "+
      ["gear ratios","efficiency","radii","angles","inertias","transfer values"].map((label,i)=>{
        const key=["reduction","efficiency","radius_m","angle_deg","inertia_kg_m2","transfer"][i];
        return (key==="angle_deg"?"selected":original.axes[key].length)+" "+label;
      }).join(" × ")+". Each motor profile pairs free speed and stall torque at one assumed voltage.");
    function update() {
      const keep=toggle();
      launch.disabled=keep.join()!=="55,65";
      count.textContent=keep.length+" × "+perAngle+" setups = "+keep.length*perAngle+" cases"+
        (launch.disabled?" · Keep just 55° and 65°.":" · Ready to run.");
      right.replaceChildren();
      sight(right,task,keep);
    }
    update();
  }

  function angleChoices(parent,values,selected,change) {
    const inputs=values.map(a=>{
      const label=el(parent,"label");
      const input=el(label,"input");
      input.type="checkbox";
      describe(input,"Include this launch angle in the experiment to see how it changes the available hardware combinations.");
      input.checked=selected.includes(a);
      input.onchange=change;
      label.append(a+"°");
      return input;
    });
    return ()=>values.filter((a,i)=>inputs[i].checked);
  }

  function observe() {
    stage(2,"What changed?");
    const result=predictions[1+Math.sign(after.eligible-baseline.eligible)];
    text(left,"You predicted “"+prediction+"”. "+(prediction===result?"That matches the model.":"Check the passing row again.")+
      " We removed "+(baseline.rows.length-after.rows.length)+" cases. All of them failed at least one check.");
    text(follow,"Open a failed check to see a case behind the count. One case can fail several checks, so the counts overlap.");
    const inspect=el(follow,"div");
    for (const [reason,group] of baseline.reasons) {
      const detail=el(inspect,"details");
      const [name,example]=diagnostic(reason,[...group][0]);
      el(detail,"summary",name+" · "+group.size+" → "+(after.reasons.get(reason)?.size??0));
      text(detail,example);
    }
    primary(follow,"Explain the path",explain);
    totals(right,after);
  }

  function diagnostic(reason,row) {
    const o=row.outputs;
    const id="Original case "+(row.index+1)+" · "+row.inputs.angle_deg+"°. ";
    if (reason===descending) return ["Descending entry",id+"The piece arrives "+fmt(-o.entry_down_deg)+"° above horizontal. A top opening needs downward travel."];
    if (reason.startsWith("Flywheel")) return ["Flywheel energy",id+"The wheel stores "+fmt(o.stored_j)+" J at the required speed. The piece needs "+fmt(o.projectile_j)+" J. The wheel must retain some energy. Try a higher rotational inertia and recheck recovery."];
    if (reason.startsWith("Required speed")) return ["Wheel speed",id+"The wheel needs "+fmt(o.required_rad_s)+" rad/s. Even unloaded it reaches only "+fmt(o.free_rad_s)+" rad/s. Try less gear reduction and check torque again."];
    return [reason,id+reason];
  }

  function totals(root,sample) {
    const table=el(root,"table");
    el(table,"caption","Modeled cases");
    const header=el(el(table,"thead"),"tr");
    const body=el(table,"tbody");
    for (const label of ["Launch",degrees(angles),degrees(sample.angles)]) el(header,"th",label).scope="col";
    for (const [name,get] of [
      ["Tried",s=>s.rows.length],["Passing",s=>s.eligible],["Distinct rejects",s=>s.rejected.length],
      ["Failed entry",s=>s.reasons.get(descending).size]
    ]) {
      const row=el(body,"tr");
      el(row,"th",name).scope="row";
      for (const s of [baseline,sample]) el(row,"td",get(s));
    }
    text(root,"Each pass also needs enough energy, wheel speed and recovery within "+original.limit+" s.");
  }

  function explain() {
    stage(3,"Rising or falling?");
    text(left,"Follow the last metre to the opening. Switch angles and slide the piece along its ideal path.");
    const choices=actions(left);
    choices.classList.add("trace-choices");
    const buttons=angles.map(a=>button(choices,"Trace "+a+"°",()=>trace(a)));
    const readout=el(right,"div",null,"shot-readout");
    readout.setAttribute("role","status");
    const plot=el(right,"div");
    const label=el(right,"label","Distance from launch (m)");
    const slider=el(label,"input");
    describe(slider,"Move along the shot path to compare the two heights at the same horizontal distance from release.");
    slider.type="range";
    slider.max=task.distance_m;
    slider.step=.05;
    slider.value=task.distance_m;
    const reading=el(right,"div",null,"shot-readout");
    function trace(angle) {
      buttons.forEach((b,i)=>b.setAttribute("aria-pressed",angles[i]===angle));
      const o=baseline.rows.find(row=>row.inputs.angle_deg===angle).outputs;
      const down=o.entry_down_deg>0;
      readout.textContent=angle+"° launch · "+fmt(o.speed_m_s)+" m/s · arrives "+fmt(Math.abs(o.entry_down_deg))+"° "+(down?"down ↘":"up ↗");
      plot.replaceChildren();
      const move=sight(plot,task,[angle],true);
      slider.oninput=()=>{
        const x=slider.valueAsNumber;
        const height=move(x);
        const message=fmt(x)+" m across · "+fmt(height)+" m up · "+fmt(o.flight_s*x/task.distance_m)+" s";
        reading.textContent=message;
        slider.setAttribute("aria-valuetext",message);
      };
      slider.oninput();
    }
    trace(40);
    text(follow,"Why did all the passes survive?");
    const answers=actions(follow);
    const feedback=el(follow,"p");
    feedback.setAttribute("role","status");
    const next=primary(follow,"Explore another mix",explore);
    next.hidden=true;
    button(answers,"40° arrives rising",()=>{
      feedback.textContent="Yes. A top opening needs a falling piece. At 40° it reaches the target before the peak. No hardware swap can change that direction at this angle and target in this model.";
      next.hidden=false;
    });
    button(answers,"40° needs faster motors",()=>{
      trace(40);
      const o=baseline.rows.find(row=>row.inputs.angle_deg===40 && !row.failed.some(s=>s.startsWith("Required speed"))).outputs;
      feedback.textContent="Some already have speed to spare. One wheel needs "+fmt(o.required_rad_s)+" rad/s and can spin at "+fmt(o.free_rad_s)+" rad/s unloaded. Compare the arrival arrows for 40° and 55° and try again.";
      next.hidden=true;
    });
  }

  function explore() {
    stage(4,"Try your own mix");
    text(left,"Can you keep the same number of cases but lose passes? Swap 55° for 40°. Results update as you check each angle.");
    const box=el(left,"fieldset");
    el(box,"legend","Angles in the search");
    const toggle=angleChoices(box,angles,after.angles,update);
    const feedback=text(left,"");
    feedback.setAttribute("role","status");
    const links=actions(follow);
    text(follow,"Each link opens a fresh Shooter study in a new tab. Edit the hardware in Design or inspect a rejected case in Compare.");
    button(follow,"Review the counts",observe);
    text(foot,"Ideal flight ignores drag and spin. A modeled pass cannot establish clearance or repeatability. Film repeated loaded shots and measure entry angle and recovery.");
    function update() {
      const keep=toggle();
      right.replaceChildren();
      links.replaceChildren();
      if (!keep.length) {
        feedback.textContent="Select at least one angle to run the search.";
        return;
      }
      const sample=trial(keep);
      totals(right,sample);
      const lost=baseline.eligible-sample.eligible;
      feedback.textContent=sample.eligible+" passes in "+sample.rows.length+" cases · "+
        (lost?lost+" fewer passes than the original.":"All original passes remain.")+
        (sample.eligible?"":" Try including 55° or 65° for descending entry.");
      for (const section of ["Design","Compare"]) {
        const a=link(links,"Open "+section+" ↗","?open="+section.toLowerCase()+"&angles="+keep.join(","));
        a.target="_blank";
        a.rel="noopener noreferrer";
      }
    }
    update();
  }
  predict();
}

// Same scale on both axes. Before the run only the launch directions are
// shown. Afterward the tangent at the opening makes arrival direction visible.
function sight(parent,task,angles,trace=false) {
  const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
  parent.append(svg);
  svg.setAttribute("viewBox","0 0 400 255");
  svg.setAttribute("aria-hidden","true");
  function mark(tag,attrs,content) {
    const node=document.createElementNS(svg.namespaceURI,tag);
    for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,value);
    if (content) node.textContent=content;
    svg.append(node);
    return node;
  }
  const {distance_m:d,rise_m:h}=task;
  const scale=280/d, X=x=>32+x*scale, Y=y=>220-y*scale;
  const path=(d,cls="")=>mark("path",{d,class:cls});
  const label=(x,y,s)=>mark("text",{x,y},s);
  for (let x=0;x<=d;x++) path("M"+X(x)+" 10V220","grid");
  for (let y=0;y<=3;y++) path("M32 "+Y(y)+"H382","grid");
  path("M32 185V220H357 M292 80v24h40V80 M286 80h12m28 0h12","rim");
  label(32,243,"Launch");
  label(X(d)-18,243,d+" m");
  label(X(d)+16,Y(h)-15,"+"+h+" m");
  mark("circle",{cx:32,cy:220,r:9});
  if (!trace) {
    for (const angle of angles) {
      const dx=Math.cos(angle*rad),dy=Math.sin(angle*rad);
      const r=angle===55?152:108;
      path("M32 220l"+r*dx+" "+(-r*dy));
      label(32+(r+6)*dx,220-(r+6)*dy,angle+"°");
    }
    label(237,128,"Top opening");
    return;
  }
  const [angle]=angles;
  const height=x=>shotHeight(task,angle,x);
  const point=x=>X(x)+" "+Y(height(x));
  path("M"+Array.from({length:81},(_,i)=>point(i*d/80)).join("L"));
  for (let x=.25;x<d;x+=.25) mark("circle",{cx:X(x),cy:Y(height(x)),r:2.4});
  const slope=2*h/d-Math.tan(angle*rad);
  const arrow=mark("g",{transform:"translate("+X(d)+" "+Y(h)+") rotate("+(-Math.atan(slope)/rad)+")"});
  arrow.append(path("M-35 0H38m-10 -8l10 8-10 8","arrow"));
  const ball=mark("circle",{r:7,class:"piece"});
  return x=>{
    ball.setAttribute("cx",X(x));
    ball.setAttribute("cy",Y(height(x)));
    return height(x);
  };
}
