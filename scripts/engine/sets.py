"""Buildings, streets, props, vehicles, signs, weather and crowds: a small city kit.
Every set is a list of boxes plus a 'ground' colour and a 'sky' preset name."""
import math, json, random
import numpy as np
from PIL import Image, ImageDraw
from .blocky import Box, Poly, rbox, rot_x, rot_y, rot_z, nrm
from .look import V, cl
from .people import char, SKIN

def B(x, y, z, sx, sy, sz, col, R=None, **kw): return Box(np.array([x, y, z], float), np.array([sx, sy, sz], float), col, R, **kw)
def P(x, y, z, v, n, col, **kw): return Poly(np.asarray(v, float) + np.array([x, y, z], float), n, col, **kw)

def _seed(*a): return abs(hash(repr(a))) % 100000

def building(w, h, d, col, roof=None, win_col=(200, 225, 255), style='flat', z=0):
    """A building with windows, optional roof, AC unit, sign board. Returns a list of boxes."""
    B = []
    B.append(Box((0, h / 2, z), (w, h, d), col))
    if roof is None: roof = tuple(int(v * 0.7) for v in col)
    B.append(Box((0, h + 0.12, z), (w + 0.2, 0.24, d + 0.2), roof))
    if style == 'flat':
        for iy in range(1, int(h / 1.4)):
            for ix in range(-int(w / 1.4), int(w / 1.4) + 1):
                B.append(Box((ix * 1.35, iy * 1.3 + 0.4, z + d / 2 + 0.05), (0.85, 1.0, 0.12), win_col, emit=0.25))
    elif style == 'tower':
        for iy in range(1, int(h / 1.2)):
            for ix in range(-int(w / 1.2), int(w / 1.2) + 1):
                B.append(Box((ix * 1.1, iy * 1.15 + 0.4, z + d / 2 + 0.05), (0.7, 0.8, 0.12), win_col, emit=0.25))
    B.append(Box((w / 2 - 0.3, h + 0.4, z), (0.6, 0.6, 0.6), (180, 190, 205)))
    return B

def street(x0, z0, w, l, col=(60, 60, 70)):
    B = []
    B.append(Box((x0, 0.05, z0), (w, 0.1, l), col))
    for i in range(int(l / 2)):
        B.append(Box((x0, 0.12, z0 - l / 2 + i * 2 + 0.5), (0.6, 0.02, 1.0), (240, 220, 80)))
    return B

def sidewalk(x0, z0, w, l, col=(160, 160, 170)):
    B = []
    B.append(Box((x0, 0.08, z0), (w, 0.16, l), col))
    return B

def lamp(x, z, h=3.6, col=(70, 70, 80)):
    B = []
    B.append(Box((x, h / 2, z), (0.18, h, 0.18), col))
    B.append(Box((x, h + 0.1, z), (0.9, 0.18, 0.9), (240, 220, 140)))
    B.append(Box((x, h + 0.4, z), (0.3, 0.3, 0.3), (255, 240, 180), emit=0.9))
    return B

def bench(x, z, yaw=0):
    B = []
    R = rot_y(yaw)
    B.append(Box((x, 0.35, z), (1.8, 0.12, 0.6), (120, 90, 60), R))
    for sd in (-1, 1): B.append(Box((x + sd * 0.75, 0.17, z), (0.1, 0.34, 0.6), (120, 90, 60), R))
    B.append(Box((x, 0.6, z - 0.25), (1.8, 0.6, 0.12), (120, 90, 60), R))
    return B

def sign(x, z, txt, col=(240, 80, 80), w=2.4, h=1.2):
    B = []
    B.append(Box((x, 1.6, z), (0.18, 3.2, 0.18), (80, 80, 80)))
    B.append(Box((x, 3.2, z), (w, h, 0.18), col))
    return B

def market_stall(x, z, col=(200, 120, 60), yaw=0):
    B = []
    R = rot_y(yaw)
    B.append(Box((x, 0.08, z), (2.4, 0.16, 1.6), (160, 120, 90), R))
    B.append(Box((x, 1.2, z), (2.4, 0.12, 1.6), col, R))
    for sd in (-1, 1):
        B.append(Box((x + sd * 1.0, 0.6, z + 0.7), (0.12, 1.2, 0.12), (80, 60, 40), R))
        B.append(Box((x + sd * 1.0, 0.6, z - 0.7), (0.12, 1.2, 0.12), (80, 60, 40), R))
    for k in range(3): B.append(Box((x - 0.6 + k * 0.6, 0.3, z + 0.1), (0.5, 0.4, 0.5), (220, 180, 80), R))
    return B

def crowd(n, center, radius, seed=0):
    rng = random.Random(seed)
    out = []
    for i in range(n):
        a = rng.random() * 6.28; r = rng.random() * radius
        x = center[0] + math.cos(a) * r; z = center[2] + math.sin(a) * r
        body = rng.choice([(220, 90, 80), (80, 150, 230), (90, 200, 110), (180, 120, 200), (240, 200, 90), (120, 120, 130)])
        hair = rng.choice([(70, 45, 30), (220, 200, 120), (40, 40, 45), (180, 90, 60), (100, 180, 220)])
        style = rng.choice(['short', 'bun', 'cap', 'spiky'])
        yaw = rng.random() * 6.28
        polys, decals = char((x, 0, z), yaw=yaw, shirt=body, pants=(50, 56, 80), hair=hair, style=style, expr='smile', s=0.85)
        out.append((polys, decals))
    return out

def tree(x, z, h=3.0, col=(60, 120, 60)):
    B = []
    B.append(Box((x, h / 3, z), (0.25, h * 0.66, 0.25), (90, 60, 40)))
    B.append(Box((x, h, z), (h * 0.9, h * 0.6, h * 0.9), col))
    return B

def car(x, z, yaw=0, col=(200, 60, 60)):
    B = []
    R = rot_y(yaw)
    B.append(Box((x, 0.4, z), (2.0, 0.5, 1.0), col, R))
    B.append(Box((x, 0.9, z - 0.1), (1.4, 0.4, 0.7), (180, 220, 240), R))
    for sx in (-1, 1):
        for sz in (-1, 1):
            B.append(Box((x + sx * 0.7, 0.15, z + sz * 0.45), (0.4, 0.3, 0.4), (40, 40, 40), R))
    return B

def rooftop_props(x, z):
    B = []
    B.append(Box((x, 0.1, z), (1.5, 0.2, 1.5), (120, 120, 130)))
    B.append(Box((x + 0.5, 0.4, z + 0.2), (0.6, 0.6, 0.6), (180, 190, 200)))
    return B

def city_wide(cam_pos, sky='day'):
    """A whole city block: buildings, street, cars, lamps, crowd."""
    out = []
    for i in range(-3, 4):
        for j in range(-2, 3):
            h = 4 + (i * 3 + j * 7) % 6
            col = (120 + (i + 3) * 15, 130 + (j + 2) * 12, 150)
            out += [B(i * 6, h / 2, j * 6, 4.5, h, 4.5, col)]
    out += street(0, 0, 8, 40)
    out += sidewalk(4.5, 0, 2, 40)
    out += sidewalk(-4.5, 0, 2, 40)
    for i in range(5):
        out += lamp(i * 4 - 8, 3)
    out += car(6, 2, yaw=0.3, col=(200, 60, 60))
    out += car(-6, -2, yaw=-0.2, col=(60, 120, 200))
    return out

# ---------- story helpers ----------
def make_shot(name, cam, boxes, decals=None, sky='day', ground=(118, 184, 98), t=0, dur=4.0, caps=None, hot=None, rain=False, shake=0, impact=None, speed=0, bloom=0.2, vig=0.14):
    """A shot descriptor. The render engine turns it into frames."""
    return dict(name=name, cam=cam, boxes=boxes, decals=decals or [], sky=sky, ground=ground, t=t, dur=dur, caps=caps or [], hot=hot or set(), rain=rain, shake=shake, impact=impact, speed=speed, bloom=bloom, vig=vig)
