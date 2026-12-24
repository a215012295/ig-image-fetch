import json, urllib.request, urllib.parse, re, time

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
out = {}

def get(u, hdr=None):
    h = {'User-Agent': UA, 'Accept': '*/*'}
    if hdr:
        h.update(hdr)
    return urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=35).read().decode('utf-8', 'ignore')

# Bing RSS
qs = [
    'site:instagram.com/p/ "couple selfie" asian',
    'site:instagram.com/p/ "커플 셀카"',
    'site:instagram.com/p/ "情侣自拍"',
    'site:instagram.com/p/ "selfie" "my love" korean japanese',
]
for i, q in enumerate(qs):
    u = 'https://www.bing.com/search?q=' + urllib.parse.quote(q) + '&format=rss&count=50'
    try:
        b = get(u)
        sc = sorted(set(re.findall(r'(?:instagram\.com/p/|/p/)([A-Za-z0-9_-]{11})', b)))
        titles = re.findall(r'<title>(.*?)</title>', b)[:8]
        out['bing_rss_%d' % i] = {'len': len(b), 'shortcodes': len(sc), 'sample': sc[:25], 'titles': titles[:5]}
    except Exception as e:
        out['bing_rss_%d' % i] = {'err': str(e)[:100]}
    time.sleep(0.8)

# Jina search
try:
    b = get('https://s.jina.ai/' + urllib.parse.quote('site:instagram.com/p/ asian couple selfie'))
    sc = sorted(set(re.findall(r'(?:instagram\.com/p/|/p/)([A-Za-z0-9_-]{11})', b)))
    out['jina_search'] = {'len': len(b), 'shortcodes': len(sc), 'sample': sc[:25], 'head': b[:300]}
except Exception as e:
    out['jina_search'] = {'err': str(e)[:100]}

# Jina reading Google search
try:
    u = 'https://r.jina.ai/https://www.google.com/search?q=' + urllib.parse.quote('site:instagram.com/p/ "couple selfie" asian')
    b = get(u)
    sc = sorted(set(re.findall(r'(?:instagram\.com/p/|/p/)([A-Za-z0-9_-]{11})', b)))
    out['jina_google'] = {'len': len(b), 'shortcodes': len(sc), 'sample': sc[:25], 'head': b[:300]}
except Exception as e:
    out['jina_google'] = {'err': str(e)[:100]}

print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('ig_probe9_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
