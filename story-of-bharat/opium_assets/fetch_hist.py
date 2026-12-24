"""Wikimedia Commons candidates for the opium doc -> hist/cand/ + hist/cand/LIST.txt (pick later)."""
import json, re, sys, time, urllib.parse, urllib.request, os
UA = {'User-Agent': 'story-research-bot/1.0 (educational history channel)'}
def get(u, n=0):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
        except Exception as e: time.sleep(4 * (k + 1)); err = e
    raise err
def api(**k):
    u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=1920, **k))
    return list(json.loads(get(u)).get('query', {}).get('pages', {}).values())
Q = {
 'H01_eic_arms': 'East India Company coat of arms', 'H02_sherwill': 'Sherwill opium Patna', 'H04_allom_canton': 'Thomas Allom China Canton',
 'H05_tea_clipper': 'tea clipper ship painting', 'H06_smokers': 'opium smoking China 19th century', 'H07_qing_edict': 'Qing dynasty imperial edict',
 'H08_opium_clipper': 'Red Rover clipper ship', 'H09_lintin': 'Huggins Lintin', 'H10_factories': 'Hongs of Canton',
 'H11_hk_1840s': 'Hong Kong 1840s', 'H12_gov_house_calcutta': 'Government House Calcutta', 'H13_daoguang': 'Daoguang Emperor',
 'H14_lin_zexu': 'Lin Zexu', 'H15_humen': 'Lin Zexu destroying opium', 'H16_nemesis': 'Nemesis destroying Chinese war junks',
 'H17_nanking': 'Signing Treaty of Nanking', 'H18_bombay_harbour': 'Bombay harbour painting', 'H19_jejeebhoy': 'Jamsetjee Jejeebhoy',
 'H20_jardine': 'William Jardine', 'H21_east_point': 'East Point Jardine Matheson Hong Kong', 'H22_jj_hospital': 'Jamsetjee Jejeebhoy Hospital',
 'H23_sassoon': 'David Sassoon', 'H24_sassoon_dock': 'Sassoon Dock', 'H25_tata': 'Jamsetji Tata', 'H26_hsbc_old': 'Hongkong and Shanghai Bank building 19th century',
 'H27_opium_den': 'opium den', 'H28_ghazipur': 'Ghazipur opium factory',
 'P13_daoguang': 'Daoguang', 'P19_jejeebhoy': 'Jamshetji Jejeebhoy Bart', 'P23_sassoon': 'David Sassoon 1792', 'P25_tata': 'Jamsetji Nusserwanji Tata',
 'P26_hsbc': 'Hongkong Shanghai Bank Queen Road 19th century', 'P27_den': 'opium smokers', 'P18_bombay': 'Bombay harbour 1850', 'P24_dock': 'Sassoon Docks',
 'P22_jj': 'J. J. Hospital', 'P08_clipper': 'opium clipper', 'P06_smokers': 'Chinese opium smoking',
}
only = sys.argv[1:]
os.makedirs('hist/cand', exist_ok=True); lines = []
for n, q in Q.items():
    if only and n not in only: continue
    try: ps = api(generator='search', gsrsearch=f'filetype:bitmap {q}', gsrnamespace=6, gsrlimit=10)
    except Exception as e: print('ERR', n, e); continue
    ps = sorted(ps, key=lambda p: p.get('index', 99))
    k = 0
    for p in ps:
        i = p['imageinfo'][0]; m = i['extmetadata']; lic = m.get('LicenseShortName', {}).get('value', '')
        if i['width'] < 700: continue
        if not re.search(r'public domain|PD|CC0|CC BY', lic, re.I): continue
        f = f'{n}_{k}.jpg'
        if os.path.exists(f'hist/cand/{f}') and os.path.getsize(f'hist/cand/{f}')>5000:
            lines.append(f"{f} | {p['title']} | {lic} | {i['width']}x{i['height']}"); open('hist/cand/LIST.txt','a',encoding='utf-8').write(lines[-1]+'\n'); k+=1
            if k==3: break
            continue
        try: open(f'hist/cand/{f}', 'wb').write(get(i['thumburl'])); time.sleep(5)
        except Exception as e: print('ERR dl', f, e); continue
        art = re.sub('<[^>]+>', '', m.get('Artist', {}).get('value', '')).strip()[:70]
        lines.append(f"{f} | {p['title']} | {lic} | {art} | {i['width']}x{i['height']}"); print(lines[-1].encode('ascii','replace').decode()); open('hist/cand/LIST.txt','a',encoding='utf-8').write(lines[-1]+'\n'); k += 1
        if k == 3: break

