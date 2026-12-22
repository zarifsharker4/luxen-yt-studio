# Voice: free generated narration (no API key, no account)

`scripts/voicegen.py` writes the narration voice **and** exact word/line timings for a story. It uses
Microsoft Edge neural voices through the free `edge-tts` package (installed by `scripts/setup.py`).

## Default narrator (the Roblox "In this world" sound)
Young, lively, slightly fast storytelling voice: `en-US-RogerNeural` (tagged "Lively"), rate `+18%`, pitch `+0Hz`.
It gives about 185-195 words per minute - the pace of top Roblox story Shorts. To reach a longer video,
write more words; never slow the voice (keep `--rate` at +12% or higher).

## Roblox-style voice choices (pick one)
| alias | Edge voice + settings | one-line description |
|---|---|---|
| `roger` (default) | en-US-RogerNeural +18% | young, lively, slightly fast narrator - best match for Roblox "In this world" |
| `roger_bright` | en-US-RogerNeural +22% +4Hz | brighter and faster - extra energy for action or funny stories |
| `guy` | en-US-GuyNeural +18% | classic story narrator, clear and steady |
| `guy_deep` | en-US-GuyNeural +20% -4Hz | deep, eerie narrator - good for dark or mystery stories |
| `brian` | en-US-BrianNeural +20% | casual, fast, friendly narrator |
| `andrew` | en-US-AndrewNeural +18% | warm, confident narrator |

More aliases also exist: `ana` (en-US-AnaNeural +16% +2Hz, kid voice), `ryan` (en-GB-RyanNeural +18%, British),
`emma` (en-US-EmmaNeural +18%, female). Any full Edge voice name works directly, e.g.
`--voice en-US-AndrewNeural --rate +15% --pitch -2Hz`. List them: `python scripts/voicegen.py --list-voices`
(add `--all` for every English Edge voice).

## Commands
```
python scripts/voicegen.py story/story.json                       # default narrator
python scripts/voicegen.py story/story.json --voice guy           # another choice
python scripts/voicegen.py story/story.json --voice roger --rate +24%
python scripts/voicegen.py --save-voice zarif en-US-BrianNeural --rate +18% --pitch +1Hz
python scripts/voicegen.py story/story.json --voice zarif         # saved favourite
```
Outputs next to `story.json`:
- `voice.wav` - narration, mono 44.1 kHz, lines in shot order with short pauses.
- `voice_timing.json` - one entry per line: `{text, start, end, words: [[word, start, end], ...]}`.
- `captions.txt` - plain `[start - end] line` list for reference.
`story.json` gets `"voice": "voice.wav"`. `engine/story.py` reads `voice_timing.json` automatically (it checks
line count and words), so shots cut on the real line starts and every `"at": "<word>"` event lands on the
real spoken word.

## Voice self-check (MUST run before every render)
```
python scripts/voice_check.py story/story.json
```
It checks and prints:
1. `voice.wav` exists and its length in seconds;
2. the length is inside the target range from `"target_seconds"` in story.json (default 120 s; allowed
   90-180 s; range = target +-12%, kept inside 90-180);
3. `voice_timing.json` has every line (one per shot) and each line's text matches the shot's `say`;
4. word times are in order and inside each line;
5. the last word time matches the audio length (within 0.75 s).
It prints `VOICE CHECK: PASS` (exit 0) or `VOICE CHECK: FAIL` (exit 1) with the reason.
On FAIL: fix the script (write more or fewer words for the target) or the `say` text, run `voicegen.py` again,
then run the check again. Never render before it passes. (You can force a target: `--target 90`.)

## Rules
- The script is the shots' `say` texts, in order. The agent writes the narration; `voicegen.py` only speaks it.
- `LUX` / `LUXEN` are spoken as "Lux" / "Luxen" (never spelled out). `*asterisks*` are stripped.
- Word targets at the default speed: 90 s = 280-300 words, 120 s = 370-390, 150 s = 460-480, 180 s = 550-580.
- If edge-tts has no internet, it stops with a clear message: run the same command again later.
- If the user gives a recording: `python scripts/voice.py story/story.json <file>` (timings are estimated
  from pauses; run `voice_check.py` too - the `voice_timing.json` part is skipped when there is none).

## Custom / cloned voice
- Any voice the user asks for: use an Edge voice name or save an alias (`--save-voice`).
- Cloning from a short sample (optional, extra install): `pocket-tts` by Kyutai is free, runs on CPU and clones
  a voice from a ~10 s clean WAV. Heavier (PyTorch, about 1 GB download), not installed by setup.
  ```
  pip install pocket-tts
  pocket-tts generate --text-file narration.txt --voice sample.wav --output narration.wav
  ```
  Then `python scripts/voice.py story/story.json narration.wav`. Only clone a voice you have permission to use.
