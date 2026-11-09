// The PlayStation page's list, from ps1/uw1/index.json: one entry per creature type (with a version for each set of
// levels whose model differs) and one per object model. Kept free of the browser so node can test it.

export const SLOT_ORDER = ["combat idle", "idle", "bash", "slash", "stab", "ranged", "death"];

export function entries(index) {
  const creatures = new Map();
  const objects = [];
  for (const e of index) {
    if (e.object_id) {
      const id = e.object_id;
      if (!creatures.has(id)) {
        creatures.set(id, { key: id, kind: "creature", id, name: e.name || "", versions: [] });
      }
      creatures.get(id).versions.push({ file: e.file, levels: e.levels, clips: orderClips(Object.keys(e.clips || {})) });
    } else {
      const ids = e.object_ids || [];
      const names = (e.names || []).filter(Boolean);
      objects.push({ key: `model${e.bank_model}`, kind: "object", id: ids.join(", "), name: names[0] || `object model ${e.bank_model}`,
        also: names.slice(1), versions: [{ file: e.file, levels: [], clips: [] }] });
    }
  }
  for (const c of creatures.values()) c.versions.sort((a, b) => a.levels[0] - b.levels[0]);
  const list = [...creatures.values()].sort((a, b) => a.id.localeCompare(b.id));
  return list.concat(objects);
}

export function orderClips(names) {
  const rank = n => (SLOT_ORDER.includes(n) ? SLOT_ORDER.indexOf(n) : SLOT_ORDER.length);
  return [...names].sort((a, b) => rank(a) - rank(b));
}

export function label(entry) {
  return entry.kind === "creature" ? `${entry.name || "unnamed creature"}` : entry.name;
}

export function levelsText(levels) {
  if (!levels.length) return "";
  return (levels.length === 1 ? "level " : "levels ") + levels.join(", ");
}

export function matches(entry, query) {
  const q = query.trim().toLowerCase();
  if (!q) return true;
  return [entry.name, entry.id, ...(entry.also || [])].some(s => s && s.toLowerCase().includes(q));
}

// Which entry and version a file name picks (the page's ?file=), or the first entry's first version.
export function find(list, file) {
  for (const e of list) {
    const v = e.versions.findIndex(x => x.file === file);
    if (v >= 0) return { entry: e, version: v };
  }
  return { entry: list[0], version: 0 };
}
