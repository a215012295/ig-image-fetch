import json, urllib.request, re, time

GB = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
out = {}
for name, u in [
    ('profile', 'https://www.instagram.com/i.o.t_daily_/'),
    ('tag', 'https://www.instagram.com/explore/tags/coupleselfie/'),
]:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': GB}), timeout=30)
        b = r.read().decode('utf-8', 'ignore')
        sc = sorted(set(re.findall(r'/p/([A-Za-z0-9_-]{11})', b)))
        out[name] = {'status': r.status, 'len': len(b), 'shortcodes': len(sc), 'sample': sc[:30],
                     'cdn': b.count('cdninstagram.com'), 'login': 'Login • Instagram' in b[:300]}
    except Exception as e:
        out[name] = {'err': str(e)[:120]}
    time.sleep(6)
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('ig_probe7_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
