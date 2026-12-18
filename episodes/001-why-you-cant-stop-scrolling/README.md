# Episode 001: Why You Can't Stop Scrolling (Short #1)

**Status:** done 2026-12-18 · SHIPPABLE · 1080x1920, 24 fps, 56.5 s, -14 LUFS / -3 dBTP · by **Dr. Swapnil Agrawal**

<p>
  <img src="contact_sheet_v2.jpg" width="62%" alt="storyboard contact sheet v2">
  <img src="cover_B_pigeon.png" width="18%" alt="cover B: YOU'RE THE PIGEON (pick)">
  <img src="cover_A_rigged.png" width="18%" alt="cover A: YOUR FEED IS RIGGED">
</p>

The worked example for the channel. It is a **quality bar, not a template**: the next video copies the mechanics (scripts, gates, packaging), never the compositions (slot machine, pigeons, scroll).

## The video in one line
Pull-to-refresh is a slot machine lever: Skinner's pigeons kept pecking hardest when food came unpredictably, your feed works the same way, and infinite scroll removed the natural place to stop, so put it back (decide, set a timer, close the app). Teases #2, the red notification dot.

## What's here
| File | What it is |
|---|---|
| `PLAN.md` | Hook treatments (pick marked), look sheet, version notes (v2, v3) |
| `FACTS.md` | Every claim with sources, and what was left out on purpose |
| `UPLOAD.md` | The delivered package: covers, 3 titles, description, tags, pinned comment, IST upload time |
| `make_project.py` | Writes the base `project.json` (scenes: VO + on-screen action + chapter, and the look block). **Don't rerun on this episode**: the committed `project.json` has later hand edits (sfx, music_gain, burn_captions) |
| `project.json` | The project: look, scenes, sfx, music, captions. No voice id (it comes from `CARTESIA_VOICE_ID`) |
| `tts_words.py` | Cartesia VO per scene with word timestamps -> `vo/` (gitignored). Needs `CARTESIA_API_KEY` + `CARTESIA_VOICE_ID` in the env |
| `timing.json`, `words.json` | Scene timing and word times from the approved VO (what render.py and captions key off) |
| `animation_plan.json` | Method per shot; passes `engine/scripts/anim_plan.py` |
| `prep.py` | Cut-out step: `raw/` generated illustrations on white -> `img/` RGBA layers + `img/geometry.json` (phone screen, reel windows). `raw/` is not committed (26 MB); `img/` already holds the result |
| `img/` | The cut-out raster art (PNG). No SVG |
| `render.py` | The whiteboard-pro renderer for this Short (hand inks then colours, acting, camera, SFX cues, motion log) |
| `sb.py`, `contact.py` | Storyboard stills from the real renderer with captions burned in, and the contact sheet |
| `captions.ass` | Karaoke-sweep captions (values in `brand/BRAND.md`) |
| `sfx_events.json`, `build_sfx.py` | SFX cue list from the renderer, and the procedural SFX bus (no sample files) |
| `make_covers.py` | The two 9:16 covers from the video's own art |
| `contact_sheet_v2.jpg`, `cover_A_rigged.png`, `cover_B_pigeon.png` | Storyboard sheet and covers (B is the pick) |

Not in git (see `.gitignore`): the final MP4 (48 MB), `vo/` WAVs, `chunks/`, `video_only.mp4`, `final_audio.wav`, `music.wav`, `sfx/`, `motion/`, `raw/`, backups.

## Paths
All scripts resolve the engine as `$VDS_ENGINE`, else `<repo>/engine` (where `scripts/setup.sh` clones it). They `chdir` into this folder themselves (except `render.py`/`build_sfx.py`, which use absolute paths built from their own location), so you can call them from anywhere. Fonts come from `engine/handdrawn/fonts` and `engine/fonts`. `sb.py` writes a review strip to `/tmp/sb_strip.jpg` and `make_covers.py` a preview to `/tmp/covers_preview.jpg`.

## How it was built (rebuild commands)
From the repo root, after `bash scripts/setup.sh` (and `export VDS_ENGINE=...` if the engine is elsewhere):
```bash
E=episodes/001-why-you-cant-stop-scrolling
python3 $E/tts_words.py                      # VO (needs CARTESIA_API_KEY, CARTESIA_VOICE_ID); then build timing/words with the engine's scripts
python3 engine/scripts/lint.py $E
python3 engine/scripts/anim_plan.py $E
python3 $E/prep.py                           # only if you have raw/
python3 $E/sb.py 1.6 3.9 6.4 7.9 11.6 17.6 22.6 23.9 32.9 35.4 38.7 41.8 47.2 48.8 52.9 56.4
python3 $E/contact.py                        # -> contact_sheet_v2.jpg   ... STOP for her yes
python3 $E/render.py frames 0 170 $E/chunks/c000.mp4   # render in frame chunks (0..1357), concat -> video_only.mp4; merge motion/*.json -> motion.json
python3 $E/render.py events                  # -> sfx_events.json
python3 $E/build_sfx.py                      # -> sfx/sfx_bus.wav
python3 engine/scripts/music.py $E lofi      # -> music.wav
python3 engine/scripts/mix.py $E             # -> final_audio.wav (-14 LUFS)
python3 engine/scripts/mux.py $E yt01_cant_stop_scrolling.mp4    # burns captions.ass
python3 engine/scripts/motion_qa.py $E/yt01_cant_stop_scrolling.mp4 --check --motion $E/motion.json
python3 engine/scripts/finish.py $E $E/yt01_cant_stop_scrolling.mp4 $E/captions.ass   # must print SHIPPABLE
python3 $E/make_covers.py
```
Verified on 2026-12-18 against engine `b053037`: `render.py stills`, `sb.py` and `make_covers.py` run from this folder, and `make_covers.py` reproduces both committed covers pixel for pixel. Check the engine's own usage lines (`head` of each script) if a flag changed.

## Lessons learned (read before the next video)
1. **v1 was rejected: too basic and single-palette.** Plain black line art with one accent looked like clip art and a slideshow, below the studio bar. v2 rebuilt every picture as a **detailed, full-colour generated marker illustration** (raster, cut out by `prep.py`), drawn in ink by the hand and then **coloured in**, with a 5-colour marker palette and red-orange kept as the only hot accent.
2. **Fill the 9:16 frame (v3).** In v2 the art sat too small, a strip floating in white. v3 scaled the art ~1.3x and recomposed every beat to fill **y 240 to 1280**, and moved the captions down to **y ~1300 to 1525** (MarginV 395, 96 px), above the Shorts UI. Plan the composition for the tall frame from the start.
3. **Captions never cover art.** Hard line `ART_MAX_Y = 1280` in `render.py`; nothing is drawn under the caption band.
4. **Objects must act, not just appear.** The phone becomes a slot machine and the lever yanks; pigeons lunge, eat, rest, go frantic; the scroll grows faster than the camera can chase it; the designer goes proud to guilty. Every beat has a whip-pan or tilt.
5. **Clean the cut-outs.** Loose rivets next to the key panel had to be masked at load; the gold post was hidden until the swipe that lands it, so the reveal isn't spoiled. Review every still for leftovers.
6. **Pose sets share one crop box** in `prep.py` so a character's states (pigeon alert / peck / content / frantic) stay registered when they swap.
7. **Facts: hedge and leave out.** "Widely credited to Aza Raskin" because others also claim infinite scroll; the on-screen "every 5th peck" is labelled illustrative; dopamine numbers, screen-time stats and the "bottomless soup bowl" study were left out on purpose.
8. **The end tease sets the next topic.** It promises the red notification dot, so #2 should pay that off.

---
© Dr. Swapnil Agrawal. Art, covers and frames: all rights reserved. Code: MIT (see `../../LICENSE`).
