"""es07 scenes, one per picture (ids = engine picture names). Design brief: essay/blender/sets/es07_phones.design.md.
Phones, rooms and objects only: no children, no faces, no logos, no readable text. Icons are generic shapes."""
import math, random
import bpy
from helpers import *
import essay_kit as K
from parts import *

R90 = math.pi / 2


def _desk_bg(col=(0.03, 0.035, 0.07), glow=((0.2, 0.3, 0.9), (0.9, 0.3, 0.5))):
    """A dark desk in front of a dark wall with out-of-focus colour lights: the 'screen at night' set."""
    K.flat_world(NIGHT, 0.3)
    box((0, 2.5, -0.05), (6, 5, 0.1), dark_oak(), bevel=0)
    box((0, 4.2, 1.5), (6, 0.1, 3.2), paint(col), bevel=0)
    rnd = random.Random(7)
    for k in range(26):
        sph((rnd.uniform(-2.2, 2.2), 4.1, rnd.uniform(0.3, 2.6)), rnd.uniform(0.02, 0.06), emit(rnd.choice(glow), 14))


# ---------- 01 bedroom at night ----------
def _bedroom(duvet=(0.2, 0.28, 0.5)):
    K.flat_world(NIGHT, 0.25)
    room(3.6, 4.4, 2.6, wall=(0.16, 0.19, 0.32), floor=carpet((0.12, 0.13, 0.18)))
    window(0.8, 4.4, 1.5, 1.2, 1.4, glow=(0.45, 0.6, 1.0), energy=2.5)
    K.area((0.8, 4.0, 1.5), (0.4, 1.8, 0.5), 55, (0.5, 0.65, 1.0), 1.6)
    # bed: frame, mattress, duvet with folds, two pillows, headboard
    box((-0.7, 3.2, 0.2), (1.5, 2.1, 0.3), dark_oak(), bevel=0.02)
    box((-0.7, 3.2, 0.42), (1.46, 2.0, 0.2), fabric((0.8, 0.8, 0.82)), bevel=0.05)
    box((-0.7, 2.75, 0.56), (1.5, 1.35, 0.14), fabric(duvet), bevel=0.06)
    for i in range(5): box((-0.7, 2.2 + i * 0.28, 0.64), (1.48, 0.06, 0.04), fabric(tuple(v * 0.85 for v in duvet)), (0.04 * (i % 2 - 0.5), 0, 0), bevel=0.02)
    for sx in (-1, 1): box((-0.7 + sx * 0.38, 3.95, 0.62), (0.55, 0.32, 0.12), fabric((0.85, 0.85, 0.88)), (0, 0, sx * 0.05), bevel=0.05)
    box((-0.7, 4.34, 0.9), (1.6, 0.08, 1.0), dark_oak(), bevel=0.02)
    # bedside table, lamp off, glass of water, books
    box((0.45, 3.9, 0.28), (0.45, 0.4, 0.56), oak(), bevel=0.01)
    lamp((0.45, 3.95, 0.56), on=False)
    cyl((0.62, 3.8, 0.62), 0.03, 0.12, glass())
    for k in range(3): book((0.38, 3.85, 0.58 + k * 0.03), (0.17, 0.24, 0.03), (0.2 + 0.2 * k, 0.1, 0.15 + 0.1 * k), 0.2 * k)
    # desk with books and a blank poster, fairy lights, plush shape, rug
    desk((1.35, 3.3, 0), (0.9, 0.55), oak(), 0.74)
    for k in range(4): book((1.2 + 0.0, 3.3, 0.76 + k * 0.03), (0.2, 0.28, 0.03), (0.3, 0.1 + 0.1 * k, 0.1), 0.1 * k)
    box((-1.2, 4.33, 1.7), (0.5, 0.01, 0.7), paper((0.75, 0.78, 0.85)), bevel=0)
    rnd = random.Random(3)
    pts = [(-1.7 + 0.12 * i, 4.3, 2.3 - 0.12 * math.sin(i * 0.6) ** 2) for i in range(28)]
    tube(pts, 0.002, mat((0.05, 0.05, 0.05), 0.5))
    for p in pts[::2]: sph(p, 0.012, emit(rnd.choice([(1, 0.7, 0.4), (1, 0.5, 0.6), (0.6, 0.8, 1)]), 30))
    box((-0.1, 1.5, 0.005), (1.8, 1.2, 0.012), fabric((0.3, 0.2, 0.28)), bevel=0.004)
    sph((-0.85, 2.0, 0.78), 0.16, fabric((0.55, 0.4, 0.3)), (1, 0.8, 0.9)); sph((-0.85, 2.0, 0.95), 0.09, fabric((0.6, 0.45, 0.34)))

def bedroom():
    _bedroom()
    P = phone((-0.6, 2.85, 0.655), 0.15, True, (0.03, 0.09, 0.45), 1.3, w=0.095, h=0.2)
    card = emit((0.75, 0.8, 0.9), 1.1)
    pbox(P, 0.15, True, 0, 0.055, 0.001, 0.044, 0.018, 0.001, card, 0.004)          # clock block
    for k, c in enumerate(((0.9, 0.2, 0.3), (0.15, 0.8, 0.45), (0.95, 0.75, 0.1))):  # three notifications
        pbox(P, 0.15, True, 0, 0.012 - k * 0.032, 0.001, 0.074, 0.024, 0.001, card, 0.005)
        pbox(P, 0.15, True, -0.025, 0.012 - k * 0.032, 0.0018, 0.014, 0.014, 0.001, emit(c, 1.6), 0.003)
    K.point((-0.6, 2.8, 0.85), 3.5, (0.55, 0.65, 1.0), 0.08)
    K.haze((0, 2.5, 1.1), (3.6, 4, 2.2), 0.01, (0.6, 0.7, 1.0), 0.3)
    cam((-0.52, 2.32, 1.08), (-0.6, 2.87, 0.65), lens=50, fstop=2.4, focus=(-0.6, 2.85, 0.65))

def birthday_calendar():
    K.flat_world((0.1, 0.1, 0.14), 0.4)
    box((0, 3.2, 1.2), (4, 0.1, 3), paint((0.45, 0.5, 0.6)), bevel=0)
    pg = paper((0.93, 0.9, 0.84))
    box((0, 3.1, 1.25), (0.5, 0.012, 0.7), pg, bevel=0.003)
    box((0, 3.1, 1.52), (0.5, 0.013, 0.12), mat((0.75, 0.25, 0.25), 0.7, scale=30, var=0.05, bump=0.1, dist=0.0005), bevel=0.002)
    for sx in (-0.15, 0.15): torus((sx, 3.08, 1.6), 0.012, 0.003, steelm())
    n = 0
    ring = None
    for r in range(5):
        for c in range(7):
            n += 1
            if n > 31: break
            x = -0.185 + c * 0.062; z = 1.4 - r * 0.098
            text(str(n), (x, 3.092, z), 0.038, mat((0.015, 0.015, 0.02), 0.7, scale=20, var=0, bump=0, dist=0), (R90, 0, 0))
            if n == 16: ring = (x, z)
    torus((ring[0], 3.088, ring[1]), 0.034, 0.0045, mat((0.85, 0.12, 0.1), 0.5), (R90, 0, 0))
    for k in range(15):
        x = -0.185 + (k % 7) * 0.062; z = 1.4 - (k // 7) * 0.098
    # foreground: a cupcake with one candle, out of focus; warm window light
    cyl((0.18, 2.55, 0.93), 0.04, 0.06, fabric((0.8, 0.5, 0.3)))
    sph((0.18, 2.55, 0.985), 0.05, mat((0.95, 0.75, 0.85), 0.5, scale=10, var=0.05, bump=0.3, dist=0.002), (1, 1, 0.55))
    cyl((0.18, 2.55, 1.03), 0.004, 0.05, plastic((0.9, 0.9, 0.5))); sph((0.18, 2.55, 1.062), 0.007, emit((1, 0.7, 0.3), 80), (1, 1, 1.8))
    box((0.18, 2.55, 0.89), (0.24, 0.24, 0.02), oak(), bevel=0.003)
    K.area((-1.5, 1.2, 2.0), (0, 3.1, 1.3), 80, WARM, 1.8); K.point((0.18, 2.5, 1.07), 6, (1, 0.7, 0.3), 0.02)
    cam((0.03, 2.0, 1.36), (0.0, 3.1, 1.26), lens=60, fstop=2.0, focus=(ring[0], 3.09, ring[1]))
    K.haze((0, 2.5, 1.3), (3, 3, 2.5), 0.006, (1, 0.9, 0.8), 0.3)

def locked_phone():
    _desk_bg()
    P = phone((0, 1.6, 0.9), 0.0, False, (0.03, 0.07, 0.35), 1.4, w=0.095, h=0.2)
    box((0, 1.65, 0.38), (0.5, 0.35, 0.76), dark_oak(), bevel=0.01)       # plinth so the phone floats at eye level
    mg = emit((0.95, 0.75, 0.25), 2.2)
    pbox(P, 0, False, 0, -0.02, 0.0016, 0.05, 0.04, 0.003, mg, 0.003)
    for sx in (-1, 1): pbox(P, 0, False, sx * 0.015, 0.005, 0.0016, 0.006, 0.03, 0.003, mg, 0.001)
    pcyl(P, 0, False, 0, 0.012, 0.002, 0.016, 0.003, mg)
    pcyl(P, 0, False, 0, 0.012, 0.0022, 0.0105, 0.004, emit((0.03, 0.07, 0.35), 1.4))
    K.area((0.4, 0.4, 1.7), (0, 1.6, 0.95), 90, (0.5, 0.6, 1.0), 1.2)
    K.point((0, 1.4, 0.9), 14, (0.9, 0.85, 0.6), 0.1)
    cam((0.12, 0.45, 0.93), (0, 1.6, 0.9), lens=70, fstop=1.8, focus=(0, 1.6, 0.9))
    K.haze((0, 2.3, 1.3), (4, 4, 2.6), 0.012, (0.5, 0.55, 0.9), 0.3)

# ---------- the wall of phones ----------
def _icon_phone(loc, yaw, kind, tilt=0.0):
    cols = {"play": (0.55, 0.05, 0.06), "tt": (0.04, 0.12, 0.14), "ghost": (0.95, 0.85, 0.15), "chat": (0.05, 0.4, 0.2), "plain": (0.2, 0.3, 0.8)}
    P = phone(loc, yaw, False, cols.get(kind, (0.3, 0.3, 0.8)), 1.2, w=0.085, h=0.18)
    f = lambda *a, **k: None
    if kind == "play":
        pbox(P, yaw, False, 0, 0, 0.0016, 0.062, 0.042, 0.003, emit((0.95, 0.9, 0.9), 2.2), 0.008)
        prism([(-0.009, -0.011), (-0.009, 0.011), (0.013, 0.0)], 0.003, emit((0.8, 0.05, 0.07), 2.2), P(0, 0, 0.0075), (0, 0, yaw), axis="y")
    elif kind == "tt":
        w = emit((0.95, 0.95, 0.95), 2.4)
        pcyl(P, yaw, False, -0.007, -0.016, 0.002, 0.011, 0.003, w); pbox(P, yaw, False, 0.004, 0.0, 0.002, 0.006, 0.05, 0.003, w, 0.002)
        pbox(P, yaw, False, 0.013, 0.021, 0.002, 0.018, 0.008, 0.003, emit((0.1, 0.9, 0.95), 2.4), 0.002)
        pbox(P, yaw, False, 0.015, 0.019, 0.0024, 0.015, 0.006, 0.003, emit((1, 0.1, 0.4), 2.4), 0.002)
    elif kind == "ghost":
        w = emit((1, 1, 1), 2.4)
        psph(P, 0, 0.012, 0.002, 0.026, w, (1, 0.3, 1.0)); pbox(P, yaw, False, 0, -0.012, 0.002, 0.052, 0.04, 0.003, w, 0.004)
        for sx in (-0.017, 0, 0.017): psph(P, sx, -0.034, 0.002, 0.009, w, (1, 0.3, 1))
        for sx in (-0.009, 0.009): psph(P, sx, 0.016, 0.0032, 0.005, emit((0.02, 0.02, 0.02), 1))
    elif kind == "chat":
        w = emit((1, 1, 1), 2.4)
        pbox(P, yaw, False, 0, 0.005, 0.002, 0.056, 0.04, 0.003, w, 0.012)
        pbox(P, yaw, False, -0.014, -0.022, 0.002, 0.014, 0.014, 0.003, w, 0.002)
    return P

def phone_wall():
    K.flat_world(NIGHT, 0.25)
    box((0, 3.0, 1.3), (6, 0.1, 3.4), paint((0.04, 0.045, 0.07)), bevel=0)
    rnd = random.Random(11)
    kinds = ["play", "tt", "ghost", "chat", "plain", "plain", "plain"]
    palette = [(0.7, 0.1, 0.1), (0.1, 0.6, 0.7), (0.95, 0.8, 0.1), (0.1, 0.6, 0.3), (0.5, 0.2, 0.8), (0.9, 0.4, 0.1), (0.15, 0.3, 0.9), (0.9, 0.2, 0.5)]
    for r in range(8):
        for c in range(5):
            x = (c - 2) * 0.17; z = 0.55 + r * 0.26
            k = rnd.choice(kinds)
            if k == "plain":
                phone((x, 2.9, z), 0.0, False, rnd.choice(palette), rnd.uniform(0.7, 1.4), w=0.085, h=0.18)
            else:
                _icon_phone((x, 2.9, z), 0.0, k)
    K.area((0.0, 0.5, 2.6), (0, 2.9, 1.3), 120, (0.6, 0.7, 1.0), 3.0)
    K.haze((0, 1.6, 1.4), (5, 3, 3), 0.01, (0.5, 0.6, 1.0), 0.25)
    cam((0.55, 0.8, 1.45), (-0.05, 2.9, 1.5), lens=34, fstop=2.8, focus=(0, 2.9, 1.5))

def _single_phone(kind, glow, bg, lens=70):
    _desk_bg(glow=(bg, bg, (1, 1, 1)))
    P = _icon_phone((0, 1.6, 0.9), 0.0, kind)
    box((0, 1.65, 0.38), (0.5, 0.35, 0.76), dark_oak(), bevel=0.01)
    K.area((0.4, 0.4, 1.7), (0, 1.6, 0.95), 100, glow, 1.2)
    K.point((0, 1.45, 0.9), 16, bg, 0.1)
    cam((0.1, 0.5, 0.93), (0, 1.6, 0.9), lens=lens, fstop=1.8, focus=(0, 1.6, 0.9))
    K.haze((0, 2.3, 1.3), (4, 4, 2.6), 0.01, glow, 0.3)

def play_phone(): _single_phone("play", (1.0, 0.4, 0.4), (0.9, 0.15, 0.15))
def music_phone(): _single_phone("tt", (0.4, 0.95, 1.0), (0.1, 0.9, 0.95))
def ghost_phone(): _single_phone("ghost", (1.0, 0.95, 0.4), (0.95, 0.85, 0.15))

# ---------- the regulator ----------
def screens_desk():
    K.flat_world((0.02, 0.03, 0.05), 0.2)
    box((0, 2.5, -0.05), (8, 6, 0.1), mat((0.1, 0.1, 0.12), 0.45, scale=3, var=0.1, bump=0.05, dist=0.002, coat=0.3), bevel=0)
    box((0, 4.4, 1.3), (8, 0.1, 3), paint((0.08, 0.1, 0.15)), bevel=0)
    for row in range(3):
        y = 1.4 + row * 0.95
        desk((0, y, 0), (4.8, 0.7), mat((0.7, 0.7, 0.72), 0.5, scale=6, var=0.04, bump=0.03, dist=0.001), 0.74)
        for k in range(5):
            monitor((-1.9 + k * 0.95, y + 0.1, 1.0 if row == 0 else 1.0), 0.55, 0.32, [(0.2, 0.8, 0.9), (0.9, 0.7, 0.2), (0.4, 0.9, 0.5), (0.9, 0.4, 0.6), (0.5, 0.6, 1.0)][k], 2.4, 6, row * 7 + k)
    for k in range(6): K.area((-2.5 + k, 2.2, 2.7), (-2.5 + k, 2.5, 0.8), 60, (0.7, 0.8, 1.0), 0.8)
    K.haze((0, 2.4, 1.4), (7, 5, 3), 0.008, (0.5, 0.65, 0.9), 0.3)
    cam((1.7, 0.3, 1.3), (-0.6, 2.4, 0.95), lens=28, fstop=3.5, focus=(-0.4, 2.0, 1.0))

def regulator_desk():
    K.flat_world((0.05, 0.05, 0.07), 0.3)
    room(3.6, 3.6, 2.8, wall=(0.18, 0.22, 0.3), floor=floor_wood())
    desk((0, 1.9, 0), (1.8, 0.8), dark_oak(), 0.74)
    box((0, 1.9, 0.757), (1.2, 0.5, 0.004), mat((0.1, 0.25, 0.18), 0.7, scale=40, var=0.05, bump=0.2, dist=0.001), bevel=0)  # green blotter
    # closed folder with a round stamp mark, ink pad, stamp, pens, magnifier, tray, mug
    box((0.0, 1.8, 0.775), (0.3, 0.42, 0.03), mat((0.55, 0.45, 0.25), 0.65, scale=30, var=0.1, bump=0.3, dist=0.001), (0, 0, 0.1), bevel=0.004)
    cyl((0.02, 1.8, 0.791), 0.05, 0.002, mat((0.7, 0.1, 0.1), 0.5, scale=30, var=0.2, bump=0.3, dist=0.001), (0, 0, 0), v=40)
    torus((0.02, 1.8, 0.792), 0.045, 0.004, mat((0.7, 0.1, 0.1), 0.5), (0, 0, 0))
    cyl((-0.45, 1.75, 0.8), 0.03, 0.09, dark_oak()); cyl((-0.45, 1.75, 0.86), 0.012, 0.06, dark_oak())
    box((-0.6, 1.95, 0.762), (0.14, 0.1, 0.02), plastic((0.1, 0.1, 0.4)), bevel=0.004)
    for k in range(3): cyl((0.55 + k * 0.025, 2.1, 0.77), 0.006, 0.14, plastic([(0.1, 0.1, 0.6), (0.7, 0.1, 0.1), (0.1, 0.1, 0.1)][k]), (0, R90, 0.2 * k))
    torus((0.4, 1.7, 0.768), 0.045, 0.005, brass(), (0, 0, 0)); cyl((0.4, 1.7, 0.77), 0.04, 0.002, glass(alpha=0.2))
    box((0.7, 1.95, 0.765), (0.28, 0.2, 0.03), steelm(), bevel=0.004)
    for k in range(4): box((0.7, 1.95, 0.785 + k * 0.012), (0.26, 0.18, 0.003), paper(), bevel=0)
    mug((-0.75, 1.7, 0.76)); lamp((-0.7, 2.15, 0.76), WARM, 70, True, (0, 1.8, 0.76))
    # shelves behind with box files, framed blank certificate, a small flag-less pole
    box((0, 3.55, 1.0), (2.4, 0.3, 0.04), dark_oak(), bevel=0.004); box((0, 3.55, 1.6), (2.4, 0.3, 0.04), dark_oak(), bevel=0.004)
    rnd = random.Random(5)
    for r, z in enumerate((1.04, 1.64)):
        for k in range(16): box((-1.1 + k * 0.145, 3.55, z + 0.18), (0.1, 0.22, 0.34), plastic((rnd.uniform(0.15, 0.5), rnd.uniform(0.15, 0.4), rnd.uniform(0.2, 0.55))), bevel=0.004)
    box((-1.2, 3.52, 2.2), (0.6, 0.02, 0.45), dark_oak(), bevel=0.004); box((-1.2, 3.51, 2.2), (0.5, 0.005, 0.36), paper((0.85, 0.85, 0.8)), bevel=0)
    K.area((1.5, 0.6, 2.4), (0, 1.9, 0.9), 220, (0.6, 0.72, 1.0), 2.0); K.haze((0, 2, 1.3), (3.6, 3.6, 2.8), 0.008, (0.7, 0.75, 0.9), 0.3)
    cam((0.2, 0.7, 1.35), (0.0, 1.85, 0.8), lens=34, fstop=2.2, focus=(0.02, 1.8, 0.8))

# ---------- what stays ----------
def school_desk():
    K.flat_world((0.5, 0.55, 0.7), 0.3)
    room(3.6, 4.0, 2.8, wall=(0.55, 0.6, 0.65), floor=floor_wood())
    window(0.6, 4.0, 1.6, 1.8, 1.4, glow=(1.0, 0.95, 0.8), energy=1.8)
    K.area((0.6, 3.6, 1.7), (0, 1.8, 0.8), 110, (1.0, 0.93, 0.8), 2.2)
    desk((0, 1.9, 0), (1.2, 0.65), pale_wood_(), 0.74)
    book((-0.12, 1.8, 0.77), (0.38, 0.27, 0.025), (0.12, 0.2, 0.5), 0.12)
    box((-0.12, 1.8, 0.7855), (0.36, 0.25, 0.004), paper(), (0, 0, 0.12), bevel=0)
    for k in range(10): box((-0.12, 1.69 + k * 0.022, 0.789), (0.32, 0.0015, 0.0008), mat((0.3, 0.45, 0.8), 0.8), (0, 0, 0.12), bevel=0)
    cyl((0.18, 1.72, 0.778), 0.0045, 0.17, plastic((0.9, 0.7, 0.1)), (0, R90, 0.5))
    box((0.32, 1.95, 0.768), (0.3, 0.03, 0.005), plastic((0.9, 0.9, 0.5)), (0, 0, 0.1), bevel=0.001)
    box((0.35, 2.15, 0.782), (0.24, 0.17, 0.05), mat((0.15, 0.3, 0.6), 0.7, scale=40, var=0.2, bump=0.6, dist=0.002), bevel=0.01)
    sph((-0.45, 2.1, 0.835), 0.07, mat((0.2, 0.5, 0.7), 0.4, scale=12, var=0.2, bump=0.1, dist=0.002), (1, 1, 1))
    cyl((-0.45, 2.1, 0.766), 0.025, 0.02, steelm())
    chair((-1.0, 1.6, 0), 0.5, (0.15, 0.3, 0.5))
    for k in range(3): book((-1.4, 3.5, 0.03 + k * 0.03), (0.2, 0.28, 0.03), (0.5 - 0.1 * k, 0.2, 0.2 + 0.1 * k), 0.4 * k)
    K.haze((0, 2.4, 1.3), (3.6, 4, 2.8), 0.003, (1, 0.95, 0.85), 0.5)
    cam((0.3, 0.55, 1.38), (-0.08, 1.85, 0.78), lens=48, fstop=2.2, focus=(-0.1, 1.8, 0.78))

def pale_wood_(): return wood((0.5, 0.33, 0.18), "x", 0.4)

def chat_phone(): _single_phone("chat", (0.5, 1.0, 0.65), (0.1, 0.8, 0.4))

def headphones():
    K.flat_world((0.05, 0.05, 0.08), 0.3)
    box((0, 2.4, -0.05), (6, 5, 0.1), pale_wood_(), bevel=0)
    box((0, 4.2, 1.5), (6, 0.1, 3.2), paint((0.1, 0.12, 0.2)), bevel=0)
    body = mat((0.06, 0.06, 0.07), 0.35, scale=20, var=0.05, bump=0.05, dist=0.001, coat=0.3)
    pad = fabric((0.12, 0.12, 0.14))
    z = 0.03
    # an over-ear pair standing on its band: arch, two cups with soft pads, yokes
    for sx in (-1, 1):
        cyl((sx * 0.09, 1.5, 0.085), 0.058, 0.04, body, (0, R90, 0))
        cyl((sx * 0.07, 1.5, 0.085), 0.052, 0.03, pad, (0, R90, 0))
        box((sx * 0.1, 1.5, 0.15), (0.01, 0.014, 0.14), steelm(), bevel=0.003)
    # band as an arc from many short boxes
    for a in range(0, 181, 12):
        t = math.radians(a)
        box((0.1 * math.cos(t), 1.5, 0.13 + 0.1 * math.sin(t)), (0.02, 0.022, 0.03), body, (0, -t, 0), bevel=0.004)
    cyl((0.0, 1.5, 0.215), 0.01, 0.0, body)
    # music-streaming hint: soft glowing rings of light behind
    for k, r in enumerate((0.25, 0.4, 0.58)):
        torus((0, 3.6, 0.9), r, 0.006, emit((0.3, 0.9, 0.55), 6 - 1.5 * k), (R90, 0, 0))
    K.area((0.5, 0.6, 1.5), (0, 1.5, 0.1), 55, (1.0, 0.85, 0.7), 1.2); K.point((0, 3.4, 0.9), 60, (0.3, 0.9, 0.55), 0.3)
    cam((0.2, 0.55, 0.38), (0, 1.5, 0.1), lens=60, fstop=1.8, focus=(0, 1.5, 0.1))
    K.haze((0, 2.2, 0.8), (4, 4, 2), 0.01, (0.4, 0.8, 0.6), 0.3)

# ---------- age checks ----------
def _brackets(P, yaw, w=0.05, h=0.05, col=(0.9, 0.95, 1.0), n=0.002):
    for sx in (-1, 1):
        for sz in (-1, 1):
            pbox(P, yaw, False, sx * w, sz * h, n, 0.014, 0.003, 0.003, emit(col, 8), 0.0005)
            pbox(P, yaw, False, sx * (w + 0.0055), sz * (h - 0.0055), n, 0.003, 0.014, 0.003, emit(col, 8), 0.0005)

def scan_card():
    K.flat_world(NIGHT, 0.4)
    box((0, 2.5, -0.05), (6, 5, 0.1), dark_oak(), bevel=0)
    box((0, 4.3, 1.5), (6, 0.1, 3.2), paint((0.5, 0.55, 0.65)), bevel=0)
    window(-0.8, 4.3, 1.6, 1.4, 1.3, glow=(1.0, 0.95, 0.85), energy=1.5)
    # a blank ID-style card on a desk: pale plastic, blank photo box (an empty grey square, no face), lines
    card = (0.09, 0.0, 0.003)
    box((0.0, 1.85, 0.003), (0.17, 0.108, 0.003), plastic((0.55, 0.62, 0.72), 0.4), (0, 0, 0.06), bevel=0.004)
    box((-0.045, 1.855, 0.0055), (0.045, 0.055, 0.001), plastic((0.16, 0.18, 0.24)), (0, 0, 0.06), bevel=0.001)
    for k in range(4): box((0.03, 1.87 - k * 0.017, 0.0055), (0.06 - 0.008 * k, 0.005, 0.001), plastic((0.08, 0.1, 0.16)), (0, 0, 0.06), bevel=0)
    # phone held above it (on a thin arm), its screen toward the card; here the camera sees the phone from behind-and-above and the scan line on the card
    box((0.0, 1.85, 0.0074), (0.185, 0.003, 0.0004), emit((0.1, 1.0, 0.6), 5), (0, 0, 0.06), bevel=0)
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * 0.09 * math.cos(0.06) + 0.0, 1.85 + sy * 0.057, 0.0058), (0.02, 0.003, 0.001), emit((0.1, 1.0, 0.6), 4), (0, 0, 0.06), bevel=0)
    Pp = phone((0.015, 2.07, 0.004), -0.12, True, (0.02, 0.12, 0.16), 1.2, w=0.09, h=0.185)
    g = emit((0.1, 1.0, 0.6), 3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            pbox(Pp, -0.12, True, sx * 0.027, sy * 0.045, 0.001, 0.016, 0.004, 0.001, g, 0.001)
            pbox(Pp, -0.12, True, sx * 0.033, sy * 0.039, 0.001, 0.004, 0.016, 0.001, g, 0.001)
    pbox(Pp, -0.12, True, 0, 0.0, 0.001, 0.07, 0.003, 0.001, g, 0.0005)
    K.area((-0.8, 3.4, 1.7), (0, 1.8, 0.1), 70, (1.0, 0.95, 0.85), 1.6); K.point((0.0, 1.85, 0.1), 5, (0.3, 1.0, 0.8), 0.05)
    cam((0.05, 1.45, 0.62), (0.0, 1.93, 0.0), lens=50, fstop=2.4, focus=(0.0, 1.85, 0.0))
    K.haze((0, 2.4, 0.5), (4, 4, 2), 0.003, (1, 0.95, 0.9), 0.3)

def face_outline_phone():
    _desk_bg(glow=((0.2, 0.9, 0.8), (0.3, 0.5, 1.0), (1, 1, 1)))
    P = phone((0, 1.6, 0.9), 0.0, False, (0.03, 0.1, 0.12), 2.5, w=0.095, h=0.2)
    box((0, 1.65, 0.38), (0.5, 0.35, 0.76), dark_oak(), bevel=0.01)
    ring = emit((0.3, 1.0, 0.85), 9)
    # an empty oval (a torus squashed) with four corner brackets and a scan line: the shape of 'check a face' but no face
    o = torus(P(0, 0.008, 0.0051), 0.034, 0.0013, ring, (R90, 0, 0)); o.scale = (1, 1, 1.35)
    pbox(P, 0, False, 0, 0.012, 0.0016, 0.1, 0.002, 0.002, emit((0.3, 1.0, 0.85), 14), 0.0003)
    _brackets(P, 0, 0.038, 0.052)
    pbox(P, 0, False, 0, -0.07, 0.0016, 0.05, 0.01, 0.002, emit((0.3, 1.0, 0.85), 4), 0.003)
    K.area((0.4, 0.4, 1.7), (0, 1.6, 0.95), 90, (0.4, 0.9, 0.9), 1.2); K.point((0, 1.4, 0.9), 12, (0.3, 1.0, 0.85), 0.1)
    cam((0.1, 0.5, 0.93), (0, 1.6, 0.9), lens=70, fstop=1.8, focus=(0, 1.6, 0.9))
    K.haze((0, 2.3, 1.3), (4, 4, 2.6), 0.01, (0.3, 0.8, 0.8), 0.3)

# ---------- the fines ----------
def banknotes_lamp():
    K.flat_world((0.03, 0.03, 0.04), 0.2)
    box((0, 2.5, -0.05), (6, 5, 0.1), dark_oak(), bevel=0)
    box((0, 4.3, 1.5), (6, 0.1, 3.2), paint((0.06, 0.07, 0.1)), bevel=0)
    cols = [(0.28, 0.5, 0.36), (0.45, 0.3, 0.55), (0.3, 0.4, 0.6), (0.6, 0.4, 0.2)]
    k = 0
    for gx in range(-2, 3):
        for gy in range(0, 3):
            for gz in range(0, 3 if gy == 0 else 2):
                note_stack((gx * 0.19, 1.55 + gy * 0.12 - 0.0, 0.0 + gz * 0.0305), 40, cols[(gx + gy + gz) % 4], 0.03 * (gx + gz), seed=gx * 7 + gy * 3 + gz)
    lamp((-0.6, 2.5, 0.0), WARM, 90, True, (0, 1.7, 0.1))
    K.area((0.8, 0.6, 1.6), (0, 1.7, 0.1), 120, (1.0, 0.85, 0.65), 1.2); K.haze((0, 2.2, 0.8), (4, 4, 2), 0.009, (1, 0.85, 0.6), 0.3)
    cam((0.3, 0.55, 0.45), (0, 1.7, 0.08), lens=45, fstop=2.2, focus=(0, 1.62, 0.08))

def banknote_band():
    K.flat_world((0.04, 0.04, 0.05), 0.25)
    box((0, 2.5, -0.05), (6, 5, 0.1), dark_oak(), bevel=0)
    box((0, 4.3, 1.5), (6, 0.1, 3.2), paint((0.08, 0.09, 0.12)), bevel=0)
    z = note_stack((0, 1.5, 0.0), 120, (0.3, 0.52, 0.36), 0.12, seed=3)
    box((0, 1.5, z / 2 - 0.0005), (0.05, 0.064, 0.0004 + z), mat((0.8, 0.7, 0.45), 0.6, scale=30, var=0.1, bump=0.1, dist=0.0005), (0, 0, 0.12), bevel=0.0003)
    for k in range(3): note_stack((0.2 + k * 0.01, 1.75 + k * 0.02, 0.0), 30 + 20 * k, (0.45, 0.3, 0.55), 0.3 * k, seed=9 + k)
    K.area((0.5, 0.5, 1.3), (0, 1.5, 0.05), 90, (1.0, 0.85, 0.65), 1.0); K.point((-0.2, 1.2, 0.3), 12, WARM, 0.1)
    cam((0.22, 0.95, 0.5), (0.02, 1.55, 0.04), lens=55, fstop=2.8, focus=(0, 1.5, 0.09))

# ---------- parliament and the podium ----------
def podium():
    K.flat_world((0.04, 0.05, 0.1), 0.3)
    box((0, 3.5, -0.05), (7, 8, 0.1), mat((0.1, 0.1, 0.13), 0.35, scale=3, var=0.1, bump=0.03, dist=0.001, coat=0.5), bevel=0)
    box((0, 6.0, 1.7), (7, 0.2, 3.6), fabric((0.08, 0.1, 0.25)), bevel=0)
    for k in range(9): box((-3 + k * 0.75, 5.85, 1.7), (0.05, 0.1, 3.4), fabric((0.05, 0.07, 0.2)), (0, 0, 0), bevel=0.01)      # curtain folds
    box((0, 3.3, 0.55), (1.0, 0.7, 1.1), dark_oak(), bevel=0.02)
    box((0, 3.3, 1.11), (1.1, 0.78, 0.04), dark_oak(), bevel=0.01)
    box((0, 2.94, 0.6), (0.62, 0.015, 0.62), brass(), bevel=0.004)
    cyl((0, 2.93, 0.6), 0.2, 0.01, mat((0.7, 0.55, 0.2), 0.3, 1, scale=10, var=0.1, bump=0.0, dist=0), (R90, 0, 0)); cyl((0, 2.925, 0.6), 0.15, 0.01, dark_oak(), (R90, 0, 0))
    cyl((0.1, 3.2, 1.18), 0.012, 0.28, steelm()); box((0.1, 3.14, 1.33), (0.012, 0.1, 0.012), steelm(), (0, 0, 0)); sph((0.1, 3.08, 1.34), 0.02, dark_steel_())
    cyl((-0.25, 3.35, 1.17), 0.04, 0.12, glass()); box((-0.25, 3.35, 1.136), (0.03, 0.03, 0.02), white(), bevel=0)
    for sx in (-1, 1): K.spot((sx * 1.6, 1.5, 3.4), (0, 3.3, 1.0), 900, (1.0, 0.9, 0.75), 45, 0.8)
    K.area((0, 0.5, 2.5), (0, 3.3, 1.2), 80, (0.6, 0.7, 1.0), 3)
    K.haze((0, 3.5, 1.5), (7, 7, 3.4), 0.012, (0.8, 0.8, 1.0), 0.4)
    cam((0.3, 0.3, 1.25), (0, 3.3, 1.05), lens=36, fstop=2.2, focus=(0, 3.1, 1.1))

def dark_steel_(): return metal((0.12, 0.13, 0.15), 0.4, 14)

def committee_room():
    K.flat_world((0.06, 0.07, 0.1), 0.3)
    room(7.0, 8.0, 3.2, wall=(0.14, 0.17, 0.26), floor=carpet((0.08, 0.2, 0.14)))
    for k in range(4): window(-2.6 + k * 1.75, 8.0, 1.7, 1.1, 1.9, glow=(1.0, 0.82, 0.6), energy=6)
    green = fabric((0.1, 0.3, 0.2))
    for r in range(4):
        y = 2.5 + r * 1.2
        box((0, y, 0.38), (5.4, 0.35, 0.05), dark_oak(), bevel=0.01); box((0, y + 0.1, 0.16), (5.4, 0.06, 0.32), dark_oak(), bevel=0.005)
        for k in range(9):
            chair((-2.4 + k * 0.6, y - 0.05, 0), 0.0, (0.1 + 0.02 * r, 0.3, 0.2))
    for k in range(5): sph((-2.5 + k * 1.25, 5.0, 2.8), 0.14, emit((1, 0.82, 0.6), 30))
    box((0, 7.8, 0.5), (2.4, 0.6, 1.0), dark_oak(), bevel=0.02); box((0, 7.8, 1.25), (0.6, 0.6, 0.5), fabric((0.3, 0.1, 0.1)), bevel=0.04)
    K.area((0, 4.0, 3.0), (0, 4.0, 0.5), 300, (1.0, 0.85, 0.65), 4); K.area((0, 0, 1.6), (0, 4, 0.8), 180, (0.7, 0.8, 1.0), 4)
    K.haze((0, 4, 1.6), (7, 8, 3.2), 0.008, (0.9, 0.85, 0.8), 0.4)
    cam((0.0, 0.0, 1.55), (0, 6.0, 0.8), lens=26, fstop=3.2, focus=(0, 3.5, 0.5))

# ---------- the catch ----------
KANGAROO_OLD = [(-0.20, -0.20), (-0.12, -0.20), (-0.09, -0.12), (-0.02, -0.04), (0.02, 0.10), (0.03, 0.17), (0.06, 0.22), (0.08, 0.19), (0.12, 0.2), (0.13, 0.15), (0.09, 0.08), (0.12, 0.0), (0.16, -0.12), (0.13, -0.2), (0.04, -0.2), (0.07, -0.1), (0.0, -0.1), (-0.06, -0.16), (-0.12, -0.14), (-0.22, -0.22)]

KANGAROO = [(-0.34, -0.14), (-0.31, -0.10), (-0.20, -0.08), (-0.11, -0.01), (-0.02, 0.08), (0.07, 0.11), (0.13, 0.17), (0.13, 0.27), (0.17, 0.20),
            (0.21, 0.27), (0.21, 0.18), (0.29, 0.13), (0.28, 0.09), (0.20, 0.09), (0.17, 0.05), (0.24, 0.00), (0.22, -0.03), (0.14, 0.01), (0.09, -0.02),
            (0.13, -0.10), (0.07, -0.18), (0.20, -0.20), (0.20, -0.24), (-0.01, -0.23), (0.00, -0.18), (0.05, -0.12), (-0.04, -0.10), (-0.13, -0.08), (-0.22, -0.14)]

def road_sign():
    ws = bpy.data.worlds.new("w"); ws.use_nodes = True; bpy.context.scene.world = ws
    sky((0.12, 0.1, 0.25), (0.95, 0.45, 0.2), (0.03, 0.02, 0.02), 1.0, 0.3)
    box((0, 80, -0.1), (400, 400, 0.2), mat((0.45, 0.22, 0.1), 0.95, scale=3, var=0.35, bump=0.5, dist=0.02), bevel=0)
    box((0, 40, 0.0), (7.5, 200, 0.02), asphalt_(), bevel=0)
    for k in range(40): box((0, 5 + k * 5, 0.012), (0.15, 2.4, 0.004), mat((0.9, 0.9, 0.85), 0.5, bump=0), bevel=0)
    post = metal((0.55, 0.56, 0.6), 0.4, 14)
    cyl((-4.6, 14.0, 1.4), 0.04, 2.8, post)
    plate = emit((0.95, 0.6, 0.01), 0.8)
    # diamond sign: a prism (rotated square) with a black kangaroo silhouette
    prism([(0, -0.62), (0.62, 0), (0, 0.62), (-0.62, 0)], 0.03, plate, (-4.6, 13.95, 2.45), (0, 0, 0), 0.01)
    prism([(u * 1.35, z * 1.35) for u, z in KANGAROO], 0.034, emit((0.004, 0.004, 0.004), 1.0), (-4.6, 13.92, 2.45), (0, 0, 0), 0.0)
    # outback: scrub, distant lights, a red sun glow
    rnd = random.Random(4)
    for k in range(60): sph((rnd.choice((-1, 1)) * rnd.uniform(6, 30), rnd.uniform(6, 120), 0.3), rnd.uniform(0.3, 0.9), mat((0.1, 0.12, 0.05), 0.9, scale=10, var=0.3, bump=0.5, dist=0.05), (1, 1, 0.6))
    K.area((-6, 8, 4), (-4.6, 14, 2.4), 1500, (1.0, 0.6, 0.35), 6)
    K.haze((0, 60, 2), (60, 160, 8), 0.0012, (1.0, 0.6, 0.4), 0.5)
    cam((-2.6, 7.0, 1.9), (-4.5, 14.0, 2.4), lens=48, fstop=3.5, focus=(-4.6, 13.9, 2.4))

def asphalt_(): return mat((0.07, 0.07, 0.08), 0.8, scale=12, var=0.2, bump=0.5, dist=0.004)

def world_map():
    K.flat_world((0.04, 0.05, 0.09), 0.3)
    box((0, 2.5, -0.01), (4.2, 2.4, 0.02), mat((0.08, 0.1, 0.18), 0.5, scale=3, var=0.05, bump=0.02, dist=0.001, coat=0.3), bevel=0)
    land = mat((0.2, 0.24, 0.32), 0.7, scale=10, var=0.1, bump=0.2, dist=0.002)
    # rough landmasses as extruded outlines (x, y in map units of 1 = 1 m)
    def flat(pts, m, h=0.03):
        import bmesh
        bm = bmesh.new(); a = [bm.verts.new((x, 2.5 + y, 0)) for x, y in pts]; bm.faces.new(a)
        me = bpy.data.meshes.new("land"); bm.to_mesh(me); bm.free()
        o = obj("land", me, m, (0, 0, 0.012))
        s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = h
        return o
    flat([(-1.9, 0.9), (-1.3, 1.0), (-0.9, 0.7), (-0.75, 0.2), (-0.95, -0.1), (-1.25, 0.2), (-1.55, 0.4), (-1.9, 0.5)], land)        # N America
    flat([(-1.1, -0.1), (-0.8, -0.3), (-0.75, -0.8), (-0.95, -1.1), (-1.15, -0.6)], land)                                        # S America
    flat([(-0.25, 0.9), (0.2, 1.0), (0.3, 0.5), (0.25, -0.1), (0.1, -0.7), (-0.05, -0.8), (-0.2, -0.3), (-0.3, 0.3)], land)       # Europe/Africa
    flat([(0.35, 1.0), (1.4, 1.0), (1.6, 0.6), (1.35, 0.1), (1.0, 0.3), (0.7, 0.0), (0.45, 0.4)], land)                          # Asia
    glow = emit((1.0, 0.7, 0.2), 6)
    flat([(1.1, -0.3), (1.35, -0.25), (1.45, -0.05), (1.6, -0.15), (1.75, -0.45), (1.7, -0.8), (1.5, -0.95), (1.35, -0.85), (1.2, -0.95), (1.05, -0.75), (1.1, -0.5)], glow, 0.04)                        # Australia
    for k in range(-5, 6): box((k * 0.4, 2.5, 0.008), (0.003, 2.4, 0.002), emit((0.2, 0.3, 0.6), 0.8), bevel=0)
    for k in range(-3, 4): box((0, 2.5 + k * 0.4, 0.008), (4.2, 0.003, 0.002), emit((0.2, 0.3, 0.6), 0.8), bevel=0)
    K.point((1.4, 1.65, 0.3), 25, (1.0, 0.7, 0.3), 0.15); K.area((0, 1.2, 2.2), (0, 2.5, 0), 160, (0.6, 0.7, 1.0), 3)
    cam((1.15, 1.5, 3.4), (1.15, 2.1, 0.0), lens=22, fstop=4.0, focus=(1.15, 2.1, 0.0))
    K.haze((0, 2.2, 0.6), (4, 3, 1.5), 0.012, (0.5, 0.6, 1.0), 0.3)

def door_ajar():
    K.flat_world(NIGHT, 0.2)
    room(3.0, 3.0, 2.6, wall=(0.12, 0.14, 0.24), floor=carpet((0.1, 0.1, 0.14)), y0=0)
    box((0.0, 3.0, 1.0), (0.01, 0.01, 0.01), white(), bevel=0)
    # hall light spilling through a door standing slightly open on the back wall
    box((0, 3.02, 1.05), (1.0, 0.04, 2.1), mat((0.02, 0.02, 0.03), 0.9), bevel=0)
    wallbox = box((0, 2.99, 1.05), (0.9, 0.015, 2.0), emit((1.0, 0.55, 0.2), 1.1), bevel=0)
    box((-0.45, 2.78, 1.05), (0.9, 0.04, 2.04), mat((0.75, 0.75, 0.78), 0.45, scale=6, var=0.04, bump=0.05, dist=0.001, coat=0.3), (0, 0, -0.38), bevel=0.01)       # the door itself, ajar
    for sx in (-1, 1): box((sx * 0.52, 3.0, 1.1), (0.08, 0.06, 2.2), white(), bevel=0.004)
    box((0, 3.0, 2.18), (1.12, 0.06, 0.08), white(), bevel=0.004)
    # warm wedge of light on the floor, a pair of slippers, a bedpost corner
    box((0.1, 2.0, 0.003), (0.5, 2.0, 0.004), emit((1.0, 0.7, 0.4), 2.0), (0, 0, 0.22), bevel=0)
    for k, sx in enumerate((-0.15, 0.15)): box((-0.9 + sx, 1.9, 0.04), (0.1, 0.26, 0.07), fabric((0.5, 0.2, 0.3)), (0, 0, 0.3), bevel=0.03)
    K.area((0, 2.9, 1.0), (0.1, 1.6, 0.0), 120, (1.0, 0.7, 0.4), 1.2)
    K.haze((0, 2.0, 1.1), (3, 3, 2.6), 0.03, (1.0, 0.8, 0.5), 0.6)
    cam((-0.4, 0.1, 1.2), (0.05, 3.0, 1.0), lens=30, fstop=2.2, focus=(0.0, 3.0, 1.0))

def pillow_phone():
    K.flat_world((0.5, 0.45, 0.4), 0.25)
    box((0, 2.0, -0.05), (4, 4, 0.1), fabric((0.85, 0.85, 0.88)), bevel=0)
    for k in range(6): box((0.0, 1.0 + k * 0.4, 0.03), (3, 0.05, 0.02), fabric((0.8, 0.8, 0.84)), (0.02 * k, 0, 0), bevel=0.01)
    box((0, 1.5, 0.12), (0.7, 0.5, 0.2), fabric((0.9, 0.9, 0.92)), (0.0, 0.0, 0.1), bevel=0.09)
    box((0.1, 2.4, 0.1), (0.7, 0.5, 0.16), fabric((0.7, 0.75, 0.85)), (0.0, 0.0, -0.3), bevel=0.08)
    P = phone((0.02, 1.5, 0.232), 0.35, True, (0, 0, 0), 0, dark=True, w=0.075, h=0.16)
    box((-1.6, 2.0, 1.2), (0.05, 1.6, 2.0), emit((1.0, 0.85, 0.6), 5), bevel=0)            # window glow
    K.area((-1.4, 1.6, 1.4), (0.0, 1.5, 0.2), 140, (1.0, 0.85, 0.6), 2.0)
    K.haze((-0.5, 1.5, 0.8), (3, 3, 1.6), 0.004, (1.0, 0.85, 0.6), 0.6)
    cam((0.3, 0.85, 0.5), (0.02, 1.5, 0.22), lens=60, fstop=2.0, focus=(0.02, 1.5, 0.23))
