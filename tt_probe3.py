import os, re, json, subprocess
for fn in ['tt_probe_tag.html', 'tt_probe_discover.html', 'tt_probe_search_page.html']:
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', s, re.S)
    d = json.loads(m.group(1))
    seo = d['__DEFAULT_SCOPE__'].get('seo.abtest', {})
    print('SEO', fn, json.dumps(seo, ensure_ascii=False)[:2500], flush=True)
    # look for video id patterns in raw html
    ids = re.findall(r'/video/(\d{15,22})', s)
    print('VIDEO_IDS', fn, len(ids), ids[:10], flush=True)

f = 'tt_probe_v.mp4'
print('MP4', os.path.exists(f), os.path.getsize(f) if os.path.exists(f) else 0, flush=True)
r = subprocess.run(['ffmpeg', '-y', '-ss', '1', '-i', f, '-frames:v', '1', '-q:v', '2', 'tt_probe_f1.jpg'],
                   capture_output=True, text=True)
print('FFMPEG', r.returncode, r.stderr[-1200:], 'frame', os.path.exists('tt_probe_f1.jpg'), flush=True)
