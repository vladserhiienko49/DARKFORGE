#!/bin/sh
# Копія PART 03 з 2:18.2 пісні (без перших 7,2 с, які вже є в PART 02 v6). Запуск із capital/: sh tiktok/PART_03/build.sh
set -e
SRC=final/CAPITAL_PART_03.mp4; O=tiktok/PART_03/CAPITAL_PART_03_from_2m18s2.mp4; T=$(mktemp -d)
# кадри 216..247 перекодовуються (зріз не на ключовому кадрі), з 248-го копіюються без змін
ffmpeg -v error -y -i $SRC -an -vf "select=between(n\,216\,247),setpts=N/30/TB" -r 30 -c:v libx264 -preset slow -crf 17 -maxrate 20M -bufsize 40M -profile:v high -level 4.2 -g 60 -video_track_timescale 15360 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv $T/head.mp4
ffmpeg -v error -y -ss 8.266667 -i $SRC -an -c copy -video_track_timescale 15360 $T/tail.mp4
printf "file '%s'\n" $T/head.mp4 $T/tail.mp4 > $T/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/list.txt -i $SRC -filter_complex "[1:a]atrim=start=7.2,asetpts=PTS-STARTPTS[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 320k -t 57.8 -movflags +faststart $O
rm -rf $T; echo $O
