#!/usr/bin/env python3
"""Compose a broadsheet front page summing up Sunday 29 November 2026.

Everything is drawn locally with PIL: real vector-style text rendered
from font files, and flat shape illustrations built from rectangles,
polygons, ellipses and lines. The canvas is rendered at double size
and downscaled so edges stay clean at the final 1024 x 1024.
"""

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor
W = 1024 * S
H = 1024 * S

PAPER = (250, 246, 236)
INK = (18, 18, 18)
SOFT_INK = (52, 48, 44)
RED = (166, 24, 24)
GOLD = (232, 176, 32)
RULE = (18, 18, 18)
MIST = (226, 232, 238)
SAND = (238, 228, 204)
SAGE = (214, 224, 206)
CLAY = (236, 214, 200)

SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size * S)


def text_w(draw, txt, fnt):
    box = draw.textbbox((0, 0), txt, font=fnt)
    return box[2] - box[0]


def draw_center(draw, cx, y, txt, fnt, fill=INK):
    w = text_w(draw, txt, fnt)
    draw.text((cx - w / 2, y), txt, font=fnt, fill=fill)
    return y + fnt.size


def wrap(draw, txt, fnt, max_w):
    words = txt.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, txt, fnt, max_w, fill=INK, leading=1.12, center=False):
    for line in wrap(draw, txt, fnt, max_w):
        lx = x + (max_w - text_w(draw, line, fnt)) / 2 if center else x
        draw.text((lx, y), line, font=fnt, fill=fill)
        y += fnt.size * leading
    return y


def hrule(draw, x0, x1, y, width=2):
    draw.rectangle([x0, y, x1, y + width * S], fill=RULE)


# ---------- little flat illustrations, each inside a box ----------

def illo_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SAND)
    # flag bands across the top of the panel
    band = h * 0.10
    d.rectangle([x, y, x + w, y + band], fill=RED)
    d.rectangle([x, y + band, x + w, y + band * 2.2], fill=GOLD)
    d.rectangle([x, y + band * 2.2, x + w, y + band * 3.2], fill=RED)
    # parliament block with columns, right side
    bx = x + w * 0.52
    by = y + h * 0.42
    bw = w * 0.42
    bh = h * 0.50
    d.polygon([(bx, by), (bx + bw, by), (bx + bw / 2, by - h * 0.13)], fill=INK)
    d.rectangle([bx, by, bx + bw, by + bh * 0.12], fill=INK)
    for i in range(5):
        cx = bx + bw * (0.08 + i * 0.21)
        d.rectangle([cx, by + bh * 0.18, cx + bw * 0.09, by + bh * 0.92], fill=INK)
    d.rectangle([bx - bw * 0.04, by + bh * 0.92, bx + bw * 1.04, by + bh], fill=INK)
    # ballot box, left side, with a paper going in
    gx = x + w * 0.08
    gy = y + h * 0.55
    gw = w * 0.34
    gh = h * 0.37
    d.rectangle([gx, gy, gx + gw, gy + gh], fill=RED)
    d.rectangle([gx + gw * 0.12, gy + gh * 0.10, gx + gw * 0.88, gy + gh * 0.20], fill=INK)
    px = gx + gw * 0.30
    py = gy - h * 0.20
    d.rectangle([px, py, px + gw * 0.40, py + h * 0.22], fill=(255, 255, 255), outline=INK, width=2 * S)
    # tick on the ballot paper
    d.line([(px + gw * 0.08, py + h * 0.11), (px + gw * 0.17, py + h * 0.16),
            (px + gw * 0.32, py + h * 0.05)], fill=RED, width=3 * S)


def illo_taiwan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MIST)
    base = y + h * 0.94
    for tx in (x + w * 0.16, x + w * 0.62):
        tw = w * 0.20
        top = y + h * 0.20
        d.polygon([(tx, base), (tx + tw, base), (tx + tw * 0.82, top), (tx + tw * 0.18, top)], fill=(70, 92, 110))
        d.rectangle([tx + tw * 0.10, top - h * 0.05, tx + tw * 0.90, top], fill=(70, 92, 110))
    # atom mark: three rotated orbit ellipses around a nucleus
    cx, cy = x + w * 0.50, y + h * 0.30
    r = h * 0.24
    layer = Image.new("RGBA", (int(r * 2.4), int(r * 2.4)), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    lc = r * 1.2
    for ang in (0, 60, 120):
        ring = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        rd.ellipse([lc - r, lc - r * 0.38, lc + r, lc + r * 0.38], outline=RED + (255,), width=3 * S)
        layer.alpha_composite(ring.rotate(ang, resample=Image.BICUBIC))
    ld.ellipse([lc - r * 0.22, lc - r * 0.22, lc + r * 0.22, lc + r * 0.22], fill=RED + (255,))
    d._image.paste(layer, (int(cx - lc), int(cy - lc)), layer)


def illo_myanmar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 228, 220))
    base = y + h * 0.94
    # quiet rooftops in a row, pitched roofs over house bodies
    for fx, fw, fh in [(0.06, 0.24, 0.46), (0.38, 0.26, 0.58), (0.70, 0.24, 0.42)]:
        rx, rw = x + w * fx, w * fw
        ry = base - h * fh
        d.rectangle([rx, ry + h * 0.20, rx + rw, base], fill=(88, 78, 70))
        d.polygon([(rx - rw * 0.10, ry + h * 0.22), (rx + rw * 1.10, ry + h * 0.22),
                   (rx + rw / 2, ry)], fill=(56, 48, 44))
        d.rectangle([rx + rw * 0.38, base - h * 0.22, rx + rw * 0.62, base], fill=(232, 228, 220))
    # soft smoke drifting up from the middle roof, overlapping puffs
    for fx, fy, fr in [(0.51, 0.36, 0.06), (0.54, 0.27, 0.08), (0.58, 0.18, 0.10), (0.63, 0.10, 0.12)]:
        sx, sy, rr = x + w * fx, y + h * fy, h * fr
        d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(168, 160, 150))


def illo_ukraine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MIST)
    base = y + h * 0.94
    for fx, fw, fh in [(0.06, 0.22, 0.42), (0.32, 0.20, 0.58), (0.56, 0.24, 0.36), (0.82, 0.16, 0.48)]:
        d.rectangle([x + w * fx, base - h * fh, x + w * (fx + fw), base], fill=(58, 66, 78))
    # three little quadcopter marks in the sky
    for fx, fy in [(0.22, 0.22), (0.52, 0.14), (0.78, 0.26)]:
        cx, cy, r = x + w * fx, y + h * fy, w * 0.045
        d.rectangle([cx - r * 0.5, cy - r * 0.35, cx + r * 0.5, cy + r * 0.35], fill=INK)
        for dx, dy in [(-r, -r * 0.7), (r, -r * 0.7), (-r, r * 0.7), (r, r * 0.7)]:
            d.line([(cx, cy), (cx + dx, cy + dy)], fill=INK, width=2 * S)
            d.ellipse([cx + dx - r * 0.42, cy + dy - r * 0.42, cx + dx + r * 0.42, cy + dy + r * 0.42], fill=INK)


def illo_riyadh(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SAND)
    base = y + h * 0.94
    # skyline with one tall tower
    for fx, fw, fh in [(0.05, 0.20, 0.34), (0.70, 0.22, 0.40)]:
        d.rectangle([x + w * fx, base - h * fh, x + w * (fx + fw), base], fill=(96, 84, 64))
    tx = x + w * 0.40
    d.polygon([(tx, base), (tx + w * 0.20, base), (tx + w * 0.17, y + h * 0.30), (tx + w * 0.03, y + h * 0.30)], fill=(96, 84, 64))
    d.ellipse([tx + w * 0.055, y + h * 0.34, tx + w * 0.145, y + h * 0.48], fill=SAND)
    # incoming missile path stopped by a burst
    bx, by = x + w * 0.70, y + h * 0.22
    pts = []
    for i in range(13):
        t = i / 12
        px = x + w * 0.06 + (bx - x - w * 0.06) * t
        py = y + h * 0.62 - h * 0.52 * t + h * 0.10 * t * t
        pts.append((px, py))
    d.line(pts, fill=RED, width=3 * S)
    d.ellipse([bx - w * 0.025, by - h * 0.04, bx + w * 0.025, by + h * 0.04], fill=RED)
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)]:
        d.line([(bx + dx * w * 0.035, by + dy * h * 0.05), (bx + dx * w * 0.09, by + dy * h * 0.12)], fill=RED, width=3 * S)


def illo_israel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SAGE)
    base = y + h * 0.90
    # two podiums, one taller, with a swap arrow above
    for fx, fh in [(0.18, 0.52), (0.60, 0.34)]:
        px = x + w * fx
        d.polygon([(px, base), (px + w * 0.22, base), (px + w * 0.19, base - h * fh), (px + w * 0.03, base - h * fh)], fill=(62, 78, 60))
    cx, cy = x + w * 0.50, y + h * 0.24
    d.arc([cx - w * 0.14, cy - h * 0.17, cx + w * 0.14, cy + h * 0.17], start=30, end=330, fill=INK, width=3 * S)
    d.polygon([(cx + w * 0.14, cy - h * 0.04), (cx + w * 0.07, cy - h * 0.12), (cx + w * 0.18, cy - h * 0.13)], fill=INK)


def illo_la(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CLAY)
    base = y + h * 0.82
    for fx, fw, fh in [(0.06, 0.18, 0.40), (0.28, 0.16, 0.56), (0.48, 0.20, 0.34), (0.72, 0.16, 0.46)]:
        d.rectangle([x + w * fx, base - h * fh, x + w * (fx + fw), base], fill=(104, 72, 56))
    # seismograph zigzag under the skyline
    pts = []
    for i in range(9):
        px = x + w * (0.06 + i * 0.11)
        py = y + h * 0.92 + (h * 0.05 if i % 2 else -h * 0.05)
        pts.append((px, py))
    d.line(pts, fill=RED, width=3 * S)


# ---------- page assembly ----------

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 36 * S
    right = W - M
    cx = W / 2

    # masthead
    y = 18 * S
    y = draw_center(d, cx, y, "THE WORLD", font(SERIF_BLACK, 80)) + 2 * S
    y = draw_center(d, cx, y, "SUNDAY 29 NOVEMBER 2026 — ONE DAY IN ONE IMAGE",
                    font(SANS_BOLD, 24), fill=INK) + 8 * S
    hrule(d, M, right, y, width=3)
    y += 6 * S
    hrule(d, M, right, y, width=1)
    y += 12 * S

    # lead: Spain
    lead_top = y
    text_w_lead = 572 * S
    yy = lead_top
    d.text((M, yy), "SPAIN  ·  SNAP ELECTION TODAY", font=font(SANS_BOLD, 20), fill=RED)
    yy += 30 * S
    yy = draw_wrapped(d, M, yy, "SPAIN VOTES: RIGHT AT THE GATE",
                      font(SERIF_BLACK, 50), text_w_lead, leading=1.04)
    yy += 7 * S
    yy = draw_wrapped(d, M, yy, "Snap election today — 350 seats, far right in sight of power",
                      font(SERIF, 25), text_w_lead, fill=SOFT_INK, leading=1.15)
    yy += 7 * S
    yy = draw_wrapped(d, M, yy, "Polls put the People's Party first, the Socialists second, Vox third.",
                      font(SANS, 18), text_w_lead, fill=SOFT_INK, leading=1.18)
    illo_spain(d, W - M - 352 * S, lead_top, 352 * S, max(yy - lead_top, 200 * S))

    y = yy + 12 * S
    hrule(d, M, right, y, width=2)
    y += 12 * S

    # second row: Taiwan + Myanmar
    col_w = (right - M - 20 * S) / 2
    row2_top = y
    row2_bottom = row2_top
    for i, (illo, kick, head, sub) in enumerate([
        (illo_taiwan, "TAIWAN  ·  REFERENDUM",
         "TAIWAN VOTES NUCLEAR BACK",
         "Referendum passes 62% — KMT 11, DPP 10"),
        (illo_myanmar, "MYANMAR  ·  AIRSTRIKES",
         "MYANMAR: BOMBS ON A WEDDING",
         "About 60 dead in 3 days of strikes, witnesses say"),
    ]):
        x = M + i * (col_w + 20 * S)
        illo(d, x, row2_top, col_w, 82 * S)
        yy = row2_top + 92 * S
        d.text((x, yy), kick, font=font(SANS_BOLD, 17), fill=RED)
        yy += 25 * S
        yy = draw_wrapped(d, x, yy, head, font(SERIF_BLACK, 30), col_w, leading=1.05)
        yy += 4 * S
        yy = draw_wrapped(d, x, yy, sub, font(SANS, 19), col_w, fill=SOFT_INK, leading=1.15)
        row2_bottom = max(row2_bottom, yy)
    d.line([(M + col_w + 10 * S, row2_top), (M + col_w + 10 * S, row2_bottom)], fill=RULE, width=1 * S)

    y = row2_bottom + 10 * S
    hrule(d, M, right, y, width=2)
    y += 12 * S

    # third row: four small panels
    gap = 16 * S
    p_w = (right - M - gap * 3) / 4
    row3_top = y
    panels = [
        (illo_ukraine, "UKRAINE", "10 KILLED AS DRONES FILL SKY",
         "Russia says 1,246 drones downed"),
        (illo_riyadh, "RIYADH", "MISSILE DOWNED OVER RIYADH",
         "Houthis claim airport hit — unconfirmed"),
        (illo_israel, "ISRAEL", "NETANYAHU OFFERS TO STEP ASIDE",
         "Eisenkot to lead unity government first"),
        (illo_la, "LOS ANGELES", "5.0 QUAKE RATTLES LOS ANGELES",
         "Biggest since 2014 — no major damage"),
    ]
    row3_bottom = row3_top
    for i, (illo, kick, head, sub) in enumerate(panels):
        x = M + i * (p_w + gap)
        illo(d, x, row3_top, p_w, 70 * S)
        yy = row3_top + 79 * S
        d.text((x, yy), kick, font=font(SANS_BOLD, 15), fill=RED)
        yy += 22 * S
        yy = draw_wrapped(d, x, yy, head, font(SERIF_BLACK, 25), p_w, leading=1.06)
        yy += 4 * S
        yy = draw_wrapped(d, x, yy, sub, font(SANS, 17), p_w, fill=SOFT_INK, leading=1.15)
        row3_bottom = max(row3_bottom, yy)
    for i in range(1, 4):
        x = M + i * (p_w + gap)
        d.line([(x - gap / 2, row3_top), (x - gap / 2, row3_bottom)], fill=RULE, width=1 * S)

    y = row3_bottom + 10 * S
    hrule(d, M, right, y, width=2)
    y += 10 * S

    # footer breadth strip
    draw_center(d, cx, y, "ALSO TODAY", font(SANS_BOLD, 15), fill=RED)
    y += 22 * S
    y = draw_center(d, cx, y, "US bank seized — biggest failure since 2024  ·  Spain reach Davis Cup final",
                    font(SANS, 18), fill=INK) + 3 * S
    draw_center(d, cx, y, "Chess: Gukesh–Sindarov 2–2  ·  Macy's parade runs after storm",
                font(SANS, 18), fill=INK)

    out = img.resize((1024, 1024), Image.LANCZOS)
    out.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    build()
