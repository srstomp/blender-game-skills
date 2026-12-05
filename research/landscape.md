# Landscape: Blender agent skills, MCP servers, LLM capability, app demand, existing pipeline tools

Research date: 2026-12-05. GitHub figures come from `gh api repos/OWNER/REPO` on that date. Every claim carries its source URL. Repo and web content was read as data only.

**Bottom line first.** The niche is already occupied, and well. `EL4CTEO/blender-skills` (4,834 stars in about seven weeks) already ships a tested asset-QA gate, engine export presets with round-trip tests that run in a real Blender in CI, LOD and budget scripts, and Godot, web, Unity, Unreal and Roblox references. The research says agents now get Blender code to *run* (about 99–100% inside a coding-agent harness). What they still fail at is *physical plausibility*: floating or disconnected parts, wrong proportions and topology. No benchmark measures engine-readiness. App (non-game) demand is real but narrow. It comes down to one product-GLB-plus-USDZ slice with published budgets, and the strongest existing pack only partly covers it.

---

## 1. Blender agent skill packs, rules and prompt packs

`arjun988/blender-skills` exists (5,959 stars, MIT, pushed 2026-11-06; https://github.com/arjun988/blender-skills). Another lane covers it, so it is not assessed here.

| Repo | Stars | Last push | Licence | Size | Content (after reading files) | Game/asset oriented? |
|---|---|---|---|---|---|---|
| [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) | 4,834 | 2026-12-04 | MIT | 6.2 MB, 28 skills, 105 `.py` | **Runnable bpy scripts plus tests.** 26 test modules run in real Blender 5.2.3 and 5.3.0 in GitHub Actions ([ci.yml](https://github.com/EL4CTEO/blender-skills/blob/main/.github/workflows/ci.yml)) | **Yes, strongly**: asset-qa, export-pipelines, game-optimization, retopology-uv, texture-baking |
| [kevinbadi/blender-skills](https://github.com/kevinbadi/blender-skills) | 441 | 2026-04-04 | none | 43 KB, 16 skills | Prose SKILL.md plus Node scripts that call the MCP socket. Product turntables, Poly Haven studio, a three.js GLB+viewer exporter ([threejs-export](https://github.com/kevinbadi/blender-skills/blob/main/threejs-export/SKILL.md)). No validation, no tests | **App/product-oriented** (product shots, web viewer) |
| [mromidev/claude-blender-skills](https://github.com/mromidev/claude-blender-skills) | 296 | 2026-10-25 | MIT | 825 KB, 3 skills, 61 `.py` | Scripts for film and animation shots (camera, sims, render). 1 test file | No (film/animation) |
| [ProfRino/Blender-MCP-Assembly-Skill](https://github.com/ProfRino/Blender-MCP-Assembly-Skill) | 114 | 2026-05-25 | none | 1 SKILL.md | Prose only. Targets three geometry bugs: cube `size` maths, Euler rotation on cylinders, invisible gaps ([SKILL.md](https://github.com/ProfRino/Blender-MCP-Assembly-Skill/blob/main/SKILL.md)) | General modelling |
| [powerhouse90/Blender-Superskill](https://github.com/powerhouse90/Blender-Superskill) | 28 | 2026-04-26 | MIT | 26 KB | Prose references plus one orchestrator script. Has a useful failure-pattern catalogue ("Generic Primitive Drift", "Bevel Addiction"; [failure-patterns.md](https://github.com/powerhouse90/Blender-Superskill/blob/main/skills/blender-superskill/references/failure-patterns.md)) | Props and buildings |
| [patch-gg/cloud-blender-skills](https://github.com/patch-gg/cloud-blender-skills) | 22 | 2026-11-18 | MIT | 30 MB | 29 skills "Based on EL4CTEO/blender-skills" (repo description), plus a cloud Blender runner | Derivative |
| [SamuelAsherRivello/ai-skills-blender](https://github.com/SamuelAsherRivello/ai-skills-blender) | 18 | 2026-10-23 | MIT | 255 MB | Skills "Powered by Blender Lab MCP" (description). Listed on SkillsMP ([skillsmp](https://skillsmp.com/ar/creators/samuelasherrivello/ai-skills-blender)) | Mixed |
| [oh-ashen-one/blender-agent-skills](https://github.com/oh-ashen-one/blender-agent-skills) | 6 | 2026-09-15 | MIT | 52 KB, 5 skills | Prose plus reference `.py` (isolated sessions, rig verification, GLB export with re-import verification; [glb_export_and_verify.md](https://github.com/oh-ashen-one/blender-agent-skills/blob/main/blender-staged-scene-construction/references/glb_export_and_verify.md)). No tests | Partly (web GLB) |
| [Benners24/staged-3d-build](https://github.com/Benners24/staged-3d-build) | 0 | 2026-10-28 | MIT | 41 KB | Staged pipeline (refs → blockout → detail → UV → look-dev) with 7 helper scripts and a web/GLB target that requires a bake ([target-web.md](https://github.com/Benners24/staged-3d-build/blob/main/skill/staged-3d-build/references/target-web.md)) | Yes (props, Roblox, web) |
| [vietlinhh02/blender-agent-skills](https://github.com/vietlinhh02/blender-agent-skills) | 0 | 2026-11-21 | Apache-2.0 | 2.6 MB | Prose "blender-game-assets" brief and checks, plus 2 utility scripts. No validation code ([SKILL.md](https://github.com/vietlinhh02/blender-agent-skills/blob/main/skills/blender-game-assets/SKILL.md)) | Yes (prose only) |
| [MrGipso/vehicle-body-retopo](https://github.com/MrGipso/vehicle-body-retopo) | 5 | 2026-11-27 | MIT | n/a | Single-purpose retopology skill (description) | Niche |

**EL4CTEO in detail**, since it is the incumbent:
- The asset-QA gate `qa_check.py` (434 lines) has `game`, `render`, `print` and `roblox` profiles. It detects z-fighting, floating parts, inside-out islands, non-manifold edges, n-gons, unapplied or negative scale, UV problems, more than 4 influences, and sRGB-tagged data maps. It then requires multi-angle review renders ([SKILL.md](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-asset-qa/SKILL.md)).
- `export_asset.py` has presets `roblox`, `roblox_gltf`, `unity`, `unity_skeletal`, `unreal`, `unreal_skeletal`, `godot`, `web` (GLB + meshopt + WebP), `gltf` and `usd`. It parses the GLB after export ([export SKILL.md](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-export-pipelines/SKILL.md)).
- `test_all_presets_roundtrip_scale` exports every preset, re-imports it, and asserts both dimensions and the absence of a 100× armature scale ([test_export.py](https://github.com/EL4CTEO/blender-skills/blob/main/tests/test_export.py)).
- It publishes a skills-vs-no-skills comparison of 5 one-shot tasks on "Opus 5.5 (medium)" ([docs/comparison](https://github.com/EL4CTEO/blender-skills/blob/main/docs/comparison/index.html)). That is self-run, n=5 and one shot, so it is weak evidence.
- **Its gap:** the `web` preset emits `EXT_meshopt_compression` and WebP. Google Scene Viewer accepts only the `KHR_materials_unlit` and `KHR_texture_transform` extensions ([Scene Viewer](https://developers.google.com/ar/develop/scene-viewer)). So there is no "Android AR / Merchant-safe" preset, and the pack has no glTF-Validator step.

**Marketplaces.** Aggregators (SkillsMP, skills.sh, claudemarketplaces, tessl) mostly re-list the GitHub packs above or a `blender-mcp` connection skill, such as NousResearch Hermes's optional `creative-blender-mcp` ([Hermes docs](https://hermes-agent.nousresearch.com/docs/user-guide/skills/optional/creative/creative-blender-mcp), [claudemarketplaces](https://claudemarketplaces.com/plugins/arjun988-blender-skills/blender-skills)). Anthropic's own `anthropics/skills` repo has no Blender skill (checked via `gh api repos/anthropics/skills/contents/skills`). The legacy `gd3kr/BlenderGPT` (5,008 stars) has had no push since 2024-06-05 ([repo](https://github.com/gd3kr/BlenderGPT)).

**Pattern.** Two packs ship tested code: EL4CTEO, and the blenderwright MCP (section 2). Everything else is prose plus untested helper scripts. Game orientation is now the default framing, not a differentiator.

## 2. Blender MCP servers

| Server | Stars / activity | Tools | Asset-quality or export checks? |
|---|---|---|---|
| [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) (formerly `blender-mcp`) | 37,298; pushed 2026-12-04; GPL-3.0 | 12 tools: `execute_blender_code`, `look` (viewport/camera/multi-angle/wireframe), `get_scene_info`, `generate_3d` (Tripo, Hunyuan3D, Rodin, Meshy), `generate_gaussian_world`, `generate_image`, `generate_video`, `search_assets`/`import_asset` (Poly Haven, Sketchfab, Poly Pizza), telemetry controls ([README](https://github.com/ahujasid/mcp-for-blender#capabilities)). Has a paid "Premium" tier, plus an optional `BLENDER_MCP_SAFE_MODE` script filter | **No.** No mesh-quality or export validation tool |
| **Official: Blender Lab MCP** ([projects.blender.org/lab/blender_mcp](https://projects.blender.org/lab/blender_mcp)) | 41 stars, 48 forks, 33 open issues; created 2026-02-21, updated 2026-09-29 (Gitea API) | `execute_blender_code` (live or CLI), blend-file summaries (datablocks, missing files, linked libraries, a "usage guess"), object summaries, Python API and manual doc search, screenshots, `render_thumbnail_to_path`, `render_viewport_to_path` ([readme_tools.rst](https://projects.blender.org/lab/blender_mcp/raw/branch/main/readme_tools.rst)) | **No.** It calls itself "deliberately small… does no more than necessary" ([readme](https://projects.blender.org/lab/blender_mcp/raw/branch/main/readme.md)) |
| [HoldMyBeer-gg/blend-ai](https://github.com/HoldMyBeer-gg/blend-ai) ("blenderwright") | 230; 2026-11-23; MIT | 279 tools in 32 modules, with prompts and workflows | **Partial**: mesh-quality reports (non-manifold, loose and duplicate verts, zero-area faces), a 3D-print check, and 600+ live tests against Blender 5.2 ([README](https://github.com/HoldMyBeer-gg/blend-ai)) |
| [djeada/blender-mcp-server](https://github.com/djeada/blender-mcp-server) | 39; 2026-12-03; MIT | Typed tools plus offline guides. Has a "Game readiness" doc that checks mobile, PC and character budgets and makes LODs ([README](https://github.com/djeada/blender-mcp-server)) | **Partial** (budgets) |
| [dcc-mcp/dcc-mcp-blender](https://github.com/dcc-mcp/dcc-mcp-blender) | 75; 2026-12-05; MIT | Includes `export_gltf`, `export_usd`, `batch_export`, export presets and a "validation rubric" ([README](https://github.com/dcc-mcp/dcc-mcp-blender)) | Export, with light validation |
| [sandraschi/blender-mcp](https://github.com/sandraschi/blender-mcp) | 70; 2026-12-02; MIT | Headless FastMCP; GLB, FBX, USD and VRM export with a "validation pipeline" for VRM/VRChat ([README](https://github.com/sandraschi/blender-mcp)) | VRM only |
| [EL4CTEO/rust-blender-mcp](https://github.com/EL4CTEO/rust-blender-mcp) | 94; created 2026-12-03 | 26 typed tools including `check`, `measure`, `export` ([README](https://github.com/EL4CTEO/rust-blender-mcp)) | `check` tool (same author as the skill pack) |
| [seehiong/blender-mcp-bridge](https://github.com/seehiong/blender-mcp-bridge) | 151; 2026-09-13 | 93–98 tools, oriented to architecture and 3D printing; `check_mesh_for_printing` checks manifoldness ([README](https://github.com/seehiong/blender-mcp-bridge)) | Print only |
| [bpy-dev/blender-mcp](https://github.com/bpy-dev/blender-mcp) | 102; 2026-11-26 | "Independent enhanced distribution of Blender Lab MCP" (description) | n/a |

**Official stance.**
- Anthropic's Claude connector listing says the Blender connector was built by "Blender Lab", was added in April 2026, and requires an add-on ([claude.com/connectors/blender](https://claude.com/connectors/blender)).
- On 2026-04-28 Anthropic joined the Blender Development Fund as Corporate Patron at a minimum of €240k/year, aimed at core and Python API work. Anthropic's post said "The Blender developers have created an MCP connector" ([GameFromScratch](https://gamefromscratch.com/blenders-new-corporate-patron-anthropic-ai/)).
- A follow-up converted the patronage into a one-off donation and promised a generative-AI policy ([gamedev.net summary](https://gamedev.net/news/3088-upcoming-blender-development-fund-and-ai-policies/), reached via search snippet only; blender.org returned a Cloudflare 403 to fetches). See Unverified.

**Takeaway.** The dominant MCP (37k stars) and the official MCP are both thin `execute_python` + look + docs transports, and neither validates assets. Validation exists only in small third-party servers. That leaves room for a skill that brings its own validators, but EL4CTEO already fills it.

## 3. How well LLM agents do at Blender today

| Work | Finding |
|---|---|
| **3DCodeBench** (arXiv 2606.01057, May 2026; [abs](https://arxiv.org/abs/2606.01057), [leaderboard](https://www.3dcodebench.com/)) | Single-shot Blender 5.0 execution pass rates range from 0.41 (Gemini 3.5 Flash) to 0.92 (Fable 5); Opus 4.7 is 0.881 and GPT-5.5 is 0.873. Inside a coding-agent harness (Claude Code, Codex, Gemini CLI) executability is 0.986–1.000. Multi-turn retries raise it from about 0.70 to 0.97, "most of the gain" coming from fixing Blender 5.0 API mismatches ([html](https://arxiv.org/html/2606.01057v1)). Failures "mostly arise from API mismatches", and runnable outputs still show "disconnected or floating" geometry. Opus 4.7 outputs were described as "simplistic, floating primitives" |
| **3DHarnessBench** (arXiv 2609.06535, Sep 2026; [abs](https://arxiv.org/abs/2609.06535)) | Richer function-call access (multi-view, active camera, Blender tools) helps every frontier model, but the gains are "highly uneven" across models |
| **BlenderGym** (CVPR 2025, arXiv 2504.01786; [html](https://arxiv.org/html/2504.01786v1)) | 245 start→goal edit tasks (placement, lighting, materials, blend shapes, geometry). Humans beat every VLM. VLMs hallucinate visual differences, miss lighting colour, produce non-executable scripts for procedural material and geometry (open models failed on over 75% of geometry instances), and make irrelevant edits in scripts over 80 lines. VLM verifiers misjudge which candidate is better: the best human alignment was 0.66 against 0.79 between humans |
| **LL3M** (arXiv 2508.08228; [abs](https://arxiv.org/abs/2508.08228)) | Multi-agent Blender code writing with a docs RAG ("BlenderRAG") and visual self-critique. The motivation: a plain LLM writing Blender scripts "often yields low-quality results or code that fails to run" |
| **SceneCraft** (arXiv 2403.01248; [pdf](https://arxiv.org/pdf/2403.01248)), **3D-GPT** (arXiv 2310.12945; [abs](https://arxiv.org/abs/2310.12945v2)), **BlenderLLM** (arXiv 2412.14203; [html](https://arxiv.org/html/2412.14203v1)) | Earlier code-as-3D work on scene layout, procedural generation and fine-tuned CAD scripting. All are scored on visual or CAD similarity, **none on engine-readiness** |

**Practitioner reports.**
- A vendor-adjacent MindStudio review (2026-05-06) lists these failures: repeated Python errors, no reasoning about "edge loops, pole management, or subdivision-ready topology", brittle Geometry Nodes, imprecise spatial placement, unrealistic rigging, API version drift, and fragile socket connections. It rates batch rename, cleanup and *exporting* as reliable ([MindStudio](https://www.mindstudio.ai/blog/claude-blender-mcp-real-world-performance)).
- A StraySpark post (2026-03-23) sells a $79.99 MCP server. On AI-generated weapons it reports 34k–52k triangles against 2k–4k targets, 12–27 non-manifold edges, and "UV maps are non-existent or chaotic". Its list of remaining manual steps is retopology, UV, materials, LODs, collision and export config ([StraySpark](https://www.strayspark.studio/blog/text-prompt-game-ready-asset-blender-mcp-ai)).
- An OpenAI forum thread (2026-09) reports hands and body geometry degrading between runs ([thread](https://community.openai.com/t/gpt-6-with-blender-getting-worse-and-worse/1400345.md)).

**Failure modes, ranked by how often the sources report them:**
1. **Physically implausible assembly**: floating, disconnected or interpenetrating parts, and wrong proportions. Reported by 3DCodeBench, ProfRino, powerhouse90 and the EL4CTEO QA design.
2. **API drift** to Blender 4.x/5.x. This is the main cause of non-executing code, and a feedback loop largely solves it.
3. **Topology and UVs not engine-grade**: n-gons, non-manifold geometry, poles, no UVs, overbudget triangles.
4. **Weak self-verification**: VLM judges misjudge which result is better (BlenderGym), so a numeric check beats "look at a render".
5. **Procedural materials that do not survive export**: they need a bake (Benners24 target-web; EL4CTEO export checklist item 6).
6. **Rigging and organic sculpting** are largely out of reach.

**Implication.** Code that runs is already solved by any agent harness. The gap is plausibility plus engine conformance, and only deterministic checks address it. No public benchmark measures "does this GLB pass glTF-Validator, budget and scale checks". That is an unoccupied evaluation niche, not necessarily a product niche.

## 4. What app (non-game) developers need from Blender

**Published requirements:**

| Target | Hard requirements and budgets |
|---|---|
| Android Scene Viewer ([docs](https://developers.google.com/ar/develop/scene-viewer)) | glTF 2.0/GLB; only the `KHR_materials_unlit` and `KHR_texture_transform` extensions; PBR. At most 100k triangles (30–50k ideal). 10 MB recommended; the validator errors above 15 MB. At most 10 materials, textures at most 2048², 1 UV set, 4 weights, 254 bones. No morph targets, no vertex colours. 1 unit = 1 m, +Y up, front faces +Z. Do not bake shadows |
| Apple AR Quick Look ([forum, Apple engineer](https://developer.apple.com/forums/thread/693867)) | Still recommended (2021 answer restating 2018 guidance): 100k polygons, one set of 2048² textures, 10 s of animation, with room to exceed on newer devices |
| visionOS / RealityKit ([WWDC24 10186](https://developer.apple.com/wwdc24/10186)) | Under 500k triangles immersive, 250k shared space, about 100k in view. Channel-packed ORM ("up to 40%" smaller). OpenGL normals. Prefer unlit and baked. **Blender 4.1 was the DCC used in Apple's own session**; USDZ for distribution; -Z forward, Y up |
| Google Merchant / Search 3D ([support](https://support.google.com/merchants/answer/13674896?hl=en)) | glTF/GLB. 10 MB recommended, 15 MB max. 4K textures recommended. Must pass glTF Validator. US only, shoes and home goods |
| Shopify ([media types](https://help.shopify.com/en/manual/products/product-media/product-media-types); [partner checklist](https://help.shopify.com/partners/resources/creating-3d-models/3d-model-standards-checklist)) | GLB/USDZ up to 500 MB, auto-optimised above 15 MB. Partner standard: about 4 MB, textures at most 2K, real-world scale, one material, packed ORM, origin at the product base. USDZ is needed only for a legacy app |
| `<model-viewer>` ([faq.json](https://github.com/google/model-viewer/blob/master/packages/modelviewer.dev/data/faq.json), [docs.json](https://github.com/google/model-viewer/blob/master/packages/modelviewer.dev/data/docs.json)) | Generates USDZ on the fly for Quick Look when no `ios-src` is given, though "animations are not yet supported". Recommends KTX2 for GPU memory, and names Blender as having "nearly always" the best glTF export support. 8,374 stars ([repo](https://github.com/google/model-viewer)) |

**Pain-point evidence.** The three.js forum `blender` tag holds 266 topics ([tag JSON](https://discourse.threejs.org/tag/blender/l/latest.json)). Recurring titles include "GLB / GLTF Model Shows BUT NO COLOR" ([t/5673](https://discourse.threejs.org/t/5673)), "GLTF file can not load texture" ([t/3734](https://discourse.threejs.org/t/3734)), "No DRACOLoader instance provided" ([t/32568](https://discourse.threejs.org/t/32568)) and "How to use compressed textures with blender-exported glTF?" ([t/7804](https://discourse.threejs.org/t/7804)). The Khronos Blender glTF exporter has 162 issues matching "size" and 100 matching "draco" (GitHub issue search on [KhronosGroup/glTF-Blender-IO](https://github.com/KhronosGroup/glTF-Blender-IO), 1,697 stars). The root causes are consistent: procedural or non-Principled materials that do not export, wrong colour space, missing decoders for compressed files, and oversized textures.

**Other app outputs.**
- *Rendered product shots, turntables, icons*: kevinbadi's 441-star pack is the only skill pack aimed here ([repo](https://github.com/kevinbadi/blender-skills)). This is presentation, not conformance, and judging it needs human taste.
- *Lottie*: thin. The official Blender extension "Lottie Export" handles Grease Pencil only ([extensions.blender.org](https://extensions.blender.org/add-ons/io-lottie-export/versions/)). For 3D, LottieFiles' own recommended route is to render a PNG sequence and go through After Effects ([LottieFiles blog](https://lottiefiles.com/blog/tips-and-tutorials/from-blender-to-browser-bringing-3d-to-life-with-lottiefiles)).

**Honest read.** App demand is **thinner and narrower** than game demand. Every skill pack and nearly every MCP frames itself around games, film or printing, and none around AR commerce. The app requirements, however, are **more uniform and more checkable** than games: one format family (GLB, plus USDZ), published numeric budgets (≤100k tris, ≤2K textures, ≤10–15 MB, extension allow-lists, metres, origin at base), and an off-the-shelf validator. Two things cap the value. Commerce platforms auto-optimise (Shopify above 15 MB) and auto-convert (model-viewer USDZ). And the people producing the assets are often 3D vendors, not app developers driving an agent.

**Smallest useful slice:** one "product GLB for web and AR" target. It should:
- bake materials to Principled image textures
- enforce real-world scale, origin at base and applied transforms
- enforce Scene Viewer's extension allow-list (no meshopt or WebP in the AR variant) and its ≤100k-tri, ≤2K-texture, ≤10 MB budgets
- run glTF-Validator
- emit a USDZ through Blender's USD exporter
- render one poster image

## 5. Existing non-AI pipeline tools

| Tool | What it already automates |
|---|---|
| Godot `.blend` import ([docs](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html)) | Imports `.blend` "by calling Blender's glTF export functionality in a transparent manner". glTF is the recommended format. Name suffixes (`-col`, `-convcol`, `-colonly`, `-navmesh`, `-rigid`, `-loop`, `-noimp`, …) drive collision, physics and animation setup ([node type customization](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.html)) |
| [godotengine/godot-blender-exporter](https://github.com/godotengine/godot-blender-exporter) | 1,233 stars; direct export to a Godot scene |
| Epic "Send to Unreal" ([EpicGames/BlenderTools](https://github.com/EpicGames/BlenderTools), 3,439 stars; fork [poly-hammer/BlenderTools](https://github.com/poly-hammer/BlenderTools), 656) | Blender→Unreal workflow add-ons |
| [xavier150/Blender-For-UnrealEngine-Addons](https://github.com/xavier150/Blender-For-UnrealEngine-Addons) | 2,734 stars, pushed 2026-12-04; batch export to Unreal with collision and LOD conventions |
| [EdyJ/blender-to-unity-fbx-exporter](https://github.com/EdyJ/blender-to-unity-fbx-exporter) | 1,287 stars; fixes Unity axes and scale on FBX |
| [Roblox/roblox-blender-plugin](https://github.com/Roblox/roblox-blender-plugin) | 264 stars; uploads to Roblox via Open Cloud |
| Defold [CleanGameAssetExporter](https://github.com/FlexYourBrain/CleanGameAssetExporter) | 12 stars; illustrates the long tail of per-engine exporters |
| [glTF-Transform](https://gltf-transform.dev/cli) (2,120 stars, [repo](https://github.com/donmccurdy/glTF-Transform)) | CLI `inspect`, `validate`, `optimize`, `draco`, `meshopt`, `simplify`, `weld`, `resize`, `webp`/`uastc`/`etc1s` (KTX2), `dedup`, `prune`, `instance`. Covers the entire post-export optimisation stage |
| [KhronosGroup/glTF-Validator](https://github.com/KhronosGroup/glTF-Validator) | 488 stars; the spec validator that Google Merchant points to |
| [zeux/meshoptimizer](https://github.com/zeux/meshoptimizer) | 9,083 stars; simplification and compression |
| Blender collection exporters (4.2+) | Per-collection stored export settings plus "export all", as cited in EL4CTEO's skill ([export SKILL.md](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-export-pipelines/SKILL.md)); primary release notes returned 403 |

**What an agent skill adds on top.**
- (a) Choosing and *parameterising* these tools per target, which the tools themselves do not decide.
- (b) Fixing the *source* in Blender when a check fails: apply scale, merge doubles, bake procedural materials, re-UV. glTF-Transform cannot do these.
- (c) Catching *semantic* errors that no exporter flags, such as floating parts, wrong origin and wrong real-world size.
- (d) Closing the loop: export → validate → read the report → fix → re-export.

**What it must not do** is reimplement these tools. The right design shells out to `gltf-transform` and `gltf_validator`, and to Godot or engine importers where available, rather than rewriting them in bpy.

---

## Implications for a game/app Blender skill pack

1. **Do not build a general "Blender game skills" pack.** EL4CTEO/blender-skills already ships 28 MIT skills with a QA gate, engine export presets and real-Blender CI, and is gaining about 700 stars a week. A second generalist pack is duplicated effort.
2. **The defensible gap is conformance, not modelling.** Benchmarks show execution is solved and plausibility and topology are not. Deterministic validators for scale, origin, contact, budgets, the extension allow-list and glTF-Validator are where a skill measurably helps.
3. **Contribute upstream before forking.** The missing pieces in EL4CTEO are an AR-safe GLB preset (Scene Viewer allows only `KHR_materials_unlit` and `KHR_texture_transform`), a glTF-Validator step, and Apple and Google budget profiles in `qa_check`. Each is a small PR to an MIT repo, not a new product.
4. **If you build anyway, the narrowest credible slice is "product GLB + USDZ for web/AR".** It has published numeric targets and a validator, and no skill pack serves it directly. Expect thin demand.
5. **Wrap existing CLIs.** Use glTF-Transform for optimisation, glTF-Validator for spec conformance and Godot's `.blend` import for engine checks. A bpy reimplementation of any of them is YAGNI.
6. **Ship tests that run real Blender in CI, or do not ship.** That is the bar the incumbent sets. A prose-only pack (most of the 0–500-star tier) adds little over the model's own knowledge.
7. **Rely on numbers over VLM self-review.** BlenderGym shows VLM verifiers are unreliable (0.66 against 0.79 human alignment). Visual review should supplement numeric gates, not replace them.
8. **Target the transport-agnostic path.** Make it work headless (`blender -b`) and through any MCP. The official Blender Lab MCP and ahujasid's server both expose only `execute_blender_code` plus observation, so a skill must carry its own checks.
9. **Do not build** Lottie, rigging or organic-sculpt skills. Demand is negligible (Lottie) or models fail regardless of guidance (rigging and sculpting, per MindStudio and BlenderGym).
10. **The case for not building at all:** an MIT incumbent with CI already covers about 80% of the game scope, commerce platforms auto-optimise and auto-convert, and app demand is narrow. Unless the project owner personally needs the AR/commerce slice, the highest-value move is a few upstream PRs plus a local validator script.

## Unverified

- The Blender Foundation's conversion of Anthropic's patronage to a one-off donation, and its promised generative-AI policy. This came from search snippets of gamedev.net and blender.org; both returned 403/Cloudflare to direct fetches.
- The official Blender Lab MCP's release date and version (secondary sources disagree: April 2026 against v1.0.3 on 2026-09-11). The primary page `blender.org/lab/mcp-server/` sat behind a Cloudflare challenge.
- Blender 4.2 collection exporters. Cited only via a third-party skill file; the developer.blender.org release notes returned 403.
- EL4CTEO's skills-vs-no-skills results (author-run, n=5, one shot) and its growth rate (inferred from a 2026-10-14 creation date and 4,834 stars).
- 3DCodeBench internal inconsistencies: the paper's aggregate executability figures (0.747→0.973 against 0.692→0.972) do not reconcile with its own tables.
- Vendor-sourced failure reports (MindStudio, StraySpark) have commercial interests.
- Job-post demand for app-side 3D (GLB/USDZ) work was not measured. The "thin compared with games" judgment rests on ecosystem signals (skill-pack framing, forum volume), not hiring data.
- Whether Blender's USD exporter yields Quick Look-correct USDZ (orientation, materials) without post-processing was not tested.
