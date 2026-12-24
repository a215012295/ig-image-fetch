import os, json, urllib.request, re
from concurrent.futures import ThreadPoolExecutor
import yt_dlp

QUERIES = [
    ('f01', '素颜 自拍 vlog'),
    ('f02', '女生 素颜 日常 vlog'),
    ('f03', '男生 素颜 vlog'),
    ('f04', '男生 自拍 日常 vlog'),
    ('k01', '셀카 브이로그'),
    ('k02', '민낯 일상 브이로그'),
    ('k03', '남자 셀카 브이로그'),
    ('k04', '남자 민낯 브이로그'),
    ('g01', 'asian selfie talking to camera vlog'),
    ('g02', 'korean no makeup daily vlog'),
    ('g03', 'chinese daily vlog no makeup selfie'),
    ('g04', 'korean guy daily vlog selfie'),
]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
os.makedirs('yt_plain', exist_ok=True)
out = {'videos': [], 'frames': []}
vids = {}
seen = set()

for tag, q in QUERIES:
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True, 'playlistend': 12}) as ydl:
            info = ydl.extract_info('ytsearch12:' + q, download=False)
        entries = [e for e in (info.get('entries') or []) if e and e.get('id')]
        print('QUERY', tag, q, '->', len(entries), flush=True)
        for e in entries:
            vid = e['id']
            if vid in seen:
                continue
            seen.add(vid)
            vids[vid] = {'tag': tag, 'query': q, 'id': vid,
                         'title': (e.get('title') or '')[:140],
                         'channel': (e.get('channel') or e.get('uploader') or '')[:100],
                         'duration': e.get('duration'),
                         'url': 'https://www.youtube.com/watch?v=' + vid}
    except Exception as ex:
        print('QUERY ERR', tag, q, str(ex)[:100], flush=True)

out['videos'] = list(vids.values())
print('UNIQUE VIDEOS', len(out['videos']), flush=True)

tasks = []
for vid in vids:
    for k in ['maxres1', 'maxres2', 'maxres3', 'hq1', 'hq2', 'hq3']:
        tasks.append((vid, k))

def dl(item):
    vid, k = item
    u = 'https://i.ytimg.com/vi/%s/%s.jpg' % (vid, k)
    p = 'yt_plain/%s_%s.jpg' % (vid, k)
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=20).read()
        if b[:2] != b'\xff\xd8' or len(b) < 5000:
            return None
        open(p, 'wb').write(b)
        return {'vid': vid, 'key': k, 'path': p, 'bytes': len(b)}
    except Exception:
        return None

with ThreadPoolExecutor(max_workers=16) as ex:
    for r in ex.map(dl, tasks):
        if r:
            out['frames'].append(r)

print('FRAMES', len(out['frames']), flush=True)
json.dump(out, open('yt_plain_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('YT_PLAIN DONE', flush=True)
