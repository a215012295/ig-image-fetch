import os, json, urllib.request, re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import yt_dlp

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
QUERIES = [
    'vợ chồng trẻ vlog đời thường',
    'cặp đôi việt nam đi du lịch vlog',
    'vợ chồng mình vlog đời thường',
    'cặp đôi sinh viên việt nam vlog',
    'vợ chồng mới cưới vlog việt nam',
    'cặp đôi việt nam nấu ăn vlog',
]
BAD = ['NEWS', 'TOP 1', 'Showbiz', 'ĐIỆN ẢNH', 'MC Quyền Linh', 'Bạn Bè',
       'Case Files', 'Learn English', 'The Asia Dossier', 'BẠN MUỐN HẸN HÒ',
       'Việt Nam Trong Tim', 'Blogger Việt Nam', 'Tạp Chí', 'Hồ Quang 8',
       'Huỳnh Thật', 'What Susan Does', 'InVi Family', 'Dee Tran', 'Linda',
       'VIET MY COUPLE', 'Kết nối yêu thương', 'Tuyên Hà Giang']

def search(query):
    with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True, 'playlistend': 20}) as ydl:
        info = ydl.extract_info('ytsearch20:' + query, download=False)
    return [e for e in (info.get('entries') or []) if e and e.get('id') and e.get('channel')]

by_ch = defaultdict(list)
for q in QUERIES:
    try:
        for e in search(q):
            ch = (e.get('channel') or '').strip()
            if not any(b.lower() in ch.lower() for b in BAD):
                by_ch[ch].append({'id': e['id'], 'title': (e.get('title') or '')[:140],
                                  'url': 'https://www.youtube.com/watch?v=' + e['id']})
    except Exception as ex:
        print('SEARCH ERR', q, str(ex)[:80], flush=True)

# rank channels by number of distinct videos and couple-related titles
ranked = sorted(by_ch.items(), key=lambda kv: (
    -len({v['id'] for v in kv[1]}),
    -sum(1 for v in kv[1] if any(w in (v['title'] or '').lower() for w in ['vợ chồng', 'cặp đôi', 'couple', 'yêu']))
), reverse=True)
print('CHANNELS', len(ranked), flush=True)
for ch, vs in ranked[:20]:
    print(' ', len({v['id'] for v in vs}), ch, '|', (vs[0]['title'] or '')[:70], flush=True)

selected = [(ch, list({v['id']: v for v in vs}.values())[:4]) for ch, vs in ranked[:10]]
os.makedirs('viet_frames', exist_ok=True)
tasks = []
for ci, (ch, vs) in enumerate(selected):
    safe = 'ch%02d' % (ci + 1)
    for v in vs:
        for key in ['maxresdefault', 'hq1', 'hq2', 'hq3']:
            tasks.append((safe, ch, v['id'], key))

def dl(item):
    safe, ch, vid, key = item
    u = 'https://i.ytimg.com/vi/%s/%s.jpg' % (vid, key)
    p = 'viet_frames/%s_%s_%s.jpg' % (safe, vid, key)
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=20).read()
        if b[:2] != b'\xff\xd8' or len(b) < 6000:
            return None
        open(p, 'wb').write(b)
        return (safe, ch, vid, key, p)
    except Exception:
        return None

got = []
with ThreadPoolExecutor(max_workers=12) as ex:
    for r in ex.map(dl, tasks):
        if r: got.append(r)

out = {'channels': []}
for ci, (ch, vs) in enumerate(selected):
    safe = 'ch%02d' % (ci + 1)
    out['channels'].append({'tag': safe, 'channel': ch, 'videos': vs,
                            'frames': [r[4] for r in got if r[0] == safe]})
    print('  ', safe, ch, 'frames', len([r for r in got if r[0] == safe]), flush=True)
with open('viet_out.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('VIET DONE frames', len(got), flush=True)
