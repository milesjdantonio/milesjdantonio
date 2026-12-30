"""Battleship on a pool table: a board and a fleet for each player, a divider between them, and squares called out loud."""
import math
from PIL import ImageDraw
from engine import Frame, PX, PY
from .kit import (GOLD, HOT, OUTLINE, WHITE, Said, edge_of, finish, grow, listen, night, person, shape, span, status, table, trace)

NAME, SECONDS = "battleship", 14
SAID = Said(['"Hey Vega, make this pool table a Battleship game.', ' Give us each a board, with a divider in the middle."'])
SEEN = SAID.ready
BUILT = SEEN + .55
PLACE = BUILT + .8                           # the ships are set down one at a time
START, EACH = PLACE + 1.2, .92
AIM, LAND = .32, .56                         # after a call: the shot leaves, then it lands
X0, Y0, X1, Y1 = 14 * PX, 4 * PY, 112 * PX, 23 * PY
AT = ((X0 + X1) / 2, (Y0 + Y1) / 2)
R0, COLS0 = 8, (20, 68)                      # where square A1 is on each board, in characters. A square is 4 wide
PLAYER = [GOLD, (214, 160, 255)]
STEEL, WATER, SEA = (186, 198, 220), (66, 112, 200), (12, 40, 104)
RED, FIRE = (255, 84, 64), (255, 226, 120)
# each player's ships: first square, length, and across or down
FLEETS = [[("B2", 5, "across"), ("E9", 4, "down"), ("D3", 3, "down"), ("H4", 3, "across"), ("J8", 2, "across")],
          [("I3", 5, "across"), ("C5", 4, "across"), ("E2", 3, "down"), ("A2", 3, "across"), ("F9", 2, "down")]]
CALLS = ["C6", "F6", "C7", "D3", "C8", "E3", "C5"]           # taking turns, each at the other player's board


def place(name):
    return ord(name[0]) - 65, int(name[1:]) - 1


def squares(ship):
    (r, c), n, way = place(ship[0]), ship[1], ship[2]
    return [(r + i * (way == "down"), c + i * (way == "across")) for i in range(n)]


for _fleet in FLEETS:
    _all = [s for ship in _fleet for s in squares(ship)]
    assert len(set(_all)) == len(_all) == 17 and all(0 <= r < 10 and 0 <= c < 10 for r, c in _all), "five ships that fit and don't overlap"
SUNK_SHIP = FLEETS[1][1]
assert set(squares(SUNK_SHIP)) == {place(c) for c in CALLS[::2]}, "the first player's last call sinks the battleship"
SUNK = START + EACH * (len(CALLS) - 1) + LAND

ROOM = night(floor=360, sky=(9, 9, 14))
FELT = table(ROOM, X0, Y0, X1, Y1)
TABLE = shape(lambda d: d.rounded_rectangle([X0, Y0, X1, Y1], 16, fill=255))
EDGE = edge_of(TABLE)
OCEAN = ROOM.copy()
_d = ImageDraw.Draw(OCEAN)
_d.rectangle([FELT[0] + 6, FELT[1] + 6, FELT[2] - 6, FELT[3] - 6], fill=SEA)
_d.rectangle([61 * PX + 4, FELT[1] - 6, 65 * PX - 4, FELT[3] + 6], fill=(150, 160, 184), outline=(226, 232, 244), width=5)


def cell(board, r, c):
    return R0 + r, COLS0[board] + c * 4


def hull(ship):
    """The characters of each square of a ship, with a hole for a peg in the middle."""
    n = ship[1]
    if ship[2] == "across":
        return ["<#:#" if i == 0 else "##:>" if i == n - 1 else "##:#" for i in range(n)]
    return [" /:\\" if i == 0 else " \\:/" if i == n - 1 else " #:#" for i in range(n)]


def board(f, b, t):
    left = COLS0[b]
    for r in range(6, 21):
        f.text(r, left - 3, " " * 44, WATER, True)
    f.text(6, left + 16, f"PLAYER {b + 1}", PLAYER[b])
    for n in range(10):
        f.text(R0 - 1, left + n * 4 + 2 - (n == 9), str(n + 1), WHITE)
        f.text(R0 + n, left - 2, chr(65 + n), WHITE)
        for c in range(10):
            f.text(R0 + n, left + c * 4 + 2, ".", WATER)
    for i, ship in enumerate(FLEETS[b]):
        at = PLACE + i * .2
        if t >= at:
            for (r, c), s in zip(squares(ship), hull(ship)):
                f.text(*cell(b, r, c), s, WHITE if t < at + .2 else STEEL)
    gone = b == 1 and t >= SUNK
    f.text(19, left + 13, f"SHIPS LEFT: {5 - gone}", RED if gone else PLAYER[b])


def shots(f, t):
    for i, call in enumerate(CALLS):
        at, b = START + i * EACH, 1 - i % 2
        if t < at:
            break
        spot = place(call)
        r, c = cell(b, *spot)
        ship = next((s for s in FLEETS[b] if spot in squares(s)), None)
        if t < at + LAND:                    # Vega lights up the square it heard, then the shot flies over the divider
            f.text(r, c, "[" + call.center(2) + "]", OUTLINE, True)
            if t >= at + AIM:
                k = (t - at - AIM) / (LAND - AIM) * .8 + .1
                c0 = COLS0[1 - b] + 20
                f.text(round(12 + (r - 12) * k - math.sin(k * math.pi) * 5), round(c0 + (c - c0) * k), "(@)", HOT)
        elif ship:
            new = t < at + LAND + .2
            s = "*XX*" if new else hull(ship)[squares(ship).index(spot)].replace(":", "X")
            f.text(r, c, s, FIRE if new else RED)
        else:
            f.text(r, c, " (o)", WHITE, True)
    if t >= SUNK:                            # the whole ship burns
        for i, spot in enumerate(squares(SUNK_SHIP)):
            r, c = cell(1, *spot)
            lit = (int((t - SUNK) * 4) + i) % 2
            f.text(r, c, hull(SUNK_SHIP)[i].replace(":", "X"), FIRE if lit else RED)
            f.text(r - 1, c + 1, "^*^" if lit else "*^*", (255, 130, 60))


def scene(t):
    im = grow(ROOM, OCEAN, AT, span(t, BUILT, BUILT + .8), TABLE, 420)
    trace(im, EDGE, AT, span(t, SEEN, SEEN + .5) if SEEN <= t < PLACE else 0)
    turn = int((t - START) / EACH) if t >= START else -1
    for i, (x, color) in enumerate(((54, (188, 140, 60)), (954, (132, 90, 180)))):
        hands = [(-.16, -.30), (.16, -.30)]
        if t >= SUNK and i == 0:
            hands = [(-.20, .34), (.20, .34)]
        elif t < SUNK and turn % 2 == i and turn >= 0:
            hands[1 - i] = (.25 * (1 - 2 * i), .02)
        person(im, x, 350, 172, color, (66, 72, 100), (236, 176, 136), hands)
    listen(im, t, SAID, AT, 74)
    return im


def frame(t):
    f = Frame()
    f.picture(scene(t))
    if t >= BUILT + .7:
        board(f, 0, t)
        board(f, 1, t)
        shots(f, t)
    SAID.show(f, t, None if t < BUILT or t >= START else "all")
    words = [(SEEN, "found the table"), (BUILT, "building two boards"), (PLACE, "placing the ships")]
    for i, call in enumerate(CALLS):
        at = START + i * EACH
        good = any(place(call) in squares(s) for s in FLEETS[1 - i % 2])
        words += [(at, f"player {i % 2 + 1}: {call}"), (at + LAND, "hit!" if good else "miss")]
        if at <= t < at + EACH - .1 and t < SUNK:
            f.text(9, 5 if i % 2 == 0 else 117, f'"{call}"', PLAYER[i % 2])
    if t >= SUNK + .3:
        f.text(3, 98, '"You sank my battleship!"', PLAYER[1])
    return finish(f, NAME, status(t, SAID, *words, (SUNK, "sunk!")))
