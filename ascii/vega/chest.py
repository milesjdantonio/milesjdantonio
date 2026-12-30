"""Projection mapping on a cardboard box: it becomes a treasure chest, and opens when someone knocks on it.

Each side is painted flat and then stretched onto that side of the box, so no light ever leaves the cardboard. The open
lid is a trick painted on top of the box, not something above it.
"""
import math, random
from PIL import Image, ImageDraw
from engine import Frame
from .kit import (W, H, Said, beam, finish, grow, hand, listen, night, projector, shape, span, status, trace)

NAME, SECONDS = "treasure chest", 12
SAID = Said(['"Hey Vega, turn this cardboard box into a treasure chest.', ' When I knock on it, open it."'])
SEEN = SAID.ready
BUILT = SEEN + .7
KNOCKS = [BUILT + 2.1, BUILT + 2.7]
OPEN = KNOCKS[1] + .4
FW, FH, DX, DY = 368, 160, 84, 88            # the front's size, and how far the back is shifted
FX, FY = 316, 182                            # the front's top left corner
# each side's corner, the way across it and the way down it, and its size when flat
FRONT = ((FX, FY), (FW, 0), (0, FH), (FW, FH))
TOP = ((FX + DX, FY - DY), (FW, 0), (-DX, DY), (FW, DY))
SIDE = ((FX + FW, FY), (DX, -DY), (0, FH), (DX, FH))


def corners(side):
    (x, y), (ax, ay), (bx, by), _ = side
    return [(x, y), (x + ax, y + ay), (x + ax + bx, y + ay + by), (x + bx, y + by)]


def put(im, flat, side):
    """Stretches a flat picture onto one side of the box."""
    (x, y), (ax, ay), (bx, by), (w, h) = side
    n = ax * by - bx * ay
    a, b, c, d = by / n * w, -bx / n * w, -ay / n * h, ax / n * h
    warped = flat.transform((W, H), Image.Transform.AFFINE, (a, b, -a * x - b * y, c, d, -c * x - d * y), Image.Resampling.BILINEAR)
    im.paste(warped, (0, 0), shape(lambda m: m.polygon(corners(side), fill=255)))


BOX = shape(lambda d: [d.polygon(corners(s), fill=255) for s in (FRONT, TOP, SIDE)])


def _edges(d):
    for s in (FRONT, TOP, SIDE):
        d.line(corners(s) + corners(s)[:1], fill=255, width=7)


EDGE = shape(_edges)


def floor():
    im = night(floor=316, ground=(66, 58, 76), sky=(9, 9, 16))
    projector(im)
    return im


def cardboard(im):
    im = im.copy()
    for side, color in ((FRONT, (156, 112, 70)), (TOP, (196, 146, 96)), (SIDE, (112, 78, 48))):
        flat = Image.new("RGB", side[3], color)
        d = ImageDraw.Draw(flat)
        w, h = side[3]
        if side is not SIDE:                 # tape down the middle, and the folds
            d.rectangle([w / 2 - 20, 0, w / 2 + 20, h if side is TOP else 38], fill=(230, 200, 150))
        if side is TOP:
            d.line([(0, h / 2), (w, h / 2)], fill=(90, 62, 40), width=5)
        put(im, flat, side)
    return im


WOOD, GRAIN, BAND, SHINE = (168, 88, 40), (54, 26, 12), (236, 180, 62), (255, 232, 150)


def planks(size, across, wood=WOOD):
    flat = Image.new("RGB", size, wood)
    d = ImageDraw.Draw(flat)
    w, h = size
    for y in range(30, h, 30):
        d.line([(0, y), (w, y)], fill=GRAIN, width=5)
    for x in across:
        d.rectangle([x - 13, 0, x + 13, h], fill=BAND)
        for y in range(14, h, 30):
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=SHINE)
    return flat


def gold(d, w, h, t, n, seed):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(9, 15)
        c = rnd.choice([BAND, SHINE, (255, 206, 84), (214, 150, 40)])
        if rnd.random() < .16:
            c = rnd.choice([(255, 80, 96), (120, 150, 255), (200, 120, 255)])
        if math.sin(math.floor(t * 4) * 1.7 + x) > .93:
            c = (255, 255, 255)
        d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=c, outline=(120, 74, 20), width=2)


def chest(im, t):
    """The chest on the three sides of the box. open goes from 0 to 1."""
    im = im.copy()
    k = span(t, OPEN, OPEN + .7)
    top = planks((FW, DY), (28, FW - 28, FW / 2))
    if k:                                    # the lid slides away and there is gold under it
        d = ImageDraw.Draw(top)
        inside = Image.new("RGB", (FW, DY), (70, 38, 10))
        gold(ImageDraw.Draw(inside), FW, DY, t, 190, 5)
        cut = Image.new("L", (FW, DY), 0)
        ImageDraw.Draw(cut).rectangle([12, DY - 8 - (DY - 18) * k, FW - 12, DY - 8], fill=255)
        top.paste(inside, (0, 0), cut)
    put(im, top, TOP)
    side = planks((DX, FH), (DX - 14,), (128, 64, 30))
    d = ImageDraw.Draw(side)
    for y0, y1 in ((0, 12), (44, 54), (FH - 12, FH)):
        d.rectangle([0, y0, DX, y1], fill=(196, 142, 46))
    put(im, side, SIDE)
    front = planks((FW, FH), (28, FW - 28))
    d = ImageDraw.Draw(front)
    d.rectangle([0, 0, FW, 12], fill=BAND)
    d.rectangle([0, 44, FW, 54], fill=BAND)
    d.rectangle([0, FH - 12, FW, FH], fill=BAND)
    drop = 22 * k                            # the lock falls open
    m = FW / 2
    d.arc([m - 17, 22 - 8 * k, m + 17, 64], 180, 360, fill=SHINE, width=8)
    d.rounded_rectangle([m - 30, 46 + drop, m + 30, 98 + drop], 8, fill=BAND, outline=SHINE, width=5)
    d.ellipse([m - 7, 60 + drop, m + 7, 74 + drop], fill=(30, 14, 8))
    d.rectangle([m - 3, 68 + drop, m + 3, 86 + drop], fill=(30, 14, 8))
    if t > OPEN + .4:                        # coins run down the front
        rnd = random.Random(2)
        for i in range(24):
            x, at = rnd.choice([rnd.uniform(56, m - 50), rnd.uniform(m + 50, FW - 56)]), OPEN + .4 + rnd.uniform(0, 1.6)
            if t > at:
                rest = FH - 20 - rnd.uniform(0, 24)
                y = min(rest, 14 + 320 * (t - at) ** 2)
                d.ellipse([x - 12, y - 8, x + 12, y + 8], fill=rnd.choice([SHINE, (255, 206, 84)]), outline=(120, 74, 20), width=2)
    put(im, front, FRONT)
    return im


FLOOR = floor()
PLAIN = cardboard(FLOOR)
LIT = FLOOR.copy()
beam(LIT, (FX + DX, FY - DY), (FX, FY + FH - 14), BOX)
AT = (FX + (FW + DX) / 2, FY + 30)


def fist(t):
    """Where the hand is. It comes in from the right and knocks twice on the side of the box."""
    x = 836 + 260 * (1 - span(t, KNOCKS[0] - .9, KNOCKS[0] - .3)) + 260 * span(t, OPEN + .5, OPEN + 1.2)
    for k in KNOCKS:
        x -= 40 * max(0, 1 - abs(t - k) / .22)
    return x, 178


def scene(t):
    k = span(t, BUILT, BUILT + .9)
    im = PLAIN if k <= 0 else grow(PLAIN, chest(LIT, t), AT, k, None if k >= 1 else BOX, 330)
    im = im.copy()
    trace(im, EDGE, AT, span(t, SEEN, SEEN + .6) if SEEN <= t < BUILT + .5 else 0)
    x, y = fist(t)
    if x < W + 60:
        hand(im, x, y, True)
    for at in KNOCKS:
        if at <= t < at + .25:
            d = ImageDraw.Draw(im)
            for a in (-1, 0, 1):
                d.line([(x - 40 + a * 22, y - 50 - 4 * (a == 0)), (x - 46 + a * 34, y - 78 - 8 * (a == 0))], fill=(255, 255, 255), width=6)
    listen(im, t, SAID, AT, 74)
    return im


def frame(t):
    f = Frame()
    f.picture(scene(t))
    SAID.show(f, t, None if t < BUILT else 0 if t < KNOCKS[0] - .3 else 1)
    return finish(f, NAME, status(t, SAID, (SEEN, "found the box"), (BUILT, "fitting the chest to the box"), (BUILT + 1, "treasure chest"),
                                  (KNOCKS[0], "knock"), (KNOCKS[1], "knock knock"), (OPEN, "open!")))
