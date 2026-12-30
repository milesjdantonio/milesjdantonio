"""HeyVega: six things to ask Vega for, one after another, and each one by itself. Each scene is a file in vega/.

python heyvega.py                      makes ../assets/heyvega.svg, and ../assets/vega/NAME.svg for each scene
python heyvega.py --look DIR [NAME]    makes a contact sheet of each scene, or of one, and leaves the svgs alone
"""
import importlib, os, sys
from concurrent.futures import ProcessPoolExecutor
from engine import sheet, write
from vega.kit import LIGHT, OUTLINE

FPS = 8
# each scene: the second to show when motion is turned off, and what happens in it
SCENES = {
    "tree": (6.5, "A rainbow spiral winds around a tree and flies to a closed fist."),
    "castle": (9.4, "A castle covers a wall and two players fight as ice and fire warriors that copy their moves."),
    "battleship": (13, "A pool table becomes a game of Battleship, with a board and a fleet for each player and a divider between them. "
                       "They call out squares, shots fly across, and a battleship sinks."),
    "connect4": (12.8, "A garage door becomes Connect 4 with a button under each column. Two hands take turns pressing them, and red gets four in a row."),
    "chest": (9, "A cardboard box becomes a treasure chest that opens when someone knocks."),
    "pool": (8.4, "Lines of light show where a pool shot will go, Vega marks where to hit, and the ball drops."),
}
STILL = "pool"                               # the scene all six together show when motion is turned off
VEGA = "a ball of teal light opens, swirls, and outlines something real, and the scene grows out of it. "


def save(path, frames, title, desc, still):
    write(path, frames, FPS, title, desc, still, colors=160, pin=(LIGHT, OUTLINE))


def frames_of(name):
    s = importlib.import_module("vega." + name)
    return [s.frame(i / FPS) for i in range(round(FPS * s.SECONDS))]


def make(name):
    frames, (still, story) = frames_of(name), SCENES[name]
    save(f"../assets/vega/{name}.svg", frames, "HeyVega", "ASCII animation. First " + VEGA + story, round(still * FPS))
    return frames


def look(job):
    folder, name = job
    frames = frames_of(name)
    sheet(f"{folder}/{name}.png", frames, [round(len(frames) * (i + .5) / 12) for i in range(12)], 3)


if __name__ == "__main__":
    names = list(SCENES)
    with ProcessPoolExecutor(6) as pool:     # one scene to a process
        if "--look" in sys.argv:
            folder, *only = sys.argv[sys.argv.index("--look") + 1:]
            list(pool.map(look, [(folder, n) for n in only or names]))
        else:
            os.makedirs("../assets/vega", exist_ok=True)
            made = dict(zip(names, pool.map(make, names)))
            still = sum(len(made[n]) for n in names[:names.index(STILL)]) + round(SCENES[STILL][0] * FPS)
            desc = "ASCII animation of six things to ask Vega for. Each time " + VEGA + " ".join(story for _, story in SCENES.values())
            save("../assets/heyvega.svg", [f for n in names for f in made[n]], "HeyVega", desc, still)
