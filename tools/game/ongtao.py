"""The pop-up book for Ông Công Ông Táo, the 23rd of the last lunar month, when the three Kitchen Gods ride to heaven on a carp to report on the year.

By day a lake rises over the city, and with every tab that is pulled the kid lets another carp into it, the bigger the busier
those four weeks were. By night the gods ride up thirteen clouds: each is as much higher than the one before as its four weeks
had commits. At the top stands the gate of heaven, and the carp that leaps through it is a dragon from then on.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# a coral city at the bottom of a lake, and a night like a lacquer painting: red, black and gold
DAY = {"sky": ("#fbe9cd", "#f6d6b4", "#8fcfc6"), "hills": ("#6db7b4", "#4f9fa2"), "lawn": "#d9d2a8", "page": "#fbf3df", "rows": ("#ffe9d8", "#ffd5bb", "#fbbd9c", "#f0a283", "#dd866f", "#c26b60", "#a05355"), "best": "#f4b73f", "hot": "#82161f",
       "ink": "#3d3350", "soft": "#857a74", "pane": ("#6b2f3a", .2), "cast": ("#1c5560", .2), "mist": ("#d9f5ea", .34), "trees": ("#b9d9b4", "#a2cba6", "#8cbd98", "#77ad8b", "#639c7e", "#518a70", "#417863"), "bloom": "#e2503c"}
DARK = {"sky": ("#1c0c1a", "#4c1826", "#b0482f"), "hills": ("#6b2428", "#551c24"), "lawn": "#331520", "page": "#1e0d16", "ink": "#ffeccb", "soft": "#cf9f84", "hot": "#ffcf5f", "rows": ("#9a4535", "#813830", "#692d2b", "#532427", "#3f1c21", "#2d151b", "#1f0f15"), "best": "#eaa23f",
        "trees": ("#a8683c", "#945a37", "#7f4c32", "#6a402d", "#563528", "#442a22", "#33201b"), "bloom": "#ffcf5f", "rim": ("#ffc98a", .42), "pane": ("#120509", .36), "cast": ("#0b0306", .42), "mist": ("#ff9a4f", .34)}
HERO = {"C": "#2a2238", "P": "#c8402f", "Q": "#9a2c24", "O": "#f2b53a"}
FLAGS = (("#c43d2f", "#ffe7b5"), ("#f0b643", "#7c1f1c"), ("#2f6f73", "#fff0d2"))

SURFACE = 104                                  # how high the lake rises
LOW, HIGH = 188, 126                           # the clouds: where the year begins, and where the gate stands
LEAP, OPEN = .35, .8                           # seconds after the last tab when the carp leaps at the gate, and when it is through
SPEED, LINKS, LINK = 340, 42, 6                # the dragon: pixels a second, how many links it has, and how far they are apart
RING = 36                                      # how wide the circle is that it flies in the end
MIDDLES = (240, 206, 274, 176, 304, 150, 330)  # where this circle may be, the usual place first

KOI = ["..........ddd.........", "........dddddd........", "t.....bbbbbbbbbb......", "tt..bbbbbbbbbbbbbb....", ".ttbbbsbbsbbsbbbbbb...", ".ttbbsbbsbbsbbbbekbb..", "..tbbbsbbsbbsbbbbbbbb.",
       ".ttbbsbbsbbsbbpbbbbbw.", ".ttlbbbbbbbbbpppbbb...", "tt..lllllllllpplll.w..", "t.....llllllll.p......", ".........f...f........"]
CARP = ["t.................................", "tt........bbbbbbbbbbbbbbbb........", "ttt.....bbbbbbbbbbbbbbbbbbbb......", ".ttt..bbbbbsbbbsbbbsbbbsbbbbbb....", ".tttbbbbbsbbbsbbbsbbbsbbbbbeebb...",
        "..ttbbbbbbbsbbbsbbbsbbbsbbbekbbb..", "..ttbbbbbsbbbsbbbsbbbsbbbbbbbbbbb.", "..ttbbbbbbbsbbbsbbbsbbbbgbbbbbbbo.", ".tttbbbbbbbbbsbbbsbbbbbggbbbbbbb..", ".ttt..lllbbbbbbbbbbbbppgbbbbbbb.w.",
        "ttt.....llllllllllllppppllllll..w.", "tt........lllllllllllppplll....w..", "t............ff....pp............."]
CARP_COLORS = {"b": "#f0663a", "s": "#ffa451", "l": "#ffe0b0", "t": "#ffb25a", "p": "#ffc873", "f": "#ffb25a", "g": "#c8452a", "e": "#fff6e2", "k": "#2a1420", "o": "#c8452a", "w": "#ffe0b0"}
GOD = ["...kkk...", "..kkkkk..", "kkkgggkkk", "...sss...", "...sks...", "...hss...", "..rrhr...", ".rrrrrr..", ".rrrrsr..", "..rrrr..."]
GODDESS = [".........", "...vvv...", "..vvvvv..", "..hsss...", "..hsks...", "..hsss...", "..rrrr...", ".rrrrrr..", ".rrrrsr..", "..rrrr..."]
HAT = [".....kk.....", "....kkkk....", "....kggk....", "....kkkkk...", "nnnkkkkkknnn", "...kkkkkk..."]
BASIN = [".ccc..ccc.....", "c..cccc..cccc.", "GGGGGGGGGGGGGG", "gyyggggggggggd", ".gyggggggggdd.", "..gggggggddd.."]
STEP = ["........cccc............", "......cc....cc...cccc...", ".....c..ccc..c.cc....c..", "..cccc.c...c.cc..cc..c..", ".c...cc..c.c.c.c...c.cc.", "c..c..c..cc..c..c..c...c", "c...cc.......c...cc....c", ".cccccccccccccccccccccc."]
GATE = ["....................oo....................", "...................oooo...................", "..y.............yyyyyyyyyy.............y..", "..yy.........yyrrrrrrrrrrrryy.........yy..", "...yyy....yyyrrrrrrrrrrrrrrrryyy....yyy...", "....yyyyyyrrrrrrrrrrrrrrrrrrrrrryyyyyy....",
        "......yyyyyyyyyyyyyyyyyyyyyyyyyyyyyy......", "........wwwpwwwwwwwwwwwwwwwwwwpwww........", "........wwwpwwwggwgwgwwgwgwggwpwww........", "........wwwpwwwwwwwwwwwwwwwwwwpwww........", "y......yyyyyyyyyyyyyyyyyyyyyyyyyyyy......y", "yy..yyyrrrrrrrrrrrrrrrrrrrrrrrrrrrryyy..yy",
        ".yyyrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrryyy.", "...yyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy...", "....pp.......pp..............pp.......pp..", "....pp.......pp..............pp.......pp.."]
GATE_COLORS = {"o": "#fff0c0", "y": "#ffc95c", "r": "#d8502f", "w": "#7a2224", "g": "#ffc95c", "p": "#f0b04a"}
LEG = ["yyy...", ".yyy..", "..yyy.", "...yy.", "..yyyy", ".c.c.c"]


# ─────────────────────────────── the year ─────────────────────────────
def shares(b):
    """What part of the year's commits every tab has."""
    some = [0] * 13
    for d, n in b.days:
        some[b.part(d)] += n
    return [n / sum(some) if any(some) else 1 / 13 for n in some]


def stairs(b):
    """Where the thirteen clouds float: [(x, y)]. Every one is higher than the one before by what its four weeks added to the year."""
    x1, high, x2, _ = b.keep_off or (0, H, 0, 0)
    out, risen, top = [], 0, LOW
    for k, part in enumerate(shares(b)):
        risen += part
        x = round(min(R - 24, max(L + 18, b.street[k])))
        y = LOW - (LOW - HIGH) * risen
        if x1 - 14 < x < x2 + 14:                                      # never behind the sign on the busiest day
            y = min(y, high - 12)
        top = min(top, y)
        out.append((x, round(top)))
    return out


# ─────────────────────────────── the lake ─────────────────────────────
def water(b):
    """The lake on the page that stands up, with its surface, lotus leaves on it, and light that falls in."""
    rise = [(0, "transform:translateY(132px)", "linear"), (.5, "transform:translateY(132px)", "cubic-bezier(.3,.1,.3,1)"), (2.3, "transform:translateY(0)", "linear")]
    wave = "".join(f"q4 -2.600 8 0t8 0" for _ in range((R - L) // 16 + 3))
    beams = "".join(f'<path fill="url(#beam)" d="M{x} {SURFACE}h{w}l{a} 124h-{w + 26}z"/>' for x, w, a in ((118, 16, -34), (196, 26, -40), (282, 14, -36), (338, 22, -44)))
    leaf = lambda x, w, hue: f'<path fill="url(#stem)" d="M{x - .5} {SURFACE}h1l3 64h-1.500z"/><path fill="{hue}" d="{area(disc(x, SURFACE - .5, w, 2.6))}"/><path fill="{mix(hue, "#ffffff", .4)}" d="{area({c for c in disc(x, SURFACE - .5, w, 2.6) if c[1] < SURFACE - 2})}"/>'
    lotus = draw({**{c: "#f48fb0" for c in poly((-7, -2), (-5, -7), (-1, -3), (0, -10), (1, -3), (5, -7), (7, -2), (4, 1), (-4, 1))}, **{c: "#ffd0dc" for c in poly((-3, 0), (0, -8), (3, 0))}})
    plants = leaf(84, 12, "#5aa06c") + leaf(107, 8, "#74b57a") + leaf(396, 13, "#5aa06c") + leaf(371, 9, "#74b57a") + leaf(352, 6, "#5aa06c") + at(95, SURFACE - 2, lotus) + at(384, SURFACE - 3, lotus)
    return (f'<g clip-path="url(#sheet)">{b.tl.add(rise, f"""<path fill="url(#deep)" d="M{L} {SURFACE}H{R}V{HINGE}H{L}z"/>{beams}<g class="swell"><path fill="#eafff6" opacity=".8" d="M{L - 24} {SURFACE}{wave}v2H{L - 24}z"/></g>{plants}""")}</g>')


def flood(b, full):
    """The same water in front of the houses, with what swims there. It rises with the lake, and is gone before the page is turned."""
    half, dusk = b.shape.half(302), b.when.dusk
    edge = f"M{L} {SURFACE}H{R}V{HINGE}L{R + half:.1f} 302H{L - half:.1f}L{L} {HINGE}z"
    return (f'<clipPath id="bowl"><path d="{edge}"/></clipPath>',
            b.tl.add([(0, "opacity:1", "linear"), (dusk - .2, "opacity:1", "linear"), (dusk + .25, "opacity:0", "linear"), (b.dawn + 2, "opacity:0", "linear"), (b.dawn + 2.1, "opacity:1", "linear")],
                     f'{full}<g clip-path="url(#bowl)">{b.tl.add([(0, "transform:translateY(200px)", "linear"), (.5, "transform:translateY(200px)", "cubic-bezier(.3,.1,.3,1)"), (2.3, "transform:translateY(0)", "linear")], f"""<path fill="url(#veil)" d="M{L - 40} {SURFACE}H{R + 40}V302H{L - 40}z"/>""")}</g>'))


def koi(hue):
    """A carp in the colour of a technology, without its tail, and the tail."""
    body = mix(hue, "#ffffff", .12)
    inks = {"b": body, "s": mix(body, "#ffffff", .42), "d": mix(body, "#7a2a3c", .22), "p": mix(body, "#ffffff", .5), "f": mix(body, "#ffffff", .5), "l": mix(body, "#ffffff", .62), "t": mix(body, "#ffffff", .3), "e": "#fffaf0", "k": "#2a2038", "w": mix(body, "#ffffff", .6)}
    pix = stamp(KOI, inks, -11, -6)
    tail = {c: v for c, v in pix.items() if c[0] < -8}
    return draw(big_first({c: v for c, v in pix.items() if c not in tail})), draw(tail)


def shoal(b):
    """The thirteen carps: each leaps out of the basin, dives, and darts to its own four weeks of the city, where it stays. Returns those behind the houses, and those in front of them."""
    rnd, part, most = _rng("carps"), shares(b), max(shares(b))
    sx, sy = b.shape.seat(53, 77)
    x1, high, x2, _ = b.keep_off or (0, H, 0, 0)
    text = high + 4, high + 4 + 18 * b.shape.size                      # where the sign on the busiest day is written
    out, end = ["", ""], b.when.dusk + 1.9
    for k in range(13):
        near, t, size = k % 3 == 2, b.when.hops + k * HOP, .72 + .6 * math.sqrt(part[k] / most)
        y = 200 + 9 * (k // 3) if near else 121 + 7 * (k * 5 % 9)
        home = min(R - 48, max(L + 48, b.street[k]))
        left, right = home - 22 - 10 * next(rnd), home + 22 + 10 * next(rnd)
        if text[0] - 8 < y < text[1] + 8 and x1 - 16 < right and left < x2 + 16:     # no carp swims behind what is written there
            y = text[0] - 14
        lands, pose = (sx + 38, SURFACE + 2), lambda x, y_, way, a=0, k_=size: f"transform:translate({x:.1f}px,{y_:.1f}px) scale({way * k_:.2f},{k_:.2f}) rotate({a}deg)"
        frames = [(0, pose(sx, sy, 1, -50, 0), "linear"), (t, pose(sx, sy, 1, -50, 0), "ease-out"), (t + .08, pose(sx + 5, sy - 9, 1, -42), "linear"), (t + .24, pose((sx + lands[0]) / 2 + 3, sy - 14, 1, 0), "linear"), (t + .44, pose(*lands, 1, 52), "ease-out"),
                  (t + .74, pose(lands[0] + 16, (y + SURFACE) / 2 + 4, 1, 34), "cubic-bezier(.2,.5,.35,1)"), (t + 1.3 + (right - lands[0]) / 260, pose(right, y, 1), "ease-in-out")]
        x, way, now, speed = right, -1, frames[-1][0] + .3, 13 + 6 * next(rnd)
        frames.append((now, pose(x, y, way), "ease-in-out"))
        while now < end:
            goal = right if way > 0 else left
            now, x = now + (right - left) / speed, goal
            frames += [(now, pose(x, y, way), "ease-in-out"), (now + .3, pose(x, y, -way), "ease-in-out")]
            way, now = -way, now + .3
        rest = pose(home, y, 1 if k % 2 else -1)
        body, tail = koi(b.hues[k])
        fish = f'<g class="bob" style="animation-delay:-{1.3 * next(rnd):.2f}s"><g class="wag" style="animation-delay:-{.5 * next(rnd):.2f}s">{tail}</g>{body}</g>'
        out[near] += b.tl.add(frames, fish, f' style="{rest}"')
        out[0] += "".join(f'<circle class="t ripple" style="animation-delay:{LEAD + t + .4 + .16 * j:.2f}s" cx="{lands[0]:g}" cy="{SURFACE}" r="9" fill="none" stroke="#fff" stroke-width=".8" opacity="0"/>' for j in range(2))
    return out


def bubbles(b):
    """A little air comes out of every block that hops under water."""
    rnd, out = _rng("air"), ""
    for k in range(13):
        for j in range(3):
            x, y = b.street[k] + 18 * next(rnd) - 9, 214 + 14 * next(rnd)
            out += f'<path class="t bubble" style="--y:{SURFACE + 3 - y:.0f}px;animation-delay:{LEAD + b.when.hops + k * HOP + .2 + .3 * j:.2f}s" fill="#f4fffb" opacity="0" d="M{x:.0f} {y:.0f}h2v2h-2z"/>'
    return out


# ─────────────────────────────── the clouds ───────────────────────────
def staircase(b, steps):
    """Clouds like those on old lacquer. Each turns to the colour of its tab when the carp has landed on it."""
    out = ""
    for k, (x, y) in enumerate(steps):
        cells = {(a - 12, c) for c, row in enumerate(STEP) for a, v in enumerate(row) if v == "c"}
        full = {(a, c) for c in range(8) for a in range(min(q for q, r in cells if r == c), max(q for q, r in cells if r == c) + 1)}
        hue = carry(b.hues[k])
        out += at(x, y, f'<g class="sway">{draw({**{c: "#3b1320" for c in full}, **{c: "#c98a45" for c in cells}})}<g class="t lit" style="animation-delay:{LEAD + b.pulls[k] + .42:.2f}s" opacity="0">{draw({**{c: mix(hue, "#3b1320", .25) for c in full}, **{c: mix(hue, "#fff6dc", .6) for c in cells}})}</g></g>')
    return out


def gate(b, x, y):
    """The gate of heaven. It opens when the last tab has been pulled."""
    rows = GATE + GATE[-1:] * 12
    door = {(a, c) for a in range(15, 28) for c in range(14, 28)}
    side = {(a, c) for s in (6, 31) for a in range(s, s + 7) for c in range(15, 28)}
    shut = draw({**{c: "#4a1620" for c in door | side}, **{c: "#2b0c15" for c in door if c[0] == 21}})
    light_ = b.tl.add([(0, "opacity:0", "linear"), (b.full, "opacity:0", "ease-in"), (b.full + LEAP + .1, "opacity:1", "linear"), (b.dawn + .3, "opacity:1", "linear"), (b.dawn + 1, "opacity:0", "linear")], f'<circle cx="21" cy="20" r="46" fill="url(#heaven)"/><path fill="#fff4cf" d="{area(door)}"/><path fill="#ffd98a" d="{area(side)}"/>', ' opacity="0"')
    return at(x - 21, y - 28, f'{shut}{light_}{draw(big_first(stamp(rows, GATE_COLORS)))}')


# ─────────────────────────────── the carp ─────────────────────────────
def riders(scale=1):
    """The three gods, two men with the goddess between them."""
    out = {}
    for k, (rows, robe) in enumerate(((GOD, "#3f6fb0"), (GODDESS, "#3f9a78"), (GOD, "#b8307a"))):
        out.update(stamp(rows, {"k": "#2a1420", "g": "#ffcf5f", "s": "#ffd2a6", "h": "#4a3040", "v": "#e8b04a", "r": robe}, 7 * k, 0))
    return out


def ascent(b, steps):
    """The carp leaps from cloud to cloud whenever a tab is pulled, and then through the gate."""
    gx, gy = steps[-1]
    spots = [(L + 12, LOW + 22)] + [(x - (22 if k == 12 else 0), y - 8) for k, (x, y) in enumerate(steps)]
    pose = lambda x, y, a, k=1: f"transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.0f}deg) scale({k})"
    frames = [(0, pose(L - 30, LOW + 40, -30), "linear"), (b.when.nightfall + .4, pose(L - 30, LOW + 40, -30), "ease-out"), (b.when.nightfall + 1.3, pose(*spots[0], 0), "linear")]
    jumps = [(b.pulls[k] - .02, .46, spots[k], spots[k + 1], 15, 1) for k in range(13)] + [(b.full + LEAP, OPEN - LEAP, spots[-1], (gx, gy - 12), 12, .55)]
    for t, secs, (x1, y1), (x2, y2), high, small in jumps:
        top, n = min(y1, y2) - high, 8
        up, down = y1 - top, y2 - top
        turn = up ** .5 / (up ** .5 + down ** .5)                      # when it is highest
        for i in range(n + 1):
            u = i / n
            y = top + up * (1 - u / turn) ** 2 if u < turn else top + down * ((u - turn) / (1 - turn)) ** 2
            frames.append((t + secs * u, pose(x1 + (x2 - x1) * u, y, 0 if u in (0, 1) and small == 1 else -42 + 84 * u if u < .9 else 20, 1 + (small - 1) * u), "linear"))
    pix = {**stamp(CARP, CARP_COLORS, -17, -2), **{(x - 9, y - 11): v for (x, y), v in riders().items()}}
    fish = outline(pix, "#fff3d6")
    tail = {c: v for c, v in fish.items() if c[0] < -13}
    body = f'<g class="wag big">{draw(tail)}</g>{draw(big_first({c: v for c, v in fish.items() if c not in tail}))}'
    return b.tl.show([(b.when.nightfall + .4, b.full + OPEN)], b.tl.add(frames, body))


# ─────────────────────────────── the dragon ───────────────────────────
def smooth(points, n=8):
    """A curve through these points, as [(x, y)], with n points for every one of them."""
    out = []
    for i in range(len(points) - 1):
        p0, p1, p2, p3 = (points[min(len(points) - 1, max(0, i + k))] for k in (-1, 0, 1, 2))
        out += [tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(p0, p1, p2, p3)) for t in (j / n for j in range(n))]
    return out + [points[-1]]


def route(b, door, middle):
    """Its way: out of the gate, behind the flags, once around the book, in a circle over the city, and home through the gate: [(x, y, angle, whether it is behind the book there, which side of it is up, size)].
    Returns this, the seconds from one point to the next, and those until it leaves the circle."""
    (gx, gy), s = door, b.shape
    if s.fastened:
        around = [(gx + 12, 74, 0, -1), (gx, 44, 0, -1), (360, 27, 1, -1), (300, 33, 1, -1), (240, 26, 1, -1), (180, 33, 1, -1), (120, 26, 1, -1), (70, 32, 1, -1), (40, 54, 1, -1), (32, 100, 1, -1), (38, 150, 1, 1), (31, 205, 1, 1), (30, 255, 1, 1), (26, 305, 0, 1),
                  (34, 352, 0, 1), (68, 380, 0, 1), (130, 386, 0, 1), (190, 381, 0, 1), (250, 387, 0, 1), (310, 381, 0, 1), (370, 386, 0, 1), (424, 378, 0, 1), (454, 344, 0, 1), (457, 298, 0, 1), (451, 250, 1, 1), (446, 200, 1, 1), (450, 150, 1, -1), (445, 100, 1, -1), (440, 62, 1, -1), (425, 41, 0, -1), (408, 44, 0, -1), (402, 66, 0, -1), (392, 89, 0, -1), (356, 98, 0, -1), (304, 95, 0, -1)]
    else:
        around = [(gx + 12, 74, 0, -1), (gx + 20, 44, 0, -1), (416, 8, 1, -1), (380, -20, 1, -1), (320, -14, 1, -1), (260, -22, 1, -1), (200, -14, 1, -1), (140, -22, 1, -1), (86, -14, 1, -1), (60, 8, 1, -1), (56, 50, 0, -1), (60, 100, 0, -1), (55, 160, 0, 1), (61, 220, 0, 1), (55, 280, 0, 1),
                  (60, 340, 0, 1), (55, 400, 0, 1), (64, 446, 0, 1), (100, 462, 0, 1), (160, 458, 0, 1), (220, 464, 0, 1), (280, 458, 0, 1), (340, 464, 0, 1), (396, 456, 0, 1), (424, 424, 0, 1), (420, 370, 0, 1), (425, 310, 0, 1), (419, 250, 0, 1), (425, 190, 0, -1), (419, 130, 0, -1), (412, 84, 0, -1), (376, 64, 0, -1)]
    ring = [(middle + .5 + RING * math.cos(a), 142 + RING * math.sin(a), 0, -1) for a in (-math.tau * (i + 2) / 12 for i in range(35))]
    bend = middle + RING + .5
    home = [(bend + 4, 122, 0, 1), (bend + (gx - bend) * .28, 106, 0, 1), (bend + (gx - bend) * .7, 101, 0, 1), (gx - 5, gy - 18, 0, 1), (gx, gy - 9, 0, 1)]
    stops, n = [(gx, gy - 6, 0, -1), *around, *ring, *home], 8
    curve = smooth([p[:2] for p in stops], n)
    far, out = [0], []
    for p, q in zip(curve, curve[1:]):
        far.append(far[-1] + math.dist(p, q))
    steps = round(far[-1] / 21)
    step, i, turned = far[-1] / steps, 0, None
    for j in range(steps + 1):
        while i < len(far) - 2 and far[i + 1] < j * step:
            i += 1
        u = (j * step - far[i]) / (far[i + 1] - far[i] or 1)
        (x1, y1), (x2, y2) = curve[i], curve[i + 1]
        ahead, behind_ = curve[min(len(curve) - 1, i + 2)], curve[max(0, i - 1)]
        a = math.degrees(math.atan2(ahead[1] - behind_[1], ahead[0] - behind_[0]))
        turned = a if turned is None else turned + (a - turned + 180) % 360 - 180
        _, _, hidden, side = stops[min(len(stops) - 1, (i + n // 2) // n)]
        out.append((x1 + (x2 - x1) * u, y1 + (y2 - y1) * u, turned, hidden, side, max(.2, min(1, (far[-1] - j * step) / 60))))
    return out, step / SPEED, far[(len(around) + len(ring)) * n] / SPEED


def link(r, leg=False):
    """One link of its body, which flies to the right: gold, with a red crest on its back and a light belly."""
    cells = disc(.5, .5, r)
    pix = {c: "#f6bb3e" for c in cells}
    paint(pix, {c for c in cells if c[1] < -r * .35}, "#e9992f")
    paint(pix, {c for c in cells if c[1] > r * .4}, "#ffe7a8")
    paint(pix, {(x, y) for x, y in cells if (x - 1, y) not in cells}, "#c4661f")
    crest = {c: "#e5532d" for c in poly((-3, 1 - r), (2, 1 - r), (-2.5, -r - 1 - r * .55))}
    claw = stamp(LEG, {"y": "#e9992f", "c": "#fff6e2"}, -5, round(r) - 1) if leg else {}
    return draw({**crest, **claw, **pix})


def maw():
    """Its head, which looks to the right: antlers, a mane like flames, a round nose with long whiskers, and a beard."""
    gold, pale, red, dark, ink, tooth, pix = "#f6bb3e", "#ffe7a8", "#e5532d", "#b8371f", "#2a1420", "#fffaf0", {}
    horn = ((1, -6), (-3, -12)), ((-3, -12), (-8, -14)), ((2, -6), (-2, -12)), ((-2, -11), (1, -15)), ((4, -6), (2, -10)), ((-5, -13), (-6, -17))
    for color, tufts in ((red, ((-13, -9, -1, -7, 1, -1), (-17, -2, -2, -4, 0, 2), (-15, 5, -2, 0, 0, 5), (-10, 10, 0, 2, 4, 6))), (dark, ((-9, -5, 0, -5, 1, -1), (-12, 1, -1, -2, 1, 2), (-9, 7, 0, 1, 2, 5))), (pale, ((-2, 13, 1, 7, 5, 8), (2, 15, 5, 7, 9, 8), (8, 14, 8, 7, 12, 8)))):
        for x, y, *roots in tufts:
            pix.update({c: color for c in poly((x, y), roots[:2], roots[2:])})
    for color, cells in ((pale, set().union(*(line(*h) for h in horn))), ("#a52a26", poly((3, 1), (16, 2), (13, 7), (3, 6))), (pale, poly((1, 3), (13, 6), (14, 8), (10, 10), (2, 8))), (gold, disc(2, -1, 7, 6)), (gold, poly((4, -6), (11, -5), (18, -2), (19, 1), (15, 3), (4, 3))),
                         (gold, disc(16.5, -2.5, 3.2, 3)), ("#ffd56b", disc(16, -3.5, 2, 1.4)), ("#e08f2b", {(18, -2), (17, -1), (18, -1)} | disc(3, 1, 4, 3)), ("#ffd56b", disc(3, .5, 2.6, 2)), (tooth, disc(8, -2.5, 2.2, 2)), (red, poly((3, -7), (12, -8), (12, -4.500), (6, -3))),
                         (ink, {(8, -3), (9, -3), (8, -2), (9, -2)}), (tooth, {(6, 3), (9, 3), (12, 3), (15, 3), (6, 4), (15, 4), (12, 5)})):
        pix.update({c: color for c in cells})
    whiskers = line((19, 1), (24, 5)) | line((24, 5), (23, 10)) | line((23, 10), (18, 14)) | line((18, -6), (22, -10)) | line((22, -10), (19, -14))
    return {**{c: "#ffd27a" for c in whiskers}, **outline(pix, "#7c2a1a")}


def dragon(b, way, tick, begin):
    """All of its links follow each other on the same way, once behind the book and once in front of it. Returns both, its shapes and its keyframes."""
    loop = b.tl.total
    pct = lambda t: f"{t / loop * 100:.3f}%"
    css = ""
    for name, which in (("fore", 0), ("aft", 1)):
        steps = ""
        for i, (x, y, a, hidden, side, k) in enumerate(way):
            if i and which not in (hidden, way[i - 1][3], way[min(i + 1, len(way) - 1)][3]):
                continue                                               # it is in the other layer
            steps += f"{pct(i * tick)}{{opacity:{int(hidden == which)};transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.0f}deg) scale({k:.3g},{k * side:.3g})}}"
        css += f".{name}{{animation-name:{name}}}@keyframes {name}{{{steps}{pct((len(way) - 1) * tick + .02)},100%{{opacity:0;transform:translate(0,0)}}}}"
    sizes = [round(2 * (5.2 + 1.5 * min(1, i / 6) if i < 16 else 6.700 - 5 * ((i - 16) / (LINKS - 16)) ** 1.25)) / 2 for i in range(LINKS)]
    legs = {7, 9, 22, 24}
    kinds = sorted({(r, i in legs) for i, r in enumerate(sizes)})
    shapes = "".join(f'<g id="link{kinds.index(key_)}">{link(*key_)}</g>' for key_ in kinds)
    tuft = draw({c: "#e5532d" for c in poly((1, -1), (1, 2), (-9, 6), (-4, 1), (-11, 0), (-4, -1), (-9, -6))})
    shapes += f'<g id="maw">{draw(big_first(maw()))}</g><g id="gods">{draw(outline({(x - 10, y - 14): v for (x, y), v in riders().items()}, "#fff3d6"))}</g><g id="tuft">{tuft}</g>'
    layers = {}
    for name in ("fore", "aft"):
        body = ""
        for i in reversed(range(LINKS)):
            art = f'<use href="#maw"/>' if not i else ('<use href="#tuft"/>' if i == LINKS - 1 else "") + f'<use href="#link{kinds.index((sizes[i], i in legs))}"/>' + ('<use href="#gods"/>' if i == 8 else "")
            body += f'<g class="t {name}" style="animation-delay:{LEAD + begin + i * LINK / SPEED:.3f}s" opacity="0">{art}</g>'
        layers[name] = b.tl.show([(begin - .1, b.tl.total)], body)
    return layers["fore"], layers["aft"], shapes, css


def flash(b, x, y, last):
    """The light when the carp goes through the gate, and a smaller one when the end of the dragon is back behind it."""
    frames = [(0, "opacity:0;transform:scale(.1)", "linear")]
    for t, k in ((b.full + OPEN, 1), (last, .55)):
        frames += [(t - .06, "opacity:0;transform:scale(.1)", "ease-out"), (t + .1, f"opacity:1;transform:scale({.8 * k:g})", "ease-out"), (t + 1.1, f"opacity:0;transform:scale({1.7 * k:g})", "linear"), (t + 1.2, "opacity:0;transform:scale(.1)", "linear")]
    return b.tl.add(frames, f'<circle cx="{x}" cy="{y}" r="58" fill="url(#burst)"/>', f' opacity="0" style="transform-origin:{x}px {y}px"')


def pearl(b, x, door, leaves, last):
    """What a dragon plays with: it shines in the middle of the circle, and then flies ahead through the gate."""
    (gx, gy), pose = door, lambda x_, y, k: f"opacity:{min(1, k):g};transform:translate({x_:.1f}px,{y:.1f}px) scale({k:g})"
    frames = [(0, pose(x + .5, 142, 0), "linear"), (leaves - 2, pose(x + .5, 142, 0), "cubic-bezier(.2,.9,.3,1.3)"), (leaves - 1.5, pose(x + .5, 142, 1), "linear"), (leaves - .5, pose(x + .5, 142, 1), "ease-in"),
              (leaves - .12, pose(x + RING + 2, 112, .9), "linear"), (leaves + .1, pose(x + RING + (gx - x - RING) * .6, 99, .8), "ease-out"), (leaves + .35, pose(gx, gy - 9, .5), "linear"), (last, pose(gx, gy - 9, .5), "linear"), (last + .1, pose(gx, gy - 9, 0), "linear")]
    return b.tl.add(frames, f'<circle r="30" fill="url(#burst)"/>{draw({**{c: "#ffe9b0" for c in disc(0, 0, 8)}, **{c: "#fffaf0" for c in disc(-1.5, -1.5, 5)}})}', ' opacity="0"')


# ─────────────────────────────── the rest ─────────────────────────────
def emblems():
    """The picture that stands on a flag: a carp."""
    small = ["........aa...", "t....aaaaaa..", "tt..aaaaaaaa.", ".ttaacacacaea", ".taaacacacaaa", ".ttaacacacaaa", "tt..aaaaaaaa.", "t....aaaaaa..", "........aa..."]
    return {"*": at(0, 2, draw(big_first(stamp(small, {"a": "#f0663a", "t": "#ffb25a", "c": "#ffc873", "e": "#2a1420"}))))}


def defs(more):
    stops = lambda *some: "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in some)
    box = f'gradientUnits="userSpaceOnUse" x1="0" y1="{SURFACE}" x2="0"'
    return (f'<linearGradient id="deep" {box} y2="{HINGE}">{stops((0, "#a9e2d6", 1), (.4, "#63b9b6", 1), (1, "#2f8692", 1))}</linearGradient><linearGradient id="veil" {box} y2="302">{stops((0, "#4fb0b0", 0), (.5, "#3f9ba2", .16), (1, "#2a7f8c", .34))}</linearGradient>'
            f'<linearGradient id="stem" {box} y2="{SURFACE + 64}">{stops((0, "#43866a", 1), (.4, "#43866a", .8), (1, "#43866a", 0))}</linearGradient><linearGradient id="beam" {box} y2="{HINGE - 6}">{stops((0, "#f4fff4", .34), (1, "#f4fff4", 0))}</linearGradient><clipPath id="sheet"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath>' + light("heaven", "#ffc65a", .6) + light("burst", "#ffd98a", 1) + more)


def css(loop, day_gone, night_gone):
    """How the pieces move. `*_gone`: seconds after which a piece is reset, unseen."""
    return (kind(loop, "lit", "opacity:0", [(.18, "opacity:1")], night_gone)
            + kind(loop, "ripple", "opacity:0;transform:scale(.1,.04)", [(.08, "opacity:.9;transform:scale(.4,.1)"), (1.1, "opacity:0;transform:scale(2.2,.5)")], 1.3)
            + kind(loop, "bubble", "opacity:0;transform:translate(0,0)", [(.1, "opacity:.8;transform:translate(0,-3px)"), (1.2, "opacity:.8;transform:translate(3px,calc(var(--y)*.55))"), (2.1, "opacity:.5;transform:translate(-1px,var(--y))")], 2.15)
            + ".ripple{transform-box:fill-box;transform-origin:center}.swell{animation:swell 4s linear infinite}@keyframes swell{to{transform:translateX(16px)}}.bob{animation:bob 2.6s ease-in-out infinite alternate}@keyframes bob{from{transform:translateY(-1.5px)}to{transform:translateY(1.5px)}}"
            + ".wag{transform-origin:-8px 0;animation:wag .5s ease-in-out infinite alternate}.big{transform-origin:-13px 3px;animation-duration:.3s}@keyframes wag{from{transform:scaleX(1)}to{transform:scaleX(.55)}}")


class OngTao(Season):
    words = ("For the day of the Kitchen Gods a lake rises over the city by day, and every technology lets a carp into it, the bigger the busier its four weeks were. By night the three gods ride a carp up to heaven over thirteen clouds: for every technology one more, "
             "as much higher as those weeks had commits. Behind the gate the carp becomes a dragon, which flies once around the whole book. ")
    day, dark, hero = DAY, DARK, HERO
    longer, visitor, wet = 5.4, False, "n"
    flags, emblems = FLAGS, emblems()

    def tree(self, x, y, week, luck):
        """A cây nêu, the bamboo pole that is put up on this day, with its bent tip and what hangs from it."""
        high = 10 + int(luck * 3)
        return {**{(x, y - a): "k" for a in range(1, high + 1)}, (x + 1, y - high - 1): "k", (x + 2, y - high - 1): "k", (x + 3, y - high): "v", (x + 3, y - high + 1): "h", (x + 3, y - high + 2): "h", (x + 2, y - high + 2): "h",
                (x - 1, y - high): "v", (x - 2, y - high + 1): "v", (x + 1, y - high): "v", (x - 1, y - high + 3): "v", (x + 1, y - high + 4): "v"}

    def dress(self, b):
        steps, (x1, high, x2, _) = stairs(b), b.keep_off or (0, H, 0, 0)
        gx, gy = steps[-1]
        middle = min(MIDDLES, key=lambda x: (high < 142 + RING + 12 and x1 - RING - 14 < x < x2 + RING + 14, MIDDLES.index(x)))
        begin, (way, tick, circled) = b.full + OPEN + .05, route(b, (gx, gy), middle)
        fore, aft, shapes, moves = dragon(b, way, tick, begin)
        last = begin + (len(way) - 1) * tick + LINKS * LINK / SPEED        # when it is gone
        behind, near = shoal(b)
        bowl, water_ = flood(b, bubbles(b) + near)
        hat = stamp(HAT, {"k": "#2a1a2c", "g": "#ffcf5f", "n": "#5a3f58"}, 31, 66)
        basin = stamp(BASIN, {"c": "#eafff6", "G": "#ffd98a", "g": "#d99a3f", "y": "#ffe7a8", "d": "#a86a2a"}, 45, 78)
        return {"day": {"sky": "", "hills": water(b), "front": behind}, "night": {"sky": "", "hills": hills("n", b.starry), "front": "".join(stars()[:1]) + staircase(b, steps) + gate(b, gx, gy)},
                "near": water_, "behind": aft, "air": ascent(b, steps) + flash(b, gx, gy - 12, last) + pearl(b, middle, (gx, gy), begin + circled, last) + fore, "over": hat, "held": basin,
                "greeting": "ONG*TAO*23", "turned": b.full + OPEN + .5, "cheer": b.full + OPEN + 1.9,
                "defs": defs(bowl + shapes), "css": css(b.tl.total, b.when.dusk - b.when.hops + 1.6, b.dawn - b.pulls[0] + 2.1) + moves}
