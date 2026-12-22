"""Voice self-check (run BEFORE rendering; fix the script and run voicegen.py again if it fails).
Checks, for story.json:
  1. voice.wav exists and is readable -> length in seconds
  2. length is inside the target range (story "target_seconds", default 120; allowed 90..180)
  3. voice_timing.json has one entry per shot and every line text matches the shot's "say"
  4. every line has word times, in order, inside the line
  5. the last word time matches the audio length
Usage: python scripts/voice_check.py story/story.json [--target SECONDS]
Exit code 0 = PASS (safe to render), 1 = FAIL (do not render; regenerate).
"""
import argparse, json, os, re, sys, wave

def nrm(t): return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', '', str(t).lower())).strip()

def wav_seconds(path):
    w = wave.open(path); n = w.getnframes(); sr = w.getframerate(); w.close()
    return n / float(sr)

ap = argparse.ArgumentParser(); ap.add_argument('story'); ap.add_argument('--target', type=float, default=None); ap.add_argument('--demo', action='store_true', help='engine test only: skip the 90-180 s length rule'); a = ap.parse_args()
sd = os.path.dirname(os.path.abspath(a.story)); spec = json.load(open(a.story))
fail = []; ok = []
shots = spec.get('shots', [])
target = a.target or spec.get('target_seconds') or spec.get('length_seconds') or 120
target = float(target)
lo, hi = max(90.0, target * 0.88), min(180.0, target * 1.12)

# 1. voice file
vp = spec.get('voice') or 'voice.wav'
vpath = vp if os.path.isabs(vp) else os.path.join(sd, vp)
if os.path.exists(vpath):
    try: dur = wav_seconds(vpath); ok.append(f'voice file: {vp} ({dur:.2f} s)')
    except Exception as e: dur = None; fail.append(f'voice.wav cannot be read: {e}')
else: dur = None; fail.append(f'voice file missing: {vp} (run scripts/voicegen.py)')

# 2. timing file: every line
tp = spec.get('voice_timing') or 'voice_timing.json'
tpath = tp if os.path.isabs(tp) else os.path.join(sd, tp)
tim = None
if not os.path.exists(tpath): fail.append(f'{tp} missing (run scripts/voicegen.py)')
else:
    try: tim = json.load(open(tpath, encoding='utf-8'))
    except Exception as e: fail.append(f'{tp} cannot be read: {e}')
if tim is not None:
    if not isinstance(tim, list): fail.append(f'{tp} is not a list of lines'); tim = None
    elif len(tim) != len(shots): fail.append(f'{tp} has {len(tim)} lines but story has {len(shots)} shots (run voicegen.py again)')
    else: ok.append(f'lines: {len(tim)} of {len(shots)} shots timed')
if tim is not None and len(tim) == len(shots):
    bad_txt = [i + 1 for i, (ln, sh) in enumerate(zip(tim, shots)) if nrm(ln.get('text', '')) != nrm(sh.get('say', ''))]
    if bad_txt: fail.append(f'lines with changed text: {bad_txt} (run voicegen.py again)')
    prev = -1; bad_w = []
    for i, ln in enumerate(tim):
        ws = ln.get('words') or []
        a0, b0 = float(ln.get('start', 0)), float(ln.get('end', 0))
        if not ws: bad_w.append(i + 1); continue
        ts = [float(w[1]) for w in ws]
        lastw_end = float(ws[-1][2]); ld = max(0.05, b0 - a0)
        if any(ts[k] > ts[k + 1] + 1e-6 for k in range(len(ts) - 1)) or ts[0] < a0 - 0.35 or ts[-1] > b0 + 0.35: bad_w.append(i + 1)
        elif lastw_end < b0 - max(0.45, 0.30 * ld): bad_w.append(i + 1)   # words squeezed at the start of the line
        if float(ln.get('start', 0)) < prev - 0.05 and i: bad_w.append(i + 1)
        prev = float(ln.get('end', 0))
    if bad_w: fail.append(f'lines with broken or squeezed word times: {sorted(set(bad_w))} (run voicegen.py again)')
    else: ok.append('word times: in order and inside every line')
    last_end = float(tim[-1].get('end', 0)); last_word = float((tim[-1].get('words') or [['', last_end]])[-1][2] if tim[-1].get('words') else last_end)
    words = sum(len((sh.get('say') or '').split()) for sh in shots)
    if dur:
        if abs(dur - last_word) <= 0.75: ok.append(f'last word ends at {last_word:.2f} s, audio is {dur:.2f} s (match)')
        else: fail.append(f'last word ends at {last_word:.2f} s but audio is {dur:.2f} s (run voicegen.py again)')
        if a.demo: ok.append(f'length {dur:.1f} s (demo mode: the 90-180 s rule is skipped)')
        elif lo <= dur <= hi: ok.append(f'length {dur:.1f} s is inside the target range {lo:.0f}-{hi:.0f} s (target {target:.0f} s)')
        else: fail.append(f'length {dur:.1f} s is OUTSIDE the target range {lo:.0f}-{hi:.0f} s (target {target:.0f} s): write more/fewer words, then run voicegen.py again')
        ok.append(f'pace: {words} words, about {words / dur * 60:.0f} words/min, {len(shots)} shots')

for line in ok: print('  ok  ', line)
for line in fail: print('  FAIL', line)
if fail:
    print('VOICE CHECK: FAIL - fix the points above and run voicegen.py again. Do NOT render yet.'); sys.exit(1)
print('VOICE CHECK: PASS - safe to render.')
