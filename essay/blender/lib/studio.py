"""The host's studio, reusable in every video (design brief: essay/blender/sets/studio_newsroom.design.md).
   board = studio.build()                     the room, pin board, ON AIR box, side desk, shelves, plant and lights
   h = studio.Performer(x, wav, at)           the host: talks with the narration, points, pins, waves, blinks
   h.perform(t, reach=(x, y, z), amount=1.0)  one drawing at time t
   studio.pin_in(card, t, t0, home, hand)     a card travels from the host's hand to its place on the board
The host file is private and never committed: HOST_VRM, else ../v_me/hosts/me/me.vrm beside this repo."""
import array, importlib.util, math, os, sys, wave
import bpy
from mathutils import Matrix, Quaternion, Vector
import essay_kit as kit
import phone, stage, host, idle, skin
from stage import R90, box, solid, tinted, light, clamp, ease

# essay/blender/queue.py would shadow the standard module the glTF importer needs
_q = os.path.join(os.path.dirname(os.__file__), "queue.py")
if getattr(sys.modules.get("queue"), "__file__", None) != _q:
    _spec = importlib.util.spec_from_file_location("queue", _q); _m = importlib.util.module_from_spec(_spec); sys.modules["queue"] = _m; _spec.loader.exec_module(_m)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ANTON = os.path.join(ROOT, "essay", "fonts", "Anton-Regular.ttf")
BX = -0.18            # centre of the pin board
FACE = 0.112          # y of anything pinned to it


def build():
    kit.hdri_world("brown_photostudio_02", "2k", 0.18, 200)
    box((0, 0.22, 1.5), (5.0, 0.1, 3.4), tinted("blue_plaster_wall", (0.16, 0.24, 0.34), 1.0), bevel=0, per_metre=0.8)
    box((0, -1.6, -0.03), (5.0, 3.8, 0.06), kit.tex_mat("wood_floor", "1k", 1.0), bevel=0, per_metre=0.7)
    wood = kit.tex_mat("wood_table_001", "1k", 1.0)
    box((BX, 0.15, 1.52), (1.12, 0.04, 1.62), tinted("hessian_230", (0.72, 0.55, 0.36), 1.0, 0.95), bevel=0.004, per_metre=3)
    for size, l in (((1.22, 0.07, 0.06), (BX, 0.13, 2.36)), ((1.22, 0.07, 0.06), (BX, 0.13, 0.68)), ((0.06, 0.07, 1.74), (BX - 0.59, 0.13, 1.52)), ((0.06, 0.07, 1.74), (BX + 0.59, 0.13, 1.52))):
        box(l, size, wood, bevel=0.01)
    box((-0.62, -0.62, 0.72), (0.82, 0.46, 0.045), wood, bevel=0.01)
    for x in (-0.98, -0.26):
        for y in (-0.80, -0.44): box((x, y, 0.35), (0.05, 0.05, 0.70), solid((0.02, 0.02, 0.022), 0.35, 0.9), bevel=0.006)
    phone.make("deskphone", "home_banned.png", (-0.36, -0.76, 0.752), (0, 0, math.radians(-18)), scale=1.0, glow=0.9)
    kit.load_model("office_notepads", (-0.60, -0.62, 0.743), (0, 0, math.radians(8)), 0.8)
    kit.load_model("potted_plant_02", (0.78, -0.12, 0.0), (0, 0, 0.6), 1.5)
    kit.load_model("wooden_display_shelves_01", (1.05, 0.02, 0.0), (0, 0, 0), 1.0)
    box((-0.45, 0.12, 2.54), (0.46, 0.09, 0.17), solid((0.012, 0.012, 0.016), 0.35), bevel=0.015)
    stage.text("ON AIR", 0.11, solid((1.0, 0.04, 0.02), 0.5, emit=1.8), (-0.45, 0.07, 2.54), ANTON)
    light("AREA", (-1.4, -2.0, 2.6), (0, 0, 1.3), 42, (1.0, 0.88, 0.74), 0.9)
    light("AREA", (1.8, -1.8, 1.5), (0.2, -0.3, 1.3), 13, (0.7, 0.82, 1.0), 1.6)
    light("AREA", (1.15, -0.05, 2.5), (0.45, -0.5, 1.45), 22, (1.0, 0.6, 0.28), 0.35)
    light("AREA", (0.1, -2.2, 1.75), (0.45, -0.5, 1.5), 7, (1.0, 0.95, 0.92), 0.8)
    light("SPOT", (-0.2, -0.7, 2.9), (-0.25, 0.15, 1.7), 30, (1.0, 0.86, 0.66), 0.1, 70)


def envelope(path):
    """Loudness of the narration, 25 values a second, 0..1."""
    if not path or not os.path.exists(path): return []
    with wave.open(path) as w:
        sr, ch = w.getframerate(), w.getnchannels(); data = array.array("h", w.readframes(w.getnframes()))
    step = int(sr * 0.04) * ch
    env = [math.sqrt(sum(v * v for v in data[i:i + step:4]) / max(1, len(data[i:i + step:4]))) for i in range(0, len(data), step)]
    peak = sorted(env)[int(len(env) * 0.95)] if env else 1
    return [min(1.0, (e / peak) ** 0.8) if e > peak * 0.1 else 0.0 for e in env]


UP = Vector((0, 0, 1))
# hand shapes: curl of index, middle, ring, little
OFFERING = (0.07, 0.12, 0.2, 0.3)
RELAXED, POINTING, OPEN = (0.25, 0.35, 0.42, 0.5), (0.05, 1.0, 1.15, 1.25), (0.02, 0.04, 0.07, 0.1)


class Performer:
    """Arms are posed by where the hand is and which way the elbow points, both measured from the shoulder as
    (out to the side, forward to camera, up), in metres. The elbow always hangs: it never flips above the hand."""
    def __init__(self, x=0.43, wav=None, at=0.25, turn=-0.28, path=None, y=-0.55, sit=0.0):
        path = path or os.environ.get("HOST_VRM") or os.path.join(ROOT, "..", "v_me", "hosts", "me", "me.vrm")
        h = host.Host(os.path.abspath(path)); host.reshade(h, "cinema", {}, lift=0.05); skin.upgrade(h)
        self.h, self.x, self.turn, self.sit = h, x, turn, sit
        h.arm.rotation_mode = "XYZ"; h.arm.location = (x, y, 0.0); h.arm.rotation_euler = (0, 0, math.pi + turn)
        self.env, self.at = envelope(wav), at
        bpy.context.view_layer.update()
        self.rest_pos = {s: self.world(s + "_UpperArm") for s in ("L", "R")}
        self.len = {s: ((self.world(s + "_LowerArm") - self.world(s + "_UpperArm")).length,
                        (self.world(s + "_Hand") - self.world(s + "_LowerArm")).length) for s in ("L", "R")}
        self.hip_z = self.world("C_Hips").z                 # standing height, read once: a later read would see the last pose
        self.ankle = {s: self.world(s + "_Foot") for s in ("L", "R")}
        self.foot_rest = {s: h.bone(s + "_Foot").matrix.to_quaternion() for s in ("L", "R")}
        self.leg = {s: ((self.world(s + "_LowerLeg") - self.world(s + "_UpperLeg")).length,
                        (self.ankle[s] - self.world(s + "_LowerLeg")).length) for s in ("L", "R")}
        self.seed = int(abs(x) * 100) + int(at * 10) % 7

    def world(self, short):
        return self.h.arm.matrix_world @ self.h.bone(short).head

    def frame(self, side):
        """out, forward, up for this side of the body."""
        out = self.rest_pos[side] - self.rest_pos["L" if side == "R" else "R"]; out.z = 0; out.normalize()
        fwd = UP.cross(out) if side == "R" else out.cross(UP)
        return out, fwd, UP

    def local(self, side, v):
        o, f, u = self.frame(side)
        return o * v[0] + f * v[1] + u * v[2]

    def hand_offset(self, side, point):
        """The hand position (as an offset) when reaching for a point in the room: arm nearly straight."""
        o, f, u = self.frame(side)
        d = Vector(point) - self.rest_pos[side]
        v = Vector((d.dot(o), d.dot(f), d.dot(u)))
        v.x = max(v.x, 0.10 * v.length); v.y = max(v.y, -0.35 * v.length)    # never across the body or far behind it
        reach = (self.len[side][0] + self.len[side][1]) * 0.93
        return v.normalized() * min(reach, d.length)

    def hand_at(self, point):
        return self.rest_pos["R"] + self.local("R", self.hand_offset("R", point))

    def loud(self, t):
        i = int((t - self.at) * 25)
        return self.env[i] if 0 <= i < len(self.env) else 0.0

    def aim(self, bone, child, direction):
        """Swing a bone so that it points along a world direction (shortest turn from rest)."""
        pb = self.h.bone(bone)
        W = self.h.arm.matrix_world
        want = W.to_3x3().inverted() @ direction
        have = self.h.bone(child).head - pb.head
        q = have.rotation_difference(want)
        head = pb.head.copy()
        pb.matrix = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ pb.matrix
        bpy.context.view_layer.update()

    def twist(self, bone, child, palm_bone, palm_want):
        """Roll the forearm so the palm faces the way asked."""
        pb, hand = self.h.bone(bone), self.h.bone(palm_bone)
        W = self.h.arm.matrix_world.to_3x3()
        axis = (self.h.bone(child).head - pb.head).normalized()
        palm = hand.matrix.to_3x3() @ hand.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, -1))   # palm faces down in the rest pose
        want = W.inverted() @ palm_want
        a = palm - axis * palm.dot(axis); c = want - axis * want.dot(axis)
        if a.length < 1e-4 or c.length < 1e-4: return
        angle = math.atan2(axis.dot(a.cross(c)), a.dot(c))
        angle = max(-2.2, min(2.2, angle))
        head = pb.head.copy()
        pb.matrix = Matrix.Translation(head) @ Matrix.Rotation(angle, 4, axis) @ Matrix.Translation(-head) @ pb.matrix
        bpy.context.view_layer.update()

    def arm(self, side, hand, pole, palm):
        h = self.h
        for part in ("UpperArm", "LowerArm", "Hand"):
            h.bone(f"{side}_{part}").rotation_quaternion = Quaternion()
        bpy.context.view_layer.update()
        S = self.world(side + "_UpperArm")
        L1, L2 = self.len[side]
        to = self.local(side, hand)
        d = max(0.06, min(L1 + L2 - 0.004, to.length)); n = to.normalized()
        P = self.local(side, pole); P = (P - n * P.dot(n)).normalized()
        along = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
        elbow = S + n * along + P * math.sqrt(max(0.0, L1 * L1 - along * along))
        target = S + n * d
        self.aim(side + "_UpperArm", side + "_LowerArm", elbow - S)
        self.aim(side + "_LowerArm", side + "_Hand", target - self.world(side + "_LowerArm"))
        self.twist(side + "_LowerArm", side + "_Hand", side + "_Hand", self.local(side, palm))

    def fingers(self, side, shape, t):
        sx = 1 if side == "R" else -1
        for n, (finger, c) in enumerate(zip(("Index", "Middle", "Ring", "Little"), shape)):
            wiggle = 0.07 * idle.noise(t, 40 + n + (5 if side == "L" else 0), 0.55)
            for i in (1, 2, 3):
                try: self.h.turn(self.h.bone(f"{side}_{finger}{i}"), ("Y", sx * (c + wiggle) * 0.85))
                except KeyError: pass

    def energy(self, t):
        """Loudness smoothed over a fifth of a second, and how sharply it is rising (a stressed word)."""
        now = sum(self.loud(t + d) for d in (-0.08, -0.04, 0.0, 0.04, 0.08)) / 5
        before = sum(self.loud(t - 0.24 + d) for d in (-0.08, -0.04, 0.0, 0.04, 0.08)) / 5
        return now, max(0.0, now - before)

    def stance(self, t, breath):
        """Weight moves from foot to foot while both feet stay where they are."""
        h, seed = self.h, self.seed
        hips = h.bone("C_Hips")
        hips.location = (0, 0, 0); hips.rotation_quaternion = Quaternion()
        for side in ("L", "R"):
            for part in ("UpperLeg", "LowerLeg", "Foot"):
                h.bone(f"{side}_{part}").rotation_quaternion = Quaternion()
        weight = idle.held(t, seed + 1, 3.4, 1.5)
        yaw = 0.05 * idle.held(t, seed + 2, 4.6, 1.8) + 0.012 * idle.noise(t, seed + 3, 0.3)
        across = self.rest_pos["L"] - self.rest_pos["R"]; across.z = 0; across.normalize()
        move = across * (0.034 * weight + 0.005 * idle.noise(t, seed + 4, 0.4)) + Vector((0, -1, 0)) * 0.008 * idle.noise(t, seed + 5, 0.25)
        move.z = -0.010 - 0.007 * abs(weight) + 0.0015 * breath
        if self.sit:
            weight = 0.0
            move = Vector((0.0, 0.0, self.sit + 0.09 - self.hip_z + 0.002 * breath))
        local = hips.bone.matrix_local.to_3x3().inverted() @ (h.arm.matrix_world.to_3x3().inverted() @ move)
        hips.location = local
        roll = 0.045 * weight
        h.turn(hips, ("Y", roll), ("Z", yaw))
        bpy.context.view_layer.update()
        for side in ("L", "R"):
            S = self.world(side + "_UpperLeg"); L1, L2 = self.leg[side]
            if self.sit:                                  # knees at 90 degrees: thigh level, shin straight down (owner, 9 Dec 2026)
                fl = self.frame(side)[1].copy(); fl.z = 0.0; fl.normalize()
                # a relaxed sit, not a rigid one: knees a hand apart, one foot a little behind the other, toes turned out,
                # shin leaning a few degrees so the thigh is level but the knee never locks at an exact right angle
                sgn = 1.0 if side == "L" else -1.0
                slow = 0.012 * idle.noise(t, seed + 11, 0.2)
                knee = S + fl * (L1 + 0.01 * sgn + slow) + self.frame(side)[0] * 0.055
                ankle = knee - UP * L2 + fl * (-0.05 if side == "R" else 0.02) + self.frame(side)[0] * 0.03
                self.aim(side + "_UpperLeg", side + "_LowerLeg", knee - S)
                self.aim(side + "_LowerLeg", side + "_Foot", ankle - self.world(side + "_LowerLeg"))
                foot = h.bone(side + "_Foot"); head = foot.head.copy()
                foot.matrix = Matrix.LocRotScale(head, self.foot_rest[side], None)
                continue
            ankle = self.ankle[side]
            to = ankle - S
            d = max(0.2, min(L1 + L2 - 0.0005, to.length)); n = to.normalized()
            fwd = self.frame(side)[1]; P = (fwd - n * fwd.dot(n)).normalized()
            along = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
            knee = S + n * along + P * math.sqrt(max(0.0, L1 * L1 - along * along))
            self.aim(side + "_UpperLeg", side + "_LowerLeg", knee - S)
            self.aim(side + "_LowerLeg", side + "_Foot", ankle - self.world(side + "_LowerLeg"))
            foot = h.bone(side + "_Foot"); head = foot.head.copy()
            foot.matrix = Matrix.LocRotScale(head, self.foot_rest[side], None)
        bpy.context.view_layer.update()
        return (0.0 if self.sit else roll), (0.0 if self.sit else yaw), weight

    def perform(self, t, reach=None, amount=0.0, explain=0.0, wave_k=0.0, look_board=0.0):
        """amount: 0..1 pointing at `reach`. explain: 0..1 hands talking. wave_k: 0..1 goodbye wave."""
        h, seed = self.h, self.seed
        talk, stress = self.energy(t)
        clamp01 = lambda v: max(0.0, min(1.0, v))
        amount, explain, wave_k = clamp01(amount), clamp01(explain), idle.minjerk(wave_k)
        breath = math.sin(math.tau * t / 4.2 + 0.4 * idle.noise(t, seed + 6, 0.2))
        roll, yaw, weight = self.stance(t, breath)
        look = 0.30 * look_board
        sway = 0.018 * idle.noise(t, seed + 7, 0.33)
        h.turn(h.bone("C_Spine"), ("Y", -roll * 0.55), ("Z", -yaw * 0.35 + look * 0.15), ("X", 0.012 * idle.noise(t, seed + 8, 0.28) - 0.02 * talk * explain))
        h.turn(h.bone("C_Chest"), ("X", 0.013 * breath + sway * 0.6), ("Y", -roll * 0.35), ("Z", look * 0.2))
        h.turn(h.bone("C_UpperChest"), ("X", 0.010 * breath), ("Y", -roll * 0.1 + sway * 0.4), ("Z", look * 0.1 - yaw * 0.2))
        calm = 1.0 - 0.65 * look_board
        head_z = calm * (0.065 * idle.held(t, seed + 9, 2.6, 0.8) + 0.035 * idle.noise(t, seed + 10, 0.45))
        head_x = calm * (0.028 * idle.noise(t, seed + 11, 0.55) + 0.015 * idle.held(t, seed + 12, 3.1, 0.9)) - 0.16 * stress - 0.02 * talk
        head_y = calm * (0.055 * idle.held(t, seed + 13, 3.9, 1.1) + 0.018 * idle.noise(t, seed + 14, 0.4))
        h.turn(h.bone("C_Neck"), ("Z", -self.turn * 0.2 + look * 0.3 + head_z * 0.35), ("X", head_x * 0.4), ("Y", head_y * 0.4 - roll * 0.1))
        h.turn(h.bone("C_Head"), ("X", head_x * 0.6), ("Y", head_y * 0.6), ("Z", -self.turn * 0.65 + look * 0.7 + head_z * 0.65))
        dart_z = 0.06 * idle.held(t, seed + 15, 1.5, 0.09); dart_x = 0.03 * idle.held(t, seed + 16, 2.2, 0.09)
        for side in ("L", "R"):                      # the eyes stay on the viewer while the head moves, with small jumps
            try: h.turn(h.bone(side + "_FaceEye"), ("Z", dart_z - head_z * 0.55 + yaw * 0.3), ("X", dart_x - head_x * 0.4))
            except KeyError: pass
        bpy.context.view_layer.update()

        mix = lambda a, b, k: Vector(a).lerp(Vector(b), k)
        style = 0.5 + 0.5 * idle.held(t, seed + 17, 2.3, 0.75)          # between two ways of talking with the hands
        for side, phase, i in (("R", 0.0, 0), ("L", 2.1, 1)):
            wander = Vector((idle.noise(t, seed + 20 + i, 0.5), idle.noise(t, seed + 22 + i, 0.45), idle.noise(t, seed + 24 + i, 0.55)))
            swing = -0.012 * weight if side == "R" else 0.012 * weight
            hand = Vector((0.085 + swing, 0.035, -0.478 + 0.004 * breath)) + wander * 0.012
            pole = Vector((0.35, -1.0, 0.0)); palm = Vector((-1.0, 0.1, 0.0))
            if self.sit:                          # hands resting on the thighs
                hand = Vector((0.045, 0.255, -0.335 + 0.003 * breath)) + wander * 0.008
                pole = Vector((0.75, -0.7, -0.25)); palm = Vector((-0.2, 0.0, -1.0))
            k = explain * (1.0 if side == "R" else 0.55 + 0.45 * (1 - style))
            if k > 0:
                a_pose = (0.085, 0.275, -0.185)
                b_pose = (0.14, 0.255, -0.135) if side == "R" else (0.06, 0.17, -0.31)
                beat = math.sin(t * 3.1 + phase + 1.3 * idle.noise(t, seed + 26 + i, 0.3))
                talking = mix(a_pose, b_pose, style) + wander * 0.022 + Vector((0.016 * beat, 0.014 * beat, (0.012 + 0.032 * talk) * beat))
                talking += Vector((0.0, 0.05, -0.06)) * stress * (1.0 if side == "R" else 0.6)     # a flick on the stressed word
                hand = mix(hand, talking, k)
                pole = mix(pole, (0.38, -0.5, -1.0), k); palm = mix(palm, (-0.55, 0.15, 0.8), k)
            shape = tuple(p + (q - p) * k for p, q in zip(RELAXED, OFFERING))      # open hands while talking
            if side == "R" and amount > 0 and reach is not None:
                at = self.hand_offset("R", reach)
                arc = math.sin(math.pi * amount)
                hand = mix(hand, at, amount) + Vector((0.025, 0.075, 0.0)) * arc + wander * 0.006
                pole = mix(pole, (0.25, -0.25, -1.0), amount); palm = mix(palm, (-0.15, 0.55, -0.8), amount)
                shape = tuple(p + (q - p) * amount for p, q in zip(RELAXED, POINTING))
            if side == "R" and wave_k > 0:
                w = math.sin(t * 9.0)
                hand = mix(hand, (0.17 + 0.075 * w, 0.17, 0.10 + 0.012 * abs(w)), wave_k) + Vector((0.05, 0.08, 0.0)) * math.sin(math.pi * wave_k)
                pole = mix(pole, (0.55, -0.1, -1.0), wave_k); palm = mix(palm, (0.0, 1.0, 0.0), wave_k)
                shape = tuple(p + (q - p) * wave_k for p, q in zip(shape, OPEN))
            lift = max(0.0, min(1.0, (hand.z + 0.34) / 0.55))              # the shoulder rises with the arm and with the breath
            h.turn(h.bone(side + "_Shoulder"), ("Y", (-1 if side == "R" else 1) * (0.17 * lift + 0.018 * max(0.0, breath))))
            bpy.context.view_layer.update()
            self.arm(side, hand, pole, palm)
            self.fingers(side, shape, t)

        face = {"fun": 0.22 + 0.07 * idle.held(t, seed + 30, 3.0, 0.9)}
        if talk > 0.04:
            face["a" if talk > 0.6 else ("i", "o", "e", "u")[int(t * 6.5) % 4]] = min(0.9, 0.18 + talk * 0.75); face["fun"] = 0.1
        lids = idle.blink(t, seed + 31)
        if lids > 0: face["blink"] = lids
        if wave_k > 0.5: face["joy"] = 0.25
        h.set_face(face, bpy.context.scene.frame_current)
        bpy.context.view_layer.update()


def pin_in(card, t, t0, home, hand, dur=0.45):
    """The card leaves the host's hand at t0 and lands flat on the board."""
    stage.show(card, t >= t0 - 0.12)
    k = ease((t - t0) / dur)
    start = Vector(hand) + Vector((0, -0.06, 0))
    card.location = start.lerp(Vector(home), k) + Vector((0, -0.12 * math.sin(math.pi * k), 0))
    card.scale = (0.45 + 0.55 * k,) * 3


def window(t, start, end, fade=0.45):
    """0..1: comes in from `start`, leaves after `end`. For gestures that must never snap on or off."""
    return ease((t - start) / fade) * (1 - ease((t - end) / fade))


def reach_amount(t, events, rise=0.45, hold=0.55, fall=0.55):
    """events: [(time, point)]. Returns (point, 0..1). Between close events the arm stays out and glides to the next point."""
    ks = [ease((t - (t0 - rise)) / rise) * (1 - ease((t - (t0 + hold)) / fall)) for t0, _ in events]
    total = sum(ks)
    if total <= 0: return None, 0.0
    point = sum((Vector(p) * k for k, (_, p) in zip(ks, events)), Vector()) / total
    return point, min(1.0, total)
