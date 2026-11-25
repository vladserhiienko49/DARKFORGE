#!/bin/bash
# DARKFORGE - THE WORLD AWAKENS: post-process rendered EXRs, mix audio, encode the TikTok MP4.
# usage: ./assemble.sh EXR_DIR FRAMES_DIR
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
EXR="$1"; FR="$2"
mkdir -p "$FR" "$HERE/output"
python3 "$HERE/post/post.py" "$EXR" "$FR" --workers 4
python3 "$HERE/audio/mix.py"
ffmpeg -y -loglevel error -framerate 30 -i "$FR/p%05d.png" -i "$HERE/audio/mix.wav" \
  -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 -tune film -pix_fmt yuv420p -profile:v high -level 4.2 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11,aresample=48000" -c:a aac -b:a 320k -ar 48000 -ac 2 \
  -shortest -movflags +faststart "$HERE/output/DARKFORGE_THE_WORLD_AWAKENS.mp4"
echo "DONE: $HERE/output/DARKFORGE_THE_WORLD_AWAKENS.mp4"
