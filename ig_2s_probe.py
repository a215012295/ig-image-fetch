import os, re, json, urllib.request, gzip, io, time

OUT = {}
UA_PLAIN = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
UA_GB = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'

def get(url, ua):
    req = urllib.request.Request(url, headers={
        'User-Agent': ua,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        b = r.read()
        if r.headers.get('Content-Encoding') == 'gzip':
            b = gzip.decompress(b)
        return r.status, b.decode('utf-8', 'replace')

targets = [
    ('profile', 'natgeo', 'https://www.instagram.com/natgeo/?hl=en'),
    ('profile', 'doriii_880', 'https://www.instagram.com/doriii_880/?hl=en'),
    ('post', 'DEG_4mOJ9vY', 'https://www.instagram.com/p/DEG_4mOJ9vY/?hl=en'),
]

os.makedirs('pages', exist_ok=True)
for kind, key, url in targets:
    for ua_name, ua in [('plain', UA_PLAIN), ('gb', UA_GB)]:
        k = f'{kind}_{key}_{ua_name}'
        try:
            st, html = get(url, ua)
            route = re.search(r'"canonicalRouteName"\s*:\s*"([A-Za-z0-9_.]+)"', html)
            sjs = len(re.findall(r'<script type="application/json" data-sjs>', html))
            sc = sorted(set(re.findall(r'"code"\s*:\s*"([A-Za-z0-9_-]{11})"', html)))
            cdn = len(re.findall(r'scontent-[a-z0-9-]+\.cdninstagram\.com', html))
            rec = {'status': st, 'len': len(html), 'route': route.group(1) if route else None,
                   'sjs': sjs, 'shortcodes': len(sc), 'sc_sample': sc[:6], 'cdn': cdn}
            with open(f'pages/{k}.html', 'w', encoding='utf-8') as f:
                f.write(html)
        except Exception as e:
            rec = {'err': str(e)[:160]}
        OUT[k] = rec
        print(k, rec, flush=True)
        time.sleep(2)

with open('ig_2s_probe_out.json', 'w', encoding='utf-8') as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1)
print('DONE', flush=True)
