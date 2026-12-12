# blender-game-skills

Research and evaluation of one question: are Claude Code skills worth building for an agent that makes game and app assets in Blender? Tested on Blender 5.3.0, Godot 4.7.2, Claude Code 2.1.332, Sonnet 5.5 and Opus 5.5; the two failure tasks were re-run on Blender 5.3.1.

## What ships: one skill and one sentence, not a skill pack

- [`skills/import-proof/`](skills/import-proof/): a skill that checks a Blender export in Godot.
- One sentence for the game project's `CLAUDE.md`.

Fresh agents with no skill already handle explicitly stated game requirements: collision import hints, pivots, animation names, vertex-colour indices, baking a procedural material for the web (8 of 8 baseline runs of the crate, door, palette-lamp and mossy-rock tasks, Sonnet and Opus). They fail when success depends on how the engine reads the file, and they never look. Telling them to look fixes most of it:

```markdown
# Assets
After exporting an asset from Blender for this Godot project, import the exported file headless in Godot (`godot` is on PATH) and check that Godot sees what was asked for before saying it is done.
```

Put that in the game project's `CLAUDE.md`. Claude Code loads a project CLAUDE.md only inside a git repository.

| On the two tasks agents fail (16 runs per arm) | Pass | Sonnet median cost / time |
|---|---|---|
| No help | 12.5% | $0.10 / 34 s |
| The sentence, in the prompt | 94% | $0.19 / 92 s |
| The sentence, in CLAUDE.md | 87.5% | $0.20 / 82 s |
| The `import-proof` skill | 100% | $0.12 / 38 s |

The bar set before any skill run said a skill ships only if it beats every simpler option by 15 points. It beat the sentence by 6 and the CLAUDE.md line by 12.5, so on pass rate alone the sentence would be enough. The skill ships anyway (owner decision, 2026-12-05) because it is the cheapest and fastest option that works: about 40% cheaper and twice as fast as the sentence on both models. With the sentence and the skill together, 15 of 16 failure-task runs passed; the one miss was a validator error that Godot tolerates. Full results: [`eval/results/results.md`](eval/results/results.md).

**Re-run on Blender 5.3.1 (2026-12-12): the gap is smaller.** Every sign failure above included a JPEG texture Godot could not decode, a Blender 5.3.0 bug (see below) that 5.3.1 fixes. Thirty-two new runs with the same tasks and judge, on two arms only:

| On Blender 5.3.1 (16 runs per arm) | coin | sign | Pass | Sonnet median cost / time |
|---|---|---|---|---|
| No help | 3/8 | 7/8 | 62.5% | $0.10 / 32 s |
| The sentence, in CLAUDE.md | 7/8 | 8/8 | 94% | $0.17 / 92 s |

Without help, sign now passes 7 of 8; the miss is a board with too little cream, not a missing texture. Coin still fails 5 of 8, because agents leave out the `-loop` name suffix. Four of the six coin failures shipped a `coin.glb.import` sidecar that sets looping instead. The judge counts that as a fail, because the task says "no setup in Godot". If sidecars counted, no help would score 13/16 and the sentence 16/16. The skill was not re-run on 5.3.1, so its 100% above is a 5.3.0 number. Details: [`results.md`](eval/results/results.md#re-run-on-blender-531-2026-12-12).

## The skill: `import-proof`

[`skills/import-proof/`](skills/import-proof/) imports a GLB into a throwaway Godot project, headless and with a temporary `HOME`, and prints what Godot built:
- nodes and collision bodies;
- each animation's name, length and loop flag, plus its bounds through the clip;
- materials, and whether their textures decoded;
- vertex colours and bounds.

It flags what is always wrong and lists a few Blender 5.3 → Godot 4.7.2 fixes. It is Python stdlib plus a GDScript. To use it, copy the folder to `.claude/skills/import-proof/` in your project. It needs Godot 4 on PATH or in `$GODOT`.

## Blender 5.3 → Godot 4.7.2 facts found on the way (each reproduced)

- **JPEG textures:** colour JPEGs written by Blender 5.3.0 (they carry an ICC profile) fail to decode in Godot 4.7.2 and 4.8-rc2 (`load_jpg_from_buffer` error 43), so the imported material has no texture. The Khronos validator passes the file. Cause: Blender 5.3.0 writes the ICC profile marker with sequence number 0, and Godot treats libjpeg-turbo's warning about it as fatal ([godotengine/godot#126124](https://github.com/godotengine/godot/issues/126124)). Blender 5.3.1 fixes the writer ([blender#166788](https://projects.blender.org/blender/blender/issues/166788)). On 5.3.0, use `export_image_format='WEBP'`, or a PNG source with `'AUTO'`.
- **Looping:** Godot loops a clip whose name starts or ends with `loop` or `cycle`. A suffix such as `spin-loop` or `spin_cycle` is stripped on import, so the clip is still called `spin`; a prefix (`loop-spin`) is kept.
- **Compression:** Godot 4.7.2 cannot load GLBs that require Draco or meshopt compression.
- **Collision:** Godot needs suffix hints (`-col`, `-colonly`, `-convcolonly`). `COL_`/`UCX_` prefixes import as visible meshes with no collider, and named `_LOD0/_LOD1` meshes import as duplicates. The reference repo [arjun988/blender-skills](https://github.com/arjun988/blender-skills) teaches both conventions as general practice ([`research/ref-repo.md`](research/ref-repo.md)).
- **Modifiers:** `export_apply` defaults to `False`, so modifiers are silently dropped.
- **Hidden vertex colours:** a material that ignores the colour attribute leaves painted colours in `COLOR_1` behind a white `COLOR_0`, so Godot sees white.
- **Vertex-colour precision:** Godot keeps vertex colours at 8 bits. A byte colour of i/15 can arrive one step low (4/15 → 0.2627), so decode palette indices by rounding.
- **Validator error Godot tolerates:** the exporter writes `texCoord: -1` when no UV map is render-active, for example after joining a UV-mapped object into one without UVs. It fails the Khronos validator but imports in Godot ([KhronosGroup/glTF-Blender-IO#2816](https://github.com/KhronosGroup/glTF-Blender-IO/issues/2816)). Fixed in the exporter that ships with the Blender 5.4 alpha; 5.3.1 still writes it.

## What was left out, and why

- **A broad pack of modelling, style or genre skills:** the agents already pass explicitly specified tasks. An MIT pack with tested scripts already exists ([EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills)); on these tasks it changed no outcome and cost up to 2.8× more ([`research/baseline.md`](research/baseline.md)).
- **App targets (GLB for Android Scene Viewer, USDZ for AR Quick Look):** demand is narrower than games, and there is no device here to test on. Two of three council members said defer. Mug-task data is in the baseline: agents broke Scene Viewer's extension allow-list 2 of 4 times.
- **Unity and Unreal:** not installed, so nothing was tested.

## Repository

- `skills/import-proof/`: the skill.
- `upstream/`: repro scripts, logs and the status of the three upstream bugs.
- `research/`: reference repo, landscape, technical notes, citation check, baseline experiment, council record.
- `PLAN.md`: the plan and the pre-set bar.
- `eval/`:
  - `run.sh`: one jailed agent run.
  - `tools/check.py`: the judge (Khronos glTF-Validator, Godot headless import, OpenUSD validators).
  - `prove_judge.sh` and `fixtures/`: the judge against hand-built good and bad assets.
  - `tasks/`, `arms/`.
  - `results/`.

Reproduce the judge proof: `NODE=<node> GLTF_VALIDATOR_NODE_PATH=<dir with node_modules/gltf-validator> eval/prove_judge.sh <scratch dir>`. An agent run: `RUNS=<scratch dir> eval/run.sh coin none sonnet 1` (it starts a paid agent).

## Licence

MIT. See [`LICENSE`](LICENSE).
