"""The pop-up book for Tết Đoan Ngọ, the fifth day of the fifth lunar month, on which pests are driven out.

A book has pests of its own. By day a hungry caterpillar eats thirteen holes into the page, and out of every hole looks a bug, until a technology sews a patch on it.
By night it hangs in a cocoon, and every technology lights one of its bands. What comes out in the end has wings made of all the patches: it was not a bug.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# a city in the purple of ripe plums on a leaf with the sun behind it, and a night in the undergrowth
DAY = {"sky": ("#a5d672", "#d2ec9f", "#f5f9d6"), "hills": ("#a9dba0", "#84c592"), "lawn": "#dfe7b0", "page": "#fbf8e3", "rows": ("#f8f3fd", "#e3daf6", "#c9bbec", "#ab98dd", "#8c78c8", "#6d5aaa", "#523f87"), "best": "#ffb52e", "hot": "#c02c4b", "ink": "#3a2a66", "soft": "#857d8c",
       "bloom": "#e5485c", "pane": ("#3a2468", .22), "cast": ("#3a2468", .2), "mist": ("#fbffe6", .5), "trees": ("#dcefa4", "#c4e08a", "#a8ce74", "#8bb965", "#6fa25a", "#568a52", "#41734a")}
DARK = {"sky": ("#07131f", "#10303a", "#3d6f5d"), "hills": ("#1f4a48", "#183c3e"), "lawn": "#17323a", "page": "#10252f", "ink": "#f4f7df", "soft": "#9fb8b2", "hot": "#ffd15c", "rows": ("#7466b8", "#6255a5", "#514691", "#41397d", "#342e68", "#282555", "#1e1c43"), "best": "#e0a43d",
        "bloom": "#a8435c", "trees": ("#4d7f74", "#406f67", "#345f5b", "#2a504f", "#214243", "#193537", "#12292c"), "rim": ("#c8d8ff", .42), "pane": ("#07101c", .38), "cast": ("#040a12", .42), "mist": ("#a6d8a0", .36)}
HERO = {"C": "#e3c27c", "P": "#4a9a6a", "Q": "#357a52", "O": "#8a5a3c"}
FLAGS = (("#7c5fc0", "#fff6d8"), ("#f4e9b8", "#4b3a7c"), ("#d9485f", "#fff6d8"), ("#5a9f55", "#fff6d8"))
GREY = "#8ba79d", "#748f86", "#a3bdb2"         # the silk of the cocoon: itself, its shadow, its light
HANG, CROSS = 240, 101                         # where the cocoon hangs, and how high the twig is there
PERCH = 240, 151                               # the middle of the butterfly when it has just come out


def fair(hue):
    """Whether a colour is almost white."""
    return min(int(hue[i:i + 2], 16) for i in (1, 3, 5)) > 200


def weave(k, x, y, hue):
    """The colour of a thread in the cloth of the k-th technology."""
    pale, deep = mix(hue, "#ffffff", .42), mix(hue, "#2a1a4a", .2)
    if fair(hue):
        pale, hue = "#ffffff", mix(hue, "#8f7fd0", .2)
    if k % 4 == 0:                                                     # dots
        return pale if (x % 6, y % 6) in ((1, 1), (2, 1), (1, 2), (2, 2), (4, 4), (5, 4), (4, 5), (5, 5)) else hue
    if k % 4 == 1:                                                     # checks
        return (deep, hue, pale)[(x // 3 % 2) + (y // 3 % 2)]
    if k % 4 == 2:                                                     # stripes
        return pale if (x + y) % 6 < 2 else hue
    return pale if (x % 6, y % 6) in ((2, 1), (1, 2), (2, 2), (3, 2), (2, 3)) else hue                # little crosses


# ─────────────────────────────── by day ───────────────────────────────
def spots(b):
    """Where the caterpillar eats a hole for each technology: up and down across the page, beside the sign on the busiest day."""
    x1, high, x2, _ = b.keep_off or (0, H, 0, 0)
    low, out = high + math.ceil(17 * b.shape.size) + 8, []
    for k in range(13):
        x, y = round(86 + 25.67 * k), 151 if k % 2 else 113
        if x1 - 14 < x < x2 + 14 and high - 14 < y < low + 14:
            if b.shape.fastened:                                       # the quote is above the upper row
                y = max(107, high - 15) if k % 2 else low + 15
            else:
                y = 87 if high > 102 else low + 15
        out.append((x, y))
    return out


def leaf():
    """The veins of the leaf that the page of this day is."""
    main = line((L, 148), (L + 120, 139)) | line((L + 120, 139), (L + 240, 137)) | line((L + 240, 137), (R, 142))
    twigs = set()
    for i in range(9):
        x = L + 14 + 40 * i
        y = 147 - 10 * math.sin(min(1, (x - L) / 300) * math.pi / 2)
        for side in (-1, 1):
            a, c = (x, y), (x + 34, y + side * 30)
            d = (x + 78, y + side * (92 if side < 0 else 84))
            twigs |= line(a, c) | line(c, d)
    clip = lambda cells: {(x, y) for x, y in cells if L <= x < R and TOP <= y < HINGE}
    return f'<path fill="#6fae4c" opacity=".3" d="{area(clip(twigs) - main)}"/><path fill="#6fae4c" opacity=".42" d="{area(clip(main | {(x, y + 1) for x, y in main}))}"/>'


def hole(k):
    """What is left of a hole when it is done: a bitten edge, and the dark behind the page."""
    rnd = _rng(f"bite{k}")
    turn = math.tau * next(rnd)
    cells = disc(.5, .5, 9) | set().union(*(disc(.5 + 7.5 * math.cos(turn + math.tau * i / 7), .5 + 7.5 * math.sin(turn + math.tau * i / 7), 3.6 + .7 * next(rnd)) for i in range(7)))
    pix = {c: "#1a2244" for c in cells}
    paint(pix, {(x, y) for x, y in cells if (x, y - 1) not in cells or (x, y - 2) not in cells}, "#0f1530")
    paint(pix, {(round(18 * next(rnd) - 9), round(18 * next(rnd) - 9)) for _ in range(5)} & cells, "#7f8fd0")
    rim = {(x, y + 1) for x, y in cells} - cells
    return {**{c: "#fbffe2" for c in rim}, **pix}


BUGS = (("#e2483f", "#2a1a2a"), ("#58b368", "#2f7a48"), ("#4f8fe0", "#2b5aa8"), ("#f29a3c", "#b8621f"), ("#b47ae0", "#7a48ac"), ("#8a6148", "#5c3d2e"), ("#f2c93c", "#b88a1c"))


def bug(k):
    """Somebody who looks out of the k-th hole."""
    face, dark = BUGS[k % 7]
    cells = disc(.5, 5, 6, 5.5)
    pix = {c: face for c in cells if c[1] < 8}
    paint(pix, {(x, y) for x, y in pix if (x - 1, y) not in cells or (x + 1, y) not in cells}, dark)
    if k % 3 == 0:
        paint(pix, {(-3, 1), (3, 1), (0, 0)} & set(pix), dark)
    horns = line((-3, 0), (-5, -4)) | line((3, 0), (5, -4)) if k % 2 else line((-2, 0), (-3, -4)) | line((2, 0), (4, -4))
    pix.update({c: dark for c in horns})
    for x in (-3, 2):
        pix.update({(x + a, 3 + c): "#ffffff" for a in range(2) for c in range(2)})
        pix[x + 1 - k % 2, 4] = "#1a1230"
    return pix


def patch(k, hue):
    """A piece of cloth with a zigzag edge, and the thread it is sewn on with: two pictures."""
    cells = {(x, y) for x in range(-13, 14) for y in range(-12, 13) if abs(x) < 13 and abs(y) < 12 or (x + y) % 2 == 0 and not (abs(x) == 13 and abs(y) == 12)}
    pix = {(x, y): weave(k, x + 40, y + 40, hue) for x, y in cells}
    paint(pix, {(x, y) for x, y in cells if (x, y + 1) not in cells}, mix(hue, "#2a1a4a", .35))
    thread = {(x, y): "#6d5aaa" if fair(hue) else "#fffdf0" for x, y in cells if (abs(x) == 10 and abs(y) <= 9 or abs(y) == 9 and abs(x) <= 10) and (x if abs(y) == 9 and abs(x) < 10 else y) % 4 in (0, 1)}
    return pix, thread


STEP, BITES, SWIFT = .5, .9, .074              # seconds from hole to hole, before the first one, and from one link of its body to the next
LINKS = 16


def crawl(b, stops):
    """The way of the caterpillar through all holes, as keyframes that its links share, each a little later than the one before."""
    curve, n, loop = [], 6, b.tl.total
    pts = [(L - 46, 132), (L - 16, 128)] + stops + [(R + 14, 132), (R + 60, 134), (R + 130, 134)]
    for i in range(1, len(pts) - 2):
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts[i - 1:i + 3]
        for j in range(n):
            t = j / n
            curve.append((i - 2 + t, *(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in ((x0, x1, x2, x3), (y0, y1, y2, y3)))))
    when = lambda i: BITES + STEP * i + .35
    steps = "".join(f"{when(i) / loop * 100:.3f}%{{opacity:1;{move(x, y)}}}" for i, x, y in curve)
    (i0, x0, y0), (i1, x1, y1) = curve[0], curve[-1]
    return f".worm{{animation-name:worm}}@keyframes worm{{0%,{(when(i0) - .02) / loop * 100:.3f}%{{opacity:0;{move(x0, y0)}}}{steps}{(when(i1) + .02) / loop * 100:.3f}%,100%{{opacity:0;{move(x1, y1)}}}}}"


def worm(b):
    """The caterpillar itself. With every hole it gets one link longer, with a spot in the colour of the technology that will have to mend it."""
    out = ""
    for i in reversed(range(1, LINKS + 1)):
        cells = disc(.5, .5, 5.8 - 2.6 * max(0, i / LINKS - .45))
        base, dark = ("#ffcb45", "#f0a130") if i % 2 else ("#ffb02e", "#dd8a24")
        pix = {c: base for c in cells}
        paint(pix, {(x, y) for x, y in cells if (x, y + 1) not in cells or (x, y + 2) not in cells}, dark)
        paint(pix, {(x, y) for x, y in cells if (x, y - 1) not in cells}, "#ffe79a")
        paint(pix, {(x, y) for x, y in cells if (x - 1, y) not in cells and abs(y) < 4}, "#b96a2c")
        pix.update({(x, y): "#8a4a2c" for x in (-1, 2) for y in (6, 7) if i % 2})
        if i > 3:
            paint(pix, disc(.5, -.5, 2.1), b.hues[i - 4])
        body = f'<g class="inch" style="animation-delay:-{.11 * i:.2f}s">{draw(pix)}</g>'
        if i > 3:
            body = b.tl.show([(BITES + STEP * (i - 4) + .3 + SWIFT * i, b.when.dusk + 1)], body)
        out += f'<g class="t worm" style="animation-delay:{LEAD + SWIFT * (i + .6):.3f}s" opacity="0">{body}</g>'
    return out + f'<g class="t worm" opacity="0">{flip(*(draw(big_first(face(k))) for k in (0, 1)), .3)}</g>'


def face(k):
    """Its head, which looks to the right; with `k` the mouth is open."""
    cells = disc(1, 0, 7.4, 7)
    pix = {c: "#ff8f4a" for c in cells}
    paint(pix, {(x, y) for x, y in cells if (x, y + 1) not in cells or (x, y + 2) not in cells}, "#dd6a33")
    paint(pix, {(x, y) for x, y in cells if (x, y - 1) not in cells}, "#ffb87f")
    for (a, c), (d, e) in (((-2, -7), (-4, -12)), ((3, -7), (5, -12))):
        pix.update({p: "#4a2f5c" for p in line((a, c), (d, e))})
        pix.update({(d + i, e - j): "#4a2f5c" for i in (0, 1) for j in (0, 1)})
    for x in (-1, 5):
        paint(pix, disc(x + .5, -1, 2.2, 2.7), "#ffffff")
        pix.update({(x + 1, -1 + j): "#2a1a3c" for j in (-1, 0, 1)} | {(x, 0): "#2a1a3c", (x, -1): "#2a1a3c"})
    paint(pix, {(-4, 3), (-3, 3), (7, 3)} & cells, "#ff6f7f")
    paint(pix, disc(3.5, 4, 2, 1.8) if k else {(2, 3), (3, 4), (4, 4), (5, 3)}, "#7a2740")
    return pix


def quilt(b):
    """The holes one after the other, who looks out of them, and the patches."""
    out = ""
    for k, (x, y) in enumerate(spots(b)):
        bite, mend = BITES + STEP * k, b.when.hops + k * HOP
        none, keep = "opacity:0;transform:scale(.3)", "opacity:1;transform:scale(1)"
        frames = [(0, none, "step-end"), (bite, "opacity:1;transform:scale(.45)", "step-end"), (bite + .16, "opacity:1;transform:scale(.75)", "step-end"), (bite + .32, keep, "linear"), (b.when.lights, none, "linear")]
        gone = mend + .3                                               # whoever is in there is not seen again
        dark = b.tl.add([*frames[:4], (gone, keep, "step-end"), (gone + .01, none, "linear")], draw(big_first(hole(k))) + f'<g class="peek" style="animation-delay:-{.7 * (k * 5 % 13):.1f}s">{draw(big_first(bug(k)))}</g>', ' opacity="0"')
        cloth, thread = patch(k, b.hues[k])
        sewn = b.tl.show([(mend + .32, b.when.lights)], draw(thread), 1)
        on = b.tl.add([(0, "opacity:0;transform:scale(1.5) rotate(-14deg)", "linear"), (mend, "opacity:0;transform:scale(1.5) rotate(-14deg)", "cubic-bezier(.3,.7,.4,1)"), (mend + .2, "opacity:1;transform:scale(.94) rotate(2deg)", "ease-out"), (mend + .32, "opacity:1;transform:none", "step-end"),
                       (b.when.lights, "opacity:0;transform:scale(1.5) rotate(-14deg)", "linear")], draw(big_first(cloth)) + sewn, ' opacity="1"')
        out += at(x, y, dark + on)
    return out


# ─────────────────────────────── by night ─────────────────────────────
def twig():
    """A twig with lychees that reaches into the page from the right."""
    bark, pix = {}, {}
    way = [(R + 2, 96), (R - 40, 99), (330, 96), (286, 100), (HANG + 2, CROSS), (222, 98), (210, 101)]
    for i, (p, q) in enumerate(zip(way, way[1:])):
        for x, y in line(p, q):
            bark.update({(x, y + j): "#6b4a42" if j else "#8a6456" for j in range(3 if i < 2 else 2 if i < 5 else 1)})
    def blade(x, y, a, size, hue):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        shape = blob(*((x + c * u - s * v, y + s * u + c * v) for u, v in ((0, 0), (size * .35, -size * .2), (size * .72, -size * .15), (size, 0), (size * .72, size * .15), (size * .35, size * .2))))
        pix.update({p: hue for p in shape})
        pix.update({p: mix(hue, "#d6ffb8", .3) for p in line((x, y), (x + c * size * .85, y + s * size * .85)) if p in shape})
    for x, y, a, size, hue in ((398, 98, 115, 20, "#2f6f52"), (382, 99, 62, 18, "#3b8260"), (352, 99, 125, 19, "#3b8260"), (338, 97, 70, 20, "#2f6f52"), (296, 99, 120, 18, "#2f6f52"), (278, 101, 64, 17, "#3b8260"), (226, 99, 160, 17, "#3b8260"), (214, 101, 205, 13, "#2f6f52"), (262, 102, 110, 13, "#2f6f52")):
        blade(x, y, a, size, hue)
    for x, n in ((316, 6), (368, 7)):                                  # the fruit
        pix.update({p: "#6b4a42" for p in line((x, 99), (x, 112))})
        for a, c in ((0, 120), (-6, 117), (6, 116), (-3, 125), (4, 125), (0, 131), (9, 122))[:n]:
            ball = disc(x + a + .5, c, 3.6)
            pix.update({p: "#b83a50" for p in ball})
            pix.update({(u, v): "#8c2a44" for u, v in ball if (u + 1, v + 1) not in ball})
            pix.update({(u, v): "#dd6070" for u, v in ball if (u - 1, v - 1) not in ball or (u * 2 + v) % 5 == 0 and u < x + a})
    return {(x, y): hue for (x, y), hue in {**bark, **pix}.items() if x < R}


def silk():
    """The cocoon as {(x, y): number of the band}, under the middle of the pixel (0, 0); its ends belong to no band."""
    out = {}
    for y in range(47):
        wide = 11.5 * max(0, math.sin(math.pi * ((y + 2.5) / 51) ** .86)) ** .72
        band = 12 - (y - 4) // 3
        out.update({(x, y): band if 0 <= band < 13 else -1 for x in range(-13, 14) if abs(x + .0) <= wide - .4})
    return out


def cocoon(b):
    """It hangs from the twig and sways; every technology lights a band, from the bottom to the top. In the end it trembles and falls apart."""
    cells, burst = silk(), b.full + 1
    rough = lambda x, y: GREY[1] if (x + 2 * y) % 9 == 0 or (x + 1, y) not in cells else GREY[2] if (x * 2 - y) % 11 == 0 or (x - 1, y) not in cells else GREY[0]
    body = draw(big_first({(x, y): rough(x, y) for x, y in cells}))
    for k in range(13):
        hue = carry(b.hues[k])
        shine = {(x, y): mix(hue, "#ffffff", .35) if (x - 2, y) not in cells else mix(hue, "#1a1440", .25) if (x + 3, y) not in cells else weave(k, x + 40, y + 40, hue) for (x, y), band in cells.items() if band == k}
        t = b.pulls[k] + .62
        body += b.tl.add([(0, "opacity:0", "linear"), (t, "opacity:0", "linear"), (t + .25, "opacity:1", "linear")], draw(shine), ' opacity="0"')
    still = "transform:rotate(0deg)"
    shake = [(0, still, "linear"), (b.full, still, "ease-in-out")] + [(b.full + .1 * i, f"transform:rotate({(-1) ** i * (2 + i * .8):.1f}deg)", "ease-in-out") for i in range(1, 10)] + [(burst, still, "linear")]
    glow = b.tl.add([(0, "opacity:0", "linear"), (b.pulls[0] + .6, "opacity:0", "linear"), (b.full, "opacity:.8", "ease-in"), (burst, "opacity:1", "linear"), (burst + .7, "opacity:0", "linear")], f'<circle cx="{HANG}" cy="{CROSS + 26}" r="46" fill="url(#silk)"/>', ' opacity="0"')
    hangs = b.tl.show([(0, burst)], f'<path fill="#d6e4dc" d="M{HANG} {CROSS}h1v6h-1z"/>' + at(HANG, CROSS + 4, f'<g class="dangle">{b.tl.add(shake, body)}</g>'), 1)
    return glow + hangs


def sparks(b):
    """What a technology sends up to the cocoon from the roofs of its four weeks."""
    out = ""
    for k, x in enumerate(b.street):
        hue, t, y = carry(b.hues[k]), b.pulls[k], CROSS + 4 + 4 + 3 * (12 - k) + 1
        art = '<circle r="10" fill="url(#silk)"/>' + draw({**{c: hue for c in disc(.5, .5, 2.2)}, (0, 0): "#ffffff", (0, 1): "#ffffff", (1, 0): "#ffffff", (1, 1): "#ffffff"})
        side = 1 if x < HANG else -1
        way = [(x, 232), (x + side * 4, 206), (x + (HANG - x) * .45, min(192, y + 40)), (HANG, y)]
        out += b.tl.add([(0, "opacity:0", "step-end"), (t, "opacity:1", "step-end"), (t + .7, "opacity:0", "step-end")], b.tl.add([(0, move(*way[0]), "linear")] + [(t + .7 * i / 3, move(*p), "linear") for i, p in enumerate(way)], art), ' opacity="0"')
    return out


FORE = (2, -4), (18, -30), (48, -52), (78, -58), (96, -50), (98, -36), (86, -20), (66, -7), (40, 1), (16, 4)
HIND = (3, 3), (22, 4), (48, 5), (68, 13), (73, 27), (61, 41), (49, 45), (42, 57), (33, 59), (28, 46), (16, 28), (6, 14)


def wing(b):
    """Its right wing, a patchwork of the thirteen cloths, with dark veins between them and white dots along the edge."""
    fore, pix = blob(*FORE), {}
    hind = blob(*HIND) - fore
    def cell(x, y):
        a, r = math.degrees(math.atan2(y + .5, x + .5)), math.hypot(x, y)
        if (x, y) in fore:
            return (0 if a < -42 else 1 if a < -22 else 2) if r < 50 else (3 if a < -37 else 4 if a < -26 else 5 if a < -14 else 6)
        return 7 + ((0 if a < 19 else 1 if a < 37 else 2) if r < 39 else (3 if a < 24 else 4 if a < 44 else 5))
    for shape in (hind, fore):
        rim = {c for c in shape if any((c[0] + i, c[1] + j) not in shape for i, j in ((3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, 2), (2, -2), (-2, -2)))}
        for x, y in shape:
            k = cell(x, y)
            vein = any((x + i, y + j) in shape and cell(x + i, y + j) != k for i, j in ((1, 0), (0, 1), (1, 1)))
            pix[x, y] = "#2a1a3c" if (x, y) in rim or vein else weave(k, x + 100, y + 100, mix(b.hues[k], "#ffffff", .08))
        edge = sorted(rim, key=lambda c: math.atan2(c[1] + 8, c[0] - 46))
        for x, y in edge:
            inside = all((x + i, y + j) in rim for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if inside and math.hypot(x, y) > 46 and (x // 2 * 3 + y // 2 * 5) % 7 == 0:
                pix[x, y] = "#fff6e2"
    return pix


def slim():
    """Its body, with the face of the caterpillar."""
    pix = {c: "#4a2f5c" for c in blob((-2.5, -12), (3.5, -12), (4, 4), (3, 22), (.5, 36), (-2, 22), (-3, 4))}
    paint(pix, {(x, y) for x, y in pix if y % 6 < 2 and y > -8}, "#ffc93f")
    head = {c: "#ff8f4a" for c in disc(.5, -18, 7.4, 7)}
    paint(head, {(x, y) for x, y in head if (x, y + 1) not in head or (x, y + 2) not in head}, "#dd6a33")
    for s in (-1, 1):
        head.update({(c[0] if s > 0 else -c[0], c[1]): "#4a2f5c" for c in line((3, -25), (8, -33)) | line((8, -33), (13, -36)) | {(13, -37), (14, -36), (14, -37)}})
        x = 3 if s > 0 else -2
        paint(head, disc(x + .5 * s + .5 * (s < 0) * 1.0, -18.5, 2.2, 2.7), "#ffffff")
    for x in (-2, 3):
        head.update({(x + i, -19 + j): "#2a1a3c" for i in (0, -1) for j in range(3)})
    paint(head, {(-5, -15), (-4, -15), (5, -15), (6, -15)}, "#ff6f7f")
    paint(head, {(-1, -14), (0, -13), (1, -13), (2, -14)}, "#7a2740")
    return {**pix, **head}


def butterfly(b):
    """What comes out of the cocoon. It spreads its wings over the city, and then it gets small and settles on the kitten."""
    right, out_ = wing(b), b.full + 1
    wings = draw(big_first(right)) + draw(big_first({(-x, y): hue for (x, y), hue in right.items()}))
    open_ = b.tl.add([(0, "transform:scaleX(.04)", "linear"), (out_ + .1, "transform:scaleX(.04)", "cubic-bezier(.3,.6,.3,1)"), (out_ + .75, "transform:scaleX(1.06)", "ease-in-out"), (out_ + 1, "transform:scaleX(1)", "linear")], f'<g class="flap">{wings}</g>')
    (kx, ky), (px, py), k = b.shape.seat(25.5, 71.5), PERCH, b.shape.crew[2]
    go, here = out_ + 3.9, lambda x, y, s: f"{move(x, y)} scale({s})"
    way = [(0, here(HANG, CROSS + 27, .1), "linear"), (out_, here(HANG, CROSS + 27, .1), "cubic-bezier(.25,.7,.35,1)"), (out_ + .7, here(px, py - 2, 1), "ease-in-out"), (out_ + 1.7, here(px, py + 2, 1), "ease-in-out"), (out_ + 2.800, here(px, py - 2, 1), "ease-in-out"), (go, here(px, py, 1), "ease-in"),
           (go + .8, here(140, 128, .4), "linear"), (go + 1.3, here(82, 104, .15), "linear"), (go + 1.65, here(77, 68, .11), "ease-out"), (go + 2.3, here(kx, ky, .075 * k), "linear"), (b.dawn + 1.2, here(kx, ky, .075 * k), "ease-in"), (b.dawn + 2, here(kx - 30, ky - 50, .06 * k), "linear")]
    shine = b.tl.add([(0, "opacity:0", "linear"), (out_, "opacity:0", "linear"), (out_ + .15, "opacity:1", "linear"), (out_ + .9, "opacity:.5", "linear"), (go, "opacity:.5", "linear"), (go + .8, "opacity:0", "linear")], '<ellipse rx="150" ry="92" fill="url(#silk)"/>', ' opacity="0"')
    return b.tl.add([(0, "opacity:0", "step-end"), (out_, "opacity:1", "step-end"), (b.dawn + 2, "opacity:0", "step-end")], b.tl.add(way, shine + open_ + draw(big_first(slim()))), ' opacity="0"')


# ─────────────────────────────── around it ────────────────────────────
def label(b):
    """A strip of cloth with a seam behind the numbers of the busiest day."""
    def sewn(paper, thread):
        def strip(left, top, right, low):
            seam = "".join(f"M{x} {y}h2v1h-2z" for x in range(left + 2, right - 3, 4) for y in (top + 1, low - 2))
            return f'<path fill="{paper}" d="M{left} {top}H{right}V{low}H{left}z"/><path fill="{mix(paper, "#2a1a4a", .25)}" d="M{left} {low - 1}H{right}v1H{left}z"/><path fill="{thread}" d="{seam}"/>'
        return strip
    return plate(b, sewn("#fffaf0", "#d9485f"), sewn("#1a2b3c", "#8fd0a8"), 2)


def crew():
    """The kid has a straw hat and a net."""
    net, rim = disc(53.5, 64, 6.5, 5.5), "#8a5a3c"
    held = {(x, y): "#dff0e6" for x, y in net if (x + y) % 2 == 0}
    held.update({(x, y): "#b9d6c6" for x, y in net if (x + y) % 2})
    held.update({c: rim for c in net if any((c[0] + i, c[1] + j) not in net for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))})
    held.update({c: "#b98a5a" for c in line((44, 82), (50, 70))} | {(x, y): "#ffd2a6" for x in (43, 44, 45) for y in (80, 81)})
    straw = {**{(x, 72): "#d9a94a" for x in range(30, 44)}, **{(x, 71): "#f0cb70" for x in range(31, 43)}, **{(x, 70): "#d9485f" for x in range(33, 41)}, **{(x, 69): "#f0cb70" for x in range(33, 41)}, **{(x, 68): "#f7dc92" for x in range(34, 40)}}
    return held, straw


def emblems():
    """The picture that stands on a flag: a butterfly."""
    half = {**{c: "#ffb13d" for c in disc(3.6, 4, 3, 3)}, **{c: "#ff7f9a" for c in disc(3, 8.600, 2.3, 2.3)}}
    pix = {(6 - x, y): hue for (x, y), hue in half.items()} | {(6 + x, y): hue for (x, y), hue in half.items()}
    return {"*": at(0, 1, draw(big_first({**pix, **{(6, y): "#3a2a4c" for y in range(2, 11)}, (5, 1): "#3a2a4c", (7, 1): "#3a2a4c", (4, 0): "#3a2a4c", (8, 0): "#3a2a4c"})))}


def defs():
    """The light of the cocoon."""
    return '<radialGradient id="silk"><stop offset="0" stop-color="#fff6c8" stop-opacity=".85"/><stop offset=".45" stop-color="#ffe08a" stop-opacity=".3"/><stop offset="1" stop-color="#ffe08a" stop-opacity="0"/></radialGradient>' + f'<clipPath id="sheet"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath>'


CSS = (".inch{animation:inch .55s ease-in-out infinite alternate}@keyframes inch{from{transform:translateY(-1.3px)}to{transform:translateY(1.3px)}}"
       ".peek{animation:peek 2.7s step-end infinite}@keyframes peek{0%{transform:scaleY(1)}90%{transform:scaleY(.55)}95%,100%{transform:scaleY(1)}}"
       f".dangle{{transform-origin:0 -4px;animation:dangle 3.4s ease-in-out infinite alternate}}@keyframes dangle{{from{{transform:rotate(-2.4deg)}}to{{transform:rotate(2.4deg)}}}}"
       ".flap{animation:flap 1.1s ease-in-out infinite alternate}@keyframes flap{0%,15%{transform:scaleX(1)}100%{transform:scaleX(.52)}}")


class DoanNgo(Season):
    words = ("For Tết Đoan Ngọ, the feast on which pests are driven out, a hungry caterpillar eats thirteen holes into the page, a bug looks out of every one of them, and every technology sews a patch on one. "
             "By night the caterpillar hangs in a cocoon, and every technology lights one of its bands. What comes out is a butterfly with wings made of all thirteen patches, which settles on the kitten: it was not a bug, it was a feature. ")
    day, dark, hero = DAY, DARK, HERO
    longer, visitor = 4.2, False
    flags, emblems = FLAGS, emblems()

    def dress(self, b):
        stops, (held, straw) = spots(b), crew()
        ranges = lambda pal: f'<path fill="{pal["hills"][0]}" d="{under(mounds((110, 196, 52), (214, 203, 60), (330, 193, 58), (404, 205, 40)))}"/><path fill="{pal["hills"][1]}" d="{under(mounds((70, 207, 46), (160, 210, 50), (268, 207, 56), (376, 211, 52)))}"/>'
        return {"day": {"sky": leaf() + quilt(b) + arc("d", b.sunny, sun()), "hills": ranges(b.sunny), "front": f'<g clip-path="url(#sheet)">{worm(b)}</g>'},
                "night": {"hills": ranges(b.starry), "front": draw(big_first(twig())) + cocoon(b)}, "ground": f'<g class="night">{sparks(b)}{butterfly(b)}</g>', "sign": label(b), "held": held, "over": straw,
                "greeting": "HET*SAU*BO", "turned": b.full + 2, "cheer": b.full + 1.9, "defs": defs(), "css": CSS + crawl(b, stops)}
