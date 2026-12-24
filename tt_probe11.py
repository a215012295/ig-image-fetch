# -*- coding: utf-8 -*-
import re, json, urllib.request, urllib.parse, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
out = {}


def get(name, u, timeout=20):
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'}), timeout=timeout).read().decode('utf-8', 'replace')
        us = list(dict.fromkeys(re.findall(r'urlebird\.com/user/([A-Za-z0-9._-]+)/', b)))
        vs = list(dict.fromkeys(re.findall(r'urlebird\.com/video/[^"]*?(\d{15,22})/', b)))
        tags = list(dict.fromkeys(re.findall(r'urlebird\.com/hashtag/([^/]+)/', b)))
        out[name] = {'len': len(b), 'users': len(us), 'videos': len(vs), 'sample_users': us[:12],
                     'tags': tags[:12], 'title': (re.search(r'<title[^>]*>(.*?)</title>', b, re.S) or [None, ''])[1][:100]}
        open('u11_' + name + '.html', 'w', encoding='utf-8').write(b)
        return b
    except urllib.error.HTTPError as e:
        out[name] = 'HTTP %s' % e.code
    except Exception as e:
        out[name] = 'ERR ' + type(e).__name__ + ' ' + str(e)[:120]
    return ''


for name, u in [
    ('tw', 'https://urlebird.com/tw/'),
    ('tag_nomakeup', 'https://urlebird.com/hashtag/nomakeup/'),
    ('tag_selfie', 'https://urlebird.com/hashtag/selfie/'),
    ('tag_chinese', 'https://urlebird.com/hashtag/chinese/'),
    ('tag_nofilter', 'https://urlebird.com/hashtag/nofilter/'),
    ('tag_asian', 'https://urlebird.com/hashtag/asian/'),
    ('tag_sugao', 'https://urlebird.com/hashtag/%E7%B4%A0%E9%A1%8F/'),
    ('hashtags_pop', 'https://urlebird.com/hashtags/popular/'),
    ('search_q', 'https://urlebird.com/search/?q=chinese+selfie'),
    ('search_hash', 'https://urlebird.com/search/?q=%23nomakeup'),
]:
    get(name, u)

print('TT_PROBE11', json.dumps(out, ensure_ascii=False)[:12000], flush=True)
