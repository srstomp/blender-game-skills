# Plan

Verdict from research and council (`research/council.md`): build smaller. One skill.

## The skill: `import-proof`

After exporting from Blender, the agent imports the GLB into a throwaway Godot project, headless, and reads what Godot actually built: the node tree, collision bodies, animation names, lengths and loop flags, materials and whether their textures decoded, vertex colours, and bounds. Problems that are always wrong are flagged: a texture that did not decode, a collision proxy that renders, a white `COLOR_0` hiding a painted `COLOR_1`, import errors. The agent compares the facts with its brief, fixes the source in Blender, re-exports and checks again.

- `skills/import-proof/SKILL.md`: when to run it, how to read the output, and a short failure→fix table built only from failures seen in the baseline.
- `skills/import-proof/scripts/godot_facts.py` + `inspect.gd`: the import and the facts dump. Uses a temporary `HOME`, so the user's Godot settings are never touched. Python stdlib only.
- Tested on Blender 5.3.0 and Godot 4.7.2.

Out of scope (council): modelling and style advice, budgets, LODs, presets, other engines, AR/USDZ (deferred until there is a customer and a device to test on).

## Proof

Same task, fresh Claude Code agent, jailed, judged by `eval/tools/check.py`. The judge checks the task spec, never the agent's report, and every check is proven against hand-built good and bad assets first.

| Task | Kind | What fails without help | Test that proves it |
|---|---|---|---|
| coin | in-table failure | animation does not loop after Godot import | Godot loop flag on `spin`; rotation sampled at ¼ and ½ of the clip |
| sign | in-table failure | texture under a size budget, exported as JPEG, does not decode in Godot | Godot's imported material has a decoded albedo texture showing the painted colours |
| chest | guard (planned as held-out failure) | pilot: passed 2/2 without help | both clips in Godot; `idle` loops and moves; the lid rises |
| stall | guard (planned as held-out failure) | pilot: passed 2/2 without help | per-part swatch index read from Godot's mesh arrays |
| crate | guard | none (passes without help) | baseline checks |

Pilot (Sonnet, no skill, 2 runs each) showed chest, stall and a fence-with-Array-modifier task pass without help, so they cannot show a gain and serve as regression guards. Only coin and sign are failure tasks: the knowledge gap is that narrow.

"In-table" means the failure→fix table names the fix; "held-out" means SKILL.md never mentions it, so a pass there comes from reading the facts, not from the table.

Arms: `none`; `line` (one prompt sentence: import it headless in Godot and check); `tool` (the script plus a three-line SKILL.md); `skill` (full SKILL.md). Sonnet 5.5: 5 runs per failure cell, 2 per guard (crate, chest, stall). Opus 5.5: 3 runs per failure cell.

**Bar, fixed before any skill run:** on the failure tasks, the shipped arm's pooled pass rate is at least 40 points above `none`, and at least 15 points above every cheaper arm, or the cheaper arm ships instead (`tool` → a script without the prose; `line` → a sentence in the README, no skill). No guard regressions. Median cost at most 2× `none`.

Review: implementation by Opus 5.5; review gate gpt-6.2-sol (Codex CLI); final audit gpt-6.2-astra (Fable 5.2 unavailable until 2026-12-07).

## Outcome (2026-12-05)

Bar not met against the simpler arms: the skill passed 16/16 failure-task runs; one sentence in the prompt passed 15/16, and the same sentence in CLAUDE.md passed 14/16 (`eval/results/results.md`). Per the rule above, the sentence ships (README), and the skill stays in `eval/arms/import-proof/` as an evaluated, optional tool. It is the cheapest and fastest arm that works; whether that is worth packaging is the owner's call.

Owner decision (2026-12-05): ship `import-proof` anyway, for its cost and speed, together with the sentence. The skill moved to `skills/import-proof/`.
