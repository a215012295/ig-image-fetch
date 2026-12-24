# -*- coding: utf-8 -*-
import os, re, json, urllib.request, urllib.parse, urllib.error, html as htmllib

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
out = {}

QUERIES = [
    'site:tiktok.com/@ "素颜"',
    'site:tiktok.com/@ "自拍" "素颜"',
    'site:tiktok.com/@ "no makeup" "selfie" asian',
    'site:tiktok.com/@ "bare face" chinese',
    '"tiktok.com/@" "素颜" 自拍',
    'site:www.tiktok.com/@ "chinese" "selfie" "no filter"',
    'site:tiktok.com/@ "原相机" "素颜"',
]


def fetch(u, headers=None, timeout=20):
    h = {'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'}
    if headers:
        h.update(headers)
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=timeout).read().decode('utf-8', 'replace')
        return b
    except Exception as e:
        return 'ERR ' + type(e).__name__ + ' ' + str(e)[:120]


def handles_from(s):
    s = htmllib.unescape(s)
    hs = re.findall(r'tiktok\.com/@([A-Za-z0-9._]{2,32})', s, re.I)
    vids = re.findall(r'tiktok\.com/@([A-Za-z0-9._]{2,32})/video/(\d{15,22})', s, re.I)
    return list(dict.fromkeys(hs)), list(dict.fromkeys(vids))


for i, q in enumerate(QUERIES):
    u = 'https://www.bing.com/search?q=' + urllib.parse.quote(q) + '&count=50&setlang=en'
    b = fetch(u)
    if b.startswith('ERR'):
        out['bing_%d' % i] = b
        continue
    hs, vids = handles_from(b)
    titles = re.findall(r'<h2[^>]*>(.*?)</h2>', b, re.S)
    out['bing_%d' % i] = {'q': q, 'len': len(b), 'handles': hs[:40], 'vids': len(vids),
                          'titles': [re.sub(r'<[^>]+>', '', t)[:100] for t in titles[:8]]}
    open('tt_probe6_bing_%d.html' % i, 'w', encoding='utf-8').write(b)

# DuckDuckGo HTML
for i, q in enumerate(['site:tiktok.com/@ "素颜" "自拍"', 'site:tiktok.com/@ "chinese" "no makeup" selfie']):
    u = 'https://html.duckduckgo.com/html/?q=' + urllib.parse.quote(q)
    b = fetch(u)
    if b.startswith('ERR'):
        out['ddg_%d' % i] = b
        continue
    hs, vids = handles_from(b)
    out['ddg_%d' % i] = {'len': len(b), 'handles': hs[:40], 'vids': len(vids), 'head': b[:200]}

print('TT_PROBE6', json.dumps(out, ensure_ascii=False)[:14000], flush=True)
