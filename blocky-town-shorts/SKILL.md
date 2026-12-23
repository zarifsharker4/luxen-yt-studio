---
name: blocky-town-shorts
description: Guide for AI agents making Roblox-style 9:16 YouTube Shorts (90-180 s) with free tools (Python, ffmpeg, edge-tts): blocky 3D cast, built sets, captions, music, sound effects, free narrator voice with word timings, real fights. No fixed story and no fixed main character. A guide, not a generator.
---

# Blocky Town Shorts - general guide for AI agents

This skill is a guide, not a generator. Any AI agent reads it and makes any Roblox/blocky 9:16 YouTube Short from a one-line idea, 90-180 s. It gives capabilities, rules, JSON shapes, and engine scripts. Free only.

## What you can make
A vertical 9:16 Roblox-style story Short, 90-180 s (default 90-120 s): a twist, 0-2+ real fights, a free narrator voice with exact word timings, captions, music, sound effects. One story = one JSON file story/story.json; engine renders story/final.mp4. Also always delivers story/voice_only.wav (same voice, no music/SFX).

## Rules that never change
- No fixed story and no fixed main character. Characters are set per video in story.json cast. Support 2-8 characters, each with distinct body, hair, clothes, colours, voice.
- A twist is mandatory. Write Premise and Twist one line each. Twist must surprise, come from a clue planted early, and the hero wins in the twist.
- Real background in every shot. No empty or flat sets. Pick one world type and use several of its sets.
- Nameplates on chests only. No text above heads.
- Voice stays clear. Run voice check before render.
- Voice is the most important part. Default narrator en-US-RogerNeural +18%. Write more words for length; never slow the voice.
- Always deliver story/voice_only.wav.
- Detail fixing loop: 5-10 passes (reference/detail-pass.md).
- Script logic check before voice (reference/logic-check.md).

## Characters
See reference/characters.md. Main and side characters set per video. No permanent hero. Use hero field in story.json to auto-add a chosen hero (e.g. "lux").

## Backgrounds
See reference/sets.md. Pick one world type and use several of its sets. Sets are data, easy to add.

## Fights
See reference/fights.md. 0, 1, 2 or more fights. Fights respect story state (who wins, damage, clothes, stolen objects). Write a fight as a list of moves per shot.

## Voice
See reference/voice.md. Free TTS with exact word timings, captions synced to words, per-line voice/rate/pitch, default narrator voice, many character voices. Voice check before render.

## Flow
See reference/flow.md. Default: no questions before rendering. Mode A one line given; Mode B no line: search web for style, invent own idea.

Steps: length -> premise+twist -> script -> story.json -> voice -> voice check -> preview/render/assemble -> report.

## Setup
Inside SKILL folder:
curl -fsSL -o b.b64 https://raw.githubusercontent.com/zarifsharker4/luxen-yt-studio/main/skill_bundle.b64
python3 -c "import base64,lzma,io,tarfile; tarfile.open(fileobj=io.BytesIO(lzma.decompress(base64.b64decode(open('b.b64','rb').read())))).extractall('.')"
python3 scripts/setup.py

## Report
Hook, Twist, script, files, voice check result, fights. Short sentences.
