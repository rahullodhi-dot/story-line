"""Contact sheets of Pexels search results: python thumbs.py  -> build/sheet_N.jpg (6 per query, id under each)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
R = json.load(open('pexels_search.json', encoding='utf-8')); N = 7
def get(v):
    p = f'thumbs/{v[0]}.jpg'
    if not os.path.exists(p): subprocess.run(['curl', '-sL', '-m', '30', '-A', 'Mozilla/5.0', '-o', p, f'https://{v[4]}?w=300&h=170&fit=crop'])
    return p
with ThreadPoolExecutor(12) as ex: list(ex.map(get, [v for q in R.values() for v in q[:N] if v[4]]))
f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 15); qs = list(R); PER = 9
for s in range(0, len(qs), PER):
    im = Image.new('RGB', (N * 222, PER * 160), 'white'); d = ImageDraw.Draw(im)
    for r, q in enumerate(qs[s:s + PER]):
        d.text((4, r * 160 + 1), q, font=f, fill='red')
        for c, v in enumerate(R[q][:N]):
            try: im.paste(Image.open(f'thumbs/{v[0]}.jpg').convert('RGB').resize((220, 124)), (c * 222, r * 160 + 18))
            except Exception as e: pass
            d.text((c * 222 + 4, r * 160 + 142), str(v[0]), font=f, fill='black')
    im.save(f'build/sheet_{s // PER}.jpg', quality=80); print(s // PER, qs[s:s + PER])
