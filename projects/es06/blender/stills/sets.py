"""es06 scenes, one function per picture (shot ids = engine picture names). Design briefs: projects/es06/production/PLAN.md section 3.
Sets are built from parts.py and reused with different cameras. Rules: real dimensions (essay/blender/dims.py), no faces, no readable text, a generic prison."""
import math, random
import bpy
from mathutils import Vector
from helpers import *
import essay_kit as K
from parts import *


# =====================================================================================================================
# S1 corridor and cell
# =====================================================================================================================
def _corridor(open_door_deg=-95):
    """A cell block corridor 2.4 m wide, 2.7 m high, 32 m long. Cell doors every 4 m, one standing open on the left with daylight inside."""
    K.flat_world((0.03, 0.04, 0.06), 0.3)
    rnd = random.Random(6)
    L, W, H = 32.0, 2.4, 2.7
    OY = 8.0                      # the open cell door is 8 m down the corridor
    wallm = paint((0.5, 0.56, 0.52))
    shell(-W / 2, W / 2, 0, L, H, wallm, polished((0.24, 0.27, 0.32)), paint((0.62, 0.64, 0.64)), left=False)
    # left wall in pieces so one doorway (y = 12) is a real opening
    box((-W / 2 - 0.1, (OY - 0.5) / 2, H / 2), (0.2, OY - 0.5, H), wallm, bevel=0)
    box((-W / 2 - 0.1, (OY + 0.5 + L) / 2, H / 2), (0.2, L - OY - 0.5, H), wallm, bevel=0)
    box((-W / 2 - 0.1, OY, 2.04 + (H - 2.04) / 2 + 0.0), (0.2, 1.0, H - 2.04), wallm, bevel=0)
    # the cell behind the open door: 2.4 x 3.4 m, window on the far wall
    cx = -W / 2 - 1.6
    box((cx, OY, 2.72), (3.2, 3.4, 0.2), paint((0.6, 0.62, 0.62)), bevel=0)
    box((cx, OY, -0.1), (3.2, 3.4, 0.2), concrete((0.3, 0.3, 0.32)), bevel=0)
    box((cx, OY - 1.7, 1.3), (3.2, 0.2, 2.6), wallm, bevel=0); box((cx, OY + 1.7, 1.3), (3.2, 0.2, 2.6), wallm, bevel=0)
    box((cx - 1.7, OY, 1.3), (0.2, 3.4, 2.6), wallm, bevel=0)
    box((cx - 1.58, OY, 1.65), (0.04, 0.9, 0.7), emit((1.0, 0.95, 0.85), 40), bevel=0)
    box((cx - 0.55, OY + 0.9, 0.5), (1.9, 0.8, 0.12), fabric((0.25, 0.3, 0.38)), bevel=0.03)                   # bunk mattress
    box((cx - 0.55, OY + 0.9, 0.22), (1.9, 0.8, 0.28), steel(), bevel=0.01)
    box((cx - 1.1, OY - 1.0, 0.45), (0.5, 0.4, 0.9), steel(0.5), bevel=0.01)                                    # small table
    # lower wall band in darker paint, concrete skirting, block lines on both walls
    for sx in (-1, 1):
        box((sx * (W / 2 - 0.005), L / 2, 0.55), (0.01, L, 1.1), paint((0.2, 0.3, 0.33)), bevel=0)
        box((sx * (W / 2 - 0.02), L / 2, 0.06), (0.04, L, 0.12), dark_steel(), bevel=0.004)
        for z in (1.1, 1.9):
            box((sx * (W / 2 - 0.004), L / 2, z), (0.008, L, 0.012), concrete((0.2, 0.2, 0.2)), bevel=0)
    box((0, L / 2, 0.003), (0.1, L, 0.004), mat((0.8, 0.62, 0.1), 0.5, bump=0), bevel=0)                       # yellow guide line
    # cell doors on both sides every 4 m; the one at y=12 on the left is open
    for i, y in enumerate((4, 8, 12, 16, 20, 24, 28)):
        for sx in (-1, 1):
            if sx == -1 and y == OY:
                lf = steel_door((-W / 2, y, 0), yaw=R90, open_deg=open_door_deg, hinge="right", name="cell_open", slit=True, hatch=True)
                continue
            steel_door((sx * W / 2, y, 0), yaw=sx * R90 * -1 if False else (R90 if sx == -1 else -R90), open_deg=0, hinge="left", slit=True, hatch=True, name="cd%d%d" % (i, sx))
            box((sx * (W / 2 - 0.03), y - 0.6, 1.7), (0.02, 0.1, 0.07), plastic((0.9, 0.9, 0.85)), bevel=0.003)      # blank number plates
    # the room behind the open door: daylight window, bunk edge, a soft glow spilling onto the floor
    K.area((cx - 1.4, OY, 1.5), (0, OY, 0.3), 4500, DAY, 1.6)
    K.point((-W / 2 - 0.5, OY, 1.2), 150, DAY, 0.4)
    # ceiling: light strips every 3 m, cable tray, vents, dome cameras
    for y in [2 + 3 * k for k in range(10)]:
        strip_light(0, y, H - 0.03, 1.4, 150 if y < 20 else 100, COOL, along="y")
    box((0.7, L / 2, H - 0.12), (0.3, L, 0.04), steel(), bevel=0.004)
    for y in (6, 14, 22):
        box((-0.6, y, H - 0.015), (0.4, 0.4, 0.03), dark_steel(), bevel=0.004)
        for k in range(6): box((-0.6, y - 0.15 + k * 0.06, H - 0.032), (0.38, 0.01, 0.004), steel(), bevel=0)
    for y in (3, 15, 26):
        sph((0.0, y, H - 0.02), 0.09, mat((0.02, 0.02, 0.025), 0.1, coat=1), (1, 1, 0.8))
        box((0, y, H - 0.02), (0.22, 0.22, 0.03), steel(), bevel=0.005)
    # furniture and fittings at the corridor sides
    box((1.12, 5.5, 0.45), (0.2, 1.4, 0.04), steel(), bevel=0.006)
    for k in (-0.6, 0.6): box((1.12, 5.5 + k, 0.22), (0.2, 0.04, 0.44), steel(), bevel=0.004)                    # bench
    cyl((1.08, 9.2, 0.36), 0.05, 0.72, mat((0.55, 0.04, 0.03), 0.4, coat=0.5), v=16)                           # extinguisher
    box((1.17, 9.2, 0.62), (0.02, 0.22, 0.26), plastic((0.85, 0.1, 0.05)), bevel=0.003)
    cone((-0.85, 5.6, 0.22), 0.16, 0.2, 0.44, plastic((0.15, 0.3, 0.6)), v=20)                                   # mop bucket
    cyl((-0.85, 5.6, 0.75), 0.012, 1.1, mat((0.5, 0.35, 0.2), 0.6), rot=(0.15, 0, 0), v=8)
    box((-1.17, 18.7, 1.2), (0.03, 0.4, 0.5), steel(), bevel=0.004)                                              # key cabinet
    box((-1.15, 18.7, 1.2), (0.02, 0.38, 0.48), emit((0.1, 0.5, 0.2), 0.4), bevel=0)
    box((1.18, 13.5, 2.1), (0.02, 0.45, 0.18), emit((0.1, 0.8, 0.35), 2.2), bevel=0.002)                          # blank green exit sign
    box((-1.18, 21.0, 1.5), (0.02, 0.5, 0.35), mat((0.8, 0.8, 0.75), 0.7), bevel=0.003)                          # blank notice board
    for k in range(4): box((-1.165, 21.0, 1.62 - k * 0.07), (0.01, 0.38 - k * 0.04, 0.02), mat((0.15, 0.15, 0.2), 0.8), bevel=0)
    for k in range(10):                                                                                         # scuffs on the floor
        box((rnd.uniform(-1, 1), rnd.uniform(2, 28), 0.001), (rnd.uniform(0.2, 0.5), rnd.uniform(0.02, 0.05), 0.002), mat((0.12, 0.12, 0.14), 0.9, bump=0), rot=(0, 0, rnd.uniform(-0.3, 0.3)), bevel=0)
    # the far end: double door with a small warm window
    steel_door((0, L, 0), 0, 1.8, 2.04, 0, "left", slit=False, name="end_door")
    box((0, L - 0.07, 1.6), (0.4, 0.01, 0.3), emit((1.0, 0.8, 0.5), 3), bevel=0)
    K.haze((0, L / 2, H / 2), (W + 0.4, L, H), 0.004, (0.8, 0.88, 1.0), 0.3)


def corridor():
    _corridor()
    exposure(-0.4)
    cam((0.45, 0.4, 1.5), (-0.7, 8.0, 1.1), lens=24, fstop=3.2, focus=(-1.3, 8.0, 1.0))


def cell_door():
    K.flat_world((0.02, 0.03, 0.05), 0.2)
    wall = paint((0.34, 0.4, 0.38))
    shell(-2, 2, 0, 3, 2.7, wall, polished((0.14, 0.16, 0.2)), paint((0.4, 0.42, 0.42)))
    box((0, 2.995, 0.55), (4, 0.012, 1.1), paint((0.1, 0.17, 0.19)), bevel=0)
    steel_door((0, 3, 0), 0, 0.91, 2.04, 0, "left", name="cell", hatch=True, slit=True)
    box((0.66, 2.93, 1.55), (0.14, 0.02, 0.08), plastic((0.75, 0.74, 0.66)), bevel=0.003)                    # blank number plate
    box((-0.72, 2.97, 1.25), (0.1, 0.04, 0.14), plastic((0.06, 0.06, 0.07)), bevel=0.006)                       # intercom
    sph((-0.72, 2.945, 1.29), 0.012, emit((0.9, 0.1, 0.05), 4))
    tube([(-0.72, 2.985, 1.32), (-0.72, 2.985, 2.5), (1.6, 2.985, 2.5)], 0.012, dark_steel(), False)               # conduit
    strip_light(-0.9, 1.7, 2.66, 0.9, 45, COOL, along="y")
    K.spot((-0.3, 1.2, 2.65), (0.15, 3.0, 1.2), 120, (0.95, 0.97, 1.0), 62, 0.7)
    K.area((1.7, 1.8, 1.3), (0.2, 3, 1.2), 14, WARM, 0.5)
    K.point((0, 2.82, 1.55), 4, (1.0, 0.6, 0.28), 0.05)
    box((0, 2.9, 0.003), (1.4, 0.04, 0.004), mat((0.1, 0.1, 0.1), 0.8, bump=0), bevel=0)
    K.haze((0, 1.5, 1.35), (4, 3, 2.7), 0.012, (0.85, 0.9, 1.0), 0.4)
    exposure(-0.1)
    cam((0.55, 0.25, 1.45), (0.0, 3, 1.3), lens=42, fstop=2.2, focus=(0.0, 2.95, 1.5))


# =====================================================================================================================
# the visiting room (S2) and clothes
# =====================================================================================================================
def _visiting_room(evening=False, chairs="normal"):
    """3.5 x 4.5 m, 2.6 m high. Window with a blind on the right wall, door on the left, a table with four chairs."""
    sky((0.06, 0.09, 0.18), (0.4, 0.3, 0.24), strength=0.18)
    x0, x1, y0, y1, H = -1.75, 1.75, 0, 4.5, 2.6
    wall = paint((0.36, 0.4, 0.34))
    shell(x0, x1, y0, y1, H, wall, mat((0.11, 0.12, 0.14), 0.28, scale=2, var=0.14, bump=0.03, coat=0.4), paint((0.42, 0.43, 0.4)), right=False)
    box((x1 + 0.1, 2.25, 1.3), (0.2, 4.5, 2.6), wall, bevel=0)
    dado = paint((0.11, 0.17, 0.16))
    box((0, y1 - 0.006, 0.5), (3.5, 0.012, 1.0), dado, bevel=0)
    for sx in (x0 + 0.006, x1 - 0.006): box((sx, 2.25, 0.5), (0.012, 4.5, 1.0), dado, bevel=0)
    box((0, y1 - 0.018, 1.02), (3.5, 0.025, 0.045), pale_wood(), bevel=0.008)
    box((x1 - 0.02, 2.9, 1.55), (0.04, 1.3, 1.1), emit((1.0, 0.8, 0.55), 2.6), bevel=0)
    for k in range(8): box((x1 - 0.05, 2.9, 1.06 + k * 0.14), (0.05, 1.34, 0.05), plastic((0.45, 0.44, 0.4), 0.5), rot=(0, 0.6, 0), bevel=0.003)
    box((x1 - 0.045, 2.9, 2.14), (0.07, 1.4, 0.06), steel(), bevel=0.004)
    K.area((x1 - 0.15, 2.9, 1.75), (-0.3, 2.1, 0.4), 75, (1.0, 0.76, 0.5), 0.7)                                     # the hard low key
    K.area((-0.6, 0.6, 2.4), (0, 2.4, 0.6), 9, COOL, 1.6)
    K.spot((0.1, 2.0, 2.55), (0.0, 2.3, 0.75), 55, (1.0, 0.9, 0.75), 70, 0.8)
    box((0, 2.2, H - 0.025), (1.2, 0.3, 0.04), emit((0.9, 0.93, 1.0), 1.1), bevel=0.004)
    steel_door((x0, 1.1, 0), yaw=R90, w=0.91, h=2.04, open_deg=0, hinge="left", name="visit_door", slit=False)
    box((x0 + 0.075, 1.1, 1.55), (0.02, 0.18, 0.5), glass((0.8, 0.9, 0.95), 0.18), bevel=0)
    table((0.0, 2.3, 0), (1.2, 0.8))
    if chairs == "normal":
        chair((-0.22, 1.72, 0), math.pi, name="c1"); chair((0.22, 2.9, 0), 0.0, name="c2")
        chair((-0.68, 2.45, 0), R90, name="c3"); chair((0.7, 2.05, 0), -R90 + 0.25, name="c4")
        for p in ((-0.3, 2.2), (0.25, 2.45), (0.4, 2.1)): paper_cup((p[0], p[1], 0.75))
        box((0.0, 2.3, 0.753), (0.3, 0.21, 0.003), plastic((0.7, 0.69, 0.62), 0.7), rot=(0, 0, 0.15), bevel=0)
        for k in range(7): box((-0.01, 2.24 + k * 0.022, 0.756), (0.2 - 0.02 * (k % 3), 0.004, 0.001), mat((0.08, 0.08, 0.1), 0.7, bump=0), rot=(0, 0, 0.15), bevel=0)
    wall_clock_prop((-0.8, y1 - 0.03, 2.0), 0.16, 1, 30, name="vclock")
    sph((x0 + 0.3, 4.2, H - 0.05), 0.1, mat((0.02, 0.02, 0.025), 0.1, coat=1), (1, 1, 0.8)); box((x0 + 0.3, 4.2, H - 0.02), (0.22, 0.22, 0.03), steel(), bevel=0.005)
    box((0.75, y1 - 0.03, 1.55), (0.52, 0.015, 0.4), mat((0.6, 0.57, 0.48), 0.8, bump=0.1), bevel=0)                 # a child's drawing: sun, house, tree
    ink = lambda c: mat(c, 0.7, bump=0)
    cyl((0.6, y1 - 0.042, 1.67), 0.045, 0.003, ink((0.85, 0.55, 0.04)), rot=(R90, 0, 0), v=24)
    box((0.8, y1 - 0.042, 1.48), (0.15, 0.003, 0.11), ink((0.55, 0.1, 0.07)), bevel=0)
    prism([(0.71, 1.535), (0.8, 1.62), (0.89, 1.535)], 0.003, ink((0.08, 0.15, 0.4)), (0, y1 - 0.043, 0))
    box((0.58, y1 - 0.042, 1.45), (0.015, 0.003, 0.09), ink((0.2, 0.1, 0.04)), bevel=0)
    cyl((0.58, y1 - 0.044, 1.52), 0.05, 0.003, ink((0.07, 0.25, 0.08)), rot=(R90, 0, 0), v=24)
    box((-0.2, y1 - 0.02, 1.52), (0.7, 0.02, 0.5), mat((0.4, 0.25, 0.13), 0.85, scale=40, var=0.4, bump=0.8), bevel=0.006)
    for sx in (-0.37, 0.37): box((-0.2 + sx, y1 - 0.025, 1.52), (0.035, 0.035, 0.54), pale_wood(), bevel=0.006)
    for sz in (-0.27, 0.27): box((-0.2, y1 - 0.025, 1.52 + sz), (0.77, 0.035, 0.035), pale_wood(), bevel=0.006)
    for k, (px, pz) in enumerate(((-0.4, 1.6), (-0.18, 1.45), (0.03, 1.62))):
        box((px, y1 - 0.036, pz), (0.15, 0.004, 0.2), mat((0.65, 0.63, 0.56), 0.8, bump=0.1), rot=(0, 0.06 * (k - 1), 0), bevel=0)
        sph((px, y1 - 0.042, pz + 0.08), 0.01, mat((0.6, 0.05, 0.04), 0.3, coat=1))
    cyl((-1.45, 4.1, 0.2), 0.14, 0.4, plastic((0.1, 0.11, 0.13)), v=20)
    cyl((1.35, 4.2, 0.98), 0.1, 0.3, glass((0.6, 0.8, 0.95), 0.3), v=20); box((1.35, 4.2, 0.42), (0.34, 0.34, 0.84), plastic((0.45, 0.46, 0.45), 0.4), bevel=0.04)
    box((-1.3, 3.8, 0.2), (0.6, 0.4, 0.4), plastic((0.08, 0.22, 0.36), 0.5), bevel=0.05)
    for k, c in enumerate(((0.6, 0.12, 0.08), (0.7, 0.5, 0.08))): sph((-1.3 + k * 0.12, 3.7, 0.46), 0.05, plastic(c, 0.4))
    K.haze((0, 2.2, 1.3), (3.6, 4.6, 2.6), 0.01, (1.0, 0.88, 0.75), 0.6)
    exposure(-0.1)


def visiting_room():
    _visiting_room()
    cam((-0.55, -0.1, 1.65), (0.1, 3.0, 0.85), lens=26, fstop=3.0, focus=(0.0, 2.3, 0.75))


def four_chairs():
    _visiting_room()
    cam((0.1, -0.25, 2.1), (0.0, 2.3, 0.55), lens=29, fstop=3.2, focus=(0.0, 2.2, 0.7))


def closed_door():
    _visiting_room()
    K.spot((0.3, 0.2, 2.5), (-1.75, 1.15, 1.1), 90, (0.95, 0.95, 1.0), 45, 0.7)
    cam((0.9, 1.9, 1.35), (-1.75, 1.1, 1.2), lens=38, fstop=2.2, focus=(-1.68, 1.1, 1.3))


def folded_piles():
    """Two piles of folded clothes on the visiting-room table: a grey sweatshirt and a coral top."""
    _visiting_room(chairs="none")
    folded((-0.2, 2.22, 0.75), (0.27, 0.28, 0.31), (0.34, 0.3), 4, 0.1, 3)
    folded((0.22, 2.34, 0.75), CORAL, (0.33, 0.29), 4, -0.14, 5)
    cam((0.02, 1.15, 1.5), (0.01, 2.28, 0.8), lens=33, fstop=2.2, focus=(0.0, 2.22, 0.87))


def chair_with_sweatshirt():
    _visiting_room(chairs="none")
    chair((0.0, 1.7, 0), math.pi, name="solo")
    drape_on_chair((0.0, 1.7, 0), GREY_HOOD, math.pi)
    K.area((-1.0, 0.5, 1.7), (0, 1.5, 0.75), 12, COOL, 0.6)
    cam((0.55, 0.15, 1.3), (0.0, 1.6, 0.68), lens=37, fstop=2.2, focus=(0.0, 1.42, 0.75))


def hooded_jacket_on_chair():
    """Shot 01b: a pale hooded jacket folded over the back of a chair."""
    _visiting_room(chairs="none")
    chair((0.1, 1.7, 0), 2.9, name="solo")
    drape_on_chair((0.1, 1.7, 0), PALE_HOOD, 2.9)
    exposure(0.0)
    cam((0.7, 0.2, 1.32), (0.1, 1.6, 0.68), lens=37, fstop=2.2, focus=(0.15, 1.42, 0.76))


# =====================================================================================================================
# S3 security lobby and exit
# =====================================================================================================================
def _lobby(door_open=1.0, evening=False):
    """A visitors' lobby 6 x 7 m, 3 m high: staff desk and monitors on the left, lockers on the right, a sliding glass exit.
    Leaves are groups slideL / slideR: door_open 0 = shut, 1 = fully open (0.8 m each way)."""
    sky((0.14, 0.24, 0.45), (0.75, 0.55, 0.4), strength=0.9)
    x0, x1, y0, y1, H = -3.0, 3.0, 0, 7.0, 3.0
    stone = mat((0.065, 0.075, 0.1), 0.2, scale=1.6, var=0.18, bump=0.03, coat=0.45)
    wall = paint((0.24, 0.31, 0.36))
    shell(x0, x1, y0, y1, H, wall, stone, paint((0.36, 0.38, 0.4)), back=False)
    for k in range(-5, 6): box((k * 0.6, 3.5, 0.0015), (0.006, 7.0, 0.001), mat((0.02, 0.02, 0.03), 0.6, bump=0), bevel=0)   # tile joints
    for k in range(1, 12): box((0, k * 0.6, 0.0015), (6.0, 0.006, 0.001), mat((0.02, 0.02, 0.03), 0.6, bump=0), bevel=0)
    ox, ow = 1.0, 1.8
    box(((x0 + ox - ow / 2) / 2, y1 + 0.15, H / 2), (ox - ow / 2 - x0, 0.3, H), wall, bevel=0)
    box(((x1 + ox + ow / 2) / 2, y1 + 0.15, H / 2), (x1 - ox - ow / 2, 0.3, H), wall, bevel=0)
    box((ox, y1 + 0.15, 2.2 + (H - 2.2) / 2), (ow, 0.3, H - 2.2), wall, bevel=0)
    fr = dark_steel()
    for sx in (-1, 1): box((ox + sx * (ow / 2 + 0.04), y1 - 0.02, 1.12), (0.09, 0.24, 2.24), fr, bevel=0.008)
    box((ox, y1 - 0.02, 2.26), (ow + 0.17, 0.24, 0.1), fr, bevel=0.008)
    for nm, sgn in (("slideL", -1), ("slideR", 1)):
        g = group(nm, (ox + sgn * ow / 4, y1 - 0.04, 0))
        cx = ox + sgn * ow / 4
        parts = [box((cx, y1 - 0.04, 1.08), (ow / 2 - 0.02, 0.02, 2.14), glass((0.7, 0.85, 0.95), 0.1), bevel=0),
                 box((cx, y1 - 0.04, 2.12), (ow / 2 - 0.02, 0.06, 0.09), fr, bevel=0.006),
                 box((cx, y1 - 0.04, 0.06), (ow / 2 - 0.02, 0.06, 0.12), fr, bevel=0.006),
                 box((cx - ow / 4 + 0.035, y1 - 0.04, 1.08), (0.06, 0.06, 2.14), fr, bevel=0.006),
                 box((cx + ow / 4 - 0.035, y1 - 0.04, 1.08), (0.06, 0.06, 2.14), fr, bevel=0.006),
                 box((cx - sgn * (ow / 4 - 0.12), y1 - 0.085, 1.05), (0.025, 0.03, 0.4), steel(0.25), bevel=0.008)]
        adopt(g, *parts); g.location.x += sgn * 0.8 * door_open
    _outside(ox, y1)
    K.area((ox, y1 + 1.6, 2.0), (ox, y1 - 3, 0.2), 260, (1.0, 0.82, 0.58), 1.6)
    for yy in (1.5, 3.5, 5.5):
        strip_light(-1.0, yy, H - 0.03, 1.6, 22, COOL, along="x")
    K.spot((-1.4, 3.6, 2.9), (-2.35, 4.0, 1.0), 90, (1.0, 0.75, 0.45), 70, 0.8)
    box((-2.35, 4.0, 0.52), (0.8, 3.2, 1.04), wood((0.1, 0.05, 0.025), "z", 0.35), bevel=0.02)
    box((-2.3, 4.0, 1.06), (0.95, 3.3, 0.05), mat((0.5, 0.5, 0.47), 0.3, scale=3, var=0.1, coat=0.3), bevel=0.01)
    box((-1.94, 4.0, 0.12), (0.03, 3.2, 0.05), emit((1.0, 0.7, 0.35), 2.0), bevel=0.003)
    for i, c in enumerate(((0.08, 0.3, 0.4), (0.07, 0.32, 0.2), (0.08, 0.3, 0.4), (0.4, 0.28, 0.1))):
        monitor((-2.45, 2.9 + i * 0.7, 1.09), 0.36, 0.22, c, 1.4, yaw=R90 - 0.35 * (1 - i / 3), bars=3, seed=i)
        box((-2.08, 2.9 + i * 0.7, 1.095), (0.12, 0.36, 0.016), plastic((0.025, 0.025, 0.03)), bevel=0.004)
    box((-2.15, 5.45, 1.11), (0.16, 0.16, 0.06), plastic((0.05, 0.05, 0.06)), bevel=0.01)
    box((-2.1, 2.55, 1.1), (0.28, 0.22, 0.025), plastic((0.4, 0.1, 0.07)), bevel=0.006)
    cyl((-2.0, 5.7, 1.15), 0.04, 0.12, plastic((0.08, 0.08, 0.09)), v=14)
    for i in range(8):
        box((2.9, 1.2 + i * 0.5, 1.0), (0.4, 0.46, 1.8), mat((0.09, 0.17, 0.27), 0.38, scale=8, var=0.1, bump=0.04, coat=0.25), bevel=0.012)
        box((2.69, 1.2 + i * 0.5, 1.1), (0.012, 0.1, 0.03), steel(0.3), bevel=0.003)
        for k in range(4): box((2.695, 1.2 + i * 0.5, 1.7 + k * 0.035), (0.006, 0.22, 0.01), dark_steel(), bevel=0)
    box((1.9, 3.2, 0.44), (0.4, 1.2, 0.05), pale_wood(), bevel=0.012)
    for sy in (-0.5, 0.5): box((1.9, 3.2 + sy, 0.21), (0.36, 0.05, 0.42), dark_steel(), bevel=0.004)
    box((ox, y1 - 1.1, 0.008), (2.0, 1.2, 0.012), fabric((0.035, 0.035, 0.045)), bevel=0.002)
    lathe([(0.001, 0), (0.15, 0), (0.2, 0.46), (0.17, 0.46), (0.001, 0.44)], mat((0.22, 0.11, 0.06), 0.6), (-0.35, 6.55, 0))
    rnd = random.Random(5)
    for k in range(22):
        a, h = rnd.uniform(0, math.tau), rnd.uniform(0.6, 1.15)
        tip = (-0.35 + 0.28 * math.cos(a), 6.55 + 0.2 * math.sin(a), h)
        tube([(-0.35, 6.55, 0.42), (-0.35 + 0.1 * math.cos(a), 6.55 + 0.08 * math.sin(a), h * 0.82), tip], 0.006, mat((0.03, 0.1, 0.035), 0.6))
        sph(tip, 0.06, mat((0.035, 0.14, 0.045), 0.5, coat=0.3), (0.55, 1.0, 0.18))
    box((ox, y1 - 0.14, 2.5), (0.46, 0.04, 0.16), emit((0.05, 0.6, 0.25), 2.0), bevel=0.006)
    box((ox - 0.08, y1 - 0.165, 2.5), (0.16, 0.006, 0.03), emit((0.9, 1.0, 0.92), 2.5), bevel=0)
    prism([(ox + 0.0, 2.46), (ox + 0.11, 2.5), (ox + 0.0, 2.54)], 0.006, emit((0.9, 1.0, 0.92), 2.5), (0, y1 - 0.165, 0))
    sph((-0.5, 3.0, H - 0.02), 0.09, mat((0.02, 0.02, 0.025), 0.1, coat=1), (1, 1, 0.8)); box((-0.5, 3.0, H - 0.02), (0.22, 0.22, 0.03), steel(), bevel=0.005)
    K.haze((0, 3.5, 1.5), (6.4, 7.4, 3.0), 0.014, (1.0, 0.86, 0.68), 0.65)
    exposure(-0.1)


def security_desk():
    _lobby(door_open=0.0)
    cam((0.75, 0.9, 1.65), (-1.75, 4.2, 1.15), lens=27, fstop=2.8, focus=(-2.2, 3.8, 1.2))


def clock_1330():
    """Shot 06a: a wall clock at half past one, the second hand sweeping."""
    sky((0.05, 0.07, 0.12), (0.2, 0.2, 0.24), strength=0.3)
    box((0, 1.0, 1.5), (4, 0.2, 3), paint((0.15, 0.24, 0.28)), bevel=0)
    box((0, 0.896, 0.85), (4, 0.01, 0.9), paint((0.07, 0.12, 0.14)), bevel=0)
    box((0, 0.885, 1.31), (4, 0.025, 0.035), steel(0.35), bevel=0.006)
    tube([(0.62, 0.885, 3.0), (0.62, 0.885, 1.35)], 0.014, dark_steel(), False)
    box((0.62, 0.87, 1.42), (0.11, 0.05, 0.15), plastic((0.45, 0.45, 0.42)), bevel=0.008)
    wall_clock_prop((0.0, 0.88, 1.6), 0.24, 1, 30, second=0.0, name="clk")
    torus((0.0, 0.862, 1.6), 0.245, 0.016, steel(0.22), rot=(R90, 0, 0))
    K.spot((-1.0, -0.4, 2.7), (0.05, 0.9, 1.55), 75, (1.0, 0.82, 0.6), 48, 0.75)
    K.area((1.6, -0.8, 1.0), (0, 0.9, 1.5), 7, COOL, 0.8)
    K.haze((0, 0.3, 1.6), (3, 1.4, 2.2), 0.02, (1.0, 0.88, 0.7), 0.5)
    exposure(-0.1)
    cam((0.0, -0.9, 1.6), (0.0, 0.9, 1.6), lens=66, fstop=2.0, focus=(0.0, 0.86, 1.6))


def jackets_on_hooks(evening=False):
    sky((0.04, 0.06, 0.13), (0.3, 0.22, 0.18) if not evening else (0.8, 0.4, 0.18), strength=0.35)
    wall = paint((0.1, 0.18, 0.23)) if not evening else paint((0.12, 0.11, 0.15))
    box((0, 1.0, 1.4), (6, 0.2, 2.8), wall, bevel=0)
    for k in range(-14, 15): box((k * 0.2, 0.895, 1.4), (0.006, 0.006, 2.8), mat((0.015, 0.025, 0.035), 0.8, bump=0), bevel=0)   # panelled wall
    box((0, 0.5, -0.1), (8, 5, 0.2), polished((0.1, 0.11, 0.14)), bevel=0)
    box((0.0, 0.875, 1.75), (1.9, 0.035, 0.11), pale_wood(), bevel=0.012)
    for hx in (-0.7, -0.35, 0.0, 0.35, 0.7):
        tube([(hx, 0.855, 1.76), (hx, 0.79, 1.74), (hx, 0.765, 1.7), (hx, 0.775, 1.665)], 0.007, steel(0.22))
        sph((hx, 0.775, 1.665), 0.012, steel(0.22))
    hoodie((-0.36, 0.77, 1.71), PALE_HOOD, 0.05, name="jacketA")
    hoodie((0.36, 0.77, 1.71), PALE_HOOD, -0.05, name="jacketB")
    for k in range(3): box((0, 0.42 + k * 0.13, 0.44), (1.6, 0.11, 0.04), pale_wood(), bevel=0.012)
    for hx in (-0.7, 0.7): box((hx, 0.55, 0.21), (0.05, 0.38, 0.42), dark_steel(), bevel=0.006)
    for hx, c in ((-0.38, (0.05, 0.05, 0.07)), (0.38, (0.05, 0.05, 0.07))):
        for s in (-0.07, 0.07):
            sph((hx + s, 0.55, 0.055), 0.07, mat(c, 0.6, scale=30, bump=0.2), (0.8, 1.7, 0.75))
            box((hx + s, 0.55, 0.012), (0.12, 0.25, 0.022), plastic((0.5, 0.48, 0.42), 0.6), bevel=0.01)
    if evening:
        K.spot((2.2, -0.9, 2.1), (-0.1, 0.85, 1.2), 230, (1.0, 0.55, 0.22), 55, 0.55)
        K.area((-1.8, -1.0, 1.8), (0, 0.8, 1.2), 9, (0.45, 0.6, 1.0), 1.2)
        box((1.5, 0.87, 1.1), (0.7, 0.03, 2.2), emit((1.0, 0.55, 0.24), 1.6), bevel=0)
        for k in (1.15, 1.85): box((k, 0.84, 1.1), (0.07, 0.06, 2.2), dark_steel(), bevel=0.006)
    else:
        K.spot((-1.3, -1.0, 2.7), (0.1, 0.8, 1.25), 170, (0.9, 0.94, 1.0), 58, 0.7)
        K.area((1.8, -0.8, 1.1), (0, 0.8, 1.2), 12, WARM, 0.5)
    K.haze((0, 0.0, 1.4), (6, 3, 2.8), 0.012, (0.9, 0.9, 1.0) if not evening else (1.0, 0.75, 0.5), 0.5)
    exposure(-0.05)


def two_jackets():
    jackets_on_hooks(False)
    cam((0.0, -1.75, 1.38), (0.0, 0.8, 1.2), lens=34, fstop=2.4, focus=(0.0, 0.7, 1.25))


def jackets_evening():
    jackets_on_hooks(True)
    cam((-0.1, -1.95, 1.3), (0.02, 0.8, 1.17), lens=34, fstop=2.4, focus=(0.0, 0.7, 1.2))


def exit_door_opening():
    _lobby(door_open=0.25)
    cam((1.0, 1.8, 1.35), (1.0, 7.0, 1.2), lens=33, fstop=3.2, focus=(1.0, 7.0, 1.2))


def empty_doorway():
    """Shot 02: a dim passage and an empty doorway with the evening outside beyond it."""
    sky((0.16, 0.28, 0.5), (0.9, 0.65, 0.45), strength=0.7)
    wall = paint((0.17, 0.23, 0.25))
    shell(-1.5, 1.5, 0, 5, 2.6, wall, polished((0.07, 0.085, 0.11)), paint((0.2, 0.22, 0.25)), back=False)
    box((-1.0, 5.15, 1.3), (1.1, 0.3, 2.6), wall, bevel=0); box((1.0, 5.15, 1.3), (1.1, 0.3, 2.6), wall, bevel=0); box((0, 5.15, 2.4), (0.9, 0.3, 0.4), wall, bevel=0)
    fr = dark_steel()
    for sx in (-1, 1): box((sx * 0.49, 4.99, 1.1), (0.09, 0.22, 2.2), fr, bevel=0.008)
    box((0, 4.99, 2.23), (1.07, 0.22, 0.08), fr, bevel=0.008)
    leaf = group("openleaf", (-0.45, 4.95, 0))
    parts = [box((0.0, 4.95, 1.09), (0.88, 0.055, 2.16), door_paint((0.09, 0.15, 0.24)), bevel=0.008),
             box((0.0, 4.918, 1.55), (0.3, 0.012, 0.45), glass((0.3, 0.45, 0.55), 0.5), bevel=0.004),
             box((0.32, 4.9, 1.02), (0.16, 0.04, 0.03), steel(0.2), bevel=0.01),
             box((0.0, 4.915, 0.18), (0.8, 0.008, 0.24), steel(0.35), bevel=0.003)]
    adopt(leaf, *parts); leaf.rotation_euler.z = math.radians(-104)
    box((0, 5.2, -0.02), (1.0, 0.5, 0.03), steel(0.4), bevel=0.005)
    _outside(0.0, 5.3)
    K.area((0.1, 5.7, 1.9), (0.0, 2.0, 0.0), 110, (1.0, 0.8, 0.55), 0.8)
    K.area((0, 1.0, 2.4), (0, 3, 0), 5, COOL, 1.2)
    for sx in (-1, 1):
        box((sx * 1.49, 2.5, 0.55), (0.012, 5, 1.1), paint((0.07, 0.11, 0.13)), bevel=0)
        box((sx * 1.48, 2.5, 0.06), (0.03, 5, 0.12), fr, bevel=0.004)
        box((sx * 1.48, 2.5, 1.12), (0.025, 5, 0.04), steel(0.4), bevel=0.006)
    box((0.95, 4.98, 1.25), (0.1, 0.03, 0.14), plastic((0.5, 0.5, 0.47)), bevel=0.006)
    box((0, 4.97, 2.42), (0.4, 0.04, 0.14), emit((0.05, 0.6, 0.25), 2.2), bevel=0.006)
    box((0, 2.6, 2.58), (0.2, 1.1, 0.03), emit((0.8, 0.87, 1.0), 1.4), bevel=0.003)
    box((0, 3.9, 0.006), (0.95, 0.7, 0.01), fabric((0.03, 0.03, 0.04)), bevel=0.002)
    K.haze((0, 3.0, 1.3), (3.0, 6, 2.6), 0.008, (1.0, 0.85, 0.65), 0.7)
    exposure(-0.1)
    cam((0.28, 0.9, 1.25), (-0.03, 5.0, 1.12), lens=37, fstop=3.2, focus=(0.0, 5.0, 1.1))


# =====================================================================================================================
# S4 control room
# =====================================================================================================================
def office_chair(loc, yaw=0.0, name="ochair", colour=(0.05, 0.06, 0.08)):
    x, y, z = loc
    g = group(name, (x, y, 0))
    m = fabric(colour)
    parts = [box((x, y, 0.5), (0.5, 0.48, 0.09), m, bevel=0.035), box((x, y + 0.24, 0.85), (0.46, 0.08, 0.62), m, rot=(-0.1, 0, 0), bevel=0.04),
             cyl((x, y, 0.28), 0.03, 0.4, steel(0.3), v=14), cyl((x, y, 0.05), 0.04, 0.05, dark_steel(), v=14)]
    for k in range(5):
        a = k / 5 * math.tau
        parts.append(box((x + math.cos(a) * 0.22, y + math.sin(a) * 0.22, 0.05), (0.46, 0.05, 0.04), dark_steel(), rot=(0, 0, a), bevel=0.008))
        parts.append(sph((x + math.cos(a) * 0.4, y + math.sin(a) * 0.4, 0.035), 0.035, rubber()))
    for sx in (-1, 1): parts.append(box((x + sx * 0.28, y + 0.02, 0.68), (0.04, 0.3, 0.03), dark_steel(), bevel=0.006))
    adopt(g, *parts); g.rotation_euler.z = yaw
    return g


def _control_room(chair_yaw=0.0, chair_pos=(0.3, 2.0)):
    """6 x 5.5 m, 2.9 m high, lit by its own screens. A curved desk of six monitors, a video wall of eight, a pushed-back chair."""
    K.flat_world((0.01, 0.015, 0.03), 0.5)
    rnd = random.Random(3)
    shell(-3, 3, 0, 5.5, 2.9, paint((0.12, 0.15, 0.2)), mat((0.06, 0.08, 0.12), 0.8, scale=40, var=0.2, bump=0.3, dist=0.003), paint((0.1, 0.12, 0.15)))
    # video wall on the back wall: eight screens in two rows, abstract floor-plan and door-state patterns (no text)
    cols = ((0.1, 0.7, 0.9), (0.15, 0.8, 0.5), (0.1, 0.7, 0.9), (0.9, 0.6, 0.2), (0.1, 0.7, 0.9), (0.1, 0.7, 0.9), (0.15, 0.8, 0.5), (0.1, 0.7, 0.9))
    for i in range(8):
        sx, sz = -2.25 + (i % 4) * 1.5, 2.15 - (i // 4) * 0.9
        box((sx, 5.42, sz), (1.4, 0.06, 0.82), plastic((0.02, 0.02, 0.025)), bevel=0.01)
        box((sx, 5.385, sz), (1.34, 0.01, 0.76), emit(tuple(c * 0.55 for c in cols[i]), 1.1), bevel=0)
        ink = emit((0.01, 0.04, 0.07), 1.0)
        for rx, rz, rw, rh in ((-0.38, 0.14, 0.34, 0.26), (-0.02, 0.14, 0.3, 0.26), (-0.38, -0.17, 0.2, 0.24), (-0.14, -0.17, 0.46, 0.24), (0.26, -0.02, 0.1, 0.5)):
            for dz in (-rh / 2, rh / 2): box((sx + rx, 5.375, sz + rz + dz), (rw, 0.004, 0.009), ink, bevel=0)
            for dx in (-rw / 2, rw / 2): box((sx + rx + dx, 5.375, sz + rz), (0.009, 0.004, rh), ink, bevel=0)
        for k in range(3):                                                                                     # door-state dots
            sph((sx + 0.45, 5.37, sz + 0.2 - k * 0.15), 0.025, emit((0.9, 0.2, 0.15) if (i + k) % 5 == 0 else (0.2, 0.9, 0.4), 4))
    K.area((0, 5.0, 1.8), (0, 2.5, 0.9), 55, (0.4, 0.8, 1.0), 4.0)
    # curved desk: five straight segments on an arc, facing the wall
    for k in range(5):
        a = (k - 2) * 0.32
        cx, cy = 2.3 * math.sin(a), 1.2 + 2.3 * (1 - math.cos(a)) * -1 + 0.0
        box((cx, 3.0 + 0.6 * (a ** 2) * -0.0 + 0.0 - (2.3 * (1 - math.cos(a))) * -1, 0.74), (1.25, 0.8, 0.05), mat((0.12, 0.13, 0.16), 0.35, scale=3, var=0.08, bump=0.03, coat=0.3), rot=(0, 0, -a), bevel=0.01)
    for k in range(5):
        a = (k - 2) * 0.32
        cx, cy = 2.3 * math.sin(a), 3.0 + 2.3 * (1 - math.cos(a))
        box((cx, cy, 0.37), (1.2, 0.7, 0.72), mat((0.07, 0.08, 0.1), 0.5, scale=3, var=0.06, bump=0.03), rot=(0, 0, -a), bevel=0.01)
        if k % 2 == 0 or True:
            monitor((cx, cy + 0.15, 0.76), 0.5, 0.3, cols[k], 2.0, yaw=-a, bars=3, seed=k)
        box((cx - 0.15 * math.cos(a), cy - 0.2, 0.775), (0.42, 0.14, 0.02), plastic((0.03, 0.03, 0.035)), rot=(0, 0, -a), bevel=0.004)    # keyboard
        box((cx + 0.3 * math.cos(a), cy - 0.2, 0.775), (0.07, 0.11, 0.025), plastic((0.03, 0.03, 0.035)), rot=(0, 0, -a), bevel=0.008)      # mouse
    # desk dressing: cold coffee, headset, desk phone, keypad panel on the wall, a keys board, clock, ceiling strips
    cyl((-0.9, 2.75, 0.82), 0.04, 0.09, plastic((0.85, 0.85, 0.8), 0.5), v=16)
    torus((0.9, 2.62, 0.775), 0.07, 0.01, dark_steel(), rot=(0, 0.3, 0)); box((0.84, 2.62, 0.8), (0.04, 0.06, 0.06), dark_steel(), bevel=0.01); box((0.96, 2.62, 0.8), (0.04, 0.06, 0.06), dark_steel(), bevel=0.01)
    box((-1.6, 2.65, 0.78), (0.16, 0.2, 0.05), plastic((0.05, 0.05, 0.06)), bevel=0.01)
    box((-2.96, 3.0, 1.3), (0.06, 0.3, 0.45), plastic((0.05, 0.05, 0.06)), bevel=0.01); box((-2.925, 3.0, 1.35), (0.02, 0.2, 0.28), emit((0.15, 0.6, 0.8), 2), bevel=0)
    wall_clock_prop((2.5, 5.41, 2.7), 0.12, 1, 30, name="cclock") if False else None
    for yy in (1.4, 3.4): strip_light(0, yy, 2.87, 2.4, 8, (0.6, 0.75, 1.0), along="x")
    office_chair((chair_pos[0], chair_pos[1], 0), chair_yaw, name="guard_chair", colour=(0.09, 0.11, 0.15))
    K.spot((chair_pos[0] - 1.5, chair_pos[1] - 0.6, 2.6), (chair_pos[0], chair_pos[1], 0.7), 70, (1.0, 0.66, 0.35), 40, 0.7)
    K.area((chair_pos[0] + 1.2, chair_pos[1] + 0.3, 1.5), (chair_pos[0], chair_pos[1], 0.8), 14, (0.35, 0.75, 1.0), 0.6)
    for k in range(7): box((-1.7 + k * 0.55, 2.75 + 0.1 * (k % 2), 0.768), (0.2, 0.28, 0.003), plastic((0.5, 0.5, 0.45), 0.7), rot=(0, 0, 0.3 * (k % 3) - 0.3), bevel=0)
    box((2.2, 1.3, 0.45), (0.5, 0.5, 0.9), steel(0.4), bevel=0.01)                                                # key cabinet
    K.haze((0, 2.7, 1.3), (6, 5.4, 2.8), 0.012, (0.35, 0.65, 0.9), 0.4)


def control_room():
    _control_room(0.0, (0.3, 1.9))
    cam((0.3, -0.2, 1.55), (0.0, 4.2, 1.45), lens=24, fstop=3.5, focus=(0.0, 3.0, 1.0))


def empty_guard_chair():
    _control_room(math.radians(130), (0.5, 2.0))
    cam((1.4, 0.55, 0.85), (-0.1, 3.0, 1.05), lens=34, fstop=2.2, focus=(0.5, 2.0, 0.7))


# =====================================================================================================================
# S6 road, car, town, gate;  S5 the complex
# =====================================================================================================================
def _dusk_sky(strength=1.0):
    sky((0.03, 0.05, 0.14), (0.95, 0.42, 0.2), (0.01, 0.01, 0.015), strength, 0.55)


def motorway():
    """Shot 08: a wet three-lane motorway at dusk, a hatchback driving away. Group `car` drives along +Y."""
    _dusk_sky(0.75)
    rnd = random.Random(8)
    K.plane((0, 120, -0.003), (300, 500), mat((0.015, 0.025, 0.018), 0.9, scale=4, var=0.4, bump=0.6))
    box((0, 120, -0.02), (16.5, 520, 0.04), asphalt(0.75), bevel=0)
    paintm = mat((0.55, 0.55, 0.52), 0.4, bump=0)
    for x in (-5.25, 5.25): box((x, 120, 0.003), (0.15, 520, 0.006), paintm, bevel=0)
    for x in (-1.75, 1.75):
        for k in range(60): box((x, 4 + k * 9, 0.004), (0.12, 3.5, 0.006), paintm, bevel=0)
    for sx in (-1, 1):
        for h in (0.55, 0.72): box((sx * 6.9, 120, h), (0.05, 520, 0.11), steel(0.4), bevel=0.01)
        for k in range(100): box((sx * 6.97, 2 + k * 5, 0.38), (0.07, 0.1, 0.76), dark_steel(), bevel=0.004)
    for k, y in enumerate(range(8, 300, 38)):
        lamp_post(-7.5, y, 9.0, 1.0 if y < 200 else 0.6, (1.0, 0.6, 0.25), 650, 1.6, 1)
        lamp_post(7.5, y + 19, 9.0, 1.0 if y < 200 else 0.6, (1.0, 0.6, 0.25), 650, 1.6, -1)
    for k in range(70):
        tree(rnd.choice((-1, 1)) * rnd.uniform(11, 34), rnd.uniform(5, 260), rnd.uniform(5, 10), rnd, (0.008, 0.016, 0.01))
    box((12, 62, 4.3), (0.25, 0.3, 8.6), dark_steel(), bevel=0.01); box((-12, 62, 4.3), (0.25, 0.3, 8.6), dark_steel(), bevel=0.01)
    box((0, 62, 8.4), (24, 0.3, 0.35), dark_steel(), bevel=0.01)
    white = mat((0.7, 0.72, 0.7), 0.4, bump=0)
    for x in (-3.4, 3.6):
        box((x, 61.8, 7.2), (5.0, 0.1, 2.2), mat((0.015, 0.16, 0.09), 0.35, bump=0.03), bevel=0.03)
        for k, w in enumerate((3.2, 2.4)): box((x - 2.1 + w / 2, 61.72, 7.7 - k * 0.65), (w, 0.02, 0.22), white, bevel=0)
        prism([(x + 1.2, 6.45), (x + 1.9, 6.45), (x + 1.55, 6.15)], 0.02, white, (0, 61.72, 0))
    hatchback((-1.75, 8.0, 0), 0.0, (0.3, 0.02, 0.025), True, name="car")
    K.area((-3, 2, 5), (-1.75, 9, 0.5), 220, (0.55, 0.68, 1.0), 3)
    K.area((0, 0, 14), (0, 40, 0), 200, (1.0, 0.6, 0.35), 20)
    K.haze((0, 70, 6), (40, 150, 14), 0.004, (0.75, 0.7, 0.8), 0.7)
    cam((0.7, -3.6, 1.95), (-1.35, 14, 1.35), lens=50, fstop=3.2, focus=(-1.75, 6.0, 1.0))


def _terraces(side, y0, y1, rnd, dusk=True, lit=0.4):
    """A row of terraced town houses: brick or render, three storeys, sash windows, doors, steps, gutters, chimneys."""
    x_face = side * 6.2
    y = y0
    pal = ((0.22, 0.085, 0.055), (0.34, 0.27, 0.19), (0.3, 0.31, 0.29), (0.15, 0.16, 0.2), (0.38, 0.3, 0.22))
    i = 0
    while y < y1:
        w = rnd.choice((4.8, 5.4, 6.0)); h = rnd.choice((8.8, 9.6, 10.4)); c = pal[i % len(pal)]
        wm = brick(c) if i % 2 == 0 else paint(c)
        box((side * 10.0, y + w / 2, h / 2), (7.6, w - 0.04, h), wm, bevel=0.03)
        box((x_face - side * 0.02, y + w / 2, 0.3), (0.4, w - 0.04, 0.6), concrete((0.2, 0.2, 0.21)), bevel=0.01)
        box((x_face - side * 0.15, y + w / 2, h), (0.5, w, 0.28), concrete((0.34, 0.33, 0.31)), bevel=0.03)         # cornice
        prism([(x_face - side * 0.2, h + 0.14), (side * 10.0, h + 2.1), (side * 13.8, h + 0.14)], w - 0.06, mat((0.035, 0.037, 0.048), 0.5, scale=10, var=0.3, bump=0.5), (0, y + w / 2, 0), bevel=0.02)
        box((side * 8.8, y + 0.5, h + 1.7), (0.55, 0.7, 1.4), brick((0.2, 0.08, 0.05)), bevel=0.02)
        tube([(x_face - side * 0.08, y + 0.12, h), (x_face - side * 0.08, y + 0.12, 0.2)], 0.05, dark_steel(), False)    # drainpipe
        for fl in range(3):
            for wi in (-1, 1):
                _window(x_face, side, y + w / 2 + wi * w * 0.25, 1.9 + fl * 2.85, rnd.random() < lit and fl >= 0, rnd)
        dz = y + w / 2
        box((x_face - side * 0.05, dz, 1.2), (0.08, 0.92, 2.1), door_paint(rnd.choice(((0.2, 0.03, 0.025), (0.04, 0.08, 0.16), (0.02, 0.09, 0.05)))), bevel=0.01)
        box((x_face - side * 0.08, dz, 2.38), (0.18, 1.2, 0.16), concrete((0.34, 0.33, 0.31)), bevel=0.02)
        box((x_face - side * 0.35, dz, 0.1), (0.6, 1.2, 0.2), concrete((0.26, 0.26, 0.27)), bevel=0.02)
        sph((x_face - side * 0.11, dz + 0.3, 1.15), 0.03, brass())
        if rnd.random() < 0.5 and y < 60:
            sph((x_face - side * 0.14, dz + 0.72, 2.1), 0.07, emit((1.0, 0.65, 0.3), 6))
            K.point((x_face - side * 0.35, dz + 0.72, 2.1), 30, (1.0, 0.65, 0.32), 0.07)
        y += w; i += 1


def _street(dusk=True, car="hatch", van=False):
    if dusk:
        _dusk_sky(0.65)
    else:
        sky((0.12, 0.2, 0.42), (0.85, 0.45, 0.38), (0.02, 0.02, 0.03), 0.65, 0.6)
    rnd = random.Random(12)
    box((0, 40, -0.05), (12.4, 120, 0.1), asphalt(0.7), bevel=0)
    for sx in (-1, 1):
        box((sx * 5.1, 40, 0.0), (2.0, 120, 0.15), concrete((0.16, 0.16, 0.18)), bevel=0.01)
        for k in range(80): box((sx * 5.1, -5 + k * 1.2, 0.077), (2.0, 0.012, 0.002), mat((0.03, 0.03, 0.04), 0.8, bump=0), bevel=0)
        box((sx * 4.05, 40, 0.0), (0.2, 120, 0.2), concrete((0.3, 0.3, 0.32)), bevel=0.02)
        _terraces(sx, -6, 100, rnd, dusk, 0.38)
    for k in range(12): box((rnd.uniform(-3, 3), 4 + k * 8, 0.001), (rnd.uniform(1, 2.5), rnd.uniform(0.2, 0.8), 0.003), mat((0.03, 0.03, 0.035), 0.3, bump=0), rot=(0, 0, rnd.uniform(0, 3)), bevel=0)
    for k in range(30): box((0, 2 + k * 4, 0.002), (0.1, 1.8, 0.002), mat((0.4, 0.4, 0.38), 0.4, bump=0), bevel=0)
    for y in (10, 38, 66): lamp_post(-4.4, y, 6.0, 1.0, (1.0, 0.65, 0.3), 320, 0.9, 1)
    for y in (24, 52, 80): lamp_post(4.4, y, 6.0, 1.0, (1.0, 0.65, 0.3), 320, 0.9, -1)
    if car == "hatch":
        hatchback((-2.6, 14.6, 0), math.radians(8), (0.3, 0.02, 0.025), False, name="parked")
        d = group("ajar", (-1.56, 15.5, 0.0))                                           # the driver's door left open
        parts = [box((-1.56, 15.0, 0.66), (0.05, 1.0, 0.68), mat((0.3, 0.02, 0.025), 0.24, 0.35, coat=1.0, bump=0.004), bevel=0.02),
                 box((-1.56, 15.06, 1.2), (0.03, 0.82, 0.38), mat((0.012, 0.016, 0.022), 0.04, coat=1.0, bump=0), bevel=0.012),
                 box((-1.555, 14.7, 0.85), (0.07, 0.14, 0.03), dark_steel(), bevel=0.008)]
        adopt(d, *parts); d.rotation_euler.z = math.radians(38)
        K.point((-2.0, 14.8, 1.2), 25, (1.0, 0.82, 0.55), 0.1)                              # the cabin light still on
    if van:
        police_van(-2.4, 14.0)
    K.area((3.5, 6, 6), (-2.4, 14, 0.8), 160, (0.55, 0.68, 1.0), 3)
    K.area((0, 12, 18), (0, 40, 0), 60, (0.9, 0.5, 0.4), 18)
    K.haze((0, 40, 5), (12, 90, 12), 0.007, (0.8, 0.72, 0.75), 0.6)


def abandoned_car():
    _street(True, "hatch")
    cam((1.7, 6.8, 1.55), (-2.35, 14.8, 0.9), lens=36, fstop=2.4, focus=(-2.2, 13.8, 0.9))


def dawn_van():
    _street(False, None, True)
    exposure(-0.15)
    cam((1.9, 3.2, 1.5), (-2.3, 13.5, 1.3), lens=38, fstop=2.8, focus=(-2.2, 11.8, 1.2))


def prison_gate():
    """Shot 07 (low): a prison perimeter wall and gate at dusk; a hatchback waiting outside with its headlights on."""
    _dusk_sky(0.65)
    K.plane((0, 40, -0.003), (300, 200), asphalt(0.5))
    wall = concrete((0.2, 0.2, 0.22))
    box((0, 30, 2.5), (60, 0.8, 5.0), wall, bevel=0.04)
    for k in range(-10, 11): box((k * 3.0, 29.56, 2.5), (0.14, 0.1, 5.0), concrete((0.14, 0.14, 0.16)), bevel=0.02)
    box((0, 29.9, 5.08), (60, 1.1, 0.16), concrete((0.3, 0.3, 0.32)), bevel=0.04)
    for k in range(150): torus((-30 + k * 0.4, 29.9, 5.42), 0.26, 0.012, steel(0.3), rot=(0, R90 + 0.25 * (-1) ** k, 0))      # coiled wire
    gm = mat((0.05, 0.1, 0.17), 0.4, 0.5, scale=6, var=0.08, bump=0.05, coat=0.2)
    box((0, 29.45, 2.15), (6.2, 0.25, 4.3), gm, bevel=0.02)
    for k in range(13): box((0, 29.3, 0.25 + k * 0.32), (6.1, 0.07, 0.07), gm, bevel=0.02)
    for sx in (-3.2, 0.0, 3.2): box((sx, 29.28, 2.15), (0.16, 0.1, 4.35), dark_steel(), bevel=0.012)
    for sx in (-3.7, 3.7):
        box((sx, 29.2, 2.5), (0.7, 0.6, 5.0), concrete((0.26, 0.26, 0.28)), bevel=0.04)
        sph((sx, 28.85, 4.4), 0.14, emit((1.0, 0.7, 0.35), 10)); K.point((sx, 28.6, 4.3), 140, (1.0, 0.68, 0.35), 0.14)
    box((7.5, 28.6, 1.5), (3.2, 2.2, 3.0), concrete((0.24, 0.24, 0.27)), bevel=0.03)
    box((7.5, 28.6, 3.1), (3.6, 2.6, 0.18), dark_steel(), bevel=0.03)
    box((7.0, 27.48, 1.8), (1.8, 0.06, 1.0), emit((1.0, 0.68, 0.34), 1.8), bevel=0)
    for k in (6.1, 6.7, 7.3, 7.9): box((k, 27.43, 1.8), (0.05, 0.05, 1.06), dark_steel(), bevel=0.004)
    for x in (-14, -7.5, 7.5, 14): lamp_post(x, 24, 8.0, 1.0, (1.0, 0.6, 0.28), 700, 1.2, 1 if x < 0 else -1)
    for sx in (-1, 1):
        for k in range(8): box((sx * 4.6, 16 + k * 1.7, 0.4), (0.16, 0.16, 0.8), concrete((0.4, 0.34, 0.1)), bevel=0.04)
    hatchback((-1.0, 15, 0), math.radians(192), (0.3, 0.02, 0.025), True, name="car")
    for dx in (-0.62, 0.62):
        a = math.radians(192)
        px, py = -1.0 + dx * math.cos(a) - 2.13 * math.sin(a), 15 + dx * math.sin(a) + 2.13 * math.cos(a)
        box((px, py, 0.62), (0.24, 0.02, 0.08), emit((1.0, 0.92, 0.75), 14), rot=(0, 0, a), bevel=0.006)
        K.spot((px, py - 0.1, 0.64), (px - 1.2, py - 8, 0.0), 260, (1.0, 0.9, 0.7), 50, 0.6)
    K.area((-7, 8, 6), (-1, 15, 0.8), 260, (0.55, 0.68, 1.0), 3)
    K.haze((0, 20, 3.5), (50, 30, 7), 0.012, (0.8, 0.75, 0.8), 0.6)
    cam((3.6, 3.6, 1.35), (-0.55, 18.0, 1.9), lens=44, fstop=2.8, focus=(-1, 13.5, 0.9))


def car_rear_silhouettes():
    """Shot 07a (low): the hatchback from the rear three-quarter, tail lights burning in the dusk."""
    _dusk_sky(0.55)
    rnd = random.Random(7)
    K.plane((0, 20, -0.003), (200, 200), asphalt(0.7))
    box((0, 30, 2.2), (60, 0.6, 4.4), concrete((0.14, 0.14, 0.16)), bevel=0.04)
    for k in range(-8, 9): box((k * 3.0, 29.66, 2.2), (0.14, 0.1, 4.4), concrete((0.1, 0.1, 0.12)), bevel=0.02)
    hatchback((0.0, 12.0, 0), math.radians(28), (0.3, 0.02, 0.025), True, name="car")
    K.area((-4, 5, 5), (0, 12, 0.8), 190, (0.55, 0.68, 1.0), 3)
    K.area((4, 16, 3), (0, 12, 1), 220, (1.0, 0.55, 0.25), 1.5)
    for x in (-7, -2, 4, 9): lamp_post(x, 24 + rnd.uniform(-1, 1), 6.0, 1.0, (1.0, 0.6, 0.28), 500, 1.0, 1)
    K.haze((0, 14, 2), (16, 22, 5), 0.018, (0.8, 0.72, 0.78), 0.6)
    cam((1.1, 4.4, 1.35), (-0.15, 11.2, 0.85), lens=47, fstop=2.0, focus=(0.4, 9.9, 0.85))


def prison_aerial():
    """Shot 10: a modern prison complex at dusk: lit cell blocks, perimeter wall, towers, yards, car park, town lights beyond."""
    sky((0.03, 0.06, 0.17), (0.75, 0.36, 0.2), (0.01, 0.012, 0.02), 1.1, 0.4)
    rnd = random.Random(10)
    K.plane((0, 0, -0.05), (5000, 5000), mat((0.018, 0.03, 0.022), 0.95, scale=0.08, var=0.55, bump=0))
    box((0, 10, 0.0), (150, 290, 0.1), concrete((0.13, 0.13, 0.15)), bevel=0)
    lit = [emit((1.0, 0.68, 0.34), s) for s in (3.0, 5.0, 8.0)]
    dark = mat((0.01, 0.015, 0.025), 0.1, bump=0)
    walls = concrete((0.26, 0.25, 0.28))
    roofm = mat((0.05, 0.06, 0.08), 0.6, bump=0.1)
    for i in range(8):
        cx, cy = -33 + (i % 2) * 66, -85 + (i // 2) * 62
        box((cx, cy, 6.5), (46, 14, 13), walls, bevel=0.2)
        box((cx, cy + 20, 5.0), (12, 28, 10), walls, bevel=0.2)                                              # the wing behind
        for fl in range(4):
            for k in range(12):
                m = rnd.choice(lit) if rnd.random() < 0.5 else dark
                box((cx - 19.8 + k * 3.6, cy - 7.06, 2.2 + fl * 3.0), (1.3, 0.1, 1.1), m, bevel=0)
            for k in range(3):
                m = rnd.choice(lit) if rnd.random() < 0.5 else dark
                box((cx - 23.06, cy - 4 + k * 4, 2.2 + fl * 3.0), (0.1, 1.3, 1.1), m, bevel=0)
            box((cx, cy - 7.1, 3.6 + fl * 3.0), (46.2, 0.2, 0.25), concrete((0.4, 0.39, 0.42)), bevel=0)
        box((cx, cy, 13.3), (47, 15, 0.6), roofm, bevel=0.1)
        box((cx, cy + 20, 10.3), (13, 28, 0.6), roofm, bevel=0.1)
        for k in range(6): box((cx - 17 + k * 7, cy + rnd.uniform(-3, 3), 14.3), (rnd.uniform(2, 4), rnd.uniform(2, 4), rnd.uniform(0.8, 1.8)), steel(0.5), bevel=0.15)
        box((cx, cy - 18, 0.08), (42, 15, 0.04), mat((0.03, 0.075, 0.035), 0.9, scale=0.5, var=0.4, bump=0), bevel=0)
        for k in range(29): box((cx - 21 + k * 1.5, cy - 26, 1.6), (0.15, 0.15, 3.2), dark_steel(), bevel=0)
        box((cx, cy - 26, 3.2), (42, 0.2, 0.2), dark_steel(), bevel=0)
        for k in (-18, 18):
            box((cx + k, cy - 17, 3.0), (0.25, 0.25, 6), dark_steel(), bevel=0)
            sph((cx + k, cy - 17, 6.1), 0.6, emit((1.0, 0.85, 0.6), 18)); K.point((cx + k, cy - 17, 5.4), 900, (1.0, 0.78, 0.5), 0.4)
    box((0, 10, 0.09), (9, 285, 0.03), asphalt(0.4), bevel=0)
    wm = concrete((0.34, 0.33, 0.37))
    for sx in (-1, 1): box((sx * 75, 10, 3.0), (1.4, 290, 6), wm, bevel=0.1)
    for sy in (-1, 1): box((0, 10 + sy * 145, 3.0), (150, 1.4, 6), wm, bevel=0.1)
    for k in range(24):
        for sx in (-1, 1): sph((sx * 74, -130 + k * 12, 6.6), 0.5, emit((1.0, 0.65, 0.3), 14))
    for sx in (-1, 1):
        for sy in (-1, 1):
            tx, ty = sx * 75, 10 + sy * 145
            box((tx, ty, 6), (5, 5, 12), wm, bevel=0.2); box((tx, ty, 12.8), (6.2, 6.2, 2.0), emit((1.0, 0.8, 0.5), 3), bevel=0.1)
            box((tx, ty, 14.2), (7.4, 7.4, 0.7), roofm, bevel=0.2)
            K.spot((tx, ty, 12), (tx - sx * 30, ty - sy * 40, 0), 60000, (1.0, 0.95, 0.85), 35, 0.5)
    box((0, -150, 4), (44, 10, 8), walls, bevel=0.2); box((0, -150, 8.3), (46, 12, 0.6), roofm, bevel=0.1)
    for k in range(16): box((-18.8 + k * 2.5, -155.1, 2.6), (1.6, 0.1, 2.2), lit[1], bevel=0)
    box((0, -190, 0.0), (130, 30, 0.12), asphalt(0.5), bevel=0)
    for k in range(46):
        if rnd.random() < 0.8:
            cx, cy = -46 + (k % 23) * 4.1, -184 - (k // 23) * 10
            c = rnd.choice(((0.08, 0.08, 0.1), (0.3, 0.3, 0.33), (0.3, 0.03, 0.03), (0.03, 0.07, 0.18)))
            box((cx, cy, 0.75), (2.0, 4.4, 0.8), plastic(c, 0.25), bevel=0.3); box((cx, cy - 0.3, 1.45), (1.8, 2.4, 0.7), mat((0.015, 0.02, 0.03), 0.06, bump=0), bevel=0.35)
    for k in range(7):
        x = -60 + k * 20
        box((x, -178, 4), (0.25, 0.25, 8), dark_steel(), bevel=0)
        sph((x, -178, 8.1), 0.55, emit((1.0, 0.65, 0.3), 16)); K.point((x, -178, 7.5), 5000, (1.0, 0.65, 0.3), 0.3)
    box((0, -212, 0.02), (900, 9, 0.1), asphalt(0.5), bevel=0)
    for k in range(60): sph((-450 + k * 15, -206, 3.0), 0.55, emit((1.0, 0.6, 0.25), 12))
    for k in range(260):                                                                                  # trees and fields outside the wall
        x = rnd.choice((-1, 1)) * rnd.uniform(86, 190); y = rnd.uniform(-160, 200)
        sph((x, y, 2.5), rnd.uniform(2.0, 4.5), mat((0.008, 0.02, 0.012), 0.95, scale=0.6, var=0.5, bump=0), (1, 1, 1.15))
    for k in range(500):                                                                                  # the town on the horizon
        x, y = rnd.uniform(-700, 700), rnd.uniform(240, 1300)
        sph((x, y, rnd.uniform(2, 9)), rnd.uniform(0.7, 1.5), emit(rnd.choice(((1.0, 0.65, 0.3), (1.0, 0.85, 0.6), (0.7, 0.8, 1.0))), rnd.uniform(5, 12)))
    K.area((-120, -120, 150), (0, 0, 0), 220000, (0.55, 0.65, 1.0), 80)
    K.haze((0, 0, 12), (500, 620, 26), 0.0013, (0.75, 0.68, 0.8), 0.6)
    cam((-135, -318, 150), (0, -42, 0), lens=34, fstop=22, focus=(0, -40, 0))


# =====================================================================================================================
# S7 small desks;  S8 map and notice board
# =====================================================================================================================
def banker_lamp(x, y, z=0.0, on=1.0, tilt=0.0):
    b = brass()
    lathe([(0.001, 0), (0.095, 0), (0.095, 0.012), (0.07, 0.022), (0.02, 0.032), (0.011, 0.05)], b, (x, y, z))
    tube([(x, y, z + 0.04), (x, y + 0.02, z + 0.24), (x - 0.03, y - 0.01, z + 0.36), (x - 0.1, y - 0.07, z + 0.385)], 0.008, b)
    lathe([(0.012, 0.07), (0.05, 0.055), (0.085, 0.02), (0.095, -0.02), (0.09, -0.022), (0.08, 0.015), (0.045, 0.047), (0.01, 0.06)],
          mat((0.015, 0.09, 0.045), 0.18, coat=1.0, bump=0), (x - 0.12, y - 0.09, z + 0.33))
    sph((x - 0.12, y - 0.09, z + 0.33), 0.022, emit((1.0, 0.66, 0.3), 14 * on))
    K.point((x - 0.12, y - 0.09, z + 0.29), 9 * on, (1.0, 0.66, 0.32), 0.03)


def mug(x, y, z, c=(0.85, 0.85, 0.8)):
    cyl((x, y, z + 0.045), 0.04, 0.09, plastic(c, 0.35), v=24)
    torus((x + 0.04, y, z + 0.045), 0.025, 0.006, plastic(c, 0.35), rot=(R90, 0, 0))


def court_bench():
    """Shot 03: a judge's bench in a panelled courtroom, no people. Gavel, closed folder, nameplate, microphone, a tall empty chair."""
    sky((0.04, 0.05, 0.09), (0.16, 0.12, 0.08), strength=0.3)
    wd = wood((0.09, 0.038, 0.016), "x", 0.3)
    panel = wood((0.1, 0.045, 0.02), "z", 0.35)
    box((0, 6.9, 2.4), (10, 0.3, 4.8), panel, bevel=0)
    for k in range(9):
        x = -3.6 + k * 0.9
        for zz, hh in ((1.2, 1.5), (3.2, 2.0)):
            for dx in (-0.34, 0.34): box((x + dx, 6.72, zz), (0.06, 0.06, hh), wd, bevel=0.016)
            for dz in (-hh / 2, hh / 2): box((x, 6.72, zz + dz), (0.74, 0.06, 0.06), wd, bevel=0.016)
    box((0, 6.7, 3.35), (0.04, 0.04, 0.04), wd, bevel=0)
    torus((0, 6.68, 3.2), 0.36, 0.035, brass(), rot=(R90, 0, 0))                                            # a blank round crest
    cyl((0, 6.71, 3.2), 0.33, 0.03, mat((0.07, 0.02, 0.02), 0.5), rot=(R90, 0, 0), v=48)
    for k in range(16):
        a = k / 16 * math.tau
        sph((0.24 * math.cos(a), 6.68, 3.2 + 0.24 * math.sin(a)), 0.022, brass())
    box((0, 5.0, -0.1), (11, 9, 0.2), mat((0.055, 0.028, 0.016), 0.3, scale=3, var=0.3, bump=0.04, coat=0.4), bevel=0)
    box((0, 5.6, 0.62), (3.6, 1.2, 1.24), wd, bevel=0.03)
    for k in range(4):
        x = -1.32 + k * 0.88
        box((x, 4.99, 0.62), (0.7, 0.04, 0.94), wood((0.16, 0.07, 0.03), "z", 0.3), bevel=0.016)
        box((x, 4.965, 0.62), (0.52, 0.03, 0.74), wd, bevel=0.02)
    box((0, 5.45, 1.28), (3.85, 1.65, 0.09), wood((0.17, 0.07, 0.028), "x", 0.2), bevel=0.02)
    box((0, 4.62, 1.2), (3.8, 0.04, 0.05), brass(), bevel=0.012)
    leather = mat((0.085, 0.014, 0.012), 0.42, scale=22, var=0.2, bump=0.35, dist=0.001, coat=0.25)
    box((0, 6.45, 2.0), (0.82, 0.16, 1.25), leather, bevel=0.07)
    sph((0, 6.45, 2.62), 0.41, leather, (1.0, 0.2, 0.42))
    for sx in (-1, 1):
        box((sx * 0.46, 6.42, 2.0), (0.1, 0.2, 1.35), wd, bevel=0.03); sph((sx * 0.46, 6.42, 2.72), 0.07, brass())
    for i in range(3):
        for j in range(3): sph((-0.22 + i * 0.22, 6.362, 1.75 + j * 0.24), 0.014, brass())
    top = 1.325
    cyl((0.34, 4.92, top + 0.025), 0.1, 0.045, wood((0.24, 0.11, 0.045), "x", 0.2), v=40)                       # sounding block
    head = wood((0.26, 0.12, 0.05), "x", 0.18)
    cyl((0.31, 4.92, top + 0.105), 0.05, 0.16, head, rot=(0, R90, -0.55), v=32)
    for k in (-0.07, 0.07): torus((0.31 + k * math.cos(-0.55), 4.92 + k * math.sin(-0.55), top + 0.105), 0.05, 0.008, brass(), rot=(0, R90, -0.55))
    tube([(0.34, 4.9, top + 0.1), (0.52, 4.78, top + 0.045), (0.64, 4.7, top + 0.02)], 0.016, head)
    case_folder(-0.38, 4.95, top, 0.045, (0.18, 0.025, 0.022), 0.22, 4)
    box((0.0, 4.7, top + 0.045), (0.46, 0.05, 0.085), brass(), bevel=0.012)
    tube([(-0.85, 5.25, top), (-0.85, 5.2, top + 0.24), (-0.72, 5.05, top + 0.36)], 0.012, dark_steel())
    sph((-0.72, 5.05, top + 0.365), 0.035, dark_steel(), (1, 1, 1.3))
    lathe([(0.001, 0), (0.07, 0), (0.075, 0.15), (0.03, 0.21), (0.028, 0.26)], glass((0.7, 0.85, 0.95), 0.25), (0.85, 5.25, top))
    banker_lamp(-0.75, 5.45, top, 1.6)
    K.spot((0.9, 2.8, 4.3), (0.1, 5.0, 1.35), 420, (1.0, 0.76, 0.48), 42, 0.7)
    K.spot((-1.8, 5.0, 4.2), (0.0, 6.6, 2.4), 260, (0.55, 0.68, 1.0), 50, 0.7)
    K.area((-3, 2, 2.5), (0, 5.2, 1.2), 25, (0.55, 0.68, 1.0), 2)
    K.haze((0, 4.5, 2.2), (9, 5, 4.4), 0.02, (1.0, 0.82, 0.6), 0.6)
    exposure(0.45)
    cam((0.75, 2.4, 2.1), (0.05, 5.2, 1.72), lens=32, fstop=2.0, focus=(0.25, 4.85, 1.42))


def PAPER_WHITE(): return mat((0.8, 0.77, 0.68), 0.82, scale=35, var=0.06, bump=0.1, dist=0.0015)


def doctor_desk():
    """Shot 03a: a psychiatrist's desk: lamp, notepad and pen, mug, tissue box, framed certificates (blank), books, an empty chair."""
    sky((0.03, 0.05, 0.11), (0.45, 0.26, 0.18), strength=0.5)
    box((0, 1.7, 1.4), (6, 0.2, 2.8), paint((0.09, 0.16, 0.15)), bevel=0)
    box((0, 0, -0.1), (8, 5, 0.2), mat((0.04, 0.035, 0.04), 0.9, scale=40, var=0.2, bump=0.4), bevel=0)
    box((0.0, 0.4, 0.74), (1.7, 0.85, 0.05), wood((0.2, 0.09, 0.04), "x", 0.24), bevel=0.016)
    box((0.0, 0.34, 0.766), (0.9, 0.55, 0.004), mat((0.03, 0.08, 0.05), 0.45, scale=30, bump=0.3, coat=0.2), bevel=0.002)
    for sx in (-1, 1): box((sx * 0.74, 0.4, 0.36), (0.1, 0.75, 0.72), wood((0.14, 0.062, 0.028), "z", 0.3), bevel=0.012)
    box((0.0, 0.12, 0.55), (1.38, 0.04, 0.34), wood((0.15, 0.065, 0.03), "x", 0.3), bevel=0.012)
    leather = mat((0.035, 0.03, 0.028), 0.45, scale=24, var=0.2, bump=0.35, dist=0.001, coat=0.2)
    box((0.0, 1.12, 1.0), (0.56, 0.14, 0.75), leather, bevel=0.065)
    sph((0.0, 1.12, 1.37), 0.28, leather, (1.0, 0.26, 0.5))
    box((0.0, 1.1, 0.55), (0.6, 0.5, 0.12), leather, bevel=0.05)
    pad = (-0.06, 0.28)
    box((pad[0], pad[1], 0.775), (0.21, 0.29, 0.014), mat((0.72, 0.6, 0.2), 0.8, bump=0.1), rot=(0, 0, 0.14), bevel=0.003)
    for k in range(10): box((pad[0] + 0.0, pad[1] - 0.11 + k * 0.024, 0.783), (0.17, 0.0025, 0.0006), mat((0.08, 0.1, 0.25), 0.6, bump=0), rot=(0, 0, 0.14), bevel=0)
    for k in range(9): torus((pad[0] - 0.09 + k * 0.021, pad[1] + 0.14 - k * 0.0028, 0.785), 0.008, 0.0016, steel(0.2), rot=(0, R90, 0.14))
    tube([(0.1, 0.17, 0.787), (0.2, 0.34, 0.787)], 0.0065, plastic((0.015, 0.015, 0.02), 0.15), False)
    torus((0.1, 0.17, 0.787), 0.007, 0.002, brass(), rot=(R90, 0, -0.5))
    for sx in (-1, 1): torus((0.27 + sx * 0.038, 0.18, 0.79), 0.03, 0.003, brass(), rot=(0.1, 0, 0.2))           # reading glasses
    tube([(0.263, 0.18, 0.795), (0.277, 0.18, 0.795)], 0.0025, brass(), False)
    mug(0.34, 0.48, 0.766, (0.5, 0.48, 0.42))
    box((-0.5, 0.52, 0.81), (0.24, 0.12, 0.09), plastic((0.2, 0.32, 0.44), 0.5), bevel=0.022)
    cone((-0.5, 0.52, 0.875), 0.035, 0.004, 0.05, PAPER_WHITE(), v=7)
    banker_lamp(0.42, 0.62, 0.766, 1.5)
    for k, c in enumerate(((0.16, 0.05, 0.03), (0.04, 0.09, 0.13), (0.16, 0.12, 0.03))):
        box((-0.5 + 0.008 * k, 0.2, 0.785 + 0.036 * k), (0.2, 0.15, 0.034), mat(c, 0.6, scale=60, var=0.35, bump=0.35, dist=0.001), rot=(0, 0, 0.08 * k - 0.1), bevel=0.005)
        box((-0.49 + 0.008 * k, 0.2, 0.785 + 0.036 * k), (0.196, 0.146, 0.026), PAPER_WHITE(), rot=(0, 0, 0.08 * k - 0.1), bevel=0.002)
    cream = mat((0.55, 0.52, 0.42), 0.8, bump=0.05)
    for x, zz in ((-0.72, 1.62), (-0.28, 1.62), (-0.5, 1.22)):
        box((x, 1.585, zz), (0.38, 0.03, 0.32), wood((0.07, 0.035, 0.02), "x", 0.3), bevel=0.012)
        box((x, 1.565, zz), (0.31, 0.012, 0.25), cream, bevel=0)
        for k in range(3): box((x, 1.557, zz + 0.055 - k * 0.04), (0.2 - 0.05 * k, 0.002, 0.008), mat((0.08, 0.08, 0.1), 0.7, bump=0), bevel=0)
        cyl((x + 0.08, 1.556, zz - 0.075), 0.022, 0.003, brass(), rot=(R90, 0, 0), v=20)
    box((0.55, 1.59, 1.75), (0.72, 0.02, 1.05), emit((1.0, 0.5, 0.25), 0.9), bevel=0)
    for k in range(13): box((0.55, 1.55, 1.26 + k * 0.082), (0.76, 0.05, 0.05), plastic((0.16, 0.12, 0.09), 0.5), rot=(0.55, 0, 0), bevel=0.004)
    for sx in (0.16, 0.94): box((sx, 1.55, 1.75), (0.06, 0.08, 1.14), wood((0.09, 0.045, 0.022), "z", 0.35), bevel=0.012)
    for zz in (1.2, 2.31): box((0.55, 1.55, zz), (0.84, 0.1, 0.06), wood((0.09, 0.045, 0.022), "x", 0.35), bevel=0.012)
    K.area((0.55, 1.4, 1.8), (-0.1, 0.3, 0.7), 22, (1.0, 0.55, 0.28), 0.7)
    K.spot((-1.1, -0.5, 2.3), (-0.05, 0.35, 0.78), 45, (0.9, 0.9, 1.0), 45, 0.8)
    K.haze((0, 0.4, 1.3), (4, 2.5, 2.6), 0.018, (1.0, 0.8, 0.6), 0.6)
    cam((0.1, -1.05, 1.45), (0.03, 0.5, 0.98), lens=34, fstop=2.0, focus=(0.0, 0.3, 0.8))


def _calendar(circled=None, crossed=27, month_col=CORAL, flipped=10, name="cal"):
    """A wall calendar page with a 7-column day grid (digits, no month name), a wire binding, crossed days."""
    sky((0.05, 0.06, 0.1), (0.2, 0.17, 0.16), strength=0.35)
    box((0, 1.0, 1.2), (4, 0.2, 2.6), paint((0.12, 0.19, 0.24)), bevel=0)
    cz, cx = 1.35, 0.0
    paper = PAPER_WHITE()
    for k in range(flipped):
        box((cx + 0.0015 * (k % 3), 0.893 - 0.0016 * k, cz - 0.004 + 0.0006 * k), (0.44, 0.0012, 0.62), paper, rot=(0.002 * k, 0.002 * (k % 3 - 1), 0), bevel=0)
    box((cx, 0.873, cz), (0.44, 0.003, 0.62), paper, bevel=0.001)
    box((cx, 0.87, cz + 0.225), (0.40, 0.002, 0.13), mat(month_col, 0.55, scale=30, var=0.12, bump=0.1), bevel=0.001)
    for k in range(13):
        torus((cx - 0.192 + k * 0.032, 0.872, cz + 0.311), 0.014, 0.0028, steel(0.18), rot=(0, R90, 0))
        sph((cx - 0.192 + k * 0.032, 0.87, cz + 0.298), 0.005, mat((0.01, 0.01, 0.012), 0.8, bump=0), (1, 0.2, 1))
    tube([(cx - 0.05, 0.88, cz + 0.325), (cx, 0.87, cz + 0.39), (cx + 0.05, 0.88, cz + 0.325)], 0.0025, steel(0.2), False)
    sph((cx, 0.88, cz + 0.395), 0.012, dark_steel())
    ink = mat((0.025, 0.028, 0.045), 0.6, bump=0)
    for k in range(7): box((cx - 0.18 + k * 0.06, 0.87, cz + 0.12), (0.034, 0.001, 0.01), ink, bevel=0)
    for r in range(6):
        box((cx, 0.8712, cz + 0.105 - r * 0.073), (0.42, 0.0006, 0.0012), mat((0.3, 0.3, 0.32), 0.6, bump=0), bevel=0)
    red = mat((0.55, 0.025, 0.018), 0.4, bump=0)
    rnd = random.Random(4)
    day = 0
    for r in range(5):
        for c in range(7):
            day += 1
            if day > 31: break
            px, pz = cx - 0.18 + c * 0.06, cz + 0.07 - r * 0.073
            text(str(day), (px, 0.8705, pz - 0.002), 0.027, ink, rot=(R90, 0, 0))
            if day <= crossed:
                j = lambda: rnd.uniform(-0.004, 0.004)
                tube([(px - 0.022 + j(), 0.869, pz + 0.022 + j()), (px + j(), 0.869, pz + j()), (px + 0.022 + j(), 0.869, pz - 0.022 + j())], 0.0022, red)
    if circled:
        r, c = divmod(circled - 1, 7)
        px, pz = cx - 0.18 + c * 0.06, cz + 0.07 - r * 0.073
        tube([(px + (0.032 + i * 0.00025) * math.cos(a), 0.868, pz + (0.027 + i * 0.0002) * math.sin(a)) for i, a in enumerate(k / 20 * math.tau * 1.15 + 1.9 for k in range(21))], 0.0026, red)
    box((cx + 0.05, 0.86, cz - 0.4), (0.8, 0.09, 0.025), wood((0.14, 0.065, 0.03), "x", 0.3), bevel=0.006)           # a shelf with a red marker
    cyl((cx + 0.04, 0.84, cz - 0.375), 0.012, 0.14, plastic((0.5, 0.02, 0.015), 0.25), rot=(0, R90, 0.1), v=20)
    cyl((cx + 0.125, 0.832, cz - 0.375), 0.0125, 0.035, plastic((0.02, 0.02, 0.025), 0.3), rot=(0, R90, 0.1), v=20)
    mug(cx - 0.2, 0.86, cz - 0.387, (0.5, 0.47, 0.4))
    K.spot((-0.9, -0.1, 2.3), (0.0, 0.88, 1.32), 32, (1.0, 0.8, 0.55), 52, 0.8)
    K.area((1.3, -0.4, 1.1), (0, 0.9, 1.35), 5, (0.55, 0.68, 1.0), 0.8)


def calendar_crossed():
    _calendar(None, 27, CORAL, 10)
    cam((0.16, -0.5, 1.28), (0.0, 0.9, 1.31), lens=58, fstop=2.0, focus=(0.0, 0.87, 1.27))


def calendar_november():
    _calendar(12, 11, (0.07, 0.12, 0.3), 10)
    cam((-0.17, -0.5, 1.28), (0.0, 0.9, 1.31), lens=58, fstop=2.0, focus=(-0.06, 0.87, 1.35))


def case_file():
    """Shot 13 (low): an investigator's desk: open case file, a typed form with a stamp, clipped photo cards, pen, lamp, mug."""
    sky((0.03, 0.05, 0.1), (0.25, 0.17, 0.13), strength=0.4)
    box((0, 1.4, 1.4), (6, 0.2, 2.8), paint((0.08, 0.13, 0.17)), bevel=0)
    box((0, 0.3, 0.74), (1.8, 0.9, 0.05), wood((0.14, 0.065, 0.03), "x", 0.26), bevel=0.016)
    card = mat((0.45, 0.31, 0.13), 0.72, scale=45, var=0.14, bump=0.25, dist=0.0008)
    top = 0.766
    for sx in (-1, 1):
        box((0.02 + sx * 0.17, 0.3, top + 0.002), (0.335, 0.26, 0.004), card, rot=(0, 0, 0.07), bevel=0.0015)
    box((0.11, 0.436, top + 0.003), (0.09, 0.025, 0.004), card, rot=(0, 0, 0.07), bevel=0.0015)
    ink = mat((0.03, 0.035, 0.06), 0.6, bump=0)
    paper = PAPER_WHITE()
    c, s = math.cos(0.07), math.sin(0.07)

    def at(dx, dy, dz): return (0.02 + dx * c - dy * s, 0.3 + dx * s + dy * c, top + dz)
    rnd = random.Random(13)
    for sx in (-1, 1):
        for k in range(4): box(at(sx * 0.165 + rnd.uniform(-0.004, 0.004), rnd.uniform(-0.004, 0.004), 0.005 + k * 0.0012), (0.29, 0.232, 0.001), paper, rot=(0, 0, 0.07 + rnd.uniform(-0.02, 0.02)), bevel=0)
    for k in range(12):
        w = rnd.uniform(0.15, 0.23)
        box(at(0.165 - 0.115 + w / 2, 0.075 - k * 0.0145, 0.0102), (w, 0.0035, 0.0005), ink, rot=(0, 0, 0.07), bevel=0)
    box(at(0.12, 0.1, 0.0102), (0.15, 0.012, 0.0005), ink, rot=(0, 0, 0.07), bevel=0)
    red = mat((0.5, 0.025, 0.02), 0.5, bump=0)
    for r in (0.034, 0.025): torus(at(0.245, -0.062, 0.0108), r, 0.0016, red)
    box(at(0.245, -0.062, 0.0108), (0.044, 0.008, 0.0005), red, rot=(0, 0, 0.5), bevel=0)
    for i, (dx, dy, a) in enumerate(((-0.21, 0.045, 0.16), (-0.12, -0.045, -0.1))):                                # photo cards, blank silhouettes
        z = 0.012 + i * 0.002
        box(at(dx, dy, z), (0.09, 0.115, 0.0015), mat((0.75, 0.73, 0.68), 0.3, bump=0, coat=0.5), rot=(0, 0, a), bevel=0)
        box(at(dx, dy + 0.006, z + 0.001), (0.076, 0.088, 0.0008), mat((0.18, 0.22, 0.27), 0.4, bump=0, coat=0.5), rot=(0, 0, a), bevel=0)
        p = at(dx, dy + 0.016, z + 0.0018)
        cyl(p, 0.017, 0.0008, ink, v=28)
        cyl(at(dx, dy - 0.022, z + 0.0018), 0.029, 0.0008, ink, v=28)
    tube([at(-0.175, 0.095, 0.012), at(-0.175, 0.135, 0.017), at(-0.16, 0.135, 0.017), at(-0.16, 0.105, 0.017)], 0.0017, steel(0.2))
    tube([at(-0.03, -0.17, 0.007), at(0.12, -0.145, 0.007)], 0.0065, plastic((0.015, 0.015, 0.02), 0.15), False)
    torus(at(-0.03, -0.17, 0.007), 0.007, 0.002, brass(), rot=(0, R90, 0.2))
    lathe([(0.001, 0), (0.034, 0), (0.036, 0.02), (0.016, 0.032), (0.012, 0.06), (0.024, 0.078), (0.022, 0.094), (0.001, 0.1)], wd_or(), (0.44, 0.2, top))
    box((0.46, 0.42, top + 0.012), (0.12, 0.09, 0.024), plastic((0.03, 0.03, 0.035), 0.3), rot=(0, 0, -0.2), bevel=0.008)
    box((0.46, 0.42, top + 0.026), (0.1, 0.07, 0.006), red, rot=(0, 0, -0.2), bevel=0.002)
    mug(-0.47, 0.55, top, (0.06, 0.09, 0.18))
    banker_lamp(0.5, 0.62, top, 1.5)
    z = top
    for k in range(4):
        case_folder(-0.28, 0.63, z, 0.026, ((0.45, 0.31, 0.13), (0.34, 0.17, 0.08), (0.07, 0.14, 0.24))[k % 3], 0.06 * k - 0.1, k)
        z += 0.027
    K.spot((-0.8, -0.2, 2.0), (0.05, 0.3, 0.77), 26, (0.85, 0.9, 1.0), 40, 0.8)
    K.spot((0.55, 0.45, 1.55), (0.1, 0.25, 0.77), 14, (1.0, 0.68, 0.38), 70, 0.8)
    K.haze((0, 0.2, 1.2), (3, 2, 1.8), 0.015, (1.0, 0.8, 0.6), 0.6)
    cam((-0.12, -0.55, 1.5), (0.03, 0.34, 0.78), lens=38, fstop=2.0, focus=(0.08, 0.28, 0.78))


def wd_or(): return wood((0.3, 0.16, 0.07), "x", 0.3)


def folder_stack():
    """Shot 13a (low): a leaning stack of full case folders under a lamp."""
    sky((0.03, 0.05, 0.1), (0.25, 0.17, 0.13), strength=0.4)
    box((0, 1.4, 1.4), (6, 0.2, 2.8), paint((0.08, 0.13, 0.17)), bevel=0)
    box((0, 0.3, 0.74), (1.8, 0.9, 0.05), wood((0.14, 0.065, 0.03), "x", 0.26), bevel=0.016)
    rnd = random.Random(13)
    z = 0.766
    cols = ((0.45, 0.31, 0.13), (0.5, 0.36, 0.17), (0.34, 0.17, 0.08), (0.07, 0.14, 0.24), (0.4, 0.27, 0.12))
    for k in range(12):
        h = 0.026 + rnd.random() * 0.022
        case_folder(0.004 * k * k * 0.2 + rnd.uniform(-0.022, 0.022), 0.3 + rnd.uniform(-0.018, 0.018), z, h, cols[(k * 2 + rnd.randrange(2)) % 5], rnd.uniform(-0.17, 0.17), k)
        z += h + 0.001
    z2 = 0.766
    for k in range(4):
        case_folder(-0.4, 0.5, z2, 0.03, cols[(k + 2) % 5], 0.1 * k - 0.15, 20 + k)
        z2 += 0.031
    mug(0.3, 0.12, 0.766, (0.5, 0.47, 0.4))
    banker_lamp(0.42, 0.52, 0.766, 1.5)
    K.spot((-1.0, -0.3, 2.1), (0.0, 0.3, 1.0), 50, (0.85, 0.9, 1.0), 40, 0.8)
    K.area((0.9, 0.0, 1.4), (0, 0.3, 1.0), 6, (1.0, 0.62, 0.32), 0.4)
    K.haze((0, 0.2, 1.2), (3, 2, 1.8), 0.018, (1.0, 0.8, 0.6), 0.6)
    cam((-0.36, -0.72, 1.34), (0.02, 0.3, 0.98), lens=42, fstop=2.0, focus=(-0.05, 0.2, 1.0))


def notice_board():
    """Shot 09: a police notice board with blank silhouette posters, pins and red string."""
    sky((0.05, 0.07, 0.12), (0.2, 0.2, 0.24), strength=0.3)
    box((0, 1.0, 1.4), (6, 0.2, 2.8), paint((0.1, 0.16, 0.22)), bevel=0)
    frame = wood((0.1, 0.048, 0.022), "x", 0.3)
    box((0, 0.88, 1.4), (1.46, 0.025, 1.06), mat((0.3, 0.17, 0.08), 0.9, scale=60, var=0.4, bump=0.9, dist=0.004), bevel=0.004)
    for sx in (-0.75, 0.75): box((sx, 0.87, 1.4), (0.07, 0.06, 1.12), frame, bevel=0.014)
    for sz in (0.87, 1.93): box((0, 0.87, sz), (1.57, 0.06, 0.07), frame, bevel=0.014)
    ink = mat((0.025, 0.03, 0.045), 0.9, bump=0)
    spots = ((-0.46, 1.62, 0.05), (0.0, 1.66, -0.025), (0.46, 1.6, 0.035), (-0.23, 1.17, -0.05), (0.24, 1.15, 0.045))
    for i, (x, z, r) in enumerate(spots):
        sheet = mat((0.66 - 0.04 * (i % 3), 0.63 - 0.04 * (i % 3), 0.54), 0.85, scale=40, var=0.07, bump=0.2, dist=0.001)
        y = 0.862 - 0.001 * i
        box((x, y, z), (0.33, 0.003, 0.43), sheet, rot=(0, r, 0), bevel=0)
        box((x, y - 0.004, z + 0.165), (0.27, 0.001, 0.05), mat((0.45, 0.03, 0.025) if i < 3 else (0.05, 0.09, 0.18), 0.6, bump=0), rot=(0, r, 0), bevel=0)
        box((x, y - 0.0035, z + 0.025), (0.24, 0.001, 0.2), mat((0.25, 0.28, 0.31), 0.7, bump=0.05), rot=(0, r, 0), bevel=0)
        bust(x, y - 0.0055, z + 0.02, ink, 0.98)
        for k in range(3): box((x - 0.015 * k, y - 0.004, z - 0.115 - k * 0.026), (0.24 - 0.04 * k, 0.001, 0.008), ink, rot=(0, r, 0), bevel=0)
        sph((x, y - 0.018, z + 0.2), 0.014, mat((0.55, 0.02, 0.015), 0.25, coat=1))
    for x, z, w, h, r in ((-0.55, 1.12, 0.17, 0.12, 0.1), (0.57, 1.2, 0.15, 0.2, -0.08), (0.01, 0.98, 0.2, 0.09, 0.03)):
        box((x, 0.864, z), (w, 0.002, h), mat((0.7, 0.56, 0.12), 0.8, bump=0.1), rot=(0, r, 0), bevel=0)
        sph((x, 0.852, z + h / 2 - 0.015), 0.01, mat((0.04, 0.12, 0.4), 0.25, coat=1))
    pins = [(s[0], 0.838, s[1] + 0.2) for s in spots]
    tube([pins[0], pins[3], pins[1], pins[4], pins[2]], 0.0022, mat((0.45, 0.02, 0.015), 0.7, bump=0), False)
    box((0.0, 0.55, 2.25), (1.1, 0.12, 0.07), dark_steel(), bevel=0.02)                                              # picture light
    box((0.0, 0.55, 2.21), (1.0, 0.07, 0.012), emit((1.0, 0.8, 0.55), 6), bevel=0.002)
    K.area((0.0, 0.45, 2.15), (0, 0.9, 1.35), 14, (1.0, 0.8, 0.56), 0.9)
    K.area((-1.4, -0.9, 1.6), (0, 0.9, 1.4), 9, (0.6, 0.72, 1.0), 1.2)
    K.haze((0, 0.2, 1.5), (3, 1.4, 2.2), 0.012, (1.0, 0.88, 0.7), 0.5)
    cam((0.16, -1.2, 1.38), (0.0, 0.88, 1.43), lens=54, fstop=2.2, focus=(0.0, 0.86, 1.45))


def road_map():
    """Shot 08b: a paper road map on a desk: lanes, roads, a river, forests, towns, the border dashed, a pin near it."""
    sky((0.04, 0.05, 0.09), (0.18, 0.15, 0.14), strength=0.25)
    rnd = random.Random(2)
    box((0, 0, -0.045), (4, 4, 0.05), wood((0.08, 0.038, 0.018), "x", 0.32), bevel=0)
    paper = mat((0.55, 0.49, 0.34), 0.85, scale=60, var=0.07, bump=0.3, dist=0.0008)
    box((0, 0, 0.0), (1.1, 1.5, 0.004), paper, bevel=0.0)
    flat = lambda c: mat(c, 0.8, bump=0)
    for k in range(16):
        cx, cy = rnd.uniform(-0.45, 0.45), rnd.uniform(-0.65, 0.65)
        r = rnd.uniform(0.04, 0.12)
        pts = [(cx + r * rnd.uniform(0.6, 1.3) * math.cos(a), cy + r * rnd.uniform(0.6, 1.3) * math.sin(a), 0.0024 + k * 0.00001) for a in (i / 11 * math.tau for i in range(11))]
        K.mesh(pts, [tuple(range(11))], flat((0.2, 0.31, 0.13)))

    def line(pts, rad, m, z):
        tube([(px, py, z) for px, py in pts], rad, m)
    towns = [(-0.1, 0.62), (-0.04, -0.34), (0.3, 0.1), (-0.42, -0.1), (0.36, -0.5), (-0.34, 0.36), (0.2, 0.52), (-0.3, -0.56)]
    lane = flat((0.62, 0.6, 0.52))
    for k in range(60):
        a = rnd.choice(towns)
        b = (a[0] + rnd.uniform(-0.28, 0.28), a[1] + rnd.uniform(-0.28, 0.28))
        mid = ((a[0] + b[0]) / 2 + rnd.uniform(-0.04, 0.04), (a[1] + b[1]) / 2 + rnd.uniform(-0.04, 0.04))
        line([a, mid, b], 0.0017, lane, 0.003)
    line([(-0.55 + 0.1 * k, 0.15 * math.sin(k / 10 * 9) - 0.15 + k / 10 * 0.2) for k in range(12)], 0.009, flat((0.12, 0.27, 0.46)), 0.0015)
    casing = flat((0.12, 0.07, 0.03))
    motorway_pts = [(-0.1, 0.75), (-0.05, 0.4), (-0.12, 0.0), (-0.02, -0.35), (0.05, -0.75)]
    line(motorway_pts, 0.012, casing, -0.002); line(motorway_pts, 0.0075, flat((0.75, 0.34, 0.03)), 0.004)
    for pts in ([(-0.55, -0.1), (-0.2, 0.0), (0.2, -0.05), (0.55, 0.1)], [(0.3, 0.75), (0.2, 0.3), (0.25, -0.2), (0.4, -0.7)], [(-0.5, 0.4), (-0.2, 0.3), (0.2, 0.52), (0.52, 0.45)]):
        line(pts, 0.0065, casing, -0.001); line(pts, 0.004, flat((0.82, 0.75, 0.45)), 0.0042)
    for k in range(30):
        t = k / 29
        box((0.12 + 0.12 * math.sin(t * 6), 0.7 - t * 1.4, 0.0062), (0.01, 0.026, 0.0015), flat((0.4, 0.04, 0.05)), rot=(0, 0, 0.4 * math.cos(t * 6)), bevel=0)
    for x, y in towns:
        for k in range(14):
            box((x + rnd.uniform(-0.028, 0.028), y + rnd.uniform(-0.028, 0.028), 0.0055), (rnd.uniform(0.006, 0.014), rnd.uniform(0.006, 0.012), 0.002), flat((0.22, 0.16, 0.13)), rot=(0, 0, rnd.uniform(0, 1)), bevel=0)
        cyl((x, y, 0.0065), 0.007, 0.002, flat((0.03, 0.03, 0.04)), v=16)
        box((x + 0.045, y + 0.012, 0.0065), (rnd.uniform(0.035, 0.06), 0.008, 0.001), flat((0.05, 0.05, 0.07)), bevel=0)       # name bars, no letters
    crease = flat((0.38, 0.33, 0.22))
    for k in (-2, -1, 0, 1, 2): box((0.0, 0.3 * k, 0.0063), (1.1, 0.0025, 0.0006), crease, bevel=0)
    for k in (-1, 0, 1): box((0.275 * k, 0.0, 0.0063), (0.0025, 1.5, 0.0006), crease, bevel=0)
    px, py = 0.04, -0.28
    torus((px, py, 0.008), 0.05, 0.003, flat((0.5, 0.02, 0.015)))
    cone((px, py, 0.05), 0.002, 0.012, 0.09, steel(0.2), rot=(0, 0, 0), v=12); sph((px, py, 0.108), 0.022, mat((0.6, 0.02, 0.015), 0.2, coat=1.0))
    K.spot((-0.55, -0.35, 0.95), (px, py + 0.05, 0), 18, (1.0, 0.78, 0.5), 66, 0.9)
    K.area((0.9, 0.6, 0.6), (0, 0, 0), 4, (0.55, 0.68, 1.0), 0.5)
    cam((0.06, -0.8, 0.92), (px - 0.02, py + 0.14, 0.0), lens=50, fstop=2.0, focus=(px, py, 0.05))



def _outside(ox, y1):
    """What is beyond the glass: paving, a road, a fence, a parked car, trees against an evening sky."""
    rnd = random.Random(21)
    K.plane((ox, y1 + 31, -0.012), (80, 60), mat((0.045, 0.07, 0.035), 0.9, scale=6, var=0.35, bump=0.4))
    box((ox, y1 + 3.3, -0.03), (6, 6, 0.04), concrete((0.2, 0.2, 0.21)), bevel=0)
    for k in range(6): box((ox, y1 + 0.8 + k, -0.008), (6, 0.012, 0.002), mat((0.04, 0.04, 0.05), 0.8, bump=0), bevel=0)
    box((ox, y1 + 11, -0.025), (30, 7, 0.04), asphalt(0.5), bevel=0)
    for k in range(-24, 25): box((ox + k * 0.45, y1 + 16, 0.9), (0.03, 0.03, 1.8), dark_steel(), bevel=0)
    for h in (0.4, 1.65): box((ox, y1 + 16, h), (22, 0.04, 0.05), dark_steel(), bevel=0)
    hatchback((ox - 1.0, y1 + 11.5, 0), R90, (0.08, 0.1, 0.16), False, name="outcar", wheel_name="pk")
    for x in (-9, -4, 2.5, 7, 12): tree(ox + x, y1 + 22 + rnd.uniform(-2, 2), rnd.uniform(5, 8), rnd, (0.015, 0.035, 0.012))
    lamp_post(ox + 3.4, y1 + 8, 4.5, 1.0, (1.0, 0.65, 0.3), 120, 0.6, -1)


def _window(x_face, side, wy, wz, on, rnd):
    """A sash window: stone surround, dim lit or dark glass, a frame with a cross."""
    frame = mat((0.5, 0.48, 0.43), 0.6, bump=0.05)
    pane = emit((1.0, 0.58, 0.26), rnd.uniform(0.5, 1.3)) if on else mat((0.012, 0.018, 0.03), 0.05, coat=1.0, bump=0)
    box((x_face - side * 0.04, wy, wz), (0.06, 1.0, 1.5), pane, bevel=0)
    fx = x_face - side * 0.085
    for dy in (-0.5, 0.0, 0.5): box((fx, wy + dy, wz), (0.04, 0.07 if dy else 0.045, 1.54), frame, bevel=0.006)
    for dz in (-0.75, 0.12, 0.75): box((fx, wy, wz + dz), (0.04, 1.06, 0.06), frame, bevel=0.006)
    box((x_face - side * 0.13, wy, wz - 0.82), (0.18, 1.2, 0.09), concrete((0.34, 0.33, 0.31)), bevel=0.012)
    box((x_face - side * 0.1, wy, wz + 0.86), (0.12, 1.2, 0.14), concrete((0.34, 0.33, 0.31)), bevel=0.012)

