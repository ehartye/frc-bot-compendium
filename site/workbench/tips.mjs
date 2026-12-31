import {guidance} from "./help.mjs";

export const goals = {
  turret:"How long can the turret take to aim? Add the start delay and the time to turn. A 0.1 s delay plus a 0.4 s turn takes 0.5 s. Allow extra time for settling separately.",
  shooter:"Longest time the wheel can take to regain speed after a shot. For three shots per second, aim for 0.33 s or less.",
  intake:"Minimum roller surface speed divided by approach speed. At 1.5, the roller must move at least 50% faster than the incoming piece.",
  arm:"Minimum turning speed while the loaded arm is horizontal, where gravity pulls hardest.",
  elevator:"Longest time to raise the load from rest over the lift distance. Allow extra time to brake.",
  climber:"Longest time to lift the robot from rest over the climb distance. Allow extra time to engage and stop.",
  drive:"Minimum top speed with no resistance. The robot will move more slowly while pushing."
};

export const fields = {
  "Motor cap":"Enter 1–8. A cap of 3 tries one, two and three identical motors. Keep the total at 256 combinations or fewer by adjusting choices in Design.",
  "Performance weight (%)":"Split 100 ranking points between performance and using fewer motors. At 60%, performance gets 60 points and fewer motors get 40.",
  "Compare by":"Rank robots by how similar their task was, or choose a metric to filter individual values by evidence.",
  "Value evidence":"Observed uses a log or video. A reported result is a claim about what happened. A command tells the robot what to do. Estimates include calculations, simulations and CAD. Unverified includes specs and unclear sources.",
  "Before year":"Only include robots from earlier seasons. Enter 2025 to search through 2024.",
  "Show up to":"Maximum number of results to show, from 1 to 20. Leave blank for five.",
  "Source":"Filter by where the information came from, such as a team report or an observer.",
  "Game piece":"Limit results to robots that handled this specific game piece.",
  "Design type":"Limit results to a particular mechanism design, such as a roller intake.",
  "Compare with":"Choose which pinned robot to display beside your design.",
  "Archive design":"Select the design type to look for on historical robots that combined these mechanisms.",
  Shape:guidance.shape,
  "Custom shape":"Describe the shape of your piece when the available choices don’t fit. This helps find similar tasks.",
  "Instrument":"Choose how you obtained this reading so teammates can judge the measurement.",
  "Numeric channel":"Pick the logged signal that measures your result. Check its units before converting.",
  "Reduce samples":"Turn a recording into one result. Use the mean for an average or last minus first for a change.",
  "Use run for":"Use this run to adjust the prediction or save it for an independent check of that adjustment.",
  "Design stage":"Choose Conceptual while exploring options or Preliminary when refining a specific design.",
  "Topic":"Choose the engineering area this lesson could help another team investigate.",
  "Follow-up":"Suggest the next check a team should make before relying on this lesson."
};

export const tolerance="How far a historical measurement can be above or below your target. A target of 10 with ±2 covers 8 to 12. This changes the search only.";

const tips=new Map();
export function describe(input,text) {
  if (!text || input.dataset.tip) return;
  let tip=tips.get(text);
  if (!tip) {
    tip=document.createElement("div");
    tip.id="field-tip-"+tips.size;
    tip.className="field-tip";
    tip.setAttribute("role","tooltip");
    tip.hidden=true;
    tip.textContent=text;
    (input.closest("dialog")??document.body).append(tip);
    tips.set(text,tip);
  }
  input.dataset.tip=tip.id;
  const prior=input.getAttribute("aria-describedby");
  input.setAttribute("aria-describedby",prior?prior+" "+tip.id:tip.id);
}

export function installTips(root) {
  let active,tip,timer;
  function hide() {
    clearTimeout(timer);
    if (tip) tip.hidden=true;
    active=tip=null;
  }
  function field(node) {
    return node.closest("[data-tip]") ?? node.closest("label")?.control;
  }
  const hoverOnly=input=>input?.dataset.tipTrigger==="hover";
  function show(input,delay=0) {
    if (!input?.dataset.tip || (input===active && !tip.hidden)) return;
    hide();
    active=input;
    tip=document.getElementById(input.dataset.tip);
    timer=setTimeout(()=>{
      if (!input.isConnected || !input.getClientRects().length) return hide();
      const box=(input.closest("label") ?? input).getBoundingClientRect();
      tip.hidden=false;
      const width=tip.offsetWidth, height=tip.offsetHeight;
      const left=Math.max(8,Math.min(box.left,document.documentElement.clientWidth-width-8));
      const top=box.top>=height+8 ? box.top-height-6 : box.bottom+6;
      tip.style.left=left+"px";
      tip.style.top=Math.max(4,Math.min(top,innerHeight-height-4))+"px";
    },delay);
  }
  root.addEventListener("pointerover",e=>{
    const input=field(e.target);
    if (e.pointerType==="mouse" && !hoverOnly(input)) show(input,350);
  });
  // A dialog can open under a stationary pointer. Require actual mouse movement.
  root.addEventListener("pointermove",e=>{
    if (e.pointerType!=="mouse") return;
    const input=field(e.target);
    if (hoverOnly(input) && input!==active) show(input,350);
  });
  root.addEventListener("pointerout",e=>{
    if (e.pointerType==="mouse" && active && field(e.target)===active &&
        (!e.relatedTarget?.closest || field(e.relatedTarget)!==active) && (hoverOnly(active) || document.activeElement!==active)) hide();
  });
  root.addEventListener("focusin",e=>{
    if (!hoverOnly(e.target)) show(e.target);
  });
  root.addEventListener("pointerup",e=>{
    if (e.pointerType!=="mouse" && e.target===document.activeElement && !hoverOnly(e.target)) show(e.target);
  });
  root.addEventListener("focusout",hide);
  root.addEventListener("input",hide);
  root.addEventListener("close",hide,true);
  document.addEventListener("keydown",e=>{
    if (e.key!=="Escape") return;
    if (tip && !tip.hidden && active.closest("dialog")) e.preventDefault();
    hide();
  });
  document.addEventListener("pointerdown",e=>{
    if (field(e.target)!==active) hide();
  });
  document.addEventListener("scroll",hide,true);
  window.addEventListener("resize",hide);
}
