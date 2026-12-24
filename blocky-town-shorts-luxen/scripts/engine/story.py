"""Turns a story plan (story.json) into frames. See reference/plan.md for the format.
Timing comes from the narration: each shot's "say" text (and the voice file, if there is one) sets how long the shot
lasts and when every word lands, so events can be pinned to words ("at": "strangers").
If a voice_timing.json (written by scripts/voicegen.py) sits next to story.json, the exact word times from the voice
generator are used instead of estimated ones.

Lux (LUXEN) is always loaded as the default main character: if "lux" is missing from "cast", the channel look is added.
Fighting: a shot can carry a "fight" block (who fights whom, where, who wins, timed to the narration) or single
actor events with "move": "punch" | "kick" | "block" | "dodge" | "fall". See reference/plan.md."""
import json, math, os, re, wave
import numpy as np
from PIL import Image, ImageDraw
from .blocky import Box, Poly, Cam, render, rot_z, rot_y, rot_x
from .look import cl, ease, soft, backe, spring, lerp, V, Sky, LIGHT
from .people import char, head_boxes, face_rec, faces, decal, GESTURES, SKIN, LUX
def wear(L): return {k: L[k] for k in ('outfit', 'graphic', 'accent', 'shoes') if k in L}
from . import sets as S
from . import fx

QUALITY = {'fast': (540, 960, 1), 'clean': (720, 1280, 1), 'standard': (720, 1280, 2), 'hd': (1080, 1920, 2)}
WPS = 3.6                                                              # weighted words per second when there is no voice file (~3.2 real words/s)
MOVE_DUR = {'punch': 0.42, 'kick': 0.52, 'block': 0.48, 'dodge': 0.42, 'fall': 0.75, 'jump': 0.50, 'grab': 0.40, 'throw': 0.60, 'swing': 0.45, 'knockback': 0.35, 'wall_hit': 0.40, 'ground_hit': 0.40}

def _weight(w): return 0.55 + 0.11 * len(re.sub(r'[^A-Za-z0-9]', '', w)) + (0.35 if w[-1:] in '.!?' else 0.18 if w[-1:] in ',;:' else 0)
def read_wav(path):
    w = wave.open(path); n = w.getnframes(); x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2: x = x.reshape(-1, 2).mean(1)
    return x, w.getframerate()
def _norm_txt(t): return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', '', str(t).lower())).strip()
def _rot_axis(axis, ang):
    a = np.asarray(axis, float); a = a / (np.linalg.norm(a) + 1e-9); c, s = math.cos(ang), math.sin(ang); x, y, z = a
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
def topple(B, F, pivot, axis, ang):
    """Tip a whole character over around `pivot` (used for a knock-down fall)."""
    Rm = _rot_axis(axis, ang); pivot = np.asarray(pivot, float)
    for o in B:
        if isinstance(o, Poly):
            o.v = (o.v - pivot) @ Rm.T + pivot; o.n = Rm @ o.n; o.c = o.v.mean(0)
        else:
            o.c = Rm @ (o.c - pivot) + pivot; o.R = Rm @ o.R
    for d in F:
        d['c'] = Rm @ (d['c'] - pivot) + pivot; d['R'] = Rm @ d['R']

class Story:
    def __init__(s, path, quality=None):
        s.dir = os.path.dirname(os.path.abspath(path)); s.spec = json.load(open(path))
        q = quality or s.spec.get('quality', 'standard'); s.W, s.H, s.ss = QUALITY.get(q, QUALITY['standard']); s.k = s.W / 1080
        s.fps = 15; s.sky = Sky(s.W, s.H);         s.cast = dict(s.spec.get('cast', {}))
        if s.spec.get('hero') == 'lux' or 'lux' in s.cast or s.spec.get('use_lux'):
            s.cast.setdefault('lux', dict(LUX))                               # Lux (LUXEN) is the hero only when this story asks for him
        s.hot = {w.lower() for w in s.spec.get('hot_words', [])}
        s.shots = s.spec['shots']; s._timing(); s._build_fights()

    # ---------- timing ----------
    def _timing(s):
        words = [[w for w in sh.get('say', '').split()] for sh in s.shots]
        vo = s.spec.get('voice'); s.voice = None
        if vo:
            p = vo if os.path.isabs(vo) else os.path.join(s.dir, vo)
            if os.path.exists(p) and p.lower().endswith('.wav'): s.voice = p
        if s.voice:                                                       # spread shots over the voice, cutting in its pauses
            x, sr = read_wav(s.voice); D = len(x) / sr; e = np.sqrt(np.convolve(x ** 2, np.ones(int(sr * 0.03)) / int(sr * 0.03), 'same'))
            act = np.where(e > 10 ** (-40 / 20))[0]; v0 = act[0] / sr if len(act) else 0.0; v1 = act[-1] / sr if len(act) else D
            wt = [sum(_weight(w) for w in ws) or 0.5 for ws in words]; cum = np.cumsum([0] + wt) / sum(wt); bounds = [v0]
            quiet = e < 10 ** (-38 / 20)
            for c in cum[1:-1]:
                tgt = v0 + c * (v1 - v0); a, b = int(max(0, tgt - 0.7) * sr), int(min(D, tgt + 0.7) * sr); seg = quiet[a:b]
                if seg.any():
                    idx = np.where(seg)[0]; bounds.append((a + idx[np.argmin(np.abs(idx + a - tgt * sr))]) / sr)
                else: bounds.append(tgt)
            bounds.append(v1); s.lead = 0.0; s.vo_offset = 0.0
            s.t0 = [0.0] + [b - 0.05 for b in bounds[1:-1]]; s.t1 = s.t0[1:] + [v1 + 0.6]; s.speech = [(bounds[i], bounds[i + 1]) for i in range(len(s.shots))]
        else:
            s.t0, s.t1, s.speech = [], [], []; t = 0.0
            for ws in words:
                dur = sum(_weight(w) for w in ws) / WPS; a = t + 0.2; s.t0.append(t); s.speech.append((a, a + dur)); t = a + dur + 0.2; s.t1.append(t)
            s.t1[-1] += 0.5
            tl = s.spec.get('target_length')                              # optional: stretch/shrink the whole video to exactly this many seconds
            if tl and s.t1[-1] > 0:
                f = float(tl) / s.t1[-1]; s.t0 = [x * f for x in s.t0]; s.t1 = [x * f for x in s.t1]; s.speech = [(a * f, b * f) for a, b in s.speech]
        s.END = s.t1[-1]; s.word_t = []
        for i, ws in enumerate(words):                                    # word start times, spread by word length inside the spoken span
            a, b = s.speech[i]; wts = [_weight(w) for w in ws]; tot = sum(wts) or 1; c = a; lst = []
            for w, x in zip(ws, wts): lst.append((w, c)); c += (b - a) * x / tot
            s.word_t.append(lst)
        s._apply_voice_timing(words)                                      # exact word/line times from voicegen.py, if present
        s.caps = []
        for lst in s.word_t:
            cur = []
            for j, (w, t) in enumerate(lst):
                cur.append((w, t))
                if w[-1:] in '.,!?;:' or len(cur) == 2 or j == len(lst) - 1: s.caps.append((cur[0][1] - 0.04, [x[0] for x in cur])); cur = []
    def _apply_voice_timing(s, words):
        """Use exact word times from voicegen.py (voice_timing.json next to story.json) when the lines match the shots."""
        vt = s.spec.get('voice_timing') or 'voice_timing.json'
        p = vt if os.path.isabs(vt) else os.path.join(s.dir, vt)
        if not os.path.exists(p): return
        try: tim = json.load(open(p, encoding='utf-8'))
        except Exception as e: print('voice_timing.json ignored:', e); return
        if not isinstance(tim, list) or len(tim) != len(s.shots): print(f'voice_timing.json has {len(tim) if isinstance(tim, list) else "?"} lines, story has {len(s.shots)} shots: using estimated times'); return
        for i, (ln, ws) in enumerate(zip(tim, words)):
            if _norm_txt(ln.get('text', '')) != _norm_txt(' '.join(ws)): print(f'voice_timing.json line {i + 1} does not match the shot text: using estimated times'); return
        t0 = []; t1 = []; speech = []; word_t = []
        for i, (ln, ws) in enumerate(zip(tim, words)):
            a, b = float(ln['start']), float(ln['end']); speech.append((a, b))
            t0.append(max(0.0, a - 0.06) if i == 0 else max(t0[-1] + 0.05, a - 0.06))
            tw = [float(w[1]) for w in ln.get('words', [])]
            if len(tw) != len(ws):                                          # fall back to proportional for this line only
                wts = [_weight(w) for w in ws]; tot = sum(wts) or 1; c = a; tw = []
                for w, x in zip(ws, wts): tw.append(c); c += (b - a) * x / tot
            word_t.append(list(zip(ws, tw)))
        for i in range(len(t0)):
            t1.append((t0[i + 1] - 0.05) if i + 1 < len(t0) else speech[-1][1] + 0.9)
            t1[i] = max(t1[i], speech[i][1] + 0.05)
        s.t0, s.t1, s.speech, s.word_t = t0, t1, speech, word_t; s.END = t1[-1]; s.voice_timed = True
    def at(s, i, v, default=0.0):
        """An event time inside shot i: a number (seconds into the shot) or a word from the shot's line ('word' or 'word#2')."""
        if v is None: return s.t0[i] + default
        if isinstance(v, (int, float)): return s.t0[i] + float(v)
        name, _, n = str(v).lower().partition('#'); n = int(n or 1); hits = [t for w, t in s.word_t[i] if re.sub(r'[^a-z0-9\']', '', w.lower()) == re.sub(r'[^a-z0-9\']', '', name)]
        return (hits[min(n, len(hits)) - 1] - 0.05) if hits else s.t0[i] + default
    def shot_at(s, t):
        for i in range(len(s.shots)):
            if t < s.t1[i]: return i
        return len(s.shots) - 1

    # ---------- fighting ----------
    def _build_fights(s):
        """Turn each shot's "fight" block and actor "move" events into timed beats:
        {t, who, move, target, result, finish}. result = hit | finisher | block | None."""
        s.beats = []
        for i, sh in enumerate(s.shots):
            beats = []
            for a in sh.get('actors', []):
                for e in a.get('events', []):
                    if e.get('move'):
                        beats.append(dict(t=s.at(i, e.get('at')), who=a['who'], move=e['move'], target=e.get('target'), result=e.get('result'), hit=e.get('hit', True)))
            f = sh.get('fight')
            if f: beats += s._auto_fight(i, sh, f)
            beats.sort(key=lambda b: b['t']); s.beats.append(beats)
    def _auto_fight(s, i, sh, f):
        a, b = f['a'], f['b']; w = f.get('winner', a); loser = b if w == a else a
        t0 = s.at(i, f.get('start', 0.05), 0.05); t1 = s.at(i, f.get('end')) if f.get('end') is not None else s.t1[i] - 0.25
        wm = f.get('winner_moves') or ['punch', 'punch', 'kick', 'punch']; lm = f.get('loser_moves') or ['block', 'punch', 'dodge', 'punch']
        finish = f.get('finish', 'knockback'); n = max(len(wm), len(lm), 1); span = max(0.25, t1 - t0); step = min(float(f.get('beat', 0.55)), span / n)
        out = []
        for k in range(n):
            t = t0 + k * step
            if k < len(wm):
                mv = wm[k]; last = (k >= len(wm) - 1)
                out.append(dict(t=t, who=w, move=mv, target=loser, result=('finisher' if last and finish != 'none' else 'hit'), finish=(finish if last else None)))
            if k < len(lm):
                mv = lm[k]; t2 = t + step * 0.5
                if t2 < t1 - 0.05: out.append(dict(t=t2, who=loser, move=mv, target=w, result=None))
        return out
    def _base_pos(s, i, who):
        sh = s.shots[i]; set_name = sh.get('set', 'bedroom')
        for a in sh.get('actors', []):
            if a['who'] == who:
                if 'at' in a: return V(*a['at'])
                return S.SLOTS.get(set_name, {}).get(a.get('slot'), (V(0, 0, 0), 0.0, 'stand'))[0]
        return None
    def move_state(s, i, who, t, yaw):
        """Additive pose from fight beats active at time t for actor `who`."""
        out = dict(armL=None, armR=None, legR=0.0, legL=0.0, lean=0.0, hip=0.0, off=V(0, 0, 0), fall=0.0, fall_dir=None, roll=0.0, expr=None)
        if not s.beats[i]: return out
        for bt in s.beats[i]:
            dt = t - bt['t']
            if dt < 0: continue
            mv = bt['move']; w = bt['who']
            if w == who and mv in ('punch', 'kick', 'swing', 'throw', 'jump', 'grab'):
                dur = MOVE_DUR[mv]
                if dt > dur + 0.2: continue
                dash = 0.0
                if mv in ('punch', 'swing', 'throw'):
                    if dt < 0.10: k = -0.55 * (dt / 0.10); l = -0.10 * (dt / 0.10); dash = -0.05 * (dt / 0.10)
                    elif dt < 0.21: u = ease((dt - 0.10) / 0.11); k = -0.55 + 2.20 * u; l = -0.10 + 0.30 * u; dash = -0.05 + (0.40 if mv == 'throw' else 0.33) * u
                    else: u = ease(cl((dt - 0.21) / 0.22)); k = 1.65 * (1 - u); l = 0.20 * (1 - u); dash = (0.35 if mv == 'throw' else 0.28) * (1 - u)
                    out['armR'] = (k, -0.12); out['armL'] = (1.25, -0.30); out['lean'] += l
                elif mv == 'kick':
                    if dt < 0.13: k = -0.35 * (dt / 0.13); l = -0.14 * (dt / 0.13); dash = -0.04 * (dt / 0.13)
                    elif dt < 0.26: u = ease((dt - 0.13) / 0.13); k = -0.35 + 1.95 * u; l = -0.14 - 0.22 * u; dash = -0.04 + 0.30 * u
                    else: u = ease(cl((dt - 0.26) / 0.26)); k = 1.60 * (1 - u); l = -0.36 * (1 - u); dash = 0.26 * (1 - u)
                    out['legR'] = k; out['armL'] = (1.1, -0.2); out['armR'] = (0.9, -0.1); out['lean'] += l; out['hip'] += 0.04 * abs(k) / 1.6
                elif mv == 'jump':
                    if dt < 0.15: ph = dt / 0.15
                    elif dt < 0.35: ph = 1.0
                    else: ph = 1 - (dt - 0.35) / 0.15
                    ph = max(0.0, min(1.0, ph))
                    out['hip'] += 0.18 * ph; out['legR'] = 1.2 * ph; out['legL'] = -0.8 * ph
                    out['armL'] = (0.6, 0.1); out['armR'] = (0.6, 0.1); dash = 0.18 * ph
                elif mv == 'grab':
                    if dt < 0.12: a = dt / 0.12
                    elif dt < dur - 0.1: a = 1.0
                    else: a = max(0.0, (dur - dt) / 0.1)
                    out['armL'] = (1.1 * a, -0.2 * a); out['armR'] = (1.1 * a, -0.2 * a); out['lean'] += 0.08 * a; dash = 0.05 * a
                if bt.get('target'):
                    tp = s._base_pos(i, bt['target']); mp = s._base_pos(i, who)
                    if tp is not None and mp is not None:
                        d = tp - mp; d[1] = 0; n = np.linalg.norm(d)
                        if n > 1e-6: out['off'] = out['off'] + (d / n) * dash
            elif w == who and mv in ('block', 'dodge'):
                dur = MOVE_DUR[mv]
                if dt > dur + 0.15: continue
                a = ease(cl(dt / 0.08)) * (1 - ease(cl((dt - (dur - 0.14)) / 0.14)))
                fw = V(math.sin(yaw), 0, math.cos(yaw)); rt = V(fw[2], 0, -fw[0])
                if mv == 'block': out['armL'] = (1.35 * a, -0.32 * a); out['armR'] = (1.35 * a, -0.32 * a); out['lean'] -= 0.06 * a; out['hip'] -= 0.05 * a
                else: out['off'] = out['off'] - fw * 0.38 * a + rt * 0.30 * a; out['lean'] -= 0.42 * a; out['roll'] = 0.25 * a
            elif w == who and mv == 'fall' and not bt.get('target'):
                if dt < 1.3:
                    fw = V(math.sin(yaw), 0, math.cos(yaw)); out['fall'] = max(out['fall'], 1.48 * ease(cl(dt / 0.42))); out['fall_dir'] = -fw
                    out['expr'] = 'hurt' if dt < 0.45 else 'sleep'
            if bt.get('target') == who and bt.get('result') in ('hit', 'finisher', 'block', 'knockback', 'wall_hit', 'ground_hit'):
                if bt['result'] == 'block':
                    if dt < 0.36:
                        u = ease(cl(dt / 0.07)) * (1 - ease(cl((dt - 0.16) / 0.14)))
                        out['armL'] = (1.35, -0.32); out['armR'] = (1.35, -0.32); out['lean'] -= 0.12 * u
                    continue
                res = bt['result']
                ap = s._base_pos(i, bt['who']); mp = s._base_pos(i, who); kd = None
                if ap is not None and mp is not None:
                    dd = mp - ap; dd[1] = 0; n = np.linalg.norm(dd)
                    if n > 1e-6: kd = dd / n
                if kd is None: kd = -V(math.sin(yaw), 0, math.cos(yaw))
                if res in ('knockback', 'wall_hit', 'ground_hit'):
                    if dt < 0.7:
                        dist = 0.55 * (1 - math.exp(-dt * 9)) * (1 - ease(cl((dt - 0.18) / 0.4))); rec = math.exp(-dt * 5.0)
                        out['lean'] -= 0.35 * rec; out['off'] = out['off'] + kd * dist
                    if dt < 0.45: out['expr'] = 'hurt'
                    continue
                fin = res == 'finisher'
                if fin:
                    if dt < 1.8:
                        dist = 1.02 * ease(cl(dt / 0.38)); rec = math.exp(-dt * 4.0)
                        out['lean'] -= 0.55 * rec; out['off'] = out['off'] + kd * dist
                        if dt > 0.10:
                            out['fall'] = max(out['fall'], 1.48 * ease(cl((dt - 0.10) / 0.42))); out['fall_dir'] = kd
                        out['expr'] = 'hurt' if dt < 0.72 else 'sleep'
                else:
                    if dt < 0.8:
                        dist = 0.42 * (1 - math.exp(-dt * 9)) * (1 - ease(cl((dt - 0.15) / 0.5))); rec = math.exp(-dt * 6.0)
                        out['lean'] -= 0.50 * rec; out['off'] = out['off'] + kd * dist
                        if dt < 0.55: out['expr'] = 'hurt'
        return out

    # ---------- people ----------
    def look(s, who):
        c = dict(shirt=(80, 150, 230), pants=(50, 56, 80), hair=(70, 46, 30), style='short', skin=SKIN, scale=1.0); c.update(s.cast.get(who, {}))
        return {k: (tuple(v) if isinstance(v, list) else v) for k, v in c.items()}
    def actor_state(s, i, a, t):
        sh0 = s.shots[i]; de = a.get('expr', 'smile')
        if sh0.get('who') == a['who'] and sh0.get('expr'): de = sh0['expr']       # per-line expression: the speaking actor's face matches the line
        st = dict(pose=a.get('pose', 'stand'), expr=de, gesture=a.get('gesture', 'none'), look=a.get('look', 0.0), tilt=0.0,
                  g_prev='none', g_t=-9, p_t=-9, p_prev=None, stop_t=None, wear={}, dust_t=None)
        for ev in sorted(a.get('events', []), key=lambda e: s.at(i, e.get('at'))):
            te = s.at(i, ev.get('at'))
            if te > t: break
            if 'expr' in ev: st['expr'] = ev['expr']
            if 'gesture' in ev: st['g_prev'], st['gesture'], st['g_t'] = st['gesture'], ev['gesture'], te
            if 'pose' in ev:
                if st['pose'] == 'walk': st['stop_t'] = te
                st['p_prev'], st['pose'], st['p_t'] = st['pose'], ev['pose'], te
            if 'look' in ev: st['look'] = ev['look']
            if 'wear' in ev: st['wear'] = dict(st['wear'], **ev['wear'])   # change clothes mid-shot (torn jacket etc.)
            if ev.get('dust'): st['dust_t'] = te                          # turn to dust
            if 'doze' in ev:
                if ev['doze']: st['doze_t'] = te
                else: st.pop('doze_t', None)
        return st
    def build_actor(s, i, a, t, set_name):
        st = s.actor_state(i, a, t); L = s.look(a['who'])
        if st['wear']: L = dict(L, **{k: (tuple(v) if isinstance(v, list) else v) for k, v in st['wear'].items()})
        sc = L.get('scale', 1.0); slot = S.SLOTS.get(set_name, {}).get(a.get('slot'), (V(0, 0, 0), 0.0, 'stand'))
        pos = V(*a['at']) if 'at' in a else slot[0]; yaw = a.get('yaw', slot[1])
        mv = s.move_state(i, a['who'], t, yaw)
        ph0 = (abs(hash(a['who'])) % 17) * 0.37
        breath = math.sin(t * 2.6 + ph0)                                  # continuous subtle idle breathing
        def arms():
            g1 = GESTURES.get(st['gesture'], GESTURES['none']); g0 = GESTURES.get(st['g_prev'], GESTURES['none']); k = backe((t - st['g_t']) / 0.22, 1.5) if st['g_t'] > -9 else 1.0
            mix = lambda p, q: tuple(p[j] + (q[j] - p[j]) * k for j in range(2))
            aL_, aR_, ln_ = mix(g0[0], g1[0]), mix(g0[1], g1[1]), g0[2] + (g1[2] - g0[2]) * k
            sw = 0.18 * breath                                            # visible idle arm life
            return (aL_[0] + sw, aL_[1] + abs(sw) * 0.6), (aR_[0] - sw, aR_[1] + abs(sw) * 0.6), ln_ + 0.018 * breath
        pose = st['pose']; hyaw = float(st['look']) if not isinstance(st['look'], str) else {'left': 0.45, 'right': -0.45, 'camera': 0.0}.get(st['look'], 0.0)
        tilt = (-0.35 * ease((t - st['doze_t']) / 0.6) if 'doze_t' in st and pose != 'stand' else 0.0) + 0.18 * math.sin(t * 1.9 + ph0)
        if pose == 'tucked':
            if set_name == 'apartment': hp = pos; ss = sc * 0.9
            else: hp = S.HEAD_BED; ss = sc
            R = rot_z(0.15); return head_boxes(hp, R, L['skin'], L['hair'], L['style'], ss), [face_rec(hp, R, st['expr'], ss)], hp
        if pose == 'sit_up':
            j = backe((t - st['p_t']) / 0.25, 1.6) if st['p_t'] > -9 else 1.0
            base = (pos - V(-1.3, 1.17, -1.6) + V(-0.95, 0.0, -1.6)) if set_name == 'apartment' else V(-1.2, 0.0, -1.6)
            aL, aR, ln = arms(); b, f = char(base, 0.0, L['shirt'], L['pants'], L['skin'], L['hair'], L['style'], st['expr'], aL, aR, hip_h=0.82 + 0.06 * j, legs=False, s=0.95 * sc, hyaw=hyaw, **wear(L))
            return b, f, f[0]['c']
        aL, aR, ln = arms(); walk = 0.0; p = pos.copy(); bob = 0.08 * breath
        if pose in ('stand', 'guard', 'none'):
            p = p + V(0.12 * math.sin(t * 1.7 + ph0), 0.0, 0.10 * math.cos(t * 1.3 + ph0))
            hyaw = hyaw + 0.28 * math.sin(t * 0.9 + ph0)
        if pose == 'walk' or st.get('p_prev') == 'walk':
            v = a.get('speed', 1.3); d = V(*a.get('dir', [0, 0, 1])); d = d / (np.linalg.norm(d) + 1e-9)
            t_start = st['p_t'] if st['p_t'] > -9 else s.t0[i]
            t_end = st['stop_t'] if st['stop_t'] is not None else t
            dt_w = max(0.0, t_end - t_start)
            p = pos + d * v * dt_w
            target_yaw = math.atan2(d[0], d[2])                           # smoothly turn to face walking direction!
            dyaw = (target_yaw - yaw + math.pi) % (2 * math.pi) - math.pi
            yaw = yaw + dyaw * ease((t - t_start) / 0.28)
            if pose == 'walk':
                ph = dt_w * 9.5 + ph0; walk = 0.55 * math.sin(ph)
                aL, aR = (-walk * 0.85, 0.06), (walk * 0.85, 0.06)
                bob = abs(math.sin(ph)) * 0.055; ln += 0.08
        # fight pose overrides (punch / kick / block / dodge / hit / fall)
        if mv['armL'] is not None: aL = mv['armL']
        if mv['armR'] is not None: aR = mv['armR']
        ln += mv['lean'] + mv['hip']; p = p + mv['off']; bob += mv['hip']
        expr_use = mv['expr'] or st['expr']
        hip_base = (0.6 if pose == 'sit' else (0.58 if pose == 'crouch' else 0.8)) + bob
        if pose == 'crouch': ln += 0.35
        b, f = char(p, yaw, L['shirt'], L['pants'], L['skin'], L['hair'], L['style'], expr_use, aL, aR, walk=walk, sit=(pose == 'sit'), hip_h=hip_base, lean=ln, hyaw=hyaw, htilt=tilt + mv['roll'], s=sc, legR=mv['legR'], legL=mv['legL'], **wear(L))
        hp_kind = a.get('head_prop')
        if hp_kind:
            hc = f[0]['c']
            if hp_kind == 'flower':
                b.append(Box(hc + V(0, 0.42 * sc, 0), (0.06 * sc, 0.36 * sc, 0.06 * sc), (64, 178, 86)))
                for k_ in range(6):
                    ang = k_ * math.pi / 3
                    b.append(Box(hc + V(math.cos(ang) * 0.14 * sc, 0.62 * sc, math.sin(ang) * 0.14 * sc), (0.14 * sc, 0.08 * sc, 0.14 * sc), (255, 118, 168)))
                b.append(Box(hc + V(0, 0.64 * sc, 0), (0.14 * sc, 0.10 * sc, 0.14 * sc), (255, 224, 72), emit=0.2))
            elif hp_kind == 'halo':
                for k_ in range(8):
                    ang = k_ * math.pi / 4
                    b.append(Box(hc + V(math.cos(ang) * 0.24 * sc, 0.48 * sc, math.sin(ang) * 0.24 * sc), (0.11 * sc, 0.06 * sc, 0.11 * sc), (255, 232, 110), emit=0.7))
            elif hp_kind == 'crown':
                b.append(Box(hc + V(0, 0.38 * sc, 0), (0.36 * sc, 0.14 * sc, 0.36 * sc), (250, 206, 62), emit=0.15))
                for sx in (-0.14, 0, 0.14): b.append(Box(hc + V(sx * sc, 0.50 * sc, 0.14 * sc), (0.08 * sc, 0.12 * sc, 0.06 * sc), (255, 224, 90), emit=0.2))
        if mv['fall'] > 0.001 and mv['fall_dir'] is not None:             # knock-down: the whole body tips over away from the hit
            axis = np.cross(mv['fall_dir'], V(0, 1, 0))
            if np.linalg.norm(axis) > 1e-6:
                topple(b, f, p + V(0, 0.14, 0), axis, -mv['fall'])
                hc_new = f[0]['c']
                b = [o for o in b]; 
                if st['dust_t'] is not None and t >= st['dust_t']: pass
        if st['dust_t'] is not None and t >= st['dust_t']:                 # the body crumbles into drifting dust
            dt = t - st['dust_t']; hc0 = f[0]['c']; cloud = []
            if dt < 2.2:
                for n_, o in enumerate(b):
                    c0 = getattr(o, 'c', None)
                    if c0 is None or np.shape(c0) != (3,): continue
                    for k_ in range(4):
                        r = np.array([math.sin(n_ * 12.9 + k_ * 78.2), math.sin(n_ * 4.1 + k_ * 31.7), math.sin(n_ * 7.7 + k_ * 17.3)])
                        pos_ = np.asarray(c0, float) + r * 0.12 + np.array([r[2] * 0.55, 0.22 + abs(r[0]) * 0.4, r[1] * 0.4]) * dt - np.array([0, 0.2 * dt * dt, 0])
                        sz_ = max(0.0, 0.10 * (1 - dt / 2.2)) * (0.6 + 0.4 * abs(r[1]))
                        if sz_ > 0.01: cloud.append(Box(pos_, (sz_, sz_, sz_), (128 + int(30 * r[0]), 120, 138), shadow=False))
            return cloud, [], hc0 + V(0, 0.4 * dt, 0)
        return b, f, f[0]['c']

    # ---------- camera ----------
    def camera(s, i, t, heads, set_name):
        sh = s.shots[i]; cs = sh.get('camera', 'default'); cs = {'preset': cs} if isinstance(cs, str) else dict(cs)
        presets = S.CAMERAS[set_name]; name = cs.get('preset', 'default'); pr = presets.get(name) or list(presets.values())[0]
        k = soft((t - s.t0[i]) / max(0.5, s.t1[i] - s.t0[i])); pos = lerp(pr[0], pr[1], k); look = lerp(pr[2], pr[3], k); fov = pr[4]
        if cs.get('pull_to') and cs.get('pull_to') in presets:
            q = presets[cs['pull_to']]; kk = ease((t - s.at(i, cs.get('pull_at'), 0.5)) / 1.25); pos = lerp(pos, q[0], kk); look = lerp(look, q[2], kk); fov = fov + (q[4] - fov) * kk
        if cs.get('push_to') in heads:
            hc = heads[cs['push_to']]; kk = ease((t - s.at(i, cs.get('push_at'), 0.5)) / 0.4); pos = lerp(pos, hc + V(0.05, 0.12, 2.1), kk); look = lerp(look, hc - V(0, 0.18, 0), kk)
        if cs.get('shake'): e = 0.03 * (1 - cl((t - s.t0[i]) / 1.5)); pos = pos + V(math.sin(t * 61), math.sin(t * 53), 0) * e
        for bt in s.beats[i]:                                              # camera shake on every landed hit (big on the finisher)
            if bt.get('result') not in ('hit', 'finisher'): continue
            dt = t - bt['t']
            if 0 <= dt < 0.32:
                amp = (0.16 if bt['result'] == 'finisher' else 0.075) * (1 - dt / 0.32)
                pos = pos + V(math.sin(t * 97 + 1.0), math.sin(t * 83), 0.0) * amp; look = look + V(math.sin(t * 71), math.sin(t * 67 + 0.5), 0) * amp * 0.6
        return Cam(pos, look, fov)

    # ---------- one frame ----------
    def frame(s, t):
        i = s.shot_at(t); sh = s.shots[i]; set_name = sh.get('set', 'bedroom'); light = dict(LIGHT[sh.get('light', S.DEFAULT_LIGHT.get(set_name, 'night'))])
        opt = sh.get('set_options', {}); B = []; F = []; heads = {}
        actors = sh.get('actors', []); states = {a['who']: s.actor_state(i, a, t) for a in actors}
        if set_name == 'bedroom':
            awake = any(st['pose'] == 'sit_up' for st in states.values())
            B += S.bedroom(tuple(opt.get('wall', (150, 170, 220))), opt.get('lamp', True), tuple(opt.get('poster', (240, 120, 120))), tuple(opt.get('window', (70, 96, 180))),
                           tuple(opt.get('blanket', (110, 140, 210))), -0.6 if awake else -1.2)
        elif set_name == 'street':
            off_t = s.at(i, sh.get('lights_off_at')) if sh.get('lights_off_at') is not None else 1e9; n = len(S.HZ)
            B += S.street(lambda side, j: 1 - ease((t - (off_t + 0.08 * (n - 1 - j))) / 0.08) if side < 0 else 1.0)
        elif set_name == 'apartment':
            used = {a.get('slot') for a in actors}; B += S.apartment(tuple(opt.get('lit_room', (0, 1))))
            if opt.get('neighbours', True):                               # everyone else in the building, asleep until the dream reaches them
                src = next((a for a in actors if a.get('dreamer')), actors[0] if actors else None); src_pos = S.SLOTS['apartment'][src['slot']][0] if src else V(0, 5, 0)
                wv = s.at(i, sh.get('waves_at')) if sh.get('waves_at') is not None else 1e9
                for ci in range(2):
                    for fi in range(3):
                        sl = f'room_{ci}_{fi}'
                        if sl in used: continue
                        shirt, hair, style = S.NEIGHBOURS[ci * 3 + fi]; hp = S.apt_head(ci, fi); wake = wv + np.linalg.norm(hp - src_pos) / 5.2
                        if t < wake:
                            B += head_boxes(hp, rot_z(0.15), SKIN, hair, style, 0.95) + S.apt_blanket(ci, fi); F += [face_rec(hp, rot_z(0.15), 'sleep', 0.95)]
                        else:
                            j = backe((t - wake) / 0.25, 1.6); o = S.room_off(ci, fi)
                            b, f = char(o + V(-0.95, 0, -1.6), 0.0, shirt, (50, 56, 80), SKIN, hair, style, 'shock', (0.4 * j, 0.5 * j), (0.4 * j, 0.5 * j), hip_h=0.82 + 0.06 * j, legs=False, s=0.95)
                            B += b + S.apt_blanket(ci, fi, True); F += f; heads[f'_n{ci}{fi}'] = (f[0]['c'], wake)
            for a in actors:
                ci, fi = [int(v) for v in a['slot'].split('_')[1:]]; B += S.apt_blanket(ci, fi, states[a['who']]['pose'] == 'sit_up')
        elif set_name == 'busstop': B += S.busstop()
        elif set_name == 'school': B += S.school()
        elif set_name == 'custom': B += S.custom_set(opt)
        elif set_name in ('city', 'rooftop', 'market'): B += S.BUILD[set_name]()
        for a in actors:
            b, f, hc = s.build_actor(i, a, t, set_name); B += b; F += f; heads[a['who']] = hc
        cam = s.camera(i, t, {k: (v[0] if isinstance(v, tuple) else v) for k, v in heads.items()}, set_name)
        lt_name = sh.get('light', S.DEFAULT_LIGHT.get(set_name, 'night'))
        if lt_name == 'void': sky = s.sky.void(t)
        elif lt_name in ('dawn', 'morning'): sky = s.sky.dawn(t)
        elif lt_name == 'sunset': sky = s.sky.sunset(t)
        elif lt_name in ('day', 'warm'): sky = s.sky.day(t)
        else: sky = s.sky.night(t)
        dl = []; img = render(B, cam, s.W, s.H, sky_img=sky, depth_out=dl, ss=s.ss, **light).convert('RGBA'); depth = dl[0]
        night = lt_name in ('night', 'nightmare', 'dawn'); faces(img, cam, depth, F, 0.92 if night else 1.0)
        if set_name == 'busstop': decal(img, cam, depth, S.SIGN_AT, np.eye(3), 0.72, 0.5, 0.035, fx.board(sh.get('sign', ['NO SLEEPING', 'NEAR STRANGERS']), sh.get('sign_icon', 'zzz') == 'zzz'), 0.95)
        if set_name == 'school': decal(img, cam, depth, S.SCHOOL_SIGN_AT, np.eye(3), 1.6, 0.42, 0.035, fx.board(sh.get('sign', ['SCHOOL']), False, 640, 170))
        if s.beats[i]: s.fight_overlays(img, cam, i, t)
        if sh.get('weather') in ('rain', 'storm'): fx.rain(img, 0.37 if sh.get('freeze') else t, s.k, 1.35 if sh.get('weather') == 'storm' else 0.95)   # frozen time: the rain hangs in the air
        s.overlays(img, cam, i, t, sh, heads, set_name)
        img = fx.bloom_vig(img, 0.08 if lt_name == 'void' else (0.18 if not night else 0.28), vig_k=0.0 if lt_name == 'void' else (0.10 if not night else 0.26))
        if sh.get('whip') and t - s.t0[i] < 0.16:
            k_w = 1 - cl((t - s.t0[i]) / 0.16)
            arr_w = np.asarray(img.convert('RGBA'), np.float32); acc = arr_w.copy()
            for dx in (-18, -9, 9, 18): acc += np.roll(arr_w, int(dx * k_w * s.k), axis=1)
            img = Image.fromarray(np.clip(acc / 5.0, 0, 255).astype(np.uint8))
        fx.captions(img, t, s.caps, s.hot, s.k, end=s.speech[-1][1] + 0.3)
        a = np.asarray(img.convert('RGB'), np.float32)
        if sh.get('flash') and s.t0[i] <= t < s.t0[i] + 0.08: a = a * 0.4 + 255 * 0.6 * np.array({'red': (1.0, 0.3, 0.3), 'white': (1, 1, 1)}.get(sh['flash'], (1, 1, 1)))
        fade = 1 - cl((t - (s.END - 0.3)) / 0.3); a = a * fade + np.random.default_rng(int(t * 1000)).normal(0, 1.5, (s.H, s.W, 1))
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def fight_overlays(s, img, cam, i, t):
        """Impact bursts, flash rings and speed lines for the fight beats of shot i."""
        P = lambda X: cam.proj(np.asarray(X, float), s.W, s.H)[0]
        for bt in s.beats[i]:
            dt = t - bt['t']; res = bt.get('result'); mv = bt['move']
            a, b = s._base_pos(i, bt['who']), s._base_pos(i, bt.get('target'))
            if a is None or b is None: continue
            if res in ('hit', 'finisher'):
                fin = res == 'finisher'; dur = 0.44 if fin else 0.27
                if 0 <= dt < dur:
                    mid = (a + b) / 2 + V(0, 1.24 + 0.06 * math.sin(dt * 35), 0.35); x, y = P(mid); p = dt / dur
                    if fin:
                        fx.ring(img, x, y, s.pxr(cam, mid, 1.0 + 2.8 * ease(p)), (1 - p) * 0.95, col=(255, 232, 150), wdt=max(4, 20 * s.k))
                    fx.impact(img, x, y, p, s.k * (1.55 if fin else 1.0), col=(255, 236, 140) if not fin else (255, 205, 80))
            if mv in ('punch', 'kick') and 0.06 <= dt < (0.56 if res == 'finisher' else 0.30):
                mid = (a + b) / 2 + V(0, 1.15, 0); x, y = P(mid)
                q = (dt - 0.06) / (0.50 if res == 'finisher' else 0.24)
                fx.speed_lines(img, x, y, (1 - q) * (0.95 if res == 'finisher' else 0.72), s.k, seed=int(bt['t'] * 100))

    def pxr(s, cam, P, r):
        a, _ = cam.proj(np.asarray(P, float), s.W, s.H); b, _ = cam.proj(np.asarray(P, float) + V(r, 0, 0), s.W, s.H); return float(abs(b[0] - a[0]))
    def overlays(s, img, cam, i, t, sh, heads, set_name):
        P = lambda X: cam.proj(np.asarray(X, float), s.W, s.H)[0]
        if set_name == 'street' and sh.get('roof_bubbles'):              # dreams floating over the rooftops
            t0 = s.at(i, sh.get('roof_bubbles_at'), 0.6); tr = s.at(i, sh.get('rings_at')) if sh.get('rings_at') is not None else 1e9
            for n, kind in enumerate(sh['roof_bubbles'][:6]):
                p = backe((t - t0 - 0.12 * n) / 0.32, 1.9)
                if p <= 0.01: continue
                X = V(-10.6, 8.2 + 0.25 * math.sin(t * 2 + n), S.HZ[1 + n]); (bx, by) = P(X); R = s.pxr(cam, X, 2.0) * p
                for w in range(2):
                    q = t - tr - 0.18 * w - 0.05 * n
                    if q > 0: fx.ring(img, bx, by, R * (1.05 + 1.3 * q), max(0, 1 - q / 0.75) * 0.9, wdt=R * 0.09)
                fx.cloud(img, bx, by, R); fx.icon(img, kind, bx, by, R * 0.62, t)
        bub = sh.get('bubble')
        if bub and bub.get('actor') in heads:
            hc = heads[bub['actor']]; hc = hc[0] if isinstance(hc, tuple) else hc; apt = set_name == 'apartment'
            stand = next((a.get('pose', 'stand') not in ('tucked', 'sit_up') for a in sh.get('actors', []) if a['who'] == bub['actor']), False)
            off = V(1.5, 1.25, 0.7) if apt else (V(0.55, 0.95, 0.3) if stand else V(0.85, 0.9, 0.6)); X = hc + off; R0 = 0.95 if apt else 0.5
            ta = s.at(i, bub.get('at'), 0.15); style = bub.get('style', 'dream')
            p = ease((t - ta) / 0.7) if bub.get('grow') == 'slow' else backe((t - ta) / 0.3, 1.8)
            if p > 0.01:
                (bx, by) = P(X); R = s.pxr(cam, X, R0) * (p if style != 'empty' else 1) * (1 + 0.04 * math.sin(t * 6)); (hx, hy) = P(hc + V(0.2, 0.3, 0.3))
                tr = s.at(i, bub.get('rings_at')) if bub.get('rings_at') is not None else (s.at(i, sh.get('waves_at')) if sh.get('waves_at') is not None else 1e9)
                if style == 'nightmare': tr = ta
                for w in range(8 if (apt or style == 'nightmare') else 3):
                    q = t - tr - (0.3 if apt else 0.2) * w
                    if q > 0:
                        rr = s.pxr(cam, X, 5.2 * q + 1.0) if apt else R * (1.05 + 1.6 * q)
                        fx.ring(img, bx, by, rr, max(0, 1 - q / (1.7 if apt else 0.8)) * 0.85, col=(255, 70, 80) if style == 'nightmare' else (205, 190, 255), wdt=max(4, R * 0.08))
                if style == 'empty':
                    fx.cloud(img, bx, by, R, dashed=True, alpha=p); fx.icon(img, 'dots', bx, by, R * 0.5, t, p)
                else:
                    if style == 'nightmare': fx.trail(img, (hx, hy), (bx, by), R, col=(60, 20, 30)); fx.cloud(img, bx, by, R, fill=(40, 14, 24), glow=(255, 40, 60))
                    else: fx.trail(img, (hx, hy), (bx, by), R); fx.cloud(img, bx, by, R)
                    icons = bub.get('icons', ['star']) if style != 'nightmare' else ['nightmare']
                    for n, kind in enumerate(icons[:3]):
                        if n == 0: fx.icon(img, kind, bx, by + R * 0.04, R * 0.55 * (0.3 + 0.7 * ease((t - ta) / 1.0) if bub.get('grow') == 'slow' else 1), t)
                        else: fx.icon(img, kind, bx + R * (0.42 if n == 1 else -0.45), by - R * 0.32, R * 0.22, t)
                if bub.get('text') and t > s.at(i, bub.get('text_at'), 0.6):
                    q = backe((t - s.at(i, bub.get('text_at'), 0.6)) / 0.25, 2.0); f = fx.font(max(8, R * 0.42 * q))
                    ImageDraw.Draw(img).text((min(s.W * 0.7, max(s.W * 0.3, bx)), by - R * 1.3), bub['text'], font=f, fill=(255, 255, 255), anchor='mm', stroke_width=max(2, int(7 * s.k)), stroke_fill=(60, 40, 120))
        for m in sh.get('marks', []):                                     # '!' / '?' / '!?' over someone's head
            if m.get('actor') in heads:
                hc = heads[m['actor']]; hc = hc[0] if isinstance(hc, tuple) else hc; q = backe((t - s.at(i, m.get('at'))) / 0.25, 2.2)
                if q > 0.01:
                    sz = min(s.pxr(cam, hc, 0.6), 150 * s.k) * q; (x, y) = P(hc + V(0.1, 0.75, 0.3)); fx.bang(img, x, max(sz * 0.7, y), sz, m.get('text', '!'))   # capped, kept on screen
        for key, v in heads.items():                                       # neighbours woken by the dream get a '!'
            if key.startswith('_n'):
                hc, wake = v; q = backe((t - wake - 0.05) / 0.25, 2.2)
                if q > 0.01: (x, y) = P(hc + V(0.0, 0.85, 0.3)); fx.bang(img, x, y, s.pxr(cam, hc, 0.7) * q)
        tg = sh.get('tag')
        if tg and tg.get('actor') in heads:
            hc = heads[tg['actor']]; hc = hc[0] if isinstance(hc, tuple) else hc; (x, y) = P(hc + V(0.0, 0.62, 0.3))
            x = min(s.W * 0.80, max(s.W * 0.20, x)); y = max(s.H * 0.08, y)
            fx.tag(img, x, y, tg.get('text', '').upper(), backe((t - s.at(i, tg.get('at'))) / 0.3, 2.0), s.k)
        pl = sh.get('pill')
        if pl and pl.get('actor') in heads:
            hc = heads[pl['actor']]; hc = hc[0] if isinstance(hc, tuple) else hc; (x, y) = P(hc + V(0.0, 0.68, 0.3))
            x = min(s.W * 0.78, max(s.W * 0.22, x)); y = max(s.H * 0.10, y)
            fx.pill(img, x, y, pl.get('label', ''), pl.get('value', ''), backe((t - s.at(i, pl.get('at'))) / 0.25, 1.8), s.k, tuple(pl.get('accent', (255, 92, 92))))

    def events(s):
        """Sound cues for the audio track."""
        ev = []
        for i, sh in enumerate(s.shots):
            ev.append(('cut', s.t0[i]))
            if sh.get('bubble'): ev.append(('pop', s.at(i, sh['bubble'].get('at'), 0.15)))
            if sh.get('bubble', {}).get('rings_at') is not None: ev.append(('whoomp', s.at(i, sh['bubble']['rings_at'])))
            if sh.get('roof_bubbles'): ev += [('pop', s.at(i, sh.get('roof_bubbles_at'), 0.6) + 0.12 * n) for n in range(len(sh['roof_bubbles'][:6]))]
            if sh.get('rings_at') is not None: ev.append(('whoomp', s.at(i, sh['rings_at'])))
            if sh.get('waves_at') is not None: ev += [('whoomp', s.at(i, sh['waves_at']) + 0.3 * j) for j in range(6)] + [('boing', s.at(i, sh['waves_at']) + 0.6 + 0.12 * j) for j in range(5)]
            if sh.get('lights_off_at') is not None: ev += [('click', s.at(i, sh['lights_off_at']) + 0.08 * j) for j in range(8)]
            for m in sh.get('marks', []): ev.append(('boing', s.at(i, m.get('at'))))
            if sh.get('tag'): ev.append(('pop', s.at(i, sh['tag'].get('at'))))
            if sh.get('set') == 'school': ev.append(('bell', s.t0[i] + 0.02))
            if sh.get('set') in ('city', 'market') and sh.get('crowd', True): ev.append(('crowd', s.t0[i]))
            if sh.get('weather') in ('rain', 'storm'): ev += [('rain', s.t0[i] + 1.4 * j) for j in range(3)]
            for e in sh.get('sfx', []): ev.append((e[0], s.at(i, e[1])))       # extra sound cues: ["crack", 0.4], ["poof", "dust"]
            for a in sh.get('actors', []):
                if a.get('pose') == 'walk':
                    tt = s.t0[i] + 0.1
                    while tt < s.t1[i] - 0.1: ev.append(('step', tt)); tt += 0.31
            if sh.get('flash') or (sh.get('bubble', {}).get('style') == 'nightmare'): ev.append(('sting', s.t0[i]))
            if sh.get('bubble', {}).get('style') == 'empty': ev.append(('hush', s.t0[i]))
            for a in sh.get('actors', []):
                for e in a.get('events', []):
                    if e.get('pose') == 'sit_up' or e.get('expr') in ('shock', 'scream'): ev.append(('boing', s.at(i, e.get('at'))))
            for bt in s.beats[i]:                                          # fight sounds: whoosh, hit, block, knock-down
                mv = bt['move']; res = bt.get('result')
                if mv in ('punch', 'kick'): ev.append(('whoosh', bt['t'] - 0.06))
                if mv == 'dodge': ev.append(('whoosh', bt['t'] + 0.02))
                if res == 'block': ev.append(('block', bt['t'] + 0.10))
                elif res == 'hit': ev.append(('punch' if mv == 'punch' else 'kick', bt['t'] + 0.11))
                elif res == 'finisher': ev += [('smash', bt['t'] + 0.12), ('fall', bt['t'] + 0.46)]
                if mv == 'fall' and not bt.get('target'): ev.append(('fall', bt['t'] + 0.36))
        return ev
