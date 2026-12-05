import bpy, sys, numpy as np
out = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.5); o = bpy.context.active_object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode='OBJECT')
img = bpy.data.images.new("T_Rock", 256, 256); px = np.zeros((256,256,4), np.float32); px[...,3]=1
px[:128,:,:3] = 0.4; px[128:,:,0]=0.1; px[128:,:,1]=0.5; px[128:,:,2]=0.1
img.pixels.foreach_set(px.ravel()); img.pack()
m = bpy.data.materials.new("M"); o.data.materials.append(m); nt = m.node_tree
t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.links.new(t.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_image_format='JPEG')
