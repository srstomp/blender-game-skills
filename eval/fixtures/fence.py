import bpy, sys, os
out = sys.argv[sys.argv.index("--")+1]
for v, apply in (('good', True), ('bad', False)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.05,0,0.6)); p=bpy.context.active_object; p.scale=(0.1,0.1,1.2); bpy.ops.object.transform_apply(scale=True)
    m=p.modifiers.new('a','ARRAY'); m.count=8; m.use_relative_offset=False; m.use_constant_offset=True; m.constant_offset_displace=(3.9/7,0,0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(2,0,0.8)); r=bpy.context.active_object; r.scale=(4,0.05,0.1); bpy.ops.object.transform_apply(scale=True)
    r.scale=(0.25,1,1) if not apply else (1,1,1)
    d=f"{out}/fence/{v}"; os.makedirs(d, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{d}/fence.blend")
    bpy.ops.export_scene.gltf(filepath=f"{d}/fence.glb", export_format='GLB', export_apply=apply)
