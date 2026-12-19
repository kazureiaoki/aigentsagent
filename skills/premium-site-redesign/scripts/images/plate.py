"""Find a number plate near a seed point and replace it with a clean branded plate.

usage: python plate.py NAME X Y [grow]   (coords in source px)
reads src/NAME.jpg, writes pl/NAME.jpg and pl/NAME_dbg.png (original above, result below)

If plate_manual.json has NAME: [[tlx,tly],[trx,try],[brx,bry],[blx,bly]] that quad is used
and X Y are ignored (pass 0 0). Read quads off zoom.py grids. Use grow 0.02-0.03 with manual
quads; it also hides dealer text on the plate frame.
Env: PLATE_TEXT (default ORICOSTA), PLATE_FONT (path to a .otf/.ttf).
"""
import sys, os, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

name, sx, sy = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
grow = float(sys.argv[4]) if len(sys.argv) > 4 else 0.06
os.makedirs('pl', exist_ok=True)
img = cv2.imread(f'src/{name}.jpg')
H, W = img.shape[:2]

manual = json.load(open('plate_manual.json')) if os.path.exists('plate_manual.json') else {}
if name in manual:
    quad = np.array(manual[name], np.float32)
else:
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    white = (v > 150) & (s < 70)
    yellow = (h > 15) & (h < 35) & (s > 90) & (v > 120)
    blue = (h > 95) & (h < 130) & (s > 90) & (v > 50)
    m = (white | blue | yellow).astype(np.uint8)
    # only look in a window around the seed
    win = np.zeros_like(m); r = int(0.16 * W)
    win[max(0, sy - r // 2):sy + r // 2, max(0, sx - r):sx + r] = 1
    m = cv2.morphologyEx(m * win, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m)
    best, bd = None, 1e9
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] < 150: continue
        ys, xs = np.where(lab == i)
        d = np.min((xs - sx) ** 2 + (ys - sy) ** 2)
        if d < bd: bd, best = d, i
    pts = np.column_stack(np.where(lab == best)[::-1]).astype(np.int32)
    hull = cv2.convexHull(pts)
    peri = cv2.arcLength(hull, True)
    quad = None
    for f in np.linspace(0.01, 0.1, 40):
        a = cv2.approxPolyDP(hull, f * peri, True).reshape(-1, 2)
        if len(a) == 4: quad = a.astype(np.float32); break
    if quad is None:
        quad = cv2.boxPoints(cv2.minAreaRect(pts)).astype(np.float32)

# order: tl, tr, br, bl
c = quad.mean(0)
ang = np.arctan2(quad[:, 1] - c[1], quad[:, 0] - c[0])
quad = quad[np.argsort(ang)]          # starts at top-left going clockwise (y down)
tl_i = np.argmin(quad.sum(1)); quad = np.roll(quad, -tl_i, 0)

# grow each edge outward along its normal
def grow_quad(q, g):
    w = np.linalg.norm(q[1] - q[0]); hgt = np.linalg.norm(q[3] - q[0])
    lines = []
    for i in range(4):
        p, qn = q[i], q[(i + 1) % 4]
        d = (qn - p) / np.linalg.norm(qn - p)
        nrm = np.array([d[1], -d[0]])
        if np.dot(nrm, p - q.mean(0)) < 0: nrm = -nrm
        off = g * hgt * (1.0 if i % 2 == 0 else 0.6)  # top/bottom vs sides
        lines.append((p + nrm * off, d))
    out = []
    for i in range(4):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        A = np.array([d1, -d2]).T
        t = np.linalg.solve(A, p2 - p1)
        out.append(p1 + d1 * t[0])
    return np.array(out, np.float32)

quad = grow_quad(quad, grow)

# plate texture, EU proportions
TW, TH = 1040, 220
SS = 1
tex = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
d = ImageDraw.Draw(tex)
rad = 22
d.rounded_rectangle([0, 0, TW - 1, TH - 1], rad, fill=(24, 25, 27, 255))
d.rounded_rectangle([7, 7, TW - 8, TH - 8], rad - 6, outline=(52, 54, 57, 255), width=4)
# soft top highlight and bottom shade
g = np.zeros((TH, TW), np.float32)
yy = np.linspace(0, 1, TH)[:, None]
g = 14 * np.exp(-((yy - 0.08) / 0.18) ** 2) - 8 * yy
arr = np.asarray(tex).astype(np.float32)
arr[..., :3] = np.clip(arr[..., :3] + g[..., None], 0, 255)
tex = Image.fromarray(arr.astype(np.uint8))
d = ImageDraw.Draw(tex)
font = ImageFont.truetype(os.environ.get('PLATE_FONT', '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'), 92)
word = os.environ.get('PLATE_TEXT', 'ORICOSTA')
sp = 22
widths = [d.textlength(ch, font=font) for ch in word]
total = sum(widths) + sp * (len(word) - 1)
x = (TW - total) / 2
for ch, wd in zip(word, widths):
    d.text((x, TH / 2), ch, font=font, fill=(196, 198, 201, 255), anchor='lm')
    x += wd + sp

# perspective warp at 4x for clean edges
S = 4
q4 = quad * S
x0, y0 = np.floor(q4.min(0)).astype(int) - 8
x1, y1 = np.ceil(q4.max(0)).astype(int) + 8
src = np.array([[0, 0], [TW, 0], [TW, TH], [0, TH]], np.float32)
M = cv2.getPerspectiveTransform(src, (q4 - [x0, y0]).astype(np.float32))
big = cv2.warpPerspective(np.asarray(tex), M, (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC)
small = cv2.resize(big, ((x1 - x0) // S, (y1 - y0) // S), interpolation=cv2.INTER_AREA).astype(np.float32)
bx, by = x0 // S, y0 // S
h2, w2 = small.shape[:2]
roi = img[by:by + h2, bx:bx + w2].astype(np.float32)
a = small[..., 3:4] / 255.0
rgb = small[..., 2::-1][..., :3] if False else small[..., [2, 1, 0]]
# light grain so the plate sits in the photo
rng = np.random.default_rng(1)
rgb = rgb + rng.normal(0, 2.2, rgb.shape)
out = roi * (1 - a) + rgb * a
img[by:by + h2, bx:bx + w2] = np.clip(out, 0, 255).astype(np.uint8)
cv2.imwrite(f'pl/{name}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 97])

# debug crop
cx, cy = quad.mean(0).astype(int); r = int(max(np.ptp(quad[:, 0]), 60) * 1.4)
crop = img[max(0, cy - r // 2):cy + r // 2, max(0, cx - r):cx + r]
orig = cv2.imread(f'src/{name}.jpg')[max(0, cy - r // 2):cy + r // 2, max(0, cx - r):cx + r]
cv2.imwrite(f'pl/{name}_dbg.png', np.vstack([orig, crop]))
print(name, quad.round(1).tolist())
