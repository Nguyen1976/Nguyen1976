"""The pop-up book in spring.

Five wires run across the sky. By day every tab that is pulled calls the swallows of its four weeks, and the busier a week was,
the higher its swallow sits. By night the wires turn out to be a staff and the swallows the notes on it: the first swallow of
the year flies past, and one after the other they sing, each in the colour of its tab. In the end all of them dive over the
city, and wherever they pass the roofs burst into bloom.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# young rice: a city from cream to leaf green with trees in white blossom, under a hazy sky, and a night of deep green
DAY = {"sky": ("#9fd3e0", "#dcefe0", "#fdeeda"), "hills": ("#cde5d8", "#b3d8c6"), "lawn": "#dfeab8", "page": "#fbf5e3", "rows": ("#f9f7dc", "#ebf2c8", "#d8eab4", "#c0dfa1", "#a6d192", "#8bc188", "#72ae7d"), "best": "#f58a96", "hot": "#d8475f",
       "ink": "#33475b", "soft": "#7d8a72", "pane": ("#23513f", .2), "cast": ("#1f4a3c", .17), "mist": ("#fffbe8", .5), "trees": ("#ffffff", "#fdfbf6", "#f9f4f0", "#f5ebea", "#f1e2e3", "#ecd7db", "#e5cad1"), "bloom": "#f7a9b8"}
DARK = {"sky": ("#0f1a3a", "#223f63", "#5d8c86"), "hills": ("#35607a", "#2a4f6a"), "lawn": "#1f3d55", "page": "#152b48", "rows": ("#6aa396", "#578f88", "#467a7b", "#37666e", "#2a5361", "#204253", "#173344"),
        "trees": ("#8fa9c4", "#7d99b8", "#6b88aa", "#5a779b", "#4a668b", "#3c567b", "#2f476b"), "bloom": "#c7b4d8"}
HERO = {"C": "#ffcf5a", "P": "#67b287", "Q": "#468a68"}
FLAGS = (("#6db389", "#fff6e2"), ("#ffd76a", "#33475b"), ("#f28a9b", "#fff6e2"))

WIRES, UPPER, GAP, SAG = 5, 98, 10, 4          # how many wires, how high the first one hangs, how far apart they are, and how much they give in the middle
POLE, END = 79, (404, 409)                     # where the first pole stands, and the two places for the other one
FIRST, LAST = 94, 396                          # where the swallows of the first and the last week sit
FLIGHT = .9                                    # seconds from a tab to a wire
DIVE, WAIT, WIDE = 1.9, .25, 24                # seconds that a dive over the roofs takes and that everybody flutters before and after it, and how far it leads to either side
BACK, LOW = 408, 2.6                           # where the first swallow comes back over the city, and how many seconds it needs for the way home

# a swallow on a wire, which runs under its feet between the seventh and the eighth row, and one on the wing
SITS = ["..##...", ".####..", "br###..", "..rw##.", "..www##", "...ww##", "....w##", ".....##", "......#", "......#"]
WING = ["....#.....", "....##....", "#....##...", ".##.#####b", "...#wwwr..", ".##......."]
INK = {"#": "#2f4070", "r": "#cf5a3c", "w": "#fff6e6", "b": "#f0a13c"}
DIM = {"#": "#4d639f", "r": "#7f5577", "w": "#8d9ccb", "b": "#8d7568", "e": "#cfd9ff"}
GOLD = {"#": "#ffe7ae", "r": "#ff9a62", "w": "#ffffff", "b": "#ffb43c", "e": "#6a4a3a"}

# the first swallow is bigger: on top of its pole, and on the wing with its wings up, level and down
CHIEF = [".....###...", "....#####..", "...###e##b.", "...##rrrr..", "..###rrw...", "..###www...", ".####www...", ".###wwww...", ".###www....", "####ww.....", "###.ww.....", "##.........", "##.........", "#.#........"]
SOARS = (["......#............", "......##...........", ".......##..##......", ".......###.##......", "#.......######.....", ".##....#########...", "...###########e##b.", "....wwwwwwwwwrrr...", "..##....wwwwww.....", "##................."],
         ["......##...........", ".......###.........", "........####.......", ".........#####.....", "#.........######...", ".##....##########..", "...###########e##b.", "....wwwwwwwwwrrr...", "..##....wwwwww.....", "##................."],
         ["...................", "...................", "...................", "...................", "#..................", ".##.....########...", "...###########e##b.", "....wwww###wwrrr...", "..##....####www....", "##.......####......", "..........###......", "...........##......", "............#......"])

BLOOMS = ([".#.#.", "#####", ".#o#.", "#####", ".#.#."], ["#.#.#", "#####", "#####", ".###."], ["..#..", ".###.", "##o##", ".###.", "..#.."])
QUAVER = ["..#.", "..##", "..#.", ".##.", "###.", "##.."]
# the treble clef in one line around the second wire from below, where one step is the distance between two wires
CLEF = ((-.45, .35), (-.75, -.35), (-.1, -.75), (.25, -.6), (1, -.35), (.95, .9), (.05, 1), (-1, 1.05), (-1.45, .05), (-1.1, -.7), (-.8, -1.5), (.1, -2), (.5, -2.8), (.85, -3.6), (.65, -4.4), (.35, -4.35), (-.05, -4.3), (-.3, -3.5), (-.2, -2.8),
        (0, -1.33), (.2, .13), (.4, 1.6), (.5, 2.4), (-.1, 2.7), (-.45, 2.5), (-.75, 2.3), (-.7, 1.9), (-.4, 1.85))


# ─────────────────────────────── the tune ─────────────────────────────
def tune(days):
    """The wire on which the swallow of every week sits, from 0 for the busiest fifth to 4, or None for a week without any work, which is a rest."""
    start, sums = days[0][0], {}
    for d, n in days:
        week = (d - start).days // 7
        sums[week] = sums.get(week, 0) + n
    busy = [n for n in sums.values() if n]
    return [WIRES - 1 - min(WIRES - 1, sum(m < n for m in busy) * WIRES // len(busy)) if n else None for _, n in sorted(sums.items())]


class Staff:
    """Where the wires hang, who sits on them, and when everybody sings and dives. The wires keep clear of the sign on the busiest day."""
    def __init__(self, b):
        left, high, right, _ = b.keep_off or (0, 999, 0, 0)
        self.sign = lambda x, y: left <= x < right and high <= y < high + 23      # whether the sign is here
        self.gap = min(GAP, (high - 4 - UPPER - SAG) / (WIRES - 1))
        self.poles = POLE, END[right - 4 > END[0] - 3]
        notes = tune(b.days)
        n = len(notes)
        sky = {}
        for pix in b.blocks.values():
            for x, y in pix:
                sky[x] = min(y, sky.get(x, HINGE))
        self.sky, self.seats, self.beats = sky, [], []
        for i, wire in enumerate(notes):
            k = min(12, i * 13 // n)
            mates = [j for j in range(n) if min(12, j * 13 // n) == k]
            x = round(FIRST + (LAST - FIRST) * i / max(1, n - 1))
            self.beats.append((b.pulls[k] + .12 + LIT * mates.index(i) / len(mates), x))
            if wire is not None:
                self.seats.append((k, mates.index(i), x, round(self.wire(wire, x)), self.beats[-1][0]))
        self.home = self.beats[-1][0] + 1.7                            # when the first swallow comes back over the city

    def wire(self, n, x):
        """How high the n-th wire hangs at this x."""
        return UPPER + n * self.gap + SAG * (1 - ((x - CX) / (R - CX)) ** 2)

    def roofs(self, x):
        """How high the city is around this x."""
        return min(self.sky.get(round(x) + a, HINGE) for a in range(-4, 5))

    def passes(self, x):
        """When the first swallow is above the roofs at this x on its way home."""
        return self.home + LOW * (BACK - x) / (BACK - POLE)

    def dives(self, k):
        """When the swallows of this tab leave their wire: [(x, y, when)]."""
        return [(x, y, self.passes(x) - DIVE / 2 - WAIT) for tab, _, x, y, _ in self.seats if tab == k]

    def lines(self, more=""):
        return "".join(f'<path{more} d="M{L} {self.wire(n, L):g}Q{CX} {self.wire(n, L) + 2 * SAG:g} {R} {self.wire(n, R):g}"/>' for n in range(WIRES))


def pole(staff, x, light_, mid, dark, knob):
    """A concrete pole with an arm for every wire."""
    pix = {(x + a, y): c for a, c in ((-1, light_), (0, mid), (1, dark)) for y in range(UPPER - 7, HINGE) if not staff.sign(x + a, y)}
    for n in range(WIRES):
        y = round(staff.wire(n, x))
        paint(pix, {(x + a, y) for a in range(-3, 4)}, dark)
        paint(pix, {(x + a, y - 1) for a in (-3, 3)}, knob)
    return draw(pix)


def swallow(pal):
    return draw(big_first(stamp(SITS, pal, -3, -7)))


# ─────────────────────────────── by day ───────────────────────────────
def hazy_sun():
    return f'<circle r="58" fill="url(#haze)"/>{draw(paint({c: "#ffe7a8" for c in disc(0, 0, 15.5)}, disc(-.5, -.5, 13.5), "#fff3cb"))}'


def morning(b, staff):
    """The wires by day. Every tab that is pulled lets its swallows out, and they sit down as soon as all of them have arrived."""
    birds = ""
    for k in range(13):
        mine = [(j, x, y) for tab, j, x, y, _ in staff.seats if tab == k]
        if not mine:
            continue
        out, side = b.when.hops + k * HOP + .1, 1 if k < 6 else -1
        fx, fy = (L - 12, 95 + k * 25) if k < 6 else (R + 12, 70 + (k - 6) * 25)
        late = max(j for j, _, _ in mine) * .08
        for j, x, y in mine:
            birds += at(x, y - 4, f'<g class="t come" style="--x:{fx - x}px;--y:{fy - y}px;animation-delay:{LEAD + out + j * .08:.2f}s" opacity="0"><use href="#wing"{"" if side > 0 else " transform=" + chr(34) + "scale(-1 1)" + chr(34)}/></g>')
        birds += f'<g class="t sit" style="animation-delay:{LEAD + out + FLIGHT + late:.2f}s">' + "".join(f'<use href="#sits" x="{x}" y="{y}"/>' for _, x, y in mine) + "</g>"
    poles = "".join(pole(staff, x, "#e6dfc9", "#c9bfa6", "#a1967f", "#fffdf0") for x in staff.poles)
    px, py = POLE, UPPER - 12
    first = fly(b, [(.2, px - 74, py - 12), (.65, px - 44, py - 30), (1.1, px - 8, py - 10), (1.4, px, py)], INK | {"e": "#ffffff"}) + b.tl.show([(1.4, b.when.dusk + 2)], chief(INK | {"e": "#ffffff"}), 1)
    return f'{poles}<g fill="none" stroke="#4d6070" stroke-width=".7" opacity=".85">{staff.lines()}</g>{birds}{first}'


# ─────────────────────────────── by night ─────────────────────────────
def evening(b, staff):
    """The same wires by night: they are a staff, and every swallow is a note that shines once it has been sung."""
    poles = "".join(pole(staff, x, "#4a6a86", "#3a5672", "#2a425c", "#9fb6cf") for x in staff.poles)
    (first, _), (last, _) = staff.beats[0], staff.beats[-1]
    # browsers do not agree on how long a line is, so the dash is longer than that, and the gap behind it as well
    drawn = lambda begin, secs, ease: [(0, "stroke-dashoffset:108", "linear"), (begin, "stroke-dashoffset:108", ease), (begin + secs, "stroke-dashoffset:0", "linear")]
    dash = ' fill="none" stroke="#ffe3a0" stroke-width="{}" stroke-linecap="{}" stroke-dasharray="108 300"'
    gold = b.tl.add(drawn(first, last - first + .3, "linear"), staff.lines(' pathLength="100"'), dash.format(.9, "butt"))
    k, x, y = .74 * staff.gap, POLE, staff.wire(3, POLE)
    start, *rest = (f"{x + k * u:.1f} {y + k * v:.1f}" for u, v in CLEF)
    clef = b.tl.add(drawn(first - 1.5, 1.3, "ease-in-out"), f'<path pathLength="100" d="M{start}C{" ".join(rest)}"/>', dash.format(1.15, "round"))
    birds = ""
    for k, hue in enumerate(b.hues):
        mine = [(j, x, y, when) for tab, j, x, y, when in staff.seats if tab == k]
        if mine:
            dim = "".join(f'<use href="#dimmed" x="{x}" y="{y}"/>' for _, x, y, _ in mine)
            lit = "".join(at(x, y, f'<g class="t sing" style="animation-delay:{LEAD + when:.2f}s" opacity="0"><circle cy="-3" r="9" fill="url(#n{carry(hue)[1:]})"/><use href="#note" fill="{carry(hue)}"/></g>') for _, x, y, when in mine)
            birds += f'<g class="t away" style="animation-delay:{LEAD + max(when for _, _, when in staff.dives(k)) + .02:.2f}s">{dim}{lit}</g>'
    x = staff.poles[1]
    top, low = staff.wire(0, x), staff.wire(WIRES - 1, x)
    end = b.tl.add([(0, "transform:scaleY(0)", "linear"), (last + .5, "transform:scaleY(0)", "ease-out"), (last + .9, "transform:scaleY(1)", "linear")], f'<path fill="#ffe3a0" d="M{x - 4} {top:.1f}h.9V{low:.1f}h-.9zM{x - 1.5} {top:.1f}h3V{low:.1f}h-3z"/>', f' style="transform-origin:0 {top:.1f}px"')
    sits = b.tl.show([(0, first - .95)], chief(DIM), 1) + b.tl.show([(staff.home + LOW + 1.05, b.tl.total)], f'<circle cx="{POLE + 1}" cy="{UPPER - 13}" r="15" fill="url(#gold)"/>{chief(GOLD)}')
    return f'{poles}<g fill="none" stroke="#a9c2e6" stroke-width=".7" opacity=".5">{staff.lines()}</g>{gold}{end}{clef}{birds}{sits}'


def spline(points, step=.16):
    """A smooth flight through these points, as [(t, x, y, and its direction there)]."""
    slope = []
    for i, p in enumerate(points):
        a, c = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        slope.append(tuple((c[k] - a[k]) / (c[0] - a[0]) for k in (1, 2)))
    out = []
    for (p, v), (q, w) in zip(zip(points, slope), zip(points[1:], slope[1:])):
        secs = q[0] - p[0]
        n = max(1, round(secs / step))
        for i in range(n + (q is points[-1])):
            s = i / n
            at_ = [(2 * s ** 3 - 3 * s * s + 1) * p[k] + (s ** 3 - 2 * s * s + s) * secs * v[k - 1] + (3 * s * s - 2 * s ** 3) * q[k] + (s ** 3 - s * s) * secs * w[k - 1] for k in (1, 2)]
            go = [((6 * s * s - 6 * s) * p[k] + (3 * s * s - 4 * s + 1) * secs * v[k - 1] + (6 * s - 6 * s * s) * q[k] + (3 * s * s - 2 * s) * secs * w[k - 1]) / secs for k in (1, 2)]
            out.append((p[0] + secs * s, *at_, go))
    return out


def chief(pal):
    """The first swallow on top of its pole."""
    return draw(big_first(stamp(CHIEF, pal, POLE - 4, UPPER - 7 - 11)))


def soaring(pal):
    """The first swallow on the wing: it beats its wings twice and glides for a while."""
    return "".join(f'<g class="w{i}">{draw(big_first(stamp(rows, pal, -10, -6)))}</g>' for i, rows in enumerate(SOARS))


def journey(b, staff):
    """The first swallow leaves its pole, flies along below the staff while the others sing, turns around outside the book and comes home low over the roofs."""
    (first, x0), (last, x1) = staff.beats[0], staff.beats[-1]
    px, py = POLE, UPPER - 12
    way = [(first - .95, px, py), (first - .7, px - 9, py - 4), (first - .35, px - 11, 122), (first, x0 - 4, 149)]
    n = 2 * round((last - first) / 2.1) + 1
    way += [(first + (last - first) * i / n, x0 + (x1 - x0) * i / n, 151 + (6 if i % 2 else -5)) for i in range(1, n)] + [(last, x1, 150)]
    way += [(last + .55, x1 + 26, 143), (last + 1, x1 + 49, 156), (last + 1.35, x1 + 41, 177)]
    for i in range(9):
        x = BACK - (BACK - px - 8) * i / 8
        way.append((staff.passes(x), x, min(190, min(staff.roofs(x + a) for a in range(-16, 17, 4)) - 9)))
    done = staff.home + LOW
    way += [(done + .35, px - 15, 150), (done + .7, px - 13, 104), (done + 1.05, px, py)]
    return fly(b, way, GOLD, '<circle r="17" fill="url(#gold)"/>')


def fly(b, way, pal, more=""):
    """The first swallow on its way through these points, which are (when, x, y). It is not there before and after."""
    (x, y), frames, side = way[0][1:], [], 1
    for t, x, y, (vx, vy) in spline(way):
        if abs(vx) > 14:
            side = 1 if vx > 0 else -1
        tilt = max(-48, min(48, math.degrees(math.atan2(vy, max(abs(vx), 30)))))
        if frames and frames[-1][3] != side:                           # it turns around at once
            frames.append((t - .01, f"transform:{place(x, y, -side, tilt)}", "linear", side))
        frames.append((t, f"transform:{place(x, y, side, tilt)}", "linear", side))
    frames = [(0, frames[0][1], "linear")] + [f[:3] for f in frames]
    return b.tl.show([(way[0][0], way[-1][0])], b.tl.add(frames, more + soaring(pal)))


def place(x, y, side, tilt):
    return f"translate({x:.1f}px,{y:.1f}px) scaleX({side}) rotate({tilt:.0f}deg)"


def flock(b, staff):
    """All the others on their dive over the roofs."""
    out = ""
    for k, hue in enumerate(b.hues):
        for x, y, when in staff.dives(k):
            deep = max(20, staff.roofs(x) - 7 - (y - 4))
            out += at(x, y - 4, f'<g class="t dive" style="--h:{deep}px;animation-delay:{LEAD + when:.2f}s" opacity="0"><use href="#winged" fill="{carry(hue)}"/></g>')
    return out


# ─────────────────────────────── in bloom ─────────────────────────────
def garden(b, staff):
    """What the swallows leave behind them: each plants one flower in the colour of its tab, on the highest roof of its week."""
    rnd, out = _rng("garden"), ""
    for k, _, x, _, _ in staff.seats:
        level = lambda a: max(staff.sky.get(a + c, HINGE) for c in (-1, 0, 1))
        root = min(range(x - 2, x + 3), key=lambda a: (level(a), abs(a - x)))
        y, tall, rows = level(root), 3 + int(3 * next(rnd)), BLOOMS[int(len(BLOOMS) * next(rnd))]
        pix = {(0, -h): "#8fdc92" for h in range(0, tall + 1)} | {(1 if next(rnd) < .5 else -1, -1): "#5fb97e"}
        pix.update(stamp(rows, {"#": carry(b.hues[k]), "o": "#fffbe0" if carry(b.hues[k]) != "#ffffff" else "#ffc93f"}, -2, -tall - len(rows)))
        if not any(staff.sign(root + a, y + c) for a, c in pix):
            out += at(root, y, f'<g class="t grow" style="animation-delay:{LEAD + staff.passes(x):.2f}s">{draw(big_first(pix))}</g>')
    return b.tl.add([(0, "opacity:0", "step-end"), (staff.home - .5, "opacity:1", "linear"), (b.dawn - .35, "opacity:1", "linear"), (b.dawn, "opacity:0", "linear")], out, ' opacity="0"')


# ─────────────────────────────── the flute ────────────────────────────
def flute():
    """What calls the swallows: a bamboo flute, and now and then a note that rises from it."""
    pix = {c: "#e0b868" for c in ((41, 78), (42, 78), (43, 79), (44, 79), (45, 80), (46, 80), (47, 81), (48, 81))} | {(49, 82): "#a67c3c", (44, 80): "#ffd2a6", (43, 80): "#ffd2a6", (46, 81): "#ffd2a6", (47, 82): "#ffd2a6"}
    notes = "".join(at(x, y, f'<path class="puff" style="animation-delay:{wait}s" fill="{color}" d="{area({(a, c) for c, row in enumerate(QUAVER) for a, v in enumerate(row) if v == "#"})}"/>') for x, y, wait, color in ((49, 72, 3, "#fff6e2"), (51, 73, 5.1, "#ffd76a")))
    return draw(pix) + notes


def defs(b):
    body = {c: "#" for c, kind in stamp(SITS, {"#": "#", "b": "#", "r": "w", "w": "w"}, -3, -7).items() if kind == "#"}
    belly = {c for c, kind in stamp(SITS, {"#": "#", "b": "#", "r": "w", "w": "w"}, -3, -7).items() if kind == "w"}
    wing = stamp(WING, {"#": "#", "b": "b", "r": "w", "w": "w"}, -5, -3)
    parts = lambda pix: {kind: {c for c, k in pix.items() if k == kind} for kind in "#wb"}
    return (light("haze", "#fff0b8", .9) + light("gold", "#ffd678", .7) + "".join(light(f"n{hue[1:]}", hue, .75) for hue in sorted(set(map(carry, b.hues)))) + f'<g id="sits">{swallow(INK)}</g><g id="dimmed">{swallow(DIM)}</g>'
            + f'<g id="note"><path d="{area(body)}"/><path fill="#fff" d="{area(belly)}"/></g><g id="wing">{draw(big_first(stamp(WING, INK, -5, -3)))}</g>'
            + f'<g id="winged"><path d="{area(parts(wing)["#"])}"/><path fill="#fff" d="{area(parts(wing)["w"])}"/><path fill="#ffe3a0" d="{area(parts(wing)["b"])}"/></g>')


def css(loop, day_gone, night_gone):
    """How the pieces move. `*_gone`: seconds after which a piece is reset, unseen."""
    return (kind(loop, "come", "opacity:0;transform:translate(var(--x),var(--y)) scale(.3)", [(.04, "opacity:1;transform:translate(var(--x),var(--y)) scale(.3)"), (FLIGHT * .6, "opacity:1;transform:translate(calc(var(--x)*.24),calc(var(--y)*.24 - 9px)) scale(1)"), (FLIGHT, "opacity:1;transform:translate(0,0) scale(1)")], FLIGHT + .34)
            + kind(loop, "sit", "opacity:0", [(.03, "opacity:1")], day_gone)
            + kind(loop, "away", "opacity:1", [(.01, "opacity:0")], DIVE + WAIT - .08) + kind(loop, "grow", "transform:scale(0)", [(.2, "transform:scale(1.3)"), (.45, "transform:scale(1)")], 9) + swoop(loop)
            + "".join(f".w{i}{{opacity:{int(i == 1)};animation:w{i} 1.7s step-end infinite}}" for i in range(3))
            + "@keyframes w0{0%,26%{opacity:1}9%,35%,100%{opacity:0}}@keyframes w1{0%,17%,26%,44%{opacity:0}9%,35%,52%,100%{opacity:1}}@keyframes w2{0%,26%,52%,100%{opacity:0}17%,44%{opacity:1}}"
            + ".puff{opacity:0;animation:puff 4.2s ease-out infinite}@keyframes puff{0%{opacity:0;transform:translate(0,0) scale(.5)}10%{opacity:.95}42%,100%{opacity:0;transform:translate(5px,-13px) scale(1)}}"
            + kind(loop, "sing", "opacity:0;transform:scale(.6)", [(.1, "opacity:1;transform:translateY(-3px) scale(1.3)"), (.42, "opacity:1;transform:translateY(0) scale(1)")], night_gone))


def swoop(loop):
    """One round over the roofs and back to the wire, for everybody at a different depth."""
    state = lambda x, y, side, tilt, o=1: f"opacity:{o};transform:translate({x:.1f}px,calc(var(--h)*{y:.3f})) scaleX({side}) rotate({tilt:.0f}deg)"
    steps, n = [(0, state(0, 0, 1, 0, 0)), (.01, state(0, 0, 1, 0))], 14
    for i in range(n + 1):
        a = math.tau * i / n
        side = 1 if math.cos(a) > 0 else -1
        tilt = max(-50, min(50, math.degrees(math.atan2(40 * math.sin(a), abs(WIDE * math.cos(a)) + 12))))
        if steps[-1][2:] and steps[-1][2] != side:
            steps.append((WAIT + DIVE * i / n - .01, state(WIDE * math.sin(a), (1 - math.cos(a)) / 2, -side, tilt)))
        steps.append((WAIT + DIVE * i / n, state(WIDE * math.sin(a), (1 - math.cos(a)) / 2, side, tilt), side))
    steps.append((2 * WAIT + DIVE, state(0, 0, 1, 0)))
    pct = lambda t: f"{t / loop * 100:.3f}%"
    return ".dive{animation-name:dive}@keyframes dive{" + "".join(f"{pct(s[0])}{{{s[1]}}}" for s in steps) + f"{pct(2 * WAIT + DIVE + .01)},100%{{{state(0, 0, 1, 0, 0)}}}}}"


def emblems():
    """The two pictures that stand on flags: a swallow on the wing and a flower."""
    bird = {(x, y + 2): INK[v] for y, row in enumerate(("....##.......", ".....##......", "......###....", "#.....####...", ".##..######..", "..########b##", "...wwwwwrrr..", ".##..wwww....", "#............")) for x, v in enumerate(row) if v != "."}
    bloom = {(x, y): "#ffffff" for x, y in set().union(*(disc(6.5 + 3.7 * math.sin(math.tau * k / 5), 6.3 - 3.7 * math.cos(math.tau * k / 5), 2.5) for k in range(5)))}
    return {"*": draw(big_first(bird)), "o": draw(paint(bloom, disc(6.5, 6.5, 1.8), "#ffc93f"))}


class Spring(Season):
    words = ("In spring five wires run across the sky, and every technology calls the swallows of its four weeks: the busier the week, the higher its swallow sits. "
             "By night they turn out to be the notes of a tune and sing one after the other, and in the end they all dive over the city and its roofs burst into bloom. ")
    day, dark, hero = DAY, DARK, HERO
    longer, visitor = 3.3, False
    flags, emblems = FLAGS, emblems()

    def dress(self, b):
        staff = Staff(b)
        return {"day": {"sky": at(196, 176, hazy_sun()), "front": morning(b, staff)}, "night": {"sky": "", "front": evening(b, staff)}, "air": garden(b, staff) + flock(b, staff) + journey(b, staff), "shine": flute(),
                "greeting": "HI*SPRINGo", "turned": b.full + 1.9, "cheer": b.full + 2, "defs": defs(b),
                "css": css(b.tl.total, b.when.dusk - b.when.hops + 1.9, b.dawn - b.pulls[0] + 2.2)}
