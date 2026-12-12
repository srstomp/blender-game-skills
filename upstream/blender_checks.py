import bpy, sys
R = sys.argv[sys.argv.index('--') + 1]
im = bpy.data.images.load(R + '/plane.glb.jpg'); px = im.pixels[:4]
print('Blender decodes plane.glb.jpg:', im.size[:], [round(v, 3) for v in px])
img = bpy.data.images.new('r', 64, 64); img.pixels[:] = [0.5, 0.2, 0.1, 1.0] * 4096
sc = bpy.context.scene; sc.render.image_settings.file_format = 'JPEG'
img.save_render(R + '/render.jpg', scene=sc)
d = open(R + '/render.jpg', 'rb').read(); i = d.find(b'ICC_PROFILE\x00'); print('save_render ICC sequence number', d[i + 12], 'of', d[i + 13])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(); p = bpy.context.object; p.data.uv_layers.remove(p.data.uv_layers[0])
bpy.ops.mesh.primitive_plane_add(location=(0, 0, 2))
bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active = p; bpy.ops.object.join()
u = p.data.uv_layers; print('after join: active_index', u.active_index, 'active_render_index', u.active_render_index)
