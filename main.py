#!/usr/bin/env python3
"""News-image entry: sum up Friday 4 December 2026 in one 1024x1024 PNG.

Pure Python 3.13 stdlib (zlib/struct/math only). Draws flat vector art and a
5x7 pixel font, encodes the PNG by hand. Deterministic: no clock, no
randomness, no network. Writes to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output).

Three compositions (env COMPOSITION=A|B|C, default C):
  A - newspaper front page: masthead, black date bar, lead story + 3 columns
  B - dark evening bulletin: globe centre with four corner panels
  C - four horizontal story bands + a markets data strip (critique-pick:
    scale-4 headlines for all four stories stay legible at 300 px, where
    A's scale-2 column headlines shrink unreadably and B's tiny panel text
    and tag overflow fail; DeepSeek critic ranked C first, twice)
The stories (all reported 4 Dec 2026, Reuters/BBC/AP):
  1. Tanker war in the Gulf: Iran keeps hitting oil tankers in the Strait
     of Hormuz into December, Houthis hit Saudi energy sites, Brent $93.
  2. Bitcoin sinks to a two-year low: -9% overnight, then -2.5% to $52,358.
  3. India: parliament passes the women's reservation + delimitation bills.
  4. US Senate grills Nvidia chief Jensen Huang over AI chips reaching China.
Ticker: rupiah record low; Monash IVF breach; UN $2.8bn hunger appeal.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (179, 32, 44)
BLUE = (31, 78, 140)
GOLD = (201, 162, 39)
LIGHT = (233, 226, 210)
GREY = (90, 86, 78)
WHITE = (255, 255, 255)
SKY = (176, 209, 235)
SEA = (46, 111, 173)
GREEN = (46, 125, 62)
NAVY = (16, 24, 48)
SAND = (232, 214, 176)
DARK = (28, 32, 48)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '1' = filled pixel. Standard 5x7 face.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
}


def text_width(s, scale):
    return len(s) * 6 * scale


def wrap_text(s, max_w, scale):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        for i in range(0, len(self.px), 3):
            self.px[i], self.px[i + 1], self.px[i + 2] = bg

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x0, x1, y, c):
        self.rect(min(x0, x1), y, abs(x1 - x0) + 1, 1, c)

    def vline(self, x, y0, y1, c):
        self.rect(x, min(y0, y1), 1, abs(y1 - y0) + 1, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        if r <= 0:
            return
        if fill:
            for yy in range(cy - r, cy + r + 1):
                dy = yy - cy
                if abs(dy) > r:
                    continue
                dx = int((r * r - dy * dy) ** 0.5)
                self.rect(cx - dx, yy, 2 * dx + 1, 1, c)
        else:
            steps = max(8, int(6.28 * r))
            for i in range(steps):
                a = 6.2831853 * i / steps
                self.set(int(cx + r * math.cos(a)),
                         int(cy + r * math.sin(a)), c)

    def ellipse(self, cx, cy, rx, ry, c):
        if rx <= 0 or ry <= 0:
            return
        for yy in range(cy - ry, cy + ry + 1):
            t = 1 - ((yy - cy) / ry) ** 2
            if t <= 0:
                continue
            dx = int(rx * (t ** 0.5))
            self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, scale, c, cx0=0, cx1=None):
        if cx1 is None:
            cx1 = self.w
        w = text_width(s, scale)
        self.text(cx0 + (cx1 - cx0 - w) // 2, y, s, scale, c)

    def para(self, x, y, max_w, s, scale, c, leading=None):
        if leading is None:
            leading = 9 * scale
        for line in wrap_text(s, max_w, scale):
            self.text(x, y, line, scale, c)
            y += leading
        return y


def star(cv, cx, cy, r, c):
    """5-point starburst: 10 spokes from the centre."""
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r // 2
        cv.line(cx, cy, int(cx + rr * math.cos(ang)),
                int(cy + rr * math.sin(ang)), c)
    cv.circle(cx, cy, max(1, r // 3), c)


def burst(cv, cx, cy, r, c):
    """Explosion burst: 16 spokes."""
    for k in range(16):
        ang = k * math.pi / 8
        rr = r if k % 2 == 0 else r * 2 // 3
        cv.line(cx, cy, int(cx + rr * math.cos(ang)),
                int(cy + rr * math.sin(ang)), c)
    cv.circle(cx, cy, max(2, r // 3), c)


# --------------------------------------------------------------- pictograms
def draw_tanker(cv, x, y, w, h):
    """Oil tanker on a strait, smoke and a blast burst at the bow."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + 2 * h // 3, w, h // 3, SEA)
    # waves
    for i in range(5):
        wx = x + 6 + i * (w // 5)
        cv.line(wx, y + 5 * h // 6, wx + w // 10, y + 5 * h // 6 - 6, WHITE)
        cv.line(wx + w // 10, y + 5 * h // 6 - 6, wx + w // 5,
                y + 5 * h // 6, WHITE)
    # hull
    hy = y + h // 2
    cv.rect(x + w // 10, hy, 4 * w // 5, h // 6, INK)
    cv.line(x + w // 10, hy, x + w // 20, hy + h // 6, INK)
    cv.line(x + w // 10, hy, x + w // 20, hy + h // 6, INK)
    # containers
    cv.rect(x + w // 6, hy - h // 5, w // 5, h // 5, RED)
    cv.rect(x + w // 6 + w // 5 + 4, hy - h // 5, w // 5, h // 5, GOLD)
    cv.rect(x + w // 6 + 2 * w // 5 + 8, hy - h // 5, w // 5, h // 5, BLUE)
    # bridge tower + funnel with smoke
    cv.rect(x + 3 * w // 4, hy - h // 3, w // 8, h // 3, WHITE)
    cv.rect(x + 3 * w // 4, hy - h // 3, w // 8, 4, RED)
    cv.circle(x + 5 * w // 6, hy - h // 3 - 8, 7, GREY)
    cv.circle(x + 5 * w // 6 + 10, hy - h // 3 - 14, 5, GREY)
    # blast burst over the bow
    burst(cv, x + w // 6, y + h // 4, w // 9, RED)
    burst(cv, x + w // 6, y + h // 4, w // 14, GOLD)


def draw_bitcoin(cv, x, y, w, h):
    """Gold coin with a B, over a falling red chart line."""
    cv.rect(x, y, w, h, LIGHT)
    cx, cy = x + w // 2, y + h // 2 - 6
    r = min(w, h) // 3
    cv.circle(cx, cy, r, GOLD)
    cv.circle(cx, cy, r, INK, fill=False)
    cv.text(cx - 15, cy - 21, "B", 6, INK)
    # falling chart
    px = (x + 8, x + w // 3, x + 2 * w // 3, x + w - 8)
    py = (y + 12, y + h // 4, y + h // 2, y + h - 14)
    for i in range(3):
        cv.line(px[i], py[i], px[i + 1], py[i + 1], RED)
        cv.line(px[i], py[i] + 2, px[i + 1], py[i + 1] + 2, RED)
    cv.line(px[3], py[3], px[3] - 12, py[3] - 2, RED)
    cv.line(px[3], py[3], px[3] - 2, py[3] - 12, RED)


def draw_parliament(cv, x, y, w, h):
    """Parliament house: dome, colonnade, tricolour flag."""
    cv.rect(x, y, w, h, SAND)
    base_y = y + 4 * h // 5
    # flag pole + tricolour at left
    fx = x + w // 10
    cv.vline(fx, y + h // 8, base_y, INK)
    cv.rect(fx + 2, y + h // 8, w // 5, h // 16, (255, 153, 51))
    cv.rect(fx + 2, y + h // 8 + h // 16, w // 5, h // 16, WHITE)
    cv.rect(fx + 2, y + h // 8 + h // 8, w // 5, h // 16, (19, 136, 8))
    # dome
    cv.ellipse(x + w // 2, base_y - h // 5, w // 5, h // 4, BLUE)
    cv.rect(x + w // 2 - 3, base_y - h // 5 - h // 4 - 8, 6, 10, BLUE)
    cv.circle(x + w // 2, base_y - h // 5 - h // 4 - 10, 4, GOLD)
    # colonnade
    cv.rect(x + w // 4, base_y - h // 5, w // 2, h // 5, WHITE)
    for i in range(5):
        cx = x + w // 4 + 8 + i * (w // 2 - 16) // 5
        cv.rect(cx, base_y - h // 5, 5, h // 5, BLUE)
    cv.rect(x + w // 5, base_y, 3 * w // 5, 5, INK)


def draw_chip(cv, x, y, w, h):
    """AI chip with pins, capitol dome behind it."""
    cv.rect(x, y, w, h, DARK)
    # capitol dome, small, top centre
    cv.ellipse(x + w // 2, y + h // 4, w // 6, h // 8, BLUE)
    cv.rect(x + w // 2 - 2, y + h // 4 - h // 8 - 6, 4, 8, BLUE)
    cv.rect(x + w // 3, y + h // 4 + h // 8, w // 3, 3, WHITE)
    # chip body
    cx0, cy0 = x + w // 4, y + h // 2
    cw, ch = w // 2, h // 3
    cv.rect(cx0, cy0, cw, ch, GREEN)
    cv.rect(cx0 + 6, cy0 + 6, cw - 12, ch - 12, INK)
    cv.text(cx0 + cw // 2 - 12, cy0 + ch // 2 - 11, "AI", 3, GOLD)
    # pins on all four sides
    for i in range(4):
        px = cx0 + 8 + i * (cw - 16) // 3
        cv.rect(px, cy0 - 8, 4, 8, GOLD)
        cv.rect(px, cy0 + ch, 4, 8, GOLD)
        py = cy0 + 8 + i * (ch - 16) // 3
        cv.rect(cx0 - 8, py, 8, 4, GOLD)
        cv.rect(cx0 + cw, py, 8, 4, GOLD)


def draw_globe(cv, cx, cy, r):
    cv.circle(cx, cy, r, SEA)
    cv.ellipse(cx - r // 3, cy - r // 4, r // 3, r // 4, GREEN)
    cv.ellipse(cx + r // 3, cy + r // 6, r // 4, r // 5, GREEN)
    cv.ellipse(cx + r // 5, cy - r // 2, r // 5, r // 6, GREEN)
    for dy in (-r // 2, 0, r // 2):
        half = int((max(0, r * r - dy * dy)) ** 0.5)
        cv.hline(cx - half, cx + half, cy + dy, WHITE)
    cv.circle(cx, cy, r, INK, fill=False)


# ---------------------------------------------------------------- stories
STORIES = [
    dict(tag="STRAIT OF HORMUZ  *  WAR IN THE GULF",
         stag="HORMUZ  *  WAR",
         head="TANKERS UNDER FIRE",
         head2="IN THE GULF",
         body="Iran keeps striking oil tankers in the Strait of Hormuz "
              "into December as Houthis hit Saudi energy sites; Brent "
              "crude holds near $93 as the war with Iran grinds on.",
         art="tanker"),
    dict(tag="MARKETS  *  CRYPTO",
         stag="MARKETS  *  CRYPTO",
         head="BITCOIN SINKS TO",
         head2="TWO-YEAR LOW",
         body="Bitcoin falls 9% overnight, then 2.5% to $52,358 on "
              "Friday, its lowest in two years, as Asian shares rise "
              "on a tech rally.",
         art="bitcoin"),
    dict(tag="NEW DELHI  *  DEMOCRACY",
         stag="NEW DELHI",
         head="INDIA PASSES",
         head2="WOMEN'S RESERVATION",
         body="Parliament passes the women's reservation and "
              "delimitation bills in both houses, clearing the way for "
              "reserved seats for women.",
         art="parliament"),
    dict(tag="WASHINGTON  *  TECH",
         stag="WASHINGTON  *  TECH",
         head="SENATE GRILLS",
         head2="NVIDIA CHIEF",
         body="Jensen Huang faces three hours of Senate questions over "
              "how advanced AI chips reached China despite US export "
              "controls.",
         art="chip"),
]

TICKER = ("ALSO TODAY:  RUPIAH RECORD LOW  *  IVF GIANT HACKED  *  "
          "UN SEEKS $2.8BN")
FOOTER = "SOURCES: REUTERS - BBC - AP - 4 DEC 2026"


def art_box(cv, kind, x, y, w, h):
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x, y, w, 3, RED)
    if kind == "tanker":
        draw_tanker(cv, x + 4, y + 4, w - 8, h - 8)
    elif kind == "bitcoin":
        draw_bitcoin(cv, x + 4, y + 4, w - 8, h - 8)
    elif kind == "parliament":
        draw_parliament(cv, x + 4, y + 4, w - 8, h - 8)
    elif kind == "chip":
        draw_chip(cv, x + 4, y + 4, w - 8, h - 8)


def story_block(cv, st, x, y, w, h, head_scale=2, body_scale=2):
    cv.rect(x, y, w, h, PAPER)
    cv.rect(x, y, w, 2, INK)
    cv.text(x + 10, y + 10, st["tag"], 2, RED)
    art_h = int(h * 0.42)
    art_box(cv, st["art"], x + 10, y + 34, w - 20, art_h)
    hy = y + 34 + art_h + 14
    cv.text(x + 10, hy, st["head"], head_scale, INK)
    cv.text(x + 10, hy + 9 * head_scale + 4, st["head2"], head_scale, INK)
    by = hy + 2 * (9 * head_scale + 4) + 10
    cv.para(x + 10, by, w - 20, st["body"], body_scale, INK)


def masthead(cv):
    cv.text_center(28, "THE WORLD IN ONE DAY", 6, INK)
    cv.text_center(96, "FOUR STORIES THAT MATTERED - AS REPORTED FRIDAY",
                   2, GREY)
    cv.rect(36, 128, W - 72, 3, INK)
    cv.rect(36, 136, W - 72, 1, INK)


def date_bar(cv, y, h=64):
    cv.rect(0, y, W, h, INK)
    cv.text_center(y + (h - 35) // 2, "FRIDAY 4 DECEMBER 2026", 5, WHITE)


# ------------------------------------------------------------ composition A
def compose_a(cv):
    masthead(cv)
    date_bar(cv, 148)
    lead = STORIES[0]
    y0 = 228
    cv.rect(36, y0, W - 72, 300, PAPER)
    cv.rect(36, y0, W - 72, 2, INK)
    cv.text(52, y0 + 12, lead["tag"], 2, RED)
    art_box(cv, "tanker", 52, y0 + 40, 360, 210)
    cv.text(440, y0 + 48, lead["head"], 4, INK)
    cv.text(440, y0 + 48 + 40, lead["head2"], 4, INK)
    cv.para(440, y0 + 140, W - 440 - 52, lead["body"], 2, INK)
    cv.text(440, y0 + 232, "BRENT CRUDE $93.13 A BARREL - FRIDAY", 2, GREY)
    cv.text(440, y0 + 258, "TANKER ATTACKS CONTINUE INTO DECEMBER", 2, GREY)
    y1 = y0 + 316
    col_w = (W - 72 - 2 * 16) // 3
    for i, st in enumerate(STORIES[1:]):
        story_block(cv, st, 36 + i * (col_w + 16), y1, col_w, 380,
                    head_scale=2, body_scale=2)
    ty = y1 + 396
    cv.rect(0, ty, W, 44, RED)
    cv.text(20, ty + 12, TICKER, 2, WHITE)
    cv.text_center(ty + 56, FOOTER, 2, GREY)


# ------------------------------------------------------------ composition B
def compose_b(cv):
    cv.rect(0, 0, W, H, NAVY)
    cv.text_center(24, "THE WORLD TODAY", 6, GOLD)
    cv.rect(0, 108, W, 60, GOLD)
    cv.text_center(124, "FRIDAY 4 DECEMBER 2026", 4, INK)
    draw_globe(cv, W // 2, 470, 170)
    cv.text_center(700, "FOUR STORIES - ONE DAY", 3, WHITE)
    panels = [
        (36, 196, STORIES[0]),
        (W - 36 - 300, 196, STORIES[1]),
        (36, 748, STORIES[2]),
        (W - 36 - 300, 748, STORIES[3]),
    ]
    for x, y, st in panels:
        cv.rect(x, y, 300, 240, PAPER)
        cv.rect(x, y, 300, 2, RED)
        cv.text(x + 10, y + 10, st["stag"], 2, RED)
        art_box(cv, st["art"], x + 10, y + 34, 280, 84)
        cv.text(x + 10, y + 132, st["head"], 2, INK)
        cv.text(x + 10, y + 152, st["head2"], 2, INK)
        cv.para(x + 10, y + 178, 280, st["body"], 1, INK)
    cv.rect(0, 1000, W, 24, INK)
    cv.text_center(1004, FOOTER, 1, WHITE)


# ------------------------------------------------------------ composition C
def compose_c(cv):
    cv.rect(0, 0, W, 150, INK)
    cv.text_center(22, "THE WORLD IN ONE DAY", 5, WHITE)
    cv.text_center(86, "FRIDAY 4 DECEMBER 2026", 4, GOLD)
    y = 170
    band_h = 190
    for i, st in enumerate(STORIES):
        bg = PAPER if i % 2 == 0 else LIGHT
        cv.rect(0, y, W, band_h, bg)
        cv.rect(0, y, W, 2, INK)
        art_box(cv, st["art"], 24, y + 20, 260, band_h - 40)
        cv.text(310, y + 18, st["tag"], 2, RED)
        cv.text(310, y + 44, st["head"], 4, INK)
        cv.text(310, y + 44 + 40, st["head2"], 4, INK)
        cv.para(310, y + 132, W - 340, st["body"], 2, INK)
        y += band_h + 6
    cv.text_center(y + 8,
                   "MARKETS: BITCOIN $52,358 -9% * BRENT $93.13 * "
                   "RUPIAH RECORD LOW 18,437", 2, RED)
    cv.text_center(y + 34, FOOTER, 2, GREY)


# -------------------------------------------------------------------- PNG
def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3])

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    comp = os.environ.get("COMPOSITION", "C").upper()
    cv = Canvas(W, H, PAPER)
    if comp == "B":
        compose_b(cv)
    elif comp == "C":
        compose_c(cv)
    else:
        compose_a(cv)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    print(f"composition {comp}: wrote {path} ({size} bytes)")


if __name__ == "__main__":
    main()
