export function matches(e, f, pieces) {
  if ((f.season && e.season !== +f.season) || (f.before && e.season >= +f.before)
      || (f.team && f.team !== e.team) || (f.example && f.example !== e.kind)) return false;
  for (const key of ["function", "type", "serves", "basis", "problem", "condition", "failure", "pattern", "metric", "grade"]) {
    if (f[key] && !e[key]?.includes(f[key])) return false;
  }
  if (!(f.piece || f.shape || f.material || f.dimension)) return true;
  return e.pieces.some(id => {
    const p = pieces[e.season][id].physical;
    const mm = p?.dimensions_mm?.[f.dimension];
    return (!f.piece || f.piece === id) && (!f.shape || f.shape === p?.shape)
      && (!f.material || f.material === p?.material)
      && (!f.dimension || (mm >= +f.low && (!f.high || mm <= +f.high)));
  });
}
