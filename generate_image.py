#!/usr/bin/env python3
"""Generate entry.png: a one-day world-news infographic for Thursday 3 December 2026.

Draws a 1024x1024 newspaper-style front page with Pillow: a header naming the
day, then five story cards (Kyiv, Strait of Hormuz, Washington, markets, Nepal),
each with a flat pictogram, a short headline and a one-line summary, plus a
sources footer. All story text is embedded below as data; the program runs
offline and is deterministic (no randomness, no timestamps), so repeated runs
produce byte-identical PNGs.

Usage: python3 generate_image.py [output-path]   (default: entry.png)
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- data: the day
# Stories were picked from the news reported on Thursday 3 December 2026
# (Reuters, AP, AFP, CNBC, The Hill, Investopedia): the most consequential
# stories of that day across regions and fields, each verified in at least
# two independent reports.

STORIES = [
    {
        "tag": "UKRAINE",
        "color": (193, 39, 45),          # red
        "icon": "burst",
        "headline": "Missile hits Kyiv shopping centre",
        "summary": "A Russian missile hits the Obolon mall, killing at least 4 "
                   "and wounding 26; the city will mourn on Friday.",
    },
    {
        "tag": "MIDDLE EAST",
        "color": (14, 124, 123),         # teal
        "icon": "ship",
        "headline": "Tanker hits mine in Strait of Hormuz",
        "summary": "An oil tanker explodes and catches fire after hitting a sea "
                   "mine while leaving the strait.",
    },
    {
        "tag": "UNITED STATES",
        "color": (90, 140, 40),          # green
        "icon": "chip",
        "headline": "Nvidia chief grilled by US Senate",
        "summary": "Jensen Huang tells senators he believes Nvidia AI chips are "
                   "being smuggled, and apologises for his affairs.",
    },
    {
        "tag": "MARKETS",
        "color": (214, 110, 20),         # amber
        "icon": "coin",
        "headline": "Bitcoin falls to a two-year low",
        "summary": "Bitcoin drops about 14% in a day to near $52,000 after a US "
                   "warning to move to post-quantum encryption.",
    },
    {
        "tag": "NEPAL",
        "color": (45, 106, 159),         # blue
        "icon": "waves",
        "headline": "3,915 flood missing declared dead",
        "summary": "Nepal declares dead the 3,915 people missing since August's "
                   "floods - 3,292 Nepalis and 623 foreigners.",
    },
]

# ---------------------------------------------------------------- palette
W, H = 1024, 1024
PAPER = (251, 248, 241)      # warm off-white
INK = (20, 33, 61)           # navy
CARD = (255, 255, 255)       # card white
CARD_BORDER = (221, 213, 196)
RED = (193, 39, 45)
GOLD = (217, 164, 65)
GREY = (107, 101, 88)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FONT_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
FONT_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def text_width(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def draw_tracked(draw, xy, text, fnt, fill, tracking):
    """Draw text with extra letter spacing (tracking in pixels)."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def fit_font(draw, text, path, start_size, max_width, min_size=24):
    """Largest bold size (<= start_size) at which text fits max_width."""
    size = start_size
    while size > min_size:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_width:
            return fnt
        size -= 1
    return font(path, min_size)


def wrap(draw, text, fnt, max_width, max_lines=2):
    """Greedy word wrap to at most max_lines lines; adds an ellipsis if cut."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if len(lines) < max_lines and cur:
        lines.append(cur)
    if len(lines) == max_lines and cur and lines[-1] != cur:
        # text was cut: trim the last line and add an ellipsis
        last = lines[-1]
        while last and draw.textlength(last + " ...", font=fnt) > max_width:
            last = last.rsplit(" ", 1)[0] if " " in last else ""
        lines[-1] = (last + " ...").strip()
    return lines


# ---------------------------------------------------------------- pictograms
def icon_burst(d, box, color):
    """Explosion burst: a 12-point star in white on the accent square."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pts = []
    for i in range(24):
        ang = math.pi * i / 12
        r = 40 if i % 2 == 0 else 17
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=WHITE)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=color)


def icon_ship(d, box, color):
    """Cargo ship on waves, in white on the accent square."""
    x0, y0, x1, y1 = box
    # containers
    d.rectangle([x0 + 26, y0 + 30, x0 + 46, y0 + 50], fill=WHITE)
    d.rectangle([x0 + 50, y0 + 30, x0 + 70, y0 + 50], fill=WHITE)
    d.rectangle([x0 + 38, y0 + 12, x0 + 58, y0 + 28], fill=WHITE)
    # hull
    d.polygon([(x0 + 16, y0 + 52), (x0 + 92, y0 + 52),
               (x0 + 80, y0 + 72), (x0 + 28, y0 + 72)], fill=WHITE)
    # waves
    for wy in (82, 92):
        d.arc([x0 + 14, y0 + wy - 6, x0 + 44, y0 + wy + 6], 0, 180, fill=WHITE, width=4)
        d.arc([x0 + 58, y0 + wy - 6, x0 + 88, y0 + wy + 6], 0, 180, fill=WHITE, width=4)


def icon_chip(d, box, color):
    """Microchip: square outline, inner square, pins on all sides."""
    x0, y0, x1, y1 = box
    d.rectangle([x0 + 28, y0 + 28, x0 + 80, y0 + 80], outline=WHITE, width=6)
    d.rectangle([x0 + 44, y0 + 44, x0 + 64, y0 + 64], fill=WHITE)
    for p in (38, 54, 70):
        d.line([x0 + p, y0 + 14, x0 + p, y0 + 28], fill=WHITE, width=5)
        d.line([x0 + p, y0 + 80, x0 + p, y0 + 94], fill=WHITE, width=5)
        d.line([x0 + 14, y0 + p, x0 + 28, y0 + p], fill=WHITE, width=5)
        d.line([x0 + 80, y0 + p, x0 + 94, y0 + p], fill=WHITE, width=5)


def icon_coin(d, box, color):
    """Coin with a bold B, in white on the accent square."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], outline=WHITE, width=7)
    fnt = font(FONT_BOLD, 52)
    d.text((cx, cy), "B", font=fnt, fill=WHITE, anchor="mm")


def icon_waves(d, box, color):
    """Flood waves: three smooth sine lines, in white on the accent square."""
    x0, y0, x1, y1 = box
    for row_y in (34, 58, 82):
        pts = [(x0 + 14 + i * 3, y0 + row_y + 6 * math.sin(i * 3 / 11.0))
               for i in range(27)]
        d.line(pts, fill=WHITE, width=5, joint="curve")


ICONS = {
    "burst": icon_burst,
    "ship": icon_ship,
    "chip": icon_chip,
    "coin": icon_coin,
    "waves": icon_waves,
}


# ---------------------------------------------------------------- drawing
def draw_image():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- header band
    d.rectangle([0, 0, W, 150], fill=INK)
    eyebrow = font(FONT_BOLD, 24)
    draw_tracked(d, (36, 26), "THE WORLD IN ONE DAY", eyebrow, GOLD, 4)
    date_font = font(FONT_BOLD, 54)
    d.text((34, 56), "THURSDAY, 3 DECEMBER 2026", font=date_font, fill=WHITE)
    # thin red rule under the header
    d.rectangle([0, 150, W, 156], fill=RED)

    # ---- story cards
    card_y = 168
    card_h = 146
    gap = 12
    text_x = 176
    text_w = 988 - text_x
    for story in STORIES:
        color = story["color"]
        # card body
        d.rectangle([24, card_y, 1000, card_y + card_h], fill=CARD, outline=CARD_BORDER, width=1)
        # left accent bar
        d.rectangle([24, card_y, 34, card_y + card_h], fill=color)
        # icon square
        ix0, iy0 = 48, card_y + 19
        d.rectangle([ix0, iy0, ix0 + 108, iy0 + 108], fill=color)
        ICONS[story["icon"]](d, (ix0, iy0, ix0 + 108, iy0 + 108), color)
        # tag
        tag_font = font(FONT_BOLD, 20)
        d.text((text_x, card_y + 14), story["tag"], font=tag_font, fill=color)
        # headline, shrunk to fit if needed
        head_font = fit_font(d, story["headline"], FONT_BOLD, 36, text_w)
        d.text((text_x, card_y + 42), story["headline"], font=head_font, fill=INK)
        # summary, wrapped to two lines
        sum_font = font(FONT_REG, 24)
        lines = wrap(d, story["summary"], sum_font, text_w, max_lines=2)
        y = card_y + 88
        for line in lines:
            d.text((text_x, y), line, font=sum_font, fill=(43, 43, 43))
            y += 28
        card_y += card_h + gap

    # ---- footer
    foot_font = font(FONT_REG, 20)
    footer = "Sources: Reuters  ·  AP  ·  AFP  ·  CNBC — reports published 3 December 2026"
    fw = d.textlength(footer, font=foot_font)
    d.text(((W - fw) / 2, 978), footer, font=foot_font, fill=GREY)

    return img


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = draw_image()
    img.save(out_path, format="PNG")
    size = os.path.getsize(out_path)
    print(f"wrote {out_path}: {img.size[0]}x{img.size[1]} px, {size} bytes")


if __name__ == "__main__":
    main()
