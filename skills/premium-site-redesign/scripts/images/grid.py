"""Whole photos with a 100 px grid in source coordinates, two per row.

usage: python grid.py out.png NAME [NAME ...]   (reads src/NAME.jpg)
"""
import sys
from PIL import Image, ImageDraw, ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
names=sys.argv[2:]; tiles=[]
for n in names:
    im=Image.open('src/%s.jpg'%n).convert('RGB'); W,H=im.size; s=640/W
    im=im.resize((640,round(H*s))); d=ImageDraw.Draw(im)
    for x in range(0,W,100):
        d.line([x*s,0,x*s,im.height],fill=(255,0,0),width=1); d.text((x*s+2,im.height-16),str(x),fill='yellow',font=f)
    for y in range(0,H,100):
        d.line([0,y*s,640,y*s],fill=(0,120,255),width=1); d.text((2,y*s+2),str(y),fill='cyan',font=f)
    d.text((300,4),n,fill='white',font=f); tiles.append(im)
h=max(t.height for t in tiles); s=Image.new('RGB',(1280+10,((len(tiles)+1)//2)*(h+10)),'black')
for i,t in enumerate(tiles): s.paste(t,((i%2)*650,(i//2)*(h+10)))
s.save(sys.argv[1])
