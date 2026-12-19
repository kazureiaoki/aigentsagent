"""Build the hero video: slow push-in on a dark studio frame that ends exactly
on the first row image, so the template's dissolve into it is seamless.

usage: python hero.py BIG_DARK_FRAME(3840x2160) OUT_DIR
"""
import sys, subprocess
import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
big = Image.open(src).convert('RGB')
W, H, FPS, SEC = 1920, 1080, 30, 8
N = FPS * SEC
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                       '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p',
                       '-movflags', '+faststart', f'{out}/hero.mp4'], stdin=subprocess.PIPE)
for i in range(N):
    t = i / (N - 1)
    e = 1 - (1 - t) ** 3                     # ease-out
    z = 1.07 - 0.07 * e                      # zoom 1.07 -> 1.00
    cw, chh = big.width / z, big.height / z
    cx, cy = big.width / 2, big.height * (0.47 + 0.03 * e)   # drift up to centre
    cy = min(max(cy, chh / 2), big.height - chh / 2)
    box = (max(0, cx - cw / 2), max(0, cy - chh / 2), min(big.width, cx + cw / 2), min(big.height, cy + chh / 2))
    fr = big.resize((W, H), Image.LANCZOS, box=box)
    if i == 0:
        fr.save(f'{out}/hero-poster.webp', quality=88, method=6)
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
