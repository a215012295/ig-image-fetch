import json, urllib.request, gzip, time, re

UA_GB = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
APP_ID = '936619743392459'

def get(url, extra=None):
    h = {'User-Agent': UA_GB,
         'Accept': '*/*',
         'Accept-Language': 'en-US,en;q=0.9',
         'X-IG-App-ID': APP_ID,
         'X-IG-D': 'www',
         'Referer': 'https://www.instagram.com/'}
    if extra: h.update(extra)
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        b = r.read()
        if r.headers.get('Content-Encoding') == 'gzip': b = gzip.decompress(b)
        return r.status, b.decode('utf-8', 'replace')

tests = [
    ('topsearch_web', 'https://www.instagram.com/web/search/topsearch/?query=asian%20couple%20selfie', None),
    ('topsearch_api', 'https://www.instagram.com/api/v1/web/search/topsearch/?query=asian%20couple%20selfie', None),
    ('fbsearch', 'https://www.instagram.com/api/v1/fbsearch/web/topsearch/?query=asian%20couple%20selfie', None),
    ('explore_kw', 'https://www.instagram.com/explore/search/keyword/?q=asian%20couple%20selfie', None),
    ('tag_api', 'https://www.instagram.com/api/v1/tags/coupleselfie/feed/?rank_token=1', None),
    ('tag_page', 'https://www.instagram.com/explore/tags/coupleselfie/?hl=en', None),
    ('profile_api', 'https://www.instagram.com/api/v1/users/web_profile_info/?username=doriii_880', None),
    ('oembed', 'https://www.instagram.com/api/v1/oembed/?url=https://www.instagram.com/p/DEG_4mOJ9vY/', None),
]
out = {}
for name, url, extra in tests:
    try:
        st, s = get(url, extra)
        sc = sorted(set(re.findall(r'/p/([A-Za-z0-9_-]{11})', s)))
        out[name] = {'status': st, 'len': len(s), 'sc': len(sc), 'sc_sample': sc[:8], 'head': s[:300]}
    except Exception as e:
        out[name] = {'err': str(e)[:160]}
    print(name, {k: v for k, v in out[name].items() if k != 'head'}, flush=True)
    time.sleep(1)

with open('ig_search_probe_out.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('DONE', flush=True)
