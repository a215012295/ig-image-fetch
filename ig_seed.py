import json, urllib.request, re, time, os

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
SEEDS = ['CdgWteavwRi', 'Dcik-X8TCNY', 'B2bo9CcF3OF', 'BuTzhJAgbCG', 'BN2J_CHhJh1']
out = {}
for sc in SEEDS:
    u = 'https://r.jina.ai/https://www.instagram.com/p/%s/' % sc
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=45)
        b = r.read().decode('utf-8', 'ignore')
        scs = sorted(set(re.findall(r'/p/([A-Za-z0-9_-]{11})', b)))
        imgs = sorted(set(re.findall(r'https://scontent-[^)\s"\\]+?\.jpg[^)\s"\\]*', b)))
        out[sc] = {'len': len(b), 'title': b[:220].replace('\n', ' | '),
                   'imgs': len(imgs), 'related': [x for x in scs if x != sc][:20],
                   'first_img': imgs[0][:180] if imgs else ''}
        open('jina_%s.txt' % sc, 'w', encoding='utf-8').write(b)
    except Exception as e:
        out[sc] = {'err': str(e)[:120]}
    print(sc, out[sc].get('len'), out[sc].get('imgs'), out[sc].get('err', ''), flush=True)
    time.sleep(1)
json.dump(out, open('ig_seed_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
