"""Skins a model to a PlayStation creature's rigid parts and turns its animation frames into the port's clips.

Usage: python tools/ps1skin.py mesh.glb creature.json out.glb LENGTH [FPS]
creature.json comes from `tools/ps1.py dump` (or is made by hand, as the slug's was, with a "walk" slot of its own).
LENGTH is the longest side of the model's bounding box in metres. FPS is 8 unless given.
FEET=front,front,hind,hind in the environment names the foot parts (from 1) of a four-legged creature: the body is
then stretched piecewise along its length so the PlayStation's front and hind feet land on the model's.
BOXSKIP=parts in the environment leaves parts out of the bounding box used for the stretch, such as a held weapon that
points another way in the model.

- The model gets one joint per part. The rest pose is frame 0 of the combat idle.
- The PlayStation creature is turned into the model's axes (a half turn about x), then stretched per axis so the two
  bounding boxes match. Each vertex is weighted to its nearest parts.
- Each part keeps the PlayStation rotation of every frame, and its centre follows the PlayStation centre through the
  same stretch, so every part stays rigid even though the two bodies have different proportions.
- The model is scaled so its longest side is LENGTH, with its feet at y = 0, centred on x and z.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from uwmodels import gltf, ps1  # noqa: E402

C = np.diag([1.0, -1.0, -1.0])            # PlayStation axes to the model's: a half turn about x


def samples(part, k=400):
    """A part's vertices and k random points on its triangles."""
    v = np.array(part["verts"], float)
    t = np.array(part["tris"], int)
    if len(t) == 0:
        return v
    rng = np.random.default_rng(1)
    r = rng.random((k, 2))
    r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]
    tri = t[rng.integers(0, len(t), k)]
    a = v[tri[:, 0]]
    return np.concatenate([v, a + r[:, :1] * (v[tri[:, 1]] - a) + r[:, 1:] * (v[tri[:, 2]] - a)])


def pose(frame):
    """A dumped frame as {part (from 0): (rotation, translation)}."""
    return {part - 1: (ps1.rotation(rx, ry, rz), np.array([tx, ty, tz], float))
            for part, rx, ry, rz, tx, ty, tz in frame}


class Stretch:
    """Maps PlayStation points onto the model: per axis by the bounding boxes, and piecewise along the body's length
    when the feet are given."""

    def __init__(self, posed, used, V, lo, hi, feet=(), skip=()):
        allp = np.concatenate([posed[p] for p in used if p not in skip]) @ C.T
        self.plo, phi = allp.min(0), allp.max(0)
        self.lo = lo
        self.S = (hi - lo) / (phi - self.plo)
        self.zk, self.mk = [self.plo[2], phi[2]], [lo[2], hi[2]]
        if feet:
            pz = [float((posed[p] @ C.T)[:, 2].mean()) for p in feet]
            # the model's feet: the lowest tenth of its height, split into the body's two ends at the gap between them
            low = V[V[:, 1] < lo[1] + 0.1 * (hi[1] - lo[1])]
            zs = np.sort(low[:, 2])
            cut = zs[np.argmax(np.diff(zs))] if len(zs) > 1 else zs.mean()
            mf, mh = low[low[:, 2] > cut, 2].mean(), low[low[:, 2] <= cut, 2].mean()
            pf, ph = (pz[0] + pz[1]) / 2, (pz[2] + pz[3]) / 2
            self.zk = [self.plo[2]] + sorted([pf, ph]) + [phi[2]]
            self.mk = [lo[2]] + ([mh, mf] if ph < pf else [mf, mh]) + [hi[2]]
            print("feet along the body: PS1", np.round([ph, pf], 1).tolist(), "mesh", np.round([mh, mf], 3).tolist())

    def __call__(self, x):
        q = np.asarray(x, float) @ C.T
        r = (q - self.plo) * self.S + self.lo
        r[..., 2] = np.interp(q[..., 2], self.zk, self.mk)
        return r


def weights(V, posed, rest, stretch, n_parts, length):
    """Each vertex's four nearest parts, and weights falling off with distance beyond the nearest."""
    dist = np.stack([cKDTree(stretch(posed[p])).query(V)[0] if p in rest else np.full(len(V), np.inf)
                     for p in range(n_parts)], 1)
    sig = 0.015 * length
    order = np.argsort(dist, 1)[:, :4]
    dn = np.take_along_axis(dist, order, 1)
    w = np.exp(-(dn - dn[:, :1]) / sig)
    w[dn - dn[:, :1] > 4 * sig] = 0
    w /= w.sum(1, keepdims=True)
    if order.shape[1] < 4:   # fewer than four parts (the slug has one): pad to the four glTF wants
        pad = 4 - order.shape[1]
        order = np.pad(order, ((0, 0), (0, pad)))
        w = np.pad(w, ((0, 0), (0, pad)))
    return order, w


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    src, psj, dst, length = argv[0], argv[1], argv[2], float(argv[3])
    fps = float(argv[4]) if len(argv) > 4 else 8.0
    g = gltf.read(src)
    j = g.json
    prim = j["meshes"][0]["primitives"][0]
    V = gltf.accessor(g, prim["attributes"]["POSITION"]).astype(float)

    lo, hi = V.min(0), V.max(0)                      # the model's final place
    V = (V - [(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2]) * (length / (hi - lo).max())
    lo, hi = V.min(0), V.max(0)

    ps = json.loads(Path(psj).read_text())
    n_parts = len(ps["parts"])
    local = [samples(p) for p in ps["parts"]]
    rest = pose(ps["anims"]["combat idle"][0])
    # Parts the rest frame leaves out (the goblin's thrown stone, seen only in its ranged attack) get a joint, no skin.
    posed = [local[p] @ rest[p][0].T + rest[p][1] if p in rest else np.zeros((0, 3)) for p in range(n_parts)]
    feet = [int(x) - 1 for x in os.environ.get("FEET", "").split(",") if x]
    skip = {int(x) - 1 for x in os.environ.get("BOXSKIP", "").split(",") if x}
    stretch = Stretch(posed, sorted(rest), V, lo, hi, feet, skip)
    order, w = weights(V, posed, rest, stretch, n_parts, length)
    print("vertices per main part", np.bincount(order[:, 0], minlength=n_parts).tolist())

    centre0 = [posed[p].mean(0) if p in rest else np.zeros(3) for p in range(n_parts)]

    def joint(p, fr):
        """The joint's world transform for one frame; a part the frame leaves out keeps its rest place."""
        if p not in fr or p not in rest:
            return [0, 0, 0], [0, 0, 0, 1]
        M0, t0 = rest[p]
        Mf, tf = fr[p]
        Rp = Mf @ M0.T                               # the part's turn from the rest pose
        R = C @ Rp @ C.T
        cf = Rp @ (centre0[p] - t0) + tf
        return (stretch(cf) - R @ stretch(centre0[p])).tolist(), ps1.quaternion(R)

    out = gltf.Appender(g)
    prim["attributes"]["POSITION"] = out.accessor(V.astype(np.float32), "VEC3", minmax=True)
    prim["attributes"]["JOINTS_0"] = out.accessor(order, "VEC4", ctype=5121)
    prim["attributes"]["WEIGHTS_0"] = out.accessor(w, "VEC4")

    mesh_node, base = 0, len(j["nodes"])
    j["nodes"] += [{"name": "part%02d" % (p + 1)} for p in range(n_parts)]
    j["nodes"].append({"name": "Armature", "children": list(range(base, base + n_parts))})
    j["nodes"][mesh_node]["skin"] = 0
    j["skins"] = [{"joints": list(range(base, base + n_parts)), "skeleton": base + n_parts}]
    j["scenes"][0]["nodes"] = [mesh_node, base + n_parts]

    clips = ps1.port_clips(ps["anims"])
    j["animations"] = []
    for name, frames in clips.items():
        if len(frames) == 1:
            frames = frames * 2
        times = out.accessor(np.arange(len(frames), dtype=np.float32)[:, None] / fps, "SCALAR", minmax=True)
        channels, samplers = [], []
        poses = [pose(f) for f in frames]
        for p in range(n_parts):
            tr, qu = zip(*[joint(p, fr) for fr in poses])
            for path, data, typ in (("translation", tr, "VEC3"), ("rotation", qu, "VEC4")):
                samplers.append({"input": times, "output": out.accessor(np.array(data, np.float32), typ),
                                 "interpolation": "LINEAR"})
                channels.append({"sampler": len(samplers) - 1, "target": {"node": base + p, "path": path}})
        j["animations"].append({"name": name, "channels": channels, "samplers": samplers})
    gltf.write(out.glb(), dst)
    print("stretch PS1 to mesh", stretch.S.round(5).tolist(), "size", (hi - lo).round(3).tolist(),
          "clips", {k: len(v) for k, v in clips.items()})


if __name__ == "__main__":
    main(sys.argv[1:])
