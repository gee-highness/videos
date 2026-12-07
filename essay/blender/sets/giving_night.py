"""giving_night: coins into jars (12), lanterns over a small town (12b/12c), family kitchen table (12d)."""
import math, random, bpy
from essay_kit import *
SHOTS = {"12": 91, "12b": 24, "12c": 30, "12d": 24}
def _jars(n, rnd):
    flat_world((0.02, 0.025, 0.04), 0.03); wood_m = wood((0.2, 0.1, 0.05), 4); box((0, 0, 0.0), (4, 2, 0.04), wood_m, bevel=0.005); box((0, 0.9, 0.5), (4, 0.1, 1.0), pbr((0.12, 0.13, 0.17), 0.8, scale=8), bevel=0.0)
    box((0, 0.2, 0.75), (3.2, 0.4, 0.04), wood_m, bevel=0.01); box((0, 0.2, 0.04), (3.2, 0.4, 0.04), wood_m, bevel=0.005); gold = metal((0.85, 0.66, 0.23), 0.22)
    for i in range(12):
        x = -1.5 + i * 0.275; cyl((x, 0.2, 0.86), 0.125, 0.2, glass(), v=40); cyl((x, 0.2, 0.97), 0.1, 0.02, metal((0.7, 0.7, 0.72), 0.3), v=32)
        fill = 0.02 + 0.12 * (i / 11) ** 0.8; [cyl((x + rnd.uniform(-0.08, 0.08), 0.2 + rnd.uniform(-0.08, 0.08), 0.77 + rnd.uniform(0, fill)), 0.02, 0.004, gold, rot=(rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0), v=12) for _ in range(14)]
    cone((0.0, 0.2, 1.6), 0.03, 0.06, 0.3, metal((0.5, 0.5, 0.55), 0.3))
    for k in range(18):   # pouring coins: staggered arcs into the jar under the spout
        c = cyl((0.0, 0.2, 1.45), 0.02, 0.004, gold, v=12); s = 1 + k * 3; keyframe(c, 1, location=(0.0, 0.2, 1.45), scale=(0, 0, 0)); keyframe(c, s, location=(0.0, 0.2, 1.45), scale=(1, 1, 1)); keyframe(c, s + 9, location=(rnd.uniform(-0.03, 0.03), 0.2, 0.9 + 0.0), scale=(1, 1, 1)); keyframe(c, s + 10, location=(rnd.uniform(-0.03, 0.03), 0.2, 0.88), scale=(0, 0, 0))
    spot((0.0, 0.2, 3.0), (0.0, 0.2, 0.9), 600, (1.0, 0.75, 0.4), 40, 0.4); area((-1.5, -1.0, 1.4), (0, 0.2, 0.9), 20, (0.6, 0.7, 1.0), 1.5); haze((0, 0.2, 1.0), (4, 2, 2), 0.01, (1.0, 0.8, 0.5))
    Cam(lens=85 * 0.55, fstop=2.0).shoot([((0.2, -0.9, 1.0), (0.0, 0.2, 0.9)), ((0.1, -0.7, 1.0), (0.0, 0.2, 0.88))], n, sway=0.004)
def _town(shot, n, rnd):
    flat_world((0.03, 0.045, 0.09), 0.15); box((0, 0, -0.1), (400, 400, 0.2), pbr((0.03, 0.05, 0.04), 0.95, scale=20, tint=0.4, bump=0.3), bevel=0.0)
    house_w = [pbr((0.5, 0.42, 0.33), 0.9, scale=12, tint=0.2, bump=0.1), brick(), pbr((0.6, 0.58, 0.52), 0.9, scale=12, tint=0.2)]; roof = pbr((0.1, 0.1, 0.12), 0.8, scale=20, tint=0.3)
    for gx in range(8):
        for gy in range(5):
            x, y = -35 + gx * 10, 10 + gy * 12
            if abs(x) < 4 and gy == 0: continue
            box((x, y, 2.0), (6, 5, 4), rnd.choice(house_w), bevel=0.03); gable(x, y, 6, 5, 4, 2, roof, 0.4); plane((x, y - 2.52, 2.0), (0.8, 0.9), glow((1.0, 0.68, 0.32), 4.0), rot=(math.pi / 2, 0, 0))
    box((12, 18, 6), (6, 6, 12), pbr((0.55, 0.52, 0.47), 0.8, scale=10), bevel=0.03); cone((12, 18, 15), 3.0, 0.0, 6, roof, v=4); cone((12, 18, 18.5), 0.3, 0, 3, metal((0.5, 0.5, 0.5)), v=4)   # steeple
    box((0, 40, 0.01), (6, 8, 0.02), pbr((0.02, 0.04, 0.08), 0.02, 0.0, scale=30, tint=0.1), bevel=0.0)                                       # river glint
    for x in range(-30, 40, 6): cyl((x, 4, 3), 0.05, 6, metal((0.05, 0.05, 0.05), 0.5), v=8); sph((x, 4, 6.1), 0.2, glow((1.0, 0.78, 0.45), 8))
    lan = glow((1.0, 0.75, 0.36), 18); count = 100 if shot == "12c" else 1; ls = []
    for i in range(count):
        x, y = (0.0, 15.0) if shot == "12b" else (rnd.uniform(-35, 35), rnd.uniform(5, 60)); l = sph((x, y, 4.5 if shot == "12b" else 4), 0.22, lan, s=(1, 1, 1.3)); ls.append(l)
        t0 = 10 if shot == "12b" and i == 0 else 1 + i * 1.2 * 0.05 * 24 / 24
        keyframe(l, 1, location=(x, y, 4.5 if shot == "12b" else 4)); keyframe(l, int(t0) + 1, location=(x, y, 4.5 if shot == "12b" else 4)); keyframe(l, n + 1, location=(x + rnd.uniform(-2, 2), y, (4.5 + 9) if shot == "12b" else rnd.uniform(25, 60)))
    point((0, 15, 6), 3000, (1.0, 0.72, 0.36), 0.5); area((-30, -40, 60), (0, 20, 0), 900, (0.6, 0.7, 1.0), 6.0); haze((0, 25, 15), (120, 90, 30), 0.003, (0.6, 0.65, 0.9))
    k = {"12b": [((0, -6.0, 5.5), (0, 15, 6.5)), ((0, -3.5, 6.0), (0, 15, 8.0))], "12c": [((0, -30, 2), (0, 10, 12)), ((0, -30, 38), (0, 10, 30))]}[shot]
    Cam(lens={"12b": 50, "12c": 28}[shot] * (0.55 if shot == "12b" else 0.8), fstop=2.5).shoot(k, n, sway=0.01 if shot == "12b" else 0.0)
def _kitchen(n, rnd):
    flat_world((0.03, 0.04, 0.07), 0.05); lin = pbr((0.75, 0.72, 0.62), 0.35, scale=30, tint=0.12, bump=0.05); wall = pbr((0.82, 0.78, 0.68), 0.9, scale=8, tint=0.1, bump=0.04); wd = wood((0.3, 0.17, 0.08), 4)
    box((0, 0, -0.05), (4, 3.2, 0.1), lin, bevel=0.0); box((0, 1.65, 1.3), (4.2, 0.1, 2.6), wall, bevel=0.0); box((-2.05, 0, 1.3), (0.1, 3.2, 2.6), wall, bevel=0.0); box((2.05, 0, 1.3), (0.1, 3.2, 2.6), wall, bevel=0.0)
    box((0, 0, 0.74), (1.4, 0.9, 0.05), wd, bevel=0.01)
    for x in (-0.6, 0.6):
        for y in (-0.35, 0.35): box((x, y, 0.37), (0.06, 0.06, 0.74), wd, bevel=0.006)
    for dx, dy, r in ((-0.45, -0.7, 0), (0.45, -0.7, 0), (-0.45, 0.7, math.pi), (0.45, 0.7, math.pi)):
        box((dx, dy, 0.44), (0.42, 0.42, 0.04), wd, rot=(0, 0, r), bevel=0.008); box((dx, dy + (0.2 if dy > 0 else -0.2), 0.75), (0.42, 0.03, 0.55), wd, bevel=0.008)
        for ax in (-0.18, 0.18):
            for ay in (-0.18, 0.18): box((dx + ax, dy + ay, 0.21), (0.035, 0.035, 0.42), wd, bevel=0.005)
    cyl((0, 0, 1.9), 0.01, 1.4, metal((0.1, 0.1, 0.1), 0.5)); lamp = cone((0, 0, 1.4), 0.3, 0.06, 0.2, metal((0.55, 0.5, 0.4), 0.35), v=48); pl = point((0, 0, 1.3), 260, (1.0, 0.7, 0.35), 0.08)
    sc = bpy.context.scene; [keyframe(lamp, f, rotation_euler=(math.radians(a), 0, math.radians(a * 0.5))) for f, a in ((1, 2), (10, -1.5), (18, 0.8), (n, 0))]
    for i in range(3): box((0.1 - 0.3 * i, 0.1, 0.77), (0.22, 0.3, 0.01 + 0.003 * i), pbr((0.7, 0.55, 0.3), 0.8, scale=30), rot=(0, 0, 0.1 * i), bevel=0.002)   # folders
    for x in (0.4, -0.5): cyl((x, -0.2, 0.8), 0.04, 0.08, pbr((0.85, 0.85, 0.8), 0.4, scale=20), v=24)   # mugs
    cyl((1.5, 1.45, 1.3), 0.01, 0.01, wd)
    for x in (0.2, 0.8): box((x, 1.58, 1.5), (0.3, 0.02, 0.35), glow((0.45, 0.6, 1.0), 0.6), bevel=0.0)   # cool window
    area((0.6, 1.5, 1.6), (0, 0, 0.8), 25, (0.5, 0.65, 1.0), 1.5); haze((0, 0, 1.2), (4, 3.2, 2), 0.004, (1.0, 0.85, 0.6))
    Cam(lens=40 * 0.55, fstop=2.4).shoot([((0.0, -2.0, 2.6), (0, 0, 0.8)), ((0.0, -0.6, 2.2), (0, 0, 0.78))], n, sway=0.006)
def build(shot="12"):
    n = SHOTS[shot]; rnd = random.Random(12)
    {"12": lambda: _jars(n, rnd), "12b": lambda: _town(shot, n, rnd), "12c": lambda: _town(shot, n, rnd), "12d": lambda: _kitchen(n, rnd)}[shot]()
    return n
FRAMES = 91
