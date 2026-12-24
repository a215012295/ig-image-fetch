import json, re, urllib.parse, urllib.request, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=25).read().decode('utf-8', 'replace')


def chunks_of(html):
    out = []
    for s in re.findall(r'<script[^>]*>(.*?)</script>', html, re.S):
        if s.startswith('{"fn":') and '"args"' in s[:60]:
            try:
                out.append(json.loads(s))
            except Exception:
                pass
    return out


# 1. region=tw feed
u = 'https://www.lemon8-app.com/feed/foryou?method=stream-loadmore&_data=routes%2Ffeed.%24category_name&region=tw&_version=1'
try:
    d = json.loads(get(u))
    k = [x for x in d if x.startswith('$FeedDateLoadmore')][0]
    items = d[k]['items']
    print('TWFEED', len(items), 'params', json.dumps(d[k].get('params'), ensure_ascii=False)[:300], flush=True)
    for it in items[:10]:
        print('  ', (it.get('author') or {}).get('linkName'), '|', (it.get('title') or '')[:60], '|', it.get('articleRegion'), flush=True)
except Exception as e:
    print('TWFEED ERR', repr(e)[:120], flush=True)

# 2. discover chunk structure & cursor
for kw in ['素顏', '自拍', '台灣生活', '台妹', '台男', 'selfie']:
    try:
        html = get('https://www.lemon8-app.com/discover/' + urllib.parse.quote(kw) + '?region=tw')
        ch = chunks_of(html)
        print('DISC', kw, 'chunks', len(ch), flush=True)
        for i, c in enumerate(ch[:4]):
            args = c.get('args') or []
            d2 = args[2] if len(args) > 2 and isinstance(args[2], dict) else {}
            its = (d2.get('article_v2') or {}).get('items') or d2.get('items') or []
            print('  ch', i, 'keys', list(d2.keys())[:12], 'items', len(its),
                  'cursor', json.dumps(d2.get('cursor') or d2.get('params'), ensure_ascii=False)[:200], flush=True)
            if its:
                a = its[0].get('article') if isinstance(its[0], dict) and 'article' in its[0] else its[0]
                print('    first', (a.get('author') or {}).get('linkName'), '|', (a.get('title') or '')[:60], flush=True)
    except Exception as e:
        print('DISC ERR', kw, repr(e)[:120], flush=True)

# 3. user profile structure
try:
    html = get('https://www.lemon8-app.com/@wenqi___?region=tw')
    ch = chunks_of(html)
    print('USER len', len(html), 'chunks', len(ch), flush=True)
    for i, c in enumerate(ch[:6]):
        args = c.get('args') or []
        d2 = args[2] if len(args) > 2 and isinstance(args[2], dict) else {}
        print('  uch', i, 'fn', c.get('fn'), 'keys', list(d2.keys())[:12], flush=True)
except Exception as e:
    print('USER ERR', repr(e)[:120], flush=True)
