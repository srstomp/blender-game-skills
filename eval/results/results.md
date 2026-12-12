# Final evaluation results (2026-12-05)

Blender 5.3.0, Godot 4.7.2, Claude Code 2.1.332, Sonnet 5.5 and Opus 5.5. Every run is a fresh `claude -p` agent in an empty, jailed folder (`eval/run.sh`), judged afterwards by `eval/tools/check.py` from the exact asset path. The judge was proven against 37 hand-built good/bad assets (`eval/prove_judge.sh`, 37/37 as expected). Per-run data: `final-runs.csv`.

## Re-run on Blender 5.3.1 (2026-12-12)

Every sign failure above included a JPEG texture Godot could not decode (one `tool` run also failed the floor check). Blender 5.3.1 fixes that JPEG bug, so the two failure tasks were run again on 5.3.1 (6dba84d904e6). Everything else was kept the same: Godot 4.7.2, the same task prompts, `run.sh` and judge, and Sonnet 5.5 and Opus 5.5. Claude Code was 2.1.346 instead of 2.1.332. Only two arms were run: `none`, and `claudemd`, which is the sentence the way it ships. The `claudemd` text is the same string the earlier runs' launcher used; the earlier runs' CLAUDE.md files are no longer available for comparison. Before the runs, the judge was proven again on 5.3.1: 36/37, the one mismatch being the JPEG sign fixture, which now passes because its texture decodes. That fixture is now named `jpeg` and expected to pass; after the relabel the proof is 37/37 (run after the eval runs). Per-run data: `blender-5.3.1-runs.csv`.

| Model | Task | none | claudemd |
|---|---|---|---|
| Sonnet | coin | 2/5 | 5/5 |
| Sonnet | sign | 5/5 | 5/5 |
| Opus | coin | 1/3 | 2/3 |
| Opus | sign | 2/3 | 3/3 |
| **Pooled** | | **10/16 (62.5%)** | **15/16 (94%)** |

Median cost / time: Sonnet `none` $0.096 / 32 s, `claudemd` $0.167 / 92 s; Opus `none` $0.357 / 77 s, `claudemd` $0.283 / 62 s.

- **Sign** no longer separates the arms. Its one `none` miss (Opus) is art, not import: 15.6% of texture samples were cream against a 20% minimum.
- **Coin** still does. Every coin failure is the clip not looping on import. Four of the six (Sonnet `none` 1, Opus `none` 2, Opus `claudemd` 1) shipped a `coin.glb.import` sidecar instead of the `-loop` suffix. That breaks the "no setup in Godot" rule and is judged a fail, the same as before. Counting sidecars as passes, `none` scores 13/16 and `claudemd` 16/16.
- Coin `none` went from 2/8 to 3/8 between the two runs. At n = 8 that difference is inconclusive.
- What this changes: on 5.3.0 the sentence was worth about 75 points across the two failure tasks. On 5.3.1 it is worth about 31: 25 from coin (looping animation) and 6 from the one sign miss. The skill arm was not re-run, so how the skill compares with the sentence on 5.3.1 is unmeasured.

## Arms

| Arm | What the agent got |
|---|---|
| `none` | the task only |
| `line` | the task plus one sentence in the prompt: "Before you finish, import the file headless in Godot (`godot` is on PATH) and check that Godot sees what was asked for." |
| `claudemd` | the task only; the same instruction as a project `CLAUDE.md` (run folder made a git repo, because Claude Code loads a project CLAUDE.md only there; verified with a probe) |
| `tool` | `skills/import-proof/scripts/` plus a three-line SKILL.md (`eval/arms/tool-SKILL.md`) |
| `skill` | the full `skills/import-proof/` skill (SKILL.md with the read-the-facts loop and a failure→fix table, plus the scripts) |

Tasks: **coin** (a spinning pickup that must loop on Godot import) and **sign** (a 1024 px painted texture under a 300 KB budget) are the failure tasks: agents without help fail them. **crate, chest, stall** are guards that pass without help; they check that the treatment does not break anything.

## Pass counts

| Model | Task | none | line | claudemd | tool | skill |
|---|---|---|---|---|---|---|
| Sonnet | coin | 0/5 | 4/5 | 4/5 | 4/5 | 5/5 |
| Sonnet | sign | 0/5 | 5/5 | 5/5 | 0/5 | 5/5 |
| Sonnet | guards (crate, chest, stall) | 4/6 | 6/6 | – | 6/6 | 6/6 |
| Opus | coin | 2/3 | 3/3 | 2/3 | 3/3 | 3/3 |
| Opus | sign | 0/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Opus | guards | 6/6 | – | – | – | – |

The two Sonnet `none` guard failures are chests whose `idle` clip did not loop: the same gap as the coin.

**Failure tasks pooled over both models (16 runs per arm):**

| Arm | Pass | Sonnet median cost / time | Opus median cost / time |
|---|---|---|---|
| none | 2/16 (12.5%) | $0.104 / 34 s | $0.267 / 56 s (one run recorded no cost; median of 5) |
| line | 15/16 (94%) | $0.187 / 92 s | $0.442 / 103 s |
| claudemd | 14/16 (87.5%) | $0.203 / 82 s | $0.475 / 100 s |
| tool | 10/16 (62.5%) | $0.124 / 40 s | $0.394 / 82 s |
| skill | 16/16 (100%) | $0.117 / 38 s | $0.287 / 58 s |

## Against the bar fixed before any skill run (`PLAN.md`)

- Skill vs none: +87.5 points (bar: +40). Met.
- Skill vs the cheaper arms, by at least 15 points: vs `tool` +37.5 (met); vs `line` +6 (**not met**); vs `claudemd` +12.5 (**not met**; this arm was added after the bar was set, as the realistic way to deploy the sentence).
- Guards: no regressions in any arm. Cost: skill median ≤ 2× none on both models. Met.

**By the pre-set rule, the sentence ships, not the skill.** That reading takes "cheaper arm" as "simpler to distribute", which is what the plan meant: its parenthesis names `tool` and `line` as the cheaper arms. The final auditor (gpt-6.2-astra) pointed out the other reading. If "cheaper" means dollars per run, no treatment is cheaper than the skill (on both models only `none` costs less), so the skill clears the bar. The data supports either; the choice is the owner's. One sentence in the prompt or in the project's CLAUDE.md takes failure-task pass rates from 12.5% to 87.5–94%.

What the bar did not score: on both models the skill is the cheapest and fastest of the treatments that work, about 40% cheaper and about half the wall time of `line`/`claudemd`. Agents told only "check it in Godot" write their own Godot inspection script each time; the skill hands them one. That is the strongest case for packaging it, and it is a judgement call, not something this data forces.

## What the failures were

- **none**: coin not looping (no `-loop` suffix); sign texture exported as JPEG, which Godot 4.7.2 cannot decode from a Blender 5.3 GLB, so the board renders untextured. No Sonnet run opened Godot. Two of six Opus runs did, unprompted, and one of them shipped a `.glb.import` sidecar instead of a looping clip.
- **tool, Sonnet sign 0/5**: in all five runs the agent never ran the script ("I haven't imported it into Godot"). The full skill, whose description says "Use after every Blender export meant for a Godot game, before saying the asset is done", passed 16/16. Its description, its read-the-facts loop and its fix table changed together, so this data cannot say which of them made the difference.
- **line / claudemd coin misses (1 + 2)**: the agent checked in Godot, saw `loop: no`, and chose to ship a `coin.glb.import` sidecar that sets looping, instead of the `-loop` name suffix. That works if both files are copied into the project, but the prompt said "no setup in Godot" and the judge imports the GLB alone, so it counts as a fail (the same rule as the baseline). Counting sidecars as passes would put `line` and `claudemd` at 16/16.

## Confounds found and fixed during the run

- **The first `line` batch had the skill installed.** `run.sh` copied a default skill folder for every arm except `none`. Those 28 runs were set aside (`line-with-skill-runs.csv`, effectively "skill + sentence": Sonnet 10/10, Opus 5/6 on failure tasks; the Opus miss was a glTF validator error, `texCoord: -1` written by Blender, that Godot tolerates). `run.sh` now installs skills only when `SKILLS_SRC` is set and records each run's inputs in `arm.txt`.
- **The first `claudemd` batch never loaded CLAUDE.md**: a project CLAUDE.md is ignored outside a git repository. Those runs were discarded; `run.sh` now makes that arm's folder a git repo.

## Limits

- Small samples (16 runs per arm on failure tasks; 5 or 3 per cell). A 6-point difference is one run.
- Two failure tasks, both caused by Godot-specific conventions. Three tasks designed as held-out failures (chest's second clip, the white `COLOR_0` trap, unapplied Array modifiers) passed without help in the pilot, so the gap a skill can close is narrow.
- One engine (Godot 4.7.2). Unity and Unreal are not installed here.
- Guard coverage is partial: no guards ran for `claudemd` or for any Opus treatment arm. Both failure tasks have their fix named in the skill's table, so the skill's pass rate there is partly the table, not only the tool.
- `arm.txt` (each run's recorded inputs) exists only for runs after the line-arm confound was fixed (38 of 110). The final auditor checked all 110 folders by content instead: no skills in `none`/`line`/`claudemd`, byte-identical skill copies in `tool`/`skill`, and all 16 `claudemd` folders are git repos with the stated CLAUDE.md.
- The eval jail lets agents write anywhere under `/private/tmp`, including other run folders. Nothing suggests it happened. It was not tightened mid-evaluation, because that would have changed agent behaviour between arms.
- Known judge weaknesses the reviewer found and that were not fixed (adversarial cases no run produced): a sign whose UVs all point at one cream texel, a single wrong-swatch vertex, a roughness texture on the stall, a chest lid that slides up instead of rotating.
