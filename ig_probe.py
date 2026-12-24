import os, json, urllib.request, re, html

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
SC = 'C9FNVx2yomi'
urls = [
    ('page', 'https://www.instagram.com/p/%s/' % SC),
    ('embed', 'https://www.instagram.com/p/%s/embed/captioned/' % SC),
    ('a1', 'https://www.instagram.com/p/%s/?__a=1&__d=dis' % SC),
    ('api_info', 'https://www.instagram.com/api/v1/media/shortcode/%s/info/' % SC),
    ('oembed', 'https://www.instagram.com/api/v1/oembed/?url=https://www.instagram.com/p/%s/' % SC),
]
out = {}
for name, u in urls:
    try:
        req = urllib.request.Request(u, headers={
            'User-Agent': UA, 'Accept': 'text/html,application/json,*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'X-IG-App-ID': '936619743392459',
            'Referer': 'https://www.instagram.com/',
        })
        r = urllib.request.urlopen(req, timeout=20)
        b = r.read().decode('utf-8', 'ignore')
        sc = re.findall(r'https://scontent-[^"\\\s<>]+?\.jpg[^"\\\s<>]*', html.unescape(b))
        out[name] = {'status': r.status, 'len': len(b), 'scontent': len(sc),
                     'sample': sc[:2], 'head': b[:120]}
    except Exception as e:
        out[name] = {'err': str(e)[:120]}
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('ig_probe_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
