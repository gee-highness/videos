"""The outside of the host's studio: the warehouse building, its street and the city round it
(design brief: essay/blender/sets/studio_exterior.design.md).
   exterior.build()            the whole street, lit for dusk
   exterior.camera("front")    front, door or block
   exterior.block(...)         one detailed building, also used for the view out of the studio windows"""
import math, random
import bpy
from mathutils import Vector
import essay_kit as kit
import stage, studio
from stage import R90, box, cyl, solid, tinted, light

_CUBE = {}
_M = {}


def reset():
    _CUBE.clear(); _M.clear()


def mat(name, make):
    if name not in _M or _M[name].name not in bpy.data.materials:
        _M[name] = make()
    return _M[name]


def cube(loc, size, m, parent=None):
    """A box that shares its mesh with every other box of the same material (thousands of windows, little memory).
    Textured walls get their own mesh, so bricks and slabs stay life-size."""
    if any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
        return box(loc, size, m, bevel=0, per_metre=0.75, parent=parent)
    me = _CUBE.get(m.name)
    if me is None or me.name not in bpy.data.meshes:
        o = box((0, 0, 0), (1, 1, 1), m, bevel=0)
        me = o.data; bpy.data.objects.remove(o); _CUBE[m.name] = me
    o = bpy.data.objects.new("c", me); stage.link(o, parent); o.location = loc; o.scale = size
    return o


def lit(colour, strength):
    return mat(f"lit{colour}{strength}", lambda: solid(colour, 0.35, emit=strength))


def flat(colour, rough=0.8, metal=0.0):
    return mat(f"flat{colour}{rough}{metal}", lambda: solid(colour, rough, metal))


def brick(tint=(0.8, 0.7, 0.66)):
    return mat(f"brick{tint}", lambda: tinted("red_brick_03", tint, 1.0))


def concrete(tint=(0.6, 0.6, 0.62)):
    return mat(f"concrete{tint}", lambda: tinted("concrete_floor_02", tint, 1.0))


WARM = [((1.0, 0.62, 0.26), 2.4), ((1.0, 0.78, 0.5), 1.5), ((0.55, 0.72, 1.0), 1.3), ((1.0, 0.45, 0.2), 1.1)]


def window(x, z, w, h, r, parent, glow=None, frame=None):
    """A window set into a wall whose face is at y = 0: dark glass or a lit room, frame, mullion, sill, lintel, blinds."""
    frame = frame or flat((0.015, 0.016, 0.02), 0.35, 0.8)
    if glow is None:
        glow = r.choice(WARM) if r.random() < 0.38 else None
    pane = lit(*glow) if glow else flat((0.008, 0.012, 0.022), 0.06, 0.4)
    cube((x, -0.004, z), (w, 0.01, h), pane, parent)
    for dx in (-w / 2, 0.0, w / 2): cube((x + dx, -0.03, z), (0.045, 0.05, h), frame, parent)
    for dz in (-h / 2, h * 0.16, h / 2): cube((x, -0.03, z + dz), (w, 0.05, 0.045), frame, parent)
    cube((x, -0.08, z - h / 2 - 0.05), (w + 0.18, 0.18, 0.08), concrete(), parent)
    cube((x, -0.04, z + h / 2 + 0.09), (w + 0.22, 0.09, 0.15), concrete((0.42, 0.40, 0.40)), parent)
    if glow and r.random() < 0.55:
        drop = h * r.uniform(0.15, 0.55)
        cube((x, -0.012, z + h / 2 - drop / 2), (w * 0.96, 0.008, drop), flat((0.35, 0.22, 0.14), 0.9), parent)


def roof_plant(width, depth, z, r, parent):
    steel = flat((0.2, 0.21, 0.23), 0.4, 0.9)
    for _ in range(r.randint(2, 4)):
        x, y = r.uniform(-width / 2 + 0.7, width / 2 - 0.7), r.uniform(0.6, depth - 0.6)
        cube((x, y, z + 0.3), (r.uniform(0.6, 1.1), r.uniform(0.5, 0.8), 0.6), steel, parent)
        cube((x, y - 0.42, z + 0.3), (0.4, 0.02, 0.35), flat((0.03, 0.03, 0.035), 0.5), parent)
    if r.random() < 0.6:                                                    # a water tank on legs
        x = r.uniform(-width / 2 + 1.0, width / 2 - 1.0)
        for dx in (-0.45, 0.45):
            for dy in (-0.45, 0.45): cube((x + dx, 1.6 + dy, z + 0.5), (0.07, 0.07, 1.0), steel, parent)
        cyl((x, 1.6, z + 1.6), 0.7, 1.2, mat("tank", lambda: tinted("wood_table_001", (0.5, 0.34, 0.24), 1.0, 0.7)), parent=parent, bevel=0.03)
        cyl((x, 1.6, z + 2.32), 0.5, 0.22, steel, parent=parent, bevel=0.1)
    x = r.uniform(-width / 2 + 0.3, width / 2 - 0.3)
    cube((x, 0.5, z + 0.8), (0.03, 0.03, 1.6), steel, parent)
    for dz in (1.15, 1.4): cube((x, 0.5, z + dz), (0.5, 0.02, 0.02), steel, parent)


def block(at, turn, width, floors, wall, seed, floor_h=3.2, depth=5.0, bay=1.9, shop=True, busy=0.38):
    """One building. Its front is at `at`, facing -y before turning by `turn` degrees."""
    r = random.Random(seed)
    root = stage.empty("block", at); root.rotation_euler = (0, 0, math.radians(turn))
    height = floors * floor_h + 0.4
    cube((0, depth / 2, height / 2), (width, depth, height), wall, root)
    cube((0, depth / 2, height + 0.06), (width + 0.2, depth + 0.2, 0.14), concrete((0.35, 0.34, 0.34)), root)     # coping
    for f in range(1, floors):
        cube((0, -0.05, f * floor_h + 0.1), (width + 0.04, 0.1, 0.16), concrete((0.45, 0.43, 0.42)), root)          # string course
    n = max(1, int((width - 0.6) / bay))
    for f in range(1 if shop else 0, floors):
        for i in range(n):
            window((i - (n - 1) / 2) * bay, f * floor_h + floor_h * 0.55, min(1.15, bay * 0.62), floor_h * 0.52, r, root,
                   glow=r.choice(WARM) if r.random() < busy else None)
    if shop:                                                                 # shop front: lit glass, fascia, awning, door
        glow = r.choice(WARM)
        cube((0, -0.02, floor_h * 0.42), (width - 0.5, 0.02, floor_h * 0.66), lit(glow[0], glow[1] * 0.30), root)
        shade = flat((0.05, 0.028, 0.018), 0.8)
        for z in (floor_h * 0.28, floor_h * 0.46):
            cube((-width * 0.18, -0.032, z), (width * 0.42, 0.004, 0.04), shade, root)
            for k in range(9):
                cube((-width * 0.38 + k * width * 0.05, -0.032, z + 0.11), (width * 0.028, 0.004, r.uniform(0.08, 0.2)), flat(r.choice([(0.2, 0.03, 0.02), (0.02, 0.06, 0.16), (0.16, 0.1, 0.02), (0.05, 0.1, 0.05)]), 0.7), root)
        cube((width * 0.2, -0.032, floor_h * 0.2), (width * 0.34, 0.004, floor_h * 0.24), shade, root)
        for k in range(3):
            cube((width * 0.1 + k * width * 0.1, -0.034, floor_h * 0.62), (0.2, 0.004, 0.14), lit((1.0, 0.75, 0.4), 3.0), root)
        for i in range(int((width - 0.5) / 0.9) + 1):
            cube((-(width - 0.5) / 2 + i * 0.9, -0.05, floor_h * 0.42), (0.06, 0.06, floor_h * 0.66), flat((0.015, 0.015, 0.018), 0.4, 0.7), root)
        colour = r.choice([(0.25, 0.04, 0.03), (0.03, 0.13, 0.10), (0.04, 0.06, 0.16), (0.22, 0.14, 0.03)])
        cube((0, -0.07, floor_h * 0.84), (width - 0.3, 0.12, 0.42), flat(colour, 0.5), root)
        o = cube((0, -0.42, floor_h * 0.70), (width * 0.7, 0.75, 0.04), flat(colour, 0.85), root); o.rotation_euler = (math.radians(18), 0, 0)
    for x in (-width / 2 + 0.12, width / 2 - 0.12):                           # drain pipes
        cyl((x, -0.09, height / 2), 0.045, height, flat((0.02, 0.02, 0.022), 0.35, 0.8), parent=root, bevel=0)
    roof_plant(width, depth, height, r, root)
    return root


def sky(strength=1.0):
    w = bpy.data.worlds.new("dusk"); w.use_nodes = True; bpy.context.scene.world = w
    nd, ln = w.node_tree.nodes, w.node_tree.links
    tc = nd.new("ShaderNodeTexCoord"); sep = nd.new("ShaderNodeSeparateXYZ"); ramp = nd.new("ShaderNodeValToRGB")
    ln.new(tc.outputs["Generated"], sep.inputs[0]); ln.new(sep.outputs["Z"], ramp.inputs[0])
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[0].color = (0.42, 0.14, 0.09, 1); els[1].position = 0.09; els[1].color = (0.30, 0.17, 0.24, 1)
    for pos, col in ((0.22, (0.07, 0.12, 0.30, 1)), (0.7, (0.012, 0.025, 0.09, 1))):
        e = els.new(pos); e.color = col
    bg = nd["Background"]; bg.inputs["Strength"].default_value = strength
    ln.new(ramp.outputs["Color"], bg.inputs["Color"])


def _street():
    asphalt = mat("asphalt", lambda: tinted("concrete_floor_02", (0.10, 0.11, 0.13), 1.0, 0.28))
    pave = concrete((0.42, 0.42, 0.45))
    box((0, -6.7, -0.17), (60, 7.0, 0.1), asphalt, bevel=0, per_metre=0.6)
    for y, d in ((-1.6, 3.2), (-11.45, 2.5), (3.0, 6.0)):
        box((0, y, -0.06), (60, d, 0.12), pave, bevel=0.004, per_metre=0.7)
    kerb = concrete((0.55, 0.55, 0.57))
    for i in range(-30, 30):
        for y in (-3.26, -10.14): cube((i + 0.5, y, -0.05), (0.985, 0.14, 0.16), kerb)
    paint = flat((0.55, 0.55, 0.5), 0.6)
    for i in range(-14, 14): cube((i * 2.2, -6.7, -0.115), (1.1, 0.12, 0.006), paint)
    for x in range(-24, 25, 6): cube((x, -4.35, -0.115), (0.08, 2.0, 0.006), paint)
    for x, y in ((-4.2, -5.9), (7.5, -7.9)):
        cyl((x, y, -0.113), 0.38, 0.012, flat((0.05, 0.052, 0.056), 0.45, 0.8), bevel=0.002)
    r = random.Random(3)
    puddle = flat((0.006, 0.008, 0.012), 0.02, 0.3)
    for _ in range(9):
        o = cyl((r.uniform(-11, 11), r.uniform(-9.4, -3.9), -0.1175), r.uniform(0.25, 0.8), 0.003, puddle, bevel=0)
        o.scale = (1.0, r.uniform(0.35, 0.6), 1.0); o.rotation_euler = (0, 0, r.uniform(0, 3))


def tree(x, y, seed):
    r = random.Random(seed)
    trunk = mat("bark", lambda: tinted("wood_table_001", (0.35, 0.26, 0.2), 2.0, 0.9))
    leaves = [flat(c, 0.75) for c in ((0.02, 0.075, 0.02), (0.035, 0.105, 0.025), (0.055, 0.095, 0.015))]
    cyl((x, y, 1.2), 0.09, 2.4, trunk, bevel=0)
    for k in range(5):
        a = math.tau * k / 5 + r.random()
        stage.Line([(x, y, 2.0), (x + 0.35 * math.cos(a), y + 0.35 * math.sin(a), 2.7), (x + 0.6 * math.cos(a), y + 0.6 * math.sin(a), 3.1)], (0.09, 0.06, 0.04), 0.03).draw(1.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    proto = bpy.context.object; leaf_meshes = []
    for m in leaves:
        me = proto.data.copy(); me.materials.append(m); leaf_meshes.append(me)
    bpy.data.objects.remove(proto)
    for _ in range(750):
        while True:
            p = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
            if p.length <= 1: break
        o = bpy.data.objects.new("leaf", r.choice(leaf_meshes)); stage.link(o)
        o.location = (x + p.x * 1.15, y + p.y * 1.0, 3.35 + p.z * 0.95)
        o.scale = (r.uniform(0.05, 0.11), r.uniform(0.05, 0.11), 0.012); o.rotation_euler = (r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2), r.uniform(0, 3))
    cyl((x, y, 0.02), 0.55, 0.04, flat((0.04, 0.03, 0.02), 0.95), bevel=0.006)


def street_lamp(x, y, lamp=True):
    kit.load_model("street_lamp_01", (x, y, 0.0), (0, 0, 0), 1.0)
    if lamp:
        light("POINT", (x, y, 3.9), (0, 0, 0), 230, (1.0, 0.58, 0.24), 0.18)


def _furniture():
    steel = flat((0.02, 0.022, 0.025), 0.35, 0.8)
    for x in (-9.5, -3.4, 5.4, 11.8): street_lamp(x, -2.85, lamp=abs(x) < 10)
    for x in (-6.0, 4.0): street_lamp(x, -10.7)
    kit.load_model("covered_car", (-3.2, -4.5, -0.12), (0, 0, math.radians(90)), 1.0)
    kit.load_model("fire_hydrant", (6.6, -2.8, 0.0), (0, 0, 0), 1.0)
    for x in (0.4, 0.95, 4.4): cyl((x, -2.9, 0.42), 0.06, 0.84, steel, bevel=0.02)
    for i, x in enumerate((-5.5, -4.75)):                                    # wheelie bins
        col = flat([(0.02, 0.09, 0.05), (0.03, 0.035, 0.05)][i], 0.55)
        box((x, -0.52, 0.52), (0.6, 0.62, 0.95), col, bevel=0.06)
        box((x, -0.52, 1.03), (0.66, 0.68, 0.08), col, (math.radians(4), 0, 0), bevel=0.025)
        for dx in (-0.24, 0.24): cyl((x + dx, -0.24, 0.08), 0.09, 0.05, steel, (0, R90, 0))
    wood = mat("benchwood", lambda: tinted("wood_table_001", (0.8, 0.55, 0.35), 1.0, 0.45))
    for k in range(4): box((-1.7, -0.62 + 0.11 * k, 0.45), (1.6, 0.09, 0.035), wood, bevel=0.008)
    for k in range(3): box((-1.7, -0.22, 0.62 + 0.12 * k), (1.6, 0.035, 0.09), wood, (math.radians(-8), 0, 0), bevel=0.008)
    for x in (-2.4, -1.0): box((x, -0.45, 0.22), (0.07, 0.46, 0.44), steel, bevel=0.01)
    for x in (1.35, 3.85):                                                   # planters by the door
        box((x, -0.42, 0.28), (0.42, 0.42, 0.56), concrete((0.3, 0.3, 0.32)), bevel=0.03)
        kit.load_model("potted_plant_02", (x, -0.42, 0.5), (0, 0, x), 0.8)
    tree(-8.0, -2.3, 1); tree(8.6, -2.3, 2); tree(-12.5, -11.4, 3); tree(10.5, -11.4, 4)
    for x0, x1, z in ((-9.5, -3.4, 4.3), (-3.4, 5.4, 4.5), (5.4, 11.8, 4.3)):   # overhead cables
        stage.Line([(x0, -2.85, z), ((x0 + x1) / 2, -2.85, z - 0.35), (x1, -2.85, z)], (0.006, 0.006, 0.008), 0.009).draw(1.0)


def _studio_building():
    r = random.Random(21)
    wall = brick((0.85, 0.66, 0.58))
    root = stage.empty("home", (0, 0, 0))
    cube((0, 3.0, 4.0), (12.0, 6.0, 8.0), wall, root)
    steel = flat((0.012, 0.013, 0.016), 0.32, 0.85)
    stone = concrete((0.5, 0.47, 0.45))
    for z, h in ((4.0, 0.26), (7.75, 0.3)): cube((0, -0.08, z), (12.1, 0.16, h), stone, root)
    cube((0, 3.0, 8.5), (12.15, 6.15, 0.16), stone, root)
    cube((0, 0.1, 8.2), (12.0, 0.25, 0.55), wall, root)
    for i in range(48): cube((-5.9 + 0.25 * i, -0.06, 7.55), (0.12, 0.12, 0.16), wall, root)      # brick dentils
    for x in (-5.85, -2.9, 0.05, 3.0, 5.85):                                  # piers
        cube((x, -0.07, 5.85), (0.3, 0.14, 3.6), wall, root)
    # the studio floor: four tall windows with the room visible behind them
    for k, x in enumerate((-4.38, -1.43, 1.52, 4.43)):
        cube((x, -0.006, 5.9), (1.9, 0.012, 2.6), lit((0.035, 0.085, 0.13), 1.0), root)         # the blue wall inside
        cube((x, -0.014, 4.85), (1.9, 0.008, 0.5), lit((0.09, 0.045, 0.02), 0.8), root)          # timber floor line
        if k == 1:
            cube((x - 0.2, -0.018, 6.0), (0.8, 0.006, 1.15), lit((0.35, 0.2, 0.09), 0.9), root)
            for dz, col in ((0.38, (0.8, 0.78, 0.72)), (0.0, (0.75, 0.55, 0.2)), (-0.34, (0.8, 0.78, 0.72))):
                cube((x - 0.2, -0.022, 6.0 + dz), (0.58, 0.004, 0.24), lit(col, 0.8), root)
        if k == 2:
            cube((x + 0.1, -0.018, 6.15), (1.25, 0.006, 0.72), lit((0.03, 0.16, 0.42), 1.5), root)
            for i in range(7): cube((x - 0.4 + 0.17 * i, -0.022, 5.9 + 0.035 * i), (0.09, 0.004, 0.1 + 0.07 * i), lit((0.35, 0.65, 1.0), 1.4), root)
        if k in (0, 3):
            cube((x + (0.5 if k == 0 else -0.5), -0.018, 5.4), (0.5, 0.006, 1.3), flat((0.015, 0.05, 0.02), 0.8), root)
        cube((x, -0.016, 7.0), (1.9, 0.006, 0.35), lit((0.20, 0.10, 0.045), 0.8), root)        # warm light under the beams
        cube((x, -0.019, 7.12), (1.9, 0.004, 0.1), flat((0.02, 0.012, 0.008), 0.8), root)
        for lx in (x - 0.4, x + 0.45):                                         # hanging lamps inside
            cube((lx, -0.02, 6.95), (0.015, 0.004, 0.45), steel, root)
            o = cyl((lx, -0.025, 6.68), 0.14, 0.012, lit((1.0, 0.7, 0.35), 5.0), (R90, 0, 0), root, bevel=0)
        for dx in (-0.95, -0.32, 0.32, 0.95): cube((x + dx, -0.06, 5.9), (0.055, 0.07, 2.62), steel, root)
        for dz in (-1.3, -0.65, 0.0, 0.65, 1.3): cube((x, -0.06, 5.9 + dz), (1.9, 0.07, 0.05), steel, root)
        cube((x, -0.13, 4.54), (2.15, 0.26, 0.1), stone, root)
        for i in range(11):                                                    # brick arch over each window
            a = (i - 5) / 5
            o = cube((x + a * 0.98, -0.07, 7.36 - 0.12 * a * a), (0.18, 0.14, 0.3), brick((0.62, 0.42, 0.36)), root)
            o.rotation_euler = (0, a * 0.28, 0)
        light("AREA", (x, -0.35, 5.9), (x, -3.0, 3.0), 18, (1.0, 0.72, 0.45), 1.4)
    # ground floor: roller shutter, wide workshop window, entrance
    for i in range(22): cube((-4.1, -0.05 - 0.008 * (i % 2), 0.12 + i * 0.13), (2.9, 0.05, 0.125), flat((0.09, 0.11, 0.14), 0.45, 0.7), root)
    cube((-4.1, -0.1, 3.05), (3.1, 0.18, 0.3), steel, root)
    cube((-0.55, -0.006, 1.85), (3.2, 0.012, 2.1), lit((0.20, 0.11, 0.045), 1.0), root)
    for i in range(5):
        cube((-1.9 + 0.65 * i, -0.014, 1.35 + 0.1 * (i % 3)), (0.34, 0.004, 0.9 + 0.2 * (i % 2)), flat((0.05, 0.028, 0.016), 0.8), root)
    cube((-0.55, -0.016, 1.15), (3.1, 0.004, 0.08), flat((0.05, 0.028, 0.016), 0.8), root)
    for i in range(3): cube((-1.55 + i, -0.018, 2.55), (0.28, 0.004, 0.12), lit((1.0, 0.7, 0.35), 5.0), root)
    for i in range(6): cube((-2.1 + 0.62 * i, -0.04, 1.85), (0.05, 0.06, 2.12), steel, root)
    for dz in (-1.05, 0.0, 0.5, 1.05): cube((-0.55, -0.04, 1.85 + dz), (3.2, 0.06, 0.05), steel, root)
    cube((-0.55, -0.1, 0.74), (3.45, 0.2, 0.09), stone, root)
    door = mat("door", lambda: tinted("wood_table_001", (0.42, 0.2, 0.12), 1.0, 0.35))
    box((2.6, -0.04, 1.2), (1.1, 0.08, 2.4), door, bevel=0.01)
    for z in (0.55, 1.35): box((2.6, -0.09, z), (0.82, 0.02, 0.62), door, bevel=0.012)
    box((2.6, -0.09, 2.0), (0.6, 0.015, 0.42), lit((1.0, 0.68, 0.34), 1.8), bevel=0.004)
    cyl((3.0, -0.12, 1.15), 0.028, 0.09, flat((0.8, 0.6, 0.22), 0.2, 1.0), (R90, 0, 0), bevel=0.012)
    box((3.36, -0.07, 1.4), (0.16, 0.05, 0.26), steel, bevel=0.01)
    box((3.36, -0.1, 1.46), (0.08, 0.012, 0.05), lit((0.2, 0.9, 0.4), 2.0), bevel=0.002)
    box((2.6, -0.12, 2.47), (1.4, 0.26, 0.1), stone, bevel=0.01)
    box((2.6, -0.55, 2.82), (2.0, 1.05, 0.09), steel, (math.radians(6), 0, 0), bevel=0.015)         # canopy
    for x in (1.7, 3.5): stage.Line([(x, -1.0, 2.84), (x, -0.5, 3.12), (x, -0.06, 3.45)], (0.02, 0.02, 0.025), 0.014).draw(1.0)
    brass = flat((0.82, 0.58, 0.2), 0.25, 1.0)
    box((2.6, -0.11, 3.45), (2.7, 0.08, 0.52), steel, bevel=0.015)
    stage.text("THE TRAJECTORY", 0.30, lit((1.0, 0.62, 0.16), 2.6), (2.6, -0.17, 3.45), studio.ANTON, parent=None)
    stage.text("No. 16", 0.16, brass, (1.5, -0.06, 1.75), studio.ANTON)
    for x in (1.55, 3.65):
        box((x, -0.12, 2.15), (0.12, 0.16, 0.22), steel, bevel=0.02)
        box((x, -0.2, 2.12), (0.08, 0.02, 0.14), lit((1.0, 0.66, 0.3), 5.0), bevel=0.006)
        light("POINT", (x, -0.4, 2.1), (0, 0, 0), 25, (1.0, 0.65, 0.3), 0.05)
    light("AREA", (-0.55, -0.3, 1.8), (-0.55, -3.0, 0.2), 45, (1.0, 0.66, 0.35), 2.4)
    for x in (-5.9, 5.9): cyl((x, -0.14, 4.1), 0.06, 8.2, flat((0.02, 0.02, 0.022), 0.35, 0.8), bevel=0)
    # fire escape on the right
    for z in (4.2,):
        cube((5.0, -0.55, z), (1.9, 1.0, 0.05), steel, root)
        for i in range(10): cube((4.1 + 0.2 * i, -1.04, z + 0.5), (0.025, 0.025, 1.0), steel, root)
        cube((5.0, -1.04, z + 1.0), (1.9, 0.04, 0.05), steel, root)
    for i in range(16):
        cube((5.65 - 0.14 * i, -0.82, 4.0 - 0.25 * i), (0.28, 0.55, 0.035), steel, root)
    stage.Line([(5.75, -1.1, 4.9), (3.7, -1.1, 1.2)], (0.02, 0.02, 0.025), 0.02).draw(1.0)
    roof_plant(12.0, 6.0, 8.55, random.Random(8), root)
    cyl((-4.2, 1.2, 9.1), 0.45, 0.05, flat((0.6, 0.62, 0.65), 0.4, 0.8), (math.radians(60), 0, 0.4), root, bevel=0.01)
    box((1.2, 2.5, 8.75), (2.4, 1.6, 0.32), lit((0.5, 0.35, 0.18), 0.9), bevel=0.04)               # skylight


def _city():
    r = random.Random(15)
    renders = [flat(c, 0.85) for c in ((0.16, 0.13, 0.10), (0.09, 0.11, 0.14), (0.20, 0.17, 0.14))]
    block((-10.1, 0.1, 0), 0, 8.0, 3, renders[0], 31)
    block((-19.0, 0.4, 0), 0, 9.4, 2, brick((0.55, 0.42, 0.4)), 32)
    block((10.3, 0.2, 0), 0, 8.4, 2, renders[1], 33)
    block((19.4, 0.0, 0), 0, 9.4, 3, brick((0.7, 0.58, 0.46)), 34)
    for i, x in enumerate(range(-30, 31, 10)):                                 # the second row
        block((x + r.uniform(-1, 1), 11.0, 0), 0, r.uniform(6, 9), r.randint(3, 6), r.choice(renders), 40 + i, shop=False, bay=1.7)
    dark = flat((0.012, 0.018, 0.04), 0.9)
    lights = [lit((1.0, 0.66, 0.3), 2.6), lit((0.6, 0.78, 1.0), 2.0)]
    x = -55.0
    while x < 55:                                                               # the skyline
        w, h = r.uniform(2.5, 6.0), r.uniform(9, 24)
        cube((x + w / 2, 30.0, h / 2), (w * 0.9, 3.0, h), dark)
        for ix in range(int(w * 0.9 / 0.75)):
            for iz in range(int(h / 1.0)):
                if r.random() < 0.2: cube((x + 0.5 + ix * 0.75, 28.48, 0.8 + iz * 1.0), (0.26, 0.02, 0.4), r.choice(lights))
        if r.random() < 0.3: cube((x + w / 2, 29.5, h + 0.9), (0.08, 0.08, 1.8), dark); cube((x + w / 2, 29.5, h + 1.85), (0.2, 0.2, 0.2), lit((1.0, 0.05, 0.03), 8.0))
        x += w + r.uniform(0.1, 1.2)


def build():
    reset()
    sky(1.0)
    _street(); _studio_building(); _city(); _furniture()
    sun = bpy.data.lights.new("moon", "SUN"); sun.energy = 0.9; sun.color = (0.45, 0.6, 1.0); sun.angle = 0.08
    o = stage.link(bpy.data.objects.new("moon", sun)); o.rotation_euler = (math.radians(52), math.radians(18), 0)
    light("AREA", (-7.0, -9.0, 7.0), (0, 0, 3.0), 420, (0.6, 0.68, 1.0), 6.0)
    light("AREA", (8.0, -10.0, 5.0), (2.0, 0, 2.0), 140, (1.0, 0.7, 0.45), 4.0)
    import hq
    hq.keep_shadows(3)
    sun.use_shadow = True


CAMS = {
    "front": ((-3.6, -17.0, 2.4), (0.4, 0.0, 4.9), 31, 5.6, (0.5, 0.0, 3.5)),
    "block": ((-17.0, -17.0, 9.5), (1.0, 1.0, 3.5), 32, 8.0, (-1.0, -1.0, 3.0)),
    "door": ((4.4, -7.2, 1.35), (2.0, -0.2, 2.35), 34, 2.8, (2.3, -1.5, 1.5)),
}


def camera(name):
    loc, look, lens, f, focus = CAMS[name]
    cam = stage.camera(loc, look, lens, f, focus)
    if name != "door":
        cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36
    return cam
