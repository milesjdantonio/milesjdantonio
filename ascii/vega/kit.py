"""What every HeyVega scene shares: Vega's teal light, the spoken request, the menu, and things that show up twice.

Vega behaves the way HeyVega's design says it should. A ball of light opens when it hears its name, swirls while it
thinks, and outlines the real object. Then the scene grows out of that glow. Teal always means Vega.
"""
import math, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from engine import COLS, ROWS, PX, PY

WR = 24                                      # rows of picture; the lines under it are for text
W, H = COLS * PX, WR * PY
LIGHT, OUTLINE = (0, 230, 195), (56, 255, 224)               # Lagoon
DIM, WHITE, HOT, GOLD = (96, 110, 136), (226, 232, 244), (255, 214, 120), (255, 209, 102)
MENU = ["light spiral", "castle battle", "battleship", "connect 4", "treasure chest", "pool shot"]
YY, XX = np.mgrid[0:H, 0:W].astype(float)


def ease(k):
    k = min(1, max(0, k))
    return k * k * (3 - 2 * k)


def span(t, a, b):
    """How far t is from a to b, eased, from 0 to 1."""
    return ease((t - a) / (b - a))


def mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def blank(color=(0, 0, 0)):
    return Image.new("RGB", (W, H), color)


def shape(draw):
    """A mask made by calling draw with something to draw on."""
    m = Image.new("L", (W, H), 0)
    draw(ImageDraw.Draw(m))
    return m


def glow(im, color, mask, r):
    im.paste(blank(color), (0, 0), mask.filter(ImageFilter.GaussianBlur(r)))


def widen(mask, by):
    """The same mask, grown by that many dots on every side."""
    return mask.filter(ImageFilter.BoxBlur(by)).point(lambda v: 255 if v else 0)


def edge_of(mask, by=3):
    return ImageChops.subtract(widen(mask, by), mask.filter(ImageFilter.MinFilter(3)))


def circle(center, r):
    return Image.fromarray((np.hypot(XX - center[0], YY - center[1]) < r).astype("uint8") * 255)


class Said:
    """A spoken request, and when Vega hears its name, stops listening and has thought about it."""
    def __init__(self, lines, start=.3, speed=42, think=.65):
        self.lines, self.start, self.speed = lines, start, speed
        self.heard = start + 9 / speed
        self.end = start + sum(map(len, lines)) / speed
        self.ready = self.end + think

    def show(self, f, t, hot=None):
        """Types it out. Afterwards the line numbered hot is the one that is happening."""
        left = int((t - self.start) * self.speed)
        for i, line in enumerate(self.lines):
            f.text(1 + i, 2, " " * (len(line) + 2), DIM, True)
            f.text(1 + i, 3, line[:max(0, left)], WHITE if t < self.ready else HOT if hot in (i, "all") else DIM)
            if 0 <= left < len(line):
                f.text(1 + i, 3 + left, "_", WHITE)
            left -= len(line)


def ball(im, x, y, r, t, swirl):
    """Vega's ball of light: a ring with a bright heart, and arms that turn while it thinks."""
    if r < 5:
        return
    halo = shape(lambda d: d.ellipse([x - r * 1.12, y - r * 1.12, x + r * 1.12, y + r * 1.12], fill=90))
    glow(im, LIGHT, halo, r * .16)
    x0, y0 = int(x - r * 1.1), int(y - r * 1.1)
    box = np.s_[max(0, y0):int(y + r * 1.1), max(0, x0):int(x + r * 1.1)]
    far, a = np.hypot(XX[box] - x, YY[box] - y) / r, np.arctan2(YY[box] - y, XX[box] - x)
    ring = np.exp(-((far - .9) / .085) ** 2)
    heart = np.exp(-(far / (.30 if swirl else .24 + .05 * math.sin(t * 9))) ** 2)
    arms = (.5 + .5 * np.sin(3 * a + 6.5 * far - t * 9)) ** 3 * .75 * (far < .86) * swirl
    light = np.clip(ring + heart + arms, 0, 1)[..., None]
    white = np.clip(heart - .45, 0, 1)[..., None]
    out = np.array([4, 16, 18]) * (1 - light) + np.array(OUTLINE) * light
    out = out * (1 - white) + 255 * white
    im.paste(Image.fromarray(out.clip(0, 255).astype("uint8")), (max(0, x0), max(0, y0)), Image.fromarray((far < 1.02).astype("uint8") * 255))


def listen(im, t, said, at, r=62):
    """The ball for one request: it opens on the name, swirls when the talking stops, then sinks into the object."""
    if said.heard <= t < said.ready + .3:
        size = r * span(t, said.heard - .1, said.heard + .3) * (1 - span(t, said.ready, said.ready + .3))
        ball(im, *at, size, t, 1 if t >= said.end else 0)


def trace(im, edge, at, k):
    """Vega's outline, spreading along an object's edge from the point where the ball was."""
    if k > 0:
        im.paste(blank(OUTLINE), (0, 0), ImageChops.multiply(edge, circle(at, k * W * .62)))


def grow(before, after, at, k, area=None, far=None):
    """The scene growing out of Vega's glow, with a teal rim where it is still arriving."""
    if k <= 0:
        return before.copy()
    if k >= 1:
        return after.copy()
    r = k * (far or W * .6)
    inside, rim = circle(at, r), circle(at, r + 16)
    if area is not None:
        inside, rim = ImageChops.multiply(inside, area), ImageChops.multiply(rim, area)
    out = before.copy()
    out.paste(blank(LIGHT), (0, 0), rim)
    out.paste(after, (0, 0), inside)
    return out


def finish(f, name, status, color=OUTLINE):
    """The lines around the picture: what is happening, and the menu of scenes."""
    f.text(1, COLS - 3 - len(status), status, color)
    f.text(ROWS - 2, 2, "HeyVega", OUTLINE)
    f.text(ROWS - 2, 11, "[in progress]", GOLD)
    c = COLS - 2 - sum(map(len, MENU)) - 3 * (len(MENU) - 1)
    for item in MENU:
        f.text(ROWS - 2, c, item, WHITE if item == name else DIM)
        if item == name:
            f.text(ROWS - 1, c, "=" * len(item), LIGHT)
        c += len(item) + 3
    return f


def status(t, said, *later):
    """What Vega is doing: ("listening", ...), or the last of later, pairs of a time and a word, that has started."""
    word = "" if t < said.heard else "listening" if t < said.end else "thinking" if t < said.ready else ""
    for at, w in later:
        if t >= at:
            word = w
    return word


def night(floor=332, ground=(48, 104, 70), stars=0, sky=(5, 8, 20)):
    im = Image.fromarray((np.array(sky) + (YY / H)[..., None] * np.array([6, 12, 24])).astype("uint8"))
    d, rnd = ImageDraw.Draw(im), random.Random(4)
    for _ in range(stars):
        x, y = rnd.randrange(20, W - 20), rnd.randrange(50, 210)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(150, 165, 200))
    d.rectangle([0, floor, W, H], fill=ground)
    return im


def projector(im):
    d = ImageDraw.Draw(im)
    d.line([(108, 306), (84, 348)], fill=(130, 142, 165), width=6)
    d.line([(108, 306), (132, 348)], fill=(130, 142, 165), width=6)
    d.rounded_rectangle([54, 258, 158, 308], 9, fill=(116, 130, 156), outline=(196, 208, 230), width=5)
    d.rounded_rectangle([76, 236, 136, 254], 6, fill=(70, 80, 104), outline=(150, 164, 190), width=4)
    d.ellipse([142, 268, 170, 298], fill=(236, 242, 255))


def beam(im, top, bottom, block):
    """Dots of light from the projector to the left side of an object, but not on top of it."""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for i in range(9):
        x, y = top[0] + (bottom[0] - top[0]) * i / 8, top[1] + (bottom[1] - top[1]) * i / 8
        for k in range(3, 24):
            px, py = 168 + (x - 168) * k / 24, 283 + (y - 283) * k / 24
            if (i + k) % 2 == 0:
                d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=150)
    im.paste(blank((150, 180, 230)), (0, 0), ImageChops.subtract(m, widen(block, 7)))


def hand(im, x, y, fist, lit=False):
    """A forearm from the right edge with a big hand on it."""
    skin, line = (236, 176, 136), (70, 34, 34)
    if lit:
        glow(im, (120, 90, 210), shape(lambda d: d.ellipse([x - 86, y - 118, x + 86, y + 54], fill=120)), 18)
    d = ImageDraw.Draw(im)
    d.polygon([(x - 24, y + 40), (x + 30, y + 30), (x + 150, H), (x + 60, H)], fill=(66, 104, 190))
    if fist:
        d.rounded_rectangle([x - 50, y - 36, x + 48, y + 50], 26, fill=skin, outline=line, width=5)
        for k in range(1, 4):
            d.line([(x - 50 + k * 24.5, y - 32), (x - 50 + k * 24.5, y + 8)], fill=line, width=6)
        d.rounded_rectangle([x - 56, y + 8, x + 18, y + 32], 11, fill=(250, 196, 156), outline=line, width=5)
    else:
        for bx, tx, ty in ((-33, -58, -72), (-12, -20, -94), (12, 20, -92), (33, 54, -68)):
            d.line([(x + bx, y), (x + tx, y + ty)], fill=skin, width=21)
            d.ellipse([x + tx - 10, y + ty - 10, x + tx + 10, y + ty + 10], fill=skin)
        d.line([(x - 26, y + 34), (x - 84, y - 6)], fill=skin, width=23)
        d.ellipse([x - 95, y - 17, x - 73, y + 5], fill=skin)
        d.ellipse([x - 47, y - 22, x + 47, y + 58], fill=skin)


def person(im, x, foot, tall, body, legs, skin, hands, lean=0):
    """Someone standing. hands are two points from the shoulders, in parts of their height, forward and up."""
    s = tall
    hip, neck = (x, foot - s * .42), (x + lean * s, foot - s * .78)
    for grown, paint in ((s * .05, (0, 0, 0)), (0, None)):
        d = ImageDraw.Draw(im)

        def limb(points, color, w):
            w = int(w * s + grown * 2)
            d.line(points, fill=paint or color, width=w, joint="curve")
            for p in (points[0], points[-1]):
                d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=paint or color)
        limb([hip, (x - s * .13, foot - 4)], legs, .10)
        limb([hip, (x + s * .13, foot - 4)], legs, .10)
        limb([hip, neck], body, .22)
        for side, (hx, hy) in zip((-1, 1), hands):
            a = (neck[0] + side * s * .10, neck[1] + s * .03)
            b = (neck[0] + hx * s, neck[1] - hy * s)
            limb([a, b], body, .085)
            r = s * .055 + grown
            d.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=paint or skin)
        r, hy = s * .105 + grown, neck[1] - s * .15
        d.ellipse([neck[0] - r, hy - r, neck[0] + r, hy + r], fill=paint or skin)


def table(im, x0, y0, x1, y1, rail=22, felt=(44, 104, 40)):
    """A pool table from straight above. Returns the inside, where the balls roll."""
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x1, y1], 16, fill=(150, 88, 48), outline=(206, 134, 80), width=4)
    d.rectangle([x0 + rail, y0 + rail, x1 - rail, y1 - rail], fill=felt)
    for x in (x0 + rail, (x0 + x1) / 2, x1 - rail):
        for y in (y0 + rail, y1 - rail):
            d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=(0, 0, 0))
    return x0 + rail, y0 + rail, x1 - rail, y1 - rail
