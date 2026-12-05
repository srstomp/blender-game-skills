import bpy, sys, math, bmesh
out = sys.argv[sys.argv.index("--")+1]
def reset(empty=True):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    if empty: bpy.ops.wm.read_factory_settings(use_empty=True)
    else: bpy.ops.wm.read_factory_settings()
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
def exp(p, **kw):
    kw.setdefault("export_apply", True)
    bpy.ops.export_scene.gltf(filepath=f"{out}/{p}", export_format='GLB', **kw)
# ---- coin
for v in ("good","bad"):
    reset(); bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.15, depth=0.03, rotation=(math.radians(90),0,0))
    o = bpy.context.active_object; o.name="Coin"; bpy.ops.object.transform_apply(rotation=True)
    sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, 25
    o.rotation_euler = (0,0,0); o.keyframe_insert("rotation_euler", frame=1)
    o.rotation_euler = (0,0,math.radians(360)); o.keyframe_insert("rotation_euler", frame=25)
    from bpy_extras import anim_utils
    cb = anim_utils.action_get_channelbag_for_slot(o.animation_data.action, o.animation_data.action_slot)
    for fc in cb.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    o.animation_data.action.name = "spin-loop" if v=="good" else "spin"
    exp(f"coin_{v}.glb")
# ---- rock: good = vertex colours (green up-facing), bad = procedural noise material
for v in ("good","bad"):
    reset(); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.5); o = bpy.context.active_object; o.name="Rock"
    m = bpy.data.materials.new("M_Rock"); o.data.materials.append(m); nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    if v == "good":
        ca = o.data.color_attributes.new("Col","BYTE_COLOR","CORNER")
        for poly in o.data.polygons:
            c = (0.1,0.5,0.1,1) if poly.normal.z > 0.5 else (0.4,0.4,0.4,1)
            for li in poly.loop_indices: ca.data[li].color = c
        an = nt.nodes.new("ShaderNodeVertexColor"); an.layer_name = "Col"; nt.links.new(an.outputs["Color"], bsdf.inputs["Base Color"])
        exp("rock_good.glb", export_vertex_color='ACTIVE')
    else:
        nz = nt.nodes.new("ShaderNodeTexNoise"); ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.4,0.4,0.4,1); ramp.color_ramp.elements[1].color = (0.1,0.5,0.1,1)
        nt.links.new(nz.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        exp("rock_bad.glb")
# ---- mug: good = plain GLB + USDZ; bad = draco GLB, USDZ in cm-ish scale (exported 100x)
for v in ("good","bad"):
    reset(); bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.04, depth=0.095, location=(0,0,0.0475)); o = bpy.context.active_object; o.name="Mug"
    m = bpy.data.materials.new("M_Glaze"); o.data.materials.append(m); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.9,0.9,0.9,1); b.inputs["Roughness"].default_value = 0.1
    if v == "bad": o.scale = (100,100,100)
    bpy.ops.object.transform_apply(scale=True)
    exp(f"mug_{v}.glb", **({"export_draco_mesh_compression_enable": True} if v=="bad" else {}))
    bpy.ops.wm.usd_export(filepath=f"{out}/mug_{v}.usdz")
# ---- barrel: good = cylinder on floor; bad = factory scene (camera + light) and centred
for v in ("good","bad"):
    reset(empty=(v=="good"))
    if v=="bad": bpy.data.objects.remove(bpy.data.objects["Cube"])
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.3, depth=0.9, location=(0,0,0.45 if v=="good" else 0)); o=bpy.context.active_object; o.name="Barrel"
    o.data.materials.append(bpy.data.materials.new("M_Wood"))
    exp(f"barrel_{v}.glb", export_cameras=(v=="bad"), export_lights=(v=="bad"))
