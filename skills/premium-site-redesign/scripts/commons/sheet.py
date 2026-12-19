"""Contact sheet of every photo in one or more Wikimedia Commons categories.

usage: python sheet.py TAG 'Category name' ['Another category' ...]
writes wm/TAG/files.json, wm/TAG/tNNN.jpg thumbs and wm/TAG/sheet.jpg
"""
import wmhtml as w, sys, os, json, re, time
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
D=os.environ.get('WM_DIR','wm')+'/'
tag=sys.argv[1]; cats=sys.argv[2:]
os.makedirs(D+tag,exist_ok=True)
files=[]
for c in cats:
    s,f=w.cat(c); files+=f; time.sleep(1)
seen=set(); files=[x for x in files if not (x[0] in seen or seen.add(x[0]))]
files=[x for x in files if re.search(r'\.(jpe?g|png)$',x[0],re.I) and not re.search(r'interior|innen|engine|motor|dashboard|cockpit|heck|rear|back|seats|badge|logo',x[0],re.I)]
def th(i):
    f,src=files[i]
    src=re.sub(r'/(\d+)px-','/330px-',src)
    out=D+tag+'/t%03d.jpg'%i
    if not os.path.exists(out): w.fetch(src,out)
    return out
with ThreadPoolExecutor(3) as ex: outs=list(ex.map(th,range(len(files))))
json.dump(files,open(D+tag+'/files.json','w'),ensure_ascii=False,indent=0)
cols=8; W,H=330,250
s=Image.new('RGB',(cols*W,((len(files)+cols-1)//cols)*(H+16)),'white'); d=ImageDraw.Draw(s)
for i,o in enumerate(outs):
    try: im=Image.open(o).convert('RGB')
    except Exception: continue
    im.thumbnail((W-4,H)); x,y=(i%cols)*W,(i//cols)*(H+16)
    s.paste(im,(x,y)); d.rectangle([x,y+H,x+60,y+H+15],fill='black'); d.text((x+3,y+H+2),str(i),fill='white')
s.save(D+tag+'/sheet.jpg',quality=80); print(tag,len(files),s.size)
