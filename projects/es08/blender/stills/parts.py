"""es07 building blocks: phones with generic icons, desks, rooms. Metres, Z up, camera looks along +Y. No logos, no faces, no readable text."""
import math, random
import bpy
from mathutils import Vector
from helpers import *
import essay_kit as K

COOL = (0.6, 0.72, 1.0); WARM = (1.0, 0.7, 0.4); NIGHT = (0.02, 0.03, 0.07)

def paint(c=(0.3, 0.32, 0.4)): return mat(c, 0.75, scale=3.5, var=0.07, bump=0.2, dist=0.003)
def fabric(c): return mat(c, 0.92, scale=60, var=0.1, bump=0.8, dist=0.002)
def plastic(c, rough=0.35): return mat(c, rough, scale=30, var=0.05, bump=0.04, dist=0.001, coat=0.2)
def paper(c=(0.9, 0.88, 0.82)): return mat(c, 0.82, scale=40, var=0.05, bump=0.1, dist=0.001)
def oak(): return wood((0.3, 0.17, 0.08), "x", 0.38)
def dark_oak(): return wood((0.1, 0.05, 0.025), "x", 0.3)
def floor_wood(): return wood((0.22, 0.12, 0.06), "x", 0.45)
def carpet(c=(0.14, 0.16, 0.22)): return mat(c, 0.95, scale=80, var=0.12, bump=1.0, dist=0.003)
def steelm(): return metal((0.62, 0.64, 0.68), 0.32, 14)
def white(): return mat((0.85, 0.85, 0.85), 0.6, scale=4, var=0.04, bump=0.05, dist=0.001)

def room(w=3.6, d=4.2, h=2.6, wall=(0.22, 0.26, 0.38), floor=None, y0=0.0, front=False):
    """Back wall at y0+d, left/right walls, floor, ceiling; open at the camera side."""
    wm = paint(wall); fm = floor or floor_wood()
    box((0, y0 + d / 2, -0.05), (w, d, 0.1), fm, bevel=0)
    box((0, y0 + d / 2, h + 0.05), (w, d, 0.1), paint((0.4, 0.4, 0.45)), bevel=0)
    box((0, y0 + d + 0.05, h / 2), (w, 0.1, h), wm, bevel=0)
    box((-w / 2 - 0.05, y0 + d / 2, h / 2), (0.1, d, h), wm, bevel=0)
    box((w / 2 + 0.05, y0 + d / 2, h / 2), (0.1, d, h), wm, bevel=0)
    box((0, y0 + d - 0.0, 0.05), (w, 0.03, 0.1), white(), bevel=0.004)         # skirting

def window(x, y, z, w=1.1, h=1.3, on_wall="back", glow=(0.5, 0.65, 1.0), energy=5.0):
    """A window with frame, glass pane that glows (night or day), mullion and sill."""
    if on_wall == "back":
        box((x, y - 0.02, z), (w, 0.03, h), emit(glow, energy), bevel=0)
        for sx in (-1, 1): box((x + sx * w / 2, y - 0.03, z), (0.06, 0.06, h + 0.06), white(), bevel=0.004)
        for sz in (-1, 1): box((x, y - 0.03, z + sz * h / 2), (w + 0.06, 0.06, 0.06), white(), bevel=0.004)
        box((x, y - 0.03, z), (0.03, 0.05, h), white(), bevel=0.003); box((x, y - 0.03, z), (w, 0.05, 0.03), white(), bevel=0.003)
        box((x, y - 0.1, z - h / 2 - 0.04), (w + 0.2, 0.18, 0.04), white(), bevel=0.006)

def phone(loc, yaw=0.0, flat=False, screen=(0.1, 0.3, 0.8), glow=3.0, w=0.072, h=0.152, name="phone", dark=False):
    """A generic smartphone: aluminium body, bezel, glowing screen. Returns a mapper (u, v, n) -> world so icons sit on the glass.
    upright: screen faces the camera (-Y), v is up. flat: screen faces up, v is +Y."""
    c, s = math.cos(yaw), math.sin(yaw)
    def P(u, v, n):
        if flat: x, y, z = u, v, n
        else: x, y, z = u, -n, v
        return (loc[0] + x * c - y * s, loc[1] + x * s + y * c, loc[2] + z)
    t = 0.0075
    body = mat((0.07, 0.07, 0.085), 0.3, 1.0, scale=40, var=0.06, bump=0.02, dist=0.0005)
    rot = (0, 0, yaw)
    sz = (w, h, t) if flat else (w, t, h)
    box(P(0, 0, 0), sz, body, rot, bevel=0.0045)
    scr = (w - 0.006, h - 0.008, 0.001) if flat else (w - 0.006, 0.001, h - 0.008)
    m = mat((0.01, 0.01, 0.012), 0.1, scale=50, var=0.02, bump=0, dist=0, coat=0.5) if dark else emit(screen, glow)
    box(P(0, 0, t / 2 + 0.0004), scr, m, rot, bevel=0)
    if not dark:
        pass
    # camera island on the back
    box(P(-w * 0.2, h * 0.36, -t / 2 - 0.002), ((0.026, 0.026, 0.003) if flat else (0.026, 0.003, 0.026)), mat((0.03, 0.03, 0.035), 0.2, 0.6, scale=30, var=0.05, bump=0, dist=0), rot, bevel=0.004)
    return P

def pbox(P, yaw, flat, u, v, n, su, sv, sn, m, bevel=0.002):
    box(P(u, v, n + 0.0035), (su, sv, sn) if flat else (su, sn, sv), m, (0, 0, yaw), bevel=bevel)
def pcyl(P, yaw, flat, u, v, n, r, d, m):
    cyl(P(u, v, n + 0.0035), r, d, m, (0, 0, yaw) if flat else (math.pi / 2, 0, yaw), v=40)
def psph(P, u, v, n, r, m, s=(1, 1, 1)): sph(P(u, v, n + 0.0035), r, m, s)

def banknote(loc, yaw=0.0, colour=(0.3, 0.55, 0.38), size=(0.156, 0.066)):
    """One generic banknote: coloured paper, lighter border, a stripe and a plain oval, no portrait, no text."""
    rot = (0, 0, yaw)
    box(loc, (size[0], size[1], 0.0006), mat(colour, 0.7, scale=60, var=0.06, bump=0.1, dist=0.0003), rot, bevel=0)

def note_stack(loc, n=40, colour=(0.3, 0.55, 0.38), yaw=0.0, seed=1):
    """A neat block of banknotes with slight drift, a lighter top note with border and a wide stripe."""
    rnd = random.Random(seed)
    top = loc[2]
    for k in range(n):
        d = (rnd.uniform(-0.002, 0.002), rnd.uniform(-0.002, 0.002))
        box((loc[0] + d[0], loc[1] + d[1], loc[2] + k * 0.00075 + 0.0004), (0.156, 0.066, 0.0007), mat(colour, 0.7, scale=60, var=0.05, bump=0.1, dist=0.0003), (0, 0, yaw + rnd.uniform(-0.01, 0.01)), bevel=0)
    z = loc[2] + n * 0.00075 + 0.0009
    box((loc[0], loc[1], z), (0.15, 0.06, 0.0004), mat(tuple(min(1, v * 1.35) for v in colour), 0.6, scale=60, var=0.04, bump=0.05, dist=0.0002), (0, 0, yaw), bevel=0)
    box((loc[0] + 0.02 * math.cos(yaw), loc[1] + 0.02 * math.sin(yaw), z + 0.0004), (0.012, 0.062, 0.0003), metal((0.8, 0.8, 0.9), 0.25, 20), (0, 0, yaw), bevel=0)
    return z

def desk(loc=(0, 1.2, 0), size=(1.6, 0.75), top=None, h=0.74, legs=True):
    x, y, z = loc
    box((x, y, h - 0.02), (size[0], size[1], 0.04), top or oak(), bevel=0.006)
    if legs:
        for sx in (-1, 1):
            for sy in (-1, 1): box((x + sx * (size[0] / 2 - 0.05), y + sy * (size[1] / 2 - 0.05), (h - 0.04) / 2), (0.05, 0.05, h - 0.04), top or oak(), bevel=0.004)

def lamp(loc, colour=WARM, energy=60, on=True, target=None):
    x, y, z = loc
    cyl((x, y, z + 0.01), 0.07, 0.02, steelm()); cyl((x, y, z + 0.15), 0.008, 0.3, steelm())
    box((x + 0.07, y, z + 0.3), (0.2, 0.012, 0.012), steelm(), (0, -0.5, 0), bevel=0)
    cone((x + 0.15, y, z + 0.33), 0.05, 0.1, 0.1, mat((0.1, 0.35, 0.2), 0.4, 0.2, scale=10, var=0.05, bump=0.05, dist=0.001), (math.pi, 0, 0))
    if on:
        sph((x + 0.15, y, z + 0.27), 0.022, emit(colour, 25))
        K.spot((x + 0.15, y, z + 0.3), target or (x + 0.15, y, 0), energy, colour, 70, 0.7)

def chair(loc, yaw=0.0, colour=(0.12, 0.2, 0.34)):
    x, y, z = loc
    box((x, y, 0.45), (0.42, 0.42, 0.05), fabric(colour), (0, 0, yaw), bevel=0.012)
    box((x - 0.2 * math.sin(yaw) * -1, y + 0.2 * math.cos(yaw) * -1 * -1, 0.75), (0.42, 0.04, 0.4), fabric(colour), (0, 0, yaw), bevel=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            px = x + (sx * 0.18) * math.cos(yaw) - (sy * 0.18) * math.sin(yaw); py = y + (sx * 0.18) * math.sin(yaw) + (sy * 0.18) * math.cos(yaw)
            cyl((px, py, 0.22), 0.012, 0.44, steelm())

def book(loc, size=(0.2, 0.28, 0.03), colour=(0.4, 0.1, 0.1), yaw=0.0):
    box(loc, size, mat(colour, 0.6, scale=30, var=0.1, bump=0.2, dist=0.001), (0, 0, yaw), bevel=0.003)
    box((loc[0], loc[1], loc[2]), (size[0] - 0.01, size[1] - 0.005, size[2] - 0.006), paper(), (0, 0, yaw), bevel=0)

def mug(loc, colour=(0.8, 0.8, 0.78)):
    cyl((loc[0], loc[1], loc[2] + 0.05), 0.04, 0.1, mat(colour, 0.35, scale=20, var=0.04, bump=0.02, dist=0.0005, coat=0.4))
    torus((loc[0] + 0.045, loc[1], loc[2] + 0.05), 0.025, 0.006, mat(colour, 0.35, scale=20, var=0.04, bump=0.02, dist=0.0005), (math.pi / 2, 0, 0))

def monitor(loc, w=0.55, h=0.32, colour=(0.2, 0.7, 0.9), strength=2.0, rows=6, seed=1, yaw=0.0):
    """A screen showing a list: coloured dots and bars on rows (no readable text)."""
    x, y, z = loc
    rnd = random.Random(seed); rot = (0, 0, yaw)
    box((x, y, z), (w + 0.03, 0.03, h + 0.03), mat((0.03, 0.03, 0.035), 0.3, 0.5, scale=30, var=0.05, bump=0, dist=0), rot, bevel=0.006)
    box((x, y - 0.017, z), (w, 0.004, h), emit((colour[0] * 0.25, colour[1] * 0.25, colour[2] * 0.25), strength * 0.7), rot, bevel=0)
    for r in range(rows):
        zz = z + h / 2 - 0.045 - r * (h - 0.07) / max(1, rows - 1)
        sph((x - w / 2 + 0.045, y - 0.02, zz), 0.012, emit((rnd.random(), rnd.random() * 0.6 + 0.3, rnd.random() * 0.6 + 0.4), strength * 1.6), (1, 0.4, 1))
        box((x - w / 2 + 0.07 + (rnd.uniform(0.1, 0.34)) / 2, y - 0.021, zz), (rnd.uniform(0.1, 0.34), 0.002, 0.012), emit(colour, strength), rot, bevel=0)
    box((x, y + 0.03, z - h / 2 - 0.1), (0.04, 0.03, 0.2), steelm(), bevel=0.003)
    box((x, y + 0.03, z - h / 2 - 0.2), (0.22, 0.14, 0.012), steelm(), bevel=0.003)


# ---------- es08 additions ----------
def shelf_unit(x, y, w=1.6, h=1.9, depth=0.45, yaw=0.0, seed=1, palette=None, rows=5):
    """A supermarket gondola: steel uprights, shelves and rows of generic coloured packs (no labels)."""
    rnd = random.Random(seed)
    palette = palette or [(0.8, 0.15, 0.1), (0.95, 0.75, 0.1), (0.1, 0.5, 0.25), (0.15, 0.3, 0.7), (0.9, 0.9, 0.85), (0.85, 0.4, 0.1)]
    c, s = math.cos(yaw), math.sin(yaw)
    def W(u, v): return (x + u * c - v * s, y + u * s + v * c)
    for sx in (-1, 1):
        px, py = W(sx * w / 2, 0); box((px, py, h / 2), (0.04, depth, h), steelm(), (0, 0, yaw), bevel=0.003)
    bx, by = W(0, depth / 2 - 0.01); box((bx, by, h / 2), (w, 0.02, h), paint((0.85, 0.85, 0.85)), (0, 0, yaw), bevel=0)
    for r in range(rows):
        z = 0.2 + r * (h - 0.25) / (rows - 1)
        px, py = W(0, 0); box((px, py, z), (w, depth, 0.025), steelm(), (0, 0, yaw), bevel=0.002)
        n = int(w / 0.12)
        for k in range(n):
            u = -w / 2 + 0.07 + k * 0.12
            ph = rnd.uniform(0.12, 0.26)
            px, py = W(u, 0.0)
            box((px, py, z + 0.0125 + ph / 2), (0.1, depth * 0.8, ph), plastic(rnd.choice(palette)), (0, 0, yaw), bevel=0.006)
        px, py = W(0, -depth / 2 - 0.005); box((px, py, z - 0.02), (w, 0.01, 0.05), mat((0.95, 0.9, 0.2), 0.5, bump=0), (0, 0, yaw), bevel=0)   # blank price rail

def ceiling_strips(x0, x1, y0, y1, z, step=2.4, energy=90, colour=(0.9, 0.95, 1.0)):
    y = y0
    while y < y1:
        box((0.5 * (x0 + x1), y, z), (x1 - x0 - 0.4, 0.1, 0.04), emit(colour, 9), bevel=0.004)
        K.area((0.5 * (x0 + x1), y, z - 0.05), (0.5 * (x0 + x1), y, 0), energy, colour, 1.2)
        y += step

def server_rack(x, y, yaw=0.0, red_at=None, seed=1):
    rnd = random.Random(seed)
    c, s = math.cos(yaw), math.sin(yaw)
    box((x, y, 1.0), (0.6, 0.9, 2.0), mat((0.05, 0.05, 0.06), 0.4, 0.5, scale=20, var=0.05, bump=0.02, dist=0.001), (0, 0, yaw), bevel=0.01)
    for k in range(18):
        z = 0.2 + k * 0.1
        f = -0.455
        px, py = x + f * -s, y + f * c
        box((px, py, z), (0.52, 0.01, 0.075), mat((0.1, 0.1, 0.12), 0.35, 0.7, scale=40, var=0.05, bump=0.05, dist=0.0005), (0, 0, yaw), bevel=0.002)
        for j in range(6):
            lx = -0.2 + j * 0.035
            red = red_at is not None and k == red_at and j == 0
            col = (1.0, 0.05, 0.03) if red else rnd.choice([(0.1, 1.0, 0.3), (0.1, 1.0, 0.3), (0.2, 0.6, 1.0)])
            px2, py2 = x + lx * c - (f - 0.007) * s, y + lx * s + (f - 0.007) * c
            box((px2, py2, z), (0.012, 0.004, 0.012), emit(col, 60 if red else 12), (0, 0, yaw), bevel=0)
