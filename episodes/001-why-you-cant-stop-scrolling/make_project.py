import os as _os; _os.chdir(_os.path.dirname(_os.path.abspath(__file__)))  # always run inside this episode folder
import json
# (vo, on-screen action (verb + object + SFX), chapter)
S = [
 ("Every time you pull down to refresh, you're pulling a slot machine lever.",
  "Hook: hand inks and colours a phone with a social feed; a real thumb PULLS the feed down (refresh spinner, pull-whoosh), the phone TRANSFORMS into a casino slot machine with a light-bulb marquee, a chrome lever grows and YANKS down, three reels SPIN and land on the red-orange star (reel rattle, clunks)", "Hook"),
 ("Psychologist B. F. Skinner tested this on pigeons.",
  "Hand draws a full-colour Skinner box (glass front, red pecking key, food hopper, control panel); a pigeon is drawn inside, LUNGES at the key three times (key lights up, peck ticks), grain drops into the tray and it dips to EAT; title SKINNER BOX slams on", "Skinner's pigeons"),
 ("When food came on a fixed count, they paused after each reward. When it came unpredictably, they pecked fast and steady, and kept pecking long after the food stopped.",
  "Two rows, each a pigeon at a pecking-key panel: top pigeon pecks 5 times, grain drops, it eats and RESTS eyes closed (pause), tally grows in fives; bottom pigeon on random grain LUNGES non-stop, turns wide-eyed and frantic, red tally races; red ring circles it on 'kept pecking', red X over the empty tray on 'stopped' (rapid ticks)", None),
 ("Your feed runs on the same trick. Most posts are boring. Then one is gold. You never know which swipe pays, so you keep swiping.",
  "The frantic pigeon SHRINKS into the corner ('same trick') and pecks in sync with every swipe; hand draws a phone, a thumb SWIPES the feed up again and again, dull grey posts slide past ('boring...'), a gold trophy post lands and glows (ding, 'GOLD!'), swiping continues ('keep swiping')", "Your feed"),
 ("Then came infinite scroll, widely credited to designer Aza Raskin in two thousand six. New posts load before you ever reach the bottom.",
  "Tilt to a paper scroll with a wooden roll: hand draws it, colourful posts pop onto the hanging sheet; a 2006 designer at a CRT desk is drawn, grinning proudly ('2006', 'the designer'); on 'new posts load' the sheet keeps GROWING downward with new posts popping in faster than the camera can chase it (unroll, pops)", "Infinite scroll"),
 ("No bottom means no natural moment to stop. Raskin has since said he feels guilty about it.",
  "Camera keeps chasing the bottom: 'NO BOTTOM'; a dashed STOP line with a flag is drawn across the sheet and then RUBBED OUT as the sheet grows through it (eraser scrub); camera tilts back up and the designer turns GUILTY (hand on forehead, sweat drop, squash pop)", None),
 ("So put the stopping point back. Decide what you came for, set a timer, and close the app when it rings.",
  "Takeaway: 'TRY THIS' slams; three short steps are hand-lettered with a red tick on step 1; a buzzing phone and a teal twin-bell alarm clock are drawn; the clock TICKS, then RINGS and hops (bell), the phone SWITCHES OFF to a black screen (click, flash)", "Try this"),
 ("Next time: why one tiny red dot is so hard to ignore.",
  "Tease: hand draws a teal app icon; its red-orange notification badge SWELLS and pulses, a hand REACHES in to tap it, cut; end card: 'Dr. Swapnil Agrawal', \"Swap's AI World\" written on while the pigeon sits content and pecks once", "Next"),
]
scenes = []
for i, (vo, act, ch) in enumerate(S):
    sc = {"vo": vo, "action": act, "lead": 0.12 if i else 0.15, "hold": 0.3}
    if ch: sc["chapter"] = ch
    scenes.append(sc)
P = {
 "title": "Why You Can't Stop Scrolling",
 "channel": "Swap's AI World",
 "language": "en", "width": 1080, "height": 1920, "fps": 24, "aspect": [9, 16],
 "tts_model": "sonic-latest", "voice_env_note": "voice from $CARTESIA_VOICE_ID (her clone); never written here",
 "engine": "handdrawn/whiteboard (DrawOn.pro + photographic marker hand)", "recipe": "whiteboard",
 "music_mood": "lofi", "lufs": -14, "intro_lead": 0.15, "outro_tail": 2.4,
 "credit": "Dr. Swapnil Agrawal",
 "look": {
  "set": "clean white whiteboard with a light blue-grey 40 px grid, faint marker ghosting, soft daylight; matches the channel banner",
  "palette": ["#111111", "#FF4A1C", "#2A9D8F", "#F2B544", "#5DADE2"],
  "character": "a characterful lab pigeon with four key poses (alert, lunge-peck, eyes-closed content, wide-eyed frantic) and a 2006 designer at a CRT desk (proud -> guilty); the wheatish photographic marker hand draws, a wheatish thumb scrolls the phone",
  "type": "Permanent Marker for hook words and labels, Patrick Hand for small notes; titles slam on, then the hand underlines them",
  "captions": "short 1-2 line chunks, white Fredoka with a black marker-thick edge, a red-orange colour sweep runs through each word as it is spoken, kept above the Shorts UI; all art stays above the caption band",
  "camera": "board camera with gentle push-ins on each reveal, a whip-pan or tilt between every beat, one long tilt chasing the bottom of the infinite scroll",
  "signature": "full-colour marker illustrations: the hand inks the line art, then colours it in; the phone turns into a casino slot machine whose lever yanks and reels land on a red-orange star; red-orange stays the hero accent (the notification dot, the pecking key, key words)",
  "title_motion": "slam-squash",
  "captions_preset": "karaoke-sweep",
  "step_style": "none",
  "captions_position": "bottom",
  "reuse_reason": ""
 },
 "theme": {"accent": "#FF4A1C", "accent2": "#2A9D8F", "highlight": "#F2B544", "background": ["#FFFFFF", "#F4F6F8", "#DCE3EA"], "bench": "#FFFFFF", "mat": "#DCE3EA"},
 "scenes": scenes,
}
json.dump(P, open('project.json', 'w'), indent=1, ensure_ascii=False)
w = sum(len(s['vo'].split()) for s in scenes); print('words', w)
