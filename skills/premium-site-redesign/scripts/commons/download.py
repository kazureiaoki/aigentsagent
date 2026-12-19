"""Download the chosen photos as standard Commons thumbs (1920 or 1280 px wide).

Originals often answer 429; thumbs of standard widths do not. Reads picks_info.json
({name: {url, w, ...}}), writes src/NAME.jpg.
"""
import json,time,re,os,wmhtml as w
I=json.load(open('picks_info.json'))
for k,v in I.items():
    if os.path.exists('src/%s.jpg'%k): continue
    u=v['url']; m=re.match(r'https://upload.wikimedia.org/wikipedia/commons/(.)/(..)/(.+)$',u)
    size=1920 if v['w']>1920 else 1280 if v['w']>1280 else None
    url=u if size is None else 'https://upload.wikimedia.org/wikipedia/commons/thumb/%s/%s/%s/%dpx-%s'%(m.group(1),m.group(2),m.group(3),size,m.group(3))
    for t in range(4):
        ok=w.fetch(url,'src/%s.jpg'%k)
        if ok: break
        time.sleep(40)
    print(k,size,ok,flush=True); time.sleep(5)
