// The viewer follows the gallery's ordering, including the original V1 sort.
export function reviewList(models, kind, params) {
  const original = kind === "creature" && params.get("version") === "1";
  const q = (params.get("q") || "").trim().toLowerCase();
  const list = models.filter(m => m.kind === kind)
    .map(m => original && m.version === 2 ? (m.v1 || {...m, missing: true, legacy: true}) : m)
    .filter(m => kind !== "item" || params.get("pack") !== "1" || m.pack)
    .filter(m => params.get("status") !== "items22" || m.batch === "items22")
    .filter(m => !q || [m.name, m.id, m.category, m.status].some(s => s?.toLowerCase().includes(q)) ||
      m.colourings?.some(c => c.name.toLowerCase().includes(q)));
  if (original) list.sort((a, b) => a.name.localeCompare(b.name));
  return list;
}

export function reviewParams(params) {
  const result = new URLSearchParams();
  for (const k of ["version", "q", "status", "pack"]) {
    if (params.has(k)) result.set(k, params.get(k));
  }
  return result;
}
