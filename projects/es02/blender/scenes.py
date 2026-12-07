"""es02 3D sets. Run: python scenes.py <shot|all> [width height samples]  (needs the bpy module; see README.md)."""
import bpy, sys, math, random, os
from mathutils import Vector
random.seed(7)
OUT = os.environ.get("ES02_OUT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img")

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(color, rough=0.7, emit=0.0, metal=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m
def fin(o, m, smooth=False):
    o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o
def box(loc, s, m, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = s
    if bevel:
        bpy.ops.object.transform_apply(scale=True)
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3
    return fin(o, m)
def cyl(loc, r, d, m, rot=(0, 0, 0), v=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot); return fin(bpy.context.object, m, True)
def sph(loc, r, m, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc); o = bpy.context.object; o.scale = s; return fin(o, m, True)
def cone(loc, r1, r2, d, m, rot=(0, 0, 0), v=32):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=d, location=loc, rotation=rot); return fin(bpy.context.object, m, True)
def torus(loc, R, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot); return fin(bpy.context.object, m, True)
def plane(loc, s, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = (s[0], s[1], 1); return fin(o, m)
def mesh(verts, faces, m, name="x"):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o); o.data.materials.append(m); return o
def aim(o, target):
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
def area(loc, target, energy, color=(1, 1, 1), size=3.0):
    l = bpy.data.lights.new("a", "AREA"); l.energy = energy; l.color = color; l.size = size
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = loc; aim(o, target); return o
def point(loc, energy, color=(1, 1, 1), r=0.15):
    l = bpy.data.lights.new("p", "POINT"); l.energy = energy; l.color = color; l.shadow_soft_size = r
    o = bpy.data.objects.new("p", l); bpy.context.collection.objects.link(o); o.location = loc; return o
def world(color, strength):
    w = bpy.data.worlds.new("w"); w.use_nodes = True; bpy.context.scene.world = w
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength
def camera(loc, target, lens=40):
    c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o)
    o.location = loc; aim(o, target); bpy.context.scene.camera = o
def ground(m, size=60, z=0): return plane((0, 0, z), (size, size), m)

WARM = (1.0, 0.68, 0.34); COOL = (0.45, 0.55, 0.75); GOLD = (0.9, 0.62, 0.18)
def house(night):
    world((0.03, 0.045, 0.07), 1.0)
    ground(mat((0.05, 0.05, 0.055), 0.95))
    plane((0, -7.5, 0.01), (60, 3.2), mat((0.03, 0.03, 0.035), 0.9))
    plane((0, -4.2, 0.012), (60, 0.12), mat((0.15, 0.15, 0.14), 0.9))
    box((0, 0, 1.2), (4.4, 3, 2.4), mat((0.30, 0.13, 0.09), 0.9))
    r = cone((0, 0, 3.15), 3.6, 0.35, 1.5, mat((0.07, 0.07, 0.08), 0.9), rot=(0, 0, math.pi / 4), v=4); r.scale = (1.35, 0.95, 1)
    box((0, -1.51, 0.9), (0.8, 0.06, 1.7), mat((0.05, 0.03, 0.02), 0.6))
    wm = mat(WARM, 0.5, 12) if not night else mat((0.02, 0.025, 0.03), 0.1)
    dk = mat((0.02, 0.025, 0.03), 0.1)
    box((-1.4, -1.51, 1.4), (0.8, 0.06, 0.9), wm); box((1.4, -1.51, 1.4), (0.8, 0.06, 0.9), dk)
    for x in (-1.4, 1.4): box((x, -1.53, 0.93), (1.0, 0.1, 0.06), mat((0.45, 0.45, 0.42), 0.8))
    box((0, 0.2, 3.7), (0.5, 0.5, 1.4), mat((0.28, 0.12, 0.08), 0.9))
    cyl((3.7, -5.0, 2.2), 0.06, 4.4, mat((0.03, 0.03, 0.03), 0.5))
    sph((3.7, -5.0, 4.45), 0.22, mat(WARM, 0.3, 14 if not night else 3))
    point((3.7, -5.0, 4.3), 900 if not night else 120, WARM, 0.2)
    if not night: point((-1.4, -2.6, 1.4), 220, WARM)
    for x, s in ((-5.5, 1.2), (6.6, 1.5), (-9, 1.7)):
        cyl((x, -0.5, 0.9), 0.12, 1.8, mat((0.04, 0.03, 0.02))); sph((x, -0.5, 2.5), 1.0 * s, mat((0.03, 0.05, 0.04), 1), (1, 1, 1.15))
    area((-6, -9, 7), (0, 0, 1.5), 900 if not night else 250, COOL, 8)
    camera((1.0, -16.5, 1.8), (0.9, 0, 2.2), 38)
def door():
    world((0.025, 0.03, 0.04), 1.0)
    box((0, 1, 2), (9, 0.5, 8), mat((0.28, 0.12, 0.09), 0.95))
    box((0, 0.65, 1.6), (1.6, 0.18, 3.3), mat((0.07, 0.04, 0.03), 0.5))
    box((0, 0.55, 1.6), (1.3, 0.1, 3.0), mat((0.1, 0.055, 0.04), 0.4), bevel=0.03)
    box((0, 0.45, 2.3), (0.9, 0.04, 0.55), mat((0.06, 0.035, 0.025), 0.5))
    box((0, 0.45, 0.85), (0.9, 0.04, 0.9), mat((0.06, 0.035, 0.025), 0.5))
    g = mat(GOLD, 0.28, 0, 1.0)
    box((0, 0.42, 2.9), (0.55, 0.03, 0.3), g, bevel=0.01)
    box((-0.13, 0.4, 2.9), (0.04, 0.02, 0.2), mat((0.02, 0.015, 0.01), 0.5)); box((0.07, 0.4, 2.9), (0.14, 0.02, 0.04), mat((0.02, 0.015, 0.01), 0.5))
    torus((0, 0.4, 1.7), 0.17, 0.03, g, rot=(math.pi / 2, 0, 0)); sph((0, 0.4, 1.9), 0.06, g)
    sph((0.55, 0.4, 1.5), 0.07, g)
    sph((0.3, -1.4, 4.2), 0.2, mat(WARM, 0.3, 18)); point((0.3, -1.4, 4.2), 650, WARM, 0.2)
    camera((0.4, -3.2, 2.2), (0, 0.4, 2.15), 45)
def vault():
    world((0.015, 0.02, 0.025), 1.0)
    wm = mat((0.09, 0.1, 0.11), 0.7)
    for loc, s in (((-3.25, 0, 1.5), (3.5, 1.6, 8)), ((3.25, 0, 1.5), (3.5, 1.6, 8)), ((0, 0, 4.4), (3.2, 1.6, 3.2)), ((0, 0, -0.3), (3.2, 1.6, 1.3))): box(loc, s, wm)
    ground(mat((0.04, 0.04, 0.045), 0.6), 40, -0.95)
    steel = mat((0.55, 0.57, 0.6), 0.28, 0, 1.0)
    torus((0, -0.7, 1.5), 1.55, 0.14, steel, rot=(math.pi / 2, 0, 0))
    plane((0, 1.0, 1.5), (3, 3), mat((1.0, 0.82, 0.55), 0.5, 3.5))
    h = bpy.data.objects.new("h", None); bpy.context.collection.objects.link(h); h.location = (-1.6, -0.8, 1.5); h.rotation_euler = (0, 0, math.radians(-68))
    d = cyl((1.6, 0, 0), 1.6, 0.4, steel, rot=(math.pi / 2, 0, 0)); d.parent = h
    for a in range(8):
        t = a * math.pi / 4; b = cyl((1.6 + 1.2 * math.cos(t), -0.28, 1.2 * math.sin(t)), 0.1, 0.18, mat((0.7, 0.7, 0.72), 0.3, 0, 1), rot=(math.pi / 2, 0, 0), v=16); b.parent = h
    torus((1.6, -0.25, 0), 0.5, 0.06, mat((0.8, 0.5, 0.15), 0.3, 0, 1), rot=(math.pi / 2, 0, 0)).parent = h
    point((0, -0.1, 1.5), 500, (1, 0.8, 0.5), 0.8); area((0, -6, 6), (0, 0, 1.5), 500, COOL, 4)
    camera((-0.6, -9, 2.6), (0.2, 0, 1.5), 42)
def breakfast():
    world((0.04, 0.045, 0.05), 1.0)
    plane((0, 0, 0), (30, 30), mat((0.2, 0.12, 0.07), 0.55)); plane((0, 4, 3), (30, 8), mat((0.12, 0.13, 0.13), 0.9), rot=(math.pi / 2, 0, 0))
    plane((-2.4, 3.9, 3.0), (2.2, 3.0), mat((1.0, 0.95, 0.85), 1, 9), rot=(math.pi / 2, 0, 0))
    box((0.1, 0.4, 0.75), (1.1, 0.6, 1.5), mat((0.55, 0.43, 0.28), 1), bevel=0.04)
    box((0.1, 0.4, 1.55), (1.0, 0.5, 0.18), mat((0.5, 0.39, 0.25), 1), bevel=0.03)
    box((0.1, 0.12, 1.0), (0.5, 0.01, 0.5), mat((0.7, 0.2, 0.12), 0.8))
    cyl((-1.1, -0.2, 0.42), 0.32, 0.85, mat((0.82, 0.8, 0.74), 0.5)); cyl((-1.1, -0.2, 0.9), 0.35, 0.1, mat((0.05, 0.05, 0.05), 0.4))
    box((1.3, -0.3, 0.07), (0.7, 0.5, 0.14), mat((0.8, 0.62, 0.3), 0.7), bevel=0.05); sph((1.3, -0.3, 0.2), 0.3, mat((0.85, 0.7, 0.4), 0.7), (1.2, 0.9, 0.35))
    area((-3, -2, 3.2), (0, 0.4, 0.8), 650, (1, 0.88, 0.7), 3)
    camera((1.3, -4.6, 2.6), (0, 0.2, 0.8), 42)
def car():
    world((0.04, 0.05, 0.07), 1.0)
    ground(mat((0.04, 0.04, 0.045), 0.8)); plane((0, -3, 0.01), (60, 0.1), mat((0.5, 0.5, 0.4), 0.8))
    box((0, 9, 7), (24, 4, 14), mat((0.17, 0.18, 0.18), 0.9))
    for i in range(-5, 6):
        for j in range(5):
            on = random.random() < 0.18
            box((i * 2.0, 6.95, 2.2 + j * 2.4), (1.2, 0.05, 1.2), mat(WARM if on else (0.03, 0.04, 0.05), 0.2, 8 if on else 0))
    paint = mat((0.28, 0.07, 0.07), 0.25, 0, 0.4)
    box((0, 0, 0.8), (5.0, 1.9, 0.75), paint, bevel=0.22); box((-0.3, 0, 1.4), (2.5, 1.65, 0.6), paint, bevel=0.2)
    box((-0.3, 0, 1.42), (2.6, 1.68, 0.38), mat((0.03, 0.04, 0.05), 0.05, 0, 0.6), bevel=0.12)
    for x in (-1.6, 1.6):
        for y in (-0.95, 0.95): cyl((x, y, 0.42), 0.42, 0.28, mat((0.02, 0.02, 0.02), 0.8), rot=(math.pi / 2, 0, 0)); cyl((x, y * 1.05, 0.42), 0.22, 0.3, mat((0.6, 0.6, 0.6), 0.3, 0, 1), rot=(math.pi / 2, 0, 0))
    for y in (-0.7, 0.7): box((2.5, y, 0.9), (0.06, 0.4, 0.18), mat((1, 0.9, 0.7), 0.2, 12)); point((2.9, y, 0.9), 40, (1, 0.9, 0.7))
    box((2.52, 0, 0.55), (0.1, 1.7, 0.1), mat((0.7, 0.7, 0.72), 0.2, 0, 1))
    cyl((6, -4, 2.3), 0.07, 4.6, mat((0.03, 0.03, 0.03))); sph((6, -4, 4.7), 0.25, mat(WARM, 0.3, 14)); point((6, -4, 4.5), 900, WARM, 0.2)
    area((-5, -8, 6), (0, 0, 1), 700, COOL, 6)
    camera((7.5, -9.5, 1.3), (1.4, 0, 1.2), 34)
def phone():
    world((0.03, 0.035, 0.04), 1.0)
    plane((0, 0, 0), (30, 30), mat((0.17, 0.1, 0.06), 0.45))
    body = mat((0.07, 0.075, 0.08), 0.35)
    box((0, 0, 0.1), (1.1, 2.0, 0.2), body, bevel=0.08)
    for r in range(4):
        for c in range(3): box((-0.3 + c * 0.3, -0.25 - r * 0.28 + 0.35, 0.21), (0.22, 0.17, 0.05), mat((0.5, 0.52, 0.5), 0.4), bevel=0.02)
    h = bpy.data.objects.new("h", None); bpy.context.collection.objects.link(h); h.location = (0, 1.0, 0.2); h.rotation_euler = (math.radians(70), 0, 0)
    t = box((0, 1.0, 0.0), (1.1, 2.0, 0.2), body, bevel=0.08); t.parent = h
    s = box((0, 1.0, 0.105), (0.82, 1.1, 0.02), mat((0.6, 0.85, 0.8), 0.2, 1.6)); s.parent = h
    s2 = box((0, 1.75, 0.105), (0.82, 0.3, 0.02), mat((0.04, 0.05, 0.05), 0.2)); s2.parent = h
    area((-3, -2, 3), (0, 0.3, 0.2), 450, (1, 0.8, 0.55), 2); point((0, 0.6, 0.9), 12, (0.6, 0.9, 0.85), 0.3)
    camera((0.2, -4.6, 3.2), (0, 0.9, 0.9), 40)
def piggy():
    world((0.04, 0.05, 0.065), 1.0)
    box((0, 1.5, 0.1), (12, 2, 0.2), mat((0.22, 0.2, 0.18), 0.8)); box((0, 2.6, 2.5), (12, 0.2, 5), mat((0.1, 0.11, 0.12), 0.9))
    plane((1.4, 2.45, 2.7), (2.3, 3.4), mat((0.75, 0.88, 1.0), 1, 7), rot=(math.pi / 2, 0, 0))
    pm = mat((0.78, 0.55, 0.55), 0.35)
    sph((0, 1.5, 1.05), 0.85, pm, (1.3, 0.95, 0.95)); sph((-1.25, 1.45, 1.1), 0.34, pm, (0.55, 0.8, 0.8))
    cyl((-1.55, 1.45, 1.1), 0.22, 0.28, pm, rot=(0, math.pi / 2, 0), v=32); box((-1.7, 1.45, 1.1), (0.02, 0.12, 0.05), mat((0.2, 0.08, 0.08)))
    for x in (-0.75, 0.75):
        for y in (1.1, 1.9): cyl((x, y, 0.4), 0.18, 0.4, pm)
    for y in (1.2, 1.8): cone((-0.95, y, 1.85), 0.2, 0.0, 0.4, pm, rot=(0, math.radians(-15), 0))
    box((0.1, 1.5, 1.98), (0.5, 0.06, 0.03), mat((0.12, 0.05, 0.05))); torus((1.45, 1.5, 1.15), 0.12, 0.04, pm, rot=(math.pi / 2, 0, 0))
    for i in range(3): cyl((-2.2 + i * 0.5, 0.6, 0.23 + 0.0), 0.2, 0.05, mat(GOLD, 0.25, 0, 1.0), rot=(0, 0, 0))
    area((-3, -3, 3.5), (0, 1.5, 1), 800, (1, 0.8, 0.6), 3); area((3, 3, 3), (0, 1.5, 1), 300, COOL, 3)
    camera((-0.2, -6.5, 1.9), (0.3, 1.5, 1.05), 40)
def coins():
    world((0.07, 0.08, 0.1), 1.0)
    ground(mat((0.05, 0.05, 0.055), 0.5))
    gm = mat(GOLD, 0.22, 0, 1.0)
    for i in range(9):
        x = -3.6 + i * 0.9; n = 3 + i * 4
        for k in range(n): cyl((x + random.uniform(-.03, .03), 3.0 + i * 1.6, 0.045 + k * 0.095), 0.42, 0.08, gm, v=32)
    sph((0, 28, 9), 5.0, mat((1, 0.85, 0.6), 1, 4)); area((-4, -5, 6), (0, 6, 1.5), 700, (1, 0.85, 0.65), 3)
    area((5, -3, 3), (0, 6, 1.5), 250, COOL, 4)
    camera((-0.2, -2.4, 1.2), (0, 7, 3.6), 36)
def city():
    world((0.012, 0.018, 0.035), 1.0)
    ground(mat((0.03, 0.03, 0.04), 0.5), 200)
    bm = mat((0.07, 0.085, 0.11), 0.4, 0, 0.3); verts = []; faces = []
    def tower(x, y, w, d, h):
        box((x, y, h / 2), (w, d, h), bm)
        cols = int(w / 0.9); rows = int(h / 1.2)
        for c in range(cols):
            for r in range(rows):
                if random.random() < 0.38:
                    x0 = x - w / 2 + 0.4 + c * 0.9; z0 = 0.6 + r * 1.2; yy = y - d / 2 - 0.02; n = len(verts)
                    verts.extend([(x0, yy, z0), (x0 + 0.5, yy, z0), (x0 + 0.5, yy, z0 + 0.6), (x0, yy, z0 + 0.6)]); faces.append((n, n + 1, n + 2, n + 3))
    xs = [-14, -9, -5, -1.5, 2, 6, 10, 15, -11, 0, 8]; 
    for i, x in enumerate(xs):
        far = i >= 8; tower(x + random.uniform(-1, 1), 4 + (12 if far else 0) * 1.0 + random.uniform(0, 3), random.uniform(3.2, 5), random.uniform(3, 4), random.uniform(16, 34) if not far else random.uniform(26, 40))
    mesh(verts, faces, mat(WARM, 0.3, 9), "win")
    sph((-6, 60, 40), 1.6, mat((1, 0.95, 0.8), 1, 8)); area((0, -10, 12), (0, 5, 16), 900, COOL, 20)
    camera((1.0, -14, 1.5), (0, 8, 22), 28)
def envelope():
    world((0.03, 0.03, 0.035), 1.0)
    plane((0, 0, 0), (30, 30), mat((0.15, 0.09, 0.05), 0.4))
    pm = mat((0.88, 0.8, 0.65), 0.9)
    box((0.1, 0, 0.03), (2.4, 1.5, 0.05), pm, rot=(0, 0, math.radians(-8)))
    mesh([(-1.2, 0.75, 0.056), (1.2, 0.75, 0.056), (0, -0.05, 0.058)], [(0, 1, 2)], mat((0.8, 0.72, 0.58), 0.9), "flap").rotation_euler = (0, 0, math.radians(-8))
    cyl((0.1, 0.0, 0.07), 0.16, 0.05, mat((0.55, 0.05, 0.05), 0.3), v=32)
    cyl((-2.4, 1.4, 0.6), 0.04, 1.2, mat((0.03, 0.03, 0.03))); box((-2.4, 1.4, 0.05), (0.8, 0.8, 0.1), mat((0.03, 0.03, 0.03)), bevel=0.02)
    cone((-2.4, 1.4, 1.35), 0.7, 0.28, 0.7, mat((0.1, 0.18, 0.12), 0.4), v=32)
    sph((-2.4, 1.4, 1.25), 0.15, mat(WARM, 0.3, 40)); point((-2.4, 1.4, 1.15), 400, WARM, 0.1)
    spot = bpy.data.lights.new("s", "SPOT"); spot.energy = 3000; spot.spot_size = math.radians(60); spot.spot_blend = 0.6; spot.color = WARM
    o = bpy.data.objects.new("s", spot); bpy.context.collection.objects.link(o); o.location = (-2.4, 1.4, 1.35); aim(o, (0.1, 0, 0)) 
    camera((1.2, -3.4, 3.2), (0.1, 0.1, 0), 38)
def hands():
    world((0.025, 0.03, 0.045), 1.0)
    ground(mat((0.04, 0.045, 0.055), 0.4))
    bm = mat((0.55, 0.5, 0.45), 0.5)
    for i in range(9):
        y = i * 2.2; x = (-1.1 if i % 2 else 1.1)
        b = sph((x, y, 0.5), 0.9, bm, (1, 1, 0.55)); 
        cyl((x, y, 0.15), 0.35, 0.3, bm)
        sph((x, y, 1.5 + 0.1 * i), 0.26, mat(WARM, 0.3, 6)); point((x, y, 1.3), 90, WARM, 0.2)
    area((0, -4, 6), (0, 6, 0), 400, COOL, 8)
    camera((0, -4.5, 2.4), (0, 8, 0.8), 38)
def letter():
    world((0.03, 0.03, 0.035), 1.0)
    plane((0, 0, 0), (30, 30), mat((0.15, 0.09, 0.05), 0.4))
    paper = mat((0.9, 0.86, 0.74), 0.9)
    box((0, 0, 0.02), (2.4, 3.2, 0.03), paper, rot=(0, 0, math.radians(5)))
    ink = mat((0.03, 0.03, 0.05), 0.5)
    for i in range(14):
        w = random.uniform(1.2, 1.9) if i not in (6, 13) else 0.8
        x = -1.9 + w / 2 + 0.3
        box((x * 0.995 - 0.0, 1.3 - i * 0.2 + 0.0, 0.04), (w, 0.035, 0.005), ink, rot=(0, 0, math.radians(5)))
    cyl((1.5, -1.0, 0.1), 0.06, 2.4, mat((0.02, 0.02, 0.025), 0.3, 0, 0.5), rot=(0, math.pi / 2, math.radians(20))); cone((0.15, -0.75, 0.08), 0.06, 0.0, 0.3, mat(GOLD, 0.3, 0, 1), rot=(0, -math.pi / 2, math.radians(20)))
    cyl((-2.6, 2.2, 0.6), 0.04, 1.2, mat((0.03, 0.03, 0.03))); box((-2.6, 2.2, 0.05), (0.8, 0.8, 0.1), mat((0.03, 0.03, 0.03)))
    cone((-2.6, 2.2, 1.35), 0.7, 0.28, 0.7, mat((0.1, 0.18, 0.12), 0.4)); sph((-2.6, 2.2, 1.25), 0.15, mat(WARM, 0.3, 40)); point((-2.6, 2.2, 1.1), 420, WARM, 0.1)
    spot = bpy.data.lights.new("s", "SPOT"); spot.energy = 2500; spot.spot_size = math.radians(70); spot.spot_blend = 0.6; spot.color = WARM
    o = bpy.data.objects.new("s", spot); bpy.context.collection.objects.link(o); o.location = (-2.6, 2.2, 1.35); aim(o, (0, 0, 0))
    camera((0.9, -3.6, 4.4), (0, 0.1, 0), 38)

SHOTS = {"01": lambda: house(False), "03": door, "04": vault, "05": breakfast, "06": car, "07": phone, "08": piggy, "09": coins, "10": city, "11": envelope, "12": hands, "13": letter, "14": lambda: house(True)}

def render(k, w, h, samples):
    reset(); SHOTS[k]()
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Filmic" if "Filmic" in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items.keys() else "AgX"
    sc.cycles.max_bounces = 6; sc.view_settings.exposure = {'11': 1.6, '13': 1.6, '12': 0.4, '03': 0.5, '04': 0.3}.get(k, 0.0)
    sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.path.abspath(os.path.join(OUT, f"{k}.png"))
    bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    which = sys.argv[1]; w, h, s = (int(x) for x in sys.argv[2:5]) if len(sys.argv) > 4 else (1080, 1920, 64)
    os.makedirs(OUT, exist_ok=True)
    for k in (SHOTS if which == "all" else which.split(",")): render(k, w, h, s); print("rendered", k, flush=True)
