# palette-card.png and wallpaper-contact-sheet.jpg
import re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = "theme/"
c = dict(re.findall(r'^(\w+) = "(#[0-9a-f]{6})"', open(T + "colors.toml").read(), re.M))
def F(path, size, w=None):
    f = ImageFont.truetype(path, size)
    if w:
        try: f.set_variation_by_axes([w] if "Corm" in path else [14, w])
        except Exception: pass
    return f
SER = "/tmp/fonts/Cormorant.ttf"; SAN = "/tmp/fonts/Inter.ttf"
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
W, H = 3200, 1800
bg = Image.open(T + "backgrounds/2-compartment.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
bg = bg.filter(ImageFilter.GaussianBlur(40))
card = Image.blend(bg, Image.new("RGB", (W, H), rgb(c["background"])), 0.78)
d = ImageDraw.Draw(card)
d.text((160, 120), "Night Train", font=F(SER, 190, 500), fill=rgb(c["bright_foreground"]))
d.text((168, 345), "one overnight journey, from a mountain platform at dusk to the sea at sunrise", font=F(SER, 56, 400), fill=rgb(c["dark_foreground"]))
d.line([(160, 460), (W - 160, 460)], fill=rgb(c["accent"]), width=3)
rows = [
  [("Night Run", "background"), ("Tunnel", "dark_background"), ("Carriage Blue", "lighter_background"), ("Window Glass", "selection"), ("Valley Mist", "muted"), ("Linen", "foreground"), ("Morning", "bright_foreground")],
  [("Lamp Brass", "accent"), ("Velvet", "red"), ("Firebox", "orange"), ("Window Gold", "yellow"), ("Pine", "green"), ("Lake", "cyan"), ("Blue Hour", "blue")],
  [("Dining Rose", "magenta"), ("Mahogany", "brown"), ("Velvet, lit", "bright_red"), ("Window Gold, lit", "bright_yellow"), ("Lake, lit", "bright_cyan"), ("Blue Hour, lit", "bright_blue"), ("Dining Rose, lit", "bright_magenta")],
]
sw, sh, gx, y = 380, 250, 40, 540
fn, fh = F(SAN, 34, 600), F(SAN, 25, 400)
for row in rows:
    x = 160
    for name, key in row:
        d.rounded_rectangle([x, y, x + sw, y + sh], radius=18, fill=rgb(c[key]), outline=rgb(c["lighter_background"]) if key in ("background", "dark_background") else None, width=2)
        d.text((x, y + sh + 18), name, font=fn, fill=rgb(c["foreground"]))
        d.text((x, y + sh + 62), c[key] + "  ·  " + key, font=fh, fill=rgb(c["muted"]))
        x += sw + gx
    y += sh + 140
d.text((160, H - 80), "border: one solid colour, Lamp Brass #f3c97a", font=F(SAN, 30, 500), fill=rgb(c["accent"]))
d.text((W - 160, H - 80), "itscallssh / omarchy-night-train-theme", font=F(SAN, 30, 400), fill=rgb(c["muted"]), anchor="ra")
card.save(T + "palette-card.png", optimize=True)

names = ["1-platform", "2-compartment", "3-viaduct", "4-dining-car", "5-snow-halt", "6-berth", "7-lake", "8-arrival"]
titles = ["I  The Platform", "II  The Compartment", "III  The Viaduct", "IV  The Dining Car", "V  The Snow Halt", "VI  The Berth", "VII  The Lake", "VIII  Arrival"]
tw, th, pad = 1280, 720, 48
sheet = Image.new("RGB", (pad + 2 * (tw + pad), 260 + 4 * (th + 110)), rgb(c["darker_background"]))
d = ImageDraw.Draw(sheet)
d.text((pad, 70), "Night Train", font=F(SER, 120, 500), fill=rgb(c["bright_foreground"]))
d.text((sheet.width - pad, 120), "eight plates · 5120 x 2880", font=F(SAN, 34, 400), fill=rgb(c["muted"]), anchor="ra")
for i, n in enumerate(names):
    try: im = Image.open(T + f"backgrounds/{n}.jpg").convert("RGB").resize((tw, th), Image.LANCZOS)
    except FileNotFoundError: continue
    x = pad + (i % 2) * (tw + pad); y = 240 + (i // 2) * (th + 110)
    sheet.paste(im, (x, y))
    d.text((x, y + th + 22), titles[i], font=F(SER, 50, 600), fill=rgb(c["foreground"]))
sheet.save(T + "wallpaper-contact-sheet.jpg", quality=90, optimize=True)
print("ok")
