---
name: blocky-town-shorts
description: Guide for AI agents making Roblox-style "In this world..." YouTube Shorts (9:16, 90-180 s) for LUXEN YT with free tools (Python, ffmpeg, edge-tts): blocky 3D cast, built sets, captions, free narrator voice with word timings, real fights, strict continuity checks, a voice-only track for own music. Lux (LUXEN) is the hero. A guide, not a generator - the agent does the work. For LUXEN YT Shorts, fights or 12-episode series.
---

# Blocky Town Shorts - LUXEN YT edition (guide for AI agents)

**This skill is a guide, not a generator.** It does not write the video by itself. Any AI agent reads it, learns what it can do, and does the work. It gives you: capabilities, rules, recommendations, JSON shapes, and the engine scripts. All is free; no phone, browser or paid API is needed.
`SKILL` = this folder; `story/` = the working folder.

## What you can make
A vertical 9:16 Roblox-style story Short, **90-180 s** (default **90-120 s**): Lux (Luxen) as hero, a twist, one scripted fight, a free narrator voice with exact word timings, captions, music, sound effects.
One story = one JSON file `story/story.json`; the engine renders it to `story/final.mp4`.

## Rules that never change
- **Lux (Luxen) is the hero** (`reference/lux-character.md`). The engine adds `lux` automatically. Full name on/off is a choice per story: `"say_full_name": true` (script says "Luxen") or `false` (script says "Lux").
- **A twist is mandatory.** Before the script write `Premise: ...` (one line) and pick ONE pattern from `reference/twists.md`; write `Twist: ...` (one line). Put `"twist": "Twist: ..."` in story.json and `Twist: ...` on its own line in the report. It must surprise, come from a clue planted early, and in it **Lux wins**.
- **At least one real fight** per story (`reference/fights.md`); big stories use two fights with real movement, hits, reactions, camera shake, impact frames and sound.
- **Real background every shot; nameplates on chests only** - no text above a head (`reference/lessons.md`).
- **Real world in every shot** - at least 3 wide shots of streets, rooftops, market, skyline, crowds, weather. No empty or flat backgrounds.
- **Voice stays clear** - keep voice above music and sound effects; check the max volume is not clipped.
- **Voice is the most important part.** Default `en-US-RogerNeural` +18% (young, lively, slightly fast). Run the voice check before every render. For length write more words - never slow the voice.
- **Continuity is checked, not hoped for.** Every shot must match the story state and the script facts (see "Continuity rules" and "Final checks" below).
- **Always deliver a voice-only file too** (`story/voice_only.wav`, no music, no sound effects) next to the finished video.

## Default flow: start -> video -> report (no questions before rendering)
Ask only if the input cannot be used.
- **Mode A (one line given**, e.g. "In this world, everyone has a nameplate"): use it as the idea.
- **Mode B (no line given):** first search the web for popular videos of this type (Roblox "In this world" story Shorts, top creators), study their style and pacing, then invent your OWN idea and hook line. Never copy a video, a line or a plot.

1. **Length:** use what the user asks; default 90-120 s -> `"target_seconds": 120`. Words at this speed: 90 s = 280-300, 120 s = 370-390, 150 s = 460-480, 180 s = 550-580 (~3.5 s per shot, 26-50 shots).
2. **Premise + twist** (one line each), then the script: first line = the rule, how it works, life under it, "me", the break, it gets worse, the fight, the twist, the last line. Start with "In this world". Beats + style: `reference/flow.md`. Run the **script logic check** (below) on every line before the voice.
3. **Story file:** `story/story.json` (fields: `reference/plan.md`). Vary cameras and places; no two shots in a row look the same. Backgrounds: `examples/fight_showdown.json`. Fill the **story state sheet** (below) while writing it.
4. **Voice:** `python SKILL/scripts/voicegen.py story/story.json` -> `story/voice.wav`, `voice_timing.json`.
5. **Voice self-check (must PASS before rendering):** `python SKILL/scripts/voice_check.py story/story.json` - reads the length in seconds, checks the target range, every line in `voice_timing.json`, word times, the last word vs the audio length. On FAIL: fix the script (more/fewer words), run `voicegen.py` again.
6. **Pictures, render, finish:** `python SKILL/scripts/preview.py story/story.json` (look at `story/render/preview.jpg`); `python SKILL/scripts/render.py story/story.json --budget 200` until it prints `DONE` (120 s ~ 10 rounds; `--quality clean` 2x faster); `python SKILL/scripts/assemble.py story/story.json`.
7. **Final checks (3-4 passes, see below).** Fix and re-render only the wrong shots. Repeat until clean.
8. **Voice-only file:** make `story/voice_only.wav` = the same voice track with no music and no sound effects, so the user can mute the video and add their own music.
9. **Report in simple English:** `Hook: ...`, `Twist: ...`, the script, the files, the voice check result, the final check result, and the links to the video and to the voice-only file.
Optional "ask me questions" mode: only if the user asks - ask 2-4 short questions after the hook.

## Continuity rules (the mistakes that ruin a good video)
The story state changes during the video. The engine only draws what a shot says, so YOU must keep every shot in line with the state. Before writing shots, write a small state sheet in the story folder (`story/state.md` or comments in story.json) with one row per shot:

`shot | who is on screen | plate on their chest | villain's chest plates | powers active | time (normal/frozen) | outfit`

Rules:
- **Stolen plate leaves the owner.** In the shot where a villain pulls a plate off a hero, the plate must be gone from that hero's chest from that shot on. After that, the hero's chest shows nothing (empty chest or cracked mark), never the old plate. The villain's chest shows it instead.
- **Plates come back only when the story returns them.** When all plates fly back, every owner gets their plate back in the same shot, and the villain's chest loses them in the same shot.
- **Clothes never change.** Each character has ONE outfit, one hair, one skin colour, one body for the whole video (`cast` block). A fight, rain, ice or a new camera must not change a character's clothing colours or hair. Only a story reason (a jacket taken off, a tear) may change it, and then it stays changed.
- **Healed plate stays healed.** If Lux's plate heals to "LUXEN", every later shot keeps "LUXEN". Never go back to the broken "LUX" plate in the ending.
- **Frozen time stays frozen.** In frozen time only the person using the power moves (and whoever is explained); everyone else is still, in the same pose, until time runs again.
- **Two fights must look different:** different place, different moves, different winner in the first clash.

## Script logic check (before voice)
Read the script line by line like a picky viewer and fix every slip:
- **Spellings and counts match.** If a line says a name has N letters, count them (LUX = 3, LUXEN = 5) or talk about the letters in it (e.g. "the X is cracked off"). Never say a wrong number.
- **Names match the cast ids and the plates.** Names spoken in the script are the names on the plates.
- **Numbers match objects.** "Three friends", "two plates", "five stolen plates" must match the cast and the shots.
- **No contradictions between lines.** If the rule is "at 12 your power unlocks", no line says another age. If nobody dies, no line says someone dies.
- **Twist clue is planted early** and the twist line explains it.
Write the results as a short list in the report: `Logic check: ...`.

## Final checks (3-4 passes after the video is assembled)
Do at least 3 full passes over `story/final.mp4`. Never send a video you have not looked at.
1. **Pass 1 - frames.** Pull 2 frames from every shot (start and middle) into a contact sheet, look at them with your own eyes, shot by shot, against the state sheet. Check: plates on the right chests, outfits unchanged, expressions match the line, background is real, no empty set, Lux's plate correct.
2. **Pass 2 - fights.** Pull 4-6 frames from each fight and from the twist. Check movement poses, hit reactions, clothing colours, who wins, frozen time poses, stolen plates gone from the heroes, plates returned in the end.
3. **Pass 3 - text.** Read the captions against the script and against the audio timing. Check every number, name and letter count. Check the last line and the ending plate "LUXEN".
4. **Pass 4 - sound.** Check voice timing, max volume not clipped, music quieter than the voice, sound effects on the hits and the plate crack.
Fix only the wrong shots, re-render those chunks, re-assemble and check again. Write the result in the report: `Final checks: pass 1 ... pass 2 ...` with the shot numbers that were fixed.

## Pacing and style (from research: `reference/research-popular.md`)
- Hook in the first 2 seconds: say the law first ("In this world, ...").
- Then "You see," and explain how the law works and the penalty.
- Show 3-6 funny or creepy examples of people living with the law (gag montage, 5-30 s).
- The twist comes late, about 60-75% of the length; end on a twist or a question.
- Length 90-180 s, 400-700 spoken words; captions short and fast, about 4 words per second.
- One narrator, quiet music, sound effects on key words; export at 1080x1920 when needed (`hd`).
- Per-line face: put `"who": "<id>"` and `"expr": "..."` on a shot so the face matches the line.
- Per-line voice: put `"voice"`, `"rate"`, `"pitch"` on a shot for a different voice.

## Setup (once per chat; skip if `SKILL/scripts` exists)
Inside the `SKILL` folder run:
```
curl -fsSL -o b.b64 https://raw.githubusercontent.com/zarifsharker4/luxen-yt-studio/main/skill_bundle.b64
python3 -c "import base64,lzma,io,tarfile; tarfile.open(fileobj=io.BytesIO(lzma.decompress(base64.b64decode(open('b.b64','rb').read())))).extractall('.')"
python3 scripts/setup.py    # must print READY
```
The bundle holds `scripts/`, `reference/`, `examples/`, `SKILL.md`. Repo: `github.com/zarifsharker4/luxen-yt-studio` (always current). New sets/weather/voices: `reference/plan-extra.md`.

## Voice (free, no API key)
Default `roger` = `en-US-RogerNeural` +18% (young, lively, slightly fast). Other choices: `roger_bright` (Roger +22% +4Hz, brighter, faster), `guy` (GuyNeural +18%, classic), `guy_deep` (GuyNeural +20% -4Hz, deep, eerie), `brian` (BrianNeural +20%, casual, fast), `andrew` (AndrewNeural +18%, warm). Any Edge voice name works. `--save-voice NAME VOICE --rate R --pitch P` saves a favourite; own recording: `voice.py <file>`. Details: `reference/voice.md`.

## Voice-only file (always)
Next to `story/final.mp4`, always make `story/voice_only.wav`: the exact same voice lines and timing, with no music and no sound effects. Give the user both:
- `story/final.mp4` - the finished video (voice + music + effects).
- `story/voice_only.wav` - clean voice only, so the user can mute the video and add any music they like.
Say this in one line in the report: "Voice-only track: <link> (same voice, no music)."

## story.json shape: `reference/plan.md` (fields, limits, cameras, events). Ready blocks: `examples/fight_showdown.json` (cast + plaza set + fight), `reference/fights.md` (fight moves).

## Series mode (12 episodes) and new video types
- Series: `reference/series.md`. Write `story_series/series_plan.json` first (arc, one hook + one twist per episode, continuity: who knows what, who has which power); then render each episode with the same flow. Files: `examples/series_plan_template.json`, `examples/series_plan_example.json` (12 episodes).
- New video types: `reference/types.md`. Extra files `reference/types/<name>.md` only; engine, voice, flow and this SKILL.md stay the same. Current type: `roblox` (`reference/types/roblox.md`).

Keep the app open while rendering. Music is built-in synth; a song can be added in YouTube Shorts / CapCut.
