# Exports a 1024x1024 image-textured plane to GLB with JPEG textures, then writes the embedded JPEG
# (and a copy with the ICC sequence byte set to 1) next to the GLB.
import bpy, sys, json, struct
out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add(); ob = bpy.context.object
img = bpy.data.images.new('tex', 1024, 1024); img.pixels[:] = [0.5, 0.2, 0.1, 1.0] * (1024 * 1024)
mat = bpy.data.materials.new('M'); mat.use_nodes = True
t = mat.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img
mat.node_tree.links.new(t.outputs['Color'], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
ob.data.materials.append(mat)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_image_format='JPEG')
b = open(out, 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + jl])
bv = j['bufferViews'][j['images'][0]['bufferView']]; base = 20 + jl + 8
jpg = b[base + bv.get('byteOffset', 0): base + bv.get('byteOffset', 0) + bv['byteLength']]
open(out + '.jpg', 'wb').write(jpg)
i = jpg.find(b'ICC_PROFILE\x00'); print('mimeType', j['images'][0]['mimeType'], 'ICC sequence number', jpg[i + 12], 'of', jpg[i + 13])
p = bytearray(jpg); p[i + 12] = 1; open(out + '.seq1.jpg', 'wb').write(bytes(p))
