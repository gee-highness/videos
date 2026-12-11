"""Real app art for phone screens and boards: icons and screenshots from each app's own App Store listing, composed into
textures. Everything is cached in ~/.cache/videos-assets/apps (brand art is never committed).
   python app_screens.py            (needs Pillow) fetches what is missing and writes apps/textures/*.png
Use only for editorial coverage of the apps themselves."""
import json, os, re, sys, time, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter

UA = {"User-Agent": "videos-project/1.0"}
BASE = os.path.expanduser("~/.cache/videos-assets/apps")
OUT = os.path.join(BASE, "textures")
APPS = {  # key: (bundle id, home-screen label)
    "youtube": ("com.google.ios.youtube", "YouTube"), "tiktok": ("com.zhiliaoapp.musically", "TikTok"),
    "snapchat": ("com.toyopagroup.picaboo", "Snapchat"), "instagram": ("com.burbn.instagram", "Instagram"),
    "facebook": ("com.facebook.Facebook", "Facebook"), "x": ("com.atebits.Tweetie2", "X"), "reddit": ("com.reddit.Reddit", "Reddit"),
    "twitch": ("tv.twitch", "Twitch"), "whatsapp": ("net.whatsapp.WhatsApp", "WhatsApp"), "spotify": ("com.spotify.client", "Spotify"),
    "youtubekids": ("com.google.ios.youtubekids", "YT Kids")}
SCREENS = {"snapchat": 1, "whatsapp": 0, "spotify": 3, "twitch": 1}  # face-free listing shots used as in-app screens
W, H = 1179, 2556


def get(url):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception:
            if k == 5: raise
            time.sleep(4)


def font(size, bold=False):
    return ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\seguisb.ttf", size)


def fetch():
    for key, (bundle, _) in APPS.items():
        d = os.path.join(BASE, key); os.makedirs(d, exist_ok=True)
        big = os.path.join(d, "screen_big.jpg")
        want_screen = key in SCREENS and not os.path.exists(big)
        if os.path.exists(os.path.join(d, "icon.jpg")) and not want_screen: continue
        r = json.loads(get(f"https://itunes.apple.com/lookup?bundleId={bundle}&country=gb"))["results"][0]
        icon = os.path.join(d, "icon.jpg")
        if not os.path.exists(icon): open(icon, "wb").write(get(r["artworkUrl512"].replace("512x512bb", "1024x1024bb")))
        if want_screen:
            url = re.sub(r"/\d+x\d+bb\.(jpg|png)$", "/1290x2796bb.jpg", r["screenshotUrls"][SCREENS[key]])
            open(big, "wb").write(get(url))


def rounded(im, radius):
    mask = Image.new("L", (im.width * 4, im.height * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width * 4 - 1, im.height * 4 - 1), radius * 4, fill=255)
    out = im.convert("RGBA"); out.putalpha(mask.resize(im.size, Image.LANCZOS)); return out


def icon(key, size):
    return rounded(Image.open(os.path.join(BASE, key, "icon.jpg")).convert("RGB").resize((size, size), Image.LANCZOS), int(size * 0.225))


def wallpaper():
    stops = [(0.0, (22, 30, 70)), (0.45, (60, 48, 120)), (0.75, (170, 80, 130)), (1.0, (240, 140, 90))]
    col = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / (H - 1)
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b: col.putpixel((0, y), tuple(int(p + (q - p) * (t - a) / (b - a)) for p, q in zip(ca, cb)))
    return col.resize((W, H))


def status_bar(d, clock="9:41", ink=(255, 255, 255)):
    d.text((122, 52), clock, font=font(50, True), fill=ink)
    for i in range(4): d.rounded_rectangle((850 + i * 22, 96 - 14 - i * 8, 864 + i * 22, 96), 4, fill=ink)
    for i, r in enumerate((34, 22, 10)): d.arc((960 - r, 92 - r, 960 + r, 92 + r), 225, 315, fill=ink, width=9)
    d.rounded_rectangle((1012, 62, 1086, 98), 11, outline=ink, width=4); d.rounded_rectangle((1019, 69, 1070, 91), 6, fill=ink); d.rectangle((1090, 72, 1095, 88), fill=ink)


def padlock(d, cx, cy, s):
    d.arc((cx - s * .32, cy - s * .55, cx + s * .32, cy + s * .15), 180, 360, fill=(255, 255, 255), width=int(s * .13))
    d.rectangle((cx - s * .32, cy - s * .2, cx - s * .19, cy), fill=(255, 255, 255)); d.rectangle((cx + s * .19, cy - s * .2, cx + s * .32, cy), fill=(255, 255, 255))
    d.rounded_rectangle((cx - s * .45, cy - s * .08, cx + s * .45, cy + s * .55), int(s * .12), fill=(255, 255, 255))


def home(banned=()):
    """A phone home screen with the real icons. Apps in `banned` are greyed out with a padlock."""
    im = wallpaper().convert("RGBA"); d = ImageDraw.Draw(im)
    status_bar(d)
    keys = ["youtube", "tiktok", "snapchat", "instagram", "facebook", "x", "reddit", "twitch", "youtubekids"]
    size, gap_x, x0, y0 = 190, 270, 92, 250
    def place(key, x, y, label=True):
        ic = icon(key, size)
        if key in banned:
            grey = ic.convert("LA").convert("RGBA"); grey.putalpha(ic.getchannel("A"))
            dark = Image.new("RGBA", ic.size, (0, 0, 0, 120)); grey.paste(Image.alpha_composite(grey, dark), (0, 0), ic.getchannel("A")); ic = grey
        shadow = Image.new("RGBA", (size + 60, size + 60), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle((30, 40, size + 30, size + 40), 44, fill=(0, 0, 0, 90))
        im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)), (x - 30, y - 30)); im.alpha_composite(ic, (x, y))
        if key in banned: padlock(d, x + size // 2, y + size // 2, 110)
        if label:
            name = APPS[key][1]; f = font(36); d.text((x + size / 2 - d.textlength(name, font=f) / 2, y + size + 14), name, font=f, fill=(255, 255, 255))
    for i, k in enumerate(keys): place(k, x0 + (i % 4) * gap_x, y0 + (i // 4) * 310)
    dock = Image.new("RGBA", (W - 70, 270), (255, 255, 255, 55))
    im.alpha_composite(rounded(dock, 80) if False else Image.composite(dock, Image.new("RGBA", dock.size, (0, 0, 0, 0)), rounded(dock.convert("RGB"), 80).getchannel("A")), (35, H - 340))
    for i, k in enumerate(("whatsapp", "spotify")): place(k, 345 + i * 300, H - 300, label=False)
    d.rounded_rectangle((W / 2 - 200, H - 34, W / 2 + 200, H - 20), 7, fill=(255, 255, 255))
    return im.convert("RGB")


def splash(key, bg):
    im = Image.new("RGB", (W, H), bg).convert("RGBA"); d = ImageDraw.Draw(im)
    status_bar(d, ink=(255, 255, 255) if sum(bg) < 500 else (20, 20, 20))
    im.alpha_composite(icon(key, 520), ((W - 520) // 2, H // 2 - 380))
    return im.convert("RGB")


def inner_screen(key):
    """The app's own screen cut out of its listing picture (inside the drawn phone frame), as a full phone screen."""
    box = {"snapchat": (0.115, 0.185, 0.885, 0.985), "whatsapp": (0.17, 0.31, 0.83, 0.955), "spotify": (0.145, 0.235, 0.855, 0.99), "twitch": (0.215, 0.195, 0.79, 0.93)}[key]
    im = Image.open(os.path.join(BASE, key, "screen_big.jpg")).convert("RGB")
    return im.crop((int(box[0] * im.width), int(box[1] * im.height), int(box[2] * im.width), int(box[3] * im.height))).resize((W, H), Image.LANCZOS)


def build():
    fetch(); os.makedirs(OUT, exist_ok=True)
    home().save(os.path.join(OUT, "home.png"))
    banned = ("youtube", "tiktok", "snapchat", "instagram", "facebook", "x", "reddit", "twitch")
    home(banned).save(os.path.join(OUT, "home_banned.png"))
    for key in APPS: icon(key, 1024).save(os.path.join(OUT, f"icon_{key}.png"))
    for key, bg in (("youtube", (255, 255, 255)), ("tiktok", (0, 0, 0)), ("snapchat", (255, 252, 0))): splash(key, bg).save(os.path.join(OUT, f"splash_{key}.png"))
    for key in SCREENS: inner_screen(key).save(os.path.join(OUT, f"screen_{key}.png"))
    print("textures in", OUT)


if __name__ == "__main__":
    build()
