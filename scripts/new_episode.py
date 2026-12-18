#!/usr/bin/env python3
"""Scaffold a new episode folder from templates/.
  python3 scripts/new_episode.py 2 "Why red notification dots feel like slot machines"
  python3 scripts/new_episode.py 002 "..." --slug red-notification-dots
-> episodes/002-why-red-notification-dots-feel-like-slot-machines/ with PLAN.md, SCRIPT.md, FACTS.md, LOOK_SHEET.md,
   STORYBOARD_REVIEW.md, UPLOAD.md, img/ and raw/. Fills {{NUM}} and {{TITLE}}. Never overwrites an existing folder.
Then copy the engine-facing scripts you need from episodes/001-*/ (render.py, prep.py, sb.py, contact.py, build_sfx.py,
make_covers.py, tts_words.py) and rewrite them for the new video: same mechanics, a fresh composition."""
import argparse, os, re, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TPL = os.path.join(REPO, 'templates')
FILES = ['SCRIPT.md', 'FACTS.md', 'LOOK_SHEET.md', 'STORYBOARD_REVIEW.md', 'UPLOAD.md']

PLAN = """# PLAN: Short #{{NUM}} {{TITLE}} (Swap's AI World)

Status: in progress (update topics/TOPICS.md too)

## Pipeline (AGENTS.md section 9), tick as you go
- [ ] engine pulled (`bash scripts/setup.sh`), engine AGENTS.md read, its self-check passed
- [ ] 3 hook treatments, pick marked (SCRIPT.md)
- [ ] look sheet + one sample frame (LOOK_SHEET.md)
- [ ] script, 130-150 words (SCRIPT.md) + FACTS.md with sources
- [ ] voiceover (CARTESIA_VOICE_ID from env) -> timing -> lint
- [ ] animation_plan.json passes engine/scripts/anim_plan.py
- [ ] assets (raster only, cut out per prep.py method)
- [ ] storyboard stills from the real renderer + STORYBOARD_REVIEW.md, all fixed
- [ ] STOP: her yes on the storyboard
- [ ] full render -> music, SFX, captions -> motion_qa -> finish.py SHIPPABLE
- [ ] covers (2), UPLOAD.md filled, delivered in one message

## Decisions and notes
"""


def slugify(s):
    s = re.sub(r"['\u2019]", '', s.lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:60].strip('-')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('num', help='episode number, e.g. 2 or 002')
    ap.add_argument('title', help='topic / working title')
    ap.add_argument('--slug', help='folder slug (default: from the title)')
    a = ap.parse_args()
    if not a.num.isdigit():
        sys.exit('num must be a number')
    num = f'{int(a.num):03d}'
    slug = slugify(a.slug or a.title)
    if not slug:
        sys.exit('could not make a slug from that title; pass --slug')
    eps = os.path.join(REPO, 'episodes')
    clash = [d for d in os.listdir(eps) if d.startswith(num + '-')] if os.path.isdir(eps) else []
    if clash:
        sys.exit(f'episode {num} already exists: episodes/{clash[0]}')
    out = os.path.join(eps, f'{num}-{slug}')
    os.makedirs(os.path.join(out, 'img')); os.makedirs(os.path.join(out, 'raw'))
    fill = lambda s: s.replace('{{NUM}}', str(int(num))).replace('{{TITLE}}', a.title)
    open(os.path.join(out, 'PLAN.md'), 'w').write(fill(PLAN))
    for f in FILES:
        open(os.path.join(out, f), 'w').write(fill(open(os.path.join(TPL, f)).read()))
    open(os.path.join(out, 'raw', '.gitkeep'), 'w').close()
    print(f'created episodes/{num}-{slug}/')
    for f in ['PLAN.md'] + FILES + ['img/', 'raw/']:
        print('  ', f)
    print('Next: fill SCRIPT.md (3 hooks) and LOOK_SHEET.md, and set this topic to "in progress" in topics/TOPICS.md.')


if __name__ == '__main__':
    main()
