import json, re, urllib.parse, urllib.request

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'}

u = 'https://www.lemon8-app.com/discover/chinese%20selfie?region=sg'
html = urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=25).read().decode('utf-8', 'replace')
print('HTML len', len(html))
for tok in ['groupId', 'imageList', '__deferred_promise', 'tiktokcdn', 'lemon8cdn', '/@', '$DiscoverData']:
    print('TOK', tok, html.count(tok))
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
print('SCRIPTS', len(scripts))
for i, s in enumerate(scripts):
    if len(s) > 500:
        print('  SCRIPT', i, 'len', len(s), 'head', repr(s[:150]))
i = html.find('groupId')
print('GROUPID CTX', repr(html[max(0, i-200):i+600]))
m = re.search(r'<script type="application/json" data-ttark="__remixContext">(.*?)</script>', html, re.S)
raw = urllib.parse.unquote(m.group(1))
print('CONTEXT len', len(raw), 'groupId', raw.count('groupId'), 'imageList', raw.count('imageList'))
d = json.loads(raw)
ld = d['state']['loaderData']['routes/discover.$keyword']
print('LD', {k: (type(v).__name__, len(v) if hasattr(v, '__len__') else '') for k, v in ld.items()})
gpt = ld.get('$DiscoverGPTContent+chinese%20selfie')
print('GPT', str(gpt)[:1000])
# deferred promise in full context?
print('DEFERRED', raw.count('__deferred_promise'))
for mm in re.finditer(r'__deferred_promise:([^"\\]+)', raw):
    print('  PROMISE', mm.group(1)[:100])
