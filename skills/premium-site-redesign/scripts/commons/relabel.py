"""Big yellow index labels on the thumbs of wm/TAG (read these, not the small ones).

usage: python relabel.py TAG [index ...]  -> wm/TAG/lab.jpg
"""
import json, sys, glob
from PIL import Image, ImageDraw, ImageFont
tag=sys.argv[1]; only=[int(x) for x in sys.argv[2:]] if len(sys.argv)>2 else None
files=json.load(open('wm/%s/files.json'%tag)); idx=only or range(len(files))
idx=list(idx); cols=6; W,H=330,230
s=Image.new('RGB',(cols*W,((len(idx)+cols-1)//cols)*H),'white'); d=ImageDraw.Draw(s)
try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
except Exception: f=None
for n,i in enumerate(idx):
    try: im=Image.open('wm/%s/t%03d.jpg'%(tag,i)).convert('RGB')
    except Exception: continue
    im.thumbnail((W-6,H-6)); x,y=(n%cols)*W,(n//cols)*H; s.paste(im,(x,y))
    d.rectangle([x,y,x+70,y+40],fill='yellow'); d.text((x+4,y+2),str(i),fill='black',font=f)
s.save('wm/%s/lab.jpg'%tag,quality=80)
