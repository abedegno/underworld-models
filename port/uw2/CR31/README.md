# UW2 CR31 fighters

Run the following command from the repository root with the dependencies from tools/requirements.txt installed. It prepares CR30 and CR31 together and replaces any locally generated runtime files. Keep edits in a separate folder.

    python3 tools/uw2_fighter_palette.py /path/to/UW2

Use the absolute path to port as modelpath. Select model or voxel for enhancements.crittermodels. CR31 requires the Godot integration for these named characters. Older builds without those mappings continue to show sprites. The gallery works independently.

| NPC | Identity | Item | DOS palette | Game level |
| --- | ---: | ---: | ---: | --- |
| Julia | 135 | 120 | 0 | 1 |
| Mors Gotha | 47 | 123 | 1 | 1 and 17 |
| Syria | 168 | 123 | 1 | 1 |

Each model uses a two-handed sword cut across the four attack slots. Syria and Mors Gotha have separate lower hem joints. Both Mors Gotha records begin off the map. The local tests rendered the records directly and left their story triggers unchanged.
