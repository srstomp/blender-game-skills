import bpy, sys, math, numpy as np, os
out = sys.argv[sys.argv.index("--")+1]
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def save(task, variant, **kw):
    d = f"{out}/{task}/{variant}"; os.makedirs(d, exist_ok=True)
    kw.setdefault("export_apply", True)
    bpy.ops.export_scene.gltf(filepath=f"{d}/{task}.glb", export_format='GLB', **kw)
def box(name, loc, scl):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = scl
    bpy.ops.object.transform_apply(scale=True); return o
def lin(o, act):
    pass
# ---- sign: post + board with 1024 noisy texture
def sign(variant, fmt):
    reset(); box("Post", (0,0,1.0), (0.1,0.1,2.0)); b = box("Board", (0,0.08,1.7), (0.8,0.04,0.4))
    bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); bpy.context.view_layer.objects.active=b
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode='OBJECT')
    rng = np.random.default_rng(1); n = 1024
    px = np.ones((n,n,4), np.float32); px[...,0]=0.93; px[...,1]=0.85; px[...,2]=0.65
    px[...,:3] *= (0.9 + 0.1*rng.random((n,n,1)))
    px[400:620, 200:800, :3] = (0.8,0.05,0.05)
    img = bpy.data.images.new("T_Board", n, n); img.pixels.foreach_set(px.ravel()); img.pack()
    m = bpy.data.materials.new("M_Board"); b.data.materials.append(m); t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = img
    m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    kw = {"export_image_format": fmt} if fmt != "WEBP" else {"export_image_format": "WEBP"}
    save("sign", variant, **kw)
sign("good", "WEBP"); sign("jpeg", "JPEG")  # fails Godot on Blender 5.3.0 only (fixed in 5.3.1)
# ---- chest: body + lid (pivot at back hinge); actions stashed on NLA (good) vs dropped (bad)
def chest(variant):
    reset(); sc = bpy.context.scene; sc.render.fps = 24
    body = box("Body", (0,0,0.25), (0.8,0.5,0.5))
    lid = box("Lid", (0,0,0.55), (0.8,0.5,0.1))
    bpy.context.scene.cursor.location = (0,0.25,0.5); bpy.ops.object.select_all(action='DESELECT'); lid.select_set(True)
    bpy.context.view_layer.objects.active = lid; bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    root = bpy.data.objects.new("Chest", None); sc.collection.objects.link(root); body.parent = root; lid.parent = root
    # open: lid rotates about X
    lid.rotation_euler = (0,0,0); lid.keyframe_insert("rotation_euler", frame=1)
    lid.rotation_euler = (math.radians(-110),0,0); lid.keyframe_insert("rotation_euler", frame=13)
    a_open = lid.animation_data.action; a_open.name = "open"
    if variant != "bad":
        tr = lid.animation_data.nla_tracks.new(); tr.strips.new("open", 1, a_open)
    lid.animation_data.action = None; lid.rotation_euler = (0,0,0)
    root.rotation_euler = (0,0,0); root.keyframe_insert("rotation_euler", frame=1)
    root.rotation_euler = (0,math.radians(0 if variant=="stillidle" else 4),0); root.keyframe_insert("rotation_euler", frame=7)
    root.rotation_euler = (0,math.radians(0 if variant=="stillidle" else -4),0); root.keyframe_insert("rotation_euler", frame=19)
    root.rotation_euler = (0,0,0); root.keyframe_insert("rotation_euler", frame=25)
    root.animation_data.action.name = "idle-loop"
    save("chest", variant)
chest("good"); chest("bad"); chest("stillidle")
# ---- stall: counter 6, posts 4, awning 7, material M_Palette
def stall(variant):
    reset(); m = bpy.data.materials.new("M_Palette")
    parts = [("Counter",6,(0,0,0.5),(2,0.8,1)),("PostL",4,(-0.9,0.3,1.1),(0.1,0.1,2.2)),("PostR",4,(0.9,0.3,1.1),(0.1,0.1,2.2)),("Awning",7,(0,0,2.3),(2.2,1.2,0.1))]
    for name, i, loc, scl in parts:
        o = box(name, loc, scl); o.data.materials.append(m)
        if variant == "swapped": i = {6:7, 7:6}.get(i, i)
        ca = o.data.color_attributes.new("Swatch","BYTE_COLOR","CORNER")
        for d in ca.data: d.color = (i/15,0,0,1)
    if variant != "trap":
        cn = m.node_tree.nodes.new("ShaderNodeVertexColor"); cn.layer_name = "Swatch"
        m.node_tree.links.new(cn.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    save("stall", variant)
stall("good"); stall("trap"); stall("swapped")
# ---- coin that loops but never rotates (bad2)
reset(); bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.15, depth=0.03, rotation=(math.radians(90),0,0)); o=bpy.context.active_object
bpy.ops.object.transform_apply(rotation=True); bpy.context.scene.render.fps=24
o.location=(0,0,0); o.keyframe_insert("location", frame=1); o.keyframe_insert("location", frame=25); o.animation_data.action.name="spin-loop"
save("coin", "still")
