"""Background mask with rembg birefnet-general: pl/NAME.jpg -> cut/NAME.png (RGBA).

Run ONE name per process (the model leaks memory; several in a row get OOM-killed).
The mask is computed on a 1600 px copy and scaled back; the pixels stay the photo's own.
"""
import sys, os, gc
from PIL import Image
from rembg import new_session, remove
sess = new_session('birefnet-general')
os.makedirs('cut', exist_ok=True)
for n in sys.argv[1:]:
    im = Image.open(f'pl/{n}.jpg').convert('RGB')
    small = im.resize((1600, round(1600 * im.height / im.width)), Image.LANCZOS) if im.width > 1600 else im
    mask = remove(small, session=sess, only_mask=True, post_process_mask=False).resize(im.size, Image.LANCZOS)
    im.putalpha(mask); im.save(f'cut/{n}.png'); print(n, flush=True); gc.collect()
