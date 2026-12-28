#!/usr/bin/env bash
# Joins the finished frames, the 1871-72 photograph, titles and sound: ./edit.sh [output.mp4]
set -euo pipefail
OUT="$(realpath -m "${1:-$(dirname "$0")/build/old-tashkent.mp4}")"
cd "$(dirname "$0")/build"
G="settb=1/24,eq=contrast=1.05:saturation=1.06,unsharp=3:3:0.35,vignette=PI/7,format=yuv420p"
T() { echo "format=rgba,fade=in:st=$1:d=0.7:alpha=1,fade=out:st=$2:d=0.6:alpha=1"; }
still() { echo "-loop 1 -framerate 24 -t $2 -i $1"; }
ffmpeg -v error -y \
  -framerate 24 -i film/roofs/f/%04d.jpg -framerate 24 -i film/street/f/%04d.jpg -framerate 24 -i film/bazaar/f/%04d.jpg -framerate 24 -i film/canal/f/%04d.jpg \
  $(still t_title.png 6) $(still t_roofs.png 6) $(still t_street.png 6) $(still t_bazaar.png 6) $(still t_canal.png 6) $(still t_end.png 4) \
  $(still ../sources/kukeldash-1871-72.jpg 6) -f lavfi -t 4 -i color=black:s=1920x1080:r=24 -t 22 -i music.wav \
  -filter_complex "[4]$(T 0.1 1.0)[t0];[5]$(T 2.3 4.1)[t1];[6]$(T 0.7 3.4)[t2];[7]$(T 0.7 4.0)[t3];[8]$(T 0.7 4.0)[t4];[9]$(T 0.6 3.1)[t5];
  [10]crop=986:555:17:185,scale=1920:1080:flags=lanczos,format=rgba,fade=out:st=1.2:d=1.1:alpha=1[ph];
  [0]$G[v0];[1]$G[v1];[2]$G[v2];[3]$G[v3];
  [v0][ph]overlay=shortest=1[a0];[a0][t0]overlay=shortest=1[a1];[a1][t1]overlay=shortest=1,fade=in:d=0.6,settb=1/24[s0];
  [v1][t2]overlay=shortest=1,settb=1/24[s1];[v2][t3]overlay=shortest=1,settb=1/24[s2];[v3][t4]overlay=shortest=1,settb=1/24[s3];[11][t5]overlay=shortest=1,settb=1/24[s4];
  [s0][s1]xfade=duration=0.5:offset=4.5[x1];[x1][s2]xfade=duration=0.5:offset=8.3[x2];[x2][s3]xfade=duration=0.5:offset=12.8[x3];
  [x3][s4]xfade=transition=fadeblack:duration=0.8:offset=17.0,noise=alls=3:allf=t,format=yuv420p[v]" \
  -map "[v]" -map 12:a -af afade=out:st=18.6:d=2.2 -c:v libx264 -crf 17 -preset fast -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
