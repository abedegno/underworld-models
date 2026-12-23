# CR32 townspeople and pit fighter

Run `python tools/uw2_fighter_palette.py /path/to/UW2` from the repository root. The installer reads your DOS palette, copies each animated GLB and unpacks the voxel clips. Set Godot’s `modelpath` to the absolute path of `port` and `enhancements.crittermodels` to `model` or `voxel`. The game build must support these CR32 bindings. The gallery works independently.

The twelve named characters and the pit fighter use item 112 and palette 0. Match the identity and level as well. Fissif’s level 1 record is off the map.

| Character | Identity | Level | Object |
| --- | ---: | ---: | ---: |
| Patterson | 140 | 1 | 232 |
| Charles | 131 | 1 | 228 |
| Feridwyn | 143 | 1 | 246 |
| Fissif | 128 | 3 | 226 |
| Marcus | 7 | 12 | 253 |
| Felix | 8 | 12 | 252 |
| Bishop | 6 | 16 | 255 |
| Ogri | 43 | 17 | 244 |
| Chirl | 52 | 17 | 249 |
| Aron | 56 | 17 | 241 |
| Bishay | 57 | 17 | 242 |
| Krilner | 100 | 57 | 251 |
| Pit fighter | 102 | 57 | 245 |
| Pit fighter | 106 | 57 | 230 |
| Pit fighter | 0 | 69 | 224 |

Use the shared `ochre` folder only for these three fighter records. Match the object index too. Other bodies use the same identities. The gallery reads the fighter’s portrait from slot 48 in the player’s DATA/GHED.GR. Reselect the UW2 folder if the browser previously saved only CHARHEAD.GR.

The three melee slots share the DOS overhand punch. The secondary action uses guard. Feridwyn uses an olive cloth adjustment for the in-game voxel palette.

For the characters on levels 12, 16, 17, 26, 57 and 69, the installer maps palette index 11 to 237 to keep dark trousers from showing orange pixels in the compatibility renderer.

## Mokpo

| Form | Identity | Level | Object | Item | Palette | CHARHEAD slot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Waking | 72 | 26 | 252 | 114 | 1 | 71 |
| Ethereal | 80 | 69 | 254 | 91 | 2 | 79 |

Both forms use the same rig and motion. The game renderer supplies the Ethereal outline and eye lights. The standalone gallery shows the base materials. Stars belong to the Void background.
