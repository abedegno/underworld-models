import { reviewList, reviewParams } from "./review.mjs?v=triad";
// A model's page: the model's voxels (shown first) or its smooth model (its glb, with its clips and colourings),
// turned with the mouse.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { readUwvc } from "./uwvc.js";
import { SpritePanel } from "./sprite.js";

const $ = id => document.getElementById(id);
const FRAME_SECONDS = 1 / 8;   // voxel clips step at eight frames a second: one key frame per sprite frame

const params = new URLSearchParams(location.search);   // id; optionally view=smooth, colouring=N, clip=name, yaw=degrees
const key = params.get("id");
const models = await (await fetch(key?.startsWith("uw2-") ? "data/uw2.json" : "data/models.json?v=triad")).json();
const entry = models.find(x => x.key === key);
const m = params.get("version") === "1" && entry?.v1 ? entry.v1 : entry;
const v2 = m?.version === 2;
if (!m) fail(`No model called ${key}.`);

document.title = `${m.name} · Underworld Models`;
$("name").textContent = m.name;
$("meta").textContent = [m.kind === "uw2" ? "UW2" : m.kind === "creature" ? "Creature" : "Item", m.id, m.status, m.variant_of ? `variant of ${m.variant_of}` : ""]
  .filter(Boolean).join(" · ");
$("back").href = m.kind === "creature" ? "./" : `./?kind=${m.kind}`;
$("shot").src = m.shot || "";
if (!m.shot) $("shot").closest("figure").hidden = true;
$("download").href = m.download;
$("howto").href = m.howto;
$("github").href = m.github;

if (entry.version === 2) {
  $("versions").hidden = !entry.v1;
  $("meta").textContent = `UW1 · ${m.id} · ${v2 ? "V2" : "V1"}${entry.v1 ? "" : " only"}`;
  $("back").href = v2 ? "./" : "./?version=1";
  $("back").textContent = "← UW1 creatures";
  for (const b of $("versions").querySelectorAll("button")) {
    const active = b.dataset.version === (v2 ? "2" : "1");
    b.setAttribute("aria-pressed", String(active));
    b.onclick = () => {
      if (active) return;
      const next = v2 ? entry.v1 : entry;
      const url = new URL(location.href);
      if (v2) url.searchParams.set("version","1");
      else url.searchParams.delete("version");
      url.searchParams.set("view",showing);
      const clip = $("clip").value;
      if (next.clips.includes(clip)) url.searchParams.set("clip",clip);
      else url.searchParams.delete("clip");
      const aux = m.colourings[Number($("colour").value || 0)]?.aux;
      const slot = next.colourings.findIndex(c => c.aux === aux);
      url.searchParams.set("colouring",String(Math.max(slot,0)));
      location.href = url;
    };
  }
}
if (m.pack) {
  $("meta").textContent = m.pack.toUpperCase() + " · " + m.id;
  $("back").textContent = "← " + m.pack.toUpperCase() + " items";
  $("download").textContent = "Download GLB";
  $("howto").textContent = m.batch ? "Collection notes" : m.prop ? "Blender sources and preview" : "Object packs and video";
  const link = $("download").cloneNode(false);
  link.id = "downloadVoxel";
  link.href = m.voxels;
  link.textContent = "Download UWVC";
  $("download").after(link);
}

if (v2 || m.kind === "uw2") {
  if (!v2) $("back").textContent = "← UW2 creatures";
  $("howto").textContent = v2 ? "V2 comparison video" : "Collection notes";
  $("download").textContent = m.smooth.endsWith(".gz") ? "Download GLB (.gz)" : "Download GLB";
  if (m.voxels) {
    const link = $("download").cloneNode(false);
    link.id = "downloadVoxel";
    link.href = m.voxels;
    link.textContent = m.voxels.endsWith(".gz") ? "Download UWVC (.gz)" : "Download UWVC";
    $("download").after(link);
  } else {
    $("voxels").disabled = true;
    $("meta").textContent += " · Smooth only";
  }
}

const view = $("view");
const effect = m.voidSequence === 3 || m.voidSequence === 5;
if (effect) {
  view.style.background = "#090c1c";
  $("sprite").style.background = "#090c1c";
  $("meta").textContent += " · Procedural effect";
}
const ghost = m.id.startsWith("CR16-");
const spectral = ghost || m.id === "CR26-praecor-loth";
if (spectral) view.style.background = "radial-gradient(circle, #252534, #10111b)";
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
view.append(renderer.domElement);
const scene = new THREE.Scene();
scene.add(new THREE.HemisphereLight(0xffffff, 0x444444, 2.2));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
sun.position.set(1, 2, 1.5);
scene.add(sun);
const camera = new THREE.PerspectiveCamera(30, 1, 0.01, 100);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;

let smooth = null, mixer = null, action = null, voxels = null, playing = true, showing = m.voxels ? "voxels" : "smooth", sprite = null;
const clock = new THREE.Clock();
let poseTime = 0, fitted = false;
if (v2 && m.id === "CR31") renderer.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, 1, 0), 0)];

// Write the nearest surface into the transparent canvas. Blending each
// individual cube would make the interior of the voxel ghost opaque.
function spectralMaterial(material) {
  if (ghost) {
    const dire = ["CR16-beatrice", "CR16-helena", "CR16-reef"].includes(m.id);
    material.onBeforeCompile = shader => {
      shader.fragmentShader = shader.fragmentShader.replace("#include <opaque_fragment>", `
        #include <opaque_fragment>
        if (diffuseColor.r > 0.68 && diffuseColor.g > 0.13 && diffuseColor.b < 0.055) {
          gl_FragColor = vec4(1.0, 0.48, 0.015, 1.0);
        } else {
          float light = dot(outgoingLight, ${m.id === "CR16-reef" ? "vec3(0.70, 0.21, 0.09)" : "vec3(0.30, 0.59, 0.11)"});
          float rim = pow(1.0 - clamp(abs(dot(normal, normalize(vViewPosition))), 0.0, 1.0), 3.0);
          vec3 tint = ${dire ? "vec3(1.0, 0.18, 0.42)" : "vec3(0.76, 0.62, 1.24)"};
          gl_FragColor.rgb = (0.045 + 0.74 * light + 0.12 * rim) * tint;
          gl_FragColor.a = mix(0.52, 0.91, smoothstep(0.01, 0.35, light + 0.08 * rim));
        }
      `);
    };
    material.premultipliedAlpha = true;
    return;
  }
  material.onBeforeCompile = shader => {
    shader.fragmentShader = shader.fragmentShader.replace("#include <opaque_fragment>", `
      #include <opaque_fragment>
      if (diffuseColor.g > 0.2 && diffuseColor.g > 1.6 * max(diffuseColor.r, diffuseColor.b)) {
        gl_FragColor = vec4(0.01, 0.98, 0.02, 1.0);
      } else {
        float light = dot(outgoingLight, vec3(0.30, 0.59, 0.11));
        float rim = pow(1.0 - clamp(abs(dot(normal, normalize(vViewPosition))), 0.0, 1.0), 3.0);
        gl_FragColor.rgb = vec3(0.085, 0.062, 0.15) + (light + 0.12 * rim) * vec3(1.0, 0.9, 1.28);
        gl_FragColor.a = mix(0.48, 0.93, smoothstep(0.01, 0.29, light + 0.08 * rim));
      }
    `);
  };
  material.premultipliedAlpha = true;
}

function fail(text) {
  $("error").textContent = text;
  $("error").hidden = false;
  throw new Error(text);
}

function fit(object) {
  object.updateMatrixWorld(true);
  const bounds = effect ? [[-1.12,-1.12,-.45],[1.12,1.12,.45]] : m.bounds?.[$("clip").value];
  const box = bounds ? new THREE.Box3(...bounds.map(p => new THREE.Vector3(...p)))
                     : new THREE.Box3().setFromObject(object, true);
  const size = box.getSize(new THREE.Vector3()), centre = box.getCenter(new THREE.Vector3());
  const r = Math.max(size.x, size.y, size.z) || 1;

  controls.target.copy(centre);
  const keyReview = m.batch === "keys";
  const yaw = params.has("yaw") ? (Number(params.get("yaw")) * Math.PI) / 180 : m.voidSequence ? (m.voidSequence === 1 ? -38 * Math.PI / 180 : 0) : (v2 || keyReview) ? 0 : Math.atan2(m.flat ? -0.7 : 0.55, 1);
  const direction = new THREE.Vector3(Math.sin(yaw), keyReview ? 4 : m.voidSequence ? 0 : coffer ? .75 : m.pack === "uw2" && m.id === "OBJ12a" ? .65 : m.flat ? 1.8 : v2 ? .06 : 0.3, Math.cos(yaw)).normalize();
  const distance = v2 ? Math.max(size.y, size.x / camera.aspect, size.z * .65) * (m.id === "CR31" ? 3.4 : 2.6) + size.z * .38 : m.pack ? box.getBoundingSphere(new THREE.Sphere()).radius * (keyReview ? 4.45 : 5) / Math.min(1, camera.aspect) : r * 2.9;
  camera.position.copy(centre).addScaledVector(direction, distance);
  camera.near = r / 100;
  camera.far = r * 100;
  camera.updateProjectionMatrix();
  controls.update();
}

function resize() {
  const w = view.clientWidth, h = view.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(view);

// --- voxels -----------------------------------------------------------------------------------------------
// Static items can share one surface mesh across frames and flame instances.
// Leave an empty cell on each side for neighbour checks, including larger Void grids.
function itemSurface(data, cells, box) {
  let stride = 0;
  for (let i = 0; i < cells.length; i += 4)
    stride = Math.max(stride, cells[i], cells[i+1], cells[i+2]);
  stride += 3;
  const filled = new Uint8Array(stride ** 3);
  const offset = (x, y, z) => x + 1 + stride * (y + 1 + stride * (z + 1));
  for (let i = 0; i < cells.length; i += 4)
    filled[offset(cells[i], cells[i+1], cells[i+2])] = 1;
  const positions = [], normals = [], colors = [], indices = [];
  const {position, normal} = box.attributes;
  const color = new THREE.Color();
  for (let i = 0; i < cells.length; i += 4) {
    const x = cells[i], y = cells[i+1], z = cells[i+2];
    const rgb = data.colourings[0].get(cells[i+3]);
    color.setRGB(rgb[0]/255, rgb[1]/255, rgb[2]/255, THREE.SRGBColorSpace);
    for (const {start} of box.groups) {
      const j = box.index.getX(start);
      const dx = normal.getX(j), dy = normal.getY(j), dz = normal.getZ(j);
      if (filled[offset(x+dx, y+dy, z+dz)]) continue;
      const base = positions.length / 3;
      for (let k = j; k < j+4; k++) {
        positions.push(position.getX(k) + (x + data.origin[0] + .5)*data.size,
                       position.getY(k) + (y + data.origin[1] + .5)*data.size,
                       position.getZ(k) + (z + data.origin[2] + .5)*data.size);
        normals.push(dx, dy, dz);
        colors.push(color.r, color.g, color.b);
      }
      for (let k = start; k < start+6; k++) indices.push(base + box.index.getX(k) - j);
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute("normal", new THREE.Float32BufferAttribute(normals, 3));
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
  geometry.setIndex(indices);
  return new THREE.Mesh(geometry, new THREE.MeshLambertMaterial({vertexColors: true}));
}

class Voxels {
  constructor(data) {
    this.data = data;
    this.group = new THREE.Group();
    this.box = new THREE.BoxGeometry(data.size, data.size, data.size);
    this.material = new THREE.MeshLambertMaterial();
    if (effect) this.material = new THREE.MeshBasicMaterial();
    if (spectral) spectralMaterial(this.material);
    this.meshes = new Map();   // "clip/frame" -> InstancedMesh, built when first shown
    this.colouring = 0;
    this.clip = [...data.clips.keys()][0];
    this.frame = 0;
    this.time = 0;
  }
  mesh(clip, f) {
    const k = `${clip}/${f}/${this.colouring}`;
    if (!this.meshes.has(k)) {
      const v = this.data.clips.get(clip)[f], n = v.length / 4, s = this.data.size, o = this.data.origin;
      if (m.pack || m.voidSequence >= 6) {
        const surface = itemSurface(this.data, v, this.box);
        this.meshes.set(k, surface);
        return surface;
      }
      const mesh = new THREE.InstancedMesh(this.box, this.material, Math.max(n, 1));
      mesh.count = n;
      const mat = new THREE.Matrix4(), col = new THREE.Color(), table = this.data.colourings[this.colouring];
      for (let i = 0; i < n; i++) {
        mat.makeTranslation((v[4 * i] + o[0] + 0.5) * s, (v[4 * i + 1] + o[1] + 0.5) * s, (v[4 * i + 2] + o[2] + 0.5) * s);
        mesh.setMatrixAt(i, mat);
        const rgb = table.get(v[4 * i + 3]) || [255, 0, 255];
        mesh.setColorAt(i, col.setRGB(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, THREE.SRGBColorSpace));
      }
      this.meshes.set(k, mesh);
    }
    return this.meshes.get(k);
  }
  show() {
    const frames = this.data.clips.get(this.clip);
    this.frame = Math.min(this.frame, frames.length - 1);
    this.group.clear();
    this.group.add(this.mesh(this.clip, this.frame));
  }
  step(dt) {
    const frames = this.data.clips.get(this.clip);
    if (frames.length < 2) return;
    this.time += dt;
    if (this.time >= FRAME_SECONDS) {
      this.time %= FRAME_SECONDS;
      this.frame = (this.frame + 1) % frames.length;
      this.show();
    }
  }
}

async function modelBytes(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url}: ${response.status}`);
  const buffer = await response.arrayBuffer();
  // Some hosts already decode gzip through Content-Encoding.
  if (new DataView(buffer).getUint16(0) !== 0x1f8b) return buffer;
  const stream = new Blob([buffer]).stream().pipeThrough(new DecompressionStream("gzip"));
  return new Response(stream).arrayBuffer();
}

async function loadVoxels() {
  if (!voxels) {
    const buffer = await modelBytes(m.voxels);
    voxels = new Voxels(readUwvc(buffer));
    if (v2 && m.grounded) voxels.data.origin[1] = -.12 / voxels.data.size;
    voxels.colouring = m.slot ?? Number($("colour").value || 0);
    voxels.clip = voxels.data.clips.has($("clip").value) ? $("clip").value : voxels.clip;
    voxels.show();
  }
  return voxels;
}

// --- the smooth model --------------------------------------------------------------------------------------
async function loadSmooth() {
  if (!smooth) {
    const loader = new GLTFLoader();
    const gltf = m.smooth.endsWith(".gz")
      ? await loader.parseAsync(await modelBytes(m.smooth), "")
      : await loader.loadAsync(m.smooth);
    smooth = gltf.scene;
    if (v2) smooth.traverse(o => {
      if (o.isMesh) {
        o.material.side = THREE.DoubleSide;
        o.material.userData.baseMap = o.material.map;
      }
    });
    smooth.traverse(o => {
      if (effect && o.isMesh) {
        o.material.blending = THREE.AdditiveBlending;
        o.material.depthWrite = false;
        o.material.forceSinglePass = true;
      }
      if (o.isSkinnedMesh) o.frustumCulled = false;   // its bounds are those of the bind pose, not the clip's
      if (spectral && o.isMesh) spectralMaterial(o.material);
      if (m.kind !== "uw2" && o.isMesh && o.material.emissive) o.material.emissive.setRGB(0, 0, 0);   // a glow would wash the colours out to white
      if (m.kind !== "uw2" && o.isMesh && o.material.map) {
        o.material.map.magFilter = THREE.NearestFilter;   // keep the texture's pixels crisp, as the game's are
        o.material.metalness = 0;
        o.material.roughness = 1;
      }
    });
    if (gltf.animations.length) {
      mixer = new THREE.AnimationMixer(smooth);
      smooth.userData.clips = gltf.animations;
    }
  }
  return smooth;
}

// Keep a single playhead for the three V2 representations. Non-looping
// glTF actions also need an eighth of a second to display their final pose.
function seekPose(t) {
  const clip = $("clip").value;
  const duration = m.frames[clip] * FRAME_SECONDS;
  poseTime = ((t % duration) + duration) % duration;
  if (sprite) sprite.time = poseTime;
  if (action && showing === "smooth") {
    action.time = poseTime;
    mixer.update(0);
  }
  if (voxels && showing === "voxels") {
    const frame = Math.floor(poseTime / FRAME_SECONDS);
    if (voxels.frame !== frame) {
      voxels.frame = frame;
      voxels.show();
    }
  }
}

function playClip(name) {
  if (v2) poseTime = 0;
  if (mixer) {
    const clip = smooth.userData.clips.find(c => c.name === name);
    if (action) action.stop();
    if (clip) {
      action = mixer.clipAction(clip);
      if (v2) clip.duration = m.frames[name] * FRAME_SECONDS;
      action.reset().play();
      if (v2) mixer.update(0);
      action.paused = !playing;
    }
  }
  if (sprite) sprite.setClip(name);
  if (voxels && voxels.data.clips.has(name)) {
    // Retain only the current loop of the larger UW2 models.
    if ((v2 || m.kind === "uw2") && voxels.clip !== name) {
      for (const mesh of voxels.meshes.values()) mesh.dispose();
      voxels.meshes.clear();
    }
    voxels.time = 0;
    voxels.clip = name;
    voxels.frame = 0;
    voxels.show();
  }
}

async function setColouring(i) {
  if (sprite && m.colourings[i]) sprite.setColouring(String(m.colourings[i].aux));
  if (voxels) {
    voxels.colouring = i;
    voxels.show();
  }
  const c = m.colourings[i];
  if (smooth && c) {
    if (v2 && !c.texture) {
      smooth.traverse(o => {
        if (!o.isMesh) return;
        if (o.material.map !== o.material.userData.baseMap) o.material.map.dispose();
        o.material.map = o.material.userData.baseMap;
      });
      return;
    }
    const res = await fetch(c.texture);
    if (!res.ok) throw new Error(`${c.texture}: ${res.status}`);
    const tex = new THREE.Texture(await createImageBitmap(await res.blob(), { imageOrientation: "none" }));
    if (v2 && Number($("colour").value || 0) !== i) { tex.dispose(); return; }
    tex.needsUpdate = true;
    tex.flipY = false;
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.magFilter = THREE.NearestFilter;
    smooth.traverse(o => {
      if (!o.isMesh || !o.material.map) return;
      if (v2 && o.material.map !== o.material.userData.baseMap) o.material.map.dispose();
      o.material.map = tex;
      o.material.needsUpdate = true;
    });
  }
}

// Use the same shared flame and attachment points as the Godot item patch.
const fire = m.pack === "uw2" && {
  OBJ091: {pos: [0, .066, -.177], height: .155, count: 3, lit: "OBJ095"},
  OBJ092: {pos: [.002, .174, .002], height: .055, count: 1, lit: "OBJ096"},
  OBJ12a: {pos: [0, .093, 0], height: .29, count: 7}
}[m.id];
const flames = [];
let lit = Boolean(fire && !fire.lit);

async function attachFire(object, mode) {
  if (!fire || object.getObjectByName("fire")) return;
  const path = "data/objects/uw2/flame";
  const source = mode === "smooth" ? (await new GLTFLoader().loadAsync(path + ".glb")).scene
    : new Voxels(readUwvc(await modelBytes(path + ".uwvc"))).mesh("still", 0);
  const group = new THREE.Group();
  group.name = "fire";
  group.position.set(...fire.pos);
  group.visible = lit;
  for (let i = 0; i < fire.count; i++) {
    const part = source.clone(), angle = i * 2.4;
    const radius = i ? fire.height * (fire.count === 3 ? .15 : .29) : 0;
    part.position.set(Math.cos(angle)*radius, 0, Math.sin(angle)*radius);
    part.rotation.y = angle;
    part.scale.setScalar(fire.height * (i ? .52 + .19*Math.sin(angle) : 1));
    flames.push(part);
    group.add(part);
  }
  object.add(group);
}

// The UW2 lid folds over the rear edge through 270 degrees in 0.84 seconds.
const coffer = m.pack === "uw2" && ["OBJ08a", "OBJ08b"].includes(m.id);
let openLid = m.id === "OBJ08b", progress = Number(openLid);
const hinges = new Map();

async function assembleCoffer(mode) {
  if (hinges.has(mode)) return hinges.get(mode).parent;
  const smoothMode = mode === "smooth";
  const parts = await Promise.all(["body", "lid"].map(async part => {
    const path = "data/objects/uw2/OBJ08a-" + part;
    if (smoothMode) return (await new GLTFLoader().loadAsync(path + ".glb")).scene;
    return new Voxels(readUwvc(await modelBytes(path + ".uwvc"))).mesh("still", 0);
  }));
  const group = new THREE.Group(), hinge = new THREE.Group();
  hinge.position.set(0, smoothMode ? .164 : .1675, smoothMode ? -.084 : -.0875);
  parts[1].position.copy(hinge.position).negate();
  hinge.add(parts[1]);
  group.add(parts[0], hinge);
  hinges.set(mode, hinge);
  updateLid(0);
  return group;
}

function updateLid(dt) {
  progress = THREE.MathUtils.clamp(progress + (openLid ? dt : -dt) / .84, 0, 1);
  for (const hinge of hinges.values())
    hinge.rotation.x = -.75 * Math.PI * (1 - Math.cos(progress * Math.PI));
}

async function showMode(mode) {
  const previous = showing;
  showing = mode;
  $("smooth").setAttribute("aria-pressed", String(mode === "smooth"));
  $("voxels").setAttribute("aria-pressed", String(mode === "voxels"));
  let object;
  $("error").hidden = true;
  try {
    object = coffer ? await assembleCoffer(mode) : mode === "smooth" ? await loadSmooth() : (await loadVoxels()).group;
    await attachFire(object, mode);
  } catch (error) {
    if (showing !== mode) return;
    showing = previous;
    $("smooth").setAttribute("aria-pressed", String(previous === "smooth"));
    $("voxels").setAttribute("aria-pressed", String(previous === "voxels"));
    $("error").textContent = "Could not load this view. Please retry. " + error.message;
    $("error").hidden = false;
    return;
  }
  if (mode !== showing) return;
  scene.remove(...scene.children.filter(o => o.userData.model));
  object.userData.model = true;
  scene.add(object);
  // Generic ghosts carry alpha in the GLB only. Fade the whole voxel surface once.
  if (m.id === "CR16") renderer.domElement.style.opacity = mode === "voxels" ? "0.83" : "1";
  if (v2 && mode === "smooth" && !action) {
    const t = poseTime;
    playClip($("clip").value);
    seekPose(t);
  }
  if (!v2 || !fitted) fit(object);
  fitted = true;
  if (mode === "smooth" && mixer && !action && $("clip").value) playClip($("clip").value);   // first shown after the voxels
  if (mode === "smooth" && m.colourings.length) setColouring(Number($("colour").value || 0));
}

// --- controls ----------------------------------------------------------------------------------------------
const clipNames = m.clips || [];
if (clipNames.length > 1 || m.kind === "creature" || (m.kind === "uw2" && clipNames.length)) {
  $("clipRow").hidden = $("play").hidden = false;
  $("clip").replaceChildren(...clipNames.map(n => new Option((v2 && ({
    CR30: {idle: "Winged skull", walking: "Hound", jaws: "Jaws", spiral: "Spiral"},
    CR36: {idle: "Eye", skull: "Skull"}, CR37: {idle: "Lightning", fish: "Fish"},
    CR34: {idle: "Idle (invisible)"}
  })[m.id]?.[n]) || n.replaceAll("_", " "), n)));
  $("clip").addEventListener("change", () => {
    playClip($("clip").value);
    const object = coffer ? hinges.get(showing)?.parent : showing === "smooth" ? smooth : voxels?.group;
    if (v2 && object) fit(object);
  });
  if (clipNames.includes(params.get("clip"))) $("clip").value = params.get("clip");
  $("play").addEventListener("click", () => {
    playing = !playing;
    $("play").textContent = playing ? "Pause" : "Play";
    if (action) action.paused = !playing;
    $("stepRow").hidden = playing;
  });
  const stepFrame = n => {   // one frame of the sprite and one key (an eighth of a second) of the model
    if (m.voidSequence) return sampleVoid(n / 6);
    if (v2) return seekPose((Math.floor(poseTime/FRAME_SECONDS) + n) * FRAME_SECONDS);
    if (sprite) sprite.stepFrame(n);
    if (action) { action.time = Math.max(0, Math.min(action.getClip().duration, action.time + n / 8)); mixer.update(0); }
    if (voxels && showing === "voxels") { const k = voxels.data.clips.get(voxels.clip).length; voxels.frame = (voxels.frame + n + k) % k; voxels.show(); }
  };
  $("framePrev").addEventListener("click", () => stepFrame(-1));
  $("frameNext").addEventListener("click", () => stepFrame(1));
}
if (m.colourings.length > 1) {
  $("colourRow").hidden = false;
  $("colour").replaceChildren(...m.colourings.map((c, i) => new Option(c.name, String(i))));
  $("colour").addEventListener("change", () => setColouring(Number($("colour").value)));
  if (params.has("colouring") && m.colourings[Number(params.get("colouring"))]) $("colour").value = params.get("colouring");
}
if (!m.smooth) {
  $("smooth").disabled = true;
  $("smooth").title = "This item has voxels only";
}
$("smooth").addEventListener("click", () => showMode("smooth"));
$("voxels").addEventListener("click", () => showMode("voxels"));

// Only models with a working page participate in keyboard review.
$("playHint").hidden = $("play").hidden;
const filters = reviewParams(params);
const gallery = new URL("./", location.href);
gallery.search = filters.toString();
gallery.searchParams.set("kind", m.kind);
$("back").href = gallery.href;
const sequence = reviewList(models, m.kind, filters).filter(item => !item.missing);
const position = sequence.findIndex(item => item.key === key);
const canStep = position >= 0 && sequence.length > 1;
$("reviewNav").hidden = !canStep;
$("reviewIndex").textContent = (position + 1) + " / " + sequence.length;
function move(delta) {
  if (!canStep) return;
  const next = sequence[(position + delta + sequence.length) % sequence.length];
  const url = new URL("model.html", location.href);
  url.search = filters.toString();
  url.searchParams.set("id", next.key);
  const mode = m.smooth && m.voxels ? showing : params.get("view") || showing;
  url.searchParams.set("view", mode);
  if (!$("clipRow").hidden && $("clip").value) url.searchParams.set("clip", $("clip").value);
  location.assign(url);
}
$("previousModel").onclick = () => move(-1);
$("nextModel").onclick = () => move(1);
document.addEventListener("keydown", event => {
  if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey ||
      event.target.isContentEditable || event.target.closest("input, textarea, select, [role=slider]")) return;
  const k = event.key.toLowerCase();
  if (k === " " && (event.target.closest("button, a") || $("play").hidden)) return;
  const commands = {
    arrowleft: () => move(-1), arrowright: () => move(1),
    v: () => $("voxels").click(), s: () => $("smooth").click(),
    " ": () => $("play").click(), escape: () => $("back").click()
  };
  if (!Object.hasOwn(commands, k)) return;
  event.preventDefault();
  if (!event.repeat) commands[k]();
});

// The sprite loads beside the model and never holds it up; a page without sprite files simply has no panel.
let dos = null;
if (m.kind === "uw2") {
  import("./uw2.js").then(({setupDOS}) => setupDOS(m, panel => {
    dos = panel;
    $("spritePanel").hidden = $("spriteControls").hidden = !dos;
    $("portrait").replaceChildren();
    if (dos?.portrait) {
      dos.portrait.setAttribute("aria-label", m.name + " DOS portrait");
      $("portrait").append(dos.portrait);
    }
    $("separate").checked = false;
    $("viewPrev").hidden = $("viewNext").hidden = true;
    $("separate").onchange = () => {
      dos.separate = $("separate").checked;
      dos.view = dos.shown.view;
      $("viewPrev").hidden = $("viewNext").hidden = !dos.separate;
    };
    $("viewPrev").onclick = () => dos.turn(-1);
    $("viewNext").onclick = () => dos.turn(1);
  }));
}

// CR37 uses encounter sequences instead of camera directions. Match void_fx.gd:
// six DOS frames a second, 24 baked poses a second and two single-pose effects.
const effectDuration = m.voidSequence === 3 ? 4/.63 : 7/11;
let voidTime = 0;
function sampleVoid(delta) {
  voidTime += delta;
  if (voidTime < 0) voidTime += effect ? effectDuration : 4;
  const body = showing === "smooth" ? smooth : voxels?.group;
  if (!body) return;
  const phase = 3 * Math.PI * voidTime;
  if (effect) {
    const fraction = (voidTime % effectDuration) / effectDuration;
    if (showing === "smooth" && action) {
      action.time = fraction * action.getClip().duration;
      mixer.update(0);
    } else if (showing === "voxels") {
      const frame = Math.floor(fraction * voxels.data.clips.get("idle").length);
      if (voxels.frame !== frame) {
        voxels.frame = frame;
        voxels.show();
      }
    }
  } else if (m.voidSequence === 6) {
    const gain = .778 + .222*Math.cos(phase) - .033*Math.sin(phase)**2;
    body.traverse(o => { if (o.isMesh) o.material.color.setScalar(gain); });
    body.position.set(Math.max(0, -Math.cos(phase))**2 * 2/94,
                      -1 * Math.max(0, -Math.sin(phase))**2 * 2/94, 0);
  } else if (m.voidSequence === 7) {
    const lift = (1 - Math.cos(2 * phase)) / 94;
    body.position.set(-lift, 2*lift, 0);
    body.rotation.z = .019 * Math.sin(2 * phase);
  } else if (showing === "smooth" && action) {
    action.time = voidTime % (4 / 3);
    mixer.update(0);
  } else if (showing === "voxels") {
    const frame = Math.round(voidTime * 24) % 32;
    if (frame !== voxels.frame) {
      voxels.frame = frame;
      voxels.show();
    }
  }
}

function drawDOS() {
  const angle = Math.atan2(camera.position.x - controls.target.x, camera.position.z - controls.target.z);
  let phase = 0;
  if (showing === "smooth" && action) phase = action.time / (action.getClip().duration || 1);
  if (showing === "voxels" && voxels) {
    const count = voxels.data.clips.get(voxels.clip).length;
    phase = (voxels.frame + voxels.time / FRAME_SECONDS) / count;
  }
  if (m.voidSequence) {
    const length = {1:4, 2:3, 3:4, 4:4, 5:4, 6:4, 7:2}[m.voidSequence];
    phase = (voidTime * 6 % length) / length;
  }
  const label = dos.draw($("sprite"), angle, $("clip").value || "idle", phase);
  if ($("spriteView").textContent !== label) $("spriteView").textContent = label;
}

const colourAux = () => (m.colourings.length ? String(m.colourings[Number($("colour").value || 0)].aux) : "");
SpritePanel.load(m, colourAux()).then(async panel => {
  if (!panel) return;
  sprite = panel;
  sprite.setClip($("clip").value || "idle");
  $("spritePanel").hidden = false;
  $("spriteControls").hidden = sprite.still;
  if (coffer) {
    const other = openLid ? "OBJ08a" : "OBJ08b";
    const alternate = await SpritePanel.load({...m, sprite: {image: "sprites/uw2/items/" + other + ".png"}});
    const toggle = document.createElement("button");
    const refresh = () => {
      toggle.textContent = openLid ? "Close lid" : "Open lid";
      sprite = openLid === (m.id === "OBJ08b") ? panel : alternate;
    };
    toggle.onclick = () => { openLid = !openLid; refresh(); };
    refresh();
    document.querySelector(".controls").append(toggle);
  }
  if (fire?.lit) {
    const on = await SpritePanel.load({...m, sprite: {image: "sprites/uw2/items/" + fire.lit + ".png"}});
    const toggle = document.createElement("button");
    toggle.textContent = "Lit";
    toggle.setAttribute("aria-pressed", "false");
    toggle.onclick = () => {
      lit = !lit;
      toggle.setAttribute("aria-pressed", String(lit));
      sprite = lit ? on : panel;
      for (const flame of flames) flame.parent.visible = lit;
    };
    document.querySelector(".controls").append(toggle);
  }
  $("separate").addEventListener("change", () => {
    sprite.separate = $("separate").checked;
    sprite.view = sprite.shown.view;
    $("viewPrev").hidden = $("viewNext").hidden = !sprite.separate;
  });
  $("viewPrev").addEventListener("click", () => sprite.turn(-1));
  $("viewNext").addEventListener("click", () => sprite.turn(1));
}).catch(() => {});

try {
  await showMode(!m.voxels || (m.smooth && params.get("view") === "smooth") ? "smooth" : "voxels");
  if (clipNames.length) playClip($("clip").value);
} catch (e) {
  fail(`The model could not be loaded: ${e.message}`);
}

// The sprite at the model's size: screen pixels per port unit at the camera's distance, and the feet (the model's
// origin, y = 0) at the height the 3D view shows them.
const feet = new THREE.Vector3();
let drawnSheet;
function drawSprite() {
  const canvas = $("sprite");
  if (m.pack) {
    const w = canvas.width, h = canvas.height;
    const width = Math.round(canvas.clientWidth * renderer.getPixelRatio());
    const height = Math.round(canvas.clientHeight * renderer.getPixelRatio());
    if (w !== width || h !== height || drawnSheet !== sprite.sheet) {
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext("2d");
      ctx.imageSmoothingEnabled = false;
      const image = sprite.sheet;
      const px = Math.max(1, Math.floor(.8 * Math.min(width / image.width, height / image.height)));
      ctx.drawImage(image, Math.round((width-image.width*px)/2), Math.round((height-image.height*px)/2),
                    image.width*px, image.height*px);
      drawnSheet = image;
    }
    return;
  }
  const d = camera.position.distanceTo(controls.target);
  const pxPerUnit = view.clientHeight / (2 * d * Math.tan((camera.fov * Math.PI) / 360));
  feet.set(controls.target.x, 0, controls.target.z).project(camera);
  const angle = Math.atan2(camera.position.x - controls.target.x, camera.position.z - controls.target.z);
  sprite.draw(canvas, angle, pxPerUnit * canvas.clientHeight / view.clientHeight, (1 - feet.y) / 2);
  $("frontOnly").hidden = !sprite.shown.frontOnly || sprite.still || sprite.shown.index === null;
  $("noSprite").hidden = sprite.shown.index !== null;
  $("spriteView").textContent = sprite.viewName();
}

renderer.setAnimationLoop(() => {
  const dt = clock.getDelta();
  if (coffer) updateLid(dt);
  if (lit) flames.forEach((part, i) => {
    const pulse = (i % fire.count);
    part.scale.y = part.scale.x * (.91 + .20 * Math.sin(clock.elapsedTime * 6.28 / (.343 + pulse * .031)));
  });
  if (m.voidSequence) sampleVoid(playing ? dt : 0);
  else if (v2) seekPose(poseTime + (playing ? dt : 0));
  else if (playing) {
    if (mixer && showing === "smooth") mixer.update(dt);
    if (voxels && showing === "voxels") voxels.step(dt);
    if (sprite) sprite.step(dt);
  }
  if (v2 && m.id === "CR34") {
    const active = showing === "smooth" ? smooth : voxels?.group;
    if (active) active.visible = $("clip").value !== "idle";
  }
  controls.update();
  renderer.render(scene, camera);
  if (sprite) drawSprite();
  if (dos) drawDOS();
});
