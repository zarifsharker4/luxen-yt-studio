"""The sets: cut-away bedroom, night/day street of houses, cut-away apartment block, bus stop, schoolyard.
Each set gives its boxes, named slots where people stand/sit/sleep, and camera presets."""
import math
import numpy as np
from .blocky import Box, rot_x, rot_y
from .look import V

PAL = [(236, 170, 150), (245, 214, 140), (160, 200, 220), (200, 175, 230), (240, 190, 200), (170, 215, 175), (238, 228, 205)]
WIN_ON = (255, 205, 120); WIN_OFF = (36, 44, 74)
def tree(x, z, s=1.0):
    return [Box((x, 1.0 * s, z), (0.4 * s, 2.0 * s, 0.4 * s), (100, 72, 54)), Box((x, 2.8 * s, z), (2.0 * s, 1.8 * s, 2.0 * s), (46, 120, 70)), Box((x + 0.2, 3.7 * s, z + 0.1), (1.3 * s, 1.0 * s, 1.3 * s), (60, 140, 80))]
def lamp(x, z, h=4.4):
    return [Box((x, h / 2, z), (0.2, h, 0.2), (60, 64, 72)), Box((x, h, z), (0.6, 0.25, 0.6), (60, 64, 72)), Box((x, h - 0.18, z), (0.42, 0.12, 0.42), (255, 230, 160), emit=1.0)]
def house(cx, cz, facing, col, lit=1.0):
    Ry = rot_y(math.pi / 2 if facing > 0 else -math.pi / 2); c = V(cx, 0, cz); out = []
    def add(local, size, colr, R=np.eye(3), emit=0.0): out.append(Box(c + Ry @ V(*local), size, colr, Ry @ R, emit=emit))
    roof = tuple(int(v * 0.62) for v in col[::-1]); pitch = 0.62; Lr = 2.5 / math.cos(pitch) + 0.45
    add((0, 2.0, 0), (6.0, 4.0, 5.0), col); add((0, 4.45, 0), (5.9, 0.9, 3.4), col); add((0, 5.05, 0), (5.9, 0.5, 1.6), col)
    for sg in (1, -1): add((0, 4.0 + 1.25 * math.tan(pitch) - 0.05, sg * 1.25), (6.7, 0.28, Lr), roof, rot_x(sg * pitch))
    add((1.6, 1.1, 2.52), (1.1, 2.2, 0.08), (120, 80, 60))
    wc = tuple(int(WIN_OFF[i] + (WIN_ON[i] - WIN_OFF[i]) * lit) for i in range(3))
    for wx in (-1.75, -0.05): add((wx, 2.45, 2.53), (1.2, 1.3, 0.08), wc, emit=0.95 * lit)
    add((-0.2, 4.75, 1.55), (0.9, 0.8, 0.08), wc, emit=0.95 * lit); add((-1.8, 5.8, -0.8), (0.6, 1.5, 0.6), (150, 80, 70))
    return out
HZ = list(range(14, -64, -9))

# ---------- bedroom ----------
HEAD_BED = V(-1.5, 1.28, -1.6)
def bedroom(wall=(150, 170, 220), lamp_on=True, poster=(240, 120, 120), win=(70, 96, 180), blanket=(110, 140, 210), blanket_x0=-1.2):
    B = [Box((0, -0.1, -1.0), (9, 0.2, 6.5), (150, 108, 78)), Box((0, 0.02, -1.0), (9, 0.04, 6.5), (162, 118, 86), shadow=False),
         Box((0, 3.2, -3.1), (11, 6.6, 0.2), wall), Box((-4.4, 3.2, -1.0), (0.2, 6.6, 6.4), tuple(int(c * 0.92) for c in wall)),
         Box((0, 6.4, -1.0), (11, 0.2, 6.6), tuple(int(c * 0.86) for c in wall), shadow=False),
         Box((1.9, 2.4, -2.97), (1.4, 1.3, 0.06), win, emit=0.35), Box((1.9, 2.4, -2.94), (0.08, 1.3, 0.04), (240, 240, 245)), Box((1.9, 2.4, -2.94), (1.4, 0.08, 0.04), (240, 240, 245)),
         Box((-1.4, 2.55, -2.97), (0.9, 1.2, 0.05), poster), Box((-1.4, 2.7, -2.95), (0.5, 0.4, 0.04), (255, 240, 200)),
         Box((-0.6, 0.38, -1.6), (2.9, 0.5, 1.6), (150, 100, 70)), Box((-2.0, 0.85, -1.6), (0.16, 1.5, 1.6), (130, 86, 60)),
         Box((-0.6, 0.73, -1.6), (2.7, 0.18, 1.5), (245, 245, 250)), Box((-1.5, 0.9, -1.6), (0.55, 0.2, 1.1), (255, 255, 255)),
         Box((1.35, 0.42, -2.3), (0.75, 0.84, 0.65), (170, 120, 90)), Box((1.35, 0.98, -2.3), (0.3, 0.28, 0.3), (255, 220, 150), emit=0.9 if lamp_on else 0.0),
         Box((0.2, 0.025, -0.3), (2.4, 0.03, 1.6), (120, 160, 220), shadow=False)]
    B += [Box(((blanket_x0 + 0.75) / 2, 0.98, -1.6), (0.75 - blanket_x0, 0.34, 1.52), tuple(blanket), bias=0.6), Box((blanket_x0 + 0.1, 1.16, -1.6), (0.22, 0.04, 1.53), (245, 245, 250), bias=0.7)]
    return B

# ---------- street ----------
def street(lights=lambda side, i: 1.0):
    B = [Box((0, 0.01, -20), (8, 0.02, 160), (44, 46, 58))]
    for z in np.arange(-80, 40, 5): B.append(Box((0, 0.012, z), (0.22, 0.02, 2.4), (200, 196, 170)))
    for xs in (-5.2, 5.2): B.append(Box((xs, 0.014, -20), (2.4, 0.02, 160), (150, 146, 140), shadow=False))
    for side in (-1, 1):
        for i, z in enumerate(HZ):
            B += house(side * 11.0, z, -side, PAL[(i * 3 + (side > 0) * 2) % len(PAL)], lights(side, i))
            if i % 2 == 0: B += tree(side * 7.4, z - 4.5, 0.9)
        for z in range(10, -64, -14): B += lamp(side * 6.1, z)
    return B

# ---------- apartment block (2 columns x 3 floors, cut away) ----------
COLS = (-2.75, 2.75); FLOORS = (0.0, 3.4, 6.8); RW = 5.2
WALLS = [(170, 190, 230), (230, 190, 200), (190, 220, 190), (235, 215, 170), (200, 185, 230), (180, 215, 225)]
NEIGHBOURS = [((235, 120, 90), (90, 60, 40), 'short'), ((90, 170, 240), (60, 40, 30), 'spiky'), ((120, 200, 120), (30, 30, 34), 'long'),
              ((240, 200, 80), (200, 120, 60), 'bun'), ((200, 120, 220), (240, 220, 150), 'long'), ((250, 250, 250), (110, 70, 50), 'short')]
def room_off(ci, fi): return V(COLS[ci] + 0.3, FLOORS[fi] + 0.2, -0.8)
def apt_head(ci, fi): return room_off(ci, fi) + V(-1.3, 1.17, -1.6)
def apartment(lit_room=(0, 1)):
    B = []; ext = (176, 160, 150)
    for fy in FLOORS + (10.2,): B.append(Box((0, fy + 0.06, -2.0), (11.6, 0.26, 4.4), ext))
    for x in (-5.65, 5.65): B.append(Box((x, 5.2, -2.0), (0.5, 10.6, 4.4), ext))
    B.append(Box((0, 10.6, -2.0), (11.9, 0.6, 4.6), (150, 136, 128))); B.append(Box((0, 5.2, -2.0), (0.3, 10.4, 4.0), ext))
    for ci, cx in enumerate(COLS):
        for fi, fy in enumerate(FLOORS):
            o = room_off(ci, fi)
            B.append(Box((cx, fy + 1.75, -4.05), (RW, 3.3, 0.12), WALLS[ci * 3 + fi], shadow=False)); B.append(Box((cx, fy + 0.2, -2.0), (RW, 0.04, 3.9), (150, 110, 80), shadow=False))
            B.append(Box((cx + 1.45, fy + 2.15, -3.96), (1.2, 1.1, 0.06), (70, 96, 180), emit=0.35))
            B += [Box(o + V(-0.48, 0.38, -1.6), (2.4, 0.5, 1.5), (150, 100, 70)), Box(o + V(-1.62, 0.85, -1.6), (0.14, 1.4, 1.5), (130, 86, 60)),
                  Box(o + V(-0.48, 0.72, -1.6), (2.25, 0.16, 1.42), (245, 245, 250)), Box(o + V(-1.3, 0.88, -1.6), (0.45, 0.18, 1.0), (255, 255, 255)),
                  Box(o + V(1.25, 0.42, -2.3), (0.6, 0.8, 0.55), (170, 120, 90)), Box(o + V(1.25, 0.95, -2.3), (0.24, 0.22, 0.24), (255, 220, 150), emit=0.8 if (ci, fi) == tuple(lit_room) else 0.0)]
    B += [Box((0, 0.014, 3.0), (30, 0.02, 3.0), (150, 146, 140), shadow=False), Box((0, 0.01, 7.5), (60, 0.02, 6), (44, 46, 58))] + tree(-8.4, -1.0, 1.2) + tree(8.6, -0.5, 1.1) + lamp(6.8, 2.2)
    return B
def apt_blanket(ci, fi, awake=False):
    o = room_off(ci, fi); bc = WALLS[(ci * 3 + fi + 2) % 6]; col = (bc[0] - 40, bc[1] - 50, bc[2] - 30)
    return [Box(o + (V(0.05, 0.92, -1.6) if awake else V(-0.12, 0.92, -1.6)), (1.35, 0.3, 1.44) if awake else (1.7, 0.3, 1.44), col, bias=0.6)]

# ---------- bus stop ----------
SIGN_AT = V(1.0, 2.8, -1.62)
def busstop():
    B = [Box((0, 0.01, 2.5), (40, 0.02, 4), (44, 46, 58)), Box((0, 0.014, -1.0), (40, 0.02, 4.4), (150, 146, 140), shadow=False),
         Box((0, 0.52, -1.0), (2.6, 0.1, 0.62), (150, 100, 70)), Box((0, 0.95, -1.33), (2.6, 0.62, 0.08), (150, 100, 70)),
         Box((-1.1, 0.25, -1.0), (0.12, 0.5, 0.5), (70, 70, 80)), Box((1.1, 0.25, -1.0), (0.12, 0.5, 0.5), (70, 70, 80)),
         Box((1.65, 1.5, -1.6), (0.1, 3.0, 0.1), (90, 94, 104)), Box(SIGN_AT, (1.5, 1.05, 0.06), (255, 255, 255))]
    return B + lamp(-2.6, -1.8, 4.2) + tree(-4.5, -4.0) + [Box((0, 2.0, -6.0), (14, 4.0, 0.4), (120, 110, 150))]

# ---------- schoolyard ----------
SCHOOL_SIGN_AT = V(0, 3.0, -5.36)
def school():
    B = [Box((0, 0.012, 0), (30, 0.02, 16), (196, 190, 178), shadow=False), Box((0, 3.0, -6.0), (16, 6.0, 1.2), (190, 90, 70)), Box((0, 6.15, -6.0), (16.4, 0.3, 1.5), (230, 226, 220)),
         Box((0, 1.25, -5.37), (1.8, 2.5, 0.08), (90, 60, 50)), Box((0, 3.0, -5.36), (3.3, 0.9, 0.06), (255, 255, 255))]
    for x in (-6, -3.6, 3.6, 6):
        for y in (1.7, 4.3): B.append(Box((x, y, -5.37), (1.6, 1.3, 0.08), (150, 200, 235)))
    return B + tree(-7.5, -3.0, 1.1) + tree(7.8, -2.6, 1.0)

# ---------- custom composable set & props ----------
def _prop(kind, pos=(0, 0, 0), yaw=0.0, s=1.0, col=None):
    Ry = rot_y(yaw); c = V(*pos); out = []
    def add(local, size, colr, R=np.eye(3), emit=0.0, shadow=True):
        out.append(Box(c + Ry @ (V(*local) * s), V(*size) * s, colr, Ry @ R, shadow=shadow, emit=emit))
    col = tuple(col) if col else None
    if kind == 'locker':
        mc = col or (92, 136, 188); dk = tuple(int(v * 0.72) for v in mc)
        add((0, 1.15, 0), (0.85, 2.3, 0.55), mc)
        add((0, 1.85, 0.28), (0.55, 0.08, 0.02), dk); add((0, 1.72, 0.28), (0.55, 0.08, 0.02), dk)
        add((0.30, 1.15, 0.29), (0.06, 0.24, 0.04), (210, 215, 222))
    elif kind == 'desk':
        wc = col or (175, 128, 86); mc = (68, 72, 82)
        add((0, 0.78, 0), (1.35, 0.1, 0.78), wc)
        for sx in (-0.58, 0.58):
            for sz in (-0.30, 0.30): add((sx, 0.38, sz), (0.08, 0.76, 0.08), mc)
    elif kind == 'chair':
        wc = col or (165, 118, 78); mc = (68, 72, 82)
        add((0, 0.45, 0), (0.58, 0.08, 0.56), wc); add((0, 0.85, -0.24), (0.58, 0.72, 0.08), wc)
        for sx in (-0.23, 0.23):
            for sz in (-0.22, 0.22): add((sx, 0.22, sz), (0.06, 0.44, 0.06), mc)
    elif kind == 'table':
        wc = col or (168, 116, 76)
        add((0, 0.82, 0), (2.2, 0.12, 1.1), wc)
        for sx in (-0.95, 0.95):
            for sz in (-0.42, 0.42): add((sx, 0.40, sz), (0.12, 0.80, 0.12), tuple(int(v * 0.82) for v in wc))
    elif kind == 'counter':
        mc = col or (195, 150, 108)
        add((0, 0.55, 0), (3.2, 1.1, 0.95), mc); add((0, 1.13, 0.04), (3.35, 0.1, 1.05), (242, 240, 234))
    elif kind == 'chalkboard':
        fc = col or (145, 100, 62)
        add((0, 2.2, 0), (3.8, 1.75, 0.08), (44, 86, 62))
        add((0, 3.1, 0.02), (3.95, 0.1, 0.12), fc); add((0, 1.3, 0.04), (3.95, 0.12, 0.18), fc)
        for sx in (-1.92, 1.92): add((sx, 2.2, 0.02), (0.1, 1.85, 0.12), fc)
    elif kind == 'podium':
        wc = col or (132, 86, 56)
        add((0, 0.62, 0), (0.85, 1.24, 0.68), wc); add((0, 1.28, 0.05), (1.0, 0.12, 0.82), tuple(int(v * 0.85) for v in wc))
    elif kind == 'shelf':
        wc = col or (156, 108, 72)
        add((0, 1.2, -0.18), (1.6, 2.4, 0.06), tuple(int(v * 0.82) for v in wc))
        for sx in (-0.76, 0.76): add((sx, 1.2, 0), (0.08, 2.4, 0.42), wc)
        for sy in (0.15, 0.85, 1.55, 2.25): add((0, sy, 0), (1.6, 0.08, 0.42), wc)
    elif kind == 'bench':
        wc = col or (155, 104, 70)
        add((0, 0.50, 0), (2.4, 0.1, 0.62), wc); add((0, 0.92, -0.28), (2.4, 0.58, 0.08), wc)
        for sx in (-1.0, 1.0): add((sx, 0.24, 0), (0.12, 0.48, 0.5), (65, 68, 76))
    elif kind == 'door':
        dc = col or (130, 84, 58)
        add((0, 1.25, 0), (1.35, 2.5, 0.12), dc); add((0.46, 1.18, 0.09), (0.1, 0.1, 0.08), (235, 200, 95))
    elif kind == 'window':
        wc = col or (165, 218, 250)
        add((0, 2.1, 0), (1.8, 1.4, 0.08), wc, emit=0.35)
        add((0, 2.1, 0.05), (0.09, 1.45, 0.05), (242, 244, 248)); add((0, 2.1, 0.05), (1.85, 0.09, 0.05), (242, 244, 248))
    elif kind == 'plant':
        add((0, 0.3, 0), (0.48, 0.6, 0.48), col or (186, 104, 72))
        add((0, 0.85, 0), (0.72, 0.65, 0.72), (56, 148, 78))
    elif kind == 'tree':
        return tree(pos[0], pos[2], s)
    elif kind == 'lamp':
        return lamp(pos[0], pos[2], 4.4 * s)
    elif kind == 'pillar':
        add((0, 2.0, 0), (0.65, 4.0, 0.65), col or (215, 212, 204))
    elif kind == 'crate':
        add((0, 0.45, 0), (0.9, 0.9, 0.9), col or (175, 130, 82))
    elif kind == 'tv':
        add((0, 1.9, 0), (2.2, 1.3, 0.12), (34, 38, 46)); add((0, 1.9, 0.07), (2.0, 1.1, 0.03), col or (110, 195, 245), emit=0.65)
    elif kind == 'bars':
        for sx in (-1.2, -0.6, 0.0, 0.6, 1.2): add((sx, 1.8, 0), (0.1, 3.6, 0.1), col or (76, 80, 90))
        add((0, 3.5, 0), (2.7, 0.14, 0.14), col or (76, 80, 90))
    elif kind == 'townhouse':
        mc = col or (235, 198, 152); rf = tuple(int(v * 0.62) for v in mc); aw = (220, 72, 72)
        add((0, 3.0, 0), (4.6, 6.0, 3.8), mc); add((0, 6.25, 0), (4.9, 0.5, 4.1), rf)
        add((0, 1.15, 1.92), (1.1, 2.3, 0.08), (112, 74, 52))
        add((0, 2.55, 2.25), (2.2, 0.22, 0.85), aw, rot_x(0.28))
        for wx in (-1.3, 0.0, 1.3):
            for wy in (4.1, 5.2): add((wx, wy, 1.92), (0.85, 0.85, 0.08), (155, 212, 248), emit=0.25)
    elif kind == 'traffic_light':
        add((0, 2.6, 0), (0.22, 5.2, 0.22), (54, 58, 66))
        add((0, 4.4, 0.18), (0.68, 1.65, 0.45), (36, 38, 44))
        lit = col or (255, 58, 52)
        add((0, 4.88, 0.42), (0.36, 0.36, 0.06), lit, emit=1.0)
        add((0, 4.40, 0.42), (0.36, 0.36, 0.06), (72, 66, 40))
        add((0, 3.92, 0.42), (0.36, 0.36, 0.06), (38, 66, 46))
    elif kind == 'fountain':
        st = col or (214, 212, 206)
        add((0, 0.35, 0), (3.2, 0.7, 3.2), st); add((0, 0.62, 0), (2.7, 0.25, 2.7), (92, 186, 245), emit=0.18)
        add((0, 1.2, 0), (0.65, 1.4, 0.65), st); add((0, 1.95, 0), (1.45, 0.25, 1.45), st)
        add((0, 2.12, 0), (1.1, 0.12, 1.1), (118, 206, 255), emit=0.25)
    elif kind == 'bakery_case':
        wc = col or (186, 134, 88)
        add((0, 0.48, 0), (2.8, 0.96, 1.05), wc); add((0, 1.0, 0), (2.92, 0.08, 1.14), (246, 242, 234))
        add((0, 1.38, -0.35), (2.7, 0.72, 0.06), (205, 234, 248), emit=0.2)
        for ix, pc in enumerate([(245, 165, 185), (242, 202, 118), (168, 108, 72), (250, 236, 188)]):
            add((-0.95 + ix * 0.63, 1.18, 0.02), (0.42, 0.26, 0.42), pc)
    elif kind == 'register':
        add((0, 0.2, 0), (0.6, 0.36, 0.5), col or (52, 56, 66))
        add((0, 0.48, -0.05), (0.52, 0.26, 0.32), (38, 42, 50))
        add((0, 0.50, 0.12), (0.38, 0.14, 0.04), (120, 235, 155), emit=0.8)
    elif kind == 'sconce':
        add((0, 2.6, 0), (0.24, 0.45, 0.24), (82, 68, 56))
        add((0, 2.82, 0.12), (0.34, 0.32, 0.30), col or (255, 224, 152), emit=0.95)
    return out

def custom_set(opt=None):
    """Build a story-specific indoor, outdoor, or pure-white studio void set from JSON options."""
    opt = opt or {}; kind = opt.get('kind', 'indoor'); B = []
    if kind == 'void':
        B.append(Box((0, -0.1, -2), (40, 0.2, 40), (244, 246, 250), shadow=False))
    elif kind == 'indoor':
        fl = tuple(opt.get('floor', (198, 178, 152))); wl = tuple(opt.get('wall', (225, 232, 240)))
        wl2 = tuple(int(v * 0.92) for v in wl); trim = tuple(opt.get('trim', (245, 245, 248)))
        B += [Box((0, -0.1, -1.0), (16, 0.2, 12), fl, shadow=False),
              Box((0, 2.6, -4.2), (16, 5.4, 0.25), wl),
              Box((0, 0.18, -4.05), (16, 0.36, 0.08), trim),
              Box((-7.8, 2.6, -1.0), (0.25, 5.4, 12), wl2),
              Box((7.8, 2.6, -1.0), (0.25, 5.4, 12), wl2)]
    else:
        fl = tuple(opt.get('floor', (125, 182, 102)))
        B.append(Box((0, 0.01, -6), (60, 0.02, 60), fl, shadow=False))
        if opt.get('road'):
            B.append(Box((0, 0.014, 1.2), (50, 0.02, 5.0), (58, 62, 74), shadow=False))
            B.append(Box((0, 0.018, -3.2), (50, 0.02, 4.2), (186, 182, 175), shadow=False))
        if opt.get('crosswalk'):
            for sx in (-1.8, -0.9, 0.0, 0.9, 1.8):
                B.append(Box((sx, 0.020, 1.2), (0.48, 0.02, 3.4), (242, 244, 248), shadow=False))
    for pr in opt.get('props', []):
        B += _prop(pr.get('type', 'crate'), pr.get('pos', (0, 0, -2)), pr.get('yaw', 0.0), pr.get('scale', 1.0), pr.get('color'))
    for bx in opt.get('boxes', []):
        B.append(Box(bx['pos'], bx['size'], tuple(bx.get('color', (180, 180, 180))), emit=bx.get('emit', 0.0)))
    return B

# ---------- big city street, rooftop, market (with crowds, weather-ready) ----------
CROWD_COLORS = [((230, 90, 80), (40, 44, 60), (70, 50, 40)), ((80, 150, 230), (44, 48, 70), (30, 30, 34)), ((245, 200, 80), (60, 60, 80), (150, 90, 50)),
                ((100, 190, 120), (50, 54, 74), (60, 40, 30)), ((190, 110, 220), (40, 44, 64), (230, 210, 150)), ((240, 240, 245), (50, 54, 74), (120, 70, 40)),
                ((250, 150, 90), (46, 50, 70), (40, 30, 26))]
def _sky_building(x, z, w, h, d, col, seed=0, lit=0.5):
    """A tall block building with rows of lit windows."""
    B = [Box((x, h / 2, z), (w, h, d), col), Box((x, h + 0.15, z), (w * 1.04, 0.3, d * 1.04), tuple(int(v * 0.8) for v in col))]
    rng = np.random.default_rng(seed); cols = max(2, int(w / 1.35)); rows = max(2, int(h / 1.7))
    for r in range(rows):
        for c in range(cols):
            if rng.random() < lit:
                wx = x - w / 2 + (c + 0.5) * w / cols; wy = 1.1 + r * (h - 1.8) / rows
                B.append(Box((wx, wy, z + d / 2 + 0.03), (0.55, 0.78, 0.06), (255, 214, 130), emit=0.9))
    return B
def _walker(x, z, shirt, pants, hair=(60, 40, 30), skin=(255, 214, 170), yaw=0.0, s=1.0):
    """A small background person (crowd) built from boxes."""
    B = []
    for sd in (-1, 1):
        B.append(Box((x + sd * 0.17 * s, 0.30 * s, z), (0.28 * s, 0.60 * s, 0.30 * s), pants))
        B.append(Box((x + sd * 0.46 * s, 0.86 * s, z), (0.25 * s, 0.58 * s, 0.30 * s), shirt))
    B.append(Box((x, 0.90 * s, z), (0.64 * s, 0.64 * s, 0.36 * s), shirt))
    B.append(Box((x, 1.42 * s, z), (0.44 * s, 0.44 * s, 0.44 * s), skin))
    B.append(Box((x, 1.58 * s, z - 0.02 * s), (0.47 * s, 0.17 * s, 0.47 * s), hair))
    return B
def _car(x, z, col):
    return [Box((x, 0.55, z), (1.8, 0.7, 3.6), col), Box((x, 1.08, z - 0.2), (1.5, 0.55, 1.9), (130, 190, 235), emit=0.3),
            Box((x, 0.62, z + 1.82), (1.2, 0.18, 0.08), (255, 240, 190), emit=0.85), Box((x, 0.62, z - 1.82), (1.2, 0.16, 0.08), (230, 50, 50), emit=0.7)] + \
           [Box((x + sx, 0.2, z + sz), (0.22, 0.4, 0.72), (26, 26, 30)) for sx in (-0.72, 0.72) for sz in (-1.1, 1.1)]
def city():
    """Wide city street: tall buildings and shop fronts on both sides, cars, lamps, trees, a crowd on the sidewalks, skyline at the end."""
    B = [Box((0, 0.01, -20), (9.0, 0.02, 150), (48, 50, 62))]
    for z in np.arange(-78, 16, 6): B.append(Box((0, 0.014, z), (0.24, 0.02, 2.6), (214, 210, 180)))
    for xs in (-6.4, 6.4):
        B.append(Box((xs, 0.02, -20), (4.2, 0.04, 150), (158, 154, 148), shadow=False))
        B.append(Box((xs - np.sign(xs) * 1.9, 0.09, -20), (0.22, 0.16, 150), (128, 124, 120), shadow=False))
    rng = np.random.default_rng(11)
    for side in (-1, 1):
        for i, z in enumerate(np.arange(10, -66, -9)):
            h = 11 + (i * 7 + (side > 0) * 5) % 14
            col = [(196, 150, 130), (140, 160, 190), (180, 176, 150), (150, 130, 170), (200, 176, 140)][(i + (side > 0)) % 5]
            B += _sky_building(side * (12.4 + rng.uniform(0, 1.2)), z, 6.4, h, 7.0, col, seed=i * 5 + (side > 0), lit=0.45)
            B.append(Box((side * 8.75, 1.5, z + 1.0), (0.3, 2.6, 3.6), (70, 86, 120), emit=0.25))
            aw = [(230, 80, 70), (70, 150, 220), (245, 190, 70), (90, 190, 130), (220, 110, 200)][(i * 2 + (side > 0)) % 5]
            B.append(Box((side * 8.5, 3.12, z + 1.0), (1.3, 0.22, 4.0), aw))
        for z in range(6, -62, -14): B += lamp(side * 5.2, z, 5.4)
        for z in (-4, -24, -44): B += tree(side * 4.6, z, 1.0)
    for x, z, cc in [(-2.3, -4, (220, 70, 70)), (2.2, -11, (70, 130, 220)), (-2.2, -19, (250, 210, 90)), (2.4, -27, (240, 240, 245))]: B += _car(x, z, cc)
    for k, (x, z, yaw) in enumerate([(-4.6, 1.8, 0.2), (-4.9, -3.0, -0.1), (-4.5, -8.5, 0.3), (-4.5, -13.5, 0.0), (4.6, -1.2, 3.3), (4.9, -6.0, 3.0), (4.4, -12.0, 3.4), (4.8, -18.5, 3.1), (4.5, -24.0, 3.2)]):
        c = CROWD_COLORS[k % len(CROWD_COLORS)]; B += _walker(x, z, c[0], c[1], hair=c[2], yaw=yaw, s=0.92 + 0.06 * (k % 3))
    for k, (x, z, w_, h_) in enumerate([(-26, -74, 12, 30), (-12, -80, 14, 44), (4, -82, 12, 36), (20, -76, 14, 26), (34, -82, 12, 40)]):
        B += _sky_building(x, z, w_, h_, 10, (70 + 8 * k, 84 + 6 * k, 130 + 5 * k), seed=100 + k, lit=0.5)
    return B
def rooftop():
    """A roof at night: parapet, stair hut, water tower, AC units, red antenna, lower roofs and a tall skyline behind."""
    B = [Box((0, -0.1, 0), (14, 0.2, 9), (108, 112, 124)), Box((0, 0.04, 0), (13.6, 0.06, 8.6), (132, 136, 148), shadow=False),
         Box((0, 0.42, -4.3), (14, 0.7, 0.4), (150, 120, 100)), Box((-6.8, 0.42, 0), (0.4, 0.7, 9), (150, 120, 100)), Box((6.8, 0.42, 0), (0.4, 0.7, 9), (150, 120, 100)),
         Box((-4.6, 1.2, -2.6), (3.0, 2.4, 2.6), (176, 150, 130)), Box((-4.6, 2.5, -2.6), (3.3, 0.25, 2.9), (120, 100, 90)), Box((-4.0, 0.95, -1.26), (0.9, 1.9, 0.08), (110, 76, 56)),
         Box((4.8, 1.5, -2.3), (1.8, 1.1, 1.8), (140, 100, 70)), Box((4.8, 2.2, -2.3), (2.0, 0.16, 2.0), (100, 74, 54)),
         Box((2.4, 0.6, -3.0), (1.3, 0.7, 1.0), (170, 176, 184)), Box((2.4, 0.98, -3.0), (1.1, 0.06, 0.8), (90, 96, 104)),
         Box((5.9, 2.6, -3.5), (0.12, 5.2, 0.12), (70, 74, 84)), Box((5.9, 4.1, -3.5), (1.3, 0.08, 0.08), (70, 74, 84)), Box((5.9, 5.18, -3.5), (0.22, 0.22, 0.22), (255, 70, 70), emit=1.0)]
    for sx in (-0.7, 0.7):
        for sz in (-0.7, 0.7): B.append(Box((4.8 + sx, 0.55, -2.3 + sz), (0.14, 1.1, 0.14), (70, 60, 56)))
    for k, (x, z, w, h) in enumerate([(-30, -26, 12, 22), (-15, -22, 10, 34), (-3, -30, 13, 42), (10, -24, 11, 28), (24, -28, 13, 38), (38, -24, 11, 24), (-42, -34, 14, 30)]):
        B += _sky_building(x, z, w, h, 10, [(68, 78, 122), (56, 66, 108), (82, 90, 136), (62, 72, 114)][k % 4], seed=200 + k, lit=0.55)
    for k, (x, z, w, h) in enumerate([(-12, -14, 9, 7), (2, -15, 10, 5.5), (14, -14, 8, 8), (-22, -16, 9, 6)]):
        B.append(Box((x, -h / 2 - 0.4, z), (w, h, 8), (74, 80, 104)))
        for c in range(3):
            for r in range(2):
                if (c + r + k) % 2 == 0: B.append(Box((x - w / 2 + (c + .5) * w / 3, -h + 1.2 + r * 2.0, z + 4.02), (0.9, 0.8, 0.06), (255, 212, 128), emit=0.9))
    return B
def market():
    """A busy street market: two rows of stalls with striped awnings and goods, crates, lantern strings, trees, a crowd and a skyline."""
    B = [Box((0, 0.01, -6), (34, 0.02, 44), (176, 160, 140), shadow=False)]
    for z in np.arange(-20, 10, 4): B.append(Box((0, 0.014, z), (34, 0.02, 0.5), (150, 134, 116), shadow=False))
    awn = [(230, 80, 70), (70, 150, 220), (245, 190, 70), (90, 190, 130), (220, 110, 200), (250, 140, 70)]
    for side in (-1, 1):
        for i, z in enumerate(np.arange(5, -19, -4)):
            sx = side * 4.4; ac = awn[(i + (side > 0) * 2) % len(awn)]
            B += [Box((sx, 0.5, z), (2.6, 1.0, 3.0), (176, 128, 84)), Box((sx, 1.03, z), (2.7, 0.08, 3.1), (240, 232, 214))]
            for sz in (-1.4, 1.4): B.append(Box((sx, 1.25, z + sz), (0.1, 2.5, 0.1), (92, 70, 54)))
            for k in range(5): B.append(Box((sx - side * 0.25, 2.46 - k * 0.05, z - 1.4 + k * 0.7), (2.9, 0.12, 0.7), ac if k % 2 == 0 else (246, 244, 238)))
            for k in range(4):
                pc = [(245, 150, 80), (230, 70, 70), (120, 190, 90), (250, 220, 110)][(k + i) % 4]
                B.append(Box((sx, 1.22, z - 0.9 + k * 0.6), (1.7, 0.34, 0.46), pc))
            if i % 2 == 0: B += [Box((side * 2.6, 0.4, z + 1.6), (0.8, 0.8, 0.8), (175, 130, 82)), Box((side * 2.6, 1.08, z + 1.6), (0.62, 0.56, 0.62), (200, 155, 100))]
        for z in range(3, -18, -9): B += tree(side * 7.6, z, 1.1)
    for z in (4.0, -2.0, -8.0, -14.0):
        for k in range(9): B.append(Box((-4.8 + k * 1.2, 4.2 - 0.28 * math.sin(k * math.pi / 8), z), (0.22, 0.28, 0.22), (255, 210, 120), emit=0.95))
    for k, (x, z, w, h) in enumerate([(-24, -32, 12, 26), (-8, -36, 14, 34), (8, -34, 12, 28), (24, -36, 13, 38)]):
        B += _sky_building(x, z, w, h, 10, (72, 82, 126), seed=300 + k, lit=0.5)
    for k in range(12):
        side = -1 if k % 2 == 0 else 1; z = 2.6 - (k // 2) * 2.2; x = side * (2.2 + 0.45 * (k % 3))
        c = CROWD_COLORS[k % len(CROWD_COLORS)]; B += _walker(x, z, c[0], c[1], hair=c[2], yaw=(0.0 if k % 2 else math.pi), s=0.9 + 0.05 * (k % 3))
    return B

# ---------- slots and cameras per set ----------
# slot: (position, yaw, kind) kind = stand | sit | bed (tucked sleeper / sits up)
SLOTS = {
    'bedroom':   {'bed': (HEAD_BED, 0.0, 'bed'), 'bedside': (V(0.85, 0, -0.75), -0.75, 'stand'), 'center': (V(0.2, 0, -0.4), 0.0, 'stand'), 'door': (V(2.4, 0, -1.2), -0.9, 'stand')},
    'street':    {'walk_near': (V(-5.0, 0, -3.0), 0.1, 'stand'), 'walk_far': (V(-5.6, 0, -7.0), -0.1, 'stand'), 'sidewalk': (V(-5.2, 0, 2.0), 0.4, 'stand')},
    'busstop':   {'bench_left': (V(-0.55, 0, -0.75), 0.15, 'sit'), 'bench_right': (V(0.6, 0, -0.75), -0.25, 'sit'), 'standing': (V(-1.8, 0, -0.4), 0.4, 'stand')},
    'school':    {'center': (V(0, 0, -1.0), 0.0, 'stand'), 'left': (V(-1.45, 0, -0.55), 0.45, 'stand'), 'right': (V(1.45, 0, -0.6), -0.45, 'stand'),
                  'back': (V(-0.7, 0, -2.4), 0.2, 'stand'), 'pair_a': (V(2.55, 0, -0.6), 0.65, 'stand'), 'pair_b': (V(4.05, 0, -0.6), -0.55, 'stand'),
                  'fight_left': (V(-1.1, 0, -0.35), 0.95, 'stand'), 'fight_right': (V(1.1, 0, -0.35), -0.95, 'stand')},
    'apartment': {f'room_{ci}_{fi}': (apt_head(ci, fi), 0.0, 'bed') for ci in range(2) for fi in range(3)},
    'custom':    {'center': (V(0, 0, -0.6), 0.0, 'stand'), 'left': (V(-1.05, 0, -0.5), 0.32, 'stand'), 'right': (V(1.05, 0, -0.5), -0.32, 'stand'),
                  'far_left': (V(-2.2, 0, -1.2), 0.42, 'stand'), 'far_right': (V(2.2, 0, -1.2), -0.42, 'stand'),
                  'back': (V(0, 0, -2.1), 0.0, 'stand'), 'sit_left': (V(-0.95, 0, -0.8), 0.2, 'sit'), 'sit_right': (V(0.95, 0, -0.8), -0.2, 'sit'),
                  'fight_left': (V(-1.1, 0, -0.35), 0.95, 'stand'), 'fight_right': (V(1.1, 0, -0.35), -0.95, 'stand')},
}
CAMERAS = {   # name: (pos_from, pos_to, look_from, look_to, fov)
    'bedroom':   {'close': ((-0.95, 1.85, 3.3), (-1.0, 1.8, 2.7), (-1.05, 1.55, -1.6), (-1.05, 1.55, -1.6), 52),
                  'medium': ((-0.2, 2.1, 5.6), (-0.25, 2.05, 5.0), (-0.3, 1.45, -1.3), (-0.3, 1.45, -1.3), 56),
                  'wide': ((0.0, 2.4, 7.4), (0.0, 2.35, 6.8), (0.0, 1.5, -1.3), (0.0, 1.5, -1.3), 58)},
    'street':    {'street': ((-2.2, 1.65, 7.6), (-2.4, 1.6, 6.4), (-6.2, 1.55, -1.5), (-6.4, 1.55, -2.4), 52),
                  'aerial': ((3.0, 12.5, 19), (2.4, 11.4, 15), (-10, 4.6, -5), (-10, 4.4, -8.5), 60)},
    'busstop':   {'front': ((0.35, 1.5, 5.0), (0.35, 1.45, 4.3), (0.35, 1.55, -1.0), (0.35, 1.55, -1.0), 54)},
    'school':    {'wide': ((0, 1.9, 7.6), (0, 1.85, 6.8), (0, 1.25, -1.0), (0, 1.25, -1.0), 54),
                  'two_shot': ((3.3, 1.9, 5.4), (3.3, 1.9, 4.7), (3.3, 1.35, -0.6), (3.3, 1.35, -0.6), 52),
                  'fight': ((0, 1.78, 7.5), (0, 1.74, 6.8), (0, 1.2, -0.35), (0, 1.2, -0.35), 52)},
    'apartment': {'close': ((-3.0, 5.05, 3.5), (-3.0, 5.0, 3.1), (-3.05, 4.7, -2.4), (-3.05, 4.7, -2.4), 56),
                  'wide': ((0, 5.7, 18.8), (0, 5.6, 17.8), (0, 5.3, -2.0), (0, 5.3, -2.0), 56)},
    'custom':    {'medium': ((0, 1.85, 6.6), (0, 1.82, 6.0), (0, 1.25, -0.5), (0, 1.25, -0.5), 48),
                  'wide': ((0, 2.6, 9.2), (0, 2.5, 8.4), (0, 1.45, -1.2), (0, 1.45, -1.2), 52),
                  'close': ((0, 1.92, 3.1), (0, 1.90, 2.8), (0, 1.68, -0.6), (0, 1.68, -0.6), 44),
                  'two_shot': ((0, 1.85, 6.2), (0, 1.82, 5.7), (0, 1.28, -0.5), (0, 1.28, -0.5), 48),
                  'fight': ((0, 1.78, 7.5), (0, 1.74, 6.8), (0, 1.2, -0.35), (0, 1.2, -0.35), 52),
                  'ots': ((1.45, 2.0, 3.8), (1.35, 1.95, 3.4), (-0.4, 1.45, -1.2), (-0.4, 1.45, -1.2), 48)},
}
def village():
    B = [Box((0, 0.01, -6), (40, 0.02, 40), (120, 170, 100), shadow=False)]
    for x in range(-12, 13, 6):
        for z in (6, -6):
            B += house(x, z, 1 if z < 0 else -1, (230, 200, 160), 0.8)
    for x in (-8, 0, 8): B += tree(x, -2, 1.0)
    for x in range(-15, 16): B.append(Box((x, 0.4, -10), (0.15, 0.8, 0.15), (120, 80, 50)))
    B += lamp(0, -3, 4.0)
    return B
def india_town():
    B = [Box((0, 0.01, -6), (40, 0.02, 40), (210, 180, 140), shadow=False)]
    colors = [(240, 120, 90), (255, 200, 80), (90, 170, 220), (120, 200, 140)]
    for side in (-1, 1):
        for i, z in enumerate(range(8, -20, -6)):
            col = colors[(i + (1 if side > 0 else 0)) % len(colors)]
            B.append(Box((side * 9, 3, z), (5, 6, 4), col)); B.append(Box((side * 9, 6.2, z), (5.2, 0.4, 4.2), (200, 180, 160)))
    for k in range(8):
        c = CROWD_COLORS[k % len(CROWD_COLORS)]; B += _walker(-3 + k * 0.8, -1 + k * 0.3, c[0], c[1], hair=c[2], yaw=0, s=0.9)
    B += lamp(-2, -4, 4.2); B += lamp(2, -8, 4.2)
    return B
def india_festival():
    B = [Box((0, 0.01, -6), (40, 0.02, 40), (60, 40, 60), shadow=False)]
    for side in (-1, 1):
        for i, z in enumerate(range(6, -18, -4)):
            sx = side * 5; ac = [(255, 80, 80), (255, 200, 60), (80, 200, 255), (120, 255, 120)][i % 4]
            B += [Box((sx, 0.5, z), (2.4, 1.0, 2.8), (180, 120, 80)), Box((sx, 1.03, z), (2.5, 0.08, 2.9), (240, 230, 210))]
            for k in range(5): B.append(Box((sx, 2.3 - k * 0.05, z - 1.3 + k * 0.65), (2.6, 0.1, 0.6), ac if k % 2 == 0 else (240, 240, 230)))
    for k in range(14):
        side = -1 if k % 2 == 0 else 1; z = 2 - (k // 2) * 1.8; x = side * (2 + 0.3 * (k % 3))
        c = CROWD_COLORS[k % len(CROWD_COLORS)]; B += _walker(x, z, c[0], c[1], hair=c[2], yaw=(0 if k % 2 else 3.14), s=0.9)
    for z in (4, -2, -8, -14):
        for k in range(9): B.append(Box((-4.8 + k * 1.2, 4.0, z), (0.22, 0.28, 0.22), (255, 200, 80), emit=0.95))
    return B
def forest():
    B = [Box((0, 0.01, -6), (40, 0.02, 40), (80, 120, 70), shadow=False)]
    for x in range(-14, 15, 3):
        for z in range(-12, 10, 4):
            if (x + z) % 5 == 0: continue
            B += tree(x, z, 0.9 + 0.2 * ((x * z) % 3))
    B.append(Box((0, 0.02, -2), (0.8, 0.02, 30), (120, 90, 60), shadow=False))
    B += lamp(0, -6, 3.5)
    return B
def temple():
    B = [Box((0, 0.01, -6), (40, 0.02, 40), (190, 180, 160), shadow=False)]
    for i in range(4): B.append(Box((0, 0.1 + i * 0.25, -3 + i * 0.6), (12, 0.25, 2.5), (200, 190, 170)))
    for x in (-4, -2, 0, 2, 4): B.append(Box((x, 2.5, -6), (0.7, 5, 0.7), (210, 200, 180)))
    B.append(Box((0, 5.2, -6), (12, 0.6, 3), (200, 190, 170)))
    for k in range(10):
        c = CROWD_COLORS[k % len(CROWD_COLORS)]; B += _walker(-4 + k * 0.9, 0, c[0], c[1], hair=c[2], s=0.85)
    return B
def stadium():
    B = [Box((0, 0.01, -6), (40, 0.02, 40), (120, 160, 110), shadow=False)]
    for side in (-1, 1):
        for i in range(5):
            B.append(Box((side * (8 + i * 0.6), i * 1.2 + 0.6, -4), (2, 0.4, 14), (150, 150, 160)))
    B.append(Box((0, 0.02, 2), (20, 0.02, 10), (200, 200, 210), shadow=False))
    for k in range(16):
        side = -1 if k % 2 == 0 else 1; z = -4 + (k // 2) * 1.2; x = side * (8 + (k % 3) * 0.5)
        c = CROWD_COLORS[k % len(CROWD_COLORS)]; B += _walker(x, z, c[0], c[1], hair=c[2], s=0.85, yaw=0 if side < 0 else 3.14)
    return B
def night_rainy_street():
    return city()
BUILD = {'bedroom': bedroom, 'street': street, 'apartment': apartment, 'busstop': busstop, 'school': school, 'custom': custom_set,
         'city': city, 'rooftop': rooftop, 'market': market, 'village': village, 'india_town': india_town,
         'india_festival': india_festival, 'forest': forest, 'temple': temple, 'stadium': stadium,
         'night_rainy_street': night_rainy_street}
DEFAULT_LIGHT = {'bedroom': 'night', 'street': 'night', 'apartment': 'night', 'busstop': 'night', 'school': 'day', 'custom': 'day',
                 'city': 'day', 'rooftop': 'night', 'market': 'day', 'village': 'day', 'india_town': 'day',
                 'india_festival': 'night', 'forest': 'day', 'temple': 'day', 'stadium': 'day', 'night_rainy_street': 'night'}
# CAMERAS['city'|'rooftop'|'market'] and SLOTS were filled above; make sure the preset tables exist before use.
_WIDE_SLOTS = {'center': (V(0, 0, -0.4), 0.0, 'stand'), 'left': (V(-1.15, 0, -0.3), 0.35, 'stand'), 'right': (V(1.15, 0, -0.3), -0.35, 'stand'),
               'far_left': (V(-2.4, 0, -1.0), 0.4, 'stand'), 'far_right': (V(2.4, 0, -1.0), -0.4, 'stand'), 'back': (V(0, 0, -2.4), 0.0, 'stand'),
               'hero': (V(0, 0, 0.9), 0.0, 'stand'), 'walk': (V(-2.8, 0, 0.4), 0.25, 'stand'),
               'fight_left': (V(-1.15, 0, -0.3), 0.95, 'stand'), 'fight_right': (V(1.15, 0, -0.3), -0.95, 'stand')}
SLOTS['city'] = _WIDE_SLOTS; SLOTS['rooftop'] = _WIDE_SLOTS; SLOTS['market'] = _WIDE_SLOTS
for _ns in ('village', 'india_town', 'india_festival', 'forest', 'temple', 'stadium', 'night_rainy_street'):
    SLOTS[_ns] = _WIDE_SLOTS
_CSIDE = {'wide': ((0.0, 2.6, 10.5), (0.0, 2.4, 8.8), (0.0, 2.2, -8.0), (0.0, 2.1, -9.0), 58),
          'medium': ((0.0, 1.85, 6.6), (0.0, 1.82, 6.0), (0.0, 1.30, -0.5), (0.0, 1.30, -0.5), 50),
          'close': ((0.0, 1.95, 3.1), (0.0, 1.92, 2.8), (0.0, 1.68, -0.4), (0.0, 1.68, -0.4), 44),
          'two_shot': ((0.0, 1.85, 6.2), (0.0, 1.82, 5.7), (0.0, 1.28, -0.4), (0.0, 1.28, -0.4), 48),
          'fight': ((0.0, 1.78, 7.4), (0.0, 1.74, 6.7), (0.0, 1.2, -0.3), (0.0, 1.2, -0.3), 52),
          'low': ((2.2, 0.9, 6.0), (1.8, 0.95, 5.2), (0.0, 1.6, -1.0), (0.0, 1.5, -1.0), 50),
          'aerial': ((9.0, 17.0, 20.0), (5.0, 14.5, 15.0), (-2.0, 3.0, -12.0), (-2.0, 3.0, -14.0), 56)}
_ROOF = {'wide': ((0.0, 2.4, 8.6), (0.0, 2.3, 7.4), (0.0, 2.3, -12.0), (0.0, 2.3, -12.0), 56),
         'medium': ((0.0, 1.85, 6.4), (0.0, 1.82, 5.8), (0.0, 1.30, -0.5), (0.0, 1.30, -0.5), 50),
         'close': ((0.0, 1.95, 3.1), (0.0, 1.92, 2.8), (0.0, 1.68, -0.4), (0.0, 1.68, -0.4), 44),
         'two_shot': ((0.0, 1.85, 6.2), (0.0, 1.82, 5.7), (0.0, 1.28, -0.4), (0.0, 1.28, -0.4), 48),
         'fight': ((0.0, 1.78, 7.2), (0.0, 1.74, 6.6), (0.0, 1.2, -0.3), (0.0, 1.2, -0.3), 52),
         'low': ((2.4, 0.75, 6.2), (2.0, 0.8, 5.4), (0.0, 2.2, -6.0), (0.0, 2.2, -6.0), 52),
         'aerial': ((10.0, 12.0, 15.0), (6.0, 10.5, 11.0), (-2.0, 2.0, -12.0), (-2.0, 2.0, -13.0), 56)}
CAMERAS['city'] = _CSIDE; CAMERAS['rooftop'] = _ROOF
CAMERAS['market'] = dict(_CSIDE, wide=((0.0, 2.3, 9.4), (0.0, 2.2, 8.0), (0.0, 1.9, -7.0), (0.0, 1.9, -8.0), 58),
                         aerial=((8.0, 14.0, 18.0), (4.5, 12.0, 13.0), (-1.0, 3.0, -9.0), (-1.0, 3.0, -11.0), 56))
for _ns in ('village', 'india_town', 'india_festival', 'forest', 'temple', 'stadium', 'night_rainy_street'):
    CAMERAS[_ns] = _CSIDE
