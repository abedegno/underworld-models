"""Plays a PlayStation creature's animations on a humanoid that Meshy rigged, keeping its skeleton and skin weights.

Usage: python tools/ps1retarget.py rigged.glb creature.json out.glb PART=Bone ... [FPS]
creature.json comes from `tools/ps1.py dump`. PART is a part number (from 1) and Bone a node name; the map must name
the Hips. FPS is 8 unless given.

Each PlayStation part is rigid and its transform is absolute, so a part's turn away from the rest pose (frame 0 of the
combat idle) is a turn in world space. That turn is applied to the mapped bone's own rest orientation; bones with no
part keep their rest pose relative to their parent. The hips also follow the pelvis part's movement, scaled by the two
creatures' heights.

A bone mapped as PART=Bone* is free: it follows its part's whole movement, not only its turn. That is for a part that
changes hands, such as the outcast's sword, in its scabbard at the hip while standing and in the right hand to attack.
The part's motion is carried into the mesh by the similarity that best fits the rest parts onto their bones, then
nudged by how far the mapped bones near it have drifted from where the PlayStation puts them (the bodies' proportions
differ), so a sword in the PlayStation hand stays in the mesh's hand.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from uwmodels import gltf, ps1  # noqa: E402

C = np.diag([1.0, -1.0, -1.0])            # PlayStation axes (y down, facing -z) to glTF's (y up, facing +z)


def q2m(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def mat(R, t, s=np.ones(3)):
    M = np.eye(4)
    M[:3, :3] = R * s[None]
    M[:3, 3] = t
    return M


def pose(frame):
    """A dumped frame as {part (from 0): (rotation, translation)}."""
    return {e[0] - 1: (ps1.rotation(*e[1:4]), np.array(e[4:7], float)) for e in frame}


class Rig:
    """The rigged model's nodes in their rest pose."""

    def __init__(self, j):
        self.j = j
        self.names = [nd.get("name") for nd in j["nodes"]]
        self.parent = {c: i for i, nd in enumerate(j["nodes"]) for c in nd.get("children", [])}
        self.lrot = [q2m(nd.get("rotation", [0, 0, 0, 1])) for nd in j["nodes"]]
        self.ltr = [np.array(nd.get("translation", [0, 0, 0]), float) for nd in j["nodes"]]
        self.lsc = [np.array(nd.get("scale", [1, 1, 1]), float) for nd in j["nodes"]]
        self.order = []                           # parents before children
        for r in j["scenes"][0]["nodes"]:
            self._visit(r)

    def _visit(self, i):
        self.order.append(i)
        for c in self.j["nodes"][i].get("children", []):
            self._visit(c)

    def world_rot(self, i, local):
        R = local[i]
        while i in self.parent:
            i = self.parent[i]
            R = local[i] @ R
        return R

    def world_scale(self, i):
        s = np.ones(3)
        while i in self.parent:
            i = self.parent[i]
            s = s * self.lsc[i]
        return s

    def parent_rot(self, i, local):
        return self.world_rot(self.parent[i], local) if i in self.parent else np.eye(3)

    def fk(self, lr, lt):
        W = {}
        for i in self.order:
            W[i] = (W[self.parent[i]] if i in self.parent else np.eye(4)) @ mat(lr[i], lt[i], self.lsc[i])
        return W


class Retarget:
    def __init__(self, rig: Rig, ps, mapping: dict, free: set):
        self.rig, self.ps, self.free = rig, ps, free
        self.bone = {p: rig.names.index(b) for p, b in mapping.items()}
        self.hips = rig.names.index("Hips")
        self.rest = rest = pose(ps["anims"]["combat idle"][0])
        pts = np.concatenate([self.verts(p) @ rest[p][0].T + rest[p][1] for p in rest])
        j = rig.j
        pos = j["accessors"][j["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
        self.k = (pos["max"][1] - pos["min"][1]) / (pts[:, 1].max() - pts[:, 1].min())   # PS1 units to mesh units
        self.pelvis = next(p for p, b in mapping.items() if b == "Hips")
        self.c0 = self.verts(self.pelvis).mean(0)
        W0 = rig.fk(rig.lrot, rig.ltr)
        # the similarity x_mesh = s C x_ps1 + o that best fits the rest centres of the mapped parts onto their bones
        self.fixed = [p for p in self.bone if p not in free and p in rest]
        X = np.array([C @ self.centre(p, *rest[p]) for p in self.fixed])
        Y = np.array([W0[self.bone[p]][:3, 3] for p in self.fixed])
        Xm, Ym = X.mean(0), Y.mean(0)
        self.s = ((X - Xm) * (Y - Ym)).sum() / ((X - Xm) ** 2).sum()
        self.o = Ym - self.s * Xm
        # each bone's pivot as a point of its part, in the part's own frame
        self.piv = {p: rest[p][0].T @ (self.from_mesh(W0[self.bone[p]][:3, 3]) - rest[p][1])
                    for p in self.bone if p in rest}

    def verts(self, p):
        return np.array(self.ps["parts"][p]["verts"], float)

    def centre(self, p, R, t):
        return R @ self.verts(p).mean(0) + t

    def to_mesh(self, x):
        return self.s * (C @ x) + self.o

    def from_mesh(self, y):
        return C.T @ ((y - self.o) / self.s)

    def frame_pose(self, fr):
        """The new local rotations of every node, the hips' new local translation, and every local translation."""
        rig, rest = self.rig, self.rest
        lr = list(rig.lrot)
        for i in rig.order:
            p = next((p for p, b in self.bone.items() if b == i), None)
            if p is None or p not in fr or p in self.free:
                continue
            D = C @ (fr[p][0] @ rest[p][0].T) @ C.T
            want = D @ rig.world_rot(i, rig.lrot)            # the bone's rest orientation, turned as the part turned
            lr[i] = rig.parent_rot(i, lr).T @ want
        M0, t0 = rest[self.pelvis]
        Mf, tf = fr[self.pelvis]
        move = C @ ((Mf @ self.c0 + tf) - (M0 @ self.c0 + t0)) * self.k
        tr = rig.ltr[self.hips] + rig.parent_rot(self.hips, lr).T @ move / rig.world_scale(self.hips)
        lt = list(rig.ltr)
        lt[self.hips] = tr
        if not self.free:
            return lr, tr, lt
        W = rig.fk(lr, lt)
        for p in self.free:
            if p not in fr:
                continue
            i = self.bone[p]
            R, t = fr[p]
            # the mapped bones' drift from where the PS1 puts their pivots, weighted towards the parts nearest this one
            here = R @ self.piv[p] + t
            wsum, drift = 0.0, np.zeros(3)
            for q in self.fixed:
                if q not in fr:
                    continue
                Rq, tq = fr[q]
                w = (np.linalg.norm(self.centre(q, Rq, tq) - here) + 1.0) ** -4
                drift += w * (W[self.bone[q]][:3, 3] - self.to_mesh(Rq @ self.piv[q] + tq))
                wsum += w
            want_t = self.to_mesh(here) + drift / wsum
            want_R = C @ (R @ rest[p][0].T) @ C.T @ rig.world_rot(i, rig.lrot)
            Pw = W[rig.parent[i]] if i in rig.parent else np.eye(4)
            Pr = Pw[:3, :3] / np.linalg.norm(Pw[:3, :3], axis=0)[None]
            lr[i] = Pr.T @ want_R
            lt[i] = np.linalg.solve(Pw, np.append(want_t, 1))[:3]
        return lr, tr, lt


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    src, psj, dst, args = argv[0], argv[1], argv[2], list(argv[3:])
    fps = float(args.pop()) if args and "=" not in args[-1] else 8.0
    pairs = [a.split("=") for a in args]
    mapping = {int(k) - 1: v.rstrip("*") for k, v in pairs}
    free = {int(k) - 1 for k, v in pairs if v.endswith("*")}
    g = gltf.read(src)
    rig = Rig(g.json)
    ps = json.loads(Path(psj).read_text())
    rt = Retarget(rig, ps, mapping, free)
    out = gltf.Appender(g)
    clips = ps1.port_clips(ps["anims"])
    out.json["animations"] = []
    for name, frames in clips.items():
        if len(frames) == 1:
            frames = frames * 2
        poses = [rt.frame_pose(pose(f)) for f in frames]
        times = out.accessor(np.arange(len(frames))[:, None] / fps, "SCALAR", minmax=True)
        samplers, channels = [], []

        def channel(node, path, values, typ):
            samplers.append({"input": times, "output": out.accessor(np.array(values), typ), "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": node, "path": path}})
        for i in sorted(rt.bone.values()):
            channel(i, "rotation", [ps1.quaternion(lr[i]) for lr, _, _ in poses], "VEC4")
        for p in free:
            channel(rt.bone[p], "translation", [lt[rt.bone[p]] for _, _, lt in poses], "VEC3")
        channel(rt.hips, "translation", [tr for _, tr, _ in poses], "VEC3")
        out.json["animations"].append({"name": name, "channels": channels, "samplers": samplers})
    gltf.write(out.glb(), dst)
    print("PS1 to mesh scale", round(rt.k, 5), "clips", {c: len(f) for c, f in clips.items()})


if __name__ == "__main__":
    main(sys.argv[1:])
