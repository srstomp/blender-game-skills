---
name: import-proof
description: Prove a glTF/GLB exported from Blender works in Godot 4 by importing it headless into a throwaway Godot project and reading what Godot actually built (nodes, collision bodies, animation names, lengths and loop flags, materials and decoded textures, vertex colours, bounds). Use after every Blender export meant for a Godot game, before saying the asset is done.
license: MIT
compatibility: Blender 5.x exporter, Godot 4.x on PATH or in $GODOT, Python 3 (stdlib). Tested on Blender 5.3.0 and Godot 4.7.2.
---

# import-proof

A GLB that looks right in Blender can still be wrong in the engine: an animation that does not loop, a texture Godot cannot decode, a collision box that renders, painted colours the engine never reads. Blender-side checks cannot see any of this. Import the file the way Godot does and compare what it built with what was asked for.

## Loop

1. Export the GLB from Blender.
2. Run:
   ```
   python3 ${CLAUDE_SKILL_DIR}/scripts/godot_facts.py out/asset.glb
   ```
   It takes a few seconds, runs Godot headless with a temporary HOME (the user's Godot settings are untouched), and prints:
   - **PROBLEMS**: always wrong (Godot could not load the file, Godot logged an import error, a texture Godot dropped). Exit code 1 when there are any.
   - **CHECK THESE**: usually wrong, so compare with the brief (a mesh named like a collision proxy that renders with no collision body; a white `COLOR_0` while another colour set holds the painted values). They never change the exit code.
   - **SCENE**: every node Godot created, with triangle counts, bounds in metres (+Y up), materials, textures and vertex colours as Godot stores them.
   - **ANIMATIONS**: each clip's name, length and loop flag, which nodes it moves, and the visible bounds at 0, ¼, ½, ¾ and the end of the clip.
   - **FILE**: size, extensions, image formats, and the animation names inside the file.
3. Go through the brief one requirement at a time and find each in the output: names, sizes, origin and floor contact, triangle budget, materials, colours, every requested animation with its length and loop flag, collision. The file is done only when every requirement is visible in the output and PROBLEMS says none.
4. Fix the source in Blender, re-export, and run it again. Do not stop at a Blender-side re-import: it shows Blender's view, not Godot's.

## Reading the output

- Godot is +Y up, metres. "lowest point y" is floor contact; "centre x, z" is where the origin sits relative to the mesh.
- Vertex colours are shown as Godot stores them, 8 bits per channel. A value written as i/15 can arrive one 8-bit step low (4/15 → 0.2627), so decode indices with rounding, not truncation.
- An animation's "animates" list and its bounds at ¼ and ½ show whether it really moves the way the brief says.
- Godot generates mesh LODs itself on import; no LOD meshes are needed.

## Failure → fix (Blender 5.3 → Godot 4.7.2)

| What import-proof shows | Fix in Blender |
|---|---|
| A clip that should loop says `loop: no` | Name the action with a `-loop` suffix (`spin-loop`; `_loop`, `-cycle`, `_cycle` also work). Godot sets looping and strips the suffix, so the clip is still called `spin`. A `loop`/`cycle` prefix also loops but stays in the name. |
| Texture dropped, Godot logged `Couldn't load image ... image/jpeg` | Colour JPEGs written by Blender 5.3.0 do not decode in Godot 4.7.2 or 4.8-rc2 (fixed in Blender 5.3.1). Upgrade Blender, or export with `export_image_format='WEBP'` (decodes in Godot 4.7.2 and stays small), or keep `'AUTO'` with the image saved or packed as PNG. `'AUTO'` keeps a JPEG source as JPEG, so on its own it is not a fix. |
| A collision proxy is a visible mesh with no body | Name it `<Name>-colonly` (collision only), `-convcolonly` (convex), or name the render mesh `<Name>-col` (mesh plus collider). `COL_` and `UCX_` prefixes mean nothing to Godot. |
| Godot could not load the file and it requires `KHR_draco_mesh_compression` or `EXT_meshopt_compression` | Godot's importer does not read these; export without mesh compression. |
| Mesh looks unchanged by its modifiers (too few triangles, wrong size) | The exporter's `export_apply` defaults to False; pass `export_apply=True`. It also drops shape keys, and Blender will not apply topology-changing modifiers to a mesh that has shape keys, so apply those modifiers before authoring shape keys. |
