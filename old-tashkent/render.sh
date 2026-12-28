#!/usr/bin/env bash
# Renders every frame of the four scenes into build/. Finished frames are skipped,
# so an interrupted render can simply be started again.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3.13}"
pids=()
for job in street:120 wall:120 roofs:144 bazaar:120; do
  "$PY" scenes.py "${job%:*}" 960 540 5 "0:${job#*:}:1" "$PWD/build/f_${job%:*}" & pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
