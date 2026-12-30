import {outputs} from "./workbench/help.mjs";
// Keep equations and domain notes aligned with tools/envelopes.py.
const COMMON = "free_rpm stall_nm motors reduction efficiency";
const FIELDS = {
  "shooter": "radius_m angle_deg transfer inertia_kg_m2",
  "intake": "radius_m gap_mm load_nm",
  "elevator": "radius_m carriage_kg travel_m",
  "climber": "radius_m travel_m",
  "arm": "length_m arm_kg",
  "drive": "radius_m friction",
  "turret": "inertia_kg_m2 sweep_deg latency_s"
};
const NEEDS = {
  "shooter": "distance_m rise_m mass_kg",
  "intake": "diameter_mm approach_m_s",
  "elevator": "mass_kg",
  "climber": "mass_kg",
  "arm": "mass_kg",
  "drive": "mass_kg",
  "turret": ""
};
const NOTES = {
  "shooter": "Point projectile in vacuum. Speed transfer uses wheel rim speed. Ideal energy exchange excludes spin and feed losses.",
  "intake": "Constant resisting torque. Geometric interference and speed ratio cannot establish grip or jam resistance.",
  "elevator": "Fixed effective radius and vertical load. Time from rest excludes braking, friction and stage inertia.",
  "climber": "Direct vertical hoist. Static torque is a requirement only. Verify brake, hook, rigging and structure independently.",
  "arm": "Horizontal uniform link with tip load. Speed is equilibrium at this pose. No counterbalance.",
  "drive": "All weight on driven wheels on level ground. No weight transfer or rolling resistance.",
  "turret": "Symmetric half-stall torque profile capped at half free speed. No backlash, tracking error or settling."
};
const TESTS = {
  "shooter": "Film repeated shots through the actual opening. Measure exit speed, angle, wheel sag and recovery between feeds.",
  "intake": "Sweep gap, orientation and approach speed. Count misses, jams, damage and current peaks.",
  "elevator": "Time repeated loaded strokes including braking. Log carriage speed, current and drift.",
  "climber": "Verify lift time and independent holding on a restrained test fixture with an approved load.",
  "arm": "Check horizontal holding current and timed loaded moves over the full joint range.",
  "drive": "Measure sustained push and timed acceleration on representative carpet. Record slip and current.",
  "turret": "Time randomized target steps to settled aim. Record latency, overshoot and reacquisition."
};
const G = 9.80665;

const rad = Math.PI/180;

function liftTime(distance, speed, acceleration) {
  const tau = speed / acceleration;
  let lo = 0, hi = distance/speed + tau;
  for (let i=0; i<90; i++) {
    const t = (lo+hi)/2;
    if (speed*(t + tau*Math.expm1(-t/tau)) < distance) lo = t;
    else hi = t;
  }
  return hi;
}

function sample(kind, t, p) {
  const w = p.free_rpm*Math.PI/30/p.reduction;
  const torque = p.motors*p.stall_nm*p.reduction*p.efficiency;
  const o = {free_rad_s:w, stall_nm:torque, peak_power_w:torque*w/4};
  const gaps = [], m = t.mass_kg, r = p.radius_m;
  if (kind === 'shooter') {
    const d = t.distance_m, h = t.rise_m, slope = Math.tan(p.angle_deg*rad);
    if (slope <= h/d || d*slope <= h) gaps.push('Target is on or above the launch ray.');
    else {
      const time = Math.sqrt(2*(d*slope-h)/G), vx = d/time;
      const peak = Math.min(time, slope*vx/G), v = Math.hypot(vx,slope*vx);
      const required = v/r/p.transfer, energy = m*v**2/2, I = p.inertia_kg_m2;
      const stored = I*required**2/2;
      Object.assign(o, {angle_deg:Math.atan(slope)/rad, speed_m_s:v, flight_s:time,
        entry_down_deg:Math.atan(slope-2*h/d)/rad, max_height_to_target_m:slope*vx*peak-G*peak**2/2,
        required_rad_s:required, projectile_j:energy, stored_j:stored, speed_margin_m_s:w*r*p.transfer-v});
      if (o.entry_down_deg <= 1e-8) gaps.push('Arrival at or before apex. A top opening needs descending entry.');
      if (t.opening_mm && t.diameter_mm) {
        o.clearance_mm = t.opening_mm-t.diameter_mm;
        if (o.clearance_mm <= 0) gaps.push('No nominal diameter clearance.');
      }
      if (required >= w) gaps.push('Required speed meets or exceeds free speed.');
      if (stored <= energy) gaps.push('Flywheel energy is insufficient for a positive residual speed.');
      if (required < w && stored > energy) {
        o.after_rad_s = Math.sqrt(2*(stored-energy)/I);
        const drop = 2*energy/I/(required+o.after_rad_s);
        o.recovery_s = I*w/torque*Math.log1p(drop/(w-required));
        if (t.throughput_per_s) {
          o.recovery_margin_s = 1/t.throughput_per_s-o.recovery_s;
          if (o.recovery_margin_s < 0) gaps.push('Recovery exceeds feed interval.');
        }
      }
    }
  } else if (kind === 'intake') {
    o.interference_mm = t.diameter_mm-p.gap_mm;
    o.compression_mm = Math.max(0,o.interference_mm);
    o.surface_m_s = r*w*Math.max(0,1-p.load_nm/torque);
    o.approach_ratio = o.surface_m_s/t.approach_m_s;
    if (o.interference_mm <= 0) gaps.push('No positive compression.');
    if (o.surface_m_s <= t.approach_m_s) gaps.push('No surface speed margin over approach.');
    if ('compression_mm' in t) o.compression_delta_mm = o.compression_mm-t.compression_mm;
  } else if (kind === 'elevator' || kind === 'climber') {
    const carriage = p.carriage_kg ?? 0, load = m+carriage, force = torque/r;
    Object.assign(o,{stall_force_n:force, hold_nm:load*G*r, hold_margin_nm:torque-load*G*r,
      stall_payload_kg:force/G-carriage, initial_accel_m_s2:force/load-G});
    if (kind === 'elevator' && p.travel_m < t.lift_m)
      gaps.push('Modeled stroke is shorter than requested lift. Time covers modeled travel only.');
    if (force <= load*G) gaps.push('Cannot lift this load.');
    else {
      o.loaded_m_s = w*r*(1-load*G/force);
      o.lift_s = liftTime(p.travel_m,o.loaded_m_s,o.initial_accel_m_s2);
      if (kind === 'climber' && o.lift_s > t.climb_s)
        gaps.push('Lift alone exceeds the requested climb time.');
    }
  } else if (kind === 'arm') {
    o.hold_nm = G*p.length_m*(m+p.arm_kg/2);
    o.hold_margin_nm = torque-o.hold_nm;
    o.stall_payload_kg = torque/G/p.length_m-p.arm_kg/2;
    o.loaded_deg_s = w/rad*Math.max(0,1-o.hold_nm/torque);
    if (torque <= o.hold_nm) gaps.push('Insufficient horizontal lifting torque.');
    if ('travel_deg' in t) gaps.push('Single-pose calculation cannot verify the requested arm travel.');
  } else if (kind === 'drive') {
    o.traction_n = m*G*p.friction;
    o.stall_force_n = torque/r;
    o.push_n = Math.min(o.traction_n,o.stall_force_n);
    o.initial_accel_m_s2 = o.push_n/m;
    o.free_m_s = w*r;
    if (t.drive_m_s >= o.free_m_s) gaps.push('Requested drive speed meets or exceeds the unloaded ceiling.');
  } else {
    const alpha = torque/(2*p.inertia_kg_m2), travel = p.sweep_deg*rad;
    const peak = Math.min(w/2,Math.sqrt(alpha*travel));
    o.peak_deg_s = peak/rad;
    o.slew_s = travel/peak+peak/alpha;
    o.acquisition_s = o.slew_s+p.latency_s;
    if (p.sweep_deg < t.travel_deg) gaps.push('Modeled sweep is shorter than requested travel. Time covers modeled sweep only.');
  }
  if (!Object.values(o).every(Number.isFinite)) throw Error('Use less extreme model values.');
  return {inputs:p,outputs:o,gaps};
}

function valid(k,v) {
  const min = k === 'rise_m' ? -1e9 : ['gap_mm','compression_mm','load_nm','latency_s'].includes(k) ? 0 : 1e-9;
  return Number.isFinite(v) && v >= min && v <= 1e9 && (k !== 'motors' || Number.isInteger(v))
    && (k !== 'angle_deg' || v < 90) && (!['efficiency','transfer'].includes(k) || v <= 1);
}

export function calculate({mechanism:kind,task,model}) {
  if (model === undefined) return null;
  if (!Object.hasOwn(FIELDS,kind)) throw Error('Choose a known mechanism.');
  for (const k of NEEDS[kind].split(' ').filter(Boolean))
    if (!valid(k,task[k])) throw Error('Check task value for '+k);
  const fields = (COMMON+' '+FIELDS[kind]).split(' ');
  if (!model || fields.length !== Object.keys(model).length) throw Error('Supply a complete model.');
  let rows = [{}];
  for (const k of fields) {
    const axis = Array.isArray(model[k]) ? model[k] : [model[k]];
    if (!axis.length || axis.length*rows.length > 256) throw Error('Use 1 to 256 combinations.');
    if (!axis.every(v=>valid(k,v)) || new Set(axis).size !== axis.length) throw Error('Check values for '+k);
    rows = rows.flatMap(row=>axis.map(v=>({...row,[k]:v})));
  }
  const samples = rows.map(row=>sample(kind,task,row)), ranges = {};
  for (const {outputs} of samples) for (const [k,v] of Object.entries(outputs)) {
    const [lo,hi] = ranges[k] ?? [v,v];
    ranges[k] = [Math.min(lo,v),Math.max(hi,v)];
  }
  return {samples,ranges,limitations:[
    'Calculated candidate only. Linear torque-speed curve at assumed supply, constant efficiency. No current limit, battery sag or thermal model. Stall is instantaneous.',
    NOTES[kind]]};
}

const fmt = v => v == null ? '—' : Number(v.toPrecision(4)).toString();
const controls = {
  free_rpm:['Motor speed · rpm',100,12000,50], stall_nm:['Motor stall · N·m',.1,12,.1],
  motors:['Motors',1,8,1], reduction:['Input turns / output turn',.1,20,.1],
  efficiency:['Efficiency · fraction',.01,1,.01], radius_m:['Radius · m',.001,.15,.001],
  angle_deg:['Launch · °',1,89,.5], transfer:['Speed transfer · fraction',.01,1,.01],
  inertia_kg_m2:['Inertia · kg·m²',.0001,.01,.0001], gap_mm:['Gap · mm',0,250,1],
  load_nm:['Resistance · N·m',0,10,.1], carriage_kg:['Carriage · kg',.1,20,.1],
  travel_m:['Stroke · m',.01,3,.01], arm_kg:['Link · kg',.1,20,.1],
  length_m:['Link length · m',.01,2,.01], friction:['Friction coefficient',.01,2,.01],
  sweep_deg:['Sweep · °',1,360,1], latency_s:['Latency · s',0,.5,.005],
  distance_m:['Range · m',.1,10,.1], rise_m:['Rise · m',-3,5,.05], mass_kg:['Load · kg',.01,5,.01],
  diameter_mm:['Diameter · mm',1,300,1], approach_m_s:['Approach · m/s',.1,8,.1]
};

function el(tag, parent, text, cls) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (cls) node.className = cls;
  parent.append(node);
  return node;
}

const ns = 'http://www.w3.org/2000/svg';
function svg(parent,tag,attrs,text) {
  const node = document.createElementNS(ns,tag);
  for (const [key,v] of Object.entries(attrs)) node.setAttribute(key,v);
  if (text) node.textContent = text;
  parent.append(node);
  return node;
}

// Curves use independent axes only for the dimensionless elevator profile.
function plot(host, title, xLabel, yLabel, horizon, series, floor=0, ceiling=0) {
  el('h3',host,title);
  const chart = svg(host,'svg',{viewBox:'0 0 400 212',role:'img','aria-label':title+' · '+yLabel+' vs '+xLabel});
  const points = series.map(([,fn])=>Array.from({length:101},(_,i)=>fn(horizon*i/100)));
  const lo = Math.min(floor,...points.flat()), hi = Math.max(ceiling,...points.flat());
  const y = value=>169-(value-lo)/(hi-lo || 1)*138;
  const label = (x,y,text,anchor='middle')=>svg(chart,'text',{x,y,'text-anchor':anchor},text);
  label(58,15,yLabel,'start');
  for (let i=0; i<=4; i++) {
    const v = lo+(hi-lo)*i/4;
    svg(chart,'line',{x1:58,x2:386,y1:y(v),y2:y(v),stroke:'#544a98'});
    label(52,y(v)+4,Number(v.toPrecision(3)).toString(),'end');
    label(58+i*82,186,Number((horizon*i/4).toPrecision(3)).toString(),i===4?'end':'middle');
  }
  label(222,207,xLabel);
  const legend = el('div',host,null,'lab-legend');
  series.forEach(([name],i)=>{
    const color = ['#ffd86b','#7ae6eb','#ff91bd'][i];
    const span = el('span',legend,['━ ','┅ ','··· '][i]+name);
    span.style.color = color;
    svg(chart,'polyline',{points:points[i].map((v,j)=>(58+j*3.28)+','+y(v)).join(' '),
      fill:'none',stroke:color,'stroke-width':2.6,'stroke-dasharray':['none','7 4','2 3'][i]});
  });
}

function draw(host,kind,t,{inputs:p,outputs:o,gaps}) {
  host.replaceChildren();
  const metrics = el('div',host,null,'lab-metrics');
  function metric(name,value,unit) {
    const cell = el('div',metrics,name);
    el('strong',cell,fmt(value)+' '+unit);
  }
  const note = text=>el('p',host,text);
  if (kind === 'shooter') {
    metric('Required exit speed',o.speed_m_s,'m/s');
    metric('Entry ↓',o.entry_down_deg,'°');
    metric('Recovery',o.recovery_s,'s');
    if (o.flight_s) {
      const d=t.distance_m, slope=Math.tan(p.angle_deg*rad);
      const path=x=>slope*x-(slope*d-t.rise_m)*(x/d)**2;
      plot(host,'Flight to target','Range (m)','Rise (m)',d,[['Path',path],['Target height',()=>t.rise_m]],0,o.max_height_to_target_m);
      const minimum = Math.max(0,Math.atan(2*t.rise_m/d)/rad);
      note('Descending entry requires launch above '+fmt(minimum)+'°. Speed margin '+fmt(o.speed_margin_m_s)+' m/s. '+
        (o.clearance_mm == null ? 'Set opening and diameter to check clearance.' : 'Nominal clearance '+fmt(o.clearance_mm)+' mm. Angle and spin can reduce clearance.'));
    }
  } else if (kind === 'intake') {
    metric('Compression',o.compression_mm,'mm');
    metric('Surface',o.surface_m_s,'m/s');
    metric('Speed ratio',o.approach_ratio,'×');
    plot(host,'Compression across gaps','Roller gap (mm)','Interference (mm)',Math.max(t.diameter_mm*1.2,p.gap_mm),
      [['Piece − gap',x=>t.diameter_mm-x],['Selected interference',()=>o.interference_mm]]);
    note('Negative interference leaves space around the piece. Positive interference requires deformation.');
  } else if (kind === 'arm') {
    metric('Hold',o.hold_nm,'N·m');
    metric('Reserve',o.hold_margin_nm,'N·m');
    metric('Loaded',o.loaded_deg_s,'°/s');
    plot(host,'Gravity through rotation','Angle from horizontal (°)','Torque (N·m)',t.travel_deg ?? 180,
      [['Gravity load',x=>o.hold_nm*Math.cos(x*rad)],['Instantaneous stall',()=>o.stall_nm]]);
    note('Negative torque reverses the holding direction. The sweep shows static demand only.');
  } else if (kind === 'drive') {
    metric('Push',o.push_n,'N');
    metric('At rest',o.initial_accel_m_s2,'m/s²');
    metric('Free speed',o.free_m_s,'m/s');
    plot(host,'Acceleration under traction','Wheel speed (m/s)','Acceleration (m/s²)',o.free_m_s,
      [['Available',v=>Math.min(o.traction_n,o.stall_force_n*(1-v/o.free_m_s))/t.mass_kg],
       ['Traction limit',()=>o.traction_n/t.mass_kg]]);
    note((o.stall_force_n > o.traction_n ? 'Traction' : 'Motor torque')+' limits the initial push.');
  } else if (kind === 'turret') {
    metric('Slew',o.slew_s,'s');
    metric('Acquisition',o.acquisition_s,'s');
    metric('Peak',o.peak_deg_s,'°/s');
    const a=o.stall_nm/(2*p.inertia_kg_m2*rad), ramp=o.peak_deg_s/a;
    plot(host,'Acquisition after latency','Time (s)','Rotation (°)',o.acquisition_s,[['Aim',time=>{
      const x=Math.max(0,time-p.latency_s);
      return x<ramp ? a*x*x/2 : x>o.slew_s-ramp ? p.sweep_deg-a*(o.slew_s-x)**2/2 : o.peak_deg_s*(x-ramp/2);
    }],['Target',()=>p.sweep_deg]]);
    note('Motion starts after '+fmt(p.latency_s)+' s. Add measured settling time before firing.');
  } else {
    metric('Lift time',o.lift_s,'s');
    metric('Hold',o.hold_nm,'N·m');
    metric('Reserve',o.hold_margin_nm,'N·m');
    if (o.lift_s) {
      const tau=o.loaded_m_s/o.initial_accel_m_s2;
      const accel=x=>Math.exp(-x/tau);
      if (kind === 'climber') {
        const hold=o.hold_nm/o.stall_nm;
        plot(host,'Estimated motor current','Lift time (s)','% of stall current',o.lift_s,
          [['Per motor',x=>100*(hold+(1-hold)*accel(x))],['Static load',()=>100*hold]]);
        note('Holding '+fmt(t.mass_kg)+' kg needs about '+fmt(100*hold)+'% of each motor’s stall current. Assumes equal load sharing and current proportional to torque at fixed voltage. Omits idle current, brakes and controller limits.');
      } else {
        plot(host,'Stroke from rest','Time (s)','% of each scale',o.lift_s,[
          ['Position · '+fmt(p.travel_m)+' m',x=>100*o.loaded_m_s*(x+tau*Math.expm1(-x/tau))/p.travel_m],
          ['Speed · '+fmt(o.loaded_m_s)+' m/s',x=>100*(1-accel(x))],
          ['Acceleration · '+fmt(o.initial_accel_m_s2)+' m/s²',x=>100*accel(x)]]);
        note('Each legend value is its 100% scale. Allow additional distance for braking.');
      }
    }
  }
  const status = el('div',host,null,'lab-status');
  status.setAttribute('role','status');
  for (const gap of gaps) el('p',status,gap,'lab-gap');
  el('p',status,'Prototype test · '+TESTS[kind]);
  const details = el('details',host);
  el('summary',details,'All calculated values');
  for (const [k,v] of Object.entries(o)) el('div',details,(outputs[k] ?? k)+' = '+fmt(v));
}

export function mountPhysics(container, scenario, onChange, caseIndex) {
  const state = structuredClone(scenario), kind = state.mechanism;
  container.replaceChildren();
  if (!state.model) {
    el('p',container,'Task-only study. Add a complete model to calculate performance.');
    return;
  }
  const lab = el('div',container,null,'lab');
  const panel = el('div',lab,null,'lab-panel');
  const display = el('div',lab,null,'lab-display');
  display.setAttribute('aria-live','polite');
  const title = el('div',panel,null,'lab-title');
  el('h3',title,'Model inputs');
  const picker = el('select',title);
  picker.setAttribute('aria-label','Sweep case');
  const error = el('p',panel,null,'lab-error');
  error.setAttribute('role','alert');
  error.id = 'lab-error';
  const fields = el('div',panel);
  let result = calculate(state), index = result.samples.length-1;
  if (Number.isInteger(caseIndex) && result.samples[caseIndex]) index = caseIndex;
  const axes = Object.keys(state.model).filter(k=>Array.isArray(state.model[k]));
  function describe(k,v) {
    if (k === 'reduction') return fmt(v)+':1';
    if (k === 'angle_deg') return fmt(v)+'°';
    const [label,unit] = controls[k][0].split(' · ');
    return label+' '+fmt(v)+(unit && unit !== 'fraction' ? ' '+unit : '');
  }
  function redraw() {
    const open = display.querySelector('details')?.open;
    picker.replaceChildren();
    for (const [i,row] of result.samples.entries()) {
      const settings = axes.map(k=>describe(k,row.inputs[k]));
      const option = el('option',picker,['Case '+(i+1)+' / '+result.samples.length+(row.gaps.length?' · gaps':''),...settings].join(' · '));
      option.selected = i === index;
    }
    picker.disabled = result.samples.length === 1;
    draw(display,kind,state.task,result.samples[index]);
    if (open) display.querySelector('details').open = true;
  }
  function render() {
    fields.replaceChildren();
    error.textContent = '';
    const row = result.samples[index];
    for (const k of [...NEEDS[kind].split(' ').filter(Boolean), ...FIELDS[kind].split(' '), ...COMMON.split(' ')]) {
      const data = Object.hasOwn(row.inputs,k) ? state.model : state.task;
      const axis = Array.isArray(data[k]) ? data[k] : null;
      const pos = axis ? axis.indexOf(row.inputs[k]) : null;
      const value = axis ? axis[pos] : data[k];
      const [label,min,max,step] = controls[k];
      const line = el('div',fields,null,'lab-control');
      const caption = el('label',line,label+(axis ? ' •' : ''));
      const slider = el('input',line);
      slider.type = 'range';
      slider.setAttribute('aria-label',label+' slider');
      const number = el('input',line);
      number.id = caption.htmlFor = 'lab-'+k;
      number.type = 'number';
      number.step = k === 'motors' ? 1 : 'any';
      number.required = true;
      function sync(v) {
        slider.min = Math.min(min,v);
        slider.max = Math.max(max,v>max ? v*1.5 : v);
        if (k === 'angle_deg') slider.max = Math.max(max,v);
        slider.step = step;
        slider.value = v;
      }
      sync(value);
      number.value = value;
      function update(v) {
        if (!valid(k,v) || axis?.some((n,i)=>i!==pos && n===v)) {
          const range = k==='angle_deg' ? 'above 0 and below 90' : k==='motors' ? 'a whole number from 1 to 10⁹' :
            ['efficiency','transfer'].includes(k) ? 'above 0 through 1' : k==='rise_m' ? 'from −10⁹ to 10⁹' :
            valid(k,0) ? 'from 0 to 10⁹' : 'from 10⁻⁹ to 10⁹';
          error.textContent = label+' needs a value '+range+(axis ? ', distinct from other cases' : '')+'. Showing last valid case.';
          number.setAttribute('aria-invalid','true');
          return;
        }
        number.removeAttribute('aria-invalid');
        if (!fields.querySelector('[aria-invalid]')) error.textContent = '';
        if (axis) axis[pos] = v;
        else data[k] = v;
        result = calculate(state);
        redraw();
        onChange(structuredClone(state),index);
      }
      number.oninput = ()=>update(number.valueAsNumber);
      number.onchange = ()=>sync(axis ? axis[pos] : data[k]);
      slider.oninput = ()=>{
        number.value = slider.value;
        update(slider.valueAsNumber);
      };
    }
    redraw();
  }
  picker.onchange = ()=>{index=picker.selectedIndex; render(); onChange(structuredClone(state),index);};
  render();
  if (result.samples.length > 1)
    el('p',panel,'• Sweep input. Edits affect every case using this value. Other inputs apply to all cases.');
  el('p',container,result.limitations.join(' '),'lab-notes');
}
