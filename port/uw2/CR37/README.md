# Ethereal Void apparitions

Use the CR37 renderer in UnderworldGodot on the feat/critter-models branch. From the models repository root, install tools/requirements.txt and run

    python3 tools/uw2_void_palette.py /path/to/UW2

This builds colours.lut locally from your game palette. Set modelpath to the absolute path of the port directory and choose model or voxel for enhancements.crittermodels. Keep the generated table with the files when installing elsewhere.

The UW2 renderer uses goal 11 and the animation sequence to distinguish 34 placements across six levels. All other combinations keep their sprites.

| Sequence | Subject | Location | Placements |
| --- | --- | --- | ---: |
| 0 | Red winged skull | This folder | 6 |
| 1 | Red hound | hound | 3 |
| 2 | Fanged mouth | mouth | 3 |
| 3 | Spiral | spiral (gallery bake) | 1 |
| 4 | Flying fish | fish | 5 |
| 5 | Lightning | lightning (gallery bake) | 6 |
| 6 | Bare skull | bare | 4 |
| 7 | Floating eye | eye | 6 |

Each model has a smooth GLB and a UWVX motion.vox with its own model-palettes.json. Godot animates the last two models from a single pose. Their timing assumes six DOS frames per second. The gallery's alternate winged skull remains available separately.

## Gallery effects

Godot generates Spiral and Lightning at runtime. The gallery uses animated exports of the same ribbon geometry. Spiral loops over four turns at 0.63 turns per second, with three tilt cycles to close the loop. Lightning plays seven patterns at 11 frames per second using seed ID 0. The voxel previews sample the strips along their coloured bands. They are gallery adaptations and do not change the in-game effects.

To rebuild, copy [capture.gd](../../../tools/void_effects/capture.gd) and UnderworldGodot's src/npc/void_fx.gd into an empty Godot 4.3 project. Run `godot --headless --script capture.gd` in that project. From this repository root, run `PYTHONPATH=tools python3 tools/void_effects/bake.py /path/to/project`.
