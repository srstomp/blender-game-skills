# Technical research: Blender → engine-ready assets, and the Claude Code skill format

Lane: technical. Date: 2026-12-05. Blender 5.3.0 (hash 02f0899d78e3) was introspected headlessly. Where a claim says **[local]**, it was verified on this machine by running `Blender -b --factory-startup` with the scripts kept in `/private/tmp/claude-501/-Users-steve-Projects-blender-game-skills/fc426942-bbac-439d-8ef1-7317553dfc86/scratchpad/technical/` (`introspect.py`, `exptest.py`, `texttest.py`, `pitfalltest.py`, `vctest.py`; the full parameter dump is in `introspect.txt` there). Godot was not run. Every other claim carries its source URL.

---

## 1. Blender glTF exporter (5.3)

**Operator:** `bpy.ops.export_scene.gltf`. The bundled add-on is `io_scene_gltf2` v5.3.43, a core add-on since 4.2 ([4.2 notes](https://developer.blender.org/docs/release_notes/4.2/pipeline_assets_io/)). **[local]** It has about 120 RNA properties. `export_format` is a dynamic enum, so introspection shows it as empty. Its source defines `GLB`, `GLTF_SEPARATE`, and `GLTF_EMBEDDED`. The last appears only if the add-on preference `allow_embedded_format` is on.

### Game-relevant parameters (names and defaults verified by introspection) [local]

| Concern | Parameter (default) | Notes |
|---|---|---|
| Container | `export_format` (`GLB`) | `GLTF_SEPARATE` writes .gltf + .bin + textures. `export_texture_dir` and `export_keep_originals` apply to Separate only ([manual](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html)). |
| Modifiers | `export_apply` (**False**) | Tooltip: "Apply modifiers (excluding Armatures)… WARNING: prevents exporting shape keys". **[local]** A cube with a Bevel modifier exported with 24 vertices by default and 96 with `export_apply=True`. Modifiers are **not** applied unless you ask. |
| Axis | `export_yup` (True) | glTF is +Y up, +Z forward, meters ([spec §3.4](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)). |
| Scope | `use_selection`, `use_visible`, `use_renderable`, `use_active_collection` (+ `use_active_collection_with_nested`), `use_active_scene`, `collection` (str), `collection_center_mode` (`WORLD_ORIGIN` / `CENTER_MASS` / `OBJECT_POSITION` / `INSTANCE_OFFSET`) | Collection export arrived in 4.2 ([4.2 notes](https://developer.blender.org/docs/release_notes/4.2/pipeline_assets_io/)). 5.3 added new collection-exporter center options ([5.3 notes](https://developer.blender.org/docs/release_notes/5.3/pipeline_io/)). |
| Materials | `export_materials` (`EXPORT` / `PLACEHOLDER` / `VIEWPORT` / `NONE`) | `PLACEHOLDER` keeps material slots without shaders. Useful when the engine assigns materials. |
| Images | `export_image_format` (`AUTO` / `JPEG` / `WEBP` / `NONE`), `export_image_quality` (75), `export_jpeg_quality` (75) | `AUTO` keeps PNG as PNG and JPEG as JPEG, and converts everything else to PNG. **[local]** `WEBP` adds `EXT_texture_webp` to **extensionsRequired**, so a loader without WebP support cannot open the file. |
| Compressed textures | `export_image_add_compressed_images`, `export_compressed_images_type` (`WEBP` / `KTX2`), `export_compressed_images_fallback`, `export_use_ktx_compression` (Zstd, UASTC non-color), `export_ktx_zstd_level` | KTX2 / `KHR_texture_basisu` export is new in 5.3 ([5.3 notes](https://developer.blender.org/docs/release_notes/5.3/pipeline_io/)). It goes through a bundled `bf_intern_ktx_bridge` library, with no external tool needed. **[local]** KTX2 export produced a ktx2 image plus a PNG fallback. In my test the PNG was written even with `export_compressed_images_fallback=False`. |
| Draco | `export_draco_mesh_compression_enable` (False), `_level` (6), position/normal/texcoord/color/generic quantization (14/10/12/10/12) | **[local]** `is_draco_available()` returned True. Output used `KHR_draco_mesh_compression`. |
| Meshopt | `export_meshopt_compression_enable` (False), `export_meshopt_extension` (`EXT_meshopt_compression` / `KHR_meshopt_compression`) | New in 5.2 ([5.2 notes](https://developer.blender.org/docs/release_notes/5.2/pipeline_io/)). **[local]** Both variants exported. |
| gltfpack | `export_use_gltfpack` plus `export_gltfpack_*` (tc, tq, si, sa, slb, vp, vt, vn, vc, vpi, noq, kn) | Needs an external gltfpack binary set in the add-on preference `gltfpack_path_ui`. The panel is hidden until that path is set (source `__init__.py` l.1488). |
| Mesh data | `export_texcoords`, `export_normals` (True), `export_tangents` (False), `export_attributes` (False; only attributes whose names start with `_`), `use_mesh_edges` / `use_mesh_vertices` (False), `export_shared_accessors`, `export_gn_mesh` (experimental), `export_gpu_instances` (`EXT_mesh_gpu_instancing`) | Quads and n-gons are triangulated on export. Split UVs and sharp edges raise the vertex count ([manual, Meshes](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html)). |
| Vertex color | `export_vertex_color` (`MATERIAL` / `ACTIVE` / `NAME` / `NONE`), `export_vertex_color_name` ("Color"), `export_all_vertex_colors` (True), `export_active_vertex_color_when_no_material` (True) | See the COLOR_0 note below. |
| Shape keys | `export_morph`, `export_morph_normal` (True), `export_morph_tangent`, `export_morph_animation`, `export_morph_reset_sk_data`, `export_try_sparse_sk`, `export_try_omit_sparse_sk` | Shape keys are lost when `export_apply=True`. |
| Skinning | `export_skins`, `export_influence_nb` (4), `export_all_influences`, `export_def_bones` (False), `export_leaf_bone` (False), `export_rest_position_armature` (True), `export_armature_object_remove`, `export_hierarchy_flatten_bones` | The manual warns that models "may appear incorrectly in many viewers with value different to 4 or 8" influences ([manual](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html)). |
| Animation | `export_animations` (True), `export_animation_mode` (`ACTIONS` / `ACTIVE_ACTIONS` / `BROADCAST` / `NLA_TRACKS` / `SCENE`), `export_force_sampling` (True), `export_frame_step` (1), `export_frame_range`, `export_anim_slide_to_zero`, `export_negative_frame`, `export_bake_animation`, `export_merge_animation` (`ACTION` / `NLA_TRACK` / `NONE`), `export_anim_single_armature`, `export_reset_pose_bones`, `export_optimize_animation_size`, `export_pointer_animation`, `export_convert_animation_pointer`, `export_action_filter` | See the modes below. |
| Extras / lights / cameras | `export_extras` (**False**), `export_lights` (**False**), `export_cameras` (**False**), `export_import_convert_lighting_mode` (`SPEC` / `COMPAT` / `RAW`) | **[local]** The custom property `game_tag="crate"` became `nodes[0].extras` only with `export_extras=True`. |
| Misc | `export_copyright`, `will_save_settings`, `export_loglevel`, `export_hierarchy_full_collections`, `export_original_specular` | |

**Vertex color / COLOR_0.** In 4.1 and earlier, the active color layer was always exported. 4.2 tied export to material usage and added an "export even if not used in material" option ([4.2 notes](https://developer.blender.org/docs/release_notes/4.2/pipeline_assets_io/)). 4.5 added export by name ([4.5 notes](https://developer.blender.org/docs/release_notes/4.5/pipeline_assets_io/)). 5.2 and 5.3 carry further vertex-color fixes ([5.2](https://developer.blender.org/docs/release_notes/5.2/pipeline_io/), [5.3](https://developer.blender.org/docs/release_notes/5.3/pipeline_io/)). The manual calls `MATERIAL` "the most accurate regarding glTF specification" ([manual, Vertex Color](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html)). The `export_all_vertex_colors` tooltip says: "If no Vertex Color is used in the mesh materials, a fake COLOR_0 will be created".

**[local]** A cube had a red "Paint" layer and a material that did not use it. Results:
- **Defaults:** `COLOR_0` was all-white (a placeholder) and the red paint went to `COLOR_1`.
- **`export_vertex_color='ACTIVE'`:** the red paint went to `COLOR_0`.
- **Color Attribute node wired into Base Color:** the red paint went to `COLOR_0`, as float.

This matters because the spec makes COLOR_0 a multiplier on base color, and clients only SHOULD support one vertex color set ([spec §3.7.2.1](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)). A vertex-color-painted low-poly asset exported with defaults will look unpainted in engines.

**Animation modes** ([manual, Animations](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html)):
- `ACTIONS` (the default) exports the active action plus actions stashed on NLA tracks. Unstashed actions are dropped: "If you have multiple actions you want to export, make sure they are stashed!" The manual calls this mode useful for a game character's animation library.
- Since 4.4, with slotted actions, tracks merge by action rather than by name.
- Only Object TRS, pose bones, and shape-key values animate. Physics, light, and material animation is ignored unless the experimental Animation Pointer is used.
- "Only Actions (default) and Active Actions merged mode can handle not sampled animations."

**Materials** ([manual, Materials](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html)):
- Only Principled BSDF metal/rough and an unlit trick (a camera-ray mix that avoids the Principled BSDF) are exported.
- Image Texture nodes must feed the sockets directly. Optional Math or Mix "factor" nodes are recognized.
- Normal maps must go through a Normal Map node in Tangent Space. For anything else, the manual says to bake a tangent-space normal map in Cycles.
- `KHR_texture_transform` comes from a Mapping node. Point type is recommended. Supported: X/Y location, Z rotation, X/Y scale.
- UDIMs are split into one image per tile.
- Area lights and World lighting are ignored.

**Export extensions (manual list):** `KHR_draco_mesh_compression`, `KHR_lights_punctual`, `KHR_materials_{clearcoat, transmission, unlit, emissive_strength, volume, sheen, specular, anisotropy, dispersion, ior, variants}`, `KHR_texture_transform`, `EXT_mesh_gpu_instancing`, `EXT_meshopt_compression`, `KHR_meshopt_compression`, `KHR_animation_pointer`, `EXT_texture_webp`, `KHR_texture_basisu` ([manual, Extensions](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html)). **[local]** The add-on source also references `KHR_materials_iridescence`, `KHR_node_visibility`, and `KHR_mesh_quantization`.

---

## 2. FBX and USD/USDZ export

### FBX

**Operators.** Only the legacy Python exporter `bpy.ops.export_scene.fbx` exists (add-on `io_scene_fbx` v5.15.0) **[local]**. The C++ ufbx importer, `bpy.ops.wm.fbx_import`, has been the default importer since 5.0 ([5.0 notes](https://developer.blender.org/docs/release_notes/5.0/pipeline_io/)). There is no C++ exporter. **[local]** `bpy.ops.wm` exposes `fbx_import` but no `fbx_export`. Collada import and export were removed in 5.0 ([5.0 notes](https://developer.blender.org/docs/release_notes/5.0/pipeline_io/)).

**Key parameters [local]:**
- `global_scale` (1.0), `apply_unit_scale` (True)
- `apply_scale_options` (`FBX_SCALE_NONE` "All Local" / `FBX_SCALE_UNITS` / `FBX_SCALE_CUSTOM` / `FBX_SCALE_ALL`)
- `axis_forward` (`-Z`), `axis_up` (`Y`), `use_space_transform` (True), `bake_space_transform` (False)
- `use_mesh_modifiers` (True; unlike glTF, modifiers are applied by default)
- `mesh_smooth_type` (`OFF` "Normals Only" / `FACE` / `EDGE` / `SMOOTH_GROUP`), `use_tspace`, `use_triangles`, `use_custom_props`
- `add_leaf_bones` (**True**), `primary_bone_axis` / `secondary_bone_axis` (Y / X), `use_armature_deform_only`
- `bake_anim*`, `path_mode`, `embed_textures`, `batch_mode`

**Pitfalls:**
- **Scale / units.** The `apply_scale_options` tooltip says Blender "uses FBX scale to detect units on import, but many other applications do not handle the same way". The familiar symptom is Blender objects arriving in Unity at 100× scale with a −90° X rotation. Community fixes: set Apply Scalings to "FBX Units Scale" or "FBX All", or use Apply Transform ([Unity forum](https://discussions.unity.com/t/imported-models-from-blender-2-77-are-scaled-x100-in-unity-5-3/167005), [Katsbits](https://www.katsbits.com/codex/unity-blender-fbx-scale)). These are folklore-grade sources, not vendor documentation.
- **`bake_space_transform` ("Apply Transform").** The tooltip says: "experimental option, use at own risk, known to be broken with armatures/animations". The 5.3 manual describes the option differently, as applying object LocRotScale to the mesh ([manual](https://docs.blender.org/manual/en/5.3/addons/import_export/scene_fbx.html)). The two disagree, so trust the code.
- **Leaf bones.** `add_leaf_bones=True` appends an extra `_end` bone to every chain ("use this when you intend to edit the armature from exported data"). For engine export it is normally turned off.
- **Bone axis.** "FBX bones seem to be -X aligned, Blender's are Y aligned" ([manual](https://docs.blender.org/manual/en/5.3/addons/import_export/scene_fbx.html)).
- **Smoothing.** The default `OFF` writes custom normals only. Unity says "Importing blend shape normals requires smoothing groups in the FBX file" ([Unity Model tab](https://docs.unity.com/en-us/engine/current/manual/assets-and-media/asset-types/models/importing/fbximporter-model)). Choose `FACE` or `SMOOTH_GROUP` when the target needs smoothing groups.
- **Stale manual text.** The manual's Compatibility section still lists vertex shape keys as missing. 5.1 notes say the exporter "now also exports shapekey normals" ([5.1 notes](https://developer.blender.org/docs/release_notes/5.1/pipeline_io/)), which implies shape keys are exported.

### USD / USDZ

**Operator:** `bpy.ops.wm.usd_export` **[local]**. Writing to a `.usdz` extension produces the zip package ([manual](https://docs.blender.org/manual/en/5.3/files/import_export/usd.html)).

**AR-relevant parameters [local]:**
- `generate_preview_surface` (True), `generate_materialx_network` (False)
- `convert_orientation` (False) with `export_global_forward_selection` / `export_global_up_selection` (`NEGATIVE_Z` / `Y`)
- `convert_scene_units` (`METERS`), `meters_per_unit`
- `usdz_downscale_size` (`KEEP` / 256–4096 / `CUSTOM`)
- `triangulate_meshes`, `export_textures_mode` (`NEW`), `rename_uvmaps` (True; the active UV map becomes `st` ([4.2 notes](https://developer.blender.org/docs/release_notes/4.2/pipeline_assets_io/)))
- `export_armatures`, `export_shapekeys`, `only_deform_bones`, `accessibility_label` / `accessibility_description`, `export_custom_properties`

**Material limits.** Preview Surface conversion supports "only simple node trees containing Diffuse BSDF, Principled BSDF, Image Textures, UVMap, and Separate RGB nodes". Alpha clip needs the same Round or `1-(a<t)` Math trick as glTF. UDIMs cannot go into a USDZ ([manual](https://docs.blender.org/manual/en/5.3/files/import_export/usd.html)).

**USDZ container rules:** an uncompressed, unencrypted zip, with file data 64-byte aligned. Allowed types are usda/usdc/usd/usdz, png/jpeg/exr/avif, and m4a/mp3/wav. The first file must be a native USD layer. `usdzip --arkitAsset` and `usdchecker --arkit` enforce the restricted iOS subset ([OpenUSD spec](https://openusd.org/release/spec_usdz.html)).

**Apple renderers** ([Validating feature support](https://developer.apple.com/documentation/usd/validating-usd-files)):
- RealityKit is what AR Quick Look uses, according to an Apple engineer ([forum](https://developer.apple.com/forums/thread/693867)).
- Supported: Preview Surface, skeletons, skeletal animation, blend shapes, vertex colors.
- Not supported: double-sided meshes, vertex animation, scene lights, Draco.
- Partial: one packed texture per material, one `UsdTransform2d`, two UV sets.

**Apple size guidance:** 100K polygons, one set of 2048² textures, and 10 s of animation. An Apple staff answer says these are "still what we recommend" so that devices down to iPhone 7 work ([forum](https://developer.apple.com/forums/thread/693867)).

---

## 3. Engine import requirements

### Godot 4.7 (docs match the installed 4.7.2)

**Format.** glTF 2.0 is "(recommended)".

**`.blend` import:**
- Godot runs Blender's glTF exporter in the background and needs Blender 3.0+ (3.5+ recommended).
- The Blender path is set under Editor Settings → Filesystem → Import → Blender → Blender Path.
- Every team member needs Blender installed.

**FBX** uses ufbx by default for files added in 4.3+. Collada is discouraged ([Available formats](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html)).

**Blender-specific advice from that page:**
- Turn on "Export Deformation Bones Only" when using shape keys, or shading will be wrong.
- Blender's backface-culling-off default makes Godot materials double-sided.

**Units and axes:**
- "1 unit being equal to 1 meter" ([Intro to 3D](https://docs.godotengine.org/en/stable/tutorials/3d/introduction_to_3d.html)).
- Y-up and right-handed. Characters should face +Z, which in Blender means −Y is the front.
- "apply the object transform… before exporting".
- Triangulate in the DCC rather than relying on import, because n-gon results "may be unpredictable".
- Reset skeletons to the rest pose before export ([Model export considerations](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/model_export_considerations.html)).

**Name-suffix hints.** These are case-insensitive and accept `-`, `_`, or `$` separators ([Node type customization](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.html)):

| Suffix | Effect |
|---|---|
| `-noimp` | Remove node or animation at import |
| `-col` / `-convcol` | Keep mesh and add a static body with a trimesh / convex shape |
| `-colonly` / `-convcolonly` | Replace the mesh with a static body (trimesh / convex decomposition). Empty draw types map to shapes for Collada only. |
| `-occ` / `-occonly` | Occluder3D, keeping / removing the mesh |
| `-navmesh` | NavigationMesh (removes the mesh) |
| `-rigid`, `-vehicle`, `-wheel` | RigidBody3D, VehicleBody3D, VehicleWheel3D |
| `loop` / `cycle` (prefix or suffix, no hyphen needed) | Animation imports with looping |
| `-alpha`, `-vcol` | Material transparency / vertex color as albedo |

These can be disabled with `nodes/use_node_type_suffixes` and `nodes/use_name_suffixes`.

**LOD.** On by default for glTF, .blend, and FBX, generated with meshoptimizer. It "may occasionally introduce rendering issues (especially in skinned meshes)". Hand-made LOD chains should use visibility ranges (HLOD) instead ([Mesh LOD](https://docs.godotengine.org/en/stable/tutorials/3d/mesh_lod.html)).

**`.import` option names** ([ResourceImporterScene](https://docs.godotengine.org/en/stable/classes/class_resourceimporterscene.html)):
- `nodes/root_type`, `nodes/root_scale` (1.0), `nodes/apply_root_scale` (true)
- `meshes/ensure_tangents` (true), `meshes/generate_lods` (true), `meshes/create_shadow_meshes` (true), `meshes/light_baking`, `meshes/lightmap_texel_size` (0.2)
- `animation/fps` (30), `animation/trimming`, `animation/remove_immutable_tracks` (true)
- `import_script/path`, `_subresources`

The dock also offers Extract Textures and Blender Export Materials ([Import configuration](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/import_configuration.html)).

**Extension support (inferred, not run).** **[local, `strings` on the Godot 4.7.2 binary]** The binary contains these extension names:
- `KHR_texture_transform`, `KHR_texture_basisu`, `EXT_texture_webp`
- `KHR_lights_punctual`, `KHR_materials_emissive_strength`, `KHR_materials_unlit`, `KHR_materials_pbrSpecularGlossiness`
- `KHR_animation_pointer`, `KHR_node_visibility`
- `KHR_collision_shapes`, `KHR_physics_rigid_bodies`, and `OMI_physics_*`

It contains **no** string for `KHR_draco_mesh_compression`, `EXT/KHR_meshopt_compression`, `KHR_mesh_quantization`, or `EXT_mesh_gpu_instancing`. Treat Draco and meshopt as **unsupported in Godot** until the Godot lane confirms by importing a file.

### Unity (Manual 6000.6)

**Units.** "Unity's physics system expects 1 m in the game world to be 1 unit in the imported file" ([Model tab](https://docs.unity.com/en-us/engine/current/manual/assets-and-media/asset-types/models/importing/fbximporter-model)).

**Model tab options (same page):**
- Scale Factor, Convert Units
- Bake Axis Conversion: "Bakes the results of axis conversion directly into… vertex or animation data… Disable this property to compensate the Transform component of the root GameObject"
- Normals: Import / Calculate, with Mikktspace tangents
- Weld Vertices, Index Format (Auto 16/32-bit), Generate Lightmap UVs, Generate Colliders
- Keep Quads (n-gons are always triangulated)

**glTF** goes through the glTFast package (6.0.1 docs) ([glTFast features](https://docs.unity3d.com/Packages/com.unity.cloud.gltfast@6.0/manual/features.html)):
- Supports Draco, meshopt (needs a separate package), KTX2/basisu, texture transform, unlit, and lights.
- **`EXT_texture_webp` "will not become supported (prefer KTX/basisu)"**.
- Up to eight UV sets import, but its shaders use two.
- Animation works only through the legacy Animation system.

### Unreal Engine (docs 5.9)

**Units.** The importer's Convert Scene Unit rescales "to UE's unit of measure, centimeters". Other options: Convert Scene / Force Front XAxis, Import Uniform Scale, Normal Import Method (Compute discards smoothing groups and normals), MikkTSpace, Import Mesh LODs, Auto Generate Collision (skipped if custom collision is present), One Convex Hull per UCX ([FBX import options](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-import-options-reference-in-unreal-engine)).

**Static mesh naming conventions** ([FBX Static Mesh Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine)):

| Prefix | Rule |
|---|---|
| `UBX_<Mesh>_##` | Box. Do not move its vertices. |
| `UCP_<Mesh>_##` | Capsule |
| `USP_<Mesh>_##` | Sphere, about 8 segments |
| `UCX_<Mesh>_##` | Any closed convex hull. Leave gaps between hulls. |
| `SOCKET_<Mesh>_##` | Empty or helper object used as a socket |

Rules from the same page:
- `<Mesh>` "must be identical to the name of the render mesh".
- Spheres and boxes fail on non-uniformly scaled meshes.
- With several meshes in one file, "only the first mesh's collision will be imported".
- Meshes that carry sockets need one FBX each.
- The pivot is the DCC origin (0,0,0). Build at the origin.

**glTF** imports through the Interchange pipeline, as single assets or as a scene via Import Into Level ([glTF import](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-gltf-files-into-unreal-engine)). That page does not say whether UCX_ or SOCKET_ conventions apply to glTF. See the Unverified list.

---

## 4. glTF pitfalls for game assets

| Pitfall | What happens | Evidence |
|---|---|---|
| Modifiers not applied | `export_apply` defaults to False, so Bevel, Mirror, Subsurf, etc. silently vanish. Turning it on drops shape keys. | [local]; tooltip |
| Unapplied rotation / scale | The exporter writes node TRS faithfully. Godot asks for applied transforms. Unreal box and sphere collision breaks under non-uniform scale. | [Godot](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/model_export_considerations.html), [UE](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine) |
| Negative scale | **[local]** Blender scale (−2,1,1) was written as node scale [−2,−1,−1]. The spec says a negative determinant flips the winding to clockwise, so correct rendering depends on the importer honoring that. Apply the scale and recalculate normals. | [spec §3.7.4](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) |
| Flipped normals masked | Blender's default backface-culling-off becomes glTF `doubleSided`, and Godot then disables culling, so inverted faces look fine until someone enables culling. | [manual](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html), [Godot](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html) |
| Non-manifold / degenerate geometry | No exporter option checks for it (none among the 5.3 parameters [local]). The validator reports degenerate triangles only as Information (`ACCESSOR_INDEX_TRIANGLE_DEGENERATE`). | [ISSUES.md](https://github.com/KhronosGroup/glTF-Validator/blob/main/ISSUES.md) |
| Missing UVs | **[local]** A plane with no UV map exported without `TEXCOORD_0` and with no warning. A normal-mapped material without tangents and normal texture gives the validator error `MESH_PRIMITIVE_NO_TANGENT_SPACE`. | [ISSUES.md](https://github.com/KhronosGroup/glTF-Validator/blob/main/ISSUES.md) |
| Multiple UV maps | Clients SHOULD support ≥2 sets. Scene Viewer allows exactly 1. glTFast shaders use 2. RealityKit uses 2. Choose UVs per texture with a UV Map node. | [spec](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), [Scene Viewer](https://developers.google.com/ar/develop/scene-viewer), [glTFast](https://docs.unity3d.com/Packages/com.unity.cloud.gltfast@6.0/manual/features.html) |
| Texture embedding / paths | GLB embeds textures. Separate writes relative URIs; absolute or scheme URIs are "less portable". Godot can extract embedded textures on import. | [spec §3.2](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), [Godot import](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/import_configuration.html) |
| Non-power-of-two textures | Legal. Clients SHOULD resize NPOT images on limited platforms when they use repeat wrapping or mipmaps. The validator reports `IMAGE_NPOT_DIMENSIONS` as Information. | [spec §3.8.4.5](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), [sample report](https://github.com/KhronosGroup/glTF-Validator/blob/main/test/base/data/image/npot.gltf.report.json) |
| Alpha modes | The mode is inferred from the Alpha socket: MASK needs a Round or `1-(a<t)` Math node, otherwise any alpha input means BLEND, which sorts badly. Keep BLEND parts separate. | [manual, Alpha Modes](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html) |
| Unsupported node setups | Procedural textures (Noise, Voronoi, and so on), non-tangent normals, and arbitrary node math do not export. Bake them to images (the Cycles Bake panel). | [manual](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html) |
| Vertex colors land in COLOR_1 | Default settings put a white placeholder in COLOR_0. | [local]; §1 |
| Curves / empties | **[local]** A Bezier circle with no bevel exported as an **empty node** without a warning. Text with faces exported as a mesh. | [manual: "curves… must be converted"](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html) |
| Unstashed actions | In `ACTIONS` mode, actions that are not active and not on an NLA track are dropped. Constraint-driven motion needs `export_bake_animation`. | [manual](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html) |
| Sampling | `export_force_sampling=True` bakes curves at `export_frame_step`. Godot re-bakes at `animation/fps`=30. | [Godot import](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/import_configuration.html) |
| Leaf / non-deform bones | glTF `export_leaf_bone` defaults to False, but FBX `add_leaf_bones` defaults to True. Godot needs deform-only bones with shape keys. | [local]; [Godot](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html) |
| Skinned mesh transforms | The validator warns `NODE_SKINNED_MESH_PARENT_TRANSFORMS` / `_LOCAL_TRANSFORMS`, because transforms on a skinned mesh node do nothing. | [ISSUES.md](https://github.com/KhronosGroup/glTF-Validator/blob/main/ISSUES.md) |
| Origin / pivot | The object origin becomes the engine pivot. Unreal says to build at the world origin. Collection export can recenter with `collection_center_mode`. | [UE](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine), [local] |
| Naming | Godot suffixes and Unreal prefixes are name-driven. Blender's `.001` duplicate suffixes break UE's "identical name" rule. Names can now be up to 255 bytes. | [5.0 core notes](https://developer.blender.org/docs/release_notes/5.0/core/) (via search summary) |
| Compression vs target | Draco / meshopt / WebP are written as **required** extensions when enabled. Godot appears to lack Draco and meshopt; glTFast lacks WebP; Apple lacks Draco. | [local]; §3 |

---

## 5. Validating glTF without Node

**Khronos glTF-Validator** ([repo](https://github.com/KhronosGroup/glTF-Validator)):
- Written in Dart and distributed as npm, NuGet, a web app, and native executables built with `dart run grinder exe`.
- The latest binary release is **2.0.0-dev.3.10 (2024-10-22)**, with `linux64`, `macos64`, `win64`, and `web` archives ([release](https://github.com/KhronosGroup/glTF-Validator/releases/tag/2.0.0-dev.3.10)).
- The repo is still active; the last commit was on 2026-11-24 **[local, `gh api`]**.

**macOS arm64 problem [local].** The `macos64` binary is **x86_64-only** (`file`: "Mach-O 64-bit executable x86_64"). It fails with "bad CPU type" on this arm64 Mac because Rosetta 2 is not installed. Options:
1. `softwareupdate --install-rosetta` (needs the user's consent).
2. Install the Dart SDK (it has arm64 builds) and build natively with `dart run grinder exe`.
3. Use the npm or web build (excluded by the brief).

**CLI** ([README](https://github.com/KhronosGroup/glTF-Validator)):
- Usage: `gltf_validator [-o stdout] [-r validate-resources] [-m|-a messages] [-c config.yaml] <file|dir>`.
- By default it writes `<asset>.report.json`.
- It exits non-zero if any error is found.

**Report fields:**
- `issues.{numErrors, numWarnings, numInfos, numHints, messages[], truncated}`
- Each message carries `code`, `severity` (0 = Error, 1 = Warning, 2 = Info, 3 = Hint), `pointer` (a JSON Pointer), and `offset` (GLB only).
- `info` holds `extensionsUsed`/`extensionsRequired`, `resources[].image{width, height, format}`, `drawCallCount`, `totalVertexCount`, `totalTriangleCount`, `maxUVs`, `maxInfluences`, `animationCount`, `materialCount`, `hasSkins`, and `hasMorphTargets`.
- Sources: [schema shipped in the release `docs/validation.schema.json`] and the [sample report](https://github.com/KhronosGroup/glTF-Validator/blob/main/test/base/data/image/npot.gltf.report.json).
- The config YAML supports `max-issues`, `ignore`, `only`, and `override` (severity remapping).

**What it checks:**
- JSON and GLB structure, schema, and references.
- Accessor data: NaN, non-unit quaternions, min/max, weights that don't sum to 1.
- Images (NPOT, format).
- About 180 issue codes ([ISSUES.md](https://github.com/KhronosGroup/glTF-Validator/blob/main/ISSUES.md)).

**What it does not check:**
- Its extension modules are `EXT_texture_webp`, `KHR_animation_pointer`, `KHR_lights_punctual`, `KHR_materials_*`, `KHR_mesh_quantization`, `KHR_node_*`, and `KHR_texture_transform` ([lib/src/ext](https://github.com/KhronosGroup/glTF-Validator/tree/main/lib/src/ext)).
- **Draco, meshopt, and basisu have no module**, so compressed payloads are not validated. They are reported as `UNSUPPORTED_EXTENSION` (Info).
- Validate the uncompressed export, then compress.

**Python alternative: pygltflib** 1.16.5 ([PyPI](https://pypi.org/project/pygltflib/)):
- Reads and writes glTF/GLB.
- Its validator is "experimental" and "only validates a few rules": accessor types, min/max lengths, primitive modes, and bufferView offset/stride/target. It raises on the first failure.
- It does not decode Draco or meshopt.
- It cannot replace the Khronos validator.
- For game-specific checks (triangle count, UV presence, COLOR_0 sanity, extensionsRequired against the target engine, NPOT, node scale ≠ 1), a ~100-line stdlib script that parses the GLB JSON chunk, as done locally in this lane, is enough and dependency-free. Blender's bundled Python can also run it.

---

## 6. Polygon and texture budgets

There are almost no vendor-published **per-asset** budgets for "mobile / web / stylized" games. Most numbers that circulate are folklore. The credible ones are platform-specific:

| Platform | Published guidance | Source |
|---|---|---|
| AR Quick Look (iOS) | 100K polygons, one set of 2048² textures, 10 s animation, targeting down to iPhone 7 | [Apple staff, forum](https://developer.apple.com/forums/thread/693867) |
| Google Scene Viewer (Android AR, glTF) | ≤100K triangles, 30–50K ideal. Textures ≤2048². ≤10 MB (validator errors at 15 MB). ≤10 materials. 1 UV set. ≤254 bones. 4 weights per vertex. Only the first animation plays. No vertex colors or morphs. | [Scene Viewer](https://developers.google.com/ar/develop/scene-viewer) |
| Meta Quest (standalone VR) | 300–500K triangles per **frame** on Quest 1 and 750K–1M on Quest 2: "per-frame totals, not per character" (2021) | [Meta blog](https://developers.meta.com/vr/blog/art-direction-for-all-in-one-vr-performance/) |
| Roblox | Hard limit of 20,000 triangles per mesh. Studio auto-decimates above that. | [Roblox onboarding](https://create.roblox.com/docs/onboarding/artists) |
| Godot | No budget. The default LOD threshold is "1 pixel… perceptually lossless", so auto-LOD softens triangle cost. | [Godot LOD](https://docs.godotengine.org/en/stable/tutorials/3d/mesh_lod.html) |
| Unity | No budget. Keep 16-bit indices (≤65,535 vertices per mesh) "for bandwidth and memory". | [Unity Model tab](https://docs.unity.com/en-us/engine/current/manual/assets-and-media/asset-types/models/importing/fbximporter-model) |

Figures like "a mobile prop should be 500–2,000 tris" or "a stylized hero should be 5–10K" do not come from any vendor this lane found. A skill should express budgets as per-target-profile parameters, such as Scene Viewer or Quest per-frame totals, and not as universal truths.

---

## 7. Claude Code skill and plugin format (current official docs)

**Discovery and precedence** ([Skills](https://code.claude.com/docs/en/skills)):

| Location | Path |
|---|---|
| Enterprise | Managed settings `.claude/skills/` |
| Personal | `~/.claude/skills/<name>/SKILL.md` |
| Project | `.claude/skills/<name>/SKILL.md`, loaded from the start directory up to the repo root |
| Nested | `<subdir>/.claude/skills/`, loaded the first time Claude touches a file there |
| Additional | `--add-dir` directories |
| Plugin | `<plugin>/skills/<name>/SKILL.md`, invoked as `/plugin:skill` |
| claude.ai | Synced account skills |

- Precedence is "Enterprise over personal, and personal over project". Plugin skills are namespaced and never clash.
- `/reload-skills` and live change detection pick up edits.

**Frontmatter** ([Skills](https://code.claude.com/docs/en/skills)). All fields are optional; "Only `description` is recommended". Fields:
- `name` (lowercase, digits, hyphens; defaults to the directory name)
- `description` and `when_to_use` ("combined… truncated at 1,536 characters in the skill listing")
- `argument-hint`, `arguments`
- `disable-model-invocation`, `user-invocable`
- `allowed-tools`, `disallowed-tools`
- `model`, `effort`
- `context: fork`, `agent`, `background`
- `hooks`, `paths` (globs that activate the skill), `shell`
- `metadata`, `license`, `compatibility` (≤500 characters)

Rules:
- Unknown fields are ignored silently.
- Malformed YAML loads the body "with no fields set", so Claude cannot match on the description.
- **Outside Claude Code** (claude.ai, the Skills API), only `name`, `description`, `license`, `compatibility`, `metadata`, and `allowed-tools` are allowed. Other keys are "a hard error".
- The platform best-practices page sets `name` ≤64 characters with no "anthropic" or "claude", and `description` ≤1,024 characters, written in third person ([Best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)).

**Body and files:**
- "Keep `SKILL.md` under 500 lines".
- Reference files are loaded on demand. Scripts are "executed, not loaded" and referenced via `${CLAUDE_SKILL_DIR}`.
- Other substitutions: `$ARGUMENTS`, `$N`, `${CLAUDE_PROJECT_DIR}`, `${CLAUDE_PLUGIN_ROOT}`/`${CLAUDE_PLUGIN_DATA}` (plugins only).
- `` !`cmd` `` injects command output, and a failing command aborts the invocation ([Skills](https://code.claude.com/docs/en/skills)).

**Context cost:**
- "Every skill in the skill listing adds to your context on every turn". The listing budget is 1% of the context window.
- After compaction, the first 5,000 tokens of each invoked skill are re-attached, within a 25,000-token combined budget, so the critical rules go at the top ([Skills](https://code.claude.com/docs/en/skills)).

**Authoring guidance** ([Best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)):
- Keep references one level deep from SKILL.md.
- Give reference files over 100 lines a table of contents.
- Use low-freedom exact scripts for fragile operations.
- Use "Run validator → fix errors → repeat" feedback loops.
- Use plan-validate-execute with verbose validator errors.
- No voodoo constants, no time-sensitive text, and test on Haiku, Sonnet, and Opus.

**Plugin layout** ([Manifest reference](https://code.claude.com/docs/en/plugins-reference)):
- The manifest `.claude-plugin/plugin.json` is optional. Its only required key is `name` (kebab-case; names that pass as Anthropic's own are rejected).
- Optional keys: `version`, `description`, `author`, `license`, `keywords`, `engines.claude-code`, `dependencies`, `userConfig`, `skills` (adds to the default scan), `commands`, `agents`, `hooks`, `mcpServers`, and `experimental.evals`.
- Default directories: `skills/`, `commands/`, `agents/`, `hooks/hooks.json`, `.mcp.json`, `.lsp.json`, `workflows/`, `monitors/monitors.json`.
- `bin/` goes onto the Bash `PATH`, but claude.ai and Cowork won't install a plugin that has `bin/`.
- A plugin-root `CLAUDE.md` is **not** loaded.
- `claude plugin validate [--strict]` checks the manifest and the paths.

**Marketplace** ([Create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces)):
- `.claude-plugin/marketplace.json` requires `name`, `owner`, and `plugins[]`, where each entry has a `name` and a `source`.
- Sources: a relative `./plugins/x`, `github`, `git-subdir`, `url`, `archive`, `npm`, or `command`.
- Users run `claude plugin marketplace add owner/repo` and then `claude plugin install x@marketplace`.
- Keep the entry name and the manifest name identical.

**Evaluation (official, two non-interchangeable tools):**

1. **`claude plugin eval`** ([Plugin evals](https://code.claude.com/docs/en/plugin-evals); present in the installed v2.1.332 **[local]**; needs v2.1.269+).
   - **Case layout:** `evals/<case>/prompt.md`, with frontmatter `max_turns` (10), `timeout_seconds` (300), `runs` (3), `model`, `allowed_tools`, `env` (`EVAL_*` only), and so on, plus `graders/<name>.md`. An optional `case.yaml` has `schema_version: "1.1"`, `name`, `context.scaffold_script` (needs `--scaffold`), `history_file`, and `add_dirs`.
   - **Grader types:** `regex` (target `last_message` / `trace` / `files` / `{source: file, path}` / `mock_calls`), `tool_used` (e.g. `tool: Skill`, `input_match`), `tool_order`, `file_exists`, `llm` (2 of 3 judge votes), and `baseline`. There are "no custom-code graders".
   - **Scoring:** cases run with and without the plugin, and `Δ` = WITH − W/OUT. `tool_used: Skill` graders are unscored in two-arm runs.
   - **Output:** `aggregate-result.json` (`schemaVersion: 1`; `aggregates.overallScore`, `casesPassed`, `meanDelta`, `cases[].aggregates.delta`, `costUsd`).
   - **Gating flags:** `--threshold`, `--max-cost-usd`, `--json`, `--trust-plugin`.
   - **Relevant constraints:**
     - Bash must be granted via `--allow-tools`, and granted shell commands then run in the OS sandbox: "Writes are confined to the run's workspace, your home directory and Claude Code configuration are unreadable".
     - Each run starts in an empty workspace. Personal and project config, CLAUDE.md, and other plugins don't load.
     - An `llm` judge can see PNG/JPEG/GIF/WebP files but refuses other binaries. A render-to-PNG step is therefore how a judge can grade a model visually.
     - Regex over a produced file is the stable grader for long output, for example a validator report or a JSON stats dump.
2. **skill-creator's `evals/evals.json`** (`skill_name`, `evals[{id, prompt, expected_output, files, assertions[]}]`). It produces `grading.json`, `timing.json`, and `benchmark.json` (with-skill vs without-skill pass rate, time, tokens, and delta), plus blind A/B and description tuning ([Skills: Run evals with skill-creator](https://code.claude.com/docs/en/skills), [agentskills.io](https://agentskills.io/skill-creation/evaluating-skills)).

The platform doc's "evaluation-driven development" is: find gaps without a skill, build three scenarios, take a baseline, write minimal instructions, iterate. Its JSON example (`skills`, `query`, `files`, `expected_behavior`) is labeled illustrative, with "no built-in way to run" it ([Best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)). That statement is now superseded in Claude Code by `claude plugin eval`.

---

## Implications

1. **Override the export defaults in a script; don't leave them to prose.** Five 5.3 defaults that bite game assets are `export_apply=False`, `export_extras=False`, `export_vertex_color='MATERIAL'` with `export_all_vertex_colors=True` (white COLOR_0), FBX `add_leaf_bones=True`, and FBX `mesh_smooth_type='OFF'`. A pinned per-engine export script (low freedom) earns its keep more than any other piece.
2. **Make the target engine a required parameter.** It decides compression (Draco and meshopt look unsupported in Godot, WebP is unsupported in glTFast, Apple has no Draco), naming (Godot suffixes vs UE `UCX_`/`SOCKET_` prefixes), units (UE cm vs meters), and smoothing groups.
3. **Run a pre-export lint inside Blender's Python:** applied scale and rotation, negative determinants, UV presence, the Principled BSDF and Image Texture-only node graph, alpha socket mode, unstashed actions, non-mesh objects that will export as empties, origin placement, and `.001` names that break name-matching conventions. The exporter checks none of these.
4. **Run a post-export check that parses the GLB JSON with stdlib Python.** Check triangle and vertex counts, `extensionsRequired` against the target, COLOR_0 content, TEXCOORD count, and NPOT images. This needs no Node or Rosetta. Add the Khronos validator only after solving its arm64 problem (Rosetta or a Dart build), and validate before compressing.
5. **Express budgets as named target profiles** (AR Quick Look, Scene Viewer, Quest per-frame, Roblox 20K per mesh, plus a user-defined profile). Generic mobile and stylized numbers are folklore.
6. **Recommend GLB for Godot over `.blend` import.** `.blend` import makes every teammate install Blender and hides export settings inside Godot. GLB is reproducible and lint-able.
7. **Animation needs one explicit rule:** every clip is an action on its own NLA track (stashed), named with `loop`/`cycle` for Godot looping, exported in `ACTIONS` mode with deform-only bones when shape keys are present.
8. **Skills:** keep each SKILL.md short with critical rules at the top (they survive compaction), put engine-specific details in one-level reference files, ship scripts under `scripts/` and call them via `${CLAUDE_SKILL_DIR}`, and package as a plugin if `claude plugin eval` is used.
9. **Eval design:** use `claude plugin eval` with `regex` graders over a machine-written stats/validator JSON plus `tool_used` graders, and `llm` graders only over rendered PNG thumbnails. Before building the suite, prove that headless Blender runs inside the eval sandbox (home unreadable, writes confined).
10. **Keep the skill set small.** The listing costs context every turn, and descriptions are truncated at 1,536 characters.

## Unverified

- Whether Godot 4.7.2 actually rejects or ignores Draco/meshopt GLBs. This is inferred from binary strings only; the Godot lane should import a sample.
- Whether Unreal's Interchange glTF importer honors `UCX_`/`UBX_`/`SOCKET_` prefixes and LOD naming. No official page says.
- Whether headless Blender (`-b --factory-startup`) runs inside the `claude plugin eval` Bash sandbox. Blender may need to read or write under `~/Library` or a temp directory.
- KTX2 fallback behavior: a PNG fallback appeared with `export_compressed_images_fallback=False`. This rests on one test and may be intended behavior.
- The FBX "Apply Transform" semantics: the tooltip and the 5.3 manual disagree.
- The Blender→Unity FBX scale and rotation fixes, which come from community posts, not Unity or Blender documentation.
- Blender 5.0 name-length change (255 bytes), which comes from a search summary of the 5.0 core notes and was not fetched directly.
- The validator `info` fields beyond the shipped JSON schema (draw calls, triangle counts), which were observed in a repo test report and may change between versions.
- Whether `ACTIVE` vertex-color mode puts the active layer in COLOR_0 when several layers exist and the material uses a different one. Only the single-layer case was tested.
