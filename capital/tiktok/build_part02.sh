#!/bin/sh
# TikTok PART 2 (з capital/): кадри 287.. із final/v4, звук з оригінального треку з 78.3667 с (1:18.37) до 2:11.0
S=78.366667; D=52.633333
ffmpeg -v error -y -i final/v4/CAPITAL_PART_02_v4.mp4 -ss $S -t $D -i audio/capital.mp3 -map 0:v -map 1:a \
  -vf "trim=start_frame=287,setpts=PTS-STARTPTS" -af "afade=t=in:d=0.015,afade=t=out:st=52.55:d=0.083" \
  -c:v libx264 -preset slow -crf 17 -maxrate 20M -bufsize 40M -profile:v high -level 4.2 -g 60 -video_track_timescale 15360 \
  -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 320k -movflags +faststart tiktok/PART_02/CAPITAL_TikTok_PART2.mp4
