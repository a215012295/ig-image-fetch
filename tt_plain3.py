# -*- coding: utf-8 -*-
"""第三轮：扩一批新的素人小号（排除上一批已入选的 6 个），深挖历史视频 + 正脸近景预筛。"""
import os, json, re, subprocess, time, urllib.request, urllib.parse, html as htmllib
from concurrent.futures import ThreadPoolExecutor, as_completed
import yt_dlp, imageio_ffmpeg, cv2

cv2.setNumThreads(1)  # 避免多线程 Haar 检测触发 SIGSEGV
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
CASC = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
CV_LOCK = __import__('threading').Lock()
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'

# 上一批已入选账号，本轮完全排除
EXCLUDE = {'tanya_o_c', 'aries_8248', 'gegethejing', 'liangzi.25', 'c.0214', 'ivy0710'}

# 深挖组：上一轮有正脸帧、点赞偏低、风格接近但未被选中的账号
DEEP = '''woshisimsim170 artbyaalice jazephua _cgirls_ diannevinson17 cathyhkh
janie.lin katherinehuang xoanyvn magi0225 sherryxiiruii minadragonfruit
sandymandy731 eugeniawu lyla85112 musingxer clarestatok lucysnoodlez
ling358.03 cindy518c neneko.n helenpenggg jumybear tkk220'''.split()

# 探查组：上轮 frames 很少或没有出货的中小账号
PROBE = '''abby_0999 anita_0213 yanlinlin1019 rong_9654 corrine0727 pinhe.k
mmashalefterr shengmusic17 xysi44 ouo_qwq nick_1026 maokeli01 ruge1222
_5277_ bow0936 aj36833 zxsdexz sw_qian amoyyy_609 khiu19_oe jeffyuman'''.split()

KNOWN = set(DEEP + PROBE) | EXCLUDE | set('''artbyaalice h_yetao joyy.mei lucysnoodlez xoanyvn angelinazhq
cindy518c jumbear jumybear katherinehuang minadragonfruit cathyhkh helenpenggg
sherryxiiruii austin_so diannevinson17 ling358.03 magi0225 tkk220 woshisimsim170
neneko.n sandymandy731 janie.lin clarestatok rad.miru mingweirocks junan.di
eugeniawu bellestrelle0 zxy19941019'''.split())

os.makedirs('tt_plain3_frames', exist_ok=True)
os.makedirs('tt_plain3_v', exist_ok=True)


def discover():
    """轻量发现：搜索引擎索引 + 视频页 SSR 里的其他 uniqueId。"""
    found = []
    qs = ['site:tiktok.com/@ "素颜" "自拍"', 'site:tiktok.com/@ "chinese" "no makeup" selfie',
          'site:tiktok.com/@ "原相机" 日常']
    for q in qs:
        for base in ['https://www.bing.com/search?q=', 'https://html.duckduckgo.com/html/?q=']:
            try:
                u = base + urllib.parse.quote(q) + ('&count=50' if 'bing' in base else '')
                s = urllib.request.urlopen(urllib.request.Request(
                    u, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'}),
                    timeout=12).read().decode('utf-8', 'replace')
                found += re.findall(r'tiktok\.com/@([A-Za-z0-9._]{2,32})', htmllib.unescape(s), re.I)
            except Exception:
                pass
    # 已知视频页 SSR 里的关联作者
    try:
        old = json.load(open('tt_plain_out.json', encoding='utf-8'))
        for v in old['videos'][:6]:
            try:
                s = urllib.request.urlopen(urllib.request.Request(
                    v['url'], headers={'User-Agent': UA}), timeout=12).read().decode('utf-8', 'replace')
                found += re.findall(r'"uniqueId"\s*:\s*"([^"]+)"', s)
            except Exception:
                pass
    except Exception:
        pass
    new = [a for a in dict.fromkeys(found)
           if a.lower() not in {x.lower() for x in KNOWN}
           and re.fullmatch(r'[A-Za-z0-9._]{3,30}', a)
           and not a.lower().startswith(('tiktok', 'www', 'support', 'news'))]
    json.dump(new[:30], open('tt_plain3_discovery.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('DISCOVERY', len(new), new[:30], flush=True)
    return new[:12]


t00 = time.time()
fresh = discover()
ACCOUNTS = [(a, 40) for a in DEEP] + [(a, 14) for a in PROBE] + [(a, 10) for a in fresh if a not in PROBE]
print('ACCOUNTS', len(ACCOUNTS), flush=True)

# 跳过去两轮已经抓过的视频
seen = set()
for fn in ('tt_plain_out.json', 'tt_plain2_out.json'):
    try:
        d = json.load(open(fn, encoding='utf-8'))
        seen |= {(f['acc'], f['id']) for f in d['frames']}
        seen |= {(v['acc'], v['id']) for v in d['videos']}
    except Exception:
        pass
print('SEEN', len(seen), flush=True)

out = {'videos': [], 'frames': []}
lock = __import__('threading').Lock()


def face_score(path):
    im = cv2.imread(path)
    if im is None:
        return 0
    h, w = im.shape[:2]
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    with CV_LOCK:
        faces = CASC.detectMultiScale(gray, scaleFactor=1.08, minNeighbors=4, minSize=(55, 55))
    best = 0
    for (x, y, fw, fh) in faces:
        rh, rw = fh / h, fw / w
        cx, cy = (x + fw / 2) / w, (y + fh / 2) / h
        if rh >= 0.23 and rw >= 0.16 and 0.2 < cx < 0.8 and 0.12 < cy < 0.78:
            best = max(best, rh * 2 - abs(cx - 0.5) - abs(cy - 0.45))
    return best


def feed(item):
    acc, limit = item
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True,
                               'playlistend': limit, 'socket_timeout': 15, 'retries': 1}) as ydl:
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
    prefix = os.path.join('tt_plain3_v', tag + '_' + vid)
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
            fp = 'tt_plain3_frames/%s_%s_%d.jpg' % (tag, vid, k)
            r = subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-ss', str(round(t, 2)),
                                '-i', mp4, '-frames:v', '1', '-vf', 'scale=480:-2',
                                '-q:v', '3', '-update', '1', fp], capture_output=True)
            if r.returncode == 0 and os.path.exists(fp) and os.path.getsize(fp) > 3000:
                sc = face_score(fp)
                if sc > 0.24:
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
                try:
                    os.remove(p)
                except Exception:
                    pass
        return None


feeds = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for acc, ents in ex.map(feed, ACCOUNTS):
        feeds[acc] = ents
        print('FEED', acc, len(ents), flush=True)
tasks = [(acc, e) for acc, ents in feeds.items() for e in ents if (acc, e.get('id')) not in seen]
print('TASKS', len(tasks), 'elapsed', round(time.time() - t00), flush=True)
done = 0
with ThreadPoolExecutor(max_workers=6) as ex:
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
        if done % 50 == 0:
            print('PROGRESS', done, '/', len(tasks), 'videos', len(out['videos']),
                  'frames', len(out['frames']), 'elapsed', round(time.time() - t00), flush=True)
        if done % 100 == 0:
            with lock:
                json.dump(out, open('tt_plain3_out.json', 'w', encoding='utf-8'),
                          ensure_ascii=False, indent=1)

json.dump(out, open('tt_plain3_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PLAIN3_DONE videos', len(out['videos']), 'frames', len(out['frames']),
      'elapsed', round(time.time() - t00), flush=True)
