#!/usr/bin/env python3
"""World's worst alarm clock vs. an impossibly sleepy orange cat.

One caption-free cartoon, drawn with the Python standard library only.
The scene is rendered at twice size and box-downsampled, which gives
clean anti-aliased edges without any imaging library.
"""
import math
import os
import struct
import sys
import zlib

SIZE = 1024
SS = 2                      # supersampling factor
W = SIZE * SS
H = SIZE * SS

INK = (38, 28, 52)          # outline colour used everywhere


class Canvas:
    """A flat RGB pixel buffer with fast span-based shape fills."""

    def __init__(self):
        self.px = bytearray(W * H * 3)

    def span(self, y, x0, x1, colour):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        row = (y * W + x0) * 3
        self.px[row:row + (x1 - x0 + 1) * 3] = bytes(colour) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, colour):
        for y in range(int(y0 * SS), int(y1 * SS) + 1):
            self.span(y, int(x0 * SS), int(x1 * SS), colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) >= 1.0:
                continue
            half = rx * math.sqrt(1.0 - t * t)
            self.span(y, int(cx - half), int(cx + half), colour)

    def ellipse_o(self, cx, cy, rx, ry, colour, ow=7):
        self.ellipse(cx, cy, rx + ow, ry + ow, INK)
        self.ellipse(cx, cy, rx, ry, colour)

    def circle(self, cx, cy, r, colour):
        self.ellipse(cx, cy, r, r, colour)

    def circle_o(self, cx, cy, r, colour, ow=7):
        self.ellipse_o(cx, cy, r, r, colour, ow)

    def polygon(self, points, colour):
        pts = [(x * SS, y * SS) for x, y in points]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(y, int(nodes[i]), int(nodes[i + 1]), colour)

    def polygon_o(self, points, colour, ow=7):
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            self.line(x0, y0, x1, y1, ow * 2, INK)
        self.polygon(points, colour)

    def line(self, x0, y0, x1, y1, width, colour):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist * SS / max(2.0, width * SS * 0.12)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                        width / 2.0, colour)

    def line_o(self, x0, y0, x1, y1, width, colour, ow=7):
        self.line(x0, y0, x1, y1, width + ow * 2, INK)
        self.line(x0, y0, x1, y1, width, colour)

    def arc(self, cx, cy, r, a0, a1, width, colour):
        sweep = abs(a1 - a0)
        steps = max(2, int(sweep * r * SS / max(2.0, width * SS * 0.12)))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + r * math.cos(a), cy + r * math.sin(a),
                        width / 2.0, colour)

    def arc_o(self, cx, cy, r, a0, a1, width, colour, ow=6):
        self.arc(cx, cy, r, a0, a1, width + ow * 2, INK)
        self.arc(cx, cy, r, a0, a1, width, colour)

    def ring(self, cx, cy, r, width, colour):
        self.arc(cx, cy, r, 0.0, math.tau, width, colour)


def write_png(canvas, path):
    """Box-downsample the supersampled buffer and encode a PNG."""
    src = canvas.px
    raw = bytearray()
    for y in range(SIZE):
        raw.append(0)                       # filter: none
        top = (2 * y) * W * 3
        bot = (2 * y + 1) * W * 3
        for x in range(SIZE):
            i = top + 6 * x
            j = bot + 6 * x
            raw.append((src[i] + src[i + 3] + src[j] + src[j + 3]) >> 2)
            raw.append((src[i + 1] + src[i + 4] + src[j + 1] + src[j + 4]) >> 2)
            raw.append((src[i + 2] + src[i + 5] + src[j + 2] + src[j + 5]) >> 2)

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def draw_scene(c):
    orange = (246, 141, 38)
    orange_dark = (214, 102, 24)
    cream = (255, 238, 205)
    pink = (248, 150, 178)
    pink_light = (255, 190, 210)
    red = (224, 52, 58)
    gold = (250, 196, 64)
    teal = (38, 158, 160)
    pale = (190, 225, 255)

    # --- room: night wall, floor, rug, moon and stars ---
    for y in range(0, 800, 4):
        t = y / 800.0
        c.rect(0, y, SIZE, y + 4,
               (int(24 + 30 * t), int(32 + 34 * t), int(86 + 44 * t)))
    c.rect(0, 800, SIZE, SIZE, (76, 50, 88))
    c.rect(0, 792, SIZE, 806, (44, 34, 74))
    c.ellipse(512, 912, 472, 96, (104, 64, 116))
    c.ellipse(512, 912, 382, 70, (128, 82, 138))
    c.circle_o(338, 92, 48, (252, 230, 160), 6)      # full moon
    c.circle(320, 78, 10, (238, 210, 138))
    c.circle(354, 106, 7, (238, 210, 138))
    for sx, sy, sr in [(250, 80, 6), (420, 140, 5), (610, 70, 6),
                       (800, 120, 5), (940, 70, 6), (60, 250, 5),
                       (960, 300, 5), (520, 210, 4)]:
        c.circle(sx, sy, sr, (255, 246, 200))

    # --- pillow the cat has claimed as a throne ---
    c.ellipse_o(735, 775, 348, 152, cream, 8)
    c.ellipse(735, 762, 300, 118, (255, 246, 224))

    # --- the cat: body, belly, ears, head ---
    c.ellipse_o(725, 695, 288, 188, orange, 8)
    c.ellipse(735, 740, 178, 118, cream)
    c.polygon_o([(575, 360), (612, 185), (700, 300)], orange, 8)
    c.polygon_o([(760, 295), (855, 190), (878, 375)], orange, 8)
    c.polygon([(606, 330), (626, 238), (672, 302)], pink)
    c.polygon([(788, 298), (842, 240), (852, 338)], pink)
    c.circle_o(720, 462, 182, orange, 8)
    for hx in (660, 720, 780):               # forehead stripes
        c.line(hx, 292, hx, 338, 17, orange_dark)
    c.arc(565, 560, 55, 2.6, 4.2, 16, orange_dark)   # cheek stripes
    c.arc(878, 560, 55, -1.05, 0.55, 16, orange_dark)

    # tail curling around the pillow
    c.arc_o(918, 832, 96, -0.5, 2.5, 44, orange, 7)
    c.line(958, 764, 986, 792, 15, orange_dark)
    c.line(884, 914, 916, 896, 15, orange_dark)
    # one hind paw kicked up in total relaxation
    c.ellipse_o(952, 642, 52, 86, orange, 7)
    c.ellipse(952, 618, 24, 30, pink)
    for tx in (922, 952, 982):
        c.circle(tx, 572, 11, pink)

    # --- the alarm clock, already mid-meltdown ---
    c.ellipse(250, 862, 190, 30, (58, 38, 70))       # shadow
    c.line_o(185, 705, 160, 812, 26, red)            # legs and shoes
    c.line_o(315, 705, 348, 812, 26, red)
    c.ellipse_o(150, 828, 52, 24, INK, 5)
    c.ellipse_o(362, 828, 52, 24, INK, 5)
    c.line_o(122, 618, 92, 332, 30, red)             # arm raised high
    c.ellipse_o(92, 300, 80, 32, gold, 7)            # cymbal overhead
    c.ellipse(92, 292, 50, 18, (255, 222, 130))
    c.circle_o(92, 308, 13, red, 5)
    c.arc(92, 300, 104, 3.9, 5.5, 9, (255, 230, 150))  # cymbal clang arc
    # ghost outlines: the whole clock is vibrating
    c.ring(232, 575, 152, 10, (150, 90, 130))
    c.ring(268, 575, 152, 10, (150, 90, 130))
    # bells, hammer, snooze button
    c.line_o(250, 448, 150, 420, 16, gold)
    c.line_o(250, 448, 352, 420, 16, gold)
    c.ellipse_o(138, 408, 74, 54, gold, 7)
    c.ellipse_o(364, 408, 74, 54, gold, 7)
    c.ellipse(118, 390, 34, 20, (255, 226, 140))
    c.ellipse(344, 390, 34, 20, (255, 226, 140))
    c.line_o(250, 452, 250, 398, 14, INK)
    c.circle_o(250, 392, 20, red, 6)
    for bx, flip in ((138, -1), (364, 1)):           # bell ring arcs
        for r in (92, 122):
            a0 = 2.5 if flip < 0 else -0.65
            c.arc(bx, 408, r, a0, a0 + 1.25, 9, (255, 230, 150))
    # body and face
    c.circle_o(250, 575, 152, red, 8)
    c.circle_o(250, 575, 126, cream, 6)
    for i in range(12):                              # hour ticks
        a = i * math.tau / 12.0
        c.line(250 + 104 * math.cos(a), 575 + 104 * math.sin(a),
               250 + 119 * math.cos(a), 575 + 119 * math.sin(a), 9, INK)
    c.line(250, 592, 182, 568, 13, INK)              # hands as a moustache
    c.line(250, 592, 318, 568, 13, INK)
    c.circle(250, 592, 13, red)
    for ex in (198, 300):                            # bulging eyes
        c.circle_o(ex, 522, 37, (255, 255, 255), 6)
        c.circle(ex + 15, 510, 14, INK)
        c.circle(ex + 20, 504, 5, (255, 255, 255))
    c.line(162, 500, 230, 472, 12, INK)              # desperate brows
    c.line(268, 472, 336, 500, 12, INK)
    c.ellipse_o(250, 662, 54, 42, (120, 26, 40), 6)  # screaming mouth
    c.ellipse(250, 684, 32, 20, (240, 110, 130))
    c.rect(214, 626, 286, 644, (255, 255, 255))
    # other arm hoisting a megaphone at the cat's ear
    c.line_o(388, 560, 412, 418, 30, red)
    c.polygon_o([(404, 442), (404, 330), (488, 272), (488, 500)],
                (255, 244, 224), 7)
    c.polygon([(438, 424), (438, 348), (488, 308), (488, 464)], red)
    c.ellipse_o(490, 386, 30, 116, red, 7)
    c.ellipse(490, 386, 15, 84, (120, 26, 40))
    c.circle_o(410, 430, 21, gold, 6)
    for r in (44, 72):                               # blast arcs
        c.arc(498, 400, r, -0.72, 0.72, 11, (255, 232, 140))

    # --- cat's verdict: earmuffs on, one paw shoving the clock away ---
    c.arc_o(720, 462, 196, 3.32, 6.10, 27, pink, 6)  # earmuff band
    for px in (542, 898):                            # fluffy ear pads
        c.ellipse_o(px, 462, 42, 80, pink, 7)
        for fy in (402, 442, 482, 522):
            c.circle(px + (14 if px < 720 else -14), fy, 19, pink_light)
    c.line_o(592, 668, 424, 618, 72, orange, 8)      # the shoving arm
    c.ellipse_o(404, 612, 56, 66, orange, 7)         # paw on the clock
    c.ellipse(404, 628, 26, 32, pink)
    for tx in (368, 404, 440):
        c.circle(tx, 572, 12, pink)

    # --- blissful sleeping face ---
    c.arc(638, 452, 40, 0.2, 2.94, 13, INK)          # closed eyes
    c.arc(802, 452, 40, 0.2, 2.94, 13, INK)
    c.ellipse_o(720, 518, 25, 17, (232, 96, 128), 5)  # nose
    c.ellipse_o(720, 584, 42, 52, (120, 26, 40), 6)   # snoring mouth
    c.ellipse(720, 614, 29, 24, (240, 110, 130))
    c.rect(696, 540, 720, 562, (255, 255, 255))       # one tooth
    for wy, tilt in ((520, -14), (548, 0), (576, 14)):  # whiskers
        c.line(618, wy, 566, wy + tilt, 7, (255, 240, 220))
        c.line(822, wy, 874, wy + tilt, 7, (255, 240, 220))
    c.circle(682, 626, 9, pale)                       # drool trail
    c.circle(668, 652, 12, pale)
    c.ring(656, 690, 19, 8, pale)
    for bx, by, br in ((884, 306, 17), (928, 248, 25), (968, 178, 35)):
        c.ring(bx, by, br, 8, pale)                   # sleep bubbles
        c.circle(bx - br // 3, by - br // 3, 5, (255, 255, 255))

    # sweat flying off the clock
    for dx, dy in ((196, 262), (414, 214), (52, 548)):
        c.polygon([(dx, dy - 34), (dx - 17, dy + 8), (dx + 17, dy + 8)], pale)
        c.circle(dx, dy + 10, 17, pale)


def main(argv):
    out = argv[1] if len(argv) > 1 else "/output"
    if out.endswith(".png"):
        path = out
        folder = os.path.dirname(os.path.abspath(path))
    else:
        folder = out
        path = os.path.join(out, "entry.png")
    os.makedirs(folder, exist_ok=True)
    canvas = Canvas()
    draw_scene(canvas)
    write_png(canvas, path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
