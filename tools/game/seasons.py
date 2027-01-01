"""What the calendar does to the pop-up book. So far it knows one season: Tết, the Vietnamese lunar new year.

The days off, which are trees, come out in peach blossom, and a branch grows out of the page. The night is New Year's Eve:
the last night of a lunar month has no moon, so its place goes to fireworks, one for every tab that is pulled.
"""
import datetime
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.canvas import *  # noqa: E402,F403

HANOI = datetime.timedelta(hours=7)


# ─────────────────────────────── the calendar ─────────────────────────
def new_moon(k):
    """The k-th new moon since 6 January 2000, in UTC, to within a few minutes (Meeus, Astronomical Algorithms, ch. 49)."""
    t = k / 1236.85
    sun, moon, lat, node = (math.radians(a + b * k) for a, b in ((2.5534, 29.1053567), (201.5643, 385.81693528), (160.7108, 390.67050284), (124.7746, -1.56375588)))
    e = 1 - .002516 * t
    days = (2451550.09766 + 29.530588861 * k + .00015437 * t * t - 2451545 - .0008        # from dynamical time to UTC
            - .4072 * math.sin(moon) + .17241 * e * math.sin(sun) + .01608 * math.sin(2 * moon) + .01039 * math.sin(2 * lat) + .00739 * e * math.sin(moon - sun)
            - .00514 * e * math.sin(moon + sun) + .00208 * e * e * math.sin(2 * sun) - .00111 * math.sin(moon - 2 * lat) - .00057 * math.sin(moon + 2 * lat)
            + .00056 * e * math.sin(2 * moon + sun) - .00042 * math.sin(3 * moon) + .00042 * e * math.sin(sun + 2 * lat) + .00038 * e * math.sin(sun - 2 * lat)
            - .00024 * e * math.sin(2 * moon - sun) - .00017 * math.sin(node))
    return datetime.datetime(2000, 1, 1, 12) + datetime.timedelta(days=days)


def tet(year):
    """The first day of the lunar year: the first new moon from 21 January on, by the clock in Hanoi."""
    k = math.floor((year - 2000) * 12.3685) - 1
    while (new_moon(k) + HANOI).date() < datetime.date(year, 1, 21):
        k += 1
    return (new_moon(k) + HANOI).date()


def season(today):
    """It is Tết from the day the Kitchen Gods leave, a week before, to the tenth of the first month."""
    return "tet" if -7 <= (today - tet(today.year)).days <= 9 else ""


# ─────────────────────────────── Tết ──────────────────────────────────
# ochre walls like the old streets of Hanoi, a red tower, and a sky that blushes at the horizon
TET_DAY = {"sky": ("#8ccad0", "#dce9df", "#fde0d0"), "rows": ("#fdf2d3", "#fce9bb", "#f9dd9f", "#f4cd85", "#edbb70", "#e3a65f", "#d59052"), "best": "#dc4833", "hot": "#cc3f2f", "pane": ("#7a3b2a", .2),
           "trees": ("#f8cdd3", "#f6b9c4", "#f2a4b4", "#ee8fa4", "#e87a94", "#e06685", "#d65578"), "bloom": "#fff0ee"}
TET_DARK = {"trees": ("#a472ab", "#9a66a3", "#8d5a9a", "#7e4f90", "#6e4485", "#5f3b7a", "#51336f"), "bloom": "#d99cc8"}
TET_HERO = {"C": "#f4c04f", "P": "#e2503f", "Q": "#b5322c"}
FLAGS = (("#d2473b", "#fff1d8"), ("#efb84e", "#9c2b27"))         # red and gold, each with the colour of its letter

BOUGH = {"W": "#6f4439", "U": "#936450", "V": "#4b2c2d", "P": "#f27a9b", "D": "#d6466d", "L": "#ffc0cf", "Y": "#ffe08a", "G": "#7fb069"}
BOUGH_DARK = {"W": "#3d274c", "U": "#5d4473", "V": "#251736", "P": "#dd6c9f", "D": "#a23f7d", "L": "#f6abc9", "Y": "#ffdc92", "G": "#5f7f86"}
WIDE = ["...DDD...", "..DPPPD..", ".DDPPPDD.", "DPPPLPPPD", "DPPLYLPPD", "DPPPLPPPD", ".DPPDPPD.", ".DPPDPPD.", "..DD.DD.."]
BLOSSOM = ["..DDD..", ".DPPPD.", "DPPLPPD", "PPLYLPP", "DPPLPPD", ".PPDPP.", ".DD.DD."]
SMALL = [".DPD.", "DPLPD", "PLYLP", "DPPPD", ".D.D."]
BUD = [".P", "PP", "DP"]
LEAF = [".GG", "GG."]
LANTERN = [".....GGG.....", "...DRRORRD...", "..DRROOORRD..", ".DRRROOORRRD.", "DRRROOOOORRRD", "DRRROOOOORRRD", "DRRROOOOORRRD", ".DRRROOORRRD.", "..DRROOORRD..", "...DRRORRD...", ".....GGG.....", "......G......", ".....RRR.....", ".....R.R.....", ".....R.R.....", ".....R.R....."]
LANTERN_COLORS = {"G": "#ffd27a", "R": "#ef5138", "O": "#ffa763", "D": "#c43428"}

# the branch: when each twig grows, where it bends, and its width at both ends
TWIGS = [(0, [(414, 103), (402, 99), (391, 105), (377, 101)], 3, 2.6), (.22, [(377, 101), (363, 107), (349, 104)], 2.5, 2), (.44, [(349, 104), (335, 111), (321, 109), (312, 113), (306, 111)], 2, 1),
         (.2, [(402, 99), (395, 93), (386, 92), (380, 89)], 1.6, 1), (.28, [(391, 105), (384, 115), (373, 121), (366, 132), (357, 139), (351, 145)], 2, 1), (.4, [(377, 101), (368, 95), (357, 93), (349, 90)], 1.6, 1),
         (.5, [(363, 107), (356, 116), (344, 121), (337, 129), (330, 133)], 1.8, 1), (.62, [(349, 104), (341, 98), (330, 96), (323, 92)], 1.4, 1), (.7, [(335, 111), (327, 118), (318, 121), (312, 126)], 1.2, 1),
         (.5, [(384, 115), (388, 123), (386, 131)], 1.2, 1)]
FLOWERS = [(391, 105, "w"), (373, 121, "W"), (344, 121, "w"), (357, 139, "b"), (362, 107, "B"), (334, 111, "B"), (312, 113, "b"), (356, 93, "b"), (330, 96, "B"), (387, 128, "b"),
           (385, 92, "s"), (384, 114, "s"), (366, 131, "s"), (337, 130, "s"), (322, 108, "s"), (318, 121, "s"), (341, 99, "s"), (402, 98, "s"), (376, 100, "s"), (349, 104, "s"), (351, 117, "s"),
           (350, 146, "u"), (329, 134, "u"), (305, 110, "u"), (322, 91, "u"), (348, 89, "u"), (379, 88, "u"), (311, 127, "u"), (385, 133, "u"),
           (397, 96, "l"), (357, 102, "l"), (327, 114, "l"), (379, 109, "l"), (345, 128, "l"), (363, 126, "l"), (338, 94, "l")]


def limb(pts, w0, w1):
    """A crooked line that gets thinner."""
    cells, n = set(), len(pts) - 1
    for i, ((x1, y1), (x2, y2)) in enumerate(zip(pts, pts[1:])):
        steps = max(1, round(max(abs(x2 - x1), abs(y2 - y1))))
        for s in range(steps + 1):
            t = s / steps
            k = max(1, round(w0 + (w1 - w0) * (i + t) / n))
            x, y = math.floor(x1 + (x2 - x1) * t), math.floor(y1 + (y2 - y1) * t - (k - 1) / 2)
            cells |= {(x + a, y + b) for a in range(1 if k < 3 else 2) for b in range(k)}
    return cells


def bough(keep_off=None):
    """The peach branch in pieces: [(when it grows, the point it grows from, its pixels by kind)], without the twigs that would touch the box `keep_off`."""
    x1, y1, x2, y2 = keep_off or (0, 0, 0, 0)
    clear = lambda cells: not any(x1 <= x < x2 and y1 <= y < y2 for x, y in cells)
    parts, wood = [], set()
    for when, pts, w0, w1 in TWIGS:
        cells = {c for c in limb(pts, w0, w1) if c[0] < 412}          # it comes out from behind the frame
        x, y = pts[0]
        if not clear(cells) or parts and not wood & disc(x + .5, y + .5, 4):
            continue
        wood |= cells
        pix = {c: "W" for c in cells}
        paint(pix, {(x, y) for x, y in cells if (x, y + 1) not in cells and (x, y - 1) in cells}, "V")
        paint(pix, {(x, y) for x, y in cells if (x, y - 1) not in cells and (x, y + 1) in cells}, "U")
        parts.append((when, pts[0], pix))
    shapes = {"w": WIDE, "W": WIDE[::-1], "b": BLOSSOM, "B": BLOSSOM[::-1], "s": SMALL, "u": BUD, "l": LEAF}
    for k, (x, y, kind) in enumerate(sorted(FLOWERS, key=lambda f: ("lu".find(f[2]), -f[0]))):
        rows = shapes[kind]
        pix = {(x + a - len(rows[0]) // 2, y + b - len(rows) // 2): c for b, row in enumerate(rows) for a, c in enumerate(row) if c != "."}
        if clear(pix) and wood & disc(x + .5, y + .5, 6):
            parts.append((.75 + (414 - x) / 104 * .9 + .12 * (k % 3), (x + .5, y + .5), pix))
    return parts


def branch(tl, name, start, end, lead, keep_off=None):
    """The branch on one of the two spreads: it grows, blossoms, and is folded away to the edge of the page."""
    parts, body = bough(keep_off), ""
    for k, (when, (x, y), pix) in enumerate(parts):
        shape = f'<g id="q{k}">{draw(pix, "class")}</g>' if name == "d" else f'<use href="#q{k}"/>'
        body += f'<g class="t {"g" if "W" in pix.values() else "o"}{name}" style="transform-origin:{x}px {y}px;animation-delay:{lead + start + when:.2f}s">{shape}</g>'
    shadow = area({(x + 2, y + 3) for _, _, pix in parts for x, y in pix if x < 410})
    shadow = tl.add([(0, "opacity:0", "linear"), (start + .9, "opacity:0", "linear"), (start + 2.1, "opacity:1", "linear")], f'<path class="qs" d="{shadow}"/>')
    frames = [(0, "transform:scaleX(1)", "linear")] if name == "d" else [(0, "transform:scaleX(0)", "step-end"), (start, "transform:scaleX(1)", "linear")]
    return tl.add(frames + [(end, "transform:scaleX(1)", "ease-in"), (end + .35, "transform:scaleX(0)", "linear")], f'<g class="q{name}">{shadow}{body}</g>', ' style="transform-origin:412px 0"').replace('class="t ', 'class="late t ' if name == "n" else 'class="t ', 1)


def petals():
    """A few petals on a light wind, from the branch down to the city."""
    out = ""
    for k, (x, y) in enumerate(((388, 112), (352, 124), (330, 104), (372, 130), (316, 116), (345, 108))):
        secs = 9 + k * 1.3
        out += (f'<g class="petal" style="--x:{-70 - 31 * (k * 2 % 5)}px;--y:{112 + 9 * (k % 3)}px;animation-duration:{secs:.1f}s;animation-delay:-{secs * k / 6:.1f}s">'
                f'<path class="tumble" style="animation-duration:{1.7 + k * .23:.2f}s" d="M{x} {y}h2v1h1v1h-3z"/></g>')
    return out


def lantern(x, y, small=0):
    """A paper lantern on a thread, with its light around it."""
    rows = [r[1:-1] for r in LANTERN[:1] + LANTERN[2:4] + LANTERN[5:9] + LANTERN[10:15]] if small else LANTERN
    w, top = len(rows[0]), 56 - y
    glow = f'<circle cx="{w / 2}" cy="6" r="{19 if small else 24}" fill="url(#lan)"/>'
    return at(x - w // 2, y, f'<g class="sway"><path fill="#c9b8ff" opacity=".35" d="M{w // 2}.2 {top}h.6V0h-.6z"/>{glow}{draw(stamp(rows, LANTERN_COLORS))}</g>')


# ─────────────────────────────── the fireworks ────────────────────────
def spray(r, n, start=.5, inner=0):
    """One burst around (0, 0) as (sparks, bright trails, dim trails): long and short rays in turn, and maybe a second ring inside."""
    sparks, bright, dim = set(), set(), set()
    for j in range(n):
        a = math.tau * (j + .5) / n
        x, y, reach = math.cos(a), math.sin(a), r * (1 if j % 2 else .84)
        hx, hy = round(x * reach), round(y * reach)
        sparks |= {(hx + i, hy + k) for i in (-1, 0) for k in (-1, 0)}
        for q in range(round(reach * start), round(reach - 1)):
            (bright if q > reach * .74 else dim).add((round(x * q - .5), round(y * q - .5)))
    for j in range(inner):
        a = math.tau * j / inner
        hx, hy = round(math.cos(a) * r * .42), round(math.sin(a) * r * .42)
        sparks |= {(hx, hy), (hx - 1, hy)}
    return sparks, bright - sparks, dim - bright - sparks


def willow(r, n=22):
    """The last one: gold that hangs in the air and comes down like the branches of a willow."""
    sparks, bright, dim = set(), set(), set()
    for j in range(n):
        a, push = math.radians(-178 + 176 * j / (n - 1)), (1, .66, .86, .5)[j % 4]
        for q in range(8, 101):
            u = q / 100
            out = 1 - (1 - u) ** 2.4
            x, y = round(r * push * math.cos(a) * out), round(r * .82 * push * math.sin(a) * out + r * .95 * u ** 2.6)
            (sparks if q > 97 else bright if q > 62 else dim).add((x, y))
    return sparks, bright - sparks, dim - bright - sparks


LONGER = 2.6                              # seconds that New Year's Eve outlasts an ordinary night


def evening(pulls, street, hues, midnight):
    """The programme: one firework for every tab, as it is pulled and from the roofs it lights, then midnight."""
    places = ((126, 122), (198, 132), (142, 130), (216, 120), (162, 120), (238, 132), (184, 134), (262, 120), (204, 120), (286, 132), (226, 130), (298, 120), (250, 122))
    def carry(hue):
        glow = sum(int(hue[i:i + 2], 16) * f for i, f in ((1, .3), (3, .59), (5, .11)))
        return mix(hue, "#ffffff", max(.1, min(.5, (165 - glow) / 190)))
    out = [(t + .1, street[k], *places[k], f"s{k % 3}", carry(hues[k])) for k, t in enumerate(pulls)]
    for t, x0, x, y, shape, hue in ((.1, 150, 140, 128, "s3", "#ffc94f"), (.65, 268, 276, 126, "s3", "#ff6f93"), (1.2, 204, 208, 122, "s1", "#fff0c4"), (1.75, 118, 122, 136, "s0", "#ff8450"), (2.2, 296, 290, 134, "s2", "#7fdcff"),
                                    (2.9, 210, 206, 116, "s4", "#ffc85a")):
        out.append((midnight + t, x0, x, y, shape, hue))
    return [(t, round(x0), round(x), y, shape, hue) for t, x0, x, y, shape, hue in out]


BURSTS = {"s0": spray(25, 18), "s1": spray(28, 22, .22), "s2": spray(24, 16, .66, 9), "s3": spray(37, 28, .3, 12), "s4": willow(42)}


def sky_flowers(shots, lead):
    """Fireworks: [(second, x it rises from, x, y, shape, colour)]; they stand behind the houses."""
    out = ""
    for t, x0, x, y, shape, hue in shots:
        out += (f'<g class="t rise" style="--x:{x - x0}px;--y:{y - 226}px;animation-delay:{lead + t:.2f}s"><path fill="{hue}" d="M{x0} 226h1v6h-1z"/><path fill="#fff8e0" d="M{x0} 225h1v2h-1z"/></g>'
                + at(x, y, f'<g class="t flash" style="animation-delay:{lead + t + .5:.2f}s"><circle r="{74 if shape in ("s3", "s4") else 54}" fill="url(#g{hue[1:]})"/></g>'
                           f'<g class="t {"weep" if shape == "s4" else "boom"}" style="animation-delay:{lead + t + .5:.2f}s"><use href="#{shape}" fill="{hue}"/></g>'))
    return out


def defs(shots):
    """The shapes that the fireworks share, and the light of each colour."""
    out = "".join(f'<g id="{k}"><path opacity=".5" d="{area(dim)}"/><path opacity=".9" d="{area(bright)}"/><path fill="#fffbe9" d="{area(sparks)}"/><path opacity=".45" d="{area(sparks)}"/></g>' for k, (sparks, bright, dim) in BURSTS.items())
    light = lambda name, hue, a: f'<radialGradient id="{name}"><stop offset="0" stop-color="{mix(hue, "#ffffff", .35)}" stop-opacity="{a}"/><stop offset=".35" stop-color="{hue}" stop-opacity="{a * .42:.2f}"/><stop offset="1" stop-color="{hue}" stop-opacity="0"/></radialGradient>'
    return out + "".join(light(f"g{hue[1:]}", hue, .62) for hue in sorted({shot[5] for shot in shots})) + light("lan", "#ff7a3c", .6)


def css(loop, day_gone, night_gone):
    """Keyframes that all pieces of a kind share, each with its own delay. `*_gone`: seconds after which a folded branch is reset, unseen."""
    pct = lambda t: f"{t / loop * 100:.3f}%"
    out = ".drift{animation:drift 1.5s linear 4s both}@keyframes drift{from{opacity:0}}.tumble{transform-box:fill-box;transform-origin:center;animation:tumble ease-in-out infinite}@keyframes tumble{50%{transform:scaleX(-.4) rotate(50deg)}}.petal{fill:#f4809f;animation:petal linear infinite}@keyframes petal{0%{opacity:0;transform:translate(0,0)}8%{opacity:1}25%{transform:translate(calc(var(--x)*.3),calc(var(--y)*.2))}45%{transform:translate(calc(var(--x)*.38),calc(var(--y)*.45))}70%{transform:translate(calc(var(--x)*.8),calc(var(--y)*.68))}88%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y))}}"
    for name, gone in (("d", day_gone), ("n", night_gone)):
        out += (f".g{name}{{animation-name:g{name}}}@keyframes g{name}{{0%{{transform:scale(0);animation-timing-function:ease-out}}{pct(.4)}{{transform:scale(1)}}{pct(gone)}{{transform:scale(1);animation-timing-function:step-end}}{pct(gone + .1)},100%{{transform:scale(0)}}}}"
                f".o{name}{{animation-name:o{name}}}@keyframes o{name}{{0%{{transform:scale(0);animation-timing-function:ease-out}}{pct(.28)}{{transform:scale(1.28);animation-timing-function:ease-in-out}}{pct(.5)}{{transform:scale(1)}}{pct(gone)}{{transform:scale(1);animation-timing-function:step-end}}{pct(gone + .1)},100%{{transform:scale(0)}}}}")
    for group, pal, cast in (("qd", BOUGH, ("#3f6f7a", .16)), ("qn", BOUGH_DARK, ("#05081f", .3))):
        out += f".{group}{{" + ";".join(f"--{k}:{v}" for k, v in pal.items()) + f";--s:{cast[0]};--so:{cast[1]}}}"
    out += "".join(f".{k}{{fill:var(--{k})}}" for k in BOUGH) + ".qs{fill:var(--s);opacity:var(--so)}"
    out += (f".rise{{opacity:0;animation-name:rise}}@keyframes rise{{0%{{opacity:0;transform:translate(0,0)}}{pct(.01)}{{opacity:1;transform:translate(0,0);animation-timing-function:cubic-bezier(.2,.7,.5,1)}}{pct(.5)}{{opacity:.7;transform:translate(var(--x),var(--y))}}{pct(.52)},100%{{opacity:0;transform:translate(var(--x),var(--y))}}}}"
            f".boom{{opacity:0;animation-name:boom}}@keyframes boom{{0%{{opacity:0;transform:scale(.06)}}{pct(.01)}{{opacity:1;transform:scale(.06);animation-timing-function:cubic-bezier(.1,.8,.3,1)}}{pct(.7)}{{opacity:1;transform:scale(1);animation-timing-function:ease-in}}{pct(2.1)},100%{{opacity:0;transform:translateY(7px) scale(1.06)}}}}"
            f".weep{{opacity:0;animation-name:weep}}@keyframes weep{{0%{{opacity:0;transform:scale(.06)}}{pct(.01)}{{opacity:1;transform:scale(.06);animation-timing-function:cubic-bezier(.1,.8,.3,1)}}{pct(1)}{{opacity:1;transform:scale(1);animation-timing-function:ease-in}}{pct(3.3)},100%{{opacity:0;transform:translateY(12px) scale(1.04)}}}}"
            f".flash{{opacity:0;animation-name:flash}}@keyframes flash{{0%{{opacity:0}}{pct(.08)}{{opacity:1;animation-timing-function:ease-out}}{pct(1.5)},100%{{opacity:0}}}}")
    return out
