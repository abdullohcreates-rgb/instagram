#!/usr/bin/env bash
# Renders the four scenes in Full HD into build/film/. Clean key frames every 8th frame, a fast
# geometry pass for every frame, then tween.py fills the frames in between. Finished files are skipped.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3.13}"; F="$PWD/build/film"
for job in roofs:121 street:105 bazaar:121 canal:121; do
  n="${job%:*}"; e="${job#*:}"
  "$PY" scenes.py "$n" 1920 1080 14 "0:$e:8" "$F/$n/k"
  GEO=8 "$PY" scenes.py "$n" 1920 1080 1 "0:$e:1" "$F/$n/g"
  "$PY" tween.py "$F/$n/k" "$F/$n/g" "$F/$n/f"
done
