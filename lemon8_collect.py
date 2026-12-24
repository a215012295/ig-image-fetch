import json, re, urllib.parse, urllib.request, urllib.error, base64, time

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'}

KWS = [
    'selfie', 'no makeup selfie', 'bare face selfie', 'natural selfie', 'no filter selfie',
    'chinese selfie', 'chinese girl selfie', 'chinese boy selfie', 'asian selfie', 'asian girl selfie',
    'asian guy selfie', 'asian men selfie', 'male selfie', 'guys selfie', 'daily selfie',
    'singapore selfie', 'sg selfie', 'singapore boy selfie', 'malaysia selfie', 'malaysian selfie',
    'taiwan selfie', 'hong kong selfie', 'mirror selfie asian', 'clean girl selfie', 'selfie ideas asian',
]

seen = {}
stats = {}
first_struct_printed = False

for kw in KWS:
    u = 'https://www.lemon8-app.com/discover/' + urllib.parse.quote(kw) + '?region=sg'
    try:
        html = urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=25).read().decode('utf-8', 'replace')
        chunks = []
        for s in re.findall(r'<script[^>]*>(.*?)</script>', html, re.S):
            if s.startswith('{"fn":') and '"args"' in s[:60]:
                try:
                    chunks.append(json.loads(s))
                except Exception:
                    pass
        n = 0
        for ch in chunks:
            args = ch.get('args') or []
            if len(args) < 3 or not isinstance(args[2], dict):
                continue
            data = args[2]
            items = (data.get('article_v2') or {}).get('items') or data.get('items') or []
            for wrap in items:
                art = wrap.get('article') if isinstance(wrap, dict) and 'article' in wrap else wrap
                if not isinstance(art, dict):
                    continue
                gid = str(art.get('groupId') or '')
                if not gid:
                    continue
                if not first_struct_printed:
                    first_struct_printed = True
                    print('STRUCT KEYS', list(art.keys()))
                    print('STRUCT AUTHOR', str(art.get('author'))[:300])
                    print('STRUCT IMAGELIST', str(art.get('imageList'))[:600])
                imgs = []
                for im in (art.get('imageList') or []):
                    if isinstance(im, dict):
                        url = im.get('url') or im.get('largeImage') or ''
                        if url:
                            imgs.append(url)
                    elif isinstance(im, str):
                        imgs.append(im)
                if not imgs and art.get('largeImage'):
                    imgs.append(art['largeImage'])
                a = art.get('author') or {}
                if isinstance(a, str):
                    a = {'nickName': a}
                rec = {
                    'gid': gid,
                    'linkName': a.get('linkName') or '',
                    'nickName': a.get('nickName') or '',
                    'userId': a.get('userId') or '',
                    'title': art.get('title') or '',
                    'content': (art.get('content') or art.get('shortContent') or '')[:1500],
                    'diggCount': art.get('diggCount') or art.get('articleLikes') or 0,
                    'region': art.get('articleRegion') or '',
                    'articleClass': art.get('articleClass') or '',
                    'keyword': kw,
                    'url': 'https://www.lemon8-app.com/@%s/%s?region=sg' % (a.get('linkName') or '', gid) if a.get('linkName') else 'https://www.lemon8-app.com/article/' + gid,
                    'images': imgs,
                }
                if gid not in seen:
                    seen[gid] = rec
                    n += 1
        stats[kw] = (len(chunks), n)
        print('KW', kw, 'chunks', len(chunks), 'new', n, 'total', len(seen), flush=True)
    except urllib.error.HTTPError as e:
        stats[kw] = ('HTTP', e.code)
        print('KW', kw, 'HTTP', e.code, flush=True)
    except Exception as e:
        stats[kw] = ('ERR', repr(e)[:80])
        print('KW', kw, 'ERR', repr(e)[:100], flush=True)

print('TOTAL', len(seen), flush=True)
for gid, rec in seen.items():
    s = base64.b64encode(json.dumps(rec, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).decode('ascii')
    print('L8REC:' + s, flush=True)
print('DONE', flush=True)
