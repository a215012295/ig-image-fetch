import os, re, json, urllib.request, urllib.parse, subprocess
import yt_dlp

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
GB = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
out = {}

# 1) ffmpeg via imageio-ffmpeg
try:
    import imageio_ffmpeg
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    r = subprocess.run([exe, '-y', '-ss', '1', '-i', 'tt_probe_v.mp4', '-frames:v', '1', '-q:v', '2', 'tt_probe_f1.jpg'],
                       capture_output=True, text=True)
    out['ffmpeg'] = {'exe': exe, 'rc': r.returncode, 'err': r.stderr[-600:],
                     'frame': os.path.exists('tt_probe_f1.jpg') and os.path.getsize('tt_probe_f1.jpg')}
except Exception as e:
    out['ffmpeg'] = 'ERR ' + str(e)[:300]

# 2) Googlebot SEO pages
for name, u in [('disc_gb', 'https://www.tiktok.com/discover/young-chinese-girl-selfie'),
                ('tag_gb', 'https://www.tiktok.com/tag/chinesegirl')]:
    try:
        req = urllib.request.Request(u, headers={'User-Agent': GB, 'Accept-Language': 'en-US,en;q=0.9'})
        b = urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'replace')
        out[name] = {'len': len(b), 'vids': len(set(re.findall(r'/video/(\d{15,22})', b))),
                     'imgs': b.count('tiktokcdn'), 'alt': b.count('TikTok video from')}
        open('tt_probe_%s.html' % name, 'w', encoding='utf-8').write(b)
    except Exception as e:
        out[name] = 'ERR ' + str(e)[:200]

# 3) public search endpoints
for name, u in [
    ('search_general', 'https://www.tiktok.com/api/search/general/full/?keyword=chinese%20selfie&offset=0&period=0&sort_type=0'),
    ('search_item', 'https://www.tiktok.com/api/search/item/full/?keyword=chinese%20selfie&offset=0&period=0&sort_type=0'),
    ('keyword_item', 'https://www.tiktok.com/api/keyword/search/item/?keyword=chinese%20selfie&offset=0'),
]:
    try:
        req = urllib.request.Request(u, headers={'User-Agent': UA, 'Referer': 'https://www.tiktok.com/search?q=chinese%20selfie',
                                                 'Accept': 'application/json'})
        b = urllib.request.urlopen(req, timeout=15).read().decode('utf-8', 'replace')
        out[name] = {'len': len(b), 'head': b[:250]}
    except Exception as e:
        out[name] = 'ERR ' + type(e).__name__ + ' ' + str(e)[:150]

# 4) yt-dlp user feed capacity
try:
    with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True,
                           'playlistend': 30, 'socket_timeout': 15, 'retries': 1}) as ydl:
        info = ydl.extract_info('https://www.tiktok.com/@sherryxiiruii', download=False)
    ents = [e for e in (info.get('entries') or []) if e]
    out['user_feed'] = {'n': len(ents), 'keys': list(ents[0].keys())[:25] if ents else [],
                        'sample': [{k: e.get(k) for k in ('id', 'title', 'url', 'duration', 'view_count', 'like_count')}
                                   for e in ents[:3]]}
except Exception as e:
    out['user_feed'] = 'ERR ' + type(e).__name__ + ' ' + str(e)[:250]

print('TT_PROBE4', json.dumps(out, ensure_ascii=False)[:9000], flush=True)
