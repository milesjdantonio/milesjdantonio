"""Connect 4 on a garage door: point at a column and Vega drops the disc."""
import random
from PIL import ImageDraw
from engine import Frame
from .kit import (OUTLINE, WHITE, W, Said, edge_of, finish, grow, listen, mix, night, person, shape, span, status, trace)

NAME, SECONDS = "connect 4", 12.5
SAID = Said(['"Hey Vega, turn my garage door into Connect 4.', ' Drop a disc in the column we point at."'])
SEEN = SAID.ready
BUILT = SEEN + .6
START, EACH = BUILT + 1, .56
COLS7, ROWS6, CELL, TALL = 7, 6, 64, 45
X0, Y0 = 280, 75                             # the top left of the board
DOOR = (X0 - 16, 48, X0 + CELL * 7 + 16, 350)
AT = (X0 + CELL * 3.5, 200)
RED, YELLOW, FRAME = (255, 74, 66), (255, 218, 74), (34, 70, 190)
MOVES = [2, 3, 3, 4, 4, 5, 6, 5, 4, 5, 5]    # columns, red first


def play(moves):
    """Every disc as (column, height, player), and the four that win. Stops if the game breaks the rules."""
    tall, discs, won = [0] * COLS7, [], None
    for n, c in enumerate(moves):
        assert won is None and tall[c] < ROWS6, "a move after the end, or in a full column"
        discs.append((c, tall[c], n % 2))
        tall[c] += 1
        mine = {(x, y) for x, y, who in discs if who == n % 2}
        for x, y in mine:
            for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
                four = [(x + i * dx, y + i * dy) for i in range(4)]
                if mine.issuperset(four):
                    won = four
    assert won, "nobody won"
    return discs, won


DISCS, FOUR = play(MOVES)
WON = START + EACH * len(MOVES)
MASK = shape(lambda d: d.rectangle(DOOR, fill=255))
EDGE = edge_of(MASK)


def house():
    im = night(floor=351, ground=(84, 84, 98), sky=(10, 9, 14))
    d, rnd = ImageDraw.Draw(im), random.Random(9)
    for _ in range(60):
        x, y = rnd.randrange(0, W, 32), rnd.randrange(52, 340, 15)
        d.line([(x, y), (x + 22, y)], fill=(110, 66, 56), width=3)
    d.rectangle(DOOR, fill=(52, 54, 64))
    for y in range(DOOR[1] + 8, DOOR[3], 60):          # the door's panels
        d.line([(DOOR[0], y), (DOOR[2], y)], fill=(136, 140, 156), width=4)
        for x in range(DOOR[0] + 24, DOOR[2] - 60, 112):
            d.rectangle([x, y + 15, x + 84, y + 46], outline=(104, 108, 124), width=3)
    return im


def middle(c, y):
    return X0 + CELL * (c + .5), Y0 + TALL * (ROWS6 - y - .5)


def board(im):
    im = im.copy()
    d = ImageDraw.Draw(im)
    d.rectangle(DOOR, fill=(4, 5, 12))
    d.rectangle([X0 - 8, Y0, X0 + CELL * 7 + 8, Y0 + TALL * 6 + 4], fill=FRAME)
    for c in range(COLS7):
        for y in range(ROWS6):
            x, yy = middle(c, y)
            d.ellipse([x - 24, yy - 20, x + 24, yy + 20], fill=(4, 5, 12))
    return im


HOUSE = house()
BOARD = board(HOUSE)


def disc(d, x, y, color):
    d.ellipse([x - 22, y - 18, x + 22, y + 18], fill=color)


def scene(t):
    im = grow(HOUSE, BOARD, AT, span(t, BUILT, BUILT + .8), MASK, 330)
    trace(im, EDGE, AT, span(t, SEEN, SEEN + .5) if SEEN <= t < START - .1 else 0)
    d = ImageDraw.Draw(im)
    point = None
    for n, (c, y, who) in enumerate(DISCS):
        at, color = START + n * EACH, (RED, YELLOW)[who]
        if t < at:
            break
        x, end = middle(c, y)
        k = min(1, max(0, (t - at - .2) / .25))
        if k < 1:
            point = (who, c)
            d.rectangle([x - CELL / 2, Y0 - 2, x + CELL / 2, Y0 + TALL * 6 + 4], outline=OUTLINE, width=5)
        if t >= WON and (c, y) in FOUR and int((t - WON) * 4) % 2 == 0:
            color = WHITE
        elif t >= WON and (c, y) not in FOUR:
            color = mix(color, (0, 0, 0), .3)
        disc(d, x, 61 + (end - 61) * k * k, color)
    for who, (x, color) in enumerate(((140, (190, 64, 58)), (868, (190, 156, 50)))):
        side = 1 - 2 * who
        hands = [(-.16, -.30), (.16, -.30)]
        if point and point[0] == who:
            hands[1 - who] = (side * .36, .10)
        if t >= WON and who == 0:
            hands = [(-.24, .34), (.24, .34)]
        person(im, x, 354, 176, color, (66, 72, 100), (236, 176, 136), hands)
    listen(im, t, SAID, AT, 74)
    return im


def frame(t):
    f = Frame()
    f.picture(scene(t))
    SAID.show(f, t, None if t < BUILT else 0 if t < START else 1)
    words = [(SEEN, "found the garage door"), (BUILT, "building the board")]
    words += [(START + n * EACH, ("red", "yellow")[who] + f": column {c + 1}") for n, (c, _, who) in enumerate(DISCS)]
    if t >= WON + .3:
        for r, s in ((7, ""), (8, "RED WINS"), (9, "")):
            f.text(r, 55, s.center(16), WHITE, True)
    return finish(f, NAME, status(t, SAID, *words, (WON, "four in a row!")))
