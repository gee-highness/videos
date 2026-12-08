"""The direction of every es06 picture: one camera move each, plus the action that happens in the frame.
CAMERA values are fractions of the focus distance: push (toward the subject), side (right), rise (up), shake (handheld),
or "name": push-in, pull-out, crane-up, crane-down, arc-left, arc-right, whip, dolly-zoom (v_me's camera move names).
An action is f(t, u): t seconds, u eased 0..1 over the picture. It sets object properties and returns the state, so identical drawings are rendered once.
Moves follow the script's {move:...} directives (docs: projects/es06/production/PLAN.md section 4)."""
import math
import bpy

CAMERA = {
    "01": dict(push=0.10), "01a": dict(push=0.08), "01b": dict(push=0.07, side=0.02),
    "02": dict(push=0.32),                                    # a push through the doorway: the reveal
    "03": dict(push=0.05), "03a": dict(push=0.08), "03b": dict(name="pull-out"),
    "04": dict(side=0.10), "04a": dict(push=0.12), "04b": dict(push=0.08),
    "05": dict(push=0.10), "05a": dict(),                     # hold
    "06": dict(push=0.10), "06a": dict(push=0.05), "06b": dict(push=0.08), "06c": dict(name="pull-out"),
    "07": dict(push=0.06), "07a": dict(push=0.05),
    "08": dict(side=0.01), "08a": dict(push=0.10), "08b": dict(push=0.14),
    "09": dict(push=0.06),
    "10": dict(name="pull-out"), "10a": dict(push=0.08), "11": dict(push=-0.07),
    "12": dict(push=0.07), "12a": dict(push=0.07), "13": dict(push=0.05), "13a": dict(push=0.06),
    "14": dict(),                                             # hold, then the sign-off
}


def _second_hand(t, u):
    """The clock's red second hand sweeps at one turn a minute: the hand 'meticulously planned' ticks."""
    angle = round(t / 60 * math.tau, 4)
    bpy.data.objects["clk_s"].rotation_euler.y = angle
    return angle


def _exit_doors_open(t, u):
    """The sliding glass exit opens as the line 'already open' lands: 0 to 0.8 m each way."""
    k = round(min(1.0, max(0.0, (u - 0.1) / 0.8)), 4)
    k = k * k * (3 - 2 * k)
    for name, sgn in (("slideL", -1), ("slideR", 1)):
        bpy.data.objects[name].location.x = 1.0 + sgn * 0.45 + sgn * 0.8 * k
    return k


def _car_drives_away(t, u):
    """The hatchback pulls away along the wet motorway at 22 m/s; its wheels roll without sliding."""
    dist = round(22.0 * t * (0.25 + 0.75 * min(1.0, t / 1.2)), 3)             # eases up to speed in the first second
    bpy.data.objects["car"].location.y = 8.0 + dist
    for o in bpy.data.objects:
        if o.name.startswith("wheel_"):
            o.rotation_euler.x = -dist / 0.31
    return dist


ACTION = {"06a": _second_hand, "06c": _exit_doors_open, "08": _car_drives_away}
