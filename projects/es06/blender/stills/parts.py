"""es06 building blocks: materials, rooms, doors, chairs, clothes, clocks, monitors, a hatchback. Metres, Z up, the camera looks along +Y.
Everything is generic: a typical modern prison and a typical hatchback. Nothing claims to be the real Haren building or a real car model.
No faces, no readable text, no logos."""
import math, random
import bpy
from mathutils import Vector
from helpers import *
import essay_kit as K

# ---------- palette (colour script, docs: projects/es06/production/PLAN.md section 3): cool slate dusk, warm amber practicals, coral for the clothes ----------
COOL = (0.82, 0.9, 1.0)
WARM = (1.0, 0.72, 0.4)
DAY = (1.0, 0.93, 0.8)
CORAL = (0.78, 0.26, 0.17)
GREY_HOOD = (0.2, 0.2, 0.22)
PALE_HOOD = (0.62, 0.58, 0.5)


def concrete(c=(0.36, 0.37, 0.39)): return mat(c, 0.62, scale=2.5, var=0.16, bump=0.3, dist=0.012)
def polished(c=(0.3, 0.32, 0.35)): return mat(c, 0.2, scale=1.8, var=0.1, bump=0.04, dist=0.002, coat=0.35)
def paint(c=(0.5, 0.56, 0.55)): return mat(c, 0.72, scale=3.5, var=0.07, bump=0.25, dist=0.003)
def door_paint(c=(0.2, 0.3, 0.42)): return mat(c, 0.42, scale=5, var=0.07, bump=0.1, dist=0.002, coat=0.2)
def steel(rough=0.34): return metal((0.62, 0.64, 0.68), rough, 14)
def dark_steel(): return metal((0.12, 0.13, 0.15), 0.4, 14)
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
        parts.append(box((x, y - 0.06, 1.55), (0.4, 0.02, 0.15), emit((1.0, 0.76, 0.5), 1.4), bevel=0.003))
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
    """A hooded jacket hanging from a hanger at `loc` (the hanger hook). Built with bevelled soft boxes and cylinders."""
    x, y, z = loc
    g = group(name, (x, y, z))
    m = fabric(colour)
    dark = fabric(tuple(c * 0.55 for c in colour))
    zt = z - 0.12                                                        # shoulder line
    parts = [
        box((x, y, zt - 0.34), (0.5, 0.2, 0.62), m, bevel=0.07),                                   # torso
        cyl((x, y, zt - 0.03), 0.085, 0.56, m, rot=(0, R90, 0), v=24),                                # shoulders
        box((x, y - 0.1, zt - 0.28), (0.012, 0.012, 0.58), dark, bevel=0.002),                          # zip
        box((x - 0.12, y - 0.108, zt - 0.5), (0.2, 0.025, 0.13), dark, rot=(0, 0.2, 0), bevel=0.012),  # pocket left
        box((x + 0.12, y - 0.108, zt - 0.5), (0.2, 0.025, 0.13), dark, rot=(0, -0.2, 0), bevel=0.012),
        box((x, y, zt - 0.66), (0.52, 0.215, 0.07), dark, bevel=0.025),                                # hem rib
        sph((x, y + 0.075, zt + 0.0), 0.13, m, (1.1, 0.7, 0.95)),                                     # hood bunched at the back
        cyl((x - 0.045, y - 0.098, zt - 0.1), 0.006, 0.28, dark, v=8),                                  # drawstrings
        cyl((x + 0.045, y - 0.098, zt - 0.1), 0.006, 0.28, dark, v=8),
        cyl((x, y, z - 0.03), 0.005, 0.1, steel(0.3), v=8),                                          # hanger hook
    ]
    for s in (-1, 1):
        parts.append(cyl((x + s * (0.29 + sleeves_out * 0.4), y, zt - 0.3), 0.056, 0.58, m, rot=(0, s * sleeves_out, 0), v=20))
        parts.append(cyl((x + s * (0.29 + sleeves_out * 0.95), y, zt - 0.6), 0.05, 0.06, dark, rot=(0, s * sleeves_out, 0), v=20))
    adopt(g, *parts); g.rotation_euler.z = yaw
    return g


def drape_on_chair(chair_loc, colour=GREY_HOOD, yaw=0.0):
    """A sweatshirt slung over a chair back (the chair was built with the same yaw): a roll over the top, front and back panels, a sleeve, a hood."""
    x, y, z = chair_loc
    m = fabric(colour); dark = fabric(tuple(c * 0.6 for c in colour))
    c, s_ = math.cos(yaw), math.sin(yaw)
    def at(dx, dy): return (x + dx * c - dy * s_, y + dx * s_ + dy * c)      # chair-local offset to world
    top = 0.93
    px, py = at(0, 0.2); box((px, py, top - 0.1), (0.46, 0.1, 0.2), m, rot=(0, 0, yaw), bevel=0.04)
    cyl((px, py, top), 0.055, 0.46, m, rot=(0, R90, yaw), v=20)
    fx, fy = at(0, 0.1); box((fx, fy, top - 0.3), (0.44, 0.045, 0.5), m, rot=(0.06, 0, yaw), bevel=0.02)
    bx, by = at(0, 0.27); box((bx, by, top - 0.26), (0.44, 0.04, 0.42), m, rot=(-0.04, 0, yaw), bevel=0.02)
    hx, hy = at(0, 0.09); box((hx, hy, top - 0.57), (0.45, 0.05, 0.06), dark, rot=(0.06, 0, yaw), bevel=0.02)
    sx_, sy_ = at(0.27, 0.1); cyl((sx_, sy_, top - 0.34), 0.05, 0.5, m, rot=(0.08, -0.12, yaw), v=18)
    hx2, hy2 = at(-0.02, 0.33); sph((hx2, hy2, top - 0.1), 0.075, m, (1.1, 0.6, 0.8))


def folded(loc, colour, size=(0.34, 0.26), layers=3, yaw=0.0, seed=1):
    """A neat pile of folded clothes: slightly uneven layers with a visible fold edge."""
    x, y, z = loc
    rnd = random.Random(seed)
    m = fabric(colour); dark = fabric(tuple(c * 0.6 for c in colour))
    h = 0.0
    for i in range(layers):
        t = 0.045 + 0.01 * rnd.random()
        a = yaw + rnd.uniform(-0.05, 0.05)
        box((x + rnd.uniform(-0.01, 0.01), y + rnd.uniform(-0.01, 0.01), z + h + t / 2), (size[0] - 0.012 * i, size[1], t), m, rot=(0, 0, a), bevel=0.016)
        box((x, y - size[1] / 2 + 0.002, z + h + t / 2), (size[0] - 0.012 * i, 0.012, t * 0.5), dark, rot=(0, 0, a), bevel=0.004)
        h += t
    return h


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
    """About 4.1 m long, 1.75 m wide, 1.47 m high, facing +Y. A group named `name`; wheels are groups named wheel_*.
    The rear faces the camera when the car drives away. lights: tail lights lit."""
    x, y, z = loc
    g = group(name, (x, y, z))
    body = mat(colour, 0.28, scale=3, var=0.05, bump=0.04, dist=0.001, coat=1.0)
    glass_m = glass((0.06, 0.08, 0.1), 0.42, 0.04)
    trim = rubber()
    parts = []
    lower = [(-2.0, 0.32), (-2.06, 0.7), (-2.0, 0.98), (2.0, 0.9), (2.08, 0.62), (2.0, 0.32)]
    parts.append(prism(lower, 1.75, body, (x, y, z), bevel=0.11, axis="x"))
    cabin = [(-1.98, 0.95), (-1.52, 1.43), (-0.2, 1.47), (0.7, 1.43), (1.3, 0.95)]
    parts.append(prism(cabin, 1.52, glass_m, (x, y, z), bevel=0.02, axis="x"))
    parts.append(box((x, y - 0.35, z + 1.475), (1.5, 1.5, 0.04), body, bevel=0.015))                               # roof
    for sy in (-0.2, 0.62):                                                                                    # pillars
        for sx in (-1, 1): parts.append(box((x + sx * 0.77, y + sy, z + 1.2), (0.05, 0.1, 0.5), body, bevel=0.008))
    parts.append(box((x, y - 2.05, z + 0.42), (1.74, 0.12, 0.18), trim, bevel=0.03))                              # bumpers
    parts.append(box((x, y + 2.06, z + 0.4), (1.74, 0.12, 0.2), trim, bevel=0.03))
    parts.append(box((x, y - 2.08, z + 0.62), (0.4, 0.02, 0.1), plastic((0.7, 0.7, 0.68), 0.6), bevel=0.004))      # blank plate
    for sx in (-1, 1):
        parts.append(box((x + sx * 0.72, y - 2.06, z + 0.78), (0.26, 0.04, 0.14), emit((1.0, 0.04, 0.02), 7 if lights else 0.15), bevel=0.012))
        parts.append(box((x + sx * 0.72, y + 2.07, z + 0.7), (0.3, 0.04, 0.1), emit((1.0, 0.95, 0.85), 0.5), bevel=0.012))
        parts.append(box((x + sx * 0.9, y + 0.6, z + 0.98), (0.12, 0.2, 0.1), body, bevel=0.03))                    # mirrors
    seat = fabric((0.05, 0.05, 0.06))
    for sy in (0.15, -0.75):                                                                                  # seats and headrests seen through the glass
        for sx in (-1, 1):
            parts.append(box((x + sx * 0.4, y + sy - 0.1, z + 0.85), (0.42, 0.14, 0.5), seat, rot=(-0.15, 0, 0), bevel=0.04))
            parts.append(box((x + sx * 0.4, y + sy - 0.14, z + 1.18), (0.2, 0.1, 0.16), seat, bevel=0.04))
    adopt(g, *parts)
    for sx in (-1, 1):
        for sy, nm in ((-1.25, "r"), (1.3, "f")):
            w = group("%s_%s%s" % (wheel_name, nm, "l" if sx < 0 else "r"), (x + sx * 0.79, y + sy, z + 0.31))
            tyre = cyl((x + sx * 0.79, y + sy, z + 0.31), 0.31, 0.2, rubber(), rot=(0, R90, 0), v=32)
            rim = cyl((x + sx * 0.885, y + sy, z + 0.31), 0.2, 0.02, metal((0.6, 0.6, 0.62), 0.25), rot=(0, R90, 0), v=24)
            spoke = box((x + sx * 0.9, y + sy, z + 0.31), (0.012, 0.34, 0.03), dark_steel(), bevel=0.002)
            adopt(w, tyre, rim, spoke); adopt(g, w)
    if lights:
        for sx in (-1, 1): K.point((x + sx * 0.72, y - 2.3, z + 0.78), 60, (1.0, 0.1, 0.05), 0.1)
    g.rotation_euler.z = yaw
    return g
