# UW2 CR31 fighters

Run the following command from the repository root with the dependencies from tools/requirements.txt installed. It prepares CR30 and CR31 together and replaces any locally generated runtime files. Keep edits in a separate folder.

    python3 tools/uw2_fighter_palette.py /path/to/UW2

Use the absolute path to port as modelpath. Select model or voxel for enhancements.crittermodels. CR31 requires the Godot integration for these fighters. Older builds without those mappings continue to show sprites. The gallery works independently.

| NPC | Identity | Item | DOS palette | Game level |
| --- | ---: | ---: | ---: | --- |
| Julia | 135 | 120 | 0 | 1 |
| Mors Gotha | 47 | 123 | 1 | 1 and 17 |
| Syria | 168 | 123 | 1 | 1 |
| Castle guard | 149 | 120 | 0 | 1 |
| Warrior | 0, 102, 106 | 120 | 0 | 57 |

The two castle guards use folder `149` and portrait 149. The eight level 57 fighters share folder `warrior`. Their conversation IDs also occur on other bodies, so the gallery uses the green DOS sprite without assigning a single portrait.

Each model uses a two-handed sword cut across the four attack slots. The guard and warrior have separate joints for the front and back hems, as do Syria and Mors Gotha. Both Mors Gotha records begin off the map. The local tests rendered the records directly and left their story triggers unchanged.
