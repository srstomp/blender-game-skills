# Reference repo: arjun988/blender-skills

Source: https://github.com/arjun988/blender-skills, commit `904f095` (2026-11-06), MIT. Cloned and read 2026-12-05; claims tested on Blender 5.3.0 (build 2026-11-10) and Godot 4.7.2.

## What it is

- 94 skill folders under `.claude/skills` (plus a shared `references/` folder), mirrored in `.cursor/skills`; plugin manifests in `.claude-plugin/`; `.mcp.json` wiring the community Blender MCP server (https://github.com/ahujasid/blender-mcp).
- The README sells it as "your Senior Technical Art team" for Cursor, Claude Code, Kiro and Codex (README.md, top section).
- Runnable code in the whole pack: **6 fenced Python blocks, 11 lines that mention `bpy.`**, all in `references/mcp-tools.md` and `references/mcp-integration.md` (create a collection, rename, apply transforms, merge by distance, one FBX export call). `grep -rn 'bpy\.' .claude/skills` → 11 hits. No scripts, no validators, no tests, no evaluation anywhere in the skill tree. The earlier 3-of-94 read ("prose checklists") holds for the whole pack.
- Validation is a markdown checklist (`references/validation-checklist.md`, ~70 checkboxes) that the agent ticks itself. Nothing measures triangle count, scale, pivot or naming.

## What is good

- Sensible topic map for game asset work: export, collision, LOD, UV, naming, budgets, engine-specific export pages.
- `godot-export` and `export-pipeline` correctly say "Apply Modifiers: ON" and "Prefer GLB". That matters: in Blender 5.3 `export_apply` defaults to `False` (introspected), and a cube with a 4× Array modifier exports as 24 vertices with defaults and 96 with `export_apply=True` (tested, `scratchpad/claims/pit.py`).
- Points at licence checks for Poly Haven downloads.

## What is thin

- Engine pages are 6–10 bullets ("Verify in Godot: [ ] Scale"); `godot-export/references/godot-checklist.md` is six checkboxes. No Godot import hints, no import options, no mention of Godot's automatic LOD generation.
- No exporter parameter names for 5.x (vertex colour modes, `export_apply`, image format/WebP, collection export), so the agent still guesses the API.
- About half the skills are genre/mood/style pages under 1.1 KB whose reference files are ~100 bytes: they add trigger noise, not knowledge.
- Polycount budgets (`references/polycount-budgets.md`) are "AAA-informed defaults" with no source.

## What is wrong (tested)

Test: one GLB from Blender 5.3 with cubes named per the repo's conventions, imported headless in Godot 4.7.2, scene tree dumped (`scratchpad/claims/make.py`, `godotproj/dump.gd`).

| Repo claim | Where | Result in Godot 4.7.2 |
|---|---|---|
| Godot collision meshes named `COL_` / `UCX_` | `godot-export/SKILL.md` "Hierarchy"; `collision-proxy/references/engine-naming.md` ("Godot: `COL_`") | `COL_Crate` and `UCX_Crate` import as plain visible `MeshInstance3D`, no collision. Godot needs the suffix hints: `Crate-col` → MeshInstance3D + StaticBody3D + CollisionShape3D; `Crate-colonly` → StaticBody3D + CollisionShape3D only (hint list: https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.html). Following the repo ships a visible duplicate box and no collider. |
| LOD chain by naming `SM_Asset_LOD0/1/2` | `lod-pipeline/SKILL.md`, `export-pipeline` Unreal note | In Godot both `SM_Rock_LOD0` and `SM_Rock_LOD1` import as separate visible meshes; Godot generates LODs itself at import (https://docs.godotengine.org/en/stable/tutorials/3d/mesh_lod.html). Manual LOD naming is an Unreal/Unity convention the skill presents as general. |
| Unreal collision "Import `SM_*_COL` as UCX/UBX" | `export-pipeline/references/engine-import.md` | Contradicts the repo's own `collision-proxy` page (`UCX_SM_Name_##`). Unreal's auto-association is by `UCX_/UBX_/USP_/UCP_` prefix (https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine). Not run in Unreal (not installed). |
| `COL_` prefix for collections *and* for collision meshes | `references/validation-checklist.md` ("Collision meshes in `COL_Collision`"), `lod-pipeline` (`COL_LODs_[Asset]`), `export-pipeline` ("Select `COL_Export` collection") | Internal inconsistency: the same prefix means "collection" and "collision". |
| Unreal "may need 0.01 export scale" | `export-pipeline` | Hedge without a rule. Not tested (no Unreal here); flagged as unverified, not wrong. |

## Verdict on the reference

Breadth with no proof. Its weakest point is exactly where agents fail silently: the file exports, but the engine gets the wrong thing (a visible collision box, two LOD meshes, unapplied modifiers). Nothing in the pack would catch that, because nothing in it runs. A pack that ships the checks, not the checklist, is a real gap; whether agents need it is the baseline's question (`research/baseline.md`).
