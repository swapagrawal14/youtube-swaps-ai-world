"""SFX bus for the Short: subtle marker squeaks on every draw/write, pops on reveals, the action sounds, a soft whoosh on
each whip-pan. Procedural (motion2d/sfx.py + a marker squeak made here): no sample files, no licences.
  python3 build_sfx.py  -> sfx/sfx_bus.wav (48 kHz stereo, full length), mixed by scripts/mix.py via project.json "sfx"."""
import os, sys, json, wave
import numpy as np
PRJ = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.environ.get('VDS_ENGINE') or os.path.join(PRJ, '..', '..', 'engine'))  # the engine: video-director-skill (scripts/setup.sh puts it in ./engine)
sys.path.insert(0, os.path.join(ROOT, 'motion2d'))
import sfx as FX
SR = FX.SR; T = json.load(open(f'{PRJ}/timing.json')); D = T['duration']
EV = json.load(open(f'{PRJ}/sfx_events.json'))
rng = np.random.default_rng(11)
bus = np.zeros(int((D + 1) * SR), np.float32)
def add(sig, at, g):
    i = int(at * SR)
    if i < 0 or i >= len(bus): return
    L = min(len(sig), len(bus) - i); bus[i:i + L] += sig[:L].astype(np.float32) * g
def band(n, lo, hi):
    x = rng.standard_normal(n)
    a = np.convolve(x, np.ones(max(1, SR // hi)) / max(1, SR // hi), 'same'); b = np.convolve(x, np.ones(max(1, SR // lo)) / max(1, SR // lo), 'same')
    return a - b
def squeak(sec):
    """felt-tip on a whiteboard: band-limited hiss, stroke rhythm ~5 Hz, little squeal partial"""
    n = int(sec * SR); t = np.arange(n) / SR
    strokes = np.clip(np.sin(2 * np.pi * (4.2 + rng.random()) * t + rng.random() * 6), 0, 1) ** .6
    env = strokes * np.minimum(1, t / .03) * np.minimum(1, (sec - t) / .05)
    f = 1900 + 500 * np.sin(2 * np.pi * 3 * t + rng.random() * 6)
    sq = np.sin(2 * np.pi * np.cumsum(f) / SR) * .25
    return (band(n, 1800, 6000) * 1.4 + sq) * env
def clunk(): t = np.arange(int(.18 * SR)) / SR; return (np.sin(2 * np.pi * 110 * t) * np.exp(-t * 30) + rng.standard_normal(len(t)) * .3 * np.exp(-t * 80)) * .35
G = dict(squeak=.10, pop=.55, tick=.35, plip=.45, slide=.55, whoosh=.32, ding=.7, scrub=1.0, click=.7, ring=1.0, rustle=.6, slap=.35, boing=.4)
last_peck = -9
for name, a, b in EV:
    if name in ('draw', 'write', 'mark'): add(squeak(min(1.2, max(.2, b - a))), a, G['squeak'] * (.8 if name == 'write' else 1))
    elif name == 'slam': add(FX.slap(), a, G['slap']); add(FX.pop(), a + .02, .3)
    elif name == 'pop': add(FX.pop(), a, G['pop'])
    elif name == 'peck':
        if a - last_peck >= .2: add(FX.tick(), a, G['tick']); last_peck = a
    elif name == 'seed': add(FX.plip(), a, G['plip'])
    elif name in ('swipe', 'pull'): add(FX.slide(), a, G['slide'])
    elif name == 'lever': add(FX.scratch(), a, .5); add(clunk(), b - .1, 1)
    elif name == 'reels':
        k = a
        while k < b: add(FX.tick(), k, .25); k += .055
    elif name == 'stop':
        for j in range(3): add(clunk(), a + .32 * j, .9)
    elif name == 'ding': add(FX.ding(), a, G['ding'])
    elif name == 'unroll': add(FX.rustle(min(3.0, b - a)), a, G['rustle'])
    elif name == 'erase': add(FX.scrub(b - a), a, G['scrub'])
    elif name == 'tick':
        k = a
        while k < b: add(FX.tick(), k, .45); k += .5
    elif name == 'ring':
        k = a
        while k < b: add(FX.ring(), k, G['ring']); k += .5
    elif name == 'click': add(FX.click(), a, G['click'])
    elif name == 'whoosh': add(FX.whoosh(), a, G['whoosh'])
for c in [T['scenes'][i]['t'] + T['scenes'][i]['d'] for i in (0, 1, 2, 3, 5, 6)]:   # whip-pans
    add(FX.whoosh(), c - .2, G['whoosh'])
bus = bus[:int(D * SR)]
pk = np.abs(bus).max(); bus = bus / max(1, pk / .9)
os.makedirs(f'{PRJ}/sfx', exist_ok=True)
st = np.repeat((bus * 32767).astype(np.int16)[:, None], 2, 1)
with wave.open(f'{PRJ}/sfx/sfx_bus.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('sfx_bus.wav', round(D, 2), 's, peak', round(float(pk), 3), len(EV), 'events')
