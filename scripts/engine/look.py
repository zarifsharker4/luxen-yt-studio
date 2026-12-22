"""Shared look: easing, fonts (works without any special fonts installed), night/day skies, light presets."""
import math, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def soft(x): x = cl(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def backe(x, c=1.7): x = cl(x); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def spring(dt, freq=16.0, damp=7.0): return math.exp(-damp * dt) * math.sin(freq * dt) if dt > 0 else 0.0
def lerp(a, b, k): return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k
def V(*a): return np.array(a, float)

# ---------- fonts: rounded heavy if available, else any bold sans, else Pillow's built-in ----------
_BOLD = ['/System/Library/Fonts/SFNSRounded.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
         '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf']
_BOLD += sorted(glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True))[:5]
try:                                                                    # matplotlib ships DejaVu Sans Bold (free licence)
    import importlib.util as _iu; _sp = _iu.find_spec('matplotlib')
    if _sp and _sp.submodule_search_locations: _BOLD.append(os.path.join(list(_sp.submodule_search_locations)[0], 'mpl-data', 'fonts', 'ttf', 'DejaVuSans-Bold.ttf'))
except Exception: pass
_FC = {}
def font(sz):
    sz = max(6, int(sz))
    if sz in _FC: return _FC[sz]
    f = None
    for p in _BOLD:
        if os.path.exists(p):
            try:
                f = ImageFont.truetype(p, sz)
                if p.endswith('SFNSRounded.ttf'): f.set_variation_by_name('Heavy')
                break
            except Exception: f = None
    if f is None:
        try: f = ImageFont.load_default(size=sz)
        except TypeError: f = ImageFont.load_default()
    _FC[sz] = f; return f

# ---------- skies ----------
class Sky:
    def __init__(s, W, H):
        s.W, s.H = W, H; r = np.random.default_rng(4); g = np.linspace(0, 1, H)[:, None, None]
        s.stars = [(r.uniform(0, W), r.uniform(0, H * 0.62), r.uniform(0.8, 2.2) * W / 1080, r.uniform(0, 6.3), r.uniform(1.5, 4)) for _ in range(170)]
        s.night0 = Image.fromarray(np.clip(np.array([7, 10, 36]) * (1 - g) + np.array([44, 56, 120]) * g, 0, 255).astype(np.uint8).repeat(W, 1))
        s.dawn0 = Image.fromarray(np.clip(np.array([22, 28, 72]) * (1 - g) + np.array([185, 118, 128]) * np.clip((g - 0.35) / 0.65, 0, 1) + np.array([72, 62, 115]) * (1 - np.clip((g - 0.35) / 0.65, 0, 1)) * g, 0, 255).astype(np.uint8).repeat(W, 1))
        s.sunset0 = Image.fromarray(np.clip(np.array([58, 42, 108]) * (1 - g) + np.array([248, 142, 86]) * g, 0, 255).astype(np.uint8).repeat(W, 1))
        s.day0 = Image.fromarray(np.clip(np.array([92, 160, 235]) * (1 - g) + np.array([200, 228, 252]) * g, 0, 255).astype(np.uint8).repeat(W, 1))
        k = W / 1080; m = Image.new('RGBA', (int(520 * k), int(520 * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
        d.ellipse([60 * k, 60 * k, 460 * k, 460 * k], fill=(200, 210, 255, 60)); m = m.filter(ImageFilter.GaussianBlur(50 * k)); d = ImageDraw.Draw(m)
        d.ellipse([190 * k, 190 * k, 330 * k, 330 * k], fill=(250, 246, 222, 255))
        for (x, y, rr) in [(232, 230, 16), (290, 268, 11), (250, 292, 9)]: d.ellipse([(x - rr) * k, (y - rr) * k, (x + rr) * k, (y + rr) * k], fill=(228, 224, 200, 255))
        s.moon = m
    def night(s, t):
        im = s.night0.copy().convert('RGBA'); d = ImageDraw.Draw(im)
        for (x, y, r, ph, f) in s.stars:
            a = int(255 * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * f + ph))) * (1 - y / (s.H * 0.7))); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240, max(0, a)))
        im.alpha_composite(s.moon, (int(s.W * 0.76 - s.moon.width / 2), int(s.H * 0.11 - s.moon.height / 2))); return im.convert('RGB')
    def day(s, t):
        im = s.day0.copy().convert('RGBA'); g = Image.new('RGBA', (s.W, s.H), (0, 0, 0, 0)); d = ImageDraw.Draw(g); k = s.W / 1080
        for i, (x, y, sc) in enumerate([(200, 260, 1.0), (760, 170, 1.3), (520, 420, 0.8), (980, 380, 0.9)]):
            x = ((x + t * 14 * (1 + 0.3 * i)) % (1080 + 400) - 200) * k; y *= k; sc *= k
            for dx, dy, r in [(0, 0, 70), (-80, 20, 52), (85, 18, 56), (40, -36, 50), (-36, -26, 44)]: d.ellipse([x + (dx - r) * sc, y + (dy - r) * sc, x + (dx + r) * sc, y + (dy + r) * sc], fill=(255, 255, 255, 235))
        im.alpha_composite(g); return im.convert('RGB')
    def dawn(s, t):
        im = s.dawn0.copy().convert('RGBA'); d = ImageDraw.Draw(im)
        for (x, y, r, ph, f) in s.stars[:75]:
            if y < s.H * 0.42:
                a = int(170 * (0.4 + 0.6 * (0.5 + 0.5 * math.sin(t * f + ph))) * (1 - y / (s.H * 0.45)))
                d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 245, 230, max(0, a)))
        return im.convert('RGB')
    def sunset(s, t):
        im = s.sunset0.copy().convert('RGBA'); g = Image.new('RGBA', (s.W, s.H), (0, 0, 0, 0)); d = ImageDraw.Draw(g); k = s.W / 1080
        for i, (x, y, sc) in enumerate([(220, 260, 1.0), (780, 190, 1.2)]):
            x = ((x + t * 10 * (1 + 0.25 * i)) % (1080 + 400) - 200) * k; y *= k; sc *= k
            for dx, dy, r in [(0, 0, 68), (-78, 18, 50), (80, 16, 54)]: d.ellipse([x + (dx - r) * sc, y + (dy - r) * sc, x + (dx + r) * sc, y + (dy + r) * sc], fill=(255, 210, 175, 190))
        im.alpha_composite(g); return im.convert('RGB')
    def void(s, t=0.0):
        g = np.linspace(0, 1, s.H)[:, None, None]
        arr = np.clip(np.array([250, 251, 254]) * (1 - g) + np.array([236, 238, 244]) * g, 0, 255).astype(np.uint8)
        return Image.fromarray(arr.repeat(s.W, 1))

LIGHT = {
    'night':     dict(sun=(-0.45, 0.75, 0.5), tint=(0.64, 0.72, 1.0), amb=0.62, fog=(30, 40, 86), fog_d=(40, 120), ground=(54, 92, 68), shadow_k=0.32, wrap=0.3),
    'dawn':      dict(sun=(0.65, 0.35, 0.45), tint=(0.86, 0.84, 0.98), amb=0.62, fog=(118, 96, 138), fog_d=(42, 115), ground=(78, 116, 84), shadow_k=0.34, wrap=0.28),
    'sunset':    dict(sun=(0.75, 0.32, 0.45), tint=(1.08, 0.90, 0.80), amb=0.62, fog=(226, 152, 118), fog_d=(42, 115), ground=(118, 152, 86), shadow_k=0.38, wrap=0.22),
    'day':       dict(sun=(0.50, 0.82, 0.45), tint=(1.04, 1.02, 0.98), amb=0.66, fog=(210, 232, 252), fog_d=(50, 130), ground=(118, 184, 98), shadow_k=0.34, wrap=0.25),
    'warm':      dict(sun=(0.35, 0.85, 0.55), tint=(1.06, 0.98, 0.88), amb=0.68, fog=(238, 222, 202), fog_d=(50, 130), ground=(195, 160, 125), shadow_k=0.30, wrap=0.32),
    'void':      dict(sun=(0.35, 0.90, 0.55), tint=(1.0, 1.0, 1.0), amb=0.72, fog=(244, 246, 250), fog_d=(25, 65), ground=(244, 246, 250), shadow_k=0.22, wrap=0.35),
    'morning':   dict(sun=(0.68, 0.42, 0.45), tint=(0.94, 0.90, 0.96), amb=0.64, fog=(146, 124, 156), fog_d=(42, 115), ground=(88, 136, 88), shadow_k=0.34, wrap=0.26),
    'nightmare': dict(sun=(-0.45, 0.75, 0.5), tint=(0.85, 0.42, 0.5), amb=0.55, fog=(60, 20, 30), fog_d=(40, 120), ground=(60, 40, 50), shadow_k=0.32, wrap=0.3),
}
