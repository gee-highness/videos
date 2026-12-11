"""es07 camera moves, and the action of each picture: shots.py poses everything for the time asked."""
import shots

CAMERA = {
    "01": dict(push=0.12), "01a": dict(shake=0.22, push=0.05, side=0.015), "02": dict(push=0.10), "03": dict(push=0.04, side=0.04),
    "04": dict(shake=0.22, push=0.07), "05": dict(push=0.05), "06": dict(shake=0.22, push=0.05, side=-0.015), "07": dict(push=0.07, side=-0.03),
    "08": dict(push=0.07), "09": dict(shake=0.22, push=0.06), "10": dict(side=0.10, push=0.05), "11": dict(push=0.10), "12": dict(shake=0.22, push=0.07),
}


def _act(t, u):
    shots.STATE["apply"](t)
    return round(t, 3)


ACTION = {k: _act for k in shots.SHOTS}
