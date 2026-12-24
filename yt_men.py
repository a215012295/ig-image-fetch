import os, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
import yt_dlp

QUERIES = [
    ('m01', '男大学生 素颜 日常 vlog'),
    ('m02', '男生 宿舍 日常 vlog 自拍'),
    ('m03', '男生 素颜 面对镜头 聊天 vlog'),
    ('m04', '男留学生 日常 vlog 素颜'),
    ('m05', '남자 대학생 일상 브이로그'),
    ('m06', '남자 쌩얼 일상 브이로그'),
    ('m07', '남자 셀카 브이로그 일상'),
    ('m08', 'asian guy daily vlog face cam no makeup'),
    ('m09', 'chinese guy living alone daily vlog'),
]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
os.makedirs('yt_men', exist_ok=True)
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
        print('QUERY ERR', tag, str(ex)[:90], flush=True)

out['videos'] = list(vids.values())
print('UNIQUE VIDEOS', len(out['videos']), flush=True)
tasks = [(vid, k) for vid in vids for k in ['maxres1', 'maxres2', 'maxres3']]

def dl(item):
    vid, k = item
    u = 'https://i.ytimg.com/vi/%s/%s.jpg' % (vid, k)
    p = 'yt_men/%s_%s.jpg' % (vid, k)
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
json.dump(out, open('yt_men_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('YT_MEN DONE', flush=True)
