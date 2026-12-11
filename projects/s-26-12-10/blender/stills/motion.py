"""lv01 teaser camera moves, and the action of each picture: shots.py poses everything for the time asked."""
import shots

CAMERA = {
    "01": dict(push=0.07, shake=0.2), "02": dict(push=0.08), "03": dict(push=0.06, side=0.03), "04": dict(push=0.07, shake=0.2),
    "05": dict(push=0.08), "06": dict(push=0.06, side=-0.02, shake=0.2), "07": dict(push=0.07, shake=0.2), "08": dict(push=0.07, side=-0.03),
    "09": dict(push=0.09), "10": dict(push=0.10), "11": dict(push=0.09), "12": dict(push=0.10, shake=0.2),
    "13": dict(push=0.07, side=0.03), "14": dict(push=0.10), "15": dict(push=0.05, shake=0.2),
}


def _act(t, u):
    shots.STATE["apply"](t)
    return round(t, 3)


ACTION = {k: _act for k in shots.SHOTS}
