#!/usr/bin/env python3
"""Draw the entry image for make.fun news-image-20261127.

A one-page newspaper front page summing up Friday 27 November 2026.
One core takeaway: the Gulf war has become a shipping war -- a tanker
explodes on a mine in the Strait of Hormuz, a second US carrier is on
its way, and Brent crude is near $97. Supporting stories: hackers
breach the US Air Force's Cloud One platform; Russia fires 155 drones
at Ukraine overnight; OpenAI countersues Apple; the UN names 16 hunger
hotspots; New Zealand's election ends deadlocked; a Thanksgiving
nor'easter cuts power to 724,000 Americans.

Local build step only: the graded entrypoint is main.py, which copies
the PNG this script produces. Run:  python3 draw.py
Output: entry.png, 1024x1024, deterministic (no randomness, no time
or date embedded in the file bytes).
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (247, 243, 232)      # warm newsprint
INK = (24, 24, 24)           # near-black
FAINT = (96, 90, 76)         # captions and footer
RED = (178, 34, 28)          # lead kicker and war labels
BLUE = (30, 74, 116)         # section labels
AMBER = (208, 84, 18)        # flame and warning
GREEN = (40, 120, 60)        # market rise
TILE = (235, 227, 206)       # pictogram tile
TILE_EDGE = (214, 203, 176)  # tile border

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_font(draw, path, text, start, max_width, floor=30):
    """Largest size at or below start whose text fits max_width."""
    size = start
    while size > floor:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_width:
            return fnt
        size -= 2
    return font(path, floor)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns lines that fit max_width."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def centred(draw, cx, y, text, fnt, fill=INK):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text,
              font=fnt, fill=fill)


def hline(draw, x0, x1, y, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# --- pictograms, each drawn inside a 64x64 tile at (x, y) ---------------

def tile(d, x, y):
    d.rectangle([x, y, x + 63, y + 63], fill=TILE, outline=TILE_EDGE)


def icon_tanker(d, x, y):
    tile(d, x, y)
    # hull
    d.polygon([(x + 8, y + 38), (x + 56, y + 38), (x + 50, y + 52),
               (x + 14, y + 52)], fill=INK)
    # deck tanks
    d.rectangle([x + 16, y + 30, x + 26, y + 38], fill=RED)
    d.rectangle([x + 30, y + 30, x + 40, y + 38], fill=RED)
    # funnel
    d.rectangle([x + 44, y + 24, x + 50, y + 38], fill=AMBER)
    # flame above the hull
    d.polygon([(x + 28, y + 26), (x + 34, y + 12), (x + 38, y + 24),
               (x + 44, y + 10), (x + 42, y + 28)], fill=AMBER)
    # water line
    d.line([(x + 6, y + 57), (x + 58, y + 57)], fill=BLUE, width=2)


def icon_cloud_lock(d, x, y):
    tile(d, x, y)
    # cloud
    d.ellipse([x + 12, y + 16, x + 32, y + 34], fill=BLUE)
    d.ellipse([x + 26, y + 12, x + 46, y + 32], fill=BLUE)
    d.ellipse([x + 36, y + 18, x + 54, y + 34], fill=BLUE)
    d.rectangle([x + 12, y + 26, x + 54, y + 34], fill=BLUE)
    # padlock hanging below the cloud
    d.rectangle([x + 26, y + 36, x + 38, y + 52], fill=RED)
    d.arc([x + 28, y + 28, x + 36, y + 40], 180, 360, fill=RED, width=3)
    d.ellipse([x + 30, y + 41, x + 34, y + 45], fill=PAPER)


def icon_drone(d, x, y):
    tile(d, x, y)
    # four arms from a round body
    cx, cy = x + 32, y + 32
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.line([(cx, cy), (cx + dx * 16, cy + dy * 16)], fill=INK, width=3)
    for px, py in ((x + 14, y + 14), (x + 50, y + 14),
                   (x + 14, y + 50), (x + 50, y + 50)):
        d.ellipse([px - 9, py - 3, px + 9, py + 3], fill=RED)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=INK)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=PAPER)


def icon_gavel(d, x, y):
    tile(d, x, y)
    # gavel head, tilted
    d.polygon([(x + 14, y + 16), (x + 34, y + 10), (x + 38, y + 20),
               (x + 18, y + 26)], fill=BLUE)
    d.polygon([(x + 18, y + 26), (x + 38, y + 20), (x + 42, y + 30),
               (x + 22, y + 36)], fill=BLUE)
    # handle
    d.line([(x + 28, y + 30), (x + 50, y + 50)], fill=INK, width=5)
    # sound block
    d.rectangle([x + 44, y + 50, x + 58, y + 56], fill=INK)


def icon_wheat(d, x, y):
    tile(d, x, y)
    # stalk
    d.line([(x + 32, y + 58), (x + 32, y + 22)], fill=AMBER, width=3)
    # grains, alternating sides
    for i, side in enumerate((1, -1, 1, -1, 1)):
        gy = y + 16 + i * 8
        gx = x + 32 + side * 7
        d.ellipse([gx - 5, gy - 4, gx + 5, gy + 4], fill=AMBER)
    # leaves at the base
    d.polygon([(x + 32, y + 58), (x + 16, y + 50), (x + 32, y + 48)],
              fill=GREEN)
    d.polygon([(x + 32, y + 58), (x + 48, y + 50), (x + 32, y + 48)],
              fill=GREEN)


def icon_ballot(d, x, y):
    tile(d, x, y)
    # ballot box
    d.rectangle([x + 14, y + 30, x + 50, y + 54], fill=BLUE)
    d.rectangle([x + 26, y + 22, x + 38, y + 30], fill=BLUE)
    # ballot paper going in
    d.rectangle([x + 27, y + 10, x + 37, y + 24], fill=PAPER,
                outline=INK)
    # check mark on the box
    d.line([(x + 20, y + 42), (x + 27, y + 49), (x + 44, y + 34)],
           fill=PAPER, width=4)


def icon_storm(d, x, y):
    tile(d, x, y)
    # cloud
    d.ellipse([x + 12, y + 14, x + 30, y + 30], fill=BLUE)
    d.ellipse([x + 24, y + 10, x + 44, y + 30], fill=BLUE)
    d.ellipse([x + 36, y + 16, x + 52, y + 30], fill=BLUE)
    d.rectangle([x + 12, y + 24, x + 52, y + 30], fill=BLUE)
    # lightning bolt
    d.polygon([(x + 36, y + 32), (x + 28, y + 46), (x + 34, y + 46),
               (x + 28, y + 58), (x + 42, y + 42), (x + 36, y + 42)],
              fill=AMBER)


ICONS = {
    "tanker": icon_tanker,
    "cloud_lock": icon_cloud_lock,
    "drone": icon_drone,
    "gavel": icon_gavel,
    "wheat": icon_wheat,
    "ballot": icon_ballot,
    "storm": icon_storm,
}

STORIES = [
    ("cloud_lock", "CYBER · WASHINGTON", BLUE,
     "Hackers breach US Air Force cloud",
     "Flagship Cloud One platform breached; tactical, personnel and "
     "logistics data at risk."),
    ("drone", "WAR · KYIV", RED,
     "Russia fires 155 drones at Ukraine",
     "110 downed; hits at 27 sites. Zelensky warns a bigger missile "
     "strike is coming."),
    ("gavel", "TECH · CUPERTINO", BLUE,
     "OpenAI countersues Apple",
     "FT: Apple stole trade secrets and blocked hardware suppliers, "
     "OpenAI claims."),
    ("wheat", "HUNGER · ROME", BLUE,
     "UN names 16 hunger hotspots",
     "Famine risk in Sudan and South Sudan; aid to the five worst-hit "
     "states down two-thirds."),
    ("ballot", "POLITICS · WELLINGTON", BLUE,
     "New Zealand vote ends deadlocked",
     "Coalition holds 65 of 130 seats, one short; Opportunity Party, "
     "with 7 seats, decides."),
    ("storm", "WEATHER · NEW YORK", BLUE,
     "Storm cuts power to 724,000 in US",
     "Nor'easter floods Jersey Shore towns; about 400 flights "
     "cancelled on the US East Coast."),
]


def draw_cell(d, x, y, w, story):
    key, kicker, colour, headline, body = story
    ICONS[key](d, x, y + 4)
    tx = x + 78
    tw = w - 78
    d.text((tx, y + 4), kicker, font=font(SANS_BOLD, 14), fill=colour)
    hf = font(SANS_BOLD, 22)
    lines = wrap(d, headline, hf, tw)[:2]
    ly = y + 26
    for line in lines:
        d.text((tx, ly), line, font=hf, fill=INK)
        ly += 28
    bf = font(SANS, 17)
    blines = wrap(d, body, bf, tw)[:2]
    by = ly + 4
    for line in blines:
        d.text((tx, by), line, font=bf, fill=INK)
        by += 22


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 40
    cx = W // 2
    right = W - mx

    hline(d, mx, right, 30, 3)
    hline(d, mx, right, 36, 1)
    mast = fit_font(d, SERIF_BOLD, "The World in One Page", 56, right - mx)
    centred(d, cx, 52, "The World in One Page", mast)
    centred(d, cx, 128, "—  FRIDAY, 27 NOVEMBER 2026  —",
            font(SANS_BOLD, 22), fill=FAINT)
    hline(d, mx, right, 168, 2)

    # Lead story: tanker explodes on a mine in the Strait of Hormuz.
    d.text((mx, 190), "GULF CRISIS · STRAIT OF HORMUZ",
           font=font(SANS_BOLD, 20), fill=RED)
    lead_head = "Tanker explodes in the Strait of Hormuz"
    lead_font = fit_font(d, SANS_BOLD, lead_head, 50, right - mx)
    d.text((mx, 216), lead_head, font=lead_font, fill=INK)
    stand = ("Iran's Guards say a tanker hit a mine on an 'unauthorised' "
             "route and caught fire; a second turned back. Houthis strike "
             "Aramco's Jazan refinery, killing one worker. Trump says a "
             "second US carrier is on its way and victory over Iran is "
             "'at hand'.")
    sf = font(SANS, 22)
    ly = 288
    for line in wrap(d, stand, sf, right - mx - 88):
        d.text((mx, ly), line, font=sf, fill=INK)
        ly += 29
    ICONS["tanker"](d, right - 72, 292)

    # Markets strip: Friday oil, first weekly gain in four weeks.
    hline(d, mx, right, 424, 1)
    centred(d, cx, 436,
            "BRENT $97.30  +0.8%   ·   WTI $85.41   ·   OIL'S FIRST "
            "WEEKLY GAIN IN 4 WEEKS",
            font(SANS_BOLD, 20), fill=GREEN)
    hline(d, mx, right, 468, 1)

    # Grid: 2 columns x 3 rows of stories.
    gx, gy = mx, 486
    col_w = (right - mx - 20) // 2
    row_h, gap = 160, 10
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        draw_cell(d, gx + col * (col_w + 20), gy + row * (row_h + gap),
                  col_w, story)

    # Footer.
    hline(d, mx, right, 988, 1)
    centred(d, cx, 1000,
            "The day's news, Friday 27 November 2026 · Drawn from wire reports",
            font(SANS, 15), fill=FAINT)

    img.save(OUT, format="PNG")
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
