"""Loft scenes for any project from its plan.json, so a video needs no hand-written shots.py (docs: v_me_studio/docs/AI_GUIDE.md).
A project's blender/stills/shots.py and motion.py are two-line stubs that call this (studio/pack.cjs writes them).

plan.json "shots": { "01": {...}, "02": {...} }   keys = picture numbers (the [img] lines in order, 01, 02 ...)
  zone     "desk"     host at the news desk, "screen": <card> on the video wall behind
           "board"    the story wall, "items": [<card>, ...] (1 to 4) pinned in order on the beat words; "host": true puts the host beside it
           "lounge"   host seated in the lounge chair ("listen": true = no lip sync, for the off-camera second voice)
           "window"   host at the window, optional "print": <card> pinned on the wall beside it
           "research" host at the research desk
           "wide"     the whole loft, no host unless "host": true (host stands at the news desk)
  host     true/false (default true for desk, lounge, window, research)
  explain  0..1 how much the host gestures (default 0.55)
  wave     true = a small wave in the last 1.4 s (sign-off)
  move     {"push": 0.07, "side": 0.0, "shake": 0.2}  slow camera move (push in, slide sideways, handheld)
  lens     camera lens in mm (default per zone)
  times    optional list of seconds for each board item / print to appear (else the beat words, in order)"""
import json, math, os, struct
import bpy
import phone, stage, studio, hq
from stage import R90, card, ease

ZONES = {"desk": "anchor", "board": "story", "lounge": "lounge", "window": "window", "research": "research", "wide": "wide"}
HOST_DEFAULT = {"desk": True, "board": False, "lounge": True, "window": True, "research": True, "wide": False}
# story-board slots (x, z, max width, max height, tilt) by number of items
SLOTS = {
    1: [(-0.10, 1.72, 1.10, 0.80, -1)],
    2: [(-0.26, 2.00, 0.64, 0.50, -2), (-0.12, 1.30, 0.90, 0.60, 1.5)],
    3: [(-0.41, 2.02, 0.52, 0.42, -2), (0.14, 2.00, 0.54, 0.38, 2), (-0.15, 1.28, 0.92, 0.55, -1)],
    4: [(-0.41, 2.02, 0.52, 0.42, -2), (0.14, 2.00, 0.54, 0.38, 2), (-0.41, 1.34, 0.52, 0.42, 1), (0.14, 1.32, 0.54, 0.40, -1.5)],
}
PRINT_AT = {"window": ((4.93, -0.62, 1.62), -90, 0.86)}


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" else (3, 2)


def fitted(path, w, h):
    pw, ph = png_size(path); r = pw / ph
    return (w, w / r) if w / r <= h else (h * r, h)


class Plan:
    def __init__(self, proj):
        self.proj = proj
        j = lambda *p: json.load(open(os.path.join(proj, *p), encoding="utf-8")) if os.path.exists(os.path.join(proj, *p)) else {}
        self.plan, self.beats, self.timing = j("plan.json"), j("production", "beats.json"), j("production", "timing.json")
        self.cards = os.path.join(proj, "media", "cards")
        self.state = {}
        missing = [k for k, s in self.plan.get("shots", {}).items() if s.get("zone", "desk") not in ZONES]
        if missing: raise SystemExit("plan.json: unknown zone in shots %s (use %s)" % (missing, ", ".join(ZONES)))

    def png(self, name):
        p = os.path.join(self.cards, name + ".png")
        if not os.path.exists(p): raise SystemExit("card %s is not made yet: run the Cards job (plan_cards.py)" % name)
        return p

    def times(self, key, n, spec, first=0.15):
        if spec.get("times"): return [float(x) for x in spec["times"]][:n] + [0.6] * max(0, n - len(spec["times"]))
        beats = sorted(self.beats.get(key, {}).get("beats", {}).values())
        t = [first] + beats[:n - 1]
        while len(t) < n: t.insert(1, 0.6)
        return t

    def performer(self, key, mark, listen=False):
        v = self.beats.get(key, {})
        if listen: return hq.host(mark)
        return hq.host(mark, wav=v.get("voice"), at=v.get("at", 0.25))

    def scene(self, key):
        spec = self.plan["shots"].get(key)
        if spec is None: raise SystemExit("plan.json has no shot %s" % key)
        zone = spec.get("zone", "desk"); D = self.timing.get(key, 4.0)
        hq.build()
        pops, host, listen = [], None, bool(spec.get("listen"))
        want_host = spec.get("host", HOST_DEFAULT[zone])
        if zone == "desk" and spec.get("screen"):
            root = stage.empty("wallcard", (2.66, 0.066, 2.20))
            s = phone.sheet("face", 1.5, 0.94, 0.002, stage.printed(self.png(spec["screen"]), lift=1.1, rough=0.4), root, (0, 0, 0)); s.rotation_euler = (R90, 0, 0)
        if zone == "board":
            items = spec.get("items", [])[:4]
            if not items: raise SystemExit("shot %s: a board shot needs \"items\"" % key)
            for name, (x, z, w, h, tilt) in zip(items, SLOTS[len(items)]):
                p = self.png(name); cw, ch = fitted(p, w, h)
                pops.append(card(p, cw, ch, (x, studio.FACE, z), math.radians(tilt)))
        if spec.get("print") and zone in PRINT_AT:
            (loc, rot, w) = PRINT_AT[zone]; p = self.png(spec["print"]); cw, ch = fitted(p, w, w)
            o = card(p, cw, ch, loc, 0.0); o.rotation_euler = (0, 0, math.radians(rot)); pops.append(o)
        if want_host:
            mark = {"board": "story", "wide": "anchor"}.get(zone, ZONES[zone])
            host = self.performer(key, mark, listen)
        cam = hq.camera(ZONES[zone])
        if spec.get("lens"): cam.data.lens = float(spec["lens"])
        beat_times = sorted(self.beats.get(key, {}).get("beats", {}).values())
        when = self.times(key, len(pops), spec, first=0.15 if zone == "board" else (beat_times[0] if beat_times else 0.5))
        homes = [tuple(o.location) for o in pops]
        explain = float(spec.get("explain", 0.55)); wave = D - 1.4 if spec.get("wave") else None

        def apply(t):
            for o, t0, home in zip(pops, when, homes):
                stage.pop(o, t, t0, dur=0.4, drop=0.05 if zone == "board" else 0.0, home=home)
            if host:
                if listen: host.perform(t + 3.0, explain=0.0)
                elif wave is not None: host.perform(t, explain=explain * (1 - ease((t - wave) / 0.4)))
                else: host.perform(t, explain=explain * (0.5 + 0.5 * math.sin(t * 1.7) ** 2))
        return apply


def shots(proj):
    """Returns SHOTS (picture key -> build function), the shared STATE and reset, for a project's shots.py."""
    P = Plan(proj)

    def wrap(key):
        def build():
            apply = P.scene(key)
            P.state["apply"] = apply
            t = os.environ.get("STILL_T")
            apply(float(t) if t else P.timing.get(key, 4.0) * 0.92)
        return build
    return {k: wrap(k) for k in sorted(P.plan.get("shots", {}))}, P.state, phone._MATS.clear, P


def motion(P):
    """CAMERA and ACTION for a project's motion.py."""
    cam = {k: dict(s.get("move") or {"push": 0.07}) for k, s in P.plan.get("shots", {}).items()}

    def act(t, u):
        P.state["apply"](t)
        return round(t, 3)
    return cam, {k: act for k in cam}
