#!/usr/bin/env bash
# Joins the rendered frames, the 1871-72 photograph, titles and music: ./edit.sh [output.mp4]
set -euo pipefail
OUT="$(realpath -m "${1:-$(dirname "$0")/build/old-tashkent.mp4}")"
cd "$(dirname "$0")/build"
G="scale=1280:720:flags=lanczos,eq=contrast=1.07:saturation=1.08:gamma=1.02,vignette=PI/6.5,format=yuv420p"
T() { echo "format=rgba,fade=in:st=$1:d=0.8:alpha=1,fade=out:st=$2:d=0.7:alpha=1"; }
still() { echo "-loop 1 -framerate 24 -t $2 -i $1"; }
ffmpeg -v error -y \
  -framerate 24 -i f_street/%04d.jpg -framerate 24 -i f_wall/%04d.jpg -framerate 24 -i f_roofs/%04d.jpg -framerate 24 -i f_bazaar/%04d.jpg \
  $(still t_title.png 5) $(still t_wall.png 5) $(still t_roofs.png 6) $(still t_bazaar.png 5) $(still t_end.png 4) \
  $(still ../sources/kukeldash-1871-72.jpg 6) -f lavfi -t 4 -i color=black:s=1280x720:r=24 -t 22.7 -i music.wav \
  -filter_complex "[4]$(T 0.7 3.6)[a];[5]$(T 0.7 3.6)[b];[6]$(T 2.2 4.8)[c];[7]$(T 0.7 3.6)[d];[8]$(T 0.6 3.1)[e];
  [9]crop=986:555:17:185,scale=1280:720:flags=lanczos,vignette=PI/6.5,format=rgba,fade=out:st=1.1:d=1.1:alpha=1[ph];
  [0]$G[v0];[1]$G[v1];[2]$G[v2];[3]$G[v3];
  [v0][a]overlay=shortest=1,fade=in:d=0.8,settb=1/24[s0];[v1][b]overlay=shortest=1,settb=1/24[s1];
  [v2][ph]overlay=shortest=1[p];[p][c]overlay=shortest=1,settb=1/24[s2];[v3][d]overlay=shortest=1,settb=1/24[s3];[10][e]overlay=shortest=1,settb=1/24[s4];
  [s0][s1]xfade=duration=0.5:offset=4.5[x1];[x1][s2]xfade=duration=0.5:offset=9[x2];[x2][s3]xfade=duration=0.5:offset=14.5[x3];
  [x3][s4]xfade=transition=fadeblack:duration=0.8:offset=18.7,scale=1920:1080:flags=lanczos,noise=alls=4:allf=t,format=yuv420p[v]" \
  -map "[v]" -map 11:a -af afade=out:st=20.2:d=2.5 -c:v libx264 -crf 19 -preset veryfast -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
