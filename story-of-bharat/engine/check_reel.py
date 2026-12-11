"""Pre-render checklist for a Short/Reel project folder (cinematic-skill layout).

Usage: python check_reel.py <project dir>
Reads script.json, audio/timing.json (if built) and scene.py, then flags the
problems our analytics showed (reel 3: 47.5% swiped away, sharp drop in the last 5 s).
Exit code 1 if any FAIL.
"""
import json, os, re, sys

CTA = r"\b(watch the full|full story|subscribe|follow|like and|comment below|next part|part \d|on the channel|link in)\b"
WEAK_OPEN = r"^(hello|hi|welcome|today we|in this video|let's|let us)\b"  # 'did you know' is the user's chosen hook style
WPM_MIN, WPM_MAX = 150, 190


def main(d):
    res = []
    add = lambda lvl, msg: res.append((lvl, msg))
    script = json.load(open(os.path.join(d, "script.json"), encoding="utf-8"))
    lines = [l for t in script["takes"] for l in t["lines"]]
    first, last = lines[0]["text"], lines[-1]["text"]

    # hook
    if re.search(WEAK_OPEN, first.strip().lower()):
        add("FAIL", f"Hook opens with a warm-up phrase: '{first[:40]}'. Start on the shocking fact.")
    nw = len(first.split())
    if nw > 12:
        add("WARN", f"Hook line has {nw} words. Keep it <= 12 so it lands in ~3 s.")
    # ending
    if re.search(CTA, last.lower()):
        add("FAIL", f"Last line is a CTA ('{last[:50]}'). Viewers swipe on CTAs. End on a punch line instead.")
    if not last.rstrip().endswith(("?", "!", ".", "...")):
        add("WARN", "Last line has no clear end punctuation.")

    # timing
    tp = os.path.join(d, "audio", "timing.json")
    if os.path.exists(tp):
        tm = json.load(open(tp, encoding="utf-8"))
        segs = tm["segments"]
        if segs[0]["start"] > 0.5:
            add("FAIL", f"First word at {segs[0]['start']:.2f}s. Must be <= 0.5 s.")
        if segs[0]["end"] - segs[0]["start"] > 3.5:
            add("WARN", f"Hook line lasts {segs[0]['end'] - segs[0]['start']:.1f}s. Aim for <= 3.5 s.")
        tail = tm["total_duration"] - segs[-1]["end"]
        if tail > 0.6:
            add("FAIL", f"{tail:.1f}s of silence after the last word. Cut to <= 0.5 s so the Short loops.")
        words = sum(len(s["vo"].split()) for s in segs)
        speech = sum(s["end"] - s["start"] for s in segs)
        wpm = 60 * words / max(speech, 1)
        if not WPM_MIN <= wpm <= WPM_MAX:
            add("WARN", f"Speech pace {wpm:.0f} wpm. Target {WPM_MIN}-{WPM_MAX}.")
        gaps = [b["start"] - a["end"] for a, b in zip(segs, segs[1:])]
        if gaps and max(gaps) > 0.5:
            add("WARN", f"Longest pause between lines {max(gaps):.2f}s. Keep <= 0.5 s.")
        if tm["total_duration"] > 55:
            add("FAIL", f"Length {tm['total_duration']:.1f}s. HARD max 55 s (over 60 s always flopped). Trim lines.")
    else:
        add("INFO", "audio/timing.json not built yet: timing checks skipped.")

    # scene
    sp = os.path.join(d, "scene.py")
    if os.path.exists(sp):
        src = open(sp, encoding="utf-8").read()
        m = re.search(r"fade_in\s*(?:,\s*film\.fade_out)?\s*=\s*([0-9.]+)(?:\s*,\s*([0-9.]+))?", src)
        if m:
            fi = float(m.group(1)); fo = float(m.group(2) or 0)
            if fi > 0:
                add("FAIL", f"fade_in = {fi}. Frame 0 must be a full, bright image (no fade from black).")
            if fo > 0:
                add("FAIL", f"fade_out = {fo}. No fade at the end; cut hard so the loop is seamless.")
        else:
            add("WARN", "scene.py does not set film.fade_in/fade_out = 0, 0. Engine defaults may fade.")
        if "auto_whoosh = False" not in src:
            add("WARN", "Set film.auto_whoosh = False (user dislikes whoosh on every cut).")
        if not re.search(r"BigText\([^)]*,\s*0(\.0)?\s*,", src) and "t_in=0" not in src:
            add("WARN", "No on-screen hook text at t=0. Muted viewers need the hook as big text in frame 0.")

    for lvl, msg in res:
        print(f"[{lvl}] {msg}")
    fails = sum(1 for r in res if r[0] == "FAIL")
    print(f"\n{fails} FAIL, {sum(1 for r in res if r[0] == 'WARN')} WARN" if res else "All checks passed.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
