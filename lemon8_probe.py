import json, os, urllib.request, urllib.error

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'application/json, text/plain, */*',
       'Accept-Language': 'en-US,en;q=0.9', 'cookie': 'tt_webid=7722813746989483527'}

urls = [
    'https://www.lemon8-app.com/search?keyword=selfie&region=us',
    'https://www.lemon8-app.com/search?keyword=selfie&_data=routes%2Fsearch&_version=1',
    'https://www.lemon8-app.com/search?keyword=selfie&_data=routes%2Fsearch._index&_version=1',
    'https://www.lemon8-app.com/search?keyword=selfie&_data=routes%2Fsearch%24keyword&_version=1',
    'https://www.lemon8-app.com/@ellyzabeh/7282255762309546497?region=us',
    'https://www.lemon8-app.com/@ellyzabeh/7282255762309546497?region=us&_data=routes%2F%40%24user_link_name.%24item_id&_version=1',
    'https://www.lemon8-app.com/feed/beauty?method=stream-loadmore&_data=routes%2Ffeed.%24category_name&region=us&_version=1',
    'https://www.lemon8-app.com/feed/selfie?_data=routes%2Ffeed.%24category_name&region=us&_version=1',
]

out = {}
for u in urls:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=20)
        b = r.read()
        out[u] = {'status': r.status, 'len': len(b), 'head': b[:400].decode('utf-8', 'replace')}
    except urllib.error.HTTPError as e:
        out[u] = {'status': e.code, 'len': 0, 'head': e.read()[:200].decode('utf-8', 'replace')}
    except Exception as e:
        out[u] = {'status': 'ERR', 'len': 0, 'head': repr(e)[:200]}

os.makedirs('out', exist_ok=True)
with open('out/lemon8_probe.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(json.dumps({k.split('lemon8-app.com')[1][:90]: (v['status'], v['len'], v['head'][:70]) for k, v in out.items()}, ensure_ascii=False, indent=1))
