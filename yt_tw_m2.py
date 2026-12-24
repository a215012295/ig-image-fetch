import os, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
import yt_dlp

QUERIES = [
    ('tm01', '台灣 男大學生 日常 vlog'),
    ('tm02', '台灣 男生 宿舍 vlog'),
    ('tm03', '台灣 年輕男生 自拍 日常'),
    ('tm04', '台男 素顏 自拍 vlog'),
    ('tm05', '台灣 男生 健身 日常 vlog'),
    ('tm06', '台灣 男生 約會 vlog'),
    ('tm07', '台大 男學生 vlog 日常'),
    ('tm08', '台灣 工程師 日常 vlog 年輕'),
    ('tm09', '台灣 男生 生活 vlog 一個人'),
    ('tm10', '台灣 型男 vlog 日常'),
    ('tm11', 'Taiwanese young guy vlog daily life'),
    ('tm12', '台灣 男 網紅 vlog 自拍'),
]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
os.makedirs('yt_tw_m2', exist_ok=True)
out = {'videos': [], 'frames': []}
vids, seen = {}, set()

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
                         'url': 'https://www.youtube.com/watch?v=' + vid}
    except Exception as ex:
        print('QUERY ERR', tag, q, str(ex)[:100], flush=True)

out['videos'] = list(vids.values())
print('UNIQUE VIDEOS', len(out['videos']), flush=True)
tasks = [(vid, k) for vid in vids for k in ['maxres1', 'maxres2', 'maxres3', 'hq1', 'hq2', 'hq3']]


def dl(item):
    vid, k = item
    u = 'https://i.ytimg.com/vi/%s/%s.jpg' % (vid, k)
    p = 'yt_tw_m2/%s_%s.jpg' % (vid, k)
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
json.dump(out, open('yt_tw_m2_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('YT_TW_M2 DONE', flush=True)
