import json, re, urllib.parse, urllib.request

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'}

u = 'https://www.lemon8-app.com/discover/chinese%20selfie?region=sg'
html = urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=25).read().decode('utf-8', 'replace')
m = re.search(r'<script type="application/json" data-ttark="__remixContext">(.*?)</script>', html, re.S)
d = json.loads(urllib.parse.unquote(m.group(1)))
ld = d['state']['loaderData']['routes/discover.$keyword']
for k, v in ld.items():
    if k.startswith('$DiscoverData') or k.startswith('$DiscoverClassifyHotWords'):
        print('===', k, type(v).__name__, len(v) if hasattr(v, '__len__') else '')
        if isinstance(v, dict):
            for k2, v2 in v.items():
                print('  ', k2, type(v2).__name__, len(v2) if hasattr(v2, '__len__') else '', str(v2)[:160])
        else:
            print('  ', str(v)[:600])

# recursively find dicts with groupId
def walk(obj, path=''):
    found = []
    if isinstance(obj, dict):
        if 'groupId' in obj:
            found.append((path, obj))
        for k, v in obj.items():
            found += walk(v, path + '/' + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            found += walk(v, path + '/' + str(i))
    return found

f = walk(ld)
print('=== POST OBJECTS', len(f))
seen = set()
for p, o in f:
    if o['groupId'] in seen: continue
    seen.add(o['groupId'])
    print(' ', p[:100], '|', o['groupId'], '|', str(o.get('author', {}).get('linkName') if isinstance(o.get('author'), dict) else o.get('author'))[:30], '|', str(o.get('title'))[:50], '| imgs', len(o.get('imageList') or []))
    if len(seen) == 3:
        print('  SAMPLE KEYS', list(o.keys()))
        print('  SAMPLE', json.dumps(o, ensure_ascii=False)[:1800])
        break
