"""The pop-up book in winter, seen through a window with frost in its corners.

By day the year grows into a snow crystal: every tab that is pulled adds its four weeks to all six arms, as a pair of branches
that is as long as those weeks were busy, so no two years look alike. By night every tab lights its own branches again. Then
somebody breathes on the window and draws a cat with a finger, and the cat reaches for the crystal and plays with it.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# heather and ice, bare trees, a sky that is rosy where the low sun stands, and amber for what is warm
DAY = {"sky": ("#6f9fcb", "#b3cde2", "#f8e0d8"), "hills": ("#d5e0ec", "#bccde0"), "lawn": "#e6ebf2", "page": "#faf3e6", "rows": ("#f6e8ea", "#ead4de", "#d9bed2", "#c5a8c5", "#ad91b6", "#937ba6", "#79678f"), "best": "#f0934a", "hot": "#cf5136",
       "ink": "#40386a", "soft": "#857a92", "pane": ("#3a2450", .2), "cast": ("#3b2b58", .18), "mist": ("#ffffff", .5), "trees": ("#c3b6c9", "#b5a7bf", "#a798b4", "#9989a8", "#8b7b9d", "#7d6d91", "#6f5f85"), "bloom": "#ffffff"}
DARK = {"sky": ("#0a1230", "#1c2c5e", "#4d6294"), "hills": ("#33497f", "#293d70"), "lawn": "#2a3766", "page": "#1b2450", "rows": ("#7d6ea8", "#6b5d9a", "#5a4e8b", "#4a417c", "#3b356c", "#2e2a5b", "#23214b"),
        "trees": ("#8189b4", "#7480ac", "#6774a3", "#5a6898", "#4d5b8b", "#414f7d", "#35436e"), "bloom": "#c4d2f2"}
HERO = {"C": "#54749f", "P": "#4f7fa8", "Q": "#3b6488"}
FLAGS = (("#54749f", "#fff6e2"), ("#eaf0f8", "#40386a"), ("#e3a848", "#40386a"))

BARE = [["h..h..h", ".k.k.k.", "..kkk..", "h..k..h", ".k.k.k.", "..kkk..", "...k...", "...k..."], [".h...h.", "..k.k.h", "h.k.kk.", ".kkk...", "...k..h", "...kkk.", "...k...", "...k..."]]
WOOL = {(x, y): c for y, x, row in ((65, 36, "WW"), (66, 35, "WWWW"), (67, 35, "WWWV"), (68, 34, "YYYYYG"), (69, 33, "YYGYYGYG"), (70, 33, "YYGYYGYG"), (71, 32, "YYYGYYGYG"), (72, 32, "WVWVWVWVW"), (73, 32, "WVWVWVWVW"),          # a hat
                                    (79, 32, "RRWWRRWW"), (80, 30, "RR"), (80, 37, "RR"), (81, 23, "RRWWRRW"), (81, 37, "WW"), (82, 27, "RR")) for x, c in enumerate(row, x)}       # and a scarf for two
YARN = {"Y": "#e3a848", "G": "#cc8f35", "W": "#fff3da", "V": "#ecd9b4", "R": "#c94f5e"}
FLAKE = ["......#......", "....#.#.#....", ".#...###...#.", ".##...#...##.", "..##..#..##..", "#...#.#.#...#", ".#####.#####.", "#...#.#.#...#", "..##..#..##..", ".##...#...##.", ".#...###...#.", "....#.#.#....", "......#......"]
FACE = [".#.......#.", ".##.....##.", ".#########.", ".#########.", "###########", "##o#####o##", "##o#####o##", "#####p#####", ".#########.", "..#######.."]

HANGS, MIDDLE = 84, 146                        # the crystal hangs from the quote, and where its middle is
STEP, LONGEST = 3, 24                          # what every tab adds to an arm, and how long a branch can be
ROOM, AWAY = 64, 103                           # how far the crystal reaches to either side, and how far from its middle the cat sits
SEAT, TALL = 234, 1.14                         # where the cat sits, and how much bigger it is than drawn here

# the cat from behind, around the middle of where it sits, with the crystal on its right: one line for the body, and the tail goes on from there
CAT = "M-19 0C-31-6-31-26-18-38C-13-42-11-45-13-48C-21-51-23-60-18-67L-20-83L-8-75C-3-76.5 3-76.5 8-75L20-83L18-67C23-60 21-51 13-48C11-45 13-42 18-38C31-26 31-6 19 0C8 3.4-8 3.4-19 0"
TAIL = "M-19 0C-34 2.5-47-3-48-14C-48.5-23-40-27-35.5-22C-32.5-18-35-14-39-15"
WHISKERS = ("M-17-57L-31-60", "M-17-53L-30-51.5", "M17-57L31-60", "M17-53L30-51.5")
ARM = "M16-41C23-44 30-51 35-59C38-64 45-60.5 43-55.5C39-45 32-36 23-30"
SHOULDER = 20, -36
RUNS = "cubic-bezier(.5,.1,.6,1)"              # how water runs down a window


# ─────────────────────────────── the crystal ──────────────────────────
def busy(days):
    """How busy every stretch of four weeks was, from 0 to 1."""
    start, sums = days[0][0], [0] * 13
    weeks = (days[-1][0] - start).days // 7 + 1
    for d, n in days:
        sums[min(12, (d - start).days // 7 * 13 // weeks)] += n
    return [math.sqrt(n / (max(sums) or 1)) for n in sums]


def branches(k, much):
    """What the k-th tab adds to the crystal around (0, 0), as {pixel: how far along its branch it is, from 0 to 1}. All lines are upright or go two pixels across for one down."""
    a, pix, low = STEP * (k + 2), {}, lambda x: (x + 1) // 2
    up, far = round(a * 1.155), round((a + STEP) * 1.155) + (k == 12)
    reach = max(2, round(min(up * .9, LONGEST) * (.16 + .84 * much)))
    across = round(reach * .894)
    for v in (-1, 1):
        pix.update({(0, v * y): 0 for y in range(up, far)})
        for h in (-1, 1):
            pix.update({(h * x, v * low(x)): 0 for x in range(a, a + STEP + (k == 12))})
            pix.update({(h * x, v * (up + low(x))): x / across for x in range(1, across + 1)})
            pix.update({(h * (a + x), v * (low(a) - (x + (a % 2 == 0)) // 2)): x / across for x in range(1, across + 1)})
            pix.update({(h * a, v * (low(a) + y)): y / reach for y in range(1, reach + 1)})
    return pix


def plate(size):
    """The six-sided plate that every crystal begins with."""
    return {(x, y) for x in range(-size, size + 1) for y in range(-size - 1, size + 2) if abs(y) + (abs(x) + 1) // 2 <= size + 1}


def seed(rim, heart):
    return f'<path fill="{rim}" d="{area(plate(5))}"/><path fill="{heart}" d="{area(plate(3))}"/>'


def thread(color, faint):
    return f'<path fill="{color}" opacity="{faint}" d="M.2 {HANGS - MIDDLE}h.6V-6h-.6z"/>'


def spin(tl, turns, body):
    """Turns something on its thread: after the first two of these seconds, every next one shows its other side."""
    return tl.add([(t, f"transform:scaleX({1 if k < 2 else (-1) ** (k + 1)})", "ease-in-out" if k else "linear") for k, t in enumerate(turns)], body, ' style="transform-origin:.5px 0"')


def growing(b, year, cx):
    """The crystal by day. Every tab lets it grow, each branch from the arm outward, and when it is finished it turns once around."""
    out, done = "", b.when.hops + 12 * HOP + 1
    for k, pix in enumerate(year):
        for part in range(3):
            cells = {c for c, far in pix.items() if part / 3 < far <= (part + 1) / 3 or not far and not part}
            if cells:
                out += f'<g class="t grow" style="animation-delay:{LEAD + b.when.hops + k * HOP + part * .16:.2f}s"><path fill="#fff" d="{area(cells)}"/></g>'
    return at(cx, MIDDLE, f'<g class="hang">{thread("#f4f9ff", .7)}{spin(b.tl, (0, done, done + .5, done + 1.05, done + 1.8), out + seed("#fff", "#a9c6e2"))}</g>')


def shining(b, year, cx, side, hits):
    """The crystal by night. Every tab lights what it added by day. Later the cat makes it swing and spin."""
    dim = '<g fill="#5a70ac">' + "".join(f'<path id="r{k}" d="{area(set(pix))}"/>' for k, pix in enumerate(year)) + "</g>"
    lit = "".join(f'<g class="t lit" style="animation-delay:{LEAD + b.pulls[k]:.2f}s"><use href="#r{k}" fill="{carry(hue)}"/></g>' for k, hue in enumerate(b.hues))
    flash = "".join(f'<g class="t flash" style="animation-delay:{LEAD + b.full + .2 + k * .06:.2f}s"><use href="#r{k}" fill="#fff"/></g>' for k in range(13))
    glow = b.tl.add([(0, "opacity:.15", "linear"), (b.pulls[0], "opacity:.15", "linear"), (b.full, "opacity:1", "linear")], '<circle r="88" fill="url(#cool)"/>')
    lean = lambda t, a, e="ease-in-out": (t, f"transform:rotate({-side * a}deg)", e)
    one, two = hits
    swing = [lean(0, 0, "linear"), lean(one, 0, "ease-out"), lean(one + .42, 13), lean(two, -7, "ease-out"), lean(two + .46, 17), lean(two + 1.15, -11), lean(two + 1.8, 7), lean(two + 2.4, -4), lean(two + 3, 0)]
    ice = spin(b.tl, (0, one, one + .5, two, two + .34, two + .7, two + 1.15, two + 1.7, two + 2.5), dim + lit + flash + seed("#dfeaff", "#6d8bc9"))
    body = glow + b.tl.add(swing, thread("#c9d8ff", .45) + ice, f' style="transform-origin:.5px {HANGS - MIDDLE}px"')
    # while the page of the day covers it, it is scaled to nothing: what has no size costs no browser anything
    return at(cx, MIDDLE, b.tl.add([(0, "transform:scale(0)", "step-end"), (b.when.dusk + 1.2, "transform:scale(1)", "step-end"), (b.dawn + 2.1, "transform:scale(0)", "linear")], body))


# ─────────────────────────────── on the page ──────────────────────────
def stage(b):
    """Where the crystal hangs, on which side of the cat that is, and where the sun stands. The crystal keeps clear of the sign on the busiest day, and so does the cat if it can."""
    x1, _, x2, _ = b.keep_off or (0, 0, 0, 0)
    shared = lambda a, c: max(0, min(c, x2) - max(a, x1))
    places = [(x, side) for side in (1, -1) for x in range(L + ROOM + 2, R - ROOM - 1, 2) if L + 44 <= x - side * AWAY <= R - 44]
    cx, side = min(places, key=lambda p: (20 * shared(p[0] - ROOM, p[0] + ROOM) + 2 * shared(p[0] - p[1] * AWAY - 60, p[0] - p[1] * AWAY + 60) + abs(p[0] - CX), -p[1]))
    walls = sorted([(L, L), (R, R), (cx - ROOM, cx + ROOM)] + [(x1, x2)] * bool(x2))
    room, sun_x = max((c - a, (a + c) / 2) for (_, a), (c, _) in zip(walls, walls[1:]))
    return cx, side, round(sun_x)


def low_sun():
    """A pale sun with the ring around it that ice in the air makes, and a mock sun on either side."""
    ring = disc(.5, .5, 27.4) - disc(.5, .5, 26.6)
    mock = "".join(f'<ellipse cx="{x}" cy=".5" rx="5" ry="7" fill="url(#mock)"/>' for x in (-26, 27))
    return f'<circle r="46" fill="url(#pale)"/><path fill="#fff" opacity=".5" d="{area(ring)}"/>{mock}{draw(paint({c: "#ffe9b8" for c in disc(0, 0, 9.5)}, disc(-.5, -.5, 7.8), "#fff8e0"))}'


# ─────────────────────────────── on the glass ─────────────────────────
def free(shape, x, y):
    """Whether frost may grow here: not in front of the book, or of anything else that is there to be read."""
    wide = shape.half(min(max(y, HINGE), shape.edge)) + 8
    return (shape.left <= x < shape.right and shape.top <= y < shape.low - 5
            and not any(x1 <= x < x2 and y1 <= y < y2 for x1, y1, x2, y2 in ((L - wide, TOP - 8, R + wide, shape.edge + 14), *shape.taken())))


def plume(x, y, a, size, bend, rnd, spine, barbs, twig=False):
    """A feather of frost that curls more and more toward its tip, with barbs on both sides; the big ones carry three smaller ones."""
    n = round(size)
    for i in range(n):
        t = i / n
        x, y, a = x + math.cos(a), y + math.sin(a), a + bend * (.4 + 1.6 * t * t) / n
        spine.add((math.floor(x), math.floor(y)))
        if i % 3 == 1:
            reach = size * (.24 if twig else .2) * min(1, .5 + 2 * t) * (1 - t) ** .7 * (.75 + .5 * next(rnd))
            barbs |= {(math.floor(x + q * math.cos(c)), math.floor(y + q * math.sin(c))) for c in (a - .85, a + .85) for q in range(1, round(reach) + 1)}
        for where, way in ((.22, 1), (.42, -1), (.62, 1)) if not twig else ():
            if i == round(n * where):
                plume(x, y, a + way * .75, size * (.52 - .3 * t), way * 1.1, rnd, spine, barbs, True)


def frost(shape, today):
    """Frost flowers that grow from the edges of the window while the book opens, but not over the small one in the wall, which shows the weather of `today`."""
    left, top, right, low = shape.left, shape.top, shape.right, shape.low
    fans = {(left, top): ((4, 84, .25), (24, 58, .9), (46, 40, -.6), (66, 52, -.9), (86, 66, -.25)), (right, top): ((176, 88, -.25), (157, 60, -.9), (133, 42, .6), (113, 50, .9), (94, 56, .2)),
            **({(left, low - 12): ((-87, 104, .3), (-68, 66, .9), (-44, 42, .7)), (right, low - 12): ((267, 110, -.3), (249, 66, -.9), (226, 44, -.7))} if shape.bare else {})}
    out, near = "", (shape.window[0] + shape.window[2], shape.window[1])
    if today and math.dist(near, (right, top)) < 50:
        del fans[right, top]
    for (x, y), plumes in fans.items():
        rnd, spine, barbs = _rng(f"frost{x}{y}"), set(), set()
        for a, size, bend in plumes:
            plume(x, y, math.radians(a), size, bend, rnd, spine, barbs)
        spine, barbs = ({c for c in cells if free(shape, *c)} for cells in (spine, barbs - spine))
        haze = f'<circle cx="{x}" cy="{y if y == top else y - 62}" r="{98 if y == top else 64}" fill="url(#rime)"/>'
        out += f'<g class="frost" style="transform-origin:{x}px {y}px">{haze}<path fill="#dcecfa" opacity=".4" d="{area(barbs)}"/><path fill="#fff" opacity=".75" d="{area(spine)}"/></g>'
    return out


def cat(tl, draws, hits):
    """What the finger leaves on the window: a cat in one line, then its tail and whiskers, and water that runs down from it. Once it is there the cat moves."""
    one, two = hits
    def stroke(d, begin, secs, ease="ease-in-out", wide=3):
        return tl.add([(0, "opacity:0;stroke-dashoffset:100", "step-end"), (begin, "opacity:1;stroke-dashoffset:100", ease), (begin + secs, "opacity:1;stroke-dashoffset:0", "linear")], f'<path pathLength="100" d="{d}"/>', f' stroke-width="{wide}"')
    wag = [(0, "transform:rotate(0deg)", "linear")] + [(draws + 3.4 + .3 * k, f"transform:rotate({a}deg)", "ease-in-out") for k, a in enumerate((0, 9, -5, 6, 0, 0, 8, -6, 7, 0, 0, 9, -4, 0))]
    body = stroke(CAT, draws, 2) + "".join(stroke(d, draws + 2.7 + .13 * k, .1, "linear", 1.8) for k, d in enumerate(WHISKERS)) + tl.add(wag, stroke(TAIL, draws + 2, .55, "ease-out"), ' style="transform-origin:-19px 0"')
    paw = lambda t, a, e="ease-in-out", o=1: (t, f"opacity:{o};transform:rotate({a}deg)", e)
    reach = [paw(0, 60, "step-end", 0), paw(one - .75, 60), paw(one - .25, -24, "ease-in"), paw(one, 4), paw(one + .3, 16), paw(two - .25, -28, "ease-in"), paw(two, 6), paw(two + .35, 20), paw(two + 1.1, 62, "step-end"), paw(two + 1.15, 62, "linear", 0)]
    body += tl.add(reach, f'<path stroke-width="3" d="{ARM}"/>', f' opacity="0" style="transform-origin:{SHOULDER[0]}px {SHOULDER[1]}px"')
    lean = [(t, f"transform:skewX({a}deg)", e) for t, a, e in ((0, 0, "linear"), (one - .75, 0, "ease-in-out"), (one, -5, "linear"), (two + .6, -5, "ease-in-out"), (two + 1.3, 0, "linear"))]
    water = "".join(tl.add([(0, "transform:scaleY(0)", "linear"), (begin, "transform:scaleY(0)", RUNS), (end, "transform:scaleY(1)", "linear")], f'<path stroke-width="1.5" d="M{x} {y}v{far}"/>', f' style="transform-origin:0 {y}px"') for x, y, far, begin, end in drops(draws))
    return tl.add(lean, body) + water


def drops(draws):
    """Three drops that run down from the drawing: [(x, y, how far, from when, until when)]."""
    return [(x, y, far, draws + 3 + .5 * k, draws + 5.2 + .7 * k) for k, (x, y, far) in enumerate(((-12, 1.6, 17), (6, 2.4, 25), (-37, 1, 13)))]


def breath(b, x, side, breathe, draws, hits):
    """Somebody breathes on the window around this x, and a finger draws in it: (the mist, and the mask that makes the lines clear). It goes when the night does."""
    y, gone = SEAT - 46, b.dawn - .5
    place = f'transform="translate({x} {SEAT}) scale({side * TALL} {TALL})"'
    mask = (f'<mask id="drawn" maskUnits="userSpaceOnUse" x="{x - 110}" y="96" width="220" height="184"><path fill="#fff" d="M{x - 110} 96h220v184h-220z"/>'
            f'<g fill="none" stroke="#000" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="100" {place}>{cat(b.tl, draws, hits)}</g></mask>')
    puff = [(t, f"opacity:{o};transform:scale({k})", e) for t, o, k, e in ((0, 0, .3, "linear"), (breathe, 0, .3, "cubic-bezier(.15,.7,.3,1)"), (breathe + 1, 1, 1, "linear"), (gone, 1, 1, "ease-in"), (gone + 1.5, 0, .86, "linear"))]
    mist = b.tl.add(puff, "".join(f'<ellipse cx="{x + side * u}" cy="{y + v}" rx="{rx}" ry="{ry}" fill="url(#{name})"/>' for u, v, rx, ry, name in ((8, -2, 90, 76, "fog"), (-30, 18, 58, 50, "fog"), (40, -16, 58, 50, "fog"), (12, 38, 84, 36, "warm"))),
                    f' opacity="0" style="transform-origin:{x}px {y}px"')
    beads = "".join(b.tl.add([(t, f"opacity:{o};transform:translateY({z}px)", e) for t, o, z, e in ((0, 0, 0, "step-end"), (begin, 1, 0, RUNS), (end, 1, far, "linear"), (gone + .4, 1, far, "linear"), (gone + 1.2, 0, far, "linear"))],
                             f'<circle cx="{u}" cy="{v}" r="1.5" fill="#fff"/>', ' opacity="0"') for u, v, far, begin, end in drops(draws))
    # outside its time all of it is scaled to nothing as well, so that no browser works on the mask
    return b.tl.add([(0, "opacity:0;transform:scale(0)", "step-end"), (breathe, "opacity:1;transform:scale(1)", "step-end"), (gone + 1.6, "opacity:0;transform:scale(0)", "linear")], f'<g mask="url(#drawn)">{mist}</g><g {place}>{beads}</g>', ' opacity="0"'), mask


def splinters(cx, side, hits):
    """Ice that falls off the crystal when the paw hits it."""
    rnd, out = _rng("splinters"), ""
    for t in hits:
        for _ in range(9):
            x, y = cx + side * (34 * next(rnd) - 12), MIDDLE + 14 + 30 * next(rnd)
            size = 1 + (next(rnd) < .4)
            out += (f'<g class="t chip" style="--x:{side * (6 + 22 * next(rnd)):.0f}px;--y:{26 + 26 * next(rnd):.0f}px;animation-delay:{LEAD + t + .2 * next(rnd):.2f}s">'
                    f'<path fill="#eaf4ff" d="M{x:.0f} {y:.0f}h{size}v{size}h-{size}z"/></g>')
    return out


# ─────────────────────────────── the rest ─────────────────────────────
def emblems():
    """The two pictures that stand on flags: a snowflake and the face of a cat."""
    cat = {(x + 1, y + 1): {"#": "#40386a", "o": "#ffd98a", "p": "#f2a0a0"}[c] for y, row in enumerate(FACE) for x, c in enumerate(row) if c != "."}
    return {"*": glyph(FLAKE, "#fff"), "o": draw(big_first(cat))}


def puffs():
    """Two small clouds of breath, now and then."""
    cloud_ = {(x, y) for y, row in enumerate((".##.", "####", ".##.")) for x, c in enumerate(row) if c == "#"}
    return "".join(at(x, y, f'<path class="puff" style="animation-delay:{wait}s" fill="#fff" d="{area(cloud_)}"/>') for x, y, wait in ((43, 75, 3.2), (28, 78, 5)))


def defs(mask):
    mist = lambda name, color, much, *fades: f'<radialGradient id="{name}">' + "".join(f'<stop offset="{at_}" stop-color="{color}" stop-opacity="{a * much:.2f}"/>' for at_, a in ((0, 1), *fades, (1, 0))) + "</radialGradient>"
    return (light("pale", "#fff0c6", .85) + light("mock", "#ffe2b8", .95) + light("cool", "#a9c8ff", .34) + mist("fog", "#c0cfe8", .7, (.5, .9), (.78, .42)) + mist("warm", "#f4dcc6", .46, (.5, .9), (.78, .42))
            + mist("rime", "#e2effd", .42, (.5, .38)) + mask)


def css(loop, day_gone, night_gone):
    """How the pieces move. `*_gone`: seconds after which a piece is reset, unseen."""
    return (kind(loop, "grow", "opacity:0", [(.14, "opacity:1")], day_gone) + kind(loop, "lit", "opacity:0", [(.3, "opacity:1")], night_gone)
            + kind(loop, "flash", "opacity:0", [(.1, "opacity:.9"), (.7, "opacity:0")], 2)
            + kind(loop, "chip", "opacity:0;transform:translate(0,0)", [(.05, "opacity:1;transform:translate(0,0)"), (1, "opacity:0;transform:translate(var(--x),var(--y))")], 2)
            + f".hang{{transform-origin:.5px {HANGS - MIDDLE}px;animation:hang 6s ease-in-out infinite}}@keyframes hang{{0%,100%{{transform:rotate(-1deg)}}50%{{transform:rotate(1deg)}}}}"
            + ".frost{animation:frost 2.2s cubic-bezier(.2,.6,.3,1) .5s both}@keyframes frost{from{opacity:0;transform:scale(.15)}}"
            + ".puff{opacity:0;animation:puff 4s ease-out infinite}@keyframes puff{0%{opacity:0;transform:translate(0,0) scale(.4)}8%{opacity:.85}38%,100%{opacity:0;transform:translate(7px,-4px) scale(1.5)}}")


class Winter(Season):
    words = ("In winter the book stands behind a window with frost in its corners, and the year grows into a snow crystal: every technology adds four weeks to its arms, with branches as long as those weeks were busy. "
             "By night they light up one after the other, until somebody breathes on the glass and draws a cat with a finger, and the cat comes alive and plays with the crystal. ")
    day, dark, hero = DAY, DARK, HERO
    longer, visitor = 5.6, False
    flags, emblems = FLAGS, emblems()

    def tree(self, x, y, week, luck):
        rows = BARE[luck > .5]
        return {(x + a - 3, y + c - len(rows)): v for c, row in enumerate(rows) for a, v in enumerate(row) if v != "."}

    def dress(self, b):
        cx, side, sun_x = stage(b)
        year = [branches(k, much) for k, much in enumerate(busy(b.days))]
        breathe, draws = b.full + 1, b.full + 2.2                      # when the mist comes, and when the finger begins
        hits = draws + 4, draws + 5.15                                 # when the paw hits the crystal
        mist, mask = breath(b, cx - side * AWAY, side, breathe, draws, hits)
        wool = {c: YARN[v] for c, v in WOOL.items()}
        return {"day": {"sky": at(sun_x, 138, low_sun()), "front": growing(b, year, cx)}, "night": {"sky": "", "front": "".join(stars()) + shining(b, year, cx, side, hits) + splinters(cx, side, hits)},
                "air": frost(b.shape, b.today) + mist, "held": wool, "shine": draw(wool) + puffs(),
                "greeting": "HI*WINTERo", "turned": hits[0], "cheer": hits[0] + .1,
                "defs": defs(mask), "css": css(b.tl.total, b.when.dusk - b.when.hops + 1.9, b.dawn - b.pulls[0] + 2.2)}
