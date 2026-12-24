import json, re, urllib.parse, urllib.request, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'}

kws = ['selfie', 'no makeup selfie', 'chinese selfie', '素颜自拍', 'asian selfie', 'singapore selfie']
for kw in kws:
    u = 'https://www.lemon8-app.com/discover/' + urllib.parse.quote(kw) + '?region=sg'
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=25)
        html = r.read().decode('utf-8', 'replace')
        m = re.search(r'<script type="application/json" data-ttark="__remixContext">(.*?)</script>', html, re.S)
        if not m:
            print('KW', kw, 'NO REMIX', len(html), html[:120]); continue
        d = json.loads(urllib.parse.unquote(m.group(1)))
        ld = d['state']['loaderData']
        print('KW', kw, 'HTML', len(html), 'KEYS', list(ld.keys()))
        for k, v in ld.items():
            if k == 'root': continue
            print('  ', k, type(v).__name__, list(v.keys())[:12] if isinstance(v, dict) else str(v)[:120])
            if isinstance(v, dict):
                for k2, v2 in v.items():
                    if isinstance(v2, list) and v2 and isinstance(v2[0], dict):
                        print('     LIST', k2, len(v2), 'keys', list(v2[0].keys())[:12])
                        for it in v2[:3]:
                            print('       ', str(it.get('title'))[:60], '|', str(it.get('shortContent'))[:60], '| imgs', len(it.get('imageList') or []))
    except urllib.error.HTTPError as e:
        print('KW', kw, 'HTTP', e.code, e.read()[:80])
    except Exception as e:
        print('KW', kw, 'ERR', repr(e)[:120])
