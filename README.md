<h1 align="center">✏️ Swap's AI World: YouTube Studio</h1>

<p align="center">
  <b>We decode the hidden psychology, secret algorithms, and AI mechanics behind the apps you use every day.</b><br>
  The studio kit for <a href="https://www.youtube.com/@swap_agrawal">Swap's AI World (@swap_agrawal)</a> by <b>Dr. Swapnil Agrawal</b>,
  written so <i>any</i> AI coding agent can pick it up and make on-brand whiteboard explainer Shorts.
</p>

<p align="center">
  <img alt="format" src="https://img.shields.io/badge/format-9%3A16%20Shorts%2045%E2%80%9360s-111111?style=flat-square">
  <img alt="look" src="https://img.shields.io/badge/look-whiteboard--pro%20full%20colour-FF4A1C?style=flat-square">
  <img alt="episodes" src="https://img.shields.io/badge/episodes-1%20of%2010-2A9D8F?style=flat-square">
  <img alt="art" src="https://img.shields.io/badge/art-raster%20only%2C%20no%20SVG-F2B544?style=flat-square&labelColor=111111">
</p>

---

## 🎬 Short #1: Why You Can't Stop Scrolling

<p align="center">
  <img src="assets/short01_preview.gif" width="30%" alt="Short #1 preview: the phone becomes a slot machine">
  &nbsp;
  <img src="assets/short01_cover_B.jpg" width="30%" alt="Short #1 cover: YOU'RE THE PIGEON">
</p>

Pull-to-refresh is a slot machine lever. Skinner's pigeons, the variable reward in your feed, the invention of infinite scroll, and one way to put the stopping point back. 56 s, full-colour whiteboard, hand-drawn then coloured in. How it was made and what we learned: [`episodes/001-why-you-cant-stop-scrolling/`](episodes/001-why-you-cant-stop-scrolling/).

---

## 🧠 What the channel is
- **Niche:** the hidden psychology and algorithms behind everyday apps: feeds, notifications, recommendations, streaks, dark patterns, AI chatbots.
- **Audience:** global, curious, non-technical. What the viewer feels and does, never code.
- **Look:** a white grid whiteboard, detailed full-colour marker illustrations drawn by a real hand, one red-orange hero accent (the notification dot from the logo).
- **Format now:** 45 to 60 s vertical Shorts. After 10, the best one becomes a 4 to 6 min long video.
- **Promise:** one topic, one takeaway you can try today, every fact sourced.

## 🤖 Use this repo with any agent
Give the agent the repo link and paste:

> Clone https://github.com/swapagrawal14/youtube-swaps-ai-world and read `AGENTS.md` first, then follow its read order (brand, topics, the Short #1 example, templates, and the engine repo it sets up with `bash scripts/setup.sh`). Pass the self-check at the end of AGENTS.md. Then make the next Short for Swap's AI World on **[topic, or "the next suggested topic in topics/TOPICS.md"]**: start with 3 hook treatments and a look sheet, and stop at the storyboard for my yes before the full render. Never upload or post anything, and never put a tool or AI credit in the video.

Works with any coding agent: `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.windsurfrules` and `llms.txt` all point to `AGENTS.md`.

## 🗂️ Folder map
```
AGENTS.md            the brief v2 + pipeline + hard rules + self-check (agents start here)
brand/               BRAND.md (palette, fonts, captions, Shorts safe zones) + frames/ style references
topics/              TOPICS.md: 10-topic bank, status, next suggested, how to add one
templates/           SCRIPT, FACTS, UPLOAD, LOOK_SHEET, STORYBOARD_REVIEW
episodes/            one folder per video; 001-why-you-cant-stop-scrolling/ is the worked example
scripts/             setup.sh (get the engine), new_episode.py (scaffold), check.sh (pre-commit checks)
assets/              README preview GIF and cover
engine/              (not committed) the video engine, cloned by scripts/setup.sh
```

## ⚙️ Quick start
```bash
bash scripts/setup.sh                       # clone/pull the engine into ./engine, install its Python deps + scipy
                                            # (--full also runs the engine's own setup and tests)
python3 scripts/new_episode.py 2 "Why red notification dots feel like slot machines"
bash scripts/check.sh                       # before every commit: no SVG, no absolute paths, no secrets, no renders
```
The engine is [swapagrawal14/video-director-skill](https://github.com/swapagrawal14/video-director-skill). This repo depends on it and never copies it. Point `VDS_ENGINE` at another checkout if you keep one elsewhere.

Voice: Dr. Swapnil's own voice clone, read from the `CARTESIA_API_KEY` and `CARTESIA_VOICE_ID` environment variables. Neither is ever stored in this repo.

## © Credits and licence
Made by **Dr. Swapnil Agrawal**.
Code (`.py`, `.sh`) is MIT. **All art, covers, frames, brand and channel content are © Dr. Swapnil Agrawal, all rights reserved**: please don't reuse them for other channels. Details in [`LICENSE`](LICENSE).
