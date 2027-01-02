"""The pop-up book on the first of April, the day of the April fish, as it is called in Vietnamese and in French.

It opens upside down, and the city hangs from above until the book swings round. Then the kitten walks off with a letter of the
name, and by night it wears the flag as a cape and hunts the moon over the roofs: for every tab the moon hops on to the next four
weeks, as high as they were busy, and the kitten leaps after it. When it has caught the moon at last, that is only a balloon.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# every weekday in a colour of the rainbow, and the sky has the wrong one
DAY = {"sky": ("#f2a7bd", "#fbd2cd", "#fdf0d6"), "hills": ("#cfe8d6", "#aed9c4"), "lawn": "#f6e6c4", "page": "#fdf6e4", "rows": ("#f8c9cc", "#f9d3a2", "#efe08f", "#b5dba6", "#8ccacb", "#83a6d8", "#9b86c9"), "best": "#f0567c", "hot": "#d8446a",
       "ink": "#4a3566", "soft": "#8c7a9c", "pane": ("#4a3566", .22), "cast": ("#4a3566", .16), "mist": ("#fffaf0", .5), "trees": ("#b4dcc0", "#9dd0b0", "#86c3a0", "#71b590", "#5ea781", "#4d9873", "#3e8965")}
DARK = {"sky": ("#171238", "#3a2a69", "#8b4f86"), "hills": ("#43386f", "#362d60"), "lawn": "#332c5c", "page": "#221d47", "soft": "#b3a8dc", "rows": ("#a0708a", "#987560", "#817c55", "#527a5e", "#396573", "#334b80", "#322e69"), "best": "#e8718f",
        "trees": ("#5d8f83", "#508278", "#44746d", "#3a6663", "#315859", "#284a4e", "#203c43"), "mist": ("#ff9ec0", .42)}
HERO = {"C": "#f6c445", "P": "#3fa79c", "Q": "#2c8078", "O": "#f0637f"}
FLAGS = (("#f0637f", "#fff3dc"), ("#f6c445", "#4a2f5e"), ("#4fb3a5", "#fffbe8"), ("#8a6fd0", "#fff3dc"))

TAKEN = 3                                      # the flag that the kitten takes
PUSH, THUD = 4.6, 5.5                          # when the book begins to swing round, and when it is the right way up
ENTER, GRAB, LEAVE, GONE = 7.1, 9.5, 9.8, 12.9 # the kitten on the string
CATCH, FLIGHT = .75, 3.1                       # seconds after the last tab when it has caught the moon, and how long that takes to run out of air

WALK = [["........O..O.", "O.......OOOO.", "O.......OEOE.", "OO......OOPO.", ".OOOOOOOOOOW.", "..OOOOOOOOW..", "..OOOOOOOO...", "..O.O...O.O..", ".O...O.O...O."],
        ["........O..O.", ".O......OOOO.", "O.......OEOE.", "OO......OOPO.", ".OOOOOOOOOOW.", "..OOOOOOOOW..", "..OOOOOOOO...", "...OO...OO...", "...O.....O..."]]
SPRING = ["..........O..O.", "..........OOOO.", "OO........OEOE.", "..OO.....OOOPO.", "...OOOOOOOOOW..", "...OOOOOOOOOOO.", "..OOOOOOOO...OO", ".OO............", "OO............."]
CAPE = [(7, 3), (6, 3), (5, 3), (7, 4), (6, 4), (5, 4), (4, 4), (4, 3), (3, 3), (3, 4), (2, 4), (3, 5), (2, 5), (1, 5)], [(8, 3), (7, 3), (6, 3), (7, 4), (6, 4), (5, 3), (4, 3), (5, 2), (4, 2), (3, 2), (2, 2), (2, 1), (1, 1), (3, 3)]
FISH = ["..b..", ".bbb.", ".ebb.", ".bsb.", ".bbs.", ".bsb.", "..b..", ".bbb.", "bb.bb"]
FISH_COLORS = {"b": "#6ec6d8", "s": "#4aa3ba", "e": "#2a2140"}
LIMP = ["...yyyy.....", ".yyyyyyyy...", "yyyyYyyyyyy.", "yyy..yyYyyyy", ".y.....yyyYy", ".........yy.", ".........yy.", "..........k."]
MOON, SHADE = "#ffe9c4", "#eccb9c"


# ─────────────────────────────── upside down ──────────────────────────
def swing(b):
    """The whole book: on its head at first, then it is pushed and swings round, and in the morning it turns over again."""
    middle = (TOP + b.shape.edge + 6) / 2
    pose = lambda a, x=1, y=1: f"transform:rotate({a}deg) scale({x},{y})"
    dawn = b.dawn
    frames = [(0, pose(-180), "linear"), (PUSH, pose(-180), "ease-in-out"), (PUSH + .16, pose(-174), "ease-in-out"), (PUSH + .36, pose(-188), "ease-in"), (PUSH + .62, pose(-95, .8, .8), "ease-out"), (THUD, pose(7), "ease-in-out"),
              (THUD + .16, pose(-3, 1.02, .97), "ease-in-out"), (THUD + .34, pose(1.5, 1, 1.01), "ease-in-out"), (THUD + .5, pose(0), "linear"),
              (dawn + .3, pose(0), "ease-in-out"), (dawn + .46, pose(-7), "ease-in"), (dawn + .74, pose(90, .8, .8), "ease-out"), (dawn + 1.06, pose(186), "ease-in-out"), (dawn + 1.24, pose(180), "linear")]
    return lambda body: b.tl.add(frames, body, f' style="transform-origin:{CX}px {middle:g}px"')


def dust(b):
    """What the book stirs up when it falls back into its place."""
    out, low = "", b.shape.edge + 8
    for side in (-1, 1):
        for i, (x, y, size) in enumerate(((0, 0, 1), (9, -4, .8), (-10, 1, .7))):
            out += at(CX + side * (R - CX + b.shape.out + 3 + x), low + y, f'<circle class="t puff" style="animation-delay:{LEAD + THUD - .05 + .07 * i:.2f}s" r="{9 * size:g}" fill="#e9d6b4" opacity="0"/>')
    return out


def cool_sun():
    """It wears sunglasses, because nothing can surprise it."""
    shades = {(x + s, y) for s in (-7, 1) for x in range(6) for y in range(-4, 0) if not (y == -1 and x in (0, 5))} | {(-1, -4), (0, -4), (-8, -4), (7, -4)}
    grin = {(-4, 3), (-3, 4), (-2, 5), (-1, 5), (0, 5), (1, 5), (2, 4), (3, 3)}
    return sun() + f'<path fill="#3a2a55" d="{area(shades)}"/><path fill="#fff" opacity=".8" d="M-6 -3h1v1h-1zM2 -3h1v1h-1z"/><path fill="#b9622f" d="{area(grin)}"/>'


# ─────────────────────────────── the kitten ───────────────────────────
def cat(rows, cape=None):
    pix = outline(stamp(rows, KITTEN_COLORS), "#fff6e2")
    return draw(paint(pix, cape, FLAGS[TAKEN % 4][0]) if cape else pix)


def theft(b):
    """It walks along the string, as if nothing were the matter, and takes a flag with it."""
    x, _ = hung(TAKEN)
    step = lambda a: f"transform:translate({a - 6:g}px,{string(min(max(a, 0), W)) - 9:.1f}px)"
    way = lambda a, z, t1, t2, n: [(t1 + (t2 - t1) * i / n, step(a + (z - a) * i / n), "linear") for i in range(n + 1)]
    walking = "".join(f'<g class="s{k}">{cat(rows)}</g>' for k, rows in enumerate(WALK))
    still, loot = cat(WALK[1]), at(13, 4, flag(NAME[TAKEN], 0, 0, *FLAGS[TAKEN % 4], {}))
    body = b.tl.show([(GRAB, GONE)], loot) + b.tl.show([(ENTER, GRAB - .5), (LEAVE, GONE)], walking) + b.tl.show([(GRAB - .5, LEAVE)], still)
    return b.tl.add([(0, step(-20), "linear"), *way(-20, x - 13, ENTER, GRAB - .5, 9), *way(x - 13, W + 30, LEAVE, GONE, 13)], body)


def stops(b):
    """Where the kitten lands and where the moon waits, for every tab: [(x, y of the roof, x and y of the moon)]."""
    roof, share = {}, [0] * 13
    for pix in b.blocks.values():
        for x, y in pix:
            roof[x] = min(y, roof.get(x, H))
    for d, n in b.days:
        share[b.part(d)] += n
    x1, high, x2, _ = b.keep_off or (0, H, 0, 0)
    far = math.ceil(8 * b.shape.crew[2])                               # half as long as the kitten
    out = []
    for k, n in enumerate(share):
        here = min(R - 22, max(L + 8, round(b.street[k])))
        x = min(range(max(L + 8, here - 90), min(R - 22, here + 90) + 1), key=lambda a: (x1 - far < a < x2 + far, abs(a - here)))      # on no roof from which it would hide the sign
        y = min(roof.get(x + a, HINGE) for a in range(-4, 5))
        mx, my = min(R - 15, x + 15), max(102, min(y - 27, 162 - 56 * n / (max(share) or 1)))
        if x1 - 14 < mx < x2 + 14 and my > high - 15:                  # never behind the sign on the busiest day
            mx, my = (mx, high - 16) if high - 16 >= 100 else (x1 - 16, my)
        out.append((x, y, round(mx), round(my)))
    return out


def toy_moon():
    """What the moon really is: it has a knot and a string."""
    return moon() + f'<path fill="{SHADE}" d="M-1 12h2v1h1v1h-4v-1h1z"/><path fill="#fff6e2" opacity=".8" d="M-.3 14h.7v6h.8v5h-.7v4h-.7v-4h.7v-4h-.8z"/>'


def moon_hops(b, stops_, caught):
    """It waits above the roofs of four weeks until the next tab is pulled."""
    spot = lambda k, low=0: f"transform:translate({stops_[k][2]}px,{stops_[k][3] + low}px)"
    frames = [(0, spot(0, 130), "linear"), (b.when.nightfall + .2, spot(0, 130), "cubic-bezier(.2,.8,.3,1.1)"), (b.when.lights - .5, spot(0), "linear")]
    for k in range(1, 13):
        frames += [(b.pulls[k], spot(k - 1), "cubic-bezier(.4,0,.3,1.25)"), (b.pulls[k] + .3, spot(k), "linear")]
    return f'<g clip-path="url(#sky)">{b.tl.add(frames, b.tl.show([(0, caught)], f"""<circle r="30" fill="url(#halo)"/>{moon()}"""))}</g>'


def chase(b, stops_, caught):
    """The kitten lands on a roof just when the moon has left."""
    jumps, (x, y) = [], (L - 34, 236)
    for k, (a, c, *_) in enumerate(stops_):
        jumps.append((b.pulls[k] + .18, .46, x, y, a, c, 15))
        x, y = a, c
    jumps.append((caught - .42, .42, x, y, stops_[-1][2], stops_[-1][3] + 27, 0))
    across, up, air = [(0, f"transform:translateX({L - 34}px)", "linear")], [(0, "transform:translateY(236px)", "linear")], []
    for t, secs, x1, y1, x2, y2, high in jumps:
        top = min(y1, y2) - high
        across += [(t, f"transform:translateX({x1}px)", "linear"), (t + secs, f"transform:translateX({x2}px)", "linear")]
        up += [(t, f"transform:translateY({y1}px)", UP), (t + secs / 2, f"transform:translateY({top}px)", DOWN), (t + secs, f"transform:translateY({y2}px)", "linear")]
        air.append((t, t + secs))
    rest = [(a, c) for (_, a), (c, _) in zip(air, air[1:])]
    size = b.shape.crew[2]
    body = f'<g transform="scale({size})">{at(-7, -8, b.tl.show(rest, cat(WALK[1], CAPE[0])))}{at(-8, -8, b.tl.show(air, cat(SPRING, CAPE[1])))}</g>'
    return b.tl.add(across, b.tl.add(up, body))


def fizzle(b, stops_, caught):
    """The moon loses its air: it whizzes through the picture with the kitten on its string, past the gap in the garland, and comes down on the kid's head."""
    (sx, sy), (hx, hy) = b.shape.rope(hung(TAKEN)[0], hung(TAKEN)[1] + 12), b.shape.seat(38, 62)
    points = [(stops_[-1][2], stops_[-1][3]), (352, 100), (300, 116), (262, 166), (312, 196), (356, 152), (318, 92), (262, 62), (sx, sy), (136, 50), (104, 98), (150, 146), (196, 112), (158, 70), (100, 44), (hx, hy)]
    curve, n = [], 4
    for i in range(len(points) - 1):
        p0, p1, p2, p3 = (points[min(len(points) - 1, max(0, i + k))] for k in (-1, 0, 1, 2))
        curve += [tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(p0, p1, p2, p3)) for t in (j / n for j in range(n))]
    curve.append(points[-1])
    last, frames, turned = len(curve) - 1, [], 0
    when = lambda i: caught + FLIGHT * i / last
    for i, (x, y) in enumerate(curve):
        (ax, ay), (cx, cy) = curve[max(0, i - 1)], curve[min(last, i + 1)]
        a = math.degrees(math.atan2(cx - ax, ay - cy))                 # the moon flies with its top first
        turned += (a - turned + 180) % 360 - 180
        frames.append((when(i), f"transform:translate({x:.1f}px,{y:.1f}px) rotate({turned if 0 < i < last else 0 if not i else round(turned / 360) * 360:.0f}deg)", "linear"))
    back = when(8 * n)                                                 # when it passes the gap
    k = b.shape.crew[2]
    shrink = b.tl.add([(0, "transform:scale(1)", "linear"), (caught, "transform:scale(1)", "ease-in"), (caught + FLIGHT, "transform:scale(.5)", "linear")], toy_moon())
    cats = f'<g transform="translate(0 22) scale({k}) rotate(-62) translate(-14 -3)">' + b.tl.show([(caught, back)], cat(SPRING, CAPE[1])) + b.tl.show([(back, caught + FLIGHT)], cat(SPRING)) + "</g>"
    puffs = "".join(at(round(curve[i][0]), round(curve[i][1]), f'<circle class="t puff" style="animation-delay:{LEAD + when(i) + .04:.2f}s" r="{6.5 - 3.5 * i / last:.1f}" fill="#fff3da" opacity="0"/>') for i in range(1, last - 2, 3))
    return puffs + b.tl.show([(caught, caught + FLIGHT)], b.tl.add([(0, frames[0][1], "linear"), *frames], cats + shrink)), back


def home(b, land):
    """What the two on the tab look like: first the kid has a fish on its back, and in the end a moon on its head, and the kitten has the fish."""
    fish = draw(outline(stamp(FISH, FISH_COLORS, 26, 74), "#fff6e2")) + '<path fill="#fff6e2" d="M28 72h3v3h-3z"/>'
    limp = {c: MOON if v == "y" else SHADE for c, v in {(x + 33, y + 65): v for y, row in enumerate(LIMP) for x, v in enumerate(row) if v != "."}.items()}
    rag = b.tl.add([(0, "transform:scaleY(1)", "linear"), (land, "transform:scaleY(1.9)", "ease-out"), (land + .16, "transform:scaleY(.7)", "ease-in-out"), (land + .34, "transform:scaleY(1)", "linear")], draw(outline(limp, "#fff6e2")), f' style="transform-origin:0 72px"')
    prey = {(x + 27, y + 79): FISH_COLORS[v] for x, y, v in ((0, 1, "b"), (1, 0, "b"), (1, 1, "e"), (1, 2, "b"), (2, 0, "b"), (2, 1, "s"), (2, 2, "b"), (3, 1, "b"), (4, 0, "b"), (4, 2, "b"))}
    hop = b.tl.add([(0, "transform:translate(0,0)", "linear"), (land, "transform:translate(14px,-16px)", "ease-in"), (land + .3, "transform:translate(0,0)", "linear")], draw(outline({**stamp(KITTEN, KITTEN_COLORS, 19, 77), **prey}, "#fff6e2")))
    gone = b.dawn + .9
    return b.tl.show([(0, land + .15), (gone, b.tl.total)], fish, 1) + b.tl.show([(land, gone)], rag + hop)


def emblems():
    """The picture that stands on a flag: a fish."""
    rows = [".....bb......", "..bbbbbbb...b", ".bbbbbsbbb.bb", "bbebbbbsbbbbb", "bbbbbbbsbbbb.", ".bbbbbsbbb.bb", "..bbbbbbb...b", "....bb......."]
    return {"*": at(0, 2, draw(big_first(stamp(rows, {"b": "#fff3dc", "s": "#f0a0b0", "e": "#4a2f5e"}))))}


def defs():
    return f'<clipPath id="sky"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath>' + light("halo", "#ffe2a8", .5)


def css(loop):
    return (kind(loop, "puff", "opacity:0;transform:scale(.2)", [(.05, "opacity:.9;transform:scale(.5)"), (.75, "opacity:0;transform:scale(1.5)")], .9)
            + ".s0,.s1{animation:step .36s step-end infinite}.s1{opacity:0;animation-delay:-.18s}@keyframes step{0%{opacity:1}50%,100%{opacity:0}}")


class AprilFools(Season):
    words = ("On the first of April the book opens upside down, and the kitten walks off with a letter of the name. By night it hunts the moon over the roofs: for every technology the moon hops on to the next four weeks, "
             "as high as they were busy, until the kitten has caught it, and it is only a balloon. ")
    day, dark, hero, kitten = DAY, DARK, HERO, None
    wait, longer, visitor = .6, 2.6, False
    flags, emblems = FLAGS, emblems()

    def tree(self, x, y, week, luck):
        """The trees have stayed on their heads."""
        return {(x, y - 7): "k", (x, y - 8): "k", (x - 1, y - 9): "k", (x + 1, y - 9): "k", **{c: "v" for c in disc(x + .5, y - 3, 2.6, 3.2)}}

    def dress(self, b):
        spots, caught = stops(b), b.full + CATCH
        land = caught + FLIGHT
        flying, back = fizzle(b, spots, caught)
        return {"day": {"sky": arc("d", b.sunny, cool_sun())}, "night": {"sky": "", "front": "".join(stars()) + moon_hops(b, spots, caught)},
                "air": dust(b) + b.tl.show([(b.pulls[0], caught)], chase(b, spots, caught)) + flying, "book": swing(b), "rope": theft(b), "gone": (TAKEN, GRAB, back), "shine": home(b, land),
                "greeting": "APRIL*FOOL", "turned": back - .5, "cheer": land, "jumps": (PUSH + .5, land + .1, *(() if b.shape.fastened else (b.dawn + .7,))), "defs": defs(), "css": css(b.tl.total)}
