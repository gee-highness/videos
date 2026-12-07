"""Interior and object pictures. Each function builds one still."""
import math, random
import bpy
from mathutils import Vector
from helpers import *

INK = lambda: mat((0.015, 0.015, 0.02), 0.7, scale=60, var=0.2, bump=0)
PAPER = lambda c=(0.72, 0.68, 0.56): mat(c, 0.82, scale=35, var=0.07, bump=0.12, dist=0.0015)


def _desk(top=(0.12, 0.052, 0.022), night=False, lamp=True, wall=(0.07, 0.1, 0.07)):
    """Desk surface at z=0, wall behind, window light from the left, banker's lamp."""
    box((0, 0.1, -0.03), (2.2, 1.2, 0.06), wood(top, "x", 0.28), bevel=0.012)
    box((0, 1.15, 0.5), (4, 0.06, 2.4), mat(wall, 0.85, scale=5, var=0.12, bump=0.2), bevel=0)
    for z in (0.25, 0.29): box((0, 1.115, z), (4, 0.015, 0.012), mat((0.1, 0.06, 0.03), 0.45), bevel=0.004)
    if night:
        sky((0.004, 0.007, 0.018), (0.012, 0.018, 0.04), strength=1)
        area((-1.1, -0.3, 0.8), (0, 0.1, 0), 3.5, (0.45, 0.6, 1.0), 0.8)
    else:
        sky((0.12, 0.14, 0.18), (0.2, 0.19, 0.17), strength=0.6)
        area((-1.0, -0.15, 0.75), (0, 0.1, 0), 11, (1.0, 0.9, 0.76), 0.5)
        area((1.2, -0.7, 0.5), (0, 0.1, 0), 2.0, (0.7, 0.8, 1.0), 1.0)
    if lamp:
        b = brass()
        x, y = 0.4, 0.5
        lathe([(0.001, 0), (0.095, 0), (0.095, 0.012), (0.07, 0.022), (0.02, 0.032), (0.011, 0.05)], b, (x, y, 0))
        tube([(x, y, 0.04), (x, y + 0.02, 0.24), (x - 0.03, y - 0.01, 0.36), (x - 0.1, y - 0.07, 0.385)], 0.008, b)
        lathe([(0.012, 0.07), (0.05, 0.055), (0.085, 0.02), (0.095, -0.02), (0.09, -0.022), (0.08, 0.015), (0.045, 0.047), (0.01, 0.06)],
              mat((0.015, 0.09, 0.045), 0.18, coat=1.0, bump=0), (x - 0.12, y - 0.09, 0.33))
        sph((x - 0.12, y - 0.09, 0.33), 0.022, emit((1.0, 0.66, 0.3), 14))
        point((x - 0.12, y - 0.09, 0.29), 7 if night else 3, (1.0, 0.66, 0.32), 0.03)
    return random.Random(5)


def _books(x, y, n, rnd, z=0.0, rot=0.2):
    for i in range(n):
        h = rnd.uniform(0.025, 0.045)
        c = rnd.choice(((0.12, 0.03, 0.02), (0.02, 0.05, 0.09), (0.07, 0.06, 0.02), (0.02, 0.06, 0.04)))
        a = rot + rnd.uniform(-0.12, 0.12)
        box((x, y, z + h / 2), (0.22, 0.16, h * 0.7), PAPER((0.6, 0.55, 0.42)), rot=(0, 0, a), bevel=0.002)
        for dz in (h * 0.42, -h * 0.42):
            box((x, y, z + h / 2 + dz), (0.232, 0.17, h * 0.16), mat(c, 0.6, scale=60, var=0.35, bump=0.35, dist=0.001), rot=(0, 0, a), bevel=0.002)
        z += h


def _pen(loc, angle, body=None, nib=True):
    """A fountain pen lying on the desk, pointing along `angle`."""
    body = body or mat((0.008, 0.008, 0.012), 0.12, coat=1.0, bump=0)
    r = (0, R90, angle); p = Vector(loc); d = Vector((math.cos(angle), math.sin(angle), 0))
    cyl(p, 0.0065, 0.11, body, rot=r, v=32)
    for k in (-0.055, 0.03): cyl(p + d * k, 0.0071, 0.005, gold(0.18), rot=r, v=32)
    sph(p - d * 0.057, 0.0064, body)
    if nib:
        cone(p + d * 0.067, 0.0055, 0.003, 0.024, body, rot=r)
        cone(p + d * 0.087, 0.0036, 0.0004, 0.018, gold(0.15), rot=r)


def _lines(x, y, w, rows, gap, z, rnd, ink, angle=0.0, h=0.0035):
    """Illegible handwriting or typing: broken word strokes."""
    ca, sa = math.cos(angle), math.sin(angle)
    for i in range(rows):
        u = -w / 2; end = w / 2 - (rnd.uniform(0, w * 0.4) if i % 3 == 2 else rnd.uniform(0, w * 0.06))
        while u < end - 0.008:
            wl = min(rnd.uniform(0.008, 0.03), end - u)
            px, py = u + wl / 2, -i * gap
            box((x + px * ca - py * sa, y + px * sa + py * ca, z), (wl, h, 0.0003), ink, rot=(0, 0, angle), bevel=0)
            u += wl + 0.0055


def _seal(x, y, z, r=0.022):
    wax = mat((0.22, 0.008, 0.006), 0.22, scale=40, var=0.25, bump=0.25, dist=0.002, coat=0.6)
    lathe([(0.001, 0.0045), (r * 0.5, 0.0045), (r * 0.55, 0.006), (r * 0.62, 0.0042), (r * 0.72, 0.0085), (r * 0.92, 0.0075), (r, 0.003), (r * 1.04, 0.0001)],
          wax, (x, y, z), flute=0.1, flutes=5)
    torus((x, y, z + 0.005), r * 0.3, 0.001, wax)


def deed_1958():
    rnd = _desk(); ink = INK()
    box((0.0, 0.05, 0.001), (0.62, 0.44, 0.002), mat((0.045, 0.07, 0.05), 0.75, scale=70, bump=0.3, dist=0.001), bevel=0.0008)
    a = -0.05
    box((0.0, 0.02, 0.0035), (0.235, 0.33, 0.001), PAPER(), rot=(0, 0, a), bevel=0)
    z = 0.0043
    text("WARRANTY  DEED", (0.004, 0.14, z), 0.021, ink, (0, 0, a))
    box((0.003, 0.122, z), (0.16, 0.0012, 0.0002), ink, rot=(0, 0, a), bevel=0)
    _lines(0.0, 0.1, 0.19, 7, 0.013, z, rnd, ink, a, 0.0028)
    text("OMAHA, NEBRASKA", (-0.006, -0.004, z), 0.012, ink, (0, 0, a))
    text("1958", (-0.008, -0.043, z), 0.05, ink, (0, 0, a))
    _lines(-0.008, -0.085, 0.19, 3, 0.013, z, rnd, ink, a, 0.0028)
    _seal(0.075, -0.12, 0.004, 0.019)
    _pen((0.15, -0.045, 0.01), 1.9)
    # typewriter
    body = mat((0.012, 0.014, 0.016), 0.25, 0.3, coat=0.5, bump=0.02)
    prism([(-0.15, 0), (0.15, 0), (0.15, 0.05), (0.07, 0.115), (-0.15, 0.115)], 0.32, body, (-0.19, 0.38, 0), (0, 0, -R90 + 0.22), bevel=0.016)
    cyl((-0.17, 0.46, 0.14), 0.026, 0.34, mat((0.01, 0.01, 0.01), 0.5), rot=(0, R90, 0.22))
    for r in range(3):
        for i in range(9):
            u, v = -0.11 + i * 0.027 + r * 0.006, -0.135 + r * 0.028
            ca, sa = math.cos(0.22), math.sin(0.22)
            lathe([(0.001, 0.004), (0.0095, 0.004), (0.0105, 0), (0.009, -0.004)], metal((0.7, 0.7, 0.68), 0.25),
                  (-0.19 + u * ca - v * sa, 0.38 + u * sa + v * ca, 0.062 + r * 0.02), seg=24)
    box((-0.15, 0.47, 0.2), (0.2, 0.004, 0.12), PAPER(), rot=(-0.15, 0, 0.22), bevel=0)
    _books(0.31, 0.4, 3, rnd, rot=-0.3)
    cam((0.03, -0.52, 0.47), (-0.005, 0.045, 0.02), lens=68, fstop=2.6, focus=(0, -0.03, 0.004))


def cheque_1958():
    rnd = _desk(); ink = INK(); a = 0.07
    green = mat((0.3, 0.45, 0.33), 0.8, scale=60, var=0.1, bump=0.08, dist=0.001)
    pale = PAPER((0.55, 0.68, 0.52)); line = mat((0.03, 0.09, 0.06), 0.7, scale=60, bump=0)
    def at(u, v, z=0.004):
        return (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a), z)
    box(at(0, 0, 0.002), (0.2, 0.11, 0.0012), green, rot=(0, 0, a), bevel=0)
    box(at(0, 0, 0.0029), (0.186, 0.097, 0.0008), pale, rot=(0, 0, a), bevel=0)
    z = 0.0036
    text("FIRST NATIONAL BANK", at(-0.085, 0.037, z), 0.0072, line, (0, 0, a), "LEFT")
    text("OMAHA, NEBR.", at(-0.085, 0.027, z), 0.0048, line, (0, 0, a), "LEFT")
    text("1958", at(0.07, 0.036, z), 0.0095, ink, (0, 0, a))
    text("PAY TO THE ORDER OF", at(-0.085, 0.008, z), 0.0045, line, (0, 0, a), "LEFT")
    box(at(-0.018, 0.0025, z), (0.108, 0.0005, 0.0002), line, rot=(0, 0, a), bevel=0)
    box(at(0.061, 0.01, z), (0.049, 0.022, 0.0003), PAPER((0.8, 0.82, 0.7)), rot=(0, 0, a), bevel=0)
    text("$31,500", at(0.061, 0.0098, 0.0042), 0.0125, ink, (0, 0, a))
    text("Thirty-one thousand five hundred", at(-0.085, -0.012, z), 0.0072, ink, (0, 0, a), "LEFT")
    box(at(-0.002, -0.0175, z), (0.17, 0.0005, 0.0002), line, rot=(0, 0, a), bevel=0)
    box(at(0.05, -0.036, z), (0.07, 0.0005, 0.0002), line, rot=(0, 0, a), bevel=0)
    tube([at(0.022 + i * 0.0045, -0.033 + 0.004 * math.sin(i * 2.3) * (1 - i / 14), 0.004) for i in range(11)], 0.00035, ink)
    text("|: 1040-0032 |:  0418 |:", at(-0.085, -0.041, z), 0.0048, ink, (0, 0, a), "LEFT")
    _pen((0.104, -0.052, 0.01), 2.55)
    box((-0.12, 0.2, 0.008), (0.26, 0.19, 0.014), mat((0.05, 0.025, 0.012), 0.5, scale=40, bump=0.4), rot=(0, 0, -0.25), bevel=0.005)
    cam((0.012, -0.265, 0.33), (0.004, -0.006, 0.0), lens=44, fstop=4.0)


def _calendar(year, month, first_day, days, mark, night):
    """A wall calendar page with the year large, as the story needs it."""
    rnd = _desk(night=night, lamp=True)
    ink = INK(); red = mat((0.28, 0.02, 0.015), 0.5, scale=40, bump=0)
    y = 0.5
    box((-0.02, y, 0.27), (0.3, 0.012, 0.44), PAPER((0.78, 0.76, 0.68)), rot=(-0.12, 0, 0), bevel=0.002)
    tilt = (R90 - 0.12, 0, 0)
    def at(u, v): return (-0.02 + u, y - 0.008 + v * math.sin(0.12), 0.27 + v * math.cos(0.12))
    box(at(0, 0.168), (0.28, 0.002, 0.085), red, rot=(-0.12, 0, 0), bevel=0)
    text(str(year), Vector(at(0, 0.168)) + Vector((0, -0.003, 0)), 0.082, PAPER((0.85, 0.83, 0.75)), tilt)
    text(month, at(0, 0.098), 0.033, ink, tilt, spacing=1.25)
    for i, d in enumerate("SMTWTFS"): text(d, at(-0.108 + i * 0.036, 0.058), 0.015, red if i == 0 else ink, tilt)
    for d in range(1, days + 1):
        k = first_day + d - 1
        u, v = -0.108 + (k % 7) * 0.036, 0.025 - (k // 7) * 0.037
        text(str(d), at(u, v), 0.018, ink, tilt)
        if d == mark: torus(Vector(at(u, v)) + Vector((0, -0.002, 0)), 0.014, 0.0012, red, rot=tilt)
    for i in range(11): torus((-0.145 + i * 0.025, y + 0.02, 0.492), 0.009, 0.0016, metal(), rot=(0, R90, 0))
    _books(0.27, 0.34, 3, rnd, rot=0.3)
    _pen((-0.08, 0.17, 0.008), 0.35)
    lathe([(0.001, 0), (0.038, 0), (0.042, 0.095), (0.038, 0.097), (0.034, 0.01), (0.001, 0.008)], mat((0.6, 0.57, 0.5), 0.2, coat=0.8, bump=0.02), (-0.24, 0.36, 0))
    if night: area((-0.4, -0.1, 0.55), (-0.02, 0.5, 0.3), 3.0, (1.0, 0.7, 0.4), 0.4)
    cam((0.07, -0.62, 0.34), (-0.015, 0.49, 0.272), lens=70, fstop=2.4)


def calendar_2020(): _calendar(2020, "JANUARY", 3, 31, None, False)
def calendar_2006(): _calendar(2006, "JUNE", 4, 30, 26, True)


def _flip_phone(x, y, yaw, open_deg=118):
    """Generic clamshell: base with keypad, hinged lid with a dim screen."""
    shell = mat((0.055, 0.06, 0.07), 0.28, 0.55, scale=60, var=0.1, bump=0.02, coat=0.4)
    key = mat((0.3, 0.31, 0.33), 0.35, 0.4, scale=60, bump=0)
    c, s = math.cos(yaw), math.sin(yaw)
    def at(u, v, z): return (x + u * c - v * s, y + u * s + v * c, z)
    box(at(0, 0, 0.0075), (0.052, 0.098, 0.015), shell, rot=(0, 0, yaw), bevel=0.0065)
    ink = PAPER((0.82, 0.84, 0.86))
    for r, row in enumerate(("123", "456", "789", "*0#")):
        for i, ch in enumerate(row):
            p = at(-0.0145 + i * 0.0145, -0.002 - r * 0.0115, 0.0152)
            box(p, (0.012, 0.0085, 0.0022), key, rot=(0, 0, yaw), bevel=0.001)
            text(ch, (p[0], p[1], 0.0165), 0.0058, INK(), (0, 0, yaw))
    lathe([(0.0001, 0.0022), (0.0045, 0.0022), (0.005, 0)], metal((0.65, 0.66, 0.68)), at(0, 0.019, 0.0148))
    torus(at(0, 0.019, 0.0158), 0.0095, 0.0022, key)
    for u, col in ((-0.017, (0.05, 0.3, 0.08)), (0.017, (0.35, 0.03, 0.02))):
        box(at(u, 0.019, 0.0152), (0.011, 0.012, 0.002), mat(col, 0.35, bump=0), rot=(0, 0, yaw), bevel=0.0009)
    cyl(at(0, 0.05, 0.0115), 0.0068, 0.046, shell, rot=(0, R90, yaw))
    t = math.radians(180 - open_deg)
    def lid(d, off):   # d along the lid from the hinge, off = normal offset
        return at(0, 0.052 + d * math.cos(t) - off * math.sin(t), 0.013 + d * math.sin(t) + off * math.cos(t))
    box(lid(0.047, 0.003), (0.052, 0.092, 0.008), shell, rot=(t, 0, yaw), bevel=0.0035)
    box(lid(0.05, -0.0012), (0.043, 0.064, 0.0006), emit((0.12, 0.28, 0.42), 0.9), rot=(t, 0, yaw), bevel=0)
    for d, sz, s_ in ((0.064, 0.011, "12:08"), (0.042, 0.0048, "Fri 3 Jan")):
        text(s_, lid(d, -0.0022), sz, emit((0.9, 0.97, 1.0), 1.4), (t, 0, yaw))
    for i in range(5): box(lid(0.088, -0.0014), (0.002, 0.012, 0.0004), key, rot=(t, 0, yaw), bevel=0) if i == 2 else None
    box(lid(0.0875, -0.0014), (0.016, 0.0022, 0.0004), INK(), rot=(t, 0, yaw), bevel=0.0008)


def flip_phone():
    rnd = _desk()
    _flip_phone(0, 0, 0.42)
    _books(-0.22, 0.3, 3, rnd, rot=-0.4)
    _pen((0.12, 0.09, 0.008), 2.1)
    cam((0.02, -0.34, 0.27), (-0.005, 0.045, 0.035), lens=82, fstop=3.2)


def phone_choice():
    """The flip phone beside an unopened new smartphone box."""
    _desk()
    _flip_phone(-0.052, 0.015, 0.28, 112)
    white = mat((0.72, 0.73, 0.75), 0.28, scale=40, var=0.03, bump=0.02, coat=0.3)
    box((0.058, 0.04, 0.019), (0.082, 0.165, 0.038), white, rot=(0, 0, -0.2), bevel=0.006)
    box((0.058, 0.04, 0.0415), (0.083, 0.166, 0.008), white, rot=(0, 0, -0.2), bevel=0.0035)
    box((0.058, 0.04, 0.0458), (0.052, 0.112, 0.0006), mat((0.008, 0.009, 0.014), 0.08, coat=1.0, bump=0), rot=(0, 0, -0.2), bevel=0.0002)
    box((0.058, 0.04, 0.0463), (0.018, 0.0022, 0.0003), metal((0.5, 0.5, 0.52)), rot=(0, 0, -0.2), bevel=0)
    cam((0.01, -0.46, 0.38), (0.002, 0.035, 0.025), lens=56, fstop=3.5, focus=(0.0, 0.025, 0.04))


def wax_letter():
    rnd = _desk(night=True)
    env = PAPER((0.68, 0.6, 0.43))
    box((0, 0.0, 0.003), (0.24, 0.155, 0.005), env, rot=(0, 0, 0.12), bevel=0.0015)
    c, s = math.cos(0.12), math.sin(0.12)
    def at(u, v, z=0.0058): return (u * c - v * s, u * s + v * c, z)
    mesh([at(-0.12, 0.0775), at(0.12, 0.0775), at(0.006, -0.012, 0.0064), at(-0.006, -0.012, 0.0064)], [(0, 3, 2, 1)], PAPER((0.6, 0.52, 0.36)))
    _seal(*at(0, -0.01, 0.0066), 0.024)
    b = brass(0.2); wd = wood((0.09, 0.03, 0.015), "z", 0.25)
    x, y = 0.052, 0.055
    lathe([(0.001, 0), (0.019, 0), (0.021, 0.006), (0.018, 0.012), (0.008, 0.018), (0.007, 0.03)], b, (x, y, 0.045), rot=(0.35, -0.5, 0))
    lathe([(0.007, 0.03), (0.011, 0.038), (0.009, 0.06), (0.015, 0.082), (0.012, 0.096), (0.001, 0.1)], wd, (x, y, 0.045), rot=(0.35, -0.5, 0))
    cyl((-0.15, 0.1, 0.045), 0.011, 0.09, mat((0.25, 0.01, 0.008), 0.3, coat=0.5), v=32)
    sph((-0.15, 0.1, 0.1), 0.006, emit((1.0, 0.55, 0.15), 18), s=(0.75, 0.75, 1.9)); point((-0.15, 0.1, 0.11), 0.9, (1.0, 0.55, 0.2), 0.008)
    _pen((-0.06, -0.11, 0.008), 0.25)
    _books(0.27, 0.4, 3, rnd)
    area((-0.45, -0.25, 0.45), (0, 0, 0), 4.5, (1.0, 0.76, 0.48), 0.3)
    cam((-0.005, -0.4, 0.37), (0.004, 0.022, 0.025), lens=60, fstop=3.2, focus=at(0, -0.01, 0.012))


def final_letter():
    rnd = _desk(night=True)
    ink = mat((0.012, 0.016, 0.05), 0.5, scale=60, bump=0); a = 0.07
    box((0, 0.02, 0.002), (0.22, 0.3, 0.0015), PAPER((0.76, 0.71, 0.57)), rot=(0, 0, a), bevel=0)
    _lines(-0.008, 0.13, 0.17, 15, 0.015, 0.0031, rnd, ink, a, 0.0018)
    tube([(0.0 + i * 0.006, -0.108 + 0.008 * math.sin(i * 1.9) * (1 - i / 13), 0.0033) for i in range(11)], 0.0005, ink)
    _pen((0.09, -0.09, 0.01), 2.0)
    rim = brass(0.2)
    for x in (-0.19, -0.135):
        torus((x, -0.06, 0.006), 0.023, 0.0017, rim); cyl((x, -0.06, 0.0055), 0.022, 0.0006, glass())
    tube([(-0.167, -0.056, 0.008), (-0.162, -0.05, 0.013), (-0.157, -0.056, 0.008)], 0.0013, rim)
    tube([(-0.212, -0.058, 0.007), (-0.23, -0.02, 0.006), (-0.17, 0.06, 0.004)], 0.0012, rim)
    tube([(-0.112, -0.058, 0.007), (-0.095, -0.025, 0.006), (-0.15, 0.065, 0.004)], 0.0012, rim)
    cam((0.01, -0.45, 0.6), (-0.012, 0.0, 0.0), lens=64, fstop=3.2)


def _kitchen():
    box((0, 0.1, -0.025), (1.3, 1.1, 0.05), wood((0.24, 0.11, 0.042), "x", 0.3), bevel=0.01)
    wall = mat((0.4, 0.3, 0.16), 0.85, scale=5, var=0.1, bump=0.25)
    box((0, 1.25, 0.5), (4, 0.06, 2.6), wall, bevel=0)
    frame = mat((0.7, 0.68, 0.6), 0.4)
    box((-0.2, 1.215, 0.55), (0.82, 0.02, 0.8), emit((0.62, 0.76, 1.0), 2.4), bevel=0)
    for p, s in (((-0.2, 1.2, 0.13), (0.94, 0.09, 0.05)), ((-0.2, 1.2, 0.98), (0.94, 0.05, 0.06)), ((-0.63, 1.2, 0.55), (0.05, 0.05, 0.88)), ((0.23, 1.2, 0.55), (0.05, 0.05, 0.88)), ((-0.2, 1.2, 0.55), (0.035, 0.04, 0.82)), ((-0.2, 1.2, 0.55), (0.84, 0.04, 0.035))):
        box(p, s, frame, bevel=0.008)
    lathe([(0.001, 0), (0.06, 0), (0.08, 0.12), (0.072, 0.125)], mat((0.35, 0.12, 0.06), 0.6), (0.38, 1.0, 0))
    rnd = random.Random(21)
    leaf = mat((0.02, 0.09, 0.02), 0.45, scale=30)
    for _ in range(70):
        sph((0.38 + rnd.uniform(-.1, .1), 1.0 + rnd.uniform(-.08, .08), 0.17 + rnd.uniform(0, .16)), 0.035, leaf, s=(1, 0.6, 0.18)).rotation_euler = (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 6))
    sky((0.2, 0.24, 0.3), (0.28, 0.25, 0.2), strength=0.5)
    area((-1.0, 0.35, 0.8), (0, 0.1, 0.05), 14, (1.0, 0.86, 0.64), 0.45)
    area((0.9, -0.8, 0.6), (0, 0.1, 0.05), 3, (0.7, 0.8, 1.0), 1.0)
    area((0.2, 0.8, 0.7), (0, 0.1, 0.1), 5, (0.75, 0.85, 1.0), 0.4)


def _bag(x, y, yaw):
    kraft = mat((0.6, 0.4, 0.19), 0.75, scale=22, var=0.1, bump=0.35, dist=0.004)
    rnd = random.Random(2); w, d, h = 0.17, 0.11, 0.24
    verts, faces = [], []
    ring = []
    for i in range(10): ring.append((-w / 2 + w * i / 10, -d / 2))
    for i in range(6): ring.append((w / 2, -d / 2 + d * i / 6))
    for i in range(10): ring.append((w / 2 - w * i / 10, d / 2))
    for i in range(6): ring.append((-w / 2, d / 2 - d * i / 6))
    n, levels = len(ring), 13
    for k in range(levels):
        z = h * k / (levels - 1)
        for j, (u, v) in enumerate(ring):
            j_ = 0.0 if k == 0 else 0.0026
            top = 0.018 * math.sin(j * 1.7) * 0.5 if k == levels - 1 else 0
            side = (0.8 if abs(abs(u) - w / 2) < 1e-6 and abs(v) < 0.012 and k > 5 else 1.0)
            verts.append((u * side + rnd.uniform(-j_, j_), v * (1 - 0.35 * (k / levels) ** 3) + rnd.uniform(-j_, j_), z + top + rnd.uniform(-j_, j_) * 0.6))
    for k in range(levels - 1):
        for j in range(n):
            a = k * n + j; b = k * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(reversed(range(n))))
    o = mesh(verts, faces, kraft, "bag"); o.location = (x, y, 0); o.rotation_euler = (0, 0, yaw)
    box((x, y, h + 0.008), (0.168, 0.014, 0.04), kraft, rot=(0.5, 0, yaw), bevel=0.004)


def _cup(x, y):
    paper = PAPER((0.76, 0.74, 0.69))
    lathe([(0.001, 0), (0.031, 0), (0.033, 0.004), (0.043, 0.122), (0.045, 0.124)], paper, (x, y, 0))
    lathe([(0.0362, 0.045), (0.0405, 0.092)], mat((0.2, 0.11, 0.045), 0.85, scale=30, bump=0.6, dist=0.002), (x, y, 0), flute=0.025, flutes=44, seg=176)
    lid = mat((0.62, 0.61, 0.57), 0.3, bump=0.02)
    lathe([(0.046, 0.122), (0.047, 0.128), (0.043, 0.131), (0.04, 0.142), (0.033, 0.145), (0.031, 0.14), (0.001, 0.141)], lid, (x, y, 0))
    box((x, y - 0.027, 0.1465), (0.017, 0.008, 0.002), mat((0.02, 0.012, 0.008), 0.4), bevel=0.001)


def _sandwich(x, y, yaw):
    bun = mat((0.48, 0.23, 0.055), 0.55, scale=25, var=0.3, bump=0.45, dist=0.003)
    lathe([(0.001, 0), (0.045, 0), (0.052, 0.008), (0.05, 0.016), (0.001, 0.017)], bun, (x, y, 0.004))
    lathe([(0.001, 0.021), (0.05, 0.021), (0.054, 0.026), (0.047, 0.031), (0.001, 0.032)], mat((0.5, 0.24, 0.13), 0.45, scale=50, bump=0.5, dist=0.002), (x, y, 0.001), flute=0.07, flutes=7)
    box((x, y, 0.0365), (0.082, 0.082, 0.004), mat((0.9, 0.42, 0.015), 0.35, scale=20, bump=0.05), rot=(0.02, 0.03, yaw + 0.7), bevel=0.0018)
    lathe([(0.001, 0.038), (0.046, 0.038), (0.05, 0.044), (0.001, 0.046)], mat((0.86, 0.78, 0.5), 0.6, scale=60, bump=0.4, dist=0.002), (x, y, 0), flute=0.06, flutes=9)
    lathe([(0.049, 0.046), (0.053, 0.055), (0.049, 0.068), (0.036, 0.078), (0.001, 0.083)], bun, (x, y, 0))
    paper = PAPER((0.74, 0.68, 0.5)); rnd = random.Random(14); n = 15
    verts = []; faces = []
    for i in range(n):
        for j in range(n):
            u, v = -0.12 + 0.24 * i / (n - 1), -0.12 + 0.24 * j / (n - 1)
            r = math.hypot(u, v)
            z = 0.002 + max(0, r - 0.07) * 0.28 * (0.5 + 0.5 * math.sin(7 * math.atan2(v, u))) + rnd.uniform(0, 0.0025)
            c, s = math.cos(yaw), math.sin(yaw)
            verts.append((x + u * c - v * s, y + u * s + v * c, z))
    for i in range(n - 1):
        for j in range(n - 1): faces.append((i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1))
    mesh(verts, faces, paper, "wrap")
    crumb = bun
    for _ in range(26): sph((x + rnd.uniform(-0.13, 0.13), y + rnd.uniform(-0.13, 0.05), 0.0025), rnd.uniform(0.0008, 0.0022), crumb)


def breakfast_bag():
    _kitchen()
    _bag(-0.015, 0.2, 0.38)
    _sandwich(0.075, -0.03, -0.3)
    _cup(-0.105, 0.0)
    cam((0.02, -0.86, 0.44), (-0.002, 0.08, 0.1), lens=58, fstop=3.2, focus=(-0.015, 0.14, 0.14))


def breakfast_sandwich():
    _kitchen()
    _bag(-0.16, 0.34, 0.5)
    _sandwich(0.0, 0.0, -0.3)
    _cup(0.092, 0.17)
    cam((-0.02, -0.46, 0.28), (0.012, 0.045, 0.06), lens=72, fstop=2.4, focus=(0.0, -0.03, 0.05))


def _boy_room():
    oak = wood((0.2, 0.095, 0.034), "x", 0.35)
    box((0, 0.1, -0.025), (1.1, 0.62, 0.05), oak, bevel=0.01)
    for x in (-0.5, 0.5):
        for y in (-0.14, 0.34): box((x, y, -0.4), (0.055, 0.055, 0.72), wood((0.2, 0.095, 0.034), "z"), bevel=0.008)
    box((0, 0.1, -0.78), (3.6, 3.0, 0.05), wood((0.13, 0.06, 0.025), "y"), bevel=0)
    wall = mat((0.17, 0.23, 0.24), 0.85, scale=5, var=0.1, bump=0.25)
    box((0, 0.5, 0.35), (3.4, 0.05, 2.4), wall, bevel=0)
    for i in range(-24, 25): box((i * 0.07, 0.472, 0.35), (0.006, 0.002, 2.4), mat((0.26, 0.32, 0.31), 0.85), bevel=0)
    box((0, 0.468, 0.52), (0.6, 0.01, 0.66), emit((1.0, 0.78, 0.45), 2.2), bevel=0)
    frame = mat((0.6, 0.55, 0.42), 0.4)
    for p, s in (((0, 0.45, 0.17), (0.72, 0.09, 0.04)), ((0, 0.455, 0.87), (0.72, 0.04, 0.055)), ((-0.32, 0.455, 0.52), (0.045, 0.04, 0.72)), ((0.32, 0.455, 0.52), (0.045, 0.04, 0.72)), ((0, 0.455, 0.52), (0.62, 0.035, 0.028)), ((0, 0.455, 0.52), (0.022, 0.03, 0.68))):
        box(p, s, frame, bevel=0.006)
    sky((0.1, 0.12, 0.16), (0.2, 0.16, 0.11), strength=0.55)
    area((-0.6, 0.0, 0.7), (0, 0.05, 0), 9, (1.0, 0.82, 0.55), 0.35)
    area((0.9, -0.7, 0.5), (0, 0.1, 0), 3, (0.65, 0.76, 1.0), 0.8)
    area((0.0, 0.4, 0.55), (0, -0.05, 0), 4, (1.0, 0.82, 0.55), 0.5)
    rnd = random.Random(8)
    _books(-0.37, 0.25, 5, rnd, rot=0.1)
    lathe([(0.001, 0), (0.034, 0), (0.036, 0.04), (0.018, 0.055), (0.016, 0.066)], mat((0.008, 0.01, 0.04), 0.06, coat=1.0, bump=0), (0.34, 0.24, 0))
    cyl((0.34, 0.24, 0.072), 0.018, 0.012, metal())
    lathe([(0.001, 0), (0.048, 0), (0.05, 0.1), (0.036, 0.115), (0.038, 0.13)], glass(), (0.2, 0.31, 0))
    for _ in range(40):
        sph((0.2 + rnd.uniform(-0.03, 0.03), 0.31 + rnd.uniform(-0.03, 0.03), 0.012 + rnd.uniform(0, 0.055)), 0.01, mat((rnd.uniform(0, .4), rnd.uniform(.05, .3), rnd.uniform(0, .4)), 0.08, coat=1.0, bump=0))
    sph((0.42, 0.05, 0.037), 0.037, mat((0.62, 0.55, 0.42), 0.55, scale=40, bump=0.3))
    for z in (0.0, 1.0):
        torus((0.42, 0.05, 0.037), 0.037, 0.0008, mat((0.3, 0.03, 0.02), 0.5), rot=(0.8 + z, 0.5, 0))
    return rnd


def _certificate(x, y, a):
    rnd = random.Random(88); ink = INK()
    green = mat((0.025, 0.14, 0.08), 0.6, scale=60, bump=0)
    cream = PAPER((0.74, 0.68, 0.5))
    c, s = math.cos(a), math.sin(a)
    def at(u, v, z): return (x + u * c - v * s, y + u * s + v * c, z)
    box(at(0, 0, 0.0012), (0.28, 0.2, 0.0016), cream, rot=(0, 0, a), bevel=0)
    for w, h, t in ((0.262, 0.182, 0.0035), (0.248, 0.168, 0.001)):
        for u, v, sx, sy in ((0, h / 2, w, t), (0, -h / 2, w, t), (-w / 2, 0, t, h), (w / 2, 0, t, h)):
            box(at(u, v, 0.0022), (sx, sy, 0.0003), green, rot=(0, 0, a), bevel=0)
    for i in range(52):
        u = -0.1275 + i * 0.005
        for v in (0.0875, -0.0875): torus(at(u, v, 0.0022), 0.0028, 0.00035, green)
    text("STOCK CERTIFICATE", at(0, 0.054, 0.0024), 0.0165, green, (0, 0, a), spacing=1.1)
    text("PREFERRED  SHARES", at(0, 0.033, 0.0024), 0.0085, ink, (0, 0, a), spacing=1.3)
    text("3", at(-0.098, 0.052, 0.0024), 0.026, ink, (0, 0, a))
    text("3", at(0.098, 0.052, 0.0024), 0.026, ink, (0, 0, a))
    _lines(*at(0, 0.012, 0)[:2], 0.2, 4, 0.012, 0.0024, rnd, ink, a, 0.0018)
    text("1941", at(-0.075, -0.055, 0.0024), 0.015, ink, (0, 0, a))
    _seal(*at(0.08, -0.05, 0.0022), 0.019)
    tube([at(-0.005 + i * 0.005, -0.056 + 0.006 * math.sin(i * 2.1) * (1 - i / 12), 0.0026) for i in range(10)], 0.0004, ink)


def _pencil(loc, a):
    d = Vector((math.cos(a), math.sin(a), 0)); p = Vector(loc); r = (0, R90, a)
    cyl(p, 0.0042, 0.14, mat((0.75, 0.42, 0.015), 0.3, coat=0.5, bump=0), rot=r, v=6)
    cone(p + d * 0.079, 0.0042, 0.0012, 0.018, wood((0.45, 0.27, 0.12), "z"), rot=r, v=6)
    cone(p + d * 0.091, 0.0012, 0.0001, 0.006, mat((0.03, 0.03, 0.035), 0.4, 0.6), rot=r, v=12)
    cyl(p - d * 0.074, 0.0045, 0.009, metal((0.6, 0.55, 0.35)), rot=r, v=24)
    cyl(p - d * 0.083, 0.0042, 0.01, mat((0.55, 0.18, 0.16), 0.7), rot=r, v=24)


def boy_desk():
    _boy_room()
    _certificate(0.0, 0.0, 0.07)
    _pencil((-0.19, -0.09, 0.0045), 1.1)
    box((0.27, -0.04, 0.007), (0.15, 0.2, 0.012), mat((0.03, 0.04, 0.09), 0.65, scale=60, bump=0.4), rot=(0, 0, -0.12), bevel=0.003)
    cam((0.06, -1.25, 0.62), (-0.002, 0.14, 0.17), lens=58, fstop=3.2, focus=(0, 0, 0.002))


def certificate():
    _boy_room()
    _certificate(0.0, 0.0, 0.06)
    _pencil((-0.045, -0.128, 0.0045), 0.22)
    cam((0.012, -0.4, 0.47), (0.0, -0.01, 0.0), lens=52, fstop=3.5)
