"""Printed cards for the studio board (needs Pillow). Written to projects/s-26-12-09/media/cards (not committed)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "media", "cards"))
ANTON = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "essay", "fonts", "Anton-Regular.ttf"))
TEX = os.path.expanduser("~/.cache/videos-assets/apps/textures")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "essay", "blender", "lib")))


def paper(w, h, color=(244, 241, 232)):
    im = Image.new("RGB", (w, h), color)
    noise = Image.effect_noise((w, h), 14).convert("L")
    return Image.blend(im, Image.merge("RGB", (noise, noise, noise)), 0.07)


def centred(d, text, y, size, fill, w, fnt=ANTON):
    f = ImageFont.truetype(fnt, size)
    while d.textlength(text, font=f) > w - 70: size -= 4; f = ImageFont.truetype(fnt, size)
    d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def card(name, w, h, lines, color=(244, 241, 232)):
    im = paper(w, h, color); d = ImageDraw.Draw(im)
    for text, y, size, fill in lines: centred(d, text, y, size, fill, w)
    im.save(os.path.join(OUT, name + ".png"))


os.makedirs(OUT, exist_ok=True)
INK, RED = (22, 21, 26), (193, 18, 31)
card("headline", 1200, 520, [("UK SOCIAL MEDIA BAN", 40, 150, INK), ("UNDER 16s", 215, 240, RED)])
card("date", 700, 460, [("STARTS", 30, 90, INK), ("26 MAY", 135, 190, RED), ("2027", 340, 80, INK)], (255, 226, 120))
card("fine", 700, 460, [("FINES UP TO", 30, 90, INK), ("£18M", 115, 190, RED), ("or 10% of revenue", 370, 62, INK)])
card("ages", 700, 380, [("HOW WILL THEY", 40, 100, INK), ("CHECK AGES?", 180, 130, RED)], (176, 220, 255))
for app, label in (("youtube", "YOUTUBE"), ("tiktok", "TIKTOK"), ("snapchat", "SNAPCHAT"), ("instagram", "INSTAGRAM"), ("facebook", "FACEBOOK"), ("x", "X")):
    im = paper(520, 620, (250, 250, 247)); d = ImageDraw.Draw(im)
    ic = Image.open(os.path.join(TEX, f"icon_{app}.png")).convert("RGBA").resize((420, 420), Image.LANCZOS)
    im.paste(ic, (50, 45), ic)
    centred(d, label, 490, 84, INK, 520); im.save(os.path.join(OUT, f"app_{app}.png"))
print("cards in", OUT)


# ------------------------------------------------------------------ cards for the rest of the video
BLUE, GREEN = (24, 76, 150), (22, 140, 70)


def drawn(name, w, h, label, glyph, color=(250, 250, 247)):
    im = paper(w, h, color); d = ImageDraw.Draw(im); glyph(d, w, h)
    centred(d, label, h - 120, 82, INK, w); im.save(os.path.join(OUT, name + ".png"))


def g_photo(d, w, h):
    d.rounded_rectangle((60, 80, w - 60, 360), 28, outline=INK, width=14)
    d.ellipse((110, 135, 220, 245), fill=BLUE); d.pieslice((85, 255, 245, 415), 180, 360, fill=BLUE)
    for y in (150, 210, 270): d.rounded_rectangle((270, y, w - 110, y + 26), 12, fill=INK)


def g_bank(d, w, h):
    d.polygon([(w // 2, 60), (70, 160), (w - 70, 160)], fill=INK)
    for x in (110, 205, 300, 395): d.rectangle((x - 18, 185, x + 18, 315), fill=INK)
    d.rectangle((70, 330, w - 70, 365), fill=INK)


def g_digital(d, w, h):
    d.rounded_rectangle((160, 55, w - 160, 370), 36, outline=INK, width=14)
    d.ellipse((w // 2 - 45, 120, w // 2 + 45, 210), fill=BLUE)
    d.line([(205, 270), (245, 315), (320, 230)], fill=GREEN, width=24)


def g_face(d, w, h):
    for x, y, dx, dy in ((80, 60, 1, 1), (w - 80, 60, -1, 1), (80, 370, 1, -1), (w - 80, 370, -1, -1)):
        d.line([(x + 80 * dx, y), (x, y), (x, y + 80 * dy)], fill=RED, width=18)
    d.ellipse((165, 100, w - 165, 335), outline=INK, width=14)
    d.ellipse((205, 180, 235, 210), fill=INK); d.ellipse((w - 235, 180, w - 205, 210), fill=INK)
    d.arc((205, 200, w - 205, 295), 25, 155, fill=INK, width=12)


def g_school(d, w, h):
    d.polygon([(w // 2, 90), (50, 190), (w // 2, 290), (w - 50, 190)], fill=INK)
    d.polygon([(150, 245), (w // 2, 330), (w - 150, 245), (w - 150, 330), (w // 2, 385), (150, 330)], fill=BLUE)
    d.line([(w - 90, 200), (w - 90, 340)], fill=RED, width=14); d.ellipse((w - 108, 325, w - 72, 372), fill=RED)


drawn("id_photo", 500, 540, "PHOTO ID", g_photo)
drawn("id_bank", 500, 540, "BANK RECORDS", g_bank)
drawn("id_digital", 500, 540, "DIGITAL ID", g_digital)
drawn("id_face", 500, 540, "FACE SCAN", g_face)
drawn("school", 500, 500, "SCHOOL TOOLS", g_school)
card("check", 1200, 460, [("PLATFORMS MUST", 40, 120, INK), ("CHECK AGES", 190, 200, RED)])
card("ofcom", 1200, 460, [("OFCOM", 30, 210, BLUE), ("FULL LIST TO COME", 285, 110, INK)])
card("hundreds", 900, 360, [("COULD BE", 20, 90, INK), ("HUNDREDS", 130, 180, RED)], (255, 226, 120))
card("onus", 900, 760, [("THE ONUS", 50, 170, INK), ("IS ON", 250, 150, INK), ("TECH", 420, 160, RED), ("COMPANIES", 575, 160, RED)])
card("question", 1200, 500, [("WOULD A BAN", 40, 180, INK), ("WORK?", 235, 220, RED)])
card("comment", 900, 280, [("TELL ME BELOW", 70, 120, INK)], (176, 220, 255))
card("agecheck", 900, 360, [("AGE CHECKS", 25, 140, INK), ("HARD TO ENFORCE", 200, 100, RED)], (255, 226, 120))

# a plain play-money style note (not a copy of any real currency)
im = Image.new("RGB", (900, 470), (172, 190, 178)); d = ImageDraw.Draw(im)
for i in range(0, 900, 14): d.arc((i - 200, -150, i + 200, 620), 0, 360, fill=(150, 172, 160), width=2)
d.rectangle((26, 26, 874, 444), outline=(36, 74, 62), width=10)
d.ellipse((330, 115, 570, 355), fill=(196, 208, 196), outline=(36, 74, 62), width=8)
d.text((450, 235), "£", font=ImageFont.truetype(ANTON, 190), fill=(36, 74, 62), anchor="mm")
for x, y in ((110, 95), (790, 95), (110, 375), (790, 375)): d.text((x, y), "50", font=ImageFont.truetype(ANTON, 80), fill=(36, 74, 62), anchor="mm")
im.save(os.path.join(OUT, "note.png"))
print("all cards done")


# ------------------------------------------------------------------ video wall and loft cards (script v4)
def wall(name, lines):
    im = Image.new("RGB", (1500, 844), (10, 24, 52)); d = ImageDraw.Draw(im)
    for i in range(0, 1500, 60): d.line([(i, 0), (i, 844)], fill=(16, 34, 70), width=2)
    for i in range(0, 844, 60): d.line([(0, i), (1500, i)], fill=(16, 34, 70), width=2)
    d.rectangle((0, 0, 1500, 18), fill=(242, 169, 0))
    for text, y, size, fill in lines:                       # keep inside the middle: a phone frame cuts the sides
        f = ImageFont.truetype(ANTON, size)
        while d.textlength(text, font=f) > 900: size -= 4; f = ImageFont.truetype(ANTON, size)
        d.text(((1500 - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)
    im.save(os.path.join(OUT, name + ".png"))


WHITE, GOLD = (242, 242, 238), (255, 180, 30)
wall("wall_ban", [("UK SOCIAL MEDIA BAN", 55, 140, WHITE), ("UNDER 16s", 220, 250, GOLD)])
wall("wall_may", [("STARTS 26 MAY 2027", 30, 96, GOLD), ("UK SOCIAL MEDIA BAN", 150, 110, WHITE), ("UNDER 16s", 275, 205, GOLD)])
card("notlaw", 900, 460, [("NOT LAW YET", 40, 150, RED), ("PARLIAMENT", 225, 100, INK), ("STILL HAS TO VOTE", 335, 90, INK)])
print("wall cards done")
