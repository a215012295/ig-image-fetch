import os, re, json, urllib.request, traceback
import yt_dlp

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
out = {}

# A) Parse SSR universal data from saved tag page
for fn in ['tt_probe_tag.html', 'tt_probe_search_page.html']:
    try:
        s = open(fn, encoding='utf-8').read()
        m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', s, re.S)
        if not m:
            out['ssr_' + fn] = 'no script'
            continue
        d = json.loads(m.group(1))
        top = d.get('__DEFAULT_SCOPE__', {})
        out['ssr_' + fn] = {'keys': list(top.keys()),
                            'sizes': {k: len(json.dumps(v, ensure_ascii=False)) for k, v in top.items()}}
        for k, v in top.items():
            if isinstance(v, dict):
                out['ssr_' + fn]['sub_' + k] = list(v.keys())[:20]
    except Exception as e:
        out['ssr_' + fn] = 'ERR ' + str(e)[:200]

# B) yt-dlp flat extraction on tag / discover / user / search URLs
URLS = [
    ('tag', 'https://www.tiktok.com/tag/chineseselfie'),
    ('user', 'https://www.tiktok.com/@november_ultra'),
    ('video', 'https://www.tiktok.com/@november_ultra/video/7118109987410283782'),
]
for name, u in URLS:
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True,
                               'playlistend': 6, 'socket_timeout': 15, 'retries': 1}) as ydl:
            info = ydl.extract_info(u, download=False)
        ents = [e for e in (info.get('entries') or []) if e]
        out['ydl_' + name] = {'type': info.get('_type'), 'id': info.get('id'),
                              'title': (info.get('title') or '')[:100], 'n': len(ents),
                              'sample': [{k: e.get(k) for k in ('id', 'title', 'description', 'uploader', 'url', 'thumbnail')}
                                         for e in ents[:2]]}
    except Exception as e:
        out['ydl_' + name] = 'ERR ' + type(e).__name__ + ' ' + str(e)[:250]

# C) Try full download of single video + ffmpeg frame extraction
try:
    opts = {'quiet': True, 'no_warnings': True, 'outtmpl': 'tt_probe_v.%(ext)s',
            'format': 'worst[ext=mp4]/worst', 'socket_timeout': 20, 'retries': 2}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info('https://www.tiktok.com/@november_ultra/video/7118109987410283782', download=True)
    files = [f for f in os.listdir('.') if f.startswith('tt_probe_v.')]
    out['dl'] = {'ok': True, 'desc': (info.get('description') or '')[:150],
                 'uploader': info.get('uploader'), 'duration': info.get('duration'),
                 'files': files}
    if files:
        os.system('ffmpeg -y -loglevel error -ss 1 -i "%s" -frames:v 1 -q:v 2 tt_probe_f1.jpg' % files[0])
        out['dl']['frame'] = os.path.exists('tt_probe_f1.jpg') and os.path.getsize('tt_probe_f1.jpg')
except Exception as e:
    out['dl'] = 'ERR ' + type(e).__name__ + ' ' + str(e)[:300]

print('TT_PROBE2', json.dumps(out, ensure_ascii=False)[:9000], flush=True)
