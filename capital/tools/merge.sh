#!/bin/sh
# Об'єднати готові частини без перекодування відео; звук береться з оригінального mp3 (без пауз на стиках).
set -e
cd "$(dirname "$0")/.."
ls final/CAPITAL_PART_0*.mp4 | sed "s|final/|file '|;s|$|'|" > final/list.txt
ffmpeg -v error -y -f concat -safe 0 -i final/list.txt -i audio/capital.mp3 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart final/CAPITAL_FULL.mp4
rm final/list.txt; echo final/CAPITAL_FULL.mp4
