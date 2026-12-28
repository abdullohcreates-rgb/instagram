#!/usr/bin/env bash
# Joins the rendered frames, titles and music into one MP4: ./edit.sh [output.mp4]
set -euo pipefail
OUT="$(realpath -m "${1:-$(dirname "$0")/build/old-tashkent.mp4}")"
cd "$(dirname "$0")/build"
G="eq=contrast=1.07:saturation=1.10:gamma=1.02,colorbalance=rm=.025:bm=-.03:bs=.02,vignette=PI/6.5"
T() { echo "format=rgba,fade=in:st=$1:d=.8:alpha=1,fade=out:st=$2:d=.8:alpha=1"; }
ffmpeg -v error -y -framerate 24 -i f_street/%04d.jpg -framerate 24 -i f_gate/%04d.jpg -framerate 24 -i f_bazaar/%04d.jpg \
 -loop 1 -framerate 24 -t 6 -i t_title.png -loop 1 -framerate 24 -t 6 -i t_gate.png -loop 1 -framerate 24 -t 7 -i t_baz.png -loop 1 -framerate 24 -t 4 -i t_end.png -f lavfi -t 4 -i color=black:s=1280x720:r=24 -t 18.2 -i music.wav \
 -filter_complex "[3]$(T .7 3.6)[a];[4]$(T .8 3.5)[b];[5]$(T .8 4.2)[c];[6]$(T .7 3.1)[d];
 [0]scale=1280:720:flags=lanczos,$G,format=yuv420p[v0];[1]scale=1280:720:flags=lanczos,$G,format=yuv420p[v1];[2]scale=1280:720:flags=lanczos,$G,format=yuv420p[v2];
 [v0][a]overlay=shortest=1,fade=in:d=.8,settb=1/24[s0];[v1][b]overlay=shortest=1,settb=1/24[s1];[v2][c]overlay=shortest=1,settb=1/24[s2];[7][d]overlay=shortest=1,settb=1/24[s3];
 [s0][s1]xfade=duration=.5:offset=4.5[x];[x][s2]xfade=duration=.5:offset=9[y];[y][s3]xfade=transition=fadeblack:duration=.8:offset=14.2,scale=1920:1080:flags=lanczos,noise=alls=4:allf=t,format=yuv420p[v]" \
 -map "[v]" -map 8:a -af afade=out:st=15.7:d=2.5 -c:v libx264 -crf 19 -preset veryfast -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
