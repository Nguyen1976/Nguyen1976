"""The pop-up book for the thirtieth of April: the city takes the train.

Every four weeks of it ride on a carriage of their own, and the last four pull the others. Behind them goes by what one sees from the
Reunification Express: by day from Hà Nội to the Hải Vân pass, by night from Đà Nẵng to Sài Gòn, the faster the busier those weeks were.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# a city in the colours of the evening, which pulls through green country and into a night full of lamps
DAY = {"sky": ("#62bfe2", "#b4e3ee", "#fdf0cb"), "hills": ("#b9dfe0", "#a2d0cb"), "lawn": "#e6d3ab", "page": "#fbf2db", "rows": ("#fff0dc", "#ffdcc2", "#fbbfa9", "#ee9d97", "#d07f92", "#a4678d", "#74507e"), "best": "#ffbe3d", "hot": "#c8372d", "ink": "#2b2f5e", "soft": "#8d7f78",
       "pane": ("#4a2c5c", .24), "cast": ("#4a2c5c", .2), "mist": ("#fff3df", .45), "trees": ("#d5e8b0", "#bddb9f", "#a1c98d", "#85b581", "#6a9f76", "#52876b", "#3d6f60")}
DARK = {"sky": ("#0b1233", "#1d2459", "#56407f"), "hills": ("#2b2f68", "#252a5e"), "lawn": "#1c2049", "page": "#151a3d", "ink": "#fff2d6", "soft": "#a3a8dc", "hot": "#ffcf5c", "rows": ("#5f6bb4", "#505ca5", "#434e94", "#374182", "#2c356f", "#23295c", "#1b2049"), "best": "#e5a63f",
        "trees": ("#47709a", "#3b618d", "#30537e", "#27466f", "#1f3a60", "#182f52", "#122544"), "rim": ("#b9c6ff", .45), "pane": ("#070a22", .38), "cast": ("#04061a", .42), "mist": ("#ff9a7a", .5)}
HERO = {"C": "#2c3f86", "P": "#cfe6f5", "Q": "#9cc3e0", "O": "#c8372d", "B": "#2c3f86"}
FLAGS = (("#c8372d", "#ffd84a"), ("#f8ecd2", "#2c3f86"), ("#2f6fb5", "#fff6e2"))

GROUND = 214                                   # where the places along the line stand
FAR = 940                                      # how many pixels of the country go by in a day, and as many in a night
WIDE_, RAIL = FAR + R - L, 304                 # the length of the whole strip, and the height of the rail in front of the city


def box(x, y, w, h):
    return {(a, c) for a in range(x, x + w) for c in range(y, y + h)}


def hipped(x1, x2, y, tall, lift=3):
    """A tiled roof with corners that turn up, whose eaves are at y."""
    mid, half = (x1 + x2) / 2, (x2 - x1) / 2
    return {(x, c) for x in range(x1 - 2, x2 + 2) for c in range(y - tall - 2, y + 1)
            if c >= y - tall * min(1, 1.3 * (1 - abs(x + .5 - mid) / (half + 2))) - lift * max(0, (abs(x + .5 - mid) / half - .72) / .3) ** 2 and c <= y - lift * max(0, (abs(x + .5 - mid) / half - .72) / .3) ** 1.5}


# ─────────────────────────────── by day ───────────────────────────────
def flag_tower():
    """The flag tower of Hà Nội, without its flag."""
    stone, dark, pale = "#dcc39c", "#b4946f", "#efe0c0"
    pix = {}
    for w, y in ((34, -5), (27, -10), (20, -15)):
        pix.update({c: stone for c in box(-w // 2, y, w, 5)})
        pix.update({c: pale for c in box(-w // 2, y, w, 1)})
        pix.update({c: dark for c in box(w // 2 - 3, y + 1, 3, 4)})
    pix.update({c: stone for c in poly((-4, -15), (4, -15), (3.2, -34), (-3.2, -34))})
    pix.update({c: dark for c in poly((1.5, -15), (4, -15), (3.2, -34), (1.2, -34))})
    pix.update({(x, y): "#7d5f4a" for x in (-2,) for y in (-30, -29, -25, -24, -20, -19)})
    pix.update({c: pale for c in box(-5, -36, 10, 2)})
    pix.update({c: stone for c in box(-4, -40, 8, 4)})
    pix.update({(x, y): "#7d5f4a" for x in (-3, -1, 1) for y in (-39, -38)})
    pix.update({c: "#a8553f" for c in poly((-5, -40), (5, -40), (0, -43))})
    pix.update({(0, y): "#6f6a72" for y in range(-58, -42)})
    return pix


def banner(k):
    """Its flag in the wind, in two pictures."""
    red = {(1 + x, -58 + y + (k if x > 4 else 0) - (k if x > 9 else 0)): "#d8342b" for x in range(14) for y in range(9)}
    star_ = {(7, -56): 0, (5, -55): 0, (6, -55): 0, (7, -55): 0, (8, -55): 0, (9, -55): 0, (6, -54): 0, (7, -54): 0, (8, -54): 0, (6, -53): 0, (8, -53): 0}
    return {**red, **{(x, y + (k if x > 5 else 0)): "#ffd84a" for x, y in star_}}


def long_bien():
    """The steel bridge over the Red River."""
    steel, dark, pix = "#8fa2ad", "#6b7f8c", {}
    for i in range(4):
        x = i * 44
        top = lambda a: -13 - round(9 * abs(math.cos(math.pi * (a / 44)))**1.5)
        for a in range(45):
            pix[x + a, top(a)] = steel
            pix[x + a, top(a) + 1] = steel
            pix[x + a, -9] = dark
        for a in range(0, 45, 5):
            for c in range(top(a), -9):
                pix[x + a, c] = steel
            for p in line((x + a, -9), (x + a + 5, top(a + 5))) if a < 44 else ():
                pix.setdefault(p, "#a9b9c2")
        pix.update({c: "#c8b79c" for c in box(x - 2, -8, 5, 10)})
    pix.update({c: "#c8b79c" for c in box(174, -8, 5, 10)})
    return pix


def karsts():
    """The limestone towers of Ninh Bình, with a boat in front of them."""
    pix = {}
    for cx, w, h, hue in ((-46, 17, 40, "#8fbf9a"), (44, 20, 46, "#8fbf9a"), (-20, 20, 56, "#6fa886"), (20, 15, 36, "#6fa886"), (64, 13, 30, "#6fa886"), (-64, 12, 26, "#6fa886")):
        cells = {(x, y) for x in range(cx - w, cx + w + 1) for y in range(-h, 1) if y >= -h * max(0, 1 - ((x + .5 - cx) / w) ** 2) ** .42}
        pix.update({c: hue for c in cells})
        pix.update({(x, y): mix(hue, "#35685f", .3) for x, y in cells if x > cx + w * .35 + 2 * math.sin(y * .5)})
        pix.update({(x, y): "#dfe8d8" for x, y in cells if (x * 7 + y * 3) % 23 == 0 and (x - cx) < w * .3 and y > -h * .8 or (x * 7 + y * 3) % 23 == 3 and y % 3 == 0 and y > -h * .7})
        pix.update({(x, y): mix(hue, "#e8ffe0", .4) for x, y in cells if (x, y - 1) not in cells})
    return pix


def boat():
    """A boat with somebody in a conical hat, who rows with the feet as they do there."""
    return {**{c: "#7a5140" for c in box(-9, 2, 19, 2) | {(-10, 1), (-9, 1), (9, 1), (10, 1)}}, **{c: "#4f6f9f" for c in box(-3, -2, 4, 4)}, **{c: "#f0d9a8" for c in poly((-5, -3), (3, -3), (-1, -7))}, **{c: "#5a3d33" for c in line((1, 0), (7, 5))}}


def village():
    """A communal house under areca palms."""
    pix = {}
    for x, h in ((-44, 44), (-34, 36), (40, 46), (50, 38), (58, 30)):
        pix.update({(x, y): "#b59a78" if y % 4 else "#94795c" for y in range(-h, 0)})
        for a, b in ((-8, -2), (-7, 2), (-4, -6), (0, -8), (4, -6), (7, 2), (8, -2)):
            pix.update({c: "#5f9f5a" for c in line((x, -h), (x + a, -h + b))})
            pix.update({(c[0], c[1] + 1): "#4c8550" for c in line((x, -h), (x + a, -h + b)) if abs(c[0] - x) > 2})
    pix.update({c: "#e9cfa0" for c in box(-22, -13, 45, 13)})
    pix.update({(x, y): "#9c4f38" for x in range(-20, 22, 6) for y in range(-13, 0)})
    roof = hipped(-28, 29, -12, 17, 4)
    pix.update({c: "#c0583d" for c in roof})
    pix.update({c: "#a24631" for c in roof if (c[0] + c[1] // 2) % 4 == 0})
    pix.update({c: "#e89a62" for c in roof if (c[0], c[1] - 1) not in roof})
    return pix


def dunes():
    """The white sand of Quảng Bình, with casuarinas."""
    pix = {}
    for cx, w, h, hue in ((-30, 60, 26, "#f0dcae"), (48, 70, 34, "#f6e6c0"), (10, 46, 17, "#e6cd98")):
        cells = {(x, y) for x in range(cx - w, cx + w + 1) for y in range(-h, 1) if y >= -h * math.cos((x - cx) / w * math.pi / 2) ** 1.6}
        pix.update({c: hue for c in cells})
        pix.update({(x, y): mix(hue, "#c99f66", .35) for x, y in cells if x > cx + 3 + (y + h) * .9 and x < cx + 12 + (y + h) * 1.9})
    for x, y, h in ((-62, -6, 24), (-55, -9, 30), (-49, -12, 22)):
        pix.update({(x, c): "#8a6a50" for c in range(y - 8, y + 4)})
        pix.update({c: "#5d9a86" for c in poly((x - 5, y - 6), (x + 6, y - 6), (x + .5, y - h))})
        pix.update({c: "#4b8474" for c in poly((x + 1, y - 6), (x + 6, y - 6), (x + .5, y - h))})
    return pix


def noon_gate():
    """Ngọ Môn, the gate of the citadel of Huế."""
    wall, dark, pix = "#c98f76", "#a56d5a", {}
    pix.update({c: wall for c in box(-50, -19, 101, 19)})
    pix.update({c: dark for c in box(-50, -19, 14, 19) | box(37, -19, 14, 19)})
    pix.update({c: "#e6bd9c" for c in box(-51, -21, 103, 2)})
    for x, w, h in ((-4, 8, 14), (-17, 6, 11), (11, 6, 11), (-45, 5, 10), (41, 5, 10)):
        pix.update({(a, c): "#5e3b40" for a, c in box(x, -h, w, h) if not ((a, c) in ((x, -h), (x + w - 1, -h)))})
    for x1, x2, y, h in ((-46, -24, -21, 8), (25, 47, -21, 8), (-22, 23, -21, 10)):
        pix.update({c: "#f2d9a4" for c in box(x1 + 1, y - h, x2 - x1 - 2, h)})
        pix.update({(a, c): "#b8452f" for a in range(x1 + 1, x2 - 1, 4) for c in range(y - h, y)})
        roof = hipped(x1 - 1, x2 + 1, y - h, 6, 3)
        pix.update({c: "#e3a93c" if h > 9 else "#5fa27c" for c in roof})
        pix.update({c: mix("#e3a93c" if h > 9 else "#5fa27c", "#5a3a2a", .28) for c in roof if c[0] % 3 == 0 and (c[0], c[1] - 1) in roof})
    pix.update({c: "#f2d9a4" for c in box(-13, -42, 27, 5)})
    pix.update({(a, c): "#b8452f" for a in range(-13, 14, 4) for c in range(-42, -37)})
    roof = hipped(-16, 17, -42, 8, 3)
    pix.update({c: "#e3a93c" for c in roof})
    pix.update({c: "#b57d2e" for c in roof if c[0] % 3 == 0 and (c[0], c[1] - 1) in roof})
    return pix


def thien_mu():
    """The tower of the Thiên Mụ pagoda, in seven storeys."""
    pix = {}
    for i in range(7):
        w, y = 8 - .62 * i, -7 * i
        pix.update({c: "#eecfa8" for c in poly((-w, y), (w, y), (w - .5, y - 6), (.5 - w, y - 6))})
        pix.update({c: "#cf9f7f" for c in poly((w * .35, y), (w, y), (w - .5, y - 6), (w * .3, y - 6))})
        pix.update({c: "#8b5a4c" for c in box(-1, y - 4, 2, 3)})
        pix.update({c: "#a9705a" for c in box(-round(w) - 1, y - 7, 2 * round(w) + 2, 1)})
    pix.update({c: "#a9705a" for c in poly((-3.5, -49), (3.5, -49), (0, -53))} | {(0, -54): "#e3a93c", (0, -55): "#e3a93c"})
    return pix


def hai_van():
    """The pass between two climates: a mountain that ends in the sea, with the old gate on top and a cloud around it."""
    pix = {}
    for pts, hue in ((((-118, 1), (-96, -22), (-70, -38), (-46, -66), (-26, -74), (-4, -62), (22, -58), (48, -34), (76, -22), (104, 1)), "#6faa83"), (((-118, 1), (-88, -10), (-62, -20), (-40, -42), (-14, -40), (8, -26), (34, -22), (58, -8), (80, 1)), "#549070"), (((-90, 1), (-60, -12), (-20, -20), (14, -10), (40, 1)), "#437a62")):
        cells = poly(*pts)
        pix.update({c: hue for c in cells})
        pix.update({(x, y): mix(hue, "#dff3c8", .28) for x, y in cells if (x, y - 1) not in cells or (x, y - 2) not in cells})
        pix.update({(x, y): mix(hue, "#28574f", .2) for x, y in cells if (x * 5 + y * 11) % 37 < 3 and (x, y - 3) in cells})
    pix.update({c: "#b9785c" for c in box(-32, -82, 13, 9)})
    pix.update({c: "#5b3b3c" for c in box(-28, -79, 5, 6)})
    pix.update({c: "#d99a76" for c in box(-33, -83, 15, 2)})
    return pix


def hien_luong():
    """The bridge over the Bến Hải, where the country was cut in two: one half is painted blue and the other yellow."""
    pix = {}
    for i in range(7):
        pix.update({c: "#cdbfa6" for c in box(-51 + i * 17, -7, 2, 9)})
    for x in range(-50, 51):
        light_, dark = ("#4f97dc", "#3a78b8") if x < 0 else ("#f4c63f", "#d49f2c")
        pix.update({(x, -14): light_, (x, -8): light_, (x, -7): dark})
        a = (x + 50) % 8
        pix.update({(x, c): light_ for c in range(-13, -8) if a == 0 or x == 50})
        pix.setdefault((x, -13 + a % 5 if a < 5 else -9), dark)
        pix.setdefault((x, -9 - a % 5 if a < 5 else -13), dark)
    pix.update({c: "#d9cdb4" for c in box(-68, -4, 11, 4) | box(-66, -8, 7, 4) | box(-64, -14, 3, 6)})
    pix.update({c: "#b7a88c" for c in box(-60, -4, 3, 4) | box(-61, -8, 2, 4)})
    pix.update({(-63, y): "#8d8892" for y in range(-44, -14)})
    pix.update({c: "#d8342b" for c in box(-62, -44, 12, 8)})
    return {**pix, **{c: "#ffd84a" for c in ((-57, -42), (-58, -41), (-57, -41), (-56, -41), (-57, -40), (-58, -39), (-56, -39))}}


# ─────────────────────────────── by night ─────────────────────────────
HEAD_ROWS = ["...PP...................", "....PG.....PP...........", ".....PGG....PG..........", "......PGGPPPPGGG........", "...PP.GGGGGGGGGGGG......", "....PGGGGGWRGGGGGGGPG...", "..P.GGGGGGWWGGGGGGGGGGG.", "...PGGGGGGGGGGGDDGGGGDG.",
             "..GGGGGGGGGGGDRRRRDDDW..", "PPGGGGGGGGGGDRRRRRR.....", "..GGGGGGGGGGDRRRRRW.....", "GGGGGGGGGGGGGDDGGGGGG...", "GGGGGGGGGDDDGGGGGGG.....", "GGGGGGGDD...DDDDD.......", "GGGGGDD................."]


def dragon_bridge():
    """The Dragon Bridge of Đà Nẵng, with its head toward the sea."""
    gold, pale, dark, pix = "#f6b53a", "#ffe08a", "#b9742a", {}
    knots = ((-14, -8), (0, -17), (14, -28), (34, -34), (56, -28), (74, -15), (88, -6), (104, -7), (120, -17), (136, -24), (152, -26), (166, -27))
    def spine(x):
        i = max(k for k in range(1, len(knots) - 2) if knots[k][0] <= max(x, 0))
        (x0, a), (x1, b), (x2, c), (x3, d) = knots[i - 1:i + 3]
        t, m1, m2 = (x - x1) / (x2 - x1), (c - a) / (x2 - x0) * (x2 - x1), (d - b) / (x3 - x1) * (x2 - x1)
        return b + m1 * t + (3 * (c - b) - 2 * m1 - m2) * t * t + (2 * (b - c) + m1 + m2) * t ** 3
    for x in range(0, 151):
        y = round(spine(x))
        for c in range(y + 4, -9) if x % 5 == 0 else ():
            pix[x, c] = "#7d6f8f"
        for c in range(5):
            pix[x, y + c] = (pale, gold, gold, gold, dark)[c] if x % 4 else (pale, gold, dark, dark, dark)[c]
        if x % 8 == 3:
            pix.update({(x, y - 1): gold, (x - 1, y - 1): dark, (x - 1, y - 2): gold})
    for a, c in ((-8, -25), (-10, -20), (-9, -15)):                    # the tail
        pix.update({p: gold for p in line((0, -16), (a, c)) | line((0, -15), (a + 1, c))})
    pix.update(stamp(HEAD_ROWS, {"P": pale, "G": gold, "D": dark, "R": "#c0342c", "W": "#ffffff"}, 149, -36))
    for x in range(-14, 178):
        pix.update({(x, -9): "#9fb4d8", (x, -8): "#4d5a86", (x, -7): "#35406a"})
        if x % 6 == 0:
            pix[x, -10] = "#fff3c4"
    for x in (4, 50, 98, 146):
        pix.update({c: "#55608c" for c in box(x, -6, 6, 9)})
    return pix


def fire(k):
    """What it breathes, in two pictures."""
    outer = poly((0, 0), (12, -5 - k), (22, -3 + k), (33, -6 + 2 * k), (28, 0), (34, 3 - k), (20, 5), (10, 4 + k))
    return {**{c: "#ff7a2f" for c in outer}, **{c: "#ffc247" for c in poly((0, 0), (10, -3), (24 - 2 * k, -1 + k), (9, 3))}, **{c: "#fff3c4" for c in poly((0, 0), (7, -1.5), (14 + k, .5), (6, 1.5))}}


def covered_bridge():
    """The covered bridge of Hội An, under strings of lanterns."""
    pix = {}
    pix.update({c: "#c98d80" for c in box(-26, -11, 53, 11)})
    pix.update({(x, y): "#a46d68" for x, y in box(-26, -11, 53, 11) if (x + 3 * (y % 4 > 1)) % 7 == 0 or y == -6})
    for x in (-18, -4, 10):
        pix.update({c: "#1d2b4a" for c in disc(x + 4.5, 0, 4.6, 7) if c[1] < 0})
    pix.update({c: "#7a3b36" for c in box(-26, -20, 53, 9)})
    pix.update({c: "#ffcf74" for x in range(-22, 24, 6) for c in box(x, -18, 3, 6)})
    pix.update({c: "#e6b98a" for c in box(-26, -12, 53, 1)})
    for x1, x2, y, h in ((-28, 29, -20, 6), (-11, 12, -24, 8)):
        roof = hipped(x1, x2, y, h, 3)
        pix.update({c: "#8b5a52" for c in roof})
        pix.update({c: "#6d4344" for c in roof if c[0] % 3 == 0})
        pix.update({c: "#d79a78" for c in roof if (c[0], c[1] - 1) not in roof})
    for side in (-1, 1):
        for i in range(6):
            x, y = side * (31 + i * 7), -30 + round(1.2 * (i - 2.5) ** 2 - 7)
            pix.update({(x, y - 1): "#d8c8a0"})
            pix.update({c: ("#ff7a5c", "#ffd35c", "#7fe0a0", "#ff9ad0", "#8fc8ff", "#ffb04f")[(i + (side > 0) * 2) % 6] for c in disc(x + .5, y + 2, 1.9, 2.300)})
    return pix


def cham_towers():
    """The towers of Po Nagar on their hill, with palms."""
    pix, wall, lit, dark = {}, "#a8553f", "#ffa85c", "#74362f"
    hill = {(x, y) for x in range(-44, 45) for y in range(-12, 1) if y >= -11 * math.cos(x / 45 * math.pi / 2) ** .7}
    pix.update({c: "#22493f" for c in hill})
    pix.update({c: "#3b6d57" for c in hill if (c[0], c[1] - 1) not in hill})
    for cx, w, h in ((-20, 6, 21), (21, 7, 25), (0, 9, 42)):
        y0 = -10
        body = box(cx - w, y0 - round(h * .46), 2 * w, round(h * .46))
        pix.update({c: wall for c in body})
        tiers, y, ww = 4 if h > 30 else 3, y0 - round(h * .46), w - 1
        for i in range(tiers):
            hh = max(2, round(h * .54 / tiers * (1.25 - .17 * i)))
            pix.update({c: wall for c in poly((cx - ww, y), (cx + ww, y), (cx + ww - 1.6, y - hh), (cx - ww + 1.6, y - hh))})
            pix.update({c: "#d9794f" for c in box(round(cx - ww - .5), y - 1, round(2 * ww + 1), 1)})
            y, ww = y - hh, ww * .74
        pix.update({c: wall for c in poly((cx - 1.6, y), (cx + 1.6, y), (cx, y - 4))})
        pix.update({(a, c): mix(lit, wall, min(1, (y0 - c) / (h * .62))) for a, c in [k for k in pix if pix[k] == wall and abs(k[0] + .5 - cx) < w and k[1] < y0]})
        pix.update({c: dark for c in box(cx - 1 - (h > 30), y0 - round(h * .24), 2 + 2 * (h > 30), round(h * .24))})
        pix.update({(a, c): dark for a in (cx - w + 2, cx + w - 3) for c in range(y0 - round(h * .38), y0 - 3)})
    for x, h, lean in ((-36, 30, -3), (37, 34, 4), (43, 24, 5)):
        pix.update({c: "#4f6a58" for c in line((x, -4), (x + lean, -h))})
        for a, b in ((-8, 1), (-6, -4), (-1, -6), (5, -5), (8, 0), (-5, 5), (6, 4)):
            pix.update({c: "#3f8a68" for c in line((x + lean, -h), (x + lean + a, -h + b))})
    return pix


def cable_car():
    """The towers of the cable car over the bay of Nha Trang, lit like little Eiffel towers, and the cable between them."""
    pix = {}
    for i, h in enumerate((32, 44, 44, 34)):
        x = i * 46
        for s in (-1, 1):
            pix.update({(round(x + s * (1 + 6 * (1 - t / h) ** 1.800)), -t): "#ffd98a" if t % 5 else "#fff3c9" for t in range(h)})
        pix.update({(a, -t): "#c99a5c" for t in range(4, h, 7) for a in range(round(x - 6 * (1 - t / h) ** 1.800), round(x + 6 * (1 - t / h) ** 1.800) + 1)})
        pix.update({c: "#ff6b6b" for c in box(x, -h - 2, 1, 2)})
        if i < 3:
            to = (32, 44, 44, 34)[i + 1]
            for a in range(2, 45):
                y = -h + (h - to) * a / 46 + 5 * math.sin(math.pi * a / 46)
                pix.setdefault((x + a, round(y)), "#7f8fc0")
    return pix


def gondolas():
    """What hangs on the cable."""
    pix = {}
    for i, a, y, hue in ((0, 22, -32, "#7fe0d0"), (1, 14, -39, "#ff9ad0"), (1, 34, -39, "#ffd35c"), (2, 20, -35, "#8fc8ff")):
        x = i * 46 + a
        pix.update({(x, y): "#7f8fc0", (x, y + 1): "#7f8fc0", **{c: hue for c in box(x - 2, y + 2, 5, 4)}, **{(x - 1, y + 3): "#fffbe0", (x + 1, y + 3): "#fffbe0"}})
    return pix


def wheel():
    """The big wheel beside the sea, around the middle of (0, 0), to be turned."""
    pix, r = {}, 23
    for k in range(6):
        a = math.pi * k / 6
        pix.update({c: "#6f5aa8" for c in line((r * math.cos(a), r * math.sin(a)), (-r * math.cos(a), -r * math.sin(a)))})
    pix.update({c: "#b98af0" for c in disc(.5, .5, r + .6) - disc(.5, .5, r - .8)})
    pix.update({c: "#8a6ad0" for c in disc(.5, .5, 13.6) - disc(.5, .5, 12.6)})
    for k in range(12):
        a = math.tau * k / 12
        pix.update({c: ("#ff7ab8", "#ffd35c", "#6fe3e0")[k % 3] for c in disc(.5 + r * math.cos(a), .5 + r * math.sin(a), 2)})
    return {**pix, **{c: "#fff3c9" for c in disc(.5, .5, 2.6)}}


def lighthouse():
    """The lighthouse on the Kê Gà cape."""
    pix = {c: "#3a4866" for c in blob((-22, 2), (-16, -5), (-4, -8), (8, -6), (18, -2), (22, 2))}
    tower = poly((-4, -6), (4, -6), (2.5, -42), (-2.5, -42))
    pix.update({c: "#cfd6ea" for c in tower})
    pix.update({c: "#93a0c6" for c in tower if c[0] >= 1})
    pix.update({(-1, y): "#3a4866" for y in (-14, -22, -30)})
    pix.update({c: "#e9eefc" for c in box(-4, -43, 8, 1)})
    pix.update({c: "#fff0a8" for c in box(-2, -47, 4, 4)})
    return {**pix, **{c: "#c8484a" for c in poly((-3, -47), (3, -47), (0, -51))}}


def dragon_fruit():
    """Gardens of dragon fruit in Bình Thuận, where a lamp hangs over every plant at night."""
    plants, lamps = {}, {}
    for row, (y, gap) in enumerate(((-6, 7), (0, 9), (7, 12))):
        for x in range(-84 + row * 3, 86, gap):
            plants.update({c: ("#2c5f4c", "#35745a", "#3f8a68")[row] for c in {(x, y), (x, y - 1), (x - 1, y - 2), (x + 1, y - 2), (x, y - 2), (x - 2, y - 1), (x + 2, y - 1)}})
            lamps.update({(x + gap // 2, y - 4): "#fff3c9", (x + gap // 2, y - 3): "#ffc65c"})
    return {**plants, **lamps}


def tower(x, w, h, hue, seed, lit=.3, glass="#ffd98a"):
    """One of the houses of a big city at night."""
    rnd = _rng(f"tower{seed}")
    pix = {c: hue for c in box(x, -h, w, h)}
    pix.update({(a, c): mix(hue, "#8fa6ff", .18) for a, c in box(x, -h, 1, h) | box(x, -h, w, 1)})
    return {**pix, **{(a, c): glass for a in range(x + 2, x + w - 1, 2) for c in range(-h + 3, -2, 3) if next(rnd) < lit}}


def saigon():
    """The skyline at the end of the line: Landmark 81, the cathedral, the palace, the Bitexco tower and the market."""
    pix, back, mid = {}, "#2c2f63", "#3a3a78"
    for i, (x, w, h) in enumerate(((0, 13, 34), (14, 10, 46), (62, 12, 52), (76, 14, 40), (116, 11, 50), (130, 15, 38), (196, 13, 42), (212, 11, 56), (226, 13, 44), (276, 12, 58), (290, 14, 46), (308, 12, 54), (322, 10, 40), (334, 12, 50))):
        pix.update(tower(x, w, h, back, i, .22, "#c9a06a"))
    for i, (x, w, h) in enumerate(((6, 11, 24), (70, 10, 27), (124, 9, 24), (206, 10, 26), (284, 11, 30), (300, 9, 22), (326, 14, 27))):
        pix.update(tower(x, w, h, mid, f"near{i}", .4))
    for x, w, h in ((28, 24, 62), (30, 20, 74), (32, 16, 86), (35, 11, 97), (38, 5, 104)):      # a bundle of tubes, the tallest in the middle
        pix.update({c: "#4a5fae" for c in box(x, -h, w, h)})
        pix.update({(x, c): "#9fc4ff" for c in range(-h, 0)})
        pix.update({(x + w - 1, c): "#34448c" for c in range(-h, 0)})
        pix.update({(a, -h): "#d6ecff" for a in range(x, x + w)})
    pix.update({(a, c): "#7fb0ff" for a in range(32, 50, 3) for c in range(-84, -2) if c % 4 and (35 <= a < 46 or c > -60)})
    pix.update({(40, c): "#ffffff" for c in range(-112, -104)})
    stone, dark = "#d08a72", "#96584f"                                 # the cathedral
    for x in (90, 104):
        pix.update({c: stone for c in box(x, -38, 9, 38)})
        pix.update({(x + 8, c): dark for c in range(-38, 0)})
        pix.update({c: "#7d8fc0" for c in poly((x - .5, -38), (x + 9.500, -38), (x + 4.5, -58))})
        pix.update({(x + 4, c): "#e9eefc" for c in range(-62, -57)})
        pix.update({c: "#ffcf74" for c in box(x + 3, -34, 3, 7) | box(x + 3, -22, 3, 6)})
    pix.update({c: stone for c in box(99, -28, 5, 28) | poly((97, -28), (106, -28), (101.5, -34))})
    pix.update({c: "#ffe6a8" for c in disc(101.5, -19.500, 2.4)})
    pix.update({c: dark for c in box(100, -9, 3, 9)})
    white, shade_ = "#f3ead6", "#b7a98f"                               # the palace, with its flag
    pix.update({c: white for c in box(140, -25, 64, 2) | box(140, -4, 64, 4) | box(144, -33, 56, 2) | box(158, -41, 28, 2)})
    pix.update({(a, c): "#ffdf9c" for a, c in box(143, -23, 58, 19) | box(147, -31, 50, 6) | box(161, -39, 22, 6)})
    pix.update({(a, c): white if a % 4 == 0 else shade_ for a, c in box(143, -23, 58, 19) if a % 4 in (0, 1)})
    pix.update({(a, c): white for a, c in box(147, -31, 50, 6) if a % 5 == 2} | {(a, c): white for a, c in box(161, -39, 22, 6) if a % 4 == 1})
    pix.update({c: "#8b6b52" for c in box(167, -14, 10, 10)})
    pix.update({(a, -14): "#f3ead6" for a in range(163, 181)})
    pix.update({(171, c): "#c9c3d8" for c in range(-55, -41)})
    pix.update({c: "#e03a30" for c in box(172, -55, 11, 7)} | {c: "#ffd84a" for c in ((177, -54), (176, -53), (177, -53), (178, -53), (177, -52), (176, -51), (178, -51))})
    cells = {(x, y) for y in range(-90, 0) for x in range(240, 266) if abs(x + .5 - 253 - 2.5 * ((-y) / 90) ** 2) < 10.5 * max(0, 1 - ((-y) / 92) ** 3.200) ** .6}          # the lotus bud
    pix.update({c: "#5a78c8" for c in cells})
    pix.update({(x, y): "#9fd0ff" for x, y in cells if (x - 1, y) not in cells})
    pix.update({(x, y): "#3f549c" for x, y in cells if (x + 2, y) not in cells})
    pix.update({(x, y): "#b9e2ff" for x, y in cells if y % 5 == 0 and (x * 3 + y) % 4})
    pix.update({c: "#dfe9ff" for c in box(259, -68, 11, 2)} | {c: "#7f90c8" for c in box(261, -66, 7, 1)})
    wall, roof = "#e8cf9f", "#a8553f"                                  # the market with its clock
    pix.update({c: wall for c in box(292, -12, 46, 12) | box(308, -26, 14, 26)})
    pix.update({c: roof for c in poly((288, -12), (342, -12), (334, -17), (296, -17)) | poly((306, -26), (324, -26), (318, -32), (312, -32))})
    pix.update({c: "#fffbe8" for c in disc(315, -20.5, 3.4)} | {(315, -22): "#5a3a33", (315, -21): "#5a3a33", (316, -21): "#5a3a33"})
    pix.update({c: "#ffb84f" for c in box(310, -12, 10, 12)} | {c: "#ffb84f" for x in (296, 302, 324, 330) for c in box(x, -8, 4, 8)})
    return pix


DAY_PLACES = ((62, flag_tower), (120, long_bien), (372, karsts), (548, village), (700, dunes), (880, hien_luong), (994, noon_gate), (1066, thien_mu), (1200, hai_van))
NIGHT_PLACES = ((40, dragon_bridge), (292, covered_bridge), (410, cham_towers), (516, cable_car), (690, wheel), (738, lighthouse), (850, dragon_fruit), (940, saigon))


# ─────────────────────────────── the line ─────────────────────────────
def shares(b):
    """How busy the four weeks of every tab were, from 0 to 1."""
    some = [0] * 13
    for d, n in b.days:
        some[b.part(d)] += n
    return [n / max(some) if any(some) else .4 for n in some]


def ride(b, body, *legs, home=None):
    """Something that the train passes. Every leg is (when it starts, seconds for each tab, x in the beginning, x in the end); the busier its four weeks were, the faster the train goes while a tab has its turn.
    At the second `home` everything is back where it was."""
    some = [.5 + part for part in shares(b)]
    way = [n / sum(some) for n in some]
    speed = [0] + [(p + q) / 2 for p, q in zip(way, way[1:])] + [0]    # where one tab hands over to the next
    x = lambda v: f"transform:translateX({v:.1f}px)"
    frames = [(0, x(legs[0][2]), "linear")]
    for start, each, a, z in legs:
        for k, part in enumerate(way):
            frames.append((start + k * each, x(a + (z - a) * sum(way[:k])), f"cubic-bezier(.333,{speed[k] / part / 3:.3f},.667,{1 - speed[k + 1] / part / 3:.3f})"))
        frames.append((start + 13 * each, x(z), "step-end" if home else "linear"))
    return b.tl.add(frames + ([(home, x(legs[0][2]), "linear")] if home else []), body)


def soil(stretches, seed, marks):
    """The ground that goes by: stretches of (x, colour, kind), each up to the next one. Land has dashes of a darker colour, and water of the colours in `marks`."""
    out, rnd = "", _rng(seed)
    for (x, color, water), (end, *_) in zip(stretches, stretches[1:] + ((WIDE_ + 6, "", 0),)):
        out += f'<path fill="{color}" d="M{x} {GROUND}H{end + 8}V{HINGE}H{x - 6}v-7h2v-7h2v-6h2z"/>'
        cells = [set() for _ in marks]
        for _ in range((end - x) // (5 if water else 9)):
            a, c, n = x + 4 + int(next(rnd) * max(1, end - x - 12)), GROUND + 2 + int(next(rnd) * 17), 3 + int(next(rnd) * 6)
            cells[int(next(rnd) * len(marks)) if water else 0] |= {(a + i, c) for i in range(n)}
        out += "".join(f'<path fill="{hue if water else mix(color, "#2f5a4a", .22)}" opacity="{.6 if water else 1}" d="{area(some)}"/>' for some, hue in zip(cells, marks) if some)
    return out


def range_(pal, name):
    """The mountains in the distance, twice as long as the page is wide and a little more."""
    out = ""
    for color, tops in zip(pal["hills"], crests()):
        tops = [min(t + 2, GROUND) for t in tops + tops[::-1]]
        d = f"M0 {HINGE}V{tops[0]}" + "".join(f"H{x}V{tops[x]}" for x in range(1, len(tops)) if tops[x] != tops[x - 1]) + f"H{len(tops)}V{HINGE}z"
        out += f'<path fill="{mix(color, "#ffffff", .35 if name == "d" else .16)}" d="{d}" transform="translate(0 -1)"/><path fill="{color}" d="{d}"/>'
    return out


def country(b, name):
    """What one sees from the train, which is a long strip of paper that is pulled through the page."""
    day, when = name == "d", b.when
    leg = (when.hops, HOP) if day else (when.lights, LIT)
    put = lambda u, pix, y=GROUND: at(u, y, draw(big_first(pix)))
    if day:
        ground = soil(((-8, "#b9d99c", 0), (112, "#8ccbd6", 1), (302, "#a5d3b4", 1), (462, "#b3d78f", 0), (632, "#f0dcae", 0), (810, "#b9d99c", 0), (830, "#7fc4da", 1), (936, "#b9d99c", 0), (1046, "#8ccbd6", 1), (1092, "#6fb9d6", 1)), "fields", ("#e9fbff", "#c4ecf2"))
        places = "".join(put(u, place()) for u, place in DAY_PLACES) + at(62, GROUND, flip(draw(banner(0)), draw(banner(1)), .8)) + put(377, boat(), GROUND + 5)
    else:
        ground = soil(((-8, "#16305c", 1), (236, "#1a3a5c", 1), (352, "#173b3c", 0), (470, "#123457", 1), (716, "#1b3340", 0), (766, "#193c38", 0), (936, "#1d2454", 1)), "lamps", ("#ffc247", "#ff8fb4", "#7fc4ff", "#ffe9b0"))
        turning = at(690, GROUND - 27, f'<path stroke="#8a6ad0" stroke-width="2" fill="none" d="M-11 27L.5 .5L12 27"/><g class="spin">{draw(big_first(wheel()))}</g>')
        beam = at(738, GROUND - 45, '<path class="sweep" fill="url(#beam)" d="M0-1.500L74-13V13L0 1.500z"/>')
        breath = b.tl.show([(when.nightfall + 2.1, when.nightfall + 3.1), (when.lights + .7, when.lights + 1.9)], at(212, GROUND - 27, flip(draw(fire(0)), draw(fire(1)), .24)))
        glow = f'<ellipse cx="850" cy="{GROUND}" rx="104" ry="34" fill="url(#lamps)"/>'
        places = beam + "".join((glow if place is dragon_fruit else "") + (turning if place is wheel else put(u, place())) for u, place in NIGHT_PLACES) + put(516, gondolas()) + breath + arrival(b)
    home = b.when.lights if day else None                              # the page of the day is turned over by then
    far = ride(b, range_(b.sunny if day else b.starry, name), (*leg, 0, -150), home=home)
    return f'<g clip-path="url(#sheet)">{at(L, 0, far + ride(b, ground + places, (*leg, 0, -FAR), home=home))}</g>'


def arrival(b):
    """More lamps go on in Sài Gòn when the train comes in."""
    rnd, old = _rng("welcome"), saigon()
    spots = {(x, y) for (x, y), hue in old.items() if hue in ("#2c2f63", "#3a3a78") and x % 2 == 0 and y % 3 == 0 and next(rnd) < .34}
    rows = {(x, y) for (x, y), hue in old.items() if hue in ("#4a5fae", "#7fb0ff") and y % 6 == 0}
    shine = f'<path fill="#ffe6a0" d="{area(spots)}"/><path fill="#ffffff" opacity=".75" d="{area(rows)}"/>'
    return at(FAR, GROUND, b.tl.add([(0, "opacity:0", "linear"), (b.full - .9, "opacity:0", "ease-in-out"), (b.full + .3, "opacity:1", "linear")], shine, ' opacity="0"'))


# ─────────────────────────────── the train ────────────────────────────
def bounds(b):
    """From where to where the carriages reach, in the front row."""
    weeks = (b.days[-1][0] - b.days[0][0]).days // 7 + 1
    first = [next(w for w in range(weeks) if min(12, w * 13 // weeks) == k) for k in range(13)] + [weeks]
    return [(b.shape.spot(a, 6, weeks), b.shape.spot(z, 6, weeks)) for a, z in zip(first, first[1:])]


def carriage(x1, x2, hue, night_):
    """An open carriage in the colour of its technology, with four wheels."""
    hue = mix(hue, "#1a1f4a", .25) if night_ else hue
    pix = {(x, RAIL - 7 + c): mix(hue, "#ffffff", .45) if c == 0 else hue if c < 2 else mix(hue, "#1a1630", .35) for x in range(x1 + 1, x2 - 1) for c in range(3)}
    pix.update({(x, RAIL - 4): "#2c2440" for x in range(x1, x2)})
    for x in (x1 + 3, x1 + 8, x2 - 12, x2 - 7):
        pix.update({(x + a, RAIL - 4 + c): "#3a3152" for a in range(4) for c in range(4) if (a, c) not in ((0, 0), (3, 0), (0, 3), (3, 3))})
        pix.update({(x + 1, RAIL - 3): "#d9d2e6", (x + 2, RAIL - 2): "#d9d2e6"})
    return pix


def train(b):
    """Thirteen carriages under the city, which fold up and down with it."""
    when, out = b.when, ""
    spokes = {(x + a, RAIL - 4 + c): "#d9d2e6" if a + c == 3 else "#3a3152" for x1, x2 in bounds(b) for x in (x1 + 3, x1 + 8, x2 - 12, x2 - 7) for a in (1, 2) for c in (1, 2)}
    for name in "dn":
        cars = "".join(f'<g class="pop" style="transform-origin:0 {RAIL}px;animation-name:{name}{k if name == "d" else ""};animation-delay:{LEAD + k * .07 + .3:.3f}s">{draw(carriage(x1, x2, b.hues[k], name == "n"))}</g>' for k, (x1, x2) in enumerate(bounds(b)))
        out += f'<g class="{"day" if name == "d" else "night"}">{cars}</g>'
    return out + b.tl.show([(when.hops, when.hops + 13 * HOP), (when.lights, b.full)], f'<g class="f2" style="animation-duration:.22s;animation-delay:-.11s">{draw(spokes)}</g>')


def engine(b):
    """The engine, which waits beside the closed book and sticks out of the open one. On a phone there is only room for a short one."""
    n, x0 = (34, 428) if b.shape.fastened else (19, 413)
    y0, blue, red, cream = RAIL - 20, "#2f5fb0", "#cf3a2f", "#f8ecd2"
    shape = poly((0, 1), (n - 8, 1), (n - 1, 7), (n, 9), (n, 15), (0, 15))
    pix = {c: blue for c in shape}
    pix.update({(x, y): cream for x, y in shape if 7 <= y <= 8})
    pix.update({(x, y): red for x, y in shape if y >= 9})
    pix.update({(x, y): mix(blue, "#ffffff", .35) for x, y in shape if (x, y - 1) not in shape})
    pix.update({(x, y): mix(red, "#1a1630", .3) for x, y in shape if y == 14})
    pix.update({(x, 0): "#22407c" for x in range(2, n - 10)})
    pix.update({(x, y): "#bfe8ff" for x, y in shape if 3 <= y <= 6 and n - 9 <= x and (x + 1, y) in shape or 3 <= y <= 5 and n - 14 <= x <= n - 12})
    if n > 20:
        pix.update({(x, y): "#22407c" for x in range(3, 17, 2) for y in range(3, 6)})
        pix.update({(x, y): "#ffd84a" for x, y in ((8, 9), (7, 10), (8, 10), (9, 10), (6, 10), (10, 10), (7, 11), (8, 11), (9, 11), (7, 12), (9, 12))})
    pix.update({(x, 15): "#2c2440" for x in range(-3, n + 1)})
    pix.update({(n - 1, 10): "#fff3b0", (n - 1, 11): "#fff3b0", (n - 2, 10): "#ffe07a", (n - 2, 11): "#ffe07a"})
    for x in (3, 8, n - 12, n - 7) if n > 20 else (2, 7, 12):
        pix.update({(x + a, 16 + c): "#3a3152" for a in range(4) for c in range(4) if (a, c) not in ((0, 0), (3, 0), (0, 3), (3, 3))})
        pix.update({(x + 1, 17): "#d9d2e6", (x + 2, 18): "#d9d2e6"})
    body = draw(big_first(outline(pix, "#fff6e2")))
    at_night = b.tl.add([(0, "opacity:0", "linear"), (b.when.dusk + 1.2, "opacity:0", "ease-in-out"), (b.when.dusk + 2.6, "opacity:1", "linear"), (b.dawn + .9, "opacity:1", "ease-in-out"), (b.dawn + 2.1, "opacity:0", "linear")],
                        f'<path fill="#0a0c1e" opacity=".42" d="{area(outline(pix))}"/><circle cx="{n - 1}" cy="11" r="26" fill="url(#beamlight)"/><path fill="#fff6c8" d="M{n - 2} 10h2v2h-2z"/>', ' opacity="0"')
    return at(x0, y0, body + at_night)


def track(b):
    """The rail in front of the city, which goes on over the desk. The sleepers pass twice as fast as the country, and always a whole number of them."""
    left, right = b.shape.left, b.shape.right
    far = 2 * FAR - 2 * FAR % 6
    ties = ride(b, f'<path fill="none" stroke="#6b4a3a" stroke-width="1" stroke-dasharray="3 3" d="M{left} {RAIL + 1.5}H{right + 2 * far}"/>', (b.when.hops, HOP, 0, -far), (b.when.lights, LIT, -far, -2 * far))
    return f'<g clip-path="url(#line)">{ties}</g><path fill="#7d8499" d="M{left} {RAIL}H{right}v1H{left}z"/>'


def board(b):
    """A sign like those with the name of a station, behind the numbers of the busiest day."""
    frame = lambda paper, edge: lambda x1, y1, x2, low: (f'<path fill="{edge}" d="M{x1 + 1} {y1}H{x2 - 1}v1h1V{low - 1}h-1v1H{x1 + 1}v-1h-1V{y1 + 1}h1z"/>'
                                                        f'<path fill="{paper}" d="M{x1 + 1} {y1 + 1}H{x2 - 1}V{low - 1}H{x1 + 1}z"/>')
    return plate(b, frame("#fffaf0", "#2f5fb0"), frame("#1b2150", "#8fa6ff"))


# ─────────────────────────────── the end of the line ──────────────────
DOVES = (["...WW........", "...WWW.......", "....WWW......", "....WWWW.WW..", "WWWWWWWWWWWY.", ".WWWWWWWWW...", "...LWWWL....."],
         [".............", ".............", ".............", ".........WW..", "WWWWWWWWWWWY.", ".WWWWWWWWW...", "...LWWWW.....", "...WWWW......", "..WWW........", "..WW........."])


def doves(b):
    """Out of every carriage comes a dove with a ribbon in the colour of its technology, those in front first. They cross the sky in one long line and leave the book between the quote and the tabs."""
    out, leave = "", [(372, 116, -12), (395, 92, -60), (402, 52, -78), (409, -14, -72)] if b.shape.fastened else [(372, 112, -12), (394, 88, -60), (400, 40, -82), (404, -76, -80)]
    for k, x in enumerate(b.street):
        rnd, t = _rng(f"dove{k}"), b.full + 1.3 + .07 * (12 - k)
        up, last = 136 - 8 * (k % 3) - 4 * next(rnd), min(x, 352)
        way = [(last - 14, 238, -50), (last, up + 34, -48), (min(last + 26, 358), up, -16)] + [(a, c - 3 * (k % 3) * (i < 1), turn) for i, (a, c, turn) in enumerate(leave)]
        long = [0, .55, .95]
        for (x1, y1, _), (x2, y2, _) in zip(way[2:], way[3:]):
            long.append(long[-1] + math.hypot(x2 - x1, y2 - y1) / 165)
        frames = [(0, f"{move(*way[0][:2])} rotate({way[0][2]}deg)", "linear")] + [(t + s, f"{move(*p[:2])} rotate({p[2]}deg)", "linear") for s, p in zip(long, way)]
        wear = {"W": "#ffffff", "Y": "#ffb13d", "L": carry(b.hues[k])}
        bird = at(-6, -4, flip(*(draw(stamp(rows, wear)) for rows in DOVES), .34))
        out += b.tl.add([(0, "opacity:0", "step-end"), (t, "opacity:1", "step-end"), (t + long[-1], "opacity:0", "step-end")], b.tl.add(frames, bird), ' opacity="0"')
    return f'<g class="night">{out}</g>'


def crew(b):
    """The kid is the guard of this train, with a green flag by day and a green lamp by night."""
    pale, hand = "#fff6e2", {(x, y): "#ffd2a6" for x in (43, 44, 45) for y in (80, 81)}
    stick = {**{(46, y): "#b98a5a" for y in range(66, 83)}, **hand}
    cloth = [{(47 + a, 66 + c + (k if a > 3 else 0) - (2 * k if a > 7 else 0)): "#3fa35c" if c < 6 else "#2f8449" for a in range(11) for c in range(7)} for k in (0, 1)]
    day = b.tl.show([(0, b.when.dusk + 1.5), (b.dawn + 1.8, b.tl.total)], flip(*(draw(outline({**stick, **some}, pale)) for some in cloth), .7), 1)
    lamp = {**hand, **{(x, 76): "#8a93a8" for x in range(46, 51)}, (45, 77): "#8a93a8", (45, 78): "#8a93a8", (45, 79): "#8a93a8", (51, 77): "#8a93a8", (51, 78): "#8a93a8", **{c: "#4a5270" for c in box(46, 78, 6, 9)}, **{c: "#7dffa0" for c in box(47, 80, 4, 5)}, (48, 81): "#eafff0", (48, 82): "#eafff0", (49, 81): "#eafff0"}
    night_ = b.tl.show([(b.when.dusk + 1.5, b.dawn + 1.8)], f'<circle cx="49" cy="82" r="24" fill="url(#green)"/>{draw(outline(lamp, pale))}')
    return day + night_


def caps():
    """The caps of a guard and of a station master who is a cat."""
    navy, gold, dark = "#2c3f86", "#ffd84a", "#1b2857"
    kid = {**{(x, 69): navy for x in range(34, 40)}, **{(x, 70): navy for x in range(33, 41)}, **{(x, 71): "#c8372d" for x in range(33, 41)}, (38, 70): gold, (38, 71): gold, **{(x, 72): dark for x in range(36, 43)}}
    cat = {**{(x, 75): navy for x in range(24, 28)}, **{(x, 76): "#c8372d" for x in range(24, 28)}, (26, 76): gold, (28, 77): dark, (25, 77): dark, (26, 77): dark, (27, 77): dark}
    return {**kid, **cat}


def emblems():
    """The picture that stands on a flag: a star."""
    bright, dark = "#ffd84a", "#e9ae2c"
    pts, pix = corners(6.5), {}
    for k in range(5):
        pix.update(point(k, pts, bright, dark))
    return {"*": at(6, 7, draw(big_first(pix)))}


def defs(b):
    """The gradients, and the edges of the page."""
    fade = lambda name, *stops: f'<radialGradient id="{name}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</radialGradient>"
    return (fade("lamps", (0, "#ffc65c", .55), (.5, "#ff9a4a", .22), (1, "#ff9a4a", 0)) + fade("beamlight", (0, "#fff0b0", .7), (.3, "#ffd98a", .28), (1, "#ffd98a", 0)) + fade("green", (0, "#8dffb0", .55), (.4, "#4fe08a", .2), (1, "#4fe08a", 0))
            + '<linearGradient id="beam"><stop offset="0" stop-color="#fff3c4" stop-opacity=".75"/><stop offset="1" stop-color="#fff3c4" stop-opacity="0"/></linearGradient>'
            + f'<clipPath id="sheet"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath><clipPath id="line"><path d="M{b.shape.left} {RAIL}H{b.shape.right}v3H{b.shape.left}z"/></clipPath>')


CSS = (".spin{animation:spin 14s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
       ".sweep{animation:sweep 2.6s ease-in-out infinite alternate}@keyframes sweep{from{transform:scaleX(1)}to{transform:scaleX(-1)}}")


class ThongNhat(Season):
    words = ("For the thirtieth of April the whole city takes the Reunification Express: every technology is a carriage that carries its four weeks, and the busier these were, the faster the train goes. By day it runs from the flag tower of Hanoi past Long Bien bridge, Ninh Binh, the two-coloured Hien Luong bridge "
             "and Hue to the Hai Van pass, and by night past the Dragon Bridge of Da Nang, Hoi An, Nha Trang and gardens full of lamps to Saigon, where a white dove flies out of every carriage. ")
    day, dark, hero = DAY, DARK, HERO
    longer, lower, visitor = 2.6, 3, False
    flags, emblems = FLAGS, emblems()

    def dress(self, b):
        return {"day": {"sky": arc("d", b.sunny, sun()), "hills": country(b, "d")}, "night": {"hills": country(b, "n")}, "ground": doves(b), "near": track(b) + train(b) + engine(b), "sign": board(b),
                "over": caps(), "shine": crew(b), "greeting": "THONG*NHAT", "turned": b.full + .9, "cheer": b.full + 1.5, "jumps": (b.when.hops + .1, b.full + 1.5), "defs": defs(b), "css": CSS}
