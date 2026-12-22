"""The soundtrack, synthesized with numpy only: an original music-box lullaby (or a tense drone), sound effects on the
story's cues (including fight hits), and the voice-over on top if there is one."""
import wave
import numpy as np
SR = 44100
def _lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f > fc] = 0; return np.fft.irfft(X, len(x))
def _bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tone(f, d, dec=3.2):
    t = np.arange(int(d * SR)) / SR; e = np.exp(-t * dec) * np.minimum(1, t / 0.004)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + 0.18 * np.sin(2 * np.pi * 3.02 * f * t) * np.exp(-t * 9)) * e
def sfx(kind, rng):
    t = lambda d: np.arange(int(d * SR)) / SR
    if kind == 'pop': u = t(0.09); f = np.linspace(650, 1300, len(u)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 40), 0.2
    if kind == 'whoomp': u = t(0.6); return np.sin(2 * np.pi * (90 - 40 * u) * u) * np.exp(-u * 5) * (1 - np.exp(-u * 60)), 0.16
    if kind == 'boing': u = t(0.35); f = 300 + 500 * np.exp(-u * 18); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 9) * (1 - np.exp(-u * 200)), 0.14
    if kind == 'click': n = int(0.03 * SR); x = _bp(rng.normal(0, 1, n), 1800, 5000); return x / (np.abs(x).max() + 1e-9) * np.exp(-np.arange(n) / SR * 160), 0.2
    if kind == 'bell': return tone(hz(84), 1.2, 4) * 0.8 + tone(hz(79), 1.2, 4) * 0.5, 0.07
    if kind == 'sting':
        u = t(1.8); x = sum(np.sin(2 * np.pi * hz(m) * u * (1 + 0.004 * np.sin(u * 30))) for m in (40, 46, 47, 52, 53)) * np.exp(-u * 1.2); return x / (np.abs(x).max() + 1e-9), 0.22
    if kind == 'hush': u = t(1.4); return tone(hz(62), 1.4, 2.2) * 0.6, 0.05
    # ----- fight sounds -----
    if kind == 'whoosh':
        u = t(0.22); n = rng.normal(0, 1, len(u)); x = _bp(n, 500, 3200) * np.sin(np.pi * u / 0.22) ** 2; return x / (np.abs(x).max() + 1e-9), 0.16
    if kind == 'punch':
        u = t(0.22); thump = np.sin(2 * np.pi * (150 * np.exp(-u * 18) + 55) * u) * np.exp(-u * 22)
        n = _bp(rng.normal(0, 1, len(u)), 250, 2600) * np.exp(-u * 45); x = thump + 0.55 * n / (np.abs(n).max() + 1e-9); return x / (np.abs(x).max() + 1e-9), 0.42
    if kind == 'kick':
        u = t(0.30); thump = np.sin(2 * np.pi * (110 * np.exp(-u * 14) + 42) * u) * np.exp(-u * 16)
        n = _bp(rng.normal(0, 1, len(u)), 180, 1800) * np.exp(-u * 34); x = thump + 0.5 * n / (np.abs(n).max() + 1e-9); return x / (np.abs(x).max() + 1e-9), 0.46
    if kind == 'block':
        u = t(0.16); x = np.sin(2 * np.pi * 780 * u) * np.exp(-u * 46) + 0.6 * np.sin(2 * np.pi * 1320 * u) * np.exp(-u * 60) + 0.4 * _bp(rng.normal(0, 1, len(u)), 1500, 6000) * np.exp(-u * 70)
        return x / (np.abs(x).max() + 1e-9), 0.24
    if kind == 'smash':
        u = t(0.55); thump = np.sin(2 * np.pi * (95 * np.exp(-u * 10) + 34) * u) * np.exp(-u * 9)
        n = _bp(rng.normal(0, 1, len(u)), 120, 2400) * np.exp(-u * 18); x = thump + 0.8 * n / (np.abs(n).max() + 1e-9); return x / (np.abs(x).max() + 1e-9), 0.58
    if kind == 'fall':
        u = t(0.42); x = np.sin(2 * np.pi * (70 * np.exp(-u * 8) + 38) * u) * np.exp(-u * 11) + 0.35 * _bp(rng.normal(0, 1, len(u)), 80, 700) * np.exp(-u * 20)
        return x / (np.abs(x).max() + 1e-9), 0.36
    # ----- world, magic and damage sounds -----
    if kind == 'step':
        u = t(0.09); x = _bp(rng.normal(0, 1, len(u)), 110, 900) * np.exp(-u * 42); return x / (np.abs(x).max() + 1e-9), 0.14
    if kind == 'crack':
        u = t(0.36); n = _bp(rng.normal(0, 1, len(u)), 1800, 9000) * np.exp(-u * 24); ping = np.sin(2 * np.pi * 2100 * u) * np.exp(-u * 38) + 0.6 * np.sin(2 * np.pi * 3300 * u) * np.exp(-u * 55)
        x = 0.75 * n / (np.abs(n).max() + 1e-9) + ping; return x / (np.abs(x).max() + 1e-9), 0.36
    if kind == 'poof':
        u = t(0.55); x = _bp(rng.normal(0, 1, len(u)), 180, 2400) * np.sin(np.pi * u / 0.55) ** 2; return x / (np.abs(x).max() + 1e-9), 0.24
    if kind == 'magic':
        u = t(1.7); f = np.linspace(200, 1500, len(u)); x = sum(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.013 * j)) / SR) * (0.5 - 0.09 * j) for j in range(4)) * (1 - np.exp(-u * 4)) * np.exp(-u * 1.1)
        return x / (np.abs(x).max() + 1e-9), 0.26
    if kind == 'thunder':
        u = t(1.8); x = _bp(rng.normal(0, 1, len(u)), 28, 380) * np.exp(-u * 2.0) * (1 - np.exp(-u * 50)); return x / (np.abs(x).max() + 1e-9), 0.34
    if kind == 'crowd':
        u = t(2.2); x = _bp(rng.normal(0, 1, len(u)), 240, 1500) * np.minimum(1, u / 0.3) * np.minimum(1, (2.2 - u) / 0.5) * (0.75 + 0.25 * np.sin(u * 5.3))
        return x / (np.abs(x).max() + 1e-9), 0.085
    if kind == 'rain':
        u = t(3.2); x = _bp(rng.normal(0, 1, len(u)), 700, 6500) * np.minimum(1, u / 0.35) * np.minimum(1, (3.2 - u) / 0.6); return x / (np.abs(x).max() + 1e-9), 0.07
    return np.zeros(10), 0
def build(story, out_path):
    n = int((story.END + 0.5) * SR); mix = np.zeros(n); rng = np.random.default_rng(7)
    def put(x, t, g=1.0):
        i = int(max(0, t) * SR); m = min(len(x), n - i)
        if m > 0: mix[i:i + m] += x[:m] * g
    style = story.spec.get('music', 'lullaby'); beat = 60 / 92
    if style == 'lullaby':
        MEL = [77, 81, 84, 81, 79, 76, 72, None, 77, 81, 84, 86, 84, 81, 79, None, 74, 77, 81, 77, 76, 72, 74, None]
        dark = min([story.t0[i] for i, sh in enumerate(story.shots) if sh.get('mood') == 'dark'] or [1e9])   # the lullaby stops when the story turns
        for b in range(int(story.END / beat)):
            m = MEL[b % len(MEL)]; tb = 0.05 + b * beat
            if m and tb < min(story.END - 0.6, dark - 0.2): put(tone(hz(m), 1.6), tb, 0.07)
        for b in range(0, int(story.END / beat), 4):
            ch = [(53, 57, 60), (52, 55, 60), (50, 53, 57), (48, 52, 55), (46, 50, 53)][(b // 4) % 5]; tb = 0.05 + b * beat; d = 4 * beat; u = np.arange(int(d * SR)) / SR
            if tb < min(story.END - 1.0, dark - 0.5): put(sum(np.sin(2 * np.pi * hz(m) * u) for m in ch) * np.minimum(1, u / 0.6) * np.minimum(1, (d - u) / 0.6), tb, 0.02)
        if dark < 1e9:
            d = story.END - dark; u = np.arange(int(d * SR)) / SR; put((np.sin(2 * np.pi * hz(38) * u) + 0.6 * np.sin(2 * np.pi * hz(45) * u * 1.003)) * np.minimum(1, u / 0.4) * np.minimum(1, (d - u) / 0.4), dark, 0.05)
    elif style == 'tense':
        d = story.END; u = np.arange(int(d * SR)) / SR; put((np.sin(2 * np.pi * hz(38) * u) + 0.6 * np.sin(2 * np.pi * hz(45) * u * 1.003) + 0.3 * np.sin(2 * np.pi * hz(50) * u)) * np.minimum(1, u / 0.8) * np.minimum(1, (d - u) / 0.6), 0, 0.05)
    elif style == 'epic':                                                     # driving pulse for the LUXEN hero story
        b8 = 60 / 132; SEQ = [50, 57, 62, 57, 53, 60, 65, 60, 48, 55, 60, 55, 46, 53, 58, 53]
        for b in range(int(story.END / b8)):
            m = SEQ[b % len(SEQ)]; tb = 0.04 + b * b8; u = np.arange(int(0.22 * SR)) / SR
            x = (np.sin(2 * np.pi * hz(m) * u) + 0.4 * np.sin(2 * np.pi * hz(m + 12) * u)) * np.exp(-u * 10) * np.minimum(1, u / 0.006); put(x, tb, 0.10)
        for b in range(0, int(story.END / b8), 2):
            tb = 0.04 + b * b8; u = np.arange(int(0.3 * SR)) / SR
            put(np.sin(2 * np.pi * (55 + 12 * np.sin(2 * np.pi * 42 * u)) * u) * np.exp(-u * 9), tb, 0.15)
        for b in range(0, int(story.END / b8), 8):
            tb = 0.04 + b * b8; ch = [(53, 57, 60), (48, 52, 55), (46, 50, 53), (45, 48, 52)][(b // 8) % 4]; u = np.arange(int(1.1 * SR)) / SR
            put(sum(np.sin(2 * np.pi * hz(m) * u) for m in ch) * np.minimum(1, u / 0.3) * np.minimum(1, (1.1 - u) / 0.4), tb, 0.018)
    for kind, t in story.events():
        if kind == 'cut': continue
        x, g = sfx(kind, rng); put(x, t, g)
    mus = mix / (np.abs(mix).max() + 1e-9) * (0.32 if story.voice else 0.55)
    if story.voice:
        w = wave.open(story.voice); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
        if w.getnchannels() == 2: v = v.reshape(-1, 2).mean(1)
        if w.getframerate() != SR: v = np.interp(np.arange(int(len(v) * SR / w.getframerate())) * w.getframerate() / SR, np.arange(len(v)), v)
        v = v / (np.abs(v).max() + 1e-9) * 0.85; m = min(len(v), n); mus[:m] += v[:m]
    mus *= np.minimum(1, (n - np.arange(n)) / (0.4 * SR)); mus = np.clip(mus, -1, 1)
    o = wave.open(out_path, 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mus * 32767).astype(np.int16).tobytes()); o.close()
    return out_path
