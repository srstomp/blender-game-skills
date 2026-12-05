import bpy, sys, math, os
from bpy_extras import anim_utils
out = sys.argv[sys.argv.index("--")+1]
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 24
def save(task, variant):
    d = f"{out}/{task}/{variant}"; os.makedirs(d, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=f"{d}/{task}.glb", export_format='GLB', export_apply=True)
def linear(o):
    cb = anim_utils.action_get_channelbag_for_slot(o.animation_data.action, o.animation_data.action_slot)
    for fc in cb.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def coin(variant, keys, start=0):
    reset(); bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.15, depth=0.03, rotation=(math.radians(90),0,0)); o=bpy.context.active_object
    bpy.ops.object.transform_apply(rotation=True)
    for f, ang in keys:
        o.rotation_euler = (0,0,math.radians(start+ang)); o.keyframe_insert("rotation_euler", frame=f)
    linear(o); o.animation_data.action.name = "spin-loop"; save("coin", variant)
coin("rocking", [(1,0),(7,90),(13,0),(19,90),(25,0)])
coin("start45", [(1,0),(25,360)], start=45)
coin("halfturn", [(1,0),(25,180)])
# chest whose 'open' lifts the whole chest instead of the lid
reset(); bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,0.3)); body=bpy.context.active_object; body.scale=(0.8,0.5,0.6); bpy.ops.object.transform_apply(scale=True)
root = bpy.data.objects.new("Chest", None); bpy.context.scene.collection.objects.link(root); body.parent = root
root.location=(0,0,0); root.keyframe_insert("location", frame=1); root.location=(0,0,0.3); root.keyframe_insert("location", frame=13)
a=root.animation_data.action; a.name="open"; tr=root.animation_data.nla_tracks.new(); tr.strips.new("open",1,a); root.animation_data.action=None; root.location=(0,0,0)
root.rotation_euler=(0,0,0); root.keyframe_insert("rotation_euler", frame=1); root.rotation_euler=(0,math.radians(4),0); root.keyframe_insert("rotation_euler", frame=13)
root.rotation_euler=(0,0,0); root.keyframe_insert("rotation_euler", frame=25); root.animation_data.action.name="idle-loop"
save("chest", "float")
# stall with alpha 0 vertex colours
reset(); m = bpy.data.materials.new("M_Palette")
for name, i, loc, scl in [("Counter",6,(0,0,0.5),(2,0.8,1)),("PostL",4,(-0.9,0.3,1.1),(0.1,0.1,2.2)),("PostR",4,(0.9,0.3,1.1),(0.1,0.1,2.2)),("Awning",7,(0,0,2.3),(2.2,1.2,0.1))]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.active_object; o.name=name; o.scale=scl; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m); ca=o.data.color_attributes.new("Swatch","FLOAT_COLOR","CORNER")
    for d in ca.data: d.color=(i/15,0,0,0)
cn=m.node_tree.nodes.new("ShaderNodeVertexColor"); cn.layer_name="Swatch"; m.node_tree.links.new(cn.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
save("stall", "alpha0")
# --- round-2 review cases
# coin that spins but rises 20 cm and snaps back at the loop boundary (not seamless)
reset(); bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.15, depth=0.03, rotation=(math.radians(90),0,0)); o=bpy.context.active_object
bpy.ops.object.transform_apply(rotation=True)
o.rotation_euler=(0,0,0); o.location=(0,0,0); o.keyframe_insert("rotation_euler", frame=1); o.keyframe_insert("location", frame=1)
o.rotation_euler=(0,0,math.radians(360)); o.location=(0,0,0.2); o.keyframe_insert("rotation_euler", frame=25); o.keyframe_insert("location", frame=25)
linear(o); o.animation_data.action.name="spin-loop"; save("coin", "snap")
coin("start1125", [(1,0),(25,360)], start=11.25)
# crate with its collider 5 m away
reset(); bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,0.5)); c=bpy.context.active_object; c.name="Crate"
bpy.context.scene.cursor.location=(0,0,0); bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); c.data.materials.append(bpy.data.materials.new("M_Wood"))
bpy.ops.mesh.primitive_cube_add(size=1, location=(5,0,0.5)); bpy.context.active_object.name="Crate-colonly"
save("crate", "farcollider")
# chest with a subtle 0.4 degree idle wobble (should pass)
reset(); bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,0.25)); body=bpy.context.active_object; body.name="Body"; body.scale=(0.8,0.5,0.5); bpy.ops.object.transform_apply(scale=True)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,0.55)); lid=bpy.context.active_object; lid.name="Lid"; lid.scale=(0.8,0.5,0.1); bpy.ops.object.transform_apply(scale=True)
bpy.context.scene.cursor.location=(0,0.25,0.5); bpy.ops.object.select_all(action='DESELECT'); lid.select_set(True); bpy.context.view_layer.objects.active=lid; bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
root=bpy.data.objects.new("Chest", None); bpy.context.scene.collection.objects.link(root); body.parent=root; lid.parent=root
lid.rotation_euler=(0,0,0); lid.keyframe_insert("rotation_euler", frame=1); lid.rotation_euler=(math.radians(-110),0,0); lid.keyframe_insert("rotation_euler", frame=13)
a=lid.animation_data.action; a.name="open"; tr=lid.animation_data.nla_tracks.new(); tr.strips.new("open",1,a); lid.animation_data.action=None; lid.rotation_euler=(0,0,0)
for f_, ang in ((1,0),(7,0.4),(19,-0.4),(25,0)):
    root.rotation_euler=(0,math.radians(ang),0); root.keyframe_insert("rotation_euler", frame=f_)
root.animation_data.action.name="idle-loop"; save("chest", "subtle")
