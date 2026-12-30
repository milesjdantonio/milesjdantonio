"""Turns pictures into coloured ASCII and packs an animation into one small SVG that needs no script.

A scene is a list of frames. A frame is a grid of cells, each a character and a colour. Every cell is looked at over
time, and cells that appear and go together are written once, in a group that CSS shows for just that stretch.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

COLS, ROWS = 126, 27
CW, CH = 6.6, 12.4                  # one character, in SVG units
PX, PY = 8, 15                      # the same cell in the pictures the scenes paint
PAD = 14
BACK = "#05070d"
INK = "".join(chr(c) for c in range(33, 127) if chr(c) not in "&<>\"'`")

_font = ImageFont.truetype("consola.ttf", 14)


def _glyphs():
    out = []
    for ch in " " + INK:
        im = Image.new("L", (PX, PY))
        ImageDraw.Draw(im).text((0, 0), ch, font=_font, fill=255)
        out.append(np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), float).ravel() / 255)
    return np.array(out)


GLYPHS = _glyphs()
CHARS = " " + INK
_norm = (GLYPHS ** 2).sum(1)


class Frame:
    def __init__(self):
        self.ch = np.full((ROWS, COLS), " ", dtype="<U1")
        self.co = np.zeros((ROWS, COLS, 3), int)

    def text(self, r, c, s, color, keep_spaces=False):
        for i, ch in enumerate(s):
            if 0 <= r < ROWS and 0 <= c + i < COLS and (ch != " " or keep_spaces):
                self.ch[r, c + i] = ch
                self.co[r, c + i] = color

    def picture(self, im, r0=0, c0=0, gain=1.0, mask=None):
        """Draws an RGB picture (PX x PY dots a cell), choosing for each cell the character shaped most like it."""
        a = np.asarray(im.convert("RGB"), float) / 255
        rows, cols = a.shape[0] // PY, a.shape[1] // PX
        cells = a[:rows * PY, :cols * PX].reshape(rows, PY, cols, PX, 3).transpose(0, 2, 1, 3, 4).reshape(rows * cols, PY * PX, 3)
        light = cells @ np.array([.35, .45, .20])
        want = np.clip(light * 1.3 - .09, 0, 1) ** 1.35 * .60 * gain
        score = _norm[None] - 2 * want @ GLYPHS.T
        best = score.argmin(1)
        w = light ** 2 + 1e-6
        color = (cells * w[..., None]).sum(1) / w.sum(1)[:, None]
        top = color.max(1, keepdims=True) + 1e-6
        color = color / top * np.clip(0.34 + 0.85 * top ** 0.7, 0, 1)
        for i in range(rows * cols):
            r, c = i // cols + r0, i % cols + c0
            if not (0 <= r < ROWS and 0 <= c < COLS) or (mask is not None and not mask[i // cols, i % cols]):
                continue
            self.ch[r, c] = CHARS[best[i]]
            self.co[r, c] = (color[i] * 255).astype(int)


def write(path, frames, fps, title, desc, still, colors=40, pin=()):
    """still is the frame shown when motion is turned off. Colours in pin are kept exactly as they are."""
    n = len(frames)
    # one palette for the whole animation
    used = np.concatenate([f.co[f.ch != " "] for f in frames])
    pal = Image.fromarray(used.reshape(1, -1, 3).astype("uint8")).quantize(colors - len(pin), method=Image.Quantize.MEDIANCUT)
    table = np.array(list(np.ravel(pin).astype(int)) + pal.getpalette()[:(colors - len(pin)) * 3]).reshape(-1, 3)
    keys = []
    for f in frames:
        idx = ((f.co[:, :, None, :] - table[None, None]) ** 2).sum(-1).argmin(-1)
        keys.append(np.where(f.ch == " ", -1, idx))
    chars, keys = np.array([f.ch for f in frames]).transpose(1, 2, 0).tolist(), np.array(keys).transpose(1, 2, 0).tolist()
    groups = {}
    for r in range(ROWS):
        for c in range(COLS):
            t, cell, key = 0, chars[r][c], keys[r][c]
            while t < n:
                ch, k = cell[t], key[t]
                e = t + 1
                while e < n and cell[e] == ch and key[e] == k:
                    e += 1
                if k >= 0:
                    groups.setdefault((t, e), {}).setdefault(r, []).append((c, k, ch))
                t = e
    W, H = round(COLS * CW + PAD * 2), round(ROWS * CH + PAD * 2)
    css, body = [], []
    for g, ((a, b), rows) in enumerate(sorted(groups.items())):
        cls = "s" if a <= still < b else ""
        if (a, b) == (0, n):
            cls = "s z"
        else:
            on, off = 100 * a / n, 100 * b / n
            stops = (f"0%{{visibility:visible}}" if a == 0 else f"0%{{visibility:hidden}}{on:.4g}%{{visibility:visible}}") + (f"{off:.4g}%{{visibility:hidden}}" if b < n else "")
            css.append(f"@keyframes k{g}{{{stops}}}#g{g}{{animation-name:k{g}}}")
        out = []
        for r, cells in rows.items():
            i = 0
            while i < len(cells):
                j = i + 1
                while j < len(cells) and cells[j][0] == cells[j - 1][0] + 1 and cells[j][1] == cells[i][1]:
                    j += 1
                s = "".join(x[2] for x in cells[i:j]).replace("&", "&amp;").replace("<", "&lt;")
                n_ = j - i
                length = f' textLength="{n_ * CW:.4g}"' if n_ > 2 else ""
                out.append(f'<text x="{PAD + cells[i][0] * CW:.5g}" y="{PAD + r * CH + 9.6:.5g}" class="c{cells[i][1]}"{length}>{s}</text>')
                i = j
        body.append(f'<g id="g{g}" class="{cls}">' .replace(' class=""', "") + "".join(out) + "</g>")
    palette = "".join(f".c{i}{{fill:#{r:02x}{g_:02x}{b:02x}}}" for i, (r, g_, b) in enumerate(table))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d"><title id="t">{title}</title><desc id="d">{desc}</desc>'
           f'<style>text{{font:11px Consolas,Menlo,"DejaVu Sans Mono",monospace;white-space:pre}}g{{visibility:hidden;animation:{n / fps:g}s step-end infinite}}.s{{visibility:visible}}.z{{animation:none}}'
           f'@media (prefers-reduced-motion:reduce){{g{{animation:none!important}}}}{palette}{"".join(css)}</style>'
           f'<rect width="{W}" height="{H}" rx="12" fill="{BACK}"/><rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="11.5" fill="none" stroke="#2a3346"/>{"".join(body)}</svg>')
    open(path, "w", encoding="utf-8", newline="\n").write(svg)
    print(path, len(svg) // 1024, "KB", len(groups), "groups")


def sheet(path, frames, picks, cols=2):
    """A contact sheet of some frames, for looking at a scene without a browser."""
    w, h = COLS * PX, ROWS * PY
    rows = (len(picks) + cols - 1) // cols
    out = Image.new("RGB", (w * cols + 6 * (cols - 1), (h + 6) * rows), "#333")
    for i, p in enumerate(picks):
        im = Image.new("RGB", (w, h), BACK)
        d = ImageDraw.Draw(im)
        f = frames[min(p, len(frames) - 1)]
        for r in range(ROWS):
            for c in range(COLS):
                if f.ch[r, c] != " ":
                    d.text((c * PX, r * PY), f.ch[r, c], font=_font, fill=tuple(int(x) for x in f.co[r, c]))
        out.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    out.save(path)
