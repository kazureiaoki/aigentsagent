"""Zoomed crop with a 20 px grid labelled in SOURCE pixel coordinates.

usage: python zoom.py out.png NAME:x0:y0:x1:y1 [...]   (reads src/NAME.jpg)
The crop is scaled to 600 px wide: source = x0 + px * (x1-x0)/600.
"""
import sys
from PIL import Image, ImageDraw, ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
out=sys.argv[1]; tiles=[]
for spec in sys.argv[2:]:
    n,x0,y0,x1,y1=spec.split(':'); x0,y0,x1,y1=map(int,(x0,y0,x1,y1))
    im=Image.open('src/%s.jpg'%n).convert('RGB').crop((x0,y0,x1,y1)); s=600/(x1-x0)
    im=im.resize((600,round((y1-y0)*s))); d=ImageDraw.Draw(im)
    for x in range((x0//20+1)*20,x1,20):
        c=(255,0,0) if x%100==0 else (255,170,170); d.line([(x-x0)*s,0,(x-x0)*s,im.height],fill=c)
        if x%100==0: d.text(((x-x0)*s+2,2),str(x),fill='yellow',font=f)
    for y in range((y0//20+1)*20,y1,20):
        c=(0,0,255) if y%100==0 else (170,170,255); d.line([0,(y-y0)*s,600,(y-y0)*s],fill=c)
        if y%100==0: d.text((2,(y-y0)*s+2),str(y),fill='cyan',font=f)
    tiles.append(im)
h=max(t.height for t in tiles); S=Image.new('RGB',(610*len(tiles),h),'black')
for i,t in enumerate(tiles): S.paste(t,(i*610,0))
S.save(out)
