"""es06 building blocks: materials, rooms, doors, chairs, clothes, clocks, monitors, a hatchback. Metres, Z up, the camera looks along +Y.
Everything is generic: a typical modern prison and a typical hatchback. Nothing claims to be the real Haren building or a real car model.
No faces, no readable text, no logos."""
import math, random
import bpy, bmesh
from mathutils import Vector
from helpers import *
import essay_kit as K

# ---------- palette (colour script, docs: projects/es06/production/PLAN.md section 3): cool slate dusk, warm amber practicals, coral for the clothes ----------
COOL = (0.82, 0.9, 1.0)
WARM = (1.0, 0.72, 0.4)
DAY = (1.0, 0.93, 0.8)
CORAL = (0.78, 0.26, 0.17)
GREY_HOOD = (0.3, 0.31, 0.34)
PALE_HOOD = (0.62, 0.58, 0.5)


def concrete(c=(0.36, 0.37, 0.39)): return mat(c, 0.62, scale=2.5, var=0.16, bump=0.3, dist=0.012)
def polished(c=(0.3, 0.32, 0.35)): return mat(c, 0.2, scale=1.8, var=0.1, bump=0.04, dist=0.002, coat=0.35)
def paint(c=(0.5, 0.56, 0.55)): return mat(c, 0.72, scale=3.5, var=0.07, bump=0.25, dist=0.003)
def door_paint(c=(0.2, 0.3, 0.42)): return mat(c, 0.42, scale=5, var=0.07, bump=0.1, dist=0.002, coat=0.2)
def steel(rough=0.34): return mat((0.55, 0.57, 0.6), rough, 1.0, scale=5, var=0.05, bump=0.015, dist=0.001)
def dark_steel(): return mat((0.09, 0.1, 0.12), 0.42, 0.85, scale=6, var=0.04, bump=0.015, dist=0.001)
def plastic(c, rough=0.4): return mat(c, rough, scale=30, var=0.05, bump=0.04, dist=0.001, coat=0.15)
def fabric(c): return mat(c, 0.92, scale=60, var=0.1, bump=0.8, dist=0.002)
def rubber(): return mat((0.025, 0.025, 0.03), 0.8, scale=20, var=0.2, bump=0.4, dist=0.002)
def brick(c=(0.34, 0.15, 0.1)): return mat(c, 0.85, scale=10, var=0.3, bump=0.6, dist=0.006, stretch=(1, 1, 3))
def asphalt(wet=0.0): return mat((0.07, 0.072, 0.08), 0.85 - 0.7 * wet, scale=12, var=0.2, bump=0.5, dist=0.004, coat=wet)
def pale_wood(): return wood((0.42, 0.28, 0.15), "x", 0.4)
def dark_wood(): return wood((0.1, 0.045, 0.02), "x", 0.3)
def screen_glow(color, s=2.2): return emit(color, s)


# ---------- grouping, for anything that moves ----------
def group(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc; return e


def adopt(p, *objs):
    """Parent objects built in world coordinates to an UNROTATED group; then rotate or move the group."""
    for o in objs:
        o.parent = p; o.location = Vector(o.location) - Vector(p.location)
    return p


# ---------- rooms ----------
def shell(x0, x1, y0, y1, h, wall, floor, ceil=None, t=0.2, back=True, left=True, right=True):
    """An open-fronted room: floor top at z=0, ceiling underside at z=h, the camera stands at y < y0 side."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box((cx, cy, -t / 2), (x1 - x0 + 2 * t, y1 - y0 + 2 * t, t), floor, bevel=0)
    box((cx, cy, h + t / 2), (x1 - x0 + 2 * t, y1 - y0 + 2 * t, t), ceil or paint((0.6, 0.62, 0.62)), bevel=0)
    if back: box((cx, y1 + t / 2, h / 2), (x1 - x0 + 2 * t, t, h), wall, bevel=0)
    if left: box((x0 - t / 2, cy, h / 2), (t, y1 - y0, h), wall, bevel=0)
    if right: box((x1 + t / 2, cy, h / 2), (t, y1 - y0, h), wall, bevel=0)


def strip_light(x, y, z, length=1.2, energy=120, color=COOL, width=0.1, along="x", size=None):
    """A ceiling strip light that really lights the room: emissive tube plus a soft area light below it."""
    s = (length, width, 0.04) if along == "x" else (width, length, 0.04)
    box((x, y, z), s, emit(color, 9), bevel=0.004)
    box((x, y, z + 0.03), (s[0] + 0.06, s[1] + 0.06, 0.02), steel(), bevel=0.003)
    a = K.area((x, y, z - 0.05), (x, y, 0), energy, color, size or max(length, 0.6))
    return a


def wall_clock_prop(loc, r=0.2, hour=1, minute=30, second=None, name="clock"):
    """Round wall clock facing -Y. Hands are groups so they can be turned. Returns the second-hand group (or None)."""
    x, y, z = loc
    cyl((x, y, z), r, 0.04, plastic((0.02, 0.02, 0.025), 0.3), rot=(R90, 0, 0), v=64)
    cyl((x, y - 0.022, z), r * 0.93, 0.008, plastic((0.9, 0.88, 0.8), 0.5), rot=(R90, 0, 0), v=64)
    for i in range(12):
        a = i / 12 * math.tau
        L = 0.05 * r / 0.2 * (2 if i % 3 == 0 else 1)
        box((x + math.sin(a) * r * 0.82, y - 0.028, z + math.cos(a) * r * 0.82), (0.008 * r / 0.2, 0.004, L * 0.45), plastic((0.02, 0.02, 0.02)), rot=(0, a, 0), bevel=0)

    def hand(nm, L, w, ang, dy, col=(0.02, 0.02, 0.02)):
        g = group(nm, (x, y - dy, z))
        b = box((x, y - dy, z + L / 2 - L * 0.12), (w, 0.004, L), plastic(col, 0.35), bevel=0)
        adopt(g, b); g.rotation_euler.y = ang
        return g
    hand(name + "_h", r * 0.5, 0.012 * r / 0.2, (hour % 12 + minute / 60) / 12 * math.tau, 0.032)
    hand(name + "_m", r * 0.78, 0.008 * r / 0.2, minute / 60 * math.tau, 0.038)
    sec = None
    if second is not None:
        sec = hand(name + "_s", r * 0.85, 0.004 * r / 0.2, second / 60 * math.tau, 0.044, (0.7, 0.1, 0.06))
    sph((x, y - 0.034, z), 0.012 * r / 0.2, plastic((0.02, 0.02, 0.02)))
    return sec


# ---------- doors ----------
def steel_door(loc, yaw=0.0, w=0.91, h=2.04, open_deg=0.0, hinge="left", colour=None, slit=True, hatch=False, name="door", pad=False):
    """A heavy institutional door in a frame, built facing -Y at `loc` (bottom centre of the opening), then the whole assembly turned by `yaw`
    (yaw +90 deg on a left wall faces the room, -90 on a right wall). The leaf is a group named `name` with its pivot at the hinge;
    open_deg swings it toward the viewer side (the door's -Y face)."""
    x, y, z = loc
    col = colour or door_paint()
    d = 0.1
    fr = dark_steel()
    root = group(name + "_root", (x, y, 0))
    frame = [box((x - w / 2 - 0.04, y, h / 2), (0.08, 0.14, h), fr, bevel=0.006),
             box((x + w / 2 + 0.04, y, h / 2), (0.08, 0.14, h), fr, bevel=0.006),
             box((x, y, h + 0.04), (w + 0.16, 0.14, 0.08), fr, bevel=0.006)]
    sgn = -1 if hinge == "left" else 1
    hx = x + sgn * (w / 2)
    leaf = group(name, (hx, y, 0))
    parts = [box((x, y - 0.01, h / 2), (w - 0.01, d, h - 0.01), col, bevel=0.008)]
    parts.append(box((x, y - 0.062, h / 2), (w - 0.14, 0.012, h - 0.2), col, bevel=0.004))
    kx = x - sgn * (w / 2 - 0.1)
    parts.append(box((kx, y - 0.075, 1.0), (0.05, 0.03, 0.14), steel(0.25), bevel=0.006))                       # lock plate
    parts.append(cyl((kx, y - 0.1, 1.0), 0.014, 0.08, steel(0.2), rot=(R90, 0, 0), v=16))                            # lever stem
    parts.append(box((kx - sgn * 0.04, y - 0.12, 1.0), (0.14, 0.022, 0.026), steel(0.2), bevel=0.008))
    for hz in (0.25, h * 0.5, h - 0.25):
        parts.append(cyl((hx, y - 0.04, hz), 0.016, 0.12, dark_steel(), v=16))
    if slit:
        parts.append(box((x, y - 0.06, 1.55), (0.4, 0.02, 0.15), emit((1.0, 0.62, 0.3), 0.55), bevel=0.003))
        for k in range(5): parts.append(box((x - 0.14 + k * 0.07, y - 0.074, 1.55), (0.012, 0.012, 0.16), dark_steel(), bevel=0.003))
        parts.append(box((x, y - 0.072, 1.55 + 0.095), (0.44, 0.03, 0.02), steel(), bevel=0.004))
        parts.append(box((x, y - 0.072, 1.55 - 0.095), (0.44, 0.03, 0.02), steel(), bevel=0.004))
    if hatch:
        parts.append(box((x, y - 0.066, 0.95), (0.34, 0.022, 0.12), dark_steel(), bevel=0.004))
        parts.append(box((x + 0.16, y - 0.085, 0.95), (0.03, 0.02, 0.1), steel(0.25), bevel=0.004))
    adopt(leaf, *parts)
    leaf.rotation_euler.z = math.radians(open_deg) * (1 if hinge == "right" else -1)
    adopt(root, *frame, leaf)
    root.rotation_euler.z = yaw
    return leaf


# ---------- furniture ----------
def chair(loc, yaw=0.0, colour=(0.12, 0.2, 0.34), name="chair"):
    x, y, z = loc
    g = group(name, (x, y, 0))
    m = plastic(colour, 0.5)
    parts = [box((x, y, 0.45), (0.44, 0.42, 0.04), m, bevel=0.012),
             box((x, y + 0.2, 0.74), (0.42, 0.04, 0.32), m, rot=(-0.08, 0, 0), bevel=0.012)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(cyl((x + sx * 0.19, y + sy * 0.18, 0.225), 0.014, 0.45, steel(0.4), v=12))
        parts.append(box((x + sx * 0.17, y + 0.2, 0.62), (0.03, 0.03, 0.36), steel(0.4), rot=(-0.08, 0, 0), bevel=0.004))
    adopt(g, *parts); g.rotation_euler.z = yaw
    return g


def table(loc, size=(1.2, 0.8), top=None, h=0.75):
    x, y, z = loc
    box((x, y, h - 0.015), (size[0], size[1], 0.03), top or mat((0.58, 0.5, 0.38), 0.45, scale=2, var=0.2, bump=0.05, coat=0.2), bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((x + sx * (size[0] / 2 - 0.06), y + sy * (size[1] / 2 - 0.06), (h - 0.03) / 2), (0.05, 0.05, h - 0.03), steel(0.4), bevel=0.004)


def paper_cup(loc, tilt=0.0):
    x, y, z = loc
    cone((x, y, z + 0.045), 0.032, 0.04, 0.09, plastic((0.9, 0.9, 0.85), 0.6), v=24)
    cyl((x, y, z + 0.092), 0.04, 0.006, plastic((0.9, 0.9, 0.85), 0.6), v=24)


def monitor(loc, w=0.52, h=0.31, color=(0.2, 0.7, 0.9), strength=2.0, yaw=0.0, bars=3, seed=1):
    """Flat-screen monitor facing -Y with abstract UI bars (no text)."""
    x, y, z = loc
    g = group("mon", (x, y, z))
    rnd = random.Random(seed)
    parts = [box((x, y, z + h / 2 + 0.08), (w + 0.03, 0.025, h + 0.03), plastic((0.02, 0.02, 0.025), 0.4), bevel=0.006),
             box((x, y - 0.014, z + h / 2 + 0.08), (w, 0.004, h), emit(color, strength), bevel=0),
             box((x, y + 0.02, z + 0.04), (0.04, 0.04, 0.08), dark_steel(), bevel=0.003),
             box((x, y + 0.02, z + 0.005), (0.2, 0.14, 0.01), dark_steel(), bevel=0.003)]
    for i in range(bars):
        bw = rnd.uniform(0.15, 0.4) * w
        parts.append(box((x - w / 2 + 0.03 + bw / 2, y - 0.018, z + 0.08 + h - 0.05 - i * h * 0.22 - 0.02), (bw, 0.003, h * 0.06), emit((0.02, 0.05, 0.08), 3.0), bevel=0))
    adopt(g, *parts); g.rotation_euler.z = yaw
    return g


# ---------- clothes: a pale hooded jacket, a grey hooded sweatshirt (both generic, no logos) ----------
def hoodie(loc, colour=PALE_HOOD, yaw=0.0, name="hoodie", sleeves_out=0.14):
    """A hooded sweatshirt on a wire hanger at `loc` (the hanger hook)."""
    x, y, z = loc
    g = group(name, (x, y, z))
    m = fabric(colour); dark = fabric(tuple(c * 0.62 for c in colour)); lining = fabric(tuple(c * 0.28 for c in colour))
    zt = z - 0.12
    levels = ((0.045, 0.075, 0.035), (0.02, 0.15, 0.055), (-0.035, 0.245, 0.062), (-0.09, 0.255, 0.07), (-0.17, 0.225, 0.07), (-0.28, 0.212, 0.058),
              (-0.4, 0.208, 0.064), (-0.5, 0.222, 0.056), (-0.585, 0.232, 0.062), (-0.605, 0.205, 0.045), (-0.66, 0.2, 0.042))
    parts = [loft([oval(x, y, zt + dz, rx, ry, 24, 3.0, 0.025 if -0.55 < dz < -0.05 else 0.006, dz * 14) for dz, rx, ry in levels], m, name="torso")]
    parts.append(loft([oval(x, y, zt + dz, 0.206 + o, 0.047 + o, 24, 3.0) for dz, o in ((-0.605, -0.004), (-0.612, 0.003), (-0.655, 0.002), (-0.662, -0.005))], dark, name="hem"))
    for s in (-1, 1):
        path = ((x + s * 0.17, y + 0.005, zt + 0.005), (x + s * 0.265, y, zt - 0.09), (x + s * (0.285 + sleeves_out * 0.2), y - 0.005, zt - 0.3),
                (x + s * (0.285 + sleeves_out * 0.35), y - 0.025, zt - 0.45), (x + s * (0.28 + sleeves_out * 0.4), y - 0.035, zt - 0.6))
        parts.append(sleeve(path, (0.075, 0.078, 0.062, 0.06, 0.05), m))
        cx = x + s * (0.28 + sleeves_out * 0.4)
        parts.append(loft([oval(cx, y - 0.036, zt - dz, r, r * 0.7, 14, 2.2) for dz, r in ((0.59, 0.048), (0.6, 0.041), (0.655, 0.039), (0.66, 0.033))], dark, name="cuff"))
    # the hood: a soft bag behind the neck with a rolled rim around the opening
    hood = ((0.165, 0.025, 0.012, 0.045), (0.145, 0.085, 0.035, 0.045), (0.09, 0.135, 0.055, 0.05), (0.02, 0.142, 0.05, 0.052), (-0.05, 0.105, 0.035, 0.055), (-0.085, 0.04, 0.015, 0.06))
    parts.append(loft([oval(x, y + oy, zt + dz, rx, ry, 18, 2.4, 0.02, dz * 20) for dz, rx, ry, oy in hood], m, name="hood"))
    parts.append(loft([oval(x, y - 0.012 - 0.001 * i, zt + dz, rx, 0.006, 16, 2.0) for i, (dz, rx) in enumerate(((0.11, 0.02), (0.08, 0.07), (0.03, 0.075), (-0.03, 0.035), (-0.055, 0.008)))], lining, name="lining"))
    parts.append(tube([(x - 0.018, y - 0.075, zt - 0.075), (x - 0.085, y - 0.062, zt + 0.0), (x - 0.095, y - 0.028, zt + 0.085), (x, y - 0.012, zt + 0.145),
                       (x + 0.095, y - 0.028, zt + 0.085), (x + 0.085, y - 0.062, zt + 0.0), (x + 0.018, y - 0.075, zt - 0.075)], 0.02, m))
    for s in (-1, 1):                                                          # drawstrings with metal tips
        sx = x + s * 0.03
        parts.append(tube([(sx, y - 0.085, zt - 0.07), (sx + s * 0.012, y - 0.088, zt - 0.16), (sx + s * 0.004, y - 0.075, zt - 0.25 - 0.02 * s)], 0.0045, dark))
        parts.append(cyl((sx + s * 0.004, y - 0.075, zt - 0.265 - 0.02 * s), 0.0065, 0.03, steel(0.3), v=10))
    pocket = ((-0.1, -0.33), (0.1, -0.33), (0.165, -0.47), (0.16, -0.555), (-0.16, -0.555), (-0.165, -0.47))
    parts.append(prism([(x + u, zt + w) for u, w in pocket], 0.012, m, (0, y - 0.067, 0), bevel=0.005))
    for s in (-1, 1):
        parts.append(tube([(x + s * 0.1, y - 0.076, zt - 0.332), (x + s * 0.163, y - 0.076, zt - 0.47)], 0.004, dark, False))
    parts.append(tube([(x - 0.2, y + 0.0, zt - 0.045), (x - 0.01, y, zt + 0.075), (x, y, z - 0.035), (x + 0.01, y, zt + 0.075), (x + 0.2, y, zt - 0.045)], 0.004, steel(0.25), False))
    parts.append(tube([(x, y, z - 0.045), (x, y, z - 0.005), (x + 0.018, y, z + 0.012), (x + 0.03, y, z - 0.004)], 0.004, steel(0.25)))
    adopt_keep(g, parts); g.rotation_euler.z = yaw
    return g


def drape_on_chair(chair_loc, colour=GREY_HOOD, yaw=0.0):
    """A sweatshirt thrown over a chair back: one folded sheet over the top rail, a hanging hood, two sleeves."""
    x, y, z = chair_loc
    m = fabric(colour); dark = fabric(tuple(c * 0.6 for c in colour))
    c, s_ = math.cos(yaw), math.sin(yaw)

    def at(dx, dy, dz): return (x + dx * c - dy * s_, y + dx * s_ + dy * c, dz)
    top, nu = 0.915, 26
    path = [(0.13, 0.5), (0.14, 0.6), (0.145, 0.72), (0.155, 0.83), (0.17, 0.915), (0.2, 0.945), (0.235, 0.925), (0.262, 0.86), (0.278, 0.76), (0.29, 0.66), (0.296, 0.56)]
    verts, faces = [], []
    for j, (dy, h) in enumerate(path):
        fall = min(1.0, abs(top - h) / 0.35)
        side = 1 if dy > 0.2 else -1
        for i in range(nu):
            u = i / (nu - 1) - 0.5
            fold = (math.sin(u * 31 + 1.3 + side) * 0.7 + math.sin(u * 17 - 0.6) * 0.5 + math.sin(u * 53 + j * 0.7) * 0.2) * 0.022 * fall
            width = 0.5 * (1 - 0.1 * fall + 0.16 * fall * fall)
            sag = 0.045 * fall * math.sin(u * 7 + 2.0 * side) - 0.025 * (1 - fall) * (2 * u) ** 4
            verts.append(at(u * width, dy + side * abs(fold) * 1.2 + fold * 0.4, h + sag * (1 if j in (0, len(path) - 1) else 0.4)))
    for j in range(len(path) - 1):
        for i in range(nu - 1):
            a = j * nu + i
            faces.append((a, a + 1, a + nu + 1, a + nu))
    me = bpy.data.meshes.new("drape"); me.from_pydata(verts, [], faces)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new("drape", me); bpy.context.collection.objects.link(o)
    sd = o.modifiers.new("t", "SOLIDIFY"); sd.thickness = 0.014; sd.offset = 0
    sb = o.modifiers.new("s", "SUBSURF"); sb.levels = 2; sb.render_levels = 2
    hood = ((0.945, 0.12, 0.028, 0.255), (0.9, 0.15, 0.04, 0.292), (0.81, 0.14, 0.045, 0.325), (0.73, 0.09, 0.035, 0.33), (0.685, 0.03, 0.012, 0.325))
    rings = []
    for h, rx, ry, dy in hood:
        base = oval(0, 0, 0, rx, ry, 18, 2.3, 0.045, h * 25)
        rings.append([at(px, dy + py, h) for px, py, _ in base])
    loft(rings, m, name="hood")
    for s in (-1, 1):
        p = (at(s * 0.2, 0.2, 0.93), at(s * 0.27, 0.215, 0.84), at(s * 0.285, 0.22 + 0.02 * s, 0.66), at(s * 0.272, 0.2 + 0.04 * s, 0.52), at(s * 0.26, 0.19 + 0.05 * s, 0.42 + 0.04 * s))
        sleeve(p, (0.06, 0.06, 0.05, 0.048, 0.04), m)
        loft([[(px, py, pz) for px, py, pz in oval(p[-1][0], p[-1][1], p[-1][2] - dz, r, r * 0.7, 14, 2.2)] for dz, r in ((0.0, 0.041), (0.005, 0.035), (0.05, 0.033), (0.054, 0.027))], dark, name="cuff")
    for s in (-1, 1):
        tube([at(s * 0.035, 0.33, 0.93), at(s * 0.05, 0.37, 0.83), at(s * 0.042, 0.372, 0.7 + 0.02 * s)], 0.0045, PALE_CORD())


def folded(loc, colour, size=(0.34, 0.26), layers=3, yaw=0.0, seed=1):
    """A folded hooded sweatshirt on top of folded trousers: reads as clothes, not blocks."""
    x, y, z = loc
    m = fabric(colour); dark = fabric(tuple(c * 0.6 for c in colour)); under = fabric(tuple(c * 0.4 + 0.02 for c in colour))
    w, d = size
    c, s = math.cos(yaw), math.sin(yaw)

    def at(dx, dy, dz): return (x + dx * c - dy * s, y + dx * s + dy * c, z + dz)
    slab(x, y, z, w * 1.02, d * 1.02, 0.032, under, yaw + 0.03, seed)
    slab(x, y, z + 0.029, w * 0.99, d * 0.99, 0.03, under, yaw - 0.02, seed + 1)
    slab(x, y, z + 0.057, w, d, 0.034, m, yaw + 0.01, seed + 2)
    slab(x, y, z + 0.088, w * 0.96, d * 0.95, 0.036, m, yaw - 0.015, seed + 3)
    top = 0.122
    p = at(0, 0.055, top - 0.006)
    slab(p[0], p[1], p[2], w * 0.52, d * 0.55, 0.032, m, yaw, seed + 4)                                  # the hood folded flat on top
    tube([at(-0.085, 0.01, top + 0.018), at(-0.06, -0.045, top + 0.012), at(0.0, -0.065, top + 0.01), at(0.06, -0.045, top + 0.012), at(0.085, 0.01, top + 0.018)], 0.011, dark)
    for k in (-1, 1):
        tube([at(k * 0.025, -0.06, top + 0.014), at(k * 0.04, -0.1, top + 0.005), at(k * 0.03 + 0.012, -d * 0.5, top - 0.012)], 0.0042, PALE_CORD())
        slab(*at(k * (w * 0.37), -0.04, top - 0.012)[:2], z + top - 0.012, 0.07, d * 0.62, 0.018, dark if k > 0 else m, yaw - k * 0.2, seed + 6)    # sleeves folded across
    return top


# ---------- the world outside ----------
def ground(size=400, col=None, y=0.0):
    K.plane((0, y, -0.002), (size, size), col or asphalt(0.0))


def tree(x, y, h, rnd, colour=(0.03, 0.05, 0.02)):
    cyl((x, y, h * 0.25), 0.06 + h * 0.012, h * 0.5, mat((0.05, 0.035, 0.025), 0.9, bump=0.5), v=10)
    for i in range(4):
        sph((x + rnd.uniform(-0.3, 0.3) * h * 0.2, y + rnd.uniform(-0.3, 0.3) * h * 0.2, h * (0.55 + 0.12 * i)), h * (0.26 - 0.03 * i), mat(colour, 0.9, scale=14, var=0.4, bump=0.5), (1, 1, 0.9))


def lamp_post(x, y, h=8.0, on=1.0, color=(1.0, 0.62, 0.28), energy=900, arm=1.2, side=1):
    cyl((x, y, h / 2), 0.07, h, dark_steel(), v=12)
    box((x + side * arm / 2, y, h), (arm, 0.08, 0.08), dark_steel(), bevel=0.01)
    box((x + side * arm, y, h - 0.05), (0.5, 0.2, 0.08), steel(), bevel=0.02)
    box((x + side * arm, y, h - 0.1), (0.4, 0.15, 0.03), emit(color, 12 * on), bevel=0.005)
    if on:
        K.point((x + side * arm, y, h - 0.4), energy * on, color, 0.2)


# ---------- a generic hatchback ----------
def hatchback(loc=(0, 0, 0), yaw=0.0, colour=(0.38, 0.06, 0.06), lights=True, name="car", door_ajar=0.0, wheel_name="wheel"):
    """A generic five-door hatchback, 4.1 m long, 1.76 m wide, 1.47 m high, facing +Y; the rear is at -Y."""
    x, y, z = loc
    g = group(name, (x, y, z))
    body = mat(colour, 0.24, 0.35, scale=2, var=0.03, bump=0.004, dist=0.0005, coat=1.0)
    glazing = mat((0.012, 0.016, 0.022), 0.04, scale=2, var=0.02, bump=0, coat=1.0, spec=0.8)
    trim = mat((0.018, 0.018, 0.022), 0.55, scale=30, var=0.1, bump=0.15, dist=0.001)
    parts = []

    def section(fy, w, z0, z1):
        pts = [(0, z0), (w * 0.8, z0), (w * 0.95, z0 + 0.04), (w, z0 + 0.14), (w * 1.005, (z0 + z1) / 2 + 0.05), (w * 0.985, z1 - 0.09), (w * 0.94, z1 - 0.02), (w * 0.82, z1 + 0.012)]
        ring = pts + [(0, z1 + 0.03)] + [(-u, h) for u, h in pts[:0:-1]]
        return [(x + u, y + fy, z + h) for u, h in ring]
    stations = ((-2.05, 0.76, 0.5, 0.86), (-2.03, 0.82, 0.4, 0.93), (-1.9, 0.865, 0.31, 0.985), (-1.4, 0.88, 0.27, 0.985), (-0.5, 0.87, 0.26, 0.955), (0.6, 0.87, 0.26, 0.93),
                (1.25, 0.875, 0.27, 0.885), (1.75, 0.855, 0.3, 0.8), (2.0, 0.8, 0.36, 0.7), (2.08, 0.7, 0.45, 0.62))
    parts.append(loft([section(*s) for s in stations], body, name="body"))

    def green(fy, zb, zt, wb, wt):
        pts = [(wb, zb), ((wb + wt) / 2 + 0.015, (zb + zt) / 2), (wt, zt - 0.025), (wt * 0.86, zt)]
        ring = [(0, zb - 0.03)] + pts + [(0, zt + 0.02)] + [(-u, h) for u, h in pts[::-1]]
        return [(x + u, y + fy, z + h) for u, h in ring]
    cab = ((-1.99, 0.95, 1.0, 0.8, 0.72), (-1.86, 0.95, 1.16, 0.81, 0.7), (-1.62, 0.96, 1.39, 0.815, 0.66), (-1.35, 0.96, 1.445, 0.815, 0.655), (-0.5, 0.945, 1.47, 0.815, 0.655),
           (0.2, 0.93, 1.455, 0.815, 0.645), (0.5, 0.92, 1.41, 0.815, 0.64), (0.95, 0.9, 1.17, 0.805, 0.66), (1.36, 0.875, 0.9, 0.79, 0.7))
    parts.append(loft([green(*s) for s in cab], glazing, name="glazing"))
    roof = [[(x + u, y + fy, z + h) for u, h in ((-wt - 0.012, zt - 0.035), (-wt * 0.85, zt + 0.012), (0, zt + 0.034), (wt * 0.85, zt + 0.012), (wt + 0.012, zt - 0.035), (0, zt - 0.02))]
            for fy, zt, wt in ((-1.66, 1.385, 0.65), (-1.35, 1.452, 0.665), (-0.5, 1.478, 0.665), (0.2, 1.462, 0.655), (0.5, 1.41, 0.645))]
    parts.append(loft(roof, body, name="roof"))
    for sx in (-1, 1):
        def P(u, fy, h, sx=sx): return (x + sx * u, y + fy, z + h)
        parts.append(tube([P(0.795, 1.36, 0.9), P(0.74, 0.95, 1.17), P(0.655, 0.5, 1.405)], 0.032, body))             # A pillar
        parts.append(tube([P(0.665, -1.64, 1.385), P(0.745, -1.8, 1.2), P(0.81, -1.97, 0.985)], 0.06, body))             # C pillar
        parts.append(tube([P(0.822, -0.38, 0.95), P(0.745, -0.38, 1.2), P(0.672, -0.38, 1.44)], 0.028, trim))            # B pillar
        parts.append(tube([P(0.808, -1.98, 0.975), P(0.83, -1.0, 0.975), P(0.832, 0.2, 0.945), P(0.805, 1.34, 0.9)], 0.012, trim))   # window line
        for fy in (-0.38, 0.92, -1.28):                                                                            # door shut lines
            parts.append(tube([P(0.884, fy, 0.36), P(0.886, fy, 0.6), P(0.862, fy, 0.9)], 0.0035, trim))
        for fy in (-0.18, -1.08):
            parts.append(box(P(0.884, fy, 0.82), (0.016, 0.14, 0.028), body, bevel=0.008))
        parts.append(box(P(0.88, 0.0, 0.33), (0.03, 2.1, 0.12), trim, bevel=0.02))                                      # sill
        parts.append(tube([P(0.86, 0.86, 0.96), P(0.93, 0.84, 0.99)], 0.018, body))
        parts.append(box(P(0.99, 0.82, 1.02), (0.13, 0.17, 0.11), body, bevel=0.05))                                     # mirror
        for fy in (-1.28, 1.3):                                                                                    # dark wheel wells and arch trims
            parts.append(cyl(P(0.868, fy, 0.31), 0.372, 0.04, mat((0.004, 0.004, 0.005), 0.9, bump=0), rot=(0, R90, 0), v=40))
            parts.append(tube([P(0.895, fy + 0.385 * math.cos(a), 0.31 + 0.385 * math.sin(a)) for a in (k / 10 * math.pi for k in range(11))], 0.024, trim))
        parts.append(box(P(0.68, -2.045, 0.82), (0.24, 0.07, 0.17), mat((0.18, 0.005, 0.004), 0.08, coat=1.0, bump=0), bevel=0.03))   # tail lamp lens
        parts.append(box(P(0.68, -2.088, 0.84), (0.17, 0.008, 0.035), emit((1.0, 0.03, 0.015), 5.0 if lights else 0.05), bevel=0.003))
        parts.append(box(P(0.62, 2.07, 0.62), (0.3, 0.06, 0.1), mat((0.5, 0.52, 0.55), 0.05, 1.0, bump=0), bevel=0.025))     # headlamp
    parts.append(box((x, y - 2.04, z + 0.43), (1.66, 0.12, 0.24), trim, bevel=0.055))                                    # bumpers
    parts.append(box((x, y + 2.05, z + 0.42), (1.6, 0.12, 0.22), trim, bevel=0.055))
    parts.append(box((x, y - 2.068, z + 0.68), (0.52, 0.012, 0.12), plastic((0.62, 0.6, 0.52), 0.35), bevel=0.004))      # blank plate
    parts.append(box((x, y - 2.063, z + 0.83), (0.9, 0.012, 0.012), steel(0.2), bevel=0.004))
    parts.append(box((x, y - 1.66, z + 1.425), (1.2, 0.16, 0.035), body, rot=(0.12, 0, 0), bevel=0.014))                # spoiler
    parts.append(box((x, y - 1.74, z + 1.405), (0.3, 0.012, 0.022), emit((1.0, 0.03, 0.015), 3.0 if lights else 0.05), bevel=0.002))
    parts.append(tube([(x - 0.35, y - 1.955, z + 1.07), (x + 0.1, y - 1.85, z + 1.19)], 0.008, trim, False))              # rear wiper
    parts.append(cyl((x - 0.55, y - 2.04, z + 0.3), 0.04, 0.12, steel(0.3), rot=(R90, 0, 0), v=20))                       # exhaust
    adopt_keep(g, parts)
    for sx in (-1, 1):
        for sy, nm in ((-1.28, "r"), (1.3, "f")):
            w = _wheel(x + sx * 0.8, y + sy, z + 0.31, sx, "%s_%s%s" % (wheel_name, nm, "l" if sx < 0 else "r"))
            w.parent = g; w.location = Vector(w.location) - Vector(g.location)
    if lights:
        for sx in (-1, 1):
            p = K.point((0, 0, 0), 12, (1.0, 0.08, 0.04), 0.08)
            p.parent = g; p.location = (sx * 0.68, -2.22, 0.82)
    g.rotation_euler.z = yaw
    return g



def exposure(v):
    bpy.context.scene.view_settings.exposure = v


def loft(rings, m, cap=True, sub=2, name="loft"):
    n = len(rings[0])
    verts = [p for r in rings for p in r]
    faces = []
    for k in range(len(rings) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    if cap:
        faces.append(tuple(range(n))[::-1])
        faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if sub:
        md = o.modifiers.new("s", "SUBSURF"); md.levels = sub; md.render_levels = sub
    return o


def oval(cx, cy, z, rx, ry, n=20, power=2.6, wob=0.0, phase=0.0):
    """A horizontal rounded cross-section; wob adds cloth folds."""
    out = []
    for i in range(n):
        a = i / n * math.tau
        c, s = math.cos(a), math.sin(a)
        k = 1 + wob * (math.sin(a * 5 + phase) + 0.6 * math.sin(a * 9 - phase * 2.1))
        out.append((cx + rx * k * math.copysign(abs(c) ** (2 / power), c), cy + ry * k * math.copysign(abs(s) ** (2 / power), s), z))
    return out


def sleeve(path, radii, m, wob=0.07, name="sleeve"):
    """A sleeve along a mostly vertical path with wrinkles."""
    pts, rs = [], []
    for k in range(len(path) - 1):
        for j in range(4):
            t = j / 4
            pts.append(tuple(a + (b - a) * t for a, b in zip(path[k], path[k + 1])))
            rs.append(radii[k] + (radii[k + 1] - radii[k]) * t)
    pts.append(path[-1]); rs.append(radii[-1])
    rings = [oval(p[0], p[1], p[2], r * (1 + wob * math.sin(i * 2.1)), r * 0.72 * (1 + wob * math.cos(i * 1.7)), 14, 2.2, wob * 0.6, i * 0.9)
             for i, (p, r) in enumerate(zip(pts, rs))]
    return loft(rings, m, name=name)


def adopt_keep(g, objs):
    """Parent objects to a group whether their points are in world space (lofts, curves) or their origin is."""
    for o in objs:
        o.parent = g
        o.location = Vector(o.location) - Vector(g.location)
    return g


def PALE_CORD(): return fabric((0.55, 0.55, 0.55))


def slab(cx, cy, z0, w, d, h, m, yaw=0.0, seed=1):
    """A soft folded layer of cloth: rounded edges, a slightly lumpy top."""
    rnd = random.Random(seed)
    c, s = math.cos(yaw), math.sin(yaw)
    rings = []
    stations = [(-0.5, 0.35, 0.9), (-0.485, 0.9, 0.97), (-0.43, 1.0, 1.0), (-0.2, 1.0, 1.0), (0.05, 1.0, 1.0), (0.25, 1.0, 1.0), (0.43, 1.0, 1.0), (0.485, 0.9, 0.97), (0.5, 0.35, 0.9)]
    for fy, hk, wk in stations:
        hh = h / 2 * hk
        lump = 1 + rnd.uniform(-0.09, 0.09)
        ring = []
        prof = ((-0.47, -0.55), (-0.5, 0.0), (-0.47, 0.7), (-0.36, 1.0), (-0.12, 0.92), (0.1, 1.04), (0.34, 0.96), (0.47, 0.7), (0.5, 0.0), (0.47, -0.55), (0.36, -1.0), (0.0, -1.0), (-0.36, -1.0))
        for fx, fz in prof:
            px, py = fx * w * wk, fy * d + rnd.uniform(-0.002, 0.002)
            pz = z0 + h / 2 + fz * hh * (lump if fz > 0 else 1)
            ring.append((cx + px * c - py * s, cy + px * s + py * c, pz))
        rings.append(ring)
    return loft(rings, m, name="fold")


def bust(x, y, z, m, scale=1.0):
    """A flat head-and-shoulders silhouette, no features."""
    head = [(0.047 * math.sin(a), 0.062 + 0.058 * math.cos(a)) for a in (i / 24 * math.tau for i in range(24))]
    prism([(x + u * scale, z + w * scale) for u, w in head], 0.002, m, (0, y, 0))
    body = [(-0.11, -0.095), (-0.108, -0.045), (-0.088, -0.012), (-0.05, 0.004), (-0.026, 0.018), (-0.022, 0.035), (0.022, 0.035), (0.026, 0.018), (0.05, 0.004), (0.088, -0.012), (0.108, -0.045), (0.11, -0.095)]
    prism([(x + u * scale, z + w * scale) for u, w in body], 0.002, m, (0, y - 0.0005, 0))


def case_folder(cx, cy, z, h, colour, yaw=0.0, seed=1):
    """One full case folder: two card covers, a sheaf of paper slightly out of line, a spine and an index tab."""
    rnd = random.Random(seed)
    card = mat(colour, 0.72, scale=45, var=0.14, bump=0.25, dist=0.0008)
    paper = mat((0.74, 0.71, 0.62), 0.85, scale=60, var=0.06, bump=0.1, dist=0.0005)
    c, s = math.cos(yaw), math.sin(yaw)

    def at(dx, dy): return (cx + dx * c - dy * s, cy + dx * s + dy * c)
    box((cx, cy, z + 0.0015), (0.34, 0.25, 0.003), card, rot=(0, 0, yaw), bevel=0.001)
    box((cx, cy, z + h - 0.0015), (0.34, 0.25, 0.003), card, rot=(0, 0, yaw), bevel=0.001)
    box((*at(-0.169, 0), z + h / 2), (0.004, 0.25, h), card, rot=(0, 0, yaw), bevel=0.0015)
    sheets = max(3, int((h - 0.006) / 0.0032))
    for i in range(sheets):
        zz = z + 0.003 + (i + 0.5) * (h - 0.006) / sheets
        box((*at(0.004 + rnd.uniform(-0.007, 0.006), rnd.uniform(-0.006, 0.006)), zz), (0.322, 0.236, (h - 0.006) / sheets * 0.6), paper, rot=(0, 0, yaw + rnd.uniform(-0.015, 0.015)), bevel=0)
    box((*at(rnd.uniform(-0.1, 0.1), -0.131), z + h - 0.004), (0.075, 0.02, 0.003), card, rot=(0, 0, yaw), bevel=0.001)
    box((*at(0.06, -0.119), z + h / 2), (0.016, 0.004, h + 0.002), mat((0.35, 0.05, 0.04), 0.6, bump=0.1), rot=(0, 0, yaw), bevel=0.001)


def _wheel(x, y, z, sx, name):
    w = group(name, (x, y, z))
    tyre = lathe([(0.2, -0.105), (0.285, -0.11), (0.308, -0.085), (0.31, 0.085), (0.285, 0.11), (0.2, 0.105), (0.2, -0.105)], rubber(), (x, y, z), (0, R90, 0), seg=48)
    alloy = mat((0.5, 0.52, 0.55), 0.28, 1.0, scale=8, var=0.04, bump=0.01)
    parts = [tyre, cyl((x + sx * 0.06, y, z), 0.205, 0.04, dark_steel(), rot=(0, R90, 0), v=40),
             torus((x + sx * 0.1, y, z), 0.19, 0.016, alloy, rot=(0, R90, 0)), cyl((x + sx * 0.105, y, z), 0.05, 0.03, alloy, rot=(0, R90, 0), v=24)]
    for k in range(5):
        a = k / 5 * math.tau
        parts.append(box((x + sx * 0.095, y + math.sin(a) * 0.11, z + math.cos(a) * 0.11), (0.02, 0.038, 0.16), alloy, rot=(-a, 0, 0), bevel=0.008))
    adopt(w, *parts)
    return w


def police_van(x, y, name="van"):
    """A generic police van, front toward -Y: rounded body, raked windscreen, blue-and-yellow side blocks, roof beacons. No lettering."""
    g = group(name, (x, y, 0))
    white = mat((0.7, 0.72, 0.75), 0.26, 0.25, scale=2, var=0.03, bump=0.004, coat=1.0)
    glazing = mat((0.012, 0.016, 0.022), 0.04, scale=2, var=0.02, bump=0, coat=1.0, spec=0.8)
    trim = mat((0.018, 0.018, 0.022), 0.55, scale=30, var=0.1, bump=0.15)
    parts = []

    def sec(fy, w, z0, z1):
        pts = [(w * 0.85, z0), (w, z0 + 0.1), (w, (z0 + z1) / 2), (w * 0.96, z1 - 0.1), (w * 0.85, z1)]
        ring = [(0, z0)] + pts + [(0, z1 + 0.03)] + [(-u, h) for u, h in pts[::-1]]
        return [(x + u, y + fy, h) for u, h in ring]
    st = ((-2.6, 0.82, 0.5, 0.95), (-2.52, 0.93, 0.36, 1.08), (-1.95, 0.99, 0.34, 1.22), (-1.55, 1.0, 0.34, 1.62), (-1.15, 1.0, 0.34, 2.12), (-0.8, 1.0, 0.34, 2.22), (1.0, 1.0, 0.34, 2.24), (2.35, 1.0, 0.36, 2.2), (2.55, 0.94, 0.42, 2.1))
    parts.append(loft([sec(*s) for s in st], white, name="vanbody"))
    parts.append(tube([(x - 0.78, y - 1.9, 1.3), (x + 0.78, y - 1.9, 1.3)], 0.03, trim, False))
    parts.append(prism([(-1.93, 1.37), (-1.21, 2.11), (-1.14, 2.1), (-1.87, 1.34)], 1.62, glazing, (x, y, 0), bevel=0.01, axis="x"))     # windscreen
    for sx in (-1, 1):
        parts.append(prism([(-1.55, 1.38), (-1.05, 1.95), (-0.45, 1.97), (-0.45, 1.38)], 0.02, glazing, (x + sx * 1.0, y, 0), bevel=0.006, axis="x"))
        for k in range(7):
            col = (0.02, 0.07, 0.42) if k % 2 == 0 else (0.75, 0.62, 0.02)
            parts.append(box((x + sx * 1.012, y - 1.55 + k * 0.58, 1.06), (0.012, 0.58, 0.22), mat(col, 0.22, bump=0, coat=1.0), bevel=0.002))
        for fy in (-0.38, 0.9):
            parts.append(tube([(x + sx * 1.008, y + fy, 0.45), (x + sx * 1.008, y + fy, 2.02)], 0.004, trim, False))
        parts.append(box((x + sx * 1.13, y - 1.62, 1.42), (0.12, 0.1, 0.26), trim, bevel=0.03))
        parts.append(box((x + sx * 0.68, y - 2.56, 0.78), (0.28, 0.06, 0.13), mat((0.5, 0.52, 0.55), 0.05, 1.0, bump=0), bevel=0.03))
        for fy in (-1.7, 1.65):
            parts.append(cyl((x + sx * 0.99, y + fy, 0.36), 0.43, 0.05, mat((0.004, 0.004, 0.005), 0.9, bump=0), rot=(0, R90, 0), v=40))
            parts.append(tube([(x + sx * 1.02, y + fy + 0.45 * math.cos(a), 0.36 + 0.45 * math.sin(a)) for a in (k / 10 * math.pi for k in range(11))], 0.035, trim))
        parts.append(box((x + sx * 0.45, y - 0.85, 2.31), (0.55, 0.24, 0.1), emit((0.03, 0.12, 0.9), 2.5), bevel=0.04))
    parts.append(box((x, y - 0.85, 2.27), (1.6, 0.3, 0.05), trim, bevel=0.015))
    parts.append(box((x, y - 2.58, 0.52), (1.85, 0.14, 0.28), trim, bevel=0.06))
    for k in range(4): parts.append(box((x, y - 2.62, 0.68 + k * 0.045), (0.75, 0.02, 0.018), trim, bevel=0.005))
    adopt_keep(g, parts)
    for sx in (-1, 1):
        for fy in (-1.7, 1.65):
            w = _wheel(x + sx * 0.93, y + fy, 0.36, sx, "vanwheel")
            w.scale = (1.15, 1.15, 1.15); w.parent = g; w.location = Vector(w.location) - Vector(g.location)
    return g

