"""Wikimedia Commons images for the pani puri documentary -> hist/ + hist/CREDITS.txt"""
import json, re, sys, time, urllib.parse, urllib.request
UA = {'User-Agent': 'story-research-bot/1.0 (educational history channel)'}
def api(**k):
    u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=1920, **k))
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)); return list(d.get('query', {}).get('pages', {}).values())
W = {'draupadi': dict(titles='File:Ravi Varma-Draupadi and Simhika.jpg'), 'sairandhri': dict(titles='File:Raja Ravi Varma, Keechaka and Sairandhri, 1890.jpg'),
     'vidhana': dict(generator='search', gsrsearch='filetype:bitmap intitle:"Vidhana Soudha"', gsrnamespace=6, gsrlimit=12)}
cred = []
for n, k in W.items():
    ps = [p for p in api(**k) if p['imageinfo'][0]['width'] >= 1600]
    if n == 'vidhana': ps = [p for p in ps if p['imageinfo'][0]['width'] > p['imageinfo'][0]['height'] * 1.3][:3]
    for j, p in enumerate(ps):
        i = p['imageinfo'][0]; m = i['extmetadata']; f = n if len(ps) == 1 else f'{n}_{j}'
        open(f'hist/{f}.jpg', 'wb').write(urllib.request.urlopen(urllib.request.Request(i['thumburl'], headers=UA), timeout=90).read()); time.sleep(2)
        cred.append(f"{f}: {p['title']} | {m.get('LicenseShortName', {}).get('value')} | {re.sub('<[^>]+>', '', m.get('Artist', {}).get('value', '')).strip()[:60]}")
open('hist/CREDITS.txt', 'w', encoding='utf-8').write('\n'.join(cred)); print('\n'.join(cred))
