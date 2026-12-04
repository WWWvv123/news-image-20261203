#!/usr/bin/env python3
"""Draw the front page of 'The World in One Picture' for 3 December 2026.

Classic newspaper front page, 1024x1024, all text drawn by code.
Deterministic: no timestamps, no randomness, no network access.
Run:  python3 tools/make_image.py   (writes entry.png next to the repo root)
"""

import os
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- paths
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_PATH = os.path.join(ROOT, "entry.png")

# ---------------------------------------------------------------- canvas
W, H = 1024, 1024
PAPER = (246, 241, 227)      # newsprint off-white
INK = (17, 17, 17)           # near-black ink
GREY = (90, 86, 76)          # muted grey for kickers and rules
RED = (158, 24, 24)          # restrained accent red for the lead kicker
MARGIN = 38
CONTENT_W = W - 2 * MARGIN

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- helpers
def wrap(draw, text, fnt, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=fnt) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    """Draw wrapped lines starting at (x, y); return y after last line."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centered(draw, text, y, fnt, fill, cx=W // 2):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def rule(draw, y, thickness=2, x0=MARGIN, x1=W - MARGIN, fill=INK):
    draw.rectangle([x0, y, x1, y + thickness - 1], fill=fill)
    return y + thickness


def double_rule(draw, y):
    y = rule(draw, y, 4)
    y = rule(draw, y + 3, 1)
    return y + 3


def fit_font(draw, path, text, start_size, max_width):
    """Largest font size (down from start_size) that fits text in max_width."""
    size = start_size
    while size > 10:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_width:
            return fnt
        size -= 1
    return font(path, 10)


# ---------------------------------------------------------------- content
MASTHEAD = "The World in One Picture"
DATE_LINE = "Thursday 3 December 2026"
TAGLINE = "SIX STORIES  ·  ONE PAGE  ·  THE WORLD, IN BRIEF"

LEAD = {
    "kicker": "LEAD STORY  —  WASHINGTON",
    "headline": "HUANG GRILLED OVER CHINA CHIPS",
    "deck": ("Nvidia chief Jensen Huang faced hours of Senate questions on "
             "whether the firm's chips reached China — and on his affair "
             "with an alleged Chinese spy. Senators of both parties "
             "demanded answers on national security."),
    "source": "REUTERS",
}

STORIES = [
    {
        "num": "2",
        "kicker": "WASHINGTON",
        "headline": "Senate votes to\nfree Epstein files",
        "deck": ("The Senate voted unanimously to force the Justice "
                 "Department to release the remaining Epstein files. "
                 "The bill now goes to President Trump."),
        "source": "REUTERS",
    },
    {
        "num": "3",
        "kicker": "KYIV",
        "headline": "Mall strike\nkills four",
        "deck": ("A Russian strike hit a shopping centre in Kyiv's "
                 "Obolon district, killing at least four people, "
                 "the city's mayor said."),
        "source": "REUTERS",
    },
    {
        "num": "4",
        "kicker": "MARKETS",
        "headline": "Bitcoin tumbles\n14% on warning",
        "deck": ("Bitcoin fell sharply after the NSA and big tech firms "
                 "warned that AI advances threaten encryption. The "
                 "crypto market slid below $2 trillion."),
        "source": "REUTERS",
    },
    {
        "num": "5",
        "kicker": "WASHINGTON",
        "headline": "Court leans to\nend rifle bans",
        "deck": ("Supreme Court justices signalled they may strike down "
                 "broad bans on AR-15-style rifles, after hearing "
                 "arguments on Wednesday."),
        "source": "ASSOCIATED PRESS",
    },
    {
        "num": "6",
        "kicker": "KATHMANDU",
        "headline": "Nepal flood toll\nreaches 5,366",
        "deck": ("Nepal confirmed nearly 4,000 people reported missing "
                 "after August's floods are now declared dead, lifting "
                 "the disaster's toll to 5,366."),
        "source": "NEPAL DISASTER AUTHORITY",
    },
]

MARKETS = [
    ("Bitcoin", "-14%"),
    ("Nasdaq", "+0.3%"),
    ("Dow", "-0.2%"),
    ("S&P 500", "flat"),
]

FOOTER = "Sources: Reuters  ·  Associated Press  ·  Nepal Disaster Authority"
FOOTER2 = "All six stories reported on Thursday 3 December 2026"


# ---------------------------------------------------------------- drawing
def draw_story(draw, story, x, y, col_w, head_size, deck_size, deck_leading):
    """Draw one story block at (x, y); return y after the block."""
    # number badge + kicker
    badge = font(SANS_BOLD, 20)
    draw.ellipse([x, y + 2, x + 30, y + 32], outline=INK, width=2)
    num_w = draw.textlength(story["num"], font=badge)
    draw.text((x + (30 - num_w) / 2, y + 4), story["num"],
              font=badge, fill=INK)
    draw.text((x + 42, y + 6), story["kicker"],
              font=font(SANS_BOLD, 15), fill=RED)
    y += 42
    # headline
    h_font = font(SERIF_BOLD, head_size)
    for line in story["headline"].split("\n"):
        draw.text((x, y), line, font=h_font, fill=INK)
        y += head_size + 7
    y += 3
    # deck
    d_font = font(SERIF, deck_size)
    d_lines = wrap(draw, story["deck"], d_font, col_w)
    y = draw_lines(draw, d_lines, x, y, d_font, INK, deck_leading)
    y += 2
    draw.text((x, y), "— " + story["source"],
              font=font(SANS_BOLD, 13), fill=GREY)
    y += 20
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Outer frame
    draw.rectangle([14, 14, W - 15, H - 15], outline=INK, width=2)

    y = 32

    # --- masthead ------------------------------------------------------
    y = centered(draw, MASTHEAD, y, font(SERIF_BOLD, 54), INK)
    y += 6
    y = centered(draw, DATE_LINE, y, font(SERIF_BOLD, 28), RED)
    y += 7
    y = centered(draw, TAGLINE, y, font(SANS, 15), GREY)
    y += 11
    y = double_rule(draw, y)

    # --- lead story ----------------------------------------------------
    y += 12
    y = centered(draw, LEAD["kicker"], y, font(SANS_BOLD, 16), RED)
    y += 7
    head_font = fit_font(draw, SERIF_BOLD, LEAD["headline"], 48, CONTENT_W)
    w = draw.textlength(LEAD["headline"], font=head_font)
    draw.text(((W - w) / 2, y), LEAD["headline"], font=head_font, fill=INK)
    y += head_font.size + 12
    deck_font = font(SERIF, 20)
    deck_lines = wrap(draw, LEAD["deck"], deck_font, CONTENT_W - 40)
    y = draw_lines(draw, deck_lines, MARGIN + 20, y, deck_font, INK, 27)
    y += 2
    y = centered(draw, "— " + LEAD["source"] + " —", y,
                 font(SANS_BOLD, 14), GREY)
    y += 12
    y = rule(draw, y, 2)

    # --- stories: row 1 = stories 2-4 in three columns -----------------
    y += 14
    row1_top = y
    gap = 24
    col3_w = (CONTENT_W - 2 * gap) // 3
    row1_bottom = row1_top
    for i, story in enumerate(STORIES[:3]):
        x = MARGIN + i * (col3_w + gap)
        bottom = draw_story(draw, story, x, row1_top, col3_w, 26, 17, 22)
        row1_bottom = max(row1_bottom, bottom)
        if i < 2:
            div_x = x + col3_w + gap // 2
            draw.line([div_x, row1_top, div_x, bottom - 6], fill=GREY, width=1)

    y = row1_bottom + 2
    draw.line([MARGIN, y, W - MARGIN, y], fill=GREY, width=1)
    y += 14

    # --- stories: row 2 = stories 5-6 in two columns -------------------
    row2_top = y
    col2_w = (CONTENT_W - gap) // 2
    row2_bottom = row2_top
    for i, story in enumerate(STORIES[3:]):
        x = MARGIN + i * (col2_w + gap)
        bottom = draw_story(draw, story, x, row2_top, col2_w, 28, 18, 23)
        row2_bottom = max(row2_bottom, bottom)
        if i == 0:
            div_x = x + col2_w + gap // 2
            draw.line([div_x, row2_top, div_x, bottom - 6], fill=GREY, width=1)

    y = row2_bottom + 4

    # --- markets strip --------------------------------------------------
    y = rule(draw, y, 2)
    y += 9
    y = centered(draw, "THE MARKETS  —  THURSDAY CLOSE", y,
                 font(SANS_BOLD, 15), INK)
    y += 7
    m_font = font(SANS_BOLD, 18)
    m_font2 = font(SANS, 18)
    parts = []
    for name, val in MARKETS:
        parts.append((name + "  ", m_font2, GREY))
        parts.append((val, m_font, RED if val.startswith("-") else INK))
        parts.append(("      ", m_font2, GREY))
    total_w = sum(draw.textlength(t, font=f) for t, f, _ in parts)
    mx = (W - total_w) / 2
    for text, fnt, fill in parts:
        draw.text((mx, y), text, font=fnt, fill=fill)
        mx += draw.textlength(text, font=fnt)
    y += 28

    # --- footer ----------------------------------------------------------
    y = double_rule(draw, y)
    y += 9
    y = centered(draw, FOOTER, y, font(SANS, 14), GREY)
    y += 3
    y = centered(draw, FOOTER2, y, font(SANS, 14), GREY)

    img.save(OUT_PATH, "PNG", optimize=True)
    print("wrote", OUT_PATH, img.size)


if __name__ == "__main__":
    main()
