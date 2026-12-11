"""Cards, wall screens and photo prints for any project, from its plan.json (no per-project Python).
   py essay/blender/lib/plan_cards.py <project folder>        -> <project>/media/cards/<name>.png
plan.json "cards": {
  "indictment": {"kind": "card", "paper": "cream", "frame": "ink", "lines": ["US v. LIAW", {"text": "SDNY 8 DEC", "color": "red", "size": 1.2}]},
  "wall_chip":  {"kind": "screen", "photo": "nvidia-gpu-1.jpg", "lines": ["NVIDIA B200", {"text": "$2.5 BILLION", "color": "amber"}]},
  "p_court":    {"kind": "photo", "photo": "court-1.jpg", "credit": "Federal court, NYC. ajay_suresh, CC BY 4.0"}}
Photos live in <project>/media/raw. A photo with no "credit" takes it from media/raw/credits.json (written by essay/tools/commons.cjs).
Line size is relative (1 = normal); lines are spread down the card and shrink to fit the width."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ANTON = os.path.join(ROOT, "essay", "fonts", "Anton-Regular.ttf")
SANS = "C:/Windows/Fonts/arialbd.ttf" if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ANTON
COLOURS = {"ink": (22, 21, 26), "red": (193, 18, 31), "blue": (24, 76, 150), "amber": (255, 190, 60), "white": (244, 241, 232),
           "green": (20, 120, 60), "coral": (255, 90, 80), "grey": (90, 90, 96), "black": (0, 0, 0)}
PAPERS = {"white": (250, 250, 245), "cream": (236, 232, 220), "yellow": (255, 226, 120), "blue": (200, 224, 250),
          "green": (200, 240, 210), "pink": (250, 210, 215), "grey": (215, 215, 212)}
SCREEN_BG = {"navy": (8, 22, 54), "black": (10, 10, 12), "plum": (40, 14, 34), "red": (70, 8, 12), "green": (6, 40, 24)}
SIZES = {"card": (700, 460), "screen": (1500, 940), "photo": (900, 640)}


def colour(v, table, default):
    if isinstance(v, (list, tuple)) and len(v) == 3: return tuple(int(x) for x in v)
    if isinstance(v, str) and v.startswith("#") and len(v) == 7: return tuple(int(v[i:i + 2], 16) for i in (1, 3, 5))
    return table.get(v, default) if v else default


def lines_of(spec, default_colour):
    out = []
    for l in spec.get("lines", []):
        if isinstance(l, str): l = {"text": l}
        out.append({"upper": l.get("upper", True), "text": str(l.get("text", "")), "size": float(l.get("size", 1.0)), "colour": colour(l.get("color") or l.get("colour"), COLOURS, default_colour)})
    return out


def fit(text, size, w):
    f = ImageFont.truetype(ANTON, max(12, int(size)))
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while d.textlength(text, font=f) > w and f.size > 14: f = ImageFont.truetype(ANTON, f.size - 3)
    return f


def lay_out(im, lines, top, bottom, margin):
    """Spread the lines down the space between top and bottom, each as big as its relative size allows."""
    if not lines: return
    d = ImageDraw.Draw(im); w = im.width
    base = (bottom - top) / (sum(l["size"] for l in lines) * 1.25 + 0.15)
    fonts = [fit(l["text"].upper() if l.get("upper", True) else l["text"], base * l["size"], w - 2 * margin) for l in lines]
    heights = [f.getbbox("ÅPg")[3] for f in fonts]
    gap = max(0, (bottom - top - sum(heights)) / (len(lines) + 1))
    y = top + gap
    for l, f, h in zip(lines, fonts, heights):
        t = l["text"].upper() if l.get("upper", True) else l["text"]
        d.text(((w - d.textlength(t, font=f)) / 2, y), t, font=f, fill=l["colour"])
        y += h + gap


def fill(path, w, h):
    im = Image.open(path).convert("RGB"); r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def paper(w, h, c):
    im = Image.new("RGB", (w, h), c)
    n = Image.effect_noise((w, h), 14).convert("L")
    return Image.blend(im, Image.merge("RGB", (n, n, n)), 0.06)


def credit_strip(im, text, bottom):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(SANS, 30)
    while d.textlength(text, font=f) > im.width - 60 and f.size > 18: f = ImageFont.truetype(SANS, f.size - 2)
    tw = d.textlength(text, font=f)
    d.rectangle((im.width - tw - 34, bottom - 46, im.width - 8, bottom - 2), fill=(0, 0, 0))
    d.text((im.width - tw - 21, bottom - 44), text, font=f, fill=(235, 235, 235))


def make(name, spec, raw, credits, out):
    kind = spec.get("kind", "card")
    w, h = spec.get("size") or SIZES.get(kind, SIZES["card"])
    photo = spec.get("photo"); ppath = os.path.join(raw, photo) if photo else None
    if ppath and not os.path.exists(ppath): raise SystemExit("card %s: photo %s is not in media/raw" % (name, photo))
    cred = spec.get("credit") or (credits.get(photo) if photo else None)
    if kind == "photo":
        if not ppath: raise SystemExit("card %s: a photo card needs \"photo\"" % name)
        if not cred: raise SystemExit("card %s: no credit for %s (add \"credit\" or fetch it with commons.cjs)" % (name, photo))
        im = Image.new("RGB", (w + 40, h + 100), (246, 244, 238)); im.paste(fill(ppath, w, h), (20, 20))
        d = ImageDraw.Draw(im); f = ImageFont.truetype(SANS, 40)
        while d.textlength(cred, font=f) > w and f.size > 22: f = ImageFont.truetype(SANS, f.size - 2)
        d.text((24, h + 32), cred, font=f, fill=(40, 40, 40))
    elif kind == "screen":
        bg = colour(spec.get("bg"), SCREEN_BG, SCREEN_BG["navy"]); edge = colour(spec.get("edge"), COLOURS, COLOURS["amber"])
        im = Image.blend(fill(ppath, w, h), Image.new("RGB", (w, h), bg), float(spec.get("dim", 0.58))) if ppath else Image.new("RGB", (w, h), bg)
        d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 16), fill=edge); d.rectangle((0, h - 16, w, h), fill=edge)
        lay_out(im, lines_of(spec, COLOURS["white"]), 40, h - (90 if cred else 40), 60)
        if ppath and not cred: raise SystemExit("card %s: no credit for %s" % (name, photo))
        if cred: credit_strip(im, cred, h - 16)
    else:
        im = paper(w, h, colour(spec.get("paper"), PAPERS, PAPERS["white"]))
        if spec.get("frame"): ImageDraw.Draw(im).rectangle((14, 14, w - 14, h - 14), outline=colour(spec["frame"], COLOURS, COLOURS["ink"]), width=10)
        lay_out(im, lines_of(spec, COLOURS["ink"]), 30, h - 30, 50)
    im.save(os.path.join(out, name + ".png"))
    return name


def run(proj, only=None):
    plan = json.load(open(os.path.join(proj, "plan.json"), encoding="utf-8"))
    raw = os.path.join(proj, "media", "raw"); out = os.path.join(proj, "media", "cards"); os.makedirs(out, exist_ok=True)
    cj = os.path.join(raw, "credits.json"); credits = json.load(open(cj, encoding="utf-8")) if os.path.exists(cj) else {}
    done = [make(n, s, raw, credits, out) for n, s in plan.get("cards", {}).items() if not only or n in only]
    print("cards done: %d in %s" % (len(done), out))


if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    run(os.path.abspath(sys.argv[1]), sys.argv[2:])
