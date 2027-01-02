"""The pop-up book at Christmas.

By day the city is gingerbread under a lollipop sun, and every tab that is pulled lets icing fall on four weeks of roofs.
By night the tabs pile up a tree: every technology of the stack is one layer of it, with a string of lights in its colour.
Then Santa Claus flies past in front of the book and drops the star on the top, and it starts to snow in the room as well.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# gingerbread from pale to well baked, white icing, and a cold clear sky
DAY = {"sky": ("#8fbcd8", "#cbe0ea", "#f9e8de"), "hills": ("#dce9f1", "#c8dae7"), "firs": "#6d9fa0", "lawn": "#eaf0f3", "rows": ("#f5dcb6", "#edc99d", "#e3b482", "#d69e6a", "#c68755", "#b37345", "#9d603a"), "best": "#d8473b", "bloom": "#fff4e6",
       "hot": "#c83f33", "pane": ("#fffaf0", .62), "cast": ("#5a2f1d", .18), "mist": ("#ffffff", .5), "trees": ("#a9c6b6", "#92b6a4", "#7ba692", "#659480", "#52826f", "#41715f", "#336151")}
DARK = {"sky": ("#0d1638", "#27356f", "#7a78b0"), "hills": ("#48548f", "#3a457c"), "firs": "#1d2858", "lawn": "#39437f", "best": "#c2434c", "bloom": "#eadff0", "trees": ("#5d86a0", "#4f7792", "#426984", "#365b76", "#2b4d68", "#21405a", "#19344c")}
HERO = {"C": "#3f9274", "P": "#db4b40", "Q": "#aa342e"}
FLAGS = (("#cf4a3e", "#fff6e2"), ("#2f8068", "#fff6e2"), ("#f8ecd2", "#c23f35"))

FIRS = [["...v...", "...v...", "..vvv..", "..vvv..", ".vvvvv.", "..vvv..", ".vvvvv.", "vvvvvvv", "...k..."],
        ["...v...", "...v...", "..vvv..", "...v...", "..vvv..", ".vvvvv.", "..vvv..", ".vvvvv.", "...k..."]]
FAR_FIRS = [["..v..", "..v..", ".vvv.", ".vvv.", "vvvvv"], ["..v..", "..v..", ".vvv.", "..v..", ".vvv.", "vvvvv", ".vvv."], ["..v..", ".vvv.", "vvvvv"]]
SANTA = ["......RR..............", ".....RRRRR............", "...PPWWWWWW...........", "...PP.SSSES...........", ".KK...WWSSW...........", "KKKK.RWWWWW...........", "KKKKKRRWWWRRM.........",
         "KKKKKRRRRRRRM......G..", "GKKKKRRRRR........GGG.", "GGGGGGGGGGGGGGGGGGG.G.", ".GGOGGOGGOGGOGGGGG....", "..GGGGGGGGGGGGGGG.....", "...Y....Y.....Y.....Y.", "YYYYYYYYYYYYYYYYYYYY.."]
SANTA_COLORS = {"R": "#e04a3f", "P": "#ffffff", "W": "#fff6ea", "S": "#f5c49c", "E": "#2a2140", "K": "#b98a58", "M": "#2f6b57", "G": "#2f8068", "O": "#f2c25c", "Y": "#f2c25c"}
DEER = [[".........A..A.", ".........A.A..", "..........AA..", ".........DDD..", ".........DEDDN", ".TDDDDDDDDDD..", "..DDDDDDDDD...", "..DDDDDDDD....", "..DD....DDD...", ".D..D....D.D..", "D....D....D.D."],
        [".........A..A.", ".........A.A..", "..........AA..", ".........DDD..", ".........DEDDN", ".TDDDDDDDDDD..", "..DDDDDDDDD...", "..DDDDDDDD....", "..DDD...DD....", "...DD...DD....", "....D..D......"]]
DEER_COLORS = {"A": "#8a5a3c", "D": "#c48a5a", "E": "#2a2140", "N": "#5a3a33", "T": "#fff6ea"}
GIFT = ["..Y.Y..", "...Y...", "GGGYGGG", "GGGYGGG", "DDDYDDD", "GGGYGGG", "GGGYGGG", "GGGYGGG"]
GIFT_COLORS = {"G": "#2f8a6c", "D": "#256f58", "Y": "#f6cd6b"}
HATS = {(x, y): c for y, x, row in ((65, 30, "WW"), (66, 30, "WWRRR"), (67, 32, "RRRRRR"), (68, 33, "RRRRRRR"), (69, 34, "RRRRRRR"), (70, 33, "WWWWWWWW"), (74, 26, "RW"), (75, 25, "RRR"), (76, 24, "WWWW")) for x, c in enumerate(row, x)}
EMBLEM = ["......y......", ".....yyy.....", "......l......", ".....llr.....", "....wllrw....", ".....llr.....", "....lllrr....", "...wlllrrw...", "....lllrr....", "...llllrrr...", "..wllllrrrw..", "......k......", "......k......"]
FLAKE = ["....#....", ".#..#..#.", "..#.#.#..", "...###...", "#########", "...###...", "..#.#.#..", ".#..#..#.", "....#...."]
FLAKELET = ["...#...", ".#.#.#.", "..###..", "#######", "..###..", ".#.#.#.", "...#..."]

TIP = 104                                      # the top of the tree
ROUTE = ((-95, 74), (15, 44), (115, 52), (385, 52), (505, 8))        # the way of the sleigh: over the hat, between the flags and the quote, and off
GLOW = .22                                     # how much the lights colour the twigs around them
WIDE = 46                                      # half the width of that layer


# ─────────────────────────────── by day ───────────────────────────────
def lollipop():
    """The sun of this day, which turns slowly on its stick."""
    pix = {}
    for x, y in disc(0, 0, 12.5):
        r, a = math.hypot(x + .5, y + .5), math.atan2(y + .5, x + .5) / math.tau
        pix[x, y] = "#e2564a" if (a * 6 + r / 11) % 1 < .5 else "#fff6ea"
    return f'<path fill="#e6d5c3" d="M-1 0h2v{262 - 130}h-2z"/><path fill="#fffaf2" d="M-1 0h1v{262 - 130}h-1z"/><g class="turn">{draw(pix)}</g>'


def icing(pix):
    """What lies on everything that is open to the sky: a little cushion, and here and there a drop that runs down. The firs get only a pinch."""
    top = {(x, y) for x, y in pix if (x, y - 1) not in pix and (pix[x, y] != "v" or (x * 2 + y) % 3 == 0)}
    flat = {(x, y) for x, y in top if pix[x, y] != "v"}
    return top | {(x, y - 1) for x, y in flat if (x - 1, y) in flat and (x + 1, y) in flat} | {(x, y + 1) for x, y in flat if (x * 5 + y * 3) % 7 < 3 and (x, y + 1) in pix and ((x - 1, y) in flat or (x + 1, y) in flat)}


def roofs(blocks):
    """The icing of every block: it falls when the tab is pulled, and lies there all night."""
    day, night, hidden = {}, {}, set()
    for (row, part), pix in sorted(blocks.items(), reverse=True):      # from the front row back, because houses hide the roofs behind them
        cells = icing(pix) - hidden
        hidden |= set(pix)
        if not cells:
            continue
        day[row, part] = f'<g class="t ice" style="animation-delay:{LEAD + HOPS + part * HOP + row * .05:.2f}s"><path id="i{row}-{part}" class="s" d="{area(cells)}"/></g>'
        night[row, part] = f'<use href="#i{row}-{part}"/>'
    return {"d": day, "n": night}


def woods(name, pal):
    """The hills under snow, with a few firs on them that are hardly more than a shade."""
    out = ""
    for k, (tops, path, color) in enumerate(zip(crests(), ridges(), pal["hills"])):
        rnd, x, firs = _rng(f"woods{k}"), 6, {}
        while x < R - L - 6:
            rows = FAR_FIRS[int(next(rnd) * 3)]
            if max(tops[x - 3:x + 4]) - min(tops[x - 3:x + 4]) < 3:    # none where the slope is steep
                firs.update({(L + x + a - 2, tops[x] + b - len(rows)): c for b, row in enumerate(rows) for a, c in enumerate(row) if c != "."})
            x += 6 + int(next(rnd) * 7)
        out += f'<path fill="{mix(color, pal["firs"], .45 + .25 * k)}" d="{area(firs)}"/><path fill="{mix(color, "#ffffff", .5 if name == "d" else .22)}" d="{path}" transform="translate(0 -1)"/><path fill="{color}" d="{path}"/>'
    return out


# ─────────────────────────────── by night ─────────────────────────────
def stage(b):
    """Where the tree stands and its lowest layer ends: never behind the sign on the busiest day, where the houses are low, and just above their roofs."""
    x1, _, x2, _ = b.keep_off or (0, 0, 0, 0)
    sky = {}
    for pix in b.blocks.values():
        for x, y in pix:
            sky[x] = min(y, sky.get(x, HINGE))
    def spot(x):
        roofs_ = [sky.get(a, HINGE) for a in range(x - 30, x + 30)]
        ground = max(192, min(214, sorted(roofs_)[30] + 3))
        return 1000 * (x1 - WIDE - 4 < x < x2 + WIDE + 4) + 3 * (214 - ground) + 3 * max(0, ground - 4 - min(roofs_[24:36])) + abs(x - CX) / 3, x, ground
    return min(spot(x) for x in range(L + WIDE + 4, R - WIDE - 3, 4))[1:]


def layers(ground):
    """The tree around x = 0 as thirteen sheets of folded paper, from the top down: [(its lower edge, half its width, its pixels)]."""
    out = []
    for k in range(13):
        foot, wide, tall = round(TIP + 11 + k * (ground - TIP - 11) / 12), 6.5 + k * (WIDE - 6.5) / 12, 12 + k
        pix = {}
        for y in range(foot - tall, foot + 2):
            t = (foot - y) / tall
            half = wide * max(0, 1 - max(t, 0)) ** 1.25 + .5
            for x in range(math.floor(-half), math.ceil(half)):
                if y < foot - 1 or (abs(x + .5) - .5) % 6 in ((1, 2, 3, 4) if y == foot - 1 else (2, 3) if y == foot else ()):      # the tips of the twigs
                    pix[x, y] = "l" if x < 0 else "r"
        out.append((foot, wide, pix))
    return out


def lights(foot, wide):
    """A string of lights on one layer: the string itself, and its bulbs in two sets that take turns."""
    reach = wide - 4
    wire, n = lambda a: foot - 4 + 1.8 * (1 - (a / max(reach, 1)) ** 2), max(2, round(reach / 3.4))
    spots = [-reach + 2 * reach * j / (n - 1) for j in range(n)]
    return "M" + "L".join(f"{a:.1f} {wire(a) + .5:.1f}" for a in spots), [{(math.floor(a + i), math.floor(wire(a) + j)) for a in spots[odd::2] for i in (-.5, .5) for j in (0, 1)} for odd in (0, 1)]


def tree(b, x, ground, land):
    """The stack as a Christmas tree. A small top peeps over the roofs, and every technology pushes it up by one more layer, with lights in the colour of its tab."""
    sheets, out = layers(ground), ""
    for k, ((foot, wide, pix), hue) in reversed(list(enumerate(zip(sheets, map(carry, b.hues))))):
        left, right = ("#2f806c", "#22645c") if k % 2 else ("#2a7766", "#1f5d57")
        tips = {c for c in pix if c[1] >= foot - 2 and abs(c[0] + .5) > wide - 5}
        body = {**{c: {"l": left, "r": right}[v] for c, v in pix.items()}, **{c: "#dfe9ff" for c in tips}}
        shadow = {(a, y + j) for a, y in pix if (a, y + 1) not in pix for j in (1, 2)} & set(sheets[min(k + 1, 12)][2])
        string, bulbs = lights(foot, wide)
        glow = f'<path fill="url(#g{hue[1:]})" d="{area({c for c in pix if foot - 8 <= c[1] and c not in tips})}"/>'
        out += (f'<g class="t layer" style="transform-origin:0 {foot}px;animation-delay:{LEAD + b.pulls[k]:.2f}s"><path fill="#0b1f33" opacity=".28" d="{area(shadow)}"/>{draw(body)}{glow}'
                f'<path fill="none" stroke="{hue}" stroke-width=".7" opacity=".55" d="{string}"/>' + "".join(f'<path class="w{odd}" fill="{mix(hue, "#ffffff", .12)}" d="{area(c)}"/>' for odd, c in enumerate(bulbs) if c)
                + f'<g class="t flare" style="animation-delay:{LEAD + land + k * .07:.2f}s">{glow}<path fill="#fffdf0" d="{area(bulbs[0] | bulbs[1])}"/></g></g>')
    trunk = b.tl.add([(0, "transform:scale(.4,0)", "linear"), (b.pulls[0], "transform:scale(.4,0)", "ease-out"), (b.pulls[0] + .3, "transform:scale(.4,1)", "linear"), (b.pulls[-1], "transform:scale(1,1)", "linear")],
                     f'<path fill="#5b4038" d="M-4 {ground - 2}h8V{HINGE}h-8z"/><path fill="#47312e" d="M0 {ground - 2}h4V{HINGE}h-4z"/>', f' style="transform-origin:0 {HINGE}px"')
    low = lambda k: f"transform:translateY({sheets[-1][0] - sheets[k][0]}px)"
    grown = b.tl.add([(0, low(0), "linear")] + [f for k in range(1, 13) for f in ((b.pulls[k], low(k - 1), "cubic-bezier(.2,.8,.35,1.3)"), (b.pulls[k] + .5, low(k), "linear"))], out)

    star_ = {c: v for k in range(5) for c, v in point(k, corners(8), "#ffe38a", "#f5b93f").items()}
    high = TIP - 4 - 62                                                # how far it falls
    fall = b.tl.add([(0, f"opacity:0;transform:translateY({-high}px) scale(.5)", "step-end"), (land - .5, f"opacity:1;transform:translateY({-high}px) scale(.5)", "ease-in"), (land, "opacity:1;transform:translateY(0) scale(1)", "ease-out"),
                     (land + .14, "opacity:1;transform:translateY(-3px) scale(1.12)", "ease-in"), (land + .3, "opacity:1;transform:translateY(0) scale(1)", "linear")], draw(star_), ' opacity="0"')
    shine = b.tl.add([(0, "opacity:0;transform:scale(.2)", "linear"), (land, "opacity:0;transform:scale(.2)", "ease-out"), (land + .5, "opacity:1;transform:scale(1.25)", "ease-in-out"), (land + 1.2, "opacity:1;transform:scale(1)", "linear")],
                     '<circle r="46" fill="url(#star)"/>', ' opacity="0"')
    fold = [(0, "transform:scaleY(1)", "linear"), (b.dawn, "transform:scaleY(1)", "ease-in"), (b.dawn + .35, "transform:scaleY(0)", "linear")]
    return at(x, 0, b.tl.add(fold, trunk + grown + at(0, TIP - 4, shine + fall), f' style="transform-origin:0 {HINGE}px"'))


def paper_flake(x, y, rows):
    w = len(rows) // 2
    pix = {(a - w, b - w): "#e6ecff" for b, row in enumerate(rows) for a, c in enumerate(row) if c == "#"}
    return at(x, y, f'<g class="sway"><path fill="#c9b8ff" opacity=".35" d="M.2 {TOP - y}h.6V{-w}h-.6z"/>{draw(pix)}</g>')


def flight(b, x, land):
    """Santa Claus on his way past the book: along its upper edge, between the quote and the flags."""
    begin, secs = land - .5 - 5 * (x - 15 + 95) / 600, 5
    over = b.shape.seat(49, 76)[0] - 4                                 # where the two sit
    def height(a):
        k = max(j for j in range(len(ROUTE) - 1) if ROUTE[j][0] <= a or not j)
        (x1, y1), (x2, y2) = ROUTE[k:k + 2]
        u = (a - x1) / (x2 - x1)
        return y1 + (y2 - y1) * u * u * (3 - 2 * u)
    def pose(u):
        a = -95 + 600 * u
        tilt = math.degrees(math.atan2(height(min(a + 14, 505)) - height(max(a - 14, -95)), 28)) * .8
        return begin + secs * u, f"opacity:1;transform:translate({a:.1f}px,{height(a) + 1.2 * math.sin(u * 19):.1f}px) rotate({tilt:.1f}deg)", "linear"
    frames = [(0, "opacity:0;transform:translate(-95px,66px)", "step-end")] + [pose(k / 24) for k in range(25)]
    frames.append((begin + secs + .05, "opacity:0;transform:translate(505px,10px)", "step-end"))
    herd = "".join(f'<g class="s{(k + j) % 2}">{draw(outline(stamp(rows, DEER_COLORS | ({"N": "#ff5a48"} if k == 2 else {}), 30 + 17 * k, 2 + k % 2), "#fff6e2"))}</g>' for k in range(3) for j, rows in enumerate(DEER))
    reins = '<path fill="none" stroke="#f2c25c" stroke-width=".7" d="M13 7L40 9L57 10L74 9"/>'
    dust = "".join(f'<path class="w{k % 2}" fill="#ffe39a" opacity="{.95 - k * .075:.2f}" d="M{-4 - k * 5} {9 + (k * 5) % 7 - 3}h{2 if k < 5 else 1}v{2 if k < 5 else 1}h-{2 if k < 5 else 1}z"/>' for k in range(11))
    return b.tl.add(frames, dust + draw(outline(stamp(SANTA, SANTA_COLORS), "#fff6e2")) + herd + reins, ' opacity="0"'), begin + secs * (over + 95) / 600


def present(b, when):
    """What falls off the sleigh for the one who sits on the tabs."""
    down = lambda y, o=1: f"opacity:{o};transform:translateY({y}px)"
    return b.tl.add([(0, down(-18, 0), "step-end"), (when, down(-18), "ease-in"), (when + .35, down(0), "ease-out"), (when + .5, down(-4), "ease-in"), (when + .65, down(0), "linear"), (b.dawn + .9, down(0), "linear"), (b.dawn + 1.6, down(0, 0), "linear")],
                    draw(outline(stamp(GIFT, GIFT_COLORS, 49, 76), "#fff6e2")), ' opacity="0"')


# ─────────────────────────────── the snow ─────────────────────────────
def snowfall(name, box, sorts):
    """Snow that falls without end: every sort is a sheet of flakes, drawn twice, that slides down by its own height."""
    x1, y1, x2, y2 = box
    rnd, tall, out = _rng(name), y2 - y1, ""
    for k, (n, size, secs, faint) in enumerate(sorts):
        spots = [(x1 + int(next(rnd) * (x2 - x1)), y1 + int(next(rnd) * tall)) for _ in range(n)]
        d = "".join(f"M{x} {y + up}h{size}v{size}h-{size}z" for x, y in spots for up in (0, -tall))
        out += f'<g class="gust" style="animation-duration:{7 + 2 * k}s"><path class="fall" style="--y:{tall}px;animation-duration:{secs}s" fill="#fff" opacity="{faint}" d="{d}"/></g>'
    return out


def settled(shape):
    """Snow that stays on the frame of the book and on its tabs, which are all pulled out by then."""
    rnd, cells = _rng("settled"), set()
    for x, end, y in shape.ledges():
        cells |= {(a, y - 1) for a in range(x, end)}
        while x < end:
            n, high = 5 + int(next(rnd) * 10), next(rnd) < .6
            cells |= {(a, y - 2) for a in range(x + 1, min(end, x + n) - 1)} if high else {(a, y) for a in range(x + 2, min(end, x + n) - 2)}
            x += n
    return area(cells)


def defs(shape, hues):
    lie = shape.half(300)
    return ("".join(f'<linearGradient id="g{hue[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{hue}" stop-opacity="0"/><stop offset=".6" stop-color="{hue}" stop-opacity="{GLOW}"/><stop offset="1" stop-color="{hue}" stop-opacity="0"/></linearGradient>' for hue in sorted({carry(hue) for hue in hues})) + '<radialGradient id="star">' + "".join(f'<stop offset="{at_}" stop-color="#ffd27a" stop-opacity="{a}"/>' for at_, a in ((0, .7), (.15, .46), (.3, .28), (.5, .13), (.75, .035), (1, 0))) + "</radialGradient>"
            + f'<clipPath id="snow"><path d="M{L} {TOP}H{R}V{HINGE}L{R + lie:.1f} 300H{L - lie:.1f}L{L} {HINGE}z"/></clipPath>')


def css(loop, day_gone, night_gone, flare_gone, rows):
    """How the pieces move. `*_gone`: seconds after which a piece is reset, unseen."""
    return (kind(loop, "ice", "opacity:0;transform:translateY(-9px)", [(.3, "opacity:1;transform:translateY(0)")], day_gone)
            + kind(loop, "layer", "transform:scaleY(0)", [(.22, "transform:scaleY(1.3)"), (.4, "transform:scaleY(.93)"), (.55, "transform:scaleY(1)")], night_gone)
            + kind(loop, "flare", "opacity:0", [(.16, "opacity:1"), (1.3, "opacity:.2")], flare_gone)
            + ".s{fill:var(--s)}.day{--s:#fffdf8}" + "".join(f".n{row}{{--s:{mix(color, '#dfe6ff', .5)}}}" for row, color in enumerate(rows))
            + ".turn{animation:turn 18s linear infinite}@keyframes turn{to{transform:rotate(360deg)}}"
            + ".flurry{animation:flurry 2s linear 2.6s both}@keyframes flurry{from{opacity:0}}"
            + ".fall{animation:fall linear infinite}@keyframes fall{to{transform:translateY(var(--y))}}.gust{animation:gust ease-in-out infinite}@keyframes gust{0%,100%{transform:translateX(-4px)}50%{transform:translateX(4px)}}"
            + ".w0,.w1{animation:wink 2.4s ease-in-out infinite}.w1{animation-delay:-1.2s}@keyframes wink{0%,100%{opacity:1}50%{opacity:.5}}"
            + ".s0,.s1{animation:step .44s step-end infinite}.s1{opacity:0;animation-delay:-.22s}@keyframes step{0%{opacity:1}50%,100%{opacity:0}}")


class Noel(Season):
    wet = ""                               # it snows already
    words = ("For Christmas the city is gingerbread, and every tab that is pulled by day lets icing fall on its roofs. By night the stack becomes a Christmas tree, one layer with its own lights for every technology, "
             "Santa Claus flies past and drops the star on the top, and it snows out of the book. ")
    day, dark, hero = DAY, DARK, HERO
    longer, visitor = 3.6, False
    flags = FLAGS
    emblems = {"*": at(6.5, 7, draw(stamp(EMBLEM, {"l": "#3fa585", "r": "#2c7f69", "k": "#7a5240", "y": "#ffd166", "w": "#fff6e2"}, -6, -7)))}

    def tree(self, x, y, week, luck):
        rows = FIRS[luck > .6]
        return {(x + a - 3, y + b - len(rows)): c for b, row in enumerate(rows) for a, c in enumerate(row) if c != "."}

    def wall(self, x, y):
        return "h" if (x + y) % 8 < 4 else "a"                         # a candy cane

    def dress(self, b):
        (x, ground), land = stage(b), b.full + 1.3                     # when the star reaches the tree
        santa, passes = flight(b, x, land)
        s, more = b.shape, (b.shape.right - b.shape.left) * (b.shape.low - b.shape.top) / (W * H)
        inside = f'<g clip-path="url(#snow)"><g class="flurry">{snowfall("inside", (L - 20, TOP, R + 20, 300), ((34, 1, 27, .85), (22, 2, 19, .9)))}</g></g>'
        outside = b.tl.add([(0, "opacity:0", "linear"), (land + .2, "opacity:0", "linear"), (land + 2, "opacity:1", "linear"), (b.dawn + .4, "opacity:1", "linear"), (b.dawn + 1.5, "opacity:0", "linear")],
                           snowfall("outside", (s.left - 6, s.top, s.right + 6, s.low), ((round(46 * more), 1, 36, .8), (round(30 * more), 2, 25, .85))) + f'<path fill="#f3f6ff" d="{settled(s)}"/>', ' opacity="0"')
        sun_ = f'<g class="t darc" style="transform-origin:{CX}px 262px">{at(CX, 130, lollipop())}</g>'
        return {"day": {"sky": sun_, "hills": woods("d", b.sunny)}, "night": {"sky": "", "hills": woods("n", b.starry), "front": paper_flake(77, 100, FLAKE) + paper_flake(91, 126, FLAKELET) + paper_flake(389, 120, FLAKELET) + paper_flake(402, 98, FLAKE) + tree(b, x, ground, land)},
                "roofs": roofs(b.blocks), "air": inside + outside + santa, "held": {c: {"R": "#e04a3f", "W": "#fffaf2"}[v] for c, v in HATS.items()}, "shine": present(b, passes),
                "greeting": "MERRY*XMAS", "turned": land + .1, "cheer": land + .3,
                "defs": defs(s, b.hues), "css": css(b.tl.total, DUSK - HOPS + .7, b.dawn - LIGHTS + 2.2, b.dawn - land + 2.2, b.starry["rows"])}
