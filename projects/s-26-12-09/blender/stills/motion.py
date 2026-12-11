"""es07 camera moves, and the action of each picture: shots.py poses everything for the time asked."""
import shots

CAMERA = {
    "01": dict(push=0.07, shake=0.2), "02": dict(push=0.10), "03": dict(push=0.04, side=0.04), "04": dict(push=0.07, shake=0.22),
    "05": dict(push=0.08, shake=0.2), "06": dict(push=0.05, side=-0.015, shake=0.22), "07": dict(push=0.07, side=-0.03),
    "08": dict(push=0.07, shake=0.22), "09": dict(side=0.10, push=0.05), "10": dict(push=0.10), "11": dict(push=0.07, side=-0.03, shake=0.2),
    "12": dict(pull=0.0, push=-0.10, shake=0.2),
}


def _act(t, u):
    shots.STATE["apply"](t)
    return round(t, 3)


ACTION = {k: _act for k in shots.SHOTS}
