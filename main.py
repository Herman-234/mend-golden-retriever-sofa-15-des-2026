#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded sofa cushion, zero remorse.

Pure-stdlib editorial cartoon. Draws at 2x with scanline primitives, box-
downsamples to 1024x1024, writes a PNG to $MAKEFUN_OUTPUT_DIR/entry.png,
else /output/entry.png, else ./output/entry.png.
"""
import math
import os
import struct
import zlib

S = 2            # supersample factor
W = H = 1024     # final size (gate: exactly 1024x1024, <= 1 MiB)

# Limited punchy palette
CREAM = (250, 238, 214)
WALL = (246, 226, 190)
FLOOR = (196, 138, 92)
RUG = (176, 74, 62)
TEAL = (28, 128, 128)
TEAL_D = (18, 92, 96)
TEAL_L = (64, 162, 158)
GOLD = (232, 164, 62)
GOLD_D = (196, 122, 38)
GOLD_L = (248, 200, 110)
MUZZLE = (252, 230, 184)
INK = (38, 30, 34)
WHITE = (255, 252, 246)
FLUFF_SH = (226, 216, 200)
NAVY = (30, 38, 64)
RED = (200, 64, 52)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w * S, h * S
        self.px = bytearray(bytes(bg) * (self.w * self.h))

    def span(self, y, x0, x1, c):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, c):
        for yy in range(int(y * S), int((y + h) * S)):
            self.span(yy, int(x * S), int((x + w) * S) - 1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yy, int(cx - dx), int(cx + dx), c)

    def ring(self, cx, cy, rx, ry, thick, c):
        self.ellipse(cx, cy, rx, ry, c)
        self.ellipse(cx, cy, rx - thick, ry - thick, _bg_of(self, cx, cy))

    def poly(self, pts, c):
        p = [(x * S, y * S) for x, y in pts]
        ys = [q[1] for q in p]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(p)):
                x0, y0 = p[i]
                x1, y1 = p[(i + 1) % len(p)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, int(xs[i]), int(xs[i + 1]), c)

    def line(self, x0, y0, x1, y1, thick, c):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
        for i in range(n + 1):
            t = i / n
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                         thick / 2, thick / 2, c)

    def outline_poly(self, pts, thick, c):
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.line(x0, y0, x1, y1, thick, c)


def _bg_of(cv, cx, cy):
    i = (int(cy * S) * cv.w + int(cx * S)) * 3
    return tuple(cv.px[i:i + 3])


# 5x7 bitmap font for the caption letters we need
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    " ": ["....."] * 7,
    ".": [".....", ".....", ".....", ".....", ".....", ".....", ".##.."],
}


def draw_text(cv, text, cx, y, scale, c):
    w = len(text) * 6 * scale - scale
    x = cx - w / 2
    for ch in text:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "#":
                    cv.rect(x + gx * scale, y + gy * scale, scale, scale, c)
        x += 6 * scale


def fluff(cv, cx, cy, r):
    cv.ellipse(cx, cy + r * 0.18, r, r * 0.82, FLUFF_SH)
    cv.ellipse(cx - r * 0.45, cy, r * 0.62, r * 0.55, WHITE)
    cv.ellipse(cx + r * 0.45, cy, r * 0.62, r * 0.55, WHITE)
    cv.ellipse(cx, cy - r * 0.3, r * 0.66, r * 0.58, WHITE)


def scene():
    cv = Canvas(W, H, WALL)
    cv.rect(0, 748, W, 132, FLOOR)
    cv.ellipse(512, 806, 430, 62, RUG)
    cv.ellipse(512, 806, 360, 46, (196, 96, 78))
    # crooked picture frame, knocked sideways by the blast
    frame = [(96, 96), (286, 64), (312, 216), (122, 250)]
    cv.poly(frame, GOLD_D)
    cv.poly([(122, 116), (272, 90), (290, 198), (140, 226)], (170, 205, 220))
    cv.ellipse(232, 128, 26, 26, (250, 205, 80))
    cv.poly([(140, 226), (200, 150), (244, 196), (272, 168), (290, 198)], TEAL)
    cv.outline_poly(frame, 7, INK)
    # burst lines radiating from the cushion
    for ang in range(0, 360, 24):
        a = math.radians(ang)
        if 55 < ang < 125:
            continue
        x0, y0 = 512 + 300 * math.cos(a), 500 + 235 * math.sin(a)
        x1, y1 = 512 + 345 * math.cos(a), 500 + 272 * math.sin(a)
        if y1 < 855:
            cv.line(x0, y0, x1, y1, 9, INK)
    # sofa: back, arms, base, legs
    cv.rect(128, 372, 768, 300, TEAL)
    cv.ellipse(128, 392, 60, 60, TEAL)
    cv.ellipse(896, 392, 60, 60, TEAL)
    cv.rect(128, 332, 768, 70, TEAL)
    cv.ellipse(512, 340, 384, 42, TEAL)
    cv.rect(96, 470, 120, 270, TEAL_D)
    cv.rect(808, 470, 120, 270, TEAL_D)
    cv.ellipse(156, 472, 62, 52, TEAL_D)
    cv.ellipse(868, 472, 62, 52, TEAL_D)
    cv.rect(120, 640, 784, 104, TEAL_D)
    cv.rect(170, 740, 34, 52, INK)
    cv.rect(820, 740, 34, 52, INK)
    # intact side cushions
    for x in (196, 648):
        cv.rect(x, 548, 180, 118, TEAL_L)
        cv.outline_poly([(x, 548), (x + 180, 548), (x + 180, 666),
                         (x, 666)], 7, INK)
        cv.ellipse(x + 90, 607, 12, 12, TEAL_D)
    # exploded middle cushion: jagged torn fabric
    torn = [(386, 668), (402, 560), (448, 622), (492, 540), (536, 624),
             (580, 548), (622, 626), (640, 668)]
    cv.poly(torn, TEAL_L)
    cv.outline_poly(torn, 7, INK)
    for fx, fy, dx in ((400, 600, -70), (628, 596, 74), (512, 556, 0)):
        flap = [(fx, fy), (fx + dx, fy - 66), (fx + dx // 3, fy + 26)]
        cv.poly(flap, TEAL_D)
        cv.outline_poly(flap, 6, INK)
    # the great white fluff cloud behind the dog
    for cx, cy, r in ((512, 430, 150), (356, 486, 116), (668, 486, 116),
                      (420, 362, 96), (604, 362, 96), (300, 590, 88),
                      (724, 590, 88), (512, 610, 120), (392, 656, 92),
                      (632, 656, 92), (512, 300, 90)):
        fluff(cv, cx, cy, r)
    # tail sweeping out of the wreckage, fluff stuck to the tip
    cv.line(636, 660, 782, 716, 58, GOLD_D)
    cv.line(636, 656, 782, 712, 44, GOLD)
    fluff(cv, 796, 714, 34)
    # haunches and torso, sitting bolt upright like a throne
    cv.ellipse(392, 648, 96, 84, GOLD_D)
    cv.ellipse(632, 648, 96, 84, GOLD_D)
    cv.ellipse(512, 566, 152, 172, GOLD)
    cv.ellipse(512, 600, 104, 128, GOLD_L)
    # straight front leg planted in the fluff
    cv.line(448, 566, 440, 712, 62, GOLD)
    cv.ellipse(438, 724, 52, 30, GOLD_L)
    cv.outline_poly([(412, 724), (464, 724)], 5, GOLD_D)
    # raised oath paw
    cv.line(596, 548, 706, 414, 60, GOLD)
    cv.ellipse(716, 398, 50, 56, GOLD_L)
    for px, py in ((688, 362), (716, 350), (744, 362)):
        cv.ellipse(px, py, 14, 18, (216, 124, 112))
    cv.ellipse(716, 402, 24, 20, (216, 124, 112))
    # head: chin up, ears back, total innocence
    cv.ellipse(382, 356, 58, 118, GOLD_D)
    cv.ellipse(642, 356, 58, 118, GOLD_D)
    cv.ellipse(512, 332, 152, 138, GOLD)
    cv.ellipse(512, 404, 88, 62, MUZZLE)
    cv.ellipse(512, 376, 34, 24, INK)
    cv.line(512, 398, 512, 420, 7, INK)
    # smug little smile, wider on one side
    pts = [(512 + 58 * math.sin(t), 420 + 20 * math.cos(t))
           for t in [i / 10 for i in range(-8, 13)]]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 8, INK)
    # sideways-glancing eyes under raised brows
    for ex in (452, 572):
        cv.ellipse(ex, 322, 34, 38, WHITE)
        cv.ellipse(ex + 15, 318, 15, 19, INK)
        cv.ellipse(ex + 20, 310, 5, 6, WHITE)
        cv.line(ex - 36, 268, ex + 30, 256, 11, GOLD_D)
    for ex in (452, 572):
        cv.ellipse(ex, 296, 36, 22, GOLD)
    # crown of evidence on his head, one tuft on the nose
    for cx, cy, r in ((452, 208, 40), (512, 188, 48), (572, 208, 40)):
        fluff(cv, cx, cy, r)
    fluff(cv, 548, 366, 20)
    # scattered fluff everywhere it should not be
    for cx, cy, r in ((150, 700, 34), (250, 762, 28), (360, 800, 36),
                      (660, 796, 30), (770, 768, 38), (884, 706, 32),
                      (120, 560, 26), (906, 548, 28), (300, 430, 24),
                      (792, 430, 24), (196, 330, 22), (838, 316, 24),
                      (512, 828, 26), (96, 812, 24), (932, 820, 24)):
        fluff(cv, cx, cy, r)
    for cx, cy, r in ((300, 716, 44), (420, 736, 50), (560, 740, 46),
                      (690, 722, 42), (512, 712, 40)):
        fluff(cv, cx, cy, r)
    # caption strip: the whole defence, in his own words
    cv.rect(0, 880, W, 144, NAVY)
    cv.rect(0, 880, W, 8, RED)
    draw_text(cv, "I HAVE NEVER SEEN", 512, 902, 8, CREAM)
    draw_text(cv, "THIS SOFA BEFORE.", 512, 964, 8, CREAM)
    return cv


def write_png(cv, path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        top = (2 * y) * cv.w * 3
        bot = (2 * y + 1) * cv.w * 3
        for x in range(W):
            i = top + 6 * x
            j = bot + 6 * x
            for ch in range(3):
                raw.append((cv.px[i + ch] + cv.px[i + 3 + ch] +
                            cv.px[j + ch] + cv.px[j + 3 + ch]) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    assert len(png) <= 1048576, len(png)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out:
        out = "/output" if os.path.isdir("/output") and os.access(
            "/output", os.W_OK) else "output"
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    size = write_png(scene(), path)
    print(f"wrote {path} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
