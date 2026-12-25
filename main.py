"""One Image: Grandpa Napping Through His Own Birthday Surprise.

Draws the entry image from scratch with only the Python standard
library (own rasterizer + own PNG encoder), so it runs in a bare
scoring environment with no Pillow.

The image, readable in one glance: grandpa is fast asleep in his big
teal armchair at the exact center, mouth open, Zzz drifting up, a fork
already resting in his hand. Above his head the birthday cake is
hovering -- a cluster of party balloons has lifted it clean off the
table, candles still lit, one drip of frosting about to land on his
forehead. His whole family freezes around him in party hats, arms
stretched up to rescue the cake, mouths open between the shout of
"surprise!" and a desperate shush. The dog, wearing the smallest hat,
just watches. Calm sleeper in the middle, celebration bursting --
and floating -- around him.
"""

import math
import os
import struct
import sys
import zlib

W = H = 1024
OUTPUT = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")

INK = (74, 44, 42)
CREAM = (247, 232, 201)
WALL = (250, 238, 210)
FLOOR = (201, 138, 90)
TEAL = (38, 128, 128)
TEAL_DARK = (27, 99, 103)
TEAL_LIGHT = (86, 168, 160)
MUSTARD = (232, 168, 56)
CORAL = (238, 108, 92)
PINK = (244, 143, 177)
WHITE = (255, 252, 245)
SKIN = (246, 195, 154)
SKIN2 = (198, 132, 92)
SKIN3 = (140, 90, 60)
RED = (228, 72, 72)
GOLD = (245, 190, 60)
BLUE = (72, 120, 210)
PURPLE = (138, 96, 196)
GREEN = (84, 172, 96)
ORANGE = (244, 140, 56)
BROWN = (120, 76, 48)
NAVY = (48, 64, 110)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, int(x0)), min(W, int(x1))
        y0, y1 = max(0, int(y0)), min(H, int(y1))
        row = bytes(color) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y + 1, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def outlined_ellipse(self, cx, cy, rx, ry, color, width=7):
        self.ellipse(cx, cy, rx + width, ry + width, INK)
        self.ellipse(cx, cy, rx, ry, color)

    def outlined_circle(self, cx, cy, r, color, width=7):
        self.outlined_ellipse(cx, cy, r, r, color, width)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def outlined_rounded_rect(self, x0, y0, x1, y1, r, color, width=7):
        self.rounded_rect(x0 - width, y0 - width, x1 + width, y1 + width,
                          r + width, INK)
        self.rounded_rect(x0, y0, x1, y1, r, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(points)
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(nodes[i], y, nodes[i + 1], y + 1, color)

    def outlined_polygon(self, points, color, width=6):
        self.polygon(points, color)
        n = len(points)
        for i in range(n):
            self.line(points[i][0], points[i][1],
                      points[(i + 1) % n][0], points[(i + 1) % n][1],
                      INK, width)

    def line(self, x0, y0, x1, y1, color, width=6):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
        r = width / 2.0
        for s in range(steps + 1):
            t = s / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color)

    def arc(self, cx, cy, r, a0, a1, color, width=6):
        steps = max(4, int(abs(a1 - a0) * r / 3))
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            self.circle(cx + r * math.cos(a), cy + r * math.sin(a),
                        width / 2.0, color)

    def zzz(self, x, y, size, color):
        self.line(x, y, x + size, y, color, 15)
        self.line(x + size, y, x, y + size, color, 15)
        self.line(x, y + size, x + size, y + size, color, 15)


def party_hat(c, cx, cy, color, lean=0):
    c.outlined_polygon([(cx - 34, cy), (cx + 34, cy),
                        (cx + lean, cy - 86)], color)
    c.circle(cx + lean, cy - 90, 13, GOLD)
    c.circle(cx + lean // 2, cy - 42, 8, WHITE)


def balloon(c, cx, cy, r, color, string_to):
    c.line(cx, cy + r, string_to[0], string_to[1], INK, 3)
    c.outlined_ellipse(cx, cy, r * 0.86, r, color)
    c.ellipse(cx - r * 0.32, cy - r * 0.38, r * 0.2, r * 0.3, WHITE)
    c.polygon([(cx - 10, cy + r - 2), (cx + 10, cy + r - 2),
               (cx, cy + r + 16)], color)


def person(c, cx, head_y, scale, skin, clothes, hat_color,
           reach_left, reach_right, dress=False, hair=None):
    """A family member frozen mid-surprise, both arms stretched up."""
    r = 54 * scale
    shoulder_y = head_y + r + 26 * scale
    # arms first, behind the body: sleeves then hands
    for (hx, hy), sx in ((reach_left, cx - 44 * scale),
                         (reach_right, cx + 44 * scale)):
        c.line(sx, shoulder_y, hx, hy, clothes, 30 * scale)
        c.outlined_circle(hx, hy, 17 * scale, skin, 5)
    # neck and shoulders, so the head sits on the body
    c.rect(cx - 16 * scale, head_y + r - 14 * scale,
           cx + 16 * scale, shoulder_y + 18 * scale, skin)
    c.outlined_rounded_rect(cx - 62 * scale, shoulder_y - 16 * scale,
                            cx + 62 * scale, shoulder_y + 44 * scale,
                            24 * scale, clothes)
    # body
    if dress:
        c.outlined_polygon(
            [(cx - 56 * scale, shoulder_y), (cx + 56 * scale, shoulder_y),
             (cx + 88 * scale, head_y + 392 * scale),
             (cx - 88 * scale, head_y + 392 * scale)], clothes)
    else:
        c.outlined_rounded_rect(cx - 58 * scale, shoulder_y,
                                cx + 58 * scale, head_y + 250 * scale,
                                26 * scale, clothes)
        c.outlined_rounded_rect(cx - 54 * scale, head_y + 238 * scale,
                                cx - 6 * scale, head_y + 398 * scale,
                                16 * scale, NAVY)
        c.outlined_rounded_rect(cx + 6 * scale, head_y + 238 * scale,
                                cx + 54 * scale, head_y + 398 * scale,
                                16 * scale, NAVY)
    # shoes
    c.ellipse(cx - 42 * scale, head_y + 404 * scale, 30 * scale,
              12 * scale, INK)
    c.ellipse(cx + 42 * scale, head_y + 404 * scale, 30 * scale,
              12 * scale, INK)
    # head
    c.outlined_circle(cx, head_y, r, skin)
    if hair:
        c.arc(cx, head_y - 6 * scale, r - 4, math.pi * 1.02,
              math.pi * 1.98, hair, 30 * scale)
        c.circle(cx - r + 6, head_y - r + 18 * scale, 20 * scale, hair)
    party_hat(c, cx, head_y - r + 14 * scale, hat_color,
              lean=int(10 * scale))
    # wide eyes looking up, mouth frozen open
    for ex in (cx - 20 * scale, cx + 20 * scale):
        c.outlined_circle(ex, head_y - 8 * scale, 11 * scale, WHITE, 4)
        c.circle(ex, head_y - 13 * scale, 5 * scale, INK)
    c.outlined_ellipse(cx, head_y + 28 * scale, 13 * scale, 17 * scale,
                       (122, 44, 44), 4)
    c.ellipse(cx - 34 * scale, head_y + 16 * scale, 11 * scale,
              7 * scale, PINK)
    c.ellipse(cx + 34 * scale, head_y + 16 * scale, 11 * scale,
              7 * scale, PINK)


def draw():
    c = Canvas()
    # room
    c.rect(0, 0, W, 770, WALL)
    c.rect(0, 770, W, H, FLOOR)
    c.rect(0, 756, W, 774, BROWN)
    for x in range(0, W, 128):
        c.line(x, 774, x - 40, H, (178, 118, 74), 4)
    # picture frames on the wall
    c.outlined_rounded_rect(56, 300, 176, 420, 10, (214, 236, 240))
    c.circle(116, 345, 24, GOLD)
    c.polygon([(66, 410), (116, 352), (166, 410)], GREEN)
    c.outlined_rounded_rect(848, 300, 968, 420, 10, (240, 220, 236))
    c.outlined_circle(908, 352, 26, PINK, 5)
    c.line(908, 378, 908, 408, GREEN, 6)
    # rug
    c.outlined_ellipse(512, 902, 448, 102, (222, 120, 100))
    c.ellipse(512, 902, 372, 78, (240, 170, 130))
    c.ellipse(512, 902, 288, 56, (222, 120, 100))

    # family, frozen reaching for the runaway cake
    person(c, 138, 478, 1.0, SKIN2, PURPLE, RED,
           (268, 318), (330, 372), dress=True, hair=(52, 36, 30))
    person(c, 886, 478, 1.0, SKIN, BLUE, GOLD,
           (694, 372), (756, 318), hair=(70, 48, 32))
    person(c, 262, 648, 0.72, SKIN, GREEN, ORANGE,
           (336, 470), (392, 512))
    person(c, 762, 648, 0.72, SKIN3, ORANGE, TEAL,
           (632, 512), (688, 470))

    # the armchair
    c.outlined_rounded_rect(332, 438, 692, 872, 84, TEAL_DARK)
    c.rounded_rect(372, 478, 652, 812, 64, TEAL)
    c.rounded_rect(404, 510, 620, 780, 52, TEAL_LIGHT)
    for bx in (462, 512, 562):
        for by in (560, 640, 720):
            c.circle(bx, by, 7, TEAL_DARK)

    # grandpa's torso, blanket, slippers
    c.outlined_rounded_rect(404, 596, 620, 806, 70, MUSTARD)
    c.line(512, 620, 512, 720, (196, 132, 36), 8)
    for by in (648, 688):
        c.circle(512, by, 8, BROWN)
    c.outlined_rounded_rect(376, 726, 648, 868, 44, CORAL)
    for i, sy in enumerate((762, 800, 838)):
        c.line(392, sy, 632, sy, WHITE if i % 2 else GOLD, 10)
    c.outlined_ellipse(448, 896, 52, 24, BLUE)
    c.outlined_ellipse(576, 896, 52, 24, BLUE)

    # arms resting on the armrests; fork already in his right hand
    c.line(428, 640, 356, 742, MUSTARD, 44)
    c.line(596, 640, 668, 742, MUSTARD, 44)
    c.outlined_ellipse(340, 742, 58, 40, TEAL_DARK)
    c.outlined_ellipse(684, 742, 58, 40, TEAL_DARK)
    c.outlined_circle(352, 736, 26, SKIN, 6)
    c.outlined_circle(672, 736, 26, SKIN, 6)
    c.line(672, 736, 716, 682, (150, 156, 166), 9)
    for fx in (704, 716, 728):
        c.line(fx, 690, fx + 6, 656, (150, 156, 166), 7)

    # grandpa's head: bald, white fringe, blissfully asleep
    c.outlined_circle(420, 528, 24, SKIN, 6)
    c.outlined_circle(604, 528, 24, SKIN, 6)
    c.outlined_circle(512, 522, 94, SKIN)
    c.arc(512, 516, 88, math.pi * 0.98, math.pi * 1.42, WHITE, 34)
    c.arc(512, 516, 88, math.pi * 1.58, math.pi * 2.02, WHITE, 34)
    c.arc(466, 492, 26, math.pi * 1.08, math.pi * 1.92, WHITE, 13)
    c.arc(558, 492, 26, math.pi * 1.08, math.pi * 1.92, WHITE, 13)
    c.arc(466, 522, 24, math.pi * 0.12, math.pi * 0.88, INK, 8)
    c.arc(558, 522, 24, math.pi * 0.12, math.pi * 0.88, INK, 8)
    c.outlined_ellipse(512, 548, 24, 30, (240, 176, 130), 5)
    c.ellipse(448, 560, 20, 12, PINK)
    c.ellipse(576, 560, 20, 12, PINK)
    c.ellipse(478, 592, 40, 18, WHITE)
    c.ellipse(546, 592, 40, 18, WHITE)
    c.outlined_ellipse(512, 622, 20, 26, (122, 44, 44), 5)
    c.ellipse(512, 634, 13, 10, PINK)
    # (Zzz are drawn last, on top of everything, with a white halo)

    # balloons that have stolen the cake
    balloon(c, 196, 150, 92, RED, (388, 344))
    balloon(c, 392, 104, 78, TEAL, (452, 344))
    balloon(c, 632, 104, 78, GOLD, (572, 344))
    balloon(c, 828, 150, 92, PURPLE, (636, 344))
    balloon(c, 512, 76, 62, PINK, (512, 344))

    # the hovering cake, candles still lit
    c.outlined_ellipse(512, 356, 168, 26, (196, 206, 216))
    c.outlined_rounded_rect(378, 292, 646, 352, 18, PINK)
    c.outlined_rounded_rect(408, 240, 616, 300, 18, WHITE)
    for dx in range(396, 640, 34):
        c.ellipse(dx, 300, 15, 20, PINK)
    for dx in range(428, 612, 34):
        c.ellipse(dx, 248, 13, 16, CORAL)
    for i, cx in enumerate((448, 480, 512, 544, 576)):
        c.rect(cx - 6, 196, cx + 6, 242, BLUE if i % 2 else RED)
        c.ellipse(cx, 182, 11, 18, GOLD)
        c.ellipse(cx, 188, 5, 9, ORANGE)
    # one drip of frosting, about to land on his forehead
    c.ellipse(512, 398, 10, 16, PINK)
    c.circle(512, 422, 7, PINK)

    # suspended confetti
    seed = 7
    colors = [RED, GOLD, TEAL, PURPLE, GREEN, ORANGE, PINK, BLUE]
    for i in range(90):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = 30 + seed % 964
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = 36 + seed % 620
        if 400 < x < 624 and 420 < y < 640:
            continue
        if any(abs(x - hx) < 78 and abs(y - hy) < 78
               for hx, hy in ((138, 478), (886, 478),
                              (262, 648), (762, 648))):
            continue
        if i % 3:
            c.rect(x, y, x + 16, y + 7, colors[i % len(colors)])
        else:
            c.circle(x, y, 6, colors[i % len(colors)])

    # gifts bottom-left, dog in the smallest hat bottom-right
    c.outlined_rounded_rect(66, 884, 196, 972, 10, TEAL)
    c.rect(122, 884, 140, 972, GOLD)
    c.outlined_rounded_rect(96, 812, 210, 890, 10, CORAL)
    c.rect(144, 812, 162, 890, WHITE)
    c.outlined_ellipse(884, 930, 66, 52, (214, 164, 110))
    c.outlined_circle(884, 852, 46, (214, 164, 110))
    c.ellipse(846, 838, 16, 34, BROWN)
    c.ellipse(922, 838, 16, 34, BROWN)
    c.ellipse(884, 872, 24, 17, WHITE)
    c.circle(884, 862, 9, INK)
    c.circle(866, 842, 6, INK)
    c.circle(902, 842, 6, INK)
    party_hat(c, 884, 818, RED, lean=8)
    # Zzz drifting up from grandpa, white halo so they read over arms
    for zx, zy, zs in ((642, 458, 32), (692, 404, 44), (754, 336, 58)):
        c.zzz(zx, zy, zs, WHITE)
        # redraw thinner in navy on top of the halo
        c.line(zx, zy, zx + zs, zy, NAVY, 6)
        c.line(zx + zs, zy, zx, zy + zs, NAVY, 6)
        c.line(zx, zy + zs, zx + zs, zy + zs, NAVY, 6)
    return c


def encode_png(canvas):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    png = encode_png(draw())
    if len(png) > 1024 * 1024:
        raise ValueError("entry.png is %d bytes, over the 1 MiB gate"
                         % len(png))
    out_dir = os.path.dirname(OUTPUT)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(OUTPUT, "wb") as handle:
        handle.write(png)
    print("wrote %s (%dx%d, %d bytes)" % (OUTPUT, W, H, len(png)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
