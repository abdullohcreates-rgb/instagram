#!/usr/bin/env bash
# Renders every frame of the three scenes into build/. Finished frames are skipped,
# so an interrupted render can simply be started again.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3.13}"
pids=()
"$PY" scenes.py street 960 540 5 0:120:1 "$PWD/build/f_street" & pids+=($!)
"$PY" scenes.py gate   960 540 5 0:120:1 "$PWD/build/f_gate"   & pids+=($!)
"$PY" scenes.py bazaar 960 540 5 0:144:1 "$PWD/build/f_bazaar" & pids+=($!)
for p in "${pids[@]}"; do wait "$p"; done
