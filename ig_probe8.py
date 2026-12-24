import json, urllib.request, http.cookiejar, uuid, time

UA = 'Instagram 219.0.0.12.117 Android (28/9; 440dpi; 1080x2170; samsung; SM-G973F; beyond1; exynos9820; en_US; 346380489)'
CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
HDR = {'User-Agent': UA, 'X-IG-App-ID': '936619743392459', 'Accept': '*/*',
       'X-IG-Device-ID': str(uuid.uuid4()), 'X-IG-Android-ID': 'android-' + uuid.uuid4().hex[:16]}

def get(u, hdr=None):
    h = dict(HDR)
    if hdr:
        h.update(hdr)
    return OP.open(urllib.request.Request(u, headers=h), timeout=25).read().decode('utf-8', 'ignore')

out = {}
try:
    get('https://i.instagram.com/api/v1/accounts/get_current_user/')
    out['cookies'] = [c.name for c in CJ]
except Exception as e:
    out['init_err'] = str(e)[:100]

csrf = next((c.value for c in CJ if c.name == 'csrftoken'), '')
H = {'X-CSRFToken': csrf, 'X-Blob-Version': '1767406454'}
tests = [
    ('info', 'https://i.instagram.com/api/v1/media/shortcode/C9FNVx2yomi/info/'),
    ('tag', 'https://i.instagram.com/api/v1/tags/coupleselfie/media/?rank_token=%s&limit=20' % uuid.uuid4()),
    ('tag_kor', 'https://i.instagram.com/api/v1/tags/koreancouple/media/?rank_token=%s&limit=20' % uuid.uuid4()),
    ('topsearch', 'https://i.instagram.com/api/v1/web/search/topsearch/?query=couple%20selfie'),
    ('profile', 'https://i.instagram.com/api/v1/users/web_profile_info/?username=i.o.t_daily_'),
]
for name, u in tests:
    try:
        b = get(u, H)
        d = json.loads(b)
        rec = {'keys': list(d.keys())[:10], 'status': d.get('status'), 'len': len(b)}
        if name == 'info' and d.get('items'):
            it = d['items'][0]
            rec['carousel'] = len(it.get('carousel_media') or [])
            rec['cands'] = [(c.get('width'), c.get('height')) for c in ((it.get('image_versions2') or {}).get('candidates') or [])[:5]]
        if name.startswith('tag') and d.get('items'):
            rec['n'] = len(d['items'])
            rec['sample'] = [(x.get('code'), (x.get('caption') or {}).get('text', '')[:60]) for x in d['items'][:5]]
        if name == 'topsearch':
            rec['users'] = len(d.get('users') or [])
            rec['sample'] = [x.get('user', {}).get('username') for x in (d.get('users') or [])[:8]]
        out[name] = rec
    except Exception as e:
        out[name] = {'err': str(e)[:120]}
    time.sleep(0.8)
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('ig_probe8_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
