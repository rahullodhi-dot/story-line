#!/bin/bash
# copy the newest Gemini download (newer than the last one taken) to assets/gemini/$1.png
cd /c/Users/vedan/Downloads; f=$(ls -t Gemini_Generated_Image_*.png | head -1); D=/c/Users/vedan/Downloads/story-line/story-of-bharat/reel15_plumcake/assets
if [ "$f" == "$(cat $D/.last 2>/dev/null)" ]; then echo "NO NEW FILE"; exit 1; fi
cp "$f" $D/gemini/$1.png; echo "$f" > $D/.last; echo "$1 <- $f"
