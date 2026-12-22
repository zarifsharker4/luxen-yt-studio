"""Roblox-style people (classic blocky avatar proportions) with drawn faces and printed clothes.
- body: torso 2x2x1 (studs), arms and legs one straight block each, as long as the torso; shoes are printed, not stuck on
- head: the classic round head (circle from above, rounded top and bottom), ~0.65 of the torso's width
- hair: smooth rounded meshes (a cap that follows the head + soft clumps), never stacked cubes
- clothes: a print on the torso front (tee graphic / hoodie pocket / shirt collar / open jacket), long or short sleeves
- material: smooth plastic with a soft highlight
Faces and prints are 2D images warped onto the model after the render, only where that surface is the nearest thing to
the camera (depth map), so nothing bleeds through. The face is wrapped around the round head in strips."""
import math, zlib, json
import numpy as np
from PIL import Image, ImageDraw
from .blocky import Box, Poly, rbox, rot_x, rot_y, rot_z
from .look import V

SKIN = (255, 214, 170)
GESTURES = {   # (left arm, right arm) as (forward raise, sideways raise) in radians, plus lean
    'none': ((0.0, 0.0), (0.0, 0.0), 0.0), 'point_up': ((0.2, 0.05), (2.5, -0.15), 0.0), 'point': ((0.1, 0.05), (1.45, 0.0), 0.06),
    'yawn': ((2.8, 0.25), (2.8, 0.25), -0.12), 'arms_up': ((2.9, 0.5), (2.9, 0.5), 0.0), 'hands_up': ((0.4, 0.5), (0.4, 0.5), 0.0),
    'panic': ((3.0, 0.65), (3.0, 0.65), -0.08), 'shrug': ((0.25, 0.45), (0.25, 0.45), 0.0), 'whisper': ((2.3, 0.15), (0.1, 0.05), 0.18),
    'wave': ((0.1, 0.05), (2.7, 0.6), 0.0), 'thumbs': ((0.2, 0.05), (1.2, 0.4), 0.0), 'arms_out': ((0.35, 1.05), (0.35, 1.05), 0.0),
    'lap': ((0.5, 0.0), (0.5, 0.0), 0.0), 'hold_phone': ((1.05, -0.25), (1.05, -0.25), 0.08),
    'crossed': ((0.85, -0.45), (0.85, -0.45), -0.04), 'push': ((1.55, 0.1), (1.55, 0.1), 0.22),
    'cover_mouth': ((2.25, -0.35), (2.25, -0.35), -0.06), 'hands_hips': ((0.2, 0.55), (0.2, 0.55), -0.04),
    # fight stances (used by the fight system, also usable as plain gestures)
    'guard': ((1.35, -0.32), (1.35, -0.32), 0.10), 'windup': ((1.25, -0.3), (-0.55, 0.15), 0.05),
}
SPEC = 0.16                                           # plastic highlight strength
HEAD_R = 0.265                                        # head radius (the torso is 0.8 wide)

# ---------- smooth meshes ----------
def _sp(x, e): return np.sign(x) * np.abs(x) ** e
def blob(c, rad, R, col, nu=12, nv=7, e1=1.0, e2=1.0, keep=None, spec=SPEC, bias=0.0):
    """A superellipsoid as flat polygons. rad = (x, y, z) radii, e1 = vertical roundness (1 = round, <1 = flatter top),
    e2 = roundness from above (1 = circle). keep(local_centre) -> bool trims it (e.g. a hairline)."""
    c = np.asarray(c, float); rx, ry, rz = rad; P = []
    eta = np.linspace(-math.pi / 2, math.pi / 2, nv + 1); om = np.linspace(-math.pi, math.pi, nu + 1)
    G = np.zeros((nv + 1, nu + 1, 3))
    for i, a in enumerate(eta):
        for j, b in enumerate(om):
            ca = _sp(math.cos(a), e1); G[i, j] = (rx * ca * _sp(math.sin(b), e2), ry * _sp(math.sin(a), e1), rz * ca * _sp(math.cos(b), e2))
    for i in range(nv):
        for j in range(nu):
            q = [G[i, j], G[i, j + 1], G[i + 1, j + 1], G[i + 1, j]]
            if i == 0: q = [G[i, j], G[i + 1, j + 1], G[i + 1, j]]
            elif i == nv - 1: q = [G[i, j], G[i, j + 1], G[i + 1, j]]
            lc = np.mean(q, 0)
            if keep is not None and not keep(lc): continue
            n = np.cross(q[1] - q[0], q[-1] - q[0])
            if np.linalg.norm(n) < 1e-12: continue
            if np.dot(n, lc) < 0: n = -n
            w = c + np.asarray(q) @ R.T; P.append(Poly(w, R @ n, col, bias=bias, spec=spec))
    return P
def cone(base_c, axis, r, h, R, col, n=7, spec=SPEC):
    """A soft spike (a tuft of hair): base circle radius r at base_c, apex h along axis (all local, then R)."""
    ax = np.asarray(axis, float); ax /= np.linalg.norm(ax); u = np.cross(ax, (0, 0, 1) if abs(ax[2]) < 0.9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(ax, u)
    b0 = np.asarray(base_c, float); tip = b0 + ax * h; mid = b0 + ax * h * 0.45; P = []
    ring0 = [b0 + (u * math.cos(k * 2 * math.pi / n) + v * math.sin(k * 2 * math.pi / n)) * r for k in range(n)]
    ring1 = [mid + (u * math.cos(k * 2 * math.pi / n) + v * math.sin(k * 2 * math.pi / n)) * r * 0.72 for k in range(n)]
    for k in range(n):
        for q in ([ring0[k], ring0[(k + 1) % n], ring1[(k + 1) % n], ring1[k]], [ring1[k], ring1[(k + 1) % n], tip]):
            q = [np.asarray(p) for p in q]; lc = np.mean(q, 0); nn = np.cross(q[1] - q[0], q[-1] - q[0])
            if np.dot(nn, lc - (b0 + ax * h * 0.3)) < 0: nn = -nn
            P.append(Poly(np.asarray(q) @ R.T, R @ nn, col, spec=spec))
    return P

# ---------- head + hair ----------
def head_mesh(c, R, skin, s=1.0):
    P = blob(c, (HEAD_R * s, 0.255 * s, HEAD_R * s), R, skin, nu=24, nv=12, e1=0.55, e2=1.0)
    for p in P: p.emit = 0.18                                            # skin keeps a little warmth at night
    return P
def _hairline(front, side, back):
    """keep the part of the shell above a hairline that runs front -> side -> back (heights in head units)"""
    def keep(lc):
        f = (1 + lc[2] / (np.hypot(lc[0], lc[2]) + 1e-9)) / 2            # 1 = front, 0 = back
        y = back + (side - back) * min(1, 2 * f) + (front - side) * max(0, 2 * f - 1)
        return lc[1] > y * HEAD_R
    return keep
def hair_mesh(c, R, hair, style, s=1.0):
    if style == 'bald': return []
    c = np.asarray(c, float); L = lambda *p: c + R @ (V(*p) * s); P = []
    r = HEAD_R * s
    def shell(front, side, back, grow=1.10, up=0.02):
        return blob(L(0, up, -0.008), (r * grow, 0.255 * s * grow + 0.012 * s, r * grow), R, hair, nu=24, nv=12, e1=0.56, e2=1.0, keep=_hairline(front, side, back), bias=0.02)
    def clump(p, rad, ang=(0, 0, 0)):
        Rc = R @ rot_y(ang[1]) @ rot_x(ang[0]) @ rot_z(ang[2]); return blob(L(*p), np.asarray(rad) * s, Rc, hair, nu=9, nv=5)
    if style in ('short', 'spiky', 'long'):
        P += shell(0.42, -0.1, -0.55 if style != 'long' else -1.0)
        for k, x in enumerate((-0.15, -0.05, 0.05, 0.15)):              # fringe swept smoothly across forehead
            P += clump((x, 0.155 - 0.01 * k, 0.22), (0.095, 0.055, 0.06), (0.25, 0.0, -0.3))
        P += clump((-0.21, 0.06, 0.14), (0.06, 0.095, 0.07), (0.1, 0, 0.18)); P += clump((0.21, 0.06, 0.14), (0.06, 0.095, 0.07), (0.1, 0, -0.18))
        P += clump((0.0, 0.25, 0.01), (0.22, 0.075, 0.2), (0, 0, 0.08))   # volume on top
    if style == 'spiky':
        for k, (x, z, lean) in enumerate([(-0.16, 0.12, -0.25), (-0.05, 0.15, -0.08), (0.06, 0.15, 0.08), (0.17, 0.11, 0.25),
                                          (-0.11, -0.02, -0.18), (0.0, 0.0, 0.0), (0.11, -0.02, 0.18), (-0.05, -0.15, -0.1), (0.07, -0.15, 0.1)]):
            base = V(x, 0.2 + 0.03 * (z > 0), z) * s; ax = V(math.sin(lean), 1.0, 0.45 if z > 0.05 else -0.5); P += cone(base, ax, 0.068 * s, 0.13 * s, R, hair)
            for p in P[-14:]: p.v = p.v + c; p.c = p.v.mean(0)
    if style == 'long':
        P += blob(L(0, -0.2, -0.17), (0.27 * s, 0.3 * s, 0.1 * s), R, hair, nu=12, nv=7, e1=0.7, e2=0.8)       # hair down the back
        for x in (-0.255, 0.255): P += clump((x, -0.08, 0.06), (0.055, 0.2, 0.07))                            # locks by the cheeks
    if style == 'bun':
        P += shell(0.46, -0.06, -0.5, grow=1.09)
        for x in (-0.20, 0.20): P += clump((x, 0.05, 0.15), (0.055, 0.09, 0.06), (0.1, 0, 0.15 if x < 0 else -0.15))
        P += blob(L(0, 0.27, -0.15), (0.135 * s, 0.125 * s, 0.135 * s), R, hair, nu=12, nv=7, bias=0.02)
    if style == 'cap':                                                 # a baseball cap in the "hair" colour + dark hair peeking out back/sides
        under_hair = tuple(max(20, int(v * 0.25)) for v in hair)
        P += blob(L(0, 0.0, -0.02), (r * 1.07, 0.23 * s, r * 1.07), R, under_hair, nu=18, nv=8, e1=0.56, keep=lambda lc: lc[1] > -0.12 * s and lc[2] < 0.08 * s, bias=0.015)
        P += blob(L(0, 0.085, 0.0), (r * 1.12, 0.24 * s, r * 1.12), R, hair, nu=24, nv=10, e1=0.58, keep=lambda lc: lc[1] > 0.01 * s, bias=0.025)
        P += blob(L(0, 0.095, 0.30), (0.21 * s, 0.026 * s, 0.15 * s), R @ rot_x(-0.18), hair, nu=14, nv=5, e1=0.45, e2=0.75, bias=0.025)
        P += blob(L(0, 0.325, 0.0), (0.032 * s, 0.022 * s, 0.032 * s), R, hair, nu=8, nv=4, bias=0.025)
    return P
def head_boxes(c, R, skin, hair, style, s=1.0):
    """the head on its own (e.g. tucked in bed): head + hair"""
    return head_mesh(c, R, skin, s) + hair_mesh(c, R, hair, style, s)
def face_rec(c, R, expr, s=1.0): return dict(c=np.asarray(c, float), R=R, hx=0.2 * s, hy=0.19 * s, hz=HEAD_R * s, expr=expr, curve=True)

# ---------- clothes ----------
def _seed(*a): return zlib.crc32(repr(a).encode())
def _dk(c, k): return tuple(int(v * k) for v in c)
_PR = {}
# ---------- chest nameplates (always ON the chest, never above the head) ----------
def _plate_shape(d, x0, y0, x1, y1, col, broken=False):
    edge = tuple(int(v * 0.55) for v in col)
    if not broken:
        d.rounded_rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], 9, fill=(0, 0, 0, 110))
        d.rounded_rectangle([x0, y0, x1, y1], 9, fill=tuple(col) + (255,), outline=edge + (255,), width=4); return
    h = y1 - y0; w = x1 - x0; xs = x0 + int(w * 0.62)          # the right part has snapped off: jagged edge, a chunk missing
    pts = [(x0, y0), (xs + 6, y0), (xs - 4, y0 + h * 0.22), (xs + 12, y0 + h * 0.42), (xs - 2, y0 + h * 0.62), (xs + 10, y0 + h * 0.82), (xs, y1), (x0, y1)]
    d.polygon([(x + 3, y + 4) for x, y in pts], fill=(0, 0, 0, 110)); d.polygon(pts, fill=tuple(col) + (255,))
    d.line(pts + [pts[0]], fill=edge + (255,), width=4)
    d.line([(x0 + w * 0.32, y0), (x0 + w * 0.40, y0 + h * 0.5), (x0 + w * 0.34, y1)], fill=edge + (200,), width=2)   # hairline crack
def draw_plate(d, plate):
    """plate = {"text": "LUX", "broken": true, "color": [255,214,90]}  one big plate on the chest
       or {"many": [[220,60,60],[90,200,220],...], "count": 5} a cluster of small stolen plates (villain)."""
    from .look import font
    if plate.get('many'):
        cols = plate['many'][:plate.get('count', len(plate['many']))]; n = 0
        for r in range(4):
            for c in range(3):
                if n >= len(cols): return
                x0 = 16 + c * 76 + (r % 2) * 8; y0 = 16 + r * 46; _plate_shape(d, x0, y0, x0 + 68, y0 + 38, cols[n])
                d.rectangle([x0 + 10, y0 + 12, x0 + 58, y0 + 18], fill=(40, 34, 30, 200)); d.rectangle([x0 + 14, y0 + 24, x0 + 46, y0 + 29], fill=(40, 34, 30, 160)); n += 1
        return
    txt = plate.get('text', ''); col = tuple(plate.get('color', (255, 214, 90))); x0, y0, x1, y1 = 30, 26, 226, 100
    _plate_shape(d, x0, y0, x1, y1, col, plate.get('broken', False))
    sz = 62
    while sz > 14 and d.textlength(txt, font=font(sz)) > (x1 - x0) * (0.50 if plate.get('broken') else 0.82): sz -= 3
    f = font(sz); w = d.textlength(txt, font=f)
    tx = (x0 + 14) if plate.get('broken') else ((x0 + x1) / 2 - w / 2)
    d.text((tx, (y0 + y1) / 2 - sz * 0.62), txt, font=f, fill=(46, 32, 22, 255))
def shirt_print(outfit, shirt, skin, accent, graphic, plate=None):
    key = (outfit, tuple(shirt), tuple(skin), tuple(accent), graphic, json.dumps(plate, sort_keys=True) if plate else None)
    if key in _PR: return _PR[key]
    S = 256; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); dk = _dk(shirt, 0.78) + (255,)
    if outfit == 'tee':
        d.chord([86, -42, 170, 30], 0, 180, fill=_dk(shirt, 0.82) + (255,)); d.chord([94, -38, 162, 20], 0, 180, fill=tuple(skin) + (255,))
        cx, cy = 128, 130; A = tuple(accent) + (255,); SH = _dk(shirt, 0.72) + (180,)
        if graphic == 'star':
            pts = [(cx + (52 if k % 2 == 0 else 22) * math.sin(k * math.pi / 5), cy - (52 if k % 2 == 0 else 22) * math.cos(k * math.pi / 5)) for k in range(10)]
            d.polygon([(x + 4, y + 5) for x, y in pts], fill=SH); d.polygon(pts, fill=A)
        elif graphic == 'heart':
            for ox, oy, col_ in ((4, 5, SH), (0, 0, A)):
                d.ellipse([cx - 46 + ox, cy - 36 + oy, cx + 2 + ox, cy + 10 + oy], fill=col_); d.ellipse([cx - 2 + ox, cy - 36 + oy, cx + 46 + ox, cy + 10 + oy], fill=col_); d.polygon([(cx - 44 + ox, cy - 4 + oy), (cx + 44 + ox, cy - 4 + oy), (cx + ox, cy + 46 + oy)], fill=col_)
        elif graphic == 'stripe': d.rectangle([0, 104, S, 140], fill=A); d.rectangle([0, 150, S, 160], fill=A)
        elif graphic == 'bolt':
            pts = [(cx + 10, cy - 56), (cx - 30, cy + 6), (cx - 2, cy + 6), (cx - 14, cy + 56), (cx + 30, cy - 8), (cx + 2, cy - 8)]
            d.polygon([(x + 4, y + 5) for x, y in pts], fill=SH); d.polygon(pts, fill=A)
        d.rectangle([0, 242, S, S], fill=_dk(shirt, 0.88) + (255,))
    elif outfit == 'hoodie':
        d.rounded_rectangle([34, -60, 222, 46], 50, fill=_dk(shirt, 0.8) + (255,)); d.rounded_rectangle([70, -60, 186, 26], 40, fill=_dk(shirt, 0.62) + (255,))   # the hood behind the neck
        for x in (104, 152): d.line([x, 30, x - 2, 104], fill=(245, 245, 240, 255), width=7); d.ellipse([x - 8, 100, x + 6, 114], fill=(245, 245, 240, 255))
        d.rounded_rectangle([58, 160, 198, 236], 22, fill=dk); d.line([72, 172, 72, 224], fill=_dk(shirt, 0.66) + (255,), width=4); d.line([184, 172, 184, 224], fill=_dk(shirt, 0.66) + (255,), width=4)
        d.rectangle([0, 238, S, S], fill=_dk(shirt, 0.86) + (255,))
    elif outfit == 'shirt':
        d.polygon([(84, 0), (128, 40), (100, 62)], fill=(250, 250, 248, 255)); d.polygon([(172, 0), (128, 40), (156, 62)], fill=(250, 250, 248, 255))
        d.line([128, 40, 128, S], fill=dk, width=5)
        for y in (82, 126, 170, 214): d.ellipse([121, y - 7, 135, y + 7], fill=(245, 245, 240, 255))
        d.rectangle([160, 96, 210, 142], outline=dk, width=5)
    elif outfit == 'jacket':
        d.rectangle([92, 0, 164, S], fill=tuple(accent) + (255,)); d.chord([96, -30, 160, 26], 0, 180, fill=tuple(skin) + (255,))
        for x in (92, 164): d.line([x, 20, x, S], fill=((215, 30, 40, 255) if graphic == 'redzip' else (60, 60, 64, 255)), width=6)
        d.polygon([(92, 0), (60, 0), (92, 70)], fill=dk); d.polygon([(164, 0), (196, 0), (164, 70)], fill=dk)
        d.rectangle([0, 236, S, S], fill=dk)
    if plate: draw_plate(d, plate)
    _PR[key] = im; return im
OUTFITS = ('tee', 'hoodie', 'shirt', 'jacket')
GRAPHICS = ('star', 'heart', 'stripe', 'bolt', 'none', 'redzip')   # 'redzip' = open jacket with red zips (Lux); never picked at random

LUX = {"outfit": "jacket", "graphic": "redzip", "shirt": [26, 26, 30], "accent": [20, 20, 24], "pants": [24, 24, 28],
       "hair": [18, 16, 16], "style": "spiky", "shoes": [30, 30, 34], "scale": 1.0,
       "plate": {"text": "LUX", "broken": True, "color": [255, 214, 90]}}   # Lux / Luxen, the channel hero (default main character)

# ---------- the person ----------
def char(pos, yaw=0.0, shirt=(80, 150, 230), pants=(50, 56, 80), skin=SKIN, hair=(70, 46, 30), style='short', expr='smile',
         armL=(0.0, 0.0), armR=(0.0, 0.0), walk=0.0, sit=False, hip_h=0.8, lean=0.0, hyaw=0.0, htilt=0.0, s=1.0, legs=True,
         outfit=None, graphic=None, accent=None, shoes=None, plate=None, legR=0.0, legL=0.0, hroll=0.0):
    """A person facing local +z, feet on y=0 when standing. Returns (polygons, decals); decals[0] is the face.
    legR / legL: extra forward kick angle (rad) for the right / left leg; hroll: head roll (rad)."""
    seed = _seed(tuple(shirt), tuple(hair), style)
    outfit = outfit if outfit in OUTFITS else OUTFITS[seed % 3]
    graphic = graphic if graphic in GRAPHICS else GRAPHICS[(seed // 7) % 5]
    accent = tuple(accent) if accent else ((255, 214, 80), (255, 255, 255), (250, 120, 150), (120, 220, 255))[(seed // 3) % 4]
    shoes = tuple(shoes) if shoes else ((38, 38, 44), (245, 245, 245), (110, 70, 50))[(seed // 11) % 3]
    Ry = rot_y(yaw); P0 = np.asarray(pos, float); B = []
    def add(local, size, col, R=np.eye(3)):
        B.append(Box(P0 + Ry @ (np.asarray(local, float) * s), np.asarray(size, float) * s, col, Ry @ R, bias=0.0, emit=0.18 if col == tuple(skin) else 0.0, spec=SPEC))
    hip = V(0, hip_h, 0)
    if legs:                                                            # one straight block per leg, slight gap + sneakers with sole
        sole = (242, 242, 245) if sum(shoes) < 350 else (55, 55, 62)
        for sd, sw, kick in ((-1, walk, legL), (1, -walk, legR)):
            ang = (-math.pi / 2 if sit else -sw) if not kick else (-sw + kick)
            Rt = rot_x(ang); hp = hip + V(0.205 * sd, 0, 0)
            add(hp + Rt @ V(0, -0.32, 0), (0.375, 0.64, 0.39), tuple(pants), Rt)
            add(hp + Rt @ V(0, -0.695, 0), (0.38, 0.11, 0.40), shoes, Rt)
            add(hp + Rt @ V(0, -0.775, 0), (0.385, 0.05, 0.405), sole, Rt)
    Rl = rot_x(lean); add(hip + Rl @ V(0, 0.4, 0), (0.8, 0.8, 0.4), tuple(shirt), Rl)
    long_sleeve = outfit != 'tee'
    for sd, (fw, sdw) in ((1, armL), (-1, armR)):                       # one straight block per arm + skin hands at cuffs
        Ra = Rl @ rot_z(sd * sdw) @ rot_x(-fw); sh = hip + Rl @ V(0.59 * sd, 0.7, 0)
        if long_sleeve:
            add(sh + Ra @ V(0, -0.22, 0), (0.375, 0.64, 0.39), tuple(shirt), Ra)
            add(sh + Ra @ V(0, -0.62, 0), (0.365, 0.16, 0.38), tuple(skin), Ra)
        else:
            add(sh + Ra @ V(0, -0.03, 0), (0.385, 0.26, 0.395), tuple(shirt), Ra)
            add(sh + Ra @ V(0, -0.43, 0), (0.37, 0.54, 0.385), tuple(skin), Ra)
    neck = hip + Rl @ V(0, 0.8, 0); Rh = Rl @ rot_y(hyaw) @ rot_z(htilt + hroll); hc = neck + Rh @ V(0, 0.255, 0)
    c = P0 + Ry @ (hc * s); R = Ry @ Rh
    tc = P0 + Ry @ ((hip + Rl @ V(0, 0.4, 0)) * s)
    prints = [dict(c=tc, R=Ry @ Rl, hx=0.4 * s, hy=0.4 * s, hz=0.2 * s + 0.002, img=shirt_print(outfit, shirt, skin, accent, graphic, plate))]
    return B + head_mesh(c, R, tuple(skin), s) + hair_mesh(c, R, hair, style, s), [face_rec(c, R, expr, s)] + prints

# ---------- face decals ----------
INKF = (24, 22, 30); _FC = {}
EXPRESSIONS = ['smile', 'happy', 'sleep', 'sleepy', 'yawn', 'worried', 'shock', 'scream', 'focus', 'smug', 'grin', 'whisper', 'neutral', 'sad', 'angry', 'hurt']
def face_img(expr):
    if expr in _FC: return _FC[expr]
    S = 256; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); A = INKF + (255,)
    ex, ey, ew, eh = (78, 178), 104, 30, 42
    def eyes(w=ew, h_=eh, dy=0, pup=None, white=False):
        for x in ex:
            if white:
                d.ellipse([x - w, ey + dy - h_, x + w, ey + dy + h_], fill=(255, 255, 255, 255), outline=A, width=6)
                px, py = pup or (0, 0); d.ellipse([x + px - 11, ey + dy + py - 11, x + px + 11, ey + dy + py + 11], fill=A)
            else:
                d.ellipse([x - w // 2, ey + dy - h_ // 2, x + w // 2, ey + dy + h_ // 2], fill=A); d.ellipse([x - w // 2 + 7, ey + dy - h_ // 2 + 6, x - w // 2 + 15, ey + dy - h_ // 2 + 15], fill=(255, 255, 255, 255))
    def closed(up=False):
        for x in ex: d.arc([x - 26, ey - 18 + (0 if up else -10), x + 26, ey + 18 + (0 if up else -10)], 200 if up else 20, 340 if up else 160, fill=A, width=9)
    def blush(): [d.ellipse([x - 26, 150, x + 26, 172], fill=(255, 130, 150, 120)) for x in ex]
    if expr == 'happy': closed(True); d.chord([84, 140, 172, 214], 0, 180, fill=(120, 30, 40, 255)); d.chord([104, 180, 152, 214], 0, 180, fill=(240, 110, 120, 255)); blush()
    elif expr == 'sleep': closed(); d.arc([108, 150, 148, 180], 20, 160, fill=A, width=8); blush()
    elif expr == 'sleepy':
        for x in ex: d.line([x - 26, ey + 2, x + 26, ey + 2], fill=A, width=9)
        d.ellipse([116, 160, 140, 184], fill=A)
    elif expr == 'yawn':
        for x in ex: d.line([x - 26, ey + 4, x + 26, ey + 4], fill=A, width=9)
        d.ellipse([100, 140, 156, 222], fill=(110, 30, 40, 255)); d.ellipse([112, 192, 144, 218], fill=(230, 110, 120, 255))
    elif expr == 'worried':
        eyes(h_=36); d.line([46, 66, 104, 52], fill=A, width=9); d.line([152, 52, 210, 66], fill=A, width=9)
        d.line([96, 182, 112, 172, 128, 182, 144, 172, 160, 182], fill=A, width=8, joint='curve')
    elif expr == 'shock':
        eyes(w=34, h_=38, white=True); d.line([46, 50, 104, 40], fill=A, width=9); d.line([152, 40, 210, 50], fill=A, width=9); d.ellipse([108, 156, 148, 210], fill=A)
    elif expr == 'scream':
        eyes(w=34, h_=40, white=True, pup=(0, -6)); d.line([44, 46, 106, 64], fill=A, width=11); d.line([150, 64, 212, 46], fill=A, width=11)
        d.rounded_rectangle([82, 146, 174, 236], 30, fill=(90, 14, 24, 255)); d.rectangle([94, 148, 162, 164], fill=(255, 255, 255, 255)); d.ellipse([104, 206, 152, 236], fill=(220, 90, 100, 255))
    elif expr == 'focus':
        for x, sg in ((ex[0], 1), (ex[1], -1)): d.line([x - 24, ey - 14, x + 4 * sg, ey, x - 24 if sg > 0 else x + 24, ey + 14], fill=A, width=9, joint='curve')
        d.line([110, 176, 146, 176], fill=A, width=9); d.polygon([(214, 40), (200, 72), (228, 72)], fill=(130, 200, 255, 255)); d.ellipse([200, 60, 228, 88], fill=(130, 200, 255, 255))
    elif expr == 'smug':
        for x in ex: d.chord([x - 26, ey - 20, x + 26, ey + 26], 0, 180, fill=A)
        d.line([90, 172, 140, 178, 170, 160], fill=A, width=9, joint='curve')
    elif expr == 'grin': eyes(); d.chord([80, 130, 176, 206], 0, 180, fill=(255, 255, 255, 255), outline=A, width=7); d.line([84, 168, 172, 168], fill=A, width=5)
    elif expr == 'whisper': eyes(h_=34, dy=4); d.line([46, 60, 104, 66], fill=A, width=8); d.line([152, 66, 210, 60], fill=A, width=8); d.ellipse([132, 166, 152, 186], fill=A)
    elif expr == 'sad': eyes(h_=34); d.line([46, 66, 104, 54], fill=A, width=8); d.line([152, 54, 210, 66], fill=A, width=8); d.arc([96, 170, 160, 210], 200, 340, fill=A, width=9)
    elif expr == 'angry': eyes(h_=32, dy=6); d.line([46, 50, 104, 70], fill=A, width=11); d.line([152, 70, 210, 50], fill=A, width=11); d.line([104, 184, 152, 184], fill=A, width=9)
    elif expr == 'hurt':                                                 # eyes squeezed shut in pain, mouth open
        for x in ex: d.line([x - 26, ey - 14, x, ey + 2, x - 26, ey + 18], fill=A, width=9, joint='curve') if x < 128 else d.line([x + 26, ey - 14, x, ey + 2, x + 26, ey + 18], fill=A, width=9, joint='curve')
        d.line([46, 64, 104, 48], fill=A, width=9); d.line([152, 48, 210, 64], fill=A, width=9)
        d.ellipse([104, 160, 152, 204], fill=(90, 14, 24, 255)); d.rectangle([114, 164, 142, 174], fill=(255, 255, 255, 255))
    elif expr == 'smile': eyes(); d.arc([88, 120, 168, 196], 20, 160, fill=A, width=10)
    else: eyes(); d.line([108, 178, 148, 178], fill=A, width=9)
    _FC[expr] = im; return im
def _persp(dst, src):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u); A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()
def comp(base, im, x, y):
    sx, sy = max(0, -x), max(0, -y); ex_, ey_ = min(im.width, base.width - x), min(im.height, base.height - y)
    if ex_ > sx and ey_ > sy: base.alpha_composite(im.crop((sx, sy, ex_, ey_)), (x + sx, y + sy))
def decal(img, cam, depth, c, R, hx, hy, hz, dec, dim=1.0):
    """Warp a flat image onto a box face in 3D, masked so it only shows where that face is the nearest surface."""
    W, H = img.size; n = R @ V(0, 0, 1)
    if np.dot(n, cam.pos - (c + n * hz)) <= 0: return
    q = [c + R @ V(-hx, hy, hz), c + R @ V(hx, hy, hz), c + R @ V(hx, -hy, hz), c + R @ V(-hx, -hy, hz)]
    sc, z = cam.proj(np.array(q), W, H)
    if (z <= 0.2).any(): return
    x0, y0 = np.floor(sc.min(0)).astype(int); x1, y1 = np.ceil(sc.max(0)).astype(int)
    if x1 - x0 < 3 or y1 - y0 < 3 or x1 < 0 or y1 < 0 or x0 > W or y0 > H or x1 - x0 > 3 * W: return
    out = dec.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, _persp(sc - [x0, y0], [(0, 0), (dec.width, 0), (dec.width, dec.height), (0, dec.height)]), Image.BICUBIC)
    a = np.asarray(out, np.float32).copy()
    if depth is not None:
        df = float((c + n * hz - cam.pos) @ cam.M[2]); m = np.ones((y1 - y0, x1 - x0), np.float32)
        sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if sx1 > sx0 and sy1 > sy0: m[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = (depth[sy0:sy1, sx0:sx1] > df - 0.16 * max(1.0, hz / 0.29)).astype(np.float32)
        a[..., 3] *= m
    if dim < 1: a[..., :3] *= dim
    comp(img, Image.fromarray(a.astype(np.uint8)), int(x0), int(y0))
def decal_round(img, cam, depth, c, R, hx, hy, r, dec, dim=1.0, strips=7):
    """Wrap a face image around the round head: the image is cut into vertical strips, each laid on the curve."""
    W, H = img.size; sw = dec.width / strips
    for k in range(strips):
        a0, a1 = ((k / strips - 0.5) * 2 * hx) / r, (((k + 1) / strips - 0.5) * 2 * hx) / r
        am = (a0 + a1) / 2; n = R @ V(math.sin(am), 0, math.cos(am)); rr_ = r + 0.003
        q = [c + R @ V(rr_ * math.sin(a0), hy, rr_ * math.cos(a0)), c + R @ V(rr_ * math.sin(a1), hy, rr_ * math.cos(a1)),
             c + R @ V(rr_ * math.sin(a1), -hy, rr_ * math.cos(a1)), c + R @ V(rr_ * math.sin(a0), -hy, rr_ * math.cos(a0))]
        mid_ = c + R @ V(rr_ * math.sin(am), 0, rr_ * math.cos(am))
        if np.dot(n, cam.pos - mid_) <= 0: continue
        sc, z = cam.proj(np.array(q), W, H)
        if (z <= 0.2).any(): continue
        x0, y0 = np.floor(sc.min(0)).astype(int) - 1; x1, y1 = np.ceil(sc.max(0)).astype(int) + 1
        if x1 - x0 < 2 or y1 - y0 < 2 or x1 < 0 or y1 < 0 or x0 > W or y0 > H or x1 - x0 > 3 * W: continue
        piece = dec.crop((int(round(k * sw)), 0, int(round((k + 1) * sw)), dec.height))
        out = piece.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, _persp(sc - [x0, y0], [(0, 0), (piece.width, 0), (piece.width, piece.height), (0, piece.height)]), Image.BICUBIC)
        a = np.asarray(out, np.float32).copy()
        if depth is not None:
            df = float((mid_ - cam.pos) @ cam.M[2]); m = np.ones((y1 - y0, x1 - x0), np.float32)
            sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
            if sx1 > sx0 and sy1 > sy0: m[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = (depth[sy0:sy1, sx0:sx1] > df - 0.07 * max(1.0, r / 0.265)).astype(np.float32)
            a[..., 3] *= m
        if dim < 1: a[..., :3] *= dim
        comp(img, Image.fromarray(a.astype(np.uint8)), int(x0), int(y0))
def faces(img, cam, depth, F, dim=1.0):
    for f in F:
        if 'img' in f: decal(img, cam, depth, f['c'], f['R'], f['hx'], f['hy'], f['hz'], f['img'], dim)
        elif f.get('curve'): decal_round(img, cam, depth, f['c'], f['R'], f['hx'], f['hy'], f['hz'], face_img(f['expr']), dim)
        else: decal(img, cam, depth, f['c'], f['R'], f['hx'], f['hy'], f['hz'], face_img(f['expr']), dim)
