"""HeyVega: six things to ask Vega for, one after another. Each scene is a file in vega/.

python heyvega.py                      makes ../assets/heyvega.svg
python heyvega.py --look DIR [NAME]    makes a contact sheet of each scene, or of one, and leaves the svg alone
"""
import importlib, sys
from concurrent.futures import ProcessPoolExecutor
from engine import sheet, write
from vega.kit import LIGHT, OUTLINE

FPS = 8
SCENES = ["tree", "castle", "battleship", "connect4", "chest", "pool"]
STILL = ("pool", 8.4)                        # shown when motion is turned off
DESC = ("ASCII animation of six things to ask Vega for. Each time a ball of teal light opens, swirls, and outlines something real, and the scene grows out of it. "
        "A rainbow spiral winds around a tree and flies to a closed fist. "
        "A castle covers a wall and two players fight as ice and fire warriors that copy their moves. "
        "A pool table becomes a game of Battleship played by calling out squares. "
        "A garage door becomes Connect 4, and red gets four in a row. "
        "A cardboard box becomes a treasure chest that opens when someone knocks. "
        "Lines of light show where a pool shot will go, Vega marks where to hit, and the ball drops.")


def frames_of(name):
    s = importlib.import_module("vega." + name)
    return [s.frame(i / FPS) for i in range(round(FPS * s.SECONDS))]


def look(job):
    folder, name = job
    frames = frames_of(name)
    sheet(f"{folder}/{name}.png", frames, [round(len(frames) * (i + .5) / 12) for i in range(12)], 3)


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:     # one scene to a process
        if "--look" in sys.argv:
            folder, *only = sys.argv[sys.argv.index("--look") + 1:]
            list(pool.map(look, [(folder, n) for n in only or SCENES]))
        else:
            made = dict(zip(SCENES, pool.map(frames_of, SCENES)))
            still = sum(len(made[n]) for n in SCENES[:SCENES.index(STILL[0])]) + round(STILL[1] * FPS)
            write("../assets/heyvega.svg", [f for n in SCENES for f in made[n]], FPS, "HeyVega", DESC, still, colors=160, pin=(LIGHT, OUTLINE))
