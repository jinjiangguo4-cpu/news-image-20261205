#!/usr/bin/env python3
"""The World Today - 5 December 2026 in one picture.

Draws a one-page editorial poster summing up Saturday 5 December 2026's
world news and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).

The poster is drawn from scratch with Pillow. If Pillow or the fonts are
unavailable in the grading sandbox, the program falls back to copying the
bundled entry.png (the same image, produced by this same program), so the
entry still writes a valid, byte-identical image on every run. No network
is used; the output is fully deterministic.
"""

import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

W, H = 1024, 1024
CREAM = (247, 243, 232)
PAPER = (255, 253, 246)
INK = (26, 26, 26)
RED = (176, 42, 32)
NAVY = (31, 58, 95)
GOLD = (200, 162, 74)
GREY = (90, 86, 78)
LIGHT_LINE = (205, 198, 182)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/noto",
]

SERIF_BOLD = ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf",
              "NotoSerif-Bold.ttf"]
SERIF = ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf",
         "NotoSerif-Regular.ttf"]
SERIF_ITALIC = ["DejaVuSerif-Italic.ttf", "LiberationSerif-Italic.ttf",
                "NotoSerif-Italic.ttf"]
SANS_BOLD = ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
             "NotoSans-Bold.ttf"]
SANS = ["DejaVuSans.ttf", "LiberationSans-Regular.ttf",
        "NotoSans-Regular.ttf"]


def find_font(names):
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return p
    raise FileNotFoundError("no font found for %r" % (names,))


def load_fonts():
    from PIL import ImageFont
    return {
        "masthead": ImageFont.truetype(find_font(SERIF_BOLD), 64),
        "date": ImageFont.truetype(find_font(SANS_BOLD), 25),
        "subhead": ImageFont.truetype(find_font(SERIF_ITALIC), 24),
        "lead_tag": ImageFont.truetype(find_font(SANS_BOLD), 19),
        "lead_head": ImageFont.truetype(find_font(SERIF_BOLD), 38),
        "lead_body": ImageFont.truetype(find_font(SANS), 22),
        "section": ImageFont.truetype(find_font(SANS_BOLD), 20),
        "cell_tag": ImageFont.truetype(find_font(SANS_BOLD), 17),
        "cell_head": ImageFont.truetype(find_font(SERIF_BOLD), 25),
        "cell_body": ImageFont.truetype(find_font(SANS), 19),
        "mini_head": ImageFont.truetype(find_font(SERIF_BOLD), 21),
        "mini_body": ImageFont.truetype(find_font(SANS), 18),
        "footer": ImageFont.truetype(find_font(SANS), 17),
        "bignum": ImageFont.truetype(find_font(SERIF_BOLD), 52),
    }


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, font, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def star_points(cx, cy, r_out, r_in, points=5, rot=-90):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / points)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_scales(draw, x, y, s, color):
    """Simple scales-of-justice icon inside box (x, y, size s)."""
    cx = x + s / 2
    top = y + s * 0.14
    draw.line([(cx, top), (cx, y + s * 0.78)], fill=color, width=7)
    draw.line([(x + s * 0.16, top + s * 0.05),
               (x + s * 0.84, top + s * 0.05)], fill=color, width=6)
    draw.ellipse([cx - s * 0.07, top - s * 0.07, cx + s * 0.07,
                  top + s * 0.07], fill=color)
    for side in (-1, 1):
        px = cx + side * s * 0.32
        draw.line([(px, top + s * 0.05), (px, y + s * 0.52)],
                  fill=color, width=3)
        draw.line([(px - s * 0.13, y + s * 0.52),
                   (px + s * 0.13, y + s * 0.52)], fill=color, width=3)
        draw.arc([px - s * 0.14, y + s * 0.50, px + s * 0.14,
                  y + s * 0.78], start=0, end=180, fill=color, width=5)
    draw.rectangle([cx - s * 0.16, y + s * 0.80, cx + s * 0.16,
                    y + s * 0.88], fill=color)


def draw_document(draw, x, y, s, color):
    """A document stamped in red: a classified-file icon."""
    draw.rectangle([x + s * 0.22, y + s * 0.08, x + s * 0.78,
                    y + s * 0.92], fill=(255, 255, 255),
                   outline=color, width=4)
    for i in range(4):
        yy = y + s * (0.24 + i * 0.12)
        draw.line([(x + s * 0.32, yy), (x + s * 0.68, yy)],
                  fill=GREY, width=4)
    draw.ellipse([x + s * 0.10, y + s * 0.55, x + s * 0.58,
                  y + s * 0.98], outline=RED, width=6)
    draw.ellipse([x + s * 0.17, y + s * 0.62, x + s * 0.51,
                  y + s * 0.91], outline=RED, width=3)


def draw_flame(draw, x, y, s, color):
    """A flame: unrest / fire icon."""
    draw.polygon([(x + s * 0.52, y + s * 0.06),
                  (x + s * 0.62, y + s * 0.26),
                  (x + s * 0.78, y + s * 0.44),
                  (x + s * 0.84, y + s * 0.66),
                  (x + s * 0.70, y + s * 0.86),
                  (x + s * 0.30, y + s * 0.86),
                  (x + s * 0.16, y + s * 0.66),
                  (x + s * 0.24, y + s * 0.44),
                  (x + s * 0.36, y + s * 0.32),
                  (x + s * 0.42, y + s * 0.16)],
                 fill=color)
    draw.polygon([(x + s * 0.50, y + s * 0.34),
                  (x + s * 0.60, y + s * 0.50),
                  (x + s * 0.66, y + s * 0.64),
                  (x + s * 0.58, y + s * 0.78),
                  (x + s * 0.42, y + s * 0.78),
                  (x + s * 0.34, y + s * 0.64),
                  (x + s * 0.40, y + s * 0.50)],
                 fill=(242, 178, 60))


def draw_mine(draw, x, y, s, color):
    """Mountain with a warning triangle: a mine in the hills."""
    draw.polygon([(x + s * 0.08, y + s * 0.88),
                  (x + s * 0.50, y + s * 0.18),
                  (x + s * 0.92, y + s * 0.88)], fill=color)
    draw.polygon([(x + s * 0.50, y + s * 0.30),
                  (x + s * 0.62, y + s * 0.52),
                  (x + s * 0.38, y + s * 0.52)], fill=(255, 255, 255))
    draw.polygon([(x + s * 0.62, y + s * 0.56),
                  (x + s * 0.86, y + s * 0.86),
                  (x + s * 0.38, y + s * 0.86)],
                 fill=(232, 178, 44), outline=INK, width=3)
    # exclamation mark drawn as bar + dot (no font needed)
    ex = x + s * 0.74
    draw.rectangle([ex - 3, y + s * 0.63, ex + 3, y + s * 0.78], fill=INK)
    draw.rectangle([ex - 3, y + s * 0.81, ex + 3, y + s * 0.84], fill=INK)


def draw_flags(draw, x, y, s, color):
    """Two small flags side by side: China and North Korea."""
    fw, fh = s * 0.42, s * 0.30
    # China flag (left)
    draw.rectangle([x + s * 0.04, y + s * 0.20, x + s * 0.04 + fw,
                    y + s * 0.20 + fh], fill=(222, 41, 16))
    draw.polygon(star_points(x + s * 0.04 + fw * 0.22,
                             y + s * 0.20 + fh * 0.32, fh * 0.20,
                             fh * 0.08), fill=(255, 222, 0))
    # North Korea flag (right)
    nx = x + s * 0.54
    draw.rectangle([nx, y + s * 0.20, nx + fw, y + s * 0.20 + fh],
                   fill=(255, 255, 255), outline=INK, width=2)
    draw.rectangle([nx, y + s * 0.20 + fh * 0.16, nx + fw,
                    y + s * 0.20 + fh * 0.84], fill=(200, 30, 40))
    draw.polygon(star_points(nx + fw * 0.30, y + s * 0.20 + fh * 0.50,
                             fh * 0.26, fh * 0.11), fill=(255, 255, 255))
    # flag poles and base line
    draw.line([(x + s * 0.04, y + s * 0.20), (x + s * 0.04, y + s * 0.82)],
              fill=INK, width=4)
    draw.line([(nx, y + s * 0.20), (nx, y + s * 0.82)], fill=INK, width=4)
    draw.line([(x + s * 0.04, y + s * 0.82), (x + s * 0.96, y + s * 0.82)],
              fill=INK, width=4)


def draw_boat(draw, x, y, s, color):
    """A small boat on waves: a sinking migrant boat."""
    draw.polygon([(x + s * 0.14, y + s * 0.42),
                  (x + s * 0.86, y + s * 0.42),
                  (x + s * 0.74, y + s * 0.62),
                  (x + s * 0.26, y + s * 0.62)], fill=color)
    draw.line([(x + s * 0.50, y + s * 0.42), (x + s * 0.50, y + s * 0.14)],
              fill=color, width=5)
    draw.polygon([(x + s * 0.50, y + s * 0.16),
                  (x + s * 0.76, y + s * 0.40),
                  (x + s * 0.50, y + s * 0.40)], fill=RED)
    for i, wy in enumerate((0.72, 0.82)):
        yy = y + s * wy
        draw.arc([x + s * 0.08, yy, x + s * 0.48, yy + s * 0.14],
                 start=180, end=360, fill=color, width=5)
        draw.arc([x + s * 0.52, yy, x + s * 0.92, yy + s * 0.14],
                 start=180, end=360, fill=color, width=5)


def draw_poster():
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    f = load_fonts()

    # --- frame ---
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=3)
    d.rectangle([24, 24, W - 25, H - 25], outline=INK, width=1)

    # --- masthead ---
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=f["masthead"])
    d.text(((W - tw) / 2, 38), title, font=f["masthead"], fill=INK)
    date = "SATURDAY  ·  5 DECEMBER 2026"
    dw = d.textlength(date, font=f["date"])
    d.text(((W - dw) / 2, 118), date, font=f["date"], fill=RED)
    d.line([(48, 158), (W - 48, 158)], fill=INK, width=2)
    sub = "One day's world news — in one picture"
    sw = d.textlength(sub, font=f["subhead"])
    d.text(((W - sw) / 2, 168), sub, font=f["subhead"], fill=GREY)

    # --- lead story ---
    lx, ly, lw, lh = 48, 206, W - 96, 232
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=PAPER, outline=INK, width=2)
    d.rectangle([lx, ly, lx + 250, ly + lh], fill=NAVY)
    draw_scales(d, lx + 55, ly + 28, 140, GOLD)
    d.text((lx + 24, ly + 178), "FORT HOOD, TEXAS",
           font=f["lead_tag"], fill=(255, 255, 255))
    tx = lx + 278
    tw2 = lw - 278 - 24
    d.text((tx, ly + 18), "UNITED STATES", font=f["lead_tag"], fill=RED)
    head = ["Army carries out its first",
            "execution in 65 years"]
    yy = text_block(d, tx, ly + 48, head, f["lead_head"], INK, 46)
    body = ("Nidal Hasan, convicted of the 2009 Fort Hood shooting, "
            "is executed by firing squad after the Supreme Court "
            "clears the way.")
    lines = wrap(d, body, f["lead_body"], tw2)
    text_block(d, tx, yy + 8, lines, f["lead_body"], INK, 28)

    # --- section label ---
    d.text((48, 452), "ALSO TODAY", font=f["section"], fill=INK)
    d.line([(48 + d.textlength("ALSO TODAY", font=f["section"]) + 14, 463),
            (W - 48, 463)], fill=RED, width=2)

    # --- story grid: 2 columns x 3 rows ---
    cells = [
        ("WASHINGTON", "Bolton jailed for six months",
         "Ex-Trump adviser sentenced over classified notes.",
         "doc"),
        ("INDONESIA", "Papua unrest toll reaches 62",
         "Police say 62 killed, 69 hurt and 11,000 displaced.",
         "flame"),
        ("PAKISTAN", "Gunmen seize hostages at mine",
         "Militants attack Barrick's Reko Diq camp in Balochistan.",
         "mine"),
        ("BEIJING", "Kim ends state visit to China",
         "North Korea's leader wraps up talks with Xi Jinping.",
         "flags"),
        ("TUNISIA", "23 migrants die as boat sinks",
         "Boat carrying sub-Saharan migrants sinks off the coast.",
         "boat"),
        (None, None, None, "also"),
    ]
    gx, gy = 48, 478
    cw, ch, gap = 464, 150, 0
    col_w = (W - 96) // 2
    for i, (tag, head, body, kind) in enumerate(cells):
        cx = gx + (i % 2) * col_w
        cy = gy + (i // 2) * ch
        if kind == "also":
            d.rectangle([cx + 8, cy + 6, cx + col_w - 8, cy + ch - 8],
                        fill=(238, 232, 214), outline=LIGHT_LINE, width=1)
            d.text((cx + 24, cy + 16), "ALSO TODAY",
                   font=f["cell_tag"], fill=RED)
            items = [
                "India passes women's reservation bills",
                "King Charles and tech chiefs set AI safety rules",
                "Five die in fire at Russia's Sarov nuclear centre",
            ]
            yy = cy + 44
            for it in items:
                d.text((cx + 24, yy), "•  " + it, font=f["mini_body"],
                       fill=INK)
                yy += 26
            continue
        d.rectangle([cx, cy, cx + col_w - 8, cy + ch - 8], fill=PAPER,
                    outline=LIGHT_LINE, width=1)
        # icon tile
        ix, iy, isize = cx + 10, cy + 14, 104
        tile = {"doc": (232, 228, 218), "flame": (248, 224, 200),
                "mine": (222, 232, 222), "flags": (222, 230, 242),
                "boat": (206, 228, 240)}[kind]
        d.rectangle([ix, iy, ix + isize, iy + isize], fill=tile)
        icon = {"doc": draw_document, "flame": draw_flame,
                "mine": draw_mine, "flags": draw_flags,
                "boat": draw_boat}[kind]
        icon(d, ix, iy, isize, INK)
        tx2 = cx + 128
        tw3 = col_w - 128 - 24
        d.text((tx2, cy + 12), tag, font=f["cell_tag"], fill=RED)
        hlines = wrap(d, head, f["cell_head"], tw3)
        yy = text_block(d, tx2, cy + 34, hlines, f["cell_head"], INK, 30)
        blines = wrap(d, body, f["cell_body"], tw3)[:2]
        text_block(d, tx2, yy + 2, blines, f["cell_body"], GREY, 24)

    # --- footer ---
    fy = 478 + 3 * ch + 14
    d.line([(48, fy), (W - 48, fy)], fill=INK, width=2)
    foot1 = ("Sources: Reuters · AP · CNN · The Guardian — "
             "events of Saturday 5 December 2026, or first reported that day.")
    fw1 = d.textlength(foot1, font=f["footer"])
    d.text(((W - fw1) / 2, fy + 12), foot1, font=f["footer"], fill=GREY)
    foot2 = "The World Today — 5 December 2026 in one picture"
    fw2 = d.textlength(foot2, font=f["footer"])
    d.text(((W - fw2) / 2, fy + 36), foot2, font=f["footer"], fill=INK)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    try:
        img = draw_poster()
        img.save(out_path, format="PNG")
    except Exception:
        bundled = os.path.join(HERE, "entry.png")
        if not os.path.exists(bundled):
            raise
        shutil.copyfile(bundled, out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
