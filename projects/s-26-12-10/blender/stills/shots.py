"""lv01 teaser: fifteen pictures, every one inside the studio loft (essay/blender/lib/hq.py). Cards are pinned to the story wall or shown
on the anchor video wall; the host stands at the anchor desk or the window mark. Stills show the end of each picture (STILL_T=<s> for
another moment). Cards: blender/cards.py. Words trigger things through production/beats.json."""
import json, math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(PROJ, "..", ".."))
sys.path.append(os.path.join(ROOT, "essay", "blender", "lib"))
import essay_kit as kit
import phone, stage, studio, hq
from stage import R90, card, ease, show

CARDS = os.path.join(PROJ, "media", "cards")
C = lambda n: os.path.join(CARDS, n + ".png")


def _json(n):
    p = os.path.join(PROJ, "production", n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


BEATS, TIMING = _json("beats.json"), _json("timing.json")
STATE = {}


def reset():
    phone._MATS.clear()


def performer(key, zone, **kw):
    v = BEATS.get(key, {})
    return hq.host(zone, wav=v.get("voice"), at=v.get("at", 0.25), **kw)


def wall(name):
    """A screen card on the anchor video wall (3:2), lit like a screen."""
    root = stage.empty("wallcard", (2.66, 0.066, 2.20))
    s = phone.sheet("face", 1.5, 0.94, 0.002, stage.printed(C(name), lift=1.1, rough=0.4), root, (0, 0, 0)); s.rotation_euler = (R90, 0, 0)
    return root


def board(*cards):
    """cards: (name, x, z, w, h, tilt_deg) pinned on the story board."""
    out = []
    for n, x, z, w, h, tilt in cards:
        out.append(card(C(n), w, h, (x, studio.FACE, z), math.radians(tilt)))
    return out


def story(key, cards, look=False):
    """Cards pop onto the board on the narration's beat words, in order."""
    hq.build()
    objs = board(*cards)
    hq.camera("story")
    times = sorted(BEATS.get(key, {}).get("beats", {}).values())
    times = [0.15] + times[:len(objs) - 1]                  # the photo is pinned from the start, the cards land on the beats
    while len(times) < len(objs): times.insert(1, 0.6)
    homes = [tuple(o.location) for o in objs]

    def apply(t):
        for j, o in enumerate(objs):
            stage.pop(o, t, times[j] if j < len(times) else 0.15, dur=0.4, drop=0.05, home=homes[j])
    return apply


def anchor(key, name, host=True, explain=0.55):
    hq.build()
    wall(name)
    h = performer(key, "anchor") if host else None
    hq.camera("anchor")

    def apply(t):
        if h: h.perform(t, explain=explain * (0.5 + 0.5 * math.sin(t * 1.7) ** 2))
    return apply


def L3(photo, c1, c2):
    """A credited photo print and a card side by side on top, the second card wide below."""
    return [(photo, -0.41, 2.02, 0.52, 0.42, -2), (c1, 0.14, 2.00, 0.54, 0.38, 2), (c2, -0.15, 1.28, 0.92, 0.55, -1)]


def L2(photo, c1):
    return [(photo, -0.26, 2.00, 0.64, 0.50, -2), (c1, -0.12, 1.30, 0.90, 0.60, 1.5)]


def s01(k, B, D): return anchor(k, "wall_chip")
def s02(k, B, D): return story(k, L3("p_court", "indictment", "shao"))
def s03(k, B, D): return story(k, L3("p_servers", "indictment", "megaspeed"))
def s04(k, B, D): return anchor(k, "wall_12h", explain=0.7)
def s05(k, B, D): return story(k, L3("p_nvidiahq", "recall", "notcharged"))


def s06(k, B, D):
    """The host listens on the lounge one-seater while the second voice (off camera) asks."""
    hq.build(); h = hq.host("lounge"); hq.camera("lounge")
    return lambda t: h.perform(t + 3.0, explain=0.0)


def s07(k, B, D): return anchor(k, "wall_anthropic", explain=0.65)
def s08(k, B, D): return story(k, L3("p_capitol", "twoweek", "law"))
def s09(k, B, D): return story(k, L2("p_knesset", "eisen"))
def s10(k, B, D): return anchor(k, "wall_israel", host=False)
def s11(k, B, D): return story(k, L2("p_capitol", "clock"))
def s12(k, B, D): return anchor(k, "wall_troops", host=False)
def s13(k, B, D): return story(k, L3("p_riyadh", "riyadh", "tanker"))
def s14(k, B, D): return anchor(k, "wall_oil", host=False)


def s15(k, B, D):
    hq.build()
    h = performer(k, "window")
    cam = hq.camera("window"); cam.data.lens = 60
    wave = TIMING.get(k, 5.0) - 1.4
    pos = tuple(float(v) for v in os.environ.get("FEDPOS", "4.93,-0.62,1.62").split(","))
    fed = card(C("p_fed"), 0.86, 0.66, pos, 0.0)
    fed.rotation_euler = (0, 0, math.radians(float(os.environ.get("FEDROT", "-90"))))
    fed_t = B.get("Fed", 0.5)

    def apply(t):
        stage.pop(fed, t, fed_t, dur=0.4, home=pos)
        h.perform(t, explain=0.5 * (1 - ease((t - wave) / 0.4)))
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


SHOTS = {"%02d" % i: _wrap("%02d" % i, f) for i, f in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15), 1)}
