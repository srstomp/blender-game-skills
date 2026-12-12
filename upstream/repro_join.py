import bpy, sys, json, struct
out = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
# Post: a cube with its UV map removed. Board: a plane with the default UV map and an image texture.
bpy.ops.mesh.primitive_cube_add(); post = bpy.context.object
post.data.uv_layers.remove(post.data.uv_layers[0])
bpy.ops.mesh.primitive_plane_add(location=(0, 0, 2)); board = bpy.context.object
mat = bpy.data.materials.new('Board'); mat.use_nodes = True
tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.new('tex', 8, 8)
mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
board.data.materials.append(mat)
# Join the board into the post (the post is the active object).
bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active = post; bpy.ops.object.join()
uvl = post.data.uv_layers
print('UV layers', [l.name for l in uvl], 'active_render_index', uvl.active_render_index)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB')
b = open(out, 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+jl])
print('RESULT', bpy.app.version_string, [m.get('pbrMetallicRoughness', {}).get('baseColorTexture') for m in j['materials']])
