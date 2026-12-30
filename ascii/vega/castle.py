"""Castle Battle: a castle covers a wall, and two warriors on it copy the two people playing, ice against fire."""
import math, random
from PIL import ImageDraw
from engine import Frame
from .kit import (GOLD, W, WHITE, Said, edge_of, finish, glow, grow, listen, mix, night, person, shape, span, status, trace)

NAME, SECONDS = "castle battle", 12.5
SAID = Said(['"Hey Vega, put a castle on that wall, and make us fight on it.', ' Ice against fire. The warriors copy our moves."'])
SEEN = SAID.ready
BUILT = SEEN + .6
X0, Y0, X1, Y1 = 172, 48, 836, 336           # the part of the wall that gets the light
AT = ((X0 + X1) / 2, (Y0 + Y1) / 2)
ICE, FIRE = (110, 190, 255), (255, 112, 58)
WALL = shape(lambda d: d.rectangle([X0, Y0, X1, Y1], fill=255))
EDGE = edge_of(WALL)
LEFT, RIGHT, FEET = 322, 686, 330            # the warriors
# the fight, in seconds
SHOT, BLOCKED, FIREBALL, HIT, CHARGE, BREATH, WON = 5.4, 6.0, 6.8, 7.4, 7.8, 8.7, 10.1


def room():
    im = night(floor=344, ground=(70, 66, 84), sky=(10, 10, 16))
    d, rnd = ImageDraw.Draw(im), random.Random(7)
    for _ in range(90):                      # a few bricks, so it looks like a wall
        x, y = rnd.randrange(0, W, 32), rnd.randrange(52, 330, 15)
        d.line([(x, y), (x + 22, y)], fill=(116, 104, 112), width=3)
    return im


def castle(im):
    im = im.copy()
    d = ImageDraw.Draw(im)
    d.rectangle([X0, Y0, X1, Y1], fill=(6, 8, 18))
    stone, dark, blue, red, gold = (104, 104, 116), (62, 62, 74), (64, 120, 230), (226, 76, 62), (232, 186, 74)

    def tower(cx, wide, top, roof, color):
        d.rectangle([cx - wide / 2, top, cx + wide / 2, 312], fill=stone)
        for y in range(top + 20, 312, 30):   # stones
            d.line([(cx - wide / 2 + 4, y), (cx - 2, y)], fill=dark, width=3)
            d.line([(cx + 4, y + 15), (cx + wide / 2 - 4, y + 15)], fill=dark, width=3)
        d.polygon([(cx - wide / 2 - 11, top), (cx + wide / 2 + 11, top), (cx, top - roof)], fill=color)
        d.rectangle([cx - 5, top + 22, cx + 5, top + 48], fill=(255, 206, 110))

    d.rectangle([X0, 218, X1, 312], fill=(82, 82, 94))
    for x in range(X0, X1, 32):
        d.rectangle([x, 204, x + 16, 220], fill=(82, 82, 94))
    tower(504, 82, 134, 68, gold)
    for side, color in ((-1, blue), (1, red)):
        tower(504 + side * 92, 54, 154, 60, color)
        tower(504 + side * 268, 84, 164, 78, color)
        tower(504 + side * 182, 48, 184, 50, color)
    d.pieslice([474, 226, 534, 290], 180, 360, fill=(20, 16, 20))
    d.rectangle([474, 258, 534, 312], fill=(20, 16, 20))
    for x in range(482, 534, 13):
        d.line([(x, 236), (x, 312)], fill=(126, 106, 82), width=3)
    d.rectangle([X0, 312, X1, Y1], fill=(44, 104, 48))
    return im


ROOM = room()
CASTLE = castle(ROOM)
DUSK = CASTLE.copy()                         # darker stone while they fight, so the warriors stand out
DUSK.paste(CASTLE.point(lambda v: int(v * .78)), (0, 0), shape(lambda d: d.rectangle([X0, 186, X1, 311], fill=255)))


def pose(t, who):
    """Where the hands are, forward and up from the shoulders. The player and the warrior both use this."""
    rest = [(.10, -.30), (.14, -.24)]
    a, b = rest
    reach = lambda at, high: (.34, high) if at <= t < at + .5 else (-.16, .06) if at - .5 <= t < at else None
    if who == "ice":
        b = reach(SHOT, .04) or b
        if CHARGE <= t < WON:
            a, b = (.30, -.03), (.36, .05)
        if t >= WON:
            a, b = (-.24, .34), (.24, .34)
    else:
        b = reach(FIREBALL, .08) or b
        if SHOT <= t < BLOCKED + .3:
            b = (.27, .02)
        if t >= BREATH + .4:
            a, b = (-.14, .22), (.20, .24)
        if t >= WON:
            a, b = rest
    if who == "fire":
        return [(-b[0], b[1]), (-a[0], a[1])]
    return [a, b]


def health(t):
    return 1 - .35 * (t >= HIT), 1 - span(t, BREATH + .3, WON)


def spark(im, x, y, color, k):
    d = ImageDraw.Draw(im)
    for i in range(8):
        a = i * math.tau / 8 + .3
        r0, r1 = 12 + 34 * k, 24 + 46 * k
        d.line([(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)], fill=color, width=7)


def fight(im, t):
    d = ImageDraw.Draw(im)
    down = span(t, WON, WON + .4)
    hurt = HIT <= t < HIT + .25
    person(im, LEFT - 8 * hurt, FEET, 142, WHITE if hurt else ICE, mix(ICE, (0, 0, 0), .35), (226, 242, 255), pose(t, "ice"), -.05 * hurt)
    person(im, RIGHT + 20 * down, FEET, 142 - 52 * down, mix(FIRE, (190, 84, 60), down), (170, 62, 40), (255, 214, 150), pose(t, "fire"), .20 * down)
    y = FEET - 112
    if SHOT <= t < BLOCKED + .3:             # a gold shield on a fist
        d.arc([RIGHT - 76, y - 44, RIGHT + 8, y + 44], 105, 255, fill=GOLD, width=11)
    if SHOT <= t < BLOCKED:
        x = LEFT + 56 + (RIGHT - LEFT - 146) * (t - SHOT) / (BLOCKED - SHOT)
        d.polygon([(x - 58, y - 3), (x, y - 10), (x + 34, y), (x, y + 10), (x - 58, y + 3)], fill=(206, 236, 255))
    if FIREBALL <= t < HIT:
        x = RIGHT - 60 - (RIGHT - LEFT - 100) * (t - FIREBALL) / (HIT - FIREBALL)
        for i, c in ((3, (190, 50, 30)), (2, (240, 90, 30)), (1, (255, 150, 40)), (0, (255, 236, 150))):
            r = 19 - i * 3
            d.ellipse([x + i * 17 - r, y - r, x + i * 17 + r, y + r], fill=c)
    if BLOCKED <= t < BLOCKED + .3:
        spark(im, RIGHT - 78, y, (190, 230, 255), (t - BLOCKED) / .3)
    if HIT <= t < HIT + .4:
        spark(im, LEFT + 10, y, (255, 170, 70), (t - HIT) / .4)
    if CHARGE <= t < BREATH:                 # the breath gathers in both hands
        r = 7 + 15 * (t - CHARGE) / (BREATH - CHARGE)
        x = LEFT + 64
        glow(im, (90, 160, 255), shape(lambda m: m.ellipse([x - r * 1.7, y - r * 1.7, x + r * 1.7, y + r * 1.7], fill=170)), 7)
        ImageDraw.Draw(im).ellipse([x - r, y - r, x + r, y + r], fill=(230, 246, 255))
    if BREATH <= t < WON:
        far = span(t, BREATH - .1, BREATH + .35)
        end = LEFT + 60 + (RIGHT - LEFT - 40) * far
        d.polygon([(LEFT + 56, y - 7), (end, y - 34 * far), (end + 14, y), (end, y + 34 * far), (LEFT + 56, y + 7)], fill=(70, 130, 230))
        d.polygon([(LEFT + 56, y - 4), (end, y - 13 * far), (end, y + 13 * far), (LEFT + 56, y + 4)], fill=(222, 242, 255))
        rnd = random.Random(int(t * 8))
        for _ in range(16):
            u = rnd.random() * far
            x, yy = LEFT + 60 + (RIGHT - LEFT - 40) * u, y + rnd.uniform(-46, 46) * u
            d.line([(x, yy), (x + 13, yy)], fill=(255, 255, 255), width=5)


def scene(t):
    im = grow(ROOM, CASTLE, AT, span(t, BUILT, BUILT + .9), WALL, 380) if t < SHOT - .5 else DUSK.copy()
    if t >= BUILT + .8:
        fight(im, t)
    trace(im, EDGE, AT, span(t, SEEN, SEEN + .5) if SEEN <= t < SHOT - .5 else 0)
    for x, who, color in ((92, "ice", (70, 110, 190)), (916, "fire", (190, 74, 54))):
        person(im, x, 354, 138, color, (66, 72, 100), (236, 176, 136), pose(t, who))
    listen(im, t, SAID, AT, 74)
    return im


def frame(t):
    f = Frame()
    f.picture(scene(t))
    SAID.show(f, t, None if t < BUILT else 0 if t < SHOT - .5 else 1)
    if t >= BUILT + .9:
        for share, name, c, color in zip(health(t), ("ICE ", "FIRE"), (24, 82), (ICE, FIRE)):
            n = round(share * 14)
            f.text(4, c, f"{name} [" + "#" * n + " " * (14 - n) + "]", color, True)
    if t >= WON + .3:
        for r, s in ((14, ""), (15, "ICE WINS"), (16, "")):
            f.text(r, 55, s.center(16), WHITE, True)
    return finish(f, NAME, status(t, SAID, (SEEN, "found the wall"), (BUILT, "building the castle"), (SHOT - .5, "fight!"), (SHOT, "an icicle"),
                                  (BLOCKED, "blocked"), (FIREBALL, "a fireball"), (HIT, "hit"), (CHARGE, "hold to charge"), (BREATH, "ice breath"), (WON, "ice wins")))
