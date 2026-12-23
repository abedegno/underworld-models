# CR16 ghosts in Underworld II

Run `python tools/uw2_fighter_palette.py /path/to/UW2` from the repository root. Set the model path in a compatible Godot build to the absolute path of the `port` directory. Each NPC folder includes a model palette. The installer extracts the animated GLB and voxel motion and builds the colour lookup table locally.

| Character | Folder | Godot level | Object | Item | DOS palette | CHARHEAD slot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Molloy | 24 | 50 | 253 | 85 | 0 | 23 |
| Helena | 25 | 50 | 251 | 98 | 1 | 24 |
| Trystero | 26 | 50 | 255 | 85 | 0 | 25 |
| Reef | 28 | 50 | 254 | 98 | 1 | 27 |
| Silanus | 34 | 51 | 238 | 85 | 0 | 33 |
| Beatrice | 73 | 26 | 251 | 98 | 1 | 72 |

The gallery and compatible game renderer apply the spectral colour at display time. The solid GLBs use high-quality JPEG textures for distribution and retain the three dissolve shapes. The stab and secondary slots repeat idle. The swipe uses the DOS front-left attack. Amber eye lights occupy voxel palette slot 31. Game integration requires the CR16 NPC bindings and ghost compositor, which live in the engine project.
