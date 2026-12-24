# -*- coding: utf-8 -*-
import re, json, urllib.request, urllib.parse, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
H = {'User-Agent': UA, 'Accept': 'application/json, text/plain, */*',
     'Referer': 'https://www.tiktok.com/search?q=selfie', 'Cookie': 'tt_webid=7722813746989483527'}
out = {}


def get(name, u, headers=None, timeout=20):
    h = dict(H)
    if headers:
        h.update(headers)
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=timeout).read().decode('utf-8', 'replace')
        return b
    except urllib.error.HTTPError as e:
        return 'HTTP %s %s' % (e.code, e.read()[:120].decode('utf-8', 'replace'))
    except Exception as e:
        return 'ERR ' + type(e).__name__ + ' ' + str(e)[:120]


for kw in ['chinese girl', '素颜', 'no makeup', 'janie.lin']:
    q = urllib.parse.quote(kw)
    for ep in ['/api/search/user/full/', '/api/search/general/full/', '/api/search/item/full/']:
        u = 'https://www.tiktok.com' + ep + '?keyword=' + q + '&offset=0&period=0&sort_type=0'
        b = get(ep + kw, u)
        if b.startswith('ERR') or b.startswith('HTTP'):
            out[ep + kw] = b
        else:
            hs = list(dict.fromkeys(re.findall(r'"uniqueId"\s*:\s*"([^"]+)"', b)))[:20]
            out[ep + kw] = {'len': len(b), 'uniqueId': hs, 'head': b[:250]}

# profile page HTML inspect for suggested accounts / follower count
b = get('profile', 'https://www.tiktok.com/@janie.lin?lang=en', {'Accept': 'text/html'})
if not b.startswith('ERR') and not b.startswith('HTTP'):
    out['profile'] = {'len': len(b), 'uniqueId': list(dict.fromkeys(re.findall(r'"uniqueId"\s*:\s*"([^"]+)"', b)))[:30],
                      'follower': re.findall(r'"followerCount"\s*:\s*(\d+)', b)[:5],
                      'suggest': b.count('suggest'), 'head': b[:150]}
    open('tt_probe8_profile.html', 'w', encoding='utf-8').write(b)
else:
    out['profile'] = b

print('TT_PROBE8', json.dumps(out, ensure_ascii=False)[:12000], flush=True)
