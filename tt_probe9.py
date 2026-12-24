# -*- coding: utf-8 -*-
import re, json, urllib.request, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
out = {}


def walk(obj, path='', depth=0):
    hits = []
    if depth > 8:
        return hits
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = path + '/' + k
            if k.lower() in ('suggestedaccounts', 'suggestaccounts', 'userlist', 'relatedusers', 'recommendusers', 'followerlist', 'followinglist', 'friends'):
                hits.append((p, str(v)[:300]))
            hits += walk(v, p, depth + 1)
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:5]):
            hits += walk(v, path + '/[%d]' % i, depth + 1)
    return hits


for acc in ['janie.lin', 'cathyhkh']:
    u = 'https://www.tiktok.com/@' + acc + '?lang=en'
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=25).read().decode('utf-8', 'replace')
        m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">(.*?)</script>', b, re.S)
        d = json.loads(m.group(1)) if m else {}
        scope = d.get('__DEFAULT_SCOPE__', {})
        keys = list(scope.keys())
        hs = walk(scope)
        out[acc] = {'len': len(b), 'scope_keys': keys, 'hits': hs[:20],
                    'uniqueIds': list(dict.fromkeys(re.findall(r'"uniqueId"\s*:\s*"([^"]+)"', b)))[:40],
                    'follower': re.findall(r'"followerCount"\s*:\s*(\d+)', b)[:5]}
        open('tt_probe9_%s.html' % acc.replace('.', '_'), 'w', encoding='utf-8').write(b)
    except Exception as e:
        out[acc] = 'ERR ' + type(e).__name__ + ' ' + str(e)[:150]

print('TT_PROBE9', json.dumps(out, ensure_ascii=False)[:14000], flush=True)
