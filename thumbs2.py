import os, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
import yt_dlp

PAIRS = [
    ('01_Nam_Daily_Life', 'Nam Daily Life', 'Nam Daily Life vietnamese couple'),
    ('02_Leo_Lily', 'Vietnam Life - Leo & Lily', 'Vietnam Life Leo Lily newlyweds'),
    ('03_Thuy_Kieu', 'Vợ Chồng Thúy Kiều', 'Vợ Chồng Thúy Kiều daily vlog'),
    ('04_Daily_Life_Vietnam', 'Daily Life Vietnam', 'Daily Life Vietnam vietnamese couple'),
    ('05_Hito_Daisy', 'Hito & Daisy', 'Hito Daisy Vietnamese Couple Real Life'),
    ('06_Dee_Tran', 'Dee Tran Official', 'Dee Tran Official Vietnam Japan couple'),
    ('07_Linda_Vlog', "Linda's Vlog", "Linda's Vlog vợ Việt chồng Mỹ"),
    ('08_InVi_Family', 'InVi Family Vlogs', 'InVi Family Vlogs Vietnamese wife'),
    ('09_Mini_Nhac', 'Mini & Nhạc', 'Mini Nhạc cặp đôi Việt Hàn'),
    ('10_Viet_My_Couple', 'VIET MY COUPLE', 'VIET MY COUPLE vợ Tây chồng Việt'),
    ('11_Ket_Noi_Yeu_Thuong', 'Kết nối yêu thương', 'Kết nối yêu thương cặp đôi trẻ'),
    ('12_Tuyen_Ha_Giang', 'Tuyên Hà Giang', 'Tuyên Hà Giang cặp đôi vợ chồng'),
]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
os.makedirs('frames2', exist_ok=True)
out = {'pairs': []}

def search(query, channel):
    with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True, 'playlistend': 25}) as ydl:
        info = ydl.extract_info('ytsearch25:' + query, download=False)
    entries = [e for e in (info.get('entries') or []) if e and e.get('id')]
    exact = [e for e in entries if (e.get('channel') or '').strip().lower() == channel.strip().lower()]
    return exact[:6]

def dl(item):
    pid, vid, key = item
    u = 'https://i.ytimg.com/vi/%s/%s.jpg' % (vid, key)
    p = 'frames2/%s_%s_%s.jpg' % (pid, vid, key)
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=20).read()
        if b[:2] != b'\xff\xd8' or len(b) < 6000:
            return (p, 'bad', len(b))
        open(p, 'wb').write(b)
        return (p, 'ok', len(b))
    except Exception as e:
        return (p, 'err', str(e)[:40])

tasks = []
for pid, ch, q in PAIRS:
    try:
        vids = search(q, ch)
    except Exception as e:
        out['pairs'].append({'id': pid, 'channel': ch, 'err': str(e)[:100], 'videos': [], 'frames': []})
        continue
    rec = {'id': pid, 'channel': ch, 'videos': [], 'frames': []}
    for v in vids:
        vid = v['id']
        rec['videos'].append({'id': vid, 'title': (v.get('title') or '')[:140],
                              'url': 'https://www.youtube.com/watch?v=' + vid})
        for key in ['maxresdefault', 'hq1', 'hq2', 'hq3']:
            tasks.append((pid, vid, key))
    out['pairs'].append(rec)
    print('PAIR', pid, 'videos', len(vids), flush=True)

with ThreadPoolExecutor(max_workers=12) as ex:
    for p, st, info in ex.map(dl, tasks):
        if st == 'ok':
            parts = os.path.basename(p).replace('.jpg', '').split('_')
            pid = parts[0]
            for rec in out['pairs']:
                if rec['id'] == pid:
                    rec['frames'].append(p)
                    break

for rec in out['pairs']:
    print('  ', rec['id'], 'frames', len(rec['frames']), flush=True)
with open('thumbs2_out.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('THUMBS2 DONE total', sum(len(r['frames']) for r in out['pairs']), flush=True)
