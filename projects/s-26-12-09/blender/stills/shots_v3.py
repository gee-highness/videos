"""es07, third look: real app icons, a believable phone, and the host's studio. One build function per picture; each returns
apply(t), which poses everything at t seconds (word times come from production/beats.json, so things happen on the words).
Stills show the end of each picture; set STILL_T=<seconds> to look at another moment."""
import json, math, os, random, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(PROJ, "..", ".."))
sys.path.append(os.path.join(ROOT, "essay", "blender", "lib"))
import essay_kit as kit
import phone, stage, studio
from stage import R90, box, cyl, solid, tinted, light, camera, cloth, card, ease, back, clamp, pop, show

CARDS = os.path.join(PROJ, "media", "cards")
ANTON = studio.ANTON
def _json(name):
    p = os.path.join(PROJ, "production", name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
BEATS, TIMING = _json("beats.json"), _json("timing.json")
STATE = {}
C = lambda name: os.path.join(CARDS, name + ".png")


def reset():
    phone._MATS.clear(); STATE.clear()


def performer(key, **kw):
    v = BEATS.get(key, {})
    return studio.Performer(wav=v.get("voice"), at=v.get("at", 0.25), **kw)


# ------------------------------------------------------------------ 01  a phone on the bed at night
def s01(key, B, D):
    kit.hdri_world("studio_small_08", "2k", 0.06, 120)
    cloth((0, 0, 0), 1.8, 2.2, tinted("cotton_jersey", (0.18, 0.25, 0.5), 1.0, 0.92), 0.085, 3, dent=(0.0, -0.02, 0.2, 0.004))
    for x, rz in ((-0.34, 0.12), (0.42, -0.08)):
        box((x, 0.72, 0.09), (0.62, 0.40, 0.15), tinted("cotton_jersey", (0.75, 0.76, 0.82), 2.0, 0.9), (0.05, 0, rz), bevel=0.06, per_metre=2, soft=2)
    box((0, 1.02, 0.25), (1.9, 0.08, 0.8), kit.tex_mat("wood_table_001", "1k", 1.0), bevel=0.012)
    phone.make("p", "home_banned.png", (0.0, -0.02, 0.022), (math.radians(2), math.radians(-1.5), math.radians(9)), scale=1.25, glow=1.25)
    light("AREA", (-1.0, 0.25, 0.42), (0, 0.15, 0), 17, (0.42, 0.55, 1.0), 0.35)
    light("AREA", (0.85, 0.45, 0.4), (0, 0.2, 0), 9, (1.0, 0.6, 0.3), 0.18)
    kit.load_model("ClassicNightstand_01", (0.78, 0.66, -0.42), (0, 0, 0), 1.0)
    kit.load_model("desk_lamp_arm_01", (0.74, 0.62, 0.16), (0, 0, math.radians(200)), 0.8)
    light("POINT", (0.62, 0.6, 0.45), (0.5, 0.4, 0), 5, (1.0, 0.62, 0.3), 0.05)
    light("AREA", (0.0, -0.05, 0.22), (0, -0.02, 0), 0.35, (0.55, 0.6, 1.0), 0.12)
    camera((0.06, -0.47, 0.34), (0.0, 0.10, 0.075), 47, 4.5, (0.0, -0.035, 0.025))
    return lambda t: None


def wide_camera():
    camera((0.05, -4.55, 1.50), (0.0, -0.1, 1.33), 59, 2.8, (0.2, -0.3, 1.55))


# ------------------------------------------------------------------ 01a  the host pins the story
def s01a(key, B, D):
    studio.build()
    h = performer(key)
    F = studio.FACE
    head_home, date_home, fine_home = (studio.BX, F, 2.07), (-0.40, F - 0.004, 1.53), (-0.38, F - 0.008, 1.08)
    head = card(C("headline"), 0.92, 0.40, head_home, math.radians(-1.5))
    date = card(C("date"), 0.54, 0.355, date_home, math.radians(3))
    fine = card(C("fine"), 0.54, 0.355, fine_home, math.radians(-3))
    z = 2.07 - 0.075
    ring = stage.Line([(-0.18 + 0.38 * math.cos(a), F - 0.02, z + 0.13 * math.sin(a)) for a in [math.radians(110 - 40 * i) for i in range(11)]])
    t1, t2 = B.get("May", 1.6), B.get("fines", 2.3)
    events = [(t1, date_home), (t2 + 0.1, fine_home)]

    def apply(t):
        point, amount = studio.reach_amount(t, events)
        h.perform(t, reach=point, amount=amount, explain=0.8 * studio.window(t, t2 + 1.0, D + 1), look_board=amount)
        hand = h.hand_at(point or date_home)
        show(head, True); head.location = head_home; head.scale = (1, 1, 1)
        ring.draw((t - 0.35) / 0.7)
        studio.pin_in(date, t, t1 - 0.1, date_home, h.hand_at(date_home))
        studio.pin_in(fine, t, t2, fine_home, h.hand_at(fine_home))

    wide_camera()
    return apply


# ------------------------------------------------------------------ 02  which apps: the locked phone, close
def s02(key, B, D):
    kit.hdri_world("brown_photostudio_02", "2k", 0.25, 60)
    box((0, 0.5, -0.1), (2.0, 1.4, 0.05), tinted("wood_table_001", (0.35, 0.3, 0.32), 1.2, 0.18), bevel=0, per_metre=1)
    box((0, 1.4, 0.3), (3.0, 0.05, 2.0), tinted("blue_plaster_wall", (0.10, 0.13, 0.3), 1.0), bevel=0)
    root = phone.make("p", "home_banned.png", (0.0, 0.0, 0.0), (R90 - 0.06, 0, -0.16), glow=1.05)
    for x, z, col in ((-0.35, 0.2, (0.2, 0.4, 1.0)), (0.4, 0.05, (1.0, 0.3, 0.35)), (0.15, 0.35, (1.0, 0.7, 0.2))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, location=(x, 0.9, z))
        bpy.context.object.data.materials.append(solid(col, 0.5, emit=14.0))
    light("AREA", (-0.5, -0.35, 0.3), (0, 0, 0), 2.6, (0.55, 0.65, 1.0), 0.3)
    light("AREA", (0.45, 0.15, 0.2), (0, 0, 0), 4.0, (1.0, 0.4, 0.45), 0.15)
    light("SPOT", (0.1, 0.2, 0.5), (0, 0, 0), 3.0, (1.0, 0.8, 0.6), 0.03, 60)
    bpy.context.scene["standard_view"] = True
    camera((0.03, -0.46, 0.025), (0.0, 0.0, 0.004), 75, 2.2, (0.0, -0.004, 0.0))

    def apply(t):
        root.rotation_euler = (R90 - 0.06, 0, -0.22 + 0.16 * ease(t / D))
    return apply


# ------------------------------------------------------------------ 03  the apps land as they are named
def s03(key, B, D):
    kit.hdri_world("brown_photostudio_02", "2k", 0.22, 40)
    box((0, 0.6, -0.03), (3, 3, 0.04), tinted("wood_table_001", (0.35, 0.3, 0.3), 1.2, 0.22), bevel=0, per_metre=1)
    box((0, 1.25, 0.8), (3, 0.05, 1.8), tinted("blue_plaster_wall", (0.12, 0.14, 0.3), 1.0), bevel=0)
    names = ("YouTube", "TikTok", "Snapchat", "Instagram", "Facebook", "X", "Reddit", "Twitch")
    tiles = []
    for i, name in enumerate(names):
        r, c = i // 2, i % 2
        home = ((c - 0.5) * 0.125 + (0.004 if r % 2 else -0.004), 0.0, 0.435 - r * 0.118)
        o = phone.icon_tile(name.lower(), 0.096, home, (R90 + math.radians(-3), 0, math.radians((c - 0.5) * -14)), glow=0.95)
        tiles.append((o, home, B.get(name, 0.5 + 0.7 * i)))
    light("AREA", (-0.7, -0.7, 0.8), (0, 0, 0.25), 11, (1.0, 0.9, 0.8), 0.7)
    light("AREA", (0.8, -0.2, 0.5), (0, 0, 0.25), 7, (0.45, 0.6, 1.0), 0.4)
    light("AREA", (0.2, 0.8, 0.7), (0, 0, 0.2), 14, (1.0, 0.45, 0.6), 0.5)
    bpy.context.scene["standard_view"] = True
    camera((0.08, -1.30, 0.25), (0.0, 0.0, 0.175), 70, 2.8, (0, -0.01, 0.3))

    def apply(t):
        for o, home, t0 in tiles:
            pop(o, t, t0 - 0.12, 0.4, drop=0.07, home=home)
    return apply


# ------------------------------------------------------------------ 04  Ofcom's list, hundreds long
def s04(key, B, D):
    studio.build()
    h = performer(key)
    F = studio.FACE
    t1, t2 = B.get("Ofcom", 0.5), B.get("hundreds", 2.9)
    ofcom_home = (studio.BX, F, 2.07)
    ofcom = card(C("ofcom"), 0.92, 0.353, ofcom_home, math.radians(1.5))
    big_home = (-0.30, F - 0.03, 1.33)
    big = card(C("hundreds"), 0.56, 0.224, big_home, math.radians(-4))
    r = random.Random(7)
    apps = ("youtube", "tiktok", "snapchat", "instagram", "facebook", "x", "reddit", "twitch")
    minis, prev = [], None
    for i in range(30):
        col, row = i % 5, i // 5
        home = (-0.66 + col * 0.205 + r.uniform(-0.015, 0.015), F - 0.001 * (i % 4), 1.75 - row * 0.19 + r.uniform(-0.012, 0.012))
        prev = r.choice([a for a in apps if a != prev])
        m = card(os.path.join(phone.TEX, f"icon_{prev}.png"), 0.15, 0.15, home, math.radians(r.uniform(-8, 8)), pin=False)
        minis.append((m, home, t2 - 0.75 + i * 0.035))
    events = [(t1 + 0.15, ofcom_home), (t2 + 0.3, big_home)]

    def apply(t):
        point, amount = studio.reach_amount(t, events)
        h.perform(t, reach=point, amount=amount, explain=0.8 * studio.window(t, t1 + 0.9, t2 - 0.7), look_board=amount)
        studio.pin_in(ofcom, t, t1 - 0.2, ofcom_home, h.hand_at(ofcom_home))
        for m, home, t0 in minis:
            pop(m, t, t0, 0.3, home=home)
        studio.pin_in(big, t, t2 + 0.15, big_home, h.hand_at(big_home))

    wide_camera()
    return apply


# ------------------------------------------------------------------ 05  what stays
def tick(loc):
    root = stage.empty("tick", loc)
    cyl((0, 0, 0), 0.026, 0.012, solid((0.02, 0.5, 0.16), 0.3, coat=1.0, emit=0.35), (R90, 0, 0), root, bevel=0.004)
    cu = bpy.data.curves.new("v", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.004; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(2)
    for p, co in zip(sp.points, ((-0.013, -0.009, 0.0), (-0.004, -0.009, -0.010), (0.014, -0.009, 0.011))): p.co = (*co, 1)
    cu.materials.append(solid((0.95, 0.97, 0.95), 0.4, emit=0.9))
    stage.link(bpy.data.objects.new("v", cu), root)
    return root


def s05(key, B, D):
    kit.hdri_world("studio_small_08", "2k", 0.35, 90)
    box((0, 0.5, -0.03), (3, 2.4, 0.04), kit.tex_mat("wood_table_001", "1k", 1.0), bevel=0, per_metre=1)
    box((0, 0.9, 0.8), (3, 0.05, 1.8), tinted("blue_plaster_wall", (0.16, 0.34, 0.3), 1.0), bevel=0)
    times = (B.get("WhatsApp", 0.8), B.get("Spotify", 2.8), B.get("school tools", 3.4), B.get("YouTube Kids", 5.0))
    items = []
    for i, (app, t0) in enumerate(zip(("whatsapp", "spotify", None, "youtubekids"), times)):
        r, c = i // 2, i % 2
        home = ((c - 0.5) * 0.128, 0.0, 0.40 - r * 0.145)
        rot = (R90 + math.radians(-3), 0, math.radians((c - 0.5) * -12))
        if app:
            o = phone.icon_tile(app, 0.103, home, rot, glow=0.95)
        else:
            o = stage.empty("school", home); o.rotation_euler = rot
            side = phone.solid("iconside", (0.55, 0.55, 0.57), 0.22, 1.0)
            phone.slab("sbody", 0.103, 0.103, 0.023, 0.0165, side, o, bevel=0.0026)
            phone.sheet("sface", 0.101, 0.101, 0.0228, phone.picture(C("school"), 0.9), o, (0, 0, 0.0085))
        badge = tick((home[0] + 0.045, -0.035, home[2] + 0.047))
        items.append((o, home, badge, t0))
    kit.load_model("stationery_supplies", (0.0, -0.05, -0.01), (0, 0, math.radians(8)), 0.85)
    kit.load_model("book_encyclopedia_set_01", (0.20, 0.30, -0.01), (0, 0, math.radians(-20)), 0.5)
    kit.load_model("potted_plant_04", (-0.24, 0.28, -0.01), (0, 0, 0), 0.9)
    light("AREA", (-0.7, -0.7, 0.8), (0, 0, 0.25), 12, (1.0, 0.9, 0.78), 0.7)
    light("AREA", (0.8, -0.2, 0.5), (0, 0, 0.25), 6, (0.6, 0.85, 1.0), 0.4)
    light("AREA", (0.1, 0.55, 0.7), (0, 0, 0.2), 8, (0.6, 1.0, 0.75), 0.4)
    bpy.context.scene["standard_view"] = True
    camera((0.05, -1.18, 0.40), (0.0, 0.0, 0.255), 70, 2.8, (0, -0.01, 0.33))

    def apply(t):
        for o, home, badge, t0 in items:
            pop(o, t, t0 - 0.12, 0.4, drop=0.07, home=home)
            pop(badge, t, t0 + 0.22, 0.3)
    return apply


# ------------------------------------------------------------------ 06  how ages get checked
def s06(key, B, D):
    studio.build()
    h = performer(key)
    F = studio.FACE
    top_home = (studio.BX, F, 2.09)
    top = card(C("check"), 0.84, 0.322, top_home, math.radians(-1.5))
    slots = ((-0.47, F - 0.004, 1.54), (-0.02, F - 0.006, 1.57), (-0.48, F - 0.008, 1.05), (-0.04, F - 0.010, 1.07))
    names = ("photo ID", "bank records", "digital ID", "face scan")
    files = ("id_photo", "id_bank", "id_digital", "id_face")
    cards, lines, events = [], [], []
    for i, (slot, name, f) in enumerate(zip(slots, names, files)):
        c = card(C(f), 0.36, 0.389, slot, math.radians((-3, 2.5, 2, -3)[i]))
        t0 = B.get(name, 2.7 + 0.85 * i)
        cards.append((c, slot, t0))
        start = (studio.BX + (slot[0] - studio.BX) * 0.35, F - 0.016, 1.92 if i < 2 else 1.80)
        end = (slot[0], F - 0.016, slot[2] + 0.20)
        mid = ((start[0] + end[0]) / 2 + 0.015, F - 0.016, (start[2] + end[2]) / 2)
        if i < 2: lines.append((stage.Line([start, mid, end], radius=0.0055), t0 - 0.35))
        events.append((t0, slot))
    t_top = B.get("check ages", 1.1)

    def apply(t):
        point, amount = studio.reach_amount(t, events, rise=0.42, hold=0.35)
        h.perform(t, reach=point, amount=amount, explain=0.8 * studio.window(t, 0.15, events[0][0] - 0.9), look_board=amount * 0.8)
        studio.pin_in(top, t, t_top - 0.8, top_home, h.hand_at(top_home))
        for c, slot, t0 in cards:
            studio.pin_in(c, t, t0 - 0.12, slot, h.hand_at(slot), 0.4)
        for line, t0 in lines:
            line.draw((t - t0) / 0.35)

    wide_camera()
    return apply


# ------------------------------------------------------------------ 07  the fine
def notes(x, y, n, seed, face, edge):
    r = random.Random(seed)
    root = stage.empty("stack", (x, y, 0))
    sheets = []
    for i in range(n):
        s = stage.empty("n", (r.uniform(-0.003, 0.003), r.uniform(-0.002, 0.002), 0.0052 * i), root)
        s.rotation_euler = (0, 0, r.uniform(-0.05, 0.05))
        box((0, 0, 0.0025), (0.150, 0.078, 0.0048), edge, bevel=0.0006, parent=s)
        phone.sheet("top", 0.148, 0.076, 0.002, face, s, (0, 0, 0.0051))
        sheets.append(s)
    return sheets


def s07(key, B, D):
    kit.hdri_world("brown_photostudio_02", "2k", 0.3, 120)
    box((0, 0.4, -0.025), (2.4, 1.8, 0.04), tinted("wood_table_001", (0.28, 0.22, 0.2), 1.2, 0.2), bevel=0, per_metre=1)
    box((0, 1.0, 0.6), (3, 0.05, 1.8), tinted("blue_plaster_wall", (0.1, 0.12, 0.2), 1.0), bevel=0)
    face, edge = stage.printed(C("note"), 0.05, 0.6), solid((0.36, 0.45, 0.38), 0.8)
    t1, t2 = B.get("eighteen million", 1.9), B.get("ten percent", 3.2)
    stacks = []
    for k, (x, y, n) in enumerate(((-0.155, 0.05, 20), (0.005, 0.10, 32), (0.165, 0.04, 25), (-0.07, -0.09, 9), (0.095, -0.10, 6))):
        stacks.append((notes(x, y, n, k, face, edge), 0.15 + 0.12 * k))
    gold = solid((1.0, 0.62, 0.09), 0.3, 0.55, emit=0.55, coat=0.5)
    big_home = (0.0, 0.08, 0.325)
    big = stage.empty("big", big_home)
    stage.text("£18M", 0.145, gold, (0, 0, 0), ANTON, extrude=0.014, bevel=0.0022, parent=big)
    chart_home = (-0.02, 0.02, 0.465)
    chart = stage.empty("chart", chart_home)
    def wedge(a0, a1, m, lift):
        pts = [(0, 0)] + [(0.062 * math.cos(a0 + (a1 - a0) * i / 48), 0.062 * math.sin(a0 + (a1 - a0) * i / 48)) for i in range(49)]
        n = len(pts); verts = [(x, -0.012, z) for x, z in pts] + [(x, 0.012, z) for x, z in pts]
        faces = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::-1] for i in range(n)]
        o = kit.mesh(verts, faces, m); o.parent = chart; o.location = lift
        md = o.modifiers.new("bv", "BEVEL"); md.width = 0.0016; md.segments = 3
    a = math.radians(90)
    wedge(a - math.tau * 0.1, a, gold, (0.004, -0.006, 0.013))
    wedge(a, a + math.tau * 0.9, solid((0.09, 0.13, 0.25), 0.3, 0.6), (0, 0, 0))
    stage.text("10%", 0.05, solid((0.97, 0.95, 0.9), 0.5, emit=0.7), (0.108, 0, 0.012), ANTON, parent=chart)
    light("AREA", (-0.6, -0.5, 0.8), (0, 0, 0.15), 9, (1.0, 0.86, 0.66), 0.5)
    light("AREA", (0.7, -0.1, 0.4), (0, 0, 0.15), 5, (0.45, 0.6, 1.0), 0.3)
    light("SPOT", (0.1, 0.45, 0.85), (0, 0.02, 0.1), 14, (1.0, 0.7, 0.4), 0.05, 60)
    camera((0.07, -1.20, 0.55), (0.0, 0.03, 0.265), 64, 3.2, (0.0, 0.06, 0.25))

    def apply(t):
        for sheets, t0 in stacks:
            up = int(len(sheets) * ease((t - t0) / max(0.8, t1 - t0)))
            for i, s in enumerate(sheets): show(s, i <= up)
        pop(big, t, t1 - 0.15, 0.45, drop=0.05, home=big_home)
        pop(chart, t, t2 - 0.15, 0.45, home=chart_home)
        chart.rotation_euler = (0, 0, 0.35 * (1 - ease((t - t2) / 0.8)))
    return apply


def curtain(y, m, w=4.2, h=3.0, nx=320, nz=60):
    """Hanging pleats: deep at the floor, gathered at the rail."""
    verts, faces = [], []
    for j in range(nz + 1):
        z = h * j / nz
        for i in range(nx + 1):
            x = (i / nx - 0.5) * w
            depth = 0.055 + 0.025 * (1 - j / nz)
            verts.append((x, y + depth * math.sin(x * 34 + 1.3 * math.sin(x * 7.1) + 0.25 * math.sin(z * 2.3 + x * 3)), z))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i; faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = kit.mesh(verts, faces, m)
    uv = o.data.uv_layers.new()
    for p in o.data.polygons:
        p.use_smooth = True
        for li in p.loop_indices:
            co = o.data.vertices[o.data.loops[li].vertex_index].co; uv.data[li].uv = (co.x * 2, co.z * 2)


# ------------------------------------------------------------------ 08  the minister's words: an empty lectern
def s08(key, B, D):
    kit.hdri_world("brown_photostudio_02", "2k", 0.15, 150)
    box((0, 0, -0.03), (5, 4, 0.06), kit.tex_mat("wood_floor", "1k", 1.0), bevel=0, per_metre=0.7)
    curtain(1.25, tinted("cotton_jersey", (0.05, 0.085, 0.26), 1.0, 0.8))
    wood = tinted("wood_table_001", (0.75, 0.55, 0.4), 1.0, 0.35)
    box((0, 0.1, 0.52), (0.62, 0.40, 1.04), wood, bevel=0.018)
    box((0, -0.11, 0.55), (0.46, 0.02, 0.70), wood, bevel=0.01)
    box((0, 0.07, 1.075), (0.72, 0.50, 0.05), wood, (math.radians(9), 0, 0), bevel=0.014)
    gold = solid((0.8, 0.55, 0.18), 0.25, 1.0)
    box((0, -0.13, 0.93), (0.30, 0.008, 0.018), gold, bevel=0.003)
    black = solid((0.015, 0.015, 0.018), 0.3, 0.8)
    for x in (-0.11, 0.11):
        line = stage.Line([(x, 0.05, 1.10), (x * 0.95, -0.02, 1.30), (x * 0.5, -0.12, 1.42)], (0.02, 0.02, 0.025), 0.006)
        line.draw(1.0)
        cyl((x * 0.45, -0.14, 1.435), 0.020, 0.075, black, (math.radians(62), 0, math.radians(-x * 120)), bevel=0.012)
        cyl((x, 0.05, 1.105), 0.024, 0.02, black)
    light("SPOT", (-0.6, -1.1, 2.7), (0, 0.05, 1.1), 170, (1.0, 0.86, 0.66), 0.1, 55)
    light("AREA", (1.3, -0.9, 1.4), (0, 0, 1.0), 14, (0.55, 0.7, 1.0), 1.0)
    light("AREA", (-1.1, 0.8, 2.0), (0, 1.25, 1.3), 25, (0.35, 0.5, 1.0), 0.6)
    light("AREA", (1.2, 0.7, 0.9), (0, 1.25, 1.0), 10, (1.0, 0.55, 0.3), 0.4)
    camera((0.35, -3.1, 1.45), (0.0, 0.05, 1.12), 62, 2.2, (0.0, -0.1, 1.3))
    return lambda t: None


# ------------------------------------------------------------------ 09  the host to camera: whose job it is
def s09(key, B, D):
    studio.build()
    h = performer(key, x=0.20, turn=-0.16)
    t1 = B.get("tech companies", 1.1)
    home = (-0.37, studio.FACE, 1.70)
    onus = card(C("onus"), 0.40, 0.338, home, math.radians(-3))
    for i, app in enumerate(("youtube", "tiktok", "snapchat", "instagram")):
        card(os.path.join(phone.TEX, f"icon_{app}.png"), 0.15, 0.15, (-0.47 + 0.17 * (i % 2) + 0.01 * i, studio.FACE, 1.36 - 0.17 * (i // 2)), math.radians((-5, 4, 3, -4)[i]))

    def apply(t):
        point, amount = studio.reach_amount(t, [(t1, home)], hold=0.9)
        h.perform(t, reach=point, amount=amount, explain=max(studio.window(t, -0.3, t1 - 0.8, 0.35), studio.window(t, t1 + 1.1, D + 1)), look_board=amount * 0.5)
        studio.pin_in(onus, t, t1 - 0.15, home, h.hand_at(home))

    camera((0.06, -3.5, 1.52), (-0.02, -0.3, 1.45), 66, 2.2, (0.2, -0.65, 1.62))
    return apply


# ------------------------------------------------------------------ 10  Australia
AUS = [(113.2, -22), (113.7, -24.5), (115, -28), (115.7, -32), (115, -34.3), (118, -35), (123.5, -33.9), (126, -32.3), (131, -31.5), (133.5, -32.2),
       (135.7, -34.8), (137.8, -33), (137.5, -35.2), (139.5, -36), (141, -38.1), (144.7, -38.4), (146.4, -39.1), (149.9, -37.5), (151.3, -33.8),
       (153.1, -30.5), (153.6, -28.2), (153.2, -25), (150.8, -22.6), (149, -20.3), (146.3, -19), (145.4, -16), (143.8, -14.5), (142.5, -10.7),
       (141.6, -12.9), (141.4, -16.3), (140.2, -17.7), (137.8, -16.2), (135.5, -14.8), (136.8, -12.2), (133, -11.5), (131, -12.2), (129.4, -14.9),
       (127.8, -14.4), (125, -15.5), (122.2, -17.2), (121, -19.5), (117, -20.7), (114.2, -21.8)]
TAS = [(144.7, -40.8), (148.3, -40.9), (148, -43), (146.8, -43.6), (145.5, -42.5)]


def land(points, k, m, edge, parent):
    pts = [((lon - 133.5) * k, (lat + 27) * k * 1.12) for lon, lat in points]
    n = len(pts); verts = [(x, y, 0) for x, y in pts] + [(x, y, 0.03) for x, y in pts]
    faces = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::-1] for i in range(n)]
    o = kit.mesh(verts, faces, m); o.parent = parent
    md = o.modifiers.new("bv", "BEVEL"); md.width = 0.004; md.segments = 3
    cu = bpy.data.curves.new("coast", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0028
    sp = cu.splines.new("POLY"); sp.points.add(n - 1); sp.use_cyclic_u = True
    for p, (x, y) in zip(sp.points, pts): p.co = (x, y, 0.031, 1)
    cu.materials.append(edge); stage.link(bpy.data.objects.new("coast", cu), parent)


def s10(key, B, D):
    kit.hdri_world("studio_small_08", "2k", 0.12, 40)
    box((0, 0.2, -0.04), (2.4, 2.4, 0.05), tinted("wood_table_001", (0.07, 0.13, 0.2), 1.4, 0.16), bevel=0, per_metre=1)
    t1, t2 = B.get("Australia", 0.9), B.get("age checks", 2.9)
    gold = solid((0.9, 0.52, 0.10), 0.35, 0.6)
    edge = solid((1.0, 0.75, 0.3), 0.4, emit=3.0)
    aus = stage.empty("aus", (0, 0.0, 0.0))
    k = 0.0105
    land(AUS, k, gold, edge, aus); land(TAS, k, gold, edge, aus)
    pin_home = (0.07, -0.02, 0.17)
    pin = stage.empty("pin", pin_home)
    red = solid((0.6, 0.02, 0.03), 0.2, coat=1.0, emit=0.15)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.026, location=(0, 0, 0)); o = bpy.context.object; o.parent = pin; o.data.materials.append(red); bpy.ops.object.shade_smooth()
    cyl((0, 0, -0.06), 0.003, 0.11, solid((0.7, 0.7, 0.72), 0.25, 1.0), parent=pin)
    sign_home = (0.0, -0.10, 0.31)
    sign = card(C("agecheck"), 0.27, 0.108, sign_home, math.radians(-3), pin=False)
    light("AREA", (-0.7, -0.4, 0.7), (0, 0, 0), 7, (0.6, 0.75, 1.0), 0.5)
    light("AREA", (0.6, 0.4, 0.4), (0, 0, 0), 6, (1.0, 0.6, 0.3), 0.3)
    light("SPOT", (0.0, -0.2, 1.1), (0, 0, 0), 12, (1.0, 0.9, 0.75), 0.05, 50)
    camera((0.0, -0.98, 0.92), (0.0, -0.01, 0.075), 62, 3.5, (0.0, -0.05, 0.05))

    def apply(t):
        aus.location = (0, 0, 0.045 * ease((t - t1 + 0.1) / 0.5))
        pop(pin, t, t1 - 0.1, 0.4, drop=0.12, home=pin_home)
        pop(sign, t, t2 - 0.15, 0.4, home=sign_home)
    return apply


# ------------------------------------------------------------------ 11  the unregulated corners: a door left ajar
def s11(key, B, D):
    kit.hdri_world("studio_small_08", "2k", 0.04, 60)
    floor = kit.tex_mat("wood_floor", "1k", 1.0, 0.3)
    box((0, 0.5, -0.03), (2.4, 4.0, 0.06), floor, bevel=0, per_metre=0.8)
    wall = tinted("blue_plaster_wall", (0.07, 0.09, 0.16), 1.0)
    box((-0.88, 1.0, 1.3), (0.82, 0.14, 2.6), wall, bevel=0.004)
    box((0.88, 1.0, 1.3), (0.82, 0.14, 2.6), wall, bevel=0.004)
    box((0, 1.0, 2.38), (0.96, 0.14, 0.56), wall, bevel=0.004)
    trim = solid((0.55, 0.52, 0.48), 0.45)
    for x in (-0.49, 0.49): box((x, 0.925, 1.05), (0.07, 0.03, 2.10), trim, bevel=0.006)
    box((0, 0.925, 2.12), (1.05, 0.03, 0.07), trim, bevel=0.006)
    box((0, 1.55, 1.2), (1.4, 0.05, 2.4), solid((0.7, 0.28, 0.65), 0.8, emit=2.2), bevel=0)
    hinge = stage.empty("hinge", (-0.45, 0.96, 0.0))
    door = tinted("wood_table_001", (0.5, 0.35, 0.28), 1.0, 0.4)
    box((0.45, 0, 1.04), (0.90, 0.045, 2.08), door, bevel=0.006, parent=hinge)
    for z in (0.55, 1.55): box((0.45, -0.03, z), (0.62, 0.012, 0.74), door, bevel=0.008, parent=hinge)
    cyl((0.80, -0.06, 1.02), 0.028, 0.05, solid((0.8, 0.6, 0.25), 0.2, 1.0), (R90, 0, 0), hinge, bevel=0.012)
    t1, t2, t3 = B.get("YouTube", 0.5), B.get("Meta", 0.9), B.get("unregulated corners", 3.1)
    tiles = []
    for app, home, t0 in (("youtube", (-0.17, -0.45, 1.30), t1), ("instagram", (0.17, -0.45, 1.33), t2), ("facebook", (0.02, -0.52, 1.06), t2 + 0.15)):
        o = phone.icon_tile(app, 0.21, home, (R90, 0, 0), glow=0.9)
        tiles.append((o, Vector(home), t0))
    light("AREA", (0.1, 1.35, 1.4), (0.2, 0.0, 0.6), 45, (1.0, 0.5, 0.85), 0.7)
    light("AREA", (-0.9, -1.1, 2.1), (0, 0.3, 1.0), 24, (0.45, 0.6, 1.0), 0.8)
    light("AREA", (0.9, -1.4, 1.3), (0, -0.4, 1.2), 6, (1.0, 0.85, 0.7), 0.6)
    camera((0.12, -2.75, 1.38), (0.0, 0.4, 1.17), 55, 2.6, (0.0, -0.45, 1.25))

    def apply(t):
        swing = ease((t - t3 + 0.3) / 1.6)
        hinge.rotation_euler = (0, 0, math.radians(26 + 30 * swing))
        for i, (o, home, t0) in enumerate(tiles):
            pop(o, t, t0 - 0.12, 0.4)
            drift = ease((t - t3 - 0.1 * i) / 2.0)
            o.location = home.lerp(Vector((0.18, 1.15, 1.2)), drift * 0.72) + Vector((0, 0, 0.012 * math.sin(t * 2 + i * 2)))
            o.rotation_euler = (R90, drift * (0.5 - 0.4 * i), 0.12 * math.sin(t * 1.3 + i))
    return apply


# ------------------------------------------------------------------ 12  the host asks, and says goodbye
def s12(key, B, D):
    studio.build()
    h = performer(key, x=0.02, turn=-0.04)
    t1, t2, t3 = B.get("move the problem", 1.4), B.get("Tell me below", 2.6), B.get("See you", 5.0)
    q_home = (studio.BX + 0.14, studio.FACE, 2.14)
    q = card(C("question"), 0.66, 0.275, q_home, math.radians(-2))
    c_home = (-0.38, studio.FACE, 1.68)
    comment = card(C("comment"), 0.36, 0.112, c_home, math.radians(4))
    for i, app in enumerate(("youtube", "tiktok", "snapchat")):
        card(os.path.join(phone.TEX, f"icon_{app}.png"), 0.14, 0.14, (-0.56 + 0.04 * (i % 2), studio.FACE, 1.42 - 0.17 * i), math.radians((-5, 4, -3)[i]))
    for i, app in enumerate(("instagram", "facebook", "x")):
        card(os.path.join(phone.TEX, f"icon_{app}.png"), 0.14, 0.14, (0.26 + 0.03 * (i % 2), studio.FACE, 1.62 - 0.17 * i), math.radians((4, -5, 3)[i]))

    def apply(t):
        wave_k = clamp((t - t3 + 0.3) / 0.55)
        explain = studio.window(t, 0.2, t3 - 0.8)
        h.perform(t, explain=explain, wave_k=wave_k)
        show(q, True)
        studio.pin_in(comment, t, t2 - 0.15, c_home, (-0.2, -0.3, 1.4))

    camera((0.03, -3.6, 1.56), (0.0, -0.3, 1.53), 62, 2.2, (0.02, -0.65, 1.65))
    return apply


def _wrap(key, fn):
    def build():
        data = BEATS.get(key, {})
        D = TIMING.get(key, 4.0)
        apply = fn(key, data.get("beats", {}), D)
        STATE["apply"] = apply
        t = os.environ.get("STILL_T")
        apply(float(t) if t else D * 0.92)
    return build


SHOTS = {k: _wrap(k, f) for k, f in (("01", s01), ("01a", s01a), ("02", s02), ("03", s03), ("04", s04), ("05", s05), ("06", s06),
                                      ("07", s07), ("08", s08), ("09", s09), ("10", s10), ("11", s11), ("12", s12))}
