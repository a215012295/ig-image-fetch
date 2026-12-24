import os, json, urllib.request, re, html

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'text/html,application/json,*/*',
       'Accept-Language': 'en-US,en;q=0.9', 'Referer': 'https://www.instagram.com/'}

def get(u, timeout=20):
    return urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=timeout).read().decode('utf-8', 'ignore')

out = {}
# 1) oembed detail for known post
try:
    d = json.loads(get('https://www.instagram.com/api/v1/oembed/?url=https://www.instagram.com/p/C9FNVx2yomi/'))
    out['oembed'] = {k: d.get(k) for k in ('title', 'author_name', 'thumbnail_url', 'thumbnail_width', 'thumbnail_height')}
    u = d['thumbnail_url']
    out['oembed_test'] = {}
    for label, uu in [('orig', u), ('1080', u.replace('p640x640', 'p1080x1080')),
                      ('e35', u.replace('p640x640_sh2.08_tt6', 'p1080x1080_tt6'))]:
        try:
            b = urllib.request.urlopen(urllib.request.Request(uu, headers=HDR), timeout=20).read()
            out['oembed_test'][label] = {'len': len(b), 'jpeg': b[:2] == b'\xff\xd8'}
        except Exception as e:
            out['oembed_test'][label] = {'err': str(e)[:80]}
except Exception as e:
    out['oembed'] = {'err': str(e)[:100]}

# 2) tag / popular pages: extract shortcodes
for name, u in [
    ('tag_couple', 'https://www.instagram.com/explore/tags/coupleselfie/'),
    ('pop_selfie', 'https://www.instagram.com/popular/couple_selfie/'),
    ('pop_asian', 'https://www.instagram.com/popular/asian_couple/'),
    ('tag_korean', 'https://www.instagram.com/explore/tags/koreancouple/'),
]:
    try:
        b = get(u)
        sc = sorted(set(re.findall(r'/p/([A-Za-z0-9_-]{11})/', b)))
        out[name] = {'len': len(b), 'shortcodes': len(sc), 'sample': sc[:20]}
    except Exception as e:
        out[name] = {'err': str(e)[:100]}

print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('ig_probe2_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
