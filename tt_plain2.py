# -*- coding: utf-8 -*-
import os, json, re, subprocess, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import yt_dlp, imageio_ffmpeg, cv2

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
CASC = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
ACCOUNTS = ['aries_8248', 'tanya_o_c', 'gegethejing', 'ivy0710', 'ling358.03',
            'liangzi.25', 'c.0214', 'clarestatok', 'neneko.n', 'helenpenggg']
LIMIT = 40

old = json.load(open('tt_plain_out.json', encoding='utf-8'))
seen = {(f['acc'], f['id']) for f in old['frames']}

os.makedirs('tt_plain2_frames', exist_ok=True)
os.makedirs('tt_plain2_v', exist_ok=True)
out = {'videos': [], 'frames': []}
lock = __import__('threading').Lock()


def face_score(path):
    im = cv2.imread(path)
    if im is None:
        return 0
    h, w = im.shape[:2]
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    faces = CASC.detectMultiScale(gray, scaleFactor=1.08, minNeighbors=4, minSize=(55, 55))
    best = 0
    for (x, y, fw, fh) in faces:
        rh, rw = fh / h, fw / w
        cx, cy = (x + fw / 2) / w, (y + fh / 2) / h
        if rh >= 0.22 and rw >= 0.16 and 0.2 < cx < 0.8 and 0.12 < cy < 0.78:
            s = rh * 2 - abs(cx - 0.5) - abs(cy - 0.45)
            best = max(best, s)
    return best


def feed(acc):
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True,
                               'playlistend': LIMIT, 'socket_timeout': 15, 'retries': 1}) as ydl:
            info = ydl.extract_info('https://www.tiktok.com/@' + acc, download=False)
        return acc, [e for e in (info.get('entries') or []) if e and e.get('id')]
    except Exception:
        return acc, []


def one_video(item):
    acc, e = item
    vid = e.get('id')
    if (acc, vid) in seen:
        return None
    tag = re.sub(r'[^A-Za-z0-9._-]', '_', acc)
    prefix = os.path.join('tt_plain2_v', tag + '_' + vid)
    try:
        opts = {'quiet': True, 'no_warnings': True, 'outtmpl': prefix + '.%(ext)s',
                'format': 'worst[ext=mp4]/worst', 'socket_timeout': 20, 'retries': 1}
        with yt_dlp.YoutubeDL(opts) as ydl:
            di = ydl.extract_info(e.get('url') or ('https://www.tiktok.com/@%s/video/%s' % (acc, vid)), download=True)
        mp4 = None
        for ext in ('mp4', 'webm', 'mov'):
            p = prefix + '.' + ext
            if os.path.exists(p):
                mp4 = p
                break
        if not mp4:
            return None
        dur = float(di.get('duration') or 5)
        desc = (di.get('description') or di.get('title') or '')[:300]
        rec = {'acc': acc, 'id': vid, 'desc': desc,
               'url': 'https://www.tiktok.com/@%s/video/%s' % (acc, vid),
               'duration': dur, 'like': di.get('like_count'), 'view': di.get('view_count')}
        frames = []
        for k, t in enumerate([min(0.8, dur * 0.25), min(2.5, dur * 0.55), min(5.0, dur * 0.85)]):
            if t >= dur:
                continue
            fp = 'tt_plain2_frames/%s_%s_%d.jpg' % (tag, vid, k)
            r = subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-ss', str(round(t, 2)),
                                '-i', mp4, '-frames:v', '1', '-vf', 'scale=480:-2',
                                '-q:v', '3', '-update', '1', fp], capture_output=True)
            if r.returncode == 0 and os.path.exists(fp) and os.path.getsize(fp) > 3000:
                sc = face_score(fp)
                if sc > 0.20:
                    frames.append({'path': fp, 't': round(t, 2), 'score': round(sc, 3)})
                else:
                    os.remove(fp)
        try:
            os.remove(mp4)
        except Exception:
            pass
        if not frames:
            return None
        rec['frames'] = [f['path'] for f in frames]
        return rec, frames
    except Exception:
        for ext in ('mp4', 'webm', 'mov'):
            p = prefix + '.' + ext
            if os.path.exists(p):
                try: os.remove(p)
                except Exception: pass
        return None


t0 = time.time()
feeds = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for acc, ents in ex.map(feed, ACCOUNTS):
        feeds[acc] = ents
        print('FEED', acc, len(ents), flush=True)
tasks = [(acc, e) for acc, ents in feeds.items() for e in ents if (acc, e.get('id')) not in seen]
print('TASKS', len(tasks), 'elapsed', round(time.time() - t0), flush=True)
done = 0
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = [ex.submit(one_video, t) for t in tasks]
    for f in as_completed(futs):
        r = f.result()
        done += 1
        if r:
            rec, frames = r
            with lock:
                out['videos'].append(rec)
                for fr in frames:
                    for k in ('acc', 'id', 'desc', 'url', 'like', 'view'):
                        fr[k] = rec[k]
                    out['frames'].append(fr)
        if done % 40 == 0:
            print('PROGRESS', done, '/', len(tasks), 'videos', len(out['videos']),
                  'frames', len(out['frames']), 'elapsed', round(time.time() - t0), flush=True)

json.dump(out, open('tt_plain2_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PLAIN2_DONE videos', len(out['videos']), 'frames', len(out['frames']), 'elapsed', round(time.time() - t0), flush=True)
