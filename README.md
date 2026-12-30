# Underworld Models

Fan-made 3D models of the creatures and objects of Ultima Underworld (1992), made to stay true to the game's own sprites.

The [UW1 gallery](https://abedegno.github.io/underworld-models/) opens on **V2** with all 32 Pass 31 creature families. Choose [V1](https://abedegno.github.io/underworld-models/?version=1) for the earlier 26, or switch on a creature page. Direct links such as [Goblin V2](https://abedegno.github.io/underworld-models/model.html?id=CR00) and [Goblin V1](https://abedegno.github.io/underworld-models/model.html?id=CR00&version=1) select a version. The [chaptered comparison video](https://github.com/abedegno/underworld-models/releases/tag/uw1-creatures-v2) shows the original DOS sprites beside smooth and voxel renders.

The V2 browser previews in `models/uw1/v2/` use the game colours and animation poses. The browser approximates game shader effects. The Shadow Beast opens on walking because it disappears at idle. The two extra worm attacks have no corresponding DOS sequence. To regenerate the previews, run `python tools/uw1_review.py UW1_DIR PATH_TO_EXTRACTED_PASS31/uw1` at the repository root.

Browse the [UW2 gallery](https://abedegno.github.io/underworld-models/?kind=uw2) to turn the models and play their animations. The [Ultima Underworld II collection](models/uw2/) includes smooth and voxel creatures, individual NPCs and a standalone Godot viewer for Lethe.

Compare the [152 UW2 items](https://abedegno.github.io/underworld-models/?kind=uw2item) and [25 UW1 items](https://abedegno.github.io/underworld-models/?kind=item&pack=1) with their DOS sprites. Switch between smooth and voxel views, or try the light toggle on the torch and candle. Review [all seven UW1 keys](https://abedegno.github.io/underworld-models/?kind=item&status=keys) in assembly order with the left and right arrow keys. The previous batch covers [three UW1 items](https://abedegno.github.io/underworld-models/?kind=item&status=items22) and [nineteen UW2 items](https://abedegno.github.io/underworld-models/?kind=uw2item&status=items22). The [original Godot packs and comparison video](https://github.com/abedegno/underworld-models/releases/tag/uw-items-v1) are available separately.

Open a UW2 model to see its original DOS sprite alongside it. Rotate the model or turn the sprite separately. The sprite follows the model's playback progress even when frame counts differ. To use your own artwork and see available conversation portraits, choose your UW2 folder containing CRIT and DATA. The browser remembers those files locally. **Forget folder** returns to the gallery sprites.

You can see the first game’s models in your browser at **https://abedegno.github.io/underworld-models/**. There you can turn each model, play a creature's animations, switch between the voxel version and the smooth model, and compare it with a picture of the original in the game. The [PlayStation preview pane](https://abedegno.github.io/underworld-models/ps1.html) lets you browse the creatures and objects by appearance, name or number.

## What is here

The first game’s collection holds 26 creature bodies with their animations and 185 floor object models, which cover all 211 kinds of object you can find lying in the dungeon. Some kinds share a model, e.g., all the runestones.

- `models/uw1/editable/` has the smooth models, in ordinary colours, for editing in Blender.
- `models/uw1/voxels/` has the objects' voxel models, for editing in MagicaVoxel.
- `port/uw1/` has the files the UnderworldGodot port loads (see [docs/port.md](docs/port.md)).
- `variants/uw1/` is for more detailed or reimagined versions (see below).
- `ps1/uw1/` has the PlayStation version's 3D creatures and objects, converted to glTF (see the licence section).
- `site/sprites/uw2/` contains the UW2 creature comparison sheets. To regenerate them, run `node tools/uw2-sprites.mjs /path/to/UW2` from the repository root with Node 22 and Python 3 with Pillow on your PATH.
- `site/sprites/uw1/` has the original sprites: every view and animation frame of each creature, in each creature's colours, and each object's icon. The site shows them beside the models (see the licence section).
- `shots/uw1/` has a picture of each original sprite, taken in the game, to judge the models against.
- `tools/` has the scripts that turn the editable models into port files and back, and the ones that read the PlayStation version's creatures from your own disc (see [docs/ps1.md](docs/ps1.md)).
- `site/` is the website.

## Faithful models and variants

The models in `models/` and `port/` follow the original sprites as closely as we can manage: the same shape, size, colours and movement. That set is the faithful set, and a change to it should bring a model closer to its sprite.

More detailed or reimagined versions are welcome too (a creature's must keep its texture layout, as [CONTRIBUTING.md](CONTRIBUTING.md) explains). They go in `variants/uw1/<your variant's name>/`, and the site shows them next to the model they are based on. A variant never replaces a faithful model.

## How to help

See [CONTRIBUTING.md](CONTRIBUTING.md). In short, you download a model, improve it in Blender ([docs/blender.md](docs/blender.md)) or MagicaVoxel ([docs/magicavoxel.md](docs/magicavoxel.md)), and send a pull request with a screenshot. You don't need a copy of the game to do so.

## Licence

The project's own work in this repo is licensed under the Creative Commons Attribution-ShareAlike 4.0 licence (CC BY-SA 4.0), in [LICENSE](LICENSE). You may use and change the models if you credit this project and share your changes under the same licence.

The licence covers only this project's own work. Ultima Underworld, its creatures, objects and artwork belong to their owners, and the models copy the designs and colours of the game's sprites. Nothing here grants any right to those designs. This is a fan project, and it is not connected with or approved by the owners of Ultima Underworld.

The original sprites in `site/sprites/` are the game's own artwork, and the licence does not cover them. They are shown only so that people can compare the models with the original (see [site/sprites/NOTICE.md](site/sprites/NOTICE.md)).

The PlayStation creatures in `ps1/uw1/` are that version's own models and belong to its owners too. The licence does not cover them (see [ps1/uw1/NOTICE.md](ps1/uw1/NOTICE.md)).

Apart from those two folders, the repo holds no artwork from the game, and it holds no game files. The tools read the game's colours and sprites from your own copy of the game when you run them, and never copy the game's files into the repo.

## How the models were made

Each model started from its sprite. A picture of the sprite was repainted as a larger image, a 3D model was made from that image with Meshy, and the model was then sized, posed and coloured to match the sprite in the game's own palette. Creatures were rigged and given the animations of the PlayStation version of the game, whose model and animation format is described in [docs/ps1.md](docs/ps1.md). The small objects that are flat or thin were built straight from their sprites as voxels.
