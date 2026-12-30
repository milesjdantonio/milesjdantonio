"""A rainbow spiral goes round a tree, then follows a hand: a closed fist holds it and an open one lets it go."""
import colorsys, math, random
from PIL import Image, ImageChops, ImageDraw
from engine import Frame
from .kit import (W, Said, beam, blank, ease, edge_of, finish, glow, hand, listen, night, projector, shape, span, status, trace, widen)

NAME, SECONDS = "light spiral", 12.5
SAID = Said(['"Hey Vega, make a rainbow spiral spin around that tree.', ' Close my fist, bring it to my hand. Open it, send it back."'])
# when each thing happens, in seconds
SEEN = SAID.ready
SPIN = SEEN + .7
FIST, CAUGHT, OPEN, BACK = 6.9, 7.9, 9.4, 10.4
CX, TOP, BASE, HALF = 500, 62, 312, 118      # the tree
MID = (CX, (TOP + BASE) / 2 + 10)


def _tree(d):
    for a, b, half in ((0, .46, .52), (.22, .74, .78), (.50, 1, 1)):
        y0, y1 = TOP + (BASE - TOP) * a, TOP + (BASE - TOP) * b
        d.polygon([(CX, y0), (CX + HALF * half, y1), (CX, y1 + 7), (CX - HALF * half, y1)], fill=255)


TREE = shape(_tree)
EDGE = edge_of(TREE)


def yard():
    """Everything that never moves: the night, the ground, the tree and the projector."""
    im, rnd = night(stars=26), random.Random(4)
    d = ImageDraw.Draw(im)
    d.rectangle([CX - 17, BASE, CX + 17, 344], fill=(176, 112, 66))
    shade = blank((46, 132, 62))
    s = ImageDraw.Draw(shade)
    for k in (.46, .74, 1):
        y = TOP + (BASE - TOP) * k
        s.rectangle([0, y - 22, W, y + 8], fill=(26, 82, 44))
    for _ in range(420):                     # needles
        x, y = rnd.randrange(CX - HALF, CX + HALF), rnd.randrange(TOP, BASE)
        s.line([(x, y), (x + rnd.choice((-7, 7)), y + 9)], fill=(84, 180, 84), width=4)
    im.paste(shade, (0, 0), TREE)
    projector(im)
    return im


YARD = yard()
LIT = YARD.copy()
beam(LIT, (CX - 14, TOP), (CX - 118, BASE), TREE)


def spiral(im, t, size):
    """Bands of light that wind up the tree. They only show on the near side, so they seem to go round it."""
    light = blank()
    d = ImageDraw.Draw(light)
    turn = math.floor(t * 4) / 4 * 2.6
    for i in range(1500):
        u = i / 1500
        a = u * 5 * math.tau - turn
        if abs(u - .5) > size / 2 or math.sin(a) < 0:
            continue
        r = 14 + (HALF + 4) * (1 - u)
        x, y = CX + math.cos(a) * r, BASE - 6 - u * (BASE - TOP - 14) + math.sin(a) * 13
        w = 10 + 3 * (1 - u)
        c = tuple(int(v * 255) for v in colorsys.hsv_to_rgb(u * .86, .78 - .28 * max(0, 1 - abs(u * .86 - .66) / .12), 1))
        d.ellipse([x - w, y - w * .72, x + w, y + w * .72], fill=c)
    shown = Image.composite(light, blank(), TREE)
    solid = shown.convert("L").point(lambda v: 255 if v > 8 else 0)
    im.paste(LIT.point(lambda v: int(v * .72)), (0, 0), TREE)            # the tree dims so the light stands out
    im.paste((0, 0, 0), (0, 0), ImageChops.multiply(TREE, widen(solid, 6)))
    im.paste(shown, (0, 0), solid)


def orb(im, x, y, t):
    glow(im, (150, 110, 255), shape(lambda d: d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=150)), 10)
    d = ImageDraw.Draw(im)
    for r, h in ((29, 0), (23, .13), (17, .4), (11, .55)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(v * 255) for v in colorsys.hsv_to_rgb((h + math.floor(t * 4) * .07) % 1, .75, 1)))
    d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255))


def hand_at(t):
    x = 830 + 260 * (1 - span(t, 5.6, 6.4)) + 260 * span(t, 11.2, 12)
    k = min(1, max(0, (t - CAUGHT) / (OPEN - CAUGHT)))
    return x + math.sin(k * math.tau) * 46, 226 - math.sin(k * math.pi) * 34


def scene(t):
    im = (LIT if t >= SEEN else YARD).copy()
    size = span(t, SPIN, SPIN + 1) if t < FIST else 1 - span(t, FIST, FIST + .6) if t < BACK else span(t, BACK, BACK + .7)
    if size > .03:
        spiral(im, t, size)
    if SEEN <= t < SPIN + .5:
        trace(im, EDGE, MID, span(t, SEEN, SEEN + .6))
    listen(im, t, SAID, MID)
    x, y = hand_at(t)
    if 5.6 < t < 12:
        hand(im, x, y, FIST <= t < OPEN, CAUGHT <= t < OPEN)
    if FIST + .4 <= t < BACK + .15:
        k = ease((t - FIST - .4) / (CAUGHT - FIST - .4)) if t < CAUGHT else 1 - span(t, OPEN, BACK)
        orb(im, CX + (x - CX) * k, MID[1] + (y - 66 - MID[1]) * k - math.sin(k * math.pi) * 50, t)
    return im


def frame(t):
    f = Frame()
    f.picture(scene(t))
    SAID.show(f, t, None if t < SPIN else 1 if FIST <= t < BACK else 0)
    return finish(f, NAME, status(t, SAID, (SEEN, "found the tree"), (SPIN, "spiral on"), (FIST, "fist closed"),
                                  (CAUGHT, "you are holding it"), (OPEN, "hand open"), (BACK, "spiral on")))
