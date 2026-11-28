#!/usr/bin/env python3
"""Draw the front page of 27 November 2026 as one PNG image.

Everything is drawn from scratch with Pillow: a newspaper masthead, the
lead story about the tanker explosion in the Strait of Hormuz, an oil-price
ticker and six shorter stories in a two-column grid. Running this file
writes entry.png next to it. The output is deterministic: no clock, no
randomness, no network.
"""

import os

from PIL import Image, ImageDraw, ImageFont

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 46
CONTENT_W = PAGE_W - 2 * MARGIN

PAPER = (247, 243, 234)
INK = (26, 26, 26)
SOFT_INK = (74, 68, 58)
CRIMSON = (178, 32, 44)
NAVY = (31, 78, 121)
LEAF = (46, 125, 50)
TILE_BG = (233, 226, 207)
HAIRLINE = (150, 140, 120)

SERIF_DIRS = ("/usr/share/fonts/truetype/dejavu",
               "/usr/share/fonts/truetype/liberation")
SERIF_BOLD_NAMES = ("DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf")
SERIF_NAMES = ("DejaVuSerif.ttf", "LiberationSerif-Regular.ttf")
SANS_BOLD_NAMES = ("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf")
SANS_NAMES = ("DejaVuSans.ttf", "LiberationSans-Regular.ttf")


def pick_font(names, size):
    """Return the first usable TrueType font from the candidate names."""
    for folder in SERIF_DIRS:
        for name in names:
            path = os.path.join(folder, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


def serif_bold(size):
    return pick_font(SERIF_BOLD_NAMES, size)


def serif(size):
    return pick_font(SERIF_NAMES, size)


def sans_bold(size):
    return pick_font(SANS_BOLD_NAMES, size)


def sans(size):
    return pick_font(SANS_NAMES, size)


def wrap_words(canvas, text, font, limit):
    """Greedy word wrap; returns a list of lines that fit inside limit px."""
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if canvas.textlength(trial, font=font) <= limit or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(canvas, x, y, lines, font, fill, leading):
    """Draw stacked lines; returns the y just below the last line."""
    for line in lines:
        canvas.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def draw_centred(canvas, cx, y, text, font, fill):
    """Draw one line centred on cx; returns its pixel width."""
    width = canvas.textlength(text, font=font)
    canvas.text((cx - width / 2, y), text, font=font, fill=fill)
    return width


def fit_centred(canvas, cx, y, text, font_names, start_size, limit, fill):
    """Draw centred text, shrinking the font until it fits inside limit."""
    size = start_size
    while size > 12:
        font = pick_font(font_names, size)
        if canvas.textlength(text, font=font) <= limit:
            break
        size -= 1
    font = pick_font(font_names, size)
    draw_centred(canvas, cx, y, text, font, fill)


def horizontal_rule(canvas, y, weight=2, colour=INK):
    canvas.line([(MARGIN, y), (PAGE_W - MARGIN, y)], fill=colour, width=weight)


class FrontPage:
    """Owns the canvas and paints the page section by section."""

    def __init__(self):
        self.image = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
        self.pen = ImageDraw.Draw(self.image)
        self.y = 0

    def masthead(self):
        self.pen.line([(MARGIN, 22), (PAGE_W - MARGIN, 22)], fill=INK, width=3)
        self.pen.line([(MARGIN, 27), (PAGE_W - MARGIN, 27)], fill=INK, width=1)
        draw_centred(self.pen, PAGE_W // 2, 40, "The World in One Page",
                     serif_bold(60), INK)
        draw_centred(self.pen, PAGE_W // 2, 114,
                     "\u2014  FRIDAY, 27 NOVEMBER 2026  \u2014",
                     sans_bold(22), SOFT_INK)
        horizontal_rule(self.pen, 150, 2)
        self.y = 166

    def lead_story(self):
        pen = self.pen
        pen.text((MARGIN, self.y), "GULF CRISIS  \u00b7  STRAIT OF HORMUZ",
                 font=sans_bold(24), fill=CRIMSON)
        self.y += 36
        headline = "Tanker explodes after hitting mine in Strait of Hormuz"
        lines = wrap_words(pen, headline, serif_bold(54), CONTENT_W)
        self.y = draw_lines(pen, MARGIN, self.y, lines, serif_bold(54),
                            INK, 58)
        self.y += 8
        deck = ("Iran's Guards say a tanker hit a mine on an "
                "'unauthorised' route and caught fire; a second turned back. "
                "Houthis hit Aramco's Jazan refinery; one worker killed. "
                "Trump says a second US carrier is coming; victory over "
                "Iran is 'at hand'.")
        deck_lines = wrap_words(pen, deck, sans(22), CONTENT_W)
        self.y = draw_lines(pen, MARGIN, self.y, deck_lines, sans(22),
                            INK, 29)
        self.y += 10

    def strait_scene(self):
        """A small drawn scene: a burning tanker in the strait."""
        pen = self.pen
        x0, y0 = MARGIN, self.y
        x1, y1 = PAGE_W - MARGIN, self.y + 88
        pen.rectangle([x0, y0, x1, y1], fill=(213, 225, 231))
        pen.rectangle([x0, y0 + 58, x1, y1], fill=(36, 82, 110))
        pen.rectangle([x0, y0 + 58, x1, y0 + 62], fill=(210, 224, 232))
        # distant headland
        pen.polygon([(x0, y0 + 58), (x0 + 130, y0 + 22), (x0 + 260, y0 + 58)],
                    fill=(122, 138, 130))
        pen.polygon([(x1 - 250, y0 + 58), (x1 - 130, y0 + 30),
                     (x1, y0 + 58)], fill=(122, 138, 130))
        # hull
        hull = [(x0 + 300, y0 + 62), (x0 + 700, y0 + 62),
                (x0 + 668, y0 + 88), (x0 + 330, y0 + 88)]
        pen.polygon(hull, fill=(28, 32, 38))
        pen.rectangle([x0 + 308, y0 + 62, x0 + 692, y0 + 68], fill=(178, 32, 44))
        # containers and bridge
        for i, colour in enumerate(((198, 74, 40), (52, 96, 140),
                                    (198, 74, 40), (224, 178, 70))):
            cx = x0 + 340 + i * 62
            pen.rectangle([cx, y0 + 34, cx + 54, y0 + 62], fill=colour)
        pen.rectangle([x0 + 620, y0 + 26, x0 + 672, y0 + 62],
                      fill=(240, 238, 230))
        pen.rectangle([x0 + 628, y0 + 34, x0 + 664, y0 + 42], fill=NAVY)
        # flames above the midship containers
        for fx, fh in ((430, 34), (470, 46), (512, 30)):
            pen.polygon([(x0 + fx - 16, y0 + 36), (x0 + fx, y0 + 36 - fh),
                         (x0 + fx + 16, y0 + 36)], fill=(226, 88, 26))
            pen.polygon([(x0 + fx - 8, y0 + 36), (x0 + fx, y0 + 36 - fh + 14),
                         (x0 + fx + 8, y0 + 36)], fill=(240, 190, 60))
        # smoke drifting up and right
        for sx, sy, sr in ((500, 12, 12), (528, 2, 15), (560, 8, 11)):
            pen.ellipse([x0 + sx - sr, y0 + sy, x0 + sx + sr, y0 + sy + 2 * sr],
                        fill=(120, 118, 112))
        # a spiked mine floating ahead of the bow
        mx, my = x0 + 760, y0 + 72
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1),
                       (-1, 1), (1, -1)):
            pen.line([(mx, my), (mx + dx * 18, my + dy * 14)],
                     fill=INK, width=3)
        pen.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=INK)
        # wave strokes
        for wx in range(x0 + 40, x1 - 40, 90):
            pen.arc([wx, y0 + 70, wx + 56, y0 + 86], 200, 340,
                    fill=(210, 224, 232), width=2)
        self.y = y1 + 12

    def oil_ticker(self):
        pen = self.pen
        horizontal_rule(pen, self.y, 1, HAIRLINE)
        self.y += 6
        fit_centred(pen, PAGE_W // 2, self.y,
                    "BRENT $97.30  +0.8%    \u00b7    WTI $85.41    \u00b7    "
                    "OIL'S FIRST WEEKLY GAIN IN 4 WEEKS",
                    SANS_BOLD_NAMES, 23, CONTENT_W, LEAF)
        self.y += 30
        horizontal_rule(pen, self.y, 2)
        self.y += 14

    def story_cell(self, x, y, width, story):
        pen = self.pen
        tile = 84
        draw_icon(pen, x, y + 2, tile, story["icon"])
        tx = x + tile + 14
        tw = width - tile - 14
        pen.text((tx, y), story["kicker"], font=sans_bold(16),
                 fill=story["accent"])
        head_lines = wrap_words(pen, story["headline"], sans_bold(26), tw)
        cy = draw_lines(pen, tx, y + 22, head_lines, sans_bold(26), INK, 29)
        body_lines = wrap_words(pen, story["body"], sans(19), tw)
        draw_lines(pen, tx, cy + 2, body_lines[:2], sans(19), INK, 23)

    def story_grid(self, stories):
        gap = 28
        col_w = (CONTENT_W - gap) // 2
        row_h = 132
        top = self.y
        for idx, story in enumerate(stories):
            col = idx % 2
            row = idx // 2
            x = MARGIN + col * (col_w + gap)
            y = top + row * row_h
            self.story_cell(x, y, col_w, story)
        self.y = top + 3 * row_h

    def footer(self):
        horizontal_rule(self.pen, self.y + 8, 1, HAIRLINE)
        draw_centred(self.pen, PAGE_W // 2, self.y + 18,
                     "The day's news, Friday 27 November 2026  \u00b7  "
                     "Drawn from wire reports",
                     sans(17), SOFT_INK)

    def build(self):
        self.masthead()
        self.lead_story()
        self.strait_scene()
        self.oil_ticker()
        self.story_grid(STORIES)
        self.footer()
        return self.image


def draw_icon(pen, x, y, size, kind):
    """A flat pictogram in a beige tile; one small drawing per story."""
    pen.rectangle([x, y, x + size, y + size], fill=TILE_BG,
                  outline=HAIRLINE, width=1)
    cx, cy = x + size // 2, y + size // 2
    if kind == "cloud":
        pen.ellipse([cx - 26, cy - 14, cx + 2, cy + 10], fill=NAVY)
        pen.ellipse([cx - 8, cy - 24, cx + 26, cy + 10], fill=NAVY)
        pen.rectangle([cx - 26, cy - 2, cx + 26, cy + 10], fill=NAVY)
        pen.rectangle([cx - 9, cy + 2, cx + 9, cy + 22], fill=CRIMSON)
        pen.arc([cx - 5, cy - 6, cx + 5, cy + 6], 180, 360, fill=CRIMSON,
                width=3)
        pen.line([(cx - 3, cy + 12), (cx + 3, cy + 12)], fill=PAPER, width=2)
    elif kind == "drone":
        pen.line([(cx - 24, cy - 20), (cx + 24, cy + 20)], fill=INK, width=4)
        pen.line([(cx - 24, cy + 20), (cx + 24, cy - 20)], fill=INK, width=4)
        pen.ellipse([cx - 10, cy - 8, cx + 10, cy + 8], fill=CRIMSON)
        for rx, ry in ((-26, -22), (26, -22), (-26, 22), (26, 22)):
            pen.ellipse([cx + rx - 11, cy + ry - 3, cx + rx + 11, cy + ry + 3],
                        fill=INK)
    elif kind == "brief":
        pen.rectangle([cx - 24, cy - 14, cx + 24, cy + 22], fill=NAVY)
        pen.rectangle([cx - 24, cy - 14, cx + 24, cy - 2], fill=(52, 96, 140))
        pen.rectangle([cx - 6, cy - 20, cx + 6, cy - 12], fill=INK)
        pen.line([(cx - 16, cy + 6), (cx + 16, cy + 6)], fill=PAPER, width=2)
        pen.line([(cx - 16, cy + 13), (cx + 10, cy + 13)], fill=PAPER, width=2)
        pen.ellipse([cx + 12, cy + 14, cx + 26, cy + 28], fill=CRIMSON)
    elif kind == "wheat":
        pen.line([(cx, cy - 26), (cx, cy + 26)], fill=(120, 90, 30), width=3)
        for gy in (-22, -10, 2, 14):
            pen.ellipse([cx - 14, cy + gy, cx - 2, cy + gy + 10],
                        fill=(214, 140, 40))
            pen.ellipse([cx + 2, cy + gy, cx + 14, cy + gy + 10],
                        fill=(224, 164, 60))
        pen.ellipse([cx - 5, cy - 30, cx + 5, cy - 20], fill=(214, 140, 40))
    elif kind == "ballot":
        pen.rectangle([cx - 22, cy - 6, cx + 22, cy + 26], fill=NAVY)
        pen.line([(cx - 12, cy - 6), (cx + 12, cy - 6)], fill=PAPER, width=4)
        pen.line([(cx - 20, cy - 26), (cx - 6, cy - 8), (cx + 20, cy - 24)],
                 fill=LEAF, width=5)
    elif kind == "storm":
        pen.ellipse([cx - 26, cy - 16, cx + 2, cy + 8], fill=NAVY)
        pen.ellipse([cx - 8, cy - 24, cx + 26, cy + 8], fill=NAVY)
        pen.rectangle([cx - 26, cy - 4, cx + 26, cy + 8], fill=NAVY)
        pen.polygon([(cx + 2, cy + 6), (cx - 8, cy + 26), (cx, cy + 26),
                     (cx - 4, cy + 38), (cx + 10, cy + 14), (cx + 2, cy + 14)],
                    fill=(240, 190, 60))


STORIES = [
    {
        "kicker": "CYBER  \u00b7  WASHINGTON",
        "headline": "Hackers breach US Air Force cloud",
        "body": "Cloud One platform breached; tactical and personnel data at risk.",
        "accent": NAVY,
        "icon": "cloud",
    },
    {
        "kicker": "WAR  \u00b7  KYIV",
        "headline": "Russia fires 155 drones at Ukraine",
        "body": "110 downed, 27 sites hit. Zelensky warns of a bigger missile strike.",
        "accent": CRIMSON,
        "icon": "drone",
    },
    {
        "kicker": "TECH  \u00b7  CUPERTINO",
        "headline": "OpenAI countersues Apple",
        "body": "Apple 'stole trade secrets and blocked suppliers', OpenAI claims.",
        "accent": NAVY,
        "icon": "brief",
    },
    {
        "kicker": "HUNGER  \u00b7  ROME",
        "headline": "UN names 16 hunger hotspots",
        "body": "Famine risk in Sudan and South Sudan; aid to worst-hit states cut.",
        "accent": NAVY,
        "icon": "wheat",
    },
    {
        "kicker": "POLITICS  \u00b7  WELLINGTON",
        "headline": "New Zealand vote ends deadlocked",
        "body": "Coalition holds 65 of 130 seats; the 7-seat Opportunity Party decides.",
        "accent": NAVY,
        "icon": "ballot",
    },
    {
        "kicker": "WEATHER  \u00b7  NEW YORK",
        "headline": "Storm cuts power to 724,000 in US",
        "body": "Nor'easter floods Jersey Shore; 400 East Coast flights cancelled.",
        "accent": NAVY,
        "icon": "storm",
    },
]


def main():
    page = FrontPage()
    image = page.build()
    here = os.path.dirname(os.path.abspath(__file__))
    image.save(os.path.join(here, "entry.png"), format="PNG")


if __name__ == "__main__":
    main()
