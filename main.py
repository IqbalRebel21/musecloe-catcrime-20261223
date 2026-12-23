#!/usr/bin/env python3
"""Wordless cat crime scene: proud cat, overturned flowerpot, zero text.

One 1024x1024 PNG. The gag reads at a glance: a big ginger cat sits
tall on the right with chin lifted, eyes half-lidded and turned away,
tail curled neatly around its paws like a statue — while on the left
its crime scene sprawls: a terracotta pot knocked on its side, soil
fanned across the floor, the plant wilted flat, and a dotted trail of
muddy paw prints leading straight from the mess to the cat. One green
leaf sits on the cat's head and one front paw is still muddy: the
evidence it forgot to hide. No caption, no lettering, no bubbles.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 1024          # canvas edge
SS = 3            # supersample factor; everything drawn at S*SS then shrunk
W = S * SS
rng = random.Random(20261223)

# ---- palette -------------------------------------------------------------
WALL_TOP = (253, 243, 222)
WALL_BOT = (247, 226, 196)
FLOOR_TOP = (222, 178, 128)
FLOOR_BOT = (196, 148, 98)
FLOOR_LINE = (176, 128, 80)
SKIRT = (240, 220, 190)
RUG = (176, 84, 72)
RUG_EDGE = (146, 64, 56)
RUG_IN = (196, 108, 92)
TERRA = (196, 98, 58)
TERRA_DARK = (158, 72, 42)
TERRA_LIGHT = (222, 132, 84)
SOIL = (92, 62, 40)
SOIL_DARK = (70, 46, 30)
SOIL_LIGHT = (118, 84, 56)
LEAF = (74, 148, 82)
LEAF_DARK = (52, 114, 62)
LEAF_LIGHT = (110, 182, 104)
STEM = (70, 122, 66)
FUR = (238, 152, 70)
FUR_DARK = (206, 116, 48)
FUR_DEEP = (178, 94, 38)
CREAM = (253, 238, 216)
PINK = (240, 150, 150)
INK = (74, 48, 32)
EYE = (58, 92, 52)


def P(x, y):
    return (x * SS, y * SS)


def box(x0, y0, x1, y1):
    return [x0 * SS, y0 * SS, x1 * SS, y1 * SS]


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def blob(d, cx, cy, rx, ry, fill, wobble=0.12, n=26, phase=0.0):
    """Organic closed blob (soil piles, fur masses) from a wobbled ellipse."""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1.0 + wobble * math.sin(3 * a + phase) + 0.5 * wobble * math.sin(7 * a + phase * 2)
        pts.append(P(cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    d.polygon(pts, fill=fill)
    return pts


def leaf(d, bx, by, angle, length, width, fill, vein=True):
    """One pointed leaf from base (bx,by) pointing along angle (radians)."""
    ux, uy = math.cos(angle), math.sin(angle)
    px, py = -uy, ux
    tip = (bx + ux * length, by + uy * length)
    pts = []
    for t in [i / 14 for i in range(15)]:
        w = width * math.sin(math.pi * min(1.0, t * 1.12)) * (1 - 0.25 * t)
        cx, cy = bx + ux * length * t, by + uy * length * t
        pts.append(P(cx + px * w, cy + py * w))
    for t in [i / 14 for i in range(14, -1, -1)]:
        w = width * math.sin(math.pi * min(1.0, t * 1.12)) * (1 - 0.25 * t)
        cx, cy = bx + ux * length * t, by + uy * length * t
        pts.append(P(cx - px * w, cy - py * w))
    d.polygon(pts, fill=fill)
    if vein:
        d.line([P(bx, by), P(tip[0] - ux * 6, tip[1] - uy * 6)],
               fill=shade(fill, 0.72), width=max(2, int(2.4 * SS)))
    return tip


def paw_print(d, cx, cy, angle, scale, fill):
    """Muddy paw print: one pad + four toes, rotated by angle."""
    ux, uy = math.cos(angle), math.sin(angle)
    px, py = -uy, ux

    def at(du, dv):
        return (cx + (ux * du + px * dv) * scale, cy + (uy * du + py * dv) * scale)

    def ell(c, ru, rv):
        pts = []
        for i in range(20):
            a = 2 * math.pi * i / 20
            pts.append(P(*at(c[0] + ru * math.cos(a), c[1] + rv * math.sin(a))))
        d.polygon(pts, fill=fill)

    ell((0, 5), 10, 8)                       # main pad
    for du, dv in [(15, -15), (20, -5), (20, 5), (15, 15)]:
        ell((du, dv), 4.6, 5.8)              # toes, spaced so they read


def soft_shadow(img, cx, cy, rx, ry, alpha=90):
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=(80, 50, 30, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(10 * SS))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))
    return img


def room(img):
    d = ImageDraw.Draw(img)
    horizon = 640
    for y in range(0, horizon):                      # wall gradient
        t = y / horizon
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
        d.line([(0, y * SS), (W, y * SS)], fill=c, width=SS)
    for y in range(horizon, S):                      # floor gradient
        t = (y - horizon) / (S - horizon)
        c = tuple(int(FLOOR_TOP[i] + (FLOOR_BOT[i] - FLOOR_TOP[i]) * t) for i in range(3))
        d.line([(0, y * SS), (W, y * SS)], fill=c, width=SS)
    d.rectangle(box(0, horizon - 26, S, horizon), fill=SKIRT)          # skirting
    d.line([P(0, horizon - 26), P(S, horizon - 26)], fill=shade(SKIRT, 0.88), width=3 * SS)
    for i, y in enumerate(range(horizon + 52, S, 58)):                 # floor boards
        d.line([P(0, y), P(S, y)], fill=FLOOR_LINE, width=2 * SS)
    for x in range(90, S, 240):                                        # board joints
        for y in range(horizon + 52, S - 58, 116):
            d.line([P(x + (58 if (y // 58) % 2 else 0), y),
                    P(x + (58 if (y // 58) % 2 else 0), y + 58)],
                   fill=FLOOR_LINE, width=2 * SS)
    # window light patch on the wall, upper left — quiet, no text anywhere
    d.rounded_rectangle(box(70, 78, 330, 372), radius=18 * SS, fill=(255, 250, 232))
    d.rounded_rectangle(box(70, 78, 330, 372), radius=18 * SS,
                        outline=shade(SKIRT, 0.82), width=10 * SS)
    d.line([P(200, 84), P(200, 366)], fill=shade(SKIRT, 0.82), width=8 * SS)
    d.line([P(76, 225), P(324, 225)], fill=shade(SKIRT, 0.82), width=8 * SS)
    d.ellipse(box(112, 116, 196, 200), fill=(255, 224, 140))           # sun
    blob(d, 252, 150, 52, 20, (255, 255, 248), wobble=0.25, phase=1.0)  # cloud
    blob(d, 140, 300, 44, 17, (255, 255, 248), wobble=0.25, phase=2.0)
    # picture frame knocked crooked on the wall — collateral damage, no text
    pic = Image.new("RGBA", (300 * SS, 240 * SS), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pic)
    pd.rounded_rectangle([0, 0, 300 * SS, 240 * SS], radius=10 * SS, fill=(146, 104, 66, 255))
    pd.rectangle([22 * SS, 22 * SS, 278 * SS, 218 * SS], fill=(196, 224, 238, 255))
    pd.ellipse([196 * SS, 44 * SS, 248 * SS, 96 * SS], fill=(255, 214, 110, 255))
    pd.polygon([(22 * SS, 218 * SS), (110 * SS, 118 * SS), (180 * SS, 218 * SS)],
               fill=(110, 168, 104, 255))
    pd.polygon([(120 * SS, 218 * SS), (205 * SS, 140 * SS), (278 * SS, 218 * SS)],
               fill=(84, 142, 86, 255))
    pic = pic.rotate(9, resample=Image.BICUBIC, expand=True)
    img.paste(pic, (int(356 * SS), int(120 * SS)), pic)
    d = ImageDraw.Draw(img)
    # round rug under the whole scene
    d.ellipse(box(70, 712, 954, 972), fill=RUG_EDGE)
    d.ellipse(box(88, 724, 936, 960), fill=RUG)
    d.ellipse(box(150, 756, 874, 928), fill=RUG_IN)
    d.ellipse(box(150, 756, 874, 928), outline=shade(RUG, 0.9), width=4 * SS)
    return img


def crime_scene(img):
    """Overturned pot, spilled soil, wilted plant, paw-print trail."""
    d = ImageDraw.Draw(img)
    img = soft_shadow(img, 300, 858, 250, 46, alpha=80)
    d = ImageDraw.Draw(img)

    # --- soil fan spilling from the pot mouth toward bottom-left ---
    blob(d, 268, 838, 196, 62, SOIL, wobble=0.16, phase=0.7)
    blob(d, 210, 856, 140, 44, SOIL_DARK, wobble=0.18, phase=2.1)
    blob(d, 330, 822, 110, 40, SOIL_LIGHT, wobble=0.15, phase=4.0)
    for _ in range(90):                                # soil crumbs
        x = rng.gauss(270, 150)
        y = rng.gauss(845, 42)
        if 40 < x < 560 and 760 < y < 940:
            r = rng.uniform(2.5, 7)
            d.ellipse(box(x - r, y - r * 0.7, x + r, y + r * 0.7),
                      fill=rng.choice([SOIL, SOIL_DARK, SOIL_LIGHT]))
    for x, y, r in [(96, 902, 9), (150, 928, 7), (470, 884, 8), (520, 856, 6), (66, 856, 6)]:
        d.ellipse(box(x - r, y - r * 0.7, x + r, y + r * 0.7), fill=SOIL_DARK)

    # --- wilted plant sprawled out of the pot mouth ---
    stems = [(-2.85, 210), (-3.05, 240), (-2.6, 185), (-3.25, 165), (-2.4, 150)]
    for ang, ln in stems:
        ex, ey = 392 + ln * math.cos(ang), 792 + ln * math.sin(ang) * 0.42
        mx, my = (392 + ex) / 2, min(792, ey) - 34
        pts = []
        for i in range(21):
            t = i / 20
            x = (1 - t) ** 2 * 392 + 2 * (1 - t) * t * mx + t ** 2 * ex
            y = (1 - t) ** 2 * 792 + 2 * (1 - t) * t * my + t ** 2 * ey
            pts.append(P(x, y))
        d.line(pts, fill=STEM, width=7 * SS)
    leaf(d, 205, 806, -2.95, 118, 30, LEAF_DARK)
    leaf(d, 168, 838, -3.3, 104, 27, LEAF)
    leaf(d, 238, 772, -2.55, 96, 25, LEAF_LIGHT)
    leaf(d, 128, 796, -2.8, 88, 23, LEAF)
    leaf(d, 262, 846, -3.45, 82, 22, LEAF_DARK)
    leaf(d, 300, 760, -2.3, 76, 20, LEAF_LIGHT)
    leaf(d, 96, 862, -3.15, 70, 19, LEAF_DARK)

    # --- terracotta pot on its side, mouth facing left-down ---
    # body: tapered tube from mouth (left) to base (right), slight tilt
    mouth = (398, 792)
    base = (566, 748)
    ux, uy = base[0] - mouth[0], base[1] - mouth[1]
    ln = math.hypot(ux, uy)
    ux, uy = ux / ln, uy / ln
    px, py = -uy, ux
    rm, rb = 92, 64                                     # mouth / base radii
    body = [P(mouth[0] + px * rm, mouth[1] + py * rm),
            P(base[0] + px * rb, base[1] + py * rb),
            P(base[0] - px * rb, base[1] - py * rb),
            P(mouth[0] - px * rm, mouth[1] - py * rm)]
    d.polygon(body, fill=TERRA)
    # shading band along the underside + highlight along the top
    under = [P(mouth[0] - px * rm, mouth[1] - py * rm),
             P(base[0] - px * rb, base[1] - py * rb),
             P(base[0] - px * rb * 0.35, base[1] - py * rb * 0.35),
             P(mouth[0] - px * rm * 0.4, mouth[1] - py * rm * 0.4)]
    d.polygon(under, fill=TERRA_DARK)
    hi = [P(mouth[0] + px * rm * 0.98, mouth[1] + py * rm * 0.98),
          P(base[0] + px * rb * 0.98, base[1] + py * rb * 0.98),
          P(base[0] + px * rb * 0.45, base[1] + py * rb * 0.45),
          P(mouth[0] + px * rm * 0.5, mouth[1] + py * rm * 0.5)]
    d.polygon(hi, fill=TERRA_LIGHT)
    # rim band near the mouth
    for t0, t1, col in [(0.0, 0.16, TERRA_DARK), (0.16, 0.22, TERRA_LIGHT)]:
        a = (mouth[0] + ux * ln * t0, mouth[1] + uy * ln * t0)
        b = (mouth[0] + ux * ln * t1, mouth[1] + uy * ln * t1)
        ra = rm + (rb - rm) * t0 + 7
        rbb = rm + (rb - rm) * t1 + 7
        d.polygon([P(a[0] + px * ra, a[1] + py * ra), P(b[0] + px * rbb, b[1] + py * rbb),
                   P(b[0] - px * rbb, b[1] - py * rbb), P(a[0] - px * ra, a[1] - py * ra)],
                  fill=col)
    # mouth opening: dark ellipse with soil still inside
    def mouth_ellipse(r_scale, fill):
        pts = []
        for i in range(40):
            a = 2 * math.pi * i / 40
            x = mouth[0] + px * rm * r_scale * math.cos(a) + ux * rm * 0.34 * r_scale * math.sin(a)
            y = mouth[1] + py * rm * r_scale * math.cos(a) + uy * rm * 0.34 * r_scale * math.sin(a)
            pts.append(P(x, y))
        d.polygon(pts, fill=fill)
    mouth_ellipse(1.0, TERRA_DARK)
    mouth_ellipse(0.86, SOIL_DARK)
    mouth_ellipse(0.62, SOIL)
    # base disc
    pts = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        x = base[0] + px * rb * math.cos(a) + ux * rb * 0.3 * math.sin(a)
        y = base[1] + py * rb * math.cos(a) + uy * rb * 0.3 * math.sin(a)
        pts.append(P(x, y))
    d.polygon(pts, fill=shade(TERRA, 0.9))
    d.ellipse(box(base[0] - 9, base[1] - 9, base[0] + 9, base[1] + 9), fill=TERRA_DARK)
    # crack lines on the pot
    d.line([P(492, 716), P(508, 748), P(496, 778)], fill=TERRA_DARK, width=4 * SS)
    d.line([P(508, 748), P(534, 762)], fill=TERRA_DARK, width=4 * SS)
    # one broken shard in front of the pot, clear of the cat
    d.polygon([P(452, 884), P(508, 862), P(522, 902), P(472, 916)], fill=TERRA)
    d.polygon([P(452, 884), P(508, 862), P(496, 888), P(466, 898)], fill=TERRA_LIGHT)

    # --- muddy paw-print trail: from the soil, straight to the cat ---
    # big prints on the rug's front band, clear of the cat's tail
    trail = [(408, 922, 0.1, 1.35), (492, 946, -0.08, 1.3), (578, 924, 0.1, 1.25),
             (660, 948, -0.06, 1.2)]
    for x, y, ang, sc in trail:
        paw_print(d, x, y, ang, sc, SOIL_DARK)
    return img


def cat(img):
    """The suspect: big, tall, chin up, eyes averted, leaf on head."""
    d = ImageDraw.Draw(img)
    img = soft_shadow(img, 782, 912, 205, 40, alpha=95)
    d = ImageDraw.Draw(img)
    cx = 778                                    # cat centre line

    # --- tail curled neatly around the front paws (statue pose) ---
    tail_pts = []
    for i in range(41):
        a = math.pi * (1.02 - 1.08 * i / 40)
        tail_pts.append(P(cx + 204 * math.cos(a), 884 + 42 * math.sin(a)))
    d.line(tail_pts, fill=FUR_DARK, width=54 * SS)
    d.line(tail_pts, fill=FUR, width=43 * SS)
    for i in range(12, 34, 8):                  # tail stripes, clear of the ends
        x, y = tail_pts[i][0] / SS, tail_pts[i][1] / SS
        d.line([P(x - 4, y - 16), P(x + 4, y + 16)], fill=FUR_DEEP, width=9 * SS)
    for end in (tail_pts[0], tail_pts[-1]):     # round caps, no spiky joints
        d.ellipse([end[0] - 26 * SS, end[1] - 24 * SS, end[0] + 26 * SS, end[1] + 24 * SS],
                  fill=FUR)
    tip = tail_pts[0]                           # cream tail tip by the muddy paw
    d.ellipse([tip[0] - 22 * SS, tip[1] - 19 * SS, tip[0] + 22 * SS, tip[1] + 19 * SS],
              fill=CREAM)

    # --- haunches + tall sitting body ---
    blob(d, cx - 128, 796, 92, 108, FUR, wobble=0.05, phase=1.2)   # left haunch
    blob(d, cx + 128, 796, 92, 108, FUR, wobble=0.05, phase=3.4)   # right haunch
    body = []
    for i in range(31):                          # right flank, neck to base
        t = i / 30
        x = cx + 104 + 66 * math.sin(math.pi * min(1.0, t * 1.15))
        body.append(P(x, 486 + 404 * t))
    for i in range(30, -1, -1):                  # left flank back up
        t = i / 30
        x = cx - 104 - 66 * math.sin(math.pi * min(1.0, t * 1.15))
        body.append(P(x, 486 + 404 * t))
    d.polygon(body, fill=FUR)
    # cream chest bib, wide at the top, tapering to a point above the legs
    bib = []
    for i in range(21):
        t = i / 20
        bib.append(P(cx + 88 * (1 - t) ** 0.65, 500 + 238 * t))
    for i in range(20, -1, -1):
        t = i / 20
        bib.append(P(cx - 88 * (1 - t) ** 0.65, 500 + 238 * t))
    d.polygon(bib, fill=CREAM)
    # flank shading + tabby stripes on the shoulders
    for sx in (-1, 1):
        for k in range(3):
            y0 = 560 + k * 62
            d.line([P(cx + sx * 148, y0), P(cx + sx * 112, y0 + 26)],
                   fill=FUR_DEEP, width=13 * SS)
    d.arc(box(cx - 176, 470, cx + 176, 920), start=300, end=60,
          fill=FUR_DARK, width=5 * SS)

    # --- front legs: two straight columns, paws side by side ---
    for sx, muddy in [(-1, True), (1, False)]:
        lx = cx + sx * 52
        d.rounded_rectangle(box(lx - 34, 640, lx + 34, 884), radius=30 * SS, fill=FUR)
        d.line([P(lx - sx * 32, 690), P(lx - sx * 32, 846)], fill=FUR_DARK, width=5 * SS)
        d.line([P(lx + sx * 32, 690), P(lx + sx * 32, 846)], fill=FUR_DARK, width=5 * SS)
        for k in range(2):                       # short diagonal leg stripes
            y0 = 716 + k * 58
            d.line([P(lx - 20, y0), P(lx + 14, y0 + 16)], fill=FUR_DEEP, width=10 * SS)
        d.ellipse(box(lx - 42, 852, lx + 42, 902), fill=CREAM)     # paw
        for tx in (-16, 0, 16):                  # toe lines
            d.line([P(lx + tx, 884), P(lx + tx, 898)], fill=shade(CREAM, 0.78),
                   width=4 * SS)
        if muddy:                                # the paw that did it
            blob(d, lx - 6, 880, 34, 17, SOIL, wobble=0.3, phase=5.0)
            blob(d, lx + 14, 892, 20, 10, SOIL_DARK, wobble=0.3, phase=1.0)
            for dx, dy in [(-38, -14), (30, -20), (-24, 12)]:
                d.ellipse(box(lx + dx - 5, 880 + dy - 4, lx + dx + 5, 880 + dy + 4),
                          fill=SOIL_DARK)

    # --- head: big, held high; chin lifted, face tipped up ---
    hx, hy = cx, 368
    for sx in (-1, 1):                           # ears, tall and alert
        ex = hx + sx * 108
        d.polygon([P(ex - sx * 58, hy - 96), P(ex + sx * 16, hy - 218),
                   P(ex + sx * 74, hy - 78)], fill=FUR)
        d.polygon([P(ex - sx * 30, hy - 104), P(ex + sx * 14, hy - 186),
                   P(ex + sx * 46, hy - 92)], fill=PINK)
        d.line([P(ex + sx * 16, hy - 218), P(ex + sx * 74, hy - 78)],
               fill=FUR_DARK, width=5 * SS)
    d.ellipse(box(hx - 158, hy - 138, hx + 158, hy + 138), fill=FUR)
    # cheek fluff
    for sx in (-1, 1):
        blob(d, hx + sx * 138, hy + 62, 44, 58, FUR, wobble=0.14, phase=sx)
    # forehead tabby stripes
    for dx, ln in [(-52, 44), (0, 54), (52, 44)]:
        d.line([P(hx + dx, hy - 128), P(hx + dx, hy - 128 + ln)],
               fill=FUR_DEEP, width=13 * SS)
    # cream muzzle, pushed up by the lifted chin
    d.ellipse(box(hx - 96, hy + 18, hx + 96, hy + 132), fill=CREAM)
    d.ellipse(box(hx - 58, hy + 66, hx + 58, hy + 140), fill=CREAM)
    # nose + tiny smug mouth (small w, chin high)
    d.polygon([P(hx - 17, hy + 44), P(hx + 17, hy + 44), P(hx, hy + 64)], fill=PINK)
    d.line([P(hx, hy + 64), P(hx, hy + 76)], fill=INK, width=5 * SS)
    d.arc(box(hx - 40, hy + 62, hx, hy + 96), start=20, end=140, fill=INK, width=6 * SS)
    d.arc(box(hx, hy + 62, hx + 40, hy + 96), start=40, end=160, fill=INK, width=6 * SS)
    # whiskers fanned wide
    for sx in (-1, 1):
        for dy, tilt in [(-6, -16), (8, 2), (22, 20)]:
            d.line([P(hx + sx * 62, hy + 58 + dy), P(hx + sx * 196, hy + 58 + dy + tilt)],
                   fill=(255, 252, 246), width=5 * SS)
    # eyes: half-lidded, pupils slid up-and-away — "wasn't me"
    for sx in (-1, 1):
        ex, ey = hx + sx * 68, hy - 18
        d.ellipse(box(ex - 34, ey - 30, ex + 34, ey + 30), fill=(255, 255, 250))
        d.ellipse(box(ex - 34, ey - 30, ex + 34, ey + 30), outline=INK, width=5 * SS)
        ix, iy = ex + 13, ey - 9                # iris pushed up-right, away from mess
        d.ellipse(box(ix - 19, iy - 19, ix + 19, iy + 19), fill=EYE)
        d.ellipse(box(ix - 7, iy - 15, ix + 7, iy + 15), fill=(30, 26, 22))
        d.ellipse(box(ix + 3, iy - 14, ix + 13, iy - 4), fill=(255, 255, 255))
        # heavy upper lid = smug innocence
        lid = [P(ex - 36, ey - 32), P(ex + 36, ey - 32), P(ex + 36, ey - 6),
               P(ex + 14, ey - 16), P(ex - 16, ey - 14), P(ex - 36, ey - 4)]
        d.polygon(lid, fill=FUR)
        d.line([P(ex - 36, ey - 4), P(ex - 16, ey - 14), P(ex + 14, ey - 16),
                P(ex + 36, ey - 6)], fill=INK, width=6 * SS)
        # raised innocent brow
        d.arc(box(ex - 34, ey - 78, ex + 34, ey - 34), start=200, end=340,
              fill=FUR_DEEP, width=8 * SS)
    # blush of pure innocence
    for sx in (-1, 1):
        bl = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bl)
        bd.ellipse(box(hx + sx * 118 - 30, hy + 34, hx + sx * 118 + 30, hy + 70),
                   fill=(244, 150, 140, 90))
        bl = bl.filter(ImageFilter.GaussianBlur(7 * SS))
        img.paste(Image.alpha_composite(img.convert("RGBA"), bl).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img)
    # THE leaf on its head — evidence it forgot
    leaf(d, hx - 30, hy - 128, -1.15, 104, 30, LEAF)
    leaf(d, hx - 30, hy - 128, -1.7, 66, 20, LEAF_LIGHT)
    d.line([P(hx - 30, hy - 128), P(hx - 44, hy - 108)], fill=STEM, width=6 * SS)
    return img


def main():
    img = Image.new("RGB", (W, W), WALL_TOP)
    img = room(img)
    img = crime_scene(img)
    img = cat(img)
    img = img.resize((S, S), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, "PNG", optimize=True)
    print(path, img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
