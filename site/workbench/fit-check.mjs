// The archive exposes within for measurements and a binary score for categories.
// Treat absent evidence separately, including when every lead has a gap.
export function fitGaps(task, details) {
  const outside = [], unknown = [];
  for (const key of Object.keys(task)) {
    const value = details[key];
    if (!value) unknown.push(key);
    else if (!(value.within ?? value.score)) outside.push(key);
  }
  return {outside, unknown};
}

export function nextCheck({outside, unknown}, label) {
  const fields = keys => keys.map(label).join(", ");
  const gaps = [...outside, ...unknown];
  if (!gaps.length) return "Check the source conditions and repeat the task under load.";
  const action = gaps.some(k => k.endsWith("_mm") || ["shape", "orientation"].includes(k))
    ? "Try the actual piece at the tightest clearance and at several approach angles."
    : gaps.some(k => ["material", "contact", "compliance"].includes(k))
      ? "Test grip and release with both new and worn pieces."
      : "Measure the missing or disputed values over repeated loaded cycles.";
  return [
    outside.length && "Conflict in " + fields(outside) + ".",
    unknown.length && "Unknown " + fields(unknown) + ".",
    action
  ].filter(Boolean).join(" ");
}

const counterTest = {
  intake: "Compare powered pickup with a different way to hold the piece. Count drops after a sudden stop.",
  elevator: "Guides do not specify rigging. Compare cascade and continuous lifts at the same load, stroke and stowed height. Measure skew and cycle time.",
  arm: "Trace the same reach and stow path with a pivot and an elbow. Measure the smallest clearance.",
  climber: "Compare an open hook with a closing jaw on a supported scale model. Check retention with slack and side loads.",
  drive: "Compare heading error and time on the same loaded course with two drive layouts.",
  turret: "Compare turret aiming with chassis aiming. Check tracking error and cable travel.",
  shooter: "Compare two launch paths at the same feed rate. Measure spread and recovery time."
};

export function familyCheck(job, counts, guidanceOnly) {
  const entries = Object.entries(counts);
  const missing = entries.filter(([,n])=>!n).map(([type])=>type.replaceAll("-"," "));
  const caution = missing.length
    ? "No examples here for " + missing.join(", ") + ". Those designs may still work. "
    : "A family tag alone cannot establish fit. ";
  return {
    advice: caution + (job==="elevator" && Number.isInteger(guidanceOnly)
      ? "Of " + counts["guided-elevator"] + " guided examples, " + guidanceOnly +
        " lack a cascade or continuous tag. Check which axis each source describes. " : "") + counterTest[job],
    counts: entries.map(([type,n])=>type.replaceAll("-"," ") + " (" + n + ")").join(" · ")
  };
}
