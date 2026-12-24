import os, json, urllib.request, time
from concurrent.futures import ThreadPoolExecutor

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': '*/*', 'Referer': 'https://www.instagram.com/'}
SCS = [
 'Dcik-X8TCNY','B2bo9CcF3OF','BuTzhJAgbCG','CdgWteavwRi','B8DNx5PBK-g',
 'B8LVThrl77_','B8LSYbDnc_w','B8K_2l9HKe2','BN2J_CHhJh1','BoOmEFeFKr8',
 'BDxt0jMKfLe','BoeCfFCgPty','BNyE0IghFcv','BOt4DMXjUsa','BN6K64qj6z8',
 'BQsUNbHjSNJ','BRAho5gjSAX','BQ4ABS7j1G9','C2PqYv9PqPS','C2PquqwrwuO',
 'CbFhSEzrj--','BfNAIVQBrbD','C4NXrqSojlm','Da29VLxNwRi','DNaus6ESLKf',
 'C2uXVDURhxG','Dgp3AqxxoXc','DYehVzAFTjI','CkFmgsSvFFw','DQ8GKyNE7pl',
 'C9FNVx2yomi','Df7IZlXu9-X','Dg1cVjQJXGJ','Dg9a0pkpT_8','Dgr646tE9M-',
 'Dgwit7Zk8Dy','DhHvwrxODHG','DhHxRb4kUgG','DhUXMl8JQsK','DhUXhLnJThP',
]
os.makedirs('ig_hd', exist_ok=True)

def fetch(sc):
    try:
        u = 'https://www.instagram.com/api/v1/oembed/?url=https://www.instagram.com/p/%s/' % sc
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=20))
        tu = d.get('thumbnail_url')
        if not tu:
            return {'sc': sc, 'err': 'no thumb'}
        b = urllib.request.urlopen(urllib.request.Request(tu, headers=HDR), timeout=25).read()
        if b[:2] != b'\xff\xd8':
            return {'sc': sc, 'err': 'not jpeg'}
        p = 'ig_hd/%s.jpg' % sc
        open(p, 'wb').write(b)
        return {'sc': sc, 'author': d.get('author_name'), 'title': (d.get('title') or '')[:200],
                'w': d.get('thumbnail_width'), 'h': d.get('thumbnail_height'),
                'bytes': len(b), 'path': p, 'url': 'https://www.instagram.com/p/%s/' % sc}
    except Exception as e:
        return {'sc': sc, 'err': str(e)[:80]}

with ThreadPoolExecutor(max_workers=5) as ex:
    res = list(ex.map(fetch, SCS))
ok = [r for r in res if 'err' not in r]
print('OK', len(ok), '/', len(SCS))
for r in res:
    print(' ', r['sc'], r.get('author'), r.get('w'), r.get('h'), r.get('err', ''))
json.dump(res, open('ig_oembed_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
