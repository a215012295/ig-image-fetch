import json, re, urllib.parse, urllib.request, urllib.error, base64

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'}

KWS = [
    '素顏', '自拍', '自拍日常', '日常自拍', '女生自拍', '男生自拍', '正妹', '帥哥',
    '鮮肉', '台妹', '台男', '台灣人', '台灣女生', '台灣男生', '台灣生活', '台北生活',
    '台中生活', '高雄生活', '自我介紹', '大學生', '大學生自拍', '偽素顏', '清 pure',
    'taiwanese girl', 'taiwanese guy', 'taiwanese college', 'taiwan living',
    'taiwan life', 'taipei life', 'taiwanese selfie no makeup', 'taiwanese daily',
    'taiwan girl no makeup', 'taiwan boy no makeup', 'taiwanese boy',
    'taiwan chinese selfie', 'taiwanese young girl',
]

seen = {}
users = {}

for kw in KWS:
    for region in ('sg', 'tw'):
        u = 'https://www.lemon8-app.com/discover/' + urllib.parse.quote(kw) + '?region=' + region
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
                # 收集推荐用户
                for us in (data.get('user') or {}).get('users') or []:
                    if isinstance(us, dict) and us.get('linkName'):
                        users[us['linkName']] = us
                items = (data.get('article_v2') or {}).get('items') or data.get('items') or []
                for wrap in items:
                    art = wrap.get('article') if isinstance(wrap, dict) and 'article' in wrap else wrap
                    if not isinstance(art, dict):
                        continue
                    gid = str(art.get('groupId') or '')
                    if not gid:
                        continue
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
                        'region': art.get('articleRegion') or region,
                        'articleClass': art.get('articleClass') or '',
                        'keyword': kw,
                        'url': 'https://www.lemon8-app.com/@%s/%s?region=%s' % (a.get('linkName') or '', gid, region) if a.get('linkName') else 'https://www.lemon8-app.com/article/' + gid,
                        'images': imgs,
                    }
                    if gid not in seen:
                        seen[gid] = rec
                        n += 1
            print('KW', region, kw, 'chunks', len(chunks), 'new', n, 'total', len(seen), flush=True)
        except urllib.error.HTTPError as e:
            print('KW', region, kw, 'HTTP', e.code, flush=True)
        except Exception as e:
            print('KW', region, kw, 'ERR', repr(e)[:100], flush=True)

print('TOTAL', len(seen), 'USERS', len(users), flush=True)
for gid, rec in seen.items():
    s = base64.b64encode(json.dumps(rec, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).decode('ascii')
    print('L8REC:' + s, flush=True)
for ln, u in users.items():
    s = base64.b64encode(json.dumps(u, ensure_ascii=False, separators=(',', ':'))[:2000].encode('utf-8')).decode('ascii')
    print('L8USER:' + s, flush=True)
print('DONE', flush=True)
