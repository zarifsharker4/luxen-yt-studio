# Voice: free generated narration (no API key, no account)

Default TTS is now **Kokoro** (free, local, open-source, runs on CPU). It needs no internet and
returns phoneme timings, which are grouped into word timings.

Command:
```
python scripts/voicegen_kokoro.py story/story.json
```

Kokoro voices (examples): am_michael, am_adam, am_liam, am_echo, am_onyx, am_fenrir, am_eric, am_puck,
af_heart, af_nicole, af_bella, af_sky, af_sarah, bf_emma, bm_george.
Default narrator: am_michael at speed 1.18.

Fallback: if Kokoro cannot run in this workspace, use edge-tts:
```
python scripts/voicegen.py story/story.json
```
Default narrator then: en-US-RogerNeural +18%. Say so in the report.

## Voice cast list (required in every story file)
Each story.json must include a `voice_cast` object: character id -> {voice, speed (or rate), pitch}.
Every character gets a DIFFERENT voice. Male characters get male voices, female characters get female voices.
No two characters share the same voice. Check it in voice_check.py.

## Word timings
voicegen_kokoro.py writes voice.wav, voice_timing.json, captions.txt. Same format as voicegen.py.

## Voice self-check (MUST run before every render)
```
python scripts/voice_check.py story/story.json
```
It also checks the voice cast: distinct voices per character.

## Rules
- The script is the shots' `say` texts, in order.
- LUX / LUXEN are spoken as "Lux" / "Luxen" (never spelled out). *asterisks* are stripped.
- Never slow the voice down (keep speed at 1.12 or higher).
- Always deliver story/voice_only.wav (assemble.py copies voice.wav).

## Roblox voice style (mandatory)
Every video uses the Roblox voice style: Kokoro voice, pitch up +5 semitones, speed 1.06x.
Male voices stay male, female voices stay female, and every character keeps a distinct voice.
The values are stored in one config dict in scripts/voicegen_kokoro.py:
VOICE_STYLE = {'pitch_semitones': 5, 'speed': 1.06}
