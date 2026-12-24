import os, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
import yt_dlp

QUERIES = [
    ('tw_f01', '台灣 女生 自拍 vlog'),
    ('tw_f02', '台灣正妹 日常 vlog'),
    ('tw_f03', '台灣 素顏 自拍'),
    ('tw_f04', '台北 女生 日常 vlog'),
    ('tw_f05', '台灣 大學生 女生 vlog'),
    ('tw_f06', '台妹 自拍 日常'),
    ('tw_f07', 'Taiwanese girl daily vlog selfie'),
    ('tw_f08', '台灣 網美 日常 vlog 素顏'),
    ('tw_m01', '台灣 男生 自拍 vlog'),
    ('tw_m02', '台灣帥哥 日常 vlog'),
    ('tw_m03', '台灣 男大學生 vlog'),
    ('tw_m04', '台男 素顏 日常'),
    ('tw_m05', '台北 男生 日常 vlog'),
    ('tw_m06', 'Taiwanese guy daily vlog selfie'),
    ('tw_m07', '台灣 男生 面對鏡頭 聊天 vlog'),
    ('tw_m08', '台灣 鮮肉 自拍 vlog'),
]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
os.makedirs('yt_tw', exist_ok=True)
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
    p = 'yt_tw/%s_%s.jpg' % (vid, k)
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
json.dump(out, open('yt_tw_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('YT_TW DONE', flush=True)
