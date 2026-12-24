# -*- coding: utf-8 -*-
import os, json, re, subprocess, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import yt_dlp
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
ACCOUNTS = '''rad.miru russel.an minging888 73_tricking diannevinson17 179ling mygoldenpartner tonyun_ xoanyvn magi0225 neneko.n austin_so janie.lin teddywang86 dindin.inparis ling358.03 y_chun cathyhkh huang_brothers c.0214 chuanlee666666 ivy0710 woshisimsim170 sandymandy731 sherryxiiruii liangzi.25 katherinehuang joyy.mei katiefanggg angelinazhq helenpenggg cindy518c artbyaalice lucysnoodlez carrieouyeung samara.boulter minadragonfruit aliceguen jessechenn ryanlinn_ roy.hu andyyjiang christian.suen tkk220 jaeson.lee tim.195 young11ray ivan..666 h_yetao eunjeong_1007 zai_911 normanntengfei ryan.tang jessechrisss jumybear xiaoannie_1007'''.split()

os.makedirs('tt_frames', exist_ok=True)
os.makedirs('tt_v', exist_ok=True)
out = {'accounts': [], 'videos': [], 'frames': []}
lock = __import__('threading').Lock()


def feed(acc):
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True,
                               'playlistend': 10, 'socket_timeout': 15, 'retries': 1}) as ydl:
            info = ydl.extract_info('https://www.tiktok.com/@' + acc, download=False)
        ents = [e for e in (info.get('entries') or []) if e and e.get('id')]
        return acc, ents
    except Exception as e:
        return acc, []


def one_video(item):
    acc, e = item
    vid = e.get('id')
    tag = re.sub(r'[^A-Za-z0-9._-]', '_', acc)
    prefix = os.path.join('tt_v', tag + '_' + vid)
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
        for k, t in enumerate([min(0.8, dur * 0.25), min(3.5, dur * 0.65), min(7.0, dur * 0.9)]):
            if t >= dur:
                continue
            fp = 'tt_frames/%s_%s_%d.jpg' % (tag, vid, k)
            r = subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-ss', str(round(t, 2)),
                                '-i', mp4, '-frames:v', '1', '-vf', 'scale=480:-2',
                                '-q:v', '3', '-update', '1', fp], capture_output=True)
            if r.returncode == 0 and os.path.exists(fp) and os.path.getsize(fp) > 3000:
                frames.append({'path': fp, 't': round(t, 2)})
        try:
            os.remove(mp4)
        except Exception:
            pass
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
        feeds[acc] = ents[:5]
        print('FEED', acc, len(ents), flush=True)
print('FEEDS OK', sum(1 for v in feeds.values() if v), '/', len(ACCOUNTS), 'elapsed', round(time.time() - t0), flush=True)

tasks = [(acc, e) for acc, ents in feeds.items() for e in ents]
print('TASKS', len(tasks), flush=True)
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
                    fr['acc'] = rec['acc']
                    fr['id'] = rec['id']
                    fr['desc'] = rec['desc']
                    fr['url'] = rec['url']
                    out['frames'].append(fr)
        if done % 40 == 0:
            print('PROGRESS', done, '/', len(tasks), 'videos', len(out['videos']),
                  'frames', len(out['frames']), 'elapsed', round(time.time() - t0), flush=True)

json.dump(out, open('tt_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('TT_DONE videos', len(out['videos']), 'frames', len(out['frames']), 'elapsed', round(time.time() - t0), flush=True)
