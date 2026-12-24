import json, re, urllib.request, urllib.parse, itertools

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
out = {}

def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'})
    return urllib.request.urlopen(req, timeout=timeout).read()

queries = [
    'site:instagram.com "vietnamese couple"',
    '"vietnamese couple" instagram ordinary',
    'cặp đôi việt nam instagram',
    '"vietnamese couple" youtube',
]
for q in queries:
    key = 'bing_' + q
    try:
        html = fetch('https://www.bing.com/images/search?q=' + urllib.parse.quote(q) + '&first=1', 25).decode('utf-8', 'ignore')
        items = re.findall(r'm="(\{[^"]+\})"', html)
        parsed = []
        for s in items:
            try:
                d = json.loads(s.replace('&quot;', '"'))
                if d.get('murl'):
                    parsed.append({'murl': d['murl'], 'turl': d.get('turl'), 'purl': d.get('purl'), 't': d.get('t', '')[:120]})
            except Exception:
                pass
        out[key] = parsed[:25]
    except Exception as e:
        out[key + '_err'] = type(e).__name__ + ':' + str(e)[:120]

try:
    import instaloader
    L = instaloader.Instaloader(download_pictures=False, download_videos=False,
                                download_comments=False, save_metadata=False, quiet=True)
    for tag in ['vietnamesecouple', 'capdoivietnam', 'vietnamcouple']:
        try:
            posts = []
            for p in itertools.islice(L.get_hashtag_posts(tag), 30):
                posts.append({
                    'shortcode': p.shortcode, 'likes': p.likes, 'author': p.owner.username,
                    'caption': (p.caption or '')[:300], 'date': str(p.date),
                    'is_video': p.is_video, 'url': 'https://www.instagram.com/p/' + p.shortcode + '/'
                })
            out['ig_' + tag] = posts
        except Exception as e:
            out['ig_' + tag + '_err'] = type(e).__name__ + ':' + str(e)[:150]
except Exception as e:
    out['ig_install_err'] = type(e).__name__ + ':' + str(e)[:150]

try:
    import yt_dlp
    for q in ['vietnamese couple', 'cặp đôi việt nam']:
        try:
            with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'no_warnings': True, 'playlistend': 12}) as ydl:
                info = ydl.extract_info('ytsearch12:' + q, download=False)
                out['yt_' + q] = [
                    {'id': e.get('id'), 'title': (e.get('title') or '')[:120],
                     'channel': e.get('channel'), 'url': e.get('url')}
                    for e in (info.get('entries') or []) if e
                ]
        except Exception as e:
            out['yt_' + q + '_err'] = type(e).__name__ + ':' + str(e)[:150]
except Exception as e:
    out['yt_install_err'] = type(e).__name__ + ':' + str(e)[:150]

with open('probe_out.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('PROBE DONE', {k: (len(v) if isinstance(v, list) else v) for k, v in out.items()}, flush=True)
