extends SceneTree

func _initialize():
    for kind in ["spiral", "lightning"]:
        var fx = preload("res://void_fx.gd").new()
        if not fx.setup(kind, "model", "", 0):
            quit(1)
            return
        var poses = []
        var groups = [fx] if kind == "spiral" else fx.branches
        for group in groups:
            var strips = []
            for mesh in group.get_children():
                var a = mesh.mesh.surface_get_arrays(0)
                var points = []
                for point in a[Mesh.ARRAY_VERTEX]:
                    points.append([point.x, point.y, point.z])
                var colors = []
                for i in range(7):
                    var c = a[Mesh.ARRAY_COLOR][i]
                    colors.append([c.r,c.g,c.b,c.a])
                strips.append([points, colors])
            poses.append(strips)
        var file = FileAccess.open(kind+".json", FileAccess.WRITE)
        file.store_string(JSON.stringify(poses))
        file.close()
        fx.free()
    quit()
