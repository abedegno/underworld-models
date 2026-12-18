extends Node3D
var clips=["idle","walking","idle_combat","attack_bash","attack_slash","attack_stab","attack_secondary","death"]
var times=[3.0,1.0,2.0,1.25,1.25,1.25,2.0,1.75]
var models=[]
var cam=Camera3D.new()
var label=Label.new()
var clip=0
var variant=0
var t=0.0
var prior=-1
var yaw=0.0
var playing=true
func _ready():
    add_child(cam)
    cam.projection=Camera3D.PROJECTION_ORTHOGONAL
    cam.size=2.75
    cam.position=Vector3(0,0,6)
    cam.environment=Environment.new()
    cam.environment.background_mode=Environment.BG_COLOR
    cam.environment.background_color=Color("192330")
    cam.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    cam.environment.ambient_light_color=Color.WHITE
    cam.environment.ambient_light_energy=.64
    for i in [0,1]:
        var l=DirectionalLight3D.new()
        add_child(l)
        l.rotation_degrees=Vector3(-38,-35 if i==0 else 135,0)
        l.light_energy=.72 if i==0 else .46
    for path in ["detail","compact"]:
        var actor=preload("res://layers.gd").new()
        add_child(actor)
        actor.setup("res://"+path+"/")
        models.append(actor)
    add_child(label)
    label.position=Vector2(0,16)
    label.size=Vector2(880,36)
    label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
    label.add_theme_color_override("font_color",Color("f4db9e"))
    label.add_theme_font_size_override("font_size",23)
    var hint=Label.new()
    add_child(hint)
    hint.position=Vector2(0,830)
    hint.size=Vector2(880,30)
    hint.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
    hint.text="Drag to turn    ·    Wheel to zoom    ·    ← →  Clip    ·    Space  Pause    ·    V  Version    ·    R  Reset"
func _input(e):
    if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT:
        yaw+=e.relative.x*.011
    if e is InputEventMouseButton and e.pressed:
        if e.button_index==MOUSE_BUTTON_WHEEL_UP:cam.size=maxf(.8,cam.size*.92)
        if e.button_index==MOUSE_BUTTON_WHEEL_DOWN:cam.size=minf(5,cam.size*1.08)
    if e is InputEventKey and e.pressed and not e.echo:
        match e.keycode:
            KEY_LEFT,KEY_RIGHT:
                clip=posmod(clip+(1 if e.keycode==KEY_RIGHT else -1),8)
                t=0
                cam.size=3.55 if clip in [3,4,5] else 2.75
            KEY_SPACE:playing=not playing
            KEY_V:variant=1-variant
            KEY_R:
                yaw=0
                t=0
                cam.size=3.55 if clip in [3,4,5] else 2.75
        prior=-1
func _process(dt):
    if playing:t=fmod(t+dt,times[clip])
    var f=int(t/times[clip]*(12 if clip<3 else 17))
    for i in [0,1]:models[i].visible=i==variant
    models[variant].rotation.y=yaw
    cam.position.y=.34 if clip in [3,4,5] else .04
    if prior!=f:
        models[variant].pose(clips[clip],f)
        prior=f
        label.text="LETHE    /    "+str([232,182][variant])+"    /    "+clips[clip].replace("_"," ").to_upper()
