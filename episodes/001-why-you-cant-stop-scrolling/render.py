"""Why You Can't Stop Scrolling - 9:16 whiteboard-pro Short (1080x1920, 24 fps). Raster only, never SVG. (v2 look)
Every picture is a generated full-colour marker illustration (img/, cut out by prep.py). The photographic marker
hand draws the black line art first, then colours it in (hd.DrawOn.pro). Then the objects ACT: the feed is pulled
down by a real thumb, the phone turns into a slot machine whose lever yanks and reels spin, a pigeon lunges at the
Skinner key and eats, two pigeons on fixed vs random rewards act out pause vs frenzy, posts slide under a swiping
thumb, a paper feed scroll unrolls faster than the camera can chase it, a 2006 designer goes from proud to guilty,
an alarm clock rings and the phone switches off, a hand reaches for the red dot. Pans/tilts link the beats.
v3 composition: art fills y ~240-1280 (about 1.3x the v2 scale); captions sit low at y ~1400-1525, just above the
Shorts UI, so they never cover a drawing.
VO drives every cue: timing.json + words.json.
  python3 render.py stills t1 t2 ...      -> shots/t_<t>.png
  python3 render.py frames F0 F1 out.mp4  -> chunk
  python3 render.py events                -> sfx_events.json
"""
import sys, os, json, math, re
PRJ = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.environ.get('VDS_ENGINE') or os.path.join(PRJ, '..', '..', 'engine'))  # the engine: video-director-skill (scripts/setup.sh puts it in ./engine)
sys.path.insert(0, os.path.join(ROOT, 'handdrawn')); sys.path.insert(0, os.path.join(ROOT, 'motion2d'))
from hd import *  # noqa: DrawOn, Hand, HandPath, paper, text_img, over, boil, ease, load_style, encode
from textfx import text_fx
from acting import Gesture, Face, MotionLog, acting_track, speech_beats   # drawn-key gestures, blink timing, motion log for motion_qa
import numpy as np, cv2
from PIL import Image, ImageFont

W, H, FPS = 1080, 1920, 24
T = json.load(open(f'{PRJ}/timing.json')); WORDS = json.load(open(f'{PRJ}/words.json')); DUR = T['duration']
S = load_style('whiteboard-pro'); S = dict(S, colors=dict(S['colors'], paper='#FCFCFB'))
INK = (17, 17, 17, 255); ACC = (255, 74, 28, 255); TEAL = (42, 157, 143, 255); MUST = (214, 150, 30, 255)
IMG = f'{PRJ}/img'; GEO = json.load(open(f'{IMG}/geometry.json'))
F_MARK = f'{ROOT}/handdrawn/fonts/PermanentMarker-400-normal.ttf'; F_HAND = f'{ROOT}/handdrawn/fonts/PatrickHand-400-normal.ttf'
PAL = ["#FFFFFF", "#DCE3EA", "#111111", "#FF4A1C", "#2A9D8F", "#F2B544", "#5DADE2"]
ART_MAX_Y = 1280                       # captions occupy y ~1300-1525 (2-line max): nothing drawn below this line


def board(Hh=H):
    b = paper(W, Hh, dict(S, board='whiteboard')).astype(np.float32)
    b = 255 - (255 - b) * .45
    g = np.zeros((Hh, W), np.float32); g[:, ::40] = 1; g[::40, :] = 1
    g = cv2.GaussianBlur(g, (0, 0), .6); g = g / g.max()
    grid = np.array([220, 227, 234], np.float32)
    b = b * (1 - .55 * g[..., None]) + grid * (.55 * g[..., None])
    return np.clip(b, 0, 255).astype(np.uint8)
BG = board()


def st(i): return T['scenes'][i]['t']
def en(i): return T['scenes'][i]['t'] + T['scenes'][i]['d']
_SW = [[w for w in WORDS if st(i) <= w['start'] < en(i)] for i in range(len(T['scenes']))]
def wt(i, sub, k=0, end=False):
    hits = [w for w in _SW[i] if re.sub(r"[^\w'-]", '', w['word']).lower().startswith(sub.lower())]
    if not hits: raise KeyError(f'scene {i}: no word {sub!r}')
    return hits[min(k, len(hits) - 1)]['end' if end else 'start']


# ------------------------------------------------------------------ assets
_cache = {}
def rgba(name, scale=1.0):
    k = ('r', name, scale)
    if k not in _cache:
        im = Image.open(f'{IMG}/{name}.png').convert('RGBA')
        if name == 'key_panel':                       # v3: drop the loose rivets/lines floating right of the panel edge
            a_ = np.array(im); a_[:935, 618:, 3] = 0; im = Image.fromarray(a_)
        if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
        _cache[k] = np.array(im).astype(np.float32)
    return _cache[k]


def drawon(name, scale=1.0, ink='dark'):
    k = ('d', name, scale, ink)
    if k not in _cache:
        _cache[k] = DrawOn(Image.fromarray(rgba(name, scale).astype(np.uint8)), ink=ink)
    return _cache[k]


def xf(dst, src, px, py, X, Y, sx=1.0, sy=1.0, rot=0.0, alpha=1.0):
    """Composite src so its pixel (px, py) lands on (X, Y), scaled (sx, sy), rotated rot deg (ccw) about it."""
    if alpha <= 0: return dst
    if abs(sx - 1) < 1e-3 and abs(sy - 1) < 1e-3 and abs(rot) < 1e-2:
        return over(dst, src, X - px, Y - py, alpha)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    A = np.array([[c * sx, s * sy], [-s * sx, c * sy]])
    M = np.hstack([A, (np.array([X, Y]) - A @ np.array([px, py]))[:, None]])
    h, w = src.shape[:2]; cs = np.array([[0, 0], [w, 0], [0, h], [w, h]], np.float64) @ A.T + M[:, 2]
    x0, y0 = int(max(0, cs[:, 0].min() - 2)), int(max(0, cs[:, 1].min() - 2))
    x1, y1 = int(min(dst.shape[1], cs[:, 0].max() + 2)), int(min(dst.shape[0], cs[:, 1].max() + 2))
    if x0 >= x1 or y0 >= y1: return dst
    M2 = M.copy(); M2[:, 2] -= (x0, y0)
    out = cv2.warpAffine(src, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return over(dst, out, x0, y0, alpha)


def pop(t, t0, dur=.35, amt=.18):
    u = (t - t0) / dur
    if u < 0 or u > 1.6: return 1.0, 1.0
    w = amt * math.exp(-4 * u) * math.cos(9 * u); return 1 + w, 1 - w


def over4(dst, src, x, y, alpha=1.0):
    """src-over onto an RGBA float canvas (hd.over is for the RGB frame)."""
    h, w = src.shape[:2]; x, y = int(round(x)), int(round(y)); Hh, Ww = dst.shape[:2]
    xa, ya, xb, yb = max(0, x), max(0, y), min(Ww, x + w), min(Hh, y + h)
    if xa >= xb or ya >= yb: return dst
    s_ = src[ya - y:yb - y, xa - x:xb - x].astype(np.float32); d = dst[ya:yb, xa:xb]
    a = s_[..., 3:4] / 255. * alpha; da = d[..., 3:4] / 255.
    oa = a + da * (1 - a)
    d[..., :3] = (s_[..., :3] * a + d[..., :3] * da * (1 - a)) / np.maximum(oa, 1e-6); d[..., 3:4] = oa * 255
    return dst


def back(u): u = min(1, max(0, u)); s = 1.7; return 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2
def clamp01(u): return min(1.0, max(0.0, u))
def breathe(t, f=.55, a=.012, ph=0): return 1 + a * math.sin(2 * math.pi * f * t + ph)


# ------------------------------------------------------------------ drawn items (hand draws them)
ITEMS = []; SFX = []
class Item:
    def __init__(self, D, x, y, t0, t1, show, lf=.6, hand=True, act=None, seed=0):
        self.D, self.x, self.y, self.t0, self.t1, self.show, self.lf, self.hand, self.act, self.seed = D, x, y, t0, t1, show, lf, hand, act, seed
    def prog(self, t): return 1.0 if self.t1 <= self.t0 else min(1, max(0, (t - self.t0) / (self.t1 - self.t0)))
    def tip(self, t):
        if not (self.t0 <= t <= self.t1): return None
        _, tp = self.D.pro(self.prog(t), self.lf)
        return None if tp is None else (self.x + tp[0], self.y + tp[1])
    def render(self, dst, t):
        if not (self.show[0] <= t < self.show[1]) or t < self.t0: return
        p = self.prog(t)
        if p < 1: im, _ = self.D.pro(p, self.lf)
        else: im = boil(self.D.rgba, t, .9, seed=self.seed)
        if self.act: self.act(dst, im, t, self)
        else: over(dst, im, self.x, self.y)


def draw(name, x, y, t0, dur, show, scale=1.0, lf=.6, ink='dark', act=None, hand=True):
    D = drawon(name, scale, ink); it = Item(D, x, y, t0, t0 + dur, show, lf, hand, act, seed=len(ITEMS)); ITEMS.append(it)
    if dur > 0: SFX.append(('draw', round(t0, 3), round(t0 + dur, 3)))
    return it


def write(txt, x, y, t0, show, size=60, color=INK, f=None, dur=None, center=False, act=None):
    im = text_img(txt, ImageFont.truetype(f or F_MARK, size), color)
    D = DrawOn(Image.fromarray(im.astype(np.uint8)), ink='alpha', order='ltr')
    dur = dur if dur is not None else min(1.3, max(.4, .05 * len(txt)))
    xx = x - im.shape[1] / 2 if center else x
    assert xx >= 20 and xx + im.shape[1] <= W - 20, f'text {txt!r} leaves the frame ({xx:.0f}..{xx + im.shape[1]:.0f})'
    it = Item(D, xx, y, t0, t0 + dur, show, 1.0, True, act, seed=len(ITEMS)); ITEMS.append(it)
    SFX.append(('write', round(t0, 3), round(t0 + dur, 3))); return it


def mark(name, cx, cy, w, t0, dur, show, rot=0):
    im = Image.open(f'{IMG}/{name}.png').convert('RGBA'); s = w / im.width
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    D = DrawOn(im, ink='alpha'); it = Item(D, cx - im.width / 2, cy - im.height / 2, t0, t0 + dur, show, 1.0, True, seed=len(ITEMS))
    ITEMS.append(it); SFX.append(('mark', round(t0, 3), round(t0 + dur, 3))); return it


SPRITES = []
def sprite(show, fn): SPRITES.append((show, fn))


def slam(txt, cx, cy, t0, show, size=110, color='#111111'):
    def fn(dst, t):
        im = text_fx('slam-squash', txt, t - t0, size=size, palette=PAL, font_path=F_MARK,
                     colors={'fill': color, 'stroke': '#FFFFFF', 'ink': color})
        a = np.array(im).astype(np.float32); over(dst, a, cx - a.shape[1] / 2, cy - a.shape[0] / 2)
    sprite(show, fn); SFX.append(('slam', round(t0, 3), round(t0 + .3, 3)))


# ---------------- the scrolling thumb: one hand that holds the phone from behind, thumb over the screen ----------------
HS = .786                                 # v3: scaled with the 1.42 phone
_TH = rgba('hand_thumb', HS); _th, _tw = _TH.shape[:2]
THUMB_EDGE = 400 * HS                     # thumb base crosses the phone's right edge here (hand coords)
THUMB_TIP = (232 * HS, 118 * HS)          # thumb pad
_yy, _xx = np.mgrid[0:_th, 0:_tw].astype(np.float32)
_front = np.clip((THUMB_EDGE + 8 - _xx) / 16, 0, 1) * np.clip((178 * HS - _yy) / 14, 0, 1)
TH_FRONT = _TH.copy(); TH_FRONT[..., 3] *= _front
TH_BACK = _TH.copy(); TH_BACK[..., 3] *= (1 - _front)
def thumb_layers(edge_x, tip_y):
    """hand placed so the thumb base sits on the phone edge edge_x and the thumb pad at height tip_y"""
    return edge_x - THUMB_EDGE, tip_y - THUMB_TIP[1]


# ================================================================== SCENES
# --- s00 HOOK: pull to refresh -> slot machine lever --------------------------------------------------
a0, b0 = st(0), en(0)
PS0 = 1.42; PX0, PY0 = 150, 262                        # v3: phone 498x980 -> 150..648, 262..1242
SCR = GEO['phone_screen']                              # feed area under the app bar (phone coords)
t_pull, t_ref, t_slot, t_lever = wt(0, 'pull'), wt(0, 'refresh'), wt(0, "you're"), wt(0, 'lever')
slam('PULL TO REFRESH', 540, 140, a0 + .15, (a0 + .15, wt(0, 'slot')), size=82)
def pull_dy(t):
    if t < t_pull - .05: return 0.0
    if t < t_ref + .35: return 190 * ease((t - t_pull + .05) / .55)
    return 190 * (1 - back((t - t_ref - .35) / .4))
def phone0(dst, im, t, it):
    if t < t_slot - .12:
        dy = pull_dy(t)
        if dy > 1 and it.prog(t) >= 1:
            o = im.copy(); x0, y0, x1, y1 = [int(v * PS0) for v in SCR]; x0 += 3; x1 -= 3
            body = im[y0:y1, x0:x1].copy(); o[y0:y1, x0:x1, :3] = 255; o[y0:y1, x0:x1, 3] = 255
            k = int(min(dy, y1 - y0)); o[y0 + k:y1, x0:x1] = body[:y1 - y0 - k]
            cx, cy = (x0 + x1) // 2, y0 + max(18, k // 2); ang = (t * 540) % 360       # refresh spinner in the gap
            sp = np.zeros((60, 60, 4), np.uint8); cv2.ellipse(sp, (30, 30), (24, 24), 0, ang, ang + 280, (255, 74, 28, 255), 7, cv2.LINE_AA)
            over4(o, sp.astype(np.float32), cx - 30, cy - 30, alpha=clamp01(dy / 60))
            im = o
        over(dst, im, it.x, it.y)
    else:
        u = clamp01((t - t_slot + .12) / .24)
        sl = boil(rgba('phone_slot', PS0), t, .9, seed=3); sx, sy = pop(t, t_slot + .1, .45, .2)
        if u < 1: over(dst, im, it.x, it.y, alpha=1 - u)
        xf(dst, sl, sl.shape[1] / 2, sl.shape[0], it.x + sl.shape[1] / 2, it.y + sl.shape[0], sx, sy, alpha=u)
draw('phone_feed', PX0, PY0, a0 + .02, .75, (a0, b0), PS0, lf=.8, act=phone0)
PE0 = PX0 + 351 * PS0 - 8                               # phone right edge (x)
def thumb0_pos(t):
    if t < a0 + .75: return None
    ein = ease((t - a0 - .75) / .3); out = ease((t - t_ref - .45) / .35)
    if out >= 1: return None
    ex, ty = thumb_layers(PE0, PY0 + 380 + pull_dy(t))
    return ex + 330 * (1 - ein) + 380 * out, ty + 150 * (1 - ein) + 180 * out, 1 - out
def thumb0_back(dst, t):
    p = thumb0_pos(t)
    if p: over(dst, TH_BACK, p[0], p[1], alpha=p[2] ** 2)
def thumb0_front(dst, t):
    p = thumb0_pos(t)
    if p: over(dst, TH_FRONT, p[0], p[1], alpha=p[2] ** 2)
REEL = rgba('reel_strip', 1.0); WINS = GEO['slot_windows']
def reels(dst, t):
    if t < t_slot + .12: return
    for k, (x0, y0, x1, y1) in enumerate(WINS):
        ww, hh = int((x1 - x0) * PS0) - 6, int((y1 - y0) * PS0) - 6
        s = ww / REEL.shape[1]; st_ = cv2.resize(REEL, (ww, int(REEL.shape[0] * s)), interpolation=cv2.INTER_AREA); L = st_.shape[0]
        star = GEO['reel_syms'][2] * s
        stop = t_lever + .5 + .32 * k
        land = star - hh / 2
        if t < stop: off = land + 2400 * (stop - t) * (1 - .2 * k)
        else: off = land - 16 * math.exp(-8 * (t - stop)) * math.cos(14 * (t - stop))
        tile = np.concatenate([st_, st_, st_], 0); o = int(off % L) + L
        win = tile[o:o + hh].copy()
        if t < stop: win = cv2.blur(win, (1, 25))
        over(dst, win, PX0 + x0 * PS0 + 3, PY0 + y0 * PS0 + 3)
LEV_S = .8; LEV = rgba('lever', LEV_S); LEV_HUB = (LEV.shape[1] / 2, LEV.shape[0] - 44 * LEV_S)
def lever(dst, t):
    if t < t_slot + .1: return
    g = back((t - t_slot - .1) / .45); ang = 0.0
    if t > t_lever - .12:
        u = t - t_lever + .12
        ang = 42 * math.sin(math.pi * min(1, u / .5)) if u < .5 else -6 * math.exp(-5 * (u - .5)) * math.sin(12 * (u - .5))
    xf(dst, LEV, LEV_HUB[0], LEV_HUB[1], PE0 + 34, PY0 + 500 * PS0, g, g, -ang)
slam('SLOT MACHINE', 540, 140, wt(0, 'slot'), (wt(0, 'slot'), b0), size=92, color='#FF4A1C')   # v3: the title itself turns into the payoff
sprite((a0, b0), thumb0_back)                        # order matters: hand behind the phone ...
SFX += [('pull', t_pull, t_pull + .5), ('pop', t_slot, t_slot + .3), ('lever', t_lever - .1, t_lever + .4),
        ('reels', t_slot + .2, t_lever + 1.3), ('stop', t_lever + .5, t_lever + 1.2)]

# --- s01 Skinner's pigeon in a box ---------------------------------------------------------------------
a1, b1 = st(1), en(1)
BX_S = 1.26; BX_X, BX_Y = 540 - 825 * BX_S / 2, 320               # v3: 1040x852 -> 20..1060, 320..1172
KEY = (BX_X + 430 * BX_S, BX_Y + 262 * BX_S)                     # the red pecking key
TRAY = (BX_X + 420 * BX_S, BX_Y + 478 * BX_S)
PG1 = .504; FLOOR1 = BX_Y + 545 * BX_S
P1X = KEY[0] - 690 * PG1 - 21                                    # beak (up pose) just short of the key
slam('SKINNER BOX', 540, 140, wt(1, 'skinner') - .05, (wt(1, 'skinner') - .05, b1), size=88)
SKB = draw('skinner_box', BX_X, BX_Y, a1 + .05, 1.1, (a1, b1), BX_S, lf=.75)
LOG = MotionLog(FPS)                                    # every character, every frame -> motion.json (motion_qa --check)
def pose_img(name, s, t, seed): return boil(rgba(name, s), t, .9, seed=seed)
# pigeon key poses: drawing + (rot, dx, dy, sx, sy) on the feet pivot. Several DRAWINGS per action, never one still.
PK = {'rest': ('pigeon_up', 0, 0, 0, 1, 1), 'antic': ('pigeon_up', 5, -5, 0, .96, 1.04),
      'strike': ('pigeon_frantic', -14, 16, 0, 1.05, .95), 'over': ('pigeon_up', -9, 10, 0, 1.02, .98),
      'dip': ('pigeon_up', -6, 5, 2, 1, 1), 'peck': ('pigeon_peck', 0, 0, 0, 1, 1), 'peck2': ('pigeon_peck', 2, 3, 3, 1.02, .97),
      'content': ('pigeon_content', 0, 0, 0, 1, 1), 'frantic': ('pigeon_frantic', 0, 0, 0, 1, 1)}
LUNGE = Gesture(['antic', 'strike', 'over', 'rest'], [.09, .12, .09])           # anticipation -> action -> overshoot -> settle
LUNGE_FAST = Gesture(['antic', 'strike', 'frantic'], [.08, .09])
EAT = Gesture(['dip', 'peck', 'peck2', 'rest'], [.08, .17, .08])
PIG_FACE = Face({}, None, seed=5)                         # blink timing; the blink drawing is a registered edit of the rest pose
BLINK_BOX = (470, 0, 720, 250)                            # head patch in pigeon_up canvas coords
def pigeon_track(times_lunge, times_eat, rest_after=None, frantic_from=None, content=(), fast=False):
    beats = [(-99, 'rest')] + [(p - .09, LUNGE_FAST if fast else LUNGE) for p in times_lunge] + [(p - .08, EAT) for p in times_eat]
    for (c0, c1) in content: beats += [(c0, 'content'), (c1, 'rest')]
    if frantic_from is not None: beats.append((frantic_from, 'frantic'))
    tr = acting_track(beats)
    def f(t):
        key, tl, g = tr(t)
        if key == 'rest' and frantic_from is not None and t >= frantic_from: key = 'frantic'
        name, rot, dx, dy, sx, sy = PK[key]
        if g is not None: rot += g.wobble(tl)
        if key in ('rest', 'content', 'frantic'):                       # alive while holding: breath
            b = breathe(t, .8 if key == 'content' else .6, .02 if key == 'content' else .01); sx, sy = sx * b, sy / b
        return name, rot, dx, dy, sx, sy, key
    return f
def pigeon_act(track, scale, seed, who='pigeon'):
    def act(dst, im, t, it):
        fr = int(round(t * FPS))
        if it.prog(t) < 1: over(dst, im, it.x, it.y); LOG.mark(fr, who, 'drawing-on', it.x, it.y, life=True); return
        name, rot, dx, dy, sx, sy, key = track(t); pim = pose_img(name, scale, t, seed)
        if key == 'rest' and PIG_FACE.blinking(t + seed):              # blink: paste the closed-eye head patch only
            pim = pim.copy(); x0, y0, x1, y1 = [int(v * scale) for v in BLINK_BOX]
            bl = pose_img('pigeon_blink', scale, t, seed); pim[y0:y1, x0:x1] = bl[y0:y1, x0:x1]; key = 'blink'
        fx, fy = 380 * scale, 660 * scale                                       # feet pivot
        xf(dst, pim, fx, fy, it.x + fx + dx, it.y + fy + dy, sx, sy, rot)
        LOG.mark(fr, who, key, it.x, it.y, life=True)
    return act
lunge1 = [wt(1, 'tested') - .05, wt(1, 'tested') + .45, wt(1, 'pigeons') - .1]
def skb_act(dst, im, t, it):
    over(dst, im, it.x, it.y)
    if it.prog(t) >= 1 and any(0 <= t - p - .08 < .16 for p in lunge1):
        g = np.zeros((150, 150, 4), np.uint8); cv2.circle(g, (75, 75), 60, (255, 225, 150, 190), -1, cv2.LINE_AA)
        over(dst, cv2.GaussianBlur(g, (0, 0), 8).astype(np.float32), KEY[0] - 75, KEY[1] - 75)
SKB.act = skb_act
eat1 = [wt(1, 'pigeons') + .45, wt(1, 'pigeons') + .85]
draw('pigeon_up', P1X, FLOOR1 - 663 * PG1, a1 + 1.05, .75, (a1, b1), PG1, lf=.7, act=pigeon_act(pigeon_track(lunge1, eat1), PG1, 7, 'pigeon_box'))
SEED = rgba('seed', .103)
def tray_seed(dst, t):                                    # grain drops into the tray after the third peck
    t0 = lunge1[-1] + .2
    if t < t0: return
    u = clamp01((t - t0) / .25); over(dst, SEED, TRAY[0] - SEED.shape[1] / 2, TRAY[1] - 69 + 57 * u - SEED.shape[0] / 2)
sprite((a1, b1), tray_seed)
SFX += [('peck', p + .1, p + .2) for p in lunge1] + [('seed', lunge1[-1] + .2, lunge1[-1] + .5)]

# --- s02 fixed vs unpredictable rewards ------------------------------------------------------------------
a2, b2 = st(2), en(2)
t_fix, t_paused, t_rand, t_kept, t_stop = wt(2, 'fixed'), wt(2, 'paused'), wt(2, 'unpredictably'), wt(2, 'kept'), wt(2, 'stopped')
S02_DY = 240                                    # v3: this beat lives on a taller board, 240 px lower, so the camera can frame
ROWS = {'L': dict(x=20, floor=745 + S02_DY, lab=250 + S02_DY), 'R': dict(x=20, floor=1268 + S02_DY, lab=770 + S02_DY)}   # the fixed row alone first
P2 = .585; KPX = 242                       # key panel x offset from the row x
slam('FIXED', 540, 205, a2 + .2, (a2 + .2, b2), size=100)          # v3: heads the fixed row; scrolls off as the camera tilts to RANDOM
write('EVERY 5TH PECK', 628, ROWS['L']['lab'] + 70, a2 + .1, (a2, b2), size=42, dur=.7)
write('RANDOM', 640, ROWS['R']['lab'] + 70, t_rand - .2, (t_rand - .2, b2), size=64, color=ACC, dur=.6)
LPX, RPX = ROWS['L']['x'], ROWS['R']['x']; LF, RF = ROWS['L']['floor'], ROWS['R']['floor']
KEYIMG = None
def key_disc():
    global KEYIMG
    if KEYIMG is None:
        sb = rgba('skinner_box', 1.0); c = sb[200:325, 368:493].copy(); h, w = c.shape[:2]
        m = np.zeros((h, w), np.uint8); cv2.circle(m, (w // 2 + 1, h // 2 - 1), 52, 255, -1, cv2.LINE_AA); c[..., 3] = m
        KEYIMG = cv2.resize(c, (int(w * .85), int(h * .85)), interpolation=cv2.INTER_AREA)
    return KEYIMG
# top row: 5 lunges at the key -> grain -> eat -> content pause; bottom row: rapid lunges, grain at random, then none
lpk = []; leat = []; lcont = []; tt = t_fix
while tt < b2 - .4:
    for k in range(5): lpk.append(tt + k * .24)
    e = tt + 5 * .24 + .05; leat += [e, e + .35]; lcont.append((e + .65, e + 1.75)); tt += 5 * .24 + 1.85
lseeds = [lpk[i] + .15 for i in range(4, len(lpk), 5)]
rpk = list(np.arange(t_rand + .25, b2 - .15, .26))
rng = np.random.default_rng(4); pool = [p for p in rpk if p < t_stop - .4]
rseeds = sorted(float(x) for x in rng.choice(pool, 5, replace=False))
draw('pigeon_up', LPX, LF - 663 * P2, a2 + .3, .7, (a2, b2), P2, lf=.7,
     act=pigeon_act(pigeon_track(lpk, leat, content=lcont), P2, 21, 'pigeon_fixed'))
draw('pigeon_up', RPX, RF - 663 * P2, t_rand - .55, .5, (t_rand - .55, b2), P2, lf=.7,
     act=pigeon_act(pigeon_track(rpk, [], frantic_from=t_kept - .4, fast=True), P2, 23, 'pigeon_random'))
KP_S = .49
def glow(dst, cx, cy, r=46):
    g = np.zeros((2 * r + 18, 2 * r + 18, 4), np.uint8); cv2.circle(g, (r + 9, r + 9), r, (255, 225, 150, 190), -1, cv2.LINE_AA)
    over(dst, cv2.GaussianBlur(g, (0, 0), 7).astype(np.float32), cx - r - 9, cy - r - 9)
def panel_act(pk):
    def act(dst, im, t, it):
        over(dst, im, it.x, it.y)
        if it.prog(t) >= 1 and any(0 <= t - p - .08 < .14 for p in pk): glow(dst, it.x + 365 * KP_S, it.y + 388 * KP_S)
    return act
for (x, fl, t0, pk) in ((LPX, LF, a2 + .05, lpk), (RPX, RF, t_rand - .9, rpk)):
    draw('key_panel', x + KPX, fl + 10 - 1065 * KP_S, t0, .45, (t0, b2), KP_S, lf=.7, act=panel_act(pk))
_pr, _pl = ITEMS.pop(), ITEMS.pop(); ITEMS[len(ITEMS) - 2:len(ITEMS) - 2] = [_pl, _pr]   # key panels render behind the pigeons
SEED2 = rgba('seed', .13)
def seeds2(dst, t):
    for (x, fl, times) in ((LPX, LF, lseeds), (RPX, RF, rseeds)):
        for s in times:
            if s <= t < s + 1.1:
                u = (t - s); y = fl - 58 - SEED2.shape[0] - (100 * (1 - ease(u / .3)) if u < .3 else 0)
                over(dst, SEED2, x + KPX + 381 * KP_S - SEED2.shape[1] / 2, y, alpha=clamp01(u / .08) * (1 - clamp01((u - .8) / .3)))
sprite((a2, b2), seeds2)
def tally(x0, y0, pecks, color, t_from):
    def fn(dst, t):
        if t < t_from: return
        n = sum(1 for p in pecks if p <= t)
        if n == 0: return
        groups = ['||||'] * (n // 5) + (['|' * (n % 5)] if n % 5 else [])
        rows = [' '.join(groups[i:i + 4]) for i in range(0, len(groups), 4)][-2:]
        for k, r in enumerate(rows):
            im = text_img(r, ImageFont.truetype(F_HAND, 64), color); over(dst, im, x0, y0 + k * 64)
    return fn
sprite((a2, b2), tally(650, ROWS['L']['lab'] + 170, lpk, INK, a2)); sprite((a2, b2), tally(650, ROWS['R']['lab'] + 180, rpk, ACC, t_rand))
write('pause...', 650, ROWS['L']['lab'] + 320, t_paused, (t_paused, b2), size=56, f=F_HAND, dur=.5)
mark('mark_ring', 340, RF - 235, 630, t_kept - .1, .7, (t_kept - .1, b2))
mark('mark_x', RPX + KPX + 381 * KP_S, RF - 82, 140, t_stop - .1, .35, (t_stop - .1, b2))
SFX += [('peck', p + .08, p + .16) for p in lpk + rpk if p < b2] + [('seed', s, s + .2) for s in lseeds + rseeds]

# --- s03 your feed is the same machine ----------------------------------------------------------------
a3, b3 = st(3), en(3)
PS3 = 1.42; P3X, P3Y = 262, 262                               # v3: phone 498x980 -> 262..760, 262..1242 (centre-left; hand on the right, pigeon + notes on the left)
PE3 = P3X + 351 * PS3 - 8
draw('phone_blank', P3X, P3Y, a3 + .05, .6, (a3, b3), PS3, lf=.85)
t_gold, t_bor, t_same = wt(3, 'gold'), wt(3, 'boring'), wt(3, 'same')
swipes = [a3 + .95 + k * .6 for k in range(int((t_gold - .35 - a3 - .95) / .6))] + [t_gold - .3] + \
         [wt(3, 'swipe') - .15 + k * .45 for k in range(int((b3 - wt(3, 'swipe') + .1) / .45))]
CARDS = [rgba(f'post_meh{k}', 1.0) for k in range(1, 7)]; GOLD = rgba('post_gold', 1.0)
def card(k, w):
    key_ = ('card', k, w)
    if key_ not in _cache:
        src = GOLD if k == 'g' else CARDS[k % 6]; s = w / src.shape[1]
        _cache[key_] = cv2.resize(src, (int(w), int(src.shape[0] * s)), interpolation=cv2.INTER_AREA)
    return _cache[key_]
gold_after = sum(1 for s in swipes if s < t_gold - .1)
def feed(dst, t):
    if t < a3 + .65: return
    x0, y0, x1, y1 = [v * PS3 for v in SCR]; sw, shh = int(x1 - x0) - 12, int(y1 - y0) - 8
    cw = sw - 16; ch = card(0, cw).shape[0] + 18
    cur = sum(ease(min(1, (t - s) / .28)) for s in swipes if s <= t)
    canvas = np.zeros((shh, sw, 4), np.float32); canvas[..., :3] = 255; canvas[..., 3] = 255
    first = int(cur)
    for k in range(first - 1, first + 4):
        y = 10 + (k - cur) * ch
        if k == gold_after:                                     # v3: the gold post stays hidden (a plain post) until the swipe that lands it
            g_u = clamp01((t - (t_gold - .32)) / .14)
            if g_u <= 0: c = card(k + 3, cw)
            elif g_u >= 1: c = card('g', cw)
            else:
                c0, c1 = card(k + 3, cw), card('g', cw); hh_ = min(c0.shape[0], c1.shape[0]); c = c0[:hh_] * (1 - g_u) + c1[:hh_] * g_u
        else: c = card(k, cw)
        if -c.shape[0] < y < shh: over4(canvas, c, 8, y)
    if t_gold - .05 <= t < t_gold + 1.0:                       # the gold card glows
        u = 1 - clamp01((t - t_gold) / 1.0); canvas[..., :3] = canvas[..., :3] * (1 - .12 * u) + np.array([255, 200, 80]) * .12 * u
    over(dst, canvas, P3X + x0 + 6, P3Y + y0 + 4, alpha=clamp01((t - a3 - .65) / .2))
sprite((a3, b3), feed)
def thumb3_pos(t):
    if t < a3 + .6: return None
    ein = ease((t - a3 - .6) / .3)
    last = max([s for s in swipes if s <= t] or [-9]); u = (t - last) / .3
    lift = -190 * math.sin(math.pi * u) if 0 <= u < 1 else 0
    ex, ty = thumb_layers(PE3, P3Y + 545 + lift)
    return ex + 330 * (1 - ein), ty + 150 * (1 - ein)
def thumb3_back(dst, t):
    p = thumb3_pos(t)
    if p: over(dst, TH_BACK, p[0], p[1])
def thumb3_front(dst, t):
    p = thumb3_pos(t)
    if p: over(dst, TH_FRONT, p[0], p[1])
MP = .3                                                         # v3: settles bottom-left, balancing the hand on the right
def mini_pigeon(dst, t):                                       # the pigeon from beat 3 shrinks to the corner and pecks on every swipe
    t0 = a3
    if t < t0: return
    u = ease((t - t0) / .55); sc = MP / P2
    pk = any(0 <= t - s < .16 for s in swipes)
    im = rgba('pigeon_peck' if pk else 'pigeon_frantic', P2)
    s = 1 + (sc - 1) * u; X = RPX + (12 - RPX) * u; Y = (RF - S02_DY - 663 * P2) + (ART_MAX_Y - 30 - 663 * MP - (RF - S02_DY - 663 * P2)) * u
    xf(dst, boil(im, t, .9, seed=31), 0, 0, X, Y, s, s)
sprite((a3, b3), mini_pigeon)
write('same trick', 40, ART_MAX_Y - 30 - 663 * MP - 80, t_same, (a3, b3), size=54, f=F_HAND, dur=.5)
write('boring...', 34, 470, t_bor - .1, (t_bor - .1, t_gold - .1), size=60, f=F_HAND, dur=.5)
slam('GOLD!', 540, 140, t_gold, (t_gold, b3), size=100, color='#FF4A1C')
write('keep', 50, 470, wt(3, 'keep'), (wt(3, 'keep'), b3), size=64, f=F_HAND, dur=.3)
write('swiping', 50, 545, wt(3, 'keep') + .25, (wt(3, 'keep'), b3), size=64, color=ACC, f=F_HAND, dur=.4)
SFX += [('swipe', s, s + .3) for s in swipes] + [('ding', t_gold, t_gold + .5)]

# --- s04 + s05 infinite scroll (one continuous tall set, camera tilts down it) ----------------------------
a4, b4 = st(4), en(4); a5, b5 = st(5), en(5)
SC_S = .9; SC = rgba('scroll_paper', SC_S); SC_X, SC_Y = 1092 - SC.shape[1], 250             # v3: 1.22x, right handle tip just off frame
_al = SC[-1, :, 3] > 0; _xs = np.nonzero(_al)[0]; STRIP_L, STRIP_R = int(_xs.min()), int(_xs.max())
BAND = SC[-60:].copy(); SC_BOT0 = SC_Y + SC.shape[0]; EXT0 = max(0, ART_MAX_Y - 10 - SC_BOT0); SC_BOT = SC_BOT0 + EXT0
CARD_W = (STRIP_R - STRIP_L) - 44
COLS = [rgba(f'post_col{k}', 1.0) for k in range(1, 7)]
def ccard(k):
    key_ = ('ccard', k)
    if key_ not in _cache:
        src = COLS[k % 6] if k % 4 != 3 else CARDS[k % 6]; s = CARD_W / src.shape[1]
        _cache[key_] = cv2.resize(src, (int(CARD_W), int(src.shape[0] * s)), interpolation=cv2.INTER_AREA)
    return _cache[key_]
CH = ccard(0).shape[0] + 26
CARD_TOP = SC_Y + 150                                        # first card under the roll
GROW = 330.0
t_grow = wt(4, 'new') - .2
def grow_len(t): return max(0.0, t - t_grow) * GROW
def n_cards(t):
    base = int((SC_BOT - CARD_TOP) // CH)
    return base + int(grow_len(t) // CH) + 1
def scroll_act(dst, im, t, it):
    L = grow_len(t); LL = (EXT0 * ease(it.prog(t) / .5) if it.prog(t) < 1 else EXT0) + L
    if LL > 0:
        n = int(LL // BAND.shape[0]) + 1; ext = np.concatenate([BAND] * n, 0)[:int(LL) + 2]
        if it.prog(t) < 1: ext = ext.copy(); ext[..., 3] *= clamp01(it.prog(t) / .3)
        over(dst, ext, it.x, SC_BOT0 - 2)
    over(dst, im, it.x, it.y)
    if it.prog(t) < 1: return
    # cards: the first ones fill in after the sheet is drawn, then new ones keep popping in at the growing bottom
    bottom = SC_BOT + L
    k = 0
    while True:
        y = CARD_TOP + k * CH
        if y + ccard(k).shape[0] > bottom - 6: break
        appear = it.t1 + .12 * k if k < 4 else t_grow + (y + ccard(k).shape[0] - SC_BOT) / GROW
        if t >= appear:
            sx, sy = pop(t, appear, .3, .2)
            c = ccard(k); xf(dst, c, c.shape[1] / 2, c.shape[0] / 2, it.x + STRIP_L + 22 + c.shape[1] / 2, y + c.shape[0] / 2, sx, sy)
        k += 1
draw('scroll_paper', SC_X, SC_Y, a4 + .1, 1.1, (a4, b5), SC_S, lf=.8, act=scroll_act)
slam('INFINITE SCROLL', 540, 140, wt(4, 'infinite'), (wt(4, 'infinite'), b4), size=88)
DES_S = .62; DES_X, DES_Y = -6, ART_MAX_Y - 10 - 687 * DES_S
t_guilty = wt(5, 'guilty')
DES_KEYS = {'proud': ('designer_proud', 1, 1, 0), 'antic': ('designer_proud', 1.03, .95, 1.5),
            'over': ('designer_guilty', .97, 1.05, -2), 'guilty': ('designer_guilty', 1, 1, 0),
            'p_antic': ('designer_proud', 1.02, .96, 0), 'p_up': ('designer_proud', .97, 1.05, -1.5)}
# the designer acts on the words: a proud puff on his name, proud -> guilty on 'guilty' (held to the end of the beat)
DES_TRACK = acting_track(speech_beats([w for w in WORDS if st(4) <= w['start'] < en(5)],
                                      {'proud': Gesture(['p_antic', 'p_up', 'proud'], [.1, .12]),
                                       'guilty': Gesture(['antic', 'over', 'guilty'], [.1, .12])},
                                      'proud', lexicon={'proud': ['aza'], 'guilty': ['guilty']}, min_gap=1.0, hold=30))
def designer(dst, im, t, it):
    fr = int(round(t * FPS))
    if it.prog(t) < 1: over(dst, im, it.x, it.y); LOG.mark(fr, 'designer', 'drawing-on', it.x, it.y, life=True); return
    key, tl, g = DES_TRACK(t); name, ksx, ksy, krot = DES_KEYS[key]
    gg = boil(rgba(name, DES_S), t, .9, seed=11 if 'guilty' in name else 12)
    sx, sy = 1, 1
    b = breathe(t, .5, .008); rot = krot + (g.wobble(tl) if g else 0)
    xf(dst, gg, gg.shape[1] / 2, gg.shape[0], it.x + gg.shape[1] / 2, it.y + gg.shape[0], sx * ksx * b, sy * ksy / b, rot)
    LOG.mark(fr, 'designer', key, it.x, it.y, life=True)
draw('designer_proud', DES_X, DES_Y, wt(4, 'designer') - .45, .9, (a4, b5), DES_S, lf=.8, act=designer)
write('2006', 50, DES_Y - 250, wt(4, 'two'), (a4, b5), size=110, color=ACC, dur=.5)
write('the designer', 50, DES_Y - 110, wt(4, 'aza'), (a4, b5), size=60, f=F_HAND, dur=.6)
t_nob, t_stp = wt(5, 'bottom'), wt(5, 'stop')
STOPL = rgba('stop_line', (STRIP_R - STRIP_L + 170) / 1248)
VIEW_LAG = 300
def cam_tall_y(t):
    """board y of the frame top while chasing the bottom of the scroll"""
    t_up = wt(5, 'raskin') - .2
    follow = lambda tt: min(max(0.0, SC_BOT + grow_len(tt) - ART_MAX_Y + 60), SET_H - H)
    if t < t_up: return follow(t) * ease((t - t_grow + .2) / 1.0) if t > t_grow - .2 else 0.0
    y0 = follow(t_up); return y0 * (1 - ease((t - t_up) / .9))
Y_LINE = None
def stopline(dst, t):
    global Y_LINE
    if t < t_nob - .05: return
    if Y_LINE is None: Y_LINE = SC_BOT + grow_len(t_nob) - 140
    u = clamp01((t - t_nob + .05) / .45); w = int(STOPL.shape[1] * u)
    er = clamp01((t - t_stp - .05) / .6)
    if w > 4:
        part = STOPL[:, :w].copy()
        if er > 0: part = write_on(part, 1 - er)
        over(dst, part, SC_X + STRIP_L - 85, Y_LINE)
    ty = cam_tall_y(t)
    txt = text_img('STOP?', ImageFont.truetype(F_MARK, 84), INK)
    if t > t_nob + .3: over(dst, write_on(txt, clamp01((t - t_nob - .3) / .4)), 60, Y_LINE + 40, alpha=1 - er)
    nb = text_img('NO BOTTOM', ImageFont.truetype(F_MARK, 66), ACC)
    over(dst, write_on(nb, clamp01((t - t_nob + .25) / .5)), 28, Y_LINE - 160)
sprite((a5, wt(5, 'raskin') + .2), stopline)
NEWP = text_img('new posts load...', ImageFont.truetype(F_HAND, 58), INK)
def newposts(dst, t):                                       # v3: rides with the tilt so the left side stays alive during the chase
    t0 = wt(4, 'new')
    if t < t0 or t >= t_nob - .1: return
    y = cam_tall_y(t) + 760; a = 1 - clamp01((t - t_nob + .35) / .25)
    over(dst, write_on(NEWP, clamp01((t - t0) / .7)), 34, y, alpha=a)
    sp = np.zeros((90, 90, 4), np.uint8); ang = (t * 420) % 360
    cv2.ellipse(sp, (45, 45), (32, 32), 0, ang, ang + 285, (255, 74, 28, 255), 8, cv2.LINE_AA)
    over(dst, sp.astype(np.float32), 180, y + 100, alpha=a * clamp01((t - t0 - .5) / .2))
sprite((a4, b5), newposts)
SFX += [('unroll', t_grow, b5), ('erase', t_stp, t_stp + .6), ('pop', t_guilty, t_guilty + .3)]

# --- s06 takeaway -------------------------------------------------------------------------------------
a6, b6 = st(6), en(6)
slam('TRY THIS', 540, 140, a6 + .15, (a6 + .15, b6), size=104, color='#FF4A1C')
t_dec, t_set, t_close, t_rings = wt(6, 'decide'), wt(6, 'set'), wt(6, 'close'), wt(6, 'rings')
write('1. decide what you came for', 60, 250, t_dec - .1, (a6, b6), size=72, f=F_HAND, dur=.9)
mark('mark_tick', 965, 290, 100, t_dec + .95, .3, (a6, b6))
write('2. set a timer', 60, 360, t_set - .1, (a6, b6), size=72, f=F_HAND, dur=.6)
write('3. close the app', 60, 470, t_close - .2, (a6, b6), size=72, f=F_HAND, dur=.6)
AL_S = .86; t_rg = t_close - .1
def alarm_act(dst, im, t, it):
    if it.prog(t) < 1: over(dst, im, it.x, it.y); return
    if t >= t_rg:
        r = boil(rgba('alarm_ring', AL_S), t, .9, seed=5); u = t - t_rg
        sh = 7 * math.sin(u * 55) * math.exp(-.6 * u); hop = -10 * abs(math.sin(u * 27)) * math.exp(-.6 * u)
        xf(dst, r, r.shape[1] / 2, r.shape[0], it.x + r.shape[1] / 2, it.y + r.shape[0] + hop, 1, 1, sh)
    else:
        tick = 2.2 * math.sin(t * 2 * math.pi * 2)
        xf(dst, im, im.shape[1] / 2, im.shape[0], it.x + im.shape[1] / 2, it.y + im.shape[0], 1, 1, tick)
draw('alarm', 1040 - 616 * AL_S, ART_MAX_Y - 10 - 707 * AL_S, t_set + .05, .8, (a6, b6), AL_S, lf=.75, act=alarm_act)
P6S = 1.0; t_off = t_rings
def phone6(dst, im, t, it):
    if it.prog(t) < 1: over(dst, im, it.x, it.y); return
    if t >= t_off:
        o = boil(rgba('phone_off', P6S), t, .9, seed=9); sx, sy = pop(t, t_off, .35, .2)
        xf(dst, o, o.shape[1] / 2, o.shape[0], it.x + o.shape[1] / 2, it.y + o.shape[0], sx, sy)
        if t < t_off + .25:                                           # screen-off flash
            g = np.zeros((50, 380, 4), np.float32); g[..., :3] = 255; g[..., 3] = 255 * (1 - (t - t_off) / .25)
            gx, gy = it.x + im.shape[1] / 2 - 190, it.y + im.shape[0] / 2 - 25; over(dst, g, gx, gy)
    else:
        dy = -6 * abs(math.sin(t * 9)) if t > wt(6, 'and') else 0              # buzzing with the feed
        over(dst, im, it.x, it.y + dy)
draw('phone_feed', 70, ART_MAX_Y - 10 - 690 * P6S, a6 + .5, .7, (a6, b6), P6S, lf=.85, act=phone6)
SFX += [('tick', t_set + .9, t_rg), ('ring', t_rg, t_rg + 1.2), ('click', t_off, t_off + .2)]

# --- s07 tease + end card ---------------------------------------------------------------------------
a7, b7 = st(7), en(7)
t_end = wt(7, 'ignore', end=True) + .25
slam('NEXT TIME', 540, 140, a7 + .15, (a7 + .15, t_end), size=100)
AP_S = 1.05; AP = rgba('app_dot', AP_S); AP_X, AP_Y = 540 - AP.shape[1] / 2 - 40, 290
BADGE = rgba('app_dot', AP_S)[int(10 * AP_S):int(215 * AP_S), int(336 * AP_S):int(540 * AP_S)].copy()
BC = (AP_X + 438 * AP_S, AP_Y + 112 * AP_S)
draw('app_dot', AP_X, AP_Y, a7 + .1, .8, (a7, t_end), AP_S, lf=.7)
def badge(dst, t):
    t_red = wt(7, 'red')
    if t < t_red - .2 or t >= t_end: return
    g = 1 + .35 * back((t - t_red + .2) / .5) + .07 * math.sin((t - t_red) * 10)
    xf(dst, BADGE, BADGE.shape[1] / 2, BADGE.shape[0] / 2, BC[0], BC[1], g, g)
sprite((a7, b7), badge)
HRS = .78; HR = rgba('hand_reach', HRS)
def reach(dst, t):
    t0 = wt(7, 'hard') - .35
    if t < t0 or t >= t_end: return
    u = ease(min(1, (t - t0) / .65)); tx, ty = BC[0] + 40, BC[1] + 70
    over(dst, HR, tx - 11 * HRS + 460 * (1 - u), ty - 2 * HRS + 300 * (1 - u))
sprite((a7, b7), reach)
write('the red dot', 540, 960, wt(7, 'red') - .1, (wt(7, 'red') - .1, t_end), size=80, color=ACC, center=True, dur=.6)
write('Dr. Swapnil Agrawal', 540, 600, t_end + .1, (t_end, b7 + 1), size=84, center=True, dur=1.4)
write("Swap's AI World", 540, 750, t_end + 1.5, (t_end, b7 + 1), size=66, f=F_HAND, center=True, dur=.7)
END_PG = .5
def end_pigeon(dst, im, t, it):                           # the pigeon signs off: content, then a little peck
    if it.prog(t) < 1: over(dst, im, it.x, it.y); return
    name = 'pigeon_peck' if 0 <= (t - it.t1) % 1.6 < .25 else 'pigeon_content'
    g = boil(rgba(name, END_PG), t, .9, seed=41); b = breathe(t, .8, .015)
    xf(dst, g, 380 * END_PG, 660 * END_PG, it.x + 380 * END_PG, it.y + 660 * END_PG, b, 1 / b)
    LOG.mark(int(round(t * FPS)), 'pigeon_end', name, it.x, it.y, life=True)
draw('pigeon_content', 540 - 430 * END_PG, ART_MAX_Y - 10 - 663 * END_PG, t_end + .4, .9, (t_end, b7 + 1), END_PG, lf=.7, act=end_pigeon)
SFX += [('whoosh', wt(7, 'hard') - .35, wt(7, 'hard') + .3), ('pop', wt(7, 'red') - .2, wt(7, 'red') + .1)]

# ------------------------------------------------------------------ layer order fix-ups
# the scrolling hand: its back half renders BEFORE the phone item, its thumb AFTER the phone + feed
PRE = [((a0, b0), thumb0_back), ((a3, b3), thumb3_back)]
SPRITES = [s for s in SPRITES if s[1] not in (thumb0_back, thumb3_back)]
POST = [((a0, b0), reels), ((a0, b0), lever), ((a0, b0), thumb0_front), ((a3, b3), thumb3_front)]
SPRITES = [s for s in SPRITES if s[1] not in (reels, lever)]


# ------------------------------------------------------------------ camera + transitions
SET_H = 4200
def cam(t):
    """(cx, cy, zoom, ty): board point (cx, cy) shows at screen (540, 600) (ty = tall-set tilt)."""
    if t < en(0):
        z = 1 + .05 * ease((t - t_lever + .4) / .5) * (1 - ease((t - t_lever - .9) / .4)); return PE0 + 20, 90 + 560 / z, z, 0
    if t < en(1):
        return 540, 600, 1 + .06 * ease((t - wt(1, 'tested') + .3) / 1.5), 0
    if t < en(2):
        if t > t_kept - .3:
            u = ease((t - t_kept + .3) / .8); return 540, 930 + 30 * u, 1.05 + .04 * u, 0
        # v3: while only the fixed row exists the camera frames it in the middle of the art area (no empty bottom),
        # then tilts down onto the random row as it is drawn
        u = ease((t - t_rand + .5) / .7); z0 = 1.06 + .03 * ease((t - st(2)) / 5.0)
        return 535 + 5 * u, 584 + 346 * u, z0 + (1.05 - z0) * u, 0
    if t < en(3):
        z = 1 + .07 * ease((t - t_gold + .2) / .4) * (1 - ease((t - t_gold - 1.3) / .6)); return 505, 620, z, 0
    if t < en(5): return 540, 600, 1.0, cam_tall_y(t)
    if t < en(6): return 540, 600, 1 + .05 * ease((t - t_close + .3) / .6), 0
    return BC[0] if t < t_end else 540, 600, 1 + .06 * ease((t - wt(7, 'hard') + .3) / .8) if t < t_end else 1.0, 0

PANS = [(en(0), 'left'), (en(1), 'up'), (en(2), 'left'), (en(3), 'down'), (en(5), 'left'), (en(6), 'up')]
PAN_D = .34
BG_TALL = None; BG_S02 = None


def scene(t):
    global BG_TALL, BG_S02
    tall = st(4) <= t < en(5)
    if tall:
        if BG_TALL is None: BG_TALL = board(SET_H)
        im = BG_TALL.copy()
    elif st(2) <= t < en(2):
        if BG_S02 is None: BG_S02 = board(H + 2 * S02_DY)
        im = BG_S02.copy()
    else: im = BG.copy()
    for (a, b), fn in PRE:
        if a <= t < b: fn(im, t)
    for it in ITEMS:
        if it.show[0] <= t < it.show[1]: it.render(im, t)
    for (a, b), fn in SPRITES:
        if a <= t < b: fn(im, t)
    for (a, b), fn in POST:
        if a <= t < b: fn(im, t)
    PATH.draw(im, t)
    cx, cy, z, ty = cam(t)
    s02 = st(2) <= t < en(2)                       # v3: the schedules beat is framed on its own taller board
    cx = min(max(cx, 540 / z), W - 540 / z)
    if not s02: cy = min(max(cy, 600 / z), H - 1320 / z)
    if tall: M = np.array([[1, 0, 0], [0, 1, -ty]], np.float32)
    else: M = np.array([[z, 0, 540 - z * cx], [0, z, 600 - z * cy]], np.float32)
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if tall:                                       # the endless sheet fades into the board above the caption band
        clean = cv2.warpAffine(BG_TALL, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        r = np.clip((np.arange(H, dtype=np.float32) - (ART_MAX_Y - 40)) / 80, 0, 1)[:, None, None]
        out = (out * (1 - r) + clean * r).astype(np.uint8)
    return out


def frame(t):
    for c, d in PANS:                                  # camera pans across the board from one beat to the next
        if c - PAN_D / 2 <= t < c + PAN_D / 2:
            u = ease((t - c + PAN_D / 2) / PAN_D)
            A = scene(min(t, c - 1.0 / FPS)); B = scene(max(t, c))
            k = int(70 * math.sin(math.pi * u)) * 2 + 1
            if d in ('left', 'right'):
                sgn = 1 if d == 'left' else -1; off = int(W * u) * sgn
                out = np.zeros_like(A)
                if sgn > 0: out[:, :W - off] = A[:, off:]; out[:, W - off:] = B[:, :off]
                else: out[:, -off:] = A[:, :W + off]; out[:, :-off] = B[:, W + off:]
                return cv2.blur(out, (k, 1)) if k > 1 else out
            sgn = 1 if d == 'down' else -1; off = int(H * u)
            out = np.zeros_like(A)
            if sgn > 0: out[:H - off] = A[off:]; out[H - off:] = B[:off]
            else: out[off:] = A[:H - off]; out[:off] = B[H - off:]
            return cv2.blur(out, (1, k)) if k > 1 else out
    return scene(t)


SEGS = [(it.t0, it.t1, (lambda it_: (lambda t: it_.tip(t)))(it)) for it in ITEMS if it.hand and it.t1 > it.t0]
HAND = Hand('marker-wheatish', seed=3, size=.34, frame_h=1150)
PATH = HandPath(HAND, SEGS, glide=.7)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'stills':
        os.makedirs(f'{PRJ}/shots', exist_ok=True)
        for a in sys.argv[2:]:
            t = float(a); Image.fromarray(frame(t)).save(f'{PRJ}/shots/t_{t:05.2f}.png'); print('still', t)
    elif cmd == 'frames':
        f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        encode((frame(i / FPS) for i in range(f0, f1)), out, W, H, FPS); print('wrote', out, f0, f1)
        os.makedirs(f'{PRJ}/motion', exist_ok=True); LOG.save(f'{PRJ}/motion/motion_{f0:05d}.json')   # merged into motion.json after the chunks
    elif cmd == 'events':
        json.dump(sorted(SFX, key=lambda e: e[1]), open(f'{PRJ}/sfx_events.json', 'w'), indent=0); print(len(SFX), 'events')
