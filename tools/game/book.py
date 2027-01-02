"""The pop-up book itself: its measurements, its timing, the paper things in its sky, and what a season may change."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.canvas import *  # noqa: E402,F403

W, H, CX = 480, 398, 240
L, R, TOP = 68, 412, 56                    # the page that stands up
HINGE, EDGE, OUT = 234, 368, 34            # the fold, the front edge of the flat page, and how much wider it is there
ROW0, ROWS = 242, 10                       # the back row, and one weekday toward the viewer
NAME = "NGUYEN1976"                        # one letter for each of the ten flags

# seconds: the cover opens, then a loop of a day and a night, each ending with a turn of the page
LEAD, HOPS, HOP = 1.7, 2.6, .75
DUSK = 13.2
NIGHTFALL, LIGHTS, LIT = DUSK + 2, DUSK + 4.4, 1.05
DAWN = 35.4
LOOP = DAWN + 2.2


def base(row):
    """Where the houses of this weekday stand."""
    return ROW0 + row * ROWS


class Season:
    """What a time of the year changes in the book. On ordinary days, which are this class itself, that is nothing."""
    words = ""                             # for the alt text
    day, dark, hero = {}, {}, {}           # colours that replace the ordinary ones
    wait = 0                               # seconds that pass in the morning before the first tab is pulled
    evening = 0                            # seconds that pass after the last one, before it gets dark
    longer = 0                             # seconds that its night outlasts an ordinary one
    linger = 0                             # seconds of these that pass before the first tab is pulled in the night
    visitor = True                         # whether something comes down at night to look at the busiest day: True for the usual one, or the picture of another
    kitten = {}                            # other colours for the kitten, or None if it is somewhere else
    flags, emblems = (), {}                # colours of the flags with the name, and the pictures that can stand on them
    flown = "dn"                           # on which pages the busiest day flies a flag: by day, by night
    clear = H                              # the sign on the busiest day is kept above this line
    lower = 0                              # how much lower than usual the months are printed, which leaves room in front of the city
    off = False                            # whether the tabs turn the lights off, which are all on when it gets dark
    drawn = False                          # whether the city is a drawing, with a line around every sheet
    lamps = "#ffd98a"                      # the colour of the windows that the tabs light, or None if the season lights them itself
    wet = "dn"                             # when it may rain in the book as it does in Hanoi: by day, by night, or not if something else falls already
    bolts = "dn"                           # the same for lightning
    tint = {}                              # {page: (colour of the clouds there, of their edges, and of mist)}, if the page is not a sky

    def tree(self, x, y, week, luck):
        """A day off, which is a tree standing on (x, y), as {pixel: kind}; it blossoms if the season has a colour for that."""
        blossom = "bloom" in self.day
        crown = disc(x + .5, y - 5, 2.6, 3) if luck < .6 or blossom else disc(x + .5, y - 6, 1.7, 4.2)
        return {(x, y - 1): "k", (x, y - 2): "k", **{c: "h" if blossom and (c[0] * 2 + c[1] * 3 + week) % 7 == 0 else "v" for c in crown}}

    def wall(self, x, y):
        """The kind of paper at this pixel of the house of the busiest day."""
        return "a"

    def dress(self, b):
        """Everything the season adds, by the place where it goes; `b` holds what it may want to know about this book."""
        return {}


# ─────────────────────────────── the garland ──────────────────────────
def string(x):
    """How high the string with the flags hangs."""
    return 9 + 15 * (1 - ((x - CX) / CX) ** 2)


def hung(i):
    """Where the i-th of its ten flags is fastened: the middle of its upper edge."""
    x = round(CX + (i - 4.5) * 25)
    return x, round(string(x))


def flag(c, x, y, color, ink, emblems):
    """One flag with a letter, or with a picture that the season has for it."""
    cells = {(x + a, y + b) for a in range(-10, 11) for b in range(22) if b < 22 - max(0, 4 - abs(a))}
    pix = {k: color for k in cells}
    paint(pix, {(a, b) for a, b in cells if (a, b + 1) not in cells}, mix(color, "#3a1f2c", .25))
    paint(pix, {(a, b) for a, b in cells if b < y + 2}, mix(color, "#ffffff", .25))
    return draw(pix) + (fine(c, x + .5, y + 4, ink, 2, "middle") if c not in emblems else at(x - 6.5, y + 4, emblems[c]))


# ─────────────────────────────── in the sky ───────────────────────────
def sun():
    rays = set()
    for k in range(8):
        c, n = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
        rays |= poly(*((c * r - n * q, n * r + c * q) for r, q in ((11, -4), (18.5, 0), (11, 4))))
    return draw(paint(paint({c: "#ef8455" for c in rays}, disc(0, 0, 11.5), "#f7b13c"), disc(-.5, -.5, 9), "#ffca62"))


def moon():
    full = disc(0, 0, 12)
    pix = {c: "#ffe9c4" for c in full}
    for m in ((-4, -3, 2.4), (3.5, 3, 3), (-3, 5, 1.5), (5, -5, 1.4)):
        paint(pix, disc(*m) & full, "#eccb9c")
    return draw(pix)


def arc(name, pal, body):
    """Sun and moon travel on a paper arm that turns on the fold."""
    return f'<g class="t {name}arc" style="transform-origin:{CX}px 262px"><path fill="{pal["ink"]}" opacity=".22" d="M{CX - .4} 138h.8V{HINGE}h-.8z"/>{at(CX, 130, body)}</g>'


def cloud(x, y, *puffs):
    """A paper cloud on a thread."""
    cells = set().union(*(disc(*p) for p in puffs))
    pix = paint({c: "#fffaf0" for c in cells}, {(a, b) for a, b in cells if (a, b + 1) not in cells}, "#dfe6dc")
    return at(x, y, f'<g class="sway"><path fill="#fff" opacity=".6" d="M0 {TOP - y}h.6V-4h-.6z"/><path fill="#3f6f7a" opacity=".16" d="{area({(a + 2, b + 2) for a, b in cells})}"/>{draw(pix)}</g>')


def clouds():
    return cloud(97, 112, (0, 0, 9, 5), (-9, 2, 7, 4), (10, 2, 9, 4)), cloud(379, 126, (2, 0, 8, 5), (-7, 2, 8, 3.5), (12, 2, 6, 3))


def star(x, y, k):
    pix = {(0, a): "#ffe7ae" for a in range(-k, k + 1)} | {(a, 0): "#ffe7ae" for a in range(-k, k + 1)} | {(0, 0): "#ffffff"}
    return at(x, y, f'<g class="sway"><path fill="#c9b8ff" opacity=".35" d="M.2 {TOP - y}h.6V{-k}h-.6z"/>{draw(pix)}</g>')


def stars():
    """Stars on threads that stay clear of the quote, which takes up 98 to 382 in the widest font."""
    return star(77, 100, 3) + star(90, 124, 2), star(390, 118, 2) + star(403, 96, 3)


def crests():
    """The height of two ranges of steep limestone hills, for every x of the page."""
    out = []
    for seed, low, high in (("ridge0", 226, 176), ("ridge1", 232, 192)):
        rnd, tops, x = _rng(seed), [low] * (R - L), -10
        while x < R - L + 10:
            h, w = (low - high) * (.35 + .65 * next(rnd)), 12 + 16 * next(rnd)
            for a in range(max(0, round(x - w)), min(R - L, round(x + w) + 1)):
                tops[a] = min(tops[a], round(low - h * max(0, 1 - ((a - x) / w) ** 2) ** .625))
            x += w * (.9 + .9 * next(rnd))
        out.append(tops)
    return out


def ridges():
    """Both ranges, each cut from one sheet."""
    return [f"M{L} {HINGE}V{tops[0]}" + "".join(f"H{L + x}V{tops[x]}" for x in range(1, R - L) if tops[x] != tops[x - 1]) + f"H{R}V{HINGE}z" for tops in crests()]


def hills(name, pal):
    return "".join(f'<path fill="{mix(color, "#ffffff", .35 if name == "d" else .18)}" d="{d}" transform="translate(0 -1)"/><path fill="{color}" d="{d}"/>' for color, d in zip(pal["hills"], ridges()))


# ─────────────────────────────── for the seasons ──────────────────────
def carry(hue):
    """The colour of a technology, lifted until it shines at night."""
    glow = sum(int(hue[i:i + 2], 16) * f for i, f in ((1, .3), (3, .59), (5, .11)))
    return mix(hue, "#ffffff", max(.1, min(.5, (165 - glow) / 190)))


def mounds(*domes):
    """The crest of a range of round hills, each (middle, top, half as wide as this), for every x of the page."""
    return [min(round(top + ((x + .5 - cx) / wide) ** 2 * 26) for cx, top, wide in domes) for x in range(L, R)]


def under(tops, low=HINGE):
    """Everything below a crest, as one path."""
    return f"M{L} {low}V{tops[0]}" + "".join(f"H{L + x}V{tops[x]}" for x in range(1, R - L) if tops[x] != tops[x - 1]) + f"H{R}V{low}z"


def line(a, b):
    """A crooked row of pixels from a to b."""
    n = max(1, round(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
    return {(math.floor(a[0] + (b[0] - a[0]) * i / n), math.floor(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)}


def corners(r, inner=.4):
    """The ten corners of a five-pointed star around the middle of the pixel (0, 0), from the top on, clockwise."""
    return [(.5 + (inner if k % 2 else 1) * r * math.sin(math.pi * k / 5), .5 - (inner if k % 2 else 1) * r * math.cos(math.pi * k / 5)) for k in range(10)]


def point(k, pts, bright, dark):
    """One point of a star, folded along the middle."""
    return {**{c: bright for c in poly((.5, .5), pts[2 * k - 1], pts[2 * k])}, **{c: dark for c in poly((.5, .5), pts[2 * k], pts[2 * k + 1])}}


def kind(loop, name, zero, steps, gone):
    """Keyframes that all pieces of a kind share, each with its own delay: from `zero` through the steps, and back unseen after `gone` seconds."""
    pct = lambda t: f"{t / loop * 100:.3f}%"
    *early, one = steps
    return (f".{name}{{animation-name:{name}}}@keyframes {name}{{0%{{{zero};animation-timing-function:ease-out}}" + "".join(f"{pct(t)}{{{state};animation-timing-function:ease-in-out}}" for t, state in early)
            + f"{pct(one[0])}{{{one[1]}}}{pct(gone)}{{{one[1]};animation-timing-function:step-end}}{pct(gone + .1)},100%{{{zero}}}}}")


def light(name, hue, a):
    """The light around something that shines in this colour."""
    return f'<radialGradient id="{name}"><stop offset="0" stop-color="{mix(hue, "#ffffff", .35)}" stop-opacity="{a}"/><stop offset=".35" stop-color="{hue}" stop-opacity="{a * .42:.2f}"/><stop offset="1" stop-color="{hue}" stop-opacity="0"/></radialGradient>'


def flip(one, other, secs):
    """Two pictures that take turns."""
    return f'<g class="f1" style="animation-duration:{secs}s">{one}</g><g class="f2" style="animation-duration:{secs}s;animation-delay:-{secs / 2:g}s">{other}</g>'


def printed(b, more=0):
    """The edges (left, top, right, low) of what is printed about the busiest day, and `more` around it."""
    (x1, y1, x2, _), k = b.keep_off, b.shape.size
    return x1 - more, y1 - more, x2 + more, y1 + 4 + math.ceil(10 * k) + math.ceil(7 * k) + 2 + more


def plate(b, day, dark, more=0):
    """Something behind the numbers of the busiest day, so that they can be read whatever goes by there: `day` and `dark` draw it for (left, top, right, low), which is `more` pixels wider than it has to be."""
    if not b.keep_off:
        return ""
    out = ""
    for a, z, art in ((1.7, b.when.dusk, day), (b.when.nightfall + 1.9, b.dawn, dark)):
        out += b.tl.add([(0, "opacity:0", "linear"), (a, "opacity:0", "linear"), (a + .25, "opacity:1", "linear"), (z - .25, "opacity:1", "linear"), (z, "opacity:0", "linear")], art(*printed(b, more)), f' opacity="{int(a < 3)}"')
    return out
