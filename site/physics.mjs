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
