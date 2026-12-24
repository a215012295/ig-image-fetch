import json, urllib.request, re

GB = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
out = {}
URLS = [
    ('gb_tag_selfie', 'https://www.instagram.com/explore/tags/coupleselfie/', GB),
    ('gb_tag_asian', 'https://www.instagram.com/explore/tags/asiancouple/', GB),
    ('gb_tag_korean', 'https://www.instagram.com/explore/tags/koreancouple/', GB),
    ('gb_profile', 'https://www.instagram.com/i.o.t_daily_/', GB),
    ('gb_popular', 'https://www.instagram.com/popular/asian_couple_selfie/', GB),
    ('jina_popular', 'https://r.jina.ai/https://www.instagram.com/popular/asian_couple_selfie/', UA),
]
for name, u, ua in URLS:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': ua, 'Accept': '*/*'}), timeout=35)
        b = r.read().decode('utf-8', 'ignore')
        sc = sorted(set(re.findall(r'/p/([A-Za-z0-9_-]{11})', b)))
        out[name] = {'status': r.status, 'len': len(b), 'final': r.geturl()[:90],
                     'shortcodes': len(sc), 'sample': sc[:20],
                     'cdn': b.count('cdninstagram.com'), 'login': 'Login • Instagram' in b[:300]}
    except Exception as e:
        out[name] = {'err': str(e)[:120]}
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('ig_probe6_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
