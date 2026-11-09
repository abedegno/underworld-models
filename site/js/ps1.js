// The PlayStation page: a list of the converted creatures and objects, and the chosen one turned with the mouse.
// Each model's parts are moved by its clips directly; the frames are held, not blended, as the game shows them.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { entries, label, levelsText, matches, find } from "./ps1logic.js";

const $ = id => document.getElementById(id);
const ROOT = "ps1/uw1/";
const FRAME_SECONDS = 1 / 8;

const params = new URLSearchParams(location.search);   // file=<name in ps1/uw1>, clip=<slot>
const list = entries(await (await fetch(ROOT + "index.json")).json());

const view = $("view");
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
view.append(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, 1, 0.01, 100);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
const loader = new GLTFLoader();
const cache = new Map();   // file -> loaded glTF

let current = null, version = 0, model = null, mixer = null, action = null, playing = true, token = 0;

function resize() {
  const w = view.clientWidth, h = view.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(view);

function fit(object, keepView) {
  object.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(object, true);
  if (box.isEmpty()) return;
  const size = box.getSize(new THREE.Vector3()), centre = box.getCenter(new THREE.Vector3());
  const r = Math.max(size.x, size.y, size.z) || 1;
  const dir = keepView ? camera.position.clone().sub(controls.target).normalize()
    : new THREE.Vector3(0.55, 0.3, 1).normalize();
  controls.target.copy(centre);
  camera.position.copy(centre).add(dir.multiplyScalar(r * 2.6));
  camera.near = r / 100;
  camera.far = r * 100;
  camera.updateProjectionMatrix();
  controls.update();
}

async function load(file) {
  if (!cache.has(file)) cache.set(file, loader.loadAsync(ROOT + file));
  return cache.get(file);
}

async function show(entry, v, clip) {
  const mine = ++token;
  current = entry;
  version = v;
  const ver = entry.versions[v];
  $("error").hidden = true;
  $("name").textContent = label(entry);
  document.title = `${label(entry)} · PlayStation Models · Underworld Models`;
  $("meta").textContent = [entry.kind === "creature" ? "Creature" : "Object", entry.id,
    entry.also && entry.also.length ? `also ${entry.also.join(", ")}` : "", levelsText(ver.levels)].filter(Boolean).join(" · ");
  $("download").href = ROOT + ver.file;
  $("versionRow").hidden = entry.versions.length < 2;
  $("version").replaceChildren(...entry.versions.map((x, i) => new Option(levelsText(x.levels), String(i))));
  $("version").value = String(v);
  $("clipRow").hidden = $("play").hidden = !ver.clips.length;
  $("stepRow").hidden = playing || !ver.clips.length;
  $("clip").replaceChildren(...ver.clips.map(n => new Option(n, n)));
  if (ver.clips.includes(clip)) $("clip").value = clip;
  $("list").querySelectorAll("li[data-key] > button")
    .forEach(btn => btn.setAttribute("aria-current", String(btn.parentElement.dataset.key === entry.key)));
  history.replaceState(null, "", `?file=${encodeURIComponent(ver.file)}`);

  let gltf;
  try {
    gltf = await load(ver.file);
  } catch (e) {
    $("error").textContent = `The model could not be loaded: ${e.message}`;
    $("error").hidden = false;
    return;
  }
  if (mine !== token) return;   // another model was chosen while this one loaded
  const hadModel = !!model;
  if (model) scene.remove(model);
  model = gltf.scene;
  scene.add(model);
  mixer = gltf.animations.length ? new THREE.AnimationMixer(model) : null;
  action = null;
  model.userData.clips = gltf.animations;
  playClip($("clip").value, true);
  fit(model, hadModel);
}

function playClip(name, rest) {
  if (action) action.stop();
  action = null;
  if (!mixer) return;
  const clip = model.userData.clips.find(c => c.name === name);
  if (!clip) return;
  action = mixer.clipAction(clip);
  action.reset().play();
  action.paused = !playing;
  mixer.update(0);
  if (rest) model.updateMatrixWorld(true);
}

function renderList() {
  const shown = list.filter(e => matches(e, $("search").value));
  let kind = null;
  const items = [];
  for (const e of shown) {
    if (e.kind !== kind) {
      kind = e.kind;
      const h = document.createElement("li");
      h.className = "group";
      h.textContent = kind === "creature" ? "Creatures" : "Objects";
      items.push(h);
    }
    const li = document.createElement("li");
    li.dataset.key = e.key;
    const b = document.createElement("button");
    b.type = "button";
    b.setAttribute("aria-current", String(current && current.key === e.key));
    const name = document.createElement("span");
    name.textContent = label(e);
    const id = document.createElement("span");
    id.className = "id";
    id.textContent = e.id;
    b.append(name, id);
    b.addEventListener("click", () => show(e, 0, $("clip").value));
    li.append(b);
    items.push(li);
  }
  $("list").replaceChildren(...items);
}

$("search").addEventListener("input", renderList);
$("version").addEventListener("change", () => show(current, Number($("version").value), $("clip").value));
$("clip").addEventListener("change", () => playClip($("clip").value));
$("play").addEventListener("click", () => {
  playing = !playing;
  $("play").textContent = playing ? "Pause" : "Play";
  if (action) action.paused = !playing;
  $("stepRow").hidden = playing;
});
const stepFrame = n => {
  if (!action) return;
  const d = action.getClip().duration;
  action.time = Math.max(0, Math.min(d, Math.round(action.time / FRAME_SECONDS + n) * FRAME_SECONDS));
  mixer.update(0);
};
$("framePrev").addEventListener("click", () => stepFrame(-1));
$("frameNext").addEventListener("click", () => stepFrame(1));

renderList();
const start = find(list, params.get("file"));
await show(start.entry, start.version, params.get("clip"));

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const dt = clock.getDelta();
  if (playing && mixer) mixer.update(dt);
  controls.update();
  renderer.render(scene, camera);
});
