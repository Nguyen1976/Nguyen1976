"""The pop-up book in autumn.

A row of thirteen trees stands behind the city, with a leaf for every day of the year. By day every tab that is pulled turns
the leaves of its four weeks, and the busier a day was, the redder its leaf. By night the wind takes one tree after the other,
and high up the leaves settle into rows and columns: they are the contribution graph. Then the wind comes back and turns all
of them over, and their other side spells the name that is just leaving the flags.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import FINE, _rng  # noqa: E402
from city.render import _levels  # noqa: E402
from game.bake import png  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# an old town of brown tiles under a pale sky, and a night the colour of wine
DAY = {"sky": ("#a9d0d6", "#dfe9dc", "#fbe7c6"), "hills": ("#cddfd6", "#b2cdc4"), "lawn": "#ecdcae", "page": "#fbf3df", "rows": ("#faf1dc", "#f4e4c9", "#ebd4b4", "#dfc09d", "#d0a987", "#bf9374", "#ad7f66"), "best": "#e0503c", "hot": "#c8432f",
       "ink": "#4a3430", "soft": "#8d7763", "pane": ("#4f2b25", .22), "cast": ("#4c2c26", .18), "mist": ("#fff6e0", .5), "trees": ("#f3cf74", "#efbd5d", "#e9a74c", "#e08e42", "#d3743b", "#c05a36", "#a84633"), "bloom": "#fbe7a4"}
DARK = {"sky": ("#1b1434", "#45284f", "#a3574d"), "hills": ("#573459", "#45294d"), "lawn": "#3c2545", "page": "#2b1c3a", "soft": "#bfa3bd", "rows": ("#a87c84", "#926774", "#7b5365", "#654257", "#503449", "#3e283c", "#2e1e30"), "best": "#e39a44",
        "trees": ("#a7715e", "#9a6257", "#8b5451", "#7a474b", "#683b45", "#56313e", "#452836"), "bloom": "#d59a6a", "mist": ("#ff9a72", .5)}
HERO = {"C": "#e2a33c", "P": "#b5523b", "Q": "#8f3d30"}
FLAGS = (("#cf5b3c", "#fff3dc"), ("#eab04a", "#4a3226"), ("#7f8f57", "#fff6e2"))

NAME = "NGUYEN1976"
PITCH, HIGH = 6, 89                            # from one leaf of the graph to the next, and where its first row begins
MIDDLE, CROWN = 186, 21                        # how high the middle of a crown is, and how far its leaves are from there at most
FLIGHT, FALL = 1.55, 3.2                       # seconds from a tree to the graph by night, and to a roof by day
TURN, NEXT = .32, .03                          # seconds that a week takes to turn over, and after which the next one follows
SWEEP = .9                                     # seconds in which the wind takes a week away

# a leaf, which is also a day: its two halves, and the vein between them that ends in the stalk and makes it this much darker
LEAF, VEIN, SHADE = ["..##v", ".##v#", ".#v##", ".v##.", "v...."], "#5a1f3a", .34
GREEN = ("#a9bd70", "#98b065", "#bac87f")                                            # before its tab is pulled
TURNED = ("#c3c184", "#f2d163", "#eda843", "#df7737", "#c64232")                     # by day, from a day off to a busy one
GLOWS = ("#614a70", "#ffe08a", "#ffb84f", "#ff8640", "#ee4f3c")                      # by night
ASLEEP = "#553c64"                                                                   # the other side, where it is not part of a letter
GILT = ("#ffe9a6", "#ffdc86", "#ffcb68", "#ffb653", "#ff9e48", "#fb8444", "#f06a43") # and where it is, for every row of the letter


# ─────────────────────────────── the year ─────────────────────────────
class Year:
    """Every day as a leaf: (the tab that it belongs to, its week, its weekday, how busy it was from 0 to 4)."""
    def __init__(self, days):
        start, limits = days[0][0], _levels([n for _, n in days])
        self.weeks, self.leaves = (days[-1][0] - start).days // 7 + 1, []
        for d, n in days:
            week = (d - start).days // 7
            self.leaves.append((min(12, week * 13 // self.weeks), week, (d.weekday() + 1) % 7, 1 + sum(n > t for t in limits) if n else 0))

    def column(self, week):
        """Left edge of a week in the graph, which is right above the houses of that week."""
        return round(CX + (week - self.weeks / 2) * PITCH)

    def of(self, k):
        return [one for one in self.leaves if one[0] == k]


def cut(side):
    """The pixels of a leaf, and those of its vein. The stalk is at the lower left, unless the leaf is turned by one to three quarters; side 4 is its other side."""
    body, vein = set(), set()
    for b, row in enumerate(LEAF):
        for a, c in enumerate(row):
            u, v = (4 - a, b) if side == 4 else (a, b)
            for _ in range(side % 4):
                u, v = 4 - v, u
            if c != ".":
                body.add((u, v))
            if c == "v":
                vein.add((u, v))
    return body, vein


def where(x, y):
    return f' x="{x}"' * (x != 0) + f' y="{y}"' * (y != 0)


def leaf(x, y, ink, side=0):
    """A leaf on a tree, or on its way to the ground."""
    return f'<use href="#q{side}" fill="{ink}"{where(x, y)}/>'


def cell(x, y, ink, side=0):
    """A leaf in the graph, or on its way there."""
    return f'<use href="#l{side}{ink[1:]}"{where(x, y)}/>'


def shapes():
    """What `leaf` and `cell` draw. Each colour of the graph brings its own PNG for Firefox: one for every group of leaves would weigh a hundred kilobytes more."""
    out, rgb = "", lambda c: (*(int(c[i:i + 2], 16) for i in (1, 3, 5)), 1)
    for side in range(4):
        body, vein = cut(side)
        out += f'<g id="q{side}"><path d="{area(body)}"/><path fill="{VEIN}" opacity="{SHADE}" d="{area(vein)}"/></g>'
    for side, inks in ((0, GLOWS), (4, (ASLEEP, *GILT))):
        body, vein = cut(side)
        for ink in inks:
            dark = mix(ink, VEIN, SHADE)
            out += f'<g id="l{side}{ink[1:]}"><g class="cut"><path fill="{ink}" d="{area(body)}"/><path fill="{dark}" d="{area(vein)}"/></g>{png({c: rgb(dark if c in vein else ink) for c in body})}</g>'
    return out


# ─────────────────────────────── the trees ────────────────────────────
def grove(b):
    """Where the trees stand: [(x, y of the middle of the crown)], each behind the houses of its four weeks. Unless the sign on the busiest day is below the crowns, all of them move together on both sides of it."""
    rnd, (left, high, right, _) = _rng("grove"), b.keep_off or (0, H, 0, 0)
    out = [round(x) for x in b.street]
    if high < MIDDLE + CROWN + 8:
        spans, far = [(L + 15, left - 19), (right + 22, R - 15)], 26
        fits = lambda: [int((c - a) / far) + 1 if c >= a else 0 for a, c in spans]
        while sum(fits()) < 13:
            far -= .1
        out = [round(a + (c - a) * (i / (n - 1) if n > 1 else .5)) for (a, c), n in zip(spans, fits()) for i in range(n)]
    return [(x, MIDDLE + round(10 * next(rnd) - 5)) for x in out[:13]]


class Tree:
    """One tree: where it stands, the three lobes of its crown, and a place in them for each of its leaves."""
    def __init__(self, k, spot, mine):
        rnd = _rng(f"tree{k}")
        near = lambda v, much: v + much * (2 * next(rnd) - 1)
        (self.x, self.y), self.seed, big = spot, f"wood{k}", near(1, .12)
        lobes = [(near(-6.5, 1.5) * big, near(5, 2), near(8, .8) * big), (near(6.5, 1.5) * big, near(4, 2), near(8, .8) * big), (near(0, 3), near(-7, 1.5) * big, near(8.8, .9) * big)]
        self.canopy = set().union(*(disc(u + .5, v + .5, r, r * .92) for u, v, r in lobes))
        spots = []
        for i in range(len(mine)):                                     # in every lobe they sit as seeds do in a sunflower
            (u, v, r), n = lobes[i % 3], i // 3
            far, a = (r + .4) * math.sqrt((n + .6) / (len(mine) / 3)), n * 2.4 + i % 3
            spots.append((round(u + far * math.cos(a)) - 2, round(v + far * math.sin(a) * .92) - 2, int(4 * next(rnd))))
        mine = [much for _, (*_, much) in sorted((next(rnd), one) for one in mine)]
        self.leaves = [(*spot, much) for spot, much in zip(sorted(spots, key=lambda s: (-s[1], s[0])), mine)]      # the highest ones lie on top

    def wood(self):
        """The trunk, and thin branches that grow upward from it."""
        rnd, x, y = _rng(self.seed), self.x, self.y
        cells = {(x + a, c) for a in (0, 1) for c in range(y + 8, HINGE)} | {(x, c) for c in range(y - 11, y + 8)}
        for i, (v, far) in enumerate(((14, 11), (11, 12), (6, 10), (2, 9), (-3, 7), (-6, 5))):
            side, far = 1 if i % 2 else -1, far + round(2 * next(rnd) - 1)
            cells |= line((x, y + v), (x + side * far, y + v - far * (.8 + .3 * next(rnd))))
            fork = x + side * far * .5, y + v - far * .5
            cells |= line(fork, (fork[0] + side, fork[1] - 6))
        return cells

    def layers(self, parts, inks, shadow):
        """The crown in some layers, the lowest first, as shapes around its middle. Between the leaves it has their mean colour, which the `shadow` darkens."""
        worn = [inks[much] if len(inks) == 5 else inks[i * 7 % len(inks)] for i, (*_, much) in enumerate(self.leaves)]
        mean = "#" + "".join(f"{round(sum(int(ink[c:c + 2], 16) for ink in worn) / len(worn)):02x}" for c in (1, 3, 5))
        layer = [i * parts // len(worn) for i in range(len(worn))]
        cuts = [99, *(self.leaves[layer.index(i)][1] + 2 for i in range(1, parts)), -99]
        for i in range(parts):
            behind = {(u, v) for u, v in self.canopy if cuts[i + 1] <= v < cuts[i]}
            yield f'<path fill="{mix(mean, shadow, .36)}" d="{area(behind)}"/>' * bool(behind) + "".join(leaf(u, v, ink, side) for (u, v, side, _), ink, n in zip(self.leaves, worn, layer) if n == i)


# ─────────────────────────────── by day ───────────────────────────────
def mild_sun():
    return f'<circle r="46" fill="url(#mild)"/>{draw(paint({c: "#ffdf9a" for c in disc(0, 0, 13)}, disc(-.5, -.5, 11), "#ffeebd"))}'


def avenue(b, trees, wood):
    """The trees by day: green until their tab is pulled, and then they turn from the top down."""
    green = turned = ""
    for k, tree in enumerate(trees):
        green += at(tree.x, tree.y, next(tree.layers(1, GREEN, "#3f5f3a")))
        for i, layer in enumerate(tree.layers(3, TURNED, "#8a3a26")):
            turned += at(tree.x, tree.y, f'<g class="t turns" style="animation-delay:{LEAD + b.when.hops + k * HOP + .12 + (2 - i) * .13:.2f}s">{layer}</g>')
    return f'<path fill="#8b6450" d="{wood}"/>{green}{turned}'


def litter(b, trees):
    """The leaves that every tree loses once it has turned. They rock down in front of the city and lie on its roofs until the page is turned."""
    rnd, roofs, out = _rng("litter"), {}, ""
    for (row, _), pix in b.blocks.items():
        for x, y in pix if row > 3 else ():
            roofs[x] = min(y, roofs.get(x, H))
    left, _, right, _ = b.keep_off or (0, 0, 0, 0)
    under = lambda x: [roofs.get(x + a, 300) for a in range(5)]
    for k, tree in enumerate(trees):
        for late in (.5, 1.3):
            (x, y, _, much), goal, side, wait = tree.leaves[int(next(rnd) * len(tree.leaves))], tree.x + round(44 * next(rnd) - 22), int(4 * next(rnd)), late + .5 * next(rnd)
            free = [a for a in range(max(L - 12, goal - 9), min(R + 7, goal + 10)) if not left - 7 < a < right + 4]
            if much and free:                                          # the flattest roof around
                spot = min(free, key=lambda a: (max(under(a)) - min(under(a)), abs(a - goal)))
                low = min(under(spot)) - 4
                out += at(spot + 2, low + 2, f'<g class="t sheds" style="--x:{x + tree.x - spot}px;--y:{y + tree.y - low}px;animation-delay:{LEAD + b.when.hops + k * HOP + wait:.2f}s" opacity="0">{leaf(-2, -2, TURNED[much], side)}</g>')
    return b.tl.add([(0, "opacity:1", "linear"), (b.when.dusk, "opacity:1", "linear"), (b.when.dusk + .3, "opacity:0", "linear"), (b.dawn + 2, "opacity:0", "step-end"), (b.dawn + 2.1, "opacity:1", "linear")], out)


# ─────────────────────────────── by night ─────────────────────────────
def orchard(b, trees, wood):
    """The same trees by night, until the wind takes their leaves."""
    out = f'<path fill="#96707f" d="{wood}"/>'
    for k, tree in enumerate(trees):
        for i, layer in enumerate(tree.layers(2, [mix(ink, "#3a2148", .22) for ink in TURNED], "#3a1a38")):
            out += at(tree.x, tree.y, f'<g class="t bares" style="animation-delay:{LEAD + b.pulls[k] + .2 + (1 - i) * .3:.2f}s">{layer}</g>')
    return out


def whirl(b, year, trees):
    """All the leaves on their way from the trees to the graph. They travel in groups of four, which will be far from each other there."""
    out = ""
    for k, tree in enumerate(trees):
        mine = year.of(k)
        first = min(week for _, week, _, _ in mine)
        cx, cy = year.column(first) + 12, HIGH + 20
        for g in range(7):
            some = "".join(cell(year.column(week) - cx, HIGH + row * PITCH - cy, GLOWS[much]) for _, week, row, much in mine if (row + 2 * (week - first)) % 7 == g)
            if some:
                out += at(cx, cy, f'<g class="t {"whirl" if g % 2 else "whorl"}" style="--x:{tree.x - cx}px;--y:{tree.y - cy - 6 + 3 * (g % 5)}px;animation-delay:{LEAD + b.pulls[k] + .15 + g * .09:.2f}s" opacity="0">{some}</g>')
    return out


def graph(b, year, over):
    """The graph, week by week, and the other side of its leaves with the name on it. `over` is when the first week turns."""
    cells, wide = text_cells(NAME, FINE)
    name = {(x + (year.weeks - wide) // 2, y) for x, y in cells}
    front = back = ""
    for w in range(year.weeks):
        mine, when = [(row, much) for _, week, row, much in year.leaves if week == w], f'style="animation-delay:{LEAD + over + w * NEXT:.2f}s"'
        front += at(year.column(w) + 2, HIGH, f'<g class="t flips" {when}>{"".join(cell(-2, row * PITCH, GLOWS[much]) for row, much in mine)}</g>')
        back += at(year.column(w) + 2, HIGH, f'<g class="t spell" {when}>{"".join(cell(-2, row * PITCH, GILT[row] if (w, row) in name else ASLEEP, 4) for row, _ in mine)}</g>')
    return front, back


def legend(b):
    """What GitHub writes under the graph. It goes to the side where the sign on the busiest day is not."""
    less, more, edge = fine_width("LESS"), fine_width("MORE"), 53 * PITCH // 2
    wide = less + more + 5 * PITCH + 7
    x = CX - edge if b.keep_off and b.keep_off[2] > CX + edge - wide - 4 and b.keep_off[1] < 150 else CX + edge - wide - 1
    return fine("LESS", x, HIGH + 46, "#d9bccb") + "".join(cell(x + less + 4 + i * PITCH, HIGH + 47, ink) for i, ink in enumerate(GLOWS)) + fine("MORE", x + less + 4 + 5 * PITCH + 2, HIGH + 46, "#d9bccb")


# ─────────────────────────────── the wind ─────────────────────────────
def breeze(points):
    """A smooth line through the middle of these points, as a path."""
    mid = lambda p, q: f"{(p[0] + q[0]) / 2:.1f} {(p[1] + q[1]) / 2:.1f}"
    return f"M{points[0][0]:.1f} {points[0][1]:.1f}" + "".join(f"Q{p[0]:.1f} {p[1]:.1f} {mid(p, q)}" for p, q in zip(points[1:], points[2:]))


def gust(tl, points, begin, end, much, wide=.9, faint=.75):
    """A piece of wind, `much` per cent of the line, that runs along it. Safari wants no dash offset below zero, so it starts from a high one."""
    gap = 200
    state = lambda o, far: f"opacity:{o};stroke-dashoffset:{much + gap - far}"
    return tl.add([(0, state(0, -much), "step-end"), (begin, state(faint, -much), "linear"), (end, state(faint, 100), "step-end"), (end + .01, state(0, 100), "linear")],
                  f'<path pathLength="100" d="{breeze(points)}"/>', f' opacity="0" fill="none" stroke="#ffeed2" stroke-width="{wide}" stroke-linecap="round" stroke-dasharray="{much} {gap}"')


def winds(b, year, trees, over):
    """The wind that visits one tree after the other, and the one that turns the leaves over. Both are a strong line and a weak one."""
    stops = [trees[0].x - 40, *(tree.x for tree in trees), trees[-1].x + 40]
    def visit(rx, ry, y, phase):
        for i in range(14 * 8 + 1):
            k, s = min(13, i // 8), i / 8
            yield stops[k] + (stops[k + 1] - stops[k]) * (s - k) + rx * math.sin(math.tau * (s + phase)), y + ry * math.cos(math.tau * (s + phase)) - 5 * math.sin(s * 1.3)
    roll = lambda y, r, turns: [(L - 16 + 376 * i / 60 + r * math.sin(math.tau * i / 60 * turns), y + r * .9 * math.cos(math.tau * i / 60 * turns)) for i in range(61)]
    begin, end, last = b.pulls[0] - LIT, b.pulls[12] + LIT, over + year.weeks * NEXT
    return (gust(b.tl, list(visit(9, 8, MIDDLE - 18, .1)), begin, end, 7) + gust(b.tl, list(visit(5, 5, MIDDLE - 5, .55)), begin + .12, end + .12, 4, .7, .5),
            gust(b.tl, roll(HIGH + 18, 16, 3), over - .15, last + .2, 16) + gust(b.tl, roll(HIGH + 26, 9, 4), over - .05, last + .3, 10, .7, .5))


# ─────────────────────────────── the two on the tab ───────────────────
def rake():
    return {**{c: "#b98a55" for c in line((41, 81), (52, 65))}, **{c: "#8d9a6a" for c in ((53, 61), (51, 62), (53, 62), (55, 62), (52, 63), (53, 63), (54, 63), (52, 64), (53, 64), (54, 64), (55, 64), (56, 64), (55, 65), (56, 66))}}


def heap(b, cheer):
    """The leaves that are raked together already, with the kitten in them. They stay where they are when the two jump for joy, apart from those that the kid throws."""
    rnd = _rng("heap")
    pix = {c: TURNED[1 + int(4 * next(rnd))] for c in sorted(disc(23, 86, 11, 6.2)) if c[1] < 84}
    crew = {*stamp(KITTEN, KITTEN_COLORS, 20, 77), *stamp(SITTING, HERO_COLORS, 31, 71)}
    rim = {c: ink for c, ink in outline(pix, "#fff6e2").items() if c not in crew or c in pix}
    thrown = "".join(at(16 + 15 * next(rnd), 81, f'<g class="t toss" style="--x:{44 * next(rnd) - 20:.0f}px;--y:-{16 + 18 * next(rnd):.0f}px;animation-delay:{LEAD + cheer + .44 * (i // 3) + .07 * (i % 3):.2f}s" opacity="0">{leaf(-2, -2, TURNED[1 + i % 4], i % 4)}</g>') for i in range(12))
    stay = [(cheer + k * .22, f"transform:translateY({5 * (k % 2)}px)", "ease-in" if k % 2 else "ease-out") for k in range(9)]
    return b.tl.add([(0, "transform:translateY(0)", "linear"), *stay], draw(rim) + thrown)


def emblems():
    """The two pictures that stand on flags: a maple leaf and a persimmon."""
    maple = ["......#......", ".....###.....", "..#..###..#..", "..##.###.##..", "#..#######..#", "#############", ".###########.", "..#########..", "...#######...", "..#########..", "......#......", "......#......", "......#......"]
    fruit = paint({c: "#ff8b3d" for c in disc(6.5, 7.6, 5.8, 5)}, disc(4.6, 6.6, 1.8, 1.4), "#ffb469")
    return {"*": glyph(maple, "#fff3dc"), "o": draw(big_first({**fruit, **stamp(["....#....", ".##.#.##.", "#########", "..#.#.#.."], {"#": "#5c7a45"}, 2, 1)}))}


# ─────────────────────────────── the rest ─────────────────────────────
def css(loop, day_gone, night_gone, stay):
    """How the pieces move. `*_gone`: seconds after which a piece is reset, unseen; `stay`: seconds from the turn of a week until the wind takes it away."""
    pct = lambda t: f"{t / loop * 100:.3f}%"
    def path(name, secs, n, gone, state):
        """Keyframes along a curve, where `state(s, opacity)` is what a piece looks like after the part `s` of its way."""
        return (f".{name}{{animation-name:{name}}}@keyframes {name}{{0%{{{state(0, 0)}}}" + "".join(f"{pct(.02 + (secs - .02) * i / n)}{{{state(i / n, 1)}}}" for i in range(n + 1))
                + f"{pct(gone)}{{{state(1, 1)};animation-timing-function:step-end}}{pct(gone + .1)},100%{{{state(0, 0)}}}}}")
    def rise(way):
        """Up from the tree in a spiral, around the other three leaves as well, and from above into its place."""
        return lambda s, o: (f"opacity:{o};transform:translate(calc(var(--x)*{(1 - s) ** 1.2:.3f} + {way * 24 * math.sin(math.tau * 1.15 * s) * (1 - s) ** .7:.1f}px),calc(var(--y)*{(1 - s) ** 1.7:.3f} - {11 * math.sin(math.pi * s) * s:.1f}px)) "
                             f"rotate({-way * 430 * (1 - s) ** 1.8:.0f}deg) scale({min(1, .42 + 1.3 * s):.2f})")
    def rock(s, o):
        """Down from side to side, slower and slower, and a little closer to whoever looks at the book."""
        swing = math.sin(math.tau * 1.75 * s) * (1 - s) ** .6
        return f"opacity:{o};transform:translate(calc(var(--x)*{1 - s:.3f} + {11 * swing:.1f}px),calc(var(--y)*{1 - s ** 1.25:.3f} - {3 * abs(swing):.1f}px)) rotate({-46 * swing:.0f}deg) scale({.9 + .35 * s:.2f})"
    week = lambda y, x: f"opacity:1;transform:translateY({y}px) scaleX({x})"
    tossed = lambda o, far, y, a: f"opacity:{o};transform:translate(calc(var(--x)*{far}),{y}) rotate({a}deg)"
    return (kind(loop, "turns", "opacity:0;transform:scale(.7)", [(.14, "opacity:1;transform:scale(1.14)"), (.4, "opacity:1;transform:scale(1)")], day_gone) + path("sheds", FALL, 12, day_gone, rock)
            + kind(loop, "bares", "opacity:1;transform:translateY(0)", [(.34, "opacity:0;transform:translateY(-7px)")], night_gone) + path("whirl", FLIGHT, 14, night_gone, rise(1)) + path("whorl", FLIGHT, 14, night_gone, rise(-1))
            + kind(loop, "flips", "transform:scaleX(1)", [(TURN / 2, "transform:scaleX(0)")], 9)
            + kind(loop, "spell", week(0, 0), [(TURN / 2, week(-3, 0)), (TURN, week(-3, 1)), (TURN + .25, week(0, 1)), (stay, week(0, 1)), (stay + SWEEP, "opacity:0;transform:translate(30px,-16px) rotate(24deg) scaleX(.6)")], stay + SWEEP + .1)
            + kind(loop, "toss", tossed(0, 0, "0px", 0), [(.03, tossed(1, 0, "0px", 0)), (.5, tossed(1, .55, "var(--y)", 150)), (1.25, tossed(1, 1, "3px", 330)), (1.5, tossed(0, 1, "3px", 330))], 1.6))


class Autumn(Season):
    words = ("In autumn a row of thirteen trees stands behind the city with a leaf for every day, and every technology turns the leaves of its four weeks: the busier the day, the redder its leaf. "
             f"By night the wind carries them off tree by tree, and in the sky they settle into my contribution graph, until it turns all of them over and they spell {NAME}. ")
    day, dark, hero = DAY, DARK, HERO
    longer, visitor = 3.6, False
    flags, emblems = FLAGS, emblems()

    def dress(self, b):
        year = Year(b.days)
        trees = [Tree(k, spot, year.of(k)) for k, spot in enumerate(grove(b))]
        wood = area(set().union(*(tree.wood() for tree in trees)))
        landed, over = b.full + 1, b.full + 2.5                        # when the last leaf has found its place, and when the first week turns over
        cheer, turned = over + .9, over + year.weeks * NEXT + TURN
        (front, back), (soft, hard) = graph(b, year, over), winds(b, year, trees, over)
        scale = b.tl.add([(0, "opacity:0", "linear"), (landed, "opacity:0", "linear"), (landed + .4, "opacity:1", "linear"), (over, "opacity:1", "linear"), (over + .3, "opacity:0", "linear")], legend(b), ' opacity="0"')
        return {"day": {"sky": at(150 if not b.keep_off or b.keep_off[0] > CX else 330, 128, mild_sun()), "front": "".join(clouds()) + avenue(b, trees, wood)},
                "night": {"sky": "", "front": orchard(b, trees, wood) + soft + b.tl.show([(b.pulls[0], landed)], whirl(b, year, trees)) + b.tl.show([(landed, turned)], front) + b.tl.show([(over, b.dawn + 2)], back) + hard + scale},
                "air": litter(b, trees), "held": rake(), "shine": heap(b, cheer), "greeting": "HI*AUTUMNo", "turned": over + .1, "cheer": cheer,
                "defs": light("mild", "#ffd58a", .85) + shapes(), "css": css(b.tl.total, b.when.dusk - b.when.hops + 1.9, b.dawn - b.pulls[0] + 2.2, b.dawn - over)}
