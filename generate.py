#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news front page (1024x1024 PNG).

Fresh code written for news-image-20261205. All art is drawn with PIL
primitives; no photographs, no external files.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 30                      # outer margin
CW = W - 2 * M              # content width = 964
PAPER = (253, 251, 245)
INK = (17, 17, 17)
RED = (163, 18, 18)
BLUE = (26, 58, 107)
GREY = (90, 90, 90)
RULE = (120, 120, 120)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by measured width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, color=INK):
    """Draw wrapped paragraph; return y after last line."""
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def hrule(draw, y, x0=M, x1=W - M, width=2, color=INK):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def draw_chart(draw, x, y, w, h):
    """Bitcoin price line chart, 1-5 Dec 2026 (USD)."""
    # data: (label, price)
    pts = [("Dec 1", 60325), ("Dec 2", 55200), ("Dec 3", 52100),
           ("Dec 4", 49000), ("Dec 5", 43000)]
    lo, hi = 40000, 62000
    pad_l, pad_r, pad_t, pad_b = 58, 14, 12, 26
    ix0, ix1 = x + pad_l, x + w - pad_r
    iy0, iy1 = y + pad_t, y + h - pad_b

    def px(i):
        return ix0 + (ix1 - ix0) * i / (len(pts) - 1)

    # gridlines + y labels
    f_small = font(SANS, 14)
    for v in (40000, 50000, 60000):
        gy = iy1 - (iy1 - iy0) * (v - lo) / (hi - lo)
        draw.line([(ix0, gy), (ix1, gy)], fill=(205, 205, 195), width=1)
        draw.text((x, gy - 8), "$%dk" % (v // 1000), font=f_small, fill=GREY)
    # axes
    draw.line([(ix0, iy0), (ix0, iy1)], fill=INK, width=2)
    draw.line([(ix0, iy1), (ix1, iy1)], fill=INK, width=2)
    # falling line
    coords = [(px(i), iy1 - (iy1 - iy0) * (v - lo) / (hi - lo))
              for i, (_, v) in enumerate(pts)]
    draw.line(coords, fill=RED, width=4, joint="curve")
    for (cx, cy), (lab, v) in zip(coords, pts):
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED)
    # value labels: first and last
    f_lab = font(SANS_B, 16)
    draw.text((coords[0][0] - 6, coords[0][1] - 26), "$60,325",
              font=f_lab, fill=INK)
    draw.text((coords[-1][0] - 78, coords[-1][1] - 26), "$43,000",
              font=f_lab, fill=RED)
    for i, (lab, _) in enumerate(pts):
        draw.text((px(i) - 16, iy1 + 6), lab, font=f_small, fill=GREY)
    return y + h


def draw_rescue(draw, x, y, w, h):
    """Parachute over waves + rescue boat: pilot ejected, picked up at sea."""
    cx = x + w // 2
    # canopy: half-ellipse
    top = y + 8
    draw.pieslice([cx - 62, top, cx + 62, top + 62], 180, 360, fill=BLUE)
    draw.chord([cx - 62, top, cx + 62, top + 62], 180, 360, outline=INK,
               width=2)
    # canopy ribs
    draw.line([(cx - 30, top + 6), (cx - 22, top + 58)], fill=(253, 251, 245),
              width=2)
    draw.line([(cx + 30, top + 6), (cx + 22, top + 58)], fill=(253, 251, 245),
              width=2)
    # shroud lines converging on the pilot
    px, py = cx, top + 88
    for sx in (cx - 58, cx - 30, cx + 30, cx + 58):
        draw.line([(sx, top + 58), (px, py)], fill=INK, width=1)
    # pilot
    draw.ellipse([px - 5, py - 2, px + 5, py + 8], fill=RED)
    draw.line([(px, py + 8), (px, py + 16)], fill=INK, width=2)
    # waves
    wy = y + h - 16
    for k, yy in enumerate((wy - 8, wy, wy + 8)):
        draw.arc([x + 10 + k * 8, yy - 6, x + 90 + k * 8, yy + 10], 180, 360,
                 fill=BLUE, width=2)
    # rescue boat, lower right
    bx, by = x + w - 96, y + h - 26
    draw.polygon([(bx, by), (bx + 78, by), (bx + 66, by + 12),
                  (bx + 12, by + 12)], fill=RED)
    draw.line([(bx + 40, by), (bx + 40, by - 18)], fill=INK, width=2)
    draw.text((x + 6, y + 4), "F-16", font=font(SANS_B, 15), fill=GREY)


def draw_globe(draw, x, y, w, h):
    """Globe with three cities linked: Abu Dhabi - Moscow - Dublin."""
    cx, cy, r = x + w // 2, y + h // 2 + 2, 46
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=3)
    draw.ellipse([cx - r // 2, cy - r, cx + r // 2, cy + r], outline=BLUE,
                 width=1)
    draw.line([(cx - r, cy), (cx + r, cy)], fill=BLUE, width=1)
    draw.arc([cx - r, cy - r // 2, cx + r, cy + r // 2], 200, 340,
             fill=BLUE, width=1)
    cities = {"ABU DHABI": (cx - 48, cy + 26, "right"),
              "MOSCOW": (cx + 16, cy - 32, "left"),
              "DUBLIN": (cx - 58, cy - 28, "right")}
    for name, (dx, dy, side) in cities.items():
        draw.ellipse([dx - 5, dy - 5, dx + 5, dy + 5], fill=RED)
        if side == "right":
            draw.text((dx - 8, dy - 8), name, font=font(SANS_B, 12),
                      fill=INK, anchor="ra")
        else:
            draw.text((dx + 8, dy - 8), name, font=font(SANS_B, 12),
                      fill=INK)
    draw.line([cities["ABU DHABI"][:2], cities["MOSCOW"][:2]], fill=RED,
              width=2)
    draw.line([cities["MOSCOW"][:2], cities["DUBLIN"][:2]], fill=RED,
              width=2)


def draw_bars(draw, x, y, w, h):
    """Death-toll bars: 38 (earlier count) -> 62 (Friday count)."""
    base = y + h - 24
    bw = 70
    x1, x2 = x + 52, x + w - 52 - bw
    h1 = int((h - 40) * 38 / 70)
    h2 = int((h - 40) * 62 / 70)
    draw.rectangle([x1, base - h1, x1 + bw, base], fill=(150, 150, 145))
    draw.rectangle([x2, base - h2, x2 + bw, base], fill=RED)
    draw.line([(x + 10, base), (x + w - 10, base)], fill=INK, width=2)
    f_b = font(SANS_B, 17)
    draw.text((x1 + 18, base - h1 - 24), "38", font=f_b, fill=INK)
    draw.text((x2 + 18, base - h2 - 24), "62", font=f_b, fill=RED)
    f_s = font(SANS, 13)
    draw.text((x1 - 4, base + 5), "earlier", font=f_s, fill=GREY)
    draw.text((x2 + 2, base + 5), "Friday", font=f_s, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    f_mast = font(SERIF_B, 66)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 22), title, font=f_mast, fill=INK)
    hrule(d, 96, width=3)
    f_date = font(SERIF_B, 30)
    date = "Saturday, 5 December 2026"
    dw = d.textlength(date, font=f_date)
    d.text(((W - dw) / 2, 106), date, font=f_date, fill=INK)
    f_sub = font(SANS, 15)
    left = "WORLD NEWS IN ONE PAGE"
    right = "SATURDAY EDITION"
    d.text((M, 148), left, font=f_sub, fill=GREY)
    rw = d.textlength(right, font=f_sub)
    d.text((W - M - rw, 148), right, font=f_sub, fill=GREY)
    hrule(d, 172, width=1, color=RULE)

    # ---- Lead story ----
    y = 184
    d.text((M, y), "MARKETS  ·  CRYPTOCURRENCY", font=font(SANS_B, 19),
           fill=RED)
    y = 210
    f_head = font(SERIF_B, 56)
    d.text((M, y), "BITCOIN CRASHES", font=f_head, fill=INK)
    d.text((M, y + 60), "BELOW $43,000", font=f_head, fill=INK)
    y = 332
    deck = ("A four-day sell-off wiped out a quarter of its value as fears "
            "that AI and quantum computing could break encryption sent "
            "traders fleeing.")
    y = para(d, M, y, deck, font(SANS, 21), CW, 27)
    y += 6
    y = draw_chart(d, M, y, CW, 110)
    f_cap = font(SANS, 13)
    cap = ("Bitcoin price, 1-5 Dec 2026 (USD). $3.79bn liquidated in "
           "24 hours. Sources: CoinGecko / CoinMetrics.")
    d.text((M, y + 2), cap, font=f_cap, fill=GREY)
    y += 26
    hrule(d, y, width=2)

    # ---- Three secondary columns ----
    col_w = 308
    gap = 20
    xs = [M, M + col_w + gap, M + 2 * (col_w + gap)]
    y0 = y + 14
    cols = [
        ("draw_rescue", "CONFLICT  ·  GULF",
         ["F-16 DOWN NEAR", "STRAIT OF HORMUZ"],
         "A US F-16 went down near the Strait of Hormuz. The pilot "
         "was rescued by an unmanned drone boat."),
        ("draw_globe", "DIPLOMACY  ·  UKRAINE",
         ["ABU DHABI TALKS", "END, ENVOYS MOVE ON"],
         "US-brokered talks ended with no breakthrough. Envoys Kushner "
         "and Witkoff head to Moscow, then Dublin."),
        ("draw_bars", "ASIA  ·  INDONESIA",
         ["PAPUA TOLL", "RISES TO 62"],
         "Police say 62 people were killed in unrest across Papua, "
         "39 of them in Wamena. Another 69 were injured."),
    ]
    for (kind, kicker, head_lines, body), x in zip(cols, xs):
        if kind == "draw_rescue":
            draw_rescue(d, x, y0, col_w, 104)
        elif kind == "draw_globe":
            draw_globe(d, x, y0, col_w, 104)
        else:
            draw_bars(d, x, y0, col_w, 104)
        ky = y0 + 112
        d.text((x, ky), kicker, font=font(SANS_B, 15), fill=RED)
        hy = ky + 22
        f_h2 = font(SERIF_B, 22)
        for ln in head_lines:
            d.text((x, hy), ln, font=f_h2, fill=INK)
            hy += 27
        para(d, x, hy + 4, body, font(SANS, 16), col_w, 20)
    y1 = y0 + 112 + 22 + 54 + 4 + 60
    hrule(d, y1 + 8, width=2)

    # ---- Briefs ----
    by = y1 + 16
    d.text((M, by), "ALSO TODAY", font=font(SANS_B, 18), fill=INK)
    hrule(d, by + 26, width=1, color=RULE)
    briefs = [
        ("SAROV BLAST", "Blast at Russia's Sarov nuclear arms centre kills "
         "five; no radiation risk, officials say. (AP)"),
        ("BOLTON JAILED", "Ex-US security adviser John Bolton gets six "
         "months in prison and a $2m+ fine. (NPR, AP)"),
        ("AI PRINCIPLES", "King Charles III and tech chiefs unveil ten "
         "Dumfries House principles for safe AI. (Reuters)"),
        ("TUNISIA BOAT", "Migrant boat sinks off Tunisia; 23 dead, "
         "including four children. (Reuters, AFP)"),
        ("RBI HIKE", "India's central bank raises its key rate by 50 "
         "basis points to 6%. (Jagran Josh)"),
        ("KIM RETURNS", "Kim Jong Un returns home after his first state "
         "visit to China. (Reuters, AP)"),
    ]
    brow = by + 32
    row_h = 44
    bw2 = 472
    for i, (lead, text) in enumerate(briefs):
        col = i % 2
        row = i // 2
        bx = M + col * (bw2 + 20)
        byy = brow + row * row_h
        f_b = font(SANS_B, 15)
        f_t = font(SANS, 15)
        lw = d.textlength(lead + " — ", font=f_b)
        lines = wrap(d, text, f_t, bw2 - lw)
        d.text((bx, byy), lead + " — ", font=f_b, fill=INK)
        d.text((bx + lw, byy), lines[0], font=f_t, fill=INK)
        if len(lines) > 1:
            d.text((bx, byy + 19), lines[1], font=f_t, fill=INK)

    # ---- Footer ----
    fy = brow + 3 * row_h + 4
    hrule(d, fy, width=1, color=RULE)
    f_f = font(SANS, 12)
    foot = ("Sources: Reuters, AP, BBC, CNN, The Block, Xinhua, KCNA, "
            "CoinGecko. Illustrations drawn for this page; no photographs.")
    d.text((M, fy + 8), foot, font=f_f, fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, "PNG", optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
