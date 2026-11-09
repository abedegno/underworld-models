# The PlayStation creature models and animations

The creatures' animations in this repo come from the PlayStation version of Ultima Underworld (Victor, 1997, Japan only; translated into English by Gertius's fan patch). That version draws its creatures as jointed, textured 3D models instead of sprites. This page describes its model and animation format in full, and then how this project used it.

Everything here was measured on the English disc's `DATA/AVATAR.` and read from the program, `SLPS_007.42`. The tools at the end of this page read the disc from your own copy. The repo holds none of the disc's files, only the creatures converted to glTF in `ps1/uw1/`.

## The disc

Track 1 is MODE2/2352, so each sector's 2048 bytes of data start at byte 24 of the sector. Apart from `SLPS_007.42`, `SYSTEM.CNF` and the `.STR` movies, every file is packed into `DATA/AVATAR.` (11,632,640 bytes).

The program is a standard PS-X EXE. It loads at `0x80010000` from file offset `0x800`, and `gp` is `0x800c9260`. The addresses below are memory addresses.

## AVATAR.

`AVATAR.` starts with a table of u32 offsets in increasing order: 231 entries, then zero. The program reads the table into `0x801d54ec` and loads entries by number through `0x8003ef7c` (load entry n to an address), `0x8003ef64` (the offset of entry n) and `0x8003efc8` (load part of an entry). The block index in the PSX Underworld folder of UWReverseEngineering does not match this table near the creatures, so use the table.

| Entries | Contents |
|---|---|
| `0x19` | The static object model bank (12 models) |
| `0x3e` to `0x46` | Nine creature sets, one per level: entry `0x3e + n` is level n+1, and `0x46` is level 9, the Ethereal Void |
| `0x47` to `0x58` | Creature textures, two per level: entries `0x47 + 2n` and `0x48 + 2n` for level n+1 |
| `0x59` | One more creature texture, loaded only on level 7 |

`0x80029f50` loads creature set n, called with the current level number minus 1. The level number is the s16 at offset 6 of the level structure that `0x800c9f28` points to (`0x80055570` and `0x8007760c` do the subtraction). This was checked against the DOS levels: on each of the 9 levels in UW1's `LEV.ARK`, every creature placed in the level has a record in that level's set, and no other set covers all of any level's creatures.

## The creature set

    u32 ncreatures
    u32 nanims
    u32 offset[ncreatures + nanims]   relative to the set's start

The first `ncreatures` offsets point to part packs, one per creature body, and the rest to animations. The table ends exactly where the first pack starts. `0x80029f50` turns each offset into a pointer and keeps the pack table at `gp+0x920` and the animation table at `gp+0x930`.

## The creature table

The program holds a table for each level at `0x800ab890 + level * 0x380`: 64 records of 14 bytes, one for each creature type `0x40` to `0x7f` (record i is object id `0x40 + i`). The set loader keeps the current level's table at `gp+0x998`.

| Bytes | Field |
|---|---|
| 0 | Texture u offset, added to every texture u of the model |
| 1 | Texture v offset, added to every texture v of the model |
| 2-3 | Palette offset, added to every polygon's palette field (64 is the next palette row) |
| 4-5 | s16 index of the pack in this level's set, or -1 when the creature is not on the level |
| 6-13 | Index of the animation for slots 0 to 7 in this level's set, or 255 for none |

The offsets let one model serve several creatures with different skins, as the DOS game does with one sprite and several palettes. On level 1, for example, the two giant rats (`0x43` and `0x48`) share pack 3, and `0x48` has a v offset of 16. The flesh slug and acid slug share a pack, and so do the cave bat and vampire bat. The model drawer `0x8002a68c` applies the offsets, reading the record through `gp+0xb2c`.

### Animation slots

`0x8002c46c` picks a slot from the creature's animation state. On levels 1 to 8:

| State | Slot |
|---|---|
| 0, combat idle, and any state not listed | 0 |
| 1, bash | 1 |
| 2, slash, and 13, magic attack | 2 |
| 3, stab | 3 |
| 5, ranged attack | 4 |
| 32, idle | 5, or slot 0 held on frame 0 if the creature has no slot 5 |
| 12, death | 7 |

The state numbers are those of UnderworldGodot's `npcai.cs`. Walking, backing off and the other movement states all use slot 0, which is always a 7-frame cycle. Slot 6 is never chosen and is always 255.

On level 9 the state also changes the record, which is how the Void's shape-changing creatures switch bodies. Unless the record is `0x3c` (object `0x7c`), state 38 moves to the record 15 below, state 33 to the record 10 below, and state 44 to the record 5 above. All of them then use slot 0.

### Frames

The frame number is the top 4 bits of the u16 at offset `0xc` of the PlayStation's own object record, and the state is the low 6 bits of byte `0x17`. These are the PlayStation's offsets, not DOS's. There is no timing in the data: the AI moves the frame on by one at each update, as DOS does. For example, ranged and magic attacks fire on frame 4 and then go back to combat idle at frame 0 (`0x8002d118` onwards). Outside level 9, slots 1 to 4 have 5 frames, slot 0 always has 7, and death usually has 3.

## The part pack

    u32 nparts
    u32 offset[nparts + 1]   relative to the pack's start; the last marks the end

A creature is a set of rigid parts, and each offset points to one part's model. The rat has 16 parts: its body, two haunches, four three-toed feet, five leg segments, three tail segments and a mouth.

Each model is followed by 4 bytes that nothing reads. They hold bytes left over by the tool that built the files, often a colour with a GPU code such as `0x3c5e5e5e`. All 1,824 models in the nine sets have exactly these 4 bytes, and the last offset of each of the 134 packs is the pack's end.

## The model

    u32 nverts               at most 256 (the drawer stops if there are more)
    nverts x { s16 x, y, z, pad (0) }
    u32 nprims
    nprims x primitive

The axes are the PlayStation's: y points down, and a creature's head faces towards -z.

Primitives are PlayStation GPU packets with the screen coordinates replaced by vertex indices. Byte 3 of the first word is the GPU code: bit 1 of it is semi-transparency and bit 0 is raw texture. The colours are baked-in lighting per vertex (0x80 is 1.0). A quad's vertices are in the order 0, 1, 2, 3, and it splits into the triangles (0, 1, 2) and (1, 3, 2).

| Code | Kind | Bytes | Layout (byte offsets) |
|---|---|---|---|
| 0x3C | Textured shaded quad | 36 | c0+code 0, idx[4] 4, c1 12, c2 16, c3 20, uv0+clut 24, uv1+tpage 28, uv2 32, uv3 34 |
| 0x34 | Textured shaded triangle | 28 | c0+code 0, idx[3] 4, uv2 10, c1 12, c2 16, uv0+clut 20, uv1+tpage 24 |
| 0x2C | Textured quad | 24 | c0+code 0, idx[4] 4, uv0+clut 12, uv1+tpage 16, uv2 20, uv3 22 |
| 0x24 | Textured triangle | 20 | c0+code 0, idx[3] 4, uv2 10, uv0+clut 12, uv1+tpage 16 |
| 0x38 | Shaded quad | 24 | c0+code 0, idx[4] 4, c1 12, c2 16, c3 20 |
| 0x30 | Shaded triangle | 20 | c0+code 0, idx[3] 4, pad 10, c1 12, c2 16 |
| 0x28 | Flat quad | 12 | c0+code 0, idx[4] 4 |
| 0x20 | Flat triangle | 12 | c0+code 0, idx[3] 4, pad 10 |

Each code also comes with bit 1 set (0x22 to 0x3E), the semi-transparent form, with the same layout. The drawer's jump table at `0x80010514` handles exactly these 16 even codes and skips any other, so the list is complete.

`tpage` and `clut` are the standard GPU fields. The texture page is at x = (tpage & 15) * 64 and y = (tpage >> 4 & 1) * 256, with the colour depth in bits 7 and 8. The palette is at x = (clut & 63) * 16, y = clut >> 6.

## Textures

For level n+1, `0x80029f50` loads two TIMs (standard PlayStation images), entries `0x47 + 2n` and `0x48 + 2n`. Level 7 also loads `0x59`.

| Image | Place in video memory | Palette row |
|---|---|---|
| First (`0x47 + 2n`) | (512, 256), 256 by 128 pixels, 8-bit | 500 |
| Second (`0x48 + 2n`) | (512, 384), 256 by 128 pixels, 8-bit | 501 |
| Level 7's extra (`0x59`) | (896, 480), 256 by 32 pixels, 8-bit | 502 |

On levels 1 and 9 the two entries are the same image, both at (512, 256). A polygon's page and v pick its image: on page y 256, a v below 128 is in the first image and a v of 128 or more in the second. Its palette is its own clut field plus the creature record's offset. On level 7 only packs 17 and 18 use the extra image.

## Animations

    u16 2                     the kind; always 2
    u16 n                     the number of frames plus one
    u32 offset[n]             relative to the animation's start; the last marks the end
    per frame:
        u32 nentries
        nentries x { u32 part (1-based in the pack), s16 rx, ry, rz (4096 is a full turn), s16 tx, ty, tz }

The drawer draws only frame numbers below n - 1, and the last offset is the end of the last frame in all 496 animations. The frame offsets are 4-byte aligned; the drawer masks off their low 2 bits, which are always 0. A frame can list fewer parts than the pack has.

Each part's transform is absolute, not relative to a parent part, so there is no skeleton: vertex' = M vertex + t, with M = Rx Ry Rz. The order comes from the library routine at `0x80093e7c` (the standard `RotMatrix`), which builds M from a sine and cosine table at `0x800c3304`:

    M = [[cy cz,                 -cy sz,                  sy    ],
         [cx sz + sx sy cz,       cx cz - sx sy sz,      -sx cy ],
         [sx sz - cx sy cz,       sx cz + cx sy sz,       cx cy ]]

The creature's own turn and place in the world are then applied on top.

## Other 3D models

Only three places call the model drawer `0x8002a68c`: the creature drawer, the static object drawer `0x8004cf0c`, and `0x80052ab8`. Every other object is drawn some other way.

The object drawer at `0x8004cc68` picks a path from the object's render type, bits 8 and 9 of the u16 at offset `0xa` of the object property table. That table is in the program at `0x800a9bb8`, 14 bytes for each of the 512 object ids, and `0x80057518` keeps its address at `gp+0x890`.

| Type | Objects | Drawn by |
|---|---|---|
| 0 | The other 380 ids (items and decorations) | `0x8004dc6c` or `0x8004e168`, not the model format |
| 1 | The 64 creatures, `0x40` to `0x7f` | `0x8002a1e8`, the creature drawer |
| 2 | Doors `0x140` to `0x14f` and the moving door `0x1cf`; the projectiles `0x11` to `0x13`; the 3D objects `0x150` to `0x16c` | Doors by `0x8004d22c`; the rest as below |
| 3 | The force field `0x16d`, the special tmap objects `0x16e` and `0x16f`, and the buttons, switches, levers and pull chains `0x170` to `0x17f` | As below |

### Type 2: the static object bank

The bank is entry `0x19`: u32 n, then u32 offset[n] relative to the entry (the last marks the end). Each item is a part pack of one model, in the creature model format. `0x8004cb18` loads it and keeps the item pointers at `gp+0x794`.

For a type 2 object other than a door, the drawer takes the low 6 bits of the object id, subtracts 16, and reads an s16 from the table at `0x800af4dc`. A negative number draws nothing. Numbers 2, 10, 16, 17, 18 and 23 go to drawers of their own, which build their shapes in code. Any other number indexes a byte table at `0x800af48c`, which gives the bank model, and -1 there draws nothing. The crossbow bolt `0x11` gets model 11 where the table says 9.

| Objects | Number | Result |
|---|---|---|
| shrine `0x157` | 11 | model 0 |
| bench `0x150` | 3 | model 1 |
| chair `0x15c` | 28 | model 2 |
| stone `0x13`, large boulders `0x153` and `0x154` | 7 | model 3 |
| table `0x158` | 24 | model 4 |
| barrel `0x15b` | 27 | model 5 |
| small boulder `0x156` | 5 | model 6 |
| boulder `0x155` | 6 | model 7 |
| gravestone `0x165` | 19 | model 8 |
| arrows `0x12` and `0x151`, crossbow bolt `0x152` | 8 | model 9 |
| chest `0x15d` | 25 | model 10 |
| crossbow bolt `0x11` | 8 | model 11 |
| beam `0x159`, nightstand `0x15e`, Lotus Turbo Esprit `0x15f` | 9, 26, 4 | nothing |
| bridge `0x164` | 2 | `0x8004f200` |
| pillar `0x160` | 10 | `0x8004eb04` |
| lever `0x161`, switch `0x162` | 16, 17 | `0x8004d6c0`, the wall switch drawer |
| writing `0x166` | 18 | `0x8004e5ec` |
| moongate `0x15a` | 23 | `0x80052e80` |
| `0x163`, `0x167` to `0x16c` | -1 | nothing |

Bank models get a zero creature record (at `0x800af43c`), so no texture offsets apply.

The bank's textures are loaded with it, not with the level. All are TIMs, which the program's TIM loader `0x80083f14` places where their headers say, keeping each one's clut and tpage:

- `0x8005c96c` loads entry `0x03`: its image at (832, 0) and its palette in row 484.
- `0x8004ca44`, the function that then loads the bank, first loads entries `0x14` to `0x18`. Entry `0x14` puts its image at (640, 352) and its palette in row 496.
- It then copies three palette rows with `0x800536e0`, which reads one row back from video memory and loads it into another. Entry `0x15`'s palette (row 488) goes to row 491, entry `0x03`'s (row 484) to row 492, and entry `0x16`'s (row 490) to row 495.

The bank's polygons use three palettes. Models 1 to 7 and 10 use tpage 141, which is (832, 0) at 8 bits, with row 492; the barrel also uses row 484, which holds the same colours when the bank is loaded. They read rows 128 to 223 of entry `0x03`'s image. The gravestone, model 8, uses tpage 154, which is (640, 256) at 8 bits, with row 496, and reads rows 224 to 255 of the page, inside entry `0x14`'s image. The shrine, the arrow and the crossbow bolt are untextured.

### Type 3: switches and the captive Arial

Object ids `0x170` to `0x17f` go to the wall switch drawer `0x8004d6c0`, which builds them in code. For `0x16d` to `0x16f` the drawer reads the object's owner field (the low 6 bits of the u16 at offset 6), which for these objects is a wall slot, and looks up the level's type for that slot in a table of 48 u16 at `0x801dbb4c`. If the low byte is 8 it calls `0x80052ab8`, and otherwise the flat panel drawer `0x8004dbc0`. The level loader `0x8004b3d4` fills the table from the last sector of data entry 9 + level, at offset `0x42000` (`0x10800` on level 9). Type 8 occurs once in the game: level 7, wall slot 47.

Exactly one object in the DOS level data points at that slot: the special tmap object `0x16e` at tile (54, 6) on level 7, which DOS draws as wall texture 143, the picture of Princess Arial chained by her wrists. The PlayStation draws creature record 15 of level 7's set there instead, holding frame 0 of its slot 0 animation. That record is pack 18, a 2-part model of Arial in a red gown with her arms chained above her head, textured from the extra image that only level 7 loads. The only other user of that image is pack 17, creature `0x7b`, a hooded figure in red robes, presumably Tybal.

## Reading your own disc

`tools/ps1.py` reads the creatures from track 1 of your disc, as a `.bin` of raw 2352-byte sectors, a `.iso`, or a folder holding `SLPS_007.42` and `DATA/AVATAR.`. The optional `--uw1` folder is your DOS UW1, read only for the creatures' names.

    python tools/ps1.py roster DISC --uw1 UW1
    python tools/ps1.py gltf DISC OUT --uw1 UW1
    python tools/ps1.py dump DISC LEVEL ID OUT.json

`roster` lists every creature each level can draw, with its pack, texture offsets and animations. `dump` writes one creature's parts and frames as JSON for the two tools below.

`gltf` writes every creature as a standard glTF 2.0 file (`.glb`) that Blender, three.js, Godot and other programs open, plus `index.json`, which lists each file's object id, name and levels. It also writes the twelve bank models to `objects/`, named after the first object that uses each, e.g. `objects/model05-barrel.glb`. It takes about two seconds and writes 132 files, about 10 MB. Each file keeps the PlayStation's structure:

- **Parts:** one node and mesh for each rigid part. The animations move the parts directly, as the game does, so the files have no skin.
- **Axes and size:** a root node turns the PlayStation's axes into glTF's (y up, facing +z) with a half turn about x, and scales the units to metres. A unit is about a centimetre, since the humans are 183 to 197 units tall.
- **Colours:** the lighting is baked into the vertex colours, so the materials are unlit (`KHR_materials_unlit`). A textured polygon's colour scales its texels, with 0x80 as 1.0. About one corner in ten has a colour above 0x80, which brightens on the PlayStation; those are held at 1.0.
- **Textures:** an atlas of the texture pages and palettes the creature uses, sampled without smoothing, with the GPU's transparent colour as alpha. Semi-transparent polygons go in a material blended at half strength. That matches the GPU's half-and-half mode, which nearly all of them use; a handful use its additive mode instead.
- **Clips:** each animation slot becomes a clip named after its slot (`combat idle`, `bash` and so on). The data has no timing, so the frames are spaced 8 to a second (`--fps`) and each one is held until the next, as the game shows them (`--blend` blends them instead). A part that a frame leaves out is scaled to zero for that frame, since the game does not draw it.
- **Versions:** a creature whose model, texture or animation differs between levels gets a file for each version, named after the first level it appears on, e.g. `66-gazer-level2.glb`.

The bank models have no animations. Their textures come from the images and palettes listed under the static object bank above, and `index.json` gives the object ids that use each one, read from the program's tables.

The output is the PlayStation game's own artwork. A copy of it is in `ps1/uw1/`, outside the repo's licence (see its `NOTICE.md`). The repo check refuses the disc's own files.

Two more tools move the PlayStation motion onto a model of this project, as the next section describes:

- `tools/ps1retarget.py rigged.glb creature.json out.glb PART=Bone ...` plays the clips on a humanoid that Meshy rigged, keeping its skeleton and skin weights. The goblin's map is `1=Hips 8=Spine02 9=Head 2=RightUpLeg 3=RightLeg 4=RightFoot 5=LeftUpLeg 6=LeftLeg 7=LeftFoot 10=RightArm 11=RightForeArm 12=RightHand 14=LeftArm 15=LeftForeArm 16=LeftHand`.
- `tools/ps1skin.py mesh.glb creature.json out.glb LENGTH` skins any other model to the parts, one joint per part. `LENGTH` is the model's longest side in metres. For a four-legged creature, `FEET=front,front,hind,hind` names its foot parts, e.g. `FEET=7,10,13,16` for the rat.

## How this project used them

The models follow the DOS sprites, not the PlayStation's models: the PlayStation's creatures are its own 1997 reinterpretation. What the project took from them is the motion. Each creature's slots became its clips, with the names the port uses:

| Slot | Clip |
|---|---|
| 0, combat idle | `idle_combat`, and also `walking`, since the PlayStation walks with the combat idle cycle |
| 1, 2, 3 | `attack_bash`, `attack_slash`, `attack_stab` |
| 4, ranged | `attack_secondary` |
| 5, idle | `idle`; a creature with no slot 5 holds frame 0 of its combat idle, as the PlayStation does |
| 7 | `death` |

The rest pose is frame 0 of the combat idle. The PlayStation's axes are turned into the models' (y up, head towards +z) by a half turn about x. Frames play at 8 a second with linear blending between them. That rate is a choice, because the data has no timing.

The parts are rigid and their transforms absolute, so they map onto a model in one of two ways:

- **Humanoids** were rigged by Meshy. A part's turn away from the rest pose is a turn in world space, and it is applied to the matching bone's own rest orientation; bones with no part keep their rest pose. The hips follow the pelvis part's movement, scaled by the two creatures' heights. A part that changes hands, such as a sword drawn from a scabbard, follows its part's whole movement.
- **Other creatures** (the rat, the bat and so on) are skinned straight to the parts, one joint per part, each vertex weighted to its nearest parts. The PlayStation creature is stretched to the model's size first, piecewise along its length for four-legged creatures, so that its front and hind feet land on the model's.

Where the PlayStation's motion disagrees with a sprite, the sprite wins. The slug has a single rigid part, so its clips were made by eye from the UW1 slug sprite instead. Most creatures' `idle` was one held pose in the PlayStation data, where the game's standing sprites animate, so their `idle` takes the motion of `idle_combat` (`tools/copyclip.py`).
