// Help stays next to the control it explains. Use native disclosures so touch,
// keyboard and pointer users all get the same examples.
export const guidance = {
  free_rpm:"Unloaded motor revolutions per minute at the assumed supply. A higher value raises the speed ceiling.",
  stall_nm:"Torque from one stopped motor in N·m. Higher torque helps start a load. Stall is an instantaneous bound.",
  motors:"Whole motors sharing the load. More motors increase torque and power but also need space and electrical capacity.",
  reduction:"Motor turns per output turn. Enter 5 for 5∶1. More reduction multiplies torque and lowers free speed.",
  efficiency:"Fraction of torque transmitted, above 0 through 1. Enter 0.8 for 80%. Losses reduce available torque.",
  radius_m:"Effective rolling or winding radius in metres. Larger radii increase surface speed but reduce force at the same torque.",
  angle_deg:"Launch angle above horizontal in degrees, between 0 and 90 exclusive. Check descent and required speed as you change it.",
  transfer:"Fraction of wheel speed passed to the piece, above 0 through 1. Lower values require faster wheels.",
  inertia_kg_m2:"Rotational inertia about the output axis in kg·m². More inertia resists speed changes, reducing wheel sag or slowing turret response.",
  gap_mm:"Clear distance between contact surfaces in mm. A gap below the diameter squeezes the piece. Check grip and damage.",
  load_nm:"Resisting torque at the roller in N·m. More resistance reduces surface speed, down to zero at stall.",
  carriage_kg:"Moving carriage mass in kg, separate from payload. Added mass increases holding torque and lift time.",
  travel_m:"Distance raised in metres. A longer stroke takes more time. Allow extra room to brake.",
  arm_kg:"Mass of the uniform arm in kg. The model places its centre of mass halfway along the link.",
  length_m:"Pivot to payload distance in metres. A longer arm increases gravity torque.",
  friction:"Dimensionless tyre friction coefficient. A larger value allows more push before slip, up to the motor limit.",
  sweep_deg:"Modelled turret movement in degrees. A larger sweep requires more motion time.",
  latency_s:"Seconds before rotation starts. Add sensing and processing delays here. Settling needs a separate check.",
  distance_m:"Horizontal distance from release to target in metres. More range changes the launch speed and flight time.",
  rise_m:"Target height minus release height in metres. Enter a negative value for a lower target.",
  mass_kg:"Mass in kg. Use the piece for a shot, payload for a lift or arm, and robot mass for drive or climb. Higher mass increases demand.",
  diameter_mm:"Outside diameter in mm. Compared with roller gap for squeeze and opening width for clearance.",
  approach_m_s:"Speed toward the roller in m/s. A faster approach needs more roller surface speed.",
  shape:"Choose a catalog shape or type your own. Other uses marks shapes seen only in other families. Similarity also considers other fields. Use the Game piece filter in Research for a specific piece.",
  orientation:"How the piece faces the mechanism at contact. Try a suggestion from the archive.",
  contact:"Where or how the mechanism touches the piece. Matching shape alone may miss a different pickup method.",
  compliance:"How readily the piece deforms. Compare pieces with similar behaviour under compression.",
  material:"Piece surface or construction, used to search for similar contact conditions.",
  outer_diameter_mm:"Overall diameter of a ring in mm, including its material.",
  inner_diameter_mm:"Diameter of the hole in a ring in mm, useful for interior contact.",
  length_mm:"Long dimension of the piece in mm. Verify orientation before comparing.",
  width_mm:"Side-to-side piece span in mm at the chosen orientation.",
  height_mm:"Vertical piece span in mm at the chosen orientation.",
  thickness_mm:"Material or piece thickness in mm, distinct from overall height.",
  throughput_per_s:"Requested pieces per second. At 3 per second the shooter has about 0.33 s to recover.",
  cycle_s:"Time between shots in seconds for historical comparison. Use shots/s to constrain model recovery.",
  drive_m_s:"Requested travel speed in m/s. Reaching the unloaded ceiling leaves no drive force.",
  travel_deg:"Required joint rotation in degrees. Check turret sweep or verify arm clearance separately.",
  lift_m:"Minimum required elevation change in metres. A shorter modelled stroke fails the lift check.",
  climb_s:"Maximum allowed climb time in seconds. Include engagement and holding time in the prototype test.",
  compression_mm:"Target squeeze in mm. Compare the calculated squeeze with this target and test for damage.",
  opening_mm:"Clear opening in mm. The shooter subtracts the piece diameter before checking entry."
};

export const outputs = {
  free_rad_s:"Unloaded output speed (rad/s)",stall_nm:"Instantaneous output stall torque (N·m)",peak_power_w:"Ideal peak mechanical power (W)",
  angle_deg:"Launch angle (°)",speed_m_s:"Required exit speed (m/s)",flight_s:"Time to target (s)",
  entry_down_deg:"Entry angle below horizontal (°), positive while descending",max_height_to_target_m:"Highest point above release before target (m)",
  required_rad_s:"Wheel speed needed (rad/s)",projectile_j:"Piece kinetic energy (J)",stored_j:"Wheel energy before feed (J)",
  speed_margin_m_s:"Unloaded exit ceiling minus required speed (m/s)",clearance_mm:"Opening minus diameter (mm)",
  after_rad_s:"Wheel speed after energy transfer (rad/s)",recovery_s:"Time to regain wheel speed (s)",recovery_margin_s:"Feed interval left after recovery (s)",
  interference_mm:"Diameter minus gap (mm), negative means space",compression_mm:"Positive squeeze (mm)",surface_m_s:"Loaded roller speed (m/s)",
  approach_ratio:"Surface speed divided by approach speed, above 1 is faster",compression_delta_mm:"Squeeze minus target (mm)",
  stall_force_n:"Force at stall (N)",hold_nm:"Static holding torque required (N·m)",hold_margin_nm:"Stall torque left after holding (N·m)",
  stall_payload_kg:"Payload at stall (kg), with no lifting reserve",initial_accel_m_s2:"Acceleration from rest (m/s²)",
  loaded_m_s:"Steady lift speed (m/s)",lift_s:"Time from rest excluding braking (s)",loaded_deg_s:"Loaded horizontal speed (°/s)",
  traction_n:"Friction limit (N)",push_n:"Initial push capped by traction (N)",free_m_s:"Unloaded speed ceiling (m/s)",
  peak_deg_s:"Highest rotation speed (°/s)",slew_s:"Movement time (s)",acquisition_s:"Delay plus movement time (s)"
};

export function explain(parent,title,text) {
  const details = document.createElement("details");
  details.className = "wb-help";
  const summary = document.createElement("summary");
  summary.textContent = title;
  const note = document.createElement("p");
  note.textContent = text;
  details.append(summary,note);
  parent.append(details);
  return details;
}
