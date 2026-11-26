#!/usr/bin/env python3
"""The World in One Day - Thursday 26 November 2026.

A dense newspaper front page drawn entirely in code: masthead, numbers
strip, 13 main panels with hand-drawn vector scenes, 23 ALSO stories, a
world map with numbered pins, a DATE CHECK box and a sources line.

Standard library only, no network, deterministic: two runs write the
same bytes. Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font ----
# Hand-written 5x7 (and narrow 3x4) pixel font. Each glyph is 7 rows of
# '#' (on) and '.' (off). Width comes from the row length, so narrow
# glyphs (i, l, j, punctuation) take less horizontal space.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".###."),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": (".##.", "#..#", "#...", "####", "#...", "#...", "#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".#.", "...", "##.", ".#.", ".#.", ".#.", "###"),
    "j": ("..#", "...", ".##", "..#", "..#", "..#", "##."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": ("##.", ".#.", ".#.", ".#.", ".#.", ".#.", "###"),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": ("....", "....", "#.##", "##.#", "#...", "#...", "#..."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#..", ".#..", "####", ".#..", ".#..", ".#..", "..##"),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": ("...", "...", "...", "...", "...", "...", "..."),
    ".": ("...", "...", "...", "...", "...", ".#.", ".#."),
    ",": ("...", "...", "...", "...", ".#.", ".#.", "#.."),
    ":": ("...", ".#.", ".#.", "...", ".#.", ".#.", "..."),
    ";": ("...", ".#.", ".#.", "...", ".#.", ".#.", "#.."),
    "'": (".#.", ".#.", ".#.", "...", "...", "...", "..."),
    '"': (".#.#", ".#.#", ".#.#", "....", "....", "....", "...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", ".##.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", ".##.."),
    "~": (".....", ".....", ".##..", "#..##", ".....", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "\u2022": (".....", ".....", "..#..", ".###.", ".###.", "..#..", "....."),
}

for _ch, _rows in FONT.items():
    assert len(_rows) == 7, _ch
    assert all(len(r) == len(_rows[0]) for r in _rows), _ch


def glyph_width(ch):
    return len(FONT[ch][0])


def text_width(s, scale):
    """Pixel width of string s rendered at font scale."""
    if not s:
        return 0
    total = 0
    for ch in s:
        if ch not in FONT:
            raise ValueError("missing glyph for %r" % ch)
        total += (glyph_width(ch) + 1) * scale
    return total - scale  # no trailing gap


def wrap_text(s, scale, max_width, max_lines=None):
    """Greedy word wrap. Raises if it cannot fit in max_lines."""
    words = s.split(" ")
    lines = []
    cur = ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        raise ValueError("wrap overflow (%d lines > %d): %r"
                         % (len(lines), max_lines, s))
    for ln in lines:
        if text_width(ln, scale) > max_width + 0.001:
            raise ValueError("line too wide: %r" % ln)
    return lines


# -------------------------------------------------------------- canvas ----
PAPER = (247, 243, 232)
INK = (26, 26, 24)
RED = (178, 39, 30)
BLUE = (31, 78, 121)
GREY = (120, 118, 110)
LIGHT = (226, 220, 205)


class Canvas:
    def __init__(self, w=W, h=H):
        self.w = w
        self.h = h
        self.buf = bytearray([PAPER[0], PAPER[1], PAPER[2]]) * (w * h)
        self.boxes = []  # (x0, y0, x1, y1, tag) registered text boxes

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, int(math.floor(x)))
        y0 = max(0, int(math.floor(y)))
        x1 = min(self.w, int(math.ceil(x + w)))
        y1 = min(self.h, int(math.ceil(y + h)))
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i] = color[0]
                self.buf[i + 1] = color[1]
                self.buf[i + 2] = color[2]

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x0, x1, y, color, t=1):
        self.fill_rect(x0, y, x1 - x0, t, color)

    def vline(self, x, y0, y1, color, t=1):
        self.fill_rect(x, y0, t, y1 - y0, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = int(x0), int(y0)
        while True:
            if t == 1:
                self.set(x, y, color)
            else:
                self.fill_rect(x - t // 2, y - t // 2, t, t, color)
            if x == int(x1) and y == int(y1):
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        r = int(r)
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        rx = int(rx)
        ry = int(ry)
        for dy in range(-ry, ry + 1):
            if ry == 0:
                continue
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy * dy) / float(ry * ry))))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, t=1):
        r = int(r)
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            for xx in (cx - dx, cx + dx):
                self.fill_rect(xx - t // 2, cy + dy - t // 2, t, t, color)
        for dx in range(-r, r + 1):
            dy = int(math.sqrt(max(0, r * r - dx * dx)))
            for yy in (cy - dy, cy + dy):
                self.fill_rect(cx + dx - t // 2, yy - t // 2, t, t, color)

    def polygon(self, pts, color):
        """Scanline fill of a simple polygon (even-odd rule)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.ceil(min(ys))))
        y1 = min(self.h - 1, int(math.floor(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= y < y2p) or (y2p <= y < y1p):
                    if y2p != y1p:
                        xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill_rect(int(math.ceil(xs[k])), y,
                               int(math.floor(xs[k + 1])) - int(math.ceil(xs[k])) + 1,
                               1, color)

    def star(self, cx, cy, r, color, points=5):
        pts = []
        for i in range(points * 2):
            ang = -math.pi / 2 + i * math.pi / points
            rr = r if i % 2 == 0 else r * 0.42
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        self.polygon(pts, color)

    # ------------------------------------------------------------ text ----
    def draw_text(self, x, y, s, scale, color, tag=""):
        """Draw one line; register its bounding box for overlap checks."""
        px = float(x)
        py = float(y)
        pw = max(1, int(math.ceil(scale)))
        for ch in s:
            rows = FONT[ch]
            gw = len(rows[0])
            for r, row in enumerate(rows):
                for c, bit in enumerate(row):
                    if bit == "#":
                        self.fill_rect(px + c * scale, py + r * scale,
                                       pw, pw, color)
            px += (gw + 1) * scale
        w = text_width(s, scale)
        h = 7 * scale
        self.boxes.append((x, y, x + w, y + h, tag or s[:24]))
        return w

    def draw_lines(self, x, y, lines, scale, color, lh, tag=""):
        for i, ln in enumerate(lines):
            self.draw_text(x, y + i * lh, ln, scale, color,
                           "%s#%d" % (tag, i))

    def draw_text_centered(self, cx, y, s, scale, color, tag=""):
        w = text_width(s, scale)
        return self.draw_text(cx - w / 2, y, s, scale, color, tag)


# ----------------------------------------------------------------- png ----
def write_png(canvas, path):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        start = y * canvas.w * 3
        raw += canvas.buf[start:start + canvas.w * 3]
    data = zlib.compress(bytes(raw), 6)

    def chunk(typ, payload):
        c = struct.pack(">I", len(payload)) + typ + payload
        c += struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", data) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# --------------------------------------------------------------- scenes ---
# Each scene draws into (sx, sy, w, h) - a flat vector strip, no faces,
# no real people, no brand logos. People appear only as tiny abstract
# silhouettes (dot head + block body) where a crowd is the story.

def _sky_ground(cv, sx, sy, w, h, sky, ground, gh=None):
    gh = gh if gh is not None else h // 3
    cv.fill_rect(sx, sy, w, h - gh, sky)
    cv.fill_rect(sx, sy + h - gh, w, gh, ground)


def _burst(cv, cx, cy, r, color):
    pts = []
    for i in range(12):
        ang = i * math.pi / 6
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    cv.polygon(pts, color)


def scene_kuwait(cv, sx, sy, w, h):
    _sky_ground(cv, sx, sy, w, h, (46, 52, 64), (107, 93, 79))
    # radar station: mast + dish
    cv.fill_rect(sx + 60, sy + 12, 4, 14, (200, 200, 190))
    cv.ellipse(sx + 62, sy + 10, 12, 5, (220, 220, 210))
    cv.line(sx + 62, sy + 15, sx + 40, sy + h - 4, (200, 200, 190), 2)
    cv.line(sx + 62, sy + 15, sx + 84, sy + h - 4, (200, 200, 190), 2)
    cv.fill_rect(sx + 130, sy + 16, 70, 10, (60, 60, 58))  # building
    cv.fill_rect(sx + 140, sy + 6, 3, 10, (60, 60, 58))
    # drones in the sky with dotted trails
    for dx, dy in ((230, 4), (262, 10)):
        cv.line(sx + dx - 8, sy + dy + 3, sx + dx + 8, sy + dy + 3, (230, 230, 220), 1)
        cv.line(sx + dx, sy + dy - 2, sx + dx, sy + dy + 8, (230, 230, 220), 1)
        cv.circle(sx + dx, sy + dy + 3, 2, (230, 230, 220))
        for t in range(0, 22, 5):
            cv.set(sx + dx - 12 - t, sy + dy + 3, (230, 230, 220))
    _burst(cv, sx + 200, sy + 20, 7, (232, 120, 40))


def scene_tariffs(cv, sx, sy, w, h):
    cv.fill_rect(sx, sy, w, h, (238, 232, 214))
    bars = [(20, 8), (52, 12), (84, 16), (116, 21), (148, 26)]
    cols = [(31, 78, 121), (178, 39, 30), (31, 78, 121), (178, 39, 30), (31, 78, 121)]
    for (bx, bh), col in zip(bars, cols):
        cv.fill_rect(sx + bx, sy + h - 4 - bh, 22, bh, col)
    cv.hline(sx + 8, sx + w - 8, sy + h - 4, INK, 1)
    # red arrow climbing over the bars
    cv.line(sx + 190, sy + 22, sx + 285, sy + 3, RED, 2)
    cv.line(sx + 285, sy + 3, sx + 272, sy + 3, RED, 2)
    cv.line(sx + 285, sy + 3, sx + 285, sy + 14, RED, 2)
    cv.draw_text(sx + 196, sy + 6, "20-40%", 1.0, RED, "tariff-label")


def scene_ukraine(cv, sx, sy, w, h):
    _sky_ground(cv, sx, sy, w, h, (35, 39, 46), (20, 20, 22))
    # skyline silhouettes
    for bx, bw, bh in ((10, 34, 12), (48, 26, 18), (78, 40, 10), (122, 30, 16),
                       (156, 36, 12), (196, 28, 19), (228, 34, 11), (266, 30, 15)):
        cv.fill_rect(sx + bx, sy + h - 6 - bh, bw, bh + 6, (12, 12, 14))
    # missile trails arcing down + bright heads
    for tx in (70, 150, 235):
        cv.line(sx + tx, sy + 1, sx + tx - 14, sy + 12, (240, 240, 230), 1)
        cv.circle(sx + tx - 14, sy + 12, 2, (255, 220, 120))
    # explosions on the skyline
    _burst(cv, sx + 88, sy + h - 12, 6, (232, 120, 40))
    _burst(cv, sx + 240, sy + h - 14, 5, (240, 170, 60))
    # drones as dots
    for dx, dy in ((30, 5), (120, 3), (200, 6), (285, 4)):
        cv.circle(sx + dx, sy + dy, 1, (200, 200, 190))


def scene_gaza(cv, sx, sy, w, h):
    _sky_ground(cv, sx, sy, w, h, (58, 58, 52), (32, 32, 30))
    for bx, bw, bh in ((8, 44, 14), (56, 36, 19), (96, 48, 12), (148, 40, 17),
                       (192, 44, 13), (240, 40, 18), (284, 24, 11)):
        cv.fill_rect(sx + bx, sy + h - 5 - bh, bw, bh + 5, (18, 18, 16))
    # smoke columns rising
    for cxp, cyp, cr in ((70, 8, 5), (74, 3, 4), (210, 9, 5), (214, 4, 4), (260, 7, 4)):
        cv.circle(sx + cxp, sy + cyp, cr, (150, 148, 140))
    _burst(cv, sx + 120, sy + h - 10, 6, (232, 120, 40))
    _burst(cv, sx + 300, sy + h - 12, 5, (240, 170, 60))


def scene_markets(cv, sx, sy, w, h):
    cv.fill_rect(sx, sy, w, h, (255, 255, 255))
    for gx in range(0, w, 26):
        cv.vline(sx + gx, sy, sy + h, (232, 230, 224), 1)
    for gy in range(0, h, 8):
        cv.hline(sx, sx + w, sy + gy, (232, 230, 224), 1)
    # deep-V: plunge then recovery
    pts = [(sx + 8, sy + 6), (sx + 90, sy + 10), (sx + 150, sy + 24),
           (sx + 190, sy + 12), (sx + 250, sy + 8), (sx + 304, sy + 4)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED if b[1] > a[1] else (34, 139, 80), 2)
    cv.circle(sx + 150, sy + 24, 3, RED)
    cv.draw_text(sx + 158, sy + 14, "-1,100", 1.0, RED, "market-label")


def scene_bangkok(cv, sx, sy, w, h):
    _sky_ground(cv, sx, sy, w, h, (232, 163, 76), (90, 70, 55))
    # refinery towers and chimneys
    for bx, bw, bh in ((14, 40, 14), (58, 30, 19), (92, 46, 12), (200, 40, 15), (244, 44, 12)):
        cv.fill_rect(sx + bx, sy + h - 6 - bh, bw, bh + 6, (52, 48, 44))
    for cxp in (150, 168, 186):
        cv.fill_rect(sx + cxp, sy + 4, 6, 18, (52, 48, 44))
    # big flame
    cv.polygon([(sx + 152, sy + h - 6), (sx + 162, sy + 2), (sx + 170, sy + 10),
                (sx + 178, sy + 1), (sx + 186, sy + h - 6)], (240, 110, 30))
    cv.polygon([(sx + 160, sy + h - 6), (sx + 166, sy + 10), (sx + 172, sy + h - 6)],
               (250, 200, 80))
    # smoke
    for cxp, cyp, cr in ((160, 4, 5), (176, 2, 4), (150, 8, 4)):
        cv.circle(sx + cxp, sy + cyp, cr, (120, 115, 105))


def scene_hormuz(cv, sx, sy, w, h):
    cv.fill_rect(sx, sy, w, h // 2, (214, 228, 232))
    cv.fill_rect(sx, sy + h // 2, w, h - h // 2, (47, 107, 138))
    # tanker: hull + containers
    cv.fill_rect(sx + 90, sy + 14, 130, 8, (40, 40, 44))
    for i, col in enumerate(((178, 39, 30), (31, 78, 121), (200, 160, 60),
                             (178, 39, 30), (31, 78, 121))):
        cv.fill_rect(sx + 96 + i * 24, sy + 6, 20, 8, col)
    cv.fill_rect(sx + 216, sy + 8, 10, 14, (200, 200, 190))  # bridge
    # sea mine: spiky black ball
    mx, my = sx + 262, sy + 22
    cv.circle(mx, my, 5, (20, 20, 22))
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        cv.line(mx, my, mx + int(9 * math.cos(a)), my + int(9 * math.sin(a)),
                (20, 20, 22), 1)
    _burst(cv, sx + 40, sy + 18, 5, (240, 170, 60))
    # wave lines
    for wx in range(10, w, 34):
        cv.line(sx + wx, sy + h - 4, sx + wx + 12, sy + h - 4, (180, 210, 225), 1)


def scene_netanyahu(cv, sx, sy, w, h):
    _sky_ground(cv, sx, sy, w, h, (238, 232, 214), (200, 192, 172))
    # courthouse: pediment + columns + steps
    cv.polygon([(sx + 96, sy + 3), (sx + 210, sy + 3), (sx + 153, sy + 12)],
               (90, 84, 70))
    for cxp in (104, 128, 152, 176, 200):
        cv.fill_rect(sx + cxp, sy + 12, 6, 12, (110, 104, 88))
    cv.fill_rect(sx + 96, sy + 24, 122, 2, (90, 84, 70))
    cv.fill_rect(sx + 92, sy + 26, 130, 2, (90, 84, 70))
    # scales of justice, small, to the right
    cv.line(sx + 252, sy + 8, sx + 252, sy + 22, INK, 1)
    cv.line(sx + 240, sy + 10, sx + 264, sy + 10, INK, 1)
    cv.polygon([(sx + 238, sy + 16), (sx + 246, sy + 16), (sx + 242, sy + 11)],
               INK)
    cv.polygon([(sx + 258, sy + 16), (sx + 266, sy + 16), (sx + 262, sy + 11)],
               INK)
    cv.circle(sx + 252, sy + 7, 2, INK)


def scene_migration(cv, sx, sy, w, h):
    cv.fill_rect(sx, sy, w, h, (238, 232, 214))
    bars = [(20, 24), (56, 20), (92, 16), (128, 12), (164, 8)]
    for bx, bh in bars:
        cv.fill_rect(sx + bx, sy + h - 4 - bh, 24, bh, BLUE)
    cv.hline(sx + 8, sx + w - 8, sy + h - 4, INK, 1)
    # dashed arrow falling
    for i in range(0, 60, 8):
        cv.line(sx + 210 + i, sy + 4 + i // 3, sx + 216 + i, sy + 6 + i // 3, RED, 2)
    # tiny plane silhouette
    cv.polygon([(sx + 272, sy + 20), (sx + 292, sy + 16), (sx + 296, sy + 18),
                (sx + 280, sy + 24), (sx + 272, sy + 23)], (60, 60, 58))
    cv.draw_text(sx + 196, sy + 20, "77,000", 1.0, RED, "migration-label")


def scene_bangladesh(cv, sx, sy, w, h):
    _sky_ground(cv, sx, sy, w, h, (201, 184, 150), (150, 140, 120))
    # factory with sawtooth roof + chimney
    cv.fill_rect(sx + 16, sy + 12, 90, 14, (120, 100, 80))
    cv.polygon([(sx + 16, sy + 12), (sx + 38, sy + 4), (sx + 61, sy + 12)],
               (120, 100, 80))
    cv.polygon([(sx + 61, sy + 12), (sx + 83, sy + 4), (sx + 106, sy + 12)],
               (120, 100, 80))
    cv.fill_rect(sx + 96, sy + 2, 5, 12, (120, 100, 80))
    # crowd of abstract figures (dot head + block body, no faces)
    for i in range(9):
        cxp = sx + 150 + i * 16
        cv.circle(cxp, sy + 14, 2, INK)
        cv.fill_rect(cxp - 3, sy + 17, 6, 9, (60, 60, 58))
    # tear-gas cloud
    for cxp, cyp, cr in ((230, 10, 6), (242, 6, 5), (252, 12, 5), (222, 14, 4)):
        cv.circle(sx + cxp, sy + cyp, cr, (210, 208, 198))


def scene_china(cv, sx, sy, w, h):
    _sky_ground(cv, sx, sy, w, h, (169, 50, 38), (120, 34, 28))
    # great-hall style building: wide block, columns, roof
    cv.fill_rect(sx + 90, sy + 10, 130, 16, (90, 24, 20))
    cv.polygon([(sx + 84, sy + 10), (sx + 226, sy + 10), (sx + 155, sy + 2)],
               (60, 16, 14))
    for cxp in (100, 122, 144, 166, 188, 208):
        cv.fill_rect(sx + cxp, sy + 13, 5, 13, (200, 170, 130))
    # flag pole + flag
    cv.line(sx + 250, sy + 4, sx + 250, sy + 24, (220, 210, 190), 1)
    cv.polygon([(sx + 250, sy + 4), (sx + 266, sy + 7), (sx + 250, sy + 10)],
               (200, 40, 30))
    # downward arrow
    cv.line(sx + 40, sy + 4, sx + 40, sy + 22, (240, 200, 120), 2)
    cv.line(sx + 40, sy + 22, sx + 33, sy + 15, (240, 200, 120), 2)
    cv.line(sx + 40, sy + 22, sx + 47, sy + 15, (240, 200, 120), 2)


def scene_thanksgiving(cv, sx, sy, w, h):
    _sky_ground(cv, sx, sy, w, h, (127, 168, 201), (90, 95, 105))
    # buildings both sides
    for bx, bw, bh in ((6, 30, 16), (40, 26, 20), (270, 30, 15)):
        cv.fill_rect(sx + bx, sy + h - 8 - bh, bw, bh + 8, (91, 107, 122))
    # big parade balloon (plain oval, no face) with string
    cv.ellipse(sx + 150, sy + 11, 34, 10, (240, 200, 60))
    cv.ellipse(sx + 150, sy + 11, 24, 7, (232, 120, 40))
    cv.line(sx + 150, sy + 21, sx + 150, sy + h - 8, (60, 60, 58), 1)
    cv.ellipse(sx + 205, sy + 8, 12, 6, (60, 140, 90))
    # confetti
    for cxp, cyp, col in ((80, 4, RED), (100, 8, (240, 200, 60)), (210, 4, (255, 255, 255)),
                          (235, 10, RED), (60, 12, (255, 255, 255)), (260, 6, (240, 200, 60))):
        cv.fill_rect(sx + cxp, sy + cyp, 2, 2, col)
    # crowd dots along the street
    for i in range(12):
        cv.circle(sx + 70 + i * 12, sy + h - 4, 2, (30, 30, 28))


def scene_eu(cv, sx, sy, w, h):
    cv.fill_rect(sx, sy, w, h, (31, 58, 110))
    # circle of 12 stars
    for i in range(12):
        ang = -math.pi / 2 + i * (2 * math.pi / 12)
        cv.star(sx + 70 + int(11 * math.cos(ang)), sy + 14 + int(11 * math.sin(ang)),
                3, (250, 210, 80))
    # budget bars to the right
    for bx, bh in ((150, 10), (176, 15), (202, 20)):
        cv.fill_rect(sx + bx, sy + h - 4 - bh, 18, bh, (250, 210, 80))
    cv.hline(sx + 140, sx + w - 8, sy + h - 4, (200, 200, 190), 1)
    cv.draw_text(sx + 240, sy + 10, "EUR 45bn", 1.0, (250, 210, 80), "eu-label")


SCENES = [scene_kuwait, scene_tariffs, scene_ukraine, scene_gaza,
          scene_markets, scene_bangkok, scene_hormuz, scene_netanyahu,
          scene_migration, scene_bangladesh, scene_china,
          scene_thanksgiving, scene_eu]

# ------------------------------------------------------------------ map ---
# Simplified continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-70, 62), (-60, 55), (-55, 47), (-65, 44), (-70, 41),
     (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 29),
     (-91, 19), (-94, 17), (-97, 16), (-100, 18), (-105, 20), (-110, 23),
     (-114, 28), (-117, 33), (-122, 37), (-124, 43), (-124, 48), (-128, 52),
     (-135, 58), (-145, 60), (-155, 58), (-162, 55)],
    [(-80, 10), (-75, 10), (-70, 12), (-62, 10), (-55, 6), (-50, 0),
     (-45, -3), (-35, -8), (-40, -20), (-48, -28), (-55, -35), (-65, -40),
     (-70, -50), (-73, -55), (-73, -45), (-73, -35), (-70, -20), (-80, -5),
     (-80, 5)],
    [(-17, 15), (-16, 21), (-11, 27), (-6, 33), (-2, 35), (5, 37),
     (10, 37), (15, 32), (20, 32), (25, 32), (30, 31), (33, 28), (35, 24),
     (37, 18), (39, 15), (41, 11), (44, 11), (48, 11), (51, 12), (48, 5),
     (44, 0), (41, -5), (40, -12), (36, -18), (33, -25), (28, -32),
     (20, -35), (17, -32), (14, -25), (12, -18), (13, -10), (12, -5),
     (9, 0), (9, 4), (6, 5), (0, 6), (-7, 4), (-12, 8), (-16, 12)],
    [(-10, 36), (-9, 38), (-9, 43), (-4, 44), (-2, 47), (0, 46), (-1, 49),
     (2, 51), (5, 53), (8, 55), (8, 57), (11, 58), (15, 58), (18, 56),
     (21, 55), (24, 57), (28, 59), (30, 60), (28, 62), (24, 65), (20, 68),
     (18, 70), (14, 68), (12, 64), (8, 62), (5, 59), (5, 57), (2, 55),
     (-1, 52), (-4, 50), (-6, 48), (-9, 43), (-10, 39)],
    [(28, 62), (32, 68), (40, 68), (50, 69), (60, 69), (70, 71), (80, 73),
     (95, 75), (110, 76), (125, 73), (140, 72), (155, 70), (170, 67),
     (178, 65), (170, 62), (163, 60), (158, 53), (155, 48), (150, 44),
     (142, 40), (138, 36), (135, 33), (132, 31), (129, 33), (127, 35),
     (124, 38), (122, 39), (120, 35), (119, 30), (117, 25), (113, 22),
     (110, 20), (108, 18), (106, 10), (104, 9), (101, 7), (99, 10),
     (98, 14), (96, 16), (93, 20), (90, 22), (88, 22), (86, 20), (83, 17),
     (80, 15), (78, 10), (76, 8), (75, 12), (73, 16), (70, 20), (67, 22),
     (64, 25), (61, 25), (58, 26), (55, 27), (52, 28), (50, 29), (48, 30),
     (44, 29), (40, 31), (38, 36), (36, 36), (33, 36), (30, 36), (28, 38),
     (27, 40), (27, 45), (28, 50), (29, 55), (29, 60)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -11), (140, -17), (136, -15), (135, -12),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-3, 50)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
     (141, 41), (143, 42), (145, 44), (142, 45), (140, 42), (138, 38),
     (136, 36), (133, 34)],
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -3), (135, -4), (140, -8), (138, -2), (132, 0),
     (128, 2), (125, 3), (120, 1), (115, 3), (110, 5), (105, 2), (100, 5)],
]

# (lon, lat, badge dx, badge dy) - badge offsets hand-tuned so no two
# numbered badges overlap; a thin leader line joins badge to true spot.
PINS = [
    (47.5, 29.4, 20, -8),     # 1 Kuwait
    (105.8, 21.0, 16, 12),    # 2 Vietnam (tariff talks)
    (30.5, 50.4, 0, -20),     # 3 Kyiv
    (34.5, 31.4, -20, 16),    # 4 Gaza
    (-74.0, 40.7, -20, -16),  # 5 New York (markets)
    (100.5, 13.7, -4, 16),    # 6 Bangkok
    (56.5, 26.5, 16, 14),     # 7 Hormuz
    (35.2, 31.8, 16, -16),    # 8 Jerusalem
    (-0.1, 51.5, -22, -14),   # 9 London
    (90.4, 23.8, 0, -18),     # 10 Dhaka
    (116.4, 39.9, 14, -14),   # 11 Beijing
    (-74.0, 40.7, 18, 16),    # 12 New York (Thanksgiving parade)
    (4.35, 50.85, 14, -18),   # 13 Brussels
]


def draw_map(cv, mx, my, mw, mh):
    """World map with numbered pins. Returns list of badge rects."""
    cv.fill_rect(mx, my, mw, mh, (220, 232, 236))
    lon0, lon1 = -180.0, 180.0
    lat0, lat1 = 78.0, -58.0

    def proj(lon, lat):
        x = mx + (lon - lon0) / (lon1 - lon0) * mw
        y = my + (lat0 - lat) / (lat0 - lat1) * mh
        return x, y

    # graticule
    for lon in range(-150, 181, 30):
        x, _ = proj(lon, 0)
        cv.vline(int(x), my, my + mh, (200, 214, 220), 1)
    for lat in range(-60, 79, 30):
        _, y = proj(0, lat)
        cv.hline(mx, mx + mw, int(y), (200, 214, 220), 1)
    # continents
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        cv.polygon(pts, (201, 205, 180))
    # pins
    badges = []
    for i, (lon, lat, dx, dy) in enumerate(PINS, 1):
        px, py = proj(lon, lat)
        bx, by = px + dx, py + dy
        # leader line from dot to badge edge
        cv.line(px, py, bx, by, INK, 1)
        cv.circle(px, py, 2, RED)
        cv.circle(bx, by, 7, RED)
        cv.ring(bx, by, 7, (255, 255, 255), 1)
        label = str(i)
        lw = text_width(label, 1.0)
        cv.draw_text(bx - lw / 2, by - 3.5, label, 1.0, (255, 255, 255),
                     "pin%d" % i)
        badges.append((bx - 7, by - 7, bx + 7, by + 7, "pin%d" % i))
    return badges


# -------------------------------------------------------------- content ---
# Facts come only from NEWS.md (26 Nov 2026, verified this run). Nothing
# invented, no figures, quotes or places beyond what is written there.

PANELS = [
    ("DRONES KILL 2 ITALIANS IN KUWAIT",
     "Drones hit Kuwait air-defence site; 2 killed. Kuwait, Italy blame Iran; Tehran denies."),
    ("TRUMP FIRES NEW TARIFF SALVO AT 14 PARTNERS",
     "US proposes 20-40% tariffs on 14 partners over excess capacity; world reacts."),
    ("OVERNIGHT BARRAGE HITS KYIV AND KHARKIV",
     "Missiles, 113 drones overnight; 7 hurt in Kyiv, 2 dead in Kharkiv; grain ships hit."),
    ("9 KILLED IN GAZA OVERNIGHT",
     "Strikes kill at least 9 overnight, incl. a Hamas deputy minister and his wife."),
    ("WALL STREET ERASES 1,100-POINT PLUNGE",
     "Dow +0.33% to 50,182.95; S&P -0.25%; Nasdaq -0.62%. Shut Thu for Thanksgiving."),
    ("OIL DEPOT BLAST ROCKS BANGKOK",
     "Blast, fire at Bangkok's only urban refinery; 9 hurt, 4 critical; out in ~30 min."),
    ("MINES AND BLOCKADE SQUEEZE HORMUZ",
     "Iran says a mine hit an LNG carrier; 7 tankers struck since 16 Nov (Iran claim)."),
    ("JUDGES DOUBT NETANYAHU BRIBERY CASE",
     "Judges suggest dropping Case 4000, the only bribery charge; PM says it fell apart."),
    ("UK NET MIGRATION FALLS TO 77,000",
     "Net migration 77,000 in year to June, down from 204,000; lowest since 1997, ex-Covid."),
    ("TEAR GAS AT BANGLADESH WAGE PROTEST",
     "Police fire tear gas at garment workers a day after +36% wage rise; they wanted double."),
    ("CHINA'S POLITBURO SHRINKS",
     "Politburo shrinks as graft crackdown spreads; Shanghai chief Chen Jining under probe."),
    ("100TH MACY'S PARADE MARCHES",
     "100th Macy's parade marches in NYC; markets closed; NFL plays five games."),
    ("EU MEETS ON BUDGET AND UKRAINE AID",
     "EU leaders meet in Brussels on budget and Ukraine aid; EUR 45bn in loans proposed."),
]

ALSO = [
    "Hasina's ex-aide arrested in Dhaka days ahead of her planned return.",
    "India separates Hasina's return from extradition.",
    "Duran Duran guitarist Andy Taylor dies at 65.",
    "Italy has jailed 57 priests for child sex abuse, study says.",
    "Migrant arrivals break record in Canary Islands.",
    "Meta battles political storm in India as Congress party sues.",
    "Musk pledges two SpaceX shares for every American child.",
    "REPORTED: Nvidia halts server shipments to 4 SE Asian countries.",
    "South Africa sweep Bangladesh Test series 2-0; Mulder shines.",
    "Holders Italy beat South Korea in Davis Cup, book last four.",
    "Al-Nassr win Asian Champions League tie; Felix strike.",
    "Memory-chip shortage triples some RAM prices.",
    "FCC authorises SpaceX 'Starmind' constellation.",
    "New York bans AI chatbots from posing as human with children.",
    "40+ state AGs challenge Character.AI plan to auction user chat data.",
    "Microsoft: Salt Typhoon, N. Korean hackers use AI tool ARTEX.",
    "European Commission confirms data theft in EU Academy breach.",
    "UN: global maritime trade set for zero growth in 2026.",
    "PIA restores UK flights after Norse Atlantic disruption.",
    "North Korea signals further nuclear expansion, Kim says.",
    "South Korean anchor tears up live on air over stock market crash.",
    "Trump urges Putin to end 'military aggression' in Europe.",
    "Trump demands probe of GDP data, calls them 'fake'.",
]

DATE_CHECK = [
    "Egypt highway fire kills 30 near Cairo - Wed 25 Nov evening.",
    "IRGC: two tankers hit mines in the Strait of Hormuz - Wed 25 Nov.",
    "Gaza: Hamas security chief Abuelouf killed in al-Shati - Wed 25 Nov.",
    "Colombia hostages freed in Cartagena supermarket siege - 25 Nov.",
    "Sudan: 19 killed in Blue Nile drone strikes - 25 Nov.",
    "Australia-Solomon Islands treaty bars foreign bases - 25 Nov.",
    "Pakistan's first astronaut docks at Tiangong station - 25 Nov.",
    "Bangladesh garment wage panel approves +36% rise - 25 Nov.",
    "Denmark bans headscarves for prosecutors - 25 Nov.",
    "Houthis claim Ras Tanura refinery hit - 25 Nov.",
    "Dow's first close above 50,000 - Tue 24 Nov.",
]

NUMBERS = [
    "Dow 50,182.95 +0.33%  \u2022  S&P 7,182.78 -0.25%  \u2022  Nasdaq 23,585.80 -0.62%  \u2022  Nvidia -3.91%  \u2022  Kospi +2%",
    "Bitcoin ~$60,800  \u2022  Gold ~$3,600  \u2022  PCE core 3.3% y/y  \u2022  ~$3.6T wiped at Wed lows  \u2022  Tariffs up to 20-40%",
    "Kuwait 2 killed  \u2022  Gaza 9 killed  \u2022  Kyiv 7 hurt  \u2022  Bangkok 9 hurt, 4 critical  \u2022  UK migration 77,000  \u2022  113 drones  \u2022  2 grain ships hit",
]

SOURCES = [
    "Sources: Reuters \u2022 AP \u2022 CNN \u2022 Al Jazeera \u2022 CNA \u2022 AFP \u2022 The Straits Times \u2022 NDTV \u2022 Economic Times",
    "Ukrainska Pravda \u2022 Kyiv Independent - all stories verified 26 November 2026.",
]


# -------------------------------------------------------------- layout ----
def build():
    cv = Canvas()

    # ---- masthead ----
    cv.draw_text_centered(512, 14, "THE WORLD IN ONE DAY", 8, INK, "masthead")
    cv.draw_text_centered(512, 78, "THURSDAY 26 NOVEMBER 2026  \u2022  36 STORIES FROM AROUND THE WORLD",
                          2, INK, "dateline")
    cv.draw_text(16, 80, "DAILY EDITION", 1.0, GREY, "edition-left")
    tw = text_width("FREE TO READ", 1.0)
    cv.draw_text(1008 - tw, 80, "FREE TO READ", 1.0, GREY, "edition-right")
    cv.fill_rect(16, 96, 992, 3, INK)
    cv.fill_rect(16, 101, 992, 1, INK)

    # ---- numbers strip ----
    for i, line in enumerate(NUMBERS):
        if text_width(line, 1.25) > 992:
            raise ValueError("numbers line %d too wide" % i)
        cv.draw_text_centered(512, 108 + i * 12, line, 1.25, INK,
                              "numbers#%d" % i)
    cv.fill_rect(16, 146, 992, 1, INK)

    # ---- 13 main panels: 3 columns x 5 rows ----
    px0, py0 = 16, 152
    col_w, row_h = 325, 100
    gx, gy = 8, 5
    for idx, (headline, sub) in enumerate(PANELS):
        col, row = idx % 3, idx // 3
        x = px0 + col * (col_w + gx)
        y = py0 + row * (row_h + gy)
        cv.rect(x, y, col_w, row_h, INK, 1)
        cv.fill_rect(x, y, col_w, 3, RED)
        # number chip, top right
        cv.fill_rect(x + col_w - 22, y + 6, 16, 16, RED)
        num = str(idx + 1)
        nw = text_width(num, 1.0)
        cv.draw_text(x + col_w - 22 + (16 - nw) / 2, y + 10.5, num, 1.0,
                     (255, 255, 255), "chip%d" % (idx + 1))
        # headline, up to 2 lines
        hlines = wrap_text(headline, 2, col_w - 12 - 24, max_lines=2)
        cv.draw_lines(x + 6, y + 6, hlines, 2, INK, 15, "head%d" % (idx + 1))
        # drawn scene
        SCENES[idx](cv, x + 6, y + 38, col_w - 12, 30)
        # sub, up to 2 lines
        slines = wrap_text(sub, 1.25, col_w - 12, max_lines=2)
        cv.draw_lines(x + 6, y + 71, slines, 1.25, INK, 11,
                      "sub%d" % (idx + 1))

    # ---- THE DAY IN NUMBERS: fills the last row's two spare cells ----
    nx = px0 + 1 * (col_w + gx)
    ny = py0 + 4 * (row_h + gy)
    nw = 2 * col_w + gx
    cv.rect(nx, ny, nw, row_h, INK, 1)
    cv.fill_rect(nx, ny, nw, 3, RED)
    cv.draw_text(nx + 8, ny + 7, "THE DAY IN NUMBERS", 1.5, RED, "stats-title")
    GREEN = (34, 139, 80)
    stats = [
        ("DOW", "+0.33%", GREEN, "50,182.95"),
        ("S&P", "-0.25%", RED, "7,182.78"),
        ("NASDAQ", "-0.62%", RED, "23,585.80"),
        ("NVIDIA", "-3.91%", RED, "$149.30"),
        ("BITCOIN", None, None, "~$60,800"),
        ("GOLD", None, None, "~$3,600"),
        ("PCE CORE", None, None, "3.3% y/y"),
        ("UK MIGRATION", None, None, "77,000"),
    ]
    cell = nw / 4
    for si, (label, change, ccol, value) in enumerate(stats):
        bx = nx + (si % 4) * cell
        by = ny + 26 + (si // 4) * 36
        cv.draw_text(bx + 8, by, label, 1.0, GREY, "stat-label%d" % si)
        if change:
            lw = text_width(label, 1.0)
            cv.draw_text(bx + 8 + lw + 6, by, change, 1.0, ccol,
                         "stat-change%d" % si)
        cv.draw_text(bx + 8, by + 10, value, 2, INK, "stat-value%d" % si)
        if si % 4:
            cv.vline(int(bx), int(by - 2), int(by + 26), LIGHT, 1)

    # ---- ALSO band: 23 more stories, two columns ----
    ay0, ay1 = 676, 846
    cv.rect(16, ay0, 992, ay1 - ay0, INK, 1)
    cv.draw_text_centered(512, 682, "ALSO TODAY - 23 MORE STORIES", 2, RED,
                          "also-title")
    cv.fill_rect(16, 700, 992, 1, INK)
    cols = [ALSO[:12], ALSO[12:]]
    for ci, col_items in enumerate(cols):
        cx = 28 + ci * 496
        for li, item in enumerate(col_items):
            line = "\u2022 " + item
            lines = wrap_text(line, 1.25, 480, max_lines=1)
            cv.draw_lines(cx, 706 + li * 12, lines, 1.25, INK, 12,
                          "also%d" % (ci * 12 + li + 1))

    # ---- bottom row: map + date check ----
    by0, by1 = 852, 996
    cv.rect(16, by0, 504, by1 - by0, INK, 1)
    cv.rect(528, by0, 480, by1 - by0, INK, 1)
    cv.draw_text(28, 858, "WHERE IT HAPPENED - 13 STORIES", 1.5, RED,
                 "map-title")
    badges = draw_map(cv, 24, 872, 488, 122)
    cv.draw_text(540, 858, "DATE CHECK - NOT 26 NOVEMBER", 1.5, RED,
                 "dc-title")
    for i, item in enumerate(DATE_CHECK):
        yy = 874 + i * 10.5
        cv.fill_rect(540, yy + 2, 4, 4, RED)
        lines = wrap_text(item, 1.25, 456, max_lines=1)
        cv.draw_lines(550, yy, lines, 1.25, INK, 10.5, "dc%d" % (i + 1))

    # ---- sources line ----
    for i, line in enumerate(SOURCES):
        cv.draw_text_centered(512, 1000 + i * 9, line, 1.0, GREY,
                              "sources#%d" % i)

    return cv, badges


# ----------------------------------------------------------- self-check ---
def self_check(cv, badges):
    # 1. No two registered text boxes overlap.
    boxes = cv.boxes
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                raise ValueError("text boxes overlap: %s %s vs %s %s"
                                 % (a[4], a[:4], b[4], b[:4]))
    # 2. No two map pin badges overlap.
    for i in range(len(badges)):
        for j in range(i + 1, len(badges)):
            a, b = badges[i], badges[j]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                raise ValueError("map pin badges collide: %s vs %s"
                                 % (a[4], b[4]))
    # 3. Story counts.
    assert len(PANELS) == 13, "need 13 main panels"
    assert len(ALSO) == 23, "need 23 ALSO stories"
    assert len(DATE_CHECK) == 11, "need 11 DATE CHECK items"
    assert len(SCENES) == 13, "need 13 scenes"
    assert len(PINS) == 13, "need 13 map pins"
    # 4. Every box stays inside the canvas.
    for b in boxes:
        if b[0] < 0 or b[1] < 0 or b[2] > W or b[3] > H:
            raise ValueError("text box outside canvas: %s %s" % (b[4], b[:4]))
    for b in badges:
        if b[0] < 16 or b[1] < 852 or b[2] > 520 or b[3] > 996:
            raise ValueError("pin badge outside map box: %s %s" % (b[4], b[:4]))


# ----------------------------------------------------------------- main ---
def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv, badges = build()
    self_check(cv, badges)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    if size > 1048576:
        raise ValueError("PNG too big: %d bytes" % size)
    import hashlib
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (path, size, sha))
    return 0


if __name__ == "__main__":
    sys.exit(main())
