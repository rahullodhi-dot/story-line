"""Study how top long videos on a topic hold viewers (free, via yt-dlp).

For each topic it searches YouTube, keeps videos of 4-30 minutes, takes the
most viewed ones and downloads their metadata only (no video):
  - views, likes, comments, channel followers, duration, upload date
  - chapters (how the video is structured)
  - the "Most replayed" heatmap: 100 points, 0..1, relative replay intensity.
    It is NOT retention, but it shows which parts people rewatch and where
    interest is flat. The first-minute shape hints at how the intro works.

Usage:
    python heatmap_check.py --topics topics_retention.json --tag retention
Output:
    research/output/heatmap_<tag>.json   (full data per video)
    research/output/heatmap_<tag>.txt    (readable summary)
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

OUT_DIR = Path(__file__).parent / "output"
PER_QUERY = 15
MIN_S, MAX_S = 240, 1800
TOP_PER_TOPIC = 6


def ytdlp_json(args):
    cmd = [sys.executable, "-m", "yt_dlp", "-J", "--no-warnings", *args]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if res.returncode != 0 or not res.stdout:
        return None
    return json.loads(res.stdout)


def search(query):
    data = ytdlp_json(["--flat-playlist", f"ytsearch{PER_QUERY}:{query}"])
    return (data or {}).get("entries", []) or []


def details(video_id):
    data = ytdlp_json(["--skip-download", f"https://www.youtube.com/watch?v={video_id}"])
    if not data:
        return None
    return {
        "id": video_id,
        "title": data.get("title"),
        "channel": data.get("channel"),
        "followers": data.get("channel_follower_count"),
        "views": data.get("view_count"),
        "likes": data.get("like_count"),
        "comments": data.get("comment_count"),
        "duration": data.get("duration"),
        "upload_date": data.get("upload_date"),
        "language": data.get("language"),
        "chapters": [(round(c["start_time"]), c["title"]) for c in (data.get("chapters") or [])],
        "heatmap": [round(h["value"], 3) for h in (data.get("heatmap") or [])],
        "description": (data.get("description") or "")[:400],
    }


def summary_line(v):
    hm = v["heatmap"]
    dur = v["duration"] or 0
    lines = [f"- {v['title']} | {v['channel']} ({v['followers']} subs)",
             f"  views {v['views']}, likes {v['likes']}, comments {v['comments']}, "
             f"{dur // 60}:{dur % 60:02d}, {v['upload_date']}, lang {v['language']}"]
    if hm:
        n = len(hm)
        seg = lambda a, b: round(sum(hm[int(a * n):int(b * n)]) / max(1, int(b * n) - int(a * n)), 2)
        peak = max(range(n), key=lambda i: hm[i])
        lines.append(f"  heatmap avg: first10% {seg(0, .1)}, 10-30% {seg(.1, .3)}, "
                     f"30-70% {seg(.3, .7)}, last30% {seg(.7, 1)}; peak at {peak}% "
                     f"(~{int(dur * peak / 100) // 60}:{int(dur * peak / 100) % 60:02d})")
        lines.append("  curve: " + " ".join(str(int(x * 9)) for x in hm[::4]))
    else:
        lines.append("  heatmap: none (video too new or too few views)")
    if v["chapters"]:
        lines.append("  chapters: " + " | ".join(f"{s // 60}:{s % 60:02d} {t}" for s, t in v["chapters"]))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topics", required=True)
    ap.add_argument("--tag", default="retention")
    args = ap.parse_args()
    topics = json.loads(Path(args.topics).read_text(encoding="utf-8"))
    OUT_DIR.mkdir(exist_ok=True)

    result, text = {}, []
    for topic, queries in topics.items():
        print(f"[{topic}]", flush=True)
        seen = {}
        for q in queries:
            for e in search(q):
                d = e.get("duration") or 0
                if e.get("id") and MIN_S <= d <= MAX_S:
                    seen[e["id"]] = e.get("view_count") or 0
        top = sorted(seen, key=seen.get, reverse=True)[:TOP_PER_TOPIC]
        vids = []
        for vid in top:
            v = details(vid)
            if v:
                vids.append(v)
                print(f"  {v['views']:>10} {v['title'][:70]}", flush=True)
        result[topic] = vids
        text.append(f"\n=== {topic} ===")
        text.extend(summary_line(v) for v in vids)

    (OUT_DIR / f"heatmap_{args.tag}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    (OUT_DIR / f"heatmap_{args.tag}.txt").write_text("\n".join(text), encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
