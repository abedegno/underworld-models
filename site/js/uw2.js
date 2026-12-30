// The gallery sheets and optional local files use the same DOS frame and view logic.
import { VIEWS, viewFor } from "./spritelogic.js";

const clips = ["idle", "walking", "idle_combat", "attack_bash", "attack_slash", "attack_stab", "attack_secondary", "death"];
// Conversation head number and DOS palette for models sharing one body.
const identities = {
  "CR04-listener": [144, 0],
  "CR05-morphius": [29, 1],
  "CR06-milenus": [15, 0], "CR06-dripper": [145, 0], "CR06-rogwump": [9, 0, "GHED"],
  "CR07-borne": [2, 0], "CR07-freemis": [10, 0, "GHED"], "CR07-janar": [10, 0, "GHED"],
  "CR12-blackie": [23, 1, "GHED"], "CR12-josie": [23, 1, "GHED"], "CR12-beauty": [23, 1, "GHED"],
  "CR15": [20, 0, "GHED"], "CR15-vorz-ductosnore": [152, 0], "CR15-historian": [155, 0],
  "CR16-molloy": [23, 0], "CR16-helena": [24, 1], "CR16-trystero": [25, 0],
  "CR16-reef": [27, 1], "CR16-silanus": [33, 0], "CR16-beatrice": [72, 1],
  "CR20-blog": [100, 0], "CR20-garg": [3, 0], "CR20-rawstag": [85, 0],
  "CR22-sentinel-868": [73, 1],
  "CR25-british": [141, 0], "CR25-thibris": [49, 0], "CR25-umbria": [30, 1],
  "CR26-merzan": [104, 1], "CR26-praecor-loth": [31, 2],
  "CR26-nelson": [138, 0], "CR26-nystul": [129, 1], "CR26-zoranthus": [95, 1],
  "CR26-elster": [87, 1], "CR26-prinx": [80, 1], "CR26-zogith": [96, 1],
  "CR27-zaria": [97, 0], "CR27-miranda": [135, 1],
  "CR27-altara": [44, 2], "CR27-lady-tory": [140, 2],
  "CR30-lobar": [40, 0], "CR30-jospur": [102, 0], "CR30-geoffrey": [132, 0],
  "CR30-iolo": [133, 1], "CR30-iolo-ethereal": [83, 1],
  "CR30-dorstag": [98, 1], "CR30-dupre": [131, 1], "CR30-relk": [48, 2],
  "CR30-green-guard": [null, 0], "CR30-orange-guard": [null, 2],
  "CR31-julia": [134, 0], "CR31-mors-gotha": [46, 1], "CR31-syria": [167, 1],
  "CR31-guard": [148, 0], "CR31-warrior": [null, 0],
  "CR32-patterson": [139, 0], "CR32-charles": [130, 0],
  "CR32-feridwyn": [142, 0], "CR32-fissif": [127, 0],
  "CR32-ogri": [42, 0], "CR32-chirl": [51, 0],
  "CR32-aron": [55, 0], "CR32-bishay": [56, 0],
  "CR32-bishop": [5, 0], "CR32-marcus": [6, 0], "CR32-felix": [7, 0],
  "CR32-krilner": [99, 0], "CR32-ochre": [48, 0, "GHED"],
  "CR32-mokpo": [71, 1], "CR32-mokpo-ethereal": [79, 2],
  "CR33-nell": [137, 0], "CR33-nanna": [136, 1], "CR33-kintara": [41, 0],
  "CR33-mystell": [43, 0], "CR33-mystell-ethereal": [81, 0],
  "CR36-lethe": [28, 0]
};
export function spriteIdentity(model) {
  return identities[model.id] ?? [null, {"CR05-liche": 1, "CR37-1": 1, "CR37-fish": 1, "CR37-lightning": 1}[model.id] ?? model.slot];
}

const word = (a, p) => a[p] | (a[p + 1] << 8);

function decode(data, offset, slot) {
  const [w, h, x, y, type] = data.subarray(offset, offset + 5);
  const bits = type === 6 ? 5 : 4;
  let left = word(data, offset + 5), bit = (offset + 7) * 8;
  const pixels = new Uint8Array(w * h);
  // The symbol budget can end inside the last record. Unwritten pixels
  // keep slot zero, just as they do in the DOS decoder.
  let pos = 0, repeats = 0, remaining = 0, digits = 0, state = "repeat";
  while (pos < pixels.length && left-- > 0) {
    if (bit + bits > data.length * 8) throw new Error("Incomplete DOS frame");
    const p = bit >> 3, shift = 16 - bits - (bit % 8);
    const value = ((data[p] << 8 | data[p + 1]) >> shift) & ((1 << bits) - 1);
    bit += bits;
    if (state === "fill") {
      pixels.fill(value, pos, pos + remaining);
      pos += remaining;
      if (repeats) { repeats--; state = "repeat"; }
      else state = "run";
    } else if (state === "copy") {
      pixels[pos++] = value;
      if (--remaining) continue;
      state = "repeat";
    } else {
      remaining = (remaining << 4) | value;
      digits++;
      if (digits === 2 || digits === 4 || digits === 5 || (!remaining && digits < 6)) continue;
      digits = 0;
      if (state === "run") { state = "copy"; continue; }
      if (state === "group") {
        repeats = remaining - 1;
        state = "repeat";
      } else if (remaining === 1) state = "run";
      else if (remaining === 2) state = "group";
      else { state = "fill"; continue; }
    }
    remaining = 0;
  }
  for (let i = 0; i < pixels.length; i++) pixels[i] = data[slot * 32 + pixels[i]];
  return { w, h, x, y, pixels };
}

function paint(frame, palette, transparent) {
  const canvas = document.createElement("canvas");
  canvas.width = frame.w;
  canvas.height = frame.h;
  const ctx = canvas.getContext("2d"), img = ctx.createImageData(frame.w, frame.h);
  frame.pixels.forEach((index, i) => {
    for (let c = 0; c < 3; c++) img.data[4*i+c] = palette[3*index+c] * 4;
    img.data[4*i+3] = transparent && !index ? 0 : 255;
  });
  ctx.putImageData(img, 0, 0);
  return canvas;
}

// Empty GR entries have the same offset as the next head.
export function portraitFrame(heads, head) {
  if (!heads || head === null || heads.length < 3 || head < 0 || head >= word(heads, 1)) return;
  const tableEnd = 3 + 4 * (word(heads, 1) + 1);
  if (tableEnd > heads.length) return;
  const view = new DataView(heads.buffer, heads.byteOffset, heads.byteLength);
  const p = view.getUint32(3 + head * 4, true);
  const end = view.getUint32(7 + head * 4, true);
  if (p < tableEnd || end > heads.length || p + 5 > end || heads[p] !== 4) return;
  const w = heads[p+1], h = heads[p+2];
  if (w && h && word(heads, p+3) === w*h && p + 5 + w*h === end)
    return {w, h, pixels: heads.subarray(p+5, end)};
}

export function decodeBody(model, files) {
  const code = model.id.slice(0, 4), body = parseInt(code.slice(2), 8);
  const [, slot] = spriteIdentity(model);

  const anim = files["CRIT/CR.AN"], pages = files["CRIT/PG.MP"];
  const frames = [];
  for (let i = 0; i < 8; i++) {
    const last = pages[8 * body + i];
    if (last === 255) continue;
    const data = files["CRIT/" + code + ".0" + i];
    if (!data) throw new Error("Missing " + code + ".0" + i);
    for (let p = 128; p < 640; p += 2) {
      const off = word(data, p);
      if (off) frames.push(decode(data, off, slot));
    }
    if (frames.length !== last + 1) throw new Error("Invalid " + code + " frame table");
  }
  const sequences = {};
  for (const [k, clip] of clips.entries()) {
    sequences[clip] = VIEWS.map((_, view) => {
      const p = 512*body + 64*k + 8*view;
      return Array.from(anim.subarray(p, p + Math.min(7, anim[p+7]))).filter(i => frames[i]);
    });
  }
  return {frames, sequences};
}

export function sheetPath(model) {
  return "sprites/uw2/" + model.id.slice(0, 4) + "-" + spriteIdentity(model)[1];
}

async function published(model) {
  const path = sheetPath(model);
  const image = new Image();
  image.src = path + ".png";
  const [response] = await Promise.all([fetch(path + ".json"), image.decode()]);
  if (!response.ok) throw new Error("Missing DOS sheet");
  const {frames, sequences} = await response.json();
  for (const frame of frames) frame.image = image;
  return panel(model, frames, sequences);
}

export function comparison(model, files) {
  const [head, , archive = "CHARHEAD"] = spriteIdentity(model);
  const palette = files["DATA/PALS.DAT"];
  const frame = portraitFrame(files[`DATA/${archive}.GR`], head);
  const portrait = frame && paint(frame, palette, false);
  const {frames, sequences} = decodeBody(model, files);
  return panel(model, frames, sequences, palette, portrait);
}

function panel(model, frames, sequences, palette, portrait) {
  function sequence(clip, view) {
    if (model.voidSequence) clip = clips[model.voidSequence];
    return (sequences[clip]?.[view] ?? []).map(i => frames[i]);
  }
  return {
    portrait, separate: false, view: 4, shown: {view: 4}, still: false,
    turn(n) { this.view = (this.view + n + 8) % 8; },
    draw(canvas, angle, clip, phase) {
      const view = this.separate ? this.view : viewFor(angle);
      this.shown.view = view;
      let seq = sequence(clip, view), fallback = "";
      if (!seq.length) {
        for (const other of ["idle", "walking"]) {
          seq = sequence(other, view);
          if (seq.length) { fallback = " · " + other + " reference"; break; }
        }
      }
      const frame = seq[Math.min(seq.length-1, Math.floor(phase * seq.length))];
      const d = Math.min(devicePixelRatio, 2);
      const w = Math.round(canvas.clientWidth*d), h = Math.round(canvas.clientHeight*d);
      if (w !== canvas.width || h !== canvas.height) { canvas.width = w; canvas.height = h; }
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, w, h);
      if (!frame) return "(no " + VIEWS[view] + " view)";
      const left = Math.max(...seq.map(f => f.x)), top = Math.max(...seq.map(f => f.y));
      const width = left + Math.max(...seq.map(f => f.w-f.x));
      const height = top + Math.max(...seq.map(f => f.h-f.y));
      const scale = Math.max(1, Math.floor(Math.min(.88*w/width, .78*h/height)));
      frame.image ??= paint(frame, palette, true);
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(frame.image, frame.sx ?? 0, frame.sy ?? 0, frame.w, frame.h,
        Math.round((w-width*scale)/2)+(left-frame.x)*scale,
        Math.round((h-height*scale)/2)+(top-frame.y)*scale, frame.w*scale, frame.h*scale);
      return viewLabel(model.id, view, clip, fallback);
    }
  };
}

export function viewLabel(id, view, clip, fallback = "") {
  // In all three forward views the DOS table reuses frames 60–65 across
  // CR30 palettes. Only item 110 (palette 1) has the crossbow in game.
  if (!fallback && id.startsWith("CR30-") && identities[id]?.[1] !== 1 &&
      view >= 3 && view <= 5 && (clip === "attack_stab" || clip === "attack_secondary"))
    fallback = " · DOS crossbow / model sword";
  return "(" + VIEWS[view].replace("_", " ") + fallback + ")";
}

function database(value) {
  return new Promise((resolve, reject) => {
    const open = indexedDB.open("underworld-models-uw2", 1);
    open.onupgradeneeded = () => open.result.createObjectStore("display");
    open.onerror = () => reject(open.error);
    open.onsuccess = () => {
      const db = open.result;
      const tx = db.transaction("display", value === undefined ? "readonly" : "readwrite");
      const store = tx.objectStore("display");
      const op = value === undefined ? store.get("art") : value ? store.put(value,"art") : store.clear();
      tx.oncomplete = () => { db.close(); resolve(op.result); };
      tx.onabort = () => { db.close(); reject(tx.error); };
    };
  });
}

export async function setupDOS(model, display) {
  const input = document.getElementById("dosFiles"), message = document.getElementById("dosMessage");
  const remove = document.getElementById("dosRemove");
  let standard;
  async function showDefault() {
    try {
      standard ??= await published(model);
    } catch {
      message.textContent = "Sprite unavailable. Choose a UW2 folder containing CRIT and DATA to load it locally.";
      display(null);
      remove.hidden = true;
      return;
    }
    show(null);
  }
  function show(files) {
    const panel = files ? comparison(model, files) : standard;
    display(panel);
    remove.hidden = !files;
    message.textContent = files ? "DOS art loaded from this browser." : "Showing the original DOS sprite. Optionally choose your UW2 folder for local artwork and available portraits.";
  }
  input.onchange = async () => {
    const files = {};
    try {
      for (const file of input.files) {
        const path = file.webkitRelativePath.toUpperCase().split("/").slice(-2).join("/");
        if (/^(CRIT\/(CR[0-3][0-7]\.0[0-7]|CR\.AN|PG\.MP)|DATA\/(PALS\.DAT|CHARHEAD\.GR|GHED\.GR))$/.test(path))
          files[path] = new Uint8Array(await file.arrayBuffer());
      }
      if (!files["CRIT/CR.AN"] || !files["CRIT/PG.MP"] || !files["DATA/PALS.DAT"])
        throw new Error("Choose the UW2 folder containing CRIT and DATA.");
      show(files);
      try { await database(files); } catch { message.textContent = "DOS art available on this page only."; }
    } catch (e) { message.textContent = e.message; }
    input.value = "";
  };
  remove.onclick = async () => {
    await showDefault();
    try { await database(null); } catch { message.textContent = "Could not clear browser storage."; }
  };
  try {
    const files = await database();
    if (files) show(files);
    else await showDefault();
  } catch {
    await showDefault();
  }
  document.getElementById("dos").hidden = false;
}
