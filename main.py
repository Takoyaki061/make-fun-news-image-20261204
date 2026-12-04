#!/usr/bin/env python3
"""One-day news image: Friday 4 December 2026, drawn as a 1024x1024 PNG.

Stdlib only (zlib / struct / math / os). The picture is a broadsheet-style
front page: a dark masthead naming the day, then four horizontal bands, one
per story, each with a small flat pictogram on the left and a headline plus
two or three lines of copy on the right. A markets line and a sources line
close the page underneath the bands.

Everything is deterministic: no clock, no randomness, no network, no file
reads beyond the repository itself. Running the program twice writes
byte-identical PNGs. Output goes to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output).

The day's stories, all first reported on 4 December 2026:
  1. War in the Gulf: Iran keeps striking oil tankers in the Strait of
     Hormuz; Houthi attacks hit Saudi energy sites; Brent crude $93.13.
  2. Bitcoin falls to a two-year low: down 9% overnight, then a further
     2.5% to $52,358.
  3. India's parliament passes the women's reservation and delimitation
     bills in both houses.
  4. The US Senate questions Nvidia chief Jensen Huang for three hours
     about advanced AI chips reaching China.
Ticker strip: the rupiah at a record low of 18,437 to the dollar, the
Monash IVF data breach, and the UN's $2.8bn appeal for the Horn of Africa.
"""

import math
import os
import struct
import zlib

PAGE_W = 1024
PAGE_H = 1024

# Palette: newsprint page, ink, and a small set of flat accent colours.
PAGE = (247, 242, 231)      # warm paper
PAGE_ALT = (233, 226, 210)  # slightly darker paper for alternate bands
INK = (17, 17, 17)
CRIMSON = (179, 32, 44)
ROYAL = (31, 78, 140)
GILT = (201, 162, 39)
MUTE = (90, 86, 78)
SNOW = (255, 255, 255)
PALE_SKY = (176, 209, 235)
OCEAN = (46, 111, 173)
LEAF = (46, 125, 62)
MIDNIGHT = (16, 24, 48)
BEIGE = (232, 214, 176)
SLATE = (28, 32, 48)
SAFFRON = (255, 153, 51)
TRICOLOUR_GREEN = (19, 136, 8)

# ------------------------------------------------------------------ 5x7 face
# One glyph = seven row masks, top row first. Bit 4 is the leftmost column,
# bit 0 the rightmost; a set bit paints a pixel. Space is seven zeroes.
# This is a compact hand-drawn 5x7 face, written out as integers.
GLYPHS = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 21, 10),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 6, 8, 16, 31),
    "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 12),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 12, 4, 8),
    ":": (0, 12, 12, 0, 12, 12, 0),
    ";": (0, 12, 12, 0, 12, 4, 8),
    "'": (4, 4, 8, 0, 0, 0, 0),
    "-": (0, 0, 0, 14, 0, 0, 0),
    "!": (4, 4, 4, 4, 4, 0, 4),
    "?": (14, 17, 1, 6, 4, 0, 4),
    "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8),
    "/": (1, 2, 2, 4, 8, 8, 16),
    "&": (12, 18, 20, 8, 21, 18, 13),
    '"': (10, 10, 0, 0, 0, 0, 0),
    "+": (0, 4, 4, 31, 4, 4, 0),
    "%": (25, 26, 2, 4, 8, 11, 19),
    "=": (0, 0, 31, 0, 31, 0, 0),
    "*": (0, 21, 14, 31, 14, 21, 0),
    "#": (10, 10, 31, 10, 31, 10, 10),
    "$": (4, 15, 20, 14, 5, 30, 4),
}

CELL_W = 6   # glyph advance in font units (5 px + 1 px gap)
CELL_H = 7   # glyph height in font units


def measure(text, scale):
    """Pixel width of text at the given scale."""
    return len(text) * CELL_W * scale


def split_lines(text, max_px, scale):
    """Greedy word wrap; each returned line fits inside max_px pixels."""
    out = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if measure(trial, scale) <= max_px or not current:
            current = trial
        else:
            out.append(current)
            current = word
    if current:
        out.append(current)
    return out


# ------------------------------------------------------------- drawing sheet
class Sheet:
    """A flat RGB canvas held as one bytearray, with rect/line/disc/text."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.buf = bytearray(width * height * 3)
        r, g, b = background
        for i in range(0, len(self.buf), 3):
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b

    def dot(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = colour

    def fill(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = colour
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i] = r
                self.buf[i + 1] = g
                self.buf[i + 2] = b

    def rule_h(self, x0, x1, y, colour):
        self.fill(min(x0, x1), y, abs(x1 - x0) + 1, 1, colour)

    def rule_v(self, x, y0, y1, colour):
        self.fill(x, min(y0, y1), 1, abs(y1 - y0) + 1, colour)

    def segment(self, x0, y0, x1, y1, colour):
        """Bresenham line between two points."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, radius, colour, solid=True):
        if radius <= 0:
            return
        if solid:
            for yy in range(cy - radius, cy + radius + 1):
                dy = yy - cy
                if abs(dy) > radius:
                    continue
                dx = int((radius * radius - dy * dy) ** 0.5)
                self.fill(cx - dx, yy, 2 * dx + 1, 1, colour)
        else:
            steps = max(8, int(6.28 * radius))
            for i in range(steps):
                a = 6.2831853 * i / steps
                self.dot(int(cx + radius * math.cos(a)),
                         int(cy + radius * math.sin(a)), colour)

    def oval(self, cx, cy, rx, ry, colour):
        if rx <= 0 or ry <= 0:
            return
        for yy in range(cy - ry, cy + ry + 1):
            t = 1.0 - ((yy - cy) / ry) ** 2
            if t <= 0:
                continue
            dx = int(rx * (t ** 0.5))
            self.fill(cx - dx, yy, 2 * dx + 1, 1, colour)

    def glyph(self, x, y, ch, scale, colour):
        rows = GLYPHS.get(ch, GLYPHS[" "])
        for row in range(CELL_H):
            mask = rows[row]
            for col in range(5):
                if mask & (1 << (4 - col)):
                    self.fill(x + col * scale, y + row * scale,
                              scale, scale, colour)

    def write(self, x, y, text, scale, colour):
        """Draw upper-cased text; returns the x just past the last glyph."""
        pen = x
        for ch in text.upper():
            self.glyph(pen, y, ch, scale, colour)
            pen += CELL_W * scale
        return pen

    def write_centred(self, y, text, scale, colour, left=0, right=None):
        if right is None:
            right = self.width
        w = measure(text, scale)
        self.write(left + (right - left - w) // 2, y, text, scale, colour)

    def paragraph(self, x, y, max_px, text, scale, colour, leading=None):
        if leading is None:
            leading = 9 * scale
        for line in split_lines(text, max_px, scale):
            self.write(x, y, line, scale, colour)
            y += leading
        return y


def rays(sheet, cx, cy, radius, colour, spokes, long_every=2):
    """Radial burst: alternating long and short spokes from a centre."""
    for k in range(spokes):
        ang = k * math.pi * 2 / spokes
        reach = radius if k % long_every == 0 else radius * 2 // 3
        sheet.segment(cx, cy,
                      int(cx + reach * math.cos(ang)),
                      int(cy + reach * math.sin(ang)), colour)
    sheet.disc(cx, cy, max(2, radius // 3), colour)


def starburst(sheet, cx, cy, radius, colour):
    """Five-point star drawn as ten spokes with a filled hub."""
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        reach = radius if k % 2 == 0 else radius // 2
        sheet.segment(cx, cy,
                      int(cx + reach * math.cos(ang)),
                      int(cy + reach * math.sin(ang)), colour)
    sheet.disc(cx, cy, max(1, radius // 3), colour)


# ------------------------------------------------------------- pictograms
def pic_tanker(s, x, y, w, h):
    """Oil tanker crossing a strait, smoke over the funnel, blast at bow."""
    s.fill(x, y, w, h, PALE_SKY)
    s.fill(x, y + 2 * h // 3, w, h // 3, OCEAN)
    # wave zigzags on the water
    for i in range(5):
        wx = x + 6 + i * (w // 5)
        wy = y + 5 * h // 6
        s.segment(wx, wy, wx + w // 10, wy - 6, SNOW)
        s.segment(wx + w // 10, wy - 6, wx + w // 5, wy, SNOW)
    hull_y = y + h // 2
    # hull: a long block with a sloped bow drawn as two segments
    s.fill(x + w // 10, hull_y, 4 * w // 5, h // 6, INK)
    s.segment(x + w // 10, hull_y, x + w // 20, hull_y + h // 6, INK)
    s.segment(x + w // 10, hull_y, x + w // 20, hull_y + h // 6, INK)
    # three coloured containers on deck
    s.fill(x + w // 6, hull_y - h // 5, w // 5, h // 5, CRIMSON)
    s.fill(x + w // 6 + w // 5 + 4, hull_y - h // 5, w // 5, h // 5, GILT)
    s.fill(x + w // 6 + 2 * w // 5 + 8, hull_y - h // 5, w // 5, h // 5,
           ROYAL)
    # bridge tower, red-topped funnel, drifting smoke
    s.fill(x + 3 * w // 4, hull_y - h // 3, w // 8, h // 3, SNOW)
    s.fill(x + 3 * w // 4, hull_y - h // 3, w // 8, 4, CRIMSON)
    s.disc(x + 5 * w // 6, hull_y - h // 3 - 8, 7, MUTE)
    s.disc(x + 5 * w // 6 + 10, hull_y - h // 3 - 14, 5, MUTE)
    # explosion bursts above the bow
    rays(s, x + w // 6, y + h // 4, w // 9, CRIMSON, 16)
    rays(s, x + w // 6, y + h // 4, w // 14, GILT, 16)


def pic_coin(s, x, y, w, h):
    """A gold bitcoin over a falling red chart line.

    The chart is painted first so the coin sits on top of it: in the
    first render the red line struck straight through the B, which made
    the letter hard to read at a glance.
    """
    s.fill(x, y, w, h, PAGE_ALT)
    # chart falls from top-left to bottom-right, with an arrowhead
    px = (x + 8, x + w // 3, x + 2 * w // 3, x + w - 8)
    py = (y + 12, y + h // 4, y + h // 2, y + h - 14)
    for i in range(3):
        s.segment(px[i], py[i], px[i + 1], py[i + 1], CRIMSON)
        s.segment(px[i], py[i] + 2, px[i + 1], py[i + 1] + 2, CRIMSON)
    s.segment(px[3], py[3], px[3] - 12, py[3] - 2, CRIMSON)
    s.segment(px[3], py[3], px[3] - 2, py[3] - 12, CRIMSON)
    # coin on top of the chart, B clear of the line
    cx, cy = x + w // 2, y + h // 2 - 6
    r = min(w, h) // 3
    s.disc(cx, cy, r, GILT)
    s.disc(cx, cy, r, INK, solid=False)
    s.write(cx - 15, cy - 21, "B", 6, INK)


def pic_parliament(s, x, y, w, h):
    """Parliament building: dome, colonnade, tricolour flag on a pole."""
    s.fill(x, y, w, h, BEIGE)
    base_y = y + 4 * h // 5
    # flag pole with saffron / white / green stripes
    fx = x + w // 10
    s.rule_v(fx, y + h // 8, base_y, INK)
    s.fill(fx + 2, y + h // 8, w // 5, h // 16, SAFFRON)
    s.fill(fx + 2, y + h // 8 + h // 16, w // 5, h // 16, SNOW)
    s.fill(fx + 2, y + h // 8 + h // 8, w // 5, h // 16, TRICOLOUR_GREEN)
    # dome with a small spire and gold finial
    s.oval(x + w // 2, base_y - h // 5, w // 5, h // 4, ROYAL)
    s.fill(x + w // 2 - 3, base_y - h // 5 - h // 4 - 8, 6, 10, ROYAL)
    s.disc(x + w // 2, base_y - h // 5 - h // 4 - 10, 4, GILT)
    # colonnade: white hall with five blue pillars, dark plinth
    s.fill(x + w // 4, base_y - h // 5, w // 2, h // 5, SNOW)
    for i in range(5):
        col_x = x + w // 4 + 8 + i * (w // 2 - 16) // 5
        s.fill(col_x, base_y - h // 5, 5, h // 5, ROYAL)
    s.fill(x + w // 5, base_y, 3 * w // 5, 5, INK)


def pic_chip(s, x, y, w, h):
    """An AI chip with gold pins, a small capitol dome above it."""
    s.fill(x, y, w, h, SLATE)
    # capitol dome, small, centred near the top
    s.oval(x + w // 2, y + h // 4, w // 6, h // 8, ROYAL)
    s.fill(x + w // 2 - 2, y + h // 4 - h // 8 - 6, 4, 8, ROYAL)
    s.fill(x + w // 3, y + h // 4 + h // 8, w // 3, 3, SNOW)
    # chip body: green slab, dark inner square, gold AI mark
    cx0, cy0 = x + w // 4, y + h // 2
    cw, ch = w // 2, h // 3
    s.fill(cx0, cy0, cw, ch, LEAF)
    s.fill(cx0 + 6, cy0 + 6, cw - 12, ch - 12, INK)
    s.write(cx0 + cw // 2 - 12, cy0 + ch // 2 - 11, "AI", 3, GILT)
    # pins on all four sides
    for i in range(4):
        px = cx0 + 8 + i * (cw - 16) // 3
        s.fill(px, cy0 - 8, 4, 8, GILT)
        s.fill(px, cy0 + ch, 4, 8, GILT)
        py = cy0 + 8 + i * (ch - 16) // 3
        s.fill(cx0 - 8, py, 8, 4, GILT)
        s.fill(cx0 + cw, py, 8, 4, GILT)


PICTOGRAMS = {
    "tanker": pic_tanker,
    "coin": pic_coin,
    "parliament": pic_parliament,
    "chip": pic_chip,
}

# ------------------------------------------------------------------- stories
# Each story: (kicker, headline line 1, headline line 2, body, pictogram).
STORIES = [
    ("STRAIT OF HORMUZ  *  WAR IN THE GULF",
     "TANKERS UNDER FIRE",
     "IN THE GULF",
     "Iran keeps hitting oil tankers in the Strait of Hormuz into "
     "December while Houthi attacks strike Saudi energy sites; Brent "
     "crude holds near $93 a barrel.",
     "tanker"),
    ("MARKETS  *  CRYPTO",
     "BITCOIN SINKS TO",
     "TWO-YEAR LOW",
     "Bitcoin drops 9% overnight, then falls a further 2.5% to $52,358 "
     "on Friday, its lowest price in two years, even as Asian shares "
     "climb on a tech rally.",
     "coin"),
    ("NEW DELHI  *  DEMOCRACY",
     "INDIA PASSES",
     "WOMEN'S RESERVATION",
     "Parliament passes the women's reservation and delimitation bills "
     "in both houses, opening the way for seats reserved for women.",
     "parliament"),
    ("WASHINGTON  *  TECH",
     "SENATE GRILLS",
     "NVIDIA CHIEF",
     "Jensen Huang faces three hours of Senate questions on how "
     "advanced AI chips reached China in spite of US export controls.",
     "chip"),
]

MARKETS_LINE = ("MARKETS: BITCOIN $52,358 -9%  *  BRENT $93.13  *  "
                "RUPIAH RECORD LOW 18,437")
TICKER_LINE = ("ALSO TODAY: MONASH IVF BREACH  *  UN SEEKS $2.8BN "
               "FOR HORN OF AFRICA")
SOURCES_LINE = "SOURCES: REUTERS - BBC - AP - 4 DEC 2026"


def picture_frame(s, kind, x, y, w, h):
    """Pictogram inside a paper frame topped with a thin red rule."""
    s.fill(x, y, w, h, PAGE_ALT)
    s.fill(x, y, w, 3, CRIMSON)
    PICTOGRAMS[kind](s, x + 4, y + 4, w - 8, h - 8)


def story_band(s, story, x, y, w, h):
    tag, head1, head2, body, art = story
    band_bg = PAGE if (y // 196) % 2 == 0 else PAGE_ALT
    s.fill(x, y, w, h, band_bg)
    s.fill(x, y, w, 2, INK)
    picture_frame(s, art, 24, y + 20, 260, h - 40)
    s.write(310, y + 18, tag, 2, CRIMSON)
    s.write(310, y + 44, head1, 4, INK)
    s.write(310, y + 84, head2, 4, INK)
    s.paragraph(310, y + 132, PAGE_W - 340, body, 2, INK)


def build_page():
    s = Sheet(PAGE_W, PAGE_H, PAGE)
    # Masthead: dark band, paper title, gold date line.
    s.fill(0, 0, PAGE_W, 150, INK)
    s.write_centred(22, "THE WORLD IN ONE DAY", 5, SNOW)
    s.write_centred(86, "FRIDAY 4 DECEMBER 2026", 4, GILT)
    # Four story bands, alternating paper tones.
    y = 170
    band_h = 190
    for story in STORIES:
        story_band(s, story, 0, y, PAGE_W, band_h)
        y += band_h + 6
    # Markets line, ticker line, sources line under the bands.
    s.write_centred(y + 6, MARKETS_LINE, 2, CRIMSON)
    s.write_centred(y + 30, TICKER_LINE, 2, INK)
    s.write_centred(y + 54, SOURCES_LINE, 2, MUTE)
    return s


# ---------------------------------------------------------------------- PNG
def png_bytes(sheet):
    raw = bytearray()
    for yy in range(sheet.height):
        raw.append(0)  # filter: none
        raw.extend(sheet.buf[yy * sheet.width * 3:(yy + 1) * sheet.width * 3])

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", sheet.width, sheet.height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    sheet = build_page()
    data = png_bytes(sheet)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
