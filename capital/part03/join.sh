#!/bin/sh
# Увесь кліп: відео трьох частин копіюється без перекодування, звук береться один раз з оригіналу
# (прямий concat накопичує затримку AAC ~23 мс на частину). Результат: final/CAPITAL_FULL.mp4
set -e
cd "$(dirname "$0")/.."
L=$(mktemp); for n in 01 02 03; do echo "file '$PWD/final/CAPITAL_PART_$n.mp4'"; done > "$L"
ffmpeg -v error -y -f concat -safe 0 -i "$L" -i audio/capital.mp3 -t 196 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -video_track_timescale 15360 -movflags +faststart final/CAPITAL_FULL.mp4
rm -f "$L"; echo final/CAPITAL_FULL.mp4
