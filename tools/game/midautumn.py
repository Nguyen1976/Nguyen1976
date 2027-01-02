"""The pop-up book at Trung thu, the Mid-Autumn Festival: the full moon of the eighth lunar month.

By day a star lantern is made, first the bamboo and then the red paper, and the sun is a mooncake. By night every tab also
sends a child with a lantern in its colour along the road behind the houses, and lifts the moon by one notch. Once the moon
is full, the banyan on the hill pulls out its roots and flies up there with Cuội holding on, as the old story has it.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# a city in the colours of young rice and jade, persimmon trees, and terraces that are ready for the harvest
DAY = {"sky": ("#84c0d8", "#d2e8e6", "#fdf0d0"), "hills": ("#f0dca8", "#e7cb8b"), "rows": ("#f4f3dc", "#e3ecd2", "#cae0c6", "#acd0b8", "#8dbca9", "#70a69a", "#578f89"), "best": "#dc4833", "hot": "#cc4630",
       "pane": ("#21474c", .23), "cast": ("#264741", .18), "trees": ("#f8cda3", "#f4b985", "#f0a469", "#ea8e52", "#e17841", "#d56536", "#c6542f"), "bloom": "#ffe2a6"}
DARK = {"sky": ("#0c1436", "#27306d", "#6c5c9d"), "trees": ("#94749a", "#876a91", "#795f87", "#6a537c", "#5b4770", "#4c3b64", "#3e3058"), "bloom": "#d79a7f"}
HERO = {"C": "#f4c04f", "P": "#e8694a", "Q": "#b94632"}
FLAGS = (("#d9503a", "#fff1d8"), ("#3f8a78", "#fff6dc"), ("#f0b748", "#8e2f27"))       # the three papers of a star lantern

LAMP = (388, 108)                              # the middle of the star lantern
FULL = 42                                      # the radius of the moon
ROAD, STEP = 218, (R - L) / 13                 # where the children walk, and how far apart
MOONS = (212, 160, 268, 300, 240, 186, 146)    # where the moon may come up, the usual place first
HILLTOPS = ((304, 197), (250, 196), (178, 185), (112, 183), (340, 188), (280, 196), (208, 193))      # and where the banyan may grow

CAKE = ["..#...#.#..", ".#....#..#.", "#....#....#", ".#..#....#.", "..#.#...#.."]
STAR = ["....#....", "....#....", "...###...", "#########", ".#######.", "..#####..", "..#####..", ".###.###.", ".#.....#."]
KIDS = [["..HHH...", ".HHHHH..", ".HHSSS..", "..SSS...", ".BBBB...", ".BBBBSS.", ".BBBB...", "..BBB..."],
        ["..HHH...", "HHHHHH..", "H.HSSS..", "..SSS...", "..BBB...", ".BBBBSS.", ".BBBB...", ".BBBBB.."],
        ["..CCC...", ".CCCCCC.", "..HSSS..", "..SSS...", ".BBBB...", ".BBBBSS.", ".BBBB...", "..BBB..."]]
STRIDE, STAND = ["..L.L...", ".L...L.."], ["...LL...", "...LL..."]
KID = {"H": "#17102f", "S": "#eeb592", "B": "#2a2260", "L": "#17102f", "C": "#c8563f"}
RABBIT = ["..E.E....", "..E.E....", "..EEE....", ".EEEEE...", ".EEEEEEE.", "..EEEEEEE", "..EEEEEEE", ".EEEEEEE."]
CUOI = [".HH...", ".SS...", "BBBS..", "BBBLL.", "BBLLLS"]
HANG = [["S...S", "S.HHS", "BBSSB", ".BBB.", ".BBB.", ".LLL.", ".L..L", "L...."], ["S...S", "S.HHS", "BBSSB", ".BBB.", ".BBB.", ".LLL.", "L..L.", "...L."]]
CUOI_COLORS = {"H": "#2a1b33", "S": "#f5c49c", "B": "#c0704a", "L": "#8a4f45"}
TREE = {"leaf": "#6fa06b", "lit": "#93bd7e", "deep": "#4f8160", "wood": "#8a6148", "bark": "#6b4838", "root": "#a67c5a"}
TREE_DARK = {"leaf": "#4b5f97", "lit": "#6a80b4", "deep": "#35457c", "wood": "#5b4a80", "bark": "#433568", "root": "#8273b0"}


# ─────────────────────────────── the pieces ───────────────────────────
def line(a, b):
    """A crooked row of pixels from a to b."""
    n = max(1, round(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
    return {(math.floor(a[0] + (b[0] - a[0]) * i / n), math.floor(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)}


def corners(r, inner=.4):
    """The ten corners of a five-pointed star around the middle of the pixel (0, 0), from the top on, clockwise."""
    return [(.5 + (inner if k % 2 else 1) * r * math.sin(math.pi * k / 5), .5 - (inner if k % 2 else 1) * r * math.cos(math.pi * k / 5)) for k in range(10)]


def point(k, pts, bright, dark):
    """One point of a star, folded along the middle."""
    return {**{c: bright for c in poly((.5, .5), pts[2 * k - 1], pts[2 * k])}, **{c: dark for c in poly((.5, .5), pts[2 * k], pts[2 * k + 1])}}


def star_lantern(lit=False):
    """A star lantern around (0, 0) as the pieces it is made of: [(second, how it comes, the point it grows from, its pixels)]."""
    bright, dark, fold, rim, heart = ("#ff8350", "#e8452f", "#ffe3a0", "#ffd36b", "#fff6d6") if lit else ("#ee5f42", "#c93d2f", "#f6c26b", "#dfa53e", "#ffd98a")
    pts, out = corners(19), []
    for k in range(5):                                                 # five sticks of bamboo, tied into a star
        a, b = pts[4 * k % 10], pts[(4 * k + 4) % 10]
        out.append((.38 * k, "gd", a, {c: "#b98a4c" for c in line(a, b)}))
    out.append((2.1, "od", (.5, .5), {c: rim for c in disc(.5, .5, 19.6) - disc(.5, .5, 18.3)}))
    for k in range(5):                                                 # then paper, one point after the other
        out.append((2.75 + .3 * k, "od", (.5, .5), paint(point(k, pts, bright, dark), line((.5, .5), pts[2 * k]), fold)))
    out.append((4.35, "od", (.5, .5), {c: heart for c in disc(.5, .5, 2.6)}))
    for x, y, color in ((-12, 16, "#e9b949"), (12, 16, "#e9b949"), (0, 20, "#58a07f")):
        pix = {(x, y + b): color for b in range(8)} | {(x + a, y + b): color for a in (-1, 1) for b in (2, 3, 4, 5)}
        out.append((4.6, "hd", (x + .5, y), paint(pix, {(x + a, y + 1) for a in (-1, 0, 1)}, "#d9503a")))
    return out


def mooncake():
    """The sun of this day: baked, with the mark that bakers press into the dough."""
    edge = {(x, y) for x in range(-16, 16) for y in range(-16, 16) if math.hypot(x + .5, y + .5) < 12.6 + 2.5 * abs(math.sin(6 * math.atan2(y + .5, x + .5))) ** .7}
    pix = {c: "#cd7f38" for c in edge}
    paint(pix, {(x, y) for x, y in edge if (x, y + 1) not in edge or (x, y + 2) not in edge}, "#ab602a")
    for cx, cy, r, color in ((0, 0, 11.4, "#dd943f"), (0, 0, 10.3, "#f0b45e"), (.6, .8, 9.6, "#eaa851")):
        paint(pix, disc(cx, cy, r), color)
    paint(pix, {(math.floor(7.6 * math.cos(a)), math.floor(7.6 * math.sin(a))) for a in (math.tau * (k + .5) / 8 for k in range(8))}, "#c98339")
    return draw(paint(pix, {(x - 5, y - 2) for y, row in enumerate(CAKE) for x, c in enumerate(row) if c == "#"}, "#a85c27"))


def banyan(pal):
    """A banyan with its hanging roots, standing on (0, 0)."""
    crown = disc(0, -19, 9, 6) | disc(-10, -15, 7.5, 5.2) | disc(10.5, -15.5, 7.5, 5.4) | disc(-4, -14, 9, 5) | disc(5, -13.5, 9, 4.6) | disc(-15, -12, 4, 3) | disc(16, -12.5, 3.6, 3)
    trunk = poly((-2.4, -12), (3, -12), (3, -4), (6.5, 0), (-6, 0), (-2.6, -4))
    pix = {(x, y): pal["root"] for x, a, b in ((-13, -11, -5), (-10, -10, -3), (-7, -10, -6), (-4, -10, -2), (6, -10, -3), (9, -11, -5), (12, -11, -2), (15, -10, -6)) for y in range(a, b)}
    paint(pix, trunk, pal["wood"])
    paint(pix, {(x, y) for x, y in trunk if (x - 1, y) not in trunk or (x * 3 + y * 2) % 7 == 0 and (x + 1, y) in trunk}, pal["bark"])
    paint(pix, crown, pal["leaf"])
    paint(pix, {(x, y) for x, y in crown if (x, y + 1) not in crown or (x, y + 2) not in crown}, pal["deep"])
    for spot in ((0, -21, 6, 2.6), (-11, -17, 4.6, 2), (11, -17.5, 4.6, 2.1), (-3, -15, 4, 1.6), (6, -14.6, 3.6, 1.4)):
        paint(pix, disc(*spot) & crown, pal["lit"])
    return pix


def emblems():
    """The two pictures that stand on flags: a star, and the moon with its rabbit."""
    pts, full = corners(6.9), disc(0, 0, 6.5)
    star_ = {c: v for k in range(5) for c, v in point(k, pts, "#ffdf7a", "#f2b53a").items()}
    moon_ = paint(paint({c: "#ffeec8" for c in full}, full - disc(1, -1, 6.3), "#f0cf98"), (disc(-2, -2.5, 1.7) | disc(2.6, 2, 2.1) | disc(-2.5, 3, 1.2)) & full, "#f0cf98")
    return {"*": at(6.5, 6.5, draw(star_)), "o": at(7, 7, draw(moon_))}


# ─────────────────────────────── the page that stands up ──────────────
def stage(b):
    """Where the moon and the banyan go: never behind the sign on the busiest day, and with few houses in front of the tree."""
    x1, _, x2, _ = b.keep_off or (0, 0, 0, 0)
    roofs = [c for pix in b.blocks.values() for c in pix if c[1] < 198]
    hidden = {(x, y): sum(abs(a - x) < 18 and y - 26 < c for a, c in roofs) // 40 for x, y in HILLTOPS}
    def cost(place):
        (mx, _), top = place
        behind = (x1 - FULL - 2 < mx < x2 + FULL + 2) + (x1 - 20 < top[0] < x2 + 20)
        return 1000 * behind + hidden[top] + 5 * (not 84 < abs(mx - top[0]) < 150)         # a flight that is neither too short nor too long
    return min((((mx, 134), top) for top in HILLTOPS for mx in MOONS if 64 < abs(mx - top[0]) < 200), key=cost)


def terraces(name, pal):
    """The hills in steps, and the road in front of them."""
    out = ""
    for k, color in enumerate(pal["hills"]):
        other = mix(color, "#b98a3e", .16) if name == "d" else mix(color, "#8d83d8", .1)
        out += f'<use href="#r{k}" y="-1" fill="{mix(color, "#ffffff", .5 if name == "d" else .22)}"/>' + "".join(f'<use href="#r{k}" y="{j * 5}" fill="{other if j % 2 else color}"/>' for j in range(8))
    road, edge = ("#d8b56c", "#f4dfa9") if name == "d" else ("#332c6a", "#6a61a8")
    return out + f'<path fill="{road}" d="M{L} {ROAD}H{R}V{HINGE}H{L}z"/><path fill="{edge}" d="M{L} {ROAD}H{R}v1H{L}z"/>'


def hang(color, body):
    """The star lantern on its thread."""
    return at(*LAMP, f'<g class="dangle"><path fill="{color}" opacity=".5" d="M.2 {TOP - LAMP[1]}h.6V-18h-.6z"/>{body}</g>')


def workshop():
    """The lantern while it is being made."""
    return hang("#7d6a55", "".join(f'<g class="t {how}" style="transform-origin:{x:.1f}px {y:.1f}px;animation-delay:{LEAD + .6 + when:.2f}s">{draw(pix)}</g>' for when, how, (x, y), pix in star_lantern()))


def lit_lantern():
    whole = {c: color for *_, pix in star_lantern(True) for c, color in pix.items()}
    return hang("#c9b8ff", f'<circle r="40" fill="url(#lan)"/>{draw(big_first(whole))}')


def hops(tl, when, body, n=5):
    return tl.add([(0, "transform:translateY(0)", "linear")] + [(when + .2 * k, f"transform:translateY({-4 * (k % 2)}px)", "ease-in" if k % 2 else "ease-out") for k in range(n)], body)


def moonrise(b, place, land):
    """The moon comes up from behind the hills, one notch for every tab; there is a rabbit on it."""
    full = disc(0, 0, FULL)
    pix = paint({c: "#ffebc4" for c in full}, full - disc(2.5, -2.5, FULL - 1), "#f6d7a2")
    for sea in ((-13, -17, 9, 6), (-21, -8, 7, 6), (6, -24, 7, 4), (17, -13, 9, 8), (24, 2, 6, 5), (-4, -6, 6, 4), (-27, 9, 5, 6)):
        paint(pix, disc(*sea) & full, "#f8dfb2")
    low = lambda k: f"transform:translateY({118 * (1 - k / 13):.1f}px)"
    notches = [(0, low(0), "linear")] + [f for k, t in enumerate(b.pulls) for f in ((t, low(k), "cubic-bezier(.2,.8,.35,1.25)"), (t + .7, low(k + 1), "linear"))]
    warm = b.tl.add([(0, "opacity:.75", "linear"), (b.pulls[0], "opacity:.75", "linear"), (b.pulls[-1] + .7, "opacity:0", "linear")], f'<path fill="#ffab5e" d="{area(full)}"/>')
    rabbit = hops(b.tl, land + .1, draw(stamp(RABBIT, {"E": "#dcb27c"}, -27, 14)))
    return at(*place, b.tl.add(notches, f'<circle r="98" fill="url(#halo)"/>{draw(pix)}{rabbit}{warm}'))


def departure(b, place, tree, land):
    """The banyan pulls out its roots and flies to the moon, with Cuội on them."""
    dx, dy = place[0] + 5 - tree[0], place[1] + 27 - tree[1]
    pose = lambda t, x=0, y=0, a=0: (t, f"transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.1f}deg)", "linear")
    up, steps = b.full + .8, [pose(0), pose(b.full + .1)] + [pose(b.full + .22 + .12 * k, a=3 * (-1) ** k) for k in range(5)]
    for k in range(13):
        u = k / 12
        steps.append(pose(up + (land - up) * u, dx * u * u * (3 - 2 * u), dy * u * u * (3 - 2 * u) - 22 * math.sin(math.pi * u ** .8), 7 * math.sin(math.tau * u) * (1 - u / 2)))
    tangle = {(x, y): TREE_DARK["root"] for x, n in ((-7, 3), (-5, 7), (-3, 4), (-1, 7), (1, 5), (3, 8), (5, 4)) for y in range(n)}
    flying = draw(tangle) + "".join(f'<g class="s{k}">{draw(stamp(rows, CUOI_COLORS, -5, 6))}</g>' for k, rows in enumerate(HANG))
    return at(*tree, b.tl.add(steps, b.tl.show([(up - .1, land)], flying) + draw(banyan(TREE_DARK)) + b.tl.show([(0, up - .1), (land, b.tl.total)], draw(stamp(CUOI, CUOI_COLORS, 6, -5)))))


def procession(b, land):
    """Thirteen children on the road: the first keeps pace with the lights in the city, and each lantern lights up with its tab."""
    spots = [L + STEP * (12.5 - k) + 4 for k in range(13)]             # where the lanterns are once everybody stands still
    homes = [round(x - 15.5) for x in spots]
    crowd = lambda pose: draw(big_first({c: v for k, x in enumerate(homes) for c, v in stamp(KIDS[k % 3] + pose(k), KID, x, ROAD - 10).items()}))
    walking = "".join(f'<g class="s{i}">{crowd(lambda k: (STRIDE, STAND)[(k + i) % 2])}</g>' for i in (0, 1))
    row = b.tl.show([(0, b.pulls[-1])], walking) + b.tl.show([(b.pulls[-1], b.tl.total)], crowd(lambda k: STAND))
    row += '<path fill="none" stroke="#c39a6a" stroke-width=".8" d="' + "".join(f"M{x + 6.5} {ROAD - 4.5}l9-14.5" for x in homes) + '"/>'
    for k, (x, hue) in enumerate(zip(homes, b.hues)):
        hue = carry(hue)
        row += at(x + 15, ROAD - 19, f'<g class="swing" style="animation-delay:-{k * .37:.2f}s"><use href="#star" fill="{mix(hue, "#2a2458", .6)}"/><g class="t lit" style="animation-delay:{LEAD + b.pulls[k]:.2f}s">'
                                     f'<circle cy="4" r="15" fill="url(#g{hue[1:]})"/><use href="#star" fill="{hue}"/><path fill="#fffbe6" d="M0 3h1v1h1v1h-1v1h-1v-1h-1v-1h1z"/></g></g>')
    start, away = b.pulls[0] - 1.4, STEP * (b.pulls[-1] - b.pulls[0] + 1.4) / LIT
    return f'<g clip-path="url(#sky)">{hops(b.tl, land + .2, b.tl.add([(0, move(-away, 0), "linear"), (start, move(-away, 0), "linear"), (b.pulls[-1], move(0, 0), "linear")], row))}</g>'


def defs(hues):
    return ("".join(f'<path id="r{k}" d="{d}"/>' for k, d in enumerate(ridges())) + f'<path id="star" d="{area({(x - 4, y) for y, row in enumerate(STAR) for x, c in enumerate(row) if c == "#"})}"/>'
            + "".join(light(f"g{hue[1:]}", hue, .7) for hue in sorted({carry(hue) for hue in hues})) + light("lan", "#ff7a3c", .6)
            + '<radialGradient id="halo"><stop offset=".4" stop-color="#ffe2a8" stop-opacity=".42"/><stop offset=".62" stop-color="#ffd79a" stop-opacity=".16"/><stop offset="1" stop-color="#ffd79a" stop-opacity="0"/></radialGradient>'
            + f'<clipPath id="sky"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath>')


def css(loop, day_gone, night_gone):
    """Keyframes that all pieces of a kind share, each with its own delay. `*_gone`: seconds after which a piece is reset, unseen."""
    pct = lambda t: f"{t / loop * 100:.3f}%"
    def kind(name, zero, steps, gone):
        *early, one = steps
        return (f".{name}{{animation-name:{name}}}@keyframes {name}{{0%{{{zero};animation-timing-function:ease-out}}" + "".join(f"{pct(t)}{{{state};animation-timing-function:ease-in-out}}" for t, state in early)
                + f"{pct(one[0])}{{{one[1]}}}{pct(gone)}{{{one[1]};animation-timing-function:step-end}}{pct(gone + .1)},100%{{{zero}}}}}")
    return (kind("gd", "transform:scale(0)", [(.45, "transform:scale(1)")], day_gone) + kind("od", "transform:scale(0)", [(.25, "transform:scale(1.14)"), (.45, "transform:scale(1)")], day_gone)
            + kind("hd", "transform:scaleY(0)", [(.3, "transform:scaleY(1.2)"), (.55, "transform:scaleY(1)")], day_gone) + kind("lit", "opacity:0", [(.3, "opacity:1")], night_gone)
            + f".dangle{{transform-origin:.5px {TOP - LAMP[1]}px;animation:dangle 6s ease-in-out infinite}}@keyframes dangle{{0%,100%{{transform:rotate(-2deg)}}50%{{transform:rotate(2deg)}}}}"
            + ".swing{transform-origin:.5px 0;animation:swing 1.9s ease-in-out infinite}@keyframes swing{0%,100%{transform:rotate(-9deg)}50%{transform:rotate(9deg)}}"
            + ".s0,.s1{animation:step .56s step-end infinite}.s1{opacity:0;animation-delay:-.28s}@keyframes step{0%{opacity:1}50%,100%{opacity:0}}")


class MidAutumn(Season):
    words = ("For Trung thu, the Mid-Autumn Festival, a star lantern is made by day. By night every technology sends a child with a lantern in its own colour, "
             "the full moon rises behind the city, and a banyan tree flies up to it with Cuội holding on to the roots. ")
    day, dark, hero = DAY, DARK, HERO
    longer, visitor, clear = 3.8, False, 193
    flags, emblems = FLAGS, emblems()

    def dress(self, b):
        place, tree = stage(b)
        land = b.full + 3.6                                            # when the banyan reaches the moon
        sunny, starry = {**b.sunny, **DAY}, {**b.starry, **DARK}
        cuoi = stamp(CUOI, CUOI_COLORS, 6, -5)
        toy = lambda face, heart: {(x + 46, y + 65): heart if abs(x - 4) + abs(y - 4) < 2 else face for y, row in enumerate(STAR) for x, c in enumerate(row) if c == "#"}
        glow = b.tl.add([(0, "opacity:0", "linear"), (DUSK + 1.6, "opacity:0", "ease-out"), (DUSK + 2.6, "opacity:1", "linear"), (b.dawn + .9, "opacity:1", "linear"), (b.dawn + 2, "opacity:0", "linear")],
                        f'<circle cx="50.5" cy="69.5" r="21" fill="url(#lan)"/>{draw(toy("#ff7846", "#fff3c9"))}', ' opacity="0"')
        return {"day": {"sky": arc("d", sunny, mooncake()), "hills": terraces("d", sunny), "front": clouds()[0] + at(*tree, draw({**banyan(TREE), **cuoi})) + workshop()},
                "night": {"sky": moonrise(b, place, land), "hills": terraces("n", starry), "front": stars()[0] + procession(b, land) + departure(b, place, tree, land) + lit_lantern()},
                "held": {**{c: "#c39a6a" for c in line((42, 81), (50, 64))}, **toy("#e2503a", "#f6c04a")}, "shine": glow,
                "greeting": "TRUNG*oTHU", "turned": land - .1, "cheer": land + .2,
                "defs": defs(b.hues), "css": css(b.tl.total, DUSK + 1.4, b.dawn - LIGHTS + 2.2)}
