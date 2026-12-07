"""The direction of every es02 picture: one camera move each, plus the action that happens in the frame.
CAMERA values are fractions of the focus distance: push (toward the subject), side (right), rise (up), shake (handheld),
or "name": push-in, pull-out, crane-up, crane-down, arc-left, arc-right, whip, dolly-zoom (v_me's camera move names).
An action is f(t, u) with t in seconds and u = eased 0..1 over the picture. It sets object properties and returns them,
so that two identical drawings are rendered once only."""
import bpy

CAMERA = {
    "01": dict(push=0.10), "01b": dict(), "02": dict(push=0.12), "02b": dict(push=0.14),
    "03": dict(push=0.07), "03b": dict(push=0.10, side=0.03), "03c": dict(push=0.12), "04": dict(push=0.09),
    "05": dict(side=0.05, shake=0.5), "05b": dict(push=0.10), "06": dict(side=0.04), "06b": dict(push=0.07),
    "07": dict(push=0.05), "07b": dict(push=0.10), "07c": dict(side=0.07),
    "08": dict(push=0.10), "08b": dict(push=0.08, side=-0.03),
    "09": dict(rise=0.07), "09b": dict(side=0.12), "09c": dict(name="whip"),
    "10": dict(push=-0.08), "10b": dict(name="crane-up"), "11": dict(push=0.09), "11b": dict(push=0.11),
    "12": dict(push=0.09), "12b": dict(rise=0.06), "12c": dict(name="crane-up"), "12d": dict(push=0.09),
    "13": dict(push=0.04), "14": dict(name="pull-out"), "14b": dict(name="push-in"),
}


def _porch_lamps_warm_up(t, u):
    level = round(0.25 + 0.75 * min(1.0, t / 1.6), 3)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "POINT" and abs(abs(o.location.x) - 0.86) < 0.01:
            o.data.energy = 28 * level
    return level


def _vault_door_swings_open(t, u):
    angle = round(-0.12 - 1.70 * u, 4)          # radians: nearly shut, then 104 degrees open
    bpy.data.objects["door"].rotation_euler.z = angle
    return angle


def _sedan_pulls_away(t, u):
    car = bpy.data.objects["car"]
    x = round(-1.9 + 3.8 * u, 4)
    car.location.x = x
    for o in bpy.data.objects:
        if o.parent == car and o.name.startswith("wheel"):
            o.rotation_euler.y = x / 0.355      # rolls without sliding
    return x


ACTION = {"01": _porch_lamps_warm_up, "04": _vault_door_swings_open, "06": _sedan_pulls_away}
