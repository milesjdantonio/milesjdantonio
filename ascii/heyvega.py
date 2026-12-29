"""HeyVega: someone says what light should do to a tree and how it should react, then moves it with their hand."""
import colorsys, math, random, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from engine import COLS, ROWS, PX, PY, Frame, sheet, write

FPS, SECONDS = 8, 17
WR = 24                                      # rows of picture; the lines under it are for text
W, H = COLS * PX, WR * PY
SAID = ['"Hey Vega, make a rainbow spiral spin around that tree.', ' Close my fist, bring it to my hand. Open it, send it back."']
DIM, WHITE, HOT, GREEN = (96, 110, 136), (226, 232, 244), (255, 214, 120), (110, 231, 160)
# when each thing happens, in seconds
SEEN, SPIN, FIST, CAUGHT, OPEN, BACK, END = 4.2, 5.6, 8.8, 10.2, 12.0, 13.2, SECONDS - .6

CX, TOP, BASE = 500, 62, 312                 # the tree
HALF = 118


def ease(k):
    k = min(1, max(0, k))
    return k * k * (3 - 2 * k)


def blur_onto(im, color, mask, r):
    im.paste(Image.new("RGB", im.size, color), (0, 0), mask.filter(ImageFilter.GaussianBlur(r)))


def tree_mask():
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for a, b, half in ((0, .46, .52), (.22, .74, .78), (.50, 1, 1)):
        y0, y1 = TOP + (BASE - TOP) * a, TOP + (BASE - TOP) * b
        d.polygon([(CX, y0), (CX + HALF * half, y1), (CX, y1 + 7), (CX - HALF * half, y1)], fill=255)
    return m


TREE = tree_mask()
EDGE = ImageChops.subtract(TREE.filter(ImageFilter.MaxFilter(7)), TREE.filter(ImageFilter.MinFilter(3)))


def yard():
    """Everything that never moves: the night, the ground, the tree and the projector."""
    y = np.mgrid[0:H, 0:W][0].astype(float) / H
    im = Image.fromarray((np.array([5, 8, 20]) + y[..., None] * np.array([6, 12, 24])).astype("uint8"))
    d = ImageDraw.Draw(im)
    rnd = random.Random(4)
    for _ in range(26):
        x, sy = rnd.randrange(20, W - 20), rnd.randrange(50, 210)
        if abs(x - CX) > 150:
            d.ellipse([x - 2, sy - 2, x + 2, sy + 2], fill=(150, 165, 200))
    d.polygon([(0, H)] + [(x, 332 + math.sin(x / 90) * 5) for x in range(0, W + 9, 8)] + [(W, H)], fill=(48, 104, 70))
    d.rectangle([CX - 17, BASE, CX + 17, 344], fill=(176, 112, 66))
    shade = Image.new("RGB", (W, H), (46, 132, 82))
    s = ImageDraw.Draw(shade)
    for k in range(3):
        yy = TOP + (BASE - TOP) * (.46, .74, 1)[k]
        s.rectangle([0, yy - 22, W, yy + 8], fill=(26, 82, 58))
    for _ in range(420):                     # needles
        x, yy = rnd.randrange(CX - HALF, CX + HALF), rnd.randrange(TOP, BASE)
        s.line([(x, yy), (x + rnd.choice((-7, 7)), yy + 9)], fill=(78, 186, 112), width=4)
    im.paste(shade, (0, 0), TREE)
    d = ImageDraw.Draw(im)
    d.line([(108, 306), (84, 348)], fill=(130, 142, 165), width=6)
    d.line([(108, 306), (132, 348)], fill=(130, 142, 165), width=6)
    d.rounded_rectangle([54, 258, 158, 308], 9, fill=(116, 130, 156), outline=(196, 208, 230), width=5)
    d.rounded_rectangle([76, 236, 136, 254], 6, fill=(70, 80, 104), outline=(150, 164, 190), width=4)
    d.ellipse([142, 268, 170, 298], fill=(236, 242, 255))
    return im


YARD = yard()
LIT = YARD.copy()
_beam = Image.new("L", (W, H), 0)
for _i in range(9):                          # its light on the way to the tree
    _x, _y = CX - 14 - 13 * _i, TOP + (BASE - TOP) * _i / 8
    for _k in range(3, 24):
        _u = _k / 24
        _px, _py = 168 + (_x - 168) * _u, 283 + (_y - 283) * _u
        if (_i + _k) % 2 == 0:
            ImageDraw.Draw(_beam).ellipse([_px - 3, _py - 3, _px + 3, _py + 3], fill=150)
LIT.paste(Image.new("RGB", (W, H), (150, 180, 230)), (0, 0), ImageChops.subtract(_beam, TREE.filter(ImageFilter.MaxFilter(15))))


def spiral(im, t, size):
    """Bands of light that wind up the tree. They only show on the near side, so they seem to go round it."""
    light = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(light)
    turn = math.floor(t * 4) / 4 * 2.6
    mid = .5
    for i in range(1500):
        u = i / 1500
        if abs(u - mid) > size / 2:
            continue
        a = u * 5 * math.tau - turn
        if math.sin(a) < 0:
            continue
        r = 14 + (HALF + 4) * (1 - u)
        x, y = CX + math.cos(a) * r, BASE - 6 - u * (BASE - TOP - 14) + math.sin(a) * 13
        w = 10 + 3 * (1 - u)
        c = tuple(int(v * 255) for v in colorsys.hsv_to_rgb(u * .86, .78 - .28 * max(0, 1 - abs(u * .86 - .66) / .12), 1))
        d.ellipse([x - w, y - w * .72, x + w, y + w * .72], fill=c)
    shown = Image.composite(light, Image.new("RGB", (W, H)), TREE)
    solid = shown.convert("L").point(lambda v: 255 if v > 8 else 0)
    im.paste(LIT.point(lambda v: int(v * .72)), (0, 0), TREE)            # the tree dims so the light stands out
    im.paste((0, 0, 0), (0, 0), ImageChops.multiply(TREE, solid.filter(ImageFilter.MaxFilter(13))))
    im.paste(shown, (0, 0), solid)


def hand(im, x, y, fist, glow):
    """A forearm from the right edge with a big hand on it."""
    d = ImageDraw.Draw(im)
    skin, line = (236, 176, 136), (70, 34, 34)
    if glow:
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse([x - 86, y - 118, x + 86, y + 54], fill=120)
        blur_onto(im, (120, 90, 210), m, 18)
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


def ball(im, x, y, t):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse([x - 40, y - 40, x + 40, y + 40], fill=150)
    blur_onto(im, (150, 110, 255), m, 10)
    d = ImageDraw.Draw(im)
    for r, h in ((29, 0), (23, .13), (17, .4), (11, .55)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(v * 255) for v in colorsys.hsv_to_rgb((h + math.floor(t * 4) * .07) % 1, .75, 1)))
    d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255))


def hand_at(t):
    x = 830 + 260 * (1 - ease((t - 7.2) / .8)) + 260 * ease((t - 14.4) / .8)
    k = min(1, max(0, (t - CAUGHT) / (OPEN - CAUGHT)))
    return x + math.sin(k * math.tau) * 46, 226 - math.sin(k * math.pi) * 34


def scene(t):
    im = (LIT if t >= SEEN else YARD).copy()
    if SEEN <= t < SPIN:                     # the tree is found, from the top down
        k = ease((t - SEEN) / .8)
        cut = Image.new("L", (W, H), 0)
        ImageDraw.Draw(cut).rectangle([0, 0, W, TOP - 12 + (BASE - TOP + 30) * k], fill=255)
        im.paste(Image.new("RGB", (W, H), (120, 240, 255)), (0, 0), ImageChops.multiply(EDGE, cut))
    size = ease((t - SPIN) / 1.1)
    if t >= FIST:
        size = 1 - ease((t - FIST) / .7)
    if t >= BACK:
        size = ease((t - BACK) / .8)
    if size > .03:
        spiral(im, t, size)
    hx, hy = hand_at(t)
    if 7.2 < t < 15.2:
        hand(im, hx, hy, FIST <= t < OPEN, CAUGHT <= t < OPEN)
    mid = (BASE + TOP) / 2
    if FIST + .45 <= t < BACK + .15:
        if t < CAUGHT:
            k = ease((t - FIST - .6) / (CAUGHT - FIST - .6))
        else:
            k = 1 - ease((t - OPEN) / (BACK - OPEN))
        ball(im, CX + (hx - CX) * k, mid + (hy - 66 - mid) * k - math.sin(k * math.pi) * 50, t)
    return im


def frame(t):
    f = Frame()
    if t < .3 or t >= SECONDS - .25:
        return f
    f.picture(scene(t), 0, 0, gain=1 if t < END else .35)
    left = int((t - .4) * 38)
    now = 1 if FIST <= t < BACK else 0
    for i, line in enumerate(SAID):
        for c in range(len(line) + 2):
            f.ch[1 + i, 2 + c] = " "
        color = WHITE if t < SEEN else HOT if i == now and t >= SPIN else DIM
        f.text(1 + i, 3, line[:max(0, left)], color)
        if 0 <= left < len(line) or (i == 1 and len(line) <= left and t < SEEN and int(t * 4) % 2):
            f.text(1 + i, 3 + min(left, len(line)), "_", WHITE)
        left -= len(line)
    f.text(ROWS - 2, 2, "HeyVega", GREEN)
    f.text(ROWS - 2, 11, "[in progress]", (255, 209, 102))
    say = ("listening" if t < SEEN else "found the tree" if t < SPIN else "spiral on" if t < FIST else "fist closed" if t < CAUGHT
           else "you are holding it" if t < OPEN else "hand open" if t < BACK else "spiral on")
    f.text(ROWS - 2, COLS - 2 - len(say), say, HOT if t < SPIN else GREEN)
    return f


if __name__ == "__main__":
    frames = [frame(i / FPS) for i in range(FPS * SECONDS)]
    if "--look" in sys.argv:
        sheet(sys.argv[sys.argv.index("--look") + 1], frames, [20, 38, 48, 64, 75, 79, 88, 101, 110, 126])
    write("../assets/heyvega.svg", frames, FPS, "HeyVega", "ASCII animation. A dark yard with a projector and a tree. Someone asks Vega for a rainbow spiral around the tree, and it appears and spins. A hand closes into a fist and the spiral becomes a small circle that flies to the hand. The hand opens and it goes back to being a spiral.", still=64, colors=56)
