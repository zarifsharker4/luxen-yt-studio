---
name: blocky-town-shorts-luxen
description: Guide for AI agents making Roblox-style 9:16 YouTube Shorts (90-180 s) for LUXEN YT with free tools: blocky 3D cast, built sets, captions, music, sound effects, free narrator voice with word timings, real fights. Fixed main character Luxen (Lux). A guide, not a generator.
---

# Blocky Town Shorts - LUXEN YT edition (guide for AI agents)

This skill is a guide, not a generator. Same engine and flow as blocky-town-shorts, plus a fixed main character: Luxen ("Lux").

## Fixed main character
Lux is always the hero. See reference/lux-character.md. Full name Luxen; everyone calls him Lux. Look is LOCKED: Roblox blocky boy, messy black hair with fringe, dark brown eyes, calm half-smile, BLACK hoodie with hood up under an OPEN black jacket with RED zips, black t-shirt, black cargo pants, black sneakers with white soles. Never blue hoodie, never a different outfit, in every shot of every video. Voices: lux = Kokoro am_liam, speed 1.24 (or edge en-US-AndrewNeural fallback). Full-name on/off setting say_full_name. Always the hero and always wins the twist.

## Rules that never change
- Nothing is fixed except Lux's look and that Lux is the hero. Characters, places, animations, and move sets are built fresh from each story.
- Lux (Luxen) is the hero. Engine adds lux automatically when hero is "lux".
- A twist is mandatory. Lux wins in the twist.
- Real background in every shot. No empty or flat sets. A shot with a blank sky or an empty background is a bug and must be fixed before render.
- Voice stays clear. Run voice check before render.
- Voice is the most important part. Default narrator Kokoro am_michael speed 1.18 (fallback edge roger +18%).
- Every character gets a DIFFERENT voice. Male characters get male voices, female characters get female voices, no two characters share the same voice. Write a voice cast list in each story file and check it in voice_check.py.
- Always deliver story/voice_only.wav.
- Detail fixing loop 5-10 passes. In the detail pass check: background is a full town, Lux's outfit exactly matches the character sheet, each character has the right voice.
- Script logic check before voice.
- A story can end with a cliffhanger (see reference/cliffhanger.md). The last 10-15 seconds show a new mystery with a strong last line. The next video can continue that story as a series.

## Characters
Other characters set per video in story.json cast. 2-8 total, each distinct. See reference/characters.md.

## Backgrounds
See reference/sets.md. Use at least 8 different places per video.

## Fights
See reference/fights.md. 0, 1, 2 or more. Keep 5 fight scenes per video style when possible. Fights must look real: body movement, punches, kicks, blocks, dodges, grabs, throws, knockback, falls, hit reactions, dust, sparks, camera shake, speed lines, impact frames, sound effects, clear winner. Use move set in reference/fights.md.

## Voice
See reference/voice.md. Default narrator Kokoro am_michael speed 1.18. Per-character voices in voice cast list.

## Flow
See reference/flow.md.

## Setup
Same as blocky-town-shorts.

## Report
Hook, Twist, script, files, voice check result, fights, voice cast. Short sentences.

## Roblox voice style (mandatory for every video)
- Use Kokoro for every video. Apply the Roblox voice style to every character: pitch up by +5 semitones and speed 1.06x.
- Keep each character's own base voice. Male stays male, female stays female. Voices stay distinct.
- The style lives in one config dict in scripts/voicegen_kokoro.py: VOICE_STYLE = {'pitch_semitones': 5, 'speed': 1.06}.
- Captions and word timings come from the new audio. Run voice_check.py before render.
