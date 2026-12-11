#!/bin/sh
# fetch_one.sh <id> <url>: download one Pexels clip and make a light 30 fps copy (short side 1080, max 20 s, no audio).
cd "$(dirname "$0")/stock"
id=$1; url=$2
[ -f "$id.mp4" ] && exit 0
curl -sL -A "Mozilla/5.0" -o "raw_$id.mp4" "$url" || exit 1
"$FF" -y -loglevel error -i "raw_$id.mp4" -t 20 -an -vf "scale='if(gt(iw,ih),-2,1080)':'if(gt(iw,ih),1080,-2)',fps=30" -c:v libx264 -crf 19 -preset fast "$id.mp4" && rm -f "raw_$id.mp4" && echo "ok $id"
