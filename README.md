# LUXEN YT Studio

Free engine and AI-agent skill for Roblox-style "In this world ..." YouTube Shorts (9:16, 90-180 s).
Made for the LUXEN YT channel. Lux (Luxen) is the hero of every video.

Everything here is free: Python, ffmpeg and edge-tts. No paid API, no key.

## What is in this repo

- `SKILL.md` - the skill text an AI agent reads (Freebuff, Claude, Antigravity, Codex).
- `reference/` - flow, twists, fights, voice, series mode, Lux look, video types.
- `examples/` - story files you can copy.
- `scripts/` - the engine: voicegen, voice check, preview, render, assemble.
- `skill_bundle.b64` - the packed skill, for upload to an AI app.

## Quick start

```bash
pip install edge-tts pillow numpy
apt-get install -y ffmpeg   # only if ffmpeg is missing
python scripts/setup.py     # must print READY
```

Then make a video:

```bash
python scripts/voicegen.py story/story.json
python scripts/voice_check.py story/story.json
python scripts/preview.py story/story.json
python scripts/render.py story/story.json --budget 200
python scripts/assemble.py
```

The finished file is `story/final.mp4`.

## Give the skill to an AI app

Upload `skill_bundle.b64` (or the `SKILL.md` plus `reference/` files) to Claude, Antigravity or Freebuff.
The skill is a guide: the AI agent does the work.

## Sync the skill tree

The workflow `.github/workflows/sync-skill-tree.yml` unpacks the newest bundle into this repo.
Run it from the Actions tab after the skill changes.
