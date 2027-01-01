"""A small pixel canvas: pictures are {(x, y): colour} dicts that end up as a few SVG paths."""
import collections
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import HEAD  # noqa: E402

NIGHT = "#10173a"                          # outlines: softer than black against a night sky

SITTING = HEAD + [".OOPPPPP....", ".OOPPQPPP...", ".OOPPQPPSS..", ".OOPPPPBBB..", "..PBBBBBBBB.", "........BBB.", "........WWW."]
KITTEN = ["....O..O", "....OOOO", "....OEOE", "O...OOPO", "OO.OOOW.", ".OOOOOW.", "..OOOOO."]
KITTEN_COLORS = {"O": "#ffb066", "E": "#2a2140", "P": "#ff8f8f", "W": "#ffe6cc"}

def poly(*pts):
    """Every pixel whose centre lies inside the polygon."""
    cells = set()
    for y in range(math.floor(min(p[1] for p in pts)), math.ceil(max(p[1] for p in pts))):
        cy, hits = y + .5, []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= cy) != (y2 <= cy):
                hits.append(x1 + (cy - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for a, b in zip(hits[::2], hits[1::2]):
            cells |= {(x, y) for x in range(math.ceil(a - .5), math.floor(b - .5) + 1)}
    return cells


def blob(*pts, steps=10):
    """A smooth closed shape through the points (Catmull-Rom), as pixels."""
    n, curve = len(pts), []
    for i in range(n):
        p0, p1, p2, p3 = (pts[(i + k) % n] for k in (-1, 0, 1, 2))
        for s in range(steps):
            t = s / steps
            curve.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                               for a, b, c, d in zip(p0, p1, p2, p3)))
    return poly(*curve)


def disc(cx, cy, rx, ry=None):
    ry = ry or rx
    return {(x, y) for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1) for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1)
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}


def stamp(rows, colors, ox=0, oy=0):
    return {(x + ox, y + oy): colors[c] for y, row in enumerate(rows) for x, c in enumerate(row) if c != "."}


def paint(pix, cells, color):
    pix.update({c: color for c in cells})
    return pix


def outline(pix, color=NIGHT):
    edge = {(x + dx, y + dy) for x, y in pix for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(pix)
    return {**{c: color for c in edge}, **pix}


def shade(cells, base, light, dark, up=1, down=2):
    """Flat colour with a lit upper edge and a darker underside."""
    pix = {c: base for c in cells}
    paint(pix, {(x, y) for x, y in cells if (x, y + down) not in cells}, dark)
    return paint(pix, {(x, y) for x, y in cells if (x, y - up) not in cells}, light)


def area(cells):
    """One path for a set of pixels, merged into tall rectangles where rows repeat."""
    rows = {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
    out, live = [], {}
    for y in range(min(rows), max(rows) + 2) if rows else ():
        runs, xs = set(), sorted(rows.get(y, ()))
        for i, x in enumerate(xs):
            if i == 0 or xs[i - 1] != x - 1:
                start = x
            if i == len(xs) - 1 or xs[i + 1] != x + 1:
                runs.add((start, x - start + 1))
        for run in [r for r in live if r not in runs]:
            out.append((live.pop(run), run, y))
        for run in runs:
            live.setdefault(run, y)
    return "".join(f"M{x} {a}h{n}v{b - a}h-{n}z" for a, (x, n), b in sorted(out))


def draw(pix, attr="fill"):
    """One path per colour (or per class), each running a pixel under the colours painted after it.

    That way the edges can be smooth without a gap opening between two colours. They have to be smooth:
    with crispEdges Safari fills every device pixel a shape touches, which makes small pictures thick and blotchy.
    """
    by = {}
    for cell, color in pix.items():
        by.setdefault(color, set()).add(cell)
    turn = {c: i for i, c in enumerate(by)}
    under = {c: {n for x, y in cells for n in ((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) if turn.get(pix.get(n), -1) > turn[c]} for c, cells in by.items()}
    return "".join(f'<path {attr}="{c}" d="{area(cells | under[c])}"/>' for c, cells in by.items())


def big_first(pix):
    """The same picture with its commonest colours painted first and the details on top."""
    share = collections.Counter(pix.values())
    return dict(sorted(pix.items(), key=lambda kv: (-share[kv[1]], kv[1])))
