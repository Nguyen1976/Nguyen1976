"""The pop-up book in summer.

By day a kite flies over the city, until a downpour tears it off its string. When the rain lets up, every tab that is pulled
adds a band in its own colour to a rainbow. The page stays wet, so the city and its lights stand on their heads in it.
By night every tab also lets out a few fireflies, and once all of them are there they gather into a new kite.
"""
import colorsys
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# from sand to deep water, green hills, flame trees in flower, and a night that is more blue than purple
DAY = {"sky": ("#62bbdd", "#c2e6e6", "#fff2cd"), "hills": ("#bcdca6", "#9acb97"), "lawn": "#cfe0b4", "rows": ("#fbf2da", "#e3efe3", "#c4e1e2", "#9dccda", "#77b3cf", "#5795be", "#4179a6"), "best": "#ffb02e", "hot": "#dc4a38", "soft": "#7d6c62",
       "pane": ("#123f5e", .22), "cast": ("#173c58", .18), "trees": ("#b9d6a4", "#a3ca96", "#8bbd88", "#72ae7b", "#5a9d70", "#468b65", "#367859"), "bloom": "#ee513f"}
DARK = {"sky": ("#0b1735", "#1a3867", "#3f7688"), "hills": ("#33617f", "#295170"), "lawn": "#20385f", "page": "#172a50", "soft": "#9db6dc", "rows": ("#6392b3", "#507ea3", "#406a93", "#335783", "#284673", "#1f3763", "#182b53"),
        "trees": ("#4f8790", "#437a87", "#386c7c", "#2e5e70", "#255063", "#1d4356", "#163749"), "bloom": "#9c4a68"}
HERO = {"C": "#ffcf5a", "P": "#35aaa4", "Q": "#23817f"}
FLAGS = (("#ee5d49", "#fff6e2"), ("#ffc750", "#35506b"), ("#3aa79f", "#fff6e2"))

HAND = (40, 81)                                # the hand that holds the string
SUN = (380, 110)
LOW, BAND = 250, 3                             # the middle of the rainbow, which is below the fold, and how wide each of its bands is
WET, DEEP = 302, 34                            # where the wet part of the page begins, and how far the city reaches down into it
KITE = ((0, -17), (14, 0), (0, 24), (-14, 0))  # its corners around the crossing of the two sticks, before it leans over
TAIL = ((0, 24), (-1, 32), (5, 38), (3, 46), (9, 52), (8, 60))
LEAN = math.radians(24)


def lean(x, y, k=1):
    """A point of the kite once it leans on the wind."""
    return k * (x * math.cos(LEAN) - y * math.sin(LEAN)), k * (x * math.sin(LEAN) + y * math.cos(LEAN))


def stage(b):
    """Where the rainbow and the kite go: neither of them may end up behind the sign on the busiest day."""
    x1, y1, x2, _ = b.keep_off or (0, 0, 0, 0)
    sign = [(x, y) for x in range(x1 - 2, x2 + 3, 2) for y in range(y1, y1 + 36, 2)]
    crossed = lambda cx, r: sum(r - 13 * BAND - 2 < math.hypot(x - cx, y - LOW) < r + 2 for x, y in sign)
    bow = min(((500 * crossed(cx, r) + abs(cx - CX) * 1.5 + 153 - r, cx, r) for r in range(153, 120, -2) for cx in range(CX - 40, CX + 41, 4) if math.hypot(SUN[0] - cx, SUN[1] - LOW) > r + 24))[1:]
    return bow, min((150, 166, 134, 182, 198, 214), key=lambda x: x1 - 28 < x < x2 + 28)


# ─────────────────────────────── by day ───────────────────────────────
def blaze():
    """The sun at its hottest: two wheels of rays that turn against each other."""
    ray = lambda a, r1, r2, w: poly(*((r * math.cos(a) - q * math.sin(a), r * math.sin(a) + q * math.cos(a)) for r, q in ((r1, -w), (r2, 0), (r1, w))))
    wheel = lambda n, shift, *size: set().union(*(ray(math.tau * (k + shift) / n, *size) for k in range(n)))
    return (f'<circle r="44" fill="url(#heat)"/><g class="turn">{draw({c: "#ffcf5f" for c in wheel(8, 0, 11, 24, 4.6)})}</g><g class="back">{draw({c: "#ff9d4a" for c in wheel(8, .5, 10, 19.5, 4.4)})}</g>'
            + draw(paint(paint({}, disc(0, 0, 12.5), "#ffb534"), disc(-.5, -.5, 10), "#ffd869")))


def spectrum(hues):
    """The place of every technology in a rainbow: by its colour, from red on the outside to violet, and white comes last."""
    def place(k):
        rgb = [int(hues[k][i:i + 2], 16) / 255 for i in (1, 3, 5)]
        return max(rgb) - min(rgb) < .15, (colorsys.rgb_to_hls(*rgb)[0] + .08) % 1
    return {k: j for j, k in enumerate(sorted(range(len(hues)), key=place))}


def rainbow(b, cx, r):
    """A wheel of thirteen paper bands. Each waits below the horizon and is turned up when its tab is pulled, to where its colour belongs."""
    out = ""
    for k, j in spectrum(b.hues).items():
        far = r - j * BAND
        cells = {(x, y) for x in range(-far, far) for y in range(-far, 0) if far - BAND <= math.hypot(x + .5, y + .5) < far}
        out += f'<g class="t band" style="animation-delay:{LEAD + b.when.hops + k * HOP:.2f}s"><path fill="{mix(b.hues[k], "#fff3dc", .22)}" d="{area(cells)}"/></g>'
    return f'<g clip-path="url(#sky)">{at(cx, LOW, out)}</g>'


def curtain(b, storm, clear):
    """Rain clouds that close over the page from both sides, like the curtain of a theatre, and open again."""
    out, rnd = "", _rng("storm")
    gloom = b.tl.add([(0, "opacity:0", "linear"), (storm, "opacity:0", "ease-in-out"), (storm + 1, "opacity:1", "linear"), (clear, "opacity:1", "ease-in-out"), (clear + 1.6, "opacity:0", "linear")],
                     f'<rect x="{L}" y="{TOP}" width="{R - L}" height="{HINGE - TOP}" fill="#6f8ea3" opacity=".42"/>', ' opacity="0"')
    for layer, (color, low, late) in enumerate((("#c9d6db", 121, 0), ("#b0c2cc", 109, .12), ("#9bb0bd", 96, .24))):
        for side in (-1, 1):
            x, puffs = CX + 2 * side, disc(SUN[0], low - 2, 34, 18) if side > 0 and not layer else set()
            for y in range(TOP + 4, low - 10, 13):                     # the edge that goes ahead
                puffs |= disc(CX + side * (9 * next(rnd) - 5), y, 15 + 5 * next(rnd), 11)
            while L - 30 < x < R + 30:                                 # and the one below
                wide = 17 + 11 * next(rnd)
                puffs |= disc(x, low - 9 * next(rnd), wide, 11 + 6 * next(rnd))
                x += side * wide * 1.15
            solid = range(L - 30, CX + 3) if side < 0 else range(CX - 3, R + 30)
            cells = {c for c in puffs if c[1] >= TOP} | {(x, y) for x in solid for y in range(TOP, low - 8)}
            rim = {(x, y) for x, y in cells if (x, y + 2) not in cells and y > 88}      # none behind the quote
            body = f'<path fill="#31566b" opacity=".13" d="{area({(x, y + 3) for x, y in rim} - cells)}"/><path fill="{color}" d="{area(cells - rim)}"/><path fill="{mix(color, "#55788e", .38)}" d="{area(rim)}"/>'
            gone = side * (max(x for x, _ in cells) - L + 5 if side < 0 else R + 5 - min(x for x, _ in cells))
            away = f"transform:translateX({gone}px)"
            out += b.tl.add([(0, away, "linear"), (storm + late, away, "cubic-bezier(.3,.6,.4,1)"), (storm + late + 1.1, "transform:translateX(0)", "linear"), (clear - late, "transform:translateX(0)", "cubic-bezier(.5,0,.7,.5)"), (clear - late + 1.6, away, "linear")],
                            body, f' transform="translate({gone} 0)"')
    return gloom, f'<g clip-path="url(#sky)">{out}</g>'


def rain(shape, name, n, size, secs, faint):
    """Rain without end: a sheet of streaks, drawn twice, that slides down by its own height and a little to the left."""
    wide, high = shape.right - shape.left, shape.low - shape.top
    rnd, tall, aside = _rng(name), high + 12, 46
    spots = [(shape.left + int(next(rnd) * (wide + aside)), shape.top + int(next(rnd) * tall)) for _ in range(round(n * wide * high / (W * H)))]
    half_ = size // 2
    d = "".join(f"M{x + a} {y + b}h1v{half_}h-1zM{x + a - 1} {y + b + half_}h1v{half_}h-1z" for x, y in spots for a, b in ((0, 0), (aside, -tall)))
    return f'<path class="pour" style="--x:{-aside}px;--y:{tall}px;animation-duration:{secs}s" fill="#eef8ff" opacity="{faint}" d="{d}"/>'


def drips(b, pour, clear):
    """Rings where drops hit the page."""
    rnd, out, half = _rng("drips"), "", b.shape.half
    for k in range(15):
        y = 307 + int(next(rnd) * (b.shape.edge - 312))
        x = L - half(y) + 10 + (k + next(rnd)) / 15 * (R - L + 2 * half(y) - 20)
        out += at(round(x), y, f'<use href="#drip" class="drip" style="animation-delay:-{next(rnd):.2f}s"/>')
    return b.tl.add([(0, "opacity:0", "linear"), (pour + .2, "opacity:0", "linear"), (pour + .7, "opacity:1", "linear"), (clear + .2, "opacity:1", "linear"), (clear + 1.6, "opacity:0", "linear")], out, ' opacity="0"')


def kite():
    """The kite of paper: four panels, two sticks, and a tail with bows."""
    top, right, low, left = (lean(*c) for c in KITE)
    pix = {}
    for color, a, c in (("#ee5440", left, top), ("#ffc845", top, right), ("#ee5440", right, low), ("#ffc845", low, left)):
        paint(pix, poly((0, 0), a, c), color)
    paint(pix, line(top, low) | line(left, right), "#a9443a")
    tail = [lean(*c) for c in TAIL]
    string = {c for a, c_ in zip(tail, tail[1:]) for c in line(a, c_)}
    bows = {}
    for k, (x, y) in enumerate(tail[1::2]):
        x, y = math.floor(x), math.floor(y)
        bows.update({(x + a, y + c): ("#3aa79f", "#ee5440", "#ffc845")[k] for a in (-3, -2, -1, 1, 2, 3) for c in ((-1, 0, 1) if abs(a) > 1 else (0,))})
    return f'<g class="tail" style="transform-origin:{tail[0][0]:.1f}px {tail[0][1]:.1f}px">{draw({**{c: "#8a5a4a" for c in string - set(pix)}, **bows})}</g>{draw(pix)}'


def flying(b, x, y, storm, snap):
    """The kite on its string, until the string breaks and the wind takes it out of the book."""
    (hx, hy), dawn = b.shape.seat(*HAND), b.dawn
    cord = f'<path fill="none" stroke="#fff8e6" stroke-width=".7" opacity=".85" d="M{hx + .5} {hy}Q{(hx + x) / 2 + 8} {(hy + y) / 2 + 9} {x + .5} {y + .5}"/>'
    cord = b.tl.add([(0, "opacity:1;transform:rotate(0deg)", "linear"), (snap, "opacity:1;transform:rotate(0deg)", "ease-in"), (snap + .7, "opacity:0;transform:rotate(38deg)", "step-end"), (dawn + .5, "opacity:0;transform:rotate(0deg)", "ease-in-out"), (dawn + 1.5, "opacity:1;transform:rotate(0deg)", "linear")],
                    cord, f' style="transform-origin:{hx}px {hy}px"')
    go = lambda t, dx, dy, a, o=1, e="linear": (t, f"opacity:{o};transform:translate({dx}px,{dy}px) rotate({a}deg)", e)
    path = [go(0, 0, 0, 0), go(storm + .2, 0, 0, 0, e="ease-in-out"), go(storm + .45, 3, 3, 14, e="ease-in-out"), go(storm + .7, -2, -2, -12, e="ease-in-out"), go(snap, 4, 2, 16, e="ease-in"), go(snap + .5, 62, 22, 96), go(snap + .9, 128, 14, 190), go(snap + 1.3, 200, -18, 262),
            go(snap + 1.7, 278, -52, 350), go(snap + 2.2, 380, -120, 450, e="step-end"), go(snap + 2.3, 0, 0, 0, 0), go(dawn + .5, 0, 0, 0, 0, "ease-in-out"), go(dawn + 1.5, 0, 0, 0)]
    return f'<g class="launch" style="transform-origin:{hx}px {hy}px"><g class="fly" style="transform-origin:{hx}px {hy}px">{cord}{at(x, y, b.tl.add(path, kite()))}</g></g>'


def leaf(b, pour, clear):
    """A lotus leaf that keeps two heads dry."""
    crown = {(x, y) for x, y in disc(36, 66, 18, 12) if y < 62 + (abs(x - 36) % 6 < 3) + (abs(x - 36) > 14)}
    pix = {c: "#6bb066" for c in crown}
    paint(pix, {(x, y) for x, y in crown if (x, y + 1) not in crown or (x, y + 2) not in crown}, "#458a55")
    paint(pix, {(x, y) for x, y in crown if (x, y - 1) not in crown}, "#a4d684")
    paint(pix, {c for a in (22, 29, 36, 43, 50) for c in line((36, 54), (a, 62)) if c in crown and (c[0], c[1] + 2) in crown}, "#8cc878")
    stem = {(x, y): "#458a55" for x, y in line((42, 82), (42, 76)) | line((42, 75), (38, 62)) if (x, y) not in crown}
    shut, open_ = "opacity:0;transform:scale(.2)", "opacity:1;transform:scale(1)"
    return b.tl.add([(0, shut, "step-end"), (pour - .1, "opacity:1;transform:scale(.2)", "cubic-bezier(.2,.9,.3,1.3)"), (pour + .3, open_, "linear"), (clear + .5, open_, "ease-in"), (clear + .8, shut, "linear")], draw(outline({**stem, **pix}, "#fff6e2")), ' opacity="0" style="transform-origin:42px 82px"')


def shades(b, storm, clear):
    """Sunglasses, for as long as the sun is out."""
    dark = {(x, 75): "#2a2140" for x in range(35, 41)} | {(x, 76): "#2a2140" for x in (36, 37, 39, 40)} | {(36, 75): "#8f86c4", (39, 75): "#8f86c4"}
    return b.tl.show([(0, storm + .6), (clear + 1.6, b.when.dusk + .8)], draw(dark), 1)


# ─────────────────────────────── the wet page ─────────────────────────
def mirror(b):
    """The city upside down in front of itself, as (houses of every weekday, lights of every tab), each in two states that take turns like ripples."""
    lit, seen = {c: k for k, cells in enumerate(b.lights) for c in cells}, {}
    for (row, _), pix in sorted(b.blocks.items()):                     # from the back, because what is nearer hides the rest here as well
        for glass in (False, True):
            for (x, y), what in pix.items():
                deep = (2 * base(row) - 1 - y - WET) * .8
                if (what == "w") == glass and 0 <= deep < DEEP:
                    seen[x, int(deep)] = row, what, lit.get((x, y)) if glass else None
    k = b.shape.date
    printed = {(x + a, y) for name, x in b.months for a in range(-2, math.ceil(fine_width(name) * k) + 2) for y in range(1, 4 + math.ceil(7 * k))}
    houses, lights = [{}, {}], [[set() for _ in b.lights] for _ in (0, 1)]
    for (x, y), (row, what, k) in seen.items():
        for turn in (0, 1):
            a = x + round((.4 + 1.8 * y / DEEP) * math.sin(y * 1.3 + turn * math.pi))
            if (y + turn) % 3 or y < 2:                                # the page shows through in stripes
                houses[turn].setdefault((row, "b" if what == "w" else what), set()).add((a, WET + y))
            if k is not None:                                          # no light behind the names of the months
                lights[turn][k] |= {(a, WET + y + i) for i in (0, 1) if (a, y + i) not in printed}
    return houses, lights


def puddle(b, pour, clear):
    """What the wet page shows by day and by night. It fades toward the edge, and the numbers are printed on top of it."""
    houses, lights = mirror(b)
    low, half = WET + DEEP + 1, b.shape.half
    fade = lambda name: f'<path fill="url(#{name}dry)" d="M{L - half(WET):.1f} {WET}H{R + half(WET):.1f}L{R + half(low):.1f} {low}H{L - half(low):.1f}z"/>'
    city = lambda name: "".join(f'<g class="s{turn}">' + "".join(f'<g class="{name}{row}">' + (f'<path id="w{turn}{row}{what}" class="{what}" d="{area(cells)}"/>' if name == "d" else f'<use href="#w{turn}{row}{what}"/>') + "</g>" for (row, what), cells in sorted(houses[turn].items())) + "</g>" for turn in (0, 1))
    hinge, flat_, up = f' style="transform-origin:0 {WET}px"', "transform:scaleY(0)", "transform:scaleY(1)"      # the reflection folds together with the city
    day = b.tl.add([(0, f"opacity:0;{up}", "linear"), (pour + .4, f"opacity:0;{up}", "ease-in-out"), (pour + 2.4, f"opacity:1;{up}", "linear"), (b.when.dusk + .1, f"opacity:1;{up}", "ease-in"), (b.when.dusk + .5, f"opacity:1;{flat_}", "linear")], f'<g class="day" opacity=".45">{city("d")}</g>', hinge) + fade("d")
    night = b.tl.add([(0, flat_, "linear"), (b.when.nightfall + .3, flat_, "ease-out"), (b.when.nightfall + .9, up, "linear"), (b.dawn + .1, up, "ease-in"), (b.dawn + .5, flat_, "linear")], f'<g class="night" opacity=".75">{city("n")}</g>', hinge)
    shine = ""
    for k in range(len(b.lights)):
        when = b.pulls[k - 1] if k else b.when.nightfall + 1.5
        if lights[0][k]:
            shine += b.tl.add([(0, "opacity:0", "linear"), (when, "opacity:0", "ease-out"), (when + .4, "opacity:1", "linear"), (b.dawn - .3, "opacity:1", "linear"), (b.dawn, "opacity:0", "linear")], "".join(f'<path class="s{turn}" fill="#ffd489" d="{area(lights[turn][k])}"/>' for turn in (0, 1)), ' opacity="0"')
    return {"day": day + drips(b, pour, clear), "night": f'{night}<g opacity=".9">{shine}</g>{fade("n")}'}


# ─────────────────────────────── by night ─────────────────────────────
def shape():
    """The kite of fireflies around the crossing of its sticks: fifty-two places, and the lines between them."""
    along = lambda a, c, n, ends=0: [(a[0] + (c[0] - a[0]) * (k + ends) / (n + ends), a[1] + (c[1] - a[1]) * (k + ends) / (n + ends)) for k in range(n)]
    big = lambda x, y: tuple(map(round, lean(x, y, 1.5)))
    top, right, low, left = KITE
    spots = along(top, right, 5) + along(right, low, 7) + along(low, left, 7) + along(left, top, 5) + along(top, low, 6, 1) + along(left, right, 5, 1)
    tail = [(0, 24), (-1.5, 28), (-1, 32), (2, 35), (5, 38), (5, 42), (3, 46), (4, 50), (8, 53), (11, 56)]
    spots += tail[1:] + [(x + a, y) for x, y in (tail[2], tail[4], tail[6], tail[8]) for a in (-4, 4)]
    path = lambda pts: "M" + "L".join(f"{x + .5} {y + .5}" for x, y in (big(*p) for p in pts))
    return [big(*p) for p in spots], path((top, right, low, left, top, low)) + path((left, right)) + path(tail)


def fireflies(b, kx, ky, goal, gather):
    """Four fireflies for every tab: they come up from the roofs it lights and roam about, until all of them fly to their places in the kite."""
    x1, y1, x2, _ = b.keep_off or (0, 0, 0, 0)
    rnd, taken, out = _rng("fireflies"), [], ""
    order = sorted(range(52), key=lambda k: next(rnd))
    for k, hue in enumerate(b.hues):
        hue = glowing(hue)
        for j in range(4):
            best = None
            for _ in range(24):                                        # the loneliest of some random places
                x, y = b.street[k] - 46 + 92 * next(rnd), 212 - 116 * next(rnd) ** 1.2
                x = min(max(x, L + 12), R - 12)
                lonely = min([math.hypot(x - a, y - c) for a, c in taken], default=99) - 99 * (x1 - 14 < x < x2 + 14 and y1 - 10 < y < y1 + 44)
                best = max(best or (lonely, x, y), (lonely, x, y))
            x, y = round(best[1]), round(best[2])
            taken.append((x, y))
            u, v = goal[order[4 * k + j]]
            start = b.street[k] - 10 + 20 * next(rnd), 208
            out += (f'<g class="t gather" style="--x:{kx + u - x}px;--y:{ky + v - y}px;animation-delay:{LEAD + gather + .5 * next(rnd):.2f}s">' + at(x, y, f'<g class="t rise" style="--x:{start[0] - x:.0f}px;--y:{start[1] - y}px;animation-delay:{LEAD + b.pulls[k] + .1 + .12 * j:.2f}s">'
                    f'<g class="t roam{int(next(rnd) * 8)}"><circle r="8" fill="url(#g{hue[1:]})"/><path fill="#fdffdc" d="M-1-1h2v2h-2z"/></g></g>') + "</g>")
    return out


def reunion(b, kx, ky, gather):
    """All the fireflies, and the thin lines that show once they are in their places: the kite, and the string to the hand."""
    (hx, hy), done, (goal, lines) = HAND, gather + 2.1, shape()
    cord = b.tl.add([(0, "opacity:0", "linear"), (done - .3, "opacity:0", "linear"), (done + .5, "opacity:1", "linear")],
                    at(kx, ky, f'<path fill="none" stroke="#eaffb0" stroke-width=".7" opacity=".5" d="{lines}"/>')
                    + f'<path fill="none" stroke="#f4ffc4" stroke-width="1" stroke-dasharray="1 2" d="M{hx + .5} {hy}Q{(hx + kx) / 2 + 8} {(hy + ky) / 2 + 9} {kx + .5} {ky + .5}"/>', ' opacity="0"')
    wind = [(done + .4 + .95 * k, f"transform:rotate({(0, -2.4, 1.6)[0 if not k else 1 + k % 2]}deg)", "ease-in-out") for k in range(7)]
    body = b.tl.add([(0, "transform:rotate(0deg)", "linear")] + [f for f in wind if f[0] < b.dawn + .6], cord + fireflies(b, kx, ky, goal, gather), f' style="transform-origin:{hx}px {hy}px"')
    return b.tl.add([(0, "opacity:0", "linear"), (b.when.nightfall, "opacity:0", "step-end"), (b.when.nightfall + .1, "opacity:1", "linear"), (b.dawn, "opacity:1", "ease-in-out"), (b.dawn + 1, "opacity:0", "linear")], body, ' opacity="0"')


def glowing(hue):
    """The light of a firefly, with a touch of the colour of its tab."""
    return mix(carry(hue), "#cdf56a", .6)


# ─────────────────────────────── the rest ─────────────────────────────
def emblems():
    """The two pictures that stand on flags: the sun and a rainbow."""
    rays = {(round(6 + r * math.cos(a) - .01), round(6 + r * math.sin(a) - .01)): "#ff9a3d" for a in (math.tau * k / 8 for k in range(8)) for r in (5, 6)}
    sun_ = paint(rays, disc(6.5, 6.5, 3.6), "#ffd75e")
    bow = {(x, y): ("#ef5c48", "#ffb43e", "#6fbf73", "#4a9fd8")[int((6.6 - r) / 1.3)] for x in range(13) for y in range(2, 9) for r in [math.hypot(x - 6, y - 8)] if 1.5 < r < 6.6}
    return {"*": draw(sun_), "o": draw(paint(bow, disc(1.5, 9.5, 2.5, 1.6) | disc(11.5, 9.5, 2.5, 1.6), "#ffffff"))}


def defs(b):
    dry = lambda name, color: f'<linearGradient id="{name}dry" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}" stop-opacity="0"/><stop offset="1" stop-color="{color}"/></linearGradient>'
    ring = disc(0, 0, 6, 2.4) - disc(0, 0, 4.8, 1.3)
    return ("".join(light(f"g{hue[1:]}", hue, .8) for hue in sorted(set(map(glowing, b.hues)))) + light("heat", "#ffc14d", .6) + dry("d", b.sunny["page"]) + dry("n", b.starry["page"])
            + f'<path id="drip" fill="#6f9fb8" d="{area(ring)}"/><clipPath id="sky"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath>')


def css(loop, first, gather, day_gone, rise_gone, gather_gone):
    """How the pieces move. Fireflies roam from the `first` tab until they `gather`. `*_gone`: seconds after which a piece is reset, unseen."""
    rnd, n = _rng("roam"), round((gather - first) / 1.7)
    rest = "{opacity:1;transform:translate(0,0);animation-timing-function:ease-in-out}"
    def roam(k):
        shift, steps = k * 3 % 8 / 8 - .45, ""                         # every sort blinks in its own time
        for j in range(1, n):
            steps += f"{(first + (gather - first) * (j + shift) / n) / loop * 100:.2f}%{{opacity:{(1, .35)[(j + k) % 2]};transform:translate({14 * next(rnd) - 7:.1f}px,{11 * next(rnd) - 5.5:.1f}px);animation-timing-function:ease-in-out}}"
        return f".roam{k}{{animation-name:roam{k}}}@keyframes roam{k}{{0%,{first / loop * 100:.2f}%{rest}{steps}{(gather + .6) / loop * 100:.2f}%,100%{rest}}}"
    return ("".join(map(roam, range(8))) + kind(loop, "band", "transform:rotate(-180deg)", [(.85, "transform:rotate(4deg)"), (1.15, "transform:rotate(0deg)")], day_gone)
            + kind(loop, "rise", "opacity:0;transform:translate(var(--x),var(--y))", [(.5, "opacity:1;transform:translate(calc(var(--x)*.9),calc(var(--y)*.72))"), (2.4, "opacity:1;transform:translate(0,0)")], rise_gone)
            + kind(loop, "gather", "transform:translate(0,0)", [(.8, "transform:translate(calc(var(--x)*.55),calc(var(--y)*.25 - 8px))"), (1.6, "transform:translate(var(--x),var(--y))")], gather_gone)
            + ".turn{animation:turn 26s linear infinite}.back{animation:turn 26s linear infinite reverse}@keyframes turn{to{transform:rotate(360deg)}}"
            + ".pour{animation:pour linear infinite}@keyframes pour{to{transform:translate(var(--x),var(--y))}}"
            + ".drip{animation:drip .95s linear infinite}@keyframes drip{0%{opacity:0;transform:scale(.15)}15%{opacity:.9}100%{opacity:0;transform:scale(1)}}"
            + ".launch{animation:launch 1.1s cubic-bezier(.25,.8,.35,1.12) 2.7s both}@keyframes launch{from{transform:scale(0)}}"
            + ".fly{animation:fly 3.4s ease-in-out infinite}@keyframes fly{0%,100%{transform:rotate(-1.6deg)}50%{transform:rotate(1.6deg)}}"
            + ".tail{animation:tail 1.3s ease-in-out infinite}@keyframes tail{0%,100%{transform:skewX(-7deg)}50%{transform:skewX(7deg)}}"
            + ".s0,.s1{animation:step 1.3s step-end infinite}.s1{opacity:0;animation-delay:-.65s}@keyframes step{0%{opacity:1}50%,100%{opacity:0}}")


class Summer(Season):
    words = ("In summer a kite flies over the city until a downpour carries it off. After the rain every technology adds a band in its own colour to a rainbow. "
             "By night the lights of the city shine in the wet page, and the fireflies that come out with every technology gather into a new kite. ")
    day, dark, hero = DAY, DARK, HERO
    wait, longer, visitor, wet = 3.6, 2.6, False, "n"                  # by day it has a downpour of its own
    flags, emblems = FLAGS, emblems()

    def tree(self, x, y, week, luck):
        """A flame tree: a wide flat crown, red wherever it is open to the sky."""
        crown = disc(x + .5, y - 5, 3.5, 2.2)
        return {(x, y - 1): "k", (x, y - 2): "k", (x, y - 3): "k", **{(a, c): "h" if (a, c - 1) not in crown or (a * 2 + c * 3 + week) % 5 < 2 else "v" for a, c in crown}}

    def dress(self, b):
        (bow, kx), ky = stage(b), 116
        storm, clear, gather = b.when.hops - 4, b.when.hops - .5, b.full + .3      # when the clouds come and go, and when the fireflies meet
        pour, snap = storm + .8, storm + 1                             # when the first drops fall, and the string breaks
        gloom, clouds_ = curtain(b, storm, clear)
        wet = lambda a, c, body: b.tl.add([(0, "opacity:0", "linear"), (pour, "opacity:0", "linear"), (pour + .5, "opacity:1", "linear"), (a, "opacity:1", "linear"), (c, "opacity:0", "linear")], body, ' opacity="0"')
        sun_ = b.tl.add([(0, "opacity:1", "linear"), (storm + .5, "opacity:1", "linear"), (storm + .9, "opacity:0", "linear"), (clear + .9, "opacity:0", "linear"), (clear + 1.3, "opacity:1", "linear")], at(*SUN, blaze()))
        shower = wet(clear, clear + 1.1, f'<rect{b.shape.corner()} fill="#21465c" opacity=".16"/>' + rain(b.shape, "near", 160, 10, .72, .6)) + wet(clear + 1.5, clear + 4.5, rain(b.shape, "far", 70, 6, 1.05, .45))
        return {"day": {"sky": gloom + rainbow(b, *bow) + sun_, "front": clouds_}, "floor": puddle(b, pour, clear),
                "air": flying(b, kx, ky, storm, snap) + shower + reunion(b, kx, ky, gather), "shine": shades(b, storm, clear) + leaf(b, pour, clear),
                "greeting": "HI*SUMMERo", "turned": gather + 2.3, "cheer": gather + 2.4,
                "defs": defs(b), "css": css(b.tl.total, b.pulls[0], gather, b.when.dusk - b.when.hops + 1.9, b.dawn - b.pulls[0] + 1.6, b.dawn - gather + 1.6)}
