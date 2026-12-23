#!/usr/bin/env bash
# build_intro.sh КАДРИ_DIR ВИХІД.mp4 АУДІО.mp3
# Бере всі наявні кадри (кожен 2-й = чорновик 15 fps, усі = 30 fps).
set -euo pipefail
dir=$1; out=$2; audio=$3
list=$(mktemp)
last=518
prev=""
for i in $(seq 0 $last); do
  f=$(printf '%s/f%04d.png' "$dir" "$i")
  [ -f "$f" ] && prev=$f
  [ -n "$prev" ] || continue
  printf "file '%s'\nduration 0.0333333\n" "$(realpath "$prev")" >> "$list"
done
ffmpeg -v error -y -f concat -safe 0 -i "$list" -i "$audio" -map 0:v -map 1:a \
  -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,fps=30,format=yuv420p" \
  -t 17.3 -c:v libx264 -crf 17 -preset slow -c:a aac -b:a 256k -movflags +faststart "$out"
rm "$list"
