#!/usr/bin/env bash
# Proves the judge discriminates: builds hand-made good and bad assets with Blender, runs check.py on each,
# and compares with fixtures/expect.txt. Usage: eval/prove_judge.sh <empty scratch dir>
# Env: BLENDER, plus NODE / GLTF_VALIDATOR_NODE_PATH / GODOT as for tools/check.py.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); F=$here/fixtures; O=${1:?scratch dir}
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
run() { "$B" -b --factory-startup --python "$F/$1" -- "$2" > /dev/null 2>&1 || echo "fixture $1 failed"; }
mkdir -p "$O"/ref "$O"/ref2/rock/tex "$O"/ref2/rock/jpg "$O"/ref3 "$O"/ref4
run refs1.py "$O/ref"; run refs1_door2.py "$O/ref"
run refs2.py "$O/ref2"
for t in coin rock mug barrel; do for v in good bad; do mkdir -p "$O/ref2/$t/$v"
  mv "$O/ref2/${t}_$v.glb" "$O/ref2/$t/$v/$t.glb" 2>/dev/null; mv "$O/ref2/${t}_$v.usdz" "$O/ref2/$t/$v/$t.usdz" 2>/dev/null; done; done
run rock_tex.py "$O/ref2/rock/tex/rock.glb"; run rock_jpg.py "$O/ref2/rock/jpg/rock.glb"
run refs3.py "$O/ref3"; run fence.py "$O/ref3"
run refs4.py "$O/ref4"; run sign_black.py "$O"
bad=0
while read -r task asset want; do
  case $task in ''|\#*) continue;; esac
  got=$(python3 "$here/tools/check.py" "$task" "$O/$asset" 2>&1 | tail -1 | awk '{print $3}')
  if [ "$got" = "$want" ]; then echo "ok    $task $asset $got"; else echo "WRONG $task $asset got $got want $want"; bad=1; fi
done < "$F/expect.txt"
exit $bad
