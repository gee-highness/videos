"""House, street, tower, town, vault and coin pictures."""
import math, random
import bpy
from mathutils import Vector, Matrix
from helpers import *

WARM = (1.0, 0.56, 0.22)


# ---------- trees, lamps, ground ----------
_LEAF = {}


def _clump(colour):
    """One reusable cluster of leaf cards."""
    if colour not in _LEAF or _LEAF[colour].name not in bpy.data.meshes:
        rnd = random.Random(31); verts = []; faces = []
        for _ in range(260):
            c = Vector((rnd.gauss(0, 0.3), rnd.gauss(0, 0.3), rnd.gauss(0, 0.26)))
            M = Matrix.Rotation(rnd.uniform(0, 6.3), 3, "Z") @ Matrix.Rotation(rnd.uniform(-1.1, 1.1), 3, "X")
            n = len(verts); l, w = rnd.uniform(0.09, 0.15), rnd.uniform(0.045, 0.07)
            verts += [c + M @ Vector(p) for p in ((-l, 0, 0), (0, -w, 0.015), (l, 0, 0), (0, w, 0.015))]
            faces.append((n, n + 1, n + 2, n + 3))
        me = bpy.data.meshes.new("leaves"); me.from_pydata(verts, [], faces); me.update()
        me.materials.append(mat(colour, 0.6, scale=3, var=0.45, bump=0))
        _LEAF[colour] = me
    return _LEAF[colour]


def tree(x, y, h, rnd, colour=(0.045, 0.06, 0.016)):
    bark = mat((0.04, 0.028, 0.018), 0.9, scale=6, var=0.4, bump=0.8, dist=0.05, stretch=(8, 8, 1))
    lathe([(0.2, 0), (0.15, h * 0.2), (0.11, h * 0.45), (0.04, h * 0.7)], bark, (x, y, 0), seg=16)
    for _ in range(7):
        a = rnd.uniform(0, 6.3); r = rnd.uniform(0.8, h * 0.28)
        tube([(x, y, h * rnd.uniform(0.35, 0.55)), (x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, h * 0.62), (x + math.cos(a) * r, y + math.sin(a) * r, h * rnd.uniform(0.68, 0.86))], 0.035, bark)
    src = obj("clump", _clump(colour), loc=(x, y, h * 0.75)); src.scale = (1.6, 1.6, 1.5)
    for _ in range(int(h * 5)):
        a = rnd.uniform(0, 6.3); r = math.sqrt(rnd.random()) * h * 0.32
        inst(src, (x + math.cos(a) * r, y + math.sin(a) * r, h * 0.74 + rnd.uniform(-0.17, 0.22) * h), (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 6)), (rnd.uniform(0.9, 1.5),) * 3)


def shrub(x, y, s, rnd, colour=(0.028, 0.055, 0.02)):
    src = obj("sh", _clump(colour), loc=(x, y, s * 0.45)); src.scale = (s, s, s * 0.8)


def street_lamp(x, y, on=1.0, h=4.6):
    iron = metal((0.025, 0.03, 0.03), 0.45)
    lathe([(0.14, 0), (0.12, 0.25), (0.065, 0.4), (0.045, h - 0.35), (0.08, h - 0.3), (0.05, h - 0.25)], iron, (x, y, 0), seg=16)
    lathe([(0.09, h - 0.25), (0.2, h + 0.15)], glass((1.0, 0.85, 0.6), 0.25), (x, y, 0), seg=6, smooth=False)
    lathe([(0.25, h + 0.15), (0.12, h + 0.3), (0.03, h + 0.36), (0.02, h + 0.45)], iron, (x, y, 0), seg=6, smooth=False)
    sph((x, y, h - 0.02), 0.085, emit((1.0, 0.68, 0.3), 14 * on))
    point((x, y, h - 0.35), 260 * on, (1.0, 0.66, 0.3), 0.15)


def window(x, y, z, w, h, lit=None, shutters=True, trim=None, sh=None):
    """A double-hung 6-over-6 window on a wall facing -Y at depth y."""
    trim = trim or mat((0.68, 0.66, 0.6), 0.5, scale=10)
    pane = emit(lit, 2.6) if lit else mat((0.012, 0.017, 0.03), 0.06, scale=2, var=0.3, bump=0.02, coat=1.0)
    box((x, y - 0.005, z), (w, 0.02, h), pane, bevel=0)
    if lit:
        for s in (-1, 1): box((x + s * w * 0.36, y - 0.018, z), (w * 0.24, 0.004, h), emit((0.72, 0.3, 0.1), 0.9), bevel=0)
        box((x, y - 0.019, z + h * 0.4), (w, 0.004, h * 0.2), emit((0.55, 0.24, 0.09), 0.9), bevel=0)
    for dz in (h / 2 + 0.05, -h / 2 - 0.03): box((x, y - 0.06, z + dz), (w + 0.2, 0.13, 0.09), trim, bevel=0.012)
    for dx in (-w / 2 - 0.035, w / 2 + 0.035): box((x + dx, y - 0.045, z), (0.07, 0.09, h + 0.08), trim, bevel=0.01)
    box((x, y - 0.05, z), (w, 0.05, 0.05), trim, bevel=0.006)
    for dx in (-w / 6, w / 6): box((x + dx, y - 0.03, z), (0.022, 0.03, h), trim, bevel=0.003)
    for dz in (-h / 4, h / 4): box((x, y - 0.03, z + dz), (w, 0.03, 0.022), trim, bevel=0.003)
    if shutters:
        sh = sh or mat((0.018, 0.055, 0.035), 0.45, scale=12)
        for s in (-1, 1):
            cx = x + s * (w / 2 + 0.29)
            box((cx, y - 0.025, z), (0.4, 0.035, h + 0.06), sh, bevel=0.006)
            for i in range(int(h / 0.09)): box((cx, y - 0.05, z - h / 2 + 0.07 + i * 0.09), (0.3, 0.025, 0.05), sh, rot=(0.5, 0, 0), bevel=0.004)


def house(night=False, lamp=1.0, upstairs=True):
    """The 1921 Dutch Colonial: 17 x 10.5 m, gambrel roof, five bays, pedimented portico. Front wall at y = 0."""
    rnd = random.Random(55)
    stucco = mat((0.5, 0.41, 0.27), 0.92, scale=1.4, var=0.1, bump=0.55, dist=0.03)
    trim = mat((0.68, 0.66, 0.6), 0.5, scale=10)
    roof = mat((0.035, 0.038, 0.048), 0.75, scale=2.5, var=0.5, bump=0.9, dist=0.05, stretch=(1, 1, 5))
    brick = mat((0.2, 0.065, 0.035), 0.88, scale=7, var=0.55, bump=0.8, dist=0.03, stretch=(1, 1, 3))
    sh = mat((0.018, 0.055, 0.035), 0.45, scale=12)
    box((0, 5.25, 3.0), (17, 10.5, 6.0), stucco, bevel=0.03)
    box((0, 5.25, 0.3), (17.12, 10.62, 0.6), brick, bevel=0.02)
    for i in range(3): box((0, -0.012, 0.15 + i * 0.2), (17.12, 0.004, 0.012), mat((0.35, 0.3, 0.25), 0.9), bevel=0)
    # gambrel roof, ridge running east-west
    prism([(-0.55, 6.0), (1.35, 8.0), (5.25, 9.5), (9.15, 8.0), (11.05, 6.0)], 17.6, roof, axis="x", bevel=0.04)
    for s in (-1, 1):
        prism([(0.0, 6.0), (1.55, 7.8), (5.25, 9.22), (8.95, 7.8), (10.5, 6.0)], 0.05, stucco, loc=(s * 8.81, 0, 0), axis="x")
    for i in range(1, 9):
        t = i / 9
        box((0, -0.55 + 1.9 * t - 0.02, 6.0 + 2.0 * t), (17.62, 0.03, 0.025), mat((0.02, 0.022, 0.03), 0.8), bevel=0)
    box((0, -0.5, 5.97), (17.7, 0.28, 0.2), trim, bevel=0.03)
    # shed dormer with three windows
    box((0, 1.35, 7.1), (7.0, 1.6, 1.35), stucco, bevel=0.02)
    prism([(0.3, 7.82), (0.42, 7.98), (4.2, 8.75), (4.2, 8.62)], 7.5, roof, axis="x", bevel=0.02)
    for x in (-2.1, 0, 2.1): window(x, 0.54, 7.12, 0.85, 0.95, None, False, trim)
    # chimney
    box((7.9, 5.25, 8.4), (0.75, 1.0, 4.0), brick, bevel=0.03)
    box((7.9, 5.25, 10.46), (0.9, 1.15, 0.14), mat((0.2, 0.18, 0.16), 0.85), bevel=0.03)
    for x in (7.72, 8.08): cyl((x, 5.25, 10.7), 0.11, 0.35, mat((0.25, 0.09, 0.05), 0.8))
    # windows: lit ones tell that someone is home
    lit_g = set() if night else {-5.8, 3.1, 5.8}
    lit_u = set() if night or not upstairs else {-3.1}
    for x in (-5.8, -3.1, 3.1, 5.8): window(x, 0, 1.95, 1.05, 1.6, WARM if x in lit_g else None, True, trim, sh)
    for x in (-5.8, -3.1, 0, 3.1, 5.8): window(x, 0, 4.7, 1.0, 1.4, WARM if x in lit_u else None, True, trim, sh)
    for x in (-8.5, 8.5):
        cyl((x * 0.995, -0.07, 3.1), 0.06, 5.7, trim)
    # entrance
    door = mat((0.13, 0.018, 0.014), 0.3, scale=3, var=0.3, bump=0.1, stretch=(18, 18, 1), coat=0.5)
    box((0, -0.03, 1.55), (1.0, 0.07, 2.15), door, bevel=0.012)
    for cx in (-0.23, 0.23):
        for cz, hh in ((0.95, 0.6), (1.72, 0.7), (2.36, 0.34)):
            for dx, dz, sx, sz in ((0, hh / 2, 0.34, 0.035), (0, -hh / 2, 0.34, 0.035), (-0.17, 0, 0.035, hh), (0.17, 0, 0.035, hh)):
                box((cx + dx, -0.072, cz + dz), (sx, 0.025, sz), door, bevel=0.008)
            box((cx, -0.068, cz), (0.24, 0.018, hh - 0.11), door, bevel=0.012)
    br = brass(0.22)
    sph((0.36, -0.13, 1.45), 0.045, br); cyl((0.36, -0.08, 1.45), 0.016, 0.08, br, rot=(R90, 0, 0))
    box((0.36, -0.07, 1.45), (0.08, 0.015, 0.24), br, bevel=0.007)
    torus((0, -0.095, 1.92), 0.07, 0.011, br, rot=(R90, 0, 0)); sph((0, -0.09, 2.0), 0.03, br)
    box((0, -0.07, 1.22), (0.3, 0.012, 0.07), br, bevel=0.005)
    fan = emit(WARM, 1.6 * lamp) if not night else mat((0.015, 0.02, 0.03), 0.08, coat=1.0)
    prism([(0.5 * math.cos(a), 2.66 + 0.34 * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]], 0.04, fan, loc=(0, -0.02, 0))
    for i in range(7):
        a = math.pi * i / 6
        tube([(0, -0.055, 2.66), (0.5 * math.cos(a), -0.055, 2.66 + 0.34 * math.sin(a))], 0.011, trim, smooth=False)
    tube([(0.52 * math.cos(math.pi * i / 24), -0.05, 2.66 + 0.355 * math.sin(math.pi * i / 24)) for i in range(25)], 0.035, trim, smooth=False)
    for s in (-1, 1): box((s * 0.6, -0.06, 1.62), (0.18, 0.1, 2.3), trim, bevel=0.015)
    # portico: two columns, entablature, pediment
    for s in (-1, 1):
        lathe([(0.2, 0.5), (0.2, 0.6), (0.155, 0.66), (0.15, 1.4), (0.125, 2.9), (0.17, 2.98), (0.17, 3.06)], trim, (s * 1.05, -1.45, 0), seg=40)
        box((s * 1.05, -0.04, 1.8), (0.24, 0.08, 2.55), trim, bevel=0.012)
    box((0, -0.8, 3.17), (2.6, 1.65, 0.24), trim, bevel=0.025)
    prism([(-1.38, 3.29), (1.38, 3.29), (0, 3.98)], 1.7, stucco, (0, -0.8, 0), bevel=0.01)
    for s in (-1, 1):
        tube([(s * 1.42, -1.67, 3.31), (0, -1.67, 4.03)], 0.065, trim, smooth=False)
        prism([(0, 4.02), (s * 1.48, 3.27), (s * 1.48, 3.34), (0, 4.1)], 1.85, roof, (0, -0.82, 0))
    stone = mat((0.24, 0.23, 0.21), 0.85, scale=5, var=0.2, bump=0.4, dist=0.02)
    box((0, -0.85, 0.4), (2.9, 1.7, 0.2), stone, bevel=0.025)
    box((0, -1.9, 0.25), (2.2, 0.45, 0.17), stone, bevel=0.025)
    box((0, -2.3, 0.09), (2.4, 0.45, 0.17), stone, bevel=0.025)
    box((0, -0.5, 0.52), (0.95, 0.55, 0.025), mat((0.07, 0.045, 0.02), 0.95, scale=60, bump=1.0, dist=0.01), bevel=0.008)
    # porch lanterns either side of the door
    for s in (-1, 1):
        x = s * 0.86
        box((x, -0.16, 2.3), (0.05, 0.2, 0.03), br, bevel=0.006)
        lathe([(0.055, -0.13), (0.085, 0.09)], glass((1.0, 0.8, 0.5), 0.2), (x, -0.27, 2.22), seg=4, smooth=False)
        lathe([(0.11, 0.09), (0.04, 0.17), (0.012, 0.22)], br, (x, -0.27, 2.22), seg=4, smooth=False)
        sph((x, -0.27, 2.2), 0.036, emit((1.0, 0.65, 0.28), 22 * lamp + 0.05))
        point((x, -0.34, 2.2), 28 * lamp, (1.0, 0.64, 0.28), 0.05)
    for s in (-1, 1):
        lathe([(0.001, 0), (0.2, 0), (0.27, 0.42), (0.3, 0.45), (0.25, 0.46)], mat((0.28, 0.1, 0.05), 0.8, scale=8, bump=0.3), (s * 1.28, -1.35, 0.5))
        shrub(s * 1.28, -1.35, 0.55, rnd); inst(bpy.data.objects[-1] if False else obj("b", _clump((0.028, 0.055, 0.02)), loc=(0, 0, 0)), (s * 1.28, -1.35, 1.0), scale=(0.45, 0.45, 0.4))
    return rnd


def yard(rnd, night=False, lamp=1.0):
    grass = mat((0.024, 0.043, 0.013), 0.95, scale=3, var=0.55, bump=1.0, dist=0.06)
    conc = mat((0.17, 0.165, 0.155), 0.9, scale=3, var=0.22, bump=0.5, dist=0.015)
    box((0, 20, -0.1), (120, 80, 0.2), grass, bevel=0)
    box((0, -5.2, 0.012), (1.25, 5.8, 0.03), conc, bevel=0.005)
    for i in range(6): box((0, -3.0 - i, 0.03), (1.25, 0.018, 0.004), mat((0.04, 0.04, 0.04), 0.9), bevel=0)
    box((0, -9.1, 0.015), (120, 2.0, 0.035), conc, bevel=0)
    for i in range(-30, 31): box((i * 1.8, -9.1, 0.035), (0.02, 2.0, 0.004), mat((0.04, 0.04, 0.04), 0.9), bevel=0)
    box((0, -10.2, 0.05), (120, 0.18, 0.18), conc, bevel=0.03)
    box((0, -17, -0.05), (120, 13.4, 0.08), mat((0.012, 0.013, 0.015), 0.55, scale=9, var=0.45, bump=0.7, dist=0.012), bevel=0)
    for i in range(-14, 15): box((i * 4.0, -15.6, -0.006), (1.8, 0.12, 0.004), mat((0.3, 0.24, 0.05), 0.7, var=0.4), bevel=0)
    for _ in range(420):
        x, y = rnd.uniform(-9, 9), rnd.uniform(-10, -2.4)
        box((x, y, 0.035), (0.07, 0.045, 0.004), mat((0.22, 0.09, 0.015), 0.8) if _ < 1 else bpy.data.materials.get("leaf_dead") or _dead(), rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 6)), bevel=0)
    for x in range(-11, 12):
        if abs(x) < 2: continue
        for k in range(2): shrub(x * 0.75 + rnd.uniform(-0.15, 0.15), -7.9 + k * 0.2, rnd.uniform(0.55, 0.68), rnd)
    for x in (-7.0, -4.4, 4.4, 7.0):
        for k in range(3): shrub(x + rnd.uniform(-0.8, 0.8), -0.55, rnd.uniform(0.7, 0.95), rnd)
    iron = metal((0.02, 0.022, 0.025), 0.4)
    for s in (-1, 1):
        for i in range(34):
            x = s * (1.0 + i * 0.19)
            cyl((x, -8.0, 0.5), 0.012, 1.0, iron, v=8); cone((x, -8.0, 1.04), 0.026, 0.001, 0.09, iron, v=8)
        for z in (0.25, 0.85): box((s * 4.2, -8.0, z), (6.5, 0.03, 0.035), iron, bevel=0.004)
    street_lamp(-9.5, -9.8, lamp); street_lamp(10.5, -9.8, lamp)
    tree(-12.5, 2.0, 11, rnd); tree(14.5, 13.0, 12, rnd, (0.12, 0.06, 0.012)); tree(-17, 12, 13, rnd); tree(17, 14, 12, rnd)
    for x, y in ((-24, 6), (24, 7), (-34, 16), (36, 18)):
        w = mat((0.13, 0.08, 0.055), 0.9, scale=3, var=0.3)
        box((x, y, 3), (9, 8, 6), w, bevel=0.03)
        prism([(y - 4.4, 6), (y, 9), (y + 4.4, 6)], 9.6, mat((0.025, 0.028, 0.035), 0.8), (x, 0, 0), axis="x")
        for dx in (-2.5, 0, 2.5):
            for z in (1.8, 4.3): box((x + dx, y - 4.02, z), (1.0, 0.03, 1.2), emit(WARM, 1.5) if rnd.random() < (0.12 if night else 0.35) else mat((0.015, 0.02, 0.03), 0.1), bevel=0)


def _dead():
    m = mat((0.2, 0.085, 0.015), 0.8, scale=9, var=0.5, bump=0); m.name = "leaf_dead"; return m


def _dusk(night):
    if night:
        sky((0.006, 0.012, 0.04), (0.035, 0.055, 0.13), strength=1.0)
        area((-22, -24, 24), (0, 0, 3), 8000, (0.42, 0.55, 1.0), 12)
        area((30, -14, 16), (2, 2, 4), 4500, (0.5, 0.62, 1.0), 8)
        area((24, 6, 15), (4, 2, 6), 2600, (0.35, 0.5, 1.0), 6)
    else:
        sky((0.018, 0.045, 0.13), (0.36, 0.17, 0.13), strength=1.1, band=0.3)
        area((-20, -26, 18), (0, 0, 3), 7000, (0.5, 0.64, 1.0), 14)
        area((26, 8, 12), (4, 2, 5), 3600, (1.0, 0.45, 0.25), 7)
        area((28, -16, 10), (4, 2, 4), 2600, (1.0, 0.66, 0.5), 8)
    for x in (-5.8, 3.1, 5.8):
        if not night: area((x, -0.35, 1.9), (x, -4, 0), 35, WARM, 1.0)


def _house_scene(night=False, lamp=1.0, upstairs=True, view="wide"):
    rnd = house(night, lamp, upstairs); yard(rnd, night, lamp); _dusk(night)
    haze((0, -3, 4), (60, 40, 9), 0.004 if not night else 0.006, (0.65, 0.72, 1.0))
    if view == "wide": cam((21.0, -30.0, 2.3), (1.7, 3.0, 4.4), lens=46, fstop=4.0, focus=(2, 0, 3))
    elif view == "mid": cam((2.2, -19.0, 1.7), (0.0, 0, 3.4), lens=52, fstop=3.2, focus=(0, -1.0, 2.0))
    elif view == "push": cam((0.5, -11.0, 1.6), (0.0, 0, 2.3), lens=55, fstop=2.8, focus=(0, -0.1, 1.6))
    elif view == "door": cam((1.25, -5.0, 1.65), (0.02, -0.1, 1.83), lens=62, fstop=2.2, focus=(0.25, -0.08, 1.6))


def house_wide(): _house_scene()
def house_window(): _house_scene(upstairs=False, view="wide")
def house_mid(): _house_scene(view="mid")
def house_push(): _house_scene(view="push")
def house_door(): _house_scene(view="door")
def house_night(): _house_scene(night=True, lamp=0.8, view="wide")
def house_door_night(): _house_scene(night=True, lamp=0.35, view="push")


# ---------- car and street ----------
def car(x, y, yaw, lights=True):
    """2014-class large sedan, 5.15 x 1.86 x 1.5 m, nose toward local +X."""
    root = bpy.data.objects.new("car", None); bpy.context.collection.objects.link(root)
    parts = []
    paint = mat((0.055, 0.062, 0.078), 0.22, 0.75, scale=90, var=0.18, bump=0.008, coat=1.0)
    gl = mat((0.008, 0.012, 0.018), 0.03, 0.0, scale=2, var=0.2, bump=0, coat=1.0, spec=1.0)
    chrome = metal((0.72, 0.74, 0.78), 0.12)
    rubber = mat((0.012, 0.012, 0.012), 0.85, scale=30, bump=0.3, dist=0.005)
    R, WB = 0.355, 2.84
    def arch(cx): return [(cx - 0.43 * math.cos(math.pi * i / 14), 0.3 + 0.43 * math.sin(math.pi * i / 14)) for i in range(15)]
    outline = [(-2.55, 0.42), (-2.5, 0.3)] + arch(-WB / 2) + arch(WB / 2) + [(2.42, 0.3), (2.57, 0.45), (2.55, 0.68), (2.42, 0.8), (1.95, 0.88), (1.05, 0.99), (-1.35, 1.05), (-2.3, 1.06), (-2.55, 0.92)]
    parts.append(prism(outline, 1.86, paint, bevel=0.075))
    green = [(-1.75, 1.02), (-1.05, 1.4), (-0.35, 1.5), (0.35, 1.46), (1.2, 1.0)]
    taper = lambda z: 1.0 - 0.45 * max(0, z - 1.0)
    parts.append(prism(green, 1.68, gl, taper=taper, bevel=0.05))
    parts.append(prism([(-1.06, 1.385), (-0.35, 1.485), (0.34, 1.445), (0.52, 1.37), (0.3, 1.475), (-0.35, 1.525), (-1.06, 1.43)], 1.46, paint, bevel=0.018))
    for s in (-1, 1):
        yy = s * 0.9
        parts.append(tube([(1.19, s * 0.84, 1.0), (0.35, s * 0.662, 1.455), (-0.35, s * 0.645, 1.497), (-1.05, s * 0.69, 1.405), (-1.76, s * 0.83, 1.025)], 0.022, chrome, smooth=False))
        parts.append(tube([(-0.2, s * 0.85, 1.02), (-0.28, s * 0.65, 1.49)], 0.035, paint, smooth=False))
        parts.append(tube([(1.15, s * 0.935, 0.97), (-0.4, s * 0.94, 1.02), (-1.75, s * 0.93, 1.03)], 0.012, chrome))
        parts.append(box((0.0, s * 0.94, 0.44), (2.1, 0.012, 0.045), chrome, bevel=0.005))
        for dx in (0.72, -0.26, -1.18): parts.append(box((dx, s * 0.931, 0.7), (0.012, 0.006, 0.6), rubber, bevel=0))
        for dx in (0.0, -0.95): parts.append(box((dx, s * 0.945, 0.9), (0.2, 0.03, 0.035), chrome, bevel=0.012))
        parts.append(box((1.08, s * 1.03, 1.03), (0.17, 0.24, 0.13), paint, bevel=0.055))
        parts.append(box((2.46, s * 0.62, 0.72), (0.14, 0.42, 0.075), emit((0.95, 0.97, 1.0), 9 if lights else 0.2), rot=(0, 0, -s * 0.18), bevel=0.025))
        parts.append(box((-2.545, s * 0.8, 0.82), (0.06, 0.14, 0.4), emit((1.0, 0.012, 0.004), 5 if lights else 0.4), bevel=0.025))
        for wx in (-WB / 2, WB / 2):
            first = len(parts)
            rot = (R90 * -s, 0, 0)
            tyre = lathe([(0.24, -0.11), (R - 0.03, -0.12), (R, -0.08), (R, 0.08), (R - 0.03, 0.12), (0.25, 0.115)], rubber, (wx, s * 0.82, R), rot, seg=48)
            parts.append(tyre)
            parts.append(lathe([(0.001, 0.07), (0.07, 0.085), (0.09, 0.06), (0.215, 0.05), (0.235, 0.1), (0.255, 0.118), (0.27, 0.1)], metal((0.16, 0.17, 0.19), 0.35), (wx, s * 0.82, R), rot, seg=48))
            for i in range(10):
                a = i * math.pi / 5
                parts.append(box((wx + 0.14 * math.cos(a), s * 0.918, R + 0.14 * math.sin(a)), (0.19, 0.028, 0.034), chrome, rot=(0, -a, 0), bevel=0.01))
            parts.append(cyl((wx, s * 0.93, R), 0.05, 0.03, chrome, rot=(R90, 0, 0)))
            # one empty per wheel so that it can turn when the car drives
            wheel = bpy.data.objects.new("wheel", None); bpy.context.collection.objects.link(wheel)
            wheel.parent = root; wheel.location = (wx, s * 0.82, R)
            for p in parts[first:]: p.parent = wheel; p.location = Vector(p.location) - Vector((wx, s * 0.82, R))
            del parts[first:]
    for i in range(5): parts.append(box((2.575, 0, 0.5 + i * 0.045), (0.02, 0.8, 0.016), chrome, bevel=0.005))
    parts.append(box((-2.585, 0, 0.66), (0.015, 0.33, 0.16), mat((0.6, 0.62, 0.6), 0.5), bevel=0.006))
    parts.append(box((-2.56, 0, 0.9), (0.04, 1.2, 0.025), chrome, bevel=0.008))
    for p in parts: p.parent = root
    root.location = (x, y, 0); root.rotation_euler = (0, 0, yaw)
    return root


def _dawn():
    sky((0.075, 0.15, 0.34), (0.9, 0.42, 0.24), (0.04, 0.035, 0.035), strength=1.0, band=0.28)


def _small_house(x, y, rnd, face=-1):
    """A neighbourhood house whose front faces -Y (face=-1) or +Y (face=1)."""
    col = rnd.choice(((0.2, 0.07, 0.04), (0.42, 0.34, 0.22), (0.16, 0.2, 0.24), (0.5, 0.47, 0.4)))
    w, d, h = rnd.uniform(8, 11), 8.0, rnd.uniform(4.8, 6.0)
    box((x, y, h / 2), (w, d, h), mat(col, 0.9, scale=3, var=0.25, bump=0.4, dist=0.03), bevel=0.03)
    prism([(y - d / 2 - 0.5, h), (y, h + 2.6), (y + d / 2 + 0.5, h)], w + 0.7, mat((0.03, 0.033, 0.042), 0.75, scale=3, var=0.4, bump=0.7, dist=0.04), (x, 0, 0), axis="x", bevel=0.03)
    fy = y + face * (d / 2 + 0.01)
    trim = mat((0.66, 0.64, 0.58), 0.5)
    for dx in (-w / 3, 0, w / 3):
        for z in (1.7, 4.0):
            door = dx == 0 and z < 2
            box((x + dx, fy, 1.15 if door else z), (1.0, 0.03, 2.2 if door else 1.2), mat((0.1, 0.03, 0.02), 0.4) if door else (emit(WARM, 1.6) if rnd.random() < 0.18 else mat((0.02, 0.03, 0.05), 0.08, coat=1.0)), bevel=0)
            for sx in (-0.55, 0.55): box((x + dx + sx, fy + face * 0.02, 1.15 if door else z), (0.09, 0.08, 2.3 if door else 1.35), trim, bevel=0.012)
            box((x + dx, fy + face * 0.02, (2.32 if door else z + 0.66)), (1.2, 0.08, 0.1), trim, bevel=0.012)


def _ground():
    box((60, 0, -0.1), (600, 200, 0.2), mat((0.035, 0.055, 0.018), 0.95, scale=2, var=0.5, bump=0.9, dist=0.05), bevel=0)


def street_side():
    """06: the sedan pulling out of a driveway at dawn, seen from across the street."""
    rnd = random.Random(61); _dawn(); _ground()
    asphalt = mat((0.016, 0.017, 0.02), 0.45, scale=8, var=0.4, bump=0.6, dist=0.01)
    conc = mat((0.2, 0.19, 0.175), 0.88, scale=3, var=0.2, bump=0.4, dist=0.012)
    box((0, -4.0, 0.005), (200, 9.0, 0.02), asphalt, bevel=0)
    box((0, 0.6, 0.06), (200, 0.18, 0.14), conc, bevel=0.03)
    box((0, 2.9, 0.02), (200, 1.9, 0.03), conc, bevel=0)
    box((0.4, 6.0, 0.022), (3.4, 11.0, 0.034), conc, bevel=0)
    car(0.0, -1.1, 0.0)
    _small_house(-8.5, 15, rnd); _small_house(8.5, 16, rnd); _small_house(-21, 15, rnd); _small_house(21, 15, rnd)
    for x in (-13, -4.8, 5.4, 14): tree(x, 7.5 if abs(x) < 10 else 5, rnd.uniform(7, 9), rnd, rnd.choice(((0.045, 0.06, 0.016), (0.16, 0.07, 0.012))))
    for x in range(-12, 13):
        if -2 < x < 3: continue
        shrub(x * 0.9, 10.4, rnd.uniform(0.6, 0.9), rnd)
    street_lamp(-3.6, 1.4, 0.5)
    for x in (2.9, -2.9):
        iron = metal((0.05, 0.06, 0.07), 0.5)
        cyl((x, 1.5, 0.55), 0.04, 1.1, iron); box((x, 1.5, 1.15), (0.22, 0.45, 0.24), iron, bevel=0.08)
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.4; sun.color = (1.0, 0.62, 0.36); sun.angle = 0.03
    o = obj("sun", sun); o.rotation_euler = (math.radians(70), 0, math.radians(-55))
    area((-3, -9, 5), (0, -1, 0.8), 380, (0.62, 0.74, 1.0), 6)
    area((6, -4, 2.5), (1.5, -1.1, 0.8), 130, (1.0, 0.6, 0.35), 2.5)
    haze((0, 3, 1.2), (60, 30, 2.6), 0.012, (1.0, 0.8, 0.65))
    cam((11.5, -9.6, 1.6), (0.1, -0.7, 1.15), lens=50, fstop=2.8, focus=(2.0, -1.8, 0.7))


def _tower(x, y, rnd, lit=0.36, detail=True):
    """15-storey 1960s office slab, 38 x 24 x 64 m. Long face toward -Y."""
    frame = mat((0.17, 0.19, 0.23), 0.55, 0.4, scale=0.5, var=0.1, bump=0.05)
    dark = mat((0.012, 0.022, 0.045), 0.06, 0.2, scale=0.3, var=0.35, bump=0, coat=1.0)
    lit_m = [emit((1.0, 0.62, 0.26), 2.4), emit((1.0, 0.76, 0.46), 1.7), emit((0.75, 0.85, 1.0), 1.1)]
    box((x, y, 35), (38, 24, 58), dark, bevel=0.05)
    box((x, y, 3), (34, 21, 6), mat((0.03, 0.035, 0.045), 0.2), bevel=0.05)
    for i in range(9): box((x - 17 + i * 4.25, y - 11.5, 3), (0.6, 0.6, 6), frame, bevel=0.06)
    for i in range(7): box((x - 14.9 + i * 4.25 + 2.1, y - 10.55, 2.6), (3.2, 0.05, 4.4), emit((1.0, 0.7, 0.36), 0.9), bevel=0)
    floors, fh = 14, 4.14
    for f in range(floors + 1): box((x, y, 6 + f * fh), (38.4, 24.4, 0.9), frame, bevel=0.05)
    for i in range(22):
        px = x - 19 + i * (38 / 21)
        box((px, y - 12.15, 35), (0.2, 0.34, 58), frame, bevel=0.02)
    for i in range(14):
        py = y - 12 + i * (24 / 13)
        for s in (-1, 1): box((x + s * 19.15, py, 35), (0.34, 0.2, 58), frame, bevel=0.02)
    for f in range(floors):
        run, state = 0, False
        for i in range(21):
            if run <= 0: state, run = rnd.random() < lit, rnd.randint(1, 3)
            run -= 1
            if state:
                box((x - 19 + (i + 0.5) * (38 / 21), y - 12.02, 6 + f * fh + 2.35), (1.55, 0.04, 2.7), rnd.choice(lit_m[:2] * 3 + lit_m[2:]), bevel=0)
        for i in range(13):
            for s in (-1, 1):
                if rnd.random() < lit * 0.6: box((x + s * 19.02, y - 12 + (i + 0.5) * (24 / 13), 6 + f * fh + 2.35), (0.04, 1.55, 2.7), lit_m[0], bevel=0)
    box((x, y, 66), (22, 14, 4), frame, bevel=0.15)
    for dx in (-8, 8):
        cyl((x + dx, y, 70), 0.08, 5, frame); sph((x + dx, y, 72.6), 0.35, emit((1.0, 0.02, 0.01), 14))


def street_tower():
    """06b: long lens down the street, the car ahead and the office tower in the haze."""
    rnd = random.Random(62); _dawn()
    box((0, 300, -0.1), (900, 900, 0.2), mat((0.035, 0.05, 0.02), 0.95, scale=1, var=0.5, bump=0.8, dist=0.05), bevel=0)
    box((0, 190, 0.01), (9, 420, 0.02), mat((0.018, 0.019, 0.022), 0.4, scale=6, var=0.35, bump=0.5, dist=0.01), bevel=0)
    for s in (-1, 1):
        box((s * 4.6, 190, 0.07), (0.2, 420, 0.14), mat((0.2, 0.19, 0.17), 0.9), bevel=0.02)
        box((s * 7.2, 190, 0.03), (2.0, 420, 0.03), mat((0.19, 0.18, 0.165), 0.9, var=0.2), bevel=0)
    for i in range(60): box((0, 6 + i * 6, 0.025), (0.14, 2.4, 0.004), mat((0.45, 0.34, 0.05), 0.6), bevel=0)
    car(2.0, 17, R90)
    for i in range(14):
        for s in (-1, 1):
            tree(s * 10.0 + rnd.uniform(-0.5, 0.5), 16 + i * 13 + (6 if s > 0 else 0), rnd.uniform(7.5, 9.5), rnd, rnd.choice(((0.045, 0.06, 0.016), (0.16, 0.07, 0.012), (0.1, 0.09, 0.012))))
            box((s * 22, 18 + i * 16, 3), (9, 11, rnd.uniform(5, 7)), mat(rnd.choice(((0.2, 0.08, 0.045), (0.3, 0.25, 0.18), (0.14, 0.17, 0.2))), 0.9, var=0.25), bevel=0.04)
            prism([(18 + i * 16 - 6, 6), (18 + i * 16, 8.8), (18 + i * 16 + 6, 6)], 9.6, mat((0.03, 0.032, 0.04), 0.8), (s * 22, 0, 0), axis="x")
        if i % 3 == 0:
            street_lamp(-5.6, 24 + i * 13, 0.45); street_lamp(5.6, 40 + i * 13, 0.45)
    _tower(-3, 360, rnd, 0.22)
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.2; sun.color = (1.0, 0.6, 0.34); sun.angle = 0.02
    o = obj("sun", sun); o.rotation_euler = (math.radians(74), 0, math.radians(125))
    area((8, -6, 9), (0, 20, 1), 1400, (0.62, 0.74, 1.0), 8)
    haze((0, 240, 25), (120, 380, 60), 0.0025, (1.0, 0.78, 0.66))
    cam((0.5, -8, 1.7), (0.2, 80, 8.5), lens=80, fstop=3.5, focus=(2, 18, 1.0))


# ---------- the city at night ----------
def _city(rnd):
    sky((0.003, 0.007, 0.022), (0.05, 0.075, 0.16), (0.012, 0.014, 0.022), strength=1.0, band=0.22)
    box((0, 100, -0.2), (1600, 1600, 0.2), mat((0.012, 0.014, 0.019), 0.8, scale=0.2, var=0.4, bump=0.2), bevel=0)
    walls = [mat(c, 0.9, scale=0.4, var=0.25, bump=0.2, dist=0.1) for c in ((0.12, 0.05, 0.032), (0.22, 0.19, 0.14), (0.07, 0.08, 0.1), (0.16, 0.14, 0.13))]
    lamps = emit((1.0, 0.6, 0.24), 16)
    win = [obj("w", bpy.data.meshes.new("w")) for _ in range(0)]
    wm = [emit((1.0, 0.6, 0.25), 2.0), emit((0.8, 0.86, 1.0), 1.1), emit((1.0, 0.72, 0.4), 1.2)]
    protos = []
    for m in wm:
        o = box((0, 0, -50), (1.3, 0.08, 1.5), m, bevel=0); protos.append(o)
    for gx in range(-11, 12):
        for gy in range(-8, 13):
            x, y = gx * 34 + rnd.uniform(-3, 3), gy * 34 + rnd.uniform(-3, 3)
            if abs(x) < 36 and -34 < y < 34: continue
            if -75 < x < 15 and y < -30: continue
            w, d, h = rnd.uniform(14, 24), rnd.uniform(14, 22), rnd.uniform(6, 14)
            box((x, y, h / 2), (w, d, h), rnd.choice(walls), bevel=0)
            box((x + rnd.uniform(-3, 3), y, h + 0.7), (3, 3, 1.4), walls[2], bevel=0)
            for z in range(2, int(h), 3):
                for i in range(int(w / 2.6)):
                    if rnd.random() < 0.2: inst(rnd.choice(protos), (x - w / 2 + 1.5 + i * 2.6, y - d / 2 - 0.05, z))
            if rnd.random() < 0.7: sph((x + 17, y - 17 + rnd.uniform(-6, 6), 5.5), 0.35, lamps)
    for i in range(-18, 19):
        for yy in (-24, 22): sph((i * 13, yy, 5.5), 0.28, lamps)
        sph((i * 13 + 6, -58, 0.8), 0.16, emit((1.0, 0.03, 0.01) if i % 2 else (0.9, 0.95, 1.0), 14))
    leaf = (0.02, 0.035, 0.015)
    for i in range(-9, 10): tree(i * 11 + rnd.uniform(-2, 2), -34, rnd.uniform(7, 9), rnd, leaf)
    area((-260, -120, 260), (0, 0, 20), 520000, (0.36, 0.48, 0.9), 120)
    area((0, -30, 1.5), (0, 0, 25), 2600, (1.0, 0.65, 0.32), 20)
    stars = emit((0.8, 0.86, 1.0), 2.5)
    for _ in range(260):
        sph((rnd.uniform(-700, 700), 900, rnd.uniform(130, 620)), rnd.uniform(0.3, 0.8), stars)


def tower_far():
    rnd = random.Random(101); _tower(0, 0, rnd, 0.4); _city(rnd)
    haze((0, 0, 20), (900, 700, 45), 0.0012, (0.45, 0.55, 0.85))
    cam((-185, -320, 22), (0, 0, 41), lens=92, fstop=5.6, focus=(0, -12, 35))


def tower_up():
    rnd = random.Random(101); _tower(0, 0, rnd, 0.5); _city(rnd)
    haze((0, -20, 20), (120, 80, 45), 0.003, (0.45, 0.55, 0.85))
    cam((-38, -72, 2.2), (-4, -10, 39), lens=34, fstop=5.6, focus=(-10, -12, 30))


# ---------- town and paper lanterns ----------
def _lantern_proto():
    skin = bpy.data.materials.new("lan"); skin.use_nodes = True
    nd, ln = skin.node_tree.nodes, skin.node_tree.links
    b = nd["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.3, 0.12, 0.03, 1)
    tc = nd.new("ShaderNodeTexCoord"); sep = nd.new("ShaderNodeSeparateXYZ"); ln.new(tc.outputs["Object"], sep.inputs[0])
    mr = nd.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.4; mr.inputs["From Max"].default_value = 0.55
    ln.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = nd.new("ShaderNodeValToRGB"); els = ramp.color_ramp.elements
    els[0].color = (1.0, 0.72, 0.28, 1); els[1].color = (0.75, 0.13, 0.015, 1)
    mid = els.new(0.45); mid.color = (1.0, 0.36, 0.055, 1)
    ln.new(mr.outputs["Result"], ramp.inputs["Fac"]); ln.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.7
    body = lathe([(0.2, -0.42), (0.24, -0.4), (0.34, -0.1), (0.4, 0.2), (0.38, 0.38), (0.25, 0.5), (0.001, 0.55)], skin, (0, 0, -200), flute=0.045, flutes=8, seg=48)
    ring = torus((0, 0, 0), 0.215, 0.015, mat((0.05, 0.02, 0.008), 0.6)); ring.parent = body; ring.location = (0, 0, -0.42)
    flame = sph((0, 0, 0), 0.07, emit((1.0, 0.85, 0.5), 14)); flame.parent = body; flame.location = (0, 0, -0.4)
    return body, ring, flame


def _lantern(proto, loc, s, rnd):
    body, ring, flame = proto
    rot = (rnd.uniform(-0.18, 0.18), rnd.uniform(-0.18, 0.18), rnd.uniform(0, 6))
    b = inst(body, loc, rot, (s,) * 3)
    for src in (ring, flame):
        c = src.copy(); bpy.context.collection.objects.link(c); c.parent = b


def _town(rnd):
    sky((0.006, 0.013, 0.045), (0.14, 0.085, 0.14), (0.015, 0.016, 0.025), strength=1.0, band=0.28)
    box((0, 80, -0.1), (700, 500, 0.2), mat((0.016, 0.026, 0.018), 0.95, scale=0.8, var=0.5, bump=0.5), bevel=0)
    walls = [mat(c, 0.9, scale=1.5, var=0.3, bump=0.3, dist=0.05) for c in ((0.18, 0.07, 0.045), (0.34, 0.28, 0.19), (0.12, 0.15, 0.19), (0.4, 0.38, 0.33))]
    roof = mat((0.04, 0.045, 0.062), 0.65, scale=2, var=0.45, bump=0.7, dist=0.05, stretch=(1, 1, 4))
    wm, off = emit((1.0, 0.58, 0.22), 2.6), mat((0.02, 0.03, 0.05), 0.1)
    for gy in range(13):
        for gx in range(-9, 10):
            x, y = gx * 12.5 + rnd.uniform(-2, 2), 6 + gy * 14 + rnd.uniform(-2.5, 2.5)
            if abs(x) < 3.5: continue
            w, d, h = rnd.uniform(6, 8.5), rnd.uniform(6, 7.5), rnd.uniform(3.6, 5.4)
            box((x, y, h / 2), (w, d, h), rnd.choice(walls), bevel=0.04)
            prism([(y - d / 2 - 0.4, h), (y, h + rnd.uniform(1.8, 2.8)), (y + d / 2 + 0.4, h)], w + 0.6, roof, (x, 0, 0), axis="x", bevel=0.04)
            box((x + w * 0.28, y, h + 1.8), (0.6, 0.6, 1.8), walls[0], bevel=0.03)
            for dx in (-w / 4, w / 4):
                for z in (1.4, h - 1.1):
                    box((x + dx, y - d / 2 - 0.02, z), (0.95, 0.04, 1.05), wm if rnd.random() < 0.34 else off, bevel=0)
                    box((x + dx, y - d / 2 - 0.05, z), (0.05, 0.03, 1.05), roof, bevel=0)
                    box((x + dx, y - d / 2 - 0.05, z), (0.95, 0.03, 0.05), roof, bevel=0)
    for i in range(26):
        tree(rnd.choice((-1, 1)) * rnd.uniform(5, 80), rnd.uniform(0, 150), rnd.uniform(6, 9), rnd, (0.015, 0.028, 0.016))
    for i in range(12):
        sph((-2.8, 8 + i * 13, 4.2), 0.14, emit((1.0, 0.72, 0.36), 12)); cyl((-2.8, 8 + i * 13, 2.1), 0.07, 4.2, roof, v=8)
    area((-80, -60, 90), (0, 60, 0), 26000, (0.4, 0.52, 1.0), 30)
    area((0, 60, 45), (0, 60, 0), 9000, (1.0, 0.55, 0.25), 60)
    for _ in range(220):
        sph((rnd.uniform(-420, 420), 560, rnd.uniform(90, 420)), rnd.uniform(0.2, 0.55), emit((0.8, 0.86, 1.0), 2.0))


def lantern_one():
    rnd = random.Random(122); _town(rnd); proto = _lantern_proto()
    _lantern(proto, (0.15, 4.0, 9.4), 1.15, rnd)
    point((0.15, 3.4, 8.8), 130, (1.0, 0.55, 0.2), 0.3)
    for i in range(6): _lantern(proto, (rnd.uniform(-15, 15), rnd.uniform(45, 90), rnd.uniform(8, 24)), 1.0, rnd)
    cam((1.0, -9.5, 9.8), (0.0, 12.0, 8.0), lens=60, fstop=2.2, focus=(0.15, 4.0, 9.4))


def lanterns_many():
    rnd = random.Random(123); _town(rnd); proto = _lantern_proto()
    for i in range(190):
        y = rnd.uniform(8, 150)
        _lantern(proto, (rnd.gauss(0, 8 + y * 0.18), y, rnd.uniform(6, 14 + (y % 41))), rnd.uniform(0.9, 1.35), rnd)
    for i in range(7): _lantern(proto, (rnd.uniform(-5, 5), rnd.uniform(-8, 6), rnd.uniform(13, 27)), 1.2, rnd)
    haze((0, 70, 18), (240, 170, 40), 0.0016, (0.55, 0.5, 0.8))
    cam((0, -40, 17), (0, 40, 17), lens=40, fstop=4.0, focus=(0, 20, 15), shift_y=0.03)


# ---------- family kitchen ----------
def family_table():
    sky((0.006, 0.01, 0.025), (0.012, 0.018, 0.04), strength=1.0)
    lino = mat((0.14, 0.11, 0.07), 0.4, scale=5, var=0.2, bump=0.1)
    box((0, 0, -0.05), (6, 7, 0.1), lino, bevel=0)
    box((0, 2.3, 1.35), (5, 0.1, 2.7), mat((0.28, 0.21, 0.11), 0.85, scale=4, var=0.1, bump=0.2), bevel=0)
    box((0, 2.235, 0.45), (5, 0.03, 0.9), mat((0.5, 0.47, 0.38), 0.5), bevel=0.005)
    trim = mat((0.6, 0.57, 0.48), 0.45)
    box((0, 2.23, 1.6), (1.3, 0.02, 1.0), emit((0.14, 0.24, 0.55), 1.0), bevel=0)
    for p, s in (((0, 2.2, 1.07), (1.44, 0.1, 0.06)), ((0, 2.2, 2.13), (1.44, 0.06, 0.07)), ((-0.69, 2.2, 1.6), (0.07, 0.06, 1.12)), ((0.69, 2.2, 1.6), (0.07, 0.06, 1.12)), ((0, 2.2, 1.6), (0.04, 0.04, 1.04)), ((0, 2.2, 1.6), (1.32, 0.04, 0.04))):
        box(p, s, trim, bevel=0.008)
    wd = wood((0.19, 0.085, 0.03), "x", 0.28); wz = wood((0.17, 0.075, 0.028), "z", 0.35)
    box((0, 0, 0.74), (1.55, 1.0, 0.045), wd, bevel=0.012)
    for x in (-0.68, 0.68):
        for y in (-0.4, 0.4): lathe([(0.024, 0), (0.034, 0.1), (0.028, 0.4), (0.042, 0.6), (0.038, 0.72)], wz, (x, y, 0), seg=16)
    def chair(x, y, face):
        box((x, y, 0.45), (0.44, 0.42, 0.04), wd, bevel=0.012)
        for dx in (-0.19, 0.19):
            for dy in (-0.17, 0.17): cyl((x + dx, y + dy, 0.22), 0.021, 0.44, wz, v=16)
            cyl((x + dx, y - face * 0.19, 0.72), 0.021, 0.56, wz, v=16)
        for dx in (-0.09, 0, 0.09): cyl((x + dx, y - face * 0.19, 0.7), 0.012, 0.5, wz, v=12)
        box((x, y - face * 0.19, 0.99), (0.46, 0.035, 0.09), wd, bevel=0.015)
    chair(-0.4, 0.72, -1); chair(0.4, 0.72, -1); chair(-0.42, -0.74, 1); chair(0.46, -0.8, 1)
    shade = mat((0.02, 0.07, 0.05), 0.22, 0.3, coat=1.0, bump=0)
    lathe([(0.03, 0.12), (0.07, 0.11), (0.2, 0.02), (0.23, -0.05), (0.222, -0.052), (0.19, 0.01), (0.06, 0.095)], shade, (0, 0.05, 1.72))
    cyl((0, 0.05, 2.35), 0.006, 1.1, brass()); sph((0, 0.05, 1.7), 0.05, emit((1.0, 0.7, 0.34), 16))
    point((0, 0.05, 1.62), 52, (1.0, 0.66, 0.3), 0.07)
    area((0, 2.0, 1.8), (0, 0, 0.8), 10, (0.4, 0.55, 1.0), 1.2)
    folder = mat((0.45, 0.29, 0.1), 0.75, scale=30, var=0.15, bump=0.2, dist=0.002)
    for x, y, a in ((-0.32, 0.1, 0.18), (-0.3, 0.12, 0.05), (0.34, -0.06, -0.3), (0.05, 0.27, 1.5)):
        box((x, y, 0.772 + abs(a) * 0.008), (0.23, 0.31, 0.012), folder, rot=(0, 0, a), bevel=0.003)
    paper = mat((0.72, 0.69, 0.6), 0.8, scale=40, var=0.05, bump=0.05)
    box((0.02, -0.14, 0.766), (0.21, 0.29, 0.002), paper, rot=(0, 0, 0.1), bevel=0)
    for i in range(9): box((0.02 - i * 0.0025, -0.04 - i * 0.022, 0.768), (0.15, 0.004, 0.0004), mat((0.03, 0.03, 0.05), 0.7), rot=(0, 0, 0.1), bevel=0)
    cyl((0.19, -0.18, 0.772), 0.006, 0.15, mat((0.01, 0.01, 0.02), 0.2, coat=1.0), rot=(0, R90, 1.2))
    for x, y in ((0.52, 0.22), (-0.55, -0.18), (-0.08, 0.38)):
        lathe([(0.001, 0), (0.036, 0), (0.042, 0.09), (0.036, 0.092), (0.032, 0.012), (0.001, 0.01)], mat((0.62, 0.6, 0.52), 0.18, coat=0.8, bump=0), (x, y, 0.763))
        torus((x + 0.05, y, 0.81), 0.026, 0.008, mat((0.62, 0.6, 0.52), 0.18, coat=0.8, bump=0), rot=(R90, 0, 0))
    haze((0, 0, 1.2), (4, 4, 2), 0.01, (1.0, 0.82, 0.55))
    cam((0.25, -2.75, 2.3), (0.0, 0.08, 0.86), lens=54, fstop=3.2, focus=(0, 0, 0.8))


# ---------- vault ----------
def vault():
    sky((0.012, 0.014, 0.02), (0.02, 0.022, 0.03), strength=1.0)
    stone = mat((0.36, 0.29, 0.2), 0.45, scale=2.2, var=0.28, bump=0.18, dist=0.01, stretch=(1, 1, 4))
    steel = metal((0.34, 0.37, 0.41), 0.28, 5); dark = metal((0.12, 0.13, 0.15), 0.4, 8); br = brass(0.24)
    # lobby floor: polished checker marble
    for i in range(-7, 8):
        for j in range(-18, 1):
            c = (0.36, 0.33, 0.27) if (i + j) % 2 else (0.02, 0.022, 0.025)
            m = bpy.data.materials.get("tile%d" % ((i + j) % 2))
            if not m: m = mat(c, 0.1, scale=2.5, var=0.35, bump=0.01); m.name = "tile%d" % ((i + j) % 2)
            box((i * 0.6, j * 0.6 - 0.3, -0.05), (0.598, 0.598, 0.1), m, bevel=0.004)
    # back wall with a round opening
    W, H, cz, r = 4.5, 4.2, 1.25, 0.92
    seg = 96; verts = []; faces = []
    for k in range(seg):
        a = 2 * math.pi * k / seg; c, s = math.cos(a), math.sin(a)
        t = min(W / abs(c) if abs(c) > 1e-6 else 1e9, ((H - cz) / s if s > 1e-6 else (-cz / s if s < -1e-6 else 1e9)))
        verts += [(r * c, 0, cz + r * s), (t * c, 0, cz + t * s)]
    for k in range(seg):
        a, b = 2 * k, 2 * ((k + 1) % seg)
        faces.append((a, a + 1, b + 1, b))
    mesh(verts, faces, stone, "wall")
    for z in (0.62, 1.84, 3.06):
        for s in (-1, 1): box((s * 2.9, -0.004, z), (3.2, 0.006, 0.012), mat((0.12, 0.09, 0.06), 0.7), bevel=0)
    for x in (-3.4, -2.2, 2.2, 3.4): box((x, -0.004, 2.1), (0.012, 0.006, 4.2), mat((0.12, 0.09, 0.06), 0.7), bevel=0)
    ring = (R90, 0, 0)
    lathe([(r, -0.62), (r, 0.02), (r + 0.04, 0.09), (r + 0.14, 0.12), (r + 0.24, 0.06), (r + 0.28, 0.0)], steel, (0, 0, cz), ring, seg=96)
    torus((0, -0.09, cz), r + 0.19, 0.018, br, rot=ring)
    for k in range(24):
        a = 2 * math.pi * k / 24
        sph(((r + 0.1) * math.cos(a), -0.115, cz + (r + 0.1) * math.sin(a)), 0.022, br)
    # the room beyond: warm, and empty
    room = mat((0.4, 0.34, 0.24), 0.5, scale=3, var=0.2)
    box((0, 2.2, -0.0), (3.2, 3.2, 0.1), mat((0.18, 0.15, 0.11), 0.2, scale=3, var=0.3), bevel=0)
    box((0, 3.8, 1.4), (3.2, 0.08, 2.9), room, bevel=0)
    for s in (-1, 1): box((s * 1.6, 2.3, 1.4), (0.08, 3.0, 2.9), room, bevel=0)
    box((0, 2.3, 2.85), (3.2, 3.0, 0.08), room, bevel=0)
    for i in range(9):
        for j in range(10):
            x, z = -1.28 + i * 0.32, 0.22 + j * 0.25
            box((x, 3.74, z), (0.3, 0.05, 0.23), steel, bevel=0.008)
            cyl((x - 0.05, 3.7, z), 0.014, 0.02, br, rot=ring, v=16); cyl((x + 0.05, 3.7, z), 0.008, 0.02, dark, rot=ring, v=12)
    for s in (-1, 1):
        for i in range(8):
            for j in range(10): box((s * 1.54, 0.95 + i * 0.34, 0.22 + j * 0.25), (0.05, 0.32, 0.23), steel, bevel=0.008)
    point((0, 2.2, 2.55), 140, (1.0, 0.68, 0.34), 0.25)
    sph((0, 2.4, 2.78), 0.14, emit((1.0, 0.75, 0.42), 9))
    spot((0, 2.6, 2.4), (0, -2.6, 0), 800, (1.0, 0.7, 0.36), 62, 0.7)
    # the door, swung open on its left hinge
    door = bpy.data.objects.new("door", None); bpy.context.collection.objects.link(door)
    parts = [lathe([(0.001, -0.17), (r - 0.1, -0.17), (r - 0.06, -0.19), (r - 0.02, -0.17), (r - 0.02, 0.05), (r + 0.03, 0.06), (r + 0.03, 0.17), (r - 0.03, 0.2), (0.001, 0.2)], steel, (r, 0, 0), ring, seg=96)]
    for rr in (0.7, 0.45): parts.append(torus((r, -0.205, 0), rr, 0.016, dark, rot=ring))
    parts.append(torus((r, -0.25, 0), 0.27, 0.024, br, rot=ring))
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        parts.append(tube([(r, -0.24, 0), (r + 0.27 * math.cos(a), -0.25, 0.27 * math.sin(a))], 0.017, br, smooth=False))
        parts.append(sph((r + 0.32 * math.cos(a), -0.25, 0.32 * math.sin(a)), 0.035, br))
    parts.append(sph((r, -0.27, 0), 0.07, br))
    parts.append(cyl((r, -0.21, -0.52), 0.1, 0.05, br, rot=ring)); parts.append(cyl((r, -0.245, -0.52), 0.06, 0.04, dark, rot=ring))
    for k in range(40):
        a = 2 * math.pi * k / 40
        parts.append(box((r + 0.085 * math.cos(a), -0.238, -0.52 + 0.085 * math.sin(a)), (0.014, 0.004, 0.0025), mat((0.7, 0.7, 0.68), 0.4), rot=(0, -a, 0), bevel=0))
    for k in range(10):
        a = 2 * math.pi * k / 10
        parts.append(cyl((r + (r + 0.015) * math.cos(a), 0.0, (r + 0.015) * math.sin(a)), 0.045, 0.2, metal((0.7, 0.72, 0.76), 0.15), rot=(0, R90 - a, 0), v=24))
    for p in parts: p.parent = door
    door.location = (-r - 0.04, -0.17, cz); door.rotation_euler = (0, 0, math.radians(-104))
    for z in (-0.55, 0.55):
        cyl((-r - 0.1, -0.2, cz + z), 0.075, 0.28, steel); box((-r - 0.19, -0.1, cz + z), (0.24, 0.18, 0.18), steel, bevel=0.03)
    # lobby dressing
    for s in (-1, 1):
        x = s * 2.15
        lathe([(0.3, 0), (0.3, 0.12), (0.23, 0.2), (0.2, 0.3), (0.18, 3.6), (0.22, 3.72), (0.28, 3.8), (0.28, 4.2)], mat((0.4, 0.34, 0.25), 0.22, scale=2, var=0.4, bump=0.03, stretch=(1, 1, 0.4)), (x, -0.5, 0), flute=0.05, flutes=20, seg=120)
    velvet = mat((0.2, 0.008, 0.016), 0.85, scale=40, bump=0.4, dist=0.003)
    for s in (-1, 1):
        ys = (-1.4, -2.7)
        for y in ys:
            lathe([(0.001, 0), (0.17, 0), (0.17, 0.03), (0.05, 0.06), (0.025, 0.1), (0.022, 0.9), (0.04, 0.93), (0.03, 0.97), (0.045, 1.0), (0.001, 1.04)], br, (s * 1.35, y, 0), seg=32)
        tube([(s * 1.35, ys[0], 0.92), (s * 1.35, -2.05, 0.7), (s * 1.35, ys[1], 0.92)], 0.03, velvet)
    area((-2.5, -4.0, 3.6), (0, -0.2, 1.0), 70, (0.55, 0.68, 1.0), 1.6)
    area((2.8, -2.5, 3.2), (0, -0.2, 1.2), 55, (1.0, 0.8, 0.55), 1.0)
    haze((0, -0.6, 1.4), (5, 5.5, 2.8), 0.025, (1.0, 0.82, 0.55))
    cam((0.55, -6.3, 1.05), (-0.18, 0.0, 1.28), lens=52, fstop=3.2, focus=(0, 0.2, 1.25))


# ---------- coins ----------
def _gallery():
    sky((0.01, 0.012, 0.018), (0.04, 0.032, 0.022), strength=1.0)
    box((0, 8, -0.05), (14, 30, 0.1), mat((0.012, 0.013, 0.017), 0.09, scale=1.2, var=0.4, bump=0.01), bevel=0)


def _stacks(x, count, fn, coin, rnd, dy=0.115, t=0.0105):
    src = obj("coin", coin, loc=(x, 0, -3))
    for i in range(count):
        n = fn(i); jx = rnd.uniform(-0.004, 0.004)
        for k in range(n):
            inst(src, (x + jx + rnd.uniform(-0.0022, 0.0022), i * dy + rnd.uniform(-0.0022, 0.0022), t / 2 + k * t), (0, 0, rnd.uniform(0, 6.3)))


def _rows(rnd):
    big = coin_mesh(0.048, 0.0105, gold(0.22)); small = coin_mesh(0.048, 0.0105, metal((0.7, 0.72, 0.76), 0.26, 40))
    _stacks(-0.11, 34, lambda i: 2 + int(1.0 * math.exp(i * 0.138)), big, rnd)
    _stacks(0.11, 34, lambda i: 2 + int(i * 1.05), small, rnd)
    for i in range(46):
        m = big if rnd.random() < 0.65 else small
        o = obj("loose", m, loc=(rnd.choice((-1, 1)) * rnd.uniform(0.19, 0.5), rnd.uniform(-0.25, 1.8), 0.0055)); o.rotation_euler = (0, 0, rnd.uniform(0, 6))
    area((-1.4, 0.2, 1.5), (0, 1.2, 0.2), 38, (1.0, 0.78, 0.46), 0.6)
    area((1.5, 1.4, 1.2), (0, 1.6, 0.2), 20, (0.62, 0.74, 1.0), 0.8)
    area((0.0, 5.2, 2.0), (0, 2.0, 0.2), 90, (1.0, 0.84, 0.56), 1.4)
    area((-0.8, -1.2, 0.7), (0, 0.5, 0.1), 7, (1.0, 0.86, 0.6), 0.5)
    haze((0, 3, 1.0), (4, 9, 2.4), 0.035, (1.0, 0.82, 0.55))


def coins_low():
    rnd = random.Random(9); _gallery(); _rows(rnd)
    cam((0.22, -1.05, 0.3), (-0.04, 0.9, 0.3), lens=48, fstop=3.2, focus=(-0.11, 0.55, 0.08))


def coins_track():
    rnd = random.Random(9); _gallery(); _rows(rnd)
    cam((-2.1, 0.35, 0.8), (-0.05, 2.55, 0.46), lens=46, fstop=3.5, focus=(-0.11, 2.3, 0.3))


def coins_compare():
    rnd = random.Random(9); _gallery(); _rows(rnd)
    cam((1.05, 0.7, 1.75), (-0.04, 3.15, 0.35), lens=48, fstop=4.0, focus=(0.0, 2.9, 0.4))


def coin_jars():
    sky((0.012, 0.014, 0.024), (0.03, 0.026, 0.026), strength=1.0)
    box((0, 0.2, -0.04), (2.4, 1.3, 0.08), wood((0.17, 0.075, 0.028), "x", 0.25), bevel=0.012)
    box((0, 1.3, 0.5), (4, 0.06, 2.4), mat((0.035, 0.042, 0.065), 0.85, scale=4, var=0.2, bump=0.2), bevel=0)
    rnd = random.Random(12); coin = coin_mesh(0.016, 0.0028, gold(0.2)); src = obj("coin", coin, loc=(0, 0, -3))
    jg = glass((0.8, 0.92, 0.95), 0.13)
    def jar(x, y, fill):
        lathe([(0.001, 0.004), (0.076, 0.002), (0.085, 0.016), (0.085, 0.18), (0.08, 0.2), (0.062, 0.22), (0.062, 0.25), (0.067, 0.253)], jg, (x, y, 0), seg=48)
        torus((x, y, 0.25), 0.063, 0.0035, glass((0.9, 0.97, 1.0), 0.4))
        h = 0.004
        while h < fill:
            for _ in range(14):
                a = rnd.uniform(0, 6.3); r = math.sqrt(rnd.random()) * 0.064
                inst(src, (x + r * math.cos(a), y + r * math.sin(a), h + rnd.uniform(0, 0.006)), (rnd.gauss(0, 0.3), rnd.gauss(0, 0.3), rnd.uniform(0, 6)))
            h += 0.0075
    jar(0.0, 0.0, 0.13); jar(-0.2, 0.17, 0.17); jar(0.2, 0.2, 0.15); jar(-0.37, 0.42, 0.19); jar(0.0, 0.46, 0.18); jar(0.37, 0.46, 0.2)
    for i in range(46):
        t = i / 45
        inst(src, (-0.005 * (1 - t) + rnd.uniform(-0.018, 0.018) * (0.4 + t), rnd.uniform(-0.02, 0.02), 0.14 + t * 0.4), (rnd.uniform(-1.6, 1.6), rnd.uniform(-1.6, 1.6), rnd.uniform(0, 6)))
    for _ in range(90):
        x, y = rnd.gauss(0, 0.17), rnd.gauss(-0.1, 0.08)
        if math.hypot(x, y) < 0.11: continue
        inst(src, (x, y, 0.0016), (rnd.gauss(0, 0.04), rnd.gauss(0, 0.04), rnd.uniform(0, 6)))
    spot((0.1, -0.05, 1.1), (0.0, 0.05, 0.05), 38, (1.0, 0.72, 0.36), 52, 0.8)
    area((-0.9, -0.35, 0.5), (0, 0.1, 0.12), 6, (1.0, 0.8, 0.5), 0.35)
    area((0.8, 0.3, 0.55), (0, 0.2, 0.12), 8, (0.55, 0.7, 1.0), 0.3)
    area((0.0, 0.9, 0.5), (0, 0.1, 0.15), 6, (1.0, 0.75, 0.45), 0.5)
    haze((0, 0.25, 0.4), (1.6, 1.2, 0.8), 0.08, (1.0, 0.78, 0.45))
    cam((0.05, -0.86, 0.43), (0.0, 0.08, 0.19), lens=66, fstop=2.8, focus=(0.0, 0.0, 0.14))
