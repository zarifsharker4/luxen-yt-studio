---
name: blocky-town-shorts
description: Guide for AI agents making Roblox-style "In this world..." YouTube Shorts (9:16, 90-180 s) for LUXEN YT with free tools (Python, ffmpeg, edge-tts): blocky 3D cast, built sets, captions, music, sound effects, free narrator voice with word timings, real fights. Lux (LUXEN) is the hero. A guide, not a generator - the agent does the work. For LUXEN YT Shorts, fights or 12-episode series.
---

# Blocky Town Shorts - LUXEN YT edition (guide for AI agents)

**This skill is a guide, not a generator.** It does not write the video by itself. Any AI agent reads it, learns what it can do, and does the work. It gives you: capabilities,
rules, recommendations, JSON shapes, and the engine scripts. All is free; no phone, browser or paid API is needed.
`SKILL` = this folder; `story/` = the working folder.

## What you can make
A vertical 9:16 Roblox-style story Short, **90-180 s** (default **90-120 s**): Lux (Luxen) as hero, a twist,
one scripted fight, a free narrator voice with exact word timings, captions, music, sound effects.
One story = one JSON file `story/story.json`; the engine renders it to `story/final.mp4`.

## Rules that never change
- **Lux (Luxen) is the hero** (`reference/lux-character.md`). The engine adds `lux` automatically. Full name
  on/off is a choice per story: `"say_full_name": true` (script says "Luxen") or `false` ("Lux").
- **A twist is mandatory.** Before the script write `Premise: ...` (one line) and pick ONE pattern from
  `reference/twists.md`; write `Twist: ...` (one line). Put `"twist": "Twist: ..."` in story.json and
  `Twist: ...` on its own line in the report. It must surprise, come from a clue planted early, and in it
  **Lux wins**.
- **At least one real fight** per story (`reference/fights.md`); big stories use two fights with real
  movement, hits, reactions, camera shake, impact frames and sound.
- **Real background every shot; nameplates on chests only** - no text above a head (`reference/lessons.md`).
- **Real world in every shot** - at least 3 wide shots of streets, rooftops, market, skyline, crowds, weather.
  No empty or flat backgrounds.
- **Voice stays clear** - keep voice above music and sound effects; check the max volume is not clipped.
- **Voice is the most important part.** Default `en-US-RogerNeural` +18% (young, lively, slightly fast). Run
  the voice check before every render. For length write more words - never slow the voice.

## Default flow: start -> video -> report (no questions before rendering)
Ask only if the input cannot be used.
- **Mode A (one line given**, e.g. "In this world, everyone has a nameplate"): use it as the idea.
- **Mode B (no line given):** first search the web for popular videos of this type (Roblox "In this world"
  story Shorts, top creators), study their style and pacing, then invent your OWN idea and hook line. Never
  copy a video, a line or a plot.

1. **Length:** use what the user asks; default 90-120 s -> `"target_seconds": 120`. Words at this speed:
   90 s = 280-300, 120 s = 370-390, 150 s = 460-480, 180 s = 550-580 (~3.5 s per shot, 26-50 shots).
2. **Premise + twist** (one line each), then the script: first line = the rule, how it works, life under it,
   "me", the break, it gets worse, the fight, the twist, the last line. Start with "In this world".
   Beats + style: `reference/flow.md`.
3. **Story file:** `story/story.json` (fields: `reference/plan.md`). Vary cameras and places; no two shots
   in a row look the same. Backgrounds: `examples/fight_showdown.json`.
4. **Voice:** `python SKILL/scripts/voicegen.py story/story.json` -> `story/voice.wav`, `voice_timing.json`.
5. **Voice self-check (must PASS before rendering):** `python SKILL/scripts/voice_check.py story/story.json` -
   reads the length in seconds, checks the target range, every line in `voice_timing.json`, word times, the
   last word vs the audio length. On FAIL: fix the script (more/fewer words), run `voicegen.py` again.
6. **Pictures, render, finish:** `python SKILL/scripts/preview.py story/story.json` (look at
   `story/render/preview.jpg`); `python SKILL/scripts/render.py story/story.json --budget 200` until it prints
   `DONE` (120 s ~ 10 rounds; `--quality clean` 2x faster); `python SKILL/scripts/assemble.py story/story.json`.
7. **Report in simple English:** `Hook: ...`, `Twist: ...`, the script, the files, the voice check result.
Optional "ask me questions" mode: only if the user asks - ask 2-4 short questions after the hook.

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
The bundle (~85 KB) holds `scripts/`, `reference/`, `examples/`, `SKILL.md`. Repo:
`github.com/zarifsharker4/luxen-yt-studio` (always current). New sets/weather/voices: `reference/plan-extra.md`.

## Voice (free, no API key)
Default `roger` = `en-US-RogerNeural` +18% (young, lively, slightly fast). Other choices: `roger_bright`
(Roger +22% +4Hz, brighter, faster), `guy` (GuyNeural +18%, classic), `guy_deep` (GuyNeural +20% -4Hz, deep,
eerie), `brian` (BrianNeural +20%, casual, fast), `andrew` (AndrewNeural +18%, warm). Any Edge voice name works.
`--save-voice NAME VOICE --rate R --pitch P` saves a favourite; own recording: `voice.py <file>`. Details:
`reference/voice.md`.

## story.json shape: `reference/plan.md` (fields, limits, cameras, events). Ready blocks:
`examples/fight_showdown.json` (cast + plaza set + fight), `reference/fights.md` (fight moves).

## Series mode (12 episodes) and new video types
- Series: `reference/series.md`. Write `story_series/series_plan.json` first (arc, one hook + one twist per
  episode, continuity: who knows what, who has which power); then render each episode with the same flow.
  Files: `examples/series_plan_template.json`, `examples/series_plan_example.json` (12 episodes).
- New video types: `reference/types.md`. Extra files `reference/types/<name>.md` only; engine, voice, flow
  and this SKILL.md stay the same. Current type: `roblox` (`reference/types/roblox.md`).

Keep the app open while rendering. Music is built-in synth; a song can be added in YouTube Shorts / CapCut.
