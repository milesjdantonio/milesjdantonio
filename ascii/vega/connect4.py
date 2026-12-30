"""Connect 4 on a garage door: Vega puts a button under each column, and pressing one drops a disc."""
import random
import numpy as np
from PIL import Image, ImageDraw
from engine import Frame, PX, PY
from .kit import (OUTLINE, WHITE, H, W, WR, Said, blank, edge_of, finish, grow, listen, mix, night, shape, span, status, trace)

NAME, SECONDS = "connect 4", 14
SAID = Said(['"Hey Vega, turn my garage door into Connect 4.', ' Give us a button for each column."'])
SEEN = SAID.ready
BUILT = SEEN + .6
BUTTONS = BUILT + .9                         # they light up one after another
START, EACH, PRESS = BUTTONS + .9, .62, .2   # a move starts, and its button goes down this much later
COLS7, ROWS6, CELL, TALL = 7, 6, 64, 35
X0, Y0 = 280, 46                             # the top left of the board
DOOR = (X0 - 24, Y0, X0 + CELL * 7 + 24, H)
ROW = 17                                     # the first line of the buttons, in characters
AT = (X0 + CELL * 3.5, 186)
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
    im = night(floor=H, sky=(10, 9, 14))
    d, rnd = ImageDraw.Draw(im), random.Random(9)
    for _ in range(70):
        x, y = rnd.randrange(0, W, 32), rnd.randrange(52, 355, 15)
        d.line([(x, y), (x + 22, y)], fill=(110, 66, 56), width=3)
    d.rectangle(DOOR, fill=(52, 54, 64))
    for y in range(56, DOOR[3], 60):          # the door's panels
        d.line([(DOOR[0], y), (DOOR[2], y)], fill=(136, 140, 156), width=4)
        for x in range(DOOR[0] + 32, DOOR[2] - 60, 112):
            d.rectangle([x, y + 15, x + 84, y + 46], outline=(104, 108, 124), width=3)
    return im


def middle(c, y):
    return X0 + CELL * (c + .5), Y0 + TALL * (ROWS6 - y - .5)


def board(im):
    im = im.copy()
    d = ImageDraw.Draw(im)
    d.rectangle(DOOR, fill=(4, 5, 12))
    d.rectangle([X0 - 8, Y0, X0 + CELL * 7 + 8, Y0 + TALL * 6], fill=FRAME)
    for c in range(COLS7):
        for y in range(ROWS6):
            x, yy = middle(c, y)
            d.ellipse([x - 22, yy - 16, x + 22, yy + 16], fill=(4, 5, 12))
    return im


HOUSE = house()
BOARD = board(HOUSE)


def scene(t):
    im = grow(HOUSE, BOARD, AT, span(t, BUILT, BUILT + .8), MASK, 330)
    trace(im, EDGE, AT, span(t, SEEN, SEEN + .5) if SEEN <= t < BUTTONS else 0)
    d = ImageDraw.Draw(im)
    for n, (c, y, who) in enumerate(DISCS):
        at, color = START + n * EACH + PRESS, (RED, YELLOW)[who]
        if t < at:
            break
        if t >= WON:
            color = mix(color, (0, 0, 0), .3) if (c, y) not in FOUR else WHITE if int((t - WON) * 4) % 2 == 0 else color
        x, end = middle(c, y)
        k = min(1, (t - at) / .28)
        yy = 60 + (end - 60) * k * k
        d.ellipse([x - 20, yy - 15, x + 20, yy + 15], fill=color)
    listen(im, t, SAID, AT, 74)
    return im


def hands(t):
    """The two players' hands. Each comes up from its own side and puts a finger on a button."""
    im = blank()
    d = ImageDraw.Draw(im)
    for n, c in enumerate(MOVES):
        who, off = n % 2, abs(t - (START + n * EACH + PRESS + .06))
        up = 1 - span(off, .14, .44)
        if up <= 0:
            continue
        side = 1 if who else -1
        x, y = X0 + CELL * (c + .5) + side * 60 * (1 - up), 291 + 90 * (1 - up)
        skin, line, sleeve = (240, 182, 142), (70, 34, 34), ((214, 60, 54), (214, 172, 48))[who]
        d.line([(x + side * 62, y + 44), (x + side * 250, y + 84)], fill=sleeve, width=46)
        d.line([(x, y), (x + side * 30, y + 28)], fill=skin, width=17)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=skin)
        d.ellipse([x + side * 48 - 32, y + 12, x + side * 48 + 32, y + 66], fill=skin)
        for k in range(3):                   # the fingers that are folded in
            d.line([(x + side * (24 + k * 4), y + 36 + k * 10), (x + side * (46 + k * 4), y + 33 + k * 10)], fill=line, width=4)
    return im


def buttons(f, t):
    pressed = {c: n % 2 for n, c in enumerate(MOVES) if 0 <= t - (START + n * EACH + PRESS) < .26}
    for c in range(COLS7):
        if t < BUTTONS + c * .08:
            break
        at, color = X0 // PX + c * 8, OUTLINE
        rows = [".-----.", f"|  {c + 1}  |", "'-----'"]
        if c in pressed:
            color = (RED, YELLOW)[pressed[c]]
            rows = [".#####.", f"##[{c + 1}]##", "'#####'"]
        for i, s in enumerate(rows):
            f.text(ROW + i, at, s, color, True)


def frame(t):
    f = Frame()
    f.picture(scene(t))
    buttons(f, t)
    if START - .5 < t < WON + .5:            # the hands go in front of the buttons
        im = hands(t)
        seen = np.asarray(im.convert("L").resize((W // PX, WR), Image.Resampling.BOX)) > 40
        f.picture(im, mask=seen)
    SAID.show(f, t, None if t < BUILT else 0 if t < BUTTONS else 1)
    words = [(SEEN, "found the garage door"), (BUILT, "building the board"), (BUTTONS, "press a button")]
    words += [(START + n * EACH + PRESS, ("red", "yellow")[who] + f" pressed {c + 1}") for n, (c, _, who) in enumerate(DISCS)]
    if t >= WON + .3:
        for r, s in ((4, ""), (5, "RED WINS"), (6, "")):
            f.text(r, 55, s.center(16), WHITE, True)
    return finish(f, NAME, status(t, SAID, *words, (WON, "four in a row!")))
