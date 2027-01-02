"""The pop-up book for Thất Tịch, the seventh day of the seventh lunar month, the one night of the year on which the Cowherd and the Weaver may see each other.

By day the page is a loom. The Weaver has the evening sky to weave, and every technology throws one band of it.
By night the Silver River runs between the two, and every day with a contribution is a star in it. Every technology calls a flock of crows off its roofs,
and when all thirteen have come they are a bridge. Two branches are merged, it rains softly, and the crows are bald from being walked on, as everybody in Vietnam knows.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# a city in the pink of a silk dress, in front of a sky that is being woven, and a night beside the Silver River
DAY = {"sky": ("#d5d0f0", "#efdcee", "#fdeedd"), "hills": ("#f6d8dc", "#eec3cf"), "lawn": "#f7dfcd", "page": "#fdf4e8", "rows": ("#fef2f4", "#fbdde5", "#f5c0cf", "#ea9fb7", "#d97c9e", "#ba5c85", "#90406b"), "best": "#ffc247", "hot": "#c8325f", "ink": "#5a2450", "soft": "#967a86",
       "bloom": "#f4c430", "pane": ("#6a2450", .2), "cast": ("#6a2450", .18), "mist": ("#fff4ec", .5), "trees": ("#d3e2b4", "#bdd3a0", "#a6c28e", "#8eb07e", "#769c6f", "#5f8861", "#4a7354")}
DARK = {"sky": ("#0b1236", "#232a6b", "#4f4f9e"), "hills": ("#323a86", "#293072"), "lawn": "#2a3272", "page": "#171c4a", "ink": "#fdf0f6", "soft": "#a9aede", "hot": "#ffd166", "rows": ("#6b4f9e", "#5d4590", "#4f3c81", "#423371", "#362a60", "#2a224f", "#1f1a3e"), "best": "#e6a93f",
        "bloom": "#c9a640", "trees": ("#4f6f8c", "#43607e", "#385270", "#2e4562", "#253954", "#1d2e47", "#16243a"), "rim": ("#cfdcff", .42), "pane": ("#0c1030", .38), "cast": ("#060820", .42), "mist": ("#9db4ff", .36)}
HERO = {"C": "#fff0c8", "P": "#e0608c", "Q": "#b8436e", "O": "#5a2a4c"}
FLAGS = (("#dc5f8c", "#fff6ec"), ("#fbe9d0", "#8a3560"), ("#4f5bb0", "#fff6ec"), ("#eaac3c", "#5a2a4c"))

# ─────────────────────────────── who is in it ─────────────────────────
SKIN = {"S": "#ffd2a6", "s": "#eab083", "E": "#2a1a3c", "P": "#ff9a92", "H": "#2f2448", "h": "#54447a"}
LANG = {**SKIN, "Y": "#f7dc98", "y": "#d9b265", "B": "#b4734f", "b": "#8f563e", "R": "#e2574c", "T": "#565090", "t": "#423c72"}      # the Cowherd
NU = {**SKIN, "G": "#ffd166", "W": "#fff4f8", "w": "#e6cfe4", "D": "#ff8fb0", "d": "#dd6a95"}                                         # the Weaver
HAT = ["......Y......", ".....YYY.....", "....YYYYyy...", "..YYYYYYYyy..", "YYYYYYYYYYyyy"]
LOOKS = ["...HHSSSSS...", "...HSSESES...", "...HSSESES...", "....SPSSSP...", ".....SSSS...."]
STANDS = ["....BBBBBB...", "...BBBBBBBb..", "...BBBBBBBb..", "...BBbBBbBb..", "...SBRRRRbS..", "....BBBBBb...", "....TTTTTt...", "....TT.TTt...", "....TT..Tt...", "....SS..SS...", "....SSS.SSS.."]
RUNS = (["....BBBBBB...", "...BBBBBBBBB.", "..BBBBBBBBBSS", ".SBbBBBBb....", ".S.BRRRRb....", "....BBBBBb...", "...TTTTTTt...", "..TTT..TTTt..", ".SS......tTS.", ".S........SS.", "............."],
        ["....BBBBBB...", "...BBBBBBBBB.", "...BBBBBBBBSS", "...BbBBBb....", "...SRRRRb....", "....BBBBBb...", "....TTTTTt...", "....TTTTt....", "....ttTT.....", "....S.SS.....", "......SSS...."])
HOLDS = ["....BBBBBB...", "...BBBBBBBBB.", "...BBBBBBBBSS", "...BBBBBBb...", "...SBRRRRb..."] + STANDS[5:]
HAIR = ["....HHH.HH...", "...H.HHH.H...", "...HHHGHHH...", "..HHhhhHHHH..", "..HHHHHHHHHH.", "..SSSSSHHHHH.", "..SESESSHHHH.", "..SESESSHHHH.", "..PSSSPSHHH..", "...SSSSHHHH.."]
WAITS = ["...WWDDWHHH..", "..WWWDDWWHH..", "..WWWDDWWwH..", "..SWDDDDww...", "..SDDDDDDS...", "...DDDDDDd...", "..DDDDDDDd...", "..DDDDDDDDd..", ".DDDDDDDDDd..", ".DDDDDDDDDDd.", ".dDdDDdDDdDd."]
HELD = ["...WWDDWHHH..", ".WWWWDDWWHH..", "SWWWWDDWWwH..", "....DDDDww...", "...DDDDDDS..."] + WAITS[5:]
HURRIES = (["...WWDDWHHHH.", ".WWWWDDWWHHH.", "SWWWWDDWWw.H.", "....DDDDDw...", "....DDDDDD...", "...DDDDDDDd..", "...DDDDDDDDd.", "..DDDDDDDDDDd", "..DDDDDDDDDDd", "..dD.DDdDDd..", "..SS....SS..."],
           ["...WWDDWHHH..", ".WWWWDDWWHHH.", "SWWWWDDWWwHH.", "....DDDDDw...", "....DDDDDD...", "...DDDDDDd...", "...DDDDDDDd..", "...DDDDDDDDd.", "..DDDDDDDDDd.", "..dDdDDdDDd..", "....SS.SS...."])
BUFFALO = [".........................hh..", "....................h.....hh.", "....................hh...hh..", ".....................hhhhh...", "......LLLLLLLLLLL...LLLL.....", "....LLGGGGGGGGGGGLLLGGGGGG...", "...LGGGGGGGGGGGGGGGGGGGEGGG..", "..LGGGGGGGGGGGGGGGGGGGGGGGGG.",
           "..GGGGGGGGGGGGGGGGGG.GGGGGNN.", ".gGGGGGGGGGGGGGGGGGR..GGGNNN.", ".g.GGGGGGGGGGGGGGGgR.........", ".g.GGGGGGGGGGGGGGGg..........", ".g.GGG.gg.....GGG.gg.........", ".k.GGG.gg.....GGG.gg.........", "...GG..gg.....GG..gg.........", "...GG..gg.....GG..gg.........", "...kk..kk.....kk..kk........."]
GREYS = {"G": "#77749e", "g": "#5a5780", "L": "#9a97c2", "N": "#c3a9b8", "h": "#f3e4c4", "k": "#3a3658", "E": "#1f1a38", "R": "#e2574c"}


def cowherd(k=-1):
    """He stands, with `k` 0 or 1 he takes one of the two steps that running is made of, and with 2 he holds out his hand. The middle of the pixel (0, 0) is between his feet."""
    return stamp(HAT + LOOKS + {-1: STANDS, 2: HOLDS}.get(k, RUNS[k % 2]), LANG, -6, -20)


def weaver(k=-1):
    """The same of her. She looks to the left."""
    return stamp(HAIR + {-1: WAITS, 2: HELD}.get(k, HURRIES[k % 2]), NU, -6, -20)


def buffalo():
    return stamp(BUFFALO, GREYS, -14, -16)


def sash(k):
    """The band of silk that flies around her, in two pictures."""
    pix = {}
    for i in range(50):
        u = i / 49
        x, y = 2 + 21 * u, -13 - 5 * u + (.6 + 2.6 * u) * math.sin(u * 6.6 + (math.pi if k else 0) + .4)
        for j in range(3 if u < .55 else 2):
            pix[math.floor(x), math.floor(y) + j] = ("#f2fdff", "#c4ecf8", "#93c9e6")[j]
    return pix


# ─────────────────────────────── the crows ────────────────────────────
CROW = ["...............kkk...", "..............kkkkk..", "..............kkekkbb", "..llllllllllllnkkkkb.", "lkkkkkkkkkkkkknnkk...", "kkk.kkkkkkkkkknnk....", "......kkkkkkkkn......"]
WINGS = {"up": ["..qq...........", "..qqq..........", "...qqqq........", "...qqqqq.......", "....qqqqqq.....", "....qqqqqqq....", ".....qqqqqqq..."], "down": [".....qqqqqqq...", "....qqqqqqqq...", "....qqqqqqq....", "...qqqqqq......", "...qqqqq.......", "..qqqq.........", "..qq..........."]}


def crow(wing, hue, side=1):
    """A crow in flight that looks to the right, or to the left with `side` -1, with a scarf in the colour of the technology that called it. The middle of its back is at (0, 0)."""
    ink = {**FEATHERS, "n": hue}
    pix = {**stamp(CROW, ink, -10, -3), **stamp(WINGS[wing], ink, -8, -6 if wing == "up" else 1)}
    return pix if side > 0 else {(-x, y): c for (x, y), c in pix.items()}


FEATHERS = {"k": "#25254f", "l": "#7c88cc", "e": "#fff3c4", "b": "#f2b04c", "c": "#c9832f", "q": "#4b4f98", "r": "#6a70bd", "w": "#ffffff", "p": "#171736"}
FRONT = ["......kkkkkk......", ".....kkkkkkkk.....", "....kkkkkkkkkk....", "....kwwwkkwwwk....", "....kwpwkkwpwk....", "....kkkbbbbkkk....", ".....kkkbckkk.....", "r....nnnbcnnn....r", "qrrr.nnnnnnnn.rrrq", "qqqqrrkkkkkkrrqqqq", ".qqqqqkkkkkkqqqqq.", ".q.qqqkkkkkkqqq.q.", "...q.q.kkkk.q.q...", "......kkkkkk......", "......k.kk.k......"]


def perched(hue):
    """A crow that has found its place and looks at us, wing to wing with its neighbours. The top of its head is at (0, 0)."""
    pix = stamp(FRONT, {**FEATHERS, "n": hue}, -9, 0)
    pix.update({(x, 0): "#4a4d8c" for x in range(-3, 3)} | {(-4, 1): "#4a4d8c", (3, 1): "#4a4d8c"})
    pix.update({c: mix(hue, "#1a1a40", .3) for c in ((-4, 8), (-3, 8), (2, 8), (3, 8))})
    return pix


def sitting(hue):
    """The same with its wings folded."""
    return {c: hue_ for c, hue_ in perched(hue).items() if -5 <= c[0] <= 4 and c[1] < 12} | {(-3, 12): FEATHERS["b"], (2, 12): FEATHERS["b"]}


def behind():
    """The head of one that stands between two others, a step behind."""
    pix = stamp([".....qqqqq....", "...qqqqqqqqq..", "..qqqqqqqqqqq.", "..qqqqqqqqqqq.", "..qqqqqqqqqqq.", "..qqqqqqqqqqq.", "..qqqqqqqqqqq.", "...qqqqqqqqq..", "....qqqqqqq..."], {"q": "#2c2f63"}, -7, 0)
    return paint(pix, {(x, y) for x, y in pix if (x, y - 1) not in pix}, "#4d529b")


SHUT = stamp(["kkwwkkwwkk", "kwkkwwkkwk"], {"k": "#25254f", "w": "#ffffff"}, -5, 3)             # its eyes when somebody stands on its head


def bald(k):
    """What the crows have on their heads afterwards, or rather have not: a few feathers stand on, and some need a plaster."""
    skin = {(x, y): "#ffcdb8" for x in range(-3, 3) for y in (0, 1)} | {(x, 2): "#eaa58c" for x in range(-3, 3)} | {(-2, 0): "#ffffff", (-1, 0): "#ffffff", (-2, 1): "#fff0e8", (-3, 2): "#25254f", (2, 2): "#25254f"}
    if k % 3 == 1:
        return {**skin, **{c: "#fff6dc" for c in ((0, 0), (1, 1), (1, -1), (-1, 1), (2, 0), (0, 2), (2, 2), (0, 1), (1, 0))}, (1, 0): "#e2b98a", (0, 1): "#e2b98a"}
    return {**skin, **({(0, -1): "#25254f", (1, -2): "#25254f", (1, -3): "#25254f"} if k % 3 else {(-1, -1): "#25254f", (-1, -2): "#25254f", (1, -1): "#25254f", (2, -2): "#25254f"})}


# ─────────────────────────────── by night ─────────────────────────────
NEAR, FAR, APEX, BOW = 126, 354, 128, 18        # where the bridge begins and ends, how high its middle is, and how much lower its ends
SPAN = (FAR - NEAR) / 13


def lift(b):
    """How much higher everything of the night is on a phone, where no quote is in the sky, and the sign of the busiest day is bigger."""
    return 0 if b.shape.fastened else -16


def road(x):
    """How high the bridge is here; on the banks it is level."""
    return APEX + BOW * min(1, ((x - CX) / (CX - NEAR)) ** 2)


def shores(y):
    """The left and the right edge of the river at this height. It comes from far away, and is wider than the page when it reaches the city."""
    t = (y - TOP) / 74
    middle, half = CX + 30 * max(0, 1 - t) ** 2, 13 + 106 * t ** 1.7
    return middle - half, middle + half


def river(b):
    """The Silver River. The days with contributions are its stars, in their order from the source down to the city, and the light runs down with the water."""
    up, rnd, out = lift(b), _rng("silver"), ""
    edges = {y: shores(min(HINGE, y - up)) for y in range(TOP, HINGE)}
    for wide, top, alpha in ((1.12, TOP, .14), (.94, 88 + up, .17), (.72, 100 + up, .2), (.46, 112 + up, .2)):
        cells, a, z = set(), 0, 0
        for y in range(max(TOP, top), HINGE):
            left, right = edges[y]
            m, h = (left + right) / 2, (right - left) / 2
            if y % 2 == 0 or next(rnd) < .4:
                a, z = ((next(rnd) - .5) * h * .22 for _ in range(2))
            cells |= {(x, y) for x in range(max(L, round(m - h * wide + a)), min(R, round(m + h * wide + z)))}
        out += f'<path fill="#8ea8ff" opacity="{alpha}" d="{area(cells)}"/>'

    # how much of the river lies above each height, so that the stars lie equally close everywhere
    rows, total = [], 0
    for y in range(max(TOP + 2, 92 + up), HINGE - 2):
        total += min(R - 3, edges[y][1]) - max(L + 3, edges[y][0])
        rows.append((total, y))
    def place(s):
        y = next(y for t, y in rows if t >= s * total)
        left, right = max(L + 3, edges[y][0] + 2), min(R - 3, edges[y][1] - 2)
        return left + next(rnd) * (right - left), y
    beat = lambda y: int((math.log(edges[y][1] - edges[y][0]) * 2.1 + next(rnd) * .16) * 8) % 8
    waves, dots, arms = ([set() for _ in range(8)] for _ in range(3))
    for i in range(230):
        x, y = place((i + next(rnd)) / 230)
        n = 2 + round(next(rnd) * (2 + 9 * (y - TOP) / (HINGE - TOP)))
        waves[beat(y)] |= {(round(x) + j, y) for j in range(n) if L <= round(x) + j < R}
    counts = [n for _, n in b.days]
    some, best = sorted(n for n in counts if n), max(counts, default=0)
    grade = lambda n: sum(n > some[len(some) * q // 4] for q in (1, 2, 3))
    first = True
    for i, n in enumerate(counts):
        x, y = place((i + .5) / len(counts))
        if not n:
            continue
        x, k = round(x), beat(y)
        dots[k].add((x, y))
        if n == best and first:
            dots[k] |= disc(x + .5, y + .5, 1.6)
            arms[k] |= {(x + a, y) for a in range(-5, 6)} | {(x, y + a) for a in range(-5, 6)}
            first = False
        elif grade(n) > 1:
            arms[k] |= {(x + a, y) for a in (-1, 1)} | {(x, y + a) for a in (-1, 1)}
            if grade(n) > 2:
                arms[k] |= {(x + a, y) for a in (-2, 2)} | {(x, y + a) for a in (-2, 2)}
    for k in range(8):
        keep = lambda cells: {(x, y) for x, y in cells if L <= x < R and TOP <= y < HINGE}
        art = "".join(f'<path fill="{c}" opacity="{a}" d="{area(keep(cells))}"/>' for c, a, cells in (("#dbe4ff", .5, waves[k]), ("#e8eeff", .6, arms[k]), ("#ffffff", 1, dots[k])) if cells)
        out += f'<g class="flow" style="animation-delay:{k * .5 - 4:g}s">{art}</g>'
    return out


def bank(side):
    """A bank of clouds: flat bars with round ends, the way they are drawn on lacquer."""
    pix = {}
    for far, y, h, hue in ((44, 162, 5, "#4f59ac"), (74, 157, 6, "#6570c4"), (54, 152, 6, "#5660b4"), (66, 146, 7, "#7a86d8")):
        bar = {(x, y + j) for j in range(h) for x in range(L, L + far - round(h / 2 - math.sqrt(max(0, h * h / 4 - (j + .5 - h / 2) ** 2))))}
        paint(pix, bar, hue)
        paint(pix, {(x, y) for x, _ in bar if (x, y) in bar}, mix(hue, "#e6ecff", .45))
        paint(pix, {(x, y + h - 1) for x, _ in bar if (x, y + h - 1) in bar}, mix(hue, "#20285e", .25))
    return pix if side < 0 else {(L + R - 1 - x, y): c for (x, y), c in pix.items()}


def loom(b):
    """Her loom, with the cloth that she has woven by day."""
    wood, dark, pix = "#c98f5a", "#93603c", {}
    for k in range(13):
        pix.update({(x, 126 + k): b.hues[k] if (x + k) % 4 else mix(b.hues[k], "#ffffff", .4) for x in range(387, 405)})
    pix.update({(x, y): "#fff4ec" for x in range(387, 405, 2) for y in range(139, 143)})
    for x in (384, 406):
        pix.update({(x + i, y): wood if i == 0 else dark for i in (0, 1) for y in range(121, 146)})
    for y in (123, 141):
        pix.update({(x, y + j): dark if j else wood for x in range(382, 410) for j in (0, 1)})
    return pix


def crows(b):
    """The flocks. Each comes up from behind the roofs of its four weeks and becomes one span of the bridge, from the left bank to the right."""
    up, (go, met), back, front, flying = lift(b), meeting(b), "", "", ""
    for k in range(13):
        x, hue = NEAR + (k + .5) * SPAN, carry(b.hues[k])
        for j, x1 in enumerate((x, x + SPAN / 2 if k < 12 else 395)):
            y1, t, secs, x0 = road(x1) + up + 6 - 29 * (x1 > FAR), b.pulls[k] + .1 + .16 * j, 1, b.street[k] + 13 * j
            here, way = t + secs, []
            for i in range(7):
                u = 1 - (1 - i / 6) ** 1.7
                way.append((t + secs * i / 6, move((1 - u) ** 2 * x0 + 2 * u * (1 - u) * (x0 + (x1 - x0) * .15) + u * u * x1, (1 - u) ** 2 * 238 + 2 * u * (1 - u) * (y1 + 26) + u * u * y1), "linear"))
            flying += b.tl.show([(t, here)], b.tl.add([(0, way[0][1], "linear")] + way, flip(*(draw(big_first(crow(wing, hue, 1 if x1 <= CX else -1))) for wing in ("up", "down")), .3)))
            place = lambda body: b.tl.show([(here, b.tl.total)], at(round(x1), round(road(x1)) + up + j, body), 1)
            if x1 > FAR:
                front += b.tl.show([(here, b.tl.total)], at(395, 110 + up, draw(big_first(outline(sitting(hue), "#5f69b8")))), 1)
                continue
            if j:
                back += place(draw(behind()))
                continue
            step = go + (met - go) * (1 - abs(k - 6) / 6.6)             # when somebody steps on its head
            dip = b.tl.add([(0, "transform:translateY(0)", "linear"), (step - .1, "transform:translateY(0)", "ease-out"), (step + .08, "transform:translateY(2.5px)", "ease-in-out"), (step + .4, f"transform:translateY({1.5 if k == 6 else 0}px)", "linear")],
                           draw(big_first(perched(hue))) + b.tl.show([(step, b.tl.total if k == 6 else step + .6)], draw(SHUT)) + b.tl.show([(step + .1, b.tl.total)], draw(bald(k))))
            front += place(f'<g class="bob" style="animation-delay:-{k * .31 % 3:.2f}s">{dip}</g>')
    return back + front + flying


def meeting(b):
    """Seconds of the night: when they begin to run, and when they are there."""
    return b.full + .3, b.full + 2.1


def couple(b):
    """The two. They wait on their banks, and when the bridge is there they run."""
    up, (go, met), out = lift(b), meeting(b), ""
    look = lambda who, k: draw(big_first(outline(who(k), "#1a2050")))
    for who, x0, x1 in ((cowherd, 115, 233), (weaver, 365, 247)):
        way, n = [(0, move(x0, road(x0) + up), "linear")], 12
        for i in range(n + 1):
            u = i / n
            x = x0 + (x1 - x0) * (u * u * (3 - 2 * u) + u) / 2
            way.append((go + (met - go) * u, move(x, road(x) + up), "linear"))
        band = flip(draw(sash(0)), draw(sash(1)), .9) if who is weaver else ""
        out += b.tl.add(way, band + b.tl.show([(0, go)], look(who, -1)) + b.tl.show([(go, met)], flip(look(who, 0), look(who, 1), .32)) + b.tl.show([(met, b.tl.total)], look(who, 2), 1))
    return out


HEART = [".rr.rr.", "rlrrrrr", "rrrrrrd", ".rrrrd.", "..rrd..", "...d..."]
OPEN = ["###..#....", "###.##....", "###.#####.", ".#...#..#.", ".#......#.", ".#......#.", ".#.....###", "###....###", "###....###", "###......."]
MERGE = ["###.......", "###.......", "###.......", ".##.......", ".#.#......", ".#..#..###", ".#...#####", "###....###", "###.......", "###......."]


def reunion(b):
    """What their meeting sends up, and how GitHub would put it."""
    up, (_, met), out = lift(b), meeting(b), ""
    for i, (x, y, late, hue) in enumerate(((240, 101, 0, "#ff6f8f"), (228, 108, .35, "#ff9db2"), (254, 106, .6, "#ff9db2"), (236, 104, 1.1, "#ff6f8f"), (246, 107, 1.5, "#ffb8c6"))):
        heart = draw(stamp(HEART, {"r": hue, "l": mix(hue, "#ffffff", .65), "d": mix(hue, "#7a1f4c", .3)}, -3, -3))
        t, side = met + .15 + late, 1 if i % 2 else -1
        out += b.tl.add([(0, f"opacity:0;{move(x, y + up)} scale(.2)", "step-end"), (t, f"opacity:1;{move(x, y + up)} scale(.2)", "cubic-bezier(.2,.8,.4,1)"), (t + .35, f"opacity:1;{move(x + side * 2, y + up - 6)} scale(1)", "linear"), (t + 1.1, f"opacity:1;{move(x + side * 5, y + up - 13)} scale(1)", "linear"), (t + 1.5, f"opacity:0;{move(x + side * 6, y + up - 17)} scale(.8)", "linear")], heart, ' opacity="0"')
    k, t, early, late = b.shape.size, met + .45, b.when.nightfall + 2.4, b.dawn - .3
    flat_, whole = f"transform:scale({k},0)", f"transform:scale({k})"
    before = b.tl.add([(0, flat_, "linear"), (early, flat_, "ease-out"), (early + .25, whole, "linear"), (t, whole, "ease-in"), (t + .14, flat_, "linear")], pill("OPEN", OPEN, "#1f883d"), ' transform="scale(0)"')
    after = b.tl.add([(0, flat_, "linear"), (t + .14, flat_, "ease-out"), (t + .32, f"transform:scale({1.14 * k:.2f})", "ease-in-out"), (t + .5, whole, "linear"), (late, whole, "ease-in"), (late + .2, flat_, "linear")], pill("MERGED", MERGE, "#8250df"), ' transform="scale(0)"')
    y, half, (x1, high, x2, _) = road(CX) + up + 34, 31 * k, b.keep_off or (0, H, 0, 0)
    free = lambda x: x + half < x1 - 4 or x - half > x2 + 6 or y - 8 * k > high + 17 * k + 10 or y + 8 * k < high - 2
    return out + at(next((x for x in (CX, CX - 50, CX + 50, CX - 75, CX + 75) if free(x)), CX), y, before + after)


def pill(word, icon, hue):
    """The state of a pull request, as everybody on GitHub knows it."""
    wide = fine_width(word) + 27
    a, z = -(wide // 2), wide - wide // 2
    cells = {(x, y) for x in range(a, z) for y in range(-7, 7) if min(x - a, z - 1 - x) + min(y + 7, 6 - y) > 1}
    return draw(paint({c: hue for c in cells}, {(x, y) for x, y in cells if (x, y - 1) not in cells}, mix(hue, "#ffffff", .35))) + glyph_at(icon, a + 6, -5) + fine(word, a + 19, -3, "#ffffff")


def glyph_at(rows, x, y):
    return at(x, y, glyph(rows, "#ffffff"))


def rain(b):
    """Mưa ngâu, the soft rain of that week. It is what the two cry when the night is over."""
    begin, rnd, out = meeting(b)[1] + 1.7, _rng("tears"), ""
    for i, (secs, hue, a, n, long) in enumerate(((1.5, "#ffffff", .85, 32, 5), (1.9, "#d5e2ff", .8, 38, 4), (2.4, "#b3c8ff", .75, 38, 3))):
        drops = {(L - 30 + int((c + next(rnd)) * (R - L + 60) / n), int(next(rnd) * 150)) for c in range(n)}
        cells = {(x, y + d + j) for x, y in drops for d in (0, -150) for j in range(long)}
        out += f'<g class="fall" style="animation-duration:{secs}s;animation-delay:-{i * .7:.1f}s"><path fill="{hue}" opacity="{a}" d="{area(cells)}"/></g>'
    falls = b.tl.add([(0, "opacity:0", "linear"), (begin, "opacity:0", "linear"), (begin + .8, "opacity:1", "linear"), (b.dawn, "opacity:1", "linear"), (b.dawn + .6, "opacity:0", "linear")], at(0, 150, out), ' opacity="0"')
    return f'<g clip-path="url(#tears)">{falls}</g>'


def label(b):
    """One of the flat clouds behind the numbers of the busiest day."""
    def bar(paper, edge):
        def shape(left, top, right, low):
            cells = {(x, y) for x in range(left, right) for y in range(top, low) if min(x - left, right - 1 - x) + min(y - top, low - 1 - y) > 1}
            return draw(paint({c: paper for c in cells}, {(x, y) for x, y in cells if (x, y - 1) not in cells}, edge))
        return shape
    return plate(b, bar("#fff8ee", "#ffffff"), bar("#232a63", "#5c68bb"), 2)


# ─────────────────────────────── by day ───────────────────────────────
DUSKY = ("#ffd596", "#ffc78f", "#ffb78c", "#ffa68c", "#fc9793", "#f48b9e", "#e883aa", "#d87db6", "#c579c0", "#b077c6", "#9b75c8", "#8773c6", "#7571c2")     # the evening from the city up
MOTIFS = (["#...#...", ".#.#.#.#", "..#...#.", "........", "#...#...", ".#.#.#.#", "..#...#."],                                                                    # a zigzag
          ["...#....", "..###...", ".##.##..", "##...##.", ".##.##..", "..###...", "...#...."],                                                                    # diamonds
          ["...#....", "...#....", "..###...", "..###...", ".#####..", ".#####..", "#######."],                                                                    # the teeth of a dog
          ["........", "..##....", "..##....", "######..", "######..", "..##....", "..##...."],                                                                    # crosses
          ["#..#..#.", ".#.#.#..", "..###...", "#######.", "..###...", ".#.#.#..", "#..#..#."],                                                                    # stars
          ["........", "..##....", ".####...", "##..##..", "#....##.", "......##", "........"],                                                                    # waves
          ["#####...", "....#...", "..#.#...", "..#.#...", "..###...", "........", "#######."],                                                                    # hooks
          ["........", "##...##.", ".##.##..", "..###...", "...#....", "........", "...#...."],                                                                    # birds
          ["..###...", ".#...#..", "#..#..#.", "#.###.#.", "#..#..#.", ".#...#..", "..###..."],                                                                    # flowers
          ["...#....", "..##....", ".###.#..", "..#.##..", ".#.###..", "..#.#...", "...#...."],                                                                    # leaves
          ["######..", "#....#..", "#.##.#..", "#.#..#..", "#.####..", "#.......", "########"],                                                                    # the endless thread
          [".##.##..", "#######.", "#######.", ".#####..", "..###...", "...#....", "........"],                                                                    # hearts
          ["#......#", "##....##", "###..###", ".######.", "..####..", "...##...", "........"])                                                                    # arrows


WOOD = "#d9a26a", "#b57a48", "#8a5838"           # lit, plain, and in the shade


def weft(b):
    """Where the cloth begins, how high one band of it is, and where the beam lies from which the threads hang."""
    return (222, 9, 89) if b.shape.fastened else (222, 10, 75)


def bar(y, high, x1=L, x2=R):
    """A piece of wood that lies across."""
    return {(x, y + j): WOOD[0 if j == 0 else 2 if j == high - 1 else 1] for x in range(x1, x2) for j in range(high)}


def shuttle(hue):
    """The little boat with the thread that flies to and fro."""
    cells = {(x, y) for x in range(-9, 10) for y in range(-2, 3) if abs(x) + 2.4 * abs(y) < 9.5}
    pix = shade(cells, WOOD[1], WOOD[0], WOOD[2], down=1)
    paint(pix, {(x, y) for x in range(-4, 5) for y in (-1, 0, 1)}, hue)
    return paint(pix, {(x, 0) for x in range(-4, 5, 2)}, mix(hue, "#ffffff", .45))


def weaving(b):
    """The loom that this day's page is. With every tab the shuttle flies across, the comb beats, and one band more of the evening is there. The Weaver rises with it on her cloud."""
    low, high, beam = weft(b)
    wide, when, secs = R - L, b.when, .46
    end, gone = when.hops + 13 * HOP, when.lights                      # it is all put back behind the page of the night
    left = not b.keep_off or b.keep_off[0] > 150                       # the side on which she sits, which is not the one with the sign
    threads = lambda x0, hue, a: f'<path fill="{hue}" opacity="{a}" d="{"".join(f"M{x} {beam + 3}h1V{HINGE}h-1z" for x in range(x0, R, 4))}"/>'
    cloth, flights, beats = "", "", [(0, move(0, low - high), "linear")]
    for k in range(13):
        ground, hue, y = DUSKY[k], b.hues[k], low - high * (k + 1)
        ink, t, side = mix(mix(hue, "#ffffff", .3), ground, .12), when.hops + k * HOP, 1 if k % 2 == left else -1
        cells = {(x, y + (high - 6) // 2 + j): ink for x in range(L, R) for j, row in enumerate(MOTIFS[k]) if row[(x - L) % 8] == "#"}
        band = f'<path fill="{ground}" d="M{L} {y}h{wide}v{high if k else HINGE - y}h-{wide}z"/><path fill="{mix(ground, "#ffffff", .45)}" d="M{L} {y}h{wide}v1h-{wide}z"/>' + draw(cells)
        slide = lambda s, body: b.tl.add([(0, f"transform:translateX({s * wide}px)", "linear"), (t, f"transform:translateX({s * wide}px)", "ease-in-out"), (t + secs, "transform:translateX(0)", "linear"), (gone, "transform:translateX(0)", "step-end"), (gone + .01, f"transform:translateX({s * wide}px)", "linear")], body)
        cloth += slide(side, f'<g clip-path="url(#sheet)">{slide(-side, band)}</g>')
        a, z = (L - 4, R + 4) if side < 0 else (R + 4, L - 4)
        flights += b.tl.show([(t, t + secs)], b.tl.add([(0, move(a, y + high // 2), "linear"), (t, move(a, y + high // 2), "ease-in-out"), (t + secs, move(z, y + high // 2), "linear")], draw(shuttle(hue))))
        beats += [(t + secs, move(0, y), "ease-in"), (t + secs + .09, move(0, y + 3), "ease-out"), (t + secs + .28, move(0, y - high * (k < 12)), "linear")]
    beats += [(gone, beats[-1][1], "step-end"), (gone + .01, beats[0][1], "linear")]
    done = f' transform="translate(0 {low - 13 * high})"'              # where they are if nothing may move
    comb = draw({**{(x, y): "#f3dcc0" for x in range(L + 4, R, 4) for y in range(-9, -4)}, **bar(-12, 3), **bar(-5, 3)})
    sheen = b.tl.add([(0, "transform:translateX(-160px)", "linear"), (end, "transform:translateX(-160px)", "ease-in-out"), (end + 1.6, f"transform:translateX({wide + 90}px)", "linear"), (gone, f"transform:translateX({wide + 90}px)", "step-end"), (gone + .01, "transform:translateX(-160px)", "linear")],
                     f'<path fill="url(#sheen)" d="M{L - 20} {HINGE}l50 -{13 * high + 12}h80l-50 {13 * high + 12}z"/>', ' transform="translate(-160 0)"')
    top = draw({**bar(beam, 4), **{(x, beam + j): hue for x in range(L + 2, R, 4) for j, hue in ((1, "#fff6ee"), (2, "#e6cfe0"))}})
    return (threads(L + 3, "#b58fb4", .35) + threads(L + 2, "#ffffff", .85) + cloth + f'<g clip-path="url(#woven)">{sheen}</g>' + top
            + b.tl.add(beats, comb, done) + f'<g clip-path="url(#sheet)">{flights}</g>' + b.tl.add(beats, at(82 if left else L + R - 82, -2, rider(left)), done))


def rider(left):
    """The Weaver on the little cloud that takes her up along the cloth, looking to the right if she sits on the left."""
    cloud_ = {c for p in ((-8, 3, 5, 3), (0, 2, 8, 4), (9, 3, 5, 3)) for c in disc(*p)}
    pix = shade(cloud_, "#fff6ee", "#ffffff", "#e9cfe0", down=1)
    return draw(outline(pix, "#c79fc0")) + draw(big_first(outline({(-x if left else x, y): c for (x, y), c in weaver().items()}, "#7a3a62")))


def crew():
    """Whoever eats chè đậu đỏ, sweet red beans, on this day will not be alone for long. The kid has a whole bowl."""
    rows = ["....rR.rr....", "..rRrrRrRrr..", ".rrRrRrrRrRr.", "wwwwwwwwwwwww", "wWWbWWbWWbWWw", ".wWbbWbbWbbw.", "..wWWWWWWWw..", "...bbbbbbb..."]
    bowl = stamp(rows, {"r": "#a8283c", "R": "#e0566a", "w": "#ffffff", "W": "#eef2ff", "b": "#5b78d6"}, 43, 76)
    return {**{c: "#c9ced8" for c in line((53, 77), (57, 70))}, (57, 69): "#eef2f8", (58, 69): "#eef2f8", (58, 70): "#eef2f8", **bowl, (43, 81): "#ffd2a6", (42, 81): "#ffd2a6", (42, 82): "#ffd2a6"}


def emblems():
    """The picture that stands on a flag: a heart."""
    rows = ["..rrr...rrr..", ".rllrr.rrrrr.", "rllrrrrrrrrrd", "rlrrrrrrrrrrd", "rrrrrrrrrrrrd", ".rrrrrrrrrrd.", "..rrrrrrrrd..", "...rrrrrrd...", "....rrrrd....", ".....rrd.....", "......d......"]
    return {"*": at(0, 1, draw(big_first(stamp(rows, {"r": "#ff6f8f", "l": "#ffd0da", "d": "#c8416a"}))))}


class ThatTich(Season):
    words = ("For Thất Tịch, the seventh day of the seventh lunar month, the page is a loom by day, on which the Weaver weaves the evening sky, one band for every technology. "
             "By night she and the Cowherd stand on the two banks of the Silver River, in which every day with a contribution is a star, and a pull request between them is open. Every technology calls a flock of crows, until they are a bridge: then the two meet, the pull request is merged, and it rains softly on the city and on thirteen crows that are bald now. ")
    day, dark, hero = DAY, DARK, HERO
    longer, visitor = 4, False
    wet = bolts = "d"                         # the night has a rain of its own
    flags, emblems = FLAGS, emblems()

    def dress(self, b):
        up = lift(b)
        banks = at(0, up, draw(big_first({**bank(-1), **bank(1)})) + draw(big_first(loom(b))) + at(88, 145, draw(outline(buffalo(), "#1a2050"))))
        return {"day": {"sky": arc("d", b.sunny, sun()) + weaving(b), "hills": "", "front": ""},
                "night": {"sky": river(b), "hills": "", "front": banks + crows(b) + couple(b) + reunion(b)}, "near": rain(b), "sign": label(b), "held": crew(),
                "greeting": "THAT*TICH*", "turned": b.full + 2.4, "cheer": b.full + 2.3, "css": CSS,
                "defs": f'<linearGradient id="sheen"><stop offset=".2" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".42"/><stop offset=".8" stop-color="#fff" stop-opacity="0"/></linearGradient><clipPath id="woven"><path d="M{L} {weft(b)[0] - 13 * weft(b)[1]}H{R}V{HINGE}H{L}z"/></clipPath><clipPath id="sheet"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath><clipPath id="tears"><path d="M{L} {150 + up}H{R}V{HINGE}L{R + b.shape.half(302):.1f} 302H{L - b.shape.half(302):.1f}L{L} {HINGE}z"/></clipPath>'}


CSS = (".flow{animation:flow 4s ease-in-out infinite}@keyframes flow{0%,100%{opacity:1}55%{opacity:.25}}"
       ".bob{animation:bob 1.5s ease-in-out infinite alternate}@keyframes bob{from{transform:translateY(-.5px)}to{transform:translateY(.8px)}}"
       ".fall{animation:fall 1.5s linear infinite}@keyframes fall{from{transform:translateY(0)}to{transform:translateY(150px)}}")
