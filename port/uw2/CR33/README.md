# CR33 • Underworld II

From the repository root, run `python tools/uw2_fighter_palette.py /path/to/UW2` to install the animated GLBs, unpack the voxel clips and generate local colour tables. Point the compatible Godot build at the absolute path of the `port` directory.

| Character | Identity folder | Level | Object | Item | DOS palette | CHARHEAD slot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nell | 138 | 1 | 216 | 113 | 0 | 137 |
| Nanna | 137 | 1 | 245 | 126 | 1 | 136 |
| Kintara | 42 | 17 | 254 | 113 | 0 | 41 |
| Mystell | 44 | 17 | 251 | 113 | 0 | 43 |
| Mystell (Ethereal) | 82 | 68 | 250 | 113 | 0 | 81 |

Match body 27 decimal and the placement above. Kintara and Mystell share an item and palette on level 17. Each of the eight sequences uses six DOS frames. The four attack slots share the left-handed overhand strike.

Mystell's two forms share their rig and motion. The gallery displays the base materials. The Godot shader adds the Ethereal outline and eye lights using the second UV set on the smooth model and colour slot 3 on the voxel model.
