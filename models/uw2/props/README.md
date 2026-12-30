# UW2 lantern and coffer

[Watch the coffer open](Coffer.mp4) · [Coffer source](Coffer.blend) · [Lantern source](Lantern.blend)

Use the [Godot item model changes](https://github.com/abedegno/UnderworldGodot/commit/d825cd2a). Copy the twelve OBJ files from [port/uw2](../../../port/uw2) into the uw2 folder under your modelpath. Choose `model` or `voxel` under `enhancements.itemmodels`. Use `off` for sprites.

| File stem | Use |
| --- | --- |
| OBJ090, OBJ094 | Unlit and lit cylindrical lantern |
| OBJ08a, OBJ08b | Closed and open coffer |
| OBJ08a-body, OBJ08a-lid | Stationary body and moving lid for the 270° opening |

The GLB textures store palette indices in red. The voxel files use UWVX. Godot reads the colours from your installed game. Opening takes 0.84 seconds and leaves gameplay timing unchanged.
