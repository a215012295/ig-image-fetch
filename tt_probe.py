import os, json, urllib.request, urllib.error, traceback
import yt_dlp

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
res = {}

# 1) yt-dlp version + tiktoksearch
try:
    res['ydl_version'] = yt_dlp.version.__version__
except Exception as e:
    res['ydl_version'] = 'ERR ' + str(e)

for name, url in [
    ('tag', 'https://www.tiktok.com/tag/chineseselfie'),
    ('discover', 'https://www.tiktok.com/discover/chinese-selfie'),
    ('search_page', 'https://www.tiktok.com/search?q=chinese%20selfie'),
]:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'})
        b = urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'replace')
        res[name] = {'len': len(b), 'uni': b.count('__UNIVERSAL_DATA_FOR_REHYDRATION__'),
                     'video_links': b.count('/video/'), 'sig': b.count('tiktokcdn'),
                     'head': b[:200]}
        open('tt_probe_%s.html' % name, 'w', encoding='utf-8').write(b)
    except Exception as e:
        res[name] = {'err': type(e).__name__ + ' ' + str(e)[:160]}

# 2) yt-dlp tiktoksearch
first_video = None
for q in ['chinese selfie', 'asian girl selfie']:
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True,
                               'playlistend': 8, 'socket_timeout': 15}) as ydl:
            info = ydl.extract_info('tiktoksearch:' + q, download=False)
        ents = [e for e in (info.get('entries') or []) if e and e.get('id')]
        res['search_' + q] = {'n': len(ents), 'sample': [
            {k: e.get(k) for k in ('id', 'title', 'description', 'uploader', 'duration', 'thumbnail', 'url')}
            for e in ents[:3]]}
        if ents and not first_video:
            first_video = ents[0].get('url') or ('https://www.tiktok.com/@x/video/' + ents[0]['id'])
    except Exception as e:
        res['search_' + q] = {'err': type(e).__name__ + ' ' + str(e)[:200]}

# 3) download one video to test media access
if first_video:
    try:
        opts = {'quiet': True, 'no_warnings': True, 'outtmpl': 'tt_probe_video.%(ext)s',
                'format': 'worst[ext=mp4]/worst', 'socket_timeout': 20, 'retries': 2}
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(first_video, download=True)
        res['dl'] = {'ok': True, 'title': (info.get('title') or '')[:120],
                     'files': [f for f in os.listdir('.') if f.startswith('tt_probe_video')]}
    except Exception as e:
        res['dl'] = {'err': type(e).__name__ + ' ' + str(e)[:250]}

json.dump(res, open('tt_probe_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('TT_PROBE_RESULT', json.dumps(res, ensure_ascii=False)[:8000], flush=True)
