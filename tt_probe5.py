# -*- coding: utf-8 -*-
import os, re, json, urllib.request, urllib.parse, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
out = {}


def get(name, u, headers=None, timeout=20):
    h = {'User-Agent': UA}
    if headers:
        h.update(headers)
    try:
        req = urllib.request.Request(u, headers=h)
        b = urllib.request.urlopen(req, timeout=timeout).read().decode('utf-8', 'replace')
        out[name] = {'len': len(b), 'head': b[:400]}
        return b
    except urllib.error.HTTPError as e:
        out[name] = 'HTTP %s %s' % (e.code, e.read()[:150].decode('utf-8', 'replace'))
    except Exception as e:
        out[name] = 'ERR ' + type(e).__name__ + ' ' + str(e)[:150]
    return ''


# 1) tikwm public search API
for kw in ['chinese no makeup selfie', '素颜 自拍', 'asian bare face selfie']:
    q = urllib.parse.quote(kw)
    b = get('tikwm_' + kw, 'https://tikwm.com/api/feed/search?keywords=' + q + '&count=20&cursor=0&HD=0',
            {'Accept': 'application/json', 'Referer': 'https://tikwm.com/'})
    if b and b.startswith('{'):
        try:
            d = json.loads(b)
            out['tikwm_' + kw] = {'code': d.get('code'), 'msg': d.get('msg'),
                                  'n': len(d.get('data', {}).get('videos', [])),
                                  'sample': [{k: v.get(k) for k in ('id', 'title', 'author', 'play_count')}
                                             for v in d.get('data', {}).get('videos', [])[:3]]}
        except Exception as e:
            pass

# 2) tikwm user posts
b = get('tikwm_user', 'https://tikwm.com/api/user/posts?uniqueId=sherryxiiruii&count=10&cursor=0',
        {'Accept': 'application/json', 'Referer': 'https://tikwm.com/'})

# 3) Bing search for tiktok handles
b = get('bing', 'https://www.bing.com/search?q=' + urllib.parse.quote('site:tiktok.com/@ 素颜 自拍') +
        '&count=50', {'Accept-Language': 'zh-CN,zh;q=0.9'})
if b:
    handles = re.findall(r'tiktok\.com/@([A-Za-z0-9._]{2,32})', b)
    out['bing_handles'] = list(dict.fromkeys(handles))[:50]

# 4) tokfluence pagination / other endpoints
for name, u in [
    ('tokf_1000', 'https://tokfluence.com/top?limit=1000&country=tw'),
    ('tokf_off', 'https://tokfluence.com/top?limit=100&country=tw&offset=100'),
    ('tokf_search', 'https://tokfluence.com/search?q=selfie'),
]:
    b = get(name, u)
    if b:
        hs = re.findall(r'@([A-Za-z0-9._]{2,32})', b)
        out[name + '_handles'] = list(dict.fromkeys(hs))[:30]
        out[name + '_title'] = (re.search(r'<title>(.*?)</title>', b) or [None, ''])[1]

# 5) tiktok user detail API (follower count)
b = get('user_detail', 'https://www.tiktok.com/api/user/detail/?uniqueId=sherryxiiruii',
        {'Referer': 'https://www.tiktok.com/@sherryxiiruii'})

# 6) TikTok embed for a known video
b = get('embed', 'https://www.tiktok.com/embed/v2/7722163090938301710')

print('TT_PROBE5', json.dumps(out, ensure_ascii=False)[:12000], flush=True)
