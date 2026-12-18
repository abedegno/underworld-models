extends Node3D
var layers=[]
var palette
var offsets
var cube
func setup(path):
    palette=JSON.parse_string(FileAccess.get_file_as_string(path+"palette.json"))
    cube=BoxMesh.new()
    var mat=StandardMaterial3D.new()
    mat.vertex_color_use_as_albedo=true
    mat.vertex_color_is_srgb=true
    mat.roughness=1.0
    cube.material=mat
    for name in ["motion","equipment"]:
        if not FileAccess.file_exists(path+name+".uwvc"): continue
        var bytes=FileAccess.get_file_as_bytes(path+name+".uwvc")
        var size=bytes.decode_float(5)
        cube.size=Vector3.ONE*size
        var origin=Vector3(bytes.decode_s16(9),bytes.decode_s16(11),bytes.decode_s16(13))+Vector3.ONE*.5
        var o=16
        var clips={}
        for k in bytes[15]:
            var n=bytes[o]
            o+=1
            var key=bytes.slice(o,o+n).get_string_from_ascii()
            o+=n
            var count=bytes[o]
            o+=1
            clips[key]=[]
            for f in count:
                clips[key].append(o)
                o+=4+4*bytes.decode_u32(o)
        var inst=MultiMeshInstance3D.new()
        add_child(inst)
        layers.append([inst,bytes,origin,clips])
    if layers.size()>1:
        offsets=JSON.parse_string(FileAccess.get_file_as_string(path+"offsets.json"))
func pose(key,f):
    for layer in layers:
        var inst=layer[0]
        var bytes=layer[1]
        var origin=layer[2]
        if layers.size()>1 and inst==layers[1][0]:
            var q=offsets[key][f]
            origin+=Vector3(q[0],q[1],q[2])
        var o=layer[3][key][f]
        var m=MultiMesh.new()
        m.mesh=cube
        m.transform_format=MultiMesh.TRANSFORM_3D
        m.use_colors=true
        m.instance_count=bytes.decode_u32(o)
        o+=4
        for i in m.instance_count:
            var pos=Vector3(bytes[o],bytes[o+1],bytes[o+2])
            var rgb=palette[bytes[o+3]]
            m.set_instance_transform(i,Transform3D(Basis.IDENTITY,(origin+pos)*cube.size.x))
            m.set_instance_color(i,Color8(int(rgb[0]),int(rgb[1]),int(rgb[2])))
            o+=4
        inst.multimesh=m
