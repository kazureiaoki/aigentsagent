"""Does the car touch the frame? Rejects photos with a cut bumper or roof.

usage: python border.py TAG INDEX   (one index per process: rembg leaks memory)
"""
import sys, json, numpy as np
from PIL import Image
from rembg import new_session, remove
sess=new_session('birefnet-general')
tag=sys.argv[1]; idx=[int(x) for x in sys.argv[2:]]
for i in idx:
    im=Image.open('wm/%s/t%03d.jpg'%(tag,i)).convert('RGB')
    m=np.asarray(remove(im,session=sess,only_mask=True,post_process_mask=False)).astype(float)/255
    H,W=m.shape; ys,xs=np.where(m>0.5)
    if len(xs)==0: print(i,'empty'); continue
    # main object bbox
    l,r,t,b=xs.min(),xs.max(),ys.min(),ys.max()
    # which side is the front: compare mass in left/right thirds of the lower half
    touch=[s for s,v in (('L',m[:,0:2].max()>0.5),('R',m[:,-2:].max()>0.5),('B',m[-2:,:].max()>0.5),('T',m[:2,:].max()>0.5)) if v]
    print(i,'bbox',l,r,t,b,'of',W,H,'touch',''.join(touch) or '-',flush=True)
