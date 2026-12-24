# -*- coding: utf-8 -*-
import re, json, urllib.request, urllib.parse, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
out = {}


def get(u, timeout=20):
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=timeout).read().decode('utf-8', 'replace')
        return b
    except urllib.error.HTTPError as e:
        return 'HTTP %s' % e.code
    except Exception as e:
        return 'ERR ' + type(e).__name__ + ' ' + str(e)[:100]


for name, u in [
    ('tokf_robots', 'https://tokfluence.com/robots.txt'),
    ('tokf_sitemap', 'https://tokfluence.com/sitemap.xml'),
    ('tokf_sitemap_idx', 'https://tokfluence.com/sitemap_index.xml'),
    ('google', 'https://www.google.com/search?q=' + urllib.parse.quote('site:tiktok.com/@ "素颜" "自拍"') + '&num=50'),
    ('yahoo', 'https://search.yahoo.com/search?p=' + urllib.parse.quote('site:tiktok.com/@ "素颜" selfie') + '&n=50'),
    ('mojeek', 'https://www.mojeek.com/search?q=' + urllib.parse.quote('site:tiktok.com/@ "no makeup" selfie')),
    ('ecosia', 'https://www.ecosia.org/search?q=' + urllib.parse.quote('site:tiktok.com/@ "no makeup" selfie')),
    ('brave', 'https://search.brave.com/search?q=' + urllib.parse.quote('site:tiktok.com/@ "no makeup" selfie')),
    ('startpage', 'https://www.startpage.com/sp/search?query=' + urllib.parse.quote('site:tiktok.com/@ "no makeup" selfie')),
]:
    b = get(u)
    if b.startswith('ERR') or b.startswith('HTTP'):
        out[name] = b
    else:
        hs = list(dict.fromkeys(re.findall(r'tiktok\.com/@([A-Za-z0-9._]{2,32})', b, re.I)))
        out[name] = {'len': len(b), 'handles': hs[:40], 'head': b[:160].replace('\n', ' '),
                     'titles': [re.sub(r'<[^>]+>', '', t)[:80] for t in re.findall(r'<title[^>]*>(.*?)</title>', b, re.S)[:3]]}
        if 'sitemap' in name:
            open(name + '.xml', 'w', encoding='utf-8').write(b)

print('TT_PROBE7', json.dumps(out, ensure_ascii=False)[:12000], flush=True)
