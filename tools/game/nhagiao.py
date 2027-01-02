"""The pop-up book for Ngày Nhà giáo, Vietnam's Teachers' Day on the twentieth of November.

By day it is an exercise book with ruled paper. The city is drawn in violet ink, and with every tab a pencil in the colour of that technology fills in the four weeks below.
By night it is the blackboard. The chalk explains every technology in one small drawing, then the duster wipes them all away, and what the teacher writes is a ten: the heart of a flower that has a petal for each of them.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

SHEET, INK, RULE, MARGIN = "#fdfcf6", "#4a37a0", "#8fa5e6", "#f08a8a"        # the paper, and what is printed and written on it
BOARD, CHALK = ("#1f4b3d", "#1d473a", "#1b4236"), "#f3f6ec"
DAY = {"sky": (SHEET,) * 3, "hills": (SHEET, SHEET), "lawn": SHEET, "page": SHEET, "ink": "#3a2a86", "soft": "#7b70b0", "hot": "#dd332e",
       "rows": tuple(mix(SHEET, "#cfc8f0", t) for t in (.5, .42, .34, .26, .18, .1, .02)), "trees": tuple(mix(SHEET, "#cfc8f0", t) for t in (.5, .42, .34, .26, .18, .1, .02)),
       "best": "#ffe45c", "rim": (INK, .9), "pane": (INK, .5), "cast": (INK, 0), "mist": (SHEET, .75)}
DARK = {"sky": BOARD, "hills": (BOARD[2], BOARD[2]), "lawn": "#1b4236", "page": "#193d32", "ink": CHALK, "soft": "#a5c6b6", "hot": "#ffd95a",
        "rows": tuple(mix("#1d473a", "#14342a", t) for t in (0, .12, .24, .36, .48, .6, .72)), "trees": tuple(mix("#1d473a", "#14342a", t) for t in (0, .12, .24, .36, .48, .6, .72)),
        "best": "#a9a34c", "rim": (CHALK, .85), "pane": (CHALK, .2), "cast": ("#000000", 0), "mist": ("#cfe6d8", .1)}
HERO = {"C": "#fdfdfd", "P": "#fdfdfd", "Q": "#2f4f9e", "O": "#e0322f"}
FLAGS = ((SHEET, INK), ("#2c6b55", CHALK))


# ─────────────────────────────── the exercise book ────────────────────
def ruled(b):
    """Ruled paper with a red margin, for the page that stands up and for the one that lies down."""
    stroke = lambda hue, wide, a, d: f'<path fill="none" stroke="{hue}" stroke-width="{wide}" opacity="{a}" d="{d}"/>'
    lines = lambda step, skip: "".join(f"M{x} {TOP}V{HINGE}" for x in range(L + step, R, step) if x % skip) + "".join(f"M{L} {y}H{R}" for y in range(HINGE - step, TOP, -step) if (HINGE - y) % skip)
    up = stroke(RULE, .5, .2, lines(4, 16)) + stroke(RULE, .6, .5, lines(16, 999)) + stroke(MARGIN, .9, .8, f"M{L + 20} {TOP}V{HINGE}")
    edge, half = b.shape.edge, b.shape.half
    at_ = lambda x, y: f"{CX + (x - CX) * (1 + half(y) / (R - CX)):.1f} {y:g}"
    rows, y, step = [], HINGE, 5
    while y + step < edge:
        y, step = y + step, step * 1.06
        rows.append(round(y, 1))
    down = stroke(RULE, .6, .42, "".join(f"M{at_(x, HINGE)}L{at_(x, edge)}" for x in range(L + 16, R, 16)) + "".join(f"M{at_(L, y)}L{at_(R, y)}" for y in rows)) + stroke(MARGIN, .9, .8, f"M{at_(L + 20, HINGE)}L{at_(L + 20, edge)}")
    return up, down


def contour(cells, hue):
    """A shape drawn with one thin line."""
    return {c: hue for c in cells if any((c[0] + a, c[1] + d) not in cells for a, d in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def crest(tops, hue, a):
    """The line along the top of a range of hills."""
    cells = set()
    for x, (one, two) in enumerate(zip(tops, tops[1:] + tops[-1:])):
        cells |= {(L + x, y) for y in range(min(one, two), max(one, two) + 1)} if one != two else {(L + x, one)}
    return f'<path fill="{hue}" opacity="{a}" d="{area({c for c in cells if (c[0] * 7 + c[1] * 13) % 31})}"/>'


def sunny():
    """The sun as children draw it."""
    pix = {c: "#ffe08a" for c in disc(0, 0, 11) if (c[0] * 2 + c[1]) % 5 < 3}
    for k in range(10):
        c, n = math.cos(k * math.pi / 5 + .2), math.sin(k * math.pi / 5 + .2)
        pix.update({p: "#f59a2c" for p in line((14 * c, 14 * n), ((20 if k % 2 else 18) * c, (20 if k % 2 else 18) * n))})
    pix.update(contour(disc(0, 0, 11), "#f59a2c"))
    return draw({**pix, **{c: "#c4602a" for c in ((-4, -3), (-4, -2), (3, -3), (3, -2), (-4, 3), (-3, 4), (-2, 5), (-1, 5), (0, 5), (1, 5), (2, 4), (3, 3))}})


def wisps():
    """Two clouds and some birds, drawn in blue."""
    out = ""
    for x, y, puffs in ((104, 112, ((0, 0, 10, 6), (-10, 3, 8, 4.4), (11, 3, 10, 4.4))), (368, 124, ((2, 0, 9, 6), (-8, 3, 9, 4), (13, 3, 7, 3.6)))):
        cells = set().union(*(disc(*p) for p in puffs))
        out += at(x, y, f'<g class="sway">{draw({**{c: SHEET for c in cells}, **{c: "#d5e6fb" for c in cells if (c[0] * 2 + c[1]) % 6 < 2}, **contour(cells, "#6f9be0")})}</g>')
    bird = stamp([".##...##.", "#..#.#..#", "....#...."], {"#": INK})
    return out + "".join(at(x, y, draw(bird)) for x, y in ((306, 108), (322, 116), (292, 119)))


# ─────────────────────────────── the pencils ──────────────────────────
def crayons(b):
    """The pencil of every tab. What would not show on white paper is drawn in graphite."""
    glow = lambda hue: sum(int(hue[i:i + 2], 16) * f for i, f in ((1, .3), (3, .59), (5, .11)))
    return ["#767c92" if glow(hue) > 235 else mix(hue, "#e0a000", .3) if glow(hue) > 195 else hue for hue in b.hues]


def pencil(hue):
    """A pencil whose lead is at (0, 0)."""
    pix, c, n = {}, math.cos(.95), -math.sin(.95)
    for x in range(-6, 46):
        for y in range(-52, 8):
            u, v = (x + .5) * c + (y + .5) * n, (y + .5) * c - (x + .5) * n
            if 0 <= u <= 50 and abs(v) <= min(3.5, .5 + u * .36):
                face = mix(hue, "#ffffff", .4) if v < -1.3 else hue if v < 1.2 else mix(hue, "#2a1a4a", .25)
                pix[x, y] = hue if u < 3.4 else "#f3d3a2" if u < 9.5 + 1.2 * math.cos(v * 2.6) else face if u < 41 else ("#d9dde8" if int(u) % 2 else "#a9afc2") if u < 45 else "#f59ab0"
    return pix


def colouring(b):
    """What the pencils leave behind: strokes in the colour of its technology on everything that can be seen of four weeks, and green ones on the trees."""
    seen, by, hues = {}, {}, crayons(b)
    for row, part in sorted(b.blocks):
        pix = b.blocks[row, part]
        seen.update({(x + a, y + d): (row, part, "e") for x, y in pix for a, d in ((-1, 0), (1, 0), (0, -1))})               # the ink line around it
        seen.update({c: (row, part, kind_) for c, kind_ in pix.items()})
    for (x, y), (row, part, kind_) in seen.items():
        if kind_ in "bv" and (2 * x + y) % 6 < 3:
            by.setdefault((row // 3, part if kind_ == "b" else 13), set()).add((x, y))
    return "".join(f'<path fill="{mix((hues + ["#5fae57"])[part], SHEET, (.5, .34, .2)[deep])}" d="{area(cells)}"/>' for (deep, part), cells in sorted(by.items()))


def sweep(b):
    """The pencils fill in the city from left to right, each while its own tab is pulled. The strokes are there as far as the pencil has come, and before the houses lie down they are gone again."""
    begin, end, first, last, mid = b.when.hops + .2, b.when.hops + .3 + 13 * HOP, 48, 452, 262
    slide = lambda s, body: b.tl.add([(0, f"transform:translateX({s * (first - last)}px)", "linear"), (begin, f"transform:translateX({s * (first - last)}px)", "linear"), (end, "transform:translateX(0)", "linear"),
                                      (b.when.dusk - .45, "transform:translateX(0)", "linear"), (b.when.dusk + .6, f"transform:translateX({s * 440}px)", "linear")], body)
    done = slide(1, f'<g clip-path="url(#done)">{slide(-1, colouring(b))}</g>')
    when = [begin - .8] + [begin + (end - begin) * (CX + ((x1 + x2) / 2 - CX) * 1.09 - first) / (last - first) for x1, x2 in zip(b.street, b.street[1:])] + [end + .7]
    out = "".join(b.tl.show([(a, z)], draw(big_first(outline(pencil(hue), "#3a2a86")))) for hue, a, z in zip(crayons(b), when, when[1:]))
    steps, away = 39, move(R + 90, -190)
    spot = lambda i: move((i % 2) * 30 - 13, 290 - (i % 2) * 58)                                     # along the slanted front of the strokes
    rub = [(0, spot(0), "linear")] + [(begin + (end - begin) * i / steps, spot(i), "ease-in-out") for i in range(steps + 1)]
    way = [(0, away, "linear"), (begin - .8, away, "cubic-bezier(.3,.6,.4,1)"), (begin, move(first, 0), "linear"), (end, move(last, 0), "cubic-bezier(.5,0,.8,.5)"), (end + .7, away, "linear")]
    return (done + b.tl.add(way, b.tl.add(rub, out), f' transform="translate({R + 90} -190)"'),
            f'<clipPath id="done"><path d="M20 130H{last + (mid - 130) / 2:g}L{last + (mid - 310) / 2:g} 310H20z"/></clipPath>')


# ─────────────────────────────── the blackboard ───────────────────────
def bend(p, q, r, s, n=10):
    """Points along a curve (Bézier) from p to s."""
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b_ + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b_, c, d in zip(p, q, r, s)) for t in (i / n for i in range(n + 1))]


def ring(x, y, rx, ry=None, turn=0, a=0, z=360, n=22):
    """Points along an ellipse, from one angle to another, which is itself turned."""
    ry, c, s = ry or rx, math.cos(math.radians(turn)), math.sin(math.radians(turn))
    pts = [(rx * math.cos(math.radians(a + (z - a) * i / n)), ry * math.sin(math.radians(a + (z - a) * i / n))) for i in range(n + 1)]
    return [(x + c * u - s * v, y + s * u + c * v) for u, v in pts]


def lessons():
    """One small drawing for every technology, each as a list of strokes: what a blackboard says about a terminal, a branch, a tag, a box in a box, a grid, the wind, a function, a circle that everything goes round in, an atom, a ring of six, shapes that have to fit, the next page, and a cat."""
    box_ = lambda x, y, w, h: [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    wave = lambda y, x: [p for k in range(2) for p in bend((x + 12 * k, y), (x + 4 + 12 * k, y - 5), (x + 8 + 12 * k, y + 5), (x + 12 + 12 * k, y), 7)]
    brace = lambda s: bend((6 * s, -11), (12 * s, -12), (6 * s, -1), (13 * s, 0), 8) + bend((13 * s, 0), (6 * s, 1), (12 * s, 12), (6 * s, 11), 8)
    return [[box_(-14, -11, 28, 22), [(-14, -5.5), (14, -5.5)], [(-9, -.5), (-5, 3), (-9, 6.5)], [(-2, 6.5), (4, 6.5)]],
            [ring(-6, 9, 3, a=-90, z=270, n=10), [(-6, 6), (-6, -6)], ring(-6, -9, 3, a=90, z=450, n=10), bend((-6, 5), (-6, 0), (7, 2), (7, -3), 9), ring(7, -6, 3, a=90, z=450, n=10)],
            [[(-7, -7), (-14, 0), (-7, 7)], [(3, -10), (-3, 10)], [(7, -7), (14, 0), (7, 7)]],
            [box_(-14, -11, 28, 22), box_(-9, -7, 18, 14), box_(-4, -3, 8, 6)],
            [box_(-14, -10, 28, 20), [(-14, -3), (14, -3)], [(-4.7, -3), (-4.7, 10)], [(4.7, -3), (4.7, 10)]],
            [wave(-7, -14), wave(0, -9), wave(7, -14)],
            [brace(-1), [(-5, 0), (5, 0)], [(1.5, -3.5), (5, 0), (1.5, 3.5)], brace(1)],
            [ring(0, 0, 11, a=-60, z=250), [(-9.5, -8), (-3.8, -10.3), (-5, -4.4)], ring(0, 0, 3, n=10)],
            [ring(0, 0, 14, 5, turn=t, n=26) for t in (0, 60, 120)] + [ring(0, 0, 1.6, n=8)],
            [[(12 * math.sin(math.pi * k / 3), -12 * math.cos(math.pi * k / 3)) for k in range(7)], [(-3.4, 5), (-3.4, -4.6), (3.4, 5), (3.4, -4.6)]],
            [box_(-14, -4, 8, 8), ring(0, 0, 4.4, a=-90, z=270, n=14), [(10, -4.6), (14.4, 4), (5.6, 4), (10, -4.6)], [(-14, 9), (14, 9)]],
            [box_(-14, -9, 9, 18), [(-2.5, 0), (4, 0)], [(1, -3), (4, 0), (1, 3)], box_(6.5, -9, 9, 18)],
            [[(-8, -4), (-9.5, -12), (-3.5, -7), (3.5, -7), (9.5, -12), (8, -4)] + ring(0, 0, 9.4, 8.6, a=-25, z=205, n=16), ring(-3.4, -1, 1, n=6), ring(3.4, -1, 1, n=6), bend((-3, 3), (-2, 5.4), (0, 5), (0, 3), 5) + bend((0, 3), (0, 5), (2, 5.4), (3, 3), 5), [(-6.5, 2), (-14, .5)], [(6.5, 2), (14, .5)]]]


def long_(pts):
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))


def trace(pts, x=0, y=0):
    return "M" + "L".join(f"{u + x:.1f} {v + y:.1f}" for u, v in pts)


def rough(d, wide):
    """Little bites out of the edge of a line, in the colour of the board."""
    return f'<path stroke="{BOARD[1]}" stroke-width="{wide * .4:.2f}" stroke-dasharray=".5 2.3 .8 1.4 .4 3.2 .6 1.9" opacity=".8" transform="translate({wide * .36:.2f} {wide * .36:.2f})" d="{d}"/>'


def stroke(b, pts, x, y, hue, t, secs, wide=1.3):
    """A line of chalk that is drawn from t on, and the bites out of it."""
    n, d = long_(pts) + 1, trace(pts, x, y)
    return b.tl.add([(0, f"stroke-dashoffset:{n:.1f}px", "linear"), (t, f"stroke-dashoffset:{n:.1f}px", "linear"), (t + secs, "stroke-dashoffset:0px", "linear")], f'<path stroke="{hue}" stroke-width="{wide}" d="{d}"/>', f' stroke-dasharray="{n:.1f}" stroke-dashoffset="{n:.1f}"'), rough(d, wide)


def busiest(b):
    """Left edge, right edge and roof of the house of the busiest day."""
    gold = [c for pix in b.blocks.values() for c, kind_ in pix.items() if kind_ == "a"]
    return (min(x for x, _ in gold), max(x for x, _ in gold) + 1, min(y for _, y in gold)) if gold else None


def places(b):
    """Where the thirteen drawings are: in two rows, of which the second leaves room for the sign on the busiest day and for the teacher, if they are as high as that."""
    rows = (109, 151) if b.shape.fastened else (88, 134)
    first, house, many = [L + 24.5 + 49.2 * i for i in range(7)], busiest(b), 6
    second = [x + 24.6 for x in first[:many]]
    if house and printed(b, 4)[1] < rows[1] + 15:
        left, right = min(printed(b, 4)[0], house[0] - 5), max(printed(b, 4)[2], house[1] + 5)
        second = [x for x in first if not left - 15 < x < right + 15]
        if len(second) < many:                                         # below the others there is not enough room, so they are spread to both sides of it
            sides = (L + 5, max(0, left - L - 5)), (right, max(0, R - 5 - right))
            n = max(range(many + 1), key=lambda n: min(wide / k for (_, wide), k in zip(sides, (n, many - n)) if k))
            second = [x + (i + .5) * wide / k for (x, wide), k in zip(sides, (n, many - n)) for i in range(k)]
    return rows, [(x, rows[0]) for x in first] + [(x, rows[1]) for x in second[:many]]


def follow(pts, x, y, t, secs):
    """Where the chalk is while it draws a line: [(time, point)]."""
    done, whole, out, many = 0, long_(pts), [(t, (x + pts[0][0], y + pts[0][1]))], max(1, round(long_(pts) / 7))
    for p, q in zip(pts, pts[1:]):
        step = math.dist(p, q)
        while len(out) <= many and whole * len(out) / many <= done + step + 1e-6:
            u = (whole * len(out) / many - done) / step if step else 0
            out.append((t + secs * len(out) / many, (x + p[0] + (q[0] - p[0]) * u, y + p[1] + (q[1] - p[1]) * u)))
        done += step
    return out


def chalk(b, way, sticks):
    """A piece of chalk that flies in, goes this way, and flies off again, always below the quote."""
    far = R + 30, 100
    frames = [(0, move(*far), "linear"), (way[0][0] - .6, move(*far), "ease-in-out")] + [(t, move(*p), "linear") for t, p in way] + [(way[-1][0] + .1, move(*way[-1][1]), "ease-in"), (way[-1][0] + .6, move(*far), "linear")]
    return '<g clip-path="url(#board)">' + b.tl.add(frames, f'<g transform="rotate(32)">{sticks}</g>', f' transform="translate({far[0]} {far[1]})"') + "</g>"


def stick(hue):
    return f'<path fill="{hue}" d="M0-9h3v9H0z"/><path fill="{mix(hue, "#1b4236", .35)}" d="M2-9h1v9H2z"/>'


def writing(b):
    """The chalk draws one lesson with every tab, and in the end the duster wipes them off, row by row."""
    rows, spots_ = places(b)
    out, way, sticks, pause = {y: "" for y in rows}, [], "", .05
    for k, (strokes, (x, y)) in enumerate(zip(lessons(), spots_)):
        hue, t = mix(carry(b.hues[k]), "#ffffff", .25), b.pulls[k] + .1
        speed, bites = (.86 - pause * (len(strokes) - 1)) / sum(map(long_, strokes)), ""
        for pts in strokes:
            secs = long_(pts) * speed
            one, bite = stroke(b, pts, x, y, hue, t, secs)
            out[y], bites = out[y] + one, bites + bite
            way += follow(pts, x, y, t, secs)
            t += secs + pause
        out[y] += b.tl.show([(b.pulls[k] + .1, b.dawn)], bites)
        sticks += b.tl.show([(b.pulls[k] - (.6 if k == 0 else 0), b.pulls[k] + LIT + (.5 if k == 12 else 0))], stick(hue))
    wide, t, body, secs = R - L + 30, b.full + .25, "", .75
    for i, y in enumerate(rows):
        a = t + i * (secs + .15)
        slide = lambda s, art: b.tl.add([(0, "transform:translateX(0)", "linear"), (a, "transform:translateX(0)", "ease-in-out"), (a + secs, f"transform:translateX({s * wide}px)", "linear")], art)
        body += slide((1, -1)[i], f'<g clip-path="url(#row{i})">{slide((-1, 1)[i], out[y])}</g>')
    return f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">{body}</g>' + chalk(b, way, sticks) + duster(b, rows, t, secs), "".join(f'<clipPath id="row{i}"><path d="M{left} {y - 20}H{right}v40H{left}z"/></clipPath>' for i, (y, left, right) in enumerate(zip(rows, (L - 8, L), (R, R + 18))))      # so that its edge is always under the duster


def duster(b, rows, t, secs):
    """The duster, striped felt with a wooden back, goes over the board twice, and leaves it a little cloudy."""
    wood = {(x, y): "#5b79c9" if y % 4 < 2 else "#f1ecdc" for x in range(16) for y in range(-16, 17) if (x, abs(y)) not in ((0, 16), (15, 16))}
    wood.update({(x, y): "#e6b985" if x < 5 else "#a5713f" if x > 10 else "#c98f55" for x in range(3, 13) for y in range(-13, 14) if (x, abs(y)) not in ((3, 13), (12, 13))})
    wood.update({(x, y): "#8a5a30" for x in (7, 8) for y in range(-8, 9)})
    wide = R - L + 30
    a, z = move(L - 22, rows[0]), move(L - 22 + wide + 8, rows[0])
    way = [(0, a, "linear"), (t - .02, a, "ease-in-out"), (t + secs, z, "ease-in-out"), (t + secs + .15, move(L - 22 + wide + 8, rows[1]), "ease-in-out"), (t + 2 * secs + .15, move(L - 22, rows[1]), "linear")]
    rnd, streaks = _rng("duster"), set()
    for _ in range(70):
        x, y, n = L + int(next(rnd) * (R - L - 60)), rows[0] - 16 + int(next(rnd) * (rows[1] - rows[0] + 32)), 14 + int(next(rnd) * 46)
        streaks |= {(x + i, y + (i > n // 2)) for i in range(n) if x + i < R and next(rnd) < .8}
    cloudy = b.tl.add([(0, "opacity:0", "linear"), (t, "opacity:0", "linear"), (t + 2 * secs, "opacity:1", "linear")], f'<path fill="{CHALK}" opacity=".07" d="{area(streaks)}"/>', ' opacity="0"')
    block = b.tl.add(way, draw(big_first(outline(wood, "#12301f"))), f' transform="translate({L - 22} {rows[0]})"')
    return f'{cloudy}<g clip-path="url(#board)">{block}</g>'


def aside(b, y):
    """The middle of the flower, which is that of the board, unless the busiest day is in the way."""
    house = busiest(b)
    if not house:
        return CX
    left, top, right, low = printed(b, 8)
    hit = lambda x: max(0, min(x + 50, right) - max(x - 50, left)) * max(0, min(y + 50, max(low, house[2])) - max(y - 50, top))
    return min((CX, CX - 84, CX + 84), key=hit)


def ten(b):
    """What the teacher writes: a ten in a ring, around which a flower opens with a petal for every technology."""
    y, t, red, green, way = 141 if b.shape.fastened else 124, b.full + 2.2, "#ff9a8c", "#b5e39a", []
    x = aside(b, y)
    out, bites = "".join(petal(b, k, x, y, t + 1.6 + k * .07) for k in range(13)), ""
    for pts, a, secs, wide in (([(-13, -7), (-7, -13), (-7, 13)], 0, .32, 2.2), (ring(6, 0, 7.4, 13, a=-100, z=262, n=24), .42, .45, 2.2), (ring(-.5, 0, 24, 23, a=-130, z=250, n=34), 1, .55, 1.5)):
        one, bite = stroke(b, pts, x, y, red, t + a, secs, wide)
        out, bites = out + one, bites + bite
        way += follow(pts, x, y, t + a, secs)
    stem = bend((x + 1, HINGE), (x - 3, y + 76), (x + 3, y + 60), (x, y + 46), 8)
    leaf = lambda s, h: bend((x, h), (x + 8 * s, h - 12), (x + 20 * s, h - 12), (x + 24 * s, h - 9), 7) + bend((x + 24 * s, h - 9), (x + 19 * s, h + 1), (x + 8 * s, h + 3), (x, h), 7)
    for pts, a, secs, wide in ((stem, 1.45, .5, 1.5), (leaf(1, y + 62), 1.95, .4, 1.3), (leaf(-1, y + 69), 2.1, .4, 1.3)):
        one, bite = stroke(b, pts, 0, 0, green, t + a, secs, wide)
        out, bites = out + one, bites + bite
    return f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">{out}{b.tl.show([(t, b.dawn + 1.7)], bites)}</g>' + chalk(b, way, stick(red))


def petal(b, k, x, y, t):
    """One petal of the flower, in the chalk of its technology."""
    hue, mid = mix(carry(b.hues[k]), "#ffffff", .2), -90 + k * 360 / 13
    p = lambda r, a: (r * math.cos(math.radians(mid + a)), r * math.sin(math.radians(mid + a)))
    d = trace(bend(p(25.5, -9), p(36, -19), p(47, -13), p(48.5, 0), 9) + bend(p(48.5, 0), p(47, 13), p(36, 19), p(25.5, 9), 9)[1:])
    veins = "".join(trace([p(27.5, a * .55), p(35, a * .9), p(r, a * .8)]) for a, r in ((-8, 42), (0, 44.5), (8, 42)))
    art = f'<path fill="{hue}" fill-opacity=".22" stroke="{hue}" stroke-width="1.3" d="{d}"/><path stroke="{hue}" stroke-width="1" opacity=".55" d="{veins}"/>{rough(d, 1.3)}'
    return at(x, y, b.tl.add([(0, "opacity:0;transform:scale(.45)", "linear"), (t, "opacity:0;transform:scale(.45)", "cubic-bezier(.3,.8,.4,1.4)"), (t + .35, "opacity:1;transform:scale(1)", "linear")], art, ' opacity="0"'))


def smudged():
    """A board that has been wiped many times."""
    arcs = "M60 118C150 84 250 150 420 96M70 196C180 150 300 214 410 160M100 90C200 120 300 70 400 120"
    return f'<g clip-path="url(#board)"><path fill="none" stroke="{CHALK}" stroke-width="17" stroke-linecap="round" opacity=".03" d="{arcs}"/></g>'


# ─────────────────────────────── the teacher ──────────────────────────
TEACHER = ["...HHHHH.....", "..HHHHHHH....", ".HHHHSSSH....", ".HHHSSESS....", ".HHHSSSSS....", ".HHHHSSM.....", ".HHH.SS......", ".HHHAAAA.....", ".HHAAAAAA....", ".HHAAAAAAAA..", "..HAAAAAAAAS.", "..HAAAAA.....", "...AAAAA.....", "...aAAAA.....",
           "...AAAAAA....", "..AAAAAAA....", "..AAAAAAAa...", "..AAAAAAAa...", "..aAAWAAAa...", "..aAAWWAAa...", "..aAAWWAAa...", "..aAAWWWAa...", "..aAAWWWAA...", "...aAWWWAA...", "...aAWWWA....", "....WWwWW....", "....WWwWW....", "....KK.KK...."]
DRESSED = {"H": "#2b1b33", "S": "#ffd2a6", "E": "#2a1a3c", "M": "#e0606a", "A": "#ff9fc0", "a": "#e0779f", "W": "#fff8ec", "w": "#dfd2d6", "K": "#8a4a62"}


def teacher(b):
    """A teacher in an áo dài folds up on the roof of the busiest day, or in front of its sign where that hides the roof, and taps with every lesson. First her stick, which goes behind the numbers, then she herself."""
    house = busiest(b)
    if not house:
        return "", ""
    left, right, roof = *house[:2], max(house[2], printed(b, 3)[3] - 1)
    side = 1 if b.keep_off[2] - right > left - b.keep_off[0] else -1                                   # towards the sign
    a, z = b.when.nightfall + 1.7, b.dawn
    rest, tap = "transform:rotate(-8deg)", f"transform:rotate({70 if roof - 21 <= b.keep_off[1] + 1 else 12}deg)"       # not across what is written on the sign
    taps = [(0, rest, "linear")]
    for t in b.pulls:
        taps += [(t, rest, "ease-in"), (t + .16, tap, "ease-out"), (t + .5, rest, "linear")]
    flat_, up = "transform:scaleY(0)", "transform:scaleY(1)"
    grow = lambda art: f'<g transform="translate({(left + right) // 2 - 6 * side} {roof}) scale({side} 1)">' + b.tl.add([(0, flat_, "linear"), (a, flat_, "cubic-bezier(.2,.8,.35,1.3)"), (a + .5, up, "linear"), (z, up, "ease-in"), (z + .3, flat_, "linear")], art) + "</g>"
    return grow(at(10, -18, b.tl.add(taps, '<path stroke="#e8c48a" d="M.5 1V-12"/>'))), grow(draw(big_first(outline(stamp(TEACHER, DRESSED, 0, -28), "#12301f"))))


# ─────────────────────────────── around it ────────────────────────────
def label(b):
    """By day the label that every exercise book has on its cover, by night a frame in chalk."""
    def named(left, top, right, low):
        return f'<path fill="#5f86d8" d="M{left + 1} {top}H{right - 1}v1h1V{low - 1}h-1v1H{left + 1}v-1h-1V{top + 1}h1z"/><path fill="#fffef8" d="M{left + 1} {top + 1}H{right - 1}V{low - 1}H{left + 1}z"/><path fill="none" stroke="#e58a8a" stroke-width=".6" d="M{left + 2.3} {top + 2.3}H{right - 2.3}V{low - 2.3}H{left + 2.3}z"/>'
    def framed(left, top, right, low):
        return f'<path fill="#183b30" stroke="{CHALK}" stroke-width=".9" stroke-opacity=".8" d="M{left + .5} {top + .5}H{right - .5}V{low - .5}H{left + .5}z"/>'
    return plate(b, named, framed, 3)


def bouquet():
    """Flowers for the teacher, in paper."""
    pix = {c: "#fbe3ec" for c in poly((44, 74), (57, 73), (50.5, 88), (47.5, 88))}
    paint(pix, {c for c in poly((51, 73), (57, 73), (50.5, 88), (49, 88)) if c in pix}, "#eec3d3")
    paint(pix, {c for c in pix if c[1] in (83, 84)}, "#e0322f")
    for x, y in ((44, 71), (57, 70), (47, 65), (54, 65)):
        pix.update({c: "#5fae57" for c in disc(x, y, 2, 1.8)})
    for x, y, hue in ((46, 69, "#ff8fb4"), (51, 66, "#ffd23f"), (55, 69, "#b58cf0"), (50.5, 71, "#ff6b6b")):
        pix.update(shade(disc(x, y, 2.9), hue, mix(hue, "#ffffff", .4), mix(hue, "#5a1a3a", .18)))
        pix.update({(math.floor(x) + a, math.floor(y)): "#fff3b0" if hue != "#ffd23f" else "#d98a1c" for a in (-1, 0)})
    return pix


def emblems():
    """The picture that stands on a flag: a flower."""
    pix = {}
    for k in range(5):
        pix.update({c: "#ff8fb4" for c in disc(6.5 + 3.6 * math.sin(k * math.pi * .4), 5.5 - 3.6 * math.cos(k * math.pi * .4), 2.7)})
    return {"*": draw(big_first({**pix, **{c: "#ffd23f" for c in disc(6.5, 5.5, 2)}}))}


CSS = ("".join(f".d{row}{{--eo:{a}}}.n{row}{{--eo:{z}}}" for row, (a, z) in enumerate(zip((.34, .42, .5, .6, .72, .84, .95), (.34, .4, .47, .55, .64, .74, .85))))
       + "@media (prefers-reduced-motion:reduce){.f1,.f2{display:none}}")             # where nothing moves the teacher is there from the beginning, instead of the flag


class NhaGiao(Season):
    words = ("For Ngày Nhà giáo, Teachers' Day, the day is an exercise book in which the city is drawn in violet ink, and every technology fills in its four weeks with a pencil of its colour. "
             "The night is a blackboard: the chalk explains every technology in a small drawing while a teacher in an áo dài taps along, the duster wipes them off, and what is left is a ten, in the middle of a flower with a petal for each of them. ")
    day, dark, hero = DAY, DARK, HERO
    evening, longer, visitor, drawn, lamps = 1.2, 4, False, True, "#ffe58a"
    flags, emblems, flown, tint = FLAGS, emblems(), "d", {"d": ("#e3e8f6", "#6a62b0", "#f6f7fc"), "n": ("#2b5d4c", "#a9c9b8", "#a9c9b8")}

    def dress(self, b):
        up, down = ruled(b)
        (far, near), (pencils, done), (board, wiped), (wand, lady) = crests(), sweep(b), writing(b), teacher(b)
        return {"day": {"far": up, "sky": arc("d", DAY, sunny()), "hills": crest(far, "#9cc79a", .8) + crest(near, "#6fae74", .9), "front": wisps()},
                "night": {"far": smudged(), "sky": "", "hills": crest(far, CHALK, .22) + crest(near, CHALK, .34), "front": board + ten(b)},
                "floor": {"day": down}, "near": pencils, "sign": label(b) + wand, "air": lady, "held": bouquet(), "over": {**{(x, y): "#e0322f" for x, y in ((35, 79), (36, 79), (37, 79), (38, 79), (37, 80), (38, 80), (38, 81), (39, 81), (39, 82))}, **{(x, y): "#fdfdfd" if x < 44 else "#ffd2a6" for x in range(41, 47) for y in (80, 81)}},
                "greeting": "ON*THAY*CO", "turned": b.full + 4.1, "cheer": b.full + 4, "defs": done + wiped + f'<clipPath id="board"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath>', "css": CSS}
