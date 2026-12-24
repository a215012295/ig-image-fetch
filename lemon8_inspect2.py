import json, re, urllib.parse, urllib.request

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'}

u = 'https://www.lemon8-app.com/@ek_zy/7365143673580929553?region=sg'
html = urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=25).read().decode('utf-8', 'replace')
m = re.search(r'<script type="application/json" data-ttark="__remixContext">(.*?)</script>', html, re.S)
d = json.loads(urllib.parse.unquote(m.group(1)))
print('=== ROUTES ===')
for k, v in d['manifest']['routes'].items():
    print(' ', k, '| path=', v.get('path'), '| index=', v.get('index'))
ld = d['state']['loaderData']['routes/$user_link_name_.$article_id']
art = [v for k, v in ld.items() if k.startswith('$ArticleDetail+')][0]
print('=== ARTICLE KEYS ===')
for k, v in art.items():
    print(' ', k, type(v).__name__, len(v) if hasattr(v, '__len__') else '', str(v)[:180])
rel = [v for k, v in ld.items() if k.startswith('$ArticleRelatedPost+')][0]
print('=== RELATED ITEMS ===', len(rel.get('items', [])))
for it in rel.get('items', [])[:5]:
    print(' ', it.get('groupId'), it.get('author', {}).get('linkName'), '|', str(it.get('title'))[:60], '| imgs', len(it.get('imageList') or []))
print('RELATED ITEM KEYS', list(rel['items'][0].keys()) if rel.get('items') else [])
