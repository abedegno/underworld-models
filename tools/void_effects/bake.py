"""Run with PYTHONPATH=tools after capture.gd in a Godot project beside void_fx.gd.
Pass the directory containing spiral.json and lightning.json as the argument.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation
from uwmodels import gltf, uwvx

# Four turns per three wobble cycles keep the loop seamless at .63 turns/s.
def rotation(t):
    return Rotation.from_euler("YXZ", [.25*np.cos(3*t), .18*np.sin(3*t), -4*t])


def geometry(strips):
    points, colors, faces = [], [], []
    offset = 0
    for vertices, rgba in strips:
        n = len(vertices)
        assert n % 7 == 0
        points.extend(vertices)
        colors.extend(rgba * (n // 7))
        for j in range(8, n):
            if j % 7:
                faces.extend(offset + j + k for k in (-8,-1,0,-8,0,-7))
        offset += n
    colors = np.array(colors)
    # Godot stores sRGB ribbon colours, glTF vertex colours are linear.
    colors[:, :3] = ((colors[:, :3] + .055) / 1.055)**2.4
    return points, colors, faces


def smooth(poses, spiral, dst):
    blob = bytearray()
    views, accessors, nodes, meshes, samplers, channels = [], [], [], [], [], []

    def put(values, kind, index=False):
        data = np.asarray(values, dtype='<u4' if index else '<f4')
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=data.nbytes))
        blob.extend(data.tobytes())
        acc = dict(bufferView=len(views)-1, componentType=5125 if index else 5126,
                   type=kind, count=len(data))
        if not index:
            acc.update(min=np.atleast_1d(data.min(0)).tolist(), max=np.atleast_1d(data.max(0)).tolist())
        accessors.append(acc)
        return len(accessors)-1

    times = put(np.linspace(0, 4/.63, 145) if spiral else np.arange(8)/11, 'SCALAR')
    for i, pose in enumerate(poses):
        vertices, rgba, indices = geometry(pose)
        attrs = dict(POSITION=put(vertices, 'VEC3'), COLOR_0=put(rgba, 'VEC4'))
        meshes.append(dict(primitives=[dict(attributes=attrs, material=0, indices=put(indices, 'SCALAR', True))]))
        nodes.append(dict(mesh=i, name=f"Ribbon{i}", scale=[float(i == 0)]*3))
        if spiral:
            output = put([rotation(t).as_quat() for t in np.linspace(0, 2*np.pi, 145)], 'VEC4')
        else:
            output = put([[float(j % 7 == i)]*3 for j in range(8)], 'VEC3')
        samplers.append(dict(input=times, output=output, interpolation='LINEAR' if spiral else 'STEP'))
        channels.append(dict(sampler=i, target=dict(node=i, path='rotation' if spiral else 'scale')))
    mat = dict(extensions=dict(KHR_materials_unlit={}), doubleSided=True, alphaMode="BLEND")
    doc = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))],
               nodes=nodes, meshes=meshes, buffers=[{}], bufferViews=views, accessors=accessors,
               extensionsUsed=["KHR_materials_unlit"], materials=[mat],
               animations=[dict(name="idle", samplers=samplers, channels=channels)])
    gltf.write(gltf.Glb(doc, blob), dst/'0-smooth.glb')


def voxelize(pose, transform, palette):
    # Sample each strip across its core and both edges. Bright cores win overlaps.
    cells = {}
    for vertices, rgba in pose:
        grid = np.array(vertices).reshape(-1, 7, 3)
        for k in (1,5,2,4,3):
            color = [round(c*255) for c in rgba[k][:3]]
            if color not in palette:
                palette.append(color)
            path = transform.apply(grid[:, k]) * 60 + 128
            for a,b in zip(path,path[1:]):
                count = int(np.linalg.norm(b-a)*2)+1
                for point in np.linspace(a,b,count,endpoint=False).astype(int):
                    cells[tuple(point)] = palette.index(color)
    data = np.array([(*point, slot) for point, slot in cells.items()])
    assert data.min() >= 0 and data.max() < 256
    return data.astype('u1')


def bake(folder, name):
    poses = json.loads((folder/(name+'.json')).read_text())
    spiral = name == 'spiral'
    assert [len(pose) for pose in poses] == ([1] if spiral else [17]*7)
    dst = Path('port/uw2/CR37') / name
    dst.mkdir(exist_ok=True)
    smooth(poses, spiral, dst)
    palette = [[0,0,0]]
    frames = ([voxelize(poses[0], rotation(t), palette) for t in np.arange(144)*np.pi/72]
              if spiral else [voxelize(pose, Rotation.identity(), palette) for pose in poses])
    model = uwvx.Model(1/60, (-128,)*3, {'idle': frames})
    (dst/'motion.vox').write_bytes(uwvx.tobytes(model))
    (dst/'model-palettes.json').write_text(json.dumps([palette])+'\n')


if __name__ == "__main__":
    for subject in ('spiral', 'lightning'):
        bake(Path(sys.argv[1]), subject)
