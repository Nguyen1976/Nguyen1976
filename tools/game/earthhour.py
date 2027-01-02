"""The pop-up book for Earth Hour, when for once it is the dark that is worth looking at.

By day thirteen wind turbines rise behind the city, each as tall as its four weeks were busy. By night everything runs the other way round:
the city begins with all its lights on, and every tab that is pushed back turns off those of its four weeks. Its logo then stands in the sky
as a constellation. When the last window is dark the wall of the room is gone as well, and the stars begin to turn.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# a turquoise city with white wheels behind it, and a night without a lamp
DAY = {"sky": ("#86cbe6", "#bfe7e8", "#f2f7d6"), "hills": ("#bfe0a8", "#9dcb92"), "lawn": "#d6e6ae", "page": "#f9f6e2", "rows": ("#effaf0", "#cdeee4", "#a3dcd4", "#74c4c4", "#4ca8b0", "#348b9a", "#256e80"), "best": "#ffc53a", "hot": "#b0381c",
       "ink": "#18304a", "soft": "#6f8580", "pane": ("#1c4f63", .24), "cast": ("#16465a", .18), "mist": ("#f2fff4", .5), "trees": ("#dcea9f", "#c9df88", "#b3d174", "#9ac066", "#81ad5c", "#699752", "#528048")}
DARK = {"sky": ("#050918", "#0a1737", "#1c3c66"), "hills": ("#142b4d", "#0f2340"), "lawn": "#0e1c35", "page": "#0b1429", "ink": "#eaf2ff", "soft": "#93a9d3", "hot": "#ffd166", "rows": ("#2a4565", "#22395a", "#1b2e4b", "#15253e", "#111d32", "#0d1728", "#09111f"), "best": "#9c7838",
        "trees": ("#234a58", "#1d3f4e", "#183544", "#132c3a", "#0f2430", "#0c1d28", "#091620"), "rim": ("#9cc0ff", .3), "pane": ("#03060f", .4), "cast": ("#02040c", .45), "mist": ("#ffa860", .5)}
HERO = {"C": "#3f9d6d", "P": "#f4e3b0", "Q": "#d9c07c", "O": "#3f8fd0"}
FLAGS = (("#2f7fb5", "#fff6dc"), ("#f5e6b8", "#1f4b6b"), ("#3f9a68", "#fff6dc"))

HIGH_ROW, LOW_ROW = 106, 141                   # the middles of the two rows of constellations
TOUR, TURN = 1.6, 3.6                          # seconds from the last light to the moment when the sky begins to turn, and how long it does
SWEEP = 46                                     # how far it turns, in degrees

# every logo as stars with lines between them, in a square of 24 by 24
SHIELD, FIVE = [(3, 2), (21, 2), (19, 19), (12, 22.5), (5, 19), (3, 2)], [(15.600, 11.5), (15, 16.5), (12, 18), (9, 16.5)]
ESS = lambda x: [(x + 8, 7.5), (x + 4.5, 5), (x + 1, 8), (x + 7.5, 14.5), (x + 4.5, 20), (x, 17.5)]
LOGOS = (
    [[(2, 8), (17, 22), (22, 19.5), (22, 4.5), (17, 2), (2, 16)], [(17, 2), (17, 22)]],
    [[(12, 1), (23, 12), (12, 23), (1, 12), (12, 1)], [(8, 5), (12, 9), (12, 17)], [(12, 9), (16.5, 13)]],
    [SHIELD, [(16, 6.5), (8, 6.5), (8.7, 11.5)] + FIVE],
    [SHIELD, [(8, 6.5), (16, 6.5)] + FIVE, [(15.6, 11.5), (10, 11.5)]],
    [[(6, 3), (14, 3), (17, 7), (14, 11.5), (18.5, 16), (15, 21), (6, 21), (6, 3)], [(6, 11.5), (14, 11.5)]],
    [[(6, 11), (8, 5.5), (12, 3.5), (15, 6.5), (18, 8), (21, 7), (23, 2.5)], [(1, 21), (3, 15.5), (7, 13.5), (10, 16.5), (13, 18), (16, 17), (18, 12.5)]],
    [[(9, 5), (9, 17), (6.5, 20), (3, 17.5)], ESS(13)],
    "knot", "atom",
    [[(12, 1), (21.5, 6.5), (21.5, 17.5), (12, 23), (2.5, 17.5), (2.5, 6.5), (12, 1)], [(8.5, 16), (8.5, 8), (15.5, 16), (15.5, 8)]],
    [[(1, 5), (11, 5)], [(6, 5), (6, 20)], ESS(13.5)],
    "ring",
    [[(4, 1.5), (8.5, 6.5), (15.5, 6.5), (20, 1.5), (22, 11), (17.5, 18.5), (12, 22.5), (6.5, 18.5), (2, 11), (4, 1.5)], [(10, 16), (12, 17.5), (14, 16)], [(8, 12)], [(16, 12)]])


def figure(logo):
    """A logo as its lines, each a row of points, and the stars on them."""
    around = lambda f, n=36: [f(math.tau * i / n) for i in range(n + 1)]
    if logo == "atom":                                                 # three orbits
        tilt = lambda a, t: (12 + 11.5 * math.cos(t) * math.cos(a) - 4.3 * math.sin(t) * math.sin(a), 12 + 11.5 * math.cos(t) * math.sin(a) + 4.3 * math.sin(t) * math.cos(a))
        angles = [math.pi * k / 3 for k in range(3)]
        return [around(lambda t, a=a: tilt(a, t)) for a in angles], [(12, 12)] + [tilt(a, t) for a in angles for t in (0, math.pi)]
    if logo == "knot":                                                 # three loops, each through the next
        loop = lambda t: (12 + 3.9 * (math.sin(t) + 2 * math.sin(2 * t)), 11 + 3.9 * (math.cos(t) - 2 * math.cos(2 * t)) * -1)
        return [around(loop, 54)], [loop(math.tau * k / 6 + .52) for k in range(6)]
    if logo == "ring":
        ring = lambda t: (12 + 11 * math.sin(t), 12 - 11 * math.cos(t))
        lines = [[(8, 17.5), (8, 7), (18.3, 20.3)], [(16, 7), (16, 14)]]
        return [around(ring)] + lines, [ring(math.tau * k / 7) for k in range(7)] + [p for some in lines for p in some]
    return [some for some in logo if len(some) > 1], list(dict.fromkeys(p for some in logo for p in some))


# ─────────────────────────────── by day ───────────────────────────────
def shares(b):
    """How busy the four weeks of every tab were, from 0 to 1."""
    some = [0] * 13
    for d, n in b.days:
        some[b.part(d)] += n
    return [n / max(some) if any(some) else .4 for n in some]


def turbines(b):
    """The wind farm behind the hills. Each grows when its tab is pulled."""
    rnd, out = _rng("wind"), ""
    for k, part in enumerate(shares(b)):
        x, tall = round(b.street[k]) + .5, math.sqrt(part)
        hub, r = round(152 - 42 * tall), 9 + 6 * tall
        blade = f"M-.9 0L-1.3 {-r * .3:.1f}L-.2 {-r:.1f}H.3L.9 0z"
        tip = f"M-.55 {-r * .8:.1f}L-.2 {-r:.1f}H.3L.45 {-r * .8:.1f}z"
        wheel = "".join(f'<g transform="rotate({a})"><path fill="#fffdf4" d="{blade}"/><path fill="{b.hues[k]}" d="{tip}"/></g>' for a in (0, 120, 240))
        art = (f'<path fill="#fffdf4" d="M{x - .8} {hub}h1.6L{x + 1.6} {HINGE}h-3.200z"/><path fill="#b9cfd2" d="M{x + .1:g} {hub}h.7L{x + 1.6} {HINGE}h-1.3z"/>'
               + at(x, hub, f'<g class="whirl" style="animation-duration:{2.2 + 2.4 * r / 15:.2f}s;animation-delay:-{3 * next(rnd):.2f}s">{wheel}</g><circle r="1.500" fill="{mix(b.hues[k], "#ffffff", .25)}"/>'))
        t, low = b.when.hops + k * HOP, HINGE - hub + r + 4
        out += b.tl.add([(0, f"transform:translateY({low:.0f}px)", "linear"), (t, f"transform:translateY({low:.0f}px)", "cubic-bezier(.2,.8,.35,1)"), (t + .7, "transform:translateY(-4px)", "ease-in-out"), (t + 1, "transform:translateY(0)", "linear")], art)
    return out


# ─────────────────────────────── by night ─────────────────────────────
def places(b):
    """Where the constellations stand, as near to their own four weeks as there is room: [(x, y, scale)]."""
    x1, high, x2, _ = b.keep_off or (0, H, 0, 0)
    low = {k: b.street[k] for k in range(1, 13, 2) if not (x1 - 18 < b.street[k] < x2 + 18 and LOW_ROW + 18 > high)}      # clear of the sign on the busiest day
    out = {}
    for y, row in ((LOW_ROW, low), (HIGH_ROW, {k: b.street[k] for k in range(13) if k not in low})):
        keys, a, z = sorted(row), L + 19, R - 19
        gap = min(33, (z - a) / max(1, len(keys) - 1))
        xs = [min(z, max(a, row[k])) for k in keys]
        for i in range(1, len(xs)):
            xs[i] = max(xs[i], xs[i - 1] + gap)
        for i in reversed(range(len(xs))):
            xs[i] = min(xs[i], z if i == len(xs) - 1 else xs[i + 1] - gap)
        out.update({k: (round(x), y, min(1.25, (gap - 2) / 24)) for k, x in zip(keys, xs)})
    return [out[k] for k in range(13)]


def constellations(b):
    out = ""
    for k, (x, y, size) in enumerate(places(b)):
        rnd, hue = _rng(f"logo{k}"), carry(b.hues[k])
        lines, dots = figure(LOGOS[k])
        to = lambda p: (x + (p[0] - 12) * size, y + (p[1] - 12) * size)
        d = "".join("M" + "L".join(f"{c:.1f} {e:.1f}" for c, e in map(to, some)) for some in lines)
        glow, core = set(), set()
        for p in dots:
            c, e = (math.floor(v) for v in to(p))
            core.add((c, e))
            glow |= {(c + 1, e), (c - 1, e), (c, e + 1), (c, e - 1)} if next(rnd) < .55 else {(c + 1, e), (c, e + 1), (c + 1, e + 1)}
        when = f"{LEAD + b.pulls[k] + .3:.2f}s"
        out += (f'<path class="t trace" style="animation-delay:{when}" pathLength="1" stroke-dasharray="1" fill="none" stroke="{mix(hue, "#ffffff", .15)}" stroke-width=".7" stroke-linejoin="round" opacity="0" d="{d}"/>'
                f'<g class="t spark" style="animation-delay:{when};transform-origin:{x}px {y}px" opacity="0">{draw({**{c: mix(hue, "#ffffff", .45) for c in glow}, **{c: "#ffffff" for c in core}})}</g>')
    return out


def haze(b):
    """What the lights of the city make of the sky. Every window that goes dark takes some of it away."""
    some = [len(cells) or .01 for cells in b.lights[1:]]
    left, t = 1, b.when.nightfall + 1.5
    frames = [(0, "opacity:0", "linear"), (t, "opacity:0", "ease-in-out"), (t + .6, "opacity:1", "linear")]
    for k, n in enumerate(some):
        frames.append((b.pulls[k] + .1, f"opacity:{left:.3f}", "ease-in-out"))
        left = max(0, left - n / sum(some))
        frames.append((b.pulls[k] + .8, f"opacity:{left if k < 12 else 0:.3f}", "linear"))
    return b.tl.add(frames, f'<path fill="url(#haze)" d="M{L} {TOP}H{R}V{HINGE}H{L}z"/>', ' opacity="0"')


def clearing(b):
    """On a day with clouds the sky clears as the lights go out."""
    if not b.today or b.today[0] == "clear":
        return ""
    rnd = _rng("clearing")
    dots = {(L + 4 + int(next(rnd) * (R - L - 8)), TOP + 32 + int(next(rnd) * 84)) for _ in range(44)}
    return b.tl.add([(0, "opacity:0", "linear"), (b.pulls[0], "opacity:0", "linear"), (b.full, "opacity:1", "linear")], f'<path fill="url(#nsky)" d="M{L} {TOP}H{R}V{HINGE}H{L}z"/><path fill="#fff" opacity=".7" d="{area(dots)}"/>', ' opacity="0"')


def milky_way(b):
    """A band of stars that runs on behind the book and over the wall, in the coordinates of the whole picture."""
    (cx, cy), a = ((262, 128), -32) if b.shape.fastened else ((250, 110), -50)
    rnd, c, s = _rng("galaxy"), math.cos(math.radians(a)), math.sin(math.radians(a))
    clouds_ = "".join(f'<ellipse cx="{u}" cy="{v}" rx="{rx}" ry="{ry}" fill="url(#{name})"/>' for u, v, rx, ry, name in
                      ((0, 0, 330, 50, "milk"), (-120, 4, 90, 26, "blue"), (-20, -6, 80, 30, "rose"), (80, 5, 95, 27, "blue"), (165, -4, 85, 26, "rose"), (20, 0, 210, 15, "cream")))
    rift = "".join(f'<ellipse cx="{u}" cy="{v}" rx="{rx}" ry="{ry}" fill="url(#rift)"/>' for u, v, rx, ry in ((-95, 5, 62, 7), (-5, 2, 54, 6), (70, 6, 58, 7), (150, 2, 46, 6)))
    dust = [set(), set(), set()]
    for i in range(520):
        u, v = 660 * next(rnd) - 330, sum(next(rnd) for _ in range(4)) * 46 - 92
        v *= .35 if i % 3 else 1
        dust[i % 3].add((math.floor(cx + u * c - v * s), math.floor(cy + u * s + v * c)))
    return (f'<g transform="translate({cx} {cy}) rotate({a})">{clouds_}{rift}</g>'
            + "".join(f'<path fill="{hue}" opacity="{o}" d="{area(cells)}"/>' for cells, hue, o in zip(dust, ("#ffffff", "#ffe9cf", "#c9d8ff"), (.8, .55, .45))))


def trails(b, inside):
    """The stars beside the band, which draw circles around the one in the north while the earth turns: those on the page, or those on the wall."""
    s, rnd, out, tries = b.shape, _rng("trails" if inside else "trails on the wall"), "", 0
    px, py = 240, 128
    x1, high, x2, _ = b.keep_off or (0, H, 0, 0)
    boxes = [(x1 - 2, high - 2, x2 + 2, high + 20 * s.size), (90, 66, 390, 88) if s.fastened else (112, 8, 384, 50)]
    left, top, right, low = (L + 3, TOP + 3, R - 3, 176) if inside else (s.left, s.top, s.right, 222)
    count, want = 0, 38 if inside else 46
    while count < want and tries < 4000:
        tries += 1
        r, a = (12 + 190 * next(rnd)) if inside else (74 + 250 * next(rnd)), 360 * next(rnd)
        spots = [(px + r * math.cos(math.radians(a - SWEEP * i / 12)), py + r * math.sin(math.radians(a - SWEEP * i / 12))) for i in range(13)]
        seen = [(x, y) for x, y in spots if left < x < right and top < y < low and (inside or not (L - 5 < x < R + 5 and y > TOP - 5))]
        if len(seen) < (13 if inside else 7) or any(u1 < x < u2 and v1 < y < v2 for x, y in spots for u1, v1, u2, v2 in boxes):
            continue
        count += 1
        (ax, ay), (bx, by) = spots[0], spots[-1]
        out += (f'<path class="t orbit" style="animation-delay:{LEAD + b.full + TOUR + .5 * next(rnd):.2f}s" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" stroke="{("#ffffff", "#bcd4ff", "#ffe0b4", "#d3c4ff")[count % 4]}" '
                f'stroke-width="{.6 if inside else .7 + .5 * next(rnd):.2g}" opacity="{.18 + .16 * next(rnd) if inside else .45 + .35 * next(rnd):.2f}" d="M{ax:.1f} {ay:.1f}A{r:.1f} {r:.1f} 0 0 0 {bx:.1f} {by:.1f}"/>')
    return f'<g fill="none">{out}</g>'


# ─────────────────────────────── the crew ─────────────────────────────
def crew(b):
    """By day a paper windmill turns in the kid's hand. When the last light is out there is a candle, and the eyes of the kitten."""
    pale, none, full = "#fff6e2", "opacity:0", "opacity:1"
    pole = draw(outline({**{(47, y): "#b98a5a" for y in range(69, 82)}, (46, 81): "#ffd2a6", (45, 81): "#ffd2a6", (44, 81): "#ffd2a6"}, pale))
    sails = "".join(f'<g transform="rotate({a})"><path fill="{pale}" d="M0-1L0-8.200L7-3.500z"/><path fill="{hue}" d="M0 0V-6.500L5.200-3z"/></g>' for a, hue in zip((0, 90, 180, 270), ("#e5664a", "#f5c04a", "#3f9d6d", "#3f8fd0")))
    toy = b.tl.show([(0, b.when.dusk + 1.5), (b.dawn + 1.8, b.tl.total)], pole + at(47.5, 69.5, f'<g class="whirl" style="animation-duration:1.9s">{sails}</g><circle r="1.300" fill="{pale}"/>'), 1)
    cells = set(outline({**stamp(KITTEN, KITTEN_COLORS, 20, 77), **stamp(SITTING, HERO_COLORS, 31, 71)}))
    soft = lambda a, z, body: b.tl.add([(0, none, "linear"), (a, none, "ease-out"), (a + .6, full, "linear"), (z, full, "ease-in"), (z + .6, none, "linear")], body, ' opacity="0"')
    gloom = soft(b.full + .2, b.dawn + .8, f'<path fill="#071026" opacity=".62" d="{area(cells)}"/>')
    wax = {**{(x, y): "#fbeecb" for x in (49, 50, 51) for y in range(78, 85)}, **{(51, y): "#dcc58f" for y in range(79, 85)}, (50, 77): "#4a3a30", **{(x, 85): "#c98a3f" for x in range(46, 55)}, (55, 84): "#c98a3f"}
    flame = {**{c: "#ffb13d" for c in poly((48.5, 75), (50.5, 70), (52.5, 75), (50.5, 77.5))}, (50, 74): "#fff3c9", (50, 75): "#fff3c9", (50, 73): "#ffe08a"}
    candle = soft(b.full + .9, b.dawn + .8, f'<circle class="flick" cx="50.500" cy="75" r="26" fill="url(#candle)"/>{draw(wax)}<g class="flick" style="transform-origin:50.500px 77px">{draw(flame)}</g>')
    blink = [(0, none, "linear"), (b.full + .7, none, "step-end"), (b.full + .75, full, "step-end")]
    for t in (b.full + 2.3, b.full + 2.55, b.full + 5.1):
        blink += [(t, none, "step-end"), (t + .13, full, "step-end")]
    eyes = b.tl.add(blink + [(b.dawn + 1, none, "step-end")], '<circle cx="26.500" cy="79.500" r="3.600" fill="url(#eyes)"/><path fill="#c9ff9a" d="M25 79h1v1h-1zM27 79h1v1h-1z"/>', ' opacity="0"')
    return toy + gloom + candle + eyes


def emblems():
    """The picture that stands on a flag: the earth."""
    sea = disc(6.5, 6.5, 6.2)
    pix = {c: "#4aa3dc" for c in sea}
    paint(pix, {c for c in sea if (c[0] + 1, c[1] + 1) not in sea or (c[0], c[1] + 1) not in sea}, "#2f78b5")
    paint(pix, (poly((1, 4), (4, 1), (8, 1), (7, 4), (9, 5), (7, 8), (5, 7), (3, 8)) | poly((8, 8), (11, 7), (11, 10), (8, 11)) | {(10, 3), (11, 4)}) & sea, "#8fd16a")
    return {"*": at(0, 1, draw(big_first(pix)))}


def defs(b):
    """The gradients."""
    fade = lambda name, *stops: f'<radialGradient id="{name}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</radialGradient>"
    down = lambda name, y1, y2, *stops: f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="0" y1="{y1}" x2="0" y2="{y2}">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>"
    return (fade("milk", (0, "#9db4ff", .28), (.5, "#6f7fd6", .15), (1, "#4a5fb0", 0)) + fade("rose", (0, "#e7a0d8", .4), (1, "#a060c0", 0)) + fade("blue", (0, "#74b4ff", .38), (1, "#4070d0", 0)) + fade("cream", (0, "#fff0d6", .36), (1, "#ffe0b0", 0)) + fade("rift", (0, "#070d20", .6), (1, "#070d20", 0))
            + fade("candle", (0, "#ffd48a", .75), (.4, "#ffab4f", .26), (1, "#ff9a3f", 0)) + fade("eyes", (0, "#b6ff7a", .6), (1, "#7aff5a", 0))
            + down("haze", TOP, HINGE, (0, "#2c2740"), (.5, "#6b434b"), (1, "#b06d45")) + down("space", b.shape.top, 224, (0, "#050918"), (.6, "#0a1737"), (1, "#16305a"))
            + f'<clipPath id="sheet"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath>')


def css(loop, gone):
    """How the pieces move. `gone`: seconds after which a piece of the night is reset, unseen."""
    return (kind(loop, "trace", "opacity:0;stroke-dashoffset:1", [(.08, "opacity:.85;stroke-dashoffset:.95"), (1.1, "opacity:.85;stroke-dashoffset:0")], gone) + kind(loop, "spark", "opacity:0;transform:scale(.7)", [(.3, "opacity:1;transform:scale(1.08)"), (.6, "opacity:1;transform:scale(1)")], gone)
            + kind(loop, "orbit", "stroke-dashoffset:.985", [(TURN, "stroke-dashoffset:0")], 9)
            + ".whirl{animation:whirl 3s linear infinite}@keyframes whirl{to{transform:rotate(360deg)}}.flick{animation:flick 1.3s ease-in-out infinite alternate}@keyframes flick{0%{transform:scale(1)}30%{transform:scale(.96,1.03)}55%{transform:scale(1.02,.97)}100%{transform:scale(.98,1.04)}}")


class EarthHour(Season):
    words = ("For Earth Hour thirteen wind turbines rise behind the city by day, the taller the busier their four weeks were. Its night runs the other way round: all lights are on when it begins, every technology turns off those of its four weeks, "
             "and its logo appears in the sky as a constellation. When the last window is dark the wall of the room dissolves, the Milky Way comes out, and the stars begin to turn. ")
    day, dark, hero = DAY, DARK, HERO
    longer, linger, visitor, off, wet = 4.6, 1.3, False, True, "d"
    bolts = "d"
    flags, emblems = FLAGS, emblems()

    def dress(self, b):
        appear = lambda a, body, until=None: b.tl.add([(0, "opacity:0", "linear"), (a, "opacity:0", "ease-in-out"), (a + 1.3, "opacity:1", "linear")] + ([(until, "opacity:1", "ease-in-out"), (until + 1.2, "opacity:0", "linear")] if until else []), body, ' opacity="0"')
        galaxy = milky_way(b)
        return {"day": {"sky": arc("d", b.sunny, sun()) + turbines(b), "front": ""},
                "night": {"sky": clearing(b) + haze(b) + appear(b.full + .5, f'<g clip-path="url(#sheet)">{galaxy}</g>{trails(b, True)}'), "front": constellations(b)},
                "wall": appear(b.full + .5, f'<path d="{b.shape.room(225)}" fill="url(#space)"/><g clip-path="url(#aloof)">{galaxy}{trails(b, False)}</g>', b.dawn + .8), "shine": crew(b),
                "greeting": "EARTH*HOUR", "turned": b.full + 1.4, "cheer": b.full + 2.2, "defs": defs(b) + f'<clipPath id="aloof"><path d="{b.shape.room(224)}"/></clipPath>', "css": css(b.tl.total, b.dawn - b.pulls[0] + 2.1)}
