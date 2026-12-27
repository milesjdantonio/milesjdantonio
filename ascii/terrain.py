"""TerraSim: hills, a lot outlined on them, a floor plan, and then the house, turning in 3D."""
import math, sys
from PIL import Image, ImageDraw
from engine import COLS, ROWS, PX, PY, Frame, sheet, write

FPS, SECONDS = 6, 14
W, H = COLS * PX, ROWS * PY
GREEN, GOLD, WHITE, SOFT, SKY = (110, 231, 160), (255, 209, 102), (240, 244, 252), (140, 156, 186), (120, 200, 255)
DARK = (14, 10, 14)
N = 17
LOT = [(-2.6, -2.1), (2.6, -2.1), (2.6, 2.1), (-2.6, 2.1)]
ROOMS = [((-1.9, -1.2), (.7, 1.2)), ((-1.9, -.1), (-.5, 1.2)), ((-.5, -.1), (.7, 1.2)), ((.7, -1.2), (2.0, .5))]


def height(x, y):
    away = max(0, max(abs(x) - 2.7, abs(y) - 2.2))
    return min(1, away / 1.6) * (math.sin(x * .9 + 1) * .75 + math.cos(y * .8 - x * .35) * .8 + .35)


class Camera:
    def __init__(self, turn, tilt=.56, zoom=66):
        self.c, self.s = math.cos(turn), math.sin(turn)
        self.ct, self.st, self.zoom = math.cos(tilt), math.sin(tilt), zoom

    def __call__(self, p):
        """Where a point lands on the picture, and how near it is (bigger is nearer)."""
        x, y, z = p
        a, b = x * self.c - y * self.s, x * self.s + y * self.c
        near = b * self.ct + z * self.st
        k = self.zoom * 11 / (11 - near * .5)
        return W / 2 + a * k * 1.18, H * .58 + (b * self.st - z * self.ct) * k, near


def hills(d, cam, grow):
    quads, span = [], 5.4
    at = [[(-span + 2 * span * i / (N - 1), -span + 2 * span * j / (N - 1)) for j in range(N)] for i in range(N)]
    for i in range(N - 1):
        for j in range(N - 1):
            pts = [at[i][j], at[i + 1][j], at[i + 1][j + 1], at[i][j + 1]]
            p = [cam((x, y, height(x, y) * grow)) for x, y in pts]
            slope = height(*pts[1]) - height(*pts[0]) + height(*pts[2]) - height(*pts[3])
            mid = sum(height(*q) for q in pts) / 4
            quads.append((sum(q[2] for q in p) / 4, p, slope, mid))
    for _, p, slope, mid in sorted(quads, key=lambda q: q[0]):
        shade = max(.34, min(1, .52 + slope * .6 + mid * .14)) * grow
        base = (60, 170, 96) if mid < .75 else (190, 205, 130)
        d.polygon([q[:2] for q in p], fill=tuple(int(v * shade * .75) for v in base))
        d.line([q[:2] for q in p] + [p[0][:2]], fill=tuple(int(v * shade * 1.2) for v in base), width=1)


def face(d, cam, pts, color, sun=1.0, edge=None):
    p = [cam(q)[:2] for q in pts]
    d.polygon(p, fill=tuple(int(v * sun) for v in color))
    if edge:
        d.line(p + [p[0]], fill=edge, width=4)


def house(d, cam, k):
    """k from 0 to 1: the walls come up, then the roof, then the lights."""
    walls = min(1, k / .55) * 1.35
    roof = max(0, min(1, (k - .55) / .25))
    lights = k > .85
    parts = [(-1.9, -1.2, .7, 1.2, walls, (236, 226, 206), (226, 92, 66), 1.0), (.7, -1.2, 2.0, .5, walls * .72, (170, 190, 220), (110, 130, 170), .55)]
    parts.sort(key=lambda b: cam(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 0))[2])
    for x0, y0, x1, y1, h, wall, tile, peak in parts:
        my, o, top = (y0 + y1) / 2, .18, h + peak * roof
        sides = [((x0, y1), (x1, y1), (0, 1)), ((x1, y1), (x1, y0), (1, 0)), ((x1, y0), (x0, y0), (0, -1)), ((x0, y0), (x0, y1), (-1, 0))]
        for (ax, ay), (bx, by), (nx, ny) in sides:
            if nx * cam.s + ny * cam.c <= 0:                    # it faces away
                continue
            sun = .55 + .45 * max(0, nx * .8 + ny * .6)
            pts = [(ax, ay, 0), (bx, by, 0), (bx, by, h), (ax, ay, h)]
            if nx and roof:
                pts.insert(3, (ax, my, top))
            face(d, cam, pts, wall, sun, DARK)
            if k > .5:
                n = 3 if abs(ax - bx) + abs(ay - by) > 2 else 1
                q = lambda s, z: (ax + (bx - ax) * s, ay + (by - ay) * s, z)
                for i in range(n):
                    a, b, door = (i + .24) / n, (i + .76) / n, n == 3 and i == 1
                    low = 0 if door else h * .3
                    face(d, cam, [q(a, low), q(b, low), q(b, h * .8), q(a, h * .8)], (150, 84, 48) if door else (255, 220, 90) if lights else (30, 50, 84), 1, DARK)
        if roof:
            slopes = sorted(((y1 + o, 1), (y0 - o, -1)), key=lambda s: s[1] * cam.c)
            for y, n in slopes:
                face(d, cam, [(x0 - o, y, h - .06), (x1 + o, y, h - .06), (x1 + o, my, top), (x0 - o, my, top)], tile, 1 if n > 0 else .72, DARK)


def frame(t):
    f = Frame()
    turn = .35 + .08 * min(t, 3.6) + max(0, t - 3.6) * .42
    cam = Camera(turn, zoom=56 + 10 * min(1, t / 3.4))
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    hills(d, cam, 1)
    if t > 1.6:
        face(d, cam, [(x, y, .02) for x, y in LOT], (34, 58, 44))
    for i in range(-3, 4):                       # the level ground, as a faint grid
        for a, b in (((i * .9, -2.15), (i * .9, 2.15)), ((-2.7, i * .7), (2.7, i * .7))):
            d.line([cam((*a, 0))[:2], cam((*b, 0))[:2]], fill=(44, 116, 74), width=3)
    drawn = 4 * max(0, min(1, (t - .7) / .9))
    for i in range(4):
        part = max(0, min(1, drawn - i))
        if part:
            a, b = LOT[i], LOT[(i + 1) % 4]
            p, q = cam((*a, .04)), cam((a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part, .04))
            d.line([p[:2], q[:2]], fill=(255, 214, 90), width=5)
    if 1.6 < t < 4:
        for i, ((x0, y0), (x1, y1)) in enumerate(ROOMS):
            if t > 1.65 + i * .22:
                p = [cam((x, y, .05))[:2] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
                d.line(p + [p[0]], fill=(130, 214, 255), width=6)
    up = max(0, min(1, (t - 2.6) / 1.5))
    if up:
        house(d, cam, up)
    f.picture(im)
    steps = [(0, "reading the land", SOFT), (.7, "outlining the lot", GOLD), (1.65, "drawing the floor plan", SKY), (2.6, "building the house", WHITE), (4.2, "take a look around", GREEN)]
    for at, s, color in reversed(steps):
        if t >= at:
            f.text(ROWS - 2, COLS - 6 - len(s), f"  {s}  ", color, keep_spaces=True)
            break
    f.text(ROWS - 2, 2, "> terrasim.house  ", GREEN, keep_spaces=True)
    if t > 4.8:                                  # clear air around the awards
        for r in range(9 if t > 5.4 else 5):
            f.text(r, 0, " " * (31 if t > 5.4 and r > 3 else 23), GOLD, keep_spaces=True)
    for i, (at, s) in enumerate(((4.8, "2ND PLACE"), (5.4, "BEST USE OF GEMMA"))):
        if t > at:
            box, y = f"*  {s}  *", 1 + i * 4
            f.text(y, 2, "." + "=" * len(box) + ".", GOLD)
            f.text(y + 1, 2, "|" + box + "|", GOLD, True)
            f.text(y + 2, 2, "'" + "=" * len(box) + "'", GOLD)
            f.text(y + 1, 6, s, WHITE)
    return f


if __name__ == "__main__":
    frames = [frame(i / FPS) for i in range(FPS * SECONDS)]
    if "--look" in sys.argv:
        sheet("../../look-terrain.png", frames, [0, 6, 13, 18, 22, 27, 40, 80])
    write("../assets/terrasim.svg", frames, FPS, "TerraSim", "ASCII animation. Green hills appear, a lot is outlined in gold, a floor plan is drawn, and a house rises from it and turns in 3D. Two awards appear: 2nd Place and Best Use of Gemma.", still=40)
