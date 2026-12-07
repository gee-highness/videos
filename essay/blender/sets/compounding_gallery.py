"""compounding_gallery: two rows of 60 coin towers (gold grows ~exponentially, silver slower). Shots 09, 09b, 09c. Illustration, not data."""
import math, random, bpy
from essay_kit import *
SHOTS = {"09": 66, "09b": 24, "09c": 55}
def build(shot="09"):
    n = SHOTS[shot]; rnd = random.Random(9); flat_world((0.02, 0.02, 0.03), 0.05)
    floor = pbr((0.1, 0.11, 0.13), 0.12, scale=12, tint=0.15, bump=0.03); wall = pbr((0.85, 0.82, 0.76), 0.85, scale=10, tint=0.1, bump=0.05)
    box((0, 14, -0.05), (8, 30, 0.1), floor, bevel=0.0); box((0, 14, 6.05), (8, 30, 0.1), wall, bevel=0.0); box((-4.05, 14, 3), (0.1, 30, 6), wall, bevel=0.0); box((4.05, 14, 3), (0.1, 30, 6), wall, bevel=0.0); box((0, 29.05, 3), (8, 0.1, 6), wall, bevel=0.0)
    for y in range(6, 30, 6):
        for x in (-3.9, 3.9): box((x, y, 3), (0.3, 0.3, 6), wall, bevel=0.02)
    gold = metal((0.85, 0.66, 0.23), 0.22); silver = metal((0.78, 0.8, 0.83), 0.25); stagger = 0.4 / 24
    for row, (x, m, top) in enumerate(((-0.8, gold, 4.5), (0.8, silver, 2.4))):
        for i in range(60):
            h = 0.05 + (top - 0.05) * (math.exp(3.0 * i / 59) - 1) / (math.exp(3.0) - 1) if row == 0 else 0.05 + (top - 0.05) * (i / 59) ** 1.6
            t = cyl((x + rnd.uniform(-0.01, 0.01), 1.0 + i * 0.5, 0), 0.22, 1.0, m, rot=(rnd.uniform(-0.01, 0.01), rnd.uniform(-0.01, 0.01), 0), v=32)
            if shot in ("09", "09c"):
                a = int(1 + stagger * 24 * i * 0.4); b = a + 14
                keyframe(t, 1, scale=(1, 1, 0.001), location=(t.location.x, t.location.y, 0.0005)); keyframe(t, a, scale=(1, 1, 0.001), location=(t.location.x, t.location.y, 0.0005))
                keyframe(t, b, scale=(1, 1, h * 1.02), location=(t.location.x, t.location.y, h * 0.51)); keyframe(t, b + 4, scale=(1, 1, h), location=(t.location.x, t.location.y, h / 2))
            else: t.scale = (1, 1, h); t.location.z = h / 2
    for _ in range(40): cyl((rnd.uniform(-1.8, 1.8), rnd.uniform(1, 28), 0.005), 0.02, 0.004, gold if rnd.random() < 0.5 else silver, rot=(rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0), v=16)
    for y in (3, 15, 27): box((0, y, 0.001), (3.8, 0.04, 0.002), pbr((0.9, 0.9, 0.9), 0.6), bevel=0.0)   # floor tape
    area((0, 26, 5.9), (0, 20, 0), 1500, (1.0, 0.92, 0.78), 2.0); area((0, 8, 5.9), (0, 8, 0), 400, (1.0, 0.9, 0.7), 2.0)
    for x, c in ((-0.8, (1.0, 0.7, 0.35)), (0.8, (0.9, 0.9, 1.0))): spot((x, 0.5, 4.0), (x, 10, 0.5), 200, c, 40, 0.5)
    area((0, 28.5, 3), (0, 10, 1.5), 500, (0.7, 0.8, 1.0), 3.0); haze((0, 14, 3), (8, 30, 6), 0.012, (1.0, 0.9, 0.75))
    k = {"09": [((0.0, -1.5, 0.35), (0.0, 12, 1.2)), ((0.0, 1.4, 0.35), (0.0, 14, 1.4))], "09b": [((-3.0, 4.0, 1.0), (0.0, 10, 1.0)), ((3.0, 14, 1.0), (0.0, 20, 1.0))], "09c": [((-0.8, 0.5, 1.2), (-0.8, 15, 1.5)), ((0.8, 5.0, 1.0), (0.8, 18, 1.0))]}
    Cam(lens={"09": 28, "09b": 50, "09c": 65}[shot] * 0.7, fstop=2.5).shoot(k[shot], n, sway=0.01)
    return n
FRAMES = 66
