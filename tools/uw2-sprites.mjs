// Run from the repository root with Node 22 and Python with Pillow on PATH.
// Only rendered comparisons and their layout are written to the site.
import {readFileSync, mkdirSync, writeFileSync} from "node:fs";
import {execFileSync} from "node:child_process";
import {join} from "node:path";
import {decodeBody, sheetPath} from "../site/js/uw2.js";

const root = process.argv[2];
if (!root) throw new Error("Usage: node tools/uw2-sprites.mjs UW2_DIRECTORY");
const files = {};
function load(file) {
  files[file] ??= readFileSync(join(root, file));
}
for (const file of ["CRIT/CR.AN", "CRIT/PG.MP", "DATA/PALS.DAT"]) load(file);
const palette = files["DATA/PALS.DAT"];
const groups = JSON.parse(readFileSync("models/uw2/manifest.json"));
const seen = new Set();
mkdirSync("site/sprites/uw2", {recursive: true});
for (const [id, group] of Object.entries(groups)) {
  const code = id.slice(0, 4);
  for (let i = 0; i < 8; i++) {
    if (files["CRIT/PG.MP"][8*parseInt(code.slice(2), 8) + i] !== 255) load("CRIT/" + code + ".0" + i);
  }
  for (const [slot] of Object.keys(group.smooth).entries()) {
    const model = {id, slot}, path = "site/" + sheetPath(model);
    if (seen.has(path)) continue;
    seen.add(path);
    const {frames, sequences} = decodeBody(model, files);
    const cw = Math.max(...frames.map(f => f.w)), ch = Math.max(...frames.map(f => f.h));
    const width = 12*cw, height = Math.ceil(frames.length/12)*ch;
    const rgba = Buffer.alloc(width*height*4);
    const layout = frames.map(({x,y,w,h,pixels}, i) => {
      const sx = (i%12)*cw, sy = Math.floor(i/12)*ch;
      pixels.forEach((index, j) => {
        if (!index) return;
        const p = 4*((sy + Math.floor(j/w))*width + sx + j%w);
        for (let c = 0; c < 3; c++) rgba[p+c] = palette[3*index+c]*4;
        rgba[p+3] = 255;
      });
      return {x,y,w,h,sx,sy};
    });
    execFileSync("python3", ["-c", "import sys; from PIL import Image; Image.frombytes('RGBA',tuple(map(int,sys.argv[1:3])),sys.stdin.buffer.read()).save(sys.argv[3])",
      String(width),String(height),path+".png"], {input:rgba});
    writeFileSync(path+".json", JSON.stringify({frames:layout,sequences})+"\n");
    console.log(path, frames.length, sequences.idle[4].length, sequences.walking[4].length);
  }
}
