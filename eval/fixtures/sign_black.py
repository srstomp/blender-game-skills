# The good sign with its texture multiplied by black: decodes fine, shows nothing. Arg: <out dir> (expects ref3/sign/good there).
import bpy, os, sys
out = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f"{out}/ref3/sign/good/sign.glb")
for m in bpy.data.materials:
    if m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE':
                mix = m.node_tree.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
                mix.inputs[7].default_value = (0, 0, 0, 1)
                m.node_tree.links.new(n.outputs['Color'], mix.inputs[6]); m.node_tree.links.new(mix.outputs[2], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
os.makedirs(f"{out}/ref4/sign/black", exist_ok=True)
bpy.ops.export_scene.gltf(filepath=f"{out}/ref4/sign/black/sign.glb", export_format='GLB', export_image_format='WEBP')
