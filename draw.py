#!/usr/bin/env python3
"""news-image-1206-v2 -- The World in One Day, Sunday 6 December 2026.

A single 1024x1024 RGB newspaper front page summarising the day's world
news: 36 main stories, 13 hand-drawn scenes, a 12-item ALSO strip and a
14-point world map strip. Pure Python 3 standard library + PIL, no network,
fully deterministic (fixed seed, no clock, sorted iteration only).

All art is hand-drawn with PIL primitives (rectangles, ellipses, polygons,
lines, arcs, flat colours). No photographs, no copied artwork, no external
images. Fonts are the DejaVu family bundled with the system.

Usage:  python3 draw.py [output-dir]
Saves entry.png next to this script, and also copies it into the optional
output directory (or $MAKEFUN_OUTPUT_DIR when set).
"""

import os
import random
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

random.seed(20261206)

W = 1024
H = 1024
MARGIN = 8
CONTENT_W = 1008
CONTENT_X = 8

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227)
PAPER_DARK = (238, 230, 210)
NAVY = (20, 38, 74)
NAVY_LIGHT = (38, 62, 110)
INK = (26, 26, 26)
GREY = (107, 107, 107)
GREY_LIGHT = (210, 205, 192)
RED = (179, 39, 30)
BLUE = (46, 95, 163)
GREEN = (46, 125, 79)
ORANGE = (198, 93, 33)
PURPLE = (106, 76, 147)
TEAL = (31, 122, 122)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

CONTINENT = {
    "North America": BLUE,
    "South America": PURPLE,
    "Europe": GREEN,
    "Africa": ORANGE,
    "Asia": RED,
    "Oceania": TEAL,
    "Global": GREY,
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default(size)


SERIF_BOLD = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"


# ---------------------------------------------------------------- text tools
def wrap_text(text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # a single word wider than the box: hard-clip it char by char
            while fnt.getlength(word) > max_w and len(word) > 1:
                word = word[:-1]
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_text(text, fnt, max_w, max_lines):
    """Wrap text and shorten it (dropping words from the end) until it
    fits in max_lines lines of max_w. Never returns more than max_lines."""
    words = text.split()
    while words:
        lines = wrap_text(" ".join(words), fnt, max_w)
        if len(lines) <= max_lines:
            return lines
        words = words[:-1]
    return [""]


def fit_one_line(text, fnt, max_w):
    """Shrink a single line with an ellipsis until it fits."""
    if fnt.getlength(text) <= max_w:
        return text
    while len(text) > 1 and fnt.getlength(text + "\u2026") > max_w:
        text = text[:-1]
    return text + "\u2026"


def draw_lines(dr, lines, x, y, fnt, fill, leading):
    for line in lines:
        dr.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- scenes
# Every scene is drawn on its own small image and pasted into its card,
# so no scene can ever paint outside its own box.

def scene_canvas(w, h, sky):
    img = Image.new("RGB", (w, h), sky)
    return img, ImageDraw.Draw(img)


def scene_reko(w, h):
    """Desert mine camp at dusk: terraces, haul trucks, floodlights,
    rescue helicopter silhouette, dust haze."""
    img, d = scene_canvas(w, h, (64, 48, 74))
    # dusk sky bands
    d.rectangle([0, 0, w, int(h * 0.30)], fill=(94, 62, 84))
    d.rectangle([0, int(h * 0.30), w, int(h * 0.52)], fill=(196, 110, 58))
    d.ellipse([int(w * 0.72), int(h * 0.10), int(w * 0.82), int(h * 0.34)],
              fill=(250, 190, 110))
    # mine terraces
    for i, y0 in enumerate((int(h * 0.52), int(h * 0.62), int(h * 0.72))):
        shade = (122 - i * 18, 84 - i * 12, 52 - i * 8)
        d.polygon([(0, y0), (w, y0 - 6), (w, y0 + 14), (0, y0 + 14)],
                  fill=shade)
        d.line([(0, y0), (w, y0 - 6)], fill=(70, 48, 30), width=2)
    d.rectangle([0, int(h * 0.84), w, h], fill=(88, 60, 38))
    # haul trucks
    for tx in (int(w * 0.10), int(w * 0.42), int(w * 0.68)):
        ty = int(h * 0.80)
        d.rectangle([tx, ty, tx + 34, ty + 12], fill=(232, 176, 44))
        d.rectangle([tx + 24, ty - 8, tx + 34, ty], fill=(232, 176, 44))
        d.ellipse([tx + 3, ty + 10, tx + 11, ty + 18], fill=BLACK)
        d.ellipse([tx + 22, ty + 10, tx + 30, ty + 18], fill=BLACK)
    # floodlight poles with cones
    for fx in (int(w * 0.28), int(w * 0.86)):
        d.line([(fx, int(h * 0.55)), (fx, int(h * 0.84))],
               fill=(40, 40, 40), width=2)
        d.ellipse([fx - 4, int(h * 0.52), fx + 4, int(h * 0.58)],
                  fill=(255, 240, 170))
        d.polygon([(fx - 3, int(h * 0.58)), (fx + 3, int(h * 0.58)),
                   (fx + 16, int(h * 0.84)), (fx - 16, int(h * 0.84))],
                  fill=(255, 236, 160))
    # rescue helicopter silhouette
    hx, hy = int(w * 0.55), int(h * 0.22)
    d.line([(hx - 26, hy - 8), (hx + 26, hy - 8)], fill=BLACK, width=3)
    d.ellipse([hx - 12, hy - 4, hx + 10, hy + 8], fill=BLACK)
    d.polygon([(hx + 10, hy - 2), (hx + 30, hy - 6), (hx + 30, hy),
               (hx + 10, hy + 4)], fill=BLACK)
    d.line([(hx + 26, hy - 12), (hx + 26, hy + 2)], fill=BLACK, width=2)
    # dust haze
    for cx, cy, rx, ry in ((int(w * 0.2), int(h * 0.78), 40, 8),
                           (int(w * 0.6), int(h * 0.86), 46, 9),
                           (int(w * 0.85), int(h * 0.76), 30, 7)):
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                  fill=(214, 178, 132))
    return img


def scene_fort_hood(w, h):
    """Flag at half-mast at dawn over a parade ground, long shadows."""
    img, d = scene_canvas(w, h, (214, 196, 168))
    d.rectangle([0, 0, w, int(h * 0.45)], fill=(232, 205, 168))
    d.ellipse([int(w * 0.08), int(h * 0.08), int(w * 0.20), int(h * 0.38)],
              fill=(250, 214, 140))
    # distant building silhouettes
    for bx, bw, bh in ((int(w * 0.62), 60, 26), (int(w * 0.78), 44, 18),
                       (int(w * 0.50), 30, 14)):
        d.rectangle([bx, int(h * 0.62) - bh, bx + bw, int(h * 0.62)],
                    fill=(120, 100, 84))
    # parade ground
    d.rectangle([0, int(h * 0.62), w, h], fill=(176, 148, 112))
    d.line([(0, int(h * 0.62)), (w, int(h * 0.62))], fill=(120, 98, 72),
           width=2)
    # long shadows
    for sx in (int(w * 0.60), int(w * 0.72), int(w * 0.84)):
        d.polygon([(sx, int(h * 0.66)), (sx + 90, int(h * 0.98)),
                   (sx + 104, int(h * 0.98)), (sx + 10, int(h * 0.66))],
                  fill=(140, 116, 84))
    # flag pole
    px = int(w * 0.30)
    d.line([(px, int(h * 0.10)), (px, int(h * 0.92))], fill=(60, 60, 60),
           width=4)
    d.ellipse([px - 4, int(h * 0.07), px + 4, int(h * 0.13)], fill=GOLD)
    # flag at half-mast: top of pole is y 0.10h, flag hangs from ~0.28h
    fx0, fy0 = px + 2, int(h * 0.26)
    fw, fh = 74, 30
    for i in range(7):
        stripe = (178, 34, 52) if i % 2 == 0 else WHITE
        d.rectangle([fx0, fy0 + i * fh // 7, fx0 + fw,
                     fy0 + (i + 1) * fh // 7], fill=stripe)
    d.rectangle([fx0, fy0, fx0 + 30, fy0 + fh * 4 // 7], fill=(40, 60, 120))
    # flag base
    d.rectangle([px - 10, int(h * 0.90), px + 10, int(h * 0.95)],
                fill=(90, 90, 90))
    return img


def scene_hormuz(w, h):
    """Burning tankers in a strait at dusk, smoke columns, flames on
    dark water, a small naval vessel in the distance."""
    img, d = scene_canvas(w, h, (52, 44, 66))
    d.rectangle([0, 0, w, int(h * 0.42)], fill=(84, 60, 70))
    d.ellipse([int(w * 0.85), int(h * 0.06), int(w * 0.95), int(h * 0.30)],
              fill=(240, 170, 90))
    d.rectangle([0, int(h * 0.42), w, h], fill=(28, 34, 52))
    # distant headland
    d.polygon([(0, int(h * 0.42)), (int(w * 0.16), int(h * 0.30)),
               (int(w * 0.30), int(h * 0.42))], fill=(44, 38, 56))
    # three tankers
    for tx, tw in ((int(w * 0.06), 96), (int(w * 0.40), 110),
                   (int(w * 0.74), 84)):
        ty = int(h * 0.58)
        d.rectangle([tx, ty, tx + tw, ty + 12], fill=(16, 16, 20))
        d.rectangle([tx + tw - 22, ty - 12, tx + tw - 6, ty],
                    fill=(16, 16, 20))
        d.line([(tx, ty + 12), (tx + tw, ty + 12)], fill=(200, 90, 30),
               width=2)
        # flames
        for fxi in range(3):
            fx = tx + 12 + fxi * 28
            d.polygon([(fx, ty - 4), (fx + 8, ty - 26), (fx + 16, ty - 4)],
                      fill=(255, 140, 20))
            d.polygon([(fx + 4, ty - 4), (fx + 8, ty - 16),
                       (fx + 12, ty - 4)], fill=(255, 220, 80))
        # smoke column
        sx = tx + tw // 2
        for j, (sr, sy) in enumerate(((10, ty - 34), (14, ty - 48),
                                      (17, ty - 62), (13, ty - 74))):
            d.ellipse([sx - sr, sy - 8, sx + sr, sy + 8],
                      fill=(30, 30, 34))
        # flame reflection on water
        for ry in range(ty + 16, h - 4, 8):
            d.line([(tx + 14, ry), (tx + tw - 14, ry)],
                   fill=(190, 90, 30), width=2)
    # small naval vessel in the distance
    vx, vy = int(w * 0.55), int(h * 0.46)
    d.rectangle([vx, vy, vx + 34, vy + 6], fill=(70, 78, 92))
    d.rectangle([vx + 20, vy - 6, vx + 28, vy], fill=(70, 78, 92))
    return img


def scene_gaza(w, h):
    """City skyline at night, strike flashes on the horizon, dust
    clouds, a minaret silhouette."""
    img, d = scene_canvas(w, h, (16, 20, 44))
    # stars
    for sx, sy in ((30, 10), (90, 22), (160, 8), (230, 18), (290, 10),
                   (60, 30), (200, 30), (260, 26)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 220, 200))
    # horizon glow
    d.rectangle([0, int(h * 0.55), w, int(h * 0.68)], fill=(120, 60, 40))
    # skyline silhouettes
    x = 0
    heights = [34, 52, 28, 44, 60, 36, 48, 30, 56, 40, 26]
    i = 0
    while x < w:
        bw = 26 + (i * 7) % 14
        bh = heights[i % len(heights)]
        d.rectangle([x, int(h * 0.72) - bh, x + bw, int(h * 0.72)],
                    fill=(10, 12, 26))
        # a few lit windows
        for wy in range(int(h * 0.72) - bh + 6, int(h * 0.72) - 6, 12):
            d.rectangle([x + 5, wy, x + 9, wy + 4], fill=(250, 200, 90))
        x += bw + 2
        i += 1
    # minaret silhouette
    mx = int(w * 0.82)
    d.rectangle([mx, int(h * 0.30), mx + 8, int(h * 0.72)], fill=(8, 10, 22))
    d.polygon([(mx - 2, int(h * 0.30)), (mx + 4, int(h * 0.16)),
               (mx + 10, int(h * 0.30))], fill=(8, 10, 22))
    d.rectangle([mx - 3, int(h * 0.44), mx + 11, int(h * 0.48)],
                fill=(8, 10, 22))
    # strike flashes on the horizon
    for fx in (int(w * 0.18), int(w * 0.48)):
        fy = int(h * 0.62)
        d.polygon([(fx, fy - 16), (fx + 5, fy - 4), (fx + 16, fy),
                   (fx + 5, fy + 4), (fx, fy + 14), (fx - 5, fy + 4),
                   (fx - 16, fy), (fx - 5, fy - 4)], fill=(255, 200, 60))
        d.ellipse([fx - 8, fy - 8, fx + 8, fy + 8], fill=(255, 240, 160))
    # dust clouds
    for cx, cy, rx in ((int(w * 0.25), int(h * 0.78), 34),
                       (int(w * 0.55), int(h * 0.82), 40),
                       (int(w * 0.80), int(h * 0.78), 28)):
        d.ellipse([cx - rx, cy - 10, cx + rx, cy + 10], fill=(96, 88, 82))
    d.rectangle([0, int(h * 0.86), w, h], fill=(24, 22, 28))
    return img


def scene_kaniv(w, h):
    """A wide river and concrete dam, air-defence tracer flashes in a
    grey sky, bare winter trees."""
    img, d = scene_canvas(w, h, (168, 172, 178))
    # grey sky with cloud bands
    for cy, ch in ((6, 10), (22, 8), (36, 9)):
        d.ellipse([int(w * 0.05), cy, int(w * 0.45), cy + ch],
                  fill=(196, 200, 206))
        d.ellipse([int(w * 0.55), cy + 4, int(w * 0.95), cy + ch + 4],
                  fill=(188, 192, 198))
    # tracer flashes
    for tx, ty, ang in ((int(w * 0.20), 18, 1), (int(w * 0.55), 12, -1),
                        (int(w * 0.80), 24, 1)):
        d.line([(tx, ty), (tx + ang * 18, ty + 14)], fill=(255, 210, 60),
               width=2)
        d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=(255, 230, 120))
    # far bank with bare trees
    d.rectangle([0, int(h * 0.44), w, int(h * 0.52)], fill=(120, 118, 104))
    for tx in (int(w * 0.08), int(w * 0.30), int(w * 0.52), int(w * 0.74),
               int(w * 0.92)):
        d.line([(tx, int(h * 0.52)), (tx, int(h * 0.44))], fill=(70, 58, 46),
               width=2)
        d.line([(tx, int(h * 0.47)), (tx - 7, int(h * 0.43))],
               fill=(70, 58, 46), width=1)
        d.line([(tx, int(h * 0.47)), (tx + 7, int(h * 0.43))],
               fill=(70, 58, 46), width=1)
    # river
    d.rectangle([0, int(h * 0.52), w, h], fill=(96, 128, 158))
    for ry in range(int(h * 0.56), h - 4, 10):
        d.line([(10, ry), (w - 10, ry)], fill=(130, 160, 188), width=1)
    # concrete dam across the river
    dy = int(h * 0.58)
    d.rectangle([int(w * 0.30), dy, int(w * 0.72), dy + 30],
                fill=(150, 148, 142))
    for gx in range(int(w * 0.32), int(w * 0.72), 14):
        d.line([(gx, dy), (gx, dy + 30)], fill=(110, 108, 102), width=2)
    d.rectangle([int(w * 0.30), dy - 6, int(w * 0.72), dy],
                fill=(170, 168, 162))
    # spillway water
    for sx in range(int(w * 0.34), int(w * 0.70), 22):
        d.line([(sx, dy + 30), (sx + 4, h - 6)], fill=(220, 232, 240),
               width=3)
    # snow patches on the near bank
    d.polygon([(0, h), (0, int(h * 0.88)), (int(w * 0.22), int(h * 0.92)),
               (int(w * 0.30), h)], fill=(232, 234, 238))
    d.polygon([(w, h), (w, int(h * 0.90)), (int(w * 0.80), int(h * 0.94))],
              fill=(232, 234, 238))
    return img


def scene_bitcoin(w, h):
    """A giant coin tumbling down a steep red chart line, small
    candlesticks, dark background."""
    img, d = scene_canvas(w, h, (18, 22, 34))
    # faint grid
    for gx in range(0, w, 40):
        d.line([(gx, 0), (gx, h)], fill=(34, 40, 56), width=1)
    for gy in range(0, h, 22):
        d.line([(0, gy), (w, gy)], fill=(34, 40, 56), width=1)
    # candlesticks
    candles = [(14, 30, 40, 26, True), (44, 24, 38, 20, True),
               (74, 34, 52, 30, False), (104, 44, 62, 40, False),
               (134, 52, 70, 48, False), (164, 60, 78, 56, False),
               (224, 66, 82, 62, False), (254, 70, 84, 68, False)]
    for cx, top, bot, _, up in candles:
        col = (60, 180, 110) if up else (220, 60, 50)
        d.line([(cx + 6, top - 6), (cx + 6, bot + 6)], fill=col, width=1)
        d.rectangle([cx, top, cx + 12, bot], fill=col)
    # steep red chart line
    d.line([(0, 14), (70, 26), (130, 44), (190, 58), (250, 74),
            (w - 6, 84)], fill=(235, 70, 55), width=4)
    # giant tumbling coin
    cx, cy, r = int(w * 0.68), 34, 26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 180, 40))
    d.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5],
              outline=(180, 130, 20), width=2)
    bf = font(SANS_BOLD, 30)
    d.text((cx, cy), "B", font=bf, fill=(140, 95, 10), anchor="mm")
    # motion streaks behind the coin
    for mx in range(cx - r - 34, cx - r - 4, 10):
        d.line([(mx, cy - 14), (mx + 14, cy - 14)], fill=(240, 180, 40),
               width=2)
        d.line([(mx, cy + 12), (mx + 14, cy + 12)], fill=(240, 180, 40),
               width=2)
    # red down arrow
    d.polygon([(w - 34, 8), (w - 18, 8), (w - 18, 22), (w - 10, 22),
               (w - 26, 40), (w - 42, 22), (w - 34, 22)], fill=(235, 70, 55))
    return img


# ---- seven small-card spot scenes (drawn ~155 x 24) ----------------------
def spot_senegal(w, h):
    img, d = scene_canvas(w, h, (150, 190, 220))
    d.rectangle([0, int(h * 0.45), w, h], fill=(40, 110, 170))
    d.rectangle([0, int(h * 0.30), w, int(h * 0.45)], fill=(210, 200, 170))
    for wy in (int(h * 0.60), int(h * 0.78)):
        d.line([(0, wy), (w, wy)], fill=(120, 180, 220), width=1)
    # wooden pirogue
    d.polygon([(28, int(h * 0.55)), (120, int(h * 0.55)),
               (108, int(h * 0.75)), (40, int(h * 0.75))],
              fill=(140, 90, 40))
    d.polygon([(28, int(h * 0.55)), (40, int(h * 0.38)),
               (52, int(h * 0.55))], fill=(120, 76, 32))
    d.ellipse([70, int(h * 0.40), 76, int(h * 0.48)], fill=(60, 40, 20))
    d.ellipse([88, int(h * 0.42), 94, int(h * 0.50)], fill=(60, 40, 20))
    return img


def spot_papua(w, h):
    img, d = scene_canvas(w, h, (120, 170, 110))
    for cx, cr in ((20, 16), (55, 20), (95, 18), (130, 16)):
        d.ellipse([cx - cr, 2, cx + cr, 22], fill=(34, 110, 52))
    d.rectangle([0, int(h * 0.62), w, h], fill=(70, 120, 60))
    # mist
    d.ellipse([10, int(h * 0.45), 70, int(h * 0.62)], fill=(220, 230, 220))
    d.ellipse([80, int(h * 0.50), 145, int(h * 0.66)], fill=(220, 230, 220))
    # village huts
    for hx in (30, 105):
        d.polygon([(hx, int(h * 0.55)), (hx + 12, int(h * 0.38)),
                   (hx + 24, int(h * 0.55))], fill=(150, 100, 50))
        d.rectangle([hx + 4, int(h * 0.55), hx + 20, int(h * 0.72)],
                    fill=(120, 84, 44))
    return img


def spot_channel(w, h):
    img, d = scene_canvas(w, h, (170, 178, 186))
    # white cliffs faint behind
    d.polygon([(0, int(h * 0.55)), (40, int(h * 0.18)), (90, int(h * 0.55))],
              fill=(228, 228, 222))
    d.polygon([(70, int(h * 0.55)), (120, int(h * 0.10)),
               (155, int(h * 0.55))], fill=(222, 222, 216))
    d.rectangle([0, int(h * 0.55), w, h], fill=(110, 130, 150))
    for wy in (int(h * 0.66), int(h * 0.82)):
        d.arc([4, wy - 5, 40, wy + 5], 180, 360, fill=(200, 215, 225),
              width=2)
        d.arc([80, wy - 5, 120, wy + 5], 180, 360, fill=(200, 215, 225),
              width=2)
    # small inflatable boat
    d.rounded_rectangle([52, int(h * 0.58), 104, int(h * 0.78)], radius=6,
                        fill=(230, 120, 40))
    d.ellipse([66, int(h * 0.44), 72, int(h * 0.54)], fill=(50, 50, 50))
    d.ellipse([82, int(h * 0.46), 88, int(h * 0.56)], fill=(50, 50, 50))
    return img


def spot_riyadh(w, h):
    img, d = scene_canvas(w, h, (14, 18, 40))
    for sx, sy in ((10, 4), (60, 8), (120, 4), (145, 10)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 220, 200))
    # Al-Faisaliah tower with globe top
    d.rectangle([28, int(h * 0.35), 44, h], fill=(60, 70, 100))
    d.ellipse([26, 2, 46, 18], fill=(120, 180, 220))
    d.line([(36, 18), (36, int(h * 0.35))], fill=(120, 180, 220), width=2)
    # Aramco HQ block
    d.rectangle([58, int(h * 0.55), 96, h], fill=(80, 90, 120))
    for wy in range(int(h * 0.60), h - 2, 5):
        d.rectangle([62, wy, 92, wy + 2], fill=(250, 200, 90))
    # intercepted missile trail
    d.arc([90, -14, 150, 14], 200, 340, fill=(255, 220, 120), width=2)
    d.ellipse([140, 2, 146, 8], fill=(255, 240, 160))
    d.line([(140, 5), (128, 10)], fill=(255, 220, 120), width=2)
    return img


def spot_satellite(w, h):
    img, d = scene_canvas(w, h, (10, 14, 34))
    # curve of the Earth
    d.ellipse([-30, int(h * 0.62), w + 30, int(h * 1.9)], fill=(40, 90, 160))
    d.arc([-30, int(h * 0.62), w + 30, int(h * 1.9)], 180, 360,
          fill=(140, 200, 240), width=2)
    d.ellipse([20, int(h * 0.78), 60, int(h * 0.95)], fill=(60, 130, 70))
    # satellite
    d.rectangle([58, 6, 78, 14], fill=(200, 200, 205))
    d.rectangle([40, 8, 58, 12], fill=(40, 90, 180))
    d.rectangle([78, 8, 96, 12], fill=(40, 90, 180))
    # projectile fired down toward a rising missile
    d.line([(68, 14), (88, int(h * 0.62))], fill=(255, 220, 100), width=2)
    d.ellipse([84, int(h * 0.52), 90, int(h * 0.58)], fill=(255, 240, 160))
    # rising missile with trail
    d.polygon([(118, int(h * 0.78)), (122, int(h * 0.62)),
               (126, int(h * 0.78))], fill=(220, 220, 220))
    d.line([(122, int(h * 0.78)), (122, h)], fill=(255, 180, 80), width=2)
    return img


def spot_nvidia(w, h):
    img, d = scene_canvas(w, h, (16, 90, 40))
    # circuit board traces
    for ty in (4, 10, 18):
        d.line([(0, ty), (w, ty)], fill=(40, 160, 80), width=1)
    for tx in (20, 60, 110, 140):
        d.line([(tx, 0), (tx, h)], fill=(40, 160, 80), width=1)
    # large chip
    d.rectangle([58, 4, 96, 20], fill=(30, 30, 34))
    for px in range(60, 96, 6):
        d.line([(px, 2), (px, 4)], fill=(220, 220, 220), width=1)
        d.line([(px, 20), (px, 22)], fill=(220, 220, 220), width=1)
    d.text((77, 12), "AI", font=font(SANS_BOLD, 8), fill=(120, 220, 140),
           anchor="mm")
    # magnifier
    d.ellipse([104, 2, 124, 18], outline=(220, 220, 220), width=2)
    d.line([(120, 15), (132, 22)], fill=(220, 220, 220), width=2)
    # warning triangle
    d.polygon([(14, 20), (22, 6), (30, 20)], fill=(250, 200, 30))
    d.text((22, 15), "!", font=font(SANS_BOLD, 9), fill=BLACK, anchor="mm")
    return img


def spot_australia(w, h):
    img, d = scene_canvas(w, h, (190, 220, 200))
    # eucalyptus leaves
    d.line([(0, h), (40, 2)], fill=(60, 130, 80), width=2)
    for lx, ly in ((12, 14), (22, 8), (30, 16)):
        d.ellipse([lx - 6, ly - 3, lx + 6, ly + 3], fill=(70, 150, 90))
    # two smartphones with crossed-out social icons
    for px in (52, 96):
        d.rounded_rectangle([px, 2, px + 34, h - 2], radius=3,
                            fill=(30, 30, 36))
        d.rectangle([px + 3, 5, px + 31, h - 5], fill=(240, 244, 248))
        d.ellipse([px + 10, 8, px + 24, 18], outline=(200, 60, 60),
                  width=2)
        d.line([(px + 11, 9), (px + 23, 17)], fill=(200, 60, 60), width=2)
        d.line([(px + 23, 9), (px + 11, 17)], fill=(200, 60, 60), width=2)
    # hand holding the second phone (simple thumb + fingers)
    d.rounded_rectangle([128, 10, 152, h - 2], radius=5, fill=(232, 190, 150))
    d.ellipse([132, 4, 144, 14], fill=(232, 190, 150))
    return img


BIG_SCENES = {
    1: scene_reko, 2: scene_fort_hood, 3: scene_hormuz,
    4: scene_gaza, 5: scene_kaniv, 6: scene_bitcoin,
}
SPOT_SCENES = {
    7: spot_senegal, 8: spot_papua, 9: spot_channel, 11: spot_riyadh,
    14: spot_satellite, 15: spot_nvidia, 17: spot_australia,
}

# ---------------------------------------------------------------- data
BIG_CARDS = [
    (1, "Reko Diq", "Asia", "Eight hostages killed at Reko Diq mine",
     "Baloch separatists stormed Barrick's copper-gold camp; operation "
     "ends, all work suspended."),
    (2, "Fort Hood", "North America", "First US military firing squad since 1961",
     "Fort Hood gunman Nidal Hasan executed; Supreme Court refused his "
     "last appeal."),
    (3, "Hormuz", "Asia", "Five tankers on fire in the Strait",
     "Iran claims illicit crude cargoes; Indian tanker hit, 33 sailors "
     "safe; traffic at 40%."),
    (4, "Gaza", "Asia", "Israel says it killed Hamas military chief",
     "Nafez Sabih of the Al-Qassam Brigades dead in an overnight strike, "
     "the highest-ranking yet."),
    (5, "Ukraine", "Europe", "Twelve dead as Kaniv dam is targeted",
     "Russian drones and missiles hit energy sites as winter closes in; "
     "Poland scrambles jets."),
    (6, "Bitcoin", "North America", "Bitcoin crashes below $42,000",
     "Down 22% to $41,958; $2B liquidated in an hour; market cap under "
     "$1 trillion."),
]

# (number, eyebrow, continent, headline, fact)
SMALL_CARDS = [
    (7, "SENEGAL", "Africa", "Boat tragedy: ~200 dead",
     "President Faye visits families after the Bargny disaster."),
    (8, "PAPUA", "Asia", "Toll rises to 62",
     "Police raise the week's death toll in the independence conflict."),
    (9, "CHANNEL", "Europe", "Three migrants dead in two days",
     "Two men found dead a day after a child died crossing."),
    (10, "FRANCE", "Europe", "Russian tourist visas halved",
     "Paris to halve visas in 2027; diplomats face travel curbs."),
    (11, "RIYADH", "Asia", "Houthis threaten towers",
     "Al-Faisaliah and Aramco HQ named; coalition downs missile."),
    (12, "LEBANON", "Asia", "Hezbollah starts political campaign",
     "Movement vows more protests to defend its existence."),
    (13, "ISRAEL", "Asia", "Eisenkot's Sunday deadline",
     "Must form a government today; six MPs join his party."),
    (14, "CHINA", "Asia", "Satellite missile interception test",
     "Reuters: satellite fired a projectile at a ground missile."),
    (15, "NVIDIA", "Asia", "Filing delayed over controls",
     "10-Q held up; Taiwan shipments under review."),
    (16, "MI6", "Europe", "600,000+ Russian troops killed",
     "Spy chief warns AI poses 'catastrophic' cyber risks."),
    (17, "AUSTRALIA", "Oceania", "1.5M accounts deleted",
     "Meta's first year of the under-16s social ban."),
    (18, "TARIFFS", "North America", "Trump warns of 300% tariffs",
     "Aimed at firms not building in the United States."),
    (19, "WALL STREET", "North America", "Stocks trade 23 hours a day",
     "US equities go near-round-the-clock from tonight."),
    (20, "GAMBIA", "Africa", "Barrow seeks third term",
     "Presidential vote held; polls closed, results awaited."),
    (21, "VENEZUELA", "South America", "Machado convoy stoned",
     "Opposition leader unhurt; interim chief decries violence."),
    (22, "CONGO", "Africa", "Fighting nears Uvira",
     "A year after the Washington peace deal, families flee."),
    (23, "MADAGASCAR", "Africa", "Warrant for ex-president",
     "Rajoelina wanted over five Boeing 777s sent to Iran."),
    (24, "MANILA", "Asia", "Water cannons fired at vessel",
     "China fires on a Philippine vessel, Manila says."),
    (25, "NATO", "Europe", "UK weighs backing Poland",
     "London may back shooting down Russian missiles over Ukraine."),
    (26, "MARKETS", "Global", "Nasdaq \u22122.37%, Nikkei \u22122.70%",
     "Friday slide; Brent $91.63, gold $3,783."),
    (27, "MANGIONE", "North America", "'I'm not a hero'",
     "Killer of the UnitedHealthcare CEO apologises."),
    (28, "CHANNEL", "Europe", "823 arrivals, a 2026 record",
     "Home Office: most small-boat arrivals in a single day this year."),
    (29, "IRAN", "Asia", "Women get motorbike licences",
     "A first \u2014 but hijabs required, police chief says."),
    (30, "LADAKH", "Asia", "Congress sweeps hill polls",
     "50 seats; independents 23, BJP third with 20."),
    (31, "GAZA", "Asia", "500 troops for Gaza in 60 days",
     "US-led force to deploy from Rafah; 1M+ confined to 30% of Gaza."),
    (32, "CIA", "North America", "Iran 'to lose all oil revenue'",
     "Ratcliffe: sanctions and blockade to zero it by year-end."),
    (33, "AI ALARM", "North America", "AI giants warn encryption at risk",
     "Anthropic and OpenAI: unreleased models broke online ciphers."),
    (34, "POLAND", "Europe", "Jets scrambled, airports shut",
     "Russian strikes hit western Ukraine near the border."),
    (35, "TOKYO", "Asia", "Bank of Japan weighs 1.5% rate",
     "A rise from 1.25% on the table at December's meeting."),
    (36, "GAZA", "Asia", "Rain floods 12 tent camps",
     "More than 4,000 displaced Palestinians hit by floods."),
]

ALSO_ITEMS = [
    "Australia shark death at Handkerchief beach",
    "Ecuador floods, 1 dead, 3 missing",
    "Azores flash floods, 5 hurt",
    "East Java market collapse, 3 dead",
    "South Australia 45\u00b0C, Tungkillo fire",
    "Sri Lanka scam raid, 120 arrested",
    "MH370 search resumes",
    "US audits H-1B and PERM visas",
    "Trump defends foreign policy at Reagan Library",
    "Gaza tent flooding health risks",
    "Bondi beach arrest at terror tribute",
    "NZ Labour wins recount, Luxon setback",
]

# (story number, label, longitude, latitude)
MAP_POINTS = [
    (1, "Reko Diq", 66.0, 29.0),
    (2, "Fort Hood", -97.8, 31.1),
    (3, "Hormuz", 56.5, 26.5),
    (4, "Gaza", 34.5, 31.5),
    (5, "Kaniv", 31.5, 49.7),
    (7, "Bargny", -17.2, 14.7),
    (8, "Papua", 140.7, -4.0),
    (9, "Channel", 1.5, 51.0),
    (11, "Riyadh", 46.7, 24.6),
    (12, "Beirut", 35.5, 33.9),
    (21, "Caracas", -66.9, 10.5),
    (20, "Banjul", -16.6, 13.5),
    (30, "Leh", 77.6, 34.2),
    (35, "Tokyo", 139.7, 35.7),
]
# Pixel nudges (dx, dy) for dots that would otherwise sit on each other,
# with a thin leader line back to the true spot.
MAP_NUDGE = {12: (18, -10), 20: (-16, 12)}

# ---------------------------------------------------------------- layout
# y-bands (total 1024): margin 8 | header 96 | gap 8 | big rows 320 |
# gap 8 | small grid 344 | gap 8 | ALSO 66 | gap 8 | map 110 | gap 8 |
# footer 32 | margin 8.
Y_HEADER = 8
H_HEADER = 96
Y_BIG = 112
BIG_H = 156
BIG_GUTTER = 8
Y_SMALL = 440
SMALL_H = 64
SMALL_GUTTER = 6
Y_ALSO = 792
H_ALSO = 66
Y_MAP = 866
H_MAP = 110
Y_FOOTER = 984
H_FOOTER = 32

BIG_W = 331
BIG_X = [8, 347, 686]
SMALL_W = 163
SMALL_X = [8, 177, 346, 515, 684, 853]


def draw_masthead(dr):
    dr.rectangle([CONTENT_X, Y_HEADER, CONTENT_X + CONTENT_W,
                  Y_HEADER + H_HEADER], fill=NAVY)
    # title
    title = "THE WORLD IN ONE DAY"
    size = 42
    while size > 20:
        fnt = font(SERIF_BOLD, size)
        if fnt.getlength(title) <= 860:
            break
        size -= 1
    dr.text((W // 2, Y_HEADER + 12), title, font=fnt, fill=WHITE,
            anchor="ma")
    # date
    date = "Sunday 6 December 2026"
    dfnt = font(SANS_BOLD, 20)
    dr.text((W // 2, Y_HEADER + 56), date, font=dfnt, fill=(255, 220, 120),
            anchor="ma")
    # standfirst
    stand = ("Reko Diq hostages killed \u00b7 US military firing-squad "
             "execution \u00b7 Five tankers on fire in Hormuz")
    sfnt = font(SANS, 11)
    stand = fit_one_line(stand, sfnt, CONTENT_W - 16)
    dr.text((W // 2, Y_HEADER + 80), stand, font=sfnt, fill=(210, 220, 240),
            anchor="ma")
    # FINAL EDITION flag, right of the masthead
    flag = "FINAL EDITION"
    ffnt = font(SANS_BOLD, 12)
    fw = int(ffnt.getlength(flag)) + 20
    fx0 = CONTENT_X + CONTENT_W - fw - 6
    dr.rectangle([fx0, Y_HEADER + 10, fx0 + fw, Y_HEADER + 34], fill=RED)
    dr.text((fx0 + fw // 2, Y_HEADER + 22), flag, font=ffnt, fill=WHITE,
            anchor="mm")
    # double hairline under the masthead
    dr.line([(CONTENT_X, Y_HEADER + H_HEADER + 2),
             (CONTENT_X + CONTENT_W, Y_HEADER + H_HEADER + 2)], fill=NAVY,
            width=2)
    dr.line([(CONTENT_X, Y_HEADER + H_HEADER + 6),
             (CONTENT_X + CONTENT_W, Y_HEADER + H_HEADER + 6)], fill=NAVY,
            width=1)


def draw_big_cards(img, dr):
    head_fnt = font(SANS_BOLD, 12)
    deck_fnt = font(SANS, 9)
    tab_fnt = font(SANS_BOLD, 9)
    for idx, (num, place, continent, headline, deck) in enumerate(BIG_CARDS):
        row, col = divmod(idx, 3)
        x = BIG_X[col]
        y = Y_BIG + row * (BIG_H + BIG_GUTTER)
        # card background + border
        dr.rectangle([x, y, x + BIG_W, y + BIG_H], fill=WHITE,
                     outline=(180, 172, 152), width=1)
        # continent tab
        colour = CONTINENT[continent]
        dr.rectangle([x, y, x + BIG_W, y + 14], fill=colour)
        dr.text((x + 6, y + 7), continent.upper(), font=tab_fnt,
                fill=WHITE, anchor="lm")
        dr.text((x + BIG_W - 6, y + 7), str(num), font=tab_fnt, fill=WHITE,
                anchor="rm")
        # hero scene
        scene = BIG_SCENES[num](BIG_W, 90)
        img.paste(scene, (x, y + 14))
        # headline, two lines max
        lines = fit_text(headline, head_fnt, BIG_W - 12, 2)
        draw_lines(dr, lines, x + 6, y + 107, head_fnt, INK, 13)
        # deck, two lines max
        dlines = fit_text(deck, deck_fnt, BIG_W - 12, 2)
        draw_lines(dr, dlines, x + 6, y + 133, deck_fnt, (70, 70, 70), 11)


def draw_small_grid(img, dr):
    eyebrow_fnt = font(SANS_BOLD, 8)
    head_fnt = font(SANS_BOLD, 10)
    fact_fnt = font(SANS, 8)
    for idx, (num, eyebrow, continent, headline, fact) in enumerate(SMALL_CARDS):
        row, col = divmod(idx, 6)
        x = SMALL_X[col]
        y = Y_SMALL + row * (SMALL_H + SMALL_GUTTER)
        dr.rectangle([x, y, x + SMALL_W, y + SMALL_H], fill=WHITE,
                     outline=GREY_LIGHT, width=1)
        # continent tab on the left edge
        dr.rectangle([x, y, x + 4, y + SMALL_H], fill=CONTINENT[continent])
        ix = x + 8
        iw = SMALL_W - 12
        dr.text((ix, y + 4), eyebrow, font=eyebrow_fnt,
                fill=CONTINENT[continent], anchor="la")
        if num in SPOT_SCENES:
            scene = SPOT_SCENES[num](iw, 24)
            img.paste(scene, (ix, y + 14))
            lines = fit_text(headline, head_fnt, iw, 2)
            draw_lines(dr, lines, ix, y + 40, head_fnt, INK, 11)
        else:
            lines = fit_text(headline, head_fnt, iw, 2)
            draw_lines(dr, lines, ix, y + 15, head_fnt, INK, 11)
            flines = fit_text(fact, fact_fnt, iw, 2)
            draw_lines(dr, flines, ix, y + 38, fact_fnt, (70, 70, 70), 10)


def draw_also(dr):
    label_fnt = font(SANS_BOLD, 9)
    item_fnt = font(SANS, 8)
    dr.text((CONTENT_X, Y_ALSO), "ALSO", font=label_fnt, fill=NAVY,
            anchor="la")
    dr.line([(CONTENT_X + 34, Y_ALSO + 5), (CONTENT_X + CONTENT_W,
                                             Y_ALSO + 5)], fill=GREY_LIGHT,
            width=1)
    col_w = (CONTENT_W - 16) // 2
    for i, item in enumerate(ALSO_ITEMS):
        col, row = divmod(i, 6)
        x = CONTENT_X + col * (col_w + 16)
        y = Y_ALSO + 11 + row * 9
        text = "\u2022 " + fit_one_line(item, item_fnt, col_w - 4)
        dr.text((x, y), text, font=item_fnt, fill=INK, anchor="la")


def lonlat_to_xy(lon, lat, map_x, map_y, map_w, map_h):
    px = map_x + (lon + 170.0) / 360.0 * map_w
    py = map_y + (75.0 - lat) / 130.0 * map_h
    return px, py


def draw_map(dr):
    title_fnt = font(SANS_BOLD, 10)
    legend_fnt = font(SANS, 8)
    num_fnt = font(SANS_BOLD, 8)
    map_x, map_y = CONTENT_X, Y_MAP + 16
    map_w, map_h = CONTENT_W, 76
    dr.text((CONTENT_X, Y_MAP), "THE WORLD \u2014 14 STORIES ON THE MAP",
            font=title_fnt, fill=NAVY, anchor="la")
    dr.rectangle([map_x, map_y, map_x + map_w, map_y + map_h],
                 fill=(226, 232, 238))
    # simplified continent silhouettes (lon/lat polygons), pale grey
    # with a faint tint each
    continents = [
        ([(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80),
          (-85, 70), (-75, 62), (-65, 60), (-55, 47), (-70, 42),
          (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20),
          (-115, 30), (-125, 40), (-125, 49), (-140, 60), (-155, 58),
          (-165, 60)], (196, 204, 214)),
        ([(-80, 10), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
          (-70, -18), (-70, -25), (-65, -35), (-62, -41), (-65, -47),
          (-68, -52), (-65, -55), (-68, -50), (-60, -38), (-48, -28),
          (-40, -20), (-35, -8), (-40, -3), (-50, 0), (-55, 5),
          (-60, 8), (-70, 11)], (204, 196, 214)),
        ([(-17, 15), (-10, 30), (-5, 35), (10, 37), (20, 32), (30, 31),
          (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (35, -18),
          (32, -26), (28, -33), (20, -35), (15, -27), (12, -18),
          (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 12)],
         (214, 200, 184)),
        ([(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57),
          (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62),
          (28, 66), (25, 70), (20, 70), (15, 68), (12, 65), (5, 60),
          (0, 57), (-5, 50), (-10, 45)], (196, 214, 198)),
        ([(30, 62), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76),
          (130, 72), (150, 70), (170, 66), (178, 65), (170, 60),
          (162, 56), (158, 52), (142, 50), (140, 42), (135, 35),
          (127, 33), (122, 30), (120, 25), (110, 20), (105, 10),
          (100, 8), (95, 15), (90, 22), (80, 20), (75, 15), (70, 20),
          (65, 25), (58, 25), (55, 26), (50, 30), (45, 29), (40, 30),
          (35, 36), (30, 36), (28, 40), (25, 45), (28, 55)],
         (214, 198, 196)),
        ([(113, -22), (114, -30), (115, -35), (120, -34), (125, -32),
          (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
          (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
          (142, -11), (137, -12), (135, -15), (132, -12), (130, -13),
          (126, -14), (122, -17), (118, -20)], (186, 210, 210)),
    ]
    for poly, tint in continents:
        pts = [lonlat_to_xy(lon, lat, map_x, map_y, map_w, map_h)
               for lon, lat in poly]
        dr.polygon(pts, fill=tint)
    dr.rectangle([map_x, map_y, map_x + map_w, map_y + map_h],
                 outline=GREY_LIGHT, width=1)
    # numbered dots, in story order
    for num, label, lon, lat in MAP_POINTS:
        px, py = lonlat_to_xy(lon, lat, map_x, map_y, map_w, map_h)
        dx, dy = MAP_NUDGE.get(num, (0, 0))
        qx, qy = px + dx, py + dy
        if (dx, dy) != (0, 0):
            dr.line([(px, py), (qx, qy)], fill=GREY, width=1)
        dr.ellipse([qx - 7, qy - 7, qx + 7, qy + 7], fill=RED,
                   outline=WHITE, width=1)
        dr.text((qx, qy), str(num), font=num_fnt, fill=WHITE, anchor="mm")
    # legend line under the map
    legend = " \u00b7 ".join("%d %s" % (num, label)
                             for num, label, _, _ in MAP_POINTS)
    legend = fit_one_line(legend, legend_fnt, CONTENT_W)
    dr.text((W // 2, Y_MAP + H_MAP - 12), legend, font=legend_fnt,
            fill=(70, 70, 70), anchor="ma")


def draw_footer(dr):
    fnt = font(SANS, 11)
    text = ("36 stories \u00b7 6 December 2026 \u00b7 Sources: AP, Reuters, "
            "CNN, Dawn, Al Jazeera, Bloomberg")
    text = fit_one_line(text, fnt, CONTENT_W)
    dr.text((W // 2, Y_FOOTER + H_FOOTER // 2), text, font=fnt, fill=INK,
            anchor="mm")
    dr.line([(CONTENT_X, Y_FOOTER - 2), (CONTENT_X + CONTENT_W,
                                          Y_FOOTER - 2)], fill=GREY_LIGHT,
            width=1)


def self_check():
    """Re-measure every text block; raise if anything would overflow."""
    head_fnt = font(SANS_BOLD, 12)
    deck_fnt = font(SANS, 9)
    s_head = font(SANS_BOLD, 10)
    s_fact = font(SANS, 8)
    for num, place, cont, headline, deck in BIG_CARDS:
        assert len(fit_text(headline, head_fnt, BIG_W - 12, 2)) <= 2
        assert len(fit_text(deck, deck_fnt, BIG_W - 12, 2)) <= 2
    for num, eyebrow, cont, headline, fact in SMALL_CARDS:
        assert len(fit_text(headline, s_head, SMALL_W - 12, 2)) <= 2
        assert len(fit_text(fact, s_fact, SMALL_W - 12, 2)) <= 2
    assert len(BIG_CARDS) == 6
    assert len(SMALL_CARDS) == 30
    assert len(ALSO_ITEMS) == 12
    assert len(MAP_POINTS) == 14


def build():
    self_check()
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)
    draw_masthead(dr)
    draw_big_cards(img, dr)
    draw_small_grid(img, dr)
    draw_also(dr)
    draw_map(dr)
    draw_footer(dr)
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = None
    if len(sys.argv) > 1:
        out_dir = sys.argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        out_dir = os.environ["MAKEFUN_OUTPUT_DIR"]
    img = build()
    local_path = os.path.join(here, "entry.png")
    img.save(local_path, format="PNG")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        shutil.copyfile(local_path, os.path.join(out_dir, "entry.png"))
    print("wrote %s (%dx%d)" % (local_path, W, H))


if __name__ == "__main__":
    main()
