"""Battleship on a pool table. Vega hides one fleet for each player, and they play by calling out squares."""
from PIL import ImageDraw
from engine import Frame, PX, PY
from .kit import (GOLD, OUTLINE, WHITE, Said, edge_of, finish, grow, listen, night, person, shape, span, status, table, trace)

NAME, SECONDS = "battleship", 12.5
SAID = Said(['"Hey Vega, make this pool table a Battleship game."'])
SEEN = SAID.ready
BUILT = SEEN + .6
START, EACH = BUILT + 1.1, .95
C0, R0 = 39, 9                               # where square A1 is, in characters. A square is 5 wide
X0, Y0, X1, Y1 = 32 * PX, 5 * PY, 94 * PX, 22 * PY
AT = ((X0 + X1) / 2, (Y0 + Y1) / 2)
SHIPS = [["C6", "C7", "C8", "C9"], ["H3", "I3"]]             # the fleet each player hunts; the rest stays hidden
CALLS = ["C7", "F4", "C8", "H3", "C9", "J8", "C6"]           # the two players take turns
assert len(set(CALLS)) == len(CALLS) and set(SHIPS[0]) == set(CALLS[::2]), "the first player sinks the ship with their last call"
SUNK = START + EACH * (len(CALLS) - 1) + .45
PLAYER = [GOLD, (214, 160, 255)]
SEA, LINE, FOAM = (12, 40, 104), (66, 100, 176), (70, 128, 222)
TABLE = shape(lambda d: d.rounded_rectangle([X0, Y0, X1, Y1], 16, fill=255))
EDGE = edge_of(TABLE)
ROOM = night(floor=360, sky=(9, 9, 14))
FELT = table(ROOM, X0, Y0, X1, Y1)
OCEAN = ROOM.copy()
ImageDraw.Draw(OCEAN).rectangle([FELT[0] + 14, FELT[1] + 12, FELT[2] - 14, FELT[3] - 12], fill=SEA)


def square(name):
    return R0 + ord(name[0]) - 65, C0 + (int(name[1:]) - 1) * 5


def board(f, t):
    f.text(R0 - 1, C0 - 3, " " * 55, LINE, True)
    f.text(R0 + 10, C0 - 3, " " * 55, LINE, True)
    for n in range(10):
        f.text(R0 - 1, C0 + n * 5 + 2, str(n + 1), WHITE)
        f.text(R0 + n, C0 - 3, f" {chr(65 + n)} ", WHITE, True)
        for m in range(10):
            f.text(R0 + n, C0 + m * 5, "|  ~ " if (n * 7 + m * 3) % 5 == 0 else "|  . ", LINE, True)
            if (n * 7 + m * 3) % 5 == 0:
                f.text(R0 + n, C0 + m * 5 + 3, "~", FOAM)
        f.text(R0 + n, C0 + 50, "| ", LINE, True)
    for i, call in enumerate(CALLS):
        r, c = square(call)
        at = START + i * EACH
        if at <= t < at + .4:                # Vega lights up the square it heard before it counts
            f.text(r, c, "[" + call.center(4) + "]", OUTLINE, True)
        elif t >= at + .4:
            if any(call in s for s in SHIPS):
                new = t < at + .65
                f.text(r, c + 1, "*XX*" if new else " XX ", (255, 236, 150) if new else (255, 96, 70), True)
            else:
                f.text(r, c + 1, " oo ", WHITE, True)
    if t >= SUNK:                            # the whole ship shows itself
        r, c = square("C6")
        blink = int((t - SUNK) * 4) % 2
        f.text(r, c, "<==[##]==[##]=[##]==>", (255, 150, 70) if blink else (232, 238, 250), True)
        for i in range(4):
            f.text(r - 1, c + 2 + i * 5, ("^*", "*^")[(blink + i) % 2], (255, 120, 60))
        f.text(R0 + 5, C0 + 16, " " * 24, GOLD, True)
        f.text(R0 + 6, C0 + 16, " YOU SANK A BATTLESHIP! ", GOLD, True)
        f.text(R0 + 7, C0 + 16, " " * 24, GOLD, True)


def scene(t):
    im = grow(ROOM, OCEAN, AT, span(t, BUILT, BUILT + .8), TABLE, 340)
    trace(im, EDGE, AT, span(t, SEEN, SEEN + .5) if SEEN <= t < START - .1 else 0)
    turn = int((t - START) / EACH) if t >= START else -1
    for i, (x, color) in enumerate(((128, (188, 140, 60)), (880, (132, 90, 180)))):
        side = 1 - 2 * i
        hands = [(-.16, -.30), (.16, -.30)]
        if t >= SUNK and i == 0:
            hands = [(-.24, .34), (.24, .34)]
        elif turn % 2 == i and 0 <= turn < len(CALLS):
            hands[1 - i] = (.32 * side, .0)
        person(im, x, 344, 172, color, (66, 72, 100), (236, 176, 136), hands)
    listen(im, t, SAID, AT, 74)
    return im


def frame(t):
    f = Frame()
    f.picture(scene(t))
    if t >= BUILT + .6:
        board(f, t)
    SAID.show(f, t, None if t < BUILT else "all" if t < START else None)
    words = [(SEEN, "found the table"), (BUILT, "hiding the ships")]
    for i, call in enumerate(CALLS):
        at = START + i * EACH
        good = any(call in s for s in SHIPS)
        words += [(at, f"heard {call}"), (at + .4, "hit!" if good else "miss")]
        if at - .1 <= t < at + EACH - .15:
            f.text(8, 13 if i % 2 == 0 else 107, f'"{call}"', PLAYER[i % 2])
    return finish(f, NAME, status(t, SAID, *words, (SUNK, "sunk!")))
