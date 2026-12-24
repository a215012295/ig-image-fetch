import json, urllib.request, re, time

GB = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
out = {}
tests = [
    ('popular', 'https://www.instagram.com/popular/asian_couple_selfie/'),
    ('embed', 'https://www.instagram.com/p/Dcik-X8TCNY/embed/captioned/'),
    ('tag', 'https://www.instagram.com/explore/tags/coupleselfie/'),
]
for name, u in tests:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': GB}), timeout=30)
        b = r.read().decode('utf-8', 'ignore')
        sc1 = sorted(set(re.findall(r'"(?:shortcode|code)"\s*:\s*"([A-Za-z0-9_-]{11})"', b)))
        sc2 = sorted(set(re.findall(r'/p/([A-Za-z0-9_-]{11})', b)))
        sc3 = sorted(set(re.findall(r'\\"shortcode\\":\\"([A-Za-z0-9_-]{11})\\"', b)))
        scontent = sorted(set(re.findall(r'https://scontent-[^"\\\s<>]+?\.jpg[^"\\\s<>]*', b.replace('\\u0026', '&'))))
        out[name] = {'status': r.status, 'len': len(b), 'sc_field': len(sc1), 'sc_path': len(sc2),
                     'sc_esc': len(sc3), 'sample': (sc1 + sc2 + sc3)[:20],
                     'scontent': len(scontent), 'sample_img': scontent[0][:160] if scontent else '',
                     'has_display_url': 'display_url' in b, 'has_carousel': 'carousel_media' in b}
        if name == 'embed':
            open('gb_embed_dcik.html', 'w', encoding='utf-8').write(b)
    except Exception as e:
        out[name] = {'err': str(e)[:120]}
    time.sleep(3)
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('ig_probe10_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
