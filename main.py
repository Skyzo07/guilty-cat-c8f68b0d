#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat -- pure-stdlib edition.

One flat-cartoon frame: a huge orange cat, ears flattened and pupils slid
as far from the evidence as they can go, one coffee-stained paw still
resting on the tipped mug it has never seen before in its life. A coffee
puddle and a trail of paw prints do the accusing.

No third-party imports at all: the scene is rasterised by hand (scanline
ellipses / polygons, thick lines, rounded rectangles, a tiny built-in
bitmap font) at 2x, box-downscaled for clean edges, and written as a PNG
with zlib + struct. Runs on a bare python3 with no network and a
read-only working directory; only the output directory must be writable.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersample factor, downscaled at the end
CW, CH = W * SS, H * SS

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
WALL_DOT = (243, 216, 170)
TABLE = (176, 118, 66)
TABLE_D = (146, 94, 48)
SHADOW = (150, 102, 58)
WHITE = (255, 255, 255)
BLUSH = (248, 176, 148)
SWEAT = (110, 190, 235)
DARK = (30, 22, 18)

px = bytearray(bytes(WALL) * (CW * CH))


def span(y, x0, x1, color):
    """Fill one horizontal run at design row y, covering all SS sub-rows."""
    a = max(0, int(round(x0 * SS)))
    b = min(CW, int(round(x1 * SS)))
    if b <= a:
        return
    run = bytes(color) * (b - a)
    for dy in range(SS):
        yy = int(round(y * SS)) + dy
        if 0 <= yy < CH:
            i = (yy * CW + a) * 3
            px[i:i + len(run)] = run


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0), int(y1)):
        span(y, x0, x1, color)


def ellipse(cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    y0, y1 = int(math.floor(cy - ry)), int(math.ceil(cy + ry))
    for y in range(y0, y1 + 1):
        t = (y + 0.5 - cy) / ry
        if -1.0 < t < 1.0:
            dx = rx * math.sqrt(1.0 - t * t)
            span(y, cx - dx, cx + dx, color)


def ellipse_box(box, color, outline=None, width=8):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
    if outline is not None:
        ellipse(cx, cy, rx, ry, outline)
        ellipse(cx, cy, rx - width, ry - width, color)
    else:
        ellipse(cx, cy, rx, ry, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    y0, y1 = int(math.floor(min(ys))), int(math.ceil(max(ys)))
    n = len(points)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        hits = []
        for i in range(n):
            ax, ay = points[i]
            bx, by = points[(i + 1) % n]
            if (ay <= yc < by) or (by <= yc < ay):
                hits.append(ax + (yc - ay) * (bx - ax) / (by - ay))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            span(y, hits[i], hits[i + 1], color)


def thick_line(points, color, width):
    r = width / 2.0
    for i in range(len(points) - 1):
        ax, ay = points[i]
        bx, by = points[i + 1]
        steps = max(1, int(math.hypot(bx - ax, by - ay) / max(1.0, r * 0.45)))
        for s in range(steps + 1):
            t = s / steps
            ellipse(ax + (bx - ax) * t, ay + (by - ay) * t, r, r, color)


def polygon_outlined(points, color, outline=INK, width=8):
    polygon(points, color)
    thick_line(points + [points[0]], outline, width)


def rounded_rect(box, radius, color, outline=None, width=8):
    x0, y0, x1, y1 = box
    if outline is not None:
        rounded_rect(box, radius, outline)
        inset = width
        rounded_rect((x0 + inset, y0 + inset, x1 - inset, y1 - inset),
                     max(2, radius - inset), color)
        return
    for y in range(int(y0), int(y1) + 1):
        yc = y + 0.5
        dy = 0.0
        if yc < y0 + radius:
            dy = (y0 + radius) - yc
        elif yc > y1 - radius:
            dy = yc - (y1 - radius)
        if dy >= radius:
            continue
        dx = radius - math.sqrt(max(0.0, radius * radius - dy * dy))
        span(y, x0 + dx, x1 - dx, color)


def arc_points(cx, cy, rx, ry, start_deg, end_deg, steps=24):
    pts = []
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def paw_print(cx, cy, scale=1.0, angle=0.0, color=COFFEE):
    ca, sa = math.cos(angle), math.sin(angle)

    def rot(x, y):
        return (cx + (x * ca - y * sa) * scale,
                cy + (x * sa + y * ca) * scale)

    polygon([rot(x, y) for x, y in
             [(-16, 6), (-10, -8), (0, -13), (10, -8), (16, 6),
              (8, 16), (-8, 16)]], color)
    for tx, ty in ((-22, -14), (-8, -22), (7, -22), (21, -13)):
        x, y = rot(tx, ty)
        ellipse(x, y, 7 * scale, 9 * scale, color)


# Tiny hand-drawn 5x7 bitmap font: only the glyphs the caption needs.
FONT = {
    " ": ["....."] * 7,
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "a": [".....", ".....", ".####", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..###", ".#...", ".#...", "###..", ".#...", ".#...", ".#..."],
    "g": [".....", ".####", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#...#", "#...#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": ["..#..", "..#..", ".###.", "..#..", "..#..", "..#..", "...##"],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "y": [".....", "#...#", "#...#", ".#.#.", "..#..", "..#..", ".#..."],
}


def draw_text(text, cx, y, color=INK, sx=5, sy=7):
    """Draw text centred on cx with its top at y; blocks overlap 1px for bold."""
    advance = 6 * sx
    x = cx - (len(text) * advance - sx) / 2.0
    for ch in text:
        glyph = FONT[ch]
        for row, line in enumerate(glyph):
            for col, cell in enumerate(line):
                if cell == "#":
                    rect(x + col * sx, y + row * sy,
                         x + col * sx + sx + 1, y + row * sy + sy + 1, color)
        x += advance


def draw_scene():
    # ---- room: wall dots, table ----
    for x in range(60, 1024, 128):
        for y in range(60, 660, 128):
            ellipse(x + 7, y + 7, 7, 7, WALL_DOT)
    rect(0, 700, 1024, 1024, TABLE)
    rect(0, 700, 1024, 716, TABLE_D)
    for y in (790, 880, 968):
        thick_line([(0, y), (1024, y)], TABLE_D, 5)
    ellipse_box((120, 852, 700, 952), SHADOW)        # cat shadow
    ellipse_box((660, 806, 990, 892), SHADOW)        # mug shadow

    # ---- coffee spill: puddle, splash drops, paw-print trail ----
    polygon([(838, 742), (946, 756), (992, 812), (962, 884), (856, 916),
             (742, 900), (700, 838), (756, 776)], COFFEE)
    ellipse_box((700, 800, 990, 922), COFFEE)
    ellipse_box((748, 826, 906, 884), COFFEE_L)
    for x, y, r in ((968, 724, 13), (996, 782, 9), (930, 690, 10),
                    (700, 922, 11), (648, 884, 8)):
        ellipse(x, y, r, r, COFFEE)
    paw_print(668, 958, 1.05, -0.5)
    paw_print(560, 982, 1.05, -0.9)
    paw_print(452, 962, 1.0, -1.2)

    # ---- tail curled round the left, ink underlay reads as outline ----
    tail = [(210, 830), (96, 852), (66, 762), (104, 690)]
    thick_line(tail, INK, 76)
    thick_line(tail, ORANGE, 60)
    for p in ([(86, 806), (128, 824)], [(72, 742), (116, 742)],
              [(92, 694), (128, 716)]):
        thick_line(p, ORANGE_D, 17)

    # ---- body ----
    ellipse_box((168, 452, 640, 918), ORANGE, INK, 9)
    ellipse_box((272, 590, 540, 900), CREAM)                     # belly
    ellipse_box((168, 740, 330, 918), ORANGE, INK, 8)            # haunches
    ellipse_box((492, 740, 652, 918), ORANGE, INK, 8)
    for x in (212, 566):
        thick_line([(x, 790), (x + 44, 806)], ORANGE_D, 15)
        thick_line([(x, 838), (x + 44, 852)], ORANGE_D, 15)
    thick_line([(330, 760), (322, 884)], ORANGE, 76)             # front leg
    ellipse_box((268, 856, 386, 928), ORANGE, INK, 8)
    for x in (302, 330, 358):
        thick_line([(x, 884), (x, 916)], INK, 6)

    # ---- the incriminating arm, reaching to the mug ----
    arm = [(548, 640), (656, 650), (742, 648)]
    thick_line(arm, INK, 84)
    thick_line(arm, ORANGE, 68)
    thick_line([(610, 668), (632, 706)], ORANGE_D, 15)

    # ---- tipped mug: handle ring, body on its side, mouth to the spill ----
    ellipse_box((612, 684, 756, 828), INK)                       # handle
    ellipse_box((638, 708, 730, 804), TABLE)
    ellipse_box((648, 700, 722, 792), TEAL)
    ellipse_box((668, 722, 702, 770), TABLE)
    rounded_rect((668, 604, 902, 770), 44, TEAL, INK, 8)         # body
    rect(692, 614, 722, 760, TEAL_D)                             # base band
    ellipse(788, 706, 24, 19, WHITE)                             # paw logo
    for tx, ty in ((758, 682), (778, 672), (800, 672), (818, 684)):
        ellipse(tx, ty, 10, 13, WHITE)
    ellipse_box((848, 604, 934, 770), COFFEE, INK, 8)            # mouth
    ellipse_box((866, 636, 916, 738), COFFEE_L)

    # coffee still pouring from the mouth into the puddle
    polygon([(884, 700), (934, 716), (952, 824), (896, 836), (878, 762)],
            COFFEE)
    ellipse_box((892, 812, 968, 862), COFFEE_L)

    # paw STILL resting on top of the mug, coffee-stained toes
    ellipse_box((692, 574, 824, 672), ORANGE, INK, 8)
    for x in (730, 762, 794):
        thick_line([(x, 622), (x - 4, 658)], INK, 6)
    ellipse_box((706, 630, 746, 666), COFFEE)
    ellipse_box((778, 634, 812, 664), COFFEE_L)

    # ---- head: ears flattened sideways in pure guilt ----
    polygon_outlined([(252, 268), (78, 330), (196, 430)], ORANGE, INK, 8)
    polygon_outlined([(540, 268), (714, 330), (596, 430)], ORANGE, INK, 8)
    polygon([(232, 306), (132, 338), (206, 398)], PINK)
    polygon([(560, 306), (660, 338), (586, 398)], PINK)
    ellipse_box((176, 196, 620, 640), ORANGE, INK, 10)
    for x, tilt in ((330, -14), (398, 0), (466, 14)):            # stripes
        thick_line([(x, 222), (x + tilt, 282)], ORANGE_D, 18)
    thick_line([(196, 452), (262, 466)], ORANGE_D, 16)
    thick_line([(600, 452), (534, 466)], ORANGE_D, 16)
    ellipse_box((286, 462, 512, 612), CREAM)                     # muzzle

    # worried raised brows
    thick_line(arc_points(315, 352, 72, 52, 195, 330), INK, 13)
    thick_line(arc_points(481, 352, 72, 52, 210, 345), INK, 13)

    # enormous eyes, pupils slid hard AWAY from the mug (to the left)
    ellipse_box((246, 330, 390, 512), WHITE, INK, 8)
    ellipse_box((406, 330, 550, 512), WHITE, INK, 8)
    ellipse_box((258, 368, 330, 470), DARK)
    ellipse_box((418, 368, 490, 470), DARK)
    ellipse_box((274, 384, 300, 416), WHITE)
    ellipse_box((434, 384, 460, 416), WHITE)

    # nose + tiny caught-in-the-act mouth
    polygon_outlined([(372, 500), (426, 500), (399, 532)], PINK, INK, 6)
    ellipse_box((380, 548, 420, 590), (120, 52, 44), INK, 6)
    ellipse_box((390, 566, 412, 588), PINK)

    # whiskers; one carries a coffee drop
    for p in ([(292, 516), (168, 492)], [(290, 544), (172, 548)],
              [(292, 570), (186, 604)], [(506, 516), (632, 492)],
              [(508, 544), (628, 548)], [(506, 570), (614, 604)]):
        thick_line(p, INK, 5)
    ellipse_box((600, 528, 628, 566), COFFEE)
    ellipse_box((606, 534, 616, 548), COFFEE_L)
    # sweat drop of pure innocence
    polygon([(646, 372), (676, 428), (616, 428)], SWEAT)
    ellipse_box((616, 404, 676, 462), SWEAT)
    ellipse_box((222, 500, 292, 544), BLUSH)
    ellipse_box((504, 500, 574, 544), BLUSH)

    # ---- speech bubble: the denial ----
    polygon_outlined([(286, 196), (372, 196), (318, 272)], WHITE, INK, 7)
    rounded_rect((70, 28, 954, 210), 52, WHITE, INK, 8)
    rect(292, 188, 366, 206, WHITE)
    draw_text("I have NEVER seen this mug", 512, 56)
    draw_text("before in my life.", 512, 130)


def downscale_raw():
    """Box-downscale the supersampled canvas to 1024x1024 raw RGB rows."""
    raw = bytearray()
    row_bytes = CW * 3
    for y in range(H):
        raw.append(0)                       # PNG filter type 0
        top = (y * SS) * row_bytes
        bot = top + row_bytes
        out = bytearray(W * 3)
        for x in range(W):
            i = top + x * SS * 3
            j = bot + x * SS * 3
            o = x * 3
            out[o] = (px[i] + px[i + 3] + px[j] + px[j + 3] + 2) >> 2
            out[o + 1] = (px[i + 1] + px[i + 4] + px[j + 1] + px[j + 4] + 2) >> 2
            out[o + 2] = (px[i + 2] + px[i + 5] + px[j + 2] + px[j + 5] + 2) >> 2
        raw += out
    return bytes(raw)


def write_png(path):
    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)   # 8-bit truecolour
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", zlib.compress(downscale_raw(), 6)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw_scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    size = write_png(out)
    print("wrote", out, (W, H), size, "bytes")


if __name__ == "__main__":
    main()
