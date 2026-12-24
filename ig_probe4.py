import json, urllib.request, re

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'text/html,application/json,*/*', 'Accept-Language': 'en-US,en;q=0.9'}
URLS = [
    ('picuki_profile', 'https://www.picuki.com/profile/i.o.t_daily_'),
    ('picuki_tag', 'https://www.picuki.com/tag/coupleselfie'),
    ('imginn', 'https://imginn.com/i.o.t_daily_/'),
    ('pixwox', 'https://pixwox.com/profile/i.o.t_daily_/'),
    ('oembed_reel', 'https://www.instagram.com/api/v1/oembed/?url=https://www.instagram.com/reel/DfEvjXshjwD/'),
    ('google', 'https://www.google.com/search?q=site%3Ainstagram.com%2Fp%2F+%22couple+selfie%22+asian&num=30'),
    ('bing', 'https://www.bing.com/search?q=site%3Ainstagram.com%2Fp%2F+%22couple+selfie%22+asian&count=30'),
    ('duck', 'https://html.duckduckgo.com/html/?q=site%3Ainstagram.com%2Fp%2F+%22couple+selfie%22+asian'),
]
out = {}
for name, u in URLS:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=18)
        b = r.read().decode('utf-8', 'ignore')
        sc = sorted(set(re.findall(r'(?:instagram\.com/p/|/p/)([A-Za-z0-9_-]{11})', b)))
        out[name] = {'status': r.status, 'len': len(b), 'shortcodes': len(sc), 'sample': sc[:15],
                     'scontent': b.count('scontent'), 'head': b[:100].replace('\n', ' ')}
    except Exception as e:
        out[name] = {'err': str(e)[:110]}
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('ig_probe4_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
