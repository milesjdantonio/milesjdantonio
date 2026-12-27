"""The crossword game: a real grid is solved word by word, and each word lands on a boss."""
import math, random, sys
import numpy as np
from PIL import Image, ImageEnhance
from engine import COLS, ROWS, PX, PY, Frame, sheet, write

FPS, SECONDS = 8, 15
GRID = ["KIWI.", "INERT", "SNAKE", "SEVEN", ".REDS"]
BOSSES = [("THE BIG ERASER", "eraser", (255, 150, 170)), ("CAPTAIN KRAKEN", "kraken", (186, 140, 255)), ("THE VOID", "void", (255, 190, 110))]
LINE, FAINT, WHITE, GOLD, GREEN, RED = (108, 124, 156), (70, 82, 106), (240, 244, 252), (255, 209, 102), (110, 231, 160), (255, 107, 107)
R0, C0, CWID = 5, 6, 8                       # the board: where it starts and how wide a square is
BR, BC, BW, BH = 3, 70, 48, 21               # the boss
art = {}
for _, name, _c in BOSSES:
    im = Image.open(f"art/{name}.png").convert("RGBA").resize((BH * PY, BH * PY), Image.Resampling.LANCZOS)
    flat = Image.new("RGB", (BW * PX, BH * PY), (0, 0, 0))
    flat.paste(im, ((BW * PX - BH * PY) // 2, 0), im)
    art[name] = ImageEnhance.Brightness(ImageEnhance.Color(flat).enhance(1.25)).enhance(1.12)

# every keystroke: (time, row, col), an answer at a time; then the moment each answer is finished
KEYS, HITS = [], []
t = .6
for r, row in enumerate(GRID):
    for c, ch in enumerate(row):
        if ch != ".":
            KEYS.append((t, r, c))
            t += .22
    HITS.append((t, r))
    t += 1.35 if r % 2 else .5
# which boss is up, and when it falls: two answers, two answers, then the last one
FALL = [HITS[1][0] + .55, HITS[3][0] + .55, HITS[4][0] + .55]
START = [0, FALL[0] + .75, FALL[1] + .75]
sparks = random.Random(3)
SPARK = [(sparks.uniform(0, 6.28), sparks.uniform(.4, 1), sparks.choice("*+x.o")) for _ in range(46)]


def lerp(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def board(f, t):
    typed = [(r, c) for at, r, c in KEYS if t >= at]
    done = {r: at for at, r in HITS if t >= at}
    now = typed[-1] if typed else (0, 0)
    won = t > FALL[2]
    for r in range(5):
        for c in range(5):
            y, x = R0 + r * 3, C0 + c * CWID
            if GRID[r][c] == ".":
                continue
            glow = 1 - min(1, (t - done[r]) / .6) if r in done else 0
            wave = max(0, math.sin((t - FALL[2]) * 5 - (r + c) * .7)) if won else 0
            edge = lerp(lerp(LINE, GREEN, glow), GOLD, wave)
            for yy in (y, y + 3):
                f.text(yy, x, "+" + "-" * (CWID - 1) + "+", edge)
            for yy in (y + 1, y + 2):
                f.text(yy, x, "|", edge)
                f.text(yy, x + CWID, "|", edge)
    n = 0
    for r in range(5):
        for c in range(5):
            if GRID[r][c] == ".":
                continue
            y, x = R0 + r * 3, C0 + c * CWID
            if c == 0 or r == 0 or GRID[r][c - 1] == "." or GRID[r - 1][c] == ".":
                n += 1
                f.text(y + 1, x + 1, str(n), FAINT)
            if (r, c) in typed:
                fresh = (r, c) == now and r not in done
                f.text(y + 2, x + 4, GRID[r][c], GOLD if fresh or won else GREEN if r in done else WHITE)
            elif not won and typed and r == now[0] and r not in done:
                f.text(y + 2, x + 3, "___", FAINT)


def bar(f, r, c, label, share, color, width=22):
    full = round(share * width)
    f.text(r, c, label, WHITE)
    f.text(r, c + len(label) + 1, "[" + "#" * full, color)
    f.text(r, c + len(label) + 2 + full, "." * (width - full), FAINT)
    f.text(r, c + len(label) + 2 + width, "]", color)


def frame(t):
    f = Frame()
    typed = sum(t >= at for at, _, _ in KEYS)
    k = 0 if t < START[1] else 1 if t < START[2] else 2
    name, key, tone = BOSSES[k]
    fallen = t >= FALL[k]
    bar(f, 1, C0, "YOU ", typed / len(KEYS), GREEN)
    begin, gone = START[k], FALL[k]
    race = (.05, .22, .52)[k] + (min(t, gone) - begin) / (gone - begin) * (.20, .36, .30)[k] if t > begin else 0
    bar(f, 1, BC + 9, "BOSS", race, FAINT if fallen else RED)
    board(f, t)
    # the boss: slides in, is knocked back by each answer, then comes apart
    hit = max([1 - (t - at - .4) / .35 for at, _ in HITS if 0 <= t - at - .4 < .35] or [0])
    if t >= begin:
        come = min(1, (t - begin) / .5)
        shift = round((1 - come) ** 2 * 40 + hit * 3)
        im = art[key]
        if hit > .4:
            im = ImageEnhance.Brightness(im).enhance(1.3)
        mask = np.random.default_rng(5).random((BH, BW)) > (t - gone) / .6 if fallen else None
        if not fallen or t - gone < .6:
            f.picture(im, BR + (0 if fallen else round(math.sin(math.floor(t * 2) * 1.5) * .6)), BC + shift, mask=mask)
        label = f"{name}  K.O." if fallen else name
        f.text(ROWS - 2, BC + (BW - len(label)) // 2, label, GOLD if fallen else tone)
    # each finished answer flies at the boss
    for at, r in HITS:
        p = (t - at) / .42
        if 0 <= p < 1:
            word = GRID[r].strip(".")
            x = C0 + 5 * CWID + 2 + p * (BC + 12 - C0 - 5 * CWID)
            y = R0 + r * 3 + 2 + (12 - R0 - r * 3) * p - math.sin(p * math.pi) * 2
            f.text(round(y), round(x) - 7, "- = ", FAINT)
            f.text(round(y), round(x) - 3, word + ">", GOLD)
    for i, gone_at in enumerate(FALL):
        p = (t - gone_at) / .9
        if 0 <= p < 1:
            for a, v, ch in SPARK:
                d = (1 - (1 - p) ** 2) * v
                f.text(round(BR + BH / 2 + math.sin(a) * d * 12), round(BC + BW / 2 + math.cos(a) * d * 30), ch, lerp(GOLD, BOSSES[i][2], p))
    for i, (s, color) in enumerate((("SOLVED", GOLD), ("three bosses down", WHITE), ("new puzzles every midnight", (150, 168, 196)))):
        since = t - FALL[2] - .9 - i * .3
        if since > 0:
            f.text(10 + i * 2, BC + (BW - len(s)) // 2, s[:int(since * 40)], color)
    f.text(ROWS - 2, C0, "> schmollcrossword.com", GREEN)
    return f


if __name__ == "__main__":
    frames = [frame(i / FPS) for i in range(FPS * SECONDS)]
    if "--look" in sys.argv:
        print("falls", [round(x, 1) for x in FALL])
        sheet("../../look-crossword.png", frames, [0, 14, 24, 32, 54, 68, 92, 118])
    write("../assets/crossword.svg", frames, FPS, "Schmoll Crossword", "ASCII animation. A five by five crossword is solved one word at a time. Each finished word flies at a boss, and three bosses are knocked out: the Big Eraser, Captain Kraken and the Void.", still=54)
