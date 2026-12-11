"""The studio half: the host works a real board like a journalist. Cut-out pictures and cards are pinned by hand, red lines
come out of a marker as the hand moves, numbers roll. Same 12.5 drawings a second and same timing as the 3D looks.
  blender -b --factory-startup --python studio.py -- props          cut-outs from blend/cinema.blend  -> media/props/*.png
  blender -b --factory-startup --python studio.py -- still 3.6 4.8  test stills -> media/stills/studio-*.png
  blender -b --factory-startup --python studio.py -- anim           blend/studio.blend and media/frames/studio/ (the two studio beats)
Then:  bash half.sh"""
import array, bpy, json, math, os, random, sys, wave
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vrm

FPS = 12.5
argv = sys.argv[sys.argv.index("--") + 1:]
MODE, ARGS = argv[0], argv[1:]
PROPS = {  # cut-out name: object name prefixes in the cinema scene, and the camera's side angle
    "house": (("home_",), -0.45), "coins": (("coin",), 0.35), "vault": (("safe", "hole", "rim", "rivet", "door", "wheel", "spoke"), 0.3),
    "chest": (("chest", "band", "lid", "lock"), -0.35),
}
MY_HOST = os.environ.get("HOST_VRM")          # a private character file, never copied into this public repo
HOST_FILE = MY_HOST or "hair-male"
SKIN = {} if MY_HOST else {"SKIN": (0.60, 0.40, 0.30), "MOUTH": (0.75, 0.5, 0.45), "Tops": (0.30, 0.36, 0.55)}
SLEEVE = "#eca60e" if MY_HOST else "#38486b"

# ------------------------------------------------------------------ cut-outs from the 3D scene
def render_props():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "blend", "cinema.blend"))
    sc = bpy.context.scene
    sc.frame_set(int(3.0 * FPS))
    meshes = [o for o in sc.collection.objects if o.type == "MESH"]
    for o in sc.collection.objects:
        if o.instance_type == "COLLECTION": o.instance_type = "NONE"
    cam = bpy.data.objects.new("propcam", bpy.data.cameras.new("propcam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"
    sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 900
    sc.view_settings.exposure = 1.1
    os.makedirs(os.path.join(HERE, "media", "props"), exist_ok=True)
    for name, (prefixes, yaw) in PROPS.items():
        sc.frame_set(int((8.0 if name == "vault" else 3.0) * FPS))
        if name == "coins": mine = [o for o in meshes if o.name.startswith("coin") and o.name[4:5].isdigit()]
        else: mine = [o for o in meshes if o.name.startswith(prefixes)]
        for o in meshes: o.hide_render = o not in mine
        pts = [o.matrix_world @ Vector(c) for o in mine for c in o.bound_box]
        lo = Vector(map(min, zip(*pts))); hi = Vector(map(max, zip(*pts))); mid = (lo + hi) / 2
        look = Vector((math.sin(yaw), -math.cos(yaw), 0.32)).normalized()
        cam.location = mid + look * 20
        cam.rotation_euler = (-look).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = max((hi - lo).x * 1.2, (hi - lo).z * 1.28, 1.0)
        sc.render.filepath = os.path.join(HERE, "media", "props", name + ".png")
        bpy.ops.render.render(write_still=True)
        print("PROP", name, len(mine), "parts")

# ------------------------------------------------------------------ small tools
FRAME = [1]
def key(o, *paths):
    for p in paths: o.keyframe_insert(p, frame=FRAME[0])

def clamp(t): return max(0.0, min(1.0, t))
def ease(t):
    t = clamp(t); return t * t * (3 - 2 * t)
def back(t):
    t = clamp(t) - 1; s = 1.5
    return t * t * ((s + 1) * t + s) + 1

def lin(c): return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)
def hexc(h): return lin(tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))

_MATS = {}
def material(color, rough=0.85, emit=0.0, metal=0.0):
    k = (color, rough, emit, metal)
    if k not in _MATS:
        m = bpy.data.materials.new("m"); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        c = (*hexc(color), 1)
        b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        b.inputs["Specular IOR Level"].default_value = 0.2
        if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
        _MATS[k] = m
    return _MATS[k]

def grain(name, dark, light, scale, bump, stretch=(1, 1, 1)):
    """A noisy surface: paper, cork, plaster or wood (stretched noise)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links; b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord"); mp = nd.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    ln.new(tc.outputs["Object"], mp.inputs["Vector"])
    def noise(s, detail):
        n = nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = detail
        ln.new(mp.outputs["Vector"], n.inputs["Vector"]); return n.outputs["Fac"]
    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.36; ramp.color_ramp.elements[0].color = (*hexc(dark), 1)
    ramp.color_ramp.elements[1].position = 0.62; ramp.color_ramp.elements[1].color = (*hexc(light), 1)
    ln.new(noise(scale, 8), ramp.inputs[0]); ln.new(ramp.outputs[0], b.inputs["Base Color"])
    bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.008
    ln.new(noise(scale * 18, 5), bp.inputs["Height"]); ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.8; b.inputs["Specular IOR Level"].default_value = 0.2
    return m

def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; return o

def mesh_obj(name, verts, faces, m, loc, parent):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(m)
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc; return o

def box(name, size, m, loc, parent=None, bevel=0.008, turn=0.0):
    x, y, z = (s / 2 for s in size)
    v = [(sx * x, sy * y, sz * z) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    o = mesh_obj(name, v, f, m, loc, parent); o.rotation_euler = (0, 0, turn)
    if bevel:
        md = o.modifiers.new("bevel", "BEVEL"); md.width = bevel; md.segments = 2
    return o

def tube(name, a, b, r1, r2, m, parent=None, seg=20):
    a, b = Vector(a), Vector(b); d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    v = []
    for z, r in ((0.0, r1), (d.length, r2)):
        v += [tuple(q @ Vector((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z))) for i in range(seg)]
    f = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
    o = mesh_obj(name, v, f, m, a, parent)
    for p in o.data.polygons[:seg]: p.use_smooth = True
    return o

def quad(name, w, h, m, loc, parent=None):
    """A flat sheet facing the camera (-Y)."""
    o = mesh_obj(name, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], m, loc, parent)
    layer = o.data.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): layer.data[i].uv = c
    return o

def picture_material(path, sequence=None):
    img = bpy.data.images.load(path, check_existing=not sequence)
    m = bpy.data.materials.new("pic"); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links; b = nd["Principled BSDF"]
    tex = nd.new("ShaderNodeTexImage"); tex.image = img; tex.extension = "CLIP"
    if sequence:                                                  # a moving picture: the card plays a clip
        img.source = "SEQUENCE"
        first, length, start = sequence
        tex.image_user.frame_start = start; tex.image_user.frame_duration = length; tex.image_user.frame_offset = first - 1
        tex.image_user.use_auto_refresh = True; tex.image_user.use_cyclic = True
    ln.new(tex.outputs["Color"], b.inputs["Base Color"]); ln.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.12; b.inputs["Roughness"].default_value = 0.8; b.inputs["Specular IOR Level"].default_value = 0.1
    ln.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    return m

def cutout(name, w, loc, parent):
    return quad(name, w, w, picture_material(os.path.join(HERE, "media", "props", name + ".png")), loc, parent)

def text(body, size, color, loc, parent, font="anton", align="CENTER", space=1.05):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"; cu.space_character = space
    path = {"anton": os.path.join(HERE, "..", "..", "essay", "fonts", "Anton-Regular.ttf"), "serif": r"C:\Windows\Fonts\georgiab.ttf",
            "italic": r"C:\Windows\Fonts\georgiai.ttf"}[font]
    cu.font = bpy.data.fonts.load(os.path.abspath(path), check_existing=True)
    cu.materials.append(material(color, emit=0.08))
    o = bpy.data.objects.new("t_" + body, cu); link(o, parent); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0)
    return o

def pin(parent, x, z):
    o = tube("pin", (x, -0.04, z), (x, -0.22, z), 0.07, 0.11, material("#c1121f", 0.3), parent)
    return o

def card(name, w, h, loc, parent, color="#fbfaf6", tilt=0.0, pinned=True):
    root = empty(name, loc, parent); root.rotation_euler = (0, tilt, 0)
    quad(name + "_sheet", w, h, material(color), (0, 0, 0), root)
    if pinned: pin(root, 0, h / 2 - 0.18)
    return root

class Line:
    """A marker line on the board. Draws on, and can say where its end is so a hand can follow it."""
    def __init__(self, name, ctrl, parent, radius=0.04):
        P = [Vector(p) for p in ctrl]
        P = [P[0]] + P + [P[-1]]
        self.pts = []
        for i in range(1, len(P) - 2):                              # Catmull-Rom through the control points
            for j in range(8):
                t = j / 8
                self.pts.append(0.5 * (2 * P[i] + (P[i + 1] - P[i - 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t * t
                                       + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * t ** 3))
        self.pts.append(P[-2])
        cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius; cu.bevel_resolution = 3; cu.use_fill_caps = True
        cu.bevel_factor_mapping_end = "SPLINE"
        sp = cu.splines.new("POLY"); sp.points.add(len(self.pts) - 1)
        for p, co in zip(sp.points, self.pts): p.co = (*co, 1)
        cu.materials.append(material("#c1121f", 0.4, 0.2))
        self.o = bpy.data.objects.new(name, cu); link(self.o, parent)
        self.len = [0.0]
        for a, b in zip(self.pts, self.pts[1:]): self.len.append(self.len[-1] + (b - a).length)

    def at(self, u):
        want = clamp(u) * self.len[-1]
        for i in range(1, len(self.len)):
            if self.len[i] >= want:
                k = (want - self.len[i - 1]) / max(1e-6, self.len[i] - self.len[i - 1])
                return self.pts[i - 1].lerp(self.pts[i], k)
        return self.pts[-1]

    def draw(self, u, on=True):
        self.o.data.bevel_factor_end = clamp(u); self.o.data.keyframe_insert("bevel_factor_end", frame=FRAME[0])
        self.o.hide_render = self.o.hide_viewport = not on or u <= 0.001; key(self.o, "hide_render", "hide_viewport")

def scribble(name, cx, cz, rx, rz, y, parent, seed):
    r = random.Random(seed)
    pts = []
    for i in range(12):
        a = math.radians(115) - i * math.radians(38)
        pts.append((cx + (rx + r.uniform(-.07, .07) + i * 0.01) * math.cos(a), y, cz + (rz + r.uniform(-.07, .07)) * math.sin(a)))
    return Line(name, pts, parent, 0.045)

def tree_of(o):
    yield o
    for c in o.children: yield from tree_of(c)

def show(objs, on):
    for o in objs:
        o.hide_render = o.hide_viewport = not on; key(o, "hide_render", "hide_viewport")

# ------------------------------------------------------------------ the host: full body, and a hands-only rig for close-ups
def pose_arm(h, side, low, fwd, bend, twist):
    sx = -1 if side == "L" else 1
    upper, lower, hand = (h.bone(side + "_" + n) for n in ("UpperArm", "LowerArm", "Hand"))
    h.turn(upper, ("Y", sx * low), ("X", fwd))
    h.turn(lower, ("X", twist), ("Z", sx * bend))
    h.turn(hand, ("Y", sx * 0.1))
    return upper, lower, hand

class HandRig:
    """The same host's right arm alone, placed so the finger grip lands exactly on a point."""
    def __init__(self, sleeve_color=SLEEVE, scale=1.45):
        h = vrm.Host(HOST_FILE)
        vrm.reshade(h, "cinema", SKIN)
        self.h = h; self.scale = scale
        h.arm.rotation_mode = "XYZ"
        bpy.context.view_layer.update()
        self.M0 = h.arm.matrix_world.copy()
        parts = ("UpperArm", "LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little")
        self.meshes = []
        for o in h.meshes:                                         # keep only what moves with the right arm
            ids = {g.index for g in o.vertex_groups if "_R_" in g.name and any(p in g.name for p in parts)}
            keep = [v.index for v in o.data.vertices if sum(g.weight for g in v.groups if g.group in ids) > 0.5]
            if not keep:
                o.hide_render = o.hide_viewport = True
                continue
            o.vertex_groups.new(name="keep_arm").add(keep, 1.0, "REPLACE")
            md = o.modifiers.new("only_arm", "MASK"); md.vertex_group = "keep_arm"
            self.meshes.append(o)
        # fingers curled as if holding a marker or pinching a card
        side = 1 if (self.world("R_Hand") - self.world("R_UpperArm")).x > 0 else -1
        for name, curl in (("Index", (0.35, 0.45, 0.35)), ("Middle", (0.65, 0.85, 0.6)), ("Ring", (0.9, 1.1, 0.8)), ("Little", (1.0, 1.2, 0.9))):
            for i, a in enumerate(curl):
                pb = h.bone(f"R_{name}{i + 1}"); h.turn(pb, ("Y", side * a))
        for i, a in enumerate((0.25, 0.35, 0.3)):
            h.turn(h.bone(f"R_Thumb{i + 1}"), ("Y", side * a * 0.5), ("Z", -side * a * 0.4))
        bpy.context.view_layer.update()
        shoulder, wrist = self.world("R_UpperArm"), self.world("R_Hand")
        self.grip = (self.world("R_Index3") + self.world("R_Thumb3")) / 2
        a = (wrist - shoulder).normalized(); u = Vector((0, 0, 1)); u = (u - a * u.dot(a)).normalized()
        d = Vector((-0.50, 0.55, 0.67)).normalized(); n = Vector((0.1, -1, 0.35)); n = (n - d * n.dot(d)).normalized()
        F0 = Matrix((a, u, a.cross(u))).transposed(); F1 = Matrix((d, n, d.cross(n))).transposed()
        self.R = (F1 @ F0.transposed()).to_4x4()
        # the sleeve carries on out of frame, so a cut-off shoulder can never be seen
        start = self.R @ ((shoulder - self.grip) * scale)
        self.sleeve = tube("sleeve", start + d * 0.05, start - d * 0.9, 0.075 * scale, 0.095 * scale, material(sleeve_color, 0.9))
        self.sleeve_offset = self.sleeve.location.copy()

    def world(self, short):
        return self.h.arm.matrix_world @ self.h.bone(short).head

    def place(self, grip, on):
        self.h.arm.matrix_world = Matrix.Translation(grip) @ self.R @ Matrix.Scale(self.scale, 4) @ Matrix.Translation(-self.grip) @ self.M0
        key(self.h.arm, "location", "rotation_euler", "scale")
        self.sleeve.location = Vector(grip) + self.sleeve_offset; key(self.sleeve, "location")
        show(self.meshes + [self.sleeve], on)

class Presenter:
    def __init__(self):
        h = vrm.Host(HOST_FILE)
        vrm.reshade(h, "cinema", SKIN)
        self.h = h
        h.arm.rotation_mode = "XYZ"; h.arm.location = (0.56, -0.30, 0.0); h.arm.rotation_euler = (0, 0, math.pi)
        self.target = empty("reach_target", (0.4, -0.2, 1.4))
        lower = h.bone("R_LowerArm")
        self.ik = lower.constraints.new("IK"); self.ik.target = self.target; self.ik.chain_count = 2

    def animate(self, f, t, yaw, reach, wrist, talk, viseme, blink, smile, gesture, on):
        h = self.h
        h.arm.rotation_euler = (0, 0, math.pi + yaw); key(h.arm, "rotation_euler")
        nod = math.sin(t * 7.0) * talk
        for side in ("L", "R"):
            rest = (1.28, 0.05, 0.16, 0.0)
            up = (0.85, 0.5, 1.35, -0.7) if side == "R" else (1.05, 0.4, 1.0, -0.4)
            low, fwd, bend, twist = (a + (b - a) * gesture for a, b in zip(rest, up))
            if side == "R" and reach > 0: low, fwd, bend, twist = 1.0, 0.5, 0.9, -0.4
            for pb in pose_arm(h, side, low, fwd + 0.05 * nod, bend + 0.08 * nod, twist): key(pb, "rotation_quaternion")
        self.ik.influence = clamp(reach); self.ik.keyframe_insert("influence", frame=f)
        self.target.location = wrist; key(self.target, "location")
        head, neck, chest = h.bone("C_Head"), h.bone("C_Neck"), h.bone("C_Chest")
        h.turn(head, ("X", -0.05 * nod - 0.02 * math.sin(t * 1.9)), ("Y", 0.03 * math.sin(t * 2.3)), ("Z", -yaw * 0.55))
        h.turn(neck, ("Z", -yaw * 0.2))
        h.turn(chest, ("X", 0.022 * math.sin(t * 1.6)))
        for pb in (head, neck, chest): key(pb, "rotation_quaternion")
        face = {"fun": 0.3}
        if talk > 0: face[viseme] = min(1.0, 0.25 + talk); face["fun"] = 0.12
        if blink: face["blink"] = 1.0
        if smile: face["joy"] = 0.5
        h.set_face(face, f)
        show(h.meshes, on)

# ------------------------------------------------------------------ voice
VOWEL = {"a": "a", "e": "e", "i": "i", "o": "o", "u": "u", "y": "i"}

def envelope(lines, n):
    env = [0.0] * n
    for line in lines["lines"]:
        if line["who"] != "host": continue
        with wave.open(os.path.join(HERE, "audio", line["wav"])) as w:
            sr = w.getframerate(); data = array.array("h", w.readframes(w.getnframes()))
        for i in range(n):
            a = int((i / FPS - line["start"]) * sr)
            if 0 <= a < len(data):
                chunk = data[a:a + int(sr / FPS)]
                env[i] = math.sqrt(sum(v * v for v in chunk) / max(1, len(chunk))) / 32768
    peak = max(env) or 1
    return [min(1.0, (e / peak) ** 0.7 * 1.15) if e > peak * 0.08 else 0.0 for e in env]

def mouth_shape(lines, t):
    for line in lines["lines"]:
        if line["who"] != "host": continue
        for word, a, z in line["words"]:
            if a - 0.03 <= t <= z + 0.03:
                v = [VOWEL[c] for c in word.lower() if c in VOWEL] or ["e"]
                return v[min(len(v) - 1, max(0, int((t - a) / max(0.01, z - a) * len(v))))]
    return "a"

# ------------------------------------------------------------------ the set
def studio_set():
    r = random.Random(11)
    wall = grain("plaster", "#243342", "#32465a", 1.3, 0.5)
    box("wall", (9, 0.2, 5), wall, (0, 0.16, 2.3), bevel=0)
    woods = [grain(f"wood{i}", d, l, 3.0, 0.3, (1, 12, 1)) for i, (d, l) in enumerate((("#4a2f1c", "#7a5233"), ("#573722", "#8a5f3d")))]
    for i in range(26):
        box(f"plank{i}", (0.24, 6, 0.06), woods[i % 2], (-3 + i * 0.245, -2.8, -0.03), bevel=0.006)
    # the board: paper over cork in a timber frame
    quad("board", 1.74, 2.28, grain("paper", "#c4c0b6", "#e6e2d8", 2.2, 0.55), (-0.16, 0.0, 1.55))
    frame = grain("frame", "#2e1d10", "#53371f", 5, 0.2, (10, 1, 1))
    for name, size, loc in (("top", (1.86, 0.09, 0.07), (-0.16, 0.0, 2.72)), ("bottom", (1.86, 0.09, 0.07), (-0.16, 0.0, 0.38)),
                            ("left", (0.07, 0.09, 2.34), (-1.06, 0.0, 1.55)), ("right", (0.07, 0.09, 2.34), (0.74, 0.0, 1.55))):
        box("frame_" + name, size, frame, loc, bevel=0.012)
    box("tray", (1.5, 0.12, 0.03), frame, (-0.16, -0.05, 0.33))
    for i, c in enumerate(("#c1121f", "#1d3557", "#16150f")):
        tube(f"spare_pen{i}", (-0.5 + i * 0.2, -0.07, 0.362), (-0.38 + i * 0.2, -0.07, 0.362), 0.016, 0.016, material(c, 0.4))
    # on-air sign and a shelf of box files
    box("sign", (0.5, 0.08, 0.17), material("#14131a", 0.4), (-0.62, 0.02, 2.92))
    text("ON AIR", 0.11, "#ff3b30", (-0.62, -0.03, 2.92), None, "anton", "CENTER", 1.2)
    for j, z in enumerate((1.05, 1.75, 2.45)):
        box(f"shelf{j}", (0.7, 0.28, 0.035), frame, (1.28, -0.02, z))
        x = 1.0
        while x < 1.55:
            w, hh = r.uniform(0.05, 0.1), r.uniform(0.26, 0.38)
            box(f"file{j}_{x:.2f}", (w, 0.2, hh), material(r.choice(("#a63d40", "#e0b23c", "#4a7c59", "#d9d2c3", "#33547a"))), (x + w / 2, -0.02, z + 0.02 + hh / 2))
            x += w + 0.012
    # a softbox on a stand, and the work desk in front
    metal = material("#2b2d31", 0.35, metal=0.8)
    tube("stand", (-1.38, -0.25, 0.0), (-1.38, -0.25, 1.95), 0.022, 0.018, metal)
    for a in (0.3, 2.4, 4.5):
        tube("leg", (-1.38, -0.25, 0.35), (-1.38 + 0.35 * math.cos(a), -0.25 + 0.35 * math.sin(a), 0.01), 0.014, 0.012, metal)
    box("softbox", (0.34, 0.22, 0.46), material("#17181c", 0.5), (-1.33, -0.3, 2.1), turn=0.5)
    box("softface", (0.3, 0.02, 0.42), material("#fff1d6", 0.9, emit=3.0), (-1.27, -0.41, 2.1), turn=0.5)
    desk = grain("desk", "#3a2616", "#6d4a2c", 4, 0.2, (1, 10, 1))
    box("desktop", (1.25, 0.55, 0.05), desk, (-0.5, -1.0, 0.6), bevel=0.012)
    for x in (-1.08, 0.08):
        for y in (-1.22, -0.78):
            box(f"desk_leg{x}{y}", (0.05, 0.05, 0.58), desk, (x, y, 0.29))
    for i in range(6):
        box(f"sheet{i}", (0.2, 0.27, 0.004), material(r.choice(("#fbfaf6", "#e9e3d2", "#d9c7ae"))), (-0.75 + r.uniform(-.1, .5), -1.0 + r.uniform(-.1, .1), 0.629 + i * 0.004), bevel=0, turn=r.uniform(-0.6, 0.6))
    tube("mug", (-0.98, -0.95, 0.625), (-0.98, -0.95, 0.74), 0.045, 0.05, material("#c1121f", 0.25))
    tube("lamp_base", (0.0, -0.9, 0.625), (0.0, -0.9, 0.645), 0.08, 0.075, metal)
    tube("lamp_arm", (0.0, -0.9, 0.64), (0.05, -0.88, 0.92), 0.01, 0.01, metal)
    tube("lamp_head", (0.05, -0.88, 0.93), (-0.05, -0.92, 0.86), 0.03, 0.075, material("#e0b23c", 0.3, metal=0.6))
    for i, c in enumerate(("#c1121f", "#16150f", "#4a7c59")):
        tube(f"desk_pen{i}", (-0.62 + i * 0.05, -1.17, 0.635), (-0.5 + i * 0.05, -1.12, 0.635), 0.011, 0.011, material(c, 0.4))

def lights():
    def area(name, energy, color, loc, aim, size):
        L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.color = color; L.size = size
        o = bpy.data.objects.new(name, L); link(o); o.location = loc
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    area("key", 38, (1, 0.9, 0.78), (-1.5, -2.0, 2.8), (0, 0, 1.4), 0.9)
    area("fill", 12, (0.75, 0.84, 1.0), (1.9, -2.2, 1.5), (0, 0, 1.3), 2.0)
    area("rim", 16, (1, 0.62, 0.3), (1.25, -0.1, 2.5), (0.5, -0.4, 1.4), 0.4)
    area("desk_glow", 3, (1, 0.75, 0.4), (-0.03, -0.92, 0.86), (-0.3, -1.0, 0.6), 0.12)

# ------------------------------------------------------------------ build and animate
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    lines = json.load(open(os.path.join(HERE, "audio", "lines.json")))
    eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items if "EEVEE" in e.identifier]
    sc.render.engine = eng[0]
    for k, v in dict(taa_render_samples=16, use_shadows=True, shadow_ray_count=2, shadow_step_count=8, use_fast_gi=True,
                     use_taa_reprojection=False, bokeh_max_size=60.0).items():
        try: setattr(sc.eevee, k, v)
        except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.fps = 25; sc.render.fps_base = 2.0
    sc.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try: sc.view_settings.look = look; break
        except Exception: pass
    sc.view_settings.exposure = 0.45
    sc.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.07, 0.11, 1)

    L = lines["lines"]
    cuts = [0.0] + [x["start"] - 0.12 for x in L[1:]] + [lines["duration"]]
    n = int(math.ceil(lines["duration"] * FPS))
    sc.frame_start, sc.frame_end = 1, n
    env = envelope(lines, n)
    studio_set(); lights()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); link(cam); sc.camera = cam
    cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.lens = 50
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8

    # board layouts are drawn in "board units" and shrunk onto the wall
    S = Vector((0.2, 0.1, 0.2))
    A = empty("layout_house", (-0.18, -0.015, 1.45)); A.scale = S
    B = empty("layout_give", (-0.18, -0.015, 1.65)); B.scale = S
    def wp(group, p): return group.location + Vector((p[0] * S.x, p[1] * S.y, p[2] * S.z))

    photo = card("photo", 4.5, 4.2, (0, -0.12, 1.75), A, tilt=-0.045)
    quad("photo_sky", 4.15, 3.55, material("#d9c7ae"), (0, -0.02, 0.15), photo)
    cutout("house", 3.9, (0, -0.1, 0.2), photo)
    text("OMAHA, NEBRASKA", 0.24, "#3b3a36", (0, -0.04, -1.85), photo, "italic")
    ring = scribble("ring", 0.05, 1.45, 0.78, 0.85, -0.42, A, 3)
    arrow = Line("arrow", [(2.45, -0.42, 3.6), (1.7, -0.42, 3.05), (0.95, -0.42, 2.35)], A)
    head = Line("arrowhead", [(1.4, -0.42, 2.38), (0.9, -0.42, 2.3), (1.0, -0.42, 2.8)], A)
    info = card("info", 4.0, 1.75, (-0.35, -0.2, -1.5), A, tilt=0.03)
    text("PROFILE", 0.17, "#6b6a65", (-1.75, -0.03, 0.55), info, "anton", "LEFT", 1.3)
    text("The same house", 0.42, "#16150f", (-1.75, -0.03, 0.12), info, "serif", "LEFT")
    text("Bought once. Never moved.", 0.23, "#4a4943", (-1.75, -0.03, -0.45), info, "italic", "LEFT")
    price = card("price", 3.4, 1.35, (0.7, -0.3, -3.1), A, color="#16150f", tilt=-0.035)
    prices = []
    for v in (0, 4200, 9800, 16500, 22900, 27400, 30100, 31200, 31500):
        prices.append(text(f"${v:,}", 0.78, "#fbfaf6", (0, -0.03, 0.05), price))
    text("PAID IN 1958", 0.2, "#e0b23c", (0, -0.03, -0.47), price, "anton", "CENTER", 1.4)
    stamp = empty("stamp", (-1.55, -0.45, 3.75), A); stamp.rotation_euler = (0, -0.2, 0)
    quad("stamp_bg", 1.75, 0.85, material("#c1121f"), (0, 0, 0), stamp)
    text("1958", 0.68, "#fbfaf6", (0, -0.03, 0), stamp)

    centre = card("centre", 2.4, 2.4, (0, -0.2, 0.9), B, tilt=0.03)
    cutout("coins", 2.25, (0, -0.1, -0.05), centre)
    nodes = []
    for name, x, z, label in (("house", -1.75, 3.35, "FAMILIES"), ("chest", 1.75, 3.55, "CHARITY"), ("vault", -1.75, -1.55, "THE VAULT")):
        node = card("node_" + name, 1.9, 2.1, (x, -0.2, z), B, tilt=0.04 if x < 0 else -0.04)
        cutout(name, 1.8, (0, -0.1, 0.1), node)
        text(label, 0.24, "#16150f", (0, -0.1, -0.82), node, "anton", "CENTER", 1.3)
        nodes.append(node)
    clip = card("clip", 1.75, 2.6, (1.75, -0.25, -1.65), B, tilt=-0.06)
    seq = os.path.join(HERE, "media", "frames", "cinema-nohost")
    ask_first, ask_len = int(cuts[2] * FPS) + 2, max(2, int((cuts[3] - cuts[2]) * FPS) - 2)
    quad("clip_screen", 1.6, 2.4, picture_material(os.path.join(seq, "%04d.png" % ask_first), (ask_first, ask_len, int(cuts[3] * FPS))), (0, -0.04, 0), clip)
    pin(clip, 0, 1.15)
    nodes.append(clip)
    strings = []
    for i, node in enumerate(nodes):
        x, z = node.location.x, node.location.z
        strings.append(Line(f"string{i}", [(0, -0.4, 0.9), (x * 0.45, -0.4, 0.9 + (z - 0.9) * 0.55), (x * 0.9, -0.4, 0.9 + (z - 0.9) * 0.9)], B, 0.03))
    total = card("total", 3.7, 1.75, (0, -0.35, -3.9), B, tilt=0.025)
    percents = [text(f"{v}%", 0.95, "#c1121f", (0, -0.03, 0.15), total) for v in (0, 12, 31, 52, 70, 84, 93, 97, 99)]
    text("PROMISED TO GIVE AWAY", 0.22, "#16150f", (0, -0.03, -0.55), total, "anton", "CENTER", 1.3)
    ring_b = scribble("ring_b", 0, -3.75, 1.3, 0.7, -0.5, B, 9)

    marker = empty("marker")
    mdir = Vector((0.45, -0.62, -0.5)).normalized()
    tube("marker_tip", (0, 0, 0), mdir * 0.035, 0.002, 0.012, material("#c1121f", 0.4), marker)
    tube("marker_body", mdir * 0.035, mdir * 0.2, 0.016, 0.016, material("#c1121f", 0.3), marker)
    tube("marker_cap", mdir * 0.2, mdir * 0.235, 0.018, 0.018, material("#16150f", 0.3), marker)

    hand = HandRig()
    person = Presenter()

    year_at = L[1]["words"][-2][1]
    s2, s3 = cuts[1] + 1.05, year_at - 0.12                        # house beat: wide, ring close-up, cards close-up
    s6 = cuts[3] + 1.75                                            # give beat: strings close-up, then wide
    for f in range(1, n + 1):
        FRAME[0] = f
        t = (f - 1) / FPS
        in_a = t < cuts[3]
        a, b = t - cuts[1], t - cuts[3]
        show([o for c in A.children for o in tree_of(c) if o not in prices and c not in (ring.o, arrow.o, head.o)], in_a)
        show([o for c in B.children for o in tree_of(c) if o not in percents and not c.name.startswith(("string", "ring_b"))], not in_a)

        wide = (t < s2) or (t >= s6)
        reach, yaw, gesture, smile = 0.0, -0.15, 0.0, False
        wrist = Vector((0.4, -0.25, 1.3))
        tool, tool_on = Vector((0, -0.05, 1.5)), False
        marker_on = False

        # ---- house beat
        carry = 1 - ease((a - 0.05) / 0.55)
        photo_home = Vector((0, -0.12, 1.75))
        lift = Vector((0.06, -0.14, -0.28)) * carry
        photo.location = photo_home + Vector((lift.x / S.x, lift.y / S.y, lift.z / S.z)); key(photo, "location")
        info.scale = (1, 1, 1) if t >= s2 else (0.001,) * 3; key(info, "scale")
        slam = back((t - year_at + 0.12) / 0.28) if t > year_at - 0.12 else 0.0
        stamp.scale = (max(0.001, slam),) * 3; key(stamp, "scale")
        slide = ease((t - year_at - 0.2) / 0.4)
        price_home = Vector((0.7, -0.3, -3.1))
        price.location = price_home + Vector((5.0 * (1 - slide), -1.0 * (1 - slide), -1.5 * (1 - slide))); key(price, "location")
        price.scale = (1, 1, 1) if t > year_at + 0.18 else (0.001,) * 3; key(price, "scale")
        step = int(clamp((t - year_at - 0.45) / 0.6) * (len(prices) - 1))
        for i, o in enumerate(prices): show([o], in_a and i == step and t > year_at + 0.18)
        r_u, a_u, h_u = (t - s2) / 0.5, (t - s2 - 0.56) / 0.2, (t - s2 - 0.78) / 0.12
        ring.draw(r_u if t >= s2 else 0, in_a); arrow.draw(a_u if t >= s2 else 0, in_a); head.draw(h_u if t >= s2 else 0, in_a)

        # ---- give beat
        centre.scale = (max(0.001, back(b / 0.28)),) * 3; key(centre, "scale")
        for i, node in enumerate(nodes):
            start = 0.22 + i * 0.36
            strings[i].draw((b - start) / 0.28, not in_a)
            k = back((b - start - 0.24) / 0.22) if b > start + 0.24 else 0.001
            node.scale = (max(0.001, k),) * 3; key(node, "scale")
        pop = back((t - s6 - 0.15) / 0.3) if t > s6 + 0.15 else 0.001
        total.scale = (max(0.001, pop),) * 3; key(total, "scale")
        step = int(clamp((t - s6 - 0.3) / 0.6) * (len(percents) - 1))
        for i, o in enumerate(percents): show([o], not in_a and i == step and t > s6 + 0.15)
        ring_b.draw((t - s6 - 0.95) / 0.35, not in_a)

        # ---- who is on screen, and where the hands are
        if cuts[1] <= t < s2:                                      # wide: the host pins the photo up
            reach = ease(a / 0.12) * (1 - ease((a - 0.68) / 0.22))
            edge = wp(A, photo.location) + Vector((0.45, -0.03, -0.17))
            wrist = edge + Vector((0.05, -0.04, -0.03))
            yaw = -0.15 - 0.75 * (1 - ease((a - 0.62) / 0.35))     # turned to the board, then back to us
        elif s2 <= t < s3:                                         # close: ring and arrow come out of the marker
            if a_u < 0: tool = wp(A, ring.at(r_u))
            elif h_u < 0: tool = wp(A, ring.at(1.0)).lerp(wp(A, arrow.at(0)), ease((t - s2 - 0.5) / 0.06)) if a_u < 0.01 else wp(A, arrow.at(a_u))
            else: tool = wp(A, head.at(h_u))
            marker_on = tool_on = True
        elif s3 <= t < cuts[2]:                                    # close: slap the date on, slide the price card in
            marker_on = False; tool_on = True
            if t < year_at + 0.16:
                drop = 1 - ease((t - year_at + 0.12) / 0.2)
                tool = wp(A, stamp.location) + Vector((0.1, -0.03, -0.04)) + Vector((0.12, -0.18, -0.2)) * drop
            else:
                tool = wp(A, price.location) + Vector((0.27, -0.03, -0.05))
                tool += Vector((0.3, -0.2, -0.35)) * ease((t - year_at - 0.72) / 0.3)
        elif cuts[3] <= t < s6:                                    # close: strings from the money to who gets it
            tool_on = marker_on = True
            if b < 0.2:
                marker_on = False
                tool = wp(B, centre.location) + Vector((0.18, -0.04, -0.12)) + Vector((0.15, -0.2, -0.2)) * (1 - ease(b / 0.18))
            else:
                i = min(len(strings) - 1, int((b - 0.22) / 0.36)) if b > 0.22 else 0
                u = (b - 0.22 - i * 0.36) / 0.28
                tool = wp(B, strings[i].at(u))
                if u > 1 and i + 1 < len(strings):
                    tool = wp(B, strings[i].at(1.0)).lerp(wp(B, strings[i + 1].at(0)), ease((u - 1) / 0.28))
        elif t >= s6:                                              # wide: the finished board, and a word to camera
            gesture = back((t - s6 - 0.35) / 0.45) if t > s6 + 0.35 else 0.0
            yaw = -0.5 * (1 - ease((t - s6) / 0.45)) - 0.08
            smile = t > L[3]["end"] - 0.35

        grip = tool + (mdir * 0.09 if marker_on else Vector((0, 0, 0)))
        hand.place(grip, tool_on)
        marker.location = tool; key(marker, "location")
        show(list(marker.children), marker_on)
        blink = (f % 41) in (0, 1)
        talk = env[f - 1]
        person.animate(f, t, yaw, reach, wrist, talk, mouth_shape(lines, t) if talk else "a", blink, smile, gesture, wide)

        # ---- camera
        if t < s2:                                                 # wide, easing in
            u = ease((t - cuts[1]) / (s2 - cuts[1]))
            pos, focus = Vector((0.1 - 0.05 * u, -4.55 + 0.3 * u, 1.42)), 4.1
        elif t < s3:
            u = ease((t - s2) / (s3 - s2))
            c = wp(A, (0.15, 0, 1.55))
            pos, focus = Vector((c.x + 0.05 * u, -2.2 + 0.22 * u, c.z - 0.1)), 2.1 - 0.22 * u
        elif t < cuts[3]:
            u = ease((t - s3) / (cuts[2] - s3))
            c = wp(A, (-0.1, 0, 0.5))
            pos, focus = Vector((c.x - 0.04 * u, -3.0 + 0.2 * u, c.z + 0.1 * u)), 2.95 - 0.2 * u
        elif t < s6:
            u = ease(b / (s6 - cuts[3]))
            c = wp(B, (0, 0, 0.9))
            pos, focus = Vector((c.x + 0.06 - 0.1 * u, -2.75 - 0.35 * u, c.z - 0.05)), 2.7 + 0.35 * u
        else:
            u = ease((t - s6) / (cuts[4] - s6))
            pos, focus = Vector((0.08 - 0.08 * u, -4.7 + 0.35 * u, 1.45)), 4.3
        cam.location = pos; cam.rotation_euler = (math.pi / 2, 0.006 * math.sin(t * 1.3), 0)
        cam.data.dof.focus_distance = focus; cam.data.keyframe_insert("dof.focus_distance", frame=f)
        key(cam, "location", "rotation_euler")

    for name, at in (("wide_pins_photo", cuts[1]), ("close_ring", s2), ("close_cards", s3), ("close_strings", cuts[3]), ("wide_finish", s6)):
        sc.timeline_markers.new(name, frame=int(at * FPS) + 1)
    # the frames that belong to the two studio beats, numbered the same as in the 3D videos
    return [f for f in range(1, n + 1) if cuts[1] <= (f - 1) / FPS < cuts[2] or cuts[3] <= (f - 1) / FPS]

if MODE == "props":
    render_props()
else:
    want = build()
    sc = bpy.context.scene
    if MODE == "still":
        for a in ARGS:
            sc.frame_set(int(float(a) * FPS) + 1)
            sc.render.filepath = os.path.join(HERE, "media", "stills", f"studio-{a}.png")
            bpy.ops.render.render(write_still=True)
            print("STILL studio", a)
    else:
        mix = os.path.join(HERE, "audio", "cinema-mix.wav")
        sc.sequence_editor_create()
        strips = getattr(sc.sequence_editor, "strips", None) or getattr(sc.sequence_editor, "sequences", None)
        try: strips.new_sound("mix", mix, 1, 1)
        except Exception as e: print("no sound strip:", e)
        sc.frame_set(want[0])
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "blend", "studio.blend"), compress=True)
        bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
        out = os.path.join(HERE, "media", "frames", "studio")
        os.makedirs(out, exist_ok=True)
        for f in want:
            p = os.path.join(out, "%04d.png" % f)
            if os.path.exists(p): continue
            sc.frame_set(f); sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
        print("ANIM ok studio", len(want), "drawings")
