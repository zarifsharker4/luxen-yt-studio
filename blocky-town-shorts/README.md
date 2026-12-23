# LUXEN YT Studio - blocky-town-shorts engine

Free engine + skill for Roblox-style "In this world ..." story Shorts (LUXEN YT). Python + ffmpeg + edge-tts, no paid tools.

## 1. Download and unpack
Download the bundle from this repo and unpack it into an empty folder:

```bash
curl -LO https://raw.githubusercontent.com/zarifsharker4/luxen-yt-studio/main/skill_bundle.b64
python3 - <<'EOF'
import base64, lzma, tarfile, io
data = lzma.decompress(base64.b64decode(open('skill_bundle.b64').read()))
tarfile.open(fileobj=io.BytesIO(data)).extractall('.')
print('unpacked')
EOF
```

(You can also use the repo files directly - the tree is the same.)

## 2. Setup
```bash
python scripts/setup.py
```
It installs Pillow, numpy and edge-tts (if missing) and checks ffmpeg. When it prints `READY`, you are set.

## 3. Make a video
1. Write `story/story.json` (see `SKILL.md`, `reference/plan.md`, `examples/fight_showdown.json`).
2. Voice + word timings: `python scripts/voicegen.py story/story.json`
3. Check voice: `python scripts/voice_check.py story/story.json`
4. Preview one frame per shot: `python scripts/preview.py story/story.json` -> `story/render/preview.jpg`
5. Render in rounds (same command until it says DONE): `python scripts/render.py story/story.json` (add `--quality clean` for a faster 720p render)
6. Join + soundtrack: `python scripts/assemble.py story/story.json [--quality clean]` -> `story/final.mp4` (also writes `story/voice_only.wav`)

## What is inside
- `SKILL.md` - the skill guide (modes, length, twist, voice checks, Lux rules)
- `reference/` - flow, plan, fights, voice, twists, series, types, lessons, lux character, research notes
- `scripts/` - voicegen, voice_check, preview, render, assemble, setup + `engine/` (3D blocky renderer, sets, faces, fx, audio)
- `examples/` - sample story plans
- `story_luxen/` - the first full LUXEN YT story ("The Broken Nameplate", 127 s)

## New in this repo
- per-line character voices (`"voice"`, `"rate"`, `"pitch"` per shot)
- per-line facial expressions (`"who"` + `"expr"`)
- `city`, `rooftop`, `market` sets with crowds and skyline, rain / frozen rain (`"weather"`, `"freeze"`)
- new sounds: crowd, step, rain, crack, magic, poof, thunder; `"music": "epic"`; `"quality": "clean"`
