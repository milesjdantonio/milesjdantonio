"""Pool with help: lines show where the shot will go, and Vega marks where to hit when someone asks.

The lines are worked out from how the balls really meet. The ball that is hit leaves along the line between the two
centres, and the cue ball leaves at a right angle to it. Spin and friction are left out.
"""
import math
from PIL import ImageDraw
from engine import Frame, PX, PY
from .kit import (GOLD, HOT, LIGHT, OUTLINE, WHITE, Said, edge_of, finish, glow, listen, night, shape, span, status, table, trace)

NAME, SECONDS = "pool shot", 12.5
SAID = Said(['"Hey Vega, make my pool stick show trajectory lines."'])
ASK = Said(['"Where should I hit it?"'], start=5.4, think=.6)
SEEN = SAID.ready
LINES = SEEN + .7
SPOT = ASK.ready
AIMED = SPOT + 1.5
HIT = AIMED + .8
X0, Y0, X1, Y1 = 204, 50, 820, 354
AT = ((X0 + X1) / 2, (Y0 + Y1) / 2)
R = 12                                       # a ball
ROOM = night(floor=360, sky=(9, 9, 14))
FELT = table(ROOM, X0, Y0, X1, Y1, felt=(30, 76, 28))
L, T, RT, B = FELT[0] + R, FELT[1] + R, FELT[2] - R, FELT[3] - R        # where a ball's centre can go
EDGE = edge_of(shape(lambda d: d.rounded_rectangle([X0, Y0, X1, Y1], 16, fill=255)))
CUE, BALL, POCKET = (400, 250), (610, 200), (FELT[2], FELT[1])
OTHERS = [((330, 130), (90, 130, 255)), ((560, 104), (200, 110, 255)), ((500, 306), (255, 90, 80)), ((452, 112), (255, 150, 60))]
YELLOW = (255, 226, 80)


def toward(a, b):
    n = math.dist(a, b)
    return (b[0] - a[0]) / n, (b[1] - a[1]) / n


def meets(p, d, ball):
    """How far a ball at p rolls in direction d before it touches another one, or None."""
    x, y = ball[0] - p[0], ball[1] - p[1]
    along = x * d[0] + y * d[1]
    off = x * x + y * y - along * along
    return along - math.sqrt(4 * R * R - off) if along > 0 and off < 4 * R * R else None


def rail(p, d):
    """How far to the rail, and the direction after bouncing off it."""
    kx = ((RT if d[0] > 0 else L) - p[0]) / d[0] if d[0] else math.inf
    ky = ((B if d[1] > 0 else T) - p[1]) / d[1] if d[1] else math.inf
    return (kx, (-d[0], d[1])) if kx < ky else (ky, (d[0], -d[1]))


def go(p, d, k):
    return p[0] + d[0] * k, p[1] + d[1] * k


def bounce(p, d, after):
    """The path to the rail and a bit more after it."""
    k, d2 = rail(p, d)
    q = go(p, d, k)
    return [p, q, go(q, d2, min(after, rail(q, d2)[0]))]


def shot(d):
    """The cue ball's path to whatever it touches first, that ball and its way out, and the cue ball's way out."""
    first = min(((k, b) for b in [BALL] + [o for o, _ in OTHERS] if (k := meets(CUE, d, b)) is not None), default=None)
    if not first or first[0] > rail(CUE, d)[0]:
        return bounce(CUE, d, 170), None, None, None
    ghost, n = go(CUE, d, first[0]), toward(go(CUE, d, first[0]), first[1])
    dot = d[0] * n[0] + d[1] * n[1]
    side = (d[0] - dot * n[0], d[1] - dot * n[1])
    size = math.hypot(*side)
    return [CUE, ghost], first[1], n, (side[0] / size, side[1] / size) if size > .02 else None


# where the cue ball has to be when it touches the yellow one, to send it to the corner
_n = toward(BALL, POCKET)
GHOST = go(BALL, _n, -2 * R)
RIGHT = math.atan2(GHOST[1] - CUE[1], GHOST[0] - CUE[0])
_path, _touched, _out, AWAY = shot((math.cos(RIGHT), math.sin(RIGHT)))
assert _touched == BALL and math.dist(_path[1], GHOST) < .5 and math.dist(_out, _n) < .01, "the marked spot sends the yellow ball at the pocket"
assert all(meets(BALL, _n, o) is None for o, _ in OTHERS), "nothing is in its way"
LEAVE = bounce(GHOST, AWAY, 60)
assert all(math.dist(p, o) > 3 * R for p in LEAVE for o, _ in OTHERS), "the cue ball stops in the open"


def aim(t):
    """The way the stick points: the player tries a few, then follows Vega's mark."""
    wrong = RIGHT + math.radians(-17 + 13.5 * span(t, LINES + .3, LINES + 1.2) + 15 * span(t, LINES + 1.4, LINES + 2.1))
    return wrong + (RIGHT - wrong) * span(t, SPOT + .5, AIMED)


def line(f, points, char, color, skip):
    """A line of characters through some points. It leaves out the first bit, where a ball is, and the pockets."""
    for i, (a, b) in enumerate(zip(points, points[1:])):
        n = math.dist(a, b)
        if n < 1:
            continue
        way = toward(a, b)
        step = 1 / max(abs(way[0]) / (PX * 3), abs(way[1]) / PY)
        u = skip if i == 0 else 0
        while u < n:
            x, y = go(a, way, u)
            f.text(int(y // PY), int(x // PX) - 1, f" {char} ", color, True)
            u += step


def dot(d, p, color, r=R):
    d.ellipse([p[0] - r - 3, p[1] - r - 3, p[0] + r + 3, p[1] + r + 3], fill=(0, 0, 0))
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


def along(points, far):
    for a, b in zip(points, points[1:]):
        n = math.dist(a, b)
        if far <= n:
            return go(a, toward(a, b), far) if n else a
        far -= n
    return points[-1]


def slide(k):
    return 1 - (1 - min(1, max(0, k))) ** 2


SPEED = 560
TOUCH = HIT + math.dist(CUE, GHOST) / SPEED
DROP = TOUCH + math.dist(BALL, POCKET) / 330


def lines(f, t):
    """Where everything will go: white for the cue ball, gold for the ball it hits, grey for the cue ball afterwards."""
    path, ball, out, off = shot((math.cos(aim(t)), math.sin(aim(t))))
    if ball and off:
        line(f, bounce(path[1], off, 60), ".", (170, 180, 204), 34)
    if ball:
        good = ball == BALL and math.dist(out, _n) < .06
        line(f, [ball, go(ball, out, math.dist(BALL, POCKET) - 16)] if good else bounce(ball, out, 40), "*", GOLD, 26)
    if t < HIT:
        line(f, path[:1] + [go(path[1], toward(path[1], CUE), 26)] if ball else path, "o", WHITE, 28)


def scene(t):
    im = ROOM.copy()
    way = (math.cos(aim(t)), math.sin(aim(t)))
    asking = ASK.heard <= t < SPOT + .1
    trace(im, EDGE, AT, span(t, SEEN, SEEN + .5) if SEEN <= t < LINES + .3 else 1 if asking and int(t * 4) % 2 == 0 else 0)
    d = ImageDraw.Draw(im)
    if SPOT <= t < TOUCH:                    # Vega's answer: put the cue ball here
        r = R + 7 + 12 * (1 - span(t, SPOT, SPOT + .4))
        glow(im, LIGHT, shape(lambda m: m.ellipse([GHOST[0] - r, GHOST[1] - r, GHOST[0] + r, GHOST[1] + r], fill=190)), 5)
        d = ImageDraw.Draw(im)
        d.ellipse([GHOST[0] - r, GHOST[1] - r, GHOST[0] + r, GHOST[1] + r], outline=OUTLINE, width=6)
    if DROP <= t < DROP + 1.2 and int((t - DROP) * 4) % 2 == 0:
        d.ellipse([POCKET[0] - 30, POCKET[1] - 26, POCKET[0] + 30, POCKET[1] + 26], outline=GOLD, width=9)
    for p, color in OTHERS:
        dot(d, p, color)
    if t < DROP:
        dot(d, go(BALL, _n, 330 * max(0, t - TOUCH)), YELLOW)
    ends = sum(math.dist(a, b) for a, b in zip(LEAVE, LEAVE[1:]))
    cue = go(CUE, toward(CUE, GHOST), SPEED * max(0, t - HIT)) if t < TOUCH else along(LEAVE, ends * slide((t - TOUCH) / 1.3))
    dot(d, cue, (250, 250, 255))
    if t < HIT + .5:                         # the stick draws back, then strikes
        back = R + 10 + 46 * span(t, AIMED + .1, HIT - .15) * (t < HIT - .05) + 4 * (t < LINES)
        a, b = go(CUE, way, -back), go(CUE, way, -back - 420)
        d.line([a, b], fill=(0, 0, 0), width=17)
        d.line([a, b], fill=(226, 172, 104), width=9)
        d.line([a, go(CUE, way, -back - 14)], fill=(150, 190, 255), width=9)
    listen(im, t, SAID, AT, 74)
    return im


def frame(t):
    f = Frame()
    f.picture(scene(t))
    for r in range(7, 20):                   # a little green, faint enough that the lines stay easy to see
        for c in range(33 + r % 2 * 3, 94, 6):
            if f.ch[r, c] == " ":
                f.text(r, c, ".", (58, 122, 52))
    if LINES <= t < TOUCH:
        lines(f, t)
    SAID.show(f, t, None if t < LINES or t >= ASK.start else 0)
    if t >= ASK.start:                       # the second request goes on the line below
        f.text(2, 3, ASK.lines[0][:int((t - ASK.start) * ASK.speed)], WHITE if t < SPOT else HOT)
    if SPOT + .3 <= t < TOUCH:
        c, r = round(GHOST[0] / PX), int(GHOST[1] // PY)
        f.text(r + 2, c - 5, " HIT HERE ", OUTLINE, True)
    word = status(t, SAID, (SEEN, "found the table"), (LINES, "following your stick"), (ASK.heard, "listening"), (ASK.end, "thinking"),
                  (SPOT, "hit it here"), (AIMED, "lined up"), (HIT, "nice hit"), (DROP, "in the corner pocket!"))
    return finish(f, NAME, word)
