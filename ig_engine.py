# -*- coding: utf-8 -*-
"""IG 链接发现 + 图片下载引擎。

基于 GitHub 开源项目 2scraper/instagram-scraper 的 page_parser.py，
配合 GitHub Actions 云端出口，实现免登录的：
  1) 帖子链接发现（单帖页 -> 主帖元数据 + 同作者时间线帖子链接 + 封面图）
  2) 按现成图片直链批量下载
"""
import os, re, json, gzip, time, html as htmlmod
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import page_parser as pp

UA_GB = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
UA_WEB = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'


def get_text(url, ua=UA_GB, timeout=40):
    req = urllib.request.Request(url, headers={
        'User-Agent': ua,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read()
        if r.headers.get('Content-Encoding') == 'gzip':
            b = gzip.decompress(b)
        return r.status, b.decode('utf-8', 'replace')


def norm_sc(s):
    s = (s or '').strip().rstrip('/')
    if 'instagram.com' in s:
        kind, key = pp.classify_url(s)
        return key if kind == 'post' else None
    return s if re.fullmatch(r'[A-Za-z0-9_-]{5,64}', s) else None


def discover(task):
    seeds = task.get('seeds', [])
    save_html = task.get('save_html', True)
    out = {'mode': 'discover', 'posts': {}, 'errors': {}}
    if save_html:
        os.makedirs('engine_pages', exist_ok=True)
    for raw in seeds:
        sc = norm_sc(raw)
        if not sc:
            out['errors'][str(raw)] = 'invalid shortcode'
            continue
        url = 'https://www.instagram.com/p/%s/?hl=en' % sc
        try:
            st, h = get_text(url)
            if save_html:
                with open('engine_pages/%s.html' % sc, 'w', encoding='utf-8') as f:
                    f.write(h)
            route = pp.page_route(h)
            res = pp.safe_parse_page(h, url=url)
            rec = {'status': st, 'route': route, 'source': res.source_used,
                   'gated': res.gated, 'url': url}
            if res.products:
                p = res.products[0]
                rec.update({
                    'shortcode': sc, 'username': p.username, 'like_count': p.like_count,
                    'comment_count': p.comment_count, 'caption': p.caption,
                    'alt_text': p.alt_text,
                    'media_urls': json.loads(p.media_urls_json or '[]'),
                    'posted_at': p.posted_at,
                    'hashtags': json.loads(p.hashtags_json or '[]'),
                    'media_count': p.media_count,
                })
            # 同作者时间线帖子链接（含封面）
            links = re.findall(
                r'href="/([A-Za-z0-9._]+)/p/([A-Za-z0-9_-]{11})/\?hl=en"[^>]*>.*?<img alt="([^"]*)"',
                h, re.S)
            tl = []
            seen = set()
            for u, code, alt in links:
                if code in seen:
                    continue
                seen.add(code)
                tl.append({'username': u, 'shortcode': code,
                           'url': 'https://www.instagram.com/p/%s/' % code,
                           'alt': htmlmod.unescape(alt)})
            rec['timeline'] = tl
            out['posts'][sc] = rec
            print('OK', sc, rec.get('username'), 'media', len(rec.get('media_urls', [])),
                  'timeline', len(tl), flush=True)
        except Exception as e:
            out['errors'][sc] = str(e)[:200]
            print('ERR', sc, str(e)[:160], flush=True)
        time.sleep(1.5)
    return out


def download(task):
    items = task.get('items', [])
    out = {'mode': 'download', 'ok': 0, 'fail': 0, 'errors': {}}
    def one(it):
        p = it['path']
        if '.mp4' in it['url']:
            return (p, 'skip')
        if os.path.exists(p) and os.path.getsize(p) > 5000:
            return (p, 'skip')
        os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
        last = ''
        for _ in range(3):
            try:
                req = urllib.request.Request(it['url'], headers={
                    'User-Agent': UA_WEB, 'Referer': 'https://www.instagram.com/'})
                b = urllib.request.urlopen(req, timeout=45).read()
                is_jpg = b[:2] == b'\xff\xd8'
                is_png = b[:8] == b'\x89PNG\r\n\x1a\n'
                is_webp = b[:4] == b'RIFF' and b[8:12] == b'WEBP'
                if not (is_jpg or is_png or is_webp):
                    raise ValueError('not image')
                if is_webp and not p.lower().endswith('.webp'):
                    p = os.path.splitext(p)[0] + '.webp'
                with open(p, 'wb') as f:
                    f.write(b)
                return (p, 'ok')
            except Exception as e:
                last = '%s:%s' % (type(e).__name__, str(e)[:80])
                time.sleep(1)
        return (p, 'FAIL:' + last)
    with ThreadPoolExecutor(max_workers=6) as ex:
        for f in as_completed([ex.submit(one, it) for it in items]):
            p, st = f.result()
            if st.startswith('FAIL'):
                out['fail'] += 1
                out['errors'][p] = st
                print('FAIL', p, st, flush=True)
            else:
                out['ok'] += 1
    print('DONE ok=%d fail=%d' % (out['ok'], out['fail']), flush=True)
    return out


if __name__ == '__main__':
    task = json.load(open('ig_task.json', encoding='utf-8'))
    mode = task.get('mode', 'discover')
    res = discover(task) if mode == 'discover' else download(task)
    with open('ig_engine_out.json', 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print('RESULT_SAVED', flush=True)
