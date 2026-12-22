"""Free voice generator for a story: writes the narration voice AND exact word/line timings.

Uses Microsoft Edge neural voices through the free `edge-tts` package (no API key, no account).
Default voice: en-US-RogerNeural (lively) at +18% rate - the young, lively, fast "In this world" Roblox narrator sound.
Outputs next to story.json:
  voice.wav          narration, 44.1 kHz mono (timed to the shots)
  voice_timing.json  [{text, start, end, words: [[word, start, end], ...]}, ...]  (shot/line + word times)
and sets "voice": "voice.wav" in story.json so render.py/preview.py/assemble.py use it.

Usage:
  python scripts/voicegen.py story/story.json                      # default Roblox-style narrator voice
  python scripts/voicegen.py story/story.json --voice guy           # pick another voice (alias or full Edge name)
  python scripts/voicegen.py story/story.json --voice en-GB-RyanNeural --rate +15% --pitch -2Hz
  python scripts/voicegen.py story/story.json --voice narrator_anime  # any custom alias saved in voices.json (see reference/voice.md)
  python scripts/voicegen.py --list-voices                           # print common English voices (add --all for every Edge voice)
  python scripts/voicegen.py --save-voice myvoice en-US-AndrewNeural --rate +12% --pitch +0Hz   # remember a custom voice
  python scripts/voicegen.py story/story.json --gap 0.22 --bitrate 160k --no-set   # keep story.json unchanged

If edge-tts cannot reach the internet, the script exits with a clear message; re-run it later or pass --offline
to use the built-in fallback timing (silent voice, blocky-town-shorts estimates the times).
"""
import argparse, asyncio, json, os, re, subprocess, sys, tempfile, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import to_wav

# Roblox "In this world" narrator style: normal young male voice, slightly fast, a little bright.
DEFAULT_VOICE = 'en-US-RogerNeural'
DEFAULT_RATE = '+18%'
DEFAULT_PITCH = '+0Hz'
ALIASES = {   # friendly name -> (edge voice, rate, pitch)
    'roger': ('en-US-RogerNeural', '+18%', '+0Hz'),
    'guy': ('en-US-GuyNeural', '+18%', '+0Hz'),
    'ana': ('en-US-AnaNeural', '+16%', '+2Hz'),          # kid voice
    'andrew': ('en-US-AndrewNeural', '+18%', '+0Hz'),
    'brian': ('en-US-BrianNeural', '+20%', '+0Hz'),
    'ryan': ('en-GB-RyanNeural', '+18%', '+0Hz'),
    'emma': ('en-US-EmmaNeural', '+18%', '+0Hz'),
    'roger_bright': ('en-US-RogerNeural', '+22%', '+4Hz'),
    'guy_deep': ('en-US-GuyNeural', '+20%', '-4Hz'),
}
COMMON = ['en-US-RogerNeural', 'en-US-GuyNeural', 'en-US-AnaNeural', 'en-US-AndrewNeural', 'en-US-BrianNeural',
          'en-US-EmmaNeural', 'en-US-AriaNeural', 'en-US-AvaNeural', 'en-GB-RyanNeural', 'en-GB-SoniaNeural', 'en-AU-WilliamNeural']
VOICES_FILE = os.path.join(os.path.expanduser('~'), '.luxen_voices.json')


def load_saved():
    try: return json.load(open(VOICES_FILE, encoding='utf-8'))
    except Exception: return {}


def resolve_voice(name):
    """Return (edge_voice, rate, pitch) for an alias, a saved custom voice, or a full Edge voice name."""
    name = (name or '').strip()
    saved = load_saved()
    if name in saved:
        v = saved[name]; return v.get('voice', DEFAULT_VOICE), v.get('rate', DEFAULT_RATE), v.get('pitch', DEFAULT_PITCH)
    low = name.lower()
    if low in ALIASES: return ALIASES[low]
    if name.lower().startswith(('en-', 'ar-', 'de-', 'es-', 'fr-', 'hi-', 'it-', 'ja-', 'ko-', 'pt-', 'ru-', 'zh-')) or 'neural' in low:
        return name, None, None
    raise SystemExit(f'unknown voice "{name}". Use an alias ({", ".join(sorted(ALIASES))}), a full Edge voice name like en-US-AndrewNeural (see --list-voices), or save your own with --save-voice.')


def shots_text(story_path):
    spec = json.load(open(story_path, encoding='utf-8'))
    return spec, [sh.get('say', '').strip() for sh in spec['shots']]


def _sapi_rate(rate):
    """'+18%' -> Edge rate string (already the right format)."""
    if rate is None: return DEFAULT_RATE
    rate = str(rate).strip()
    return rate if rate.startswith(('+', '-')) and rate.endswith('%') else f'{int(float(rate.rstrip("%"))):+d}%'


def _sapi_pitch(pitch):
    if pitch is None: return DEFAULT_PITCH
    pitch = str(pitch).strip()
    return pitch if pitch.startswith(('+', '-')) and pitch.endswith('Hz') else f'{int(float(pitch.rstrip("Hz"))):+d}Hz'


async def synth_line(edge_tts, text, voice, rate, pitch):
    """Speak one line; return (mp3_bytes, [(word, start_s, end_s), ...]) using Edge WordBoundary events."""
    try:
        com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary='WordBoundary')   # edge-tts >= 7 needs this
    except TypeError:
        com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    audio = bytearray(); words = []
    async for ch in com.stream():
        if ch['type'] == 'audio': audio += ch['data']
        elif ch['type'] == 'WordBoundary':
            s = ch['offset'] / 1e7; e = s + ch['duration'] / 1e7
            words.append((ch['text'], s, e))
    return bytes(audio), words


def _decode_mp3(mp3_bytes, ffmpeg_fn):
    """mp3 bytes -> float32 mono array at 44100 Hz (through ffmpeg)."""
    ff = ffmpeg_fn()
    if not ff: raise SystemExit('ffmpeg not available: run scripts/setup.py first')
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, 'a.mp3'); dst = os.path.join(td, 'a.wav')
        open(src, 'wb').write(mp3_bytes)
        subprocess.run([ff, '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '44100', dst], check=True)
        w = wave.open(dst); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        return x, w.getframerate()


def _trim(x, sr, thr=0.006, pad=0.03):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0: return x, 0.0
    a = max(0, idx[0] - int(pad * sr)); b = min(len(x), idx[-1] + int(pad * sr))
    return x[a:b], a / sr


def _match_words(script_words, heard, line_dur=0.0):
    """Map the script's words to Edge word-boundary timings (handles contractions/numbers Edge spells differently)."""
    import difflib
    n = len(script_words); times = [None] * n
    norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())
    sm = difflib.SequenceMatcher(a=[norm(w) for w in script_words], b=[norm(h[0]) for h in heard], autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            h = heard[blk.b + k]; times[blk.a + k] = [h[1], h[2]]
    # proportional fill for the gaps (punctuation-only tokens, spelled-out numbers, etc.)
    lens = [max(1, len(norm(w))) for w in script_words]; i = 0
    while i < n:
        if times[i] is not None: i += 1; continue
        j = i
        while j < n and times[j] is None: j += 1
        a = times[i - 1][1] if i > 0 else 0.0
        b = times[j][0] if j < n else (heard[-1][2] if heard else (line_dur or a + 0.3))
        seg = lens[i:j]; tot = sum(seg) or 1; c = a
        for k, L in enumerate(seg):
            d = max(0.0, b - a) * L / tot; times[i + k] = [c, c + d]; c += d
        i = j
    return times


async def run(a):
    import edge_tts
    if a.list_voices:
        if a.all:
            vs = await edge_tts.list_voices()
            for v in sorted(vs, key=lambda v: v['ShortName']):
                if v['ShortName'].startswith('en-'): print(v['ShortName'], '|', v.get('Gender', ''), '|', ', '.join(t for t in (v.get('VoiceTag') or {}).get('VoicePersonalities', [])))
        else:
            for v in COMMON: print(v)
            print('\nAliases:', ', '.join(f'{k} -> {v[0]}' for k, v in ALIASES.items()))
            print('Saved custom voices:', ', '.join(load_saved().keys()) or '(none)')
        return
    if a.save_voice:
        name, voice = a.save_voice
        saved = load_saved(); saved[name] = {'voice': voice, 'rate': _sapi_rate(a.rate), 'pitch': _sapi_pitch(a.pitch)}
        json.dump(saved, open(VOICES_FILE, 'w', encoding='utf-8'), indent=1)
        print(f'saved custom voice "{name}" -> {voice} {saved[name]["rate"]} {saved[name]["pitch"]} ({VOICES_FILE})')
        return
    if not a.story: raise SystemExit('give the story.json path (or --list-voices / --save-voice)')
    spec, lines = shots_text(a.story)
    if not lines: raise SystemExit('this story has no shots with "say" text')
    vname, vrate, vpitch = resolve_voice(a.voice or spec.get('voice_name') or DEFAULT_VOICE)
    rate = _sapi_rate(a.rate if a.rate is not None else vrate); pitch = _sapi_pitch(a.pitch if a.pitch is not None else vpitch)
    if vname.endswith('AnaNeural') and a.rate is None: rate = '+16%'
    print(f'voice: {vname}  rate {rate}  pitch {pitch}  ({len(lines)} lines)', flush=True)

    from common import ffmpeg as ffmpeg_fn
    sr = 44100; gap = float(a.gap); chunks = []; timing = []; t = 0.0; fails = 0
    for i, text in enumerate(lines):
        if not text:
            timing.append({'text': '', 'start': round(t, 3), 'end': round(t, 3), 'words': []}); continue
        # spoken form: strip *asterisks* and caption marks; keep punctuation for natural pauses
        spoken = re.sub(r'\*', '', text)
        spoken = re.sub(r'\b(LUXEN|LUX)\b', lambda m: 'Luxen' if m.group(1) == 'LUXEN' else 'Lux', spoken)   # say "Lux", never "L-U-X"
        mp3, heard = None, []
        for attempt in range(3):
            try:
                mp3, heard = await synth_line(edge_tts, spoken, vname, rate, pitch); break
            except Exception as e:
                err = e; await asyncio.sleep(0.8 + attempt * 0.8)
        if mp3 is None:
            fails += 1; print(f'  line {i + 1} FAILED: {err}'); raise SystemExit(f'edge-tts failed on line {i + 1}: {err}\nCheck internet access, then run the same command again.')
        x, sr_d = _decode_mp3(mp3, ffmpeg_fn); x, off = _trim(x, sr_d)
        dur = len(x) / sr
        # Edge offsets start at the beginning of the stream; shift by the trimmed silence
        heard2 = [(w, max(0.0, s - off), max(0.0, e - off)) for w, s, e in heard]
        if not heard2 and len(text.split()) > 1:
            print(f'  WARNING line {i + 1}: Edge gave no word timings (edge-tts too old?), word times are estimated evenly', flush=True)
        sw = text.split(); tw = _match_words(sw, heard2, dur)
        # keep word times inside the line
        tw = [[min(max(0.0, s), dur), min(max(s, e), dur)] for s, e in tw]
        for j in range(1, len(tw)): tw[j][0] = max(tw[j][0], tw[j - 1][0] + 0.02); tw[j][1] = max(tw[j][1], tw[j][0] + 0.05)
        timing.append({'text': text, 'start': round(t, 3), 'end': round(t + dur, 3),
                       'words': [[w, round(t + s, 3), round(t + e, 3)] for w, (s, e) in zip(sw, tw)]})
        # small natural pause: slightly longer after . ! ?
        chunks.append(x.astype(np.float32)); t += dur
        if i < len(lines) - 1:
            g = gap + (0.08 if spoken.rstrip().endswith(('.', '!', '?')) else 0.0)
            chunks.append(np.zeros(int(g * sr), dtype=np.float32)); t += g
        print(f'  line {i + 1}/{len(lines)}  {dur:4.2f}s  {text[:56]}', flush=True)
    audio = np.concatenate(chunks) if chunks else np.zeros(sr, dtype=np.float32)
    audio = audio / max(1e-6, np.abs(audio).max()) * 0.89
    out_dir = a.out or os.path.dirname(os.path.abspath(a.story)); os.makedirs(out_dir, exist_ok=True)
    wav_path = os.path.join(out_dir, 'voice.wav')
    w = wave.open(wav_path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    json.dump(timing, open(os.path.join(out_dir, 'voice_timing.json'), 'w', encoding='utf-8'), indent=1)
    # a simple caption list (for reference / other editors)
    open(os.path.join(out_dir, 'captions.txt'), 'w', encoding='utf-8').write('\n'.join(f'[{ln["start"]:6.2f} - {ln["end"]:6.2f}] {ln["text"]}' for ln in timing))
    if not a.no_set:
        spec = json.load(open(a.story, encoding='utf-8')); spec['voice'] = 'voice.wav'
        if a.voice and a.voice_persist: spec['voice_name'] = a.voice
        json.dump(spec, open(a.story, 'w', encoding='utf-8'), indent=1)
    total = timing[-1]['end'] if timing else 0.0
    wpm = sum(len(ln['text'].split()) for ln in timing) / max(0.01, total / 60)
    print(f'wrote {wav_path} ({total:.1f}s, ~{wpm:.0f} words/min) and voice_timing.json')
    if not a.no_set: print(f'story voice set: {a.story} -> voice.wav (word timings used automatically at render time)')


def main():
    ap = argparse.ArgumentParser(description='Free narration voice + word timings for blocky-town-shorts')
    ap.add_argument('story', nargs='?', help='path to story.json')
    ap.add_argument('--voice', default=None, help=f'alias ({", ".join(sorted(ALIASES))}), saved custom name, or Edge voice name. Default: story voice_name or {DEFAULT_VOICE}')
    ap.add_argument('--rate', default=None, help='speaking rate, e.g. +18%% (default) or +25%% for faster Shorts')
    ap.add_argument('--pitch', default=None, help='pitch shift, e.g. +0Hz, +4Hz, -3Hz')
    ap.add_argument('--gap', type=float, default=0.22, help='pause between lines in seconds (default 0.22)')
    ap.add_argument('--out', default=None, help='output folder (default: folder of story.json)')
    ap.add_argument('--no-set', action='store_true', help='do not change story.json')
    ap.add_argument('--voice-persist', action='store_true', help='also save the chosen --voice into story.json as voice_name')
    ap.add_argument('--list-voices', action='store_true'); ap.add_argument('--all', action='store_true', help='with --list-voices: list every English Edge voice')
    ap.add_argument('--save-voice', nargs=2, metavar=('NAME', 'EDGE_VOICE'), help='remember a custom voice choice')
    a = ap.parse_args()
    asyncio.run(run(a))


if __name__ == '__main__':
    main()
