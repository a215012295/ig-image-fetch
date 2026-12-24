import os, json, subprocess, glob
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

os.makedirs('frames', exist_ok=True)
out = {'pairs': []}

def search_videos(query, channel_hint, limit=4):
    with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True, 'playlistend': 20}) as ydl:
        info = ydl.extract_info('ytsearch20:' + query, download=False)
    entries = [e for e in (info.get('entries') or []) if e and e.get('id')]
    exact = [e for e in entries if (e.get('channel') or '').strip().lower() == channel_hint.strip().lower()]
    if len(exact) < limit:
        exact += [e for e in entries if e not in exact]
    return exact[:limit]

for pid, ch, q in PAIRS:
    rec = {'id': pid, 'channel': ch, 'videos': [], 'frames': []}
    try:
        vids = search_videos(q, ch)
    except Exception as e:
        rec['search_err'] = type(e).__name__ + ':' + str(e)[:100]
        out['pairs'].append(rec)
        print('SEARCH FAIL', pid, rec['search_err'], flush=True)
        continue
    exact_n = sum(1 for v in vids if (v.get('channel') or '').strip().lower() == ch.strip().lower())
    rec['exact_channel_matches'] = exact_n
    print('PAIR', pid, 'found', len(vids), 'exact', exact_n, flush=True)
    for v in vids[:2]:
        if (v.get('channel') or '').strip().lower() != ch.strip().lower() and exact_n > 0:
            continue
        vid = v['id']
        tmp = '/tmp/yt_%s.mp4' % vid
        rec['videos'].append({'id': vid, 'title': (v.get('title') or '')[:140],
                              'channel': v.get('channel'),
                              'url': 'https://www.youtube.com/watch?v=' + vid})
        try:
            if not os.path.exists(tmp):
                opts = {'format': 'worst[ext=mp4]/worst', 'outtmpl': tmp,
                        'quiet': True, 'no_warnings': True, 'noplaylist': True,
                        'socket_timeout': 20, 'retries': 2}
                with yt_dlp.YoutubeDL(opts) as ydl:
                    ydl.download(['https://www.youtube.com/watch?v=' + vid])
            for sec in [8, 20, 35, 50, 70, 95]:
                outf = 'frames/%s_%s_%02d.jpg' % (pid, vid, sec)
                r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(sec),
                                    '-i', tmp, '-frames:v', '1', '-vf', 'scale=720:-1', '-q:v', '3', outf],
                                   capture_output=True, timeout=60)
                if r.returncode == 0 and os.path.exists(outf) and os.path.getsize(outf) > 5000:
                    rec['frames'].append(outf)
        except Exception as e:
            rec.setdefault('dl_errs', []).append(vid + ':' + type(e).__name__ + ':' + str(e)[:80])
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    print('  frames', len(rec['frames']), flush=True)
    out['pairs'].append(rec)

with open('pairs_out.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('EXTRACT DONE total frames', sum(len(p['frames']) for p in out['pairs']), flush=True)
