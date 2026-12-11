"""The host's studio loft (design brief: essay/blender/sets/studio_hq.design.md): one room with zones, the host's home in
every video.   hq.build()                      the whole room, lit
               hq.camera("lounge")             one of the planned cameras
               hq.host("lounge", wav, at)      the host on that zone's mark (sitting where the mark says so)"""
import math, random
import bpy
from mathutils import Vector
import essay_kit as kit
import phone, stage, studio, exterior, sofa
from stage import R90, box, cyl, solid, tinted, light, cloth

# zone marks: where the host is, which way they face (0 = front camera), seat height (0 = standing)
MARKS = {
    "story": dict(x=0.43, y=-0.55, turn=-0.28),
    "anchor": dict(x=2.60, y=-0.72, turn=0.05),
    "lounge": dict(x=-3.03, y=-1.53, turn=0.34, sit=0.45),   # seated on the Arthero one-seater (lib/sofa.py)
    "research": dict(x=-3.35, y=-3.55, turn=-0.42),
    "window": dict(x=3.55, y=-3.05, turn=0.22),
}
# cameras: position, look-at, lens (vertical 36 mm sensor), f-number, focus point
CAMS = {
    "story": ((0.05, -4.55, 1.50), (0.0, -0.1, 1.33), 59, 2.8, (0.2, -0.3, 1.55)),
    "anchor": ((2.30, -4.45, 1.55), (2.62, -0.9, 1.38), 60, 2.5, (2.6, -0.72, 1.6)),
    "lounge": ((-2.20, -5.05, 1.35), (-3.0, -1.2, 0.95), 52, 2.8, (-3.05, -1.65, 1.1)),
    "research": ((-1.30, -5.60, 1.55), (-3.85, -3.35, 1.10), 48, 2.8, (-3.35, -3.55, 1.5)),
    "window": ((1.20, -5.80, 1.50), (3.80, -2.80, 1.30), 48, 2.8, (3.55, -3.05, 1.55)),
    "wide": ((-0.15, -9.9, 2.35), (0.0, -1.7, 1.15), 30, 6.0, (0.0, -1.5, 1.2)),
}


def camera(name):
    loc, look, lens, f, focus = CAMS[name]
    cam = stage.camera(loc, look, lens, f, focus)
    if name == "wide": cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = 26
    return cam


def host(zone, wav=None, at=0.25, **kw):
    return studio.Performer(wav=wav, at=at, **{**MARKS[zone], **kw})


def model(id, loc, turn=0.0, scale=1.0):
    return kit.load_model(id, loc, (0, 0, math.radians(turn)), scale)


def _walls():
    wood = kit.tex_mat("wood_table_001", "1k", 1.0)
    blue = tinted("blue_plaster_wall", (0.16, 0.24, 0.34), 1.0)
    box((0, -3.4, -0.0315), (10.4, 7.8, 0.06), kit.tex_mat("wood_floor", "1k", 1.0), bevel=0, per_metre=0.7)
    for x in (-3.75, 3.75):
        box((x, 0.221, 1.8), (2.5, 0.098, 3.6), blue, bevel=0, per_metre=0.8)
    box((0, 0.221, 3.40), (5.0, 0.098, 0.42), blue, bevel=0, per_metre=0.8)
    box((-5.05, -3.4, 1.8), (0.1, 7.4, 3.6), tinted("red_brick_03", (0.9, 0.78, 0.72), 1.0), bevel=0, per_metre=0.6)
    for y in (-0.9, -3.4, -5.9):                                          # ceiling beams
        box((0, y, 3.52), (10.0, 0.16, 0.22), tinted("wood_table_001", (0.4, 0.3, 0.22), 1.0), bevel=0.012)
    for x, y in ((-3.0, -0.12), (3.9, -0.12)):
        pass
    box((0, -3.4, 3.66), (10.4, 7.8, 0.06), solid((0.012, 0.014, 0.018), 0.9), bevel=0)            # ceiling
    box((0, 0.221, 3.62), (10.0, 0.098, 0.04), blue, bevel=0)
    box((0, 0.165, 0.06), (10.0, 0.02, 0.12), solid((0.02, 0.025, 0.035), 0.4), bevel=0.003)    # skirting
    return wood


def _windows():
    """Right wall: three steel-framed windows with a dusk city outside."""
    steel = solid((0.015, 0.016, 0.02), 0.35, 0.8)
    wall = tinted("blue_plaster_wall", (0.20, 0.22, 0.26), 1.0)
    openings = (-1.55, -3.4, -5.25)
    edges = [0.22] + [v for c in openings for v in (c + 0.75, c - 0.75)] + [-7.0]
    for a, b in zip(edges[::2], edges[1::2]):                              # piers between the windows
        box((5.05, (a + b) / 2, 1.8), (0.1, abs(a - b), 3.6), wall, bevel=0.004, per_metre=0.8)
    for c in openings:
        box((5.05, c, 0.30), (0.1, 1.5, 0.60), wall, bevel=0.004, per_metre=0.8)
        box((5.05, c, 3.35), (0.1, 1.5, 0.50), wall, bevel=0.004, per_metre=0.8)
        box((4.97, c, 0.62), (0.16, 1.54, 0.04), kit.tex_mat("wood_table_001", "1k", 1.0), bevel=0.006)
        for dy in (-0.75, -0.25, 0.25, 0.75): box((5.02, c + dy, 1.85), (0.035, 0.03, 2.5), steel, bevel=0.003)
        for z in (0.63, 1.25, 1.9, 2.5, 3.08): box((5.02, c, z), (0.035, 1.5, 0.03), steel, bevel=0.003)
    # the sky and two layers of city
    box((11.5, 3.0, 3.0), (0.1, 44.0, 16.0), solid((0.05, 0.09, 0.22), 1.0, emit=1.0), bevel=0)
    box((11.4, -3.4, 0.9), (0.05, 16.0, 1.8), solid((0.55, 0.2, 0.12), 1.0, emit=0.7), bevel=0)
    # across the street (the studio is one floor up, so the street is 4 m below): the same buildings as outside
    exterior.reset()
    exterior.block((8.6, 1.2, -4.0), -90, 5.4, 2, exterior.brick((0.9, 0.72, 0.6)), 61, busy=0.75)
    exterior.block((8.9, -4.4, -4.0), -90, 5.6, 3, exterior.flat((0.30, 0.23, 0.17), 0.85), 62, busy=0.75)
    exterior.block((8.5, -10.0, -4.0), -90, 5.2, 2, exterior.flat((0.14, 0.18, 0.24), 0.85), 63, busy=0.75)
    for y in (0.5, -4.0, -8.0):                                            # street glow on the facades opposite
        light("AREA", (6.2, y, -2.0), (8.8, y, 0.8), 55, (1.0, 0.62, 0.32), 2.0)
    r = random.Random(4)
    dark = exterior.flat((0.012, 0.018, 0.04), 0.9)
    y = -20.0
    while y < 12.0:
        w, h = r.uniform(1.4, 3.2), r.uniform(2.5, 7.5)
        exterior.cube((11.0, y + w / 2, h / 2 - 2.0), (0.5, w * 0.9, h), dark)
        for iy in range(int(w * 0.9 / 0.42)):
            for iz in range(int(h / 0.55)):
                if r.random() < 0.22:
                    exterior.cube((10.74, y + 0.3 + iy * 0.42, -1.6 + iz * 0.55), (0.01, 0.15, 0.22), exterior.lit(*r.choice(exterior.WARM)))
        y += w + r.uniform(0.05, 0.5)
    for c in openings:
        light("AREA", (4.8, c, 1.9), (2.0, c, 0.9), 26, (0.35, 0.5, 1.0), 1.3)


def _anchor():
    wood = kit.tex_mat("wood_table_001", "1k", 1.0)
    black = solid((0.012, 0.013, 0.017), 0.28, 0.4, coat=0.5)
    brass = solid((0.72, 0.5, 0.18), 0.28, 1.0)
    cx, cy = 2.55, -1.28
    box((cx, cy, 0.50), (1.62, 0.52, 1.0), black, bevel=0.07)
    box((cx, cy, 1.035), (1.82, 0.68, 0.055), wood, bevel=0.016)
    box((cx, cy - 0.268, 0.62), (1.30, 0.008, 0.035), solid((1.0, 0.55, 0.06), 0.4, emit=5.0), bevel=0.002)
    box((cx, cy - 0.268, 0.50), (1.30, 0.010, 0.012), brass, bevel=0.002)
    box((cx, cy - 0.01, 0.025), (1.70, 0.60, 0.05), brass, bevel=0.012)
    for x in (cx - 0.55, cx + 0.62):                                       # slim monitors facing the host
        box((x, cy + 0.05, 1.19), (0.34, 0.025, 0.21), black, (math.radians(-8), 0, 0), bevel=0.006)
        box((x, cy + 0.02, 1.08), (0.10, 0.10, 0.012), black, bevel=0.003)
    cyl((cx - 0.20, cy + 0.02, 1.07), 0.055, 0.02, black)                   # microphone on a short arm
    stage.Line([(cx - 0.20, cy + 0.02, 1.08), (cx - 0.22, cy + 0.04, 1.30), (cx - 0.10, cy + 0.10, 1.36)], (0.02, 0.02, 0.025), 0.008).draw(1.0)
    cyl((cx - 0.065, cy + 0.12, 1.36), 0.030, 0.12, black, (R90, 0, math.radians(35)), bevel=0.016)
    cyl((cx + 0.30, cy - 0.10, 1.115), 0.042, 0.10, solid((0.55, 0.03, 0.03), 0.2, coat=1.0))
    for i in range(3):
        box((cx + 0.05 + 0.012 * i, cy - 0.06, 1.066 + 0.002 * i), (0.22, 0.30, 0.002), solid((0.75, 0.72, 0.66), 0.8), (0, 0, 0.12 * i - 0.1), bevel=0)
    # video wall behind
    vx, vz = 2.78, 2.02
    box((vx, 0.13, vz), (2.46, 0.07, 1.42), black, bevel=0.014)
    box((vx, 0.092, vz), (2.38, 0.006, 1.34), solid((0.012, 0.035, 0.09), 0.25, emit=1.0), bevel=0)
    r = random.Random(9)
    pts = [(vx - 1.05 + 0.15 * i, 0.086, vz - 0.42 + 0.055 * i + r.uniform(-0.05, 0.06)) for i in range(15)]
    stage.Line(pts, (1.0, 0.45, 0.02), 0.009).draw(1.0)
    for i in range(14):
        h = 0.08 + 0.022 * i + r.uniform(-0.02, 0.03)
        box((vx - 1.0 + 0.15 * i, 0.088, vz - 0.62 + h / 2), (0.07, 0.003, h), solid((0.05, 0.18, 0.42), 0.4, emit=1.1), bevel=0)
    stage.text("THE TRAJECTORY", 0.17, solid((0.96, 0.95, 0.92), 0.4, emit=1.3), (vx, 0.084, vz + 0.47), studio.ANTON)
    stage.text("WHERE WE STAND. WHERE IT IS HEADING.", 0.062, solid((1.0, 0.62, 0.1), 0.4, emit=1.4), (vx, 0.084, vz + 0.30), studio.ANTON)
    light("AREA", (2.9, -0.25, 1.9), (2.6, -1.4, 1.1), 7, (0.35, 0.55, 1.0), 1.6)
    light("AREA", (1.5, -2.8, 2.7), (2.6, -0.8, 1.4), 30, (1.0, 0.88, 0.74), 0.7)
    light("AREA", (4.0, -0.4, 2.7), (2.6, -0.75, 1.55), 16, (1.0, 0.6, 0.28), 0.3)


def _lamp(at):
    x, y, z = at
    steel = solid((0.5, 0.35, 0.12), 0.25, 1.0)
    cyl((x, y, z + 0.012), 0.085, 0.024, steel, bevel=0.006)
    cyl((x, y, z + 0.17), 0.011, 0.32, steel)
    cyl((x, y, z + 0.37), 0.115, 0.14, solid((0.9, 0.72, 0.45), 0.8, emit=1.6), bevel=0.02)


def _lounge():
    cloth((-3.1, -1.55, 0.004), 2.7, 2.0, tinted("cotton_jersey", (0.36, 0.12, 0.07), 1.0, 0.95), 0.003, 5, res=60)
    model("sofa_02", (-3.55, -0.30, 0.0))
    mk = MARKS["lounge"]; t = mk["turn"]                                     # the host's seat: an Arthero one-seater (lib/sofa.py)
    sofa.armchair((mk["x"] - 0.14 * math.sin(t), mk["y"] + 0.14 * math.cos(t)), t)
    model("modern_arm_chair_01", (-4.35, -1.75, 0.0), 62)
    cyl((-3.95, -1.55, 0.40), 0.34, 0.035, kit.tex_mat("wood_table_001", "1k", 1.0), bevel=0.008)
    cyl((-3.95, -1.55, 0.20), 0.04, 0.38, solid((0.02, 0.02, 0.022), 0.3, 0.9))
    cyl((-3.95, -1.55, 0.012), 0.22, 0.02, solid((0.02, 0.02, 0.022), 0.3, 0.9))
    model("ceramic_vase_01", (-4.05, -1.50, 0.42), 0, 0.7)
    for i in range(3):
        box((-3.86 + 0.008 * i, -1.62, 0.43 + 0.028 * i), (0.24, 0.17, 0.026), solid([(0.45, 0.05, 0.04), (0.05, 0.12, 0.3), (0.7, 0.62, 0.45)][i], 0.6), (0, 0, 0.1 * i), bevel=0.003)
    model("potted_plant_01", (-4.65, -0.35, 0.0), 20)
    model("potted_plant_02", (-2.25, -0.18, 0.0), -30, 0.9)
    model("fancy_picture_frame_01", (-4.05, 0.15, 1.75), 0, 1.15)
    model("hanging_picture_frame_01", (-3.30, 0.15, 1.80), 0, 0.9)
    model("fancy_picture_frame_01", (-2.55, 0.15, 1.62), 0, 0.8)
    model("painted_wooden_nightstand", (-2.2, -0.55, 0.0), 0, 0.85)
    _lamp((-2.2, -0.55, 0.62))
    light("POINT", (-2.35, -0.65, 1.15), (0, 0, 0), 14, (1.0, 0.6, 0.28), 0.06)
    light("AREA", (-1.9, -3.2, 2.6), (-3.1, -1.4, 0.9), 34, (1.0, 0.86, 0.7), 0.9)
    light("AREA", (-4.7, -2.6, 2.0), (-3.1, -1.5, 1.0), 9, (0.55, 0.7, 1.0), 0.8)


def _research():
    model("metal_office_desk", (-4.45, -3.55, 0.0), 90)
    model("SchoolChair_01", (-3.90, -4.05, 0.0), 110)
    model("classic_laptop", (-4.40, -3.85, 0.79), 105, 0.8)
    _lamp((-4.55, -2.98, 0.795))
    model("office_notepads", (-4.30, -3.30, 0.795), 80, 0.7)
    model("stationery_supplies", (-4.45, -3.05, 0.86), 90, 1.0)
    model("Camera_01", (-4.25, -4.35, 0.79), 120)
    model("steel_frame_shelves_01", (-4.72, -5.35, 0.0), 90)
    model("steel_frame_shelves_01", (-4.72, -1.95, 0.0), 90, 0.95)
    r = random.Random(12)
    colours = [(0.42, 0.05, 0.04), (0.04, 0.11, 0.28), (0.68, 0.6, 0.42), (0.05, 0.22, 0.14), (0.6, 0.36, 0.05), (0.14, 0.1, 0.18)]
    for sy in (-5.35, -1.95):
        for z in (0.50, 0.95, 1.40):
            y = sy - 0.46
            while y < sy + 0.40:
                w, h = r.uniform(0.025, 0.06), r.uniform(0.2, 0.32)
                box((-4.72, y + w / 2, z + h / 2), (0.19, w * 0.9, h), solid(r.choice(colours), 0.55), (r.uniform(-0.02, 0.02), 0, 0), bevel=0.003)
                y += w + (0.09 if r.random() < 0.08 else 0.002)
    model("cardboard_box_01", (-4.70, -5.35, 1.84), 85)
    model("cardboard_box_01", (-4.70, -1.95, 1.80), 100, 0.85)
    model("cardboard_box_01", (-4.45, -6.35, 0.0), 40, 1.1)
    # a corkboard of clippings and a clock above the desk
    box((-4.985, -3.55, 1.72), (0.03, 1.25, 0.75), tinted("hessian_230", (0.72, 0.55, 0.36), 1.0, 0.95), bevel=0.004, per_metre=3)
    for i in range(11):
        y, z = -4.05 + 0.2 * (i % 6) + r.uniform(-0.02, 0.02), 1.88 - 0.30 * (i // 6) + r.uniform(-0.02, 0.02)
        box((-4.965, y, z), (0.004, r.uniform(0.12, 0.17), r.uniform(0.14, 0.2)), solid((0.78, 0.75, 0.68), 0.85), (r.uniform(-0.09, 0.09), 0, 0), bevel=0)
        cyl((-4.955, y, z + 0.07), 0.009, 0.012, solid((0.6, 0.02, 0.03), 0.2, coat=1.0), (0, R90, 0))
    cyl((-4.97, -3.55, 2.45), 0.17, 0.045, solid((0.02, 0.02, 0.022), 0.3, 0.8), (0, R90, 0), bevel=0.008)
    cyl((-4.944, -3.55, 2.45), 0.15, 0.006, solid((0.85, 0.83, 0.78), 0.5, emit=0.15), (0, R90, 0))
    for length, a in ((0.09, 1.2), (0.125, -0.5)):
        box((-4.937, -3.55 + math.sin(a) * length / 2, 2.45 + math.cos(a) * length / 2), (0.004, 0.012, length), solid((0.02, 0.02, 0.02), 0.4), (-a, 0, 0), bevel=0)
    light("POINT", (-4.45, -3.0, 1.35), (0, 0, 0), 12, (1.0, 0.62, 0.3), 0.05)
    light("AREA", (-2.4, -4.6, 2.7), (-4.0, -3.5, 1.1), 30, (1.0, 0.87, 0.72), 0.8)


def _gear():
    black = solid((0.012, 0.012, 0.015), 0.32, 0.7)
    def stand(x, y, h):
        for k in range(3):
            a = math.tau * k / 3 + x
            stage.Line([(x, y, h * 0.42), (x + 0.34 * math.cos(a), y + 0.34 * math.sin(a), 0.012)], (0.02, 0.02, 0.025), 0.011).draw(1.0)
        cyl((x, y, h / 2), 0.016, h, black)
    for x, y, rz in ((-3.5, -5.9, -0.7), (3.5, -5.8, 0.8)):                # softboxes on stands
        stand(x, y, 2.05)
        box((x, y, 2.18), (0.62, 0.24, 0.78), black, (0, 0, rz), bevel=0.06)
        box((x - 0.125 * math.sin(rz), y + 0.125 * math.cos(rz), 2.18), (0.56, 0.01, 0.72), solid((1.0, 0.92, 0.8), 0.9, emit=2.5), (0, 0, rz), bevel=0.02)
    stand(1.15, -5.0, 1.30)
    model("vintage_video_camera", (1.15, -5.0, 1.31), 190, 2.4)
    for x, y in ((-1.4, -5.9), (1.7, -6.1)):
        box((x, y, 0.15), (0.50, 0.30, 0.30), tinted("wood_table_001", (0.8, 0.6, 0.4), 1.0, 0.5), (0, 0, x), bevel=0.01)
    stage.Line([(1.15, -5.0, 0.02), (1.6, -4.5, 0.012), (1.2, -3.9, 0.012), (2.2, -3.6, 0.012), (3.1, -4.3, 0.012)], (0.012, 0.012, 0.014), 0.008).draw(1.0)


def _lamps():
    for x, y in ((-3.1, -1.4), (-1.0, -3.4), (1.0, -3.4), (-3.9, -3.5)):
        model("hanging_industrial_lamp", (x, y, 3.42))
        light("POINT", (x, y, 2.14), (0, 0, 0), 16, (1.0, 0.68, 0.36), 0.09)
    model("modern_ceiling_lamp_01", (3.6, -3.4, 2.3))
    light("POINT", (3.6, -3.4, 2.45), (0, 0, 0), 14, (1.0, 0.75, 0.5), 0.14)
    light("AREA", (2.2, -4.6, 2.4), (3.55, -3.05, 1.4), 22, (1.0, 0.82, 0.62), 0.7)          # key for the window mark


def build():
    studio.build()               # the story wall exactly as before, with its lights
    _walls(); _windows(); _anchor(); _lounge(); _research(); _gear(); _lamps()
    model("potted_plant_02", (4.45, -0.45, 0.0), 40, 1.3)
    model("potted_plant_01", (4.55, -6.4, 0.0), -20, 1.1)
    keep_shadows()


def keep_shadows(most=3):
    """A 2 GB card has room for a few shadow maps only: the strongest spots and keys cast shadows, the rest just light."""
    lamps = sorted((o for o in bpy.context.scene.objects if o.type == "LIGHT"), key=lambda o: (o.data.type == "POINT", -o.data.energy))
    for i, o in enumerate(lamps):
        o.data.use_shadow = i < most
        o.data.use_shadow_jitter = False
        try: o.data.shadow_maximum_resolution = 0.006      # coarser shadow maps: much less graphics memory
        except AttributeError: pass
