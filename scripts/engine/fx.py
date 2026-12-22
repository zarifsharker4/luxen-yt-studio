"""2D overlays drawn on top of the render: dream bubbles (normal / empty / nightmare), icons, sound rings, '!' marks,
name tags, sign boards, fight effects (impact burst, speed lines), word-by-word captions, bloom + vignette."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .look import font, backe, lerp, ease, cl
from .people import comp

CLOUD_PTS = [(0, 0, 1.0), (-0.72, 0.16, 0.64), (0.72, 0.16, 0.64), (-0.38, -0.5, 0.62), (0.42, -0.46, 0.6), (0.0, 0.5, 0.62), (-0.85, -0.2, 0.45), (0.88, -0.18, 0.45)]
def cloud(lay, cx, cy, R, fill=(236, 234, 246), glow=(190, 170, 255), alpha=1.0, dashed=False):
    R = float(R)
    if R < 3: return
    pad = int(R * 1.9) + 4; g = Image.new('RGBA', (2 * pad, 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    if not dashed:
        for x, y, r in CLOUD_PTS: d.ellipse([pad + (x - r) * R, pad + (y - r) * R, pad + (x + r) * R, pad + (y + r) * R], fill=glow + (int(95 * alpha),))
        g = g.filter(ImageFilter.GaussianBlur(max(1.0, R * 0.18))); d = ImageDraw.Draw(g)
        for x, y, r in CLOUD_PTS: d.ellipse([pad + (x - r * 0.93) * R, pad + (y - r * 0.93) * R, pad + (x + r * 0.93) * R, pad + (y + r * 0.93) * R], fill=fill + (int(245 * alpha),))
    else:
        m = Image.new('L', g.size, 0); md = ImageDraw.Draw(m)
        for x, y, r in CLOUD_PTS: md.ellipse([pad + (x - r * 0.93) * R, pad + (y - r * 0.93) * R, pad + (x + r * 0.93) * R, pad + (y + r * 0.93) * R], fill=255)
        edge = np.asarray(m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5)), np.float32)
        yy, xx = np.mgrid[0:g.height, 0:g.width]; dash = (np.sin(np.arctan2(yy - pad, xx - pad) * 26) > 0).astype(np.float32)
        g = Image.merge('RGBA', [Image.new('L', g.size, 220), Image.new('L', g.size, 224), Image.new('L', g.size, 240), Image.fromarray(np.clip(edge * dash * alpha, 0, 255).astype(np.uint8))])
    comp(lay, g, int(cx - pad), int(cy - pad))
def trail(lay, a, b, R, col=(245, 242, 255)):
    d = ImageDraw.Draw(lay)
    for j in range(2):
        q = lerp(a, b, 0.3 + 0.28 * j); rr = R * (0.1 + 0.07 * j); d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=col + (235,))
ICONS = ['star', 'cake', 'rocket', 'flower', 'rainbow', 'sun', 'clover', 'heart', 'note', 'moon', 'nightmare', 'coin', 'dots']
def icon(lay, kind, cx, cy, s, t, alpha=1.0):
    s = float(s)
    if s < 2: return
    S = int(s * 2.6) + 2; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = S / 2; A = int(255 * alpha); w = max(2, int(s * 0.1))
    if kind == 'star':
        d.polygon([(m + math.cos(-math.pi / 2 + k * math.pi / 5) * (s if k % 2 == 0 else s * 0.45), m + math.sin(-math.pi / 2 + k * math.pi / 5) * (s if k % 2 == 0 else s * 0.45)) for k in range(10)], fill=(255, 205, 60, A))
    elif kind == 'cake':
        d.rounded_rectangle([m - s * .8, m - s * .1, m + s * .8, m + s * .7], max(1, int(s * .1)), fill=(255, 236, 214, A)); d.rounded_rectangle([m - s * .8, m - s * .3, m + s * .8, m + s * .05], max(1, int(s * .12)), fill=(250, 140, 180, A))
        d.rectangle([m - s * .06, m - s * .75, m + s * .06, m - s * .3], fill=(120, 200, 250, A)); d.ellipse([m - s * .1, m - s * .95, m + s * .1, m - s * .72], fill=(255, 190, 60, A))
    elif kind == 'rocket':
        d.rounded_rectangle([m - s * .26, m - s * .55, m + s * .26, m + s * .55], max(1, int(s * .26)), fill=(240, 240, 248, A)); d.polygon([(m - s * .26, m - s * .4), (m + s * .26, m - s * .4), (m, m - s * .95)], fill=(230, 60, 70, A))
        d.ellipse([m - s * .13, m - s * .25, m + s * .13, m + s * .01], fill=(90, 170, 240, A))
        d.polygon([(m - s * .26, m + s * .2), (m - s * .5, m + s * .62), (m - s * .26, m + s * .55)], fill=(230, 60, 70, A)); d.polygon([(m + s * .26, m + s * .2), (m + s * .5, m + s * .62), (m + s * .26, m + s * .55)], fill=(230, 60, 70, A))
        fl = 0.75 + 0.25 * math.sin(t * 40); d.polygon([(m - s * .17, m + s * .55), (m + s * .17, m + s * .55), (m, m + s * (0.55 + 0.6 * fl))], fill=(255, 170, 50, A)); im = im.rotate(-35, Image.BICUBIC)
    elif kind == 'flower':
        for k in range(6):
            a = k * math.pi / 3 + t * 0.6; px, py = m + math.cos(a) * s * .45, m + math.sin(a) * s * .45; d.ellipse([px - s * .32, py - s * .32, px + s * .32, py + s * .32], fill=(255, 150, 190, A))
        d.ellipse([m - s * .28, m - s * .28, m + s * .28, m + s * .28], fill=(255, 210, 80, A))
    elif kind == 'rainbow':
        for k, c in enumerate([(240, 80, 80), (250, 160, 60), (250, 220, 70), (90, 200, 110), (80, 150, 240), (150, 110, 230)]):
            r = s * (1.0 - 0.13 * k); d.arc([m - r, m - r * 0.8, m + r, m + r * 1.2], 180, 360, fill=c + (A,), width=max(2, int(s * 0.14)))
    elif kind == 'sun':
        for k in range(10): a = k * math.pi / 5 + t; d.line([m + math.cos(a) * s * .55, m + math.sin(a) * s * .55, m + math.cos(a) * s * .85, m + math.sin(a) * s * .85], fill=(255, 190, 50, A), width=w)
        d.ellipse([m - s * .45, m - s * .45, m + s * .45, m + s * .45], fill=(255, 210, 70, A))
    elif kind == 'clover':
        for a in (0, math.pi / 2, math.pi, 1.5 * math.pi): px, py = m + math.cos(a) * s * .3, m + math.sin(a) * s * .3; d.ellipse([px - s * .3, py - s * .3, px + s * .3, py + s * .3], fill=(70, 190, 100, A))
        d.line([m, m, m + s * .3, m + s * .85], fill=(60, 150, 80, A), width=w)
    elif kind == 'heart':
        r = s * 0.42; d.ellipse([m - 2 * r, m - r * 1.4, m, m + r * 0.6], fill=(240, 70, 110, A)); d.ellipse([m, m - r * 1.4, m + 2 * r, m + r * 0.6], fill=(240, 70, 110, A))
        d.polygon([(m - 1.95 * r, m - 0.1 * r), (m + 1.95 * r, m - 0.1 * r), (m, m + 1.9 * r)], fill=(240, 70, 110, A))
    elif kind == 'note':
        d.ellipse([m - s * .7, m + s * .2, m - s * .1, m + s * .7], fill=(130, 110, 240, A)); d.rectangle([m - s * .2, m - s * .8, m - s * .08, m + s * .45], fill=(130, 110, 240, A))
        d.polygon([(m - s * .2, m - s * .8), (m + s * .55, m - s * .5), (m + s * .55, m - s * .2), (m - s * .2, m - s * .5)], fill=(130, 110, 240, A))
    elif kind == 'moon': d.ellipse([m - s * .6, m - s * .6, m + s * .6, m + s * .6], fill=(255, 230, 140, A)); d.ellipse([m - s * .3, m - s * .75, m + s * .8, m + s * .45], fill=(0, 0, 0, 0))
    elif kind == 'coin': d.ellipse([m - s * .6, m - s * .6, m + s * .6, m + s * .6], fill=(250, 200, 60, A), outline=(200, 140, 30, A), width=w); d.text((m, m), "$", font=font(s * 0.8), fill=(200, 140, 30, A), anchor='mm')
    elif kind == 'nightmare':
        rng = np.random.default_rng(int(t * 20)); d.line([(m + rng.normal(0, s * .45), m + rng.normal(0, s * .35)) for _ in range(14)], fill=(20, 10, 16, A), width=w, joint='curve')
        for sx in (-1, 1): d.ellipse([m + sx * s * .32 - s * .14, m - s * .2, m + sx * s * .32 + s * .14, m + s * .02], fill=(255, 60, 50, A))
    elif kind == 'dots': d.text((m, m), "...", font=font(s), fill=(220, 224, 240, A), anchor='mm')
    comp(lay, im, int(cx - m), int(cy - m))
def ring(lay, cx, cy, r, a, col=(205, 190, 255), wdt=10):
    r = float(r)
    if a <= 0.01 or r < 4: return
    g = Image.new('RGBA', (int(2 * r + 80), int(2 * r + 80)), (0, 0, 0, 0)); d = ImageDraw.Draw(g); o = 40
    d.ellipse([o, o, o + 2 * r, o + 2 * r], outline=col + (int(255 * a),), width=max(2, int(wdt))); g = g.filter(ImageFilter.GaussianBlur(2.5))
    d = ImageDraw.Draw(g); d.ellipse([o, o, o + 2 * r, o + 2 * r], outline=(255, 255, 255, int(200 * a)), width=max(2, int(wdt * 0.35)))
    comp(lay, g, int(cx - r - o), int(cy - r - o))
def bang(lay, x, y, sz, txt="!", col=(255, 220, 60)):
    if sz < 6: return
    ImageDraw.Draw(lay).text((x, y), txt, font=font(sz), fill=col, anchor='mm', stroke_width=max(2, int(sz) // 9), stroke_fill=(30, 20, 40))
def tag(lay, x, y, txt, p, k=1.0):
    if p <= 0.01: return
    f = font(64 * k); tw = ImageDraw.Draw(lay).textlength(txt, font=f); w_, h_ = int(tw + 60 * k), int(96 * k)
    g = Image.new('RGBA', (w_, h_ + int(30 * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.rounded_rectangle([0, 0, w_ - 1, h_], int(30 * k), fill=(255, 214, 64, 255), outline=(30, 20, 40, 255), width=max(2, int(6 * k)))
    d.polygon([(w_ / 2 - 20 * k, h_ - 3), (w_ / 2 + 20 * k, h_ - 3), (w_ / 2, h_ + 26 * k)], fill=(30, 20, 40, 255)); d.text((w_ / 2, h_ / 2 + 2), txt, font=f, fill=(30, 20, 40, 255), anchor='mm')
    s_ = 0.6 + 0.4 * p; g = g.resize((max(1, int(g.width * s_)), max(1, int(g.height * s_))), Image.BICUBIC); comp(lay, g, int(x - g.width / 2), int(y - g.height))
def board(lines, icon_zzz=False, w=520, h=360):
    im = Image.new('RGBA', (w, h), (255, 255, 255, 255)); d = ImageDraw.Draw(im); d.rectangle([0, 0, w - 1, h - 1], outline=(200, 40, 40, 255), width=22)
    y0 = h / 2 - (len(lines) - 1) * 31
    if icon_zzz:
        cx, cy, r = w / 2, 120, 78; d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(210, 40, 40, 255), width=18)
        d.text((cx, cy + 4), "Zzz", font=font(64), fill=(30, 30, 40, 255), anchor='mm'); d.line([cx - r * 0.7, cy + r * 0.7, cx + r * 0.7, cy - r * 0.7], fill=(210, 40, 40, 255), width=18); y0 = 235
    for k, ln in enumerate(lines):
        f = font(50)
        while d.textlength(ln, font=f) > w - 60 and f.size > 20: f = font(f.size - 4)
        d.text((w / 2, y0 + k * 62), ln, font=f, fill=(30, 30, 40, 255), anchor='mm')
    return im

# ---------- fight effects ----------
def impact(lay, x, y, p, k=1.0, col=(255, 236, 150), ring_col=(255, 255, 255)):
    """Comic impact burst: hot core + spiky star + expanding ring. p = 0..1 (life), k = scale."""
    if p <= 0 or p >= 1: return
    R = (70 + 150 * ease(p)) * k; a = (1 - p) ** 1.4
    S = int(R * 3.4) + 10; g = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(g); m = S / 2
    rr = R * (0.30 + 0.95 * p)
    if rr > 2: d.ellipse([m - rr, m - rr, m + rr, m + rr], outline=ring_col + (int(210 * a),), width=max(2, int(11 * k * (1 - 0.55 * p))))
    n = 12
    for i in range(n):
        ang = i * 2 * math.pi / n + 0.26
        l1 = R * (1.18 if i % 2 == 0 else 0.64) * (0.6 + 0.4 * ease(min(1.0, p * 3)))
        l0 = R * 0.16; wdt = R * (0.11 if i % 2 == 0 else 0.07)
        nx, ny = -math.sin(ang) * wdt, math.cos(ang) * wdt
        c, s_ = math.cos(ang), math.sin(ang)
        d.polygon([(m + c * l0 + nx, m + s_ * l0 + ny), (m + c * l1, m + s_ * l1), (m + c * l0 - nx, m + s_ * l0 - ny)], fill=tuple(col) + (int(245 * a),))
    rc = R * 0.46 * (1 - 0.55 * p)
    if rc > 1: d.ellipse([m - rc, m - rc, m + rc, m + rc], fill=(255, 255, 255, int(255 * a)))
    comp(lay, g, int(x - m), int(y - m))
def speed_lines(img, cx, cy, a, k=1.0, seed=0):
    """Radial manga speed lines around (cx, cy); a in 0..1 = strength."""
    if a <= 0.02: return
    W, H = img.size; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = np.random.default_rng(seed)
    rm = math.hypot(W, H)
    for i in range(56):
        ang = i * 2 * math.pi / 56 + rng.uniform(-0.05, 0.05); w = rng.uniform(0.004, 0.012) * (1.9 if i % 4 == 0 else 1.0)
        r0 = rng.uniform(0.16, 0.40) * rm * (1.15 - 0.30 * a); r1 = rm * 1.15
        c, s_ = math.cos(ang), math.sin(ang); nx, ny = -s_ * w * rm, c * w * rm
        c0 = (255, 236, 120, int(225 * a)) if i % 3 == 0 else (255, 255, 255, int(185 * a))
        d.polygon([(cx + c * r0 + nx, cy + s_ * r0 + ny), (cx + c * r1, cy + s_ * r1), (cx + c * r0 - nx, cy + s_ * r0 - ny)], fill=c0)
    comp(img, lay, 0, 0)

def rain(img, t, k=1.0, strength=1.0, n=110):
    """Rain streaks over the frame (t = video time so the drops keep falling)."""
    W, H = img.size; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(5)
    for i in range(int(n * strength)):
        x0 = rng.uniform(-0.15, 1.15) * W; sp = rng.uniform(2.0, 3.2); ph = rng.uniform(0, 1); ln = rng.uniform(26, 64) * k; al = int(150 * rng.uniform(0.55, 1.0))
        y = ((ph + t * sp) % 1.15 - 0.1) * H; x = x0 - 0.22 * y
        d.line([(x, y), (x - 0.09 * ln, y + ln)], fill=(190, 214, 255, al), width=max(1, int(2.6 * k)))
    img.alpha_composite(lay)
YEL = (255, 214, 64)
def captions(img, t, caps, hot, k=1.0, y_frac=0.69, end=1e9):
    """caps: list of (t0, [words]); shows the latest chunk with a little pop, key words in yellow."""
    live = [c for c in caps if c[0] <= t]
    if not live or t > end: return
    t0, words = live[-1]; p = backe((t - t0) / 0.13, 2.0); f = font(100 * k); d = ImageDraw.Draw(img); sp = d.textlength(' ', font=f)
    tw = sum(d.textlength(w, font=f) for w in words) + sp * (len(words) - 1); lay = Image.new('RGBA', (int(tw + 80 * k), int(210 * k)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); x = 40 * k
    for w in words:
        is_hot = w.lower().strip('.,!?:;"') in hot
        ld.text((x + 5 * k, 113 * k), w, font=f, fill=(0, 0, 0, 140), anchor='lm', stroke_width=int(12 * k), stroke_fill=(0, 0, 0, 140))
        ld.text((x, 105 * k), w, font=f, fill=(YEL if is_hot else (255, 255, 255)) + (255,), anchor='lm', stroke_width=int(11 * k), stroke_fill=(20, 16, 30, 255)); x += ld.textlength(w, font=f) + sp
    s_ = 0.72 + 0.28 * p; lay = lay.resize((max(1, int(lay.width * s_)), max(1, int(lay.height * s_))), Image.BICUBIC)
    if lay.width > img.width * 0.94: lay = lay.resize((int(img.width * 0.94), int(lay.height * img.width * 0.94 / lay.width)), Image.BICUBIC)
    comp(img, lay, int(img.width / 2 - lay.width / 2), int(img.height * y_frac - lay.height / 2))
def pill(lay, x, y, label, value='', p=1.0, k=1.0, accent=(255, 92, 92)):
    """Sleek dark rounded HUD counter pill above a character (e.g. [LIES | 4] or [NO | 0])."""
    if p <= 0.01: return
    f = font(52 * k); d0 = ImageDraw.Draw(lay)
    w_lbl = d0.textlength(label, font=f)
    w_val = d0.textlength(str(value), font=f) if value != '' else 0
    pad = int(28 * k); gap = int(26 * k) if value != '' else 0
    w_ = int(w_lbl + w_val + pad * 2 + gap); h_ = int(84 * k)
    g = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.rounded_rectangle([0, 0, w_ - 1, h_ - 1], int(26 * k), fill=(22, 24, 34, 232), outline=(255, 255, 255, 55), width=max(2, int(3 * k)))
    d.text((pad, h_ / 2), label, font=f, fill=(242, 244, 250, 255), anchor='lm')
    if value != '':
        div_x = int(pad + w_lbl + gap / 2)
        d.line([(div_x, int(18 * k)), (div_x, h_ - int(18 * k))], fill=(255, 255, 255, 70), width=max(2, int(3 * k)))
        d.text((div_x + gap / 2, h_ / 2), str(value), font=f, fill=tuple(accent) + (255,), anchor='lm')
    s_ = 0.65 + 0.35 * p
    g = g.resize((max(1, int(g.width * s_)), max(1, int(g.height * s_))), Image.BICUBIC)
    comp(lay, g, int(x - g.width / 2), int(y - g.height))
def bloom_vig(img, strength=0.25, vig_k=0.14):
    W, H = img.size; a = np.asarray(img.convert('RGB'), np.float32); lum = a.mean(2)
    br = Image.fromarray((np.clip((lum - 238) / 17, 0, 1)[..., None] * a).astype(np.uint8))
    bl = np.asarray(br.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(9 * W / 1080)).resize((W, H), Image.BILINEAR), np.float32)
    if vig_k > 0:
        vig = np.clip(1 - vig_k * ((((np.arange(W)[None, :] - W / 2) / (W * 0.75)) ** 2) + (((np.arange(H)[:, None] - H * 0.45) / (H * 0.7)) ** 2)), 1 - vig_k, 1)[..., None]
        out = (a + bl * strength) * vig
    else:
        out = a + bl * strength
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
