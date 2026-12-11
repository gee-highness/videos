"""Printed cards and wall screens for the lv01 teaser (needs Pillow). Written to projects/s-26-12-10/media/cards (not committed).
Only facts from research.md; claims are labelled on the card."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "media", "cards"))
ANTON = os.path.abspath(os.path.join(HERE, "..", "..", "..", "essay", "fonts", "Anton-Regular.ttf"))
INK, RED, BLUE, AMBER, WHITE = (22, 21, 26), (193, 18, 31), (24, 76, 150), (255, 190, 60), (244, 241, 232)


def paper(w, h, color):
    im = Image.new("RGB", (w, h), color)
    n = Image.effect_noise((w, h), 14).convert("L")
    return Image.blend(im, Image.merge("RGB", (n, n, n)), 0.06)


def centred(d, text, y, size, fill, w):
    f = ImageFont.truetype(ANTON, size)
    while d.textlength(text, font=f) > w - 70: size -= 4; f = ImageFont.truetype(ANTON, size)
    d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def card(name, w, h, lines, color=WHITE, frame=None):
    im = paper(w, h, color); d = ImageDraw.Draw(im)
    for text, y, size, fill in lines: centred(d, text, y, size, fill, w)
    if frame: d.rectangle((14, 14, w - 14, h - 14), outline=frame, width=10)
    im.save(os.path.join(OUT, name + ".png"))


RAW = os.path.abspath(os.path.join(HERE, "..", "media", "raw"))
SMALL = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 30)
PRINT = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 40)


def fill(photo, w, h):
    im = Image.open(os.path.join(RAW, photo)).convert("RGB"); r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    return im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))


def credit(d, text, w, h, size=SMALL):
    tw = d.textlength(text, font=size); d.rectangle((w - tw - 34, h - 62, w - 8, h - 18), fill=(0, 0, 0)); d.text((w - tw - 21, h - 59), text, font=size, fill=(235, 235, 235))


def photo(name, file, cred, w=900, h=640):
    """A glossy print with a white border and its credit, to pin on the board."""
    im = Image.new("RGB", (w + 40, h + 100), (246, 244, 238)); im.paste(fill(file, w, h), (20, 20)); d = ImageDraw.Draw(im)
    f = PRINT
    while d.textlength(cred, font=f) > w and f.size > 26: f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", f.size - 2)
    d.text((24, h + 32), cred, font=f, fill=(40, 40, 40)); im.save(os.path.join(OUT, name + ".png"))


def screen(name, w, h, lines, bg=(8, 22, 54), edge=AMBER, photo=None, cred=None):
    if photo:
        im = Image.blend(fill(photo, w, h), Image.new("RGB", (w, h), bg), 0.58)
    else:
        im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 16), fill=edge); d.rectangle((0, h - 16, w, h), fill=edge)
    for text, y, size, colour in lines: centred(d, text, y, size, colour, w)
    if cred: credit(d, cred, w, h - 16)
    im.save(os.path.join(OUT, name + ".png"))


os.makedirs(OUT, exist_ok=True)
# wall screens, 3:2
S = (1500, 940)
screen("wall_chip", *S, [("NVIDIA B200 · H200", 70, 150, WHITE), ("ABOUT $2.5 BILLION OF SERVERS", 300, 100, AMBER), ("ALLEGED, SDNY", 430, 90, WHITE), ("DID THEY REACH CHINA?", 640, 150, (255, 90, 80))], photo="nvidia-gpu-2.jpg", cred="Photo: Geekerwan, CC BY 3.0")
screen("wall_12h", *S, [("12 HOURS", 90, 330, WHITE), ("CLOSED DOORS · HOUSE COMMITTEES", 520, 90, AMBER), ("1 DECEMBER 2026", 680, 100, WHITE)], photo="capitol-2.jpg", cred="Photo: Martin Falbisoner, CC BY-SA 3.0")
screen("wall_anthropic", *S, [("ANTHROPIC", 70, 180, WHITE), ("NEXT MODEL DELAYED", 330, 120, AMBER), ("AT LEAST 6 WEEKS", 540, 170, (255, 90, 80)), ("NOVEMBER TO JANUARY", 790, 70, WHITE)], photo="servers-2.jpg", cred="Photo: PiDatacenters, CC BY-SA 4.0")
screen("wall_israel", *S, [("ISRAEL: KNESSET VOTE", 70, 140, WHITE), ("THURSDAY 10 DECEMBER", 280, 100, AMBER), ("A MINORITY GOVERNMENT NEEDS", 480, 80, WHITE), ("MORE YES THAN NO", 590, 150, (255, 90, 80)), ("NOT 61", 790, 90, WHITE)], photo="knesset-2.jpg", cred="Photo: Chris Yunker, CC BY-SA 2.0")
screen("wall_troops", *S, [("FUNDING DEADLINE", 70, 140, WHITE), ("MIDNIGHT FRIDAY 11 DEC", 280, 100, AMBER), ("TRUMP, 7 DEC (CLAIM):", 520, 80, WHITE), ("FORCED TO MOVE OUR TROOPS", 640, 100, (255, 90, 80))], photo="capitol-1.jpg", cred="Photo: Diliff, CC BY 2.5")
screen("wall_oil", *S, [("OIL, 9 DECEMBER", 70, 120, WHITE), ("BRENT ABOUT $90", 280, 190, AMBER), ("WTI ABOUT $82", 560, 150, WHITE), ("PER BARREL", 780, 80, WHITE)], photo="oil-pump-1.jpg", cred="Photo: Arne Hückelheim, CC BY-SA 3.0")
# pinned cards
card("indictment", 700, 460, [("US v. LIAW, CHANG, SHAO", 40, 85, INK), ("SDNY · 8 DEC 2026", 150, 90, RED), ("ALLEGED: $2.5BN OF SERVERS", 285, 62, INK)], (236, 232, 220), INK)
card("shao", 700, 460, [("SHUWEI 'SAM' SHAO", 50, 100, INK), ("CHARGED · 8 DEC", 190, 110, RED), ("BELIEVED IN CHINA", 340, 70, INK)], (255, 226, 120))
card("megaspeed", 700, 460, [("MEGASPEED", 40, 140, INK), ("SAYS: NEVER AN EMPLOYEE", 185, 62, BLUE), ("DENIES", 270, 120, RED)], (200, 224, 250), RED)
card("notcharged", 700, 380, [("NVIDIA", 40, 140, INK), ("NOT CHARGED", 190, 130, RED)], (200, 240, 210))
card("recall", 700, 460, [("'I DON'T RECALL'", 40, 110, INK), ("'I DON'T KNOW'", 160, 110, INK), ("250+ TIMES, LAWMAKERS SAY", 320, 62, RED)], (250, 250, 245))
card("law", 700, 400, [("PROPOSED LAW", 40, 110, INK), ("WAIT 60 TO 90 DAYS", 185, 100, RED)], (200, 224, 250))
card("twoweek", 700, 400, [("ANTHROPIC'S OWN WAIT", 50, 90, INK), ("14 DAYS", 170, 190, RED)], (255, 226, 120))
card("eisen", 700, 460, [("EISENKOT", 40, 140, INK), ("vs", 190, 80, RED), ("NETANYAHU", 270, 120, INK)], (236, 232, 220), INK)
card("clock", 700, 460, [("FUNDING ENDS", 40, 110, INK), ("MIDNIGHT", 180, 170, RED), ("FRIDAY 11 DEC", 365, 70, INK)], (255, 226, 120))
card("riyadh", 700, 400, [("RIYADH TOWER HIT", 40, 100, INK), ("13 INJURED", 175, 130, RED)], (236, 232, 220))
card("tanker", 700, 400, [("TANKER FIRE", 40, 120, RED), ("NEAR HORMUZ · 7 DEC", 190, 80, INK)], (250, 250, 245))
# photo prints for the story board (Wikimedia Commons, see image-credits.md)
photo("p_court", "sdny-court-2.jpg", "Federal court, NYC. ajay_suresh, CC BY 4.0")
photo("p_servers", "servers-2.jpg", "Server racks. PiDatacenters, CC BY-SA 4.0")
photo("p_nvidiahq", "nvidia-hq-1.jpg", "Nvidia HQ. Daniel J. Prostak, CC BY-SA 4.0")
photo("p_wafer", "silicon-wafer-1.jpg", "Chip wafer. Naotake Murayama, CC BY 2.0")
photo("p_knesset", "knesset-1.jpg", "The Knesset. Clema12, CC BY-SA 4.0")
photo("p_capitol", "capitol-2.jpg", "US Capitol. Martin Falbisoner, CC BY-SA 3.0")
photo("p_riyadh", "kingdom-centre-1.jpg", "Riyadh skyline. B.alotaby, CC BY-SA 4.0")
photo("p_tanker", "tanker-2.jpg", "Oil tanker. ITookSomePhotos, CC BY-SA 4.0")
photo("p_hormuz", "hormuz-1.jpg", "Strait of Hormuz. NASA, public domain")
photo("p_fed", "eccles-1.jpg", "The Federal Reserve. Public domain")
print("cards in", OUT)
