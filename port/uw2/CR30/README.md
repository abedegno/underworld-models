# UW2 fighters

Use UnderworldGodot’s feat/critter-models branch with the CR30 fighter renderer. Install tools/requirements.txt and run this from the models repository root.

    python3 tools/uw2_fighter_palette.py /path/to/UW2

The command expands each motion.vox.gz into motion.vox and builds a local colours.lut in each fighter directory from your game palette. Set modelpath to the absolute path of port and enhancements.crittermodels to model or voxel. Keep each generated lookup table beside its model. Unmatched NPCs and missing assets fall back to sprites.

| NPC | Identity | Item | Palette | Game level |
| --- | ---: | ---: | ---: | --- |
| Lobar | 41 | 121 | 0 | 17 |
| Relk | 49 | 108 | 2 | 17 |
| Ethereal Iolo | 84 | 110 | 1 | 69 |
| Dorstag | 99 | 110 | 1 | 57 |
| Jospur | 103 | 121 | 0 | 57 |
| Dupre | 132 | 110 | 1 | Any |
| Geoffrey | 133 | 121 | 0 | 1 |
| Waking Iolo | 134 | 110 | 1 | 1 |

Bash and slash share the cut on DOS frames 54–59. Only item 110 has the crossbow. For the sword-only rigs, unused stab and secondary slots hold a thrust for compatibility. Models do not change combat selection. Ethereal Iolo’s eyes and outline use the Godot shaders.

The revised sleeves on both Iolos and Dorstag passed sampled clearance checks in idle, walking, guard, cut and crossbow poses. Tests exclude the shoulder attachment and fall. Fine mail and fingers lose definition at game resolution.
