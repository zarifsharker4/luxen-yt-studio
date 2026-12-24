"""Kokoro TTS voice generator for blocky-town-shorts (local, offline).

Writes voice.wav + voice_timing.json + captions.txt next to story.json, same
format as voicegen.py, so voice_check.py and the render engine work unchanged.
"""
import argparse, json, os, re, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import to_wav

DEFAULT_MODEL_DIR = os.path.join(os.path.dirname(HERE), '..', 'kokoro_models')
MODEL_NAME = 'kokoro-v1.0.fp16.onnx'
VOICES_NAME = 'voices-v1.0.bin'

ALIASES = {
    'narrator': ('am_michael', 1.18),
    'roger': ('am_michael', 1.18),
    'guy': ('am_adam', 1.18),
    'andrew': ('am_liam', 1.18),
    'brian': ('am_echo', 1.20),
    'ryan': ('bm_george', 1.18),
    'emma': ('af_heart', 1.18),
    'ana': ('af_sky', 1.16),
    'lux': ('am_liam', 1.24),
    'aurora': ('af_heart', 1.22),
    'pip': ('af_bella', 1.24),
    'bruno': ('am_adam', 1.12),
    'kora': ('bf_emma', 1.19),
    'dax': ('am_onyx', 1.07),
    'nomen': ('am_fenrir', 1.08),
    'vex': ('am_onyx', 1.08),
    'mira': ('af_nicole', 1.20),
    'brak': ('am_echo', 1.15),
    'ignis': ('am_eric', 1.18),
    'ventus': ('am_puck', 1.20),
    'terra': ('af_sarah', 1.18),
    'am_adam': ('am_adam', 1.0),
    'am_michael': ('am_michael', 1.0),
}

# Roblox-style voice profile applied to every character.
# Pitch is shifted up in semitones; speed multiplies each character's base speed.
VOICE_STYLE = {'pitch_semitones': 5, 'speed': 1.06}

def resolve(name, default_speed=None):
    name = (name or '').strip()
    if name in ALIASES:
        v, sp = ALIASES[name.lower() if name.lower() in ALIASES else name]
        return v, (default_speed if default_speed is not None else sp)
    low = name.lower()
    if low in ALIASES:
        v, sp = ALIASES[low]
        return v, (default_speed if default_speed is not None else sp)
    # direct kokoro voice name
    return name, (default_speed if default_speed is not None else 1.18)

def group_word_timings(timings):
    groups = []
    cur = []
    for t in timings:
        if t.phoneme == ' ':
            if cur:
                groups.append(cur); cur = []
        else:
            cur.append(t)
    if cur:
        groups.append(cur)
    out = []
    for g in groups:
        out.append((g[0].start, g[-1].end))
    return out


def _time_stretch(signal, rate, n_fft=1024, hop_length=256):
    signal = np.asarray(signal, dtype=np.float64)
    if len(signal) < n_fft:
        # pad short signals so the STFT has at least one frame
        signal = np.pad(signal, (0, n_fft - len(signal)))
    window = np.hanning(n_fft)
    n_frames = 1 + (len(signal) - n_fft) // hop_length
    stft = np.zeros((n_frames, n_fft // 2 + 1), dtype=complex)
    for i in range(n_frames):
        stft[i] = np.fft.rfft(signal[i * hop_length:i * hop_length + n_fft] * window)
    mag = np.abs(stft)
    phase = np.angle(stft)
    hop_out = max(1, int(hop_length * rate))
    out_len = int(len(signal) * rate)
    out = np.zeros(out_len + n_fft, dtype=np.float64)
    phase_acc = phase[0].copy()
    freqs = 2 * np.pi * np.arange(n_fft // 2 + 1) / n_fft
    for i in range(n_frames):
        if i > 0:
            delta = phase[i] - phase[i - 1] - hop_length * freqs
            delta = np.angle(np.exp(1j * delta))
            phase_acc = phase_acc + hop_out * freqs + delta
        frame = np.fft.irfft(mag[i] * np.exp(1j * phase_acc), n=n_fft)
        pos = i * hop_out
        if pos + n_fft <= len(out):
            out[pos:pos + n_fft] += frame * window
    if out_len < len(out):
        out = out[:out_len]
    # normalize overlap-add gain
    peak = np.abs(out).max()
    if peak > 0:
        out = out / peak * min(1.0, np.abs(signal).max() or 1.0)
    return out


def _resample(x, n):
    x = np.asarray(x, dtype=np.float64)
    if len(x) == n:
        return x
    if len(x) < 2:
        return np.resize(x, n)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


def pitch_shift(signal, sr, semitones):
    signal = np.asarray(signal, dtype=np.float64)
    if semitones == 0:
        return signal.astype(np.float32)
    factor = 2.0 ** (semitones / 12.0)
    stretched = _time_stretch(signal, factor)
    out = _resample(stretched, len(signal))
    return out.astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('story')
    ap.add_argument('--voice', default=None)
    ap.add_argument('--speed', type=float, default=None)
    ap.add_argument('--model-dir', default=None)
    ap.add_argument('--gap', type=float, default=0.22)
    args = ap.parse_args()

    spec = json.load(open(args.story, encoding='utf-8'))
    shots = spec.get('shots', [])
    lines = [sh.get('say', '').strip() for sh in shots]
    if not lines:
        raise SystemExit('no shots')

    model_dir = args.model_dir
    if not model_dir:
        for cand in (DEFAULT_MODEL_DIR, os.path.join(HERE, 'kokoro_models'), os.path.join(os.getcwd(), 'kokoro_models')):
            if os.path.exists(os.path.join(cand, MODEL_NAME)):
                model_dir = cand; break
    if not model_dir or not os.path.exists(os.path.join(model_dir, MODEL_NAME)):
        raise SystemExit('Kokoro model files not found. Set --model-dir.')

    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(model_dir, MODEL_NAME), os.path.join(model_dir, VOICES_NAME))

    default_voice = args.voice or spec.get('voice_name') or 'narrator'
    dv, dsp = resolve(default_voice, args.speed)

    sr = 24000
    chunks = []
    timing = []
    t = 0.0
    for i, text in enumerate(lines):
        sh = shots[i] if i < len(shots) else {}
        if not text:
            timing.append({'text': '', 'start': round(t, 3), 'end': round(t, 3), 'words': []})
            continue
        ov = sh.get('voice')
        if ov:
            vn, vsp = resolve(ov, None)
            # speed from rate if present
            rate = sh.get('rate')
            if rate is not None:
                try:
                    vsp = 1.0 + float(str(rate).replace('%','').replace('+',''))/100.0
                except Exception:
                    pass
            if sh.get('speed') is not None:
                vsp = float(sh['speed'])
            if args.speed is not None:
                vsp = args.speed
        else:
            vn, vsp = dv, dsp
            if args.speed is not None:
                vsp = args.speed
            rate = sh.get('rate')
            if rate is not None and ov is None and sh.get('speed') is None and args.speed is None:
                try:
                    vsp = 1.0 + float(str(rate).replace('%','').replace('+',''))/100.0
                except Exception:
                    pass
        if sh.get('speed') is not None and ov is None:
            vsp = float(sh['speed'])

        vsp = vsp * VOICE_STYLE['speed']
        samples, sr, timings = k.create_timed(text, voice=vn, speed=vsp, lang='en-us')
        samples = np.asarray(samples, dtype=np.float32)
        samples = pitch_shift(samples, sr, VOICE_STYLE['pitch_semitones'])
        dur = len(samples) / sr
        # group phoneme timings into word timings
        groups = group_word_timings(timings)
        sw = text.split()
        if len(groups) != len(sw):
            # fallback: distribute evenly
            groups = [(j*dur/len(sw), (j+1)*dur/len(sw)) for j in range(len(sw))]
        word_times = []
        for j, w in enumerate(sw):
            s, e = groups[j]
            word_times.append([w, round(t + s, 3), round(t + e, 3)])
        # normalize end
        if word_times:
            word_times[-1][2] = round(t + dur, 3)
        timing.append({'text': text, 'start': round(t, 3), 'end': round(t + dur, 3),
                       'words': word_times})
        chunks.append(samples)
        t += dur
        if i < len(lines) - 1:
            chunks.append(np.zeros(int(args.gap * sr), dtype=np.float32))
            t += args.gap
        print(f'  line {i+1}/{len(lines)}  {dur:4.2f}s  {text[:56]}', flush=True)

    audio = np.concatenate(chunks) if chunks else np.zeros(sr, dtype=np.float32)
    mx = np.abs(audio).max()
    if mx > 0:
        audio = audio / mx * 0.89
    out_dir = os.path.dirname(os.path.abspath(args.story))
    os.makedirs(out_dir, exist_ok=True)
    wav_path = os.path.join(out_dir, 'voice.wav')
    w = wave.open(wav_path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    json.dump(timing, open(os.path.join(out_dir, 'voice_timing.json'), 'w', encoding='utf-8'), indent=1)
    open(os.path.join(out_dir, 'captions.txt'), 'w', encoding='utf-8').write(
        '\n'.join(f'[{ln["start"]:6.2f} - {ln["end"]:6.2f}] {ln["text"]}' for ln in timing))
    if not args.no_set if hasattr(args, 'no_set') else True:
        spec['voice'] = 'voice.wav'
        json.dump(spec, open(args.story, 'w', encoding='utf-8'), indent=1)
    total = timing[-1]['end'] if timing else 0.0
    words = sum(len((sh.get('say') or '').split()) for sh in shots)
    print(f'wrote {wav_path} ({total:.1f}s, ~{words/max(0.01,total/60):.0f} words/min)')

if __name__ == '__main__':
    # add no_set manually
    import argparse as _a
    # re-parse not needed; handle attribute
    main()