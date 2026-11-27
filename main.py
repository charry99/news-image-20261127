#!/usr/bin/env python3
"""The World Today — Friday 27 November 2026.

Draws a broadsheet front page summing up the world's news of Friday
27 November 2026 and writes it to /output/entry.png (or to
$MAKEFUN_OUTPUT_DIR/entry.png outside the grader's container).

Fully deterministic: fixed content, no randomness, no timestamps,
no network. Two runs write byte-identical output.

Requires Pillow (PIL) and the DejaVu font family. If the fonts are
missing it falls back to Pillow's built-in bitmap font so the program
never crashes on a bare image.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

PAPER = (247, 242, 231)
INK = (18, 18, 18)
RED = (178, 24, 24)
GREY = (84, 78, 70)
RULE = (40, 40, 40)
GOLD = (150, 108, 20)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, max_w, fill=INK, leading=1.22):
    lines = wrap(draw, text, fnt, max_w)
    lh = int(fnt.size * leading) if hasattr(fnt, "size") else 14
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def centered(draw, cx, y, text, fnt, fill=INK):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + (fnt.size if hasattr(fnt, "size") else 12)


# ---------------------------------------------------------------- icons

def drone(d, cx, cy, s=1.0, col=INK):
    """Simple quadcopter drone silhouette."""
    body_w, body_h = 46 * s, 12 * s
    d.rounded_rectangle([int(cx - body_w / 2), int(cy - body_h / 2),
                         int(cx + body_w / 2), int(cy + body_h / 2)], radius=3, fill=col)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ex, ey = cx + dx * 34 * s, cy + dy * 16 * s
        d.line([(cx + dx * 10 * s, cy + dy * 3 * s), (ex, ey)], fill=col, width=max(2, int(3 * s)))
        d.line([(ex - 16 * s, ey - 3 * s), (ex + 16 * s, ey - 3 * s)], fill=col, width=max(2, int(3 * s)))
    d.ellipse([cx - 6 * s, cy + 2 * s, cx + 6 * s, cy + 12 * s], fill=RED)


def oil_barrel(d, x, y, w=34, h=46):
    d.rounded_rectangle([x, y, x + w, y + h], radius=5, outline=INK, width=3)
    for frac in (0.25, 0.5, 0.75):
        yy = y + h * frac
        d.line([(x + 2, yy), (x + w - 2, yy)], fill=INK, width=2)
    # rising arrow
    d.line([(x + w + 4, y + h - 2), (x + w + 30, y + 4)], fill=RED, width=4)
    d.polygon([(x + w + 30, y + 2), (x + w + 18, y + 4), (x + w + 28, y + 14)], fill=RED)


def storm_cloud(d, x, y, s=1.0):
    d.ellipse([x, y, x + 44 * s, y + 26 * s], fill=GREY)
    d.ellipse([x + 26 * s, y - 10 * s, x + 74 * s, y + 24 * s], fill=GREY)
    d.ellipse([x + 52 * s, y, x + 92 * s, y + 26 * s], fill=GREY)
    for i in range(5):
        rx = x + 10 * s + i * 18 * s
        d.line([(rx, y + 30 * s), (rx - 7 * s, y + 48 * s)], fill=(60, 90, 150), width=max(2, int(3 * s)))
    # lightning
    d.polygon([(x + 44 * s, y + 26 * s), (x + 34 * s, y + 50 * s), (x + 46 * s, y + 50 * s),
               (x + 38 * s, y + 70 * s), (x + 58 * s, y + 42 * s), (x + 46 * s, y + 42 * s)], fill=GOLD)


def ballot_box(d, x, y, w=52, h=34):
    d.rectangle([x, y, x + w, y + h], outline=INK, width=3)
    d.line([(x + 8, y + 8), (x + w - 8, y + 8)], fill=INK, width=3)
    d.rectangle([x + 14, y - 16, x + w - 14, y + 4], outline=INK, width=2, fill=PAPER)
    d.line([(x + 20, y - 12), (x + w - 20, y - 12)], fill=GREY, width=2)
    d.line([(x + 20, y - 6), (x + w - 24, y - 6)], fill=GREY, width=2)


def virus(d, cx, cy, r=18):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    import math
    for k in range(8):
        a = k * math.pi / 4
        x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        x2, y2 = cx + (r + 9) * math.cos(a), cy + (r + 9) * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=RED, width=3)
        d.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], fill=RED)


def price_tag(d, x, y, w=58, h=32):
    d.polygon([(x, y), (x + w - 14, y), (x + w, y + h / 2), (x + w - 14, y + h), (x, y + h)],
              outline=INK, width=3, fill=PAPER)
    d.ellipse([x + 6, y + h / 2 - 4, x + 14, y + h / 2 + 4], outline=INK, width=2)
    d.line([(x + 22, y + h / 2), (x + w - 20, y + h / 2)], fill=RED, width=3)


def chip(d, x, y, s=34):
    d.rectangle([x, y, x + s, y + s], outline=INK, width=3)
    d.rectangle([x + 8, y + 8, x + s - 8, y + s - 8], outline=GREY, width=2)
    for i in range(4):
        p = x + 6 + i * 8
        d.line([(p, y - 8), (p, y)], fill=INK, width=2)
        d.line([(p, y + s), (p, y + s + 8)], fill=INK, width=2)
        p = y + 6 + i * 8
        d.line([(x - 8, p), (x, p)], fill=INK, width=2)
        d.line([(x + s, p), (x + s + 8, p)], fill=INK, width=2)


# ---------------------------------------------------------------- page

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    masthead = font(SERIF_BOLD, 50)
    dateline = font(SANS_BOLD, 21)
    kicker = font(SANS_BOLD, 17)
    lead_head = font(SERIF_BOLD, 34)
    lead_deck = font(SERIF, 17)
    head = font(SERIF_BOLD, 20)
    body = font(SERIF, 13)
    small = font(SANS, 13.5)
    ticker_f = font(SANS_BOLD, 14.5)

    M = 40  # margin
    # ---- masthead
    rule(d, M, W - M, 20, width=4)
    centered(d, W / 2, 28, "THE WORLD TODAY", masthead)
    y = 88
    centered(d, W / 2, y, "FRIDAY 27 NOVEMBER 2026", dateline, fill=RED)
    y += 27
    centered(d, W / 2, y, "The day's world news, summed up in one page", font(SERIF, 17), fill=GREY)
    y += 26
    rule(d, M, W - M, y, width=2)
    rule(d, M, W - M, y + 5, width=5)
    y += 20

    # ---- lead story
    d.text((M, y), "BREAKING — UKRAINE", font=kicker, fill=RED)
    y += 26
    y = text_block(d, M, y, "Russia unleashes 155 drones on Ukraine in one night", lead_head, W - 2 * M)
    y += 4
    lead_text = ("Air defences downed 110 of the drones — 83 of them jet-powered Shaheds — but strikes "
                 "hit 27 locations and killed a man in Zaporizhzhia. Zelenskyy warns Russia is preparing "
                 "a new mass strike and that Black Sea food exports are threatened \"from Algeria to India\". "
                 "Trump says Putin \"would like to make a deal\" to end the war.")
    lead_w = W - 2 * M - 250
    ly = text_block(d, M, y, lead_text, lead_deck, lead_w)
    # drone art panel on the right of the lead
    px0, py0 = W - M - 235, y - 4
    d.rectangle([px0, py0, W - M, py0 + 150], outline=RULE, width=2)
    drone(d, px0 + 70, py0 + 55, 1.15)
    drone(d, px0 + 165, py0 + 40, 0.8)
    drone(d, px0 + 150, py0 + 105, 0.95)
    d.text((px0 + 10, py0 + 124), "155 drones · 110 downed", font=small, fill=GREY)
    y = max(ly, py0 + 150) + 10
    rule(d, M, W - M, y, width=2)
    y += 14

    # ---- three-column story grid
    col_w = (W - 2 * M - 2 * 24) / 3
    cols = [
        [
            ("MIDDLE EAST", "Houthis hit Saudi refinery; 50 targets struck back",
             "A Houthi strike on Saudi Aramco's Jazan refinery killed one Nepali worker. The coalition "
             "hit 50 targets in Sanaa, Hodeidah and Saada; two missiles were intercepted over Riyadh. "
             "Israeli strikes killed 10 in Gaza, including a senior Hamas official.", None),
            ("UNITED STATES", "Thanksgiving storm knocks out power for 900,000",
             "A major storm battered the US over Thanksgiving: 900,000+ lost electricity, 400 flights "
             "cancelled, Macy's parade postponed.", "storm"),
            ("BLACK FRIDAY", "Sales day marred by Lloyds app outage",
             "A Lloyds Banking app outage hit thousands of UK customers mid-Black Friday.", "tag"),
        ],
        [
            ("ENERGY", "Oil near $98 as tanker attacks rattle Hormuz",
             "Brent crude held near $97.71 a barrel — its first weekly gain in four weeks — after "
             "attacks on tankers in the Strait of Hormuz and Saudi energy sites. $100 is within reach; "
             "gold steadied near $3,565.", "barrel"),
            ("NEW ZEALAND", "Election deadlocks parliament — kingmaker decides",
             "Final count: ruling coalition 65 of 130 seats, one short of a majority. The centrist "
             "Opportunity Party (7 seats) becomes kingmaker.", "ballot"),
        ],
        [
            ("HEALTH", "Congo Ebola outbreak passes 12,000 cases",
             "Confirmed infections reached 12,021, with 5,904 deaths.", "virus"),
            ("TECHNOLOGY", "Nvidia Blackwell chips found in Shanghai data centre",
             "The find raises illegal-trade concerns. Trump defended Jensen Huang: "
             "\"everybody's replaceable.\"", "chip"),
            ("WORLD BRIEFS", "Karachi toll 7 · Cairo tanker fire kills 31",
             "Karachi collapse toll 7, 14 missing. Cairo Ring Road tanker fire: 31 dead, 21 injured. "
             "EU leaders failed on the 2028–34 budget after 12 hours; 24 states backed a €45bn Ukraine "
             "loan. Erdogan ratified the Mecca Joint Defence Agreement (Turkey–Pakistan–Saudi Arabia).", None),
        ],
    ]

    icon_draw = {
        "storm": lambda d, x, y: storm_cloud(d, x, y, 0.9),
        "tag": lambda d, x, y: price_tag(d, x, y),
        "barrel": lambda d, x, y: oil_barrel(d, x, y),
        "ballot": lambda d, x, y: ballot_box(d, x, y + 16),
        "virus": lambda d, x, y: virus(d, x + 26, y + 26, 16),
        "chip": lambda d, x, y: chip(d, x + 8, y + 8, 34),
    }

    grid_top = y
    col_bottoms = []
    for ci, stories in enumerate(cols):
        x = M + ci * (col_w + 24)
        cy = grid_top
        for kick, hd, bd, icon in stories:
            d.text((x, cy), kick, font=kicker, fill=RED)
            cy += 21
            cy = text_block(d, x, cy, hd, head, col_w)
            cy += 2
            if icon:
                icon_draw[icon](d, x, cy + 2)
                cy = text_block(d, x + 96, cy, bd, body, col_w - 96)
            else:
                cy = text_block(d, x, cy, bd, body, col_w)
            cy += 4
            rule(d, x, x + col_w, cy, width=1, fill=(170, 162, 148))
            cy += 7
        col_bottoms.append(cy)
        if ci < 2:
            vx = x + col_w + 12
            d.line([(vx, grid_top), (vx, max(col_bottoms))], fill=(170, 162, 148), width=1)

    y = max(col_bottoms) + 6
    rule(d, M, W - M, y, width=2)

    # ---- ticker strip
    ty = max(col_bottoms) + 10
    rule(d, M, W - M, ty, width=4)
    d.text((M, ty + 10), "THE DAY IN NUMBERS", font=kicker, fill=RED)
    ticker = ("155 drones launched · 110 shot down · 27 locations hit · Brent $97.71 · gold $3,565 · "
              "900,000 without power · 400 flights cancelled · 12,021 Ebola cases · 65 of 130 seats · "
              "50 targets struck · 31 dead in Cairo · 7 dead in Karachi")
    text_block(d, M, ty + 34, ticker, ticker_f, W - 2 * M)

    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG", optimize=False)


if __name__ == "__main__":
    main()
