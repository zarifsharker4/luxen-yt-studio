# Research: top "In this world ..." Roblox Shorts (what they do, and what this skill now does too)

Studied: Blocko, ItsGuestCap, cannonanimates, Gneef ("Old Souls"), Peter @PetersGang, Kip Stories, plus a pacing study of 20 "In This Town" Shorts (YTPuller).

## What the top videos do
1. **Hero on screen in the first 2 seconds, close and readable.** Not a wide empty shot. The rule is shown on the hero at once.
2. **Fast cuts, few places.** Median shot 1.4-2.6 s. Only 2-4 locations for the whole story, often revisited from a new angle.
3. **Crowds and life in the background.** Real people, movement and weather in the world, not a stage with 2 actors.
4. **Dialogue, not only narration.** Characters shout each other's names and short lines; the narrator carries the rest.
5. **Faces change with every line.** Angry line = angry face, shout = open mouth and wide eyes, sad = drooping eyes.
6. **Big spacing between characters.** Height, hair shape, clothes colour and voice (pitch + speed) all differ.
7. **Longer, 2:00-2:50 stories** (510-700 words) with the twist at 61-75 % of the runtime, and a personal stake + a clock before it.
8. **A simple music bed + loud, readable hits and whooshes.** Music sits low; the voice stays on top; fights get impact bursts, speed lines and camera shake.
9. **Word-by-word captions, yellow key words.**

## Gaps our skill did not have (fixed now)
| Gap | Fix |
|---|---|
| One narrator voice only | `voicegen.py`: per-shot `"voice"`, `"rate"`, `"pitch"` (aliases: aurora, pip, bruno, kora, dax, lux). Different voice, pitch and speed for each speaker. |
| No per-line expression | Shot `"who"` + `"expr"`: the speaking actor's face is forced to that expression for the whole line. |
| No city / world sets | `sets.py`: `city` (tall buildings, shops, cars, lamps, trees, crowd, skyline, aerial camera), `rooftop` (parapet, water tower, antenna, lower roofs, skyline), `market` (stalls, striped awnings, goods, lantern strings, crowd, skyline). Cameras: wide / medium / close / two_shot / fight / low / aerial. |
| No weather | Shot `"weather": "rain" | "storm"`; shot `"freeze": true` freezes the rain in the air (time freeze). |
| No crowd sound / footsteps / crack / magic / dust | `audio.py`: new sfx `crowd`, `step`, `rain`, `crack`, `magic`, `poof`, `thunder`; walking actors auto-add footsteps; city/market shots add crowd; shot `"sfx": [["crack", "cracked"]]` adds any sound at a word. New `"music": "epic"` bed. |
| Slow final render | `"quality": "clean"` = native 720x1280 without supersampling (about 2x faster than `standard`). |

## Style borrowed from the research (never a line or plot)
- Rule stated in the first 3 s while the hero's plate is on screen.
- Short dialogue lines in each character's own voice.
- Crowd / market / rooftop / skyline wide shots between close shots.
- Twist at about 71 % of the runtime (name "LUXEN" unlocks TIME FREEZE), then the hero wins.
