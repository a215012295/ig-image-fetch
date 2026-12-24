import json, os, urllib.request, re, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import yt_dlp

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
out = {'videos': {}, 'site_check': {}}

queries = [
    'vietnamese couple daily life vlog',
    'cặp đôi việt nam đời thường',
    'vợ chồng việt nam vlog',
    'Vietnamese couple Vietnam vlog',
    'cặp đôi việt nam đi chơi',
]
seen = {}
for q in queries:
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True, 'playlistend': 15}) as ydl:
            info = ydl.extract_info('ytsearch15:' + q, download=False)
        entries = [e for e in (info.get('entries') or []) if e and e.get('id')]
        out['videos'][q] = [{'id': e['id'], 'title': (e.get('title') or '')[:140],
                             'channel': e.get('channel'), 'url': 'https://www.youtube.com/watch?v=' + e['id']}
                            for e in entries]
        for e in entries:
            seen[e['id']] = e.get('channel') or ''
    except Exception as e:
        out['videos'][q + '_err'] = type(e).__name__ + ':' + str(e)[:150]

# site checks
for name, url in [
    ('google_img', 'https://www.google.com/search?tbm=isch&q=' + urllib.parse.quote('vietnamese couple instagram') if False else 'https://www.google.com/search?tbm=isch&q=vietnamese+couple+instagram'),
    ('ig_tag', 'https://www.instagram.com/explore/tags/vietnamesecouple/'),
    ('ddg', 'https://duckduckgo.com/?q=vietnamese+couple+instagram&iax=images&ia=images'),
]:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        b = urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'ignore')
        out['site_check'][name] = {'len': len(b), 'has_vietnamese': b.lower().count('vietnamese'),
                                   'has_pair': b.lower().count('couple'), 'title': (re.findall(r'<title>(.*?)</title>', b, re.S) or [''])[0][:120]}
    except Exception as e:
        out['site_check'][name] = type(e).__name__ + ':' + str(e)[:120]

# download auto thumbnails for all discovered videos (maxres, 1, 2, 3)
os.makedirs('thumbs', exist_ok=True)
urls = []
for vid, ch in seen.items():
    for key in ['maxresdefault', '1', '2', '3']:
        urls.append((vid, key, 'https://i.ytimg.com/vi/%s/%s.jpg' % (vid, key)))

def dl(item):
    vid, key, u = item
    p = 'thumbs/%s_%s.jpg' % (vid, key)
    try:
        req = urllib.request.Request(u, headers={'User-Agent': UA})
        b = urllib.request.urlopen(req, timeout=20).read()
        if b[:2] != b'\xff\xd8' or len(b) < 5000:
            return (p, 'bad', len(b))
        open(p, 'wb').write(b)
        return (p, 'ok', len(b))
    except Exception as e:
        return (p, 'err', str(e)[:50])

ok = bad = 0
with ThreadPoolExecutor(max_workers=10) as ex:
    for p, st, info in ex.map(dl, urls):
        if st == 'ok': ok += 1
        else: bad += 1
out['thumb_stat'] = {'ok': ok, 'bad': bad, 'total': len(urls), 'videos': len(seen)}
out['channels'] = seen
with open('probe2_out.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('PROBE2 DONE', out['thumb_stat'], out['site_check'], flush=True)
