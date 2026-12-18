# STORYBOARD REVIEW: run on EVERY still before asking her for a yes

Stills must come from the real renderer with the real captions burned in (`python3 sb.py t1 t2 ...`): one per beat, plus every transformation and the end card. Build a contact sheet (`contact.py`). Fix every fail, re-render that still, then show her.

For each still, tick all:
- [ ] **Clipped text:** no label, title or caption cut off at a frame edge or by another layer; no mid-word wraps.
- [ ] **Captions over art:** captions sit only in the band (y ~1300-1525); nothing important is drawn under them; max 2 lines.
- [ ] **Clip-art look:** the art reads as detailed, professionally illustrated marker art (varied line weight, real detail, shading). Not a stock icon, emoji, slide or flat clip art. If in doubt, redo.
- [ ] **Empty frame areas:** the art fills the 9:16 art zone (y 240-1280); no big dead white areas, no thin strip of art floating mid-frame.
- [ ] **Blur:** no soft, upscaled or smeared art; line art crisp at 1080 wide; no halo or fringe from the cut-out.
- [ ] **Cut-out leftovers:** no stray background specks, loose bits (rivets, crumbs) or boxes around layers.
- [ ] **Hero accent:** red-orange #FF4A1C marks the one thing to notice, not splashed everywhere.
- [ ] **UI safe zone:** faces, key words and the hero accent stay out of the right-side buttons (x > 960) and the bottom UI (y > 1525).
- [ ] **Change every 2 s:** across neighbouring stills something meaningful changes; no hold over 2.5 s.
- [ ] **Fresh composition:** not a re-skin of an earlier episode's scene.
- [ ] **Credit:** end card is "Dr. Swapnil Agrawal" + "Swap's AI World"; no tool/AI credit anywhere.

Fix log:

| t (s) | Problem | Fix |
|---|---|---|
| | | |
