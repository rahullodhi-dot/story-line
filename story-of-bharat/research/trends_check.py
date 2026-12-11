"""Compare candidate topics on Google Trends (India) for YouTube and web search.

Google Trends compares at most 5 terms per request and scales each request
to its own 0-100. To compare many terms, every batch includes one shared
anchor term, and all values are rescaled against that anchor.

For each topic the script reports:
  - avg:   mean interest over the last 12 months (relative, anchor-scaled)
  - last3: mean of the last 3 months
  - trend: last3 / first3 of the 12 months (>1 = rising, <1 = falling)

Usage:
    python trends_check.py
Output:
    research/output/trends.csv
"""

import csv
import time
from pathlib import Path

from pytrends.request import TrendReq

OUT_DIR = Path(__file__).parent / "output"
ANCHOR = "hindu gods"

# Short search terms; long full questions are too rare for Trends.
TOPICS = [
    "touch feet",
    "tilak",
    "eat with hands",
    "krishna blue",
    "why gods blue",
    "kada",
    "men earrings",
    "worship idols",
    "worship cows",
    "so many gods",
    "janeu",
    "pyaj lahsun",
    "shaadi talwar",
    "pooja ghanti",
]

SOURCES = {"youtube": "youtube", "web": ""}


def batches(items, size=4):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def fetch(pt, terms, gprop):
    for attempt in range(4):
        try:
            pt.build_payload(terms, timeframe="today 12-m", geo="IN", gprop=gprop)
            return pt.interest_over_time()
        except Exception as exc:
            wait = 20 * (attempt + 1)
            print(f"  ! {exc.__class__.__name__}: waiting {wait}s")
            time.sleep(wait)
    return None


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pt = TrendReq(hl="en-IN", tz=-330)
    rows = []
    for source, gprop in SOURCES.items():
        print(f"== {source}")
        for group in batches(TOPICS):
            terms = [ANCHOR] + group
            df = fetch(pt, terms, gprop)
            if df is None or df.empty:
                print(f"  no data for {group}")
                continue
            anchor_avg = df[ANCHOR].mean() or 1
            for t in group:
                s = df[t]
                n = len(s)
                q = max(n // 4, 1)
                first3, last3 = s.iloc[:q].mean(), s.iloc[-q:].mean()
                row = {
                    "source": source,
                    "topic": t,
                    "avg": round(100 * s.mean() / anchor_avg, 1),
                    "last3": round(100 * last3 / anchor_avg, 1),
                    "trend": round(last3 / first3, 2) if first3 else "",
                }
                rows.append(row)
                print(f"  {t:<16} avg={row['avg']:<6} last3={row['last3']:<6} trend={row['trend']}")
            time.sleep(8)

    with open(OUT_DIR / "trends.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["source", "topic", "avg", "last3", "trend"])
        w.writeheader()
        w.writerows(rows)
    print(f"\nAnchor '{ANCHOR}' = 100. Saved output/trends.csv")


if __name__ == "__main__":
    main()
