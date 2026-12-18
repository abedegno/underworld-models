# Ultima Underworld II · Creature models

The collection has 51 smooth models in 33 entries. Each entry groups the characters that share one voxel animation. Named characters have individual models even when they share a sprite in the game.

Choose a smooth model below to download it and open it in Blender. Extract files ending in `.gz` or `.xz` first. These use lossless compression to keep files under the repository's 15 MiB limit. The [manifest](manifest.json) lists each model's animation names and companion files.

The **display** files include voxel poses and colours in UWVC format. The **port** files contain the matching UWVX geometry with colour indices. The .vox extension here means UWVX, not MagicaVoxel. Use the [UWVC reader](../../tools/uwmodels/uwvc.py) to get the colour tables in the order shown for each row.

These are development assets. Drafts often cover only a single loop. Review versions may share motion between attack slots. Frozen versions are the archived goblin builds. Browse the [UW2 gallery](https://abedegno.github.io/underworld-models/?kind=uw2) to compare the smooth and voxel models. Lethe uses the compact 182-cell version online. The UW1 packing tools only support the first game.

| ID | Smooth models in slot order | Clips per model | Voxels | Stage |
| --- | --- | ---: | --- | --- |
| CR00 | [rotworm](editable/CR00-rotworm.glb), [bloodworm](editable/CR00-bloodworm.glb), [white worm](editable/CR00-white-worm.glb) | 1 | [display](voxels/CR00.uwvc) · [port](voxels/CR00.vox) | Motion draft |
| CR01 | [cave bat](editable/CR01-cave-bat.glb), [vampire bat](editable/CR01-vampire-bat.glb) | 1 | [display](voxels/CR01.uwvc) · [port](voxels/CR01.vox) | Motion draft |
| CR02 | [Tan giant rat](editable/CR02-tan-giant-rat.glb), [Grey giant rat](editable/CR02-grey-giant-rat.glb) | 8 | [display](voxels/CR02.uwvc) · [port](voxels/CR02.vox) | Motion draft |
| CR03 | [flesh slug](editable/CR03-flesh-slug.glb), [acid slug](editable/CR03-acid-slug.glb) | 1 | [display](voxels/CR03.uwvc) · [port](voxels/CR03.vox) | Motion draft |
| CR04 | [imp](editable/CR04-imp.glb), [mongbat](editable/CR04-mongbat.glb) | 1 | [display](voxels/CR04.uwvc) · [port](voxels/CR04.vox) | Motion draft |
| CR05-liche | [liche](editable/CR05-liche.glb) | 8 | [display](voxels/CR05-liche.uwvc) · [port](voxels/CR05-liche.vox) | Motion draft |
| CR05-skeleton | [skeleton](editable/CR05-skeleton.glb) | 8 | [display](voxels/CR05-skeleton.uwvc) · [port](voxels/CR05-skeleton.vox) | Motion draft |
| CR06 | [Unarmoured goblin](editable/CR06-unarmoured-goblin.glb.gz) | 8 | [display](voxels/CR06.uwvc) · [port](voxels/CR06.vox) | Frozen v5 |
| CR07 | [Armoured goblin](editable/CR07-armoured-goblin.glb) | 8 | [display](voxels/CR07.uwvc) · [port](voxels/CR07.vox) | Frozen v13 |
| CR10 | [Giant spider](editable/CR10-giant-spider.glb), [Wolf spider](editable/CR10-wolf-spider.glb), [Dread spider](editable/CR10-dread-spider.glb) | 8 | Smooth only | Motion draft |
| CR11 | [lurker](editable/CR11-lurker.glb), [deep lurker](editable/CR11-deep-lurker.glb) | 1 | [display](voxels/CR11.uwvc) · [port](voxels/CR11.vox) | Motion draft |
| CR12 | [snow cat](editable/CR12-snow-cat.glb), [trilkhun](editable/CR12-trilkhun.glb) | 1 | [display](voxels/CR12.uwvc) · [port](voxels/CR12.vox) | Motion draft |
| CR13 | [vorz](editable/CR13-vorz.glb) | 1 | [display](voxels/CR13.uwvc) · [port](voxels/CR13.vox) | Motion draft |
| CR14 | [headless](editable/CR14-headless.glb) | 1 | [display](voxels/CR14.uwvc) · [port](voxels/CR14.vox) | Motion draft |
| CR15 | [Talorid](editable/CR15-talorid.glb) | 8 | [display](voxels/CR15.uwvc) · [port](voxels/CR15.vox) | Motion draft |
| CR16 | [ghost](editable/CR16-ghost.glb), [dire ghost](editable/CR16-dire-ghost.glb), [haunt](editable/CR16-haunt.glb) | 1 | [display](voxels/CR16.uwvc) · [port](voxels/CR16.vox) | Motion draft |
| CR17 | [brain creature](editable/CR17-brain-creature.glb) | 1 | [display](voxels/CR17.uwvc) · [port](voxels/CR17.vox) | Motion draft |
| CR20 | [great troll](editable/CR20-great-troll.glb), [yeti](editable/CR20-yeti.glb) | 3 | [display](voxels/CR20.uwvc) · [port](voxels/CR20.vox) | Motion draft |
| CR21 | [hordling](editable/CR21-hordling.glb), [despoiler](editable/CR21-despoiler.glb), [destroyer](editable/CR21-destroyer.glb) | 9 | [display](voxels/CR21.uwvc) · [port](voxels/CR21.vox) | Combat approved |
| CR22 | [earth golem](editable/CR22-earth-golem.glb), [ice golem](editable/CR22-ice-golem.glb), [metal golem](editable/CR22-metal-golem.glb) | 1 | [display](voxels/CR22.uwvc) · [port](voxels/CR22.vox) | Motion draft |
| CR23 | [fire elemental](editable/CR23-fire-elemental.glb.gz) | 8 | [display](voxels/CR23.uwvc) · [port](voxels/CR23.vox) | Motion approved |
| CR24 | [reaper](editable/CR24-reaper.glb), [dire reaper](editable/CR24-dire-reaper.glb) | 1 | [display](voxels/CR24.uwvc) · [port](voxels/CR24.vox) | Motion draft |
| CR25-british | [Lord British](editable/CR25-lord-british.glb) | 2 | [display](voxels/CR25-british.uwvc) · [port](voxels/CR25-british.vox) | Motion review |
| CR25-thibris | [Lord Thibris](editable/CR25-lord-thibris.glb.gz) | 2 | [display](voxels/CR25-thibris.uwvc) · [port](voxels/CR25-thibris.vox) | Motion review |
| CR25-umbria | [Lord Umbria](editable/CR25-lord-umbria.glb) | 2 | [display](voxels/CR25-umbria.uwvc) · [port](voxels/CR25-umbria.vox) | Motion review |
| CR26-nelson | [Nelson](editable/CR26-nelson.glb) | 2 | [display](voxels/CR26-nelson.uwvc) · [port](voxels/CR26-nelson.vox) | Motion review |
| CR26-nystul | [Nystul](editable/CR26-nystul.glb) | 2 | [display](voxels/CR26-nystul.uwvc) · [port](voxels/CR26-nystul.vox) | Motion review |
| CR26-zoranthus | [Zoranthus](editable/CR26-zoranthus.glb) | 0 | [display](voxels/CR26-zoranthus.uwvc) | Static study |
| CR34 | [stickman](editable/CR34-stickman.glb) | 2 | [display](voxels/CR34.uwvc) · [port](voxels/CR34.vox) | Motion review |
| CR35 | [gazer](editable/CR35-gazer.glb) | 2 | [display](voxels/CR35.uwvc) · [port](voxels/CR35.vox) | Motion review |
| CR36-lethe | [Lethe](editable/CR36-lethe.glb) | 8 | [display](voxels/CR36-lethe.uwvc) · [port](voxels/CR36-lethe.vox) | Motion review |
| CR37-0 | [Unnamed 0](editable/CR37-0-unnamed-0.glb) | 2 | [display](voxels/CR37-0.uwvc) · [port](voxels/CR37-0.vox) | Motion review |
| CR37-1 | [Unnamed 1](editable/CR37-1-unnamed-1.glb) | 2 | [display](voxels/CR37-1.uwvc) · [port](voxels/CR37-1.vox) | Motion review |

## Lethe in Godot

The [standalone viewer](lethe/) includes two additional voxel versions of Lethe. From this directory run the following command with Python 3 to extract the compressed models alongside their archives. It skips files that already exist.

```sh
python3 unpack.py
```

Open [lethe/project.godot](lethe/project.godot) in Godot 4.3 and run the scene. Drag to rotate, scroll to zoom, use the arrow keys to change the clip, V to switch resolution, Space to pause and R to reset.

Both versions have eight animation slots and 121 poses. The compact version fits the body and equipment on one grid at 182 cells standing height. The 232-cell version keeps equipment separate. Add the per-frame offsets in [offsets.json](lethe/detail/offsets.json) to the equipment origin before scaling. The viewer uses 58 palette entries including zero. Individual mail links can shift between poses. The larger grids and palette have not been tested in the live game.
