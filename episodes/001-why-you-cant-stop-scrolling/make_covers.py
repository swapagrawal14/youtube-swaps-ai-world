"""Two 9:16 cover frames (1080x1920) from the video's own raster art on the same grid board. Raster only.
  python3 make_covers.py -> cover_A_rigged.png, cover_B_pigeon.png (+ _preview.jpg side by side)"""
import os, sys, math
PRJ = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['render.py']
sys.path.insert(0, PRJ)
from render import *   # board, rgba, xf, over, text_img, boil, GEO, F_MARK, F_HAND, INK, ACC
import numpy as np, cv2
from PIL import Image, ImageFont, ImageFilter

def title(dst, lines, cy, size):
    """stacked hand-lettered words, each line a list of (word, colour); white halo so they read on any art"""
    y = cy
    for ln in lines:
        ims = [text_img(w, ImageFont.truetype(F_MARK, size), c) for w, c in ln]
        gap = int(size * .28); tw = sum(i.shape[1] for i in ims) + gap * (len(ims) - 1); x = (W - tw) / 2
        for im in ims:
            a = im[..., 3].astype(np.uint8); halo = cv2.dilate(a, np.ones((19, 19), np.uint8)); halo = cv2.GaussianBlur(halo, (0, 0), 3)
            hl = np.zeros_like(im); hl[..., :3] = 255; hl[..., 3] = halo
            over(dst, hl.astype(np.float32), x, y); over(dst, im, x, y); x += im.shape[1] + gap
        y += int(size * 1.08)

def glow(dst, cx, cy, r, col=(255, 120, 60), a=170):
    pad = int(r * 1.2); n = 2 * (r + pad)
    al = np.zeros((n, n), np.float32); cv2.circle(al, (r + pad, r + pad), r, a, -1, cv2.LINE_AA); al = cv2.GaussianBlur(al, (0, 0), r / 3)
    g = np.zeros((n, n, 4), np.float32); g[..., :3] = col; g[..., 3] = al
    over(dst, g, cx - r - pad, cy - r - pad)

# ---------------- A: the phone IS a slot machine, reels land on red-orange stars -------------------------
A = board().copy()
S = 1.6; sl = rgba('phone_slot', S); X, Y = 110, 500
glow(A, X + 351 * S / 2, Y + 300 * S, 380, (255, 150, 90), 120)
over(A, sl, X, Y)
REEL = rgba('reel_strip', 1.0)
for (x0, y0, x1, y1) in GEO['slot_windows']:
    ww, hh = int((x1 - x0) * S) - 8, int((y1 - y0) * S) - 8; s_ = ww / REEL.shape[1]
    st_ = cv2.resize(REEL, (ww, int(REEL.shape[0] * s_)), interpolation=cv2.INTER_AREA)
    o = int(GEO['reel_syms'][2] * s_ - hh / 2); tile = np.concatenate([st_, st_], 0); win = tile[o:o + hh]
    over(A, win, X + x0 * S + 4, Y + y0 * S + 4)
LS = 1.0; LEV = rgba('lever', LS); hub = (X + 351 * S - 8, Y + 500 * S); ang = math.radians(28); L = LEV.shape[0] - 44 * LS - 45 * LS
xf(A, LEV, LEV.shape[1] / 2, LEV.shape[0] - 44 * LS, hub[0], hub[1], 1, 1, -28)
ball = (hub[0] + math.sin(ang) * L, hub[1] - math.cos(ang) * L)
HS_ = .95; HR = rgba('hand_reach', HS_)                   # the viewer's finger on the lever ball
over(A, HR, ball[0] + 18 - 11 * HS_, ball[1] + 22 - 2 * HS_)
title(A, [[('YOUR FEED', INK)], [('IS', INK), ('RIGGED', ACC)]], 120, 150)
Image.fromarray(A).save(f'{PRJ}/cover_A_rigged.png')

# ---------------- B: you are the lab pigeon: a frantic pigeon pecks a phone's red dot ----------------------
B = board().copy()
PS = 1.6; ph = rgba('phone_feed', PS); PX, PY = 1080 - 351 * PS + 40, 520
over(B, ph, PX, PY)
bx, by = PX + 175 * PS, PY + 300 * PS                    # a giant red notification dot on the feed
glow(B, bx, by, 150, (255, 110, 60), 150)
d = np.zeros((240, 240, 4), np.uint8); cv2.circle(d, (120, 120), 100, (255, 74, 28, 255), -1, cv2.LINE_AA); cv2.circle(d, (120, 120), 100, (17, 17, 17, 255), 10, cv2.LINE_AA)
cv2.ellipse(d, (90, 86), (30, 19), -30, 0, 360, (255, 190, 170, 230), -1, cv2.LINE_AA)
over(B, d.astype(np.float32), bx - 120, by - 120)
PG = .95; pg = rgba('pigeon_frantic', PG)
xf(B, pg, 380 * PG, 660 * PG, bx - 95 - 495, by + 10 + 376, 1, 1, -12)
for k in range(3):                                         # peck burst lines where beak meets dot
    a_ = math.radians(-150 + k * 40); x0, y0 = bx - 110 + 40 * math.cos(a_), by - 30 + 40 * math.sin(a_)
    ln = np.zeros((W, W, 4), np.uint8)
    cv2.line(B, (int(x0), int(y0)), (int(x0 + 55 * math.cos(a_)), int(y0 + 55 * math.sin(a_))), (17, 17, 17), 9, cv2.LINE_AA)
title(B, [[("YOU'RE THE", INK)], [('PIGEON', ACC)]], 120, 150)
Image.fromarray(B).save(f'{PRJ}/cover_B_pigeon.png')

pv = Image.new('RGB', (1100, 980), (60, 60, 60))
for k, f in enumerate(['cover_A_rigged.png', 'cover_B_pigeon.png']):
    pv.paste(Image.open(f'{PRJ}/{f}').convert('RGB').resize((540, 960)), (10 + k * 550, 10))
pv.save('/tmp/covers_preview.jpg', quality=88); print('covers ok')
