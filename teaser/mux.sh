#!/bin/bash
# usage: mux.sh video.mp4 mix.wav out.mp4
set -e
ffmpeg -y -loglevel error -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11,aresample=48000" -c:a aac -b:a 320k -ar 48000 -ac 2 \
  -t 30 -movflags +faststart "$3"
