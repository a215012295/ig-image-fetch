import os, json, urllib.request, http.cookiejar, re

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
BASE_HDR = {'User-Agent': UA, 'Accept': '*/*', 'Accept-Language': 'en-US,en;q=0.9',
            'X-IG-App-ID': '936619743392459', 'Referer': 'https://www.instagram.com/'}

def get(u, extra=None):
    h = dict(BASE_HDR)
    if extra:
        h.update(extra)
    return OP.open(urllib.request.Request(u, headers=h), timeout=20).read().decode('utf-8', 'ignore')

def csrf():
    for c in CJ:
        if c.name == 'csrftoken':
            return c.value
    return ''

out = {}
try:
    get('https://www.instagram.com/')
    out['cookies'] = [c.name for c in CJ]
    out['csrf'] = bool(csrf())
except Exception as e:
    out['home_err'] = str(e)[:100]

H = {'X-CSRFToken': csrf(), 'X-Requested-With': 'XMLHttpRequest'}
tests = [
    ('info', 'https://www.instagram.com/api/v1/media/shortcode/C9FNVx2yomi/info/'),
    ('tag', 'https://www.instagram.com/api/v1/tags/koreancouple/media/?limit=20'),
    ('tag2', 'https://www.instagram.com/api/v1/tags/coupleselfie/media/?limit=20'),
    ('search', 'https://www.instagram.com/api/v1/web/search/?query=couple%20selfie'),
]
for name, u in tests:
    try:
        d = json.loads(get(u, H))
        out[name] = {'keys': list(d.keys())[:12], 'status': d.get('status'),
                     'n': len(d.get('items') or d.get('results') or [])}
        if name == 'info' and d.get('items'):
            it = d['items'][0]
            out[name]['media_type'] = it.get('media_type')
            cands = (it.get('image_versions2') or {}).get('candidates') or []
            out[name]['candidates'] = [(c.get('width'), c.get('height')) for c in cands[:6]]
            out[name]['carousel'] = len(it.get('carousel_media') or [])
            out[name]['caption'] = (it.get('caption') or {}).get('text', '')[:120]
    except Exception as e:
        out[name] = {'err': str(e)[:120]}

print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('ig_probe3_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
