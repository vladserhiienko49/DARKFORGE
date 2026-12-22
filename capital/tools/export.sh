#!/bin/sh
# Експорт частини: tools/export.sh 01 0 68.8  -> final/CAPITAL_PART_01.mp4
# Кадри рендеряться 4 процесами; шматки склеюються без перекодування, аудіо накладається один раз.
set -e
cd "$(dirname "$0")/.."; N=$1; FROM=$2; TO=$3; TMP=renders/chunks_$N; rm -rf $TMP; mkdir -p $TMP final
python3 - "$FROM" "$TO" > $TMP/ranges <<'PY'
import sys
a, b = (round(float(x) * 30) for x in sys.argv[1:3])
for i in range(4): print(i, (a + (b - a) * i // 4) / 30, (a + (b - a) * (i + 1) // 4) / 30)
PY
pids=""
while read i f t; do VIDEO_ONLY=1 node anim/render.js $f $t $TMP/$i.mp4 & pids="$pids $!"; done < $TMP/ranges
for p in $pids; do wait $p; done
for i in 0 1 2 3; do echo "file '$i.mp4'"; done > $TMP/list.txt
DUR=$(python3 -c "print((round($TO*30)-round($FROM*30))/30)")
ffmpeg -v error -y -f concat -safe 0 -i $TMP/list.txt -ss $FROM -t $DUR -i audio/capital.mp3 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -video_track_timescale 15360 -movflags +faststart final/CAPITAL_PART_$N.mp4
rm -rf $TMP
echo final/CAPITAL_PART_$N.mp4
