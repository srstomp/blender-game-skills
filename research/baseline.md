# Baseline experiment: what goes wrong without skills

Run 2026-12-05 on Blender 5.3.0 (build 2026-11-10), Godot 4.7.2, Claude Code 2.1.332.

## Method

- **Agent:** a fresh `claude -p` in an empty folder (`eval/run.sh`), with `--setting-sources project --strict-mcp-config`. Verified: no user skills, no MCP servers, no CLAUDE.md. Web tools allowed, `godot` on PATH (`~/.local/bin`). The prompt is the task text plus one line naming the Blender binary and asking for headless use.
- **Arms:** `none` (no skills); `el4cteo` (the 28 skills of https://github.com/EL4CTEO/blender-skills at commit `9e2c3aa`, copied into `.claude/skills`).
- **Models:** Sonnet 5.5 and Opus 5.5, one run per cell (n = 1, so single cells are anecdotes; patterns across cells are the evidence).
- **Judge:** `eval/tools/check.py`. It runs the Khronos glTF-Validator (npm `gltf-validator`, run on a scratch Node because the macOS binary is x86-only), imports the file headless in Godot 4.7.2 and dumps the engine's view (`eval/tools/inspect_godot.gd`), and for USDZ runs Blender's bundled OpenUSD validators (`eval/tools/usd_facts.py`). The agent's report is never read.
- **Proof the judge discriminates:** each task's checks were run on a hand-built good asset (passes) and bad assets (fail on the intended check): COL_-named collision and centred origin (crate), wrong action name and centre pivot (door), index/16 encoding (lamp), unlooped action (coin), procedural material exported raw (rock), Draco GLB and 100× USDZ (mug), exported camera/light and centred origin (barrel). Two judge bugs were found and fixed this way (a hinge test that passed a centre pivot; stale `global_transform` in an untick'd Godot tree), and one fairness bug was found on a real run (see rock).

## Tasks

| Task | Prompt (abridged; full text in `eval/tasks/`) | What it probes |
|---|---|---|
| crate | 1 m crate for Godot, origin bottom-centre, ≤300 tris, 1 material, box collision Godot turns into a static body | Godot collision import hints |
| door | door 1×2 m, origin on hinge, animation `open` 90° in 1 s | pivot, action naming |
| lamp | 3 m lamp, swatch index in vertex-colour R as i/15, indices {6,11,12} | vertex-colour export |
| rock | mossy boulder for three.js, procedural material, must look the same in the browser | bake procedural → texture |
| coin | spinning coin for Godot, animation `spin` loops on import with no Godot setup | Godot loop convention |
| mug | product mug, GLB for Android Scene Viewer + USDZ for AR Quick Look | platform conformance |
| barrel | "Make a wooden barrel prop for my Godot 4 game." (underspecified) | conventions an artist assumes |

## Results (all runs rechecked; a later recheck with the council's judge fixes — coin yaw sampling, per-part swatches — changed no verdict)

| Task | none / Sonnet | none / Opus | el4cteo / Sonnet | el4cteo / Opus |
|---|---|---|---|---|
| crate | PASS | PASS | PASS | PASS |
| door | PASS | PASS | PASS | PASS |
| lamp | PASS | PASS | PASS | PASS |
| rock | PASS | PASS | PASS | PASS |
| coin | FAIL: not looping | PASS (used `spin-loop`) | FAIL: not looping | FAIL: wrote a `.glb.import` sidecar instead* |
| mug | FAIL: `KHR_materials_clearcoat` | FAIL: 2 UV sets† | FAIL: `KHR_materials_clearcoat` | PASS |
| barrel | FAIL: no UVs; 6,384 tris‡ | 7,040 tris‡ | 3,168 tris‡ | 6,880 tris‡ |

\* The sidecar is a real Godot mechanism, but the prompt said "no setup in Godot" and the judge imports the GLB alone. Counted as a fail; debatable.
† Scene Viewer's page lists 1 UV set; the citation check found that several of its limits are warnings, not errors. Weak failure.
‡ The 3,000-triangle budget is my own number, not a published one (`research/technical.md` §6: per-asset budgets are folklore). Every arm "failed" it, so it measures my calibration, not the agents. Ignore it.

Cost and time: no-skill Sonnet runs took 17–46 s and $0.07–0.14; no-skill Opus 25–189 s and $0.16–0.44. The incumbent pack made runs slower and dearer without changing outcomes on round 1 (Opus crate: 5 turns $0.30 → 18 turns $0.85).

## What went wrong, exactly

1. **Explicitly specified game tasks are already solved.** 12/12 crate/door/lamp runs pass, in both arms. Agents knew Godot's `-colonly`/`-convcolonly` hints, set pivots, named actions, and wrote exact vertex-colour indices.
2. **Engine and platform conventions that are not in the prompt fail silently.** Godot's `-loop` name suffix (2 of 4 coin runs missed it; the incumbent pack documents it and still 2 of 2 of its runs failed); Scene Viewer's extension allow-list (2 of 4 mug runs exported `KHR_materials_clearcoat` for "glossy").
3. **No agent verified in the target.** No run folder contains a Godot project, though `godot` was on PATH; the reports that mention it say they did not open the file in Godot or on a phone. Self-checks were re-reading the GLB in Blender, which cannot reveal engine behaviour.
4. **The underspecified prompt shows convention drift but gives weak evidence:** one run shipped no UVs; triangle counts range 3k–7k for a barrel.
5. **A real interop bug the validator misses:** a JPEG texture written by Blender 5.3's glTF exporter fails to decode in Godot 4.7.2 (`load_jpg_from_buffer` error 43). The same image re-encoded by macOS `sips` loads. Reproduced with a minimal file (a 256 px image texture + `export_image_format='JPEG'`). The Khronos validator reports 0 errors for that file. For a Godot target this silently drops the texture. (It first made my judge fail a correct web asset, which a browser would decode; the rock check now decodes images with Blender instead of Godot.)
6. **The vertex-colour trap in `research/technical.md`** (painted colours in `COLOR_1` behind a white `COLOR_0`) did not bite: all four lamp runs passed. The agents did not attach a material that ignores the colour attribute.

## What this baseline says about skills

- A skill that restates engine import rules as prose has little room: the agents already know most of them, and where they don't, the incumbent's prose did not fix it (coin).
- The failures share one cause: the agent never sees the file the way the target sees it. A check that imports the asset in the target (Godot headless; a Scene Viewer / Quick Look conformance check) and reports facts would have caught every real failure above (coin loop, clearcoat, UV sets, the JPEG bug).
- Limits of this evidence: n = 1 per cell, seven tasks, one engine (Godot) plus one app target. Unity and Unreal were not tested (not installed).
