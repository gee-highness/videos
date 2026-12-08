"""es08 scenes, one per picture. Design brief: essay/blender/sets/es08_supermarket.design.md.
A generic supermarket world: no logos, no readable text, no people, no real brand colours as a mark."""
import math, random
import bpy
from helpers import *
import essay_kit as K
from parts import *

R90 = math.pi / 2
tile = lambda: mat((0.75, 0.76, 0.78), 0.18, scale=3, var=0.06, bump=0.02, dist=0.001, coat=0.5)
def dark_steel_(): return metal((0.12, 0.13, 0.15), 0.4, 14)

def _dusk():
    ws = bpy.data.worlds.new("w"); ws.use_nodes = True; bpy.context.scene.world = ws
    sky((0.05, 0.07, 0.2), (0.9, 0.4, 0.25), (0.03, 0.03, 0.04), 0.9, 0.35)

# ---------- 01 the supermarket ----------
def supermarket():
    K.flat_world((0.1, 0.1, 0.12), 0.3)
    box((0, 6, -0.05), (10, 14, 0.1), tile(), bevel=0)
    box((0, 6, 3.05), (10, 14, 0.1), paint((0.85, 0.85, 0.87)), bevel=0)
    box((0, 13.0, 1.5), (10, 0.1, 3), paint((0.8, 0.8, 0.82)), bevel=0)
    for sx in (-1, 1): box((sx * 5.05, 6, 1.5), (0.1, 14, 3), paint((0.8, 0.82, 0.82)), bevel=0)
    ceiling_strips(-5, 5, 1.5, 13, 2.95, 2.4, 140)
    for i, y in enumerate((4.5, 7.5, 10.5)):
        shelf_unit(-2.2, y, 1.5, 1.9, 0.45, 0, i + 1, rows=5); shelf_unit(2.2, y, 1.5, 1.9, 0.45, 0, i + 5, rows=5)
    # the checkout in the foreground: belt, dark screen, card reader, basket, plastic bags, till light off
    box((0.0, 2.2, 0.4), (0.8, 1.8, 0.8), steelm(), bevel=0.01); box((0.0, 2.2, 0.82), (0.7, 1.7, 0.03), rubber_(), bevel=0.004)
    box((0.5, 2.0, 0.98), (0.04, 0.35, 0.3), dark_steel_(), bevel=0.004)
    box((0.55, 2.0, 1.26), (0.55, 0.03, 0.4), mat((0.01, 0.01, 0.012), 0.08, scale=40, var=0.02, bump=0, dist=0, coat=0.8), (0, 0, 0.3), bevel=0.006)     # the dark screen
    box((0.62, 1.55, 0.88), (0.12, 0.18, 0.04), plastic((0.15, 0.15, 0.18)), bevel=0.006)
    box((-0.3, 1.9, 0.9), (0.38, 0.28, 0.2), plastic((0.7, 0.2, 0.15)), bevel=0.02)
    box((0.0, 1.0, 1.5), (0.5, 0.08, 0.24), emit((0.8, 0.1, 0.08), 6) if False else mat((0.15, 0.02, 0.02), 0.4, scale=10, var=0.02, bump=0, dist=0), bevel=0.004)      # lane light: off
    K.haze((0, 6, 1.5), (10, 14, 3), 0.006, (0.9, 0.95, 1.0), 0.3)
    cam((0.9, 0.3, 1.45), (0.4, 6.5, 1.1), lens=28, fstop=3.0, focus=(0.55, 2.0, 1.2))

def asphalt_(): return mat((0.07, 0.07, 0.08), 0.8, scale=12, var=0.2, bump=0.5, dist=0.004)
def rubber_(): return mat((0.025, 0.025, 0.03), 0.8, scale=20, var=0.2, bump=0.4, dist=0.002)

def _desk_bg(glow=((0.2, 0.3, 0.9), (0.9, 0.3, 0.5))):
    K.flat_world(NIGHT, 0.3)
    box((0, 2.5, -0.05), (6, 5, 0.1), dark_oak(), bevel=0)
    box((0, 4.2, 1.5), (6, 0.1, 3.2), paint((0.03, 0.035, 0.07)), bevel=0)
    rnd = random.Random(7)
    for k in range(26): sph((rnd.uniform(-2.2, 2.2), 4.1, rnd.uniform(0.3, 2.6)), rnd.uniform(0.02, 0.06), emit(rnd.choice(glow), 14))

def basket_error_phone():
    _desk_bg(glow=((0.9, 0.2, 0.15), (0.3, 0.3, 0.5)))
    box((0, 1.65, 0.38), (0.5, 0.35, 0.76), dark_oak(), bevel=0.01)
    P = phone((0, 1.6, 0.9), 0.0, False, (0.06, 0.07, 0.12), 2.5, w=0.095, h=0.2)
    wcol = emit((0.9, 0.92, 1.0), 6)
    pbox(P, 0, False, 0, 0.012, 0.0016, 0.052, 0.03, 0.003, wcol, 0.003)                                  # basket body
    pbox(P, 0, False, 0, 0.012, 0.0022, 0.047, 0.0035, 0.003, emit((0.06, 0.07, 0.12), 3), 0)
    for sx in (-0.014, 0, 0.014): pbox(P, 0, False, sx, 0.012, 0.0022, 0.0025, 0.024, 0.003, emit((0.06, 0.07, 0.12), 3), 0)
    for sx in (-1, 1): pbox(P, 0, False, sx * 0.018, 0.037, 0.0016, 0.004, 0.026, 0.003, wcol, 0.001)
    pbox(P, 0, False, 0, 0.049, 0.0016, 0.04, 0.004, 0.003, wcol, 0.001)
    red = emit((1.0, 0.1, 0.08), 9)                                                                       # the error: a red circle with a bar through it
    pcyl(P, 0, False, 0, -0.055, 0.0016, 0.022, 0.003, red); pcyl(P, 0, False, 0, -0.055, 0.0021, 0.016, 0.003, emit((0.06, 0.07, 0.12), 3))
    pbox(P, 0, False, 0, -0.055, 0.0026, 0.026, 0.006, 0.003, red, 0.001)
    K.area((0.4, 0.4, 1.7), (0, 1.6, 0.95), 90, (1.0, 0.45, 0.4), 1.2); K.point((0, 1.4, 0.9), 14, (1.0, 0.3, 0.25), 0.1)
    cam((0.1, 0.5, 0.93), (0, 1.6, 0.9), lens=70, fstop=1.8, focus=(0, 1.6, 0.9)); K.haze((0, 2.3, 1.3), (4, 4, 2.6), 0.012, (0.9, 0.4, 0.4), 0.3)

# ---------- 02 trolley bay at dusk ----------
def _trolley(x, y, yaw=0.0, z0=0.0):
    c, s = math.cos(yaw), math.sin(yaw)
    def W(u, v, z): return (x + u * c - v * s, y + u * s + v * c, z0 + z)
    wire = metal((0.7, 0.72, 0.76), 0.25, 18)
    for sx in (-1, 1):
        for z in (0.45, 0.62, 0.8): box(W(sx * 0.27, 0, z), (0.01, 0.95, 0.012), wire, (0, 0, yaw), bevel=0)
    for v in (-0.47, 0.47):
        for z in (0.45, 0.62, 0.8): box(W(0, v * 0.8, z), (0.54, 0.01, 0.012), wire, (0, 0, yaw), bevel=0)
    box(W(0, 0, 0.42), (0.54, 0.9, 0.012), wire, (0, 0, yaw), bevel=0)
    for sx in (-1, 1):
        box(W(sx * 0.23, 0, 0.2), (0.02, 0.8, 0.02), wire, (0, 0, yaw), bevel=0)
        for v in (-0.38, 0.38): cyl(W(sx * 0.23, v, 0.05), 0.05, 0.03, rubber_(), (0, R90, yaw))
    box(W(0, -0.5, 0.95), (0.56, 0.03, 0.03), plastic((0.1, 0.1, 0.12)), (0, 0, yaw), bevel=0.006)

def trolley_bay():
    _dusk()
    box((0, 20, -0.05), (80, 60, 0.1), asphalt_(), bevel=0)
    for k in range(-5, 6): box((k * 2.6, 14, 0.006), (0.1, 5, 0.004), mat((0.9, 0.9, 0.85), 0.6, bump=0), bevel=0)
    # the shelter: roof, two posts, a chain across the open end with a padlock
    box((0, 6.0, 2.3), (3.0, 4.2, 0.08), steelm(), bevel=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * 1.4, 6.0 + sy * 1.9, 1.15), (0.08, 0.08, 2.3), dark_steel_(), bevel=0.004)
    for k in range(7): _trolley(-0.9 + (k % 3) * 0.9, 6.9 + (k // 3) * 0.2, 0.0, z0=0.0) if False else None
    for k in range(6): _trolley(0.0, 7.3 - k * 0.2, 0.0, z0=0.02 + k * 0.02)
    for k in range(5): _trolley(-1.0, 7.4 - k * 0.2, 0.0, z0=0.02 + k * 0.02)
    for k in range(10): torus((-1.4 + k * 0.28 if False else -1.4 + k * 0.06, 4.1, 0.9 - 0.04 * math.sin(k)), 0.012, 0.003, steelm(), (0, R90 * (k % 2), 0))
    box((0, 4.1, 0.82), (0.07, 0.03, 0.09), brass(), bevel=0.004); torus((0, 4.1, 0.76), 0.022, 0.005, steelm(), (R90, 0, 0))
    # car-park lamps and distant lit store sign (blank bar), shopping-centre edge
    for x in (-8, 8): lamp_post_(x, 10)
    box((0, 34, 3.5), (30, 0.2, 7), paint((0.3, 0.32, 0.38)), bevel=0); box((0, 33.8, 6.3), (14, 0.1, 0.9), emit((0.4, 0.9, 0.5), 8), bevel=0)
    K.area((-3, 2, 3.5), (0, 6, 0.6), 2200, (1.0, 0.7, 0.45), 2.5)
    K.haze((0, 15, 3), (50, 40, 9), 0.006, (1.0, 0.6, 0.4), 0.5)
    cam((-1.1, 2.0, 1.25), (0.0, 7.0, 0.7), lens=36, fstop=2.8, focus=(0.0, 4.1, 0.85))

def lamp_post_(x, y, h=7.0):
    cyl((x, y, h / 2), 0.08, h, dark_steel_()); box((x, y + 0.5, h), (0.2, 1.2, 0.08), dark_steel_(), bevel=0.01)
    box((x, y + 1.0, h - 0.06), (0.35, 0.18, 0.04), emit((1.0, 0.65, 0.3), 80), bevel=0.004)
    K.spot((x, y + 1.0, h - 0.1), (x, y + 1.0, 0), 1500, (1.0, 0.65, 0.3), 80, 0.7)

# ---------- 03 the card, the records ----------
def loyalty_card():
    K.flat_world((0.03, 0.03, 0.05), 0.2)
    box((0, 2.5, -0.05), (6, 5, 0.1), dark_oak(), bevel=0)
    box((0, 4.3, 1.5), (6, 0.1, 3.2), paint((0.05, 0.06, 0.09)), bevel=0)
    box((0, 1.7, 0.004), (0.086, 0.054, 0.0009), plastic((0.15, 0.55, 0.3), 0.3), (0, 0, 0.3), bevel=0.003)
    for k in range(18): box((-0.006 + k * 0.0032 - 0.0245 + 0.0, 1.69, 0.0055), (0.0016 if k % 3 else 0.0028, 0.016, 0.0005), plastic((0.95, 0.95, 0.9)), (0, 0, 0.3), bevel=0)
    box((0.0, 1.72, 0.0052), (0.05, 0.005, 0.0004), plastic((0.95, 0.95, 0.9)), (0, 0, 0.3), bevel=0)
    # scattered unmarked coins and a small steel tray: depth cues
    for k in range(4): cyl((0.2 + 0.03 * k, 1.9 + 0.02 * k, 0.002), 0.012, 0.002, brass(), (0, 0, 0))
    K.spot((0.3, 1.3, 1.6), (0, 1.7, 0.0), 220, (0.85, 0.92, 1.0), 40, 0.6); K.point((-0.4, 2.4, 0.5), 25, WARM, 0.2)
    cam((0.08, 1.35, 0.3), (0, 1.7, 0.0), lens=60, fstop=2.0, focus=(0, 1.7, 0.0)); K.haze((0, 2.2, 0.6), (4, 4, 1.4), 0.01, (0.7, 0.8, 1.0), 0.3)

def index_card_field():
    K.flat_world((0.02, 0.025, 0.04), 0.2)
    box((0, 20, -0.05), (30, 60, 0.1), mat((0.05, 0.05, 0.07), 0.3, scale=3, var=0.1, bump=0.03, dist=0.001, coat=0.5), bevel=0)
    rnd = random.Random(2)
    for r in range(34):
        for c in range(-9, 10):
            h = rnd.uniform(0.17, 0.2)
            box((c * 0.15, 1.2 + r * 0.32, h / 2), (0.1, 0.0035, h), paper((0.93, 0.92, 0.86)), (0, 0, rnd.uniform(-0.1, 0.1)), bevel=0)
            if rnd.random() < 0.1: box((c * 0.15, 1.2 + r * 0.32 - 0.003, h * 0.55), (0.09, 0.0012, 0.01), emit((0.9, 0.3, 0.2), 1.5), bevel=0)
    K.spot((0, 1.2, 3.0), (0, 4, 0), 700, (0.95, 0.9, 0.85), 50, 0.8); K.area((0, 0.5, 1.0), (0, 6, 0.1), 80, (0.6, 0.7, 1.0), 4)
    K.haze((0, 10, 1.0), (10, 40, 3), 0.025, (0.5, 0.6, 0.8), 0.5)
    cam((0.1, 0.4, 0.42), (0.0, 6.0, 0.1), lens=32, fstop=2.8, focus=(0, 1.6, 0.1))

def paper_form():
    K.flat_world((0.06, 0.06, 0.08), 0.3)
    box((0, 2.5, -0.05), (6, 5, 0.1), dark_oak(), bevel=0)
    box((0, 4.3, 1.5), (6, 0.1, 3.2), paint((0.1, 0.12, 0.16)), bevel=0)
    box((0, 1.8, 0.005), (0.215, 0.3, 0.003), paper(), (0, 0, 0.08), bevel=0)
    for k in range(9):
        y = 1.92 - k * 0.026
        box((-0.01, y, 0.0068), (0.17 if k % 3 else 0.12, 0.0015, 0.0004), mat((0.2, 0.25, 0.5), 0.8), (0, 0, 0.08), bevel=0)
        box((-0.082, y + 0.004, 0.0068), (0.012, 0.012, 0.0004), mat((0.25, 0.3, 0.55), 0.8), (0, 0, 0.08), bevel=0)
    cyl((0.18, 1.7, 0.012), 0.004, 0.14, plastic((0.1, 0.1, 0.5)), (0, R90, 0.6))
    box((0.0, 1.88, 0.003), (0.24, 0.34, 0.004), plastic((0.15, 0.15, 0.17)), (0, 0, 0.08), bevel=0.004) if False else None
    lamp((-0.35, 2.3, 0.0), WARM, 70, True, (0, 1.8, 0.0)); K.area((0.3, 1.0, 1.2), (0, 1.8, 0.0), 90, (0.7, 0.8, 1.0), 1.0)
    cam((0.1, 1.2, 0.35), (0, 1.8, 0.0), lens=50, fstop=2.2, focus=(0, 1.8, 0.01)); K.haze((0, 2.2, 0.5), (4, 4, 1.4), 0.008, (0.8, 0.85, 1.0), 0.3)

def calendar_date():
    K.flat_world((0.1, 0.1, 0.14), 0.4)
    box((0, 3.2, 1.2), (4, 0.1, 3), paint((0.4, 0.45, 0.55)), bevel=0)
    box((0, 3.1, 1.25), (0.5, 0.012, 0.7), paper((0.93, 0.9, 0.84)), bevel=0.003)
    box((0, 3.1, 1.52), (0.5, 0.013, 0.12), mat((0.2, 0.35, 0.65), 0.7, scale=30, var=0.05, bump=0.1, dist=0.0005), bevel=0.002)
    for sx in (-0.15, 0.15): torus((sx, 3.08, 1.6), 0.012, 0.003, steelm())
    n = 0; ring = None
    for r in range(5):
        for c in range(7):
            n += 1
            if n > 31: break
            x = -0.185 + c * 0.062; z = 1.4 - r * 0.098
            text(str(n), (x, 3.092, z), 0.034, mat((0.12, 0.12, 0.14), 0.7, scale=20, var=0, bump=0, dist=0), (R90, 0, 0))
            if n == 4: ring = (x, z)
    torus((ring[0], 3.088, ring[1]), 0.034, 0.0045, mat((0.85, 0.12, 0.1), 0.5), (R90, 0, 0))
    K.area((-1.5, 1.2, 2.0), (0, 3.1, 1.3), 260, (0.8, 0.9, 1.0), 1.8)
    cam((0.03, 2.0, 1.36), (0.0, 3.1, 1.26), lens=60, fstop=2.0, focus=(ring[0], 3.09, ring[1]))

def letterbox():
    _dusk()
    box((0, 40, -0.1), (200, 200, 0.2), mat((0.08, 0.09, 0.07), 0.95, scale=6, var=0.3, bump=0.4, dist=0.01), bevel=0)
    box((0, 6.0, 0.01), (30, 3.0, 0.02), asphalt_(), bevel=0)
    # a front garden wall with a letterbox on a post, a house behind with warm windows, picket fence, neighbours down the street
    box((0, 12.0, 0.55), (4.0, 0.2, 1.1), brick_(), bevel=0.01); box((0, 12.0, 1.12), (4.1, 0.28, 0.06), concrete_(), bevel=0.004)
    box((0, 12.1, 0.62), (0.4, 0.28, 0.5), mat((0.55, 0.06, 0.06), 0.4, 0.3, scale=20, var=0.1, bump=0.05, dist=0.001, coat=0.4), bevel=0.02)
    box((0, 11.95, 0.69), (0.28, 0.02, 0.03), dark_steel_(), bevel=0.002)
    box((0, 17.0, 2.0), (8.0, 6.0, 4.0), brick_(), bevel=0.02)
    for sx in (-2.5, 0, 2.5): box((sx, 13.95, 2.0), (1.0, 0.04, 1.3), emit((1.0, 0.72, 0.4), 10), bevel=0)
    box((0, 17.0, 4.4), (8.6, 6.6, 0.4), mat((0.15, 0.15, 0.2), 0.7, scale=10, var=0.1, bump=0.3, dist=0.005), bevel=0.01)
    for x in (-14, -9, 9, 14): box((x, 22, 2.0), (6, 5, 4), brick_(), bevel=0.02)
    lamp_post_(5, 8, 5.5)
    K.area((4, 8, 3.5), (0, 12, 0.6), 700, (1.0, 0.65, 0.4), 2.0); K.area((0, 4, 2.0), (0, 12, 0.6), 160, (0.6, 0.7, 1.0), 3)
    K.haze((0, 12, 2), (30, 20, 6), 0.012, (0.9, 0.6, 0.5), 0.5)
    cam((-0.7, 9.8, 0.9), (0.05, 12.1, 0.64), lens=50, fstop=2.0, focus=(0, 12.0, 0.65))

def brick_(): return mat((0.34, 0.15, 0.1), 0.85, scale=10, var=0.3, bump=0.6, dist=0.006, stretch=(1, 1, 3))
def concrete_(): return mat((0.4, 0.4, 0.42), 0.62, scale=2.5, var=0.16, bump=0.3, dist=0.012)

# ---------- 05 the card and the lock ----------
def card_padlock():
    K.flat_world((0.03, 0.03, 0.05), 0.2)
    box((0, 2.5, -0.05), (6, 5, 0.1), dark_oak(), bevel=0)
    box((0, 4.3, 1.5), (6, 0.1, 3.2), paint((0.05, 0.06, 0.09)), bevel=0)
    # a plain dark bank card and a closed brass-and-steel padlock sitting on it
    box((0.0, 1.75, 0.003), (0.0856, 0.054, 0.0008), mat((0.08, 0.1, 0.22), 0.25, 0.6, scale=40, var=0.05, bump=0.02, dist=0.0003, coat=0.5), (0, 0, 0.5), bevel=0.003)
    box((-0.021, 1.755, 0.0043), (0.011, 0.008, 0.0004), brass(), (0, 0, 0.5), bevel=0.001)
    for k in range(4): box((0.0 + 0.012 * k - 0.016, 1.735, 0.0043), (0.009, 0.004, 0.0003), mat((0.8, 0.8, 0.85), 0.4, 0.8), (0, 0, 0.5), bevel=0)
    box((0.06, 1.8, 0.033), (0.055, 0.025, 0.05), brass(), (0, 0, 0.3), bevel=0.005)
    torus((0.06, 1.8, 0.065), 0.019, 0.0045, steelm(), (R90, 0, 0.3))
    K.spot((0.3, 1.2, 1.5), (0.03, 1.77, 0.02), 220, (0.85, 0.92, 1.0), 38, 0.6); K.point((-0.4, 2.4, 0.5), 20, WARM, 0.2)
    cam((0.1, 1.35, 0.25), (0.03, 1.77, 0.02), lens=60, fstop=2.0, focus=(0.03, 1.77, 0.02)); K.haze((0, 2.2, 0.6), (4, 4, 1.4), 0.01, (0.7, 0.8, 1.0), 0.3)

# ---------- 06 operations room ----------
def ops_room():
    K.flat_world((0.02, 0.03, 0.05), 0.2)
    room(9.0, 9.0, 3.2, wall=(0.07, 0.09, 0.14), floor=mat((0.08, 0.09, 0.11), 0.35, scale=3, var=0.08, bump=0.03, dist=0.001, coat=0.4))
    rnd = random.Random(8)
    for r in range(2):
        for c in range(6):
            x = -3.3 + c * 1.3; z = 1.5 + r * 0.82
            box((x, 8.9, z), (1.2, 0.04, 0.7), mat((0.02, 0.03, 0.05), 0.2, scale=30, var=0.02, bump=0, dist=0, coat=0.5), bevel=0.004)
            for k in range(5):
                bh = rnd.uniform(0.08, 0.5)
                box((x - 0.45 + k * 0.2, 8.87, z - 0.3 + bh / 2), (0.12, 0.01, bh), emit(rnd.choice([(0.1, 0.8, 0.9), (0.2, 0.9, 0.5), (0.95, 0.65, 0.15)]), 3.0), bevel=0)
    box((0.0, 8.87, 1.9), (2.2, 0.01, 0.4), emit((1.0, 0.15, 0.1), 3.0), bevel=0)         # one red banner on the biggest screen row
    for r in range(3):
        desk((0, 4.5 + r * 1.5, 0), (6.0, 0.8), mat((0.14, 0.15, 0.17), 0.5, scale=6, var=0.04, bump=0.03, dist=0.001), 0.74)
        for k in range(4): monitor((-2.2 + k * 1.45, 4.55 + r * 1.5, 1.05), 0.55, 0.32, [(0.2, 0.8, 0.9), (0.95, 0.65, 0.15), (0.2, 0.9, 0.5), (0.9, 0.4, 0.6)][k], 2.2, 6, r * 4 + k)
        for k in range(4): chair((-2.2 + k * 1.45, 3.7 + r * 1.5, 0), 0.0, (0.1, 0.12, 0.2))
    K.area((0, 8.0, 2.8), (0, 5.0, 0.8), 200, (0.4, 0.6, 1.0), 6); K.haze((0, 5, 1.6), (9, 9, 3.2), 0.012, (0.4, 0.55, 0.9), 0.3)
    cam((0.0, 0.2, 1.4), (0, 6.5, 1.3), lens=24, fstop=3.2, focus=(0, 5.5, 1.2))

def server_red():
    K.flat_world((0.02, 0.03, 0.05), 0.2)
    box((0, 3.0, -0.05), (8, 6, 0.1), mat((0.07, 0.08, 0.1), 0.4, scale=3, var=0.1, bump=0.03, dist=0.001, coat=0.4), bevel=0)
    box((0, 4.8, 1.5), (8, 0.1, 3.2), paint((0.05, 0.07, 0.1)), bevel=0)
    for k in range(6): server_rack(-1.5 + k * 0.62, 2.2, 0.0, red_at=9 if k == 3 else None, seed=k)
    K.point((0.35, 1.6, 1.15), 50, (1.0, 0.1, 0.05), 0.15); K.area((0, 0.5, 2.5), (0, 2.2, 1), 70, (0.4, 0.6, 1.0), 3)
    K.haze((0, 2.4, 1.1), (6, 5, 2.6), 0.015, (0.4, 0.55, 0.9), 0.3)
    cam((0.7, 0.9, 1.15), (0.3, 2.2, 1.15), lens=40, fstop=2.2, focus=(0.35, 1.75, 1.15))

# ---------- 07 the shutdown hits ----------
def shop_fronts():
    _dusk()
    box((0, 40, -0.1), (200, 200, 0.2), asphalt_(), bevel=0)
    box((0, 12, 0.08), (40, 4, 0.16), concrete_(), bevel=0)
    cols = [(0.6, 0.25, 0.15), (0.25, 0.4, 0.6), (0.4, 0.5, 0.3), (0.5, 0.35, 0.5)]
    for i in range(7):
        x = -9 + i * 3.0
        box((x, 15, 2.2), (2.9, 4, 4.4), paint(cols[i % 4]), bevel=0.01)
        box((x, 13.0, 1.4), (2.3, 0.05, 2.2), emit((1.0, 0.85, 0.6), 8), bevel=0)        # lit window
        box((x, 13.0, 3.5), (2.5, 0.08, 0.6), emit([(0.9, 0.15, 0.15), (0.15, 0.6, 0.9), (0.9, 0.7, 0.1), (0.2, 0.8, 0.4)][i % 4], 7), bevel=0)  # blank sign band
        box((x, 12.6, 2.9), (2.6, 0.9, 0.05), fabric(cols[(i + 1) % 4]), (0.25, 0, 0), bevel=0.01)       # awning
    for x in (-6, 0, 6): lamp_post_(x, 10.2, 5)
    K.area((0, 8, 4), (0, 13, 1.5), 1200, (1.0, 0.8, 0.6), 8); K.haze((0, 12, 2), (40, 12, 6), 0.01, (1.0, 0.7, 0.5), 0.5)
    cam((-5.5, 6.0, 1.5), (3.5, 14.0, 1.9), lens=32, fstop=3.0, focus=(0, 13, 1.8))

def toy_aisle():
    K.flat_world((0.1, 0.1, 0.12), 0.3)
    box((0, 6, -0.05), (8, 12, 0.1), tile(), bevel=0); box((0, 6, 3.05), (8, 12, 0.1), paint((0.85, 0.85, 0.87)), bevel=0)
    box((0, 12.0, 1.5), (8, 0.1, 3), paint((0.8, 0.8, 0.82)), bevel=0)
    ceiling_strips(-4, 4, 1.0, 12, 2.95, 2.0, 130)
    toys = [(0.9, 0.15, 0.2), (0.2, 0.55, 0.95), (0.98, 0.8, 0.1), (0.2, 0.8, 0.4), (0.9, 0.4, 0.8), (0.95, 0.5, 0.1)]
    for i, y in enumerate((3.0, 5.0, 7.0, 9.0)):
        shelf_unit(-1.2, y, 1.4, 1.9, 0.45, R90, i + 1, toys, 5); shelf_unit(1.2, y, 1.4, 1.9, 0.45, -R90, i + 7, toys, 5)
    for k in range(8): sph((-0.6 + (k % 4) * 0.4, 6 + (k // 4) * 1.4, 2.2), 0.18, mat(toys[k % 6], 0.3, scale=10, var=0.04, bump=0.02, dist=0.001, coat=0.5))     # balloons overhead
    K.haze((0, 6, 1.5), (6, 12, 3), 0.007, (0.95, 0.95, 1.0), 0.3)
    cam((0.0, 0.5, 1.2), (0, 8.5, 1.1), lens=26, fstop=3.0, focus=(0, 4.0, 1.0))

def delivery_bag():
    _dusk()
    box((0, 8, -0.05), (30, 16, 0.1), concrete_(), bevel=0)
    box((0, 6.0, 0.08), (2.4, 1.0, 0.16), concrete_(), bevel=0.01)          # step
    box((0, 6.6, 1.2), (1.3, 0.08, 2.4), mat((0.2, 0.3, 0.45), 0.4, scale=6, var=0.04, bump=0.05, dist=0.001, coat=0.3), bevel=0.01)
    box((0, 6.55, 1.2), (1.5, 0.12, 2.5), white(), bevel=0.006) if False else None
    sph((0.45, 6.5, 1.1), 0.035, brass())
    box((0, 6.7, 2.05), (0.4, 0.05, 0.18), emit((1.0, 0.8, 0.5), 20), bevel=0.004)   # porch light
    for x in (-3, 3): box((x, 6.8, 1.3), (1.6, 0.1, 2.6), brick_(), bevel=0.01)
    # the delivery bag: insulated tote with a zipper seam and straps, set on the step
    box((0.0, 5.7, 0.37), (0.5, 0.3, 0.42), mat((0.9, 0.35, 0.2), 0.7, scale=40, var=0.12, bump=0.3, dist=0.002), bevel=0.04)
    box((0.0, 5.55, 0.5), (0.45, 0.01, 0.2), mat((0.85, 0.3, 0.15), 0.7), bevel=0.01)
    for sx in (-1, 1): box((sx * 0.1, 5.7, 0.62), (0.025, 0.28, 0.02), fabric((0.1, 0.1, 0.12)), bevel=0.004)
    torus((0.0, 5.7, 0.66), 0.1, 0.012, fabric((0.1, 0.1, 0.12)), (0, 0, 0))
    K.area((0, 6.3, 2.5), (0, 5.7, 0.3), 140, (1.0, 0.75, 0.45), 1.2); K.area((-2, 2, 2.0), (0, 5.7, 0.4), 50, (0.5, 0.6, 1.0), 3)
    K.haze((0, 5.5, 1.0), (8, 6, 2.5), 0.015, (1.0, 0.7, 0.45), 0.5)
    cam((0.9, 3.8, 0.7), (0.0, 5.7, 0.35), lens=50, fstop=2.2, focus=(0.0, 5.6, 0.4))

# ---------- 08 the podium ----------
def podium():
    K.flat_world((0.04, 0.05, 0.1), 0.3)
    box((0, 3.5, -0.05), (7, 8, 0.1), mat((0.1, 0.1, 0.13), 0.35, scale=3, var=0.1, bump=0.03, dist=0.001, coat=0.5), bevel=0)
    box((0, 6.0, 1.7), (7, 0.2, 3.6), fabric((0.12, 0.14, 0.2)), bevel=0)
    for k in range(9): box((-3 + k * 0.75, 5.85, 1.7), (0.05, 0.1, 3.4), fabric((0.08, 0.1, 0.16)), bevel=0.01)
    box((0, 3.3, 0.55), (1.0, 0.7, 1.1), dark_oak(), bevel=0.02); box((0, 3.3, 1.11), (1.1, 0.78, 0.04), dark_oak(), bevel=0.01)
    box((0, 2.94, 0.6), (0.62, 0.015, 0.4), brass(), bevel=0.004)
    cyl((0.1, 3.2, 1.18), 0.012, 0.28, steelm()); box((0.1, 3.14, 1.33), (0.012, 0.1, 0.012), steelm()); sph((0.1, 3.08, 1.34), 0.02, dark_steel_())
    cyl((-0.25, 3.35, 1.17), 0.04, 0.12, glass())
    for sx in (-1, 1): K.spot((sx * 1.6, 1.5, 3.4), (0, 3.3, 1.0), 900, (1.0, 0.9, 0.75), 45, 0.8)
    K.area((0, 0.5, 2.5), (0, 3.3, 1.2), 80, (0.6, 0.7, 1.0), 3); K.haze((0, 3.5, 1.5), (7, 7, 3.4), 0.012, (0.8, 0.8, 1.0), 0.4)
    cam((0.3, 0.3, 1.25), (0, 3.3, 1.05), lens=36, fstop=2.2, focus=(0, 3.1, 1.1))

# ---------- 09 government ----------
def gov_buildings():
    ws = bpy.data.worlds.new("w"); ws.use_nodes = True; bpy.context.scene.world = ws
    sky((0.35, 0.38, 0.45), (0.7, 0.72, 0.75), (0.1, 0.1, 0.1), 1.1, 0.2)
    box((0, 60, -0.1), (300, 300, 0.2), concrete_(), bevel=0)
    for sx, w in ((-1, 14), (1, 11)):
        x = sx * 12
        box((x, 40, 8), (w, 14, 16), mat((0.55, 0.55, 0.52), 0.7, scale=4, var=0.12, bump=0.4, dist=0.01), bevel=0.05)
        for i in range(-2, 3):
            for j in range(5): box((x + i * (w / 5.5), 32.95, 2.5 + j * 3), (1.2, 0.05, 1.8), mat((0.1, 0.12, 0.16), 0.1, scale=10, var=0.02, bump=0, dist=0, coat=0.6), bevel=0)
        for i in range(8): cyl((x - w / 2 + 1 + i * (w - 2) / 7, 32.6, 2.5), 0.4, 5.0, mat((0.6, 0.6, 0.58), 0.6, scale=4, var=0.1, bump=0.3, dist=0.005))
    box((0, 40, 0.1), (8, 40, 0.2), concrete_(), bevel=0.01)
    for k in range(10): box((0, 14 + k * 3.5, 0.2), (0.4, 0.4, 0.01), emit((1, 0.9, 0.7), 3), bevel=0) if False else None
    K.area((0, 0, 30), (0, 40, 5), 60000, (0.9, 0.93, 1.0), 40); K.haze((0, 40, 6), (60, 60, 20), 0.003, (0.8, 0.85, 0.9), 0.4)
    cam((0.0, 4.0, 1.7), (0.0, 40.0, 7.0), lens=28, fstop=4.0, focus=(0, 33, 3))

def satellite_dish():
    _dusk()
    box((0, 50, -0.2), (400, 300, 0.4), mat((0.1, 0.13, 0.07), 0.95, scale=6, var=0.3, bump=0.5, dist=0.02), bevel=0)
    box((0, 16, 0.3), (24, 14, 0.6), mat((0.1, 0.13, 0.07), 0.95, scale=6, var=0.3, bump=0.5, dist=0.02), (0, 0, 0), bevel=0.1)
    # a large parabolic dish on a pedestal: spun profile, rim ring, tripod feed arms
    prof = [(0.0, 0.0), (0.35, 0.04), (0.8, 0.16), (1.3, 0.38), (1.8, 0.72), (2.2, 1.08), (2.2, 1.12), (1.8, 0.76), (1.3, 0.42), (0.8, 0.2), (0.35, 0.08), (0.0, 0.04)]
    lathe(prof, mat((0.8, 0.82, 0.85), 0.35, 0.3, scale=6, var=0.05, bump=0.1, dist=0.002, coat=0.2), (0, 14.0, 3.8), (-1.1, 0, 0), 64)
    cyl((0, 14.9, 1.9), 0.25, 3.6, steelm()); box((0, 14.5, 3.4), (0.8, 0.8, 0.5), dark_steel_(), bevel=0.02)
    for a in (0, 2.1, 4.2): tube([(0.0, 14.0, 3.8), (2.0 * math.cos(a) * 0.0, 13.0, 5.5)], 0.03, steelm()) if False else None
    for sx in (-1, 1): tube([(sx * 1.5, 13.5, 4.9), (0.0, 12.0, 6.2)], 0.025, steelm())
    tube([(0.0, 14.0, 3.9), (0.0, 12.0, 6.2)], 0.025, steelm()); box((0, 12.0, 6.25), (0.2, 0.2, 0.2), dark_steel_(), bevel=0.01)
    sph((0.0, 14.5, 1.0), 0.0, white()) if False else None
    K.spot((-8, 5, 8), (0, 14, 4), 9000, (1.0, 0.6, 0.35), 50, 0.8); K.point((0, 11.5, 6.3), 400, (1.0, 0.1, 0.08), 0.1)
    K.haze((0, 20, 3), (60, 60, 10), 0.004, (1.0, 0.6, 0.45), 0.5)
    cam((-2.0, 3.0, 1.5), (0.2, 14.0, 4.6), lens=30, fstop=3.5, focus=(0, 13.0, 4.5))

# ---------- 10 scams and the unknown ----------
def unknown_caller():
    _desk_bg(glow=((0.3, 0.9, 0.5), (0.2, 0.3, 0.9)))
    box((0, 1.65, 0.38), (0.5, 0.35, 0.76), dark_oak(), bevel=0.01)
    P = phone((0, 1.6, 0.9), 0.0, False, (0.05, 0.06, 0.1), 3.0, w=0.095, h=0.2)
    g = emit((0.5, 0.55, 0.65), 5)
    pcyl(P, 0, False, 0, 0.035, 0.0016, 0.026, 0.003, g); psph(P, 0, 0.042, 0.0026, 0.012, emit((0.05, 0.06, 0.1), 3)); pbox(P, 0, False, 0, 0.016, 0.0028, 0.034, 0.018, 0.002, emit((0.05, 0.06, 0.1), 3), 0.007)   # a blank avatar: head and shoulders shape, no face
    for sx, col in ((-0.03, (1.0, 0.15, 0.1)), (0.03, (0.2, 0.95, 0.35))):
        pcyl(P, 0, False, sx, -0.065, 0.0016, 0.016, 0.003, emit(col, 8))
    for k, r in enumerate((0.06, 0.085, 0.11)): pass
    for k, r in enumerate((0.07, 0.1, 0.13)):
        torus((0, 1.58, 0.9 + 0.01), r, 0.0012, emit((0.3, 0.9, 0.5), 3.5 - k), (R90, 0, 0))
    K.area((0.4, 0.4, 1.7), (0, 1.6, 0.95), 90, (0.5, 0.9, 0.6), 1.2); K.point((0, 1.4, 0.9), 12, (0.3, 0.9, 0.5), 0.1)
    cam((0.1, 0.5, 0.93), (0, 1.6, 0.9), lens=65, fstop=1.8, focus=(0, 1.6, 0.9)); K.haze((0, 2.3, 1.3), (4, 4, 2.6), 0.01, (0.4, 0.8, 0.6), 0.3)

def hacker_silhouette():
    K.flat_world((0.01, 0.015, 0.03), 0.15)
    box((0, 3.0, -0.05), (8, 6, 0.1), mat((0.04, 0.04, 0.05), 0.5, scale=3, var=0.1, bump=0.03, dist=0.001, coat=0.3), bevel=0)
    box((0, 4.2, 1.5), (8, 0.1, 3.2), paint((0.02, 0.03, 0.05)), bevel=0)
    desk((0, 2.6, 0), (1.6, 0.7), mat((0.08, 0.08, 0.1), 0.4, scale=6, var=0.04, bump=0.03, dist=0.001), 0.74)
    # laptop: base and a glowing screen facing the figure (the camera sees the back of the lid? no: the screen faces away, so only its glow is seen as rim light)
    box((0, 2.7, 0.762), (0.34, 0.24, 0.015), dark_steel_(), bevel=0.004)
    box((0, 2.82, 0.88), (0.34, 0.01, 0.22), emit((0.3, 0.9, 0.5), 7), (-0.2, 0, 0), bevel=0)
    # figure seen from behind: hood, shoulders, torso, dark fabric, no face
    cloth = fabric((0.03, 0.03, 0.04))
    sph((0, 1.98, 1.34), 0.14, cloth, (1, 1, 1.15)); sph((0, 1.98, 1.22), 0.11, cloth, (1.3, 1, 0.8))
    box((0, 2.0, 0.98), (0.5, 0.26, 0.5), cloth, bevel=0.12); box((0, 2.2, 0.8), (0.3, 0.2, 0.1), cloth, (0.3, 0, 0), bevel=0.04)
    for sx in (-1, 1): box((sx * 0.3, 2.3, 0.95), (0.1, 0.5, 0.12), cloth, (0.2, 0, sx * -0.3), bevel=0.04)
    chair((0, 1.7, 0), 0.0, (0.03, 0.03, 0.04))
    K.point((0, 2.7, 1.0), 14, (0.3, 0.9, 0.5), 0.15); K.area((0, 4.0, 1.5), (0, 2.0, 1.2), 12, (0.3, 0.9, 0.5), 2)
    K.haze((0, 2.8, 1.0), (4, 3, 2), 0.02, (0.3, 0.8, 0.5), 0.4)
    cam((0.3, 0.2, 1.3), (0, 2.1, 1.1), lens=32, fstop=2.2, focus=(0, 2.0, 1.2))

def message_door():
    _dusk()
    box((0, 8, -0.05), (30, 16, 0.1), concrete_(), bevel=0)
    box((0, 12.2, 1.4), (1.1, 0.08, 2.4), mat((0.15, 0.25, 0.4), 0.4, scale=6, var=0.04, bump=0.05, dist=0.001, coat=0.3), bevel=0.01)
    box((0, 12.4, 1.4), (1.5, 0.3, 2.6), brick_(), bevel=0.01) if False else None
    for x in (-2.5, 2.5): box((x, 12.4, 1.4), (3.4, 0.3, 2.8), brick_(), bevel=0.01)
    box((0, 12.4, 2.9), (1.8, 0.3, 0.3), brick_(), bevel=0.01)
    box((0, 12.1, 2.65), (0.5, 0.05, 0.2), emit((1.0, 0.8, 0.5), 25), bevel=0.004)
    K.point((0, 11.9, 2.6), 300, (1.0, 0.75, 0.45), 0.2)
    P = phone((0.05, 9.0, 1.28), -0.2, False, (0.06, 0.07, 0.12), 3.0, w=0.075, h=0.16)
    pbox(P, -0.2, False, 0, 0.01, 0.0016, 0.05, 0.034, 0.003, emit((0.95, 0.97, 1.0), 6), 0.004)
    prism([(-0.025, 0.0), (0.0, -0.02), (0.025, 0.0)], 0.003, emit((0.2, 0.3, 0.6), 4), P(0, 0.027, 0.0061), (0, 0, -0.2), axis="y")
    pcyl(P, -0.2, False, 0.026, 0.028, 0.0022, 0.011, 0.003, emit((1.0, 0.1, 0.08), 10))
    K.area((0.5, 8.3, 1.9), (0.05, 9.0, 1.28), 40, (0.6, 0.7, 1.0), 0.8)
    K.haze((0, 11, 1.5), (14, 10, 4), 0.012, (1.0, 0.7, 0.5), 0.5)
    cam((0.15, 8.6, 1.3), (0.0, 9.0, 1.28), lens=70, fstop=1.8, focus=(0.05, 9.0, 1.28))

def shopping_basket():
    K.flat_world((0.55, 0.5, 0.45), 0.6)
    room(4.0, 4.2, 2.8, wall=(0.7, 0.68, 0.62), floor=floor_wood())
    window(0.5, 4.2, 1.5, 1.6, 1.3, glow=(1.0, 0.92, 0.75), energy=9)
    K.area((0.5, 3.8, 1.6), (0, 2.0, 0.8), 700, (1.0, 0.9, 0.7), 2.4)
    desk((0, 2.2, 0), (1.5, 0.9), pale_wood(), 0.74)
    pl = plastic((0.15, 0.4, 0.75), 0.4)
    box((0.0, 2.2, 0.8), (0.46, 0.3, 0.12), pl, bevel=0.02)
    for sx in (-1, 1): box((sx * 0.235, 2.2, 0.99), (0.02, 0.26, 0.04), pl, bevel=0.005)
    torus((0.0, 2.2, 0.99), 0.2, 0.012, pl, (0, 0, 0)) if False else None
    for k, (u, c) in enumerate(((-0.12, (0.8, 0.15, 0.1)), (0.0, (0.95, 0.75, 0.1)), (0.12, (0.2, 0.6, 0.25)))):
        box((u, 2.2, 0.95), (0.1, 0.1, 0.24), plastic(c), bevel=0.012)
    sph((-0.15, 2.3, 0.92), 0.055, mat((0.85, 0.2, 0.1), 0.4, scale=8, var=0.1, bump=0.05, dist=0.001, coat=0.3))
    sph((0.17, 2.1, 0.91), 0.05, mat((0.9, 0.7, 0.15), 0.4, scale=8, var=0.1, bump=0.05, dist=0.001, coat=0.3))
    chair((0, 1.5, 0), 0.0, (0.5, 0.35, 0.2)); mug((0.55, 2.15, 0.74))
    K.haze((0, 2.4, 1.3), (4, 4, 2.8), 0.008, (1.0, 0.93, 0.8), 0.5)
    cam((0.4, 0.7, 1.25), (0.0, 2.2, 0.85), lens=36, fstop=2.2, focus=(0.0, 2.2, 0.9))
