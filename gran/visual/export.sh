#!/bin/sh
# Повний експорт тестової сцени -> out/GRAN_TEST_CAM07.mp4 (1080x1920, 30 fps)
# PYTHON=<python з numpy, soundfile, soxr>  JOBS=<паралельних процесів>
set -e
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3}; JOBS=${JOBS:-3}; DUR=12.6
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
mkdir -p out
TMP=$(mktemp -d)
$PYTHON audio/make_audio.py
pids=""; i=0
while [ $i -lt $JOBS ]; do
  FROM=$(awk "BEGIN{print int($DUR*30*$i/$JOBS)/30}"); TO=$(awk "BEGIN{print int($DUR*30*($i+1)/$JOBS)/30}")
  node render.js $FROM $TO $TMP/$i.mp4 & pids="$pids $!"
  echo "file '$i.mp4'" >> $TMP/list.txt
  i=$((i+1))
done
for p in $pids; do wait $p; done
ffmpeg -v error -y -f concat -safe 0 -i $TMP/list.txt -i audio/track.wav -map 0:v -map 1:a -c:v copy \
  -af loudnorm=I=-14:TP=-2.5:LRA=11 -ar 48000 -c:a aac -b:a 256k -video_track_timescale 15360 -movflags +faststart out/GRAN_TEST_CAM07.mp4
rm -rf "$TMP"
echo out/GRAN_TEST_CAM07.mp4
