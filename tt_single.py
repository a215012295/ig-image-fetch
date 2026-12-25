# -*- coding: utf-8 -*-
"""下载指定 TikTok 视频原文件并密集抽帧，供本机去水印/字幕处理。"""
import os, json, subprocess, time
import yt_dlp, imageio_ffmpeg, cv2

URL = 'https://www.tiktok.com/@aries_8248/video/7722068056817667334'
VID = '7722068056817667334'
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
cv2.setNumThreads(1)
prefix = 'tt_single2_' + VID
fdir = 'tt_single_frames2'
os.makedirs(fdir, exist_ok=True)

t0 = time.time()
info = None
for fmt in ('best[ext=mp4]/best', 'worst[ext=mp4]/worst'):
    try:
        opts = {'quiet': True, 'no_warnings': True, 'outtmpl': prefix + '.%(ext)s',
                'format': fmt, 'socket_timeout': 25, 'retries': 2}
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(URL, download=True)
        break
    except Exception as e:
        print('TRY FAIL', fmt, type(e).__name__, str(e)[:180], flush=True)

mp4 = None
for ext in ('mp4', 'webm', 'mov'):
    p = prefix + '.' + ext
    if os.path.exists(p) and os.path.getsize(p) > 10000:
        mp4 = p
        break
if not mp4:
    json.dump({'error': 'download_failed'}, open('tt_single2_out.json', 'w', encoding='utf-8'))
    print('SINGLE_FAIL', flush=True)
    raise SystemExit(1)

dur = float(info.get('duration') or 5)
print('DOWNLOADED', mp4, os.path.getsize(mp4), 'dur', dur,
      'desc', (info.get('description') or '')[:120], flush=True)

CASC = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
frames = []
# 每 ~0.25 秒抽一帧，上限 36 帧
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
       'duration': dur, 'desc': (info.get('description') or '')[:500],
       'like': info.get('like_count'), 'view': info.get('view_count'),
       'frames': frames}
json.dump(out, open('tt_single2_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('SINGLE_DONE', len(frames), 'frames', 'elapsed', round(time.time() - t0), flush=True)
