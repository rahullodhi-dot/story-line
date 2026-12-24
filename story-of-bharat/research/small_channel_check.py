"""Recent small-channel check for documentary topics (free, via yt-dlp).

For each topic it runs each query twice: by relevance and by upload date,
keeps long videos (4 min or more), and fetches full metadata so it knows
the channel's subscribers and the upload date.

Per topic it reports:
  - n_long:        long on-topic videos found
  - small_recent:  videos from channels under SMALL_SUBS subs, uploaded in the last 12 months
  - small_max:     best views among those (can a small channel win here?)
  - small_200k:    how many of those passed 200K... (rare, very strong signal)
  - big_max:       best views of any long video (overall demand)

Usage:
    python -I small_channel_check.py --topics topics_connect.json --tag connect
Output:
    output/small_<tag>.txt  (views|subs|date|dur|lang|channel|title|id per topic)
    output/small_<tag>_summary.csv
"""
import argparse, csv, json, subprocess, sys, datetime
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(__file__).parent / "output"
PER = 12
SMALL_SUBS = 10000


def run(query):
    cmd = [sys.executable, "-m", "yt_dlp", "-j", "--skip-download", "--no-warnings",
           "--ignore-errors", "--match-filter", "duration >= 240", query]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    out = []
    for line in r.stdout.splitlines():
        try:
            out.append(json.loads(line))
        except Exception:
            pass
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topics", required=True)
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    topics = json.loads(Path(a.topics).read_text(encoding="utf-8"))
    cutoff = (datetime.date.today() - datetime.timedelta(days=365)).strftime("%Y%m%d")
    jobs = [(t, f"{p}{PER}:{q}") for t, qs in topics.items() for q in qs for p in ("ytsearch", "ytsearchdate")]
    with ThreadPoolExecutor(6) as ex:
        results = list(ex.map(lambda j: (j[0], run(j[1])), jobs))
    per = {t: {} for t in topics}
    for t, vids in results:
        for v in vids:
            per[t][v["id"]] = v
    OUT.mkdir(exist_ok=True)
    rows = []
    with open(OUT / f"small_{a.tag}.txt", "w", encoding="utf-8") as f:
        for t, vids in per.items():
            f.write(f"\n== {t}\n")
            vs = sorted(vids.values(), key=lambda v: -(v.get("view_count") or 0))
            small = [v for v in vs if (v.get("channel_follower_count") or 0) < SMALL_SUBS
                     and (v.get("upload_date") or "0") >= cutoff]
            for v in vs:
                f.write("|".join(str(x) for x in [v.get("view_count"), v.get("channel_follower_count"),
                        v.get("upload_date"), v.get("duration"), v.get("language"), v.get("channel"),
                        (v.get("title") or "")[:90], v["id"]]) + "\n")
            rows.append({"topic": t, "n_long": len(vs), "small_recent": len(small),
                         "small_max": max([v.get("view_count") or 0 for v in small], default=0),
                         "small_10k": sum((v.get("view_count") or 0) >= 10000 for v in small),
                         "big_max": max([v.get("view_count") or 0 for v in vs], default=0)})
    rows.sort(key=lambda r: -r["small_max"])
    with open(OUT / f"small_{a.tag}_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
