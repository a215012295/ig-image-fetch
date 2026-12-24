import os, re, json, urllib.request, gzip, time, html as htmlmod

OUT = {}
UA_GB = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'

def get(url, ua=UA_GB):
    req = urllib.request.Request(url, headers={
        'User-Agent': ua,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
    })
    with urllib.request.urlopen(req, timeout=40) as r:
        b = r.read()
        if r.headers.get('Content-Encoding') == 'gzip':
            b = gzip.decompress(b)
        return r.status, b.decode('utf-8', 'replace')

targets = [
    ('popular', 'asian_couple_selfie', 'https://www.instagram.com/popular/asian_couple_selfie/'),
    ('popular', 'couple_selfie', 'https://www.instagram.com/popular/couple_selfie/'),
    ('post', 'DEG_4mOJ9vY', 'https://www.instagram.com/p/DEG_4mOJ9vY/?hl=en'),
    ('post', 'C9FNVx2yomi', 'https://www.instagram.com/p/C9FNVx2yomi/?hl=en'),
]

os.makedirs('pages2', exist_ok=True)
for kind, key, url in targets:
    k = f'{kind}_{key}'
    try:
        st, h = get(url)
        route = re.search(r'"canonicalRouteName"\s*:\s*"([A-Za-z0-9_.]+)"', h)
        sc = sorted(set(re.findall(r'"code"\s*:\s*"([A-Za-z0-9_-]{11})"', h)))
        sc2 = sorted(set(re.findall(r'/p/([A-Za-z0-9_-]{11})', h)))
        cdn = sorted(set(re.findall(r'https://scontent-[a-z0-9.-]+\.cdninstagram\.com/[^"\\\s<>]+', h)))
        # context around first "code"
        m = re.search(r'"code"\s*:', h)
        ctx = h[max(0, m.start()-200):m.start()+300] if m else ''
        rec = {'status': st, 'len': len(h), 'route': route.group(1) if route else None,
               'sc_code': sc[:40], 'n_code': len(sc), 'sc_path': sc2[:40], 'n_path': len(sc2),
               'cdn': len(cdn), 'ctx': ctx[:500]}
        with open(f'pages2/{k}.html', 'w', encoding='utf-8') as f:
            f.write(h)
    except Exception as e:
        rec = {'err': str(e)[:200]}
    OUT[k] = rec
    print(k, {x: v for x, v in rec.items() if x != 'ctx'}, flush=True)
    if 'ctx' in rec: print('  CTX:', repr(rec['ctx'][:300]), flush=True)
    time.sleep(1.5)

with open('ig_2s_find_out.json', 'w', encoding='utf-8') as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1)
print('DONE', flush=True)
