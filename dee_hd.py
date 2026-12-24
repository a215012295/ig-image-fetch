import os, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

VIDS = ['dAdYNUK7jEo', 'RY0EZCdEutY', 'eRtiNeK2cfc',
        '8D5ov_ft0aY', 'Sae-7M2LoKg', 'dAY3sHxoKwk']
KEYS = ['sd1', 'sd2', 'sd3', 'mq1', 'mq2', 'mq3', 'hq720', 'sddefault',
        'maxres1', 'maxres2', 'maxres3', '1', '2', '3', '0',
        'hqdefault', 'maxresdefault']
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
os.makedirs('dee_hd', exist_ok=True)
res = []

def fetch(item):
    vid, key = item
    u = 'https://i.ytimg.com/vi/%s/%s.jpg' % (vid, key)
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=15).read()
        if b[:2] != b'\xff\xd8' or len(b) < 3000:
            return {'vid': vid, 'key': key, 'ok': False, 'reason': 'bad'}
        p = 'dee_hd/%s_%s.jpg' % (vid, key)
        open(p, 'wb').write(b)
        with Image.open(p) as im:
            sz = im.size
        return {'vid': vid, 'key': key, 'ok': True, 'size': sz, 'bytes': len(b), 'path': p}
    except Exception as e:
        return {'vid': vid, 'key': key, 'ok': False, 'reason': type(e).__name__}

with ThreadPoolExecutor(max_workers=10) as ex:
    res = list(ex.map(fetch, [(v, k) for v in VIDS for k in KEYS]))

print('OK', sum(1 for r in res if r['ok']), '/', len(res))
for r in res:
    if r['ok']:
        print(' ', r['vid'], r['key'], r['size'], r['bytes'])

# probe public youtube frontends for direct stream urls
probes = {}
for name, u in [
    ('piped_adminforge', 'https://pipedapi.adminforge.de/streams/dAdYNUK7jEo'),
    ('piped_kavin', 'https://pipedapi.kavin.rocks/streams/dAdYNUK7jEo'),
    ('inv_nadeko', 'https://invidious.nerdvpn.de/api/v1/videos/dAdYNUK7jEo'),
    ('inv_fdn', 'https://inv.nadeko.net/api/v1/videos/dAdYNUK7jEo'),
]:
    try:
        req = urllib.request.Request(u, headers={'User-Agent': UA})
        d = json.load(urllib.request.urlopen(req, timeout=12))
        streams = d.get('videoStreams') or d.get('formatStreams') or []
        probes[name] = {'ok': True, 'streams': len(streams),
                        'qualities': [s.get('quality') or s.get('qualityLabel') for s in streams[:8]]}
    except Exception as e:
        probes[name] = {'ok': False, 'err': str(e)[:80]}
print('PROBES', json.dumps(probes))

json.dump({'thumbs': res, 'probes': probes}, open('dee_hd_report.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
