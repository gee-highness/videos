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
    cam((0.45, 0.4, 1.5), (-0.7, 8.0, 1.1), lens=24, fstop=3.2, focus=(-1.3, 8.0, 1.0))


def cell_door():
    K.flat_world((0.03, 0.04, 0.06), 0.25)
    shell(-2, 2, 0, 3, 2.7, paint((0.5, 0.56, 0.52)), polished((0.22, 0.25, 0.3)), paint((0.6, 0.62, 0.62)))
    steel_door((0, 3, 0), 0, 0.91, 2.04, 0, "left", name="cell", hatch=True, slit=True)
    box((0.62, 2.92, 1.55), (0.12, 0.02, 0.06), plastic((0.9, 0.9, 0.85)), bevel=0.003)                     # blank number plate
    box((-0.2, 2.92, 0.98), (0.3, 0.015, 0.02), steel(0.3), bevel=0.003)
    for y in (0.5,): strip_light(-0.8, 1.6, 2.66, 1.2, 240, COOL, along="y")
    K.area((1.6, 1.6, 1.5), (0.6, 3, 1.4), 40, WARM, 1.0)
    K.point((0, 3.4, 1.55), 22, (1.0, 0.7, 0.35), 0.1)                                                        # light leaking through the slit
    box((0, 2.9, 0.003), (1.4, 0.04, 0.004), mat((0.1, 0.1, 0.1), 0.8, bump=0), bevel=0)
    box((-1.25, 2.96, 1.0), (0.08, 0.05, 2.0), concrete((0.3, 0.3, 0.3)), bevel=0.004)
    K.haze((0, 1.5, 1.35), (4, 3, 2.7), 0.008, (0.85, 0.9, 1.0), 0.4)
    cam((0.45, 0.3, 1.5), (0.0, 3, 1.4), lens=42, fstop=2.8, focus=(0.0, 3, 1.5))


# =====================================================================================================================
# the visiting room (S2) and clothes
# =====================================================================================================================
def _visiting_room(evening=False, chairs="normal"):
    """3.5 x 4.5 m, 2.6 m high. Window on the right wall with a blind, door on the left wall, a table with four chairs."""
    sky((0.12, 0.16, 0.26), (0.45, 0.42, 0.38), strength=0.22) if not evening else sky((0.04, 0.05, 0.1), (0.5, 0.3, 0.2), strength=0.6)
    x0, x1, y0, y1, H = -1.75, 1.75, 0, 4.5, 2.6
    shell(x0, x1, y0, y1, H, paint((0.62, 0.64, 0.58)), mat((0.25, 0.27, 0.3), 0.3, scale=2, var=0.08, bump=0.03, coat=0.4), paint((0.66, 0.67, 0.64)), right=False)
    box((x1 + 0.1, 2.25, 1.3), (0.2, 4.5, 2.6), paint((0.62, 0.64, 0.58)), bevel=0)
    # window in the right wall (opening cut by building the wall around it is not needed: the window is a glowing panel set into the wall face)
    box((x1 - 0.02, 2.9, 1.5), (0.04, 1.3, 1.2), emit((1.0, 0.95, 0.85), 5 if not evening else 1.5), bevel=0)
    for k in range(7): box((x1 - 0.05, 2.9, 0.95 + k * 0.1), (0.03, 1.34, 0.06), plastic((0.8, 0.8, 0.76), 0.5), rot=(0.25, 0, 0), bevel=0.003)   # blind slats
    box((x1 - 0.045, 2.9, 2.15), (0.07, 1.4, 0.06), steel(), bevel=0.004)
    K.area((x1 - 0.3, 2.9, 1.4), (-0.4, 2.8, 0.8), 95 if not evening else 30, DAY if not evening else (1, 0.62, 0.35), 1.4)
    K.area((0, 2.2, H - 0.05), (0, 2.2, 0), 26, (0.95, 0.97, 1.0), 2.0)
    box((0, 2.2, H - 0.025), (1.2, 0.6, 0.04), emit((0.95, 0.97, 1.0), 3), bevel=0.004)
    # door on the left wall
    steel_door((x0, 1.1, 0), yaw=-R90 * -1, w=0.91, h=2.04, open_deg=0, hinge="left", name="visit_door", slit=False)
    box((x0 + 0.06, 1.1, 1.55), (0.02, 0.18, 0.5), glass((0.8, 0.9, 0.95), 0.18), bevel=0)                    # glass slit
    # table with four chairs
    table((0.0, 2.3, 0), (1.2, 0.8))
    if chairs == "normal":
        chair((-0.35, 1.72, 0), 0.0, name="c1"); chair((0.45, 2.88, 0), math.pi, name="c2")
        chair((-0.9, 2.55, 0), -R90 * 0.2 + 0.3, name="c3"); chair((1.0, 1.55, 0), 0.5, name="c4")
    for p in ((-0.3, 2.2), (0.25, 2.45), (0.4, 2.1)): paper_cup((p[0], p[1], 0.75))
    box((0.0, 2.3, 0.766), (0.3, 0.2, 0.004), plastic((0.82, 0.82, 0.78), 0.6), rot=(0, 0, 0.15), bevel=0)           # a sheet of paper
    # wall dressing: clock, camera dome, children's drawing, notice board, waste bin, water jug, toy box, plant
    wall_clock_prop((-0.8, y1 - 0.03, 2.0), 0.16, 1, 30, name="vclock")
    sph((x0 + 0.3, 4.2, H - 0.05), 0.1, mat((0.02, 0.02, 0.025), 0.1, coat=1), (1, 1, 0.8)); box((x0 + 0.3, 4.2, H - 0.02), (0.22, 0.22, 0.03), steel(), bevel=0.005)
    for k, c in enumerate(((0.9, 0.2, 0.15), (0.2, 0.5, 0.8), (0.9, 0.75, 0.15), (0.2, 0.6, 0.3))):                  # a child's drawing: coloured blocks on paper
        pass
    box((0.7, y1 - 0.012, 1.45), (0.5, 0.01, 0.38), plastic((0.92, 0.9, 0.84), 0.7), bevel=0)
    for k, c in enumerate(((0.8, 0.18, 0.12), (0.18, 0.45, 0.75), (0.9, 0.72, 0.15), (0.2, 0.55, 0.28))):
        box((0.55 + k * 0.1, y1 - 0.02, 1.45 + (k % 2) * 0.05), (0.07, 0.006, 0.09), plastic(c, 0.7), rot=(0, 0.1 * k, 0), bevel=0)
    box((-0.2, y1 - 0.02, 1.5), (0.7, 0.02, 0.5), mat((0.55, 0.38, 0.22), 0.8, scale=40, var=0.4, bump=0.8), bevel=0.006)    # cork notice board, blank
    cyl((-1.45, 4.1, 0.2), 0.14, 0.4, plastic((0.2, 0.22, 0.25)), v=20)                                           # bin
    cyl((1.2, 4.1, 0.9), 0.1, 0.3, glass((0.7, 0.85, 0.95), 0.25), v=20); box((1.2, 4.1, 0.38), (0.5, 0.4, 0.76), plastic((0.7, 0.7, 0.68), 0.5), bevel=0.02)   # water cooler
    box((-1.3, 3.8, 0.2), (0.6, 0.4, 0.4), plastic((0.15, 0.4, 0.65), 0.5), bevel=0.03)                              # toy box
    for k, c in enumerate(((0.8, 0.2, 0.15), (0.9, 0.7, 0.15))): sph((-1.3 + k * 0.12, 3.7, 0.46), 0.05, plastic(c, 0.4))
    box((1.55, 0.9, 0.12), (0.2, 0.2, 0.24), mat((0.4, 0.3, 0.2), 0.8), bevel=0.01)                                  # plant pot
    for k in range(6): cone((1.55 + 0.05 * math.sin(k), 0.9 + 0.05 * math.cos(k), 0.4), 0.002, 0.045, 0.34, mat((0.05, 0.2, 0.06), 0.7, bump=0.2), rot=(0.3 * math.sin(k), 0.3 * math.cos(k), 0), v=6)
    K.haze((0, 2.2, 1.3), (3.6, 4.6, 2.6), 0.005, (0.9, 0.92, 1.0), 0.5)


def visiting_room():
    _visiting_room()
    cam((-0.6, -0.1, 1.55), (0.15, 3.0, 0.9), lens=26, fstop=3.0, focus=(0.0, 2.3, 0.75))


def four_chairs():
    _visiting_room()
    cam((0.1, 0.9, 0.95), (0.0, 2.4, 0.55), lens=38, fstop=2.4, focus=(0.0, 2.3, 0.6))


def closed_door():
    _visiting_room()
    cam((1.1, 2.5, 1.3), (-1.75, 1.1, 1.25), lens=40, fstop=2.4, focus=(-1.7, 1.1, 1.3))


def folded_piles():
    """Two piles of folded clothes on the visiting-room table: a grey sweatshirt and a coral top."""
    _visiting_room(chairs="none")
    folded((-0.2, 2.25, 0.75), GREY_HOOD, (0.34, 0.28), 4, 0.1, 3)
    folded((0.28, 2.3, 0.75), CORAL, (0.34, 0.28), 4, -0.12, 5)
    cam((0.04, 0.55, 1.3), (0.04, 2.3, 0.78), lens=38, fstop=2.6, focus=(0.0, 2.27, 0.85))


def chair_with_sweatshirt():
    _visiting_room(chairs="none")
    chair((0.0, 1.7, 0), math.pi, name="solo")
    drape_on_chair((0.0, 1.7, 0), GREY_HOOD, math.pi)
    cam((0.35, 0.1, 1.2), (0.0, 1.7, 0.7), lens=36, fstop=2.4, focus=(0.0, 1.5, 0.75))


def hooded_jacket_on_chair():
    """Shot 01b: a pale hooded jacket folded over the back of a chair."""
    _visiting_room(chairs="none")
    chair((0.1, 1.7, 0), 2.9, name="solo")
    drape_on_chair((0.1, 1.7, 0), PALE_HOOD, 2.9)
    cam((0.45, 0.1, 1.2), (0.1, 1.7, 0.72), lens=36, fstop=2.4, focus=(0.1, 1.5, 0.78))


# =====================================================================================================================
# S3 security lobby and exit
# =====================================================================================================================
def _lobby(door_open=1.0, evening=False):
    """A visitors' lobby 6 x 7 m, 3 m high. Staff desk with monitors on the left, lockers on the right, a sliding glass exit in the back wall.
    Leaves are groups slideL / slideR: door_open 0 = shut, 1 = fully open (0.8 m each way)."""
    sky((0.35, 0.45, 0.6), (1.0, 0.85, 0.65), strength=2.4) if not evening else sky((0.05, 0.07, 0.16), (1.0, 0.5, 0.25), strength=1.2)
    x0, x1, y0, y1, H = -3.0, 3.0, 0, 7.0, 3.0
    stone = mat((0.1, 0.12, 0.17), 0.2, scale=1.6, var=0.12, bump=0.04, coat=0.45)
    shell(x0, x1, y0, y1, H, paint((0.55, 0.6, 0.64)), stone, paint((0.7, 0.72, 0.74)), back=False)
    # back wall with a 1.8 m opening centred at x=1.0, outside beyond it
    ox, ow = 1.0, 1.8
    wall = paint((0.55, 0.6, 0.64))
    box(((x0 + ox - ow / 2) / 2 - 0.0, y1 + 0.15, H / 2), (ox - ow / 2 - x0 + 0.0, 0.3, H), wall, bevel=0)
    box(((x1 + ox + ow / 2) / 2, y1 + 0.15, H / 2), (x1 - ox - ow / 2, 0.3, H), wall, bevel=0)
    box((ox, y1 + 0.15, 2.2 + (H - 2.2) / 2), (ow, 0.3, H - 2.2), wall, bevel=0)
    fr = steel(0.3)
    for sx in (-1, 1): box((ox + sx * (ow / 2 + 0.03), y1, 1.1), (0.06, 0.2, 2.2), fr, bevel=0.005)
    box((ox, y1, 2.23), (ow + 0.12, 0.2, 0.06), fr, bevel=0.005)
    for nm, sgn in (("slideL", -1), ("slideR", 1)):
        g = group(nm, (ox + sgn * ow / 4, y1 - 0.04, 0))
        parts = [box((ox + sgn * ow / 4, y1 - 0.04, 1.08), (ow / 2 - 0.02, 0.04, 2.14), glass((0.85, 0.95, 1.0), 0.14), bevel=0),
                 box((ox + sgn * ow / 4, y1 - 0.04, 2.13), (ow / 2 - 0.02, 0.06, 0.06), steel(), bevel=0.004),
                 box((ox + sgn * ow / 4, y1 - 0.04, 0.03), (ow / 2 - 0.02, 0.06, 0.06), steel(), bevel=0.004),
                 box((ox + sgn * (ow / 4 - sgn * (ow / 4 - 0.02)), y1 - 0.04, 1.08), (0.05, 0.06, 2.14), steel(), bevel=0.004)]
        adopt(g, *parts); g.location.x += sgn * 0.8 * door_open
    # outside: bright winter-afternoon ground, a car park, a hedge, soft light pouring in
    K.plane((ox, y1 + 25, -0.01), (80, 60), mat((0.25, 0.27, 0.22), 0.9, scale=6, var=0.2, bump=0.3))
    K.plane((ox, y1 + 10, -0.005), (6, 20), asphalt(0.0))
    box((ox + 6, y1 + 12, 0.5), (0.6, 18, 1.0), mat((0.03, 0.08, 0.03), 0.9, scale=14, var=0.4, bump=0.7), bevel=0.1)
    K.area((ox, y1 + 2.5, 1.6), (ox, y1 - 3, 0.5), 900 if not evening else 300, DAY if not evening else (1.0, 0.6, 0.3), 2.4)
    # ceiling lights
    for yy in (1.5, 3.5, 5.5):
        strip_light(-1.0, yy, H - 0.03, 2.0, 90, COOL, along="x")
    # staff desk along the left wall, monitors turned toward the exit
    box((-2.35, 4.0, 0.52), (0.8, 3.2, 1.04), mat((0.18, 0.2, 0.25), 0.4, scale=3, var=0.1, bump=0.05, coat=0.2), bevel=0.02)
    box((-2.3, 4.0, 1.06), (0.95, 3.3, 0.05), mat((0.7, 0.7, 0.68), 0.35, scale=3, var=0.06, coat=0.3), bevel=0.01)
    for i, c in enumerate(((0.2, 0.75, 0.95), (0.25, 0.8, 0.5), (0.2, 0.75, 0.95), (0.9, 0.7, 0.3))):
        monitor((-2.45, 2.9 + i * 0.7, 1.09), 0.36, 0.22, c, 2.4, yaw=R90 - 0.35 * (1 - i / 3), bars=2, seed=i)
    box((-2.15, 4.9, 1.1), (0.16, 0.16, 0.06), plastic((0.1, 0.1, 0.12)), bevel=0.01)                          # badge reader
    box((-2.1, 3.1, 1.11), (0.24, 0.18, 0.03), plastic((0.7, 0.2, 0.15)), bevel=0.006)                         # tray
    cyl((-2.3, 5.4, 1.17), 0.04, 0.12, plastic((0.15, 0.15, 0.17)), v=14)                                       # pen pot
    wall_clock_prop((-2.95 + 0.03, 4.0, 2.3), 0.22, 1, 30, name="lobbyclock") if False else None
    # lockers along the right wall, a bench, floor mat, plant, exit sign, ceiling cameras
    for i in range(8):
        box((2.9, 1.2 + i * 0.5, 1.0), (0.4, 0.46, 1.8), mat((0.2, 0.3, 0.42), 0.4, scale=8, var=0.1, bump=0.05, coat=0.2), bevel=0.01)
        box((2.69, 1.2 + i * 0.5, 1.1), (0.01, 0.1, 0.03), steel(0.3), bevel=0)
    box((1.9, 2.0, 0.22), (1.2, 0.4, 0.04), steel(), bevel=0.004)
    for sx in (-0.5, 0.5): box((1.9 + sx, 2.0, 0.11), (0.05, 0.36, 0.22), steel(), bevel=0.003)
    box((ox, y1 - 1.1, 0.008), (2.0, 1.2, 0.012), fabric((0.1, 0.1, 0.12)), bevel=0.002)                       # entrance mat
    cyl((0.0, 6.4, 0.22), 0.18, 0.44, mat((0.4, 0.3, 0.2), 0.8), v=16)
    for k in range(7): cone((0.0 + 0.1 * math.sin(k), 6.4 + 0.1 * math.cos(k), 0.75), 0.003, 0.08, 0.6, mat((0.05, 0.22, 0.07), 0.7, bump=0.2), rot=(0.4 * math.sin(k), 0.4 * math.cos(k), 0), v=6)
    box((ox, y1 - 0.2, 2.45), (0.5, 0.03, 0.18), emit((0.1, 0.9, 0.4), 3.5), bevel=0.003)
    for p in ((0.0, 0.0, 2.5), (-1.0, 2.0, 0), (1.5, 5.5, 0)):
        pass
    sph((-0.5, 3.0, H - 0.02), 0.09, mat((0.02, 0.02, 0.025), 0.1, coat=1), (1, 1, 0.8)); box((-0.5, 3.0, H - 0.02), (0.22, 0.22, 0.03), steel(), bevel=0.005)
    box((-1.2, 0.3, 0.7), (0.5, 0.05, 0.9), steel(0.3), bevel=0.005)                                              # info stand, no text
    K.haze((0, 3.5, 1.5), (6.4, 7.4, 3.0), 0.006, (1.0, 0.95, 0.85), 0.55)


def security_desk():
    _lobby(door_open=0.0)
    cam((0.7, 0.3, 1.45), (-0.4, 4.2, 1.1), lens=27, fstop=3.0, focus=(-2.2, 4.0, 1.1))


def clock_1330():
    """Shot 06a: a wall clock at half past one, the second hand sweeping."""
    sky((0.1, 0.12, 0.18), (0.4, 0.4, 0.45), strength=0.4)
    box((0, 1.0, 1.5), (4, 0.2, 3), paint((0.52, 0.58, 0.62)), bevel=0)
    wall_clock_prop((0.0, 0.88, 1.6), 0.24, 1, 30, second=0.0, name="clk")
    K.area((-1.2, -1.0, 2.6), (0, 0.9, 1.5), 70, COOL, 1.2)
    K.area((1.6, -0.8, 1.0), (0, 0.9, 1.5), 30, WARM, 0.8)
    for i, (px, pz) in enumerate(((-2.0, 2.4), (1.8, 2.2), (-1.6, 0.6), (2.2, 0.8), (0.3, 2.9))):
        sph((px, 6.0 + i, pz), 0.18, emit((0.9, 0.95, 1.0), 12))                                                   # distant tubes as soft bokeh
    cam((0.0, -0.9, 1.6), (0.0, 0.9, 1.6), lens=70, fstop=2.0, focus=(0.0, 0.86, 1.6))


def jackets_on_hooks(evening=False):
    x0, x1 = -2.0, 2.0
    if evening:
        sky((0.05, 0.07, 0.16), (1.0, 0.5, 0.25), strength=1.0)
    else:
        sky((0.1, 0.12, 0.18), (0.4, 0.4, 0.45), strength=0.35)
    box((0, 1.0, 1.4), (6, 0.2, 2.8), paint((0.2, 0.3, 0.36)) if not evening else paint((0.4, 0.3, 0.26)), bevel=0)
    box((0, 0.5, -0.1), (8, 5, 0.2), polished((0.22, 0.24, 0.28)), bevel=0)
    box((0.0, 0.88, 1.75), (2.0, 0.04, 0.1), steel(0.3), bevel=0.01)                                                 # hook rail
    xs = (-0.55, 0.0, 0.55)
    for hx in xs:
        box((hx, 0.84, 1.72), (0.03, 0.06, 0.08), steel(0.25), bevel=0.005)
        sph((hx, 0.8, 1.68), 0.018, steel(0.25))
    hoodie((-0.55, 0.74, 1.72), PALE_HOOD, 0.0, name="jacketA")
    hoodie((0.55, 0.74, 1.72), PALE_HOOD, 0.0, name="jacketB")
    box((0, 0.5, 0.25), (1.6, 0.4, 0.05), pale_wood(), bevel=0.01)                                                    # bench under the rail
    for hx in (-0.7, 0.7): box((hx, 0.5, 0.12), (0.06, 0.36, 0.25), steel(0.4), bevel=0.004)
    box((0.9, 0.8, 0.15), (0.3, 0.2, 0.3), plastic((0.12, 0.2, 0.34)), bevel=0.01)                                    # shoe tray
    if evening:                                                                                                     # an open door to the right, low warm sun pouring in
        K.area((3.0, -0.5, 1.1), (-0.5, 0.8, 1.1), 900, (1.0, 0.58, 0.28), 1.5)
        box((2.04, 0.8, 1.25), (0.04, 1.2, 2.3), emit((1.0, 0.7, 0.4), 8), bevel=0)
        K.area((-1.5, -1.5, 1.8), (0, 0.8, 1.2), 20, COOL, 1.5)
    else:
        K.area((-1.2, -1.5, 2.4), (0, 0.8, 1.2), 160, COOL, 1.4)
        K.area((1.8, -1.2, 1.0), (0, 0.8, 1.2), 25, WARM, 0.6)
    K.haze((0, 0.0, 1.4), (6, 5, 2.8), 0.006, (0.9, 0.92, 1.0), 0.5)


def two_jackets():
    jackets_on_hooks(False)
    cam((0.0, -1.9, 1.35), (0.0, 0.8, 1.2), lens=38, fstop=2.4, focus=(0.0, 0.76, 1.2))


def jackets_evening():
    jackets_on_hooks(True)
    cam((0.2, -2.1, 1.3), (0.0, 0.8, 1.2), lens=34, fstop=2.4, focus=(0.0, 0.76, 1.2))


def exit_door_opening():
    _lobby(door_open=0.25)
    cam((1.0, 0.9, 1.35), (1.0, 7.0, 1.2), lens=30, fstop=3.2, focus=(1.0, 7.0, 1.2))


def empty_doorway():
    """Shot 02: a dim passage and an empty doorway with daylight beyond it."""
    sky((0.45, 0.58, 0.8), (1.0, 0.9, 0.78), strength=2.0)
    shell(-1.5, 1.5, 0, 5, 2.6, paint((0.38, 0.42, 0.44)), polished((0.15, 0.17, 0.2)), paint((0.45, 0.47, 0.5)), back=False)
    wall = paint((0.38, 0.42, 0.44))
    box((-1.0, 5.15, 1.3), (1.7, 0.3, 2.6), wall, bevel=0); box((1.0, 5.15, 1.3), (1.7, 0.3, 2.6), wall, bevel=0); box((0, 5.15, 2.4), (0.6, 0.3, 0.4), wall, bevel=0)
    for sx in (-1, 1): box((sx * 0.4, 5.0, 1.1), (0.06, 0.2, 2.2), dark_steel(), bevel=0.005)
    box((0, 5.0, 2.22), (0.86, 0.2, 0.06), dark_steel(), bevel=0.005)
    K.plane((0, 20, -0.01), (80, 60), mat((0.2, 0.26, 0.15), 0.9, scale=5, var=0.3, bump=0.4))
    box((0, 13, 0.01), (6, 20, 0.02), asphalt(0.0), bevel=0)
    for x in (-8, -3, 5, 10): tree(x, 24, 8, random.Random(x))
    K.area((0, 6.0, 1.3), (0, 2, 0.6), 700, DAY, 1.4)
    K.area((0, 1.5, 2.5), (0, 3, 0), 12, COOL, 1.5)
    box((0, 0.15, 0.005), (0.9, 0.7, 0.01), fabric((0.1, 0.1, 0.12)), bevel=0)
    K.haze((0, 3.0, 1.3), (3.0, 6, 2.6), 0.012, (1.0, 0.95, 0.85), 0.7)
    cam((0.0, 0.3, 0.9), (0.0, 5.0, 1.1), lens=27, fstop=3.5, focus=(0.0, 5.0, 1.1))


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
        for k in range(4):                                                                                     # floor-plan strokes
            box((sx - 0.4 + rnd.uniform(0, 0.5), 5.375, sz - 0.25 + k * 0.17), (rnd.uniform(0.3, 0.7), 0.004, 0.012), emit((0.02, 0.06, 0.1), 3), bevel=0)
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
    office_chair((chair_pos[0], chair_pos[1], 0), chair_yaw, name="guard_chair")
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
    _dusk_sky(0.9)
    rnd = random.Random(8)
    K.plane((0, 120, -0.003), (300, 500), mat((0.03, 0.05, 0.03), 0.9, scale=4, var=0.4, bump=0.6))
    box((0, 120, -0.02), (10.5 + 6, 520, 0.04), asphalt(1.0), bevel=0)
    box((0, 120, -0.015), (10.5, 520, 0.04), asphalt(1.0), bevel=0)
    for x in (-5.25, 5.25): box((x, 120, 0.003), (0.15, 520, 0.006), mat((0.85, 0.85, 0.85), 0.5, bump=0), bevel=0)      # edge lines
    for x in (-1.75, 1.75):
        for k in range(60): box((x, 4 + k * 9, 0.004), (0.12, 3.5, 0.006), mat((0.85, 0.85, 0.85), 0.5, bump=0), bevel=0)  # lane dashes
    for sx in (-1, 1):                                                                                            # guard rails and posts
        box((sx * 6.9, 120, 0.6), (0.06, 520, 0.3), steel(0.4), bevel=0.01)
        for k in range(100): box((sx * 6.9, 2 + k * 5, 0.35), (0.07, 0.1, 0.7), dark_steel(), bevel=0.004)
    for k, y in enumerate(range(8, 300, 38)):                                                                     # sodium lamps
        lamp_post(-7.5, y, 9.0, 1.0 if y < 200 else 0.6, (1.0, 0.6, 0.25), 500, 1.6, 1)
        lamp_post(7.5, y + 19, 9.0, 1.0 if y < 200 else 0.6, (1.0, 0.6, 0.25), 500, 1.6, -1)
    for k in range(30):
        tree(rnd.choice((-1, 1)) * rnd.uniform(11, 40), rnd.uniform(5, 240), rnd.uniform(5, 11), rnd, (0.015, 0.025, 0.012))
    for x, h, w in ((-90, 22, 80), (-30, 30, 90), (60, 26, 100), (130, 34, 90)):                                  # distant dark hills
        sph((x, 330, 0), w, mat((0.015, 0.02, 0.03), 0.95), (1.8, 1, h / w))
    box((12, 62, 5.3), (0.25, 0.3, 10.6), dark_steel(), bevel=0.01); box((-12, 62, 5.3), (0.25, 0.3, 10.6), dark_steel(), bevel=0.01)
    box((0, 62, 10.0), (24, 0.3, 0.35), dark_steel(), bevel=0.01)
    box((-2.5, 61.8, 8.6), (4.2, 0.1, 2.0), mat((0.02, 0.28, 0.14), 0.4, scale=20, var=0.1, bump=0.05), bevel=0.02)     # blank green gantry sign
    box((4.5, 61.8, 8.6), (4.2, 0.1, 2.0), mat((0.02, 0.28, 0.14), 0.4, scale=20, var=0.1, bump=0.05), bevel=0.02)
    hatchback((-1.75 + 0.0, 8.0, 0), 0.0, (0.38, 0.06, 0.06), True, name="car")
    K.area((0, 0, 14), (0, 40, 0), 80, (1.0, 0.6, 0.35), 20)
    K.haze((0, 60, 6), (30, 140, 14), 0.0022, (1.0, 0.7, 0.55), 0.7)
    cam((0.6, -5.8, 1.9), (-1.2, 14, 1.2), lens=60, fstop=3.2, focus=(-1.75, 8.0, 1.0))


def _terraces(side, y0, y1, rnd, dusk=True, lit=0.5):
    """A row of terraced town houses: brick or render, three storeys, shuttered windows, doors, steps, chimneys."""
    x_face = side * 6.2
    y = y0
    pal = ((0.34, 0.15, 0.1), (0.5, 0.4, 0.3), (0.45, 0.45, 0.4), (0.28, 0.28, 0.32), (0.55, 0.45, 0.35))
    i = 0
    while y < y1:
        w = rnd.choice((4.8, 5.4, 6.0)); h = rnd.choice((9.0, 9.6, 10.2)); c = pal[i % len(pal)]
        wm = brick(c) if i % 2 == 0 else paint(c)
        box((side * 10.0, y + w / 2, h / 2), (7.6, w - 0.04, h), wm, bevel=0.03)
        box((x_face - side * 0.02, y + w / 2, 0.2), (0.4, w - 0.04, 0.4), concrete((0.3, 0.3, 0.3)), bevel=0.01)
        box((side * 10.0, y + w / 2, h + 0.5), (7.7, w - 0.04, 1.0), mat((0.07, 0.07, 0.09), 0.5, scale=10, var=0.2, bump=0.4), rot=(0, 0, 0), bevel=0.02)     # slate roof
        box((side * 10.0, y + w / 2 + rnd.uniform(-1, 1), h + 1.4), (0.6, 0.6, 1.2), brick((0.3, 0.12, 0.08)), bevel=0.02)
        for fl in range(3):
            for wi in (-1, 1):
                if fl == 0 and wi == 0: continue
                wz = 1.7 + fl * 3.0
                on = rnd.random() < lit
                wx = y + w / 2 + wi * w * 0.27
                box((x_face - side * 0.04, wx, wz), (0.08, 1.0, 1.5), emit((1.0, 0.7, 0.38), 3.5) if on else glass((0.08, 0.1, 0.14), 0.7, 0.05), bevel=0)
                box((x_face - side * 0.06, wx, wz), (0.12, 1.12, 1.62), mat((0.8, 0.8, 0.78), 0.6, bump=0.05), bevel=0.01) if False else None
                for sy in (-1, 1): box((x_face - side * 0.1, wx + sy * 0.62, wz), (0.08, 0.26, 1.5), door_paint((0.15, 0.25, 0.18)), bevel=0.01)     # shutters
        dz = y + w / 2
        box((x_face - side * 0.06, dz, 1.1), (0.1, 1.0, 2.2), door_paint(rnd.choice(((0.4, 0.08, 0.06), (0.1, 0.2, 0.35), (0.06, 0.2, 0.1)))), bevel=0.01)
        sph((x_face - side * 0.12, dz + 0.35, 1.05), 0.03, brass())
        if rnd.random() < 0.6: K.point((x_face - side * 0.4, dz, 2.5), 90, (1.0, 0.7, 0.4), 0.1)
        y += w; i += 1


def _street(dusk=True, car="hatch", van=False):
    if dusk:
        _dusk_sky(0.7)
    else:
        sky((0.25, 0.3, 0.5), (1.0, 0.7, 0.6), (0.02, 0.02, 0.03), 0.9, 0.6)
    rnd = random.Random(12)
    box((0, 40, -0.05), (12.4, 120, 0.1), asphalt(0.7), bevel=0)
    for sx in (-1, 1):
        box((sx * 5.1, 40, 0.0), (2.0, 120, 0.15), concrete((0.28, 0.28, 0.3)), bevel=0.01)
        box((sx * 4.05, 40, 0.0), (0.2, 120, 0.2), concrete((0.4, 0.4, 0.42)), bevel=0.02)                              # kerb
        _terraces(sx, -6, 100, rnd, dusk, 0.5)
    for k in range(12): box((rnd.uniform(-3, 3), 4 + k * 8, 0.001), (rnd.uniform(1, 2.5), rnd.uniform(0.2, 0.8), 0.003), mat((0.03, 0.03, 0.035), 0.3, bump=0), rot=(0, 0, rnd.uniform(0, 3)), bevel=0)
    for y in (10, 38, 66): lamp_post(-4.4, y, 6.0, 1.0, (1.0, 0.65, 0.3), 280, 0.9, 1)
    for y in (24, 52, 80): lamp_post(4.4, y, 6.0, 1.0, (1.0, 0.65, 0.3), 280, 0.9, -1)
    if car == "hatch":
        g = hatchback((-2.6, 15, 0), math.radians(8), (0.38, 0.06, 0.06), False, name="parked")
        d = group("ajar", (-1.78, 14.2, 0.0))
        dr = box((-1.78, 15.2, 0.9), (0.04, 1.0, 0.8), mat((0.38, 0.06, 0.06), 0.28, coat=1.0), bevel=0.01)
        adopt(d, dr); d.rotation_euler.z = 0.0
        d.rotation_euler.z = math.radians(-35)
    if van:
        v = group("van", (-2.4, 14, 0))
        parts = [box((-2.4, 14, 1.2), (2.0, 5.2, 1.7), plastic((0.88, 0.9, 0.92), 0.35), bevel=0.08), box((-2.4, 12.0, 0.95), (2.02, 0.2, 0.7), plastic((0.88, 0.9, 0.92)), bevel=0.05),
                 box((-2.4, 14, 1.0), (2.04, 5.0, 0.18), plastic((0.1, 0.25, 0.7), 0.4), bevel=0.02), box((-2.4, 14, 1.85), (1.8, 0.3, 0.1), emit((0.08, 0.12, 0.4), 0.3), bevel=0.02),
                 box((-2.4, 11.4, 1.5), (1.8, 0.05, 0.7), glass((0.05, 0.07, 0.09), 0.5, 0.05), bevel=0.01), box((-2.4, 11.37, 0.55), (1.9, 0.08, 0.3), rubber(), bevel=0.03)]
        for sx in (-1, 1):
            for sy in (-1.5, 1.6):
                parts.append(cyl((-2.4 + sx * 0.95, 14 + sy, 0.38), 0.38, 0.22, rubber(), rot=(0, R90, 0), v=24))
        adopt(v, *parts)
    K.area((0, 12, 18), (0, 40, 0), 60, (0.9, 0.5, 0.4), 18)
    K.haze((0, 40, 5), (12, 90, 12), 0.006, (0.9, 0.75, 0.65), 0.6)


def abandoned_car():
    _street(True, "hatch")
    cam((1.6, 3.5, 1.35), (-2.4, 14.5, 1.0), lens=38, fstop=2.8, focus=(-2.5, 15, 0.9))


def dawn_van():
    _street(False, None, True)
    cam((1.8, 1.5, 1.5), (-2.4, 14, 1.3), lens=38, fstop=2.8, focus=(-2.4, 14, 1.2))


def prison_gate():
    """Shot 07 (low): a prison perimeter wall and gate at dusk; a hatchback waiting outside, engine running."""
    _dusk_sky(0.9)
    K.plane((0, 40, -0.003), (300, 200, ), asphalt(0.4))
    box((0, 30, 2.5), (60, 0.8, 5.0), concrete((0.3, 0.3, 0.32)), bevel=0.04)
    box((0, 29.55, 2.2), (6.0, 0.3, 4.4), mat((0.14, 0.2, 0.3), 0.45, scale=6, var=0.08, bump=0.1, coat=0.2), bevel=0.02)     # sliding gate
    for k in range(7): box((-2.5 + k * 0.83, 29.38, 2.2), (0.04, 0.05, 4.2), dark_steel(), bevel=0.004)
    box((10, 29.0, 1.6), (3.2, 2.4, 3.2), concrete((0.34, 0.34, 0.36)), bevel=0.03)                                           # guard post
    box((10, 27.7, 1.9), (2.2, 0.06, 1.0), emit((1.0, 0.75, 0.4), 3.5), bevel=0)
    for x in (-14, -5, 5, 14): lamp_post(x, 24, 8.0, 1.0, (1.0, 0.6, 0.28), 700, 1.2, 1 if x > 0 else -1)
    for k in range(5): box((-20 + k * 10, 31.5, 6.2), (0.3, 0.3, 2.4), dark_steel(), bevel=0.01)
    hatchback((-1.0, 15, 0), math.radians(185), (0.38, 0.06, 0.06), True, name="car")
    K.area((0, 6, 12), (0, 28, 1), 120, (1.0, 0.6, 0.35), 15)
    K.haze((0, 20, 4), (50, 40, 9), 0.006, (0.9, 0.8, 0.75), 0.6)
    cam((6.0, -4.0, 1.6), (-0.5, 18.0, 1.4), lens=60, fstop=3.2, focus=(-1, 15, 1.0))


def car_rear_silhouettes():
    """Shot 07a (low): the hatchback from the rear three-quarter, headrests visible through the dark glass."""
    _dusk_sky(0.6)
    K.plane((0, 20, -0.003), (200, 200), asphalt(0.6))
    hatchback((0.0, 12.0, 0), math.radians(160), (0.38, 0.06, 0.06), True, name="car")
    K.area((-4, 4, 6), (0, 12, 1), 160, (0.7, 0.8, 1.0), 4)
    K.area((5, 18, 4), (0, 12, 1), 80, (1.0, 0.6, 0.3), 3)
    for x in (-3, 3, 7): lamp_post(x, 22, 8.0, 1.0, (1.0, 0.6, 0.28), 500, 1.0, 1)
    K.haze((0, 12, 2), (14, 14, 5), 0.01, (0.9, 0.85, 0.8), 0.6)
    cam((-2.8, 6.5, 1.5), (0.3, 12.0, 1.1), lens=70, fstop=2.4, focus=(0.0, 10.5, 1.1))


def prison_aerial():
    """Shot 10: a modern prison complex at dusk, many lit blocks, perimeter wall, towers, car park. 150 x 300 m, seen from the south."""
    sky((0.05, 0.08, 0.2), (0.95, 0.45, 0.22), (0.01, 0.01, 0.015), 1.5, 0.55)
    rnd = random.Random(10)
    K.plane((0, 0, -0.01), (1200, 1200), mat((0.03, 0.045, 0.03), 0.95, scale=3, var=0.3, bump=0.5))
    box((0, 10, 0.0), (150, 290, 0.1), concrete((0.2, 0.2, 0.22)), bevel=0)                                      # the compound's paving
    for i in range(8):
        cx, cy = -32 + (i % 2) * 64, -85 + (i // 2) * 62
        box((cx, cy, 6.5), (46, 14, 13), concrete((0.38, 0.38, 0.42)), bevel=0.2)
        for fl in range(4):
            for k in range(8):
                if rnd.random() < 0.82: box((cx - 19 + k * 5.4, cy - 7.06, 2.5 + fl * 3.0), (3.0, 0.1, 1.0), emit((1.0, 0.74, 0.42), 7), bevel=0)
        box((cx, cy + 2, 13.3), (42, 8, 0.6), dark_steel(), bevel=0.05)
        box((cx, cy - 14.5, 0.07), (42, 12, 0.04), mat((0.07, 0.14, 0.07), 0.9, scale=3, var=0.3, bump=0.4), bevel=0)    # a lawn courtyard
        box((cx, cy + 12, 0.06), (46, 5, 0.04), concrete((0.45, 0.45, 0.47)), bevel=0)
    for sx in (-1, 1): box((sx * 75, 10, 2.5), (1.2, 290, 5), concrete((0.4, 0.4, 0.42)), bevel=0.05)
    for sy in (-1, 1): box((0, 10 + sy * 145, 2.5), (150, 1.2, 5), concrete((0.4, 0.4, 0.42)), bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tx, ty = sx * 75, 10 + sy * 145
            box((tx, ty, 6), (5, 5, 12), concrete((0.34, 0.34, 0.38)), bevel=0.1); box((tx, ty, 12.4), (6.6, 6.6, 2.0), emit((1.0, 0.8, 0.5), 5), bevel=0.1)
            K.spot((tx, ty, 12), (tx - sx * 30, ty - sy * 40, 0), 60000, (1.0, 0.95, 0.85), 35, 0.5)
    box((0, -150, 4), (44, 8, 8), concrete((0.38, 0.38, 0.42)), bevel=0.1)                                       # entrance building
    box((0, -154.1, 3.2), (40, 0.1, 2.0), emit((1.0, 0.8, 0.5), 6), bevel=0)
    for k in range(48): box((-45 + (k % 24) * 4, -185 - (k // 24) * 7, 0.7), (2.2, 4.4, 1.4), plastic(rnd.choice(((0.1, 0.1, 0.12), (0.3, 0.3, 0.32), (0.4, 0.05, 0.05), (0.05, 0.1, 0.2)))), bevel=0.2)  # car park
    box((0, -190, 0.0), (120, 26, 0.12), asphalt(0.3), bevel=0)
    for k in range(6): K.point((-50 + k * 20, -178, 7.5), 5000, (1.0, 0.65, 0.3), 0.3)
    for k in range(6): box((-50 + k * 20, -178, 7.6), (0.5, 0.5, 0.2), emit((1.0, 0.65, 0.3), 14), bevel=0)
    K.area((0, 0, 140), (0, 0, 0), 70000, (0.6, 0.7, 1.0), 300)
    K.haze((0, 0, 14), (320, 420, 30), 0.0012, (0.9, 0.75, 0.7), 0.6)
    cam((0, -330, 175), (0, 5, 0), lens=36, fstop=22, focus=(0, 5, 0))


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
    """Shot 03: a judge's bench in a panelled courtroom, no people. Gavel, closed folder, blank nameplate, microphone."""
    sky((0.05, 0.06, 0.1), (0.2, 0.15, 0.1), strength=0.4)
    wd = dark_wood()
    box((0, 6.0, 2.0), (10, 0.3, 4), wood((0.12, 0.055, 0.025), "z", 0.3), bevel=0)
    for k in range(11): box((-4.5 + k * 0.9, 5.82, 1.8), (0.06, 0.06, 3.4), wd, bevel=0.008)
    box((0, 5.0, 0.0), (11, 9, 0.2), mat((0.08, 0.04, 0.025), 0.35, scale=3, var=0.3, bump=0.05, coat=0.4), bevel=0)
    box((0, 5.6, 0.8), (3.8, 1.5, 1.6), wd, bevel=0.03)                                                             # the raised bench
    for k in range(4):
        box((-1.35 + k * 0.9, 4.84, 0.7), (0.7, 0.04, 1.1), wood((0.14, 0.065, 0.03), "x", 0.35), bevel=0.01)
        box((-1.35 + k * 0.9, 4.81, 0.7), (0.5, 0.02, 0.9), wd, bevel=0.01)
    box((0, 5.3, 1.64), (4.0, 1.9, 0.08), wood((0.16, 0.07, 0.03), "x", 0.25), bevel=0.012)                             # top
    box((0, 6.2, 1.0), (1.2, 0.7, 0.1), fabric((0.07, 0.02, 0.02)), bevel=0.04)                                         # judge's chair, empty
    box((0, 6.35, 1.6), (1.1, 0.12, 1.2), fabric((0.07, 0.02, 0.02)), bevel=0.06)
    cyl((0.7, 4.95, 1.74), 0.05, 0.1, wd, v=20)                                                                         # gavel block
    cyl((0.7, 4.95, 1.82), 0.035, 0.1, wood((0.3, 0.16, 0.07), "x", 0.3), rot=(0, R90, 0.4), v=20)
    cyl((0.84, 4.88, 1.84), 0.01, 0.2, wood((0.3, 0.16, 0.07), "x", 0.3), rot=(0, R90, 0.4 + R90), v=12)
    box((-0.3, 5.0, 1.7), (0.34, 0.24, 0.05), mat((0.35, 0.05, 0.05), 0.5, scale=40, var=0.2, bump=0.3), rot=(0, 0, 0.2), bevel=0.01)    # closed folder
    box((-0.3, 5.0, 1.74), (0.3, 0.2, 0.02), PAPER_WHITE(), rot=(0, 0, 0.2), bevel=0.004)
    box((0.0, 4.82, 1.72), (0.5, 0.05, 0.08), brass(), bevel=0.01)                                                      # blank nameplate
    tube([(-1.0, 5.2, 1.7), (-1.0, 5.2, 2.0), (-0.9, 5.1, 2.1)], 0.01, dark_steel(), False)
    sph((-0.9, 5.1, 2.12), 0.03, dark_steel())
    cyl((1.3, 5.2, 1.82), 0.06, 0.22, glass((0.7, 0.85, 0.95), 0.2), v=20); cyl((1.3, 5.2, 1.76), 0.06, 0.1, plastic((0.2, 0.4, 0.6)), v=20)   # water carafe
    banker_lamp(-1.5, 5.4, 1.68, 1.0)
    K.spot((0, 2.0, 5.5), (0, 5.0, 1.7), 2600, (1.0, 0.72, 0.42), 36, 0.6)
    K.area((-5, 2, 3.5), (0, 5.5, 1.5), 90, (0.5, 0.65, 1.0), 3)
    K.area((5, 2, 3.5), (0, 5.5, 1.5), 40, (1.0, 0.7, 0.4), 3)
    K.haze((0, 4.0, 2.0), (10, 8, 4), 0.01, (1.0, 0.85, 0.65), 0.6)
    cam((0.2, 1.6, 2.35), (0.0, 5.0, 1.55), lens=36, fstop=2.8, focus=(0.0, 4.9, 1.7))


def PAPER_WHITE(): return mat((0.8, 0.77, 0.68), 0.82, scale=35, var=0.06, bump=0.1, dist=0.0015)


def doctor_desk():
    """Shot 03a: a psychiatrist's desk: lamp, notepad and pen, mug, tissue box, diplomas (blank), books, a plant. Window blinds, evening."""
    sky((0.04, 0.05, 0.1), (0.5, 0.3, 0.2), strength=0.7)
    box((0, 1.2, 1.4), (6, 0.2, 2.8), paint((0.22, 0.3, 0.3)), bevel=0)
    box((0, 0, -0.1), (8, 5, 0.2), mat((0.07, 0.07, 0.09), 0.9, scale=40, var=0.2, bump=0.4), bevel=0)
    box((0.0, 0.4, 0.74), (1.8, 0.85, 0.05), wood((0.2, 0.09, 0.04), "x", 0.28), bevel=0.012)
    box((0.0, 0.4, 0.745), (1.3, 0.55, 0.012), fabric((0.05, 0.1, 0.07)), bevel=0.004)                                  # green leather inlay
    for sx in (-1, 1): box((sx * 0.8, 0.4, 0.36), (0.1, 0.75, 0.72), wood((0.18, 0.08, 0.035), "z", 0.3), bevel=0.01)
    box((0.0, 0.7, 0.3), (1.6, 0.04, 0.5), wood((0.18, 0.08, 0.035), "x", 0.3), bevel=0.01)
    box((-0.1, 0.38, 0.775), (0.22, 0.3, 0.05), PAPER_WHITE(), rot=(0, 0, 0.12), bevel=0.003)                          # the notepad
    for k in range(7): box((-0.1, 0.38 - 0.1 + k * 0.035, 0.803), (0.18, 0.004, 0.001), mat((0.1, 0.1, 0.15), 0.6, bump=0), rot=(0, 0, 0.12), bevel=0)
    cyl((0.1, 0.36, 0.785), 0.005, 0.12, plastic((0.02, 0.02, 0.03), 0.2), rot=(0, R90, 0.8), v=10)                     # pen
    mug(0.5, 0.5, 0.77)
    box((-0.55, 0.55, 0.8), (0.24, 0.12, 0.09), plastic((0.4, 0.55, 0.7), 0.5), bevel=0.02)                              # tissue box
    banker_lamp(0.62, 0.7, 0.77, 1.0)
    for k, c in enumerate(((0.1, 0.05, 0.04), (0.04, 0.08, 0.1), (0.12, 0.1, 0.03), (0.04, 0.1, 0.06))):
        box((-0.78 + k * 0.045, 0.62, 0.9), (0.04, 0.2, 0.28), mat(c, 0.6, scale=60, var=0.35, bump=0.35, dist=0.001), rot=(0, 0.05 * k, 0), bevel=0.004)  # books
    for x in (-1.1, -0.45, 0.2): box((x, 1.08, 1.7), (0.4, 0.03, 0.5), wood((0.1, 0.05, 0.03), "x", 0.3), bevel=0.01); box((x, 1.06, 1.7), (0.32, 0.02, 0.42), PAPER_WHITE(), bevel=0)  # blank framed diplomas
    box((1.3, 1.1, 1.6), (0.4, 0.4, 2.4), wood((0.12, 0.06, 0.03), "x", 0.35), bevel=0.01)
    for k in range(8): box((1.3, 0.9, 0.5 + k * 0.28), (0.36, 0.02, 0.18), mat(((0.2, 0.08, 0.05), (0.05, 0.1, 0.15), (0.15, 0.12, 0.05))[k % 3], 0.6, scale=60, bump=0.4), bevel=0.003)
    box((-1.5, 0.7, 0.22), (0.3, 0.3, 0.44), mat((0.4, 0.3, 0.2), 0.8), bevel=0.01)
    for k in range(8): cone((-1.5 + 0.08 * math.sin(k), 0.7 + 0.08 * math.cos(k), 0.7), 0.003, 0.08, 0.55, mat((0.05, 0.22, 0.07), 0.7, bump=0.2), rot=(0.35 * math.sin(k), 0.35 * math.cos(k), 0), v=6)
    box((0.5, 1.09, 1.9), (1.6, 0.02, 1.1), emit((0.5, 0.35, 0.28), 1.2), bevel=0)                                        # window with blinds
    for k in range(10): box((0.5, 1.06, 1.4 + k * 0.1), (1.7, 0.02, 0.05), plastic((0.8, 0.78, 0.7)), rot=(0.3, 0, 0), bevel=0)
    K.area((0.5, 0.6, 1.9), (0, 0.4, 0.6), 40, (1.0, 0.55, 0.3), 1.2)
    K.area((-1.5, -1.0, 1.8), (0, 0.4, 0.8), 16, COOL, 1.5)
    K.haze((0, 0.0, 1.2), (6, 4, 2.6), 0.01, (1.0, 0.8, 0.6), 0.6)
    cam((0.05, -1.3, 1.45), (0.1, 0.4, 0.8), lens=38, fstop=2.4, focus=(0.0, 0.4, 0.8))


def _calendar(circled=None, crossed=27, month_col=CORAL, flipped=10, name="cal"):
    """A wall calendar page 0.42 x 0.6 m with a 7-column day grid (digits, no month name), crossed days, a stack of flipped pages above."""
    sky((0.1, 0.12, 0.18), (0.4, 0.4, 0.45), strength=0.4)
    box((0, 1.0, 1.2), (4, 0.2, 2.6), paint((0.4, 0.45, 0.5)), bevel=0)
    cz, cx = 1.35, 0.0
    for k in range(flipped): box((cx, 0.88 - 0.002 * k, cz + 0.27 + 0.006 * k), (0.42, 0.004, 0.04), PAPER_WHITE(), rot=(0.12, 0, 0), bevel=0)
    box((cx, 0.89, cz), (0.44, 0.012, 0.62), PAPER_WHITE(), bevel=0.002)
    box((cx, 0.88, cz + 0.2), (0.44, 0.012, 0.16), mat(month_col, 0.6, scale=30, var=0.08, bump=0.1), bevel=0.002)
    box((cx, 0.9, cz + 0.33), (0.02, 0.02, 0.02), dark_steel(), bevel=0)
    for k in range(7): box((cx - 0.18 + k * 0.06, 0.875, cz + 0.12), (0.04, 0.002, 0.012), mat((0.1, 0.1, 0.12), 0.6, bump=0), bevel=0)
    day = 0
    for r in range(5):
        for c in range(7):
            day += 1
            if day > 31: break
            px, pz = cx - 0.18 + c * 0.06, cz + 0.07 - r * 0.075
            text(str(day), (px, 0.874, pz - 0.012), 0.022, mat((0.08, 0.08, 0.1), 0.6, bump=0), rot=(R90, 0, 0))
            if day <= crossed:
                box((px, 0.873, pz), (0.052, 0.0015, 0.004), mat((0.65, 0.08, 0.05), 0.5, bump=0), rot=(0, 0.72, 0), bevel=0)
    if circled:
        r, c = divmod(circled - 1, 7)
        torus((cx - 0.18 + c * 0.06, 0.872, cz + 0.07 - r * 0.075), 0.032, 0.0025, mat((0.65, 0.08, 0.05), 0.5, bump=0), rot=(R90, 0, 0))
    K.area((-1.2, -1.2, 2.4), (0, 0.9, 1.35), 70, COOL, 1.2)
    K.area((1.5, -1.0, 1.0), (0, 0.9, 1.35), 20, WARM, 0.8)


def calendar_crossed():
    _calendar(None, 27, CORAL, 10)
    cam((0.03, -0.45, 1.36), (0.0, 0.9, 1.36), lens=60, fstop=2.8, focus=(0.0, 0.88, 1.35))


def calendar_november():
    _calendar(12, 11, (0.2, 0.28, 0.5), 10)
    cam((-0.02, -0.5, 1.36), (0.0, 0.9, 1.36), lens=60, fstop=2.8, focus=(0.0, 0.88, 1.35))


def case_file():
    """Shot 13 (low): an investigator's desk: open case file, blank stamped form, stamp, pen, lamp, mug, stacks."""
    sky((0.04, 0.05, 0.1), (0.3, 0.2, 0.15), strength=0.5)
    box((0, 1.4, 1.4), (6, 0.2, 2.8), paint((0.2, 0.26, 0.3)), bevel=0)
    box((0, 0.3, 0.74), (1.8, 0.9, 0.05), wood((0.16, 0.08, 0.04), "x", 0.3), bevel=0.012)
    for sx in (-1, 1): box((sx * 0.85, 0.3, 0.36), (0.1, 0.8, 0.72), wood((0.14, 0.07, 0.035), "z", 0.3), bevel=0.01)
    c = mat((0.62, 0.48, 0.25), 0.7, scale=40, var=0.1, bump=0.3)
    box((-0.2, 0.3, 0.775), (0.34, 0.25, 0.01), c, rot=(0, 0, 0.08), bevel=0.003); box((0.14, 0.3, 0.775), (0.34, 0.25, 0.01), c, rot=(0, 0, 0.08), bevel=0.003)   # open file
    for k in range(5): box((-0.2 + 0.01 * k, 0.3, 0.785 + 0.003 * k), (0.3, 0.22, 0.002), PAPER_WHITE(), rot=(0, 0, 0.08 + 0.01 * k), bevel=0)
    box((0.15, 0.28, 0.79), (0.28, 0.2, 0.002), PAPER_WHITE(), rot=(0, 0, 0.1), bevel=0)
    for k in range(6): box((0.15 - 0.06, 0.28 + 0.05 - k * 0.018, 0.792), (0.14 - 0.01 * (k % 3), 0.004, 0.001), mat((0.1, 0.1, 0.14), 0.6, bump=0), rot=(0, 0, 0.1), bevel=0)
    cyl((0.28, 0.33, 0.792), 0.032, 0.002, mat((0.55, 0.04, 0.03), 0.4, bump=0), v=32)                                 # a round red stamp mark, no text
    torus((0.28, 0.33, 0.793), 0.032, 0.0018, mat((0.55, 0.04, 0.03), 0.4, bump=0), rot=(0, 0, 0))
    cyl((0.5, 0.15, 0.8), 0.03, 0.1, wd_or(), v=20); cyl((0.5, 0.15, 0.86), 0.012, 0.1, wd_or(), v=12)                 # stamp
    cyl((-0.05, 0.1, 0.78), 0.005, 0.13, plastic((0.02, 0.02, 0.03), 0.2), rot=(0, R90, 0.4), v=10)
    mug(-0.6, 0.5, 0.77, (0.2, 0.25, 0.4))
    banker_lamp(0.6, 0.65, 0.77, 1.0)
    for k in range(5): box((-0.62, 0.15, 0.775 + 0.03 * k), (0.3 - 0.01 * (k % 2), 0.22, 0.026), mat(((0.6, 0.45, 0.2), (0.5, 0.4, 0.2), (0.35, 0.18, 0.1))[k % 3], 0.7, scale=40, bump=0.3), rot=(0, 0, 0.05 * k), bevel=0.003)
    K.area((0.5, 0.4, 1.9), (0, 0.3, 0.6), 18, (1.0, 0.58, 0.3), 1.2)
    K.area((-1.5, -1.0, 1.8), (0, 0.3, 0.8), 14, COOL, 1.5)
    K.haze((0, 0.0, 1.2), (6, 4, 2.6), 0.01, (1.0, 0.8, 0.6), 0.6)
    cam((-0.3, -0.85, 1.32), (0.1, 0.3, 0.78), lens=44, fstop=2.2, focus=(0.0, 0.3, 0.79))


def wd_or(): return wood((0.3, 0.16, 0.07), "x", 0.3)


def folder_stack():
    """Shot 13a (low): a leaning stack of case folders under a lamp."""
    sky((0.04, 0.05, 0.1), (0.3, 0.2, 0.15), strength=0.5)
    box((0, 1.4, 1.4), (6, 0.2, 2.8), paint((0.2, 0.26, 0.3)), bevel=0)
    box((0, 0.3, 0.74), (1.8, 0.9, 0.05), wood((0.16, 0.08, 0.04), "x", 0.3), bevel=0.012)
    rnd = random.Random(13)
    z = 0.765
    for k in range(14):
        h = 0.03 + rnd.random() * 0.02
        box((0.0 + rnd.uniform(-0.015, 0.015), 0.3, z + h / 2), (0.34 + rnd.uniform(-0.01, 0.01), 0.25, h), mat(rnd.choice(((0.6, 0.45, 0.2), (0.5, 0.4, 0.2), (0.35, 0.18, 0.1), (0.1, 0.2, 0.3))), 0.7, scale=40, bump=0.3), rot=(0, 0, rnd.uniform(-0.08, 0.08)), bevel=0.004)
        z += h
    for k in range(5): box((-0.55, 0.25, 0.775 + 0.03 * k), (0.3, 0.22, 0.026), mat((0.5, 0.4, 0.2), 0.7, scale=40, bump=0.3), rot=(0, 0, 0.05 * k), bevel=0.003)
    banker_lamp(0.55, 0.55, 0.77, 1.0)
    K.area((0.5, 0.4, 1.9), (0, 0.3, 0.6), 18, (1.0, 0.58, 0.3), 1.2)
    K.area((-1.5, -1.0, 1.8), (0, 0.3, 0.8), 12, COOL, 1.5)
    K.haze((0, 0.0, 1.2), (6, 4, 2.6), 0.01, (1.0, 0.8, 0.6), 0.6)
    cam((-0.25, -0.8, 0.95), (0.0, 0.3, 1.0), lens=42, fstop=2.2, focus=(0.0, 0.3, 1.0))


def notice_board():
    """Shot 09: a police notice board with blank silhouette posters: paper, a dark head-and-shoulders shape, no features."""
    sky((0.1, 0.12, 0.18), (0.4, 0.4, 0.45), strength=0.4)
    box((0, 1.0, 1.4), (6, 0.2, 2.8), paint((0.3, 0.36, 0.42)), bevel=0)
    box((0, 0.9, 1.4), (1.5, 0.05, 1.1), wood((0.12, 0.06, 0.03), "x", 0.3), bevel=0.012)
    box((0, 0.875, 1.4), (1.4, 0.03, 1.0), mat((0.45, 0.3, 0.17), 0.85, scale=60, var=0.35, bump=0.9, dist=0.004), bevel=0.004)
    for i, (x, z, r) in enumerate(((-0.42, 1.55, 0.04), (0.0, 1.55, -0.02), (0.42, 1.55, 0.03), (-0.2, 1.15, -0.03), (0.22, 1.15, 0.04))):
        box((x, 0.86, z), (0.33, 0.004, 0.42), PAPER_WHITE(), rot=(0, r, 0), bevel=0)
        box((x, 0.858, z + 0.17), (0.33, 0.003, 0.06), mat((0.55, 0.08, 0.06) if i < 3 else (0.15, 0.2, 0.3), 0.6, bump=0), rot=(0, r, 0), bevel=0)
        sph((x, 0.856, z + 0.03), 0.055, mat((0.12, 0.12, 0.15), 0.9, bump=0), (1, 0.15, 1.15))                          # blank silhouette head
        box((x, 0.856, z - 0.075), (0.17, 0.003, 0.09), mat((0.12, 0.12, 0.15), 0.9, bump=0), rot=(0, r, 0), bevel=0.02)  # shoulders
        for k in range(3): box((x, 0.857, z - 0.14 - k * 0.018), (0.2 - 0.03 * k, 0.002, 0.007), mat((0.2, 0.2, 0.25), 0.6, bump=0), rot=(0, r, 0), bevel=0)
        sph((x + 0.0, 0.85, z + 0.2), 0.012, mat((0.7, 0.05, 0.04), 0.3, coat=1))
    tube([(-0.4, 0.84, 1.55), (-0.2, 0.84, 1.3), (0.0, 0.84, 1.5), (0.2, 0.84, 1.3), (0.42, 0.84, 1.55)], 0.002, mat((0.5, 0.05, 0.04), 0.7, bump=0), False)
    strip_light(0, 0.2, 2.6, 1.6, 120, COOL, along="x")
    K.area((-1.4, -0.9, 1.8), (0, 0.9, 1.4), 40, COOL, 1.2)
    K.area((1.5, -0.8, 1.0), (0, 0.9, 1.4), 12, WARM, 0.8)
    cam((0.0, -1.25, 1.42), (0.0, 0.88, 1.38), lens=60, fstop=2.8, focus=(0.0, 0.86, 1.4))


def road_map():
    """Shot 08b: a paper road map from above: roads, a river, forests, towns, the border as a dashed line, a pin near the border."""
    sky((0.1, 0.12, 0.18), (0.4, 0.4, 0.45), strength=0.3)
    rnd = random.Random(2)
    box((0, 0, -0.04), (4, 4, 0.04), wood((0.12, 0.06, 0.03), "x", 0.4), bevel=0)
    paper = mat((0.78, 0.74, 0.6), 0.85, scale=60, var=0.05, bump=0.3, dist=0.0008)
    box((0, 0, 0.0), (1.1, 1.5, 0.004), paper, bevel=0.0)
    for k in range(5):                                                                                                   # green patches (forest)
        box((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.6, 0.6), 0.003), (rnd.uniform(0.15, 0.3), rnd.uniform(0.15, 0.35), 0.002), mat((0.45, 0.58, 0.35), 0.9, bump=0), rot=(0, 0, rnd.uniform(0, 3)), bevel=0)
    for k in range(40):                                                                                                  # river as short boxes along a curve
        t = k / 39; x = -0.5 + 1.0 * t; y = 0.15 * math.sin(t * 9) - 0.15 + t * 0.2
        box((x, y, 0.004), (0.035, 0.03, 0.002), mat((0.45, 0.6, 0.78), 0.4, bump=0), rot=(0, 0, 0.5 * math.cos(t * 9)), bevel=0)
    def road(pts, w, col):
        for a, b in zip(pts, pts[1:]):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            L = math.hypot(b[0] - a[0], b[1] - a[1]); ang = math.atan2(b[1] - a[1], b[0] - a[0])
            box((mx, my, 0.006), (L + w * 0.5, w, 0.002), mat(col, 0.5, bump=0), rot=(0, 0, ang), bevel=0)
    road([(-0.1, 0.75), (-0.05, 0.4), (-0.12, 0.0), (-0.02, -0.35), (0.05, -0.75)], 0.018, (0.95, 0.65, 0.2))        # the motorway south
    road([(-0.55, -0.1), (-0.2, 0.0), (0.2, -0.05), (0.55, 0.1)], 0.01, (0.98, 0.98, 0.95))
    road([(0.3, 0.7), (0.2, 0.3), (0.25, -0.2), (0.4, -0.7)], 0.008, (0.98, 0.98, 0.95))
    for k in range(18):                                                                                                  # the border: a dashed line
        t = k / 17
        box((0.12 + 0.12 * math.sin(t * 6), 0.7 - t * 1.4, 0.007), (0.012, 0.03, 0.002), mat((0.55, 0.1, 0.1), 0.6, bump=0), rot=(0, 0, 0.4 * math.cos(t * 6)), bevel=0)
    for (x, y, s) in ((-0.1, 0.7, 0.03), (-0.04, -0.34, 0.025), (0.3, 0.1, 0.02), (-0.45, -0.1, 0.02), (0.35, -0.5, 0.02)):  # towns
        box((x, y, 0.008), (s, s, 0.003), mat((0.35, 0.33, 0.3), 0.8, bump=0), rot=(0, 0, rnd.uniform(0, 1)), bevel=0)
    for k in (-2, -1, 1, 2): box((0.0, 0.5 * k / 2, 0.003), (1.1, 0.004, 0.0008), mat((0.5, 0.45, 0.35), 0.9, bump=0), bevel=0)   # fold creases
    box((0.0, 0.0, 0.003), (0.004, 1.5, 0.0008), mat((0.5, 0.45, 0.35), 0.9, bump=0), bevel=0)
    px, py = 0.04, -0.28
    cone((px, py, 0.05), 0.003, 0.014, 0.1, steel(0.2), v=12); sph((px, py, 0.11), 0.02, mat((0.7, 0.05, 0.04), 0.25, coat=1.0))
    K.area((-0.5, -0.6, 1.2), (0, 0, 0), 55, (1.0, 0.8, 0.55), 0.8)
    K.area((0.8, 0.5, 0.9), (0, 0, 0), 14, COOL, 0.6)
    cam((0.0, -0.78, 1.05), (px - 0.02, py + 0.15, 0.02), lens=50, fstop=2.0, focus=(px, py, 0.05))
