import json, urllib.request, re

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
GB = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
out = {}

def fetch(name, u, ua=UA):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': ua, 'Accept': '*/*'}), timeout=35)
        b = r.read().decode('utf-8', 'ignore')
        sc = sorted(set(re.findall(r'/p/([A-Za-z0-9_-]{11})', b)))
        imgs = re.findall(r'https://[^"\\\s<>]+?\.cdninstagram\.com/[^"\\\s<>]+', b)
        out[name] = {'status': r.status, 'len': len(b), 'shortcodes': len(sc), 'sample': sc[:15],
                     'imgs': len(imgs), 'img_sample': [x[:140] for x in imgs[:2]],
                     'head': b[:160].replace('\n', ' ')}
    except Exception as e:
        out[name] = {'err': str(e)[:120]}

fetch('jina_post', 'https://r.jina.ai/https://www.instagram.com/p/C9FNVx2yomi/')
fetch('jina_tag', 'https://r.jina.ai/https://www.instagram.com/explore/tags/coupleselfie/')
fetch('jina_profile', 'https://r.jina.ai/https://www.instagram.com/i.o.t_daily_/')
fetch('gb_embed', 'https://www.instagram.com/p/C9FNVx2yomi/embed/captioned/', GB)
fetch('gb_page', 'https://www.instagram.com/p/C9FNVx2yomi/', GB)
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('ig_probe5_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
