# -*- coding: utf-8 -*-
import re, json, time
from playwright.sync_api import sync_playwright

out = {}
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=[
        '--disable-blink-features=AutomationControlled',
        '--no-sandbox', '--disable-dev-shm-usage',
    ])
    ctx = browser.new_context(
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        viewport={'width': 1280, 'height': 900}, locale='en-US',
    )
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    page = ctx.new_page()
    for name, q in [('en', 'chinese no makeup selfie'), ('zh', '素颜 自拍')]:
        u = 'https://www.tiktok.com/search?q=' + __import__('urllib.parse', fromlist=['quote']).quote(q)
        try:
            page.goto(u, wait_until='domcontentloaded', timeout=45000)
            page.wait_for_timeout(9000)
            s = page.content()
            hs = list(dict.fromkeys(re.findall(r'@([A-Za-z0-9._]{2,32})/video/(\d{15,22})', s)))
            vids = list(dict.fromkeys(re.findall(r'/video/(\d{15,22})', s)))
            uniq = list(dict.fromkeys(re.findall(r'"uniqueId"\s*:\s*"([^"]+)"', s)))
            out[name] = {'len': len(s), 'url': page.url, 'title': page.title(),
                         'pairs': hs[:20], 'vids': len(vids), 'uniqueId': uniq[:20],
                         'captcha': ('captcha' in s.lower() or 'verify' in s.lower()[:5000])}
            open('u12_%s.html' % name, 'w', encoding='utf-8').write(s)
            page.screenshot(path='u12_%s.png' % name, full_page=False)
        except Exception as e:
            out[name] = 'ERR ' + type(e).__name__ + ' ' + str(e)[:200]
    browser.close()

print('TT_PROBE12', json.dumps(out, ensure_ascii=False)[:12000], flush=True)
