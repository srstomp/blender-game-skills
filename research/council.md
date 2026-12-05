# Council record (2026-12-05)

Members, independent, same brief (`research/council-brief.md`) and the same research files, not the supervisor's conclusion: **Opus 5.5** (Claude Agent tool), **gpt-6.2-sol** and **gpt-6.2-astra** (Codex CLI, read-only). Fable 5.2 was at its usage limit. Full answers are appended below.

## Verdict: build smaller (3 of 3)

Nobody said "build the pack" and nobody said "do not build". All three said: one skill that imports the exported file in the target and shows the agent what the target received, then a fix-and-rerun loop. All three gave the same reason: the explicitly specified tasks already pass (12/12), the incumbent's prose did not fix the real failures, and every real failure was invisible from inside Blender.

## Where they agree

- **Code, not prose:** a headless Godot import plus a facts dump (node tree, collision bodies, animation names and loop flags, materials and decoded textures, vertex colours, bounds), exiting non-zero with expected-versus-observed values. SKILL.md stays short.
- **The decisive test is against a cheaper alternative.** All three name the same doubt: one sentence ("import it headless in Godot and check") or the bare checker may deliver the whole gain. The eval must include that arm, and if it matches the skill, ship the smaller thing.
- **Judge fixes:** the coin "full turn" check passes a coin that never rotates (sample mid-clip); the lamp check passes swapped swatches between parts (check per part); drop the barrel's invented 3,000-triangle budget; Scene Viewer's allow-list must include `KHR_materials_pbrSpecularGlossiness`, and warning-level limits must not fail an asset.
- **Held-out tasks** that SKILL.md's wording does not mention, to guard against teaching to the judge. Named: a palette prop with a competing colour layer (white `COLOR_0` trap), a two-animation prop, a textured Godot prop (the JPEG bug).
- **Leave out:** modelling/style/genre pages, rigging, sculpting, generic budgets, LOD authoring, an MCP server, our own export presets, Unity/Unreal until tested there.

## Dissent

| Point | Opus 5.5 | gpt-6.2-sol | gpt-6.2-astra |
|---|---|---|---|
| Targets | Godot plus `scene-viewer`, `quick-look`, `web` profiles | Godot only; defer AR until a customer needs it and it can be tested on devices | Godot only; no mobile AR presets |
| Upstream | PR to EL4CTEO: Scene Viewer preset + validator step | Offer the Godot check to EL4CTEO later, if it proves useful | Not mentioned |
| Arms | none, incumbent, skill, skill without script, one-line prompt | none, incumbent, checker + one line, full skill | none, incumbent, checker CLI with help, CLI + skill |
| Runs | ≥10 per failure cell, 3 per guard | 5 per cell | 5 per cell (160 runs) |
| Pre-set bar | ≥ +40 points over none, beat the one-line arm, no guard regressions, cost ≤ 1.5× | ship only if it beats checker-only on held-out variants | same as sol |
| Name | `import-proof` | `swatchdock` | `mesh-receipt` |

## Supervisor's resolution

- **Scope: Godot only** (sol and astra over Opus). The app targets have published rules but no device here to test on, and no customer yet; Opus's profiles stay as a follow-up.
- **Arms:** none; one-line prompt; checker only (script plus a three-line SKILL.md); full skill. The incumbent was already measured in the baseline (round 1 no gain at higher cost; coin 0/2) and is dropped from the final eval to save runs. That is a deviation from all three members; it is recorded here.
- **Bar (fixed before any skill run):** on the held-out failure tasks, pooled pass rate of the shipped arm ≥ none + 40 points, and it must beat every cheaper arm by ≥ 15 points or the cheaper arm ships instead; no guard regressions; median cost ≤ 2× none.
- **Name: `import-proof`** (no GitHub repository with that name on 2026-12-05). Repo folder stays `blender-game-skills` until the owner picks.
- **Model routing:** the brief names gpt-6.2-sol/astra; the global CLAUDE.md table still says gpt-6.1-sol. The brief is newer and the Codex recipe confirms 6.2 works; flagged for the owner.

---

## Opus 5.5 (condensed by the supervisor from the agent's final message; wording kept)

1. **Smaller.** One verification skill, not a pack. (a) Little room for prose: 12/12 explicitly specified runs passed in both arms; the incumbent's 28 skills fixed none of the real failures and raised cost up to 2.8× (Opus crate $0.30 → $0.85). (b) Every real failure had one cause only code fixes: the agent never saw the file as the target sees it (coin loop 3/4 runs, one debatable; mug `KHR_materials_clearcoat` 2/4; Blender 5.3 JPEGs failing in Godot 4.7.2). No agent opened Godot although it was on PATH. Evidence is thin (two conventions at n = 1; "2 UV sets" is only a warning), hence "smaller".
2. **For whom.** An agent exporting to a target it cannot see, when the request depends on an unstated convention (Godot name hints, AR/commerce extension allow-lists, image formats that pass the validator but fail in the engine). Most for Sonnet and short prompts; not when the prompt spells the convention out.
3. **Set.** `verify-in-target` (export, import headless into a named profile — godot, scene-viewer, quick-look, web — print what the target sees, fix, repeat). Plus an upstream PR to EL4CTEO: a `scene-viewer` preset and a glTF-Validator step. Nothing else; the palette rule belongs in the game's own repo.
4. **Code:** Godot headless import + facts dump (tree, bodies/shapes, animation names and loop flags, materials, vertex-colour sets, image decode errors, bounds/origin); glTF-Validator; stdlib GLB JSON parse; OpenUSD validators for USDZ; profile rules as data with published limits only. `eval/tools/check.py` + `inspect_godot.gd` are ~70% of it; strip task specifics. **Prose:** short SKILL.md — run after every export before saying done; how to read facts; failure→fix table (loop suffix, `-colonly`, PNG not JPEG for Godot, no clearcoat for Scene Viewer, stash actions, `export_vertex_color='ACTIVE'`).
5. **Proof.** Failure-class tasks without the convention named, held out from SKILL.md wording: coin, mug, textured Godot prop (JPEG), two-animation prop (unstashed action dropped), vertex-painted prop whose material ignores the colour (white COLOR_0). Guards: crate, door, lamp. Drop the barrel budget. Arms: none; incumbent; our skill; our SKILL.md without the script; one prompt line "import it headless in Godot and check". Sonnet + Opus, ≥10 runs per failure cell, 3 per guard. Use eval/run.sh, not `claude plugin eval` (no custom-code graders; sandbox may block Blender). Bar fixed in advance: ≥ +40 points pooled over none, beat the one-line arm, no guard regressions, median cost ≤ 1.5×. Judge on the spec, prove each check with good/bad assets. Tests to avoid: check.py's coin "full turn" (start/end bounds: a coin that never rotates passes; so does a half turn of a symmetric coin) — sample mid-clip; "the agent ran the script"; "Godot imports the file" alone; Blender re-import; anything reading the agent's report.
6. **Leave out:** modelling, sculpting, rigging, style/genre pages; polycount tables; LOD naming; Unity/Unreal profiles until tested there; an MCP server; our own export presets; VLM render review; Lottie, turntables, `.blend` import; any Draco/meshopt claim about Godot until a file is imported; rewriting glTF-Transform; `COL_`/`UCX_` for Godot.
7. **Name:** `import-proof` (not checked against GitHub).
8. **Doubt:** the value may be one sentence, not a skill — hence the one-line arm. Second: circularity if the skill's checker and the judge share code; keep held-out tasks and judge on the spec.
Errors found: Scene Viewer allow-list omits `KHR_materials_pbrSpecularGlossiness` and the mug fails on warning-level limits; the modifier test is an Array in ref-repo.md and a Bevel in technical.md; citecheck names gpt-6.2-sol while the configured auditor is gpt-6.1-sol; landscape.md calls the niche "occupied", yet the incumbent failed coin 2 of 2.

## gpt-6.2-sol (verbatim)

1. **Smaller.** Build one Claude Code skill for verifying Blender exports in Godot. First, all 12 crate, door, and lamp runs passed, and the MIT incumbent already ships Blender-side QA and export presets. A broad pack would duplicate working tools. Second, target import exposed failures the agent’s Blender checks missed. Only one of four coin runs looped when the GLB was imported on its own, and the reported JPEG failure passed Khronos validation while Godot dropped the texture. One run per task, model, and arm is too little to estimate the improvement.

2. **For developers who repeatedly import agent-made props into a game with established conventions.** The first user is the Godot developer whose shader reads the palette index from vertex-colour R. The skill changes the handoff by checking what Godot actually receives and giving the agent a concrete failure to fix before delivery. The same workflow serves ordinary textured and animated props. Palette encoding belongs in project configuration.

3. **One skill, `verify-godot-asset`.** Read the project’s asset requirements, export the GLB, import it headlessly with the relevant Godot settings, and fix and re-export until the imported asset meets those requirements. Keep it standalone for the first customer. If it proves useful, offer the incumbent its headless Godot check as an optional final step in `blender-export-pipelines`.

4. **Code for export and verification.** Use Blender’s existing exporter with explicit settings where the project requires them. Script the Khronos check, isolated Godot import, and assertions over imported geometry, collision, animation, textures, and vertex data. Report observed and expected values and fail on missing evidence. Keep `SKILL.md` to when to use the skill, where to get the project requirements, how to interpret failures, and how to revise the Blender source and rerun. Read budget, colour channel, quantization, and tolerances from the project.

5. **Proof.** Run each task five times per model and arm on the same two Claude models. Compare four arms with identical prompts, runtime versions, and time limits: no skill, pinned incumbent, checker with a one-line instruction to use it, and full skill. Score final artifacts with an independent harness. Report pass counts, time, and cost by task. Repeat any apparent gain on held-out variants before release.

   - **Coin:** Assert Godot’s imported loop mode and sample rotation through the clip to verify a full turn. Matching endpoint bounds alone would pass a stationary coin. Specify whether a checked-in import sidecar is permitted before grading.
   - **Textured prop:** Include the reported Blender JPEG regression. Require the imported material to have a decodable texture with expected dimensions and nonuniform pixels. Zero Khronos errors alone would pass the reported broken file.
   - **Lamp and crate:** Add a held-out lamp with a competing colour layer. Check imported RGBA values per surface against the intended swatches, plus absence of textures. The current lamp judge would pass a swap of the post and housing swatches because it checks the aggregate set and drops alpha. For the crate, check collision shape and alignment, no visible proxy, and the imported pivot. Validate the judges with fixtures that each violate one requirement. Drop the barrel’s invented 3,000-triangle cap.

6. **Leave out** modelling and style recipes, sculpting, rigging, retopology, generic budgets, automatic LOD authoring, MCP infrastructure, and additional engine or app profiles. Defer AR until a customer needs it and the outputs can be tested in the intended viewers. The current mug judge uses Godot for the GLB and OpenUSD for the USDZ. Its Scene Viewer allow-list also omits `KHR_materials_pbrSpecularGlossiness`, which the citation check found in Google’s validator table.

7. **`swatchdock`**

8. **My biggest doubt:** A project command with one sentence telling the agent to run it may deliver the entire gain. If the checker-only arm matches the full skill on held-out assets, keep the command and skip the plugin.

## gpt-6.2-astra (verbatim)

1. **Smaller.** Build a one-skill pilot. Two results justify that scope. First, all 12 crate, door and palette-lamp runs passed across both models and both arms. A second general Blender authoring pack has no demonstrated advantage on those tasks. Second, only one of four coin deliveries looped when the GLB alone was imported into Godot. One failure used a `.glb.import` sidecar, so the delivery boundary matters. The strongest case for a skill is that it can show the agent what Godot received while the agent still has a chance to repair the asset.

2. **For whom.** A game or app developer who asks an agent for a GLB that must work when dropped into a Godot project. The skill changes the outcome when success depends on importer behavior. A clip can play correctly in Blender and stop after one cycle in Godot. For the owner’s game, the equivalent question is whether each part still carries its assigned swatch after import. Both are properties a script can inspect.

3. **Smallest useful set.** `verify-godot-glb`: import the deliverable into a fresh Godot project, compare the imported scene with the brief, report discrepancies, and rerun after repair. Ship an isolated pilot in its own repo for evaluation. The palette convention belongs in an example supplied to the skill. Other projects can specify their own attributes and expected values.

4. **Code and prose.** Code must stage exactly the files the recipient will get, run a clean headless import, instantiate the scene, and inspect animation tracks and loop modes, mesh surfaces and vertex colours, collisions, and decoded textures as requested. Return expected and observed values with the node or surface that failed, and exit nonzero on mismatch or inspection failure. Prose can explain how to turn a brief into assertions, choose whether sidecars are deliverables, and use a failed assertion to guide a repair. Keep the evaluator’s expected answers outside the agent’s workspace.

5. **Proof.** Use four tasks with an identical brief, tool access and turn budget across arms.

   - A spinning coin delivered as one GLB. Sample its rotation during playback and across the loop boundary in Godot.
   - A textured sign with a known two-colour pattern. Check pixels decoded from the imported surface’s bound texture. Include the documented Blender JPEG failure as a negative fixture.
   - A texture-free palette prop with two Blender colour layers and different swatches assigned to named parts. Check each part’s imported R values and the absence of textures. The original lamp task already passed in every arm.
   - A crate as a regression control. Check dimensions, ground contact, collision shape and absence of a visible proxy.

   Run five fresh sessions per task, per model, per arm using Sonnet and Opus. Compare no skill, pinned EL4CTEO, the checker CLI alone with usage help, and that same CLI with the skill installed: 160 runs. Grade the delivered files independently in Godot. Seed one broken fixture per assertion and confirm it fails for the intended reason. Report task-level passes, time and cost. Publish the skill only if it repeatedly improves delivery over the CLI alone on held-out variants without losing the crate behavior. **Reject `COLOR_0` exists as a test**: a white first layer passes while the shader reads the wrong swatch on every part.

6. **Leave out.** Generic modelling advice, isometric style recipes, universal triangle budgets, additional engines, an MCP server, and mobile AR presets. The barrel’s 3,000-triangle cap came from the evaluator. The mug checker also omits `KHR_materials_pbrSpecularGlossiness` from its Scene Viewer allow-list and treats some advisory limits as failures. Those scores cannot justify a mobile product without a corrected grader and target-device evidence.

7. **Repo/plugin name.** `mesh-receipt`.

8. **Biggest doubt.** The checker may deliver the entire benefit. The baseline had one run per cell and no checker-only arm. If agents given the CLI deliver equally good assets at comparable cost, ship the tool and skip the skill.
