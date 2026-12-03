#!/bin/bash
# usage: post_daily.sh in.mp4 out.mp4   (run inside engine/, after build: needs build_tmp/alignment.json)
set -e
ffmpeg -v error -y -i "$1" -vf "unsharp=5:5:1.1:5:5:0.0" -c:v libx264 -preset ultrafast -crf 16 -pix_fmt yuv420p -c:a copy sharp_tmp.mp4
python captions3.py sharp_tmp.mp4 cap_tmp.mp4 build_tmp/alignment.json
ffmpeg -v error -y -i cap_tmp.mp4 -c:v libx264 -preset veryfast -crf 26 -pix_fmt yuv420p -c:a copy -movflags +faststart "$2"
rm -rf sharp_tmp.mp4 cap_tmp.mp4 capimg
