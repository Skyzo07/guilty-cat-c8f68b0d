#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat.

One flat-cartoon frame: a huge orange cat, ears flat and eyes sliding as far
from the evidence as they can go, one paw still resting on the mug it has
never seen before in its life. Coffee river + paw prints do the accusing.
Drawn at 2x and downscaled for clean edges; writes /output/entry.png.
"""
import os
from PIL import Image, ImageDraw, ImageFont

SS = 2
W = H = 1024
OUT = os.environ.get("ENTRY_OUT", "/output/entry.png")

INK = (74, 42, 20)
ORANGE = (245, 155, 60)
ORANGE_D = (214, 116, 34)
CREAM = (255, 240, 214)
PINK = (244, 150, 160)
COFFEE = (96, 52, 24)
COFFEE_L = (140, 84, 40)
TEAL = (38, 150, 160)
TEAL_D = (24, 112, 122)
WALL = (250, 232, 196)
TABLE = (176, 118, 66)
TABLE_D = (146, 94, 48)
WHITE = (255, 255, 255)


def s(v):
    return int(round(v * SS))


def box(b):
    return [s(v) for v in b]


def pts(p):
    return [(s(x), s(y)) for x, y in p]


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, s(size))
    return ImageFont.load_default(size=s(size))


def ellipse(d, b, fill, outline=INK, width=7):
    d.ellipse(box(b), fill=fill, outline=outline, width=s(width) if outline else 1)


def line(d, p, fill, width=8):
    d.line(pts(p), fill=fill, width=s(width), joint="curve")
    for x, y in (p[0], p[-1]):
        r = width / 2
        d.ellipse(box([x - r, y - r, x + r, y + r]), fill=fill)


def paw_print(d, cx, cy, scale=1.0, angle=0):
    """One brown coffee paw print (pad + four toes)."""
    import math
    ca, sa = math.cos(angle), math.sin(angle)
    def rot(x, y):
        return (cx + (x * ca - y * sa) * scale, cy + (x * sa + y * ca) * scale)
    pad = [rot(x, y) for x, y in
           [(-16, 6), (-10, -8), (0, -13), (10, -8), (16, 6), (8, 16), (-8, 16)]]
    d.polygon(pts(pad), fill=COFFEE)
    for tx, ty in ((-22, -14), (-8, -22), (7, -22), (21, -13)):
        x, y = rot(tx, ty)
        r = 7 * scale
        d.ellipse(box([x - r, y - r * 1.25, x + r, y + r * 1.25]), fill=COFFEE)


def draw_mug():
    """Upright mug on its own layer; caller rotates it onto its side."""
    m = Image.new("RGBA", (s(340), s(340)), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    # handle, wide enough to still read once the mug is on its side
    d.arc(box([6, 92, 156, 242]), start=108, end=252, fill=INK, width=s(40))
    d.arc(box([6, 92, 156, 242]), start=108, end=252, fill=TEAL, width=s(26))
    # body
    d.rounded_rectangle(box([72, 40, 272, 310]), radius=s(34),
                        fill=TEAL, outline=INK, width=s(8))
    d.rectangle(box([72, 250, 272, 282]), fill=TEAL_D)
    # coffee surface
    ellipse(d, [72, 18, 272, 84], COFFEE, width=8)
    ellipse(d, [104, 32, 196, 62], COFFEE_L, outline=None)
    # white paw logo
    d.ellipse(box([148, 168, 198, 214]), fill=WHITE)
    for tx, ty in ((136, 150), (160, 138), (186, 138), (208, 152)):
        d.ellipse(box([tx - 13, ty - 16, tx + 13, ty + 16]), fill=WHITE)
    return m


def main():
    img = Image.new("RGB", (s(W), s(H)), WALL)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- room: wall dots, table ----
    for x in range(60, 1024, 128):
        for y in range(60, 660, 128):
            d.ellipse(box([x, y, x + 14, y + 14]), fill=(243, 216, 170))
    d.rectangle(box([0, 700, 1024, 1024]), fill=TABLE)
    d.rectangle(box([0, 700, 1024, 716]), fill=TABLE_D)
    for y in (790, 880, 968):
        d.line(pts([(0, y), (1024, y)]), fill=TABLE_D, width=s(5))
    ellipse(d, [120, 852, 700, 952], (0, 0, 0, 46), outline=None)  # cat shadow
    ellipse(d, [660, 806, 990, 892], (0, 0, 0, 40), outline=None)  # mug shadow

    # ---- coffee spill: river + puddle + splash ----
    spill = [(838, 742), (946, 756), (992, 812), (962, 884), (856, 916),
             (742, 900), (700, 838), (756, 776)]
    d.polygon(pts(spill), fill=COFFEE)
    ellipse(d, [700, 800, 990, 922], COFFEE, outline=None)
    ellipse(d, [748, 826, 906, 884], COFFEE_L, outline=None)
    for x, y, r in ((968, 724, 13), (996, 782, 9), (930, 690, 10),
                    (700, 922, 11), (648, 884, 8)):
        ellipse(d, [x - r, y - r, x + r, y + r], COFFEE, outline=None)
    # paw-print trail of evidence, puddle back toward the cat
    paw_print(d, 676, 946, 0.95, -0.5)
    paw_print(d, 572, 968, 0.95, -0.9)
    paw_print(d, 478, 940, 0.9, -1.2)

    # ---- tail, curled round the left with stripes (ink underlay = outline) ----
    line(d, [(210, 830), (96, 852), (66, 762), (104, 690)], INK, 76)
    line(d, [(210, 830), (96, 852), (66, 762), (104, 690)], ORANGE, 60)
    for p in ([(86, 806), (128, 824)], [(72, 742), (116, 742)],
              [(92, 694), (128, 716)]):
        line(d, p, ORANGE_D, 17)

    # ---- body ----
    ellipse(d, [168, 452, 640, 918], ORANGE, width=9)
    ellipse(d, [272, 590, 540, 900], CREAM, outline=None)          # belly
    ellipse(d, [168, 740, 330, 918], ORANGE, width=8)              # left haunch
    ellipse(d, [492, 740, 652, 918], ORANGE, width=8)              # right haunch
    for x in (212, 566):                                           # haunch stripes
        line(d, [(x, 790), (x + 44, 806)], ORANGE_D, 15)
        line(d, [(x, 838), (x + 44, 852)], ORANGE_D, 15)
    # front leg planted, toes spread
    line(d, [(330, 760), (322, 884)], ORANGE, 76)
    ellipse(d, [268, 856, 386, 928], ORANGE, width=8)
    for x in (302, 330, 358):
        line(d, [(x, 884), (x, 916)], INK, 6)

    # ---- the incriminating arm, reaching to the mug ----
    line(d, [(548, 640), (656, 650), (742, 648)], INK, 84)
    line(d, [(548, 640), (656, 650), (742, 648)], ORANGE, 68)
    line(d, [(610, 668), (632, 706)], ORANGE_D, 15)

    # ---- tipped mug (rotated layer), mouth toward the spill ----
    mug = draw_mug().rotate(-94, resample=Image.BICUBIC, expand=True)
    img.paste(mug, (s(600), s(548)), mug)
    d = ImageDraw.Draw(img, "RGBA")

    # coffee still pouring from the mug mouth into the puddle
    d.polygon(pts([(884, 700), (934, 716), (952, 824), (896, 836), (878, 762)]),
              fill=COFFEE)
    ellipse(d, [892, 812, 968, 862], COFFEE_L, outline=None)
    # paw STILL resting on top of the mug, coffee-stained toes
    ellipse(d, [692, 596, 824, 692], ORANGE, width=8)
    for x in (730, 762, 794):
        line(d, [(x, 644), (x - 4, 680)], INK, 6)
    ellipse(d, [706, 652, 746, 688], COFFEE, outline=None)
    ellipse(d, [778, 656, 812, 686], COFFEE_L, outline=None)

    # ---- head ----
    # ears flattened sideways in pure guilt
    d.polygon(pts([(252, 268), (78, 330), (196, 430)]), fill=ORANGE, outline=INK, width=s(8))
    d.polygon(pts([(540, 268), (714, 330), (596, 430)]), fill=ORANGE, outline=INK, width=s(8))
    d.polygon(pts([(232, 306), (132, 338), (206, 398)]), fill=PINK)
    d.polygon(pts([(560, 306), (660, 338), (586, 398)]), fill=PINK)
    ellipse(d, [176, 196, 620, 640], ORANGE, width=10)
    # forehead + cheek stripes
    for x, tilt in ((330, -14), (398, 0), (466, 14)):
        line(d, [(x, 222), (x + tilt, 282)], ORANGE_D, 18)
    line(d, [(196, 452), (262, 466)], ORANGE_D, 16)
    line(d, [(600, 452), (534, 466)], ORANGE_D, 16)
    # muzzle
    ellipse(d, [286, 462, 512, 612], CREAM, outline=None)

    # worried raised brows
    d.arc(box([238, 282, 392, 392]), start=196, end=318, fill=INK, width=s(13))
    d.arc(box([404, 282, 558, 392]), start=222, end=344, fill=INK, width=s(13))

    # enormous eyes, pupils slid hard AWAY from the mug (to the left)
    ellipse(d, [246, 330, 390, 512], WHITE, width=8)
    ellipse(d, [406, 330, 550, 512], WHITE, width=8)
    ellipse(d, [258, 368, 330, 470], (30, 22, 18), outline=None)
    ellipse(d, [418, 368, 490, 470], (30, 22, 18), outline=None)
    ellipse(d, [274, 384, 300, 416], WHITE, outline=None)
    ellipse(d, [434, 384, 460, 416], WHITE, outline=None)

    # nose + tiny caught-in-the-act mouth
    d.polygon(pts([(372, 500), (426, 500), (399, 532)]), fill=PINK, outline=INK, width=s(6))
    ellipse(d, [380, 548, 420, 590], (120, 52, 44), width=6)
    ellipse(d, [390, 566, 412, 588], PINK, outline=None)

    # whiskers; one carries a coffee drop
    for p in ([(292, 516), (168, 492)], [(290, 544), (172, 548)],
              [(292, 570), (186, 604)], [(506, 516), (632, 492)],
              [(508, 544), (628, 548)], [(506, 570), (614, 604)]):
        line(d, p, INK, 5)
    ellipse(d, [600, 528, 628, 566], COFFEE, outline=None)
    ellipse(d, [606, 534, 616, 548], COFFEE_L, outline=None)
    # sweat drop of pure innocence
    d.polygon(pts([(646, 372), (676, 428), (616, 428)]), fill=(110, 190, 235))
    ellipse(d, [616, 404, 676, 462], (110, 190, 235), outline=None)
    # blush
    ellipse(d, [222, 500, 292, 544], (244, 150, 120, 130), outline=None)
    ellipse(d, [504, 500, 574, 544], (244, 150, 120, 130), outline=None)

    # ---- speech bubble: the denial ----
    d.polygon(pts([(286, 196), (372, 196), (318, 272)]), fill=WHITE, outline=INK, width=s(7))
    d.rounded_rectangle(box([86, 30, 938, 208]), radius=s(52),
                        fill=WHITE, outline=INK, width=s(8))
    d.rectangle(box([286, 188, 372, 210]), fill=WHITE)
    lines = ["I have NEVER seen this mug", "before in my life."]
    size = 57
    f = font(size)
    while max(d.textlength(t, font=f) for t in lines) > s(796) and size > 30:
        size -= 2
        f = font(size)
    y = 58
    for text in lines:
        w = d.textlength(text, font=f)
        d.text(((s(W) - w) / 2, s(y)), text, font=f, fill=INK)
        y += 76

    img = img.resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
