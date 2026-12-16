"""Draw the page background for the CO2 Emissions report: a mist canvas, a deep evergreen sidebar on the left
with soft contour lines and an ember rule along its edge."""
import math

from PIL import Image, ImageDraw, ImageFilter

W, H, SIDE = 1600, 1000, 340
MIST, MIST_LIGHT = (226, 233, 231), (236, 241, 239)
TOP, BOTTOM = (15, 61, 62), (9, 40, 41)
EMBER = (200, 85, 61)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def draw_background(path, accents):
    s = 2  # draw at double size, then scale down for smooth edges
    img = Image.new("RGB", (W * s, H * s), MIST)
    glow = Image.new("L", (W * s, H * s), 0)
    ImageDraw.Draw(glow).ellipse((W * s * 0.5, -H * s * 0.5, W * s * 1.4, H * s * 0.7), fill=170)
    glow = glow.filter(ImageFilter.GaussianBlur(170 * s))
    img = Image.composite(Image.new("RGB", img.size, MIST_LIGHT), img, glow)
    d = ImageDraw.Draw(img)
    # sidebar: top to bottom gradient
    for y in range(H * s):
        t = y / (H * s)
        d.line([(0, y), (SIDE * s, y)], fill=tuple(int(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3)))
    # soft contour lines, like an atmosphere map, in the lower half of the sidebar
    tex = Image.new("RGBA", img.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tex)
    for k in range(9):
        pts = [(x * s, (760 + k * 26 + 18 * math.sin(x / 55 + k * 0.7)) * s) for x in range(0, SIDE + 1, 4)]
        td.line(pts, fill=(255, 255, 255, 16), width=s)
    img.paste(tex, (0, 0), tex)
    d = ImageDraw.Draw(img)
    d.rectangle(((SIDE - 4) * s, 0, SIDE * s, H * s), fill=EMBER)
    img.resize((W, H), Image.LANCZOS).save(path)
