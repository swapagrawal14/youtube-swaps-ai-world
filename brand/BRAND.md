# BRAND: Swap's AI World

The look every video shares. Values are taken from Short #1 (`episodes/001-why-you-cant-stop-scrolling/`), the approved reference.
Each video still gets its **own** visual idea and 4 to 6 marker colours; what stays fixed is the board, the ink, the hero accent, the type and the caption style.

<p>
  <img src="frames/frame_03_9s.jpg" width="24%" alt="hook: the phone has become a slot machine">
  <img src="frames/frame_17_6s.jpg" width="24%" alt="fixed vs random reward pigeons">
  <img src="frames/frame_23_9s.jpg" width="24%" alt="the gold post lands in the feed">
  <img src="frames/frame_48_8s.jpg" width="24%" alt="takeaway: try this">
</p>

Style reference frames (real frames from the final Short #1, captions burned in): `frames/frame_03_9s.jpg` (hook, slot machine), `frame_17_6s.jpg` (pigeon experiment, red ring), `frame_23_9s.jpg` (feed + GOLD), `frame_48_8s.jpg` (takeaway).

---

## 1. Board
| Element | Value |
|---|---|
| Paper | `#FCFCFB` near-white whiteboard (engine `whiteboard-pro` style, paper override) |
| Grid | `#DCE3EA` light blue-grey, **40 px** squares, softly blurred, ~55% strength |
| Feel | clean, faint marker ghosting, soft daylight; matches the channel banner and logo |

## 2. Palette (Short #1)
| Role | Hex | Use |
|---|---|---|
| Black ink | `#111111` | All line art, labels, caption outline |
| **Red-orange (hero accent)** | **`#FF4A1C`** | The notification dot from her logo. The ONE thing to notice: key word, the dot, the pecking key, the ring. Sparingly |
| Teal | `#2A9D8F` | Secondary objects (alarm clock, app icon), calm/"good" side |
| Mustard | `#F2B544` (label ink variant `#D6961E`) | Gold post, highlights, warm fills |
| Sky blue | `#5DADE2` | Phone UI, cool fills, pigeons' sheen |
| Warm grey | `#B9AFA4` (approx., sampled from the art) | Metal, "boring" posts, shading, the lab box |
| Skin | natural wheatish | Hands and characters (matches the wheatish drawing hand) |

Per video: keep ink + red-orange, then pick 2 to 4 more marker colours that fit that video's idea. Red-orange must remain the only hot accent.

## 3. Type
| Use | Font | Source / licence |
|---|---|---|
| Hook words, titles, labels (slam-squash on, then underlined by the hand) | **Permanent Marker** | Google Fonts, SIL Open Font License 1.1. Ships with the engine: `engine/handdrawn/fonts/PermanentMarker-400-normal.ttf` |
| Small notes, steps | **Patrick Hand** | Google Fonts, SIL OFL 1.1. `engine/handdrawn/fonts/PatrickHand-400-normal.ttf` |
| Captions | **Fredoka** (Bold) | Google Fonts, SIL OFL 1.1. `engine/fonts/fredoka.ttf` |
| Contact sheets only (not in video) | Inter 500/800 | Google Fonts, SIL OFL 1.1. `engine/handdrawn/fonts/` |

Fonts are **not bundled** in this repo; they come with the engine (`scripts/setup.sh`). On-screen text is always rendered in code, never by an image model.

## 4. Captions (karaoke-sweep), exact ASS values
```
PlayResX 1080, PlayResY 1920
Style: karaoke-sweep, Fredoka, 96 px, Bold
  PrimaryColour   &H001C4AFF  -> #FF4A1C (word fills red-orange as it is spoken)
  SecondaryColour &H00FFFFFF  -> white (word before it is spoken)
  OutlineColour   &H00111111  -> #111111, Outline 9, Shadow 0, BorderStyle 1
  Alignment 2 (bottom centre), MarginL 100, MarginR 100, MarginV 395
  Per line: {\fad(120,80)} + {\kf..} word sweeps
```
Short 1 to 2 line chunks (max 2 lines), word-by-word sweep. Uses the engine's `karaoke-sweep` caption preset (`look.captions_preset` in project.json).

## 5. Safe zones: Shorts 1080x1920
```
y    0 - 240   top: keep clear of real art detail (Shorts title/search overlay); titles may sit from ~y 30
y  240 - 1280  ART ZONE: fill it. All drawings live here (ART_MAX_Y = 1280 in render.py)
y 1300 - 1525  CAPTION BAND (~68-80% of height): captions only, never art under them
y 1525 - 1920  bottom: Shorts UI (channel name, description, audio). Nothing important
x 960 - 1080   right side: like/comment/share/remix buttons (roughly y 900-1700). Keep faces, key words and the red-orange hero out of it
x 0 - 60       left edge margin
```
Rule: captions never cover the key drawing, and the art fills the art zone (no thin strip floating in white).

## 6. Motion and sound signature
- Hand: photographic marker hand, wheatish (`Hand('marker-wheatish')`), inks then colours (`DrawOn.pro`).
- Titles: `slam-squash`. Camera: push-ins on reveals, whip-pan or tilt between every beat.
- SFX: procedural marker squeaks, pops, ticks, swipes, whooshes (no sample files). Music: one light lo-fi bed from the engine's `scripts/music.py`, ducked, `music_gain` ~0.13. Loudness -14 LUFS, -3 dBTP.

## 7. End card
"Dr. Swapnil Agrawal" + "Swap's AI World". Nothing else: no tool, AI or "made with" credit.

---
© Dr. Swapnil Agrawal. Brand, art and frames are all rights reserved (see `../LICENSE`).
