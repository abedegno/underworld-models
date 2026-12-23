# CR26 · Underworld II

Run `python tools/uw2_fighter_palette.py /path/to/UW2` from the repository root. Set the compatible Godot build's model path to the absolute path of the `port` directory. Each folder contains a model palette. The installer adds the animated GLB, voxel motion and colour lookup table locally.

| Character | Folder | Level | Object | Item | DOS palette | CHARHEAD slot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Praecor Loth | 32 | 52 | 250 | 93 | 2 | 31 |
| Prinx | 81 | 65 | 242 | 117 | 1 | 80 |
| Elster | 88 | 41 | 252 | 117 | 1 | 87 |
| Zoranthus | 96 | 58 | 227 | 117 | 1 | 95 |
| Zogith | 97 | 57 | 229 | 117 | 1 | 96 |
| Merzan | 105 | 17 | 226 | 117 | 1 | 104 |
| Nystul | 130 | 1 | 254 | 117 | 1 | 129 |
| Nelson | 139 | 1 | 236 | 115 | 0 | 138 |

Praecor Loth uses solid source geometry. The gallery applies the spectral tint and transparency at display time. In Godot he needs the CR26 identity binding and ghost compositor in the engine. His green spell uses palette index 254 during casting.
