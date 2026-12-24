import os, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
import yt_dlp

QUERIES = [
    'Korean couple selfie daily vlog',
    'Japanese couple selfie daily vlog',
    'Taiwan couple selfie vlog',
    'Vietnamese couple selfie vlog',
    'Chinese couple selfie vlog',
    '커플 셀카 데이트 브이로그',
    'カップル 自撮り 夫婦 日常',
    '情侶 自拍 日常 vlog',
]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36'
os.makedirs('asia_selfie', exist_ok=True)

def search(q):
    with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True, 'playlistend': 25}) as ydl:
        info = ydl.extract_info('ytsearch25:' + q, download=False)
    return [e for e in (info.get('entries') or []) if e and e.get('id')]

vids = []
seen = set()
for q in QUERIES:
    try:
        es = search(q)
    except Exception as e:
        print('SEARCH ERR', q, str(e)[:80], flush=True)
        continue
    for e in es:
        vid = e['id']
        ch = (e.get('channel') or '').strip()
        if vid in seen or not ch:
            continue
        seen.add(vid)
        vids.append({'id': vid, 'channel': ch, 'title': (e.get('title') or '')[:120],
                     'q': q, 'url': 'https://www.youtube.com/watch?v=' + vid})
    print('Q', q, 'total', len(vids), flush=True)

# group by channel, keep channels with >=2 videos first
from collections import defaultdict
by_ch = defaultdict(list)
for v in vids:
    by_ch[v['channel']].append(v)
rank = sorted(by_ch.items(), key=lambda kv: (-len(kv[1]), kv[0]))
print('CHANNELS', len(rank), flush=True)
for ch, vs in rank[:40]:
    print(' ', ch, len(vs), vs[0]['title'][:60], flush=True)

tasks = []
for ch, vs in rank[:40]:
    for v in vs[:3]:
        for key in ['maxres1', 'maxres2', 'maxres3', 'hq1', 'hq2', 'hq3']:
            tasks.append((v['id'], key))

def dl(item):
    vid, key = item
    u = 'https://i.ytimg.com/vi/%s/%s.jpg' % (vid, key)
    p = 'asia_selfie/%s_%s.jpg' % (vid, key)
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=18).read()
        if b[:2] != b'\xff\xd8' or len(b) < 5000:
            return None
        open(p, 'wb').write(b)
        return p
    except Exception:
        return None

with ThreadPoolExecutor(max_workers=12) as ex:
    got = [p for p in ex.map(dl, tasks) if p]
print('FRAMES', len(got), flush=True)
json.dump({'videos': vids, 'channels': [{'channel': c, 'n': len(v)} for c, v in rank], 'frames': got},
          open('asia_selfie_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
