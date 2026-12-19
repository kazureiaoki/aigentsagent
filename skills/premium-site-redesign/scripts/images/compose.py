"""Place a cutout car on a studio background.

usage: python compose.py CUT_DIR OUT_DIR light|dark W H [names...]
env: CAR_W CAR_H (max share of the frame, default 0.80 / 0.72), CAR_BOTTOM (0.86), CAR_CX (0.5)
Oricosta settings: catalogue light 1800x1200 defaults; home row dark 1920x1080 with
CAR_W=0.46 CAR_H=0.46 CAR_BOTTOM=0.64 CAR_CX=0.54; hero source dark 2880x1620, same env.
"""
import sys, os, glob
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

CUT, OUT, TONE = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = int(sys.argv[4]), int(sys.argv[5])
names = sys.argv[6:] or [os.path.splitext(os.path.basename(f))[0] for f in sorted(glob.glob(f'{CUT}/*.png'))]
os.makedirs(OUT, exist_ok=True)


def background(w, h, tone):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    horizon = 0.70 * h
    if tone == 'light':
        wall_top, wall_bot, floor_far, floor_near = 238, 247, 236, 226
    else:
        wall_top, wall_bot, floor_far, floor_near = 6, 22, 18, 4
    wall = wall_top + (wall_bot - wall_top) * (y / horizon)
    floor = floor_far + (floor_near - floor_far) * ((y - horizon) / (h - horizon))
    base = np.where(y < horizon, wall, floor)
    # soft blend at the horizon
    t = np.clip((y - horizon + 0.06 * h) / (0.12 * h), 0, 1)
    base = wall * (1 - t) + floor * t
    # gentle spotlight behind the car
    r = np.sqrt(((x - w / 2) / (0.55 * w)) ** 2 + ((y - 0.55 * h) / (0.55 * h)) ** 2)
    spot = np.clip(1 - r, 0, 1) ** 1.6
    base = base + (10 if tone == 'light' else 34) * spot
    base = np.clip(base, 0, 255)
    rgb = np.stack([base, base, base * (1.004 if tone == 'light' else 1.03)], -1)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


def place(cut, w, h, tone):
    a = cut.getchannel('A')
    # drop faint mask noise
    a = a.point(lambda v: 0 if v < 24 else v)
    cut.putalpha(a)
    cut = cut.crop(a.getbbox())
    # balance exposure and colour of the car itself
    rgb = cut.convert('RGB')
    rgb = ImageEnhance.Contrast(rgb).enhance(1.06)
    rgb = ImageEnhance.Color(rgb).enhance(1.05)
    rgb.putalpha(cut.getchannel('A'))
    cut = rgb
    fw, fh = float(os.environ.get('CAR_W', 0.80)), float(os.environ.get('CAR_H', 0.72))
    scale = min(fw * w / cut.width, fh * h / cut.height)
    cw, ch = round(cut.width * scale), round(cut.height * scale)
    cut = cut.resize((cw, ch), Image.LANCZOS)
    cut = cut.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
    bottom = round(float(os.environ.get('CAR_BOTTOM', 0.86)) * h)
    x0, y0 = round(float(os.environ.get('CAR_CX', 0.5)) * w - cw / 2), bottom - ch

    bg = background(w, h, tone).convert('RGBA')
    # shadow that follows the car's real ground line
    alpha = np.asarray(cut.getchannel('A'), dtype=np.float32) / 255
    full = np.zeros((h, w), np.float32)
    full[y0:y0 + ch, x0:x0 + cw] = alpha
    # ambient occlusion: lower part of the silhouette, pushed down and blurred
    lower = full.copy(); lower[:y0 + int(ch * 0.6)] = 0
    amb = np.roll(lower, int(ch * 0.03), axis=0)
    amb = np.asarray(Image.fromarray((amb * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(h * 0.022)), np.float32)
    # contact line: bottom-most solid pixel per column
    contact = np.zeros((h, w), np.float32)
    solid = full > 0.5
    cols = np.where(solid.any(0))[0]
    for cx in cols:
        by = h - 1 - np.argmax(solid[::-1, cx])
        contact[by - 2:by + 6, cx] = 1
    contact = np.asarray(Image.fromarray((contact * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(h * 0.006)), np.float32)
    shadow = np.clip(amb * 0.7 + contact * 0.9, 0, 255)
    strength = 0.6 if tone == 'light' else 0.95
    dark = Image.new('RGBA', (w, h), (0, 0, 0, 255))
    dark.putalpha(Image.fromarray((shadow * strength).astype(np.uint8)))
    bg = Image.alpha_composite(bg, dark)

    if tone == 'dark':
        # faint floor reflection
        refl = cut.transpose(Image.FLIP_TOP_BOTTOM)
        ra = np.asarray(refl.getchannel('A'), np.float32)
        fade = np.clip(1 - np.arange(ch)[:, None] / (ch * 0.35), 0, 1) * 0.16
        refl.putalpha(Image.fromarray((ra * fade).astype(np.uint8)))
        layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        layer.paste(refl, (x0, bottom - 4))
        bg = Image.alpha_composite(bg, layer.filter(ImageFilter.GaussianBlur(2)))

    layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    layer.paste(cut, (x0, y0))
    return Image.alpha_composite(bg, layer).convert('RGB')


for n in names:
    img = place(Image.open(f'{CUT}/{n}.png').convert('RGBA'), W, H, TONE)
    img.save(f'{OUT}/{n}.webp', quality=88, method=6)
    print(n, flush=True)
