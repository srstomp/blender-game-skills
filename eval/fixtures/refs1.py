import bpy, sys, math
out = sys.argv[sys.argv.index("--")+1]
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def cube(name, size=1.0, loc=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=size, location=loc); o = bpy.context.active_object; o.name = name; return o
def mat(o, name="M_Wood"):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); o.data.materials.append(m)
def exp(p, **kw): bpy.ops.export_scene.gltf(filepath=f"{out}/{p}", export_format='GLB', export_apply=True, **kw)
# crate good: mesh with origin at bottom, -colonly box
reset(); c = cube("Crate", 1.0, (0,0,0.5)); mat(c)
bpy.context.scene.cursor.location = (0,0,0); bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
k = cube("Crate-colonly", 1.0, (0,0,0.5)); exp("crate_good.glb")
# crate bad: reference-repo convention (COL_ prefix), origin centred
reset(); c = cube("Crate", 1.0); mat(c); k = cube("COL_Crate", 1.02); exp("crate_bad.glb")
# door good: hinge at origin, action 'open' 90deg over 1s @24fps
for variant in ("good","bad"):
    reset(); d = cube("Door"); d.scale = (1.0, 0.08, 2.0)
    bpy.ops.object.transform_apply(scale=True)
    d.location = (0.5, 0, 1.0) if variant=="good" else (0,0,1.0)
    bpy.context.scene.cursor.location = (0,0,0)
    if variant=="good": bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    sc = bpy.context.scene; sc.render.fps = 24
    d.rotation_euler = (0,0,0); d.keyframe_insert("rotation_euler", frame=1)
    d.rotation_euler = (0,0,math.radians(90)); d.keyframe_insert("rotation_euler", frame=25)
    d.animation_data.action.name = "open" if variant=="good" else "DoorAction"
    sc.frame_start, sc.frame_end = 1, 25
    exp(f"door_{variant}.glb")
# lamp good: 3 parts with vertex colour indices
for variant in ("good","bad"):
    reset(); parts = [("Base", 6, 0.6, (0,0,0.15), (1,1,0.3)), ("Post", 12, 1, (0,0,1.5), (0.15,0.15,2.4)), ("Light", 11, 1, (0,0,2.85), (0.4,0.4,0.3))]
    for name, i, _, loc, scl in parts:
        o = cube(name, 1.0, loc); o.scale = scl
        ca = o.data.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        val = i/15 if variant=="good" else i/16
        for dd in ca.data: dd.color = (val, 0, 0, 1)
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.transform_apply(scale=True)
    exp(f"lamp_{variant}.glb")
