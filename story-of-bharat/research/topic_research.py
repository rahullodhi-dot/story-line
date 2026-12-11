"""Topic demand research for Story of Bharat.

Pulls free autocomplete suggestions from YouTube and Google (India, English
and Hindi) for many seed phrases, then ranks each suggestion by how strongly
it shows up. A suggestion ranks higher when it:
  - appears near the top of the autocomplete list (more searched),
  - appears for several seeds,
  - appears on both YouTube and Google.

Autocomplete gives no real search volume. The score is a relative signal
for comparing topics, not a view count.

Usage:
    python topic_research.py            # full run
    python topic_research.py --quick    # fewer seeds, no a-z expansion
Output:
    research/output/suggestions_raw.csv
    research/output/topics_ranked.csv
"""

import argparse
import csv
import json
import string
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

OUT_DIR = Path(__file__).parent / "output"
URL = "https://suggestqueries.google.com/complete/search"

# Seeds that get a-z expansion on YouTube ("why do hindus a", "... b", ...).
CORE_SEEDS = [
    "why do hindus",
    "why do indians",
    "why hindu",
    "origin of indian",
    "real story of",
    "history of indian",
]

# Seeds queried once on each source.
PLAIN_SEEDS = [
    "why do hindu", "why do hindus wear", "why do hindus worship",
    "why do hindus not", "why do indian women", "why do indian men",
    "why indian", "why do we", "why is it", "why temples",
    "why hindu gods", "why lord", "why shiva", "why hanuman", "why krishna",
    "why ganesha", "why ram", "why do brahmins", "why married women",
    "why sindoor", "why mangalsutra", "why tilak", "why janeu",
    "origin of", "history of", "story behind", "secret of",
    "ancient india", "ancient indian", "mughal", "british india",
    "indian food origin", "where did samosa", "where did chai",
    "who invented", "invented in india", "did you know india",
    "facts about india", "unknown facts india",
    # Hindi and Hinglish
    "hindu kyu", "kyu karte hai", "kyon", "ka rahasya", "ka itihas",
    "ki kahani", "kyu nahi khate", "hindu dharm mein", "shastra ke anusar",
    "mandir mein", "shaadi mein kyu", "pooja mein kyu",
]

QUICK_SEEDS = ["why do hindus", "why do indians", "origin of", "history of",
               "hindu kyu", "kyu karte hai"]

# Words that mark a suggestion as a fit for the channel.
FIT_WORDS = [
    "hindu", "india", "indian", "bharat", "temple", "mandir", "god", "goddess",
    "shiva", "vishnu", "krishna", "ram", "hanuman", "ganesh", "durga", "kali",
    "veda", "vedic", "ancient", "mughal", "british", "history", "origin",
    "itihas", "rahasya", "kahani", "kyu", "kyon", "puja", "pooja", "shaadi",
    "marriage", "wedding", "sindoor", "mangalsutra", "tilak", "janeu", "kada",
    "cow", "cremat", "burn", "dead", "diwali", "holi", "brahmin", "caste",
    "sanskrit", "yoga", "chai", "samosa", "biryani", "spice", "king", "raja",
    "empire", "invent", "dharm", "shastra", "karma", "mantra", "idol",
    "beef", "veg", "earring", "bindi", "rudraksha",
]

# Words that mark a suggestion as off-topic (news, exams, markets, songs).
JUNK_WORDS = [
    "stock", "market", "share", "rupee", "class ", "semester", "notes", "mcq",
    "song", "lyrics", "status", "news", "today", "live", "match", "cricket",
    "movie", "trailer", "ipl", "pdf", "question paper", "upsc", "ssc",
    "korean", "girlfriend", "boyfriend", "meme", "roast", "minecraft",
]


def fetch(query, source, lang):
    """Return the autocomplete list for one query. source: 'yt' or 'web'."""
    params = {"client": "firefox", "hl": lang, "gl": "IN", "q": query}
    if source == "yt":
        params["ds"] = "yt"
    url = URL + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8", "replace"))
                return data[1]
        except Exception as exc:  # network hiccup or rate limit
            if attempt == 2:
                print(f"  ! failed: {source} '{query}': {exc}")
                return []
            time.sleep(2 * (attempt + 1))
    return []


def is_fit(text):
    t = text.lower()
    if any(j in t for j in JUNK_WORDS):
        return False
    return any(w in t for w in FIT_WORDS)


def build_jobs(quick):
    jobs = []
    seeds = QUICK_SEEDS if quick else CORE_SEEDS + PLAIN_SEEDS
    for seed in seeds:
        for source in ("yt", "web"):
            jobs.append((seed, source))
    if not quick:
        for seed in CORE_SEEDS:
            for ch in string.ascii_lowercase:
                jobs.append((f"{seed} {ch}", "yt"))
    return jobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--delay", type=float, default=0.25)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs = build_jobs(args.quick)
    print(f"{len(jobs)} queries...")

    raw_rows = []
    # suggestion -> stats
    stats = defaultdict(lambda: {"yt_score": 0, "web_score": 0,
                                 "seeds": set(), "best_rank": 99})
    for i, (query, source) in enumerate(jobs, 1):
        lang = "hi" if any(w in query for w in ("kyu", "kyon", "ka ", "ki ",
                                                "mein", "dharm", "shastra")) else "en"
        suggestions = fetch(query, source, lang)
        for rank, sug in enumerate(suggestions, 1):
            sug = sug.strip().lower()
            if not sug or sug == query.lower():
                continue
            raw_rows.append([query, source, rank, sug])
            s = stats[sug]
            points = 11 - min(rank, 10)  # rank 1 = 10 points, rank 10 = 1
            s["yt_score" if source == "yt" else "web_score"] += points
            s["seeds"].add(query)
            s["best_rank"] = min(s["best_rank"], rank)
        if i % 25 == 0:
            print(f"  {i}/{len(jobs)}")
        time.sleep(args.delay)

    with open(OUT_DIR / "suggestions_raw.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["seed", "source", "rank", "suggestion"])
        w.writerows(raw_rows)

    ranked = []
    for sug, s in stats.items():
        both = s["yt_score"] > 0 and s["web_score"] > 0
        total = s["yt_score"] + s["web_score"] + (10 if both else 0)
        ranked.append({
            "suggestion": sug,
            "total": total,
            "yt_score": s["yt_score"],
            "web_score": s["web_score"],
            "on_both": "yes" if both else "",
            "seed_count": len(s["seeds"]),
            "best_rank": s["best_rank"],
            "channel_fit": "yes" if is_fit(sug) else "",
        })
    ranked.sort(key=lambda r: (r["channel_fit"] == "yes", r["total"]), reverse=True)

    with open(OUT_DIR / "topics_ranked.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ranked[0].keys()))
        w.writeheader()
        w.writerows(ranked)

    fit = [r for r in ranked if r["channel_fit"]]
    print(f"\n{len(stats)} unique suggestions, {len(fit)} fit the channel.")
    print("\nTop 40 channel-fit topics:")
    for r in fit[:40]:
        print(f"{r['total']:>4}  yt={r['yt_score']:<3} web={r['web_score']:<3} "
              f"{'BOTH' if r['on_both'] else '    '}  {r['suggestion']}")


if __name__ == "__main__":
    main()
