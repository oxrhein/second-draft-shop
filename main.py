#!/usr/bin/env python3
"""Second Draft, number 27: a shopfront that sells rewrites.

Stdlib-only procedural PNG, 768x1024 portrait. One building on a
pavement at dusk: its roof is an open book, a giant pencil leans in
the display window beside an eraser and stacks of drafts, the sign
reads SECOND DRAFT, and 27 sits on a plaque by the door. The shop
sells second chances for first drafts, and the building says so
before a single word is read.
"""
import math
import os
import struct
import zlib

W, H = 768, 1024
px = bytearray(W * H * 3)

NAVY = (26, 34, 64)
DUSK = (52, 62, 110)
TEAL = (22, 110, 112)
TEAL_D = (14, 74, 80)
CREAM = (250, 240, 214)
PAPER = (255, 250, 232)
CORAL = (232, 96, 76)
GOLD = (240, 184, 72)
INK = (30, 32, 48)
PINK = (244, 160, 172)
GLASS = (168, 216, 222)
WARM = (255, 214, 130)
GREY = (120, 124, 140)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        else:
            px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
            px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
            px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    if x1 <= x0:
        return
    for y in range(max(0, int(y0)), min(H, int(y1))):
        if alpha >= 1.0:
            px[y * W * 3 + x0 * 3: y * W * 3 + x1 * 3] = bytes(color) * (x1 - x0)
        else:
            for x in range(x0, x1):
                blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for dy in range(-int(ry), int(ry) + 1):
        t = 1.0 - (dy / ry) ** 2
        if t < 0:
            continue
        dx = int(rx * math.sqrt(t))
        rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(nodes[i], y, nodes[i + 1] + 1, y + 1, color, alpha)


def line(x0, y0, x1, y1, color, width=3, alpha=1.0):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    " ": ["....."] * 7,
}


def draw_text(s, cx, y, scale, color, tracking=1):
    w = len(s) * (5 + tracking) * scale - tracking * scale
    x = cx - w // 2
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row_i, row in enumerate(glyph):
            for col_i, cell in enumerate(row):
                if cell == "#":
                    rect(x + col_i * scale, y + row_i * scale,
                         x + (col_i + 1) * scale, y + (row_i + 1) * scale, color)
        x += (5 + tracking) * scale


def sky_and_pavement():
    for y in range(H):
        t = y / H
        c = tuple(int(a + (b - a) * t) for a, b in zip(NAVY, DUSK))
        rect(0, y, W, y + 1, c)
    stars = [(60, 70), (150, 40), (690, 60), (720, 150), (40, 200),
             (700, 300), (90, 330), (640, 30), (250, 55), (520, 45)]
    for sx, sy in stars:
        circle(sx, sy, 3, CREAM, 0.9)
        line(sx - 8, sy, sx + 8, sy, CREAM, 2, 0.5)
        line(sx, sy - 8, sx, sy + 8, CREAM, 2, 0.5)
    circle(688, 108, 34, CREAM)          # moon
    circle(672, 96, 30, NAVY)
    rect(0, 884, W, H, (74, 78, 98))     # pavement
    rect(0, 884, W, 896, (96, 100, 122))
    for i in range(5):
        line(i * 170 - 40, 1024, i * 170 + 60, 896, (58, 62, 80), 4)
    line(0, 952, W, 952, (58, 62, 80), 4)


def book_roof():
    # open book: two cream pages curving up from a centre spine
    poly([(96, 252), (150, 150), (384, 196), (384, 268)], PAPER)
    poly([(672, 252), (618, 150), (384, 196), (384, 268)], (244, 232, 198))
    poly([(96, 252), (384, 268), (384, 292), (110, 278)], CORAL)
    poly([(672, 252), (384, 268), (384, 292), (658, 278)], (196, 74, 60))
    line(384, 196, 384, 268, (190, 170, 130), 5)
    # handwritten lines on the pages, one crossed out and rewritten
    for i in range(4):
        y = 196 + i * 16
        line(150, y - 18, 330, y, GREY, 4, 0.75)
        line(438, y, 618, y - 18, GREY, 4, 0.75)
    line(150, 178, 330, 196, CORAL, 5)   # the crossed-out first draft
    line(438, 212, 560, 198, TEAL, 6)    # the rewrite, in teal ink


def building():
    rect(116, 278, 652, 884, TEAL)
    rect(116, 278, 140, 884, TEAL_D)
    rect(628, 278, 652, 884, TEAL_D)
    for y in range(300, 884, 44):        # brick courses
        line(140, y, 628, y, TEAL_D, 3, 0.45)
    # sign band
    rect(96, 300, 672, 402, CREAM)
    rect(96, 300, 672, 312, GOLD)
    rect(96, 390, 672, 402, GOLD)
    draw_text("SECOND DRAFT", 384, 318, 7, INK, tracking=1)
    draw_text("REWRITES WHILE YOU WAIT", 384, 372, 2, CORAL, tracking=2)
    # upper windows: warm light, a cat, a lamp
    for wx in (176, 336, 496):
        rect(wx, 430, wx + 96, 540, CREAM)
        rect(wx + 8, 438, wx + 88, 532, WARM)
        line(wx + 48, 438, wx + 48, 532, CREAM, 6)
        line(wx + 8, 485, wx + 88, 485, CREAM, 6)
    # cat silhouette in the middle window
    ellipse(384, 516, 26, 16, INK)
    circle(362, 498, 13, INK)
    poly([(352, 490), (356, 476), (364, 488)], INK)
    poly([(366, 488), (374, 476), (376, 492)], INK)
    line(406, 512, 428, 492, INK, 6)
    # hanging pencil sign, left of the shopfront
    line(116, 452, 62, 452, INK, 6)
    line(66, 452, 66, 486, INK, 4)
    poly([(48, 486), (84, 486), (84, 560), (66, 592), (48, 560)], GOLD)
    rect(48, 486, 84, 506, PINK)
    poly([(56, 560), (76, 560), (66, 592)], PAPER)
    poly([(62, 578), (70, 578), (66, 592)], INK)


def awning():
    # striped scalloped awning over window and door
    for i in range(10):
        x = 132 + i * 51
        c = CORAL if i % 2 == 0 else CREAM
        poly([(x, 566), (x + 51, 566), (x + 57, 626), (x - 6, 626)], c)
        ellipse(x + 25, 626, 27, 15, c)
    rect(126, 556, 648, 570, INK)


def shopfront():
    # big display window, warm inside
    rect(148, 640, 452, 852, CREAM)
    rect(160, 652, 440, 840, (255, 226, 168))
    rect(160, 790, 440, 840, (214, 164, 104))   # counter shelf
    # giant pencil leaning in the window
    poly([(196, 820), (356, 668), (392, 704), (232, 856)], GOLD)
    poly([(356, 668), (392, 704), (404, 656)], PAPER)
    poly([(392, 686), (404, 656), (380, 672)], INK)
    poly([(196, 820), (232, 856), (214, 834), (178, 798)], PINK)
    line(214, 802, 374, 686, (196, 140, 40), 6)
    # eraser and stacks of drafts on the shelf
    rect(300, 756, 392, 792, PINK)
    rect(300, 756, 392, 768, (250, 196, 206))
    for i in range(5):
        rect(168 + (i % 2) * 6, 812 - i * 9, 252 + (i % 2) * 6, 820 - i * 9, PAPER)
    for i in range(3):
        line(180, 776 + i * 12, 240, 776 + i * 12, GREY, 4, 0.8)
    # door with round window and the number plaque
    rect(488, 640, 620, 884, TEAL_D)
    rect(500, 652, 608, 884, (18, 88, 96))
    circle(554, 716, 42, CREAM)
    circle(554, 716, 34, WARM)
    line(520, 716, 588, 716, CREAM, 6)
    line(554, 682, 554, 750, CREAM, 6)
    rect(516, 790, 592, 826, CREAM)
    line(516, 808, 592, 808, GREY, 4, 0.7)
    circle(592, 764, 8, GOLD)            # knob
    # number 27 on a plaque beside the door
    rect(632, 660, 700, 724, INK)
    rect(638, 666, 694, 718, GOLD)
    draw_text("27", 666, 676, 5, INK)
    # plant pots flanking the front
    for px0 in (120, 636):
        poly([(px0, 884), (px0 + 52, 884), (px0 + 44, 838), (px0 + 8, 838)], CORAL)
        for dx, dy in [(10, -34), (26, -48), (42, -34), (18, -22), (36, -22)]:
            ellipse(px0 + dx, 838 + dy, 13, 20, (52, 140, 84))
    # warm light spilling onto the pavement
    poly([(170, 884), (440, 884), (500, 960), (110, 960)], WARM, 0.20)
    poly([(500, 884), (608, 884), (648, 950), (470, 950)], WARM, 0.16)


def streetlamp():
    line(716, 884, 716, 640, INK, 8)
    circle(716, 616, 30, WARM, 0.25)
    circle(716, 616, 17, WARM)
    poly([(694, 600), (738, 600), (716, 578)], INK)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main() -> None:
    sky_and_pavement()
    book_roof()
    building()
    awning()
    shopfront()
    streetlamp()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    save_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
