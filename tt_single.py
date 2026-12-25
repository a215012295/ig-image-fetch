# -*- coding: utf-8 -*-
"""下载指定 TikTok 视频原文件并密集抽帧，多路径 fallback。"""
import os, json, subprocess, time, urllib.request, urllib.parse
import yt_dlp, imageio_ffmpeg, cv2

URL = 'https://www.tiktok.com/@aries_8248/video/7722068056817667334'
VID = '7722068056817667334'
ACC = 'aries_8248'
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
cv2.setNumThreads(1)
prefix = 'tt_single2_' + VID
fdir = 'tt_single_frames2'
os.makedirs(fdir, exist_ok=True)

t0 = time.time()
info = None


def ydl_try(label, url, extra=None):
    global info
    opts = {'quiet': True, 'no_warnings': True, 'outtmpl': prefix + '.%(ext)s',
            'format': 'best[ext=mp4]/best', 'socket_timeout': 25, 'retries': 2}
    if extra:
        opts.update(extra)
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
        print('OK', label, flush=True)
        return True
    except Exception as e:
        print('TRY FAIL', label, type(e).__name__, str(e)[:200], flush=True)
        return False


def mp4_ready():
    for ext in ('mp4', 'webm', 'mov'):
        p = prefix + '.' + ext
        if os.path.exists(p) and os.path.getsize(p) > 10000:
            return p
    return None


# 路径 1：直链 + 不同 web client
clients = [
    ('direct default', None),
    ('direct android', {'extractor_args': {'tiktok': {'web_client': ['android']}}}),
    ('direct mweb', {'extractor_args': {'tiktok': {'web_client': ['mweb']}}}),
    ('direct ios', {'extractor_args': {'tiktok': {'web_client': ['ios']}}}),
]
for label, extra in clients:
    if mp4_ready():
        break
    if ydl_try(label, URL, extra):
        break

# 路径 2：账号主页 flat playlist 找到该视频
if not mp4_ready():
    try:
        opts = {'quiet': True, 'no_warnings': True, 'extract_flat': True,
                'playlistend': 120, 'socket_timeout': 25, 'retries': 2}
        with yt_dlp.YoutubeDL(opts) as ydl:
            pl = ydl.extract_info('https://www.tiktok.com/@' + ACC, download=False)
        ents = (pl or {}).get('entries') or []
        hit = None
        for e in ents:
            if e and (VID in str(e.get('url', '')) or VID in str(e.get('id', ''))):
                hit = e
                break
        print('PROFILE entries', len(ents), 'hit', bool(hit), flush=True)
        if hit:
            u = hit.get('url') or URL
            if not ydl_try('from profile best', u):
                ydl_try('from profile worst', u, {'format': 'worst[ext=mp4]/worst'})
    except Exception as e:
        print('PROFILE ERR', type(e).__name__, str(e)[:180], flush=True)

# 路径 3：tikwm 解析无水印直链
if not mp4_ready():
    for api in ('https://www.tikwm.com/api/?url=', 'https://tikwm.com/api/?url='):
        try:
            u = api + urllib.parse.quote(URL, safe='')
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
            d = json.load(urllib.request.urlopen(req, timeout=25))
            print('TIKWM', d.get('code'), d.get('msg'), flush=True)
            play = (d.get('data') or {}).get('play')
            if play:
                if play.startswith('//'):
                    play = 'https:' + play
                req2 = urllib.request.Request(play, headers={'User-Agent': 'Mozilla/5.0',
                                                             'Referer': 'https://www.tikwm.com/'})
                b = urllib.request.urlopen(req2, timeout=60).read()
                if len(b) > 10000 and b[4:8] == b'ftyp':
                    open(prefix + '.mp4', 'wb').write(b)
                    info = {'description': (d.get('data') or {}).get('title', ''),
                            'like_count': (d.get('data') or {}).get('digg_count'),
                            'view_count': (d.get('data') or {}).get('play_count'),
                            'duration': (d.get('data') or {}).get('duration')}
                    print('TIKWM OK', len(b), flush=True)
                    break
        except Exception as e:
            print('TIKWM ERR', type(e).__name__, str(e)[:160], flush=True)

mp4 = mp4_ready()
if not mp4:
    json.dump({'error': 'download_failed'}, open('tt_single2_out.json', 'w', encoding='utf-8'))
    print('SINGLE_FAIL', flush=True)
    raise SystemExit(1)

dur = float((info or {}).get('duration') or 5)
print('DOWNLOADED', mp4, os.path.getsize(mp4), 'dur', dur,
      'desc', ((info or {}).get('description') or '')[:120], flush=True)

CASC = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
frames = []
step = max(0.20, min(0.30, dur / 34))
t = 0.10
k = 0
while t < dur - 0.05 and k < 36:
    fp = '%s/%s_%02d.jpg' % (fdir, VID, k)
    r = subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-ss', str(round(t, 3)),
                        '-i', mp4, '-frames:v', '1', '-vf', 'scale=720:-2',
                        '-q:v', '2', '-update', '1', fp], capture_output=True)
    if r.returncode == 0 and os.path.exists(fp) and os.path.getsize(fp) > 3000:
        im = cv2.imread(fp)
        h, w = im.shape[:2]
        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        faces = CASC.detectMultiScale(gray, scaleFactor=1.08, minNeighbors=4, minSize=(80, 80))
        best = 0
        for (x, y, fw, fh) in faces:
            rh = fh / h
            if rh >= 0.25:
                best = max(best, rh)
        frames.append({'path': fp, 't': round(t, 2), 'face': round(best, 3),
                       'w': w, 'h': h})
    t += step
    k += 1

out = {'url': URL, 'id': VID, 'file': mp4, 'size': os.path.getsize(mp4),
       'duration': dur, 'desc': ((info or {}).get('description') or '')[:500],
       'like': (info or {}).get('like_count'), 'view': (info or {}).get('view_count'),
       'frames': frames}
json.dump(out, open('tt_single2_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('SINGLE_DONE', len(frames), 'frames', 'elapsed', round(time.time() - t0), flush=True)
