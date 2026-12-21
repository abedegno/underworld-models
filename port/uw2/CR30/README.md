# UW2 fighters

The same setup command also prepares the [CR31 fighters](../CR31/).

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

Bash and slash share the cut on DOS frames 54–59. Only item 110 has the crossbow. For the sword-only rigs, the unused stab and secondary slots repeat the sword cut. Models do not change combat selection. Ethereal Iolo’s eyes and outline use the Godot shaders.

All ten fighters passed 3,764 sampled clearance checks across idle, walking, guard, cut and applicable crossbow poses. The revised grips keep the angle between the forearm and the wrist-to-grip direction below 40 degrees at the sampled keys and midpoints. Tests exclude the shoulder attachment and fall. Fine mail and fingers lose definition at game resolution.

## Shared guards and warriors

The orange and green folders share the guard rig and a two-handed sword cut. The cloth and trim follow the two DOS palettes. The same setup command expands both variants. The renderer selects them only for these combinations of game level, item, palette and identity.

| Folder | Level | Item | Palette | Identity | Placed |
| --- | ---: | ---: | ---: | --- | ---: |
| green | 1 | 121 | 0 | 129 | 3 |
| orange | 17 | 108 | 2 | 40, 60 | 9 |
| orange | 18 | 108 | 2 | 75 | 1 |
| green | 57 | 121 | 0 | 0, 102, 106 | 17 |

The eight named placements retain their own models. The counts exclude records stored off the map. Existing installations with only named models continue to use the original sprites for the shared fighters.
