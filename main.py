#!/usr/bin/env python3
"""Wordless cat crime scene: the proud suspect and the evidence.

One 1024x1024 PNG, zero text. The gag is staged to read at thumbnail
size: a huge ginger cat sits statue-proud on the right — chin up, chest
out, eyes squeezed shut in smug innocence — while on the left its crime
sprawls just as big: a terracotta flowerpot knocked clean over, soil
avalanching out of its mouth across the rug, the plant sprawled flat,
and a trail of big muddy paw prints marching across the foreground
straight to the cat's one still-muddy paw. A leaf sits on its ear, a
soil smudge marks its cheek, and one muddy print is even on the wall.
Bold flat shapes, thick outlines, high contrast: teal wall, cream halo
behind the suspect, coral rug. No caption, no lettering, no bubbles.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 1024
SS = 3
W = S * SS
rng = random.Random(20261224)

# ---- palette: bold, high contrast, thumbnail-first -----------------------
TEAL_TOP = (18, 96, 104)
TEAL_BOT = (24, 122, 128)
HALO = (252, 240, 205)
FLOOR_TOP = (232, 186, 130)
FLOOR_BOT = (205, 152, 96)
FLOOR_LINE = (178, 126, 76)
RUG = (250, 236, 210)
RUG_EDGE = (216, 92, 70)
RUG_RING = (238, 170, 120)
TERRA = (204, 96, 52)
TERRA_DARK = (164, 66, 36)
TERRA_LIGHT = (232, 138, 86)
SOIL = (96, 62, 38)
SOIL_DARK = (66, 40, 24)
SOIL_LIGHT = (128, 90, 58)
LEAF = (52, 158, 84)
LEAF_DARK = (34, 122, 64)
LEAF_LIGHT = (104, 196, 110)
STEM = (44, 128, 70)
FUR = (244, 156, 62)
FUR_DARK = (214, 116, 40)
FUR_DEEP = (184, 92, 30)
CREAM = (255, 242, 220)
PINK = (246, 150, 150)
INK = (66, 38, 24)


def P(x, y):
    return (x * SS, y * SS)


def box(x0, y0, x1, y1):
    return [x0 * SS, y0 * SS, x1 * SS, y1 * SS]


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def ell(d, cx, cy, rx, ry, fill, outline=None, width=0):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
              outline=outline, width=int(width * SS) if width else 1)


def poly(d, pts, fill, outline=None, width=0):
    d.polygon([P(x, y) for x, y in pts], fill=fill, outline=outline,
              width=int(width * SS) if width else 1)


def line(d, pts, fill, width):
    d.line([P(x, y) for x, y in pts], fill=fill, width=int(width * SS),
           joint="curve")


def thick_path(d, pts, fill, width, outline=None):
    """Polyline with round joints/caps; optional darker under-stroke."""
    if outline:
        line(d, pts, outline, width + 12)
        for x, y in (pts[0], pts[-1]):
            ell(d, x, y, (width + 12) / 2, (width + 12) / 2, outline)
    line(d, pts, fill, width)
    for x, y in (pts[0], pts[-1]):
        ell(d, x, y, width / 2, width / 2, fill)


def blob(d, cx, cy, rx, ry, fill, wobble=0.12, n=30, phase=0.0, outline=None):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1.0 + wobble * math.sin(3 * a + phase) + 0.5 * wobble * math.sin(7 * a + phase * 2)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    poly(d, pts, fill, outline=outline, width=6 if outline else 0)
    return pts


def rot_ellipse_pts(cx, cy, rx, ry, angle, n=44):
    ca, sa = math.cos(angle), math.sin(angle)
    return [(cx + rx * math.cos(a) * ca - ry * math.sin(a) * sa,
             cy + rx * math.cos(a) * sa + ry * math.sin(a) * ca)
            for a in (2 * math.pi * i / n for i in range(n))]


def leaf(d, bx, by, angle, length, width, fill):
    """One big pointed leaf from base (bx,by) pointing along angle."""
    ux, uy = math.cos(angle), math.sin(angle)
    px, py = -uy, ux
    pts = []
    for t in [i / 16 for i in range(17)]:
        w = width * math.sin(math.pi * min(1.0, t * 1.1)) * (1 - 0.2 * t)
        cx, cy = bx + ux * length * t, by + uy * length * t
        pts.append((cx + px * w, cy + py * w))
    for t in [i / 16 for i in range(16, -1, -1)]:
        w = width * math.sin(math.pi * min(1.0, t * 1.1)) * (1 - 0.2 * t)
        cx, cy = bx + ux * length * t, by + uy * length * t
        pts.append((cx - px * w, cy - py * w))
    poly(d, pts, fill, outline=shade(fill, 0.62), width=5)
    tip = (bx + ux * length * 0.92, by + uy * length * 0.92)
    line(d, [(bx, by), tip], shade(fill, 0.66), 5)
    return tip


def paw_print(d, cx, cy, angle, scale, fill):
    """Big muddy paw print; toes point along `angle` (direction of travel)."""
    ux, uy = math.cos(angle), math.sin(angle)
    px, py = -uy, ux

    def at(du, dv):
        return (cx + (ux * du + px * dv) * scale,
                cy + (uy * du + py * dv) * scale)

    poly(d, [at(25 * math.cos(a), 21 * math.sin(a))
             for a in (2 * math.pi * i / 24 for i in range(24))], fill)
    for du, dv in [(29, -23), (40, -8), (40, 8), (29, 23)]:
        c = at(du, dv)
        poly(d, [(c[0] + (ux * 15 * math.cos(a) + px * 13 * math.sin(a)) * scale,
                  c[1] + (uy * 15 * math.cos(a) + py * 13 * math.sin(a)) * scale)
                 for a in (2 * math.pi * i / 20 for i in range(20))], fill)


def soft_shadow(img, cx, cy, rx, ry, alpha=80):
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
                               fill=(70, 40, 20, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(9 * SS))
    return Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB")


def room(img):
    d = ImageDraw.Draw(img)
    horizon = 668
    for y in range(0, horizon):
        t = y / horizon
        c = tuple(int(TEAL_TOP[i] + (TEAL_BOT[i] - TEAL_TOP[i]) * t) for i in range(3))
        d.line([(0, y * SS), (W, y * SS)], fill=c, width=SS)
    for y in range(horizon, S):
        t = (y - horizon) / (S - horizon)
        c = tuple(int(FLOOR_TOP[i] + (FLOOR_BOT[i] - FLOOR_TOP[i]) * t) for i in range(3))
        d.line([(0, y * SS), (W, y * SS)], fill=c, width=SS)
    # cream halo arch behind the suspect — a saint's spotlight, undeserved
    d.rounded_rectangle(box(452, 26, 1006, 672), radius=270 * SS, fill=HALO)
    d.rounded_rectangle(box(452, 26, 1006, 672), radius=270 * SS,
                        outline=shade(HALO, 0.86), width=8 * SS)
    # skirting + floor boards
    d.rectangle(box(0, horizon - 22, S, horizon), fill=(240, 226, 196))
    d.line([P(0, horizon - 22), P(S, horizon - 22)], fill=shade(TEAL_BOT, 0.7), width=4 * SS)
    for y in range(horizon + 62, S, 64):
        d.line([P(0, y), P(S, y)], fill=FLOOR_LINE, width=3 * SS)
    # one muddy paw print on the wall — the evidence climbs
    paw_print(d, 168, 300, -0.5, 1.15, SOIL_DARK)
    paw_print(d, 292, 196, -0.5, 0.95, shade(SOIL_DARK, 1.25))
    # big rug the whole crime sprawls across
    ell(d, 512, 872, 502, 146, RUG_EDGE)
    ell(d, 512, 868, 478, 132, RUG)
    ell(d, 512, 868, 418, 104, RUG, outline=RUG_RING, width=7)
    return img


def crime_scene(img):
    d = ImageDraw.Draw(img)
    img = soft_shadow(img, 300, 856, 300, 52, alpha=70)
    d = ImageDraw.Draw(img)

    # ---- soil avalanche pouring from the pot mouth to bottom-left ----
    blob(d, 250, 838, 238, 84, SOIL, wobble=0.14, phase=0.7, outline=SOIL_DARK)
    blob(d, 176, 866, 168, 60, SOIL_DARK, wobble=0.16, phase=2.1)
    blob(d, 330, 806, 138, 52, SOIL_LIGHT, wobble=0.13, phase=4.0)
    blob(d, 250, 788, 96, 40, SOIL, wobble=0.15, phase=1.3)
    blob(d, 120, 900, 92, 42, SOIL_DARK, wobble=0.2, phase=5.2)
    blob(d, 330, 892, 104, 40, SOIL, wobble=0.2, phase=0.4)
    blob(d, 452, 862, 72, 34, SOIL_LIGHT, wobble=0.2, phase=3.3)
    for _ in range(110):
        x, y = rng.gauss(250, 180), rng.gauss(848, 52)
        if 24 < x < 600 and 736 < y < 962:
            r = rng.uniform(3, 9)
            ell(d, x, y, r, r * 0.7, rng.choice([SOIL, SOIL_DARK, SOIL_LIGHT]))
    for x, y, r in [(70, 934, 12), (150, 962, 9), (520, 908, 10), (574, 872, 8)]:
        ell(d, x, y, r, r * 0.7, SOIL_DARK)

    # ---- plant sprawled flat out of the mouth, leaves big and limp ----
    mouth = (330, 688)
    stems = [(-2.75, 262), (-3.0, 288), (-2.5, 238), (-3.25, 212), (-2.3, 196)]
    for ang, ln in stems:
        ex, ey = mouth[0] + ln * math.cos(ang), mouth[1] + ln * math.sin(ang) * 0.5
        mx, my = (mouth[0] + ex) / 2, min(mouth[1], ey) - 46
        pts = [((1 - t) ** 2 * mouth[0] + 2 * (1 - t) * t * mx + t ** 2 * ex,
                (1 - t) ** 2 * mouth[1] + 2 * (1 - t) * t * my + t ** 2 * ey)
               for t in (i / 20 for i in range(21))]
        line(d, pts, STEM, 10)
    leaf(d, 196, 660, -2.95, 158, 44, LEAF_DARK)
    leaf(d, 164, 716, -3.35, 142, 40, LEAF)
    leaf(d, 196, 612, -2.55, 142, 38, LEAF_LIGHT)
    leaf(d, 140, 640, -2.75, 118, 34, LEAF)
    leaf(d, 212, 730, -3.5, 118, 32, LEAF_DARK)
    leaf(d, 262, 596, -2.3, 108, 30, LEAF_LIGHT)
    leaf(d, 168, 788, -3.15, 100, 29, LEAF_DARK)

    # ---- the pot: knocked clean over, mouth yawning at the viewer ----
    base = (548, 612)
    ux, uy = base[0] - mouth[0], base[1] - mouth[1]
    ln = math.hypot(ux, uy)
    ux, uy = ux / ln, uy / ln
    px, py = -uy, ux
    rm, rb = 138, 92
    body = [(mouth[0] + px * rm, mouth[1] + py * rm),
            (base[0] + px * rb, base[1] + py * rb),
            (base[0] - px * rb, base[1] - py * rb),
            (mouth[0] - px * rm, mouth[1] - py * rm)]
    poly(d, body, TERRA)
    under = [(mouth[0] - px * rm, mouth[1] - py * rm),
             (base[0] - px * rb, base[1] - py * rb),
             (base[0] - px * rb * 0.3, base[1] - py * rb * 0.3),
             (mouth[0] - px * rm * 0.35, mouth[1] - py * rm * 0.35)]
    poly(d, under, TERRA_DARK)
    hi = [(mouth[0] + px * rm * 0.97, mouth[1] + py * rm * 0.97),
          (base[0] + px * rb * 0.97, base[1] + py * rb * 0.97),
          (base[0] + px * rb * 0.42, base[1] + py * rb * 0.42),
          (mouth[0] + px * rm * 0.48, mouth[1] + py * rm * 0.48)]
    poly(d, hi, TERRA_LIGHT)
    for t0, t1, col in [(0.0, 0.17, TERRA_DARK), (0.17, 0.24, TERRA_LIGHT)]:
        a = (mouth[0] + ux * ln * t0, mouth[1] + uy * ln * t0)
        b = (mouth[0] + ux * ln * t1, mouth[1] + uy * ln * t1)
        ra = rm + (rb - rm) * t0 + 5
        rbb = rm + (rb - rm) * t1 + 5
        poly(d, [(a[0] + px * ra, a[1] + py * ra), (b[0] + px * rbb, b[1] + py * rbb),
                 (b[0] - px * rbb, b[1] - py * rbb), (a[0] - px * ra, a[1] - py * ra)], col)
    # body outline (mouth ellipse drawn over the left edge after)
    line(d, [body[0], body[1]], INK, 7)
    line(d, [body[3], body[2]], INK, 7)
    # base disc + drainage hole
    poly(d, rot_ellipse_pts(base[0], base[1], rb * 0.34, rb, math.atan2(uy, ux)),
         shade(TERRA, 0.88), outline=INK, width=6)
    # crack zigzag
    line(d, [(472, 566), (496, 612), (478, 658)], TERRA_DARK, 7)
    line(d, [(496, 612), (526, 634)], TERRA_DARK, 7)
    # mouth: dark opening, soil still heaped inside, thick rim
    ang = math.atan2(uy, ux)
    poly(d, rot_ellipse_pts(mouth[0], mouth[1], rm * 0.42, rm, ang), TERRA_DARK,
         outline=INK, width=7)
    poly(d, rot_ellipse_pts(mouth[0], mouth[1], rm * 0.36, rm * 0.86, ang), SOIL_DARK)
    blob(d, mouth[0] - 6, mouth[1] + 34, 44, 78, SOIL, wobble=0.18, phase=2.6)
    blob(d, mouth[0] - 14, mouth[1] + 66, 30, 46, SOIL_LIGHT, wobble=0.2, phase=0.9)
    # broken shard in front, unmistakable
    poly(d, [(438, 852), (512, 826), (528, 876), (462, 896)], TERRA,
         outline=INK, width=6)
    poly(d, [(438, 852), (512, 826), (496, 858), (458, 870)], TERRA_LIGHT)

    # ---- paw-print trail: big prints marching to the suspect ----
    trail = [(302, 946, -0.18, 0.98), (412, 922, 0.1, 0.95),
             (516, 950, -0.14, 0.92), (606, 918, 0.08, 0.86)]
    for x, y, a, sc in trail:
        paw_print(d, x, y, a, sc, SOIL_DARK)
    return img


def cat(img):
    d = ImageDraw.Draw(img)
    img = soft_shadow(img, 782, 946, 228, 40, alpha=85)
    d = ImageDraw.Draw(img)
    cx = 778

    # ---- haunches + proud pear body, chest puffed ----
    blob(d, cx - 142, 822, 104, 118, FUR, wobble=0.04, phase=1.2, outline=INK)
    blob(d, cx + 142, 822, 104, 118, FUR, wobble=0.04, phase=3.4, outline=INK)
    body = []
    for i in range(31):
        t = i / 30
        body.append((cx + 118 + 84 * math.sin(math.pi * min(1.0, t * 1.12)),
                     478 + 452 * t))
    for i in range(30, -1, -1):
        t = i / 30
        body.append((cx - 118 - 84 * math.sin(math.pi * min(1.0, t * 1.12)),
                     478 + 452 * t))
    poly(d, body, FUR, outline=INK, width=7)
    for sx in (-1, 1):                       # bold shoulder stripes
        for k in range(3):
            y0 = 566 + k * 70
            line(d, [(cx + sx * 172, y0), (cx + sx * 128, y0 + 30)], FUR_DEEP, 17)

    # ---- tail: thick, striped, curling up the right side then across
    #      the front like a statue's — tip pointing at the muddy paw ----
    tail = [(962, 836), (954, 904), (862, 950), (742, 958), (652, 944)]
    thick_path(d, tail, FUR, 68, outline=INK)
    for x, y, a in [(960, 872, 0.4), (908, 930, 0.95),
                    (806, 954, 1.4), (712, 952, 1.55)]:
        line(d, [(x - 30 * math.cos(a), y - 30 * math.sin(a)),
                 (x + 30 * math.cos(a), y + 30 * math.sin(a))], FUR_DEEP, 17)
    poly(d, rot_ellipse_pts(652, 944, 40, 32, -0.18), CREAM, outline=INK,
         width=6)   # cream tip, part of the band


    # ---- front legs: straight columns, paws planted side by side ----
    for sx, muddy in [(-1, True), (1, False)]:
        lx = cx + sx * 60
        d.rounded_rectangle(box(lx - 46, 664, lx + 46, 892), radius=40 * SS,
                            fill=FUR, outline=INK, width=7 * SS)
        for k in range(2):
            y0 = 726 + k * 66
            line(d, [(lx - 24, y0), (lx + 18, y0 + 20)], FUR_DEEP, 13)
        ell(d, lx, 892, 54, 34, CREAM, outline=INK, width=7)
        for tx in (-20, 0, 20):
            line(d, [(lx + tx, 906), (lx + tx, 922)], shade(CREAM, 0.72), 6)
        if muddy:                            # the paw that did it
            blob(d, lx - 8, 888, 42, 24, SOIL, wobble=0.28, phase=5.0)
            blob(d, lx + 16, 902, 24, 13, SOIL_DARK, wobble=0.3, phase=1.0)
            for dx, dy in [(-46, -20), (38, -26), (-30, 16)]:
                ell(d, lx + dx, 888 + dy, 7, 6, SOIL_DARK)

    # cream chest bib drawn over the leg tops (not a napkin)
    bib = [(cx + 86 * (1 - t) ** 0.6, 506 + 196 * t)
           for t in (i / 20 for i in range(21))]
    bib += [(cx - 86 * (1 - t) ** 0.6, 506 + 196 * t)
            for t in (i / 20 for i in range(20, -1, -1))]
    poly(d, bib, CREAM)

    # ---- head: big, chin high, smug closed eyes, leaf on ear ----
    hx, hy = cx, 344
    for sx in (-1, 1):
        ex = hx + sx * 132
        poly(d, [(ex - sx * 68, hy - 104), (ex + sx * 24, hy - 262),
                 (ex + sx * 88, hy - 82)], FUR, outline=INK, width=7)
        poly(d, [(ex - sx * 36, hy - 112), (ex + sx * 22, hy - 222),
                 (ex + sx * 54, hy - 96)], PINK)
    ell(d, hx, hy, 186, 168, FUR, outline=INK, width=7)
    for dx, ln in [(-62, 52), (0, 64), (62, 52)]:   # forehead stripes
        line(d, [(hx + dx, hy - 158), (hx + dx, hy - 158 + ln)], FUR_DEEP, 17)
    # cream muzzle riding high on the lifted chin
    ell(d, hx, hy + 78, 112, 76, CREAM)
    ell(d, hx, hy + 118, 66, 44, CREAM)
    # soil smudge on the left cheek — missed a spot
    blob(d, hx - 104, hy + 104, 24, 16, SOIL, wobble=0.3, phase=3.1)
    ell(d, hx - 76, hy + 124, 7, 6, SOIL_DARK)
    # nose up, tiny smug asymmetric smile
    poly(d, [(hx - 21, hy + 44), (hx + 21, hy + 44), (hx, hy + 70)], PINK,
         outline=INK, width=5)
    line(d, [(hx, hy + 70), (hx, hy + 84)], INK, 7)
    d.arc(box(hx - 52, hy + 66, hx + 2, hy + 112), start=15, end=150,
          fill=INK, width=8 * SS)
    d.arc(box(hx - 2, hy + 66, hx + 58, hy + 106), start=30, end=165,
          fill=INK, width=8 * SS)
    # whiskers fanned wide and proud
    for sx in (-1, 1):
        for dy, tilt in [(-10, -26), (6, 0), (22, 26)]:
            line(d, [(hx + sx * 76, hy + 66 + dy),
                     (hx + sx * 238, hy + 66 + dy + tilt)], (255, 252, 246), 7)
    # eyes squeezed shut in blissful innocence + raised brows
    for sx in (-1, 1):
        ex, ey = hx + sx * 82, hy - 16
        d.arc(box(ex - 44, ey - 34, ex + 44, ey + 40), start=195, end=345,
              fill=INK, width=13 * SS)
        d.arc(box(ex - 40, ey - 92, ex + 40, ey - 44), start=200, end=340,
              fill=FUR_DEEP, width=8 * SS)
    # blush
    for sx in (-1, 1):
        bl = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        ImageDraw.Draw(bl).ellipse(
            box(hx + sx * 138 - 36, hy + 40, hx + sx * 138 + 36, hy + 82),
            fill=(244, 140, 130, 95))
        bl = bl.filter(ImageFilter.GaussianBlur(8 * SS))
        img = Image.alpha_composite(img.convert("RGBA"), bl).convert("RGB")
    d = ImageDraw.Draw(img)
    # THE leaf, draped over the left ear — evidence it forgot
    leaf(d, hx - 138, hy - 178, -2.35, 124, 40, LEAF)
    leaf(d, hx - 126, hy - 162, -1.6, 80, 28, LEAF_LIGHT)
    return img


def main():
    img = Image.new("RGB", (W, W), TEAL_TOP)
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
