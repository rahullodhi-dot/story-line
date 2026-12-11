"""Check YouTube competition for candidate topics (free, via yt-dlp search).

For each topic it runs a few searches (English and Hinglish), keeps videos
up to 3 minutes long (Shorts-length), and reports:
  - shorts:     how many Shorts-length videos the searches returned
  - median:     median views of those Shorts (proven demand)
  - max:        the biggest Short's views
  - over_100k:  how many Shorts passed 100K views
  - small_hits: Shorts with 50K+ views from channels that appear only once
                (a hint that a small channel can win this topic)

Reading it:
  high median + few results  = demand, weak competition  -> best
  high median + many 1M hits = demand, strong competition -> needs a sharp angle
  low median                 = low demand on YouTube      -> skip

Usage:
    python competition_check.py
Output:
    research/output/competition.csv
    research/output/competition_videos.csv
"""

import csv
import json
import statistics
import subprocess
import sys
from collections import Counter
from pathlib import Path

OUT_DIR = Path(__file__).parent / "output"
PER_QUERY = 30
MAX_SECONDS = 180

TOPICS = {
    "pyaj lahsun": ["why hindus dont eat onion garlic", "pyaj lahsun kyu nahi khate"],
    "gods blue": ["why krishna is blue", "why hindu gods are blue", "bhagwan neele kyu hai"],
    "men earrings": ["why indian men wear earrings", "karnavedha sanskar", "ladke kaan kyu chhidwate hai"],
    "tilak": ["why hindus wear tilak", "tilak kyu lagate hai"],
    "touch feet": ["why do indians touch feet", "pair kyu chhute hai"],
}


def search(query):
    cmd = [sys.executable, "-m", "yt_dlp", "--flat-playlist", "-J",
           f"ytsearch{PER_QUERY}:{query}"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if res.returncode != 0 or not res.stdout:
        print(f"  ! search failed: {query}")
        return []
    return json.loads(res.stdout).get("entries", [])


def main():
    import argparse
    global TOPICS
    ap = argparse.ArgumentParser()
    ap.add_argument("--topics", help="JSON file {topic: [queries]} to use instead of the built-in list")
    ap.add_argument("--tag", default="", help="suffix for output file names")
    ap.add_argument("--long", action="store_true", help="keep long videos (over 4 min) instead of Shorts")
    args = ap.parse_args()
    if args.topics:
        TOPICS = json.loads(Path(args.topics).read_text(encoding="utf-8"))
    sfx = f"_{args.tag}" if args.tag else ""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary, videos = [], []
    for topic, queries in TOPICS.items():
        print(f"== {topic}")
        seen = {}
        for q in queries:
            for e in search(q):
                vid = e.get("id")
                dur = e.get("duration") or 0
                views = e.get("view_count")
                if not vid or vid in seen or views is None:
                    continue
                if (args.long and dur < 240) or (not args.long and dur > MAX_SECONDS):
                    continue
                seen[vid] = {
                    "topic": topic, "query": q, "views": views, "seconds": int(dur),
                    "channel": e.get("channel") or "", "title": e.get("title") or "",
                    "url": f"https://www.youtube.com/shorts/{vid}",
                }
        vids = sorted(seen.values(), key=lambda v: v["views"], reverse=True)
        videos.extend(vids)
        views = [v["views"] for v in vids]
        chan_count = Counter(v["channel"] for v in vids)
        small_hits = sum(1 for v in vids if v["views"] >= 50_000 and chan_count[v["channel"]] == 1)
        row = {
            "topic": topic,
            "shorts": len(vids),
            "median": int(statistics.median(views)) if views else 0,
            "max": max(views) if views else 0,
            "over_100k": sum(1 for x in views if x >= 100_000),
            "small_hits": small_hits,
        }
        summary.append(row)
        print(f"  shorts={row['shorts']} median={row['median']:,} max={row['max']:,} "
              f"over_100k={row['over_100k']} small_hits={small_hits}")
        for v in vids[:3]:
            print(f"    {v['views']:>10,}  {v['seconds']:>3}s  {v['channel'][:20]:<20} {v['title'][:60]}")

    with open(OUT_DIR / f"competition{sfx}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)
    with open(OUT_DIR / f"competition_videos{sfx}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(videos[0].keys()))
        w.writeheader()
        w.writerows(videos)
    print("\nSaved output/competition.csv and output/competition_videos.csv")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
