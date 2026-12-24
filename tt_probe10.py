# -*- coding: utf-8 -*-
import re, json, urllib.request, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
out = {}


def get(name, u, timeout=20):
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'}), timeout=timeout).read().decode('utf-8', 'replace')
        hs = list(dict.fromkeys(re.findall(r'tiktok\.com/@([A-Za-z0-9._]{2,32})', b, re.I)))[:20]
        out[name] = {'len': len(b), 'handles': hs, 'title': (re.search(r'<title[^>]*>(.*?)</title>', b, re.S) or [None, ''])[1][:100],
                     'head': b[:180].replace('\n', ' ')}
        return b
    except urllib.error.HTTPError as e:
        out[name] = 'HTTP %s' % e.code
    except Exception as e:
        out[name] = 'ERR ' + type(e).__name__ + ' ' + str(e)[:120]
    return ''


for name, u in [
    ('urlebird_home', 'https://urlebird.com/'),
    ('urlebird_tag', 'https://urlebird.com/tag/nomakeup/'),
    ('urlebird_selfie', 'https://urlebird.com/tag/selfie/'),
    ('urlebird_chinese', 'https://urlebird.com/tag/chinesegirl/'),
    ('urlebird_search', 'https://urlebird.com/search/?q=chinese+selfie'),
    ('tokboard', 'https://tokboard.com/'),
    ('tiktokvideo', 'https://www.tiktokvideo.com/'),
    ('tiktokvideos', 'https://tiktokvideos.com/'),
    ('tokfluence_find', 'https://tokfluence.com/find-tiktok-influencers?country=tw&min_followers=1000&max_followers=10000'),
]:
    b = get(name, u)
    if b and 'urlebird' in name:
        open(name + '.html', 'w', encoding='utf-8').write(b)

print('TT_PROBE10', json.dumps(out, ensure_ascii=False)[:12000], flush=True)
