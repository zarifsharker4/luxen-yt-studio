"""Tiny blocky 3D renderer in plain Python (numpy + PIL): boxes with any rotation, sun shading, ground shadows,
distance fog, painter's algorithm at 2x then downsampled. Used for our example "In this town" Short."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
def nrm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def rot_y(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rot_z(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def rot_x(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
class Box:
    __slots__ = ('c', 'h', 'R', 'col', 'shadow', 'emit', 'bias', 'spec')
    def __init__(s, c, size, col, R=None, shadow=True, emit=0.0, bias=None, spec=0.0):
        s.c = np.asarray(c, float); s.h = np.asarray(size, float) / 2; s.R = np.eye(3) if R is None else R; s.spec = spec
        s.col = np.asarray(col, float); s.shadow = shadow; s.emit = emit; s.bias = (0.5 if s.h.min() < 0.065 else 0.0) if bias is None else bias
    def corners(s):
        sg = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
        return s.c + (sg * s.h) @ s.R.T
class Poly:
    """A single flat polygon (world-space verts, outward normal); used for bevelled shapes."""
    __slots__ = ('v', 'n', 'col', 'shadow', 'emit', 'bias', 'outline', 'c', 'h', 'spec')
    def __init__(s, v, n, col, bias=0.0, spec=0.0):
        s.v = np.asarray(v, float); s.n = nrm(n); s.col = np.asarray(col, float); s.shadow = False; s.emit = 0.0; s.bias = bias; s.spec = spec
        s.outline = False; s.c = s.v.mean(0); s.h = np.array([1.0, 1.0, 1.0])
def rbox(c, size, col, R=None, bevel=0.25, segs=3):
    """Box with rounded edges: each edge/corner is a quarter-circle in `segs` steps. bevel = fraction of the smallest side."""
    R = np.eye(3) if R is None else R; c = np.asarray(c, float); h = np.asarray(size, float) / 2
    r = min(h) * 2 * bevel; core = h - r; P = []
    # sample a superellipsoid-like rounded box: grid over the unit cube surface, then push to rounded shape
    n = segs; angs = np.linspace(0, np.pi / 2, n + 1)
    def pt(sx, sy, sz, a, b):          # corner region point: octants signs + two angles
        d = np.array([np.cos(a) * np.cos(b), np.sin(b), np.sin(a) * np.cos(b)])
        return np.array([sx, sy, sz]) * (core + r * d), np.array([sx, sy, sz]) * d
    polys = []
    def add(local_pts, local_n):
        w = c + np.asarray(local_pts) @ R.T; polys.append(Poly(w, R @ local_n, col))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for i in range(n):
                    for j in range(n):
                        q = [pt(sx, sy, sz, angs[i], angs[j]), pt(sx, sy, sz, angs[i + 1], angs[j]), pt(sx, sy, sz, angs[i + 1], angs[j + 1]), pt(sx, sy, sz, angs[i], angs[j + 1])]
                        add([a for a, _ in q], np.mean([b for _, b in q], 0))
    # flat faces between the rounded corners (and the strips along edges)
    for ax in range(3):
        for sg in (-1, 1):
            o = [(ax + 1) % 3, (ax + 2) % 3]; nrm_ = np.zeros(3); nrm_[ax] = sg
            def V(u, v):
                p = np.zeros(3); p[ax] = sg * h[ax]; p[o[0]] = u; p[o[1]] = v; return p
            add([V(-core[o[0]], -core[o[1]]), V(core[o[0]], -core[o[1]]), V(core[o[0]], core[o[1]]), V(-core[o[0]], core[o[1]])], nrm_)
    for ax in range(3):                                    # edge strips (cylinder quarters) along axis ax
        o = [(ax + 1) % 3, (ax + 2) % 3]
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                for i in range(n):
                    def E(t, a):
                        p = np.zeros(3); p[ax] = t * core[ax]; p[o[0]] = s1 * (core[o[0]] + r * np.cos(a)); p[o[1]] = s2 * (core[o[1]] + r * np.sin(a)); return p
                    nn = np.zeros(3); am = (angs[i] + angs[i + 1]) / 2; nn[o[0]] = s1 * np.cos(am); nn[o[1]] = s2 * np.sin(am)
                    add([E(-1, angs[i]), E(1, angs[i]), E(1, angs[i + 1]), E(-1, angs[i + 1])], nn)
    return polys

FACES = [((4, 5, 7, 6), (1, 0, 0)), ((0, 2, 3, 1), (-1, 0, 0)), ((2, 6, 7, 3), (0, 1, 0)),
         ((0, 1, 5, 4), (0, -1, 0)), ((1, 3, 7, 5), (0, 0, 1)), ((0, 4, 6, 2), (0, 0, -1))]

def person(pos, yaw=0.0, shirt=(230, 90, 80), pants=(60, 70, 110), skin=(255, 214, 170), hair=(70, 45, 30),
           arm_l=0.0, arm_r=0.0, leg=0.0, scale=1.0, face=True, lean=0.0):
    """Blocky person ~1.9 units tall. arm_l/arm_r: forward swing (rad, + = raise forward/up), leg: walk swing."""
    B = []; Ry = rot_y(yaw) @ rot_x(lean); p = np.asarray(pos, float); s = scale
    def add(local, size, col, R=np.eye(3), emit=0.0):
        B.append(Box(p + Ry @ (np.asarray(local, float) * s), np.asarray(size, float) * s, col, Ry @ R, emit=emit))
    for side, sw in ((-1, leg), (1, -leg)):                      # legs pivot at hip (y=0.85)
        hip = np.array([0.19 * side, 0.85, 0]); R = rot_x(sw); add(hip + R @ np.array([0, -0.42, 0]), (0.34, 0.85, 0.36), pants, R)
    add((0, 1.25, 0), (0.78, 0.8, 0.42), shirt)
    for side, a in ((-1, arm_l), (1, arm_r)):                    # arms pivot at shoulder
        sh = np.array([0.56 * side, 1.58, 0]); R = rot_x(-a); add(sh + R @ np.array([0, -0.38, 0]), (0.3, 0.8, 0.34), shirt if abs(a) < 9 else shirt, R)
        add(sh + R @ np.array([0, -0.86, 0]), (0.28, 0.18, 0.3), skin, R)
    add((0, 1.93, 0), (0.62, 0.6, 0.6), skin)
    add((0, 2.25, -0.03), (0.66, 0.12, 0.66), hair)
    if face:
        for side in (-1, 1): add((0.14 * side, 1.98, 0.305), (0.09, 0.13, 0.02), (30, 30, 40))
        add((0, 1.80, 0.305), (0.2, 0.045, 0.02), (150, 60, 60))
    return B

class Cam:
    def __init__(s, pos, target, fov=55):
        s.pos = np.asarray(pos, float); f = nrm(np.asarray(target, float) - s.pos); r = nrm(np.cross(f, (0, 1, 0))); u = np.cross(r, f)
        s.M = np.stack([r, u, f]); s.fov = fov
    def proj(s, P, W, H):
        d = (np.asarray(P, float) - s.pos) @ s.M.T; fpx = (H / 2) / np.tan(np.radians(s.fov) / 2)
        z = d[..., 2]; zz = np.maximum(z, 1e-3)
        return np.stack([W / 2 + fpx * d[..., 0] / zz, H / 2 - fpx * d[..., 1] / zz], -1), z

def render(boxes, cam, W, H, sun=(0.55, 0.75, 0.35), sky=((120, 175, 235), (215, 232, 250)), ground=(118, 170, 96),
           tint=(1.0, 1.0, 1.0), fog=(215, 232, 250), fog_d=(45, 120), amb=0.55, ss=2, shadow_from=None, shadow_k=0.42,
           extra_shadows=(), transparent=False, wrap=0.0, sky_img=None, depth_out=None):
    """shadow_from: optional list of boxes whose shadows are drawn instead of the visible boxes' shadows (the twist)."""
    w, h = W * ss, H * ss; L = nrm(sun); tint = np.asarray(tint)
    top, bot = np.array(sky[0], float), np.array(sky[1], float)
    g = np.linspace(0, 1, h)[:, None]; skyimg = (top * (1 - g) + bot * g)[:, None, :].repeat(w, 1)
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)) if transparent else Image.fromarray(np.clip(skyimg * tint, 0, 255).astype(np.uint8))
    if sky_img is not None and not transparent: img = sky_img.convert('RGB').resize((w, h), Image.BILINEAR)   # e.g. a starry night sky
    d = ImageDraw.Draw(img)
    dimg = Image.new('F', (w, h), 1e9) if depth_out is not None else None; dd = ImageDraw.Draw(dimg) if dimg is not None else None   # painter-order depth map
    fogc = np.asarray(fog, float) * tint
    def shade(col, n, cen, emit=0.0, spec=0.0):
        dist = np.linalg.norm(cen - cam.pos); k = np.clip((dist - fog_d[0]) / (fog_d[1] - fog_d[0]), 0, 1)
        nl = float(np.dot(n, L)); nl = (nl + wrap) / (1 + wrap)
        c = np.asarray(col) * (amb + (1 - amb) * max(0.0, nl)) * tint
        c = c * (1 - emit) + np.asarray(col) * emit
        if spec:                                           # smooth-plastic highlight (Blinn)
            hv = L + (cam.pos - cen) / (dist + 1e-9); hv = hv / (np.linalg.norm(hv) + 1e-9)
            c = c + 255 * spec * max(0.0, float(np.dot(n, hv))) ** 18 * tint
        c = c * (1 - k) + fogc * k; return tuple(int(v) for v in np.clip(c, 0, 255))
    # ground: tiles far -> near
    T = 4.0; xs = np.arange(-60, 60, T) if not transparent else []; zs = np.arange(-60, 60, T); tiles = []
    for x in xs:
        for z in zs:
            P = np.array([[x, 0, z], [x + T, 0, z], [x + T, 0, z + T], [x, 0, z + T]]); sc = clip_proj(cam, P, w, h)
            if sc is None: continue
            tiles.append((float((P.mean(0) - cam.pos) @ cam.M[2]), sc, P.mean(0)))
    for dep, sc, cen in sorted(tiles, key=lambda t: -t[0]):
        d.polygon([tuple(p) for p in sc], fill=shade(ground, np.array([0, 1, 0]), cen))
        if dd is not None: dd.polygon([tuple(p) for p in sc], fill=float(dep))
    # flat ground decals (road etc.): boxes with h[1] < 0.03 drawn before shadows
    flat = [b for b in boxes if not isinstance(b, Poly) and b.h[1] < 0.03 and b.c[1] < 0.06]; solid = [b for b in boxes if isinstance(b, Poly) or not (b.h[1] < 0.03 and b.c[1] < 0.06)]
    def faces_of(bs):
        out = []
        for b in bs:
            if isinstance(b, Poly):
                if np.dot(b.n, cam.pos - b.c) <= 0: continue
                sc = clip_proj(cam, b.v, w, h)
                if sc is None: continue
                out.append((float((b.c - cam.pos) @ cam.M[2]) - b.bias, sc, shade(b.col, b.n, b.c, b.emit, b.spec), False, float((b.c - cam.pos) @ cam.M[2]))); continue
            C = b.corners()
            for idx, n in FACES:
                nw = b.R @ np.array(n, float); cen = C[list(idx)].mean(0)
                if np.dot(nw, cam.pos - cen) <= 0: continue
                sc = clip_proj(cam, C[list(idx)], w, h)
                if sc is None: continue
                bias = b.bias
                out.append((float((cen - cam.pos) @ cam.M[2]) - bias, sc, shade(b.col, nw, cen, b.emit, b.spec), True, float((cen - cam.pos) @ cam.M[2])))
        return out
    for _k, sc, col, _o, dep in sorted(faces_of(flat), key=lambda t: -t[0]):
        d.polygon([tuple(p) for p in sc], fill=col)
        if dd is not None: dd.polygon([tuple(p) for p in sc], fill=dep)              # true depth, not the sort key
    # shadows on the ground
    if transparent:
        for _, sc, col, ol, _dep in sorted(faces_of(solid), key=lambda t: -t[0]):
            d.polygon([tuple(p) for p in sc], fill=col, outline=tuple(int(c * 0.82) for c in col) if ol else col, width=ss if ol else 1)
        return img.resize((W, H), Image.LANCZOS)
    mask = Image.new('L', (w, h), 0); md = ImageDraw.Draw(mask)
    for b in list(shadow_from if shadow_from is not None else [b for b in solid if b.shadow]) + list(extra_shadows):
        C = b.corners(); P = C - np.outer(C[:, 1], L / L[1]); P[:, 1] = 0.005
        pts = np.vstack([P, C[C[:, 1] < 0.05] * [1, 0, 1]]) if (C[:, 1] < 0.05).any() else P
        hull = _hull(pts[:, [0, 2]]); Q = np.array([[x, 0.005, z] for x, z in hull]); sc = clip_proj(cam, Q, w, h)
        if sc is None: continue
        md.polygon([tuple(p) for p in sc], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(ss * 1.5)); a = np.asarray(mask, float)[..., None] / 255 * shadow_k
    img = Image.fromarray((np.asarray(img, float) * (1 - a) * (1 - a * 0.1 * np.array([1, 0.6, 0]))).astype(np.uint8)); d = ImageDraw.Draw(img)
    for _k, sc, col, ol, dep in sorted(faces_of(solid), key=lambda t: -t[0]):
        d.polygon([tuple(p) for p in sc], fill=col, outline=tuple(int(c * 0.82) for c in col) if ol else col, width=ss if ol else 1)
        if dd is not None: dd.polygon([tuple(p) for p in sc], fill=dep)
    if depth_out is not None: depth_out.append(np.asarray(dimg.resize((W, H), Image.NEAREST), np.float32))
    return img.resize((W, H), Image.LANCZOS)

def clip_proj(cam, P, W, H, near=0.15):
    """Clip a 3D polygon against the camera's near plane, then project. None if fully behind."""
    D = (np.asarray(P, float) - cam.pos) @ cam.M.T; out = []
    for i in range(len(D)):
        a, b = D[i], D[(i + 1) % len(D)]
        if a[2] >= near: out.append(a)
        if (a[2] >= near) != (b[2] >= near):
            t = (near - a[2]) / (b[2] - a[2]); out.append(a + (b - a) * t)
    if len(out) < 3: return None
    out = np.array(out); fpx = (H / 2) / np.tan(np.radians(cam.fov) / 2)
    return np.stack([W / 2 + fpx * out[:, 0] / out[:, 2], H / 2 - fpx * out[:, 1] / out[:, 2]], -1)

def _hull(P):
    P = sorted(map(tuple, P))
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
