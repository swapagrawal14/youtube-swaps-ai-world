"""v2 art: raw/*.png (generated full-colour marker illustrations on white) -> img/*.png RGBA.
Flat-field the paper, key the border-connected background to alpha (the repo's whiteboard cut-out method),
crop. Pose sets (same character / same object in several states) are cropped with ONE shared box so they stay
registered. Also measures the phone screen and slot reel windows -> img/geometry.json. Raster only."""
import os as _os; _os.chdir(_os.path.dirname(_os.path.abspath(__file__)))  # always run inside this episode folder
if not _os.path.isdir('raw'): raise SystemExit('prep.py needs raw/ (the uncut generated art). It is not in the repo; img/ already holds the cut-outs.')
import numpy as np, cv2, os, json
from PIL import Image
from scipy import ndimage
os.makedirs('img', exist_ok=True)


def key(path, thr=200, seal=(), diff=7, top_holes=0.0):
    """Background = light pixels flood-filled from the image border (neighbour tolerance `diff`, so a soft grey
    gradient paper is followed too). Colours are kept exactly as painted (no flat-field: it bleaches big fills).
    seal: 'bottom' = art leaves through the bottom edge (no seeds there). top_holes: also clear enclosed light gaps
    whose centre lies in the top fraction of the art (e.g. between alarm bells and handle)."""
    a = np.array(Image.open(path).convert('RGB'))
    h, w = a.shape[:2]; light = a.min(2) > thr
    mask = np.zeros((h + 2, w + 2), np.uint8); flags = 8 | cv2.FLOODFILL_MASK_ONLY | (255 << 8)
    seeds = [(x, 0) for x in range(0, w, 7)] + [(0, y) for y in range(0, h, 7)] + [(w - 1, y) for y in range(0, h, 7)]
    if 'bottom' not in seal: seeds += [(x, h - 1) for x in range(0, w, 7)]
    for (x, y) in seeds:
        if light[y, x] and not mask[y + 1, x + 1]:
            cv2.floodFill(a.copy(), mask, (x, y), 0, (diff,) * 3, (diff,) * 3, flags)
    m = mask[1:-1, 1:-1] > 0
    m = m | (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (a.min(2) > 235))
    if top_holes:
        al = ~m; ys = np.nonzero(al.any(1))[0]; ycut = ys.min() + top_holes * (ys.max() - ys.min())
        lab, k = ndimage.label(light & ~m)
        for i, sl in enumerate(ndimage.find_objects(lab)):
            if sl and (sl[0].start + sl[0].stop) / 2 < ycut and (lab[sl] == i + 1).sum() > 400: m |= lab == i + 1
    alpha = cv2.GaussianBlur(np.where(m, 0, 255).astype(np.uint8), (3, 3), 0)
    alpha[alpha < 40] = 0
    lab2, k = ndimage.label(alpha > 40)
    if k:
        sz = ndimage.sum(np.ones_like(alpha), lab2, range(1, k + 1)); small = np.isin(lab2, np.where(sz < 300)[0] + 1)
        alpha[small] = 0
    return np.dstack([a, alpha])


GROUPS = {
    'phone': ['phone_feed', 'phone_slot', 'phone_off', 'phone_blank'],
    'pigeon': ['pigeon_up', 'pigeon_peck', 'pigeon_content', 'pigeon_frantic', 'pigeon_blink'],
    'designer': ['designer_proud', 'designer_guilty'],
    'alarm': ['alarm', 'alarm_ring'],
}
SEAL = {'scroll': ('bottom',)}
GEO = {}
done = set()
for g, names in GROUPS.items():
    arrs = {n: key(f'raw/{n}.png', seal=SEAL.get(n, ()), top_holes=.22 if g == 'alarm' else 0) for n in names}
    box = None
    for a in arrs.values():
        ys, xs = np.nonzero(a[..., 3] > 0); b = [xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]
        box = b if box is None else [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
    for n, a in arrs.items():
        Image.fromarray(a[box[1]:box[3], box[0]:box[2]]).save(f'img/{n}.png'); done.add(n); print(n, box)

for f in sorted(os.listdir('raw')):
    n = f[:-4]
    if n in done or n.startswith('mark_') or n in ('posts', 'posts_color', 'reels'): continue
    a = key(f'raw/{f}', seal=SEAL.get(n, ()))
    if n.startswith('hand_'):                                   # a hand has no white paint: enclosed white gaps are background
        a[..., 3] = np.where(a[..., :3].min(2) > 228, 0, a[..., 3])
    im = Image.fromarray(a); im = im.crop(im.getbbox())
    if n == 'scroll': n = 'scroll_paper'
    if n == 'seeds': n = 'seed'
    im.save(f'img/{n}.png'); print(n, im.size)

# six dull post cards from one sheet: cards found by the dark-ink projection (rows x cols), each cut as a
# rounded rectangle so the white card body stays opaque
def runs(v, minlen):
    on = np.convolve(v > 0, np.ones(9), 'same') > 0; r = []; s0 = None
    for i, x in enumerate(on):
        if x and s0 is None: s0 = i
        if not x and s0 is not None:
            if i - s0 >= minlen: r.append((s0, i))
            s0 = None
    if s0 is not None and len(on) - s0 >= minlen: r.append((s0, len(on)))
    return r
for sheet, stem in (('posts', 'post_meh'), ('posts_color', 'post_col')):
  a = np.array(Image.open(f'raw/{sheet}.png').convert('RGB')); dk = a.min(2) < 120
  for f in os.listdir('img'):
    if f.startswith(stem): os.remove('img/' + f)
  j = 0
  for (y0, y1) in runs(dk.sum(1) > 3, 100):
    for (x0, x1) in runs(dk[y0:y1].sum(0) > 3, 100):
        c = a[y0:y1, x0:x1]; h, w = c.shape[:2]; m = np.zeros((h, w), np.uint8)
        r = int(min(h, w) * .08); cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
        for cx, cy in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)): cv2.circle(m, (cx, cy), r, 255, -1)
        j += 1; Image.fromarray(np.dstack([c, cv2.GaussianBlur(m, (3, 3), 0)])).save(f'img/{stem}{j}.png')
  print(sheet, j)

# reel strip: symbols column, padded to a seamless vertical tile
a = key('raw/reels.png'); ys, xs = np.nonzero(a[..., 3] > 0)
col = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
rows = np.nonzero((col[..., 3] > 0).any(1))[0]
gaps = np.diff(rows); pad = int(np.median(gaps[gaps > 1]) // 2) if (gaps > 1).any() else 20
tile = np.zeros((col.shape[0] + 2 * pad, col.shape[1], 4), np.uint8); tile[pad:pad + col.shape[0]] = col
bgw = tile.copy(); bgw[..., :3] = 255; bgw[..., 3] = 255                      # reels sit on a white drum
al = tile[..., 3:4] / 255.; tile = (tile[..., :3] * al + 255 * (1 - al)).astype(np.uint8)
Image.fromarray(np.dstack([tile, np.full(tile.shape[:2], 255, np.uint8)])).save('img/reel_strip.png')
# symbol centres (fraction of tile height) for landing the star in the window
lab, k = ndimage.label((np.array(Image.open('img/reel_strip.png'))[..., :3].min(2) < 200))
cents = sorted([(s[0].start + s[0].stop) / 2 for s in ndimage.find_objects(lab) if (s[0].stop - s[0].start) > 25])
GEO['reel_h'] = tile.shape[0]; GEO['reel_syms'] = [round(float(c), 1) for c in cents]
print('reel', tile.shape, GEO['reel_syms'])


def white_regions(path, minarea):
    a = np.array(Image.open(path)); wm = (a[..., :3].min(2) > 240) & (a[..., 3] > 200)
    lab, k = ndimage.label(wm); out = []
    for i, s in enumerate(ndimage.find_objects(lab)):
        area = (lab[s] == i + 1).sum()
        if area > minarea: out.append([s[1].start, s[0].start, s[1].stop, s[0].stop, int(area)])
    return out
GEO['phone_screen'] = max(white_regions('img/phone_blank.png', 5000), key=lambda r: r[4])[:4]
GEO['slot_windows'] = sorted([r[:4] for r in white_regions('img/phone_slot.png', 3000)], key=lambda r: r[0])
GEO['size'] = {n[:-4]: Image.open('img/' + n).size for n in os.listdir('img') if n.endswith('.png')}
json.dump(GEO, open('img/geometry.json', 'w'), indent=1); print(GEO['phone_screen'], GEO['slot_windows'])

# red-orange marker marks -> pure accent colour with alpha from redness
for f in sorted(os.listdir('raw')):
    if not (f.startswith('mark_') or f == 'stop_line.png'): continue
    a = np.array(Image.open(f'raw/{f}').convert('RGB')).astype(np.float32)
    if f == 'stop_line.png':
        im = Image.fromarray(key(f'raw/{f}')); im = im.crop(im.getbbox()); im.save(f'img/{f}'); continue
    red = np.clip((a[..., 0] - (a[..., 1] + a[..., 2]) / 2 - 35) * 3, 0, 255).astype(np.uint8)
    out = np.zeros(a.shape[:2] + (4,), np.uint8); out[..., :3] = (255, 74, 28); out[..., 3] = red
    im = Image.fromarray(out); im = im.crop(im.getbbox()); im.save(f'img/{f}'); print(f, im.size)
