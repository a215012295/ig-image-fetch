import json, re, urllib.parse, urllib.request, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'}

u = 'https://www.lemon8-app.com/@ek_zy/7365143673580929553?region=sg'
r = urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=25)
html = r.read().decode('utf-8', 'replace')
print('HTML len', len(html))
m = re.search(r'<script type="application/json" data-ttark="__remixContext">(.*?)</script>', html, re.S)
print('remix found', bool(m))
if not m:
    print(html[:500])
else:
    raw = urllib.parse.unquote(m.group(1))
    d = json.loads(raw)
    print('top keys', list(d.keys()))
    ld = d['state']['loaderData']
    print('loader keys', list(ld.keys()))
    for k, v in ld.items():
        print(' KEY', k, type(v).__name__, len(v) if hasattr(v, '__len__') else '', str(v)[:200])
        if isinstance(v, dict):
            for k2, v2 in v.items():
                print('   ', k2, type(v2).__name__, len(v2) if hasattr(v2, '__len__') else '', str(v2)[:160])
    # collect image urls and post links
    imgs = sorted(set(re.findall(r'https://[^"\s\\]+?\.(?:webp|jpeg|jpg)[^"\s\\]*', raw)))
    print('IMG COUNT', len(imgs))
    for x in imgs[:8]:
        print('  IMG', x[:220])
    links = sorted(set(re.findall(r'/@[A-Za-z0-9_.]+/\d{15,}', raw)))
    print('POST LINKS', len(links), links[:10])
