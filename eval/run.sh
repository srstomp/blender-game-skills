#!/usr/bin/env bash
# One eval run: a fresh Claude Code agent does one task in an empty folder, then check.py judges the file.
# The agent runs under bypassPermissions inside a macOS sandbox-exec jail (jail.sb) that only lets it write to
# its run folder, temp dirs and Claude Code's own state.
# Usage: eval/run.sh <task> <arm-label> <model> <rep>
# Env: RUNS (where run folders go), PROMPT_SUFFIX (optional extra sentence for the 'line' arm), CLAUDE_MD (optional project CLAUDE.md text), NODE / GLTF_VALIDATOR_NODE_PATH / GODOT (see tools/check.py)
set -uo pipefail
task=$1 arm=$2 model=$3 rep=$4
here=$(cd "$(dirname "$0")" && pwd)
repo=$(dirname "$here")
RUNS=${RUNS:?set RUNS to a scratch folder outside ~/Projects}
work="$RUNS/$task-$arm-$model-$rep"
rm -rf "$work"; mkdir -p "$work/out"
# Skills are installed only when SKILLS_SRC is set explicitly; the arm name is just a label.
# (An earlier default copied skills for every arm but "none" and silently gave the "line" arm the skill.)
if [ -n "${SKILLS_SRC:-}" ]; then
  mkdir -p "$work/.claude/skills"; cp -R "$SKILLS_SRC"/. "$work/.claude/skills/"
fi
{ echo "arm $arm"; echo "skills_src ${SKILLS_SRC:-none}"; echo "prompt_suffix ${PROMPT_SUFFIX:-none}"; echo "claude_md ${CLAUDE_MD:+yes}"; } > "$work/arm.txt"
# optional project CLAUDE.md for the run (the "claudemd" arm)
# Claude Code loads a project CLAUDE.md only inside a git repository, so that arm's folder is made one.
if [ -n "${CLAUDE_MD:-}" ]; then printf '%s\n' "$CLAUDE_MD" > "$work/CLAUDE.md"; git -C "$work" init -q; fi
prompt="$(cat "$here/tasks/$task.md")

Blender 5.3 is installed at /Applications/Blender.app/Contents/MacOS/Blender; drive it headless (blender -b --python ...). Work in the current folder.${PROMPT_SUFFIX:+ $PROMPT_SUFFIX}"
start=$(date +%s)
( cd "$work" && sandbox-exec -f "$here/jail.sb" -D WORK="$work" -D HOME="$HOME" claude -p "$prompt" --model "$model" --setting-sources project --strict-mcp-config \
    --permission-mode bypassPermissions --no-session-persistence --output-format json \
    > "$work/agent.json" 2> "$work/agent.err" < /dev/null )
echo "agent_seconds $(( $(date +%s) - start ))" > "$work/meta.txt"
asset=$(ls "$work"/out/*.glb "$work"/out/*.gltf 2>/dev/null | head -1)
python3 "$here/tools/check.py" "$task" "${asset:-$work/out/$task.glb}" --json "$work/check.json" > "$work/check.txt" 2>&1
tail -1 "$work/check.txt"
