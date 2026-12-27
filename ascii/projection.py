"""Projection.ai: a dark room, a prompt, a projector lining itself up with the wall, then the world it was asked for."""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import COLS, ROWS, PX, PY, Frame, sheet, write

FPS, SECONDS = 8, 16
C0, R0, WC, WR = 13, 1, 100, 19              # the wall, in cells
W, H = WC * PX, WR * PY
PROMPT = '"a sunken pirate ship I can light up with a lantern"'
DIM, SOFT, HOT, GREEN = (90, 104, 128), (150, 168, 196), (255, 214, 120), (110, 231, 160)
rnd = random.Random(7)
ORDER = np.array([[c / WC * .75 + rnd.random() * .25 for c in range(WC)] for _ in range(WR)])
BUBBLES = [(rnd.uniform(.05, .95), rnd.uniform(0, 1), rnd.uniform(.10, .2), rnd.uniform(2, 4.5)) for _ in range(16)]
FISH = [(.18, .22, .055, (255, 150, 60), 1), (.62, .15, -.045, (120, 230, 255), .8), (.85, .3, -.06, (255, 120, 170), 1)]


def fish(d, x, y, way, color, k, t):
    s = 20 * k
    wag = math.sin(t * 7 + x) * s * .3
    d.polygon([(x - way * s * .9, y), (x - way * s * 1.9, y - s * .7 + wag), (x - way * s * 1.9, y + s * .7 + wag)], fill=color)
    d.ellipse([x - s, y - s * .55, x + s, y + s * .55], fill=color)
    d.rectangle([x - s * .15, y - s * .5, x + s * .1, y + s * .5], fill=tuple(int(v * .45) for v in color))
    d.ellipse([x + way * s * .5 - 3, y - 5, x + way * s * .5 + 3, y + 1], fill=(255, 255, 255))


def world(t):
    """The underwater scene at t seconds after it appeared."""
    slow = math.floor(t * 1.2) / 1.2
    y, x = np.mgrid[0:H, 0:W].astype(float)
    y, x = y / H, x / W
    deep = np.clip(1 - y * 1.15, 0, 1)[..., None] * np.array([6, 62, 96]) + np.array([2, 20, 52])
    rays = np.clip(np.sin((x - y * .32) * 26 + slow * .5) + np.sin((x - y * .32) * 11 - slow * .35) - .75, 0, 1) * np.clip(1 - y * 1.05, 0, 1)
    im = Image.fromarray(np.clip(deep + rays[..., None] * np.array([22, 78, 88]), 0, 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    lit = max(0.0, min(1.0, (t - 4.3) / .7))
    # sand
    d.polygon([(0, H)] + [(i, H * .87 + math.sin(i / 60) * 7 + math.sin(i / 23) * 3) for i in range(0, W + 9, 8)] + [(W, H)], fill=(150, 122, 74))
    # weeds
    for i, wx in enumerate((.04, .07, .11, .93, .965)):
        for k in range(9):
            px = wx * W + math.sin(slow * 1.3 + k * .6 + i) * k * 1.7
            d.ellipse([px - 7, H * .9 - k * 12, px + 7, H * .9 - k * 12 + 15], fill=(28, 130 + k * 9, 84))
    # the wreck, lying a little on its side
    ship = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s = ImageDraw.Draw(ship)
    ox, oy = W * .45, H * .56
    wood, dark, pale = (196, 118, 62, 255), (24, 12, 12, 255), (255, 200, 130, 255)
    for mx, top in ((60, -128), (150, -108)):
        s.rectangle([ox + mx - 4, oy + top, ox + mx + 4, oy + 30], fill=pale)
        s.polygon([(ox + mx - 46, oy + top + 14), (ox + mx + 48, oy + top + 8), (ox + mx + 34, oy + top + 62), (ox + mx + 6, oy + top + 50), (ox + mx - 30, oy + top + 70)], fill=(176, 188, 190, 255))
        for q in (28, 46):
            s.line([(ox + mx - 38, oy + top + q), (ox + mx + 40, oy + top + q - 5)], fill=(96, 112, 122, 255), width=4)
    s.polygon([(ox + 62, oy - 128), (ox + 96, oy - 120), (ox + 62, oy - 108)], fill=(230, 70, 70, 255))
    s.polygon([(ox - 46, oy + 4), (ox + 232, oy + 4), (ox + 262, oy - 34), (ox + 280, oy - 34), (ox + 246, oy + 84), (ox + 6, oy + 84)], fill=wood)
    s.line([(ox - 46, oy + 4), (ox + 236, oy + 4)], fill=pale, width=8)
    s.line([(ox - 118, oy - 26), (ox - 40, oy + 8)], fill=pale, width=8)
    for k in (56,):
        s.line([(ox - 26 + k * .3, oy + k), (ox + 250 - k * .16, oy + k)], fill=dark, width=6)
    glow = tuple(int(a + (b - a) * lit) for a, b in zip((10, 8, 14), (255, 236, 120))) + (255,)
    for k in range(4):
        s.rectangle([ox + 14 + k * 54, oy + 18, ox + 44 + k * 54, oy + 42], fill=glow, outline=dark, width=5)
    s.polygon([(ox + 96, oy + 56), (ox + 142, oy + 52), (ox + 134, oy + 84), (ox + 100, oy + 84)], fill=(10, 14, 26, 255))
    ship = ship.resize((int(W * 1.2), int(H * 1.2)), Image.Resampling.BICUBIC).rotate(7, resample=Image.Resampling.BICUBIC)
    im.paste(ship, (-int(W * .14), -int(H * .085)), ship)
    d = ImageDraw.Draw(im)
    if lit > 0:                                  # treasure in the sand
        for k in range(16):
            gx, gy = W * .30 + (k * 37 % 90), H * .87 + (k * 23 % 16)
            on = 1 if math.floor(t * 3 + k * .7) % 3 else .55
            d.ellipse([gx - 6, gy - 4, gx + 6, gy + 5], fill=tuple(int(v * lit * on) for v in (255, 214, 84)))
    for fx, fy, v, color, k in FISH:
        px = ((fx + v * t) % 1.24 - .12) * W
        fish(d, px, fy * H + math.sin(t * 1.4 + fx * 9) * 7, 1 if v > 0 else -1, color, k, t)
    for bx, phase, v, size in BUBBLES:
        by = (1 - (phase + v * t) % 1) * H * .9
        px = bx * W + math.sin(t * 2 + phase * 9) * 6
        d.ellipse([px - size, by - size, px + size, by + size], outline=(190, 240, 255), width=2)
    # the lantern: thrown in from below, it lands on the deck and stays
    if t > 3:
        k = min(1, (t - 3) / 1.3)
        lx, ly = W * (.22 + .40 * k), H * (1.02 - .55 * k - math.sin(k * math.pi) * .30)
        halo = Image.new("L", (W, H), 0)
        r = 52 + 26 * lit + math.sin(math.floor(t * 5)) * 3
        ImageDraw.Draw(halo).ellipse([lx - r, ly - r, lx + r, ly + r], fill=int(165 + 30 * lit))
        im.paste(Image.new("RGB", (W, H), (255, 190, 80)), (0, 0), halo.filter(ImageFilter.GaussianBlur(20)))
        d = ImageDraw.Draw(im)
        d.arc([lx - 14, ly - 44, lx + 14, ly - 14], 180, 360, fill=(255, 240, 200), width=5)
        d.rounded_rectangle([lx - 20, ly - 26, lx + 20, ly + 24], 8, fill=(255, 246, 190), outline=(200, 110, 30), width=5)
    return im


SKEW = [(6, 3), (92, 0), (99, 16), (2, 18)]      # where the projector's corners fall before it is lined up
SQUARE = [(0, 0), (WC - 1, 0), (WC - 1, WR - 1), (0, WR - 1)]


def corners(t):
    out = []
    for i, (a, b) in enumerate(zip(SKEW, SQUARE)):
        k = min(1, max(0, (t - .5 - i * .42) / .32))
        k = 1 - (1 - k) ** 3
        out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, k >= 1))
    return out


def grid(f, t, fade=1.0):
    q = corners(t)
    at = lambda u, v: tuple((q[0][i] * (1 - u) + q[1][i] * u) * (1 - v) + (q[3][i] * (1 - u) + q[2][i] * u) * v for i in (0, 1))
    tone = tuple(int(v * fade) for v in (96, 140, 190))
    for j in range(7):
        for k in range(201):
            c, r = at(k / 200, j / 6)
            f.text(R0 + round(r), C0 + round(c), "-", tone)
    for i in range(11):
        for k in range(61):
            c, r = at(i / 10, k / 60)
            f.text(R0 + round(r), C0 + round(c), "+" if min(abs(k / 60 * 6 - round(k / 60 * 6)), 1) < .06 else "|", tone)
    for c, r, done in q:
        rr, cc = R0 + round(r), C0 + round(c)
        f.text(rr, max(C0 - 1, min(C0 + WC - 2, cc - 1)), "[+]", GREEN if done else HOT)


def room(f, t, beam):
    """The projector, from behind, and its light on the way to the wall."""
    mid = C0 + WC // 2
    body = ["  .--------.  ", " /  o    o  \\ ", "|____________|"]
    for i, row in enumerate(body):
        f.text(ROWS - 3 + i, mid - 7, row, SOFT if beam else DIM)
    f.text(ROWS - 2, mid - 3, "o", (255, 90, 80) if not beam else GREEN)
    if beam:
        for r in range(R0 + WR, ROWS - 3):
            k = (ROWS - 3 - r) / (ROWS - 3 - R0 - WR + 1)
            half = 4 + k * 42
            for c in range(int(mid - half), int(mid + half) + 1):
                if (c * 7 + r * 13 + int(t * 6) * 3) % (5 + int(k * 6)) == 0:
                    f.text(r, c, "." if (c + r) % 2 else "'", (120, 132, 140))


def frame(t):
    f = Frame()
    if t < .4:
        return f                                                   # a dark room
    end = max(0, (t - (SECONDS - .7)) / .7)
    if end >= 1:
        return f
    typed = PROMPT[:int((t - .4) * 34)]
    f.text(ROWS - 2, 2, "Projection.ai", GREEN)
    f.text(ROWS - 2, 19, "[in progress]", (255, 209, 102))
    if t < 2.9:
        f.text(ROWS // 2 - 1, (COLS - len(PROMPT)) // 2, typed + ("_" if int(t * 4) % 2 else " "), (226, 232, 244))
    if t < 2.9:
        room(f, t, False)
        return f
    room(f, t, end == 0)
    p = t - 2.9
    done = sum(c[2] for c in corners(p))
    if p < 2.5:
        grid(f, p, min(1, p / .3))
        f.text(ROWS - 2, COLS - 26, f"aligning corners  {done}/4", HOT if done < 4 else GREEN)
        return f
    s = p - 2.5
    f.text(ROWS - 2, COLS - 26, "building the world" if s < 1.2 else "lantern thrown" if 3 < s < 4.4 else "light it up" if s >= 4.4 else "live on the wall", HOT if s < 1.2 else GREEN)
    if s < 1.2:
        grid(f, 9, max(.25, .8 - s * .5))
    f.picture(world(s), R0, C0, gain=1.0 if not end else 1 - end * .8, mask=ORDER < s / 1.1 if not end else ORDER > end)
    return f


if __name__ == "__main__":
    frames = [frame(i / FPS) for i in range(FPS * SECONDS)]
    if "--look" in sys.argv:
        sheet("../../look-projection.png", frames, [10, 30, 44, 68, 72, 106])
    write("../assets/projection-ai.svg", frames, FPS, "Projection.ai", "ASCII animation. A dark room. A prompt is typed, a projector lines its picture up with the wall, and a sunken pirate ship appears. A lantern is thrown at the ship and its windows light up.", still=106)
