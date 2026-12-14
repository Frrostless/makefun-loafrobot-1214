#!/usr/bin/env python3
"""Loaf Achieved, version 1 (front hero composition, champion).

A tiny flour-dusted kitchen robot proudly hoists a lopsided
sourdough loaf. Drawn procedurally with Pillow at 2x and
downscaled to 1024x1024 for clean edges.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersampling factor
W = H = 1024
VARIANT = 1  # 1 front hero, 2 tiptoe overhead, 3 close-up


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(img, top, bottom):
    d = ImageDraw.Draw(img)
    for y in range(img.height):
        d.line([(0, y), (img.width, y)], fill=lerp(top, bottom, y / img.height))


def blob(d, cx, cy, r, fill, seed=0, wobble=0.12):
    rnd = random.Random(seed)
    pts = []
    for i in range(24):
        a = 2 * math.pi * i / 24
        rr = r * (1 + rnd.uniform(-wobble, wobble))
        pts.append((sc(cx + rr * math.cos(a)), sc(cy + rr * math.sin(a) * 0.8)))
    d.polygon(pts, fill=fill)


def speckles(d, cx, cy, rx, ry, n, seed, alpha_white=True):
    rnd = random.Random(seed)
    for _ in range(n):
        x = cx + rnd.gauss(0, rx / 2)
        y = cy + rnd.gauss(0, ry / 2)
        r = rnd.uniform(2, 7)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 252, 245, 220))


def kitchen(img):
    d = ImageDraw.Draw(img, "RGBA")
    gradient(img, (250, 214, 165), (238, 178, 128))
    # arched window, left, with morning light
    d.rounded_rectangle(box(70, 90, 330, 470), radius=sc(120), fill=(255, 236, 190))
    d.rounded_rectangle(box(92, 112, 308, 448), radius=sc(100), fill=(255, 246, 214))
    d.line([sc(200), sc(120), sc(200), sc(448)], fill=(214, 164, 110), width=sc(10))
    d.line([sc(96), sc(290), sc(304), sc(290)], fill=(214, 164, 110), width=sc(10))
    d.ellipse(box(120, 150, 190, 220), fill=(255, 214, 120))  # sun
    rays = Image.new("RGBA", img.size, (0, 0, 0, 0))  # light rays, composited
    rd = ImageDraw.Draw(rays)
    for i in range(3):
        rd.polygon([(sc(330), sc(160 + i * 110)), (sc(760), sc(330 + i * 110)),
                    (sc(760), sc(410 + i * 110)), (sc(330), sc(240 + i * 110))],
                   fill=(255, 240, 200, 52))
    img.alpha_composite(rays)
    d = ImageDraw.Draw(img, "RGBA")
    # shelf with jars, right
    d.rounded_rectangle(box(680, 250, 970, 272), radius=sc(8), fill=(150, 98, 62))
    for i, (jx, col) in enumerate([(700, (232, 190, 130)), (780, (205, 140, 95)),
                                   (855, (240, 220, 180))]):
        d.rounded_rectangle(box(jx, 175, jx + 62, 250), radius=sc(14), fill=col)
        d.rounded_rectangle(box(jx + 8, 158, jx + 54, 178), radius=sc(8), fill=(120, 78, 48))
    # hanging pan + whisk
    d.line([sc(905), sc(90), sc(905), sc(150)], fill=(110, 80, 60), width=sc(6))
    d.ellipse(box(858, 150, 952, 244), fill=(96, 104, 112))
    d.ellipse(box(874, 166, 936, 228), fill=(130, 140, 150))
    # bunting
    cols = [(214, 96, 84), (240, 180, 90), (110, 168, 150), (232, 140, 160)]
    for i in range(9):
        x = 360 + i * 72
        y = 66 + 26 * math.sin(i / 8 * math.pi)
        d.polygon([(sc(x), sc(y)), (sc(x + 56), sc(y + 4)), (sc(x + 28), sc(y + 58))],
                  fill=cols[i % 4])
    # counter
    d.rectangle(box(0, 800, 1024, 1024), fill=(166, 110, 70))
    d.rectangle(box(0, 800, 1024, 828), fill=(190, 132, 86))
    for i in range(6):
        d.line([sc(0), sc(862 + i * 30), sc(1024), sc(856 + i * 30)],
               fill=(146, 94, 58), width=sc(3))
    # tipped flour sack, left of counter
    d.polygon([(sc(96), sc(800)), (sc(120), sc(700)), (sc(215), sc(688)),
               (sc(238), sc(800))], fill=(238, 226, 200))
    d.polygon([(sc(120), sc(700)), (sc(215), sc(688)), (sc(205), sc(730)),
               (sc(132), sc(740))], fill=(255, 252, 244))
    blob(d, 255, 812, 58, (255, 252, 244), seed=7)
    blob(d, 330, 828, 40, (255, 252, 244), seed=8)
    # rolling pin, right
    d.rounded_rectangle(box(760, 846, 950, 884), radius=sc(19), fill=(222, 178, 128))
    d.rounded_rectangle(box(716, 856, 762, 874), radius=sc(9), fill=(170, 116, 72))
    d.rounded_rectangle(box(948, 856, 994, 874), radius=sc(9), fill=(170, 116, 72))
    speckles(d, 512, 845, 420, 40, 90, seed=11)


def loaf_layer(tilt):
    """Lopsided sourdough on its board, drawn on a transparent layer."""
    lay = Image.new("RGBA", (sc(560), sc(360)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    # board
    d.rounded_rectangle(box(30, 268, 530, 306), radius=sc(18), fill=(176, 124, 78))
    d.rounded_rectangle(box(30, 268, 530, 284), radius=sc(14), fill=(202, 150, 98))
    # loaf body: big sagging dome, heavy on the left, sliding right
    d.pieslice(box(70, 60, 500, 330), 180, 360, fill=(196, 124, 62))
    d.ellipse(box(70, 150, 500, 292), fill=(196, 124, 62))
    d.pieslice(box(96, 84, 474, 322), 180, 360, fill=(222, 156, 84))
    d.ellipse(box(96, 158, 474, 288), fill=(222, 156, 84))
    # golden top highlight
    d.pieslice(box(140, 96, 430, 300), 185, 330, fill=(238, 182, 104))
    # scoring slashes with pale crumb
    for i, x in enumerate([180, 265, 350]):
        d.arc(box(x - 58, 96 + i * 6, x + 58, 196 + i * 6), 200, 340,
              fill=(250, 228, 182), width=sc(17))
        d.arc(box(x - 58, 92 + i * 6, x + 58, 192 + i * 6), 200, 340,
              fill=(255, 242, 210), width=sc(8))
    # flour dusting + a drip of dough escaping on the low side
    speckles(d, 285, 150, 300, 90, 70, seed=21)
    blob(d, 486, 262, 30, (232, 170, 96), seed=22)
    blob(d, 452, 282, 20, (232, 170, 96), seed=23)
    return lay.rotate(tilt, resample=Image.BICUBIC, expand=True)


def robot(img, cx, base, scale, arm_lift):
    """Flour-dusted robot centred at cx, feet at base. Returns board centre."""
    d = ImageDraw.Draw(img, "RGBA")
    u = scale  # unit multiplier

    def X(v):
        return cx + v * u

    def Y(v):
        return base + v * u

    # soft shadow
    d.ellipse(box(X(-190), Y(-26), X(190), Y(16)), fill=(120, 72, 40, 90))
    # legs + feet (tiptoe when arm_lift is high)
    toe = 14 if arm_lift > 40 else 0
    for sgn in (-1, 1):
        d.line([sc(X(sgn * 62)), sc(Y(-92)), sc(X(sgn * 70)), sc(Y(-24 - toe))],
               fill=(86, 128, 134), width=int(sc(30 * u)))
        d.rounded_rectangle(box(X(sgn * 70 - 52), Y(-34 - toe), X(sgn * 70 + 52),
                                Y(-6 - toe)), radius=sc(14 * u), fill=(64, 102, 110))
    # body: rounded teal shell
    d.rounded_rectangle(box(X(-148), Y(-372), X(148), Y(-84)), radius=sc(86 * u),
                        fill=(104, 170, 168))
    d.rounded_rectangle(box(X(-148), Y(-372), X(148), Y(-84)), radius=sc(86 * u),
                        outline=(70, 128, 128), width=int(sc(6 * u)))
    d.ellipse(box(X(-120), Y(-356), X(20), Y(-220)), fill=(140, 198, 194, 120))
    # belly dial
    d.ellipse(box(X(-34), Y(-196), X(34), Y(-128)), fill=(250, 240, 214))
    d.ellipse(box(X(-34), Y(-196), X(34), Y(-128)), outline=(170, 120, 70),
              width=int(sc(5 * u)))
    d.line([sc(X(0)), sc(Y(-162)), sc(X(20)), sc(Y(-182))], fill=(214, 96, 84),
           width=int(sc(6 * u)))
    # apron, flour-dusted
    d.polygon([(sc(X(-104)), sc(Y(-330))), (sc(X(104)), sc(Y(-330))),
               (sc(X(126)), sc(Y(-104))), (sc(X(-126)), sc(Y(-104)))],
              fill=(250, 244, 228))
    d.rectangle(box(X(-104), Y(-330), X(104), Y(-306)), fill=(232, 140, 120))
    d.rounded_rectangle(box(X(-52), Y(-196), X(52), Y(-128)), radius=sc(12 * u),
                        outline=(214, 180, 150), width=int(sc(5 * u)))
    blob(d, X(-60), Y(-250), 44 * u, (255, 255, 250, 235), seed=31)
    blob(d, X(66), Y(-170), 36 * u, (255, 255, 250, 235), seed=32)
    speckles(d, cx, Y(-220), 200 * u, 190 * u, 60, seed=33)
    # neck + head dome
    d.rectangle(box(X(-40), Y(-404), X(40), Y(-362)), fill=(86, 128, 134))
    d.rounded_rectangle(box(X(-158), Y(-612), X(158), Y(-392)), radius=sc(104 * u),
                        fill=(246, 238, 220))
    d.rounded_rectangle(box(X(-158), Y(-612), X(158), Y(-392)), radius=sc(104 * u),
                        outline=(196, 168, 128), width=int(sc(6 * u)))
    # ear knobs + antenna with a wheat sprig
    for sgn in (-1, 1):
        d.ellipse(box(X(sgn * 158 - 26), Y(-528), X(sgn * 158 + 26), Y(-476)),
                  fill=(214, 96, 84))
    d.line([sc(X(0)), sc(Y(-612)), sc(X(6)), sc(Y(-640))], fill=(120, 90, 64),
           width=int(sc(8 * u)))
    for i in range(4):
        yy = Y(-640 - i * 12)
        for sgn in (-1, 1):
            d.ellipse(box(X(6 + sgn * 4 - 11), yy - 16 * u, X(6 + sgn * 4 + 11), yy),
                      fill=(238, 190, 96))
    # face screen
    d.rounded_rectangle(box(X(-126), Y(-578), X(126), Y(-424)), radius=sc(72 * u),
                        fill=(52, 64, 78))
    # left eye: big and glowing; right eye: proud squint
    glow_mask = Image.new("L", img.size, 0)
    gd = ImageDraw.Draw(glow_mask)
    gd.ellipse(box(X(-92), Y(-548), X(-24), Y(-470)), fill=170)
    glow_mask = glow_mask.filter(ImageFilter.GaussianBlur(sc(16)))
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", img.size, v)
                                             for v in (255, 196, 92)] + [glow_mask]))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(X(-86), Y(-542), X(-30), Y(-476)), fill=(255, 214, 120))
    d.ellipse(box(X(-72), Y(-530), X(-44), Y(-492)), fill=(255, 244, 200))
    d.arc(box(X(26), Y(-540), X(96), Y(-470)), 20, 160, fill=(255, 214, 120),
          width=int(sc(13 * u)))
    # proud open smile + rosy cheeks
    d.chord(box(X(-44), Y(-512), X(50), Y(-428)), 10, 170, fill=(255, 170, 140))
    d.ellipse(box(X(-24), Y(-478), X(30), Y(-440)), fill=(232, 120, 110))
    d.ellipse(box(X(-122), Y(-486), X(-74), Y(-452)), fill=(244, 150, 140, 170))
    d.ellipse(box(X(76), Y(-486), X(124), Y(-452)), fill=(244, 150, 140, 170))
    # flour on the face: a white handprint-ish patch + dusting
    blob(d, X(96), Y(-566), 40 * u, (255, 255, 250, 240), seed=41)
    blob(d, X(-118), Y(-452), 26 * u, (255, 255, 250, 230), seed=42)
    speckles(d, cx, Y(-560), 260 * u, 120 * u, 46, seed=43)
    # arms hoisting the board: shoulder -> elbow -> mitt under board
    board_y = Y(-430 - arm_lift)
    for sgn in (-1, 1):
        sh = (X(sgn * 140), Y(-330))
        el = (X(sgn * 216), Y(-330 - arm_lift * 0.55))
        hand = (X(sgn * 196), board_y + 6 * u)
        d.line([sc(sh[0]), sc(sh[1]), sc(el[0]), sc(el[1])], fill=(86, 128, 134),
               width=int(sc(34 * u)))
        d.line([sc(el[0]), sc(el[1]), sc(hand[0]), sc(hand[1])], fill=(104, 160, 162),
               width=int(sc(30 * u)))
        d.ellipse(box(el[0] - 24 * u, el[1] - 24 * u, el[0] + 24 * u, el[1] + 24 * u),
                  fill=(214, 96, 84))
        d.ellipse(box(hand[0] - 34 * u, hand[1] - 24 * u, hand[0] + 34 * u,
                      hand[1] + 24 * u), fill=(250, 244, 228))
        speckles(d, hand[0], hand[1], 56 * u, 34 * u, 12, seed=50 + sgn)
    return board_y


def flour_cloud(img, cx, cy, seed=61):
    # blur an alpha mask, not RGBA, so edges stay white instead of grey
    mask = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(mask)
    rnd = random.Random(seed)
    for _ in range(26):
        x = cx + rnd.gauss(0, 190)
        y = cy + rnd.gauss(0, 70)
        r = rnd.uniform(16, 52)
        d.ellipse(box(x - r, y - r * 0.7, x + r, y + r * 0.7),
                  fill=rnd.randint(60, 150))
    mask = mask.filter(ImageFilter.GaussianBlur(sc(10)))
    img.alpha_composite(Image.merge(
        "RGBA", [Image.new("L", img.size, 255)] * 3 + [mask]))


def steam_hearts(img, cx, cy):
    d = ImageDraw.Draw(img, "RGBA")
    for i, (dx, dy, s) in enumerate([(-150, -30, 20), (0, -78, 26), (150, -26, 18)]):
        x, y = cx + dx, cy + dy
        d.ellipse(box(x - s, y - s * 0.8, x, y + s * 0.3), fill=(244, 150, 150, 200))
        d.ellipse(box(x, y - s * 0.8, x + s, y + s * 0.3), fill=(244, 150, 150, 200))
        d.polygon([(sc(x - s * 0.92), sc(y)), (sc(x + s * 0.92), sc(y)),
                   (sc(x), sc(y + s * 1.25))], fill=(244, 150, 150, 200))


def render(variant):
    img = Image.new("RGBA", (sc(W), sc(H)), (250, 220, 180, 255))
    kitchen(img)
    if variant == 1:
        cx, base, scale, lift, tilt = 512, 884, 0.80, 196, -7
    elif variant == 2:
        cx, base, scale, lift, tilt = 500, 892, 0.78, 238, 9
    else:
        cx, base, scale, lift, tilt = 452, 1012, 1.04, 206, -10
    board_y = robot(img, cx, base, scale, lift)
    loaf = loaf_layer(tilt)
    lw = int(sc(520 * scale))
    loaf = loaf.resize((lw, int(loaf.height * lw / loaf.width)), Image.LANCZOS)
    img.alpha_composite(loaf, (int(sc(cx) - lw / 2), int(sc(board_y) - loaf.height + sc(30 * scale))))
    flour_cloud(img, cx, board_y - 190 * scale)
    steam_hearts(img, cx, board_y - 300 * scale)
    # warm vignette: dark only outside a soft central ellipse
    vig = Image.new("L", img.size, 64)
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-180, -140, 1204, 1164), fill=0)
    vig = vig.filter(ImageFilter.GaussianBlur(sc(70)))
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", img.size, v)
                                             for v in (120, 60, 30)] + [vig]))
    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    render(VARIANT).save(os.path.join(out, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
