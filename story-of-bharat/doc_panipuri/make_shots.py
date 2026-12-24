"""Builds SHOTS.md from DOC_SCRIPT.md: one visual row per voice line. Run: python -X utf8 make_shots.py"""
import re
src = open('DOC_SCRIPT.md', encoding='utf-8').read()
secs, cur = [], None
for l in src.split('\n'):
    if l.startswith('## '): cur = (l[3:], []); secs.append(cur)
    elif cur and l.strip(): cur[1].append(l.strip())
V = '''
GEM G1: seller at his cart, seen from behind, holding a paper. Label "Illustration"
GFX notice paper drops in, stamp sound, counter runs to Rs 40,11,019. Label "Illustration"
STOCK "indian factory machines" + STOCK "restaurant interior india", fast cut, each crossed out
STOCK "pani puri close up": a puri is dipped and filled
GFX phone screen, payment pings, total climbs. TEXT "Payments, not tax"
STOCK "indian street food crowd night"
STOCK "indian street food cart": slow push towards a cart
GEM G2: busy cart, empty space where the seller should be. Music drops out
TEXT "2 clues", two empty boxes. They fill at the end of sections 1 and 2
STOCK "eating pani puri": crunch sound, hard cut
STOCK "puri frying oil": wide
STOCK "puri frying oil": close, puri puffs + GFX flat disc inflates, steam arrows
STOCK "semolina flour" + STOCK "golgappa puri pile"
STOCK "pani puri water dip": drops fall, slow motion
STOCK "people eating street food india"
STOCK "street food vendor serving india"
GFX blank paper ledger opens, pencil sound
GFX ledger: 40,11,019 / 365 = about 11,000 a day
GFX one plate multiplies into a grid, counter to 550
STOCK "counting indian rupees". TEXT "Sales are not profit"
STOCK "small street food stall india"
MAP bengaluru: zoom South India -> Bengaluru. TEXT "Bengaluru, 2022"
STOCK "potatoes market india" + STOCK "onions market". Price tags 70 and 60
STOCK "black chickpeas" + STOCK "mint coriander leaves". Price tags 30 and 33
STOCK "indian spices" (tamarind, red chilli)
GFX ledger total: Rs 270. TEXT "ingredients"
GFX ledger: sales about Rs 1,000
GFX 50 small plates in rows
GFX a Rs 20 coin splits: 5 ingredients, 15 left
GFX ledger total circled in red: Rs 22,500 a month. Small text "before wages"
STOCK "street vendor evening india": wide, lonely cart
STOCK "vegetable prices market india"
GFX plate with 10 puris, four vanish one by one, 6 left
STOCK "hands taking pani puri"
MAP vadodara: pin + GFX six puris, two fade out
STOCK "busy indian road traffic": low angle. TEXT "Reported, September 2025". No viral clip
STOCK "indian police" (no close-up face) / fallback: road barricade
GFX two empty puri outlines on a plate, beat of silence
GFX the notice from line 1 slides back in
MAP karnataka highlighted, notice icons spread across it
STOCK "qr code payment india": phone scans a code
GFX payment list scrolls, a line is drawn at Rs 40 lakh + STOCK "office files paperwork"
GFX hand-made cardboard sign: "UPI not accepted"
STOCK "closed shop shutters india"
HIST "Vidhana Soudha Bengaluru" + GFX stamp "Old dues waived if registered"
STOCK "indian cash hand to hand" + GFX phone ping wave
GFX incoming money arrow into a cart
GFX the arrow leaves the cart and goes into the dark. Music thins
TEXT "CLUE 1", first box opens
GFX Rs 22,500 drops into box 1
STOCK "old book pages turning" / paper rewind effect
HIST "Draupadi Raja Ravi Varma"
GEM G3: ancient kitchen, dough and a few potatoes on a leaf
Same G3, push in on the potato, record scratch
HIST "potato botanical illustration" (reuse thali_assets/hist/potato_bot). TEXT "17th century"
G3 again, the potato fades out of the picture
GFX frame with an empty portrait, "Inventor: ?"
GFX three file cards: NAME / DATE / PROOF, each stamped empty
MAP names: India in school-atlas style, no labels yet
MAP names: golgappa at Delhi, phuchka at Kolkata
MAP names: gup chup at Hyderabad, pani puri at Mumbai
MAP names: all labels, slow pull back (frame stays below 31.5 N)
STOCK "indian railway passengers" + MAP routes: dotted lines out of villages to cities
MAP bengaluru_routes: lines from UP, Bihar and Odisha to Bengaluru
TEXT "CLUE 2", second box opens
STOCK "man looking out train window india": silhouette
GFX both clue boxes side by side, pulsing
MAP bengaluru (same view as line 21), faster zoom
GEM G4: young seller from behind, busy stall at dusk, students in front. Label "Illustration"
STOCK "empty school classroom india" + MAP allahabad: pin Naini, line to Bengaluru
G4, push in on hands taking money + STOCK "counting indian rupees" (different clip)
Cut to black on "isn't his". 2 seconds, no music
G4 again, the cart alone is lit, the seller in shadow. TEXT "He doesn't own the cart"
GFX cart with a tag: "Owner: the boss"
GFX box 1 opens again: Rs 22,500
GFX bar: Rs 9,000 fills against Rs 22,500
GFX the bar's remaining part is hatched: "wages, food, bed and the boss". Never write 13,500
GEM G5: small shared room, six sleeping mats, one bulb
STOCK "street vendor cart moving night" (blurred, handheld)
STOCK "hand giving money dark": close, no faces
GFX Rs 9,000 card, a corner torn off with a question mark
STOCK "sunset city street india" timelapse. Clock 3:00 to 8:00
STOCK "village uttar pradesh fields"
STOCK "empty street lockdown india"
STOCK "train leaving station india"
STOCK "notebook pencil desk": a closed school notebook
G4, his back, slow push, music warms
GEM G6: one small new cart at sunrise, nobody near it
GFX three small carts appear in a row
MAP andhra: pin Kalikiri + GFX three carts
STOCK "indian street before dawn" + clock 4:00 to 12:00
GFX ledger: Rs 20,000-25,000, expenses cross most of it out
STOCK "empty railway station india"
GEM G7: nine people walking on an empty highway, seen from behind. Label "Illustration"
MAP walk: dotted line, "150+ km" + STOCK "truck highway india"
STOCK "road horizon india morning" + STOCK "covered street cart"
STOCK "pani puri stall crowd": wide, night
GFX the 40,11,019 notice, quick callback
G4 with the owner tag from line 73
GFX bar 9,000 of 22,500. TEXT "Ajay: about 40%, plus food and a bed" + STOCK "serving pani puri hand"
GFX the empty "Inventor: ?" frame
The same frame, now over a seller's silhouette: "Name: ?"
STOCK "pani puri serving close up": a hand holds out a plate
Slow push on the offered puri, then black. TEXT "Ask his name." Hold 3 seconds
'''.strip().split('\n')
CARDS = {1: 'THE BUSINESS', 2: 'THE HISTORY', 3: 'THE MISSING PIECE', 4: 'THE OTHER SIDE'}
n = sum(len(s[1]) for s in secs)
assert n == len(V), (n, len(V))
out = ['# Pani puri documentary: shot list v1 (2026-12-15)', '',
 'Made by make_shots.py from the locked DOC_SCRIPT.md. Seconds are estimates (145 words a minute); re-time after the voice is made.', '',
 '- STOCK = free Pexels video (search term given). Check a frame of every clip: wrong country or wrong food = reject.',
 '- HIST = Wikimedia Commons, public domain or CC, with credit. MAP = school-atlas paper style, states and places named, frame below 31.5 N.',
 '- GEM = Gemini image, prompts in GEMINI_PROMPTS.md. GFX = our own animation. TEXT = words on screen.',
 '- Real people (the Tamil Nadu seller, Ajay, Birendra and Ramdekali, the Vadodara woman): no real photos, no viral clips, no faces. Illustrations carry the label "Illustration".',
 '- The section 3 card reads THE MISSING PIECE, not "The Twist".', '']
i = 0; tot = 0; shots = 0; bad = []
for k, (name, lines) in enumerate(secs):
    out += [f'## {name}' + (f'  (card: {CARDS[k]})' if k in CARDS else ''), '', '| # | s | Line | Visual |', '|---|---|---|---|']
    for l in lines:
        s = max(1.2, len(l.split()) / 145 * 60); tot += s
        c = 1 + V[i].count(' + '); shots += c
        if s / c > 7.6: bad.append((i, round(s, 1), l))
        out.append(f'| {i} | {s:.1f} | {l} | {V[i]} |'); i += 1
    out.append('')
open('SHOTS.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print(n, 'lines', shots, 'shots', round(tot / 60, 1), 'min; too long for one shot:')
for b in bad: print(b)
from collections import Counter
print(Counter(re.findall(r'STOCK|HIST|MAP|GEM|GFX', ' '.join(V))))
