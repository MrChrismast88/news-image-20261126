#!/usr/bin/env python3
"""News-image-20261126 — a one-page newspaper front page for 26 Nov 2026.

Pure Python 3 standard library only (struct, zlib, sys, os). No network,
no PIL, no external images. Every glyph and every picture is drawn in code.

Layout (1024 x 1024):
  masthead / date line
  lead story: Trump tariffs on 14 trading partners
  grid: Cairo tanker fire, Pakistan's first astronaut, North Korea,
        SpaceX 1M satellites, Hong Kong fire memorial, by-the-numbers box
  bottom strip: Macy's parade postponed, Colombia hostage rescue

Run:  python3 main.py [output-path]
Default output: /output/entry.png
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- colours
PAPER = (248, 244, 232)
INK = (17, 17, 17)
RED = (163, 22, 33)
NAVY = (22, 50, 79)
DARK = (13, 27, 42)
BLUE = (38, 84, 124)
SKY = (176, 216, 230)
LIGHTSKY = (214, 234, 240)
GOLD = (201, 162, 39)
ORANGE = (224, 122, 26)
FLAME = (232, 84, 24)
YELLOW = (244, 196, 48)
GREEN = (46, 125, 50)
GREY = (96, 96, 90)
LIGHT = (233, 228, 214)
WHITE = (255, 255, 255)
CREAM = (250, 246, 236)

# ---------------------------------------------------------------- canvas
canvas = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i], canvas[i + 1], canvas[i + 2] = c


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            canvas[i], canvas[i + 1], canvas[i + 2] = c


def rect(x0, y0, x1, y1, c, w=1):
    fill_rect(x0, y0, x1, y0 + w, c)
    fill_rect(x0, y1 - w, x1, y1, c)
    fill_rect(x0, y0, x0 + w, y1, c)
    fill_rect(x1 - w, y0, x1, y1, c)


def hline(x0, x1, y, c, w=1):
    fill_rect(x0, y, x1, y + w, c)


def vline(x, y0, y1, c, w=1):
    fill_rect(x, y0, x + w, y1, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        half = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - half, y, cx + half + 1, y + 1, c)


def circle(cx, cy, r, c):
    import math
    for deg in range(0, 360):
        a = math.radians(deg)
        px(cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), c)


def ellipse(cx, cy, rx, ry, c):
    import math
    for deg in range(0, 360):
        a = math.radians(deg)
        px(cx + int(rx * math.cos(a)), cy + int(ry * math.sin(a)), c)


def fill_triangle(x0, y0, x1, y1, x2, y2, c):
    minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
    miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
    d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if d == 0:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d
            b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d
            cc = 1 - a - b
            if a >= 0 and b >= 0 and cc >= 0:
                px(x, y, c)


# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = on.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}


def char_width(scale):
    return 5 * scale + 1


def text_width(s, scale):
    s = s.upper()
    return len(s) * char_width(scale) - scale if s else 0


def draw_char(x, y, ch, scale, color):
    glyph = FONT.get(ch.upper(), FONT['?'])
    for row in range(7):
        bits = glyph[row]
        for col in range(5):
            if bits[col] == '1':
                fill_rect(x + col * scale, y + row * scale,
                          x + (col + 1) * scale, y + (row + 1) * scale, color)


def draw_text(x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        draw_char(cx, y, ch, scale, color)
        cx += char_width(scale)
    return cx


def draw_text_center(cx, y, s, scale, color):
    draw_text(cx - text_width(s, scale) // 2, y, s, scale, color)


def wrap_text(s, max_w, scale):
    """Greedy word wrap; returns list of lines."""
    words = s.upper().split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, s, max_w, scale, color, line_h=None):
    lh = line_h if line_h is not None else 7 * scale + 4
    lines = wrap_text(s, max_w, scale)
    for i, ln in enumerate(lines):
        draw_text(x, y + i * lh, ln, scale, color)
    return y + len(lines) * lh


# ---------------------------------------------------------------- pictograms
def pic_tariffs(bx, by, bw, bh):
    """Globe + factory + red % tariff badge (lead story scene)."""
    fill_rect(bx, by, bx + bw, by + bh, LIGHTSKY)
    # sun
    fill_circle(bx + 52, by + 46, 24, GOLD)
    # globe
    cx, cy, r = bx + bw // 2 - 10, by + bh // 2 - 30, 118
    fill_circle(cx, cy, r, BLUE)
    fill_circle(cx, cy, r - 6, (64, 130, 180))
    # meridians / parallels
    for k in range(-2, 3):
        ellipse(cx, cy, abs(28 * k) + 8, r - 8, WHITE)
        hline(cx - r + 10, cx + r - 10, cy + 34 * k, WHITE)
    # land blobs
    fill_circle(cx - 52, cy - 38, 30, GREEN)
    fill_circle(cx + 48, cy + 26, 34, GREEN)
    fill_circle(cx + 62, cy - 52, 22, GREEN)
    fill_circle(cx - 58, cy + 52, 20, GREEN)
    circle(cx, cy, r, NAVY)
    # factory silhouette along the bottom
    fy = by + bh - 96
    fill_rect(bx + 18, fy + 34, bx + 150, by + bh, DARK)
    fill_rect(bx + 150, fy + 58, bx + 260, by + bh, DARK)
    fill_rect(bx + 260, fy + 20, bx + 340, by + bh, DARK)
    # chimneys + smoke
    fill_rect(bx + 40, fy, bx + 58, fy + 40, DARK)
    fill_rect(bx + 92, fy - 14, bx + 108, fy + 40, DARK)
    fill_circle(bx + 49, fy - 22, 12, GREY)
    fill_circle(bx + 100, fy - 34, 14, GREY)
    fill_circle(bx + 118, fy - 52, 10, GREY)
    # windows
    for wx in (bx + 30, bx + 62, bx + 94, bx + 122, bx + 170, bx + 200,
               bx + 230, bx + 280, bx + 312):
        fill_rect(wx, fy + 48, wx + 14, fy + 66, YELLOW)
    # red tariff badge with %
    badge_cx, badge_cy = bx + bw - 62, by + 62
    fill_circle(badge_cx, badge_cy, 46, RED)
    circle(badge_cx, badge_cy, 46, WHITE)
    draw_text_center(badge_cx, badge_cy - 16, "%", 4, WHITE)
    draw_text_center(badge_cx, badge_cy + 16, "TARIFF", 2, WHITE)


def pic_cairo(bx, by, bw, bh):
    """Fuel tanker on a ring road, flames above the tank."""
    fill_rect(bx, by, bx + bw, by + bh, (250, 214, 165))
    fill_circle(bx + 268, by + 12, 10, GOLD)  # sun
    fill_rect(bx, by + bh - 10, bx + bw, by + bh, INK)  # road
    hline(bx, bx + bw, by + bh - 5, WHITE)
    # tanker body
    tx, ty = bx + 70, by + 16
    fill_rect(tx, ty, tx + 150, ty + 18, (200, 60, 40))  # tank
    fill_rect(tx + 150, ty + 5, tx + 190, ty + 18, RED)  # cab
    fill_rect(tx + 168, ty + 9, tx + 184, ty + 15, SKY)  # window
    fill_circle(tx + 30, ty + 21, 6, INK)
    fill_circle(tx + 120, ty + 21, 6, INK)
    fill_circle(tx + 168, ty + 21, 6, INK)
    # flames above the tank
    for fx, fh in ((tx + 20, 12), (tx + 55, 15), (tx + 95, 13), (tx + 130, 11)):
        fill_triangle(fx, ty, fx + 12, ty, fx + 6, ty - fh, FLAME)
        fill_triangle(fx + 3, ty, fx + 10, ty, fx + 6, ty - fh + 6, YELLOW)
    # smoke
    fill_circle(tx + 60, by + 8, 5, GREY)
    fill_circle(tx + 90, by + 7, 4, GREY)


def pic_astronaut(bx, by, bw, bh):
    """Rocket, crescent moon and stars on a dark sky."""
    fill_rect(bx, by, bx + bw, by + bh, DARK)
    for sx, sy in ((bx + 20, by + 8), (bx + 90, by + 14), (bx + 250, by + 6),
                   (bx + 290, by + 20), (bx + 150, by + 4), (bx + 210, by + 26)):
        fill_rect(sx, sy, sx + 3, sy + 3, WHITE)
    # crescent moon
    fill_circle(bx + 44, by + 26, 16, YELLOW)
    fill_circle(bx + 52, by + 22, 14, DARK)
    # rocket, tilted
    rx, ry = bx + 170, by + 6
    fill_triangle(rx, ry, rx + 26, ry, rx + 13, ry - 2, RED)
    fill_rect(rx, ry, rx + 26, ry + 26, WHITE)
    fill_rect(rx + 8, ry + 10, rx + 18, ry + 20, BLUE)
    fill_triangle(rx, ry + 26, rx + 8, ry + 26, rx + 4, ry + 36, RED)
    fill_triangle(rx + 18, ry + 26, rx + 26, ry + 26, rx + 22, ry + 36, RED)
    fill_triangle(rx + 8, ry + 26, rx + 18, ry + 26, rx + 13, ry + 40, ORANGE)
    # space station: small blocks bottom right
    fill_rect(bx + 250, by + 34, bx + 300, by + 42, GREY)
    fill_rect(bx + 258, by + 28, bx + 268, by + 48, WHITE)
    fill_rect(bx + 288, by + 30, bx + 296, by + 46, WHITE)


def pic_nkorea(bx, by, bw, bh):
    """Missile on a launcher, red star, nuclear trefoil."""
    fill_rect(bx, by, bx + bw, by + bh, (232, 222, 200))
    # launch pad
    fill_rect(bx + 130, by + bh - 8, bx + 210, by + bh - 4, INK)
    # missile
    mx = bx + 160
    fill_triangle(mx, by + 6, mx + 20, by + 6, mx + 10, by + 2, RED)
    fill_rect(mx, by + 6, mx + 20, by + 34, WHITE)
    rect(mx, by + 6, mx + 20, by + 34, INK, 2)
    fill_rect(mx + 6, by + 15, mx + 14, by + 22, BLUE)
    fill_triangle(mx, by + 34, mx + 8, by + 34, mx + 2, by + 41, RED)
    fill_triangle(mx + 12, by + 34, mx + 20, by + 34, mx + 18, by + 41, RED)
    # red star
    sx, sy = bx + 52, by + 24
    fill_circle(sx, sy, 14, RED)
    draw_text_center(sx, sy - 8, "*", 3, WHITE)
    # nuclear trefoil (small, right)
    tx, ty = bx + 268, by + 26
    fill_circle(tx, ty, 15, YELLOW)
    fill_circle(tx, ty, 5, INK)
    for ang in (90, 210, 330):
        import math
        a = math.radians(ang)
        fill_circle(tx + int(11 * math.cos(a)), ty - int(11 * math.sin(a)),
                    5, INK)


def pic_spacex(bx, by, bw, bh):
    """Orbit rings, satellites and a rocket over a dark sky."""
    fill_rect(bx, by, bx + bw, by + bh, DARK)
    for sx, sy in ((bx + 16, by + 8), (bx + 70, by + 30), (bx + 300, by + 10),
                   (bx + 250, by + 34), (bx + 120, by + 4)):
        fill_rect(sx, sy, sx + 3, sy + 3, WHITE)
    cx, cy = bx + bw // 2, by + bh // 2 + 4
    ellipse(cx, cy, 140, 16, BLUE)
    ellipse(cx, cy, 100, 24, (90, 140, 190))
    # satellites on the orbits
    for sx, sy in ((cx - 120, cy - 6), (cx + 70, cy + 14), (cx - 40, cy - 20)):
        fill_rect(sx - 12, sy - 2, sx - 3, sy + 3, GOLD)
        fill_rect(sx + 3, sy - 2, sx + 12, sy + 3, GOLD)
        fill_rect(sx - 3, sy - 4, sx + 3, sy + 5, WHITE)
    # small rocket bottom right
    rx, ry = bx + 262, by + 24
    fill_triangle(rx, ry, rx + 12, ry, rx + 6, ry - 4, RED)
    fill_rect(rx, ry, rx + 12, ry + 14, WHITE)
    fill_triangle(rx + 2, ry + 14, rx + 10, ry + 14, rx + 6, ry + 22, ORANGE)


def pic_hongkong(bx, by, bw, bh):
    """Skyline at dusk, flames at the base, a candle of remembrance."""
    fill_rect(bx, by, bx + bw, by + bh, (58, 48, 66))
    fill_circle(bx + 282, by + 10, 9, GOLD)
    # towers
    for tx, tw, th in ((bx + 16, 34, 26), (bx + 58, 26, 20), (bx + 92, 40, 30),
                       (bx + 140, 30, 24), (bx + 178, 44, 32), (bx + 230, 28, 22)):
        fill_rect(tx, by + bh - th - 12, tx + tw, by + bh - 8, (32, 32, 40))
        for wy in range(by + bh - th - 8, by + bh - 12, 7):
            for wx in range(tx + 5, tx + tw - 5, 9):
                fill_rect(wx, wy, wx + 4, wy + 4, YELLOW)
    # flames at the base
    fy = by + bh - 8
    for fx, fh in ((bx + 30, 12), (bx + 70, 16), (bx + 120, 13), (bx + 170, 17),
                   (bx + 220, 12), (bx + 260, 15)):
        fill_triangle(fx, fy, fx + 14, fy, fx + 7, fy - fh, FLAME)
        fill_triangle(fx + 4, fy, fx + 11, fy, fx + 7, fy - fh + 6, YELLOW)
    # candle (right)
    fill_rect(bx + 296, by + 18, bx + 304, by + 40, WHITE)
    fill_triangle(bx + 297, by + 18, bx + 303, by + 18, bx + 300, by + 10, YELLOW)


# ---------------------------------------------------------------- page
def draw_page():
    fill_rect(0, 0, W, H, PAPER)
    rect(6, 6, 1018, 1018, INK, 3)
    rect(13, 13, 1011, 1011, INK, 1)

    # ---- masthead
    draw_text_center(512, 24, "THE WORLD IN ONE DAY", 8, INK)
    hline(24, 1000, 90, INK, 2)
    draw_text(24, 98, "VOL. I", 3, GREY)
    draw_text_center(512, 98, "THURSDAY 26 NOVEMBER 2026", 4, RED)
    draw_text(1000 - text_width("NO. 1", 3), 98, "NO. 1", 3, GREY)
    hline(24, 1000, 132, INK, 3)
    hline(24, 1000, 137, INK, 1)

    # ---- lead story
    pic_tariffs(22, 154, 374, 324)
    rect(22, 154, 396, 478, INK, 2)
    tx = 414
    draw_text(tx, 152, "LEAD STORY - TRADE", 3, RED)
    y = draw_wrapped(tx, 180, "TRUMP UNVEILS TARIFFS ON 14 TRADING PARTNERS",
                     588, 5, INK, line_h=38)
    y = draw_wrapped(tx, y + 10,
                     "WASHINGTON BLAMES SUBSIDISED FACTORIES FOR FLOODING "
                     "WORLD MARKETS AND COSTING AMERICAN JOBS.",
                     588, 3, INK, line_h=26) + 8
    draw_text(tx, y, "THE 14 NAMED:", 3, RED)
    draw_wrapped(tx, y + 26,
                 "CHINA, EU, JAPAN, S. KOREA, TAIWAN, INDIA, VIETNAM, "
                 "SINGAPORE, SWITZERLAND, INDONESIA, MALAYSIA, CAMBODIA, "
                 "THAILAND, BANGLADESH",
                 588, 3, INK, line_h=24)

    # ---- grid of five stories + numbers box
    cols = [22, 352, 682]
    rows = [494, 710]
    cells = [
        # (col, row, kicker, headline, summary, picture)
        (0, 0, "CAIRO", "TANKER FIRE KILLS 31 IN CAIRO",
         "FUEL TANKER OVERTURNS ON RING ROAD; 21 HURT.", pic_cairo),
        (1, 0, "SPACE", "PAKISTAN'S FIRST ASTRONAUT",
         "ZEESHAN ALI BOARDS CHINA'S TIANGONG STATION.", pic_astronaut),
        (2, 0, "ASIA", "KIM CALLS FOR MORE NUCLEAR WEAPONS",
         "PYONGYANG EXPELS SWISS DIPLOMAT IN 48 HOURS.", pic_nkorea),
        (0, 1, "SPACE", "SPACEX WINS OK FOR 1M SATELLITES",
         "FCC APPROVES ORBITAL DATA CENTRES IN SPACE.", pic_spacex),
        (1, 1, "ASIA", "HONG KONG MOURNS 168 FIRE VICTIMS",
         "CITY REMEMBERS VICTIMS OF HOUSING COMPLEX FIRE.", pic_hongkong),
        (2, 1, None, None, None, None),  # numbers box
    ]
    for ci, ri, kicker, headline, summary, pic in cells:
        x0 = cols[ci]
        y0 = rows[ri]
        x1 = x0 + 320
        y1 = y0 + 210
        rect(x0, y0, x1, y1, INK, 2)
        if pic is None:
            # by-the-numbers box
            fill_rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, LIGHT)
            draw_text(x0 + 14, y0 + 10, "BY THE NUMBERS", 3, RED)
            hline(x0 + 14, x1 - 14, y0 + 38, INK, 1)
            stats = [("31", "DEAD IN CAIRO"),
                     ("168", "DEAD IN HK"),
                     ("1M", "SATELLITES"),
                     ("76", "HOSTAGES FREE")]
            sy = y0 + 50
            for num, label in stats:
                draw_text(x0 + 14, sy, num, 3, RED)
                draw_text(x0 + 96, sy, label, 3, INK)
                sy += 32
            continue
        pic(x0 + 2, y0 + 2, 316, 48)
        hline(x0, x1, y0 + 50, INK, 1)
        draw_text(x0 + 12, y0 + 58, kicker, 3, RED)
        hy = draw_wrapped(x0 + 12, y0 + 84, headline, 296, 3, INK, line_h=24)
        draw_wrapped(x0 + 12, hy + 4, summary, 296, 3, INK, line_h=23)

    # ---- bottom strip: two more stories
    sy0, sy1 = 926, 1006
    rect(22, sy0, 502, sy1, INK, 2)
    rect(522, sy0, 1002, sy1, INK, 2)
    draw_text(36, sy0 + 6, "MACY'S PARADE POSTPONED", 3, INK)
    draw_wrapped(36, sy0 + 32,
                 "100TH NYC PARADE MOVES TO SATURDAY AS STORM HITS.",
                 452, 3, INK, line_h=22)
    draw_text(536, sy0 + 6, "76 HOSTAGES FREED", 3, INK)
    draw_wrapped(536, sy0 + 32,
                 "COLOMBIA FORCES FREE ALL 76 IN SUPERMARKET SIEGE.",
                 452, 3, INK, line_h=22)


# ---------------------------------------------------------------- PNG out
def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw.extend(canvas[y * W * 3:(y + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp)
           + chunk(b"IEND", b""))
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    draw_page()
    size = write_png(out)
    print("WROTE %s %d bytes %dx%d" % (out, size, W, H))


if __name__ == "__main__":
    main()
