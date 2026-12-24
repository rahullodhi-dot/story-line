#!/bin/sh
# Download Pexels clips listed in urls.txt, then make a light 30 fps copy (short side 1080, max 20 s, no audio).
cd "$(dirname "$0")/stock"
FF=$(python -c "import sys; sys.path.insert(0,'../../engine'); from core import FFMPEG; print(FFMPEG)")
while read id url; do
  url=$(printf %s "$url" | tr -d ""); [ -z "$id" ] && continue
  [ -f "$id.mp4" ] && continue
  [ -f "raw_$id.mp4" ] || curl -sL --retry 3 -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36" -o "raw_$id.mp4" "$url"
  "$FF" -y -loglevel error -i "raw_$id.mp4" -t 20 -an -vf "scale='if(gt(iw,ih),-2,1080)':'if(gt(iw,ih),1080,-2)',fps=30" -c:v libx264 -crf 19 -preset fast "$id.mp4" < /dev/null && rm -f "raw_$id.mp4"
  echo "ok $id"
done < ../${1:-urls.txt}
