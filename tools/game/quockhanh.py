"""The pop-up book for Quốc khánh, Vietnam's National Day on the second of September.

By day there is a parade in front of the city: every technology sends a block of people, each in a hat of its own, behind a flag with its logo, while helicopters carry the national flag across the sky.
By night every day with a contribution is a drone. Those of four weeks at a time rise from the roofs, and all of them together are the yellow star of the flag, for which the windows and the sky turn red.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403
from game.sections import TECH  # noqa: E402

# the yellow walls and the green shutters of old Hanoi under a clear sky in autumn, and a night that turns red
DAY = {"sky": ("#72bfe9", "#b0dcf0", "#eef5ea"), "hills": ("#bcdccb", "#9fcab8"), "lawn": "#b9d596", "page": "#fbf5e2", "rows": ("#fff4d6", "#fde8b3", "#f9d98c", "#f3c869", "#e6b150", "#cd9240", "#aa7336"), "best": "#e5483a", "hot": "#c4202c", "ink": "#35241a", "soft": "#8c7d66",
       "pane": ("#2f7a5c", .5), "cast": ("#5a3a1a", .2), "mist": ("#fffbe8", .5), "trees": ("#cfe3a6", "#b5d38f", "#99c07a", "#7fac69", "#66975b", "#50814e", "#3d6b42")}
DARK = {"sky": ("#0b0d28", "#251537", "#5e1f3f"), "hills": ("#3a1c3c", "#2e1733"), "lawn": "#2a1630", "page": "#1c1126", "ink": "#fff0d8", "soft": "#c6a6b6", "hot": "#ffd54a", "rows": ("#6a4468", "#593a5b", "#4a304e", "#3c2741", "#301f35", "#251829", "#1b121f"), "best": "#e0a234",
        "trees": ("#4c5a5a", "#404e50", "#354246", "#2b373c", "#222d33", "#1a2329", "#131a20"), "rim": ("#ffd9c8", .34), "pane": ("#120a18", .42), "cast": ("#0a0510", .45), "mist": ("#ff8a7a", .22)}
HERO = {"C": "#e0322f", "P": "#e0322f", "Q": "#b5212a", "O": "#8a1a24"}
RED, GOLD = "#d8232a", "#ffd83d"
FLAGS = ((RED, GOLD), (GOLD, "#b5161f"))


STAR = ["......#......", "......#......", ".....###.....", ".....###.....", "#############", ".###########.", "..#########..", "...#######...", "...#######...", "..####.####..", "..###...###..", ".##.......##."]


def banner(k=0):
    """The national flag, hanging from a rod over (0, 0), in one of two pictures of it in the wind."""
    wide, high, pix = 33, 22, {}
    for x in range(wide):
        up = round(1.2 * math.sin(x * .21 + k * math.pi) * min(1, x / 5))
        lit = math.cos(x * .21 + k * math.pi)
        for y in range(-up, high):
            hue = GOLD if 0 <= x - 10 < 13 and 0 <= y - 5 < 12 and STAR[y - 5][x - 10] == "#" else RED
            pix[x, y + up] = mix(hue, "#ffffff", .1) if lit > .5 else mix(hue, "#5a0a14", .12) if lit < -.5 else hue
    return pix


# ─────────────────────────────── the parade ───────────────────────────
SPEED, GAP = 43, 43 * HOP                      # pixels a second, and from one block to the next, so that each comes in with its tab
STREET = 306
HATS = ((["..gggg..", ".gggggg.", ".grgggg.", "GGGggg.."], {"g": "#5d7f4a", "G": "#3f5a34", "r": "#ffd83d"}),                  # soldiers in peaked caps
        (["...yy...", "..yyyy..", ".yyyyyy.", "YYYYYYY."], {"y": "#ffd23f", "Y": "#e0a92c"}),                                   # builders
        (["...y....", "..yyy...", ".yyyyyy.", "YYYYYYYY"], {"y": "#f3dc9a", "Y": "#d2b066"}),                                   # farmers
        (["........", "kkkkkkkk", ".kkkkkk.", "y.kkkk.."], {"k": "#2c2a44", "y": "#ffd23f"}),                                   # students
        (["........", ".wwwwww.", ".wwrwww.", ".wrrrww."], {"w": "#ffffff", "r": "#e0322f"}),                                   # nurses
        (["........", ".wwwwww.", ".wwwwww.", "..bbbbbb"], {"w": "#ffffff", "b": "#2c4f9e"}),                                   # sailors
        (["........", "..hhhhh.", ".hhhhhhh", ".rrrrrrh"], {"h": "#2f2448", "r": "#e0322f"}),                                   # athletes
        (["........", "..bbbb..", ".bbbbbb.", ".BBBBBB."], {"b": "#3b4f9a", "B": "#2c3c7c"}),                                   # elders in turbans
        (["........", "..wwww..", ".wwwwww.", "ggggwww."], {"w": "#f4f6fb", "g": "#3a4a66"}),                                   # pilots
        (["........", "..ggggg.", ".ggggggg", "..gggg.."], {"g": "#3f8a4e"}),                                                   # foresters in berets
        ([".wwwwww.", ".wwwwww.", "..wwww..", "..wwww.."], {"w": "#ffffff"}),                                                   # cooks
        (["........", "...hhhh.", "..hhhhhh", "..hhhhhh"], {"h": "#4a3350"}),                                                   # children
        ([".c....c.", ".cc..cc.", ".cccccc.", ".chhhhc."], {"c": "#3a3050", "h": "#2f2448"}))                                   # and somebody has cat's ears
BODY = [".hsssss.", "..ssess.", "..sssss.", "..ccccc.", ".cccccca", ".acccca.", "..ccccc."]
LEGS = ([".tt..tt.", ".tt...tt", ".b.....b"], ["..tttt..", "...tt...", "...bb..."])


def marcher(k, step, hue, far=False):
    """Somebody of the k-th block, who walks to the left. The ground under the feet is y = 0."""
    ink = {"h": "#2f2448", "s": "#ffd2a6", "e": "#2a1a3c", "c": hue, "a": mix(hue, "#2a1a3c", .22), "t": "#4a4668", "b": "#2a2438"}
    rows, hat = HATS[k]
    pix = {**stamp(BODY + LEGS[step], ink, -4, -10), **stamp(rows, hat, -4, -14)}
    return {c: mix(hue_, "#6a5a70", .22) for c, hue_ in pix.items()} if far else pix


def standard(k, step):
    """The flag of a technology."""
    _, bg, fg, rows = TECH[k]
    art = [(x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "#"]
    left, top = (min(c[i] for c in art) + max(c[i] for c in art) for i in (0, 1))
    art = {(x + (18 - left) // 2, y + (14 - top) // 2) for x, y in art}
    pix = {(0, y): "#e9d9b8" for y in range(-36, -4)} | {(0, -37): GOLD, (0, -38): GOLD}
    for x in range(1, 19):
        up = round(1.1 * math.sin(x * .42 + step * math.pi) * min(1, x / 6))
        for y in range(15):
            hue = bg if y not in (0, 14) and x != 18 else mix(bg, "#ffffff", .35)
            if (x, y) in art:
                hue = fg
            pix[x, y - 36 + up] = hue
    return pix


BALLOONS, BALLOON = ((-4, -34, "#ff6b6b"), (0, -28, "#ffd23f"), (25, -33, "#4fbdea")), [".lb.", "lbbb", "bbbb", "bbbd", ".bd.", "..d."]


def block(k, step, hue):
    """A whole block: two rows of three, and the one in the middle has the flag. The children have balloons."""
    out = {}
    put = lambda pix, x=0, y=0: out.update({(a + x, c + y): hue_ for (a, c), hue_ in pix.items()})
    for i in range(3):
        put(marcher(k, 1 - step, hue, True), 4 + 8 * i, -4)
    if k == 11:
        for x, y, hue_ in BALLOONS:
            up = y + (step + x // 4) % 2
            put({**{(x + 2, j): "#dcc08c" for j in range(up + 6, -13)}, **stamp(BALLOON, {"b": hue_, "l": mix(hue_, "#ffffff", .55), "d": mix(hue_, "#3a1f4c", .25)}, x, up)})
    put(standard(k, step), 5)
    for i in range(3):
        put(marcher(k, step, hue), 8 * i)
    return out


DUCK = ["...ww...", "..wwew..", "oowwww..", "...ww..w", "...wwwww", "...wwwww", "....www.", "....o.o."], [".yy.", "oyy.", ".yyy", ".o.."]


# ─────────────────────────────── in the air ───────────────────────────
HELI = ["......................gg", ".......gg.............gg", ".....GGGGGG..........ggg", "...GGGGGGGGGG......ggGG.", "..ccGGccGGGGGGGGGGGGGG..", ".cccGGccGGGGGGGGGGG.....", ".GGGGGGGGGGGGGG.........", "..gggggggggggg..........", "....k......k............", "..kkkkkkkkkkkk.........."]


def helicopter():
    return stamp(HELI, {"G": "#7d9468", "g": "#566a48", "c": "#bfe6f5", "k": "#3c4636"}, -8, 0)


JET = ["...................aa...", "..................aaa...", "........cc.......aaaa...", ".....ccccccaaaaaaaaaaab.", "aaaaaaaaaaaaaaaaaaaaaabb", "..AAAAAAAAAAAAAAAAAAAab.", ".......AAAAAAAAA........", "...........AAAAAA......."]


def jet():
    return stamp(JET, {"a": "#a9b7c9", "A": "#7c8ca3", "c": "#dff4ff", "b": "#5a677d"}, 0, 0)


def parade(b):
    """All thirteen blocks as one long procession past the city, from one gate to the other. Each comes in with its tab, and a family of ducks that has not understood what this is leads the way."""
    when, half = b.when, b.shape.half(STREET)
    left, right, begin = L - half, R + half, when.hops
    wear = {"w": "#ffffff", "e": "#2a1a3c", "o": "#f09a2c", "y": "#ffd23f"}
    def picture(step):
        out = {}
        for k in range(13):
            out.update({(x + round(k * GAP), y): hue for (x, y), hue in block(k, step, b.hues[k]).items()})
        for i, x in enumerate((-47, -35, -28, -21)):
            out.update(stamp(DUCK[i > 0], wear, x, (-8 if i == 0 else -4) - (step + i) % 2))
        return out
    long, x0 = 13 * GAP + right - left + 100, round(right + 54)
    begin -= 48 / SPEED
    march = b.tl.add([(0, move(x0, STREET), "linear"), (begin, move(x0, STREET), "linear"), (begin + long / SPEED, move(x0 - long, STREET), "linear")], flip(*(draw(big_first(picture(k))) for k in (0, 1)), .38), f' transform="translate({left + 54:.0f},{STREET})"')
    gates = draw(big_first({**gate(round(left) - 1), **gate(round(right) - 6)}))
    return folds(b, f'<g clip-path="url(#way)">{march}</g>' + gates)


def folds(b, body):
    """Paper that stands on the street by day, and lies down with the houses."""
    up, low = "transform:scaleY(1)", "transform:scaleY(0)"
    return b.tl.add([(0, low, "linear"), (.5, low, "cubic-bezier(.2,.8,.35,1.2)"), (1, up, "linear"), (b.when.dusk + .15, up, "ease-in"), (b.when.dusk + .5, low, "linear")], body, f' style="transform-origin:0 {STREET}px"')


def gate(x):
    """One of the two pillars between which the parade goes by."""
    pix = {(x + a, y): mix(RED, "#ffffff", .16) if a < 2 else mix(RED, "#4a0812", .2) if a > 4 else RED for a in range(7) for y in range(STREET - 36, STREET + 1)}
    for y, out in ((STREET - 38, 1), (STREET - 37, 1), (STREET - 1, 1), (STREET, 1), (STREET - 30, 0), (STREET - 8, 0)):
        pix.update({(x + a, y): GOLD if y % 2 else "#e0ac2c" for a in range(-out, 7 + out)})
    return {**pix, **{(x + 3 + a, STREET - 41 + c): GOLD for a, c in ((0, -2), (0, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (-1, 2), (1, 2))}}


def squadron(b):
    """Three helicopters with the flag, which are gone before the jets come."""
    out, secs = "", 7.6
    for i, (late, y) in enumerate(((0, 95), (1.35, 101), (2.7, 93))):
        t = b.when.hops - 1.3 + late
        rotor = flip('<path fill="#3c4636" opacity=".75" d="M-7-1h26v1h-26z"/>', '<path fill="#3c4636" opacity=".5" d="M0-1h12v1h-12z"/>', .16)
        load = f'<path fill="#3c4636" d="M4 9h1v7h-1zM-11 15h33v1h-33z"/>' + at(-11, 16, flip(draw(banner(0)), draw(banner(1)), .9))
        out += b.tl.add([(0, move(R + 30, y), "linear"), (t, move(R + 30, y), "linear"), (t + secs, move(L - 44, y), "linear")], f'<g class="hover" style="animation-delay:-{i * .7:.1f}s">{load}{rotor}{draw(big_first(helicopter()))}</g>', f' transform="translate({120 + 74 * i},{y})"')
    return out


def height(b):
    """How high the jets fly."""
    return 130 if b.shape.fastened else 120


def smoke(b):
    """Five jets at the end of the parade. They come in wing to wing, and their trails open like a fan."""
    begin, secs, mid, out, rnd = b.when.hops + 11.3 * HOP, 1.5, height(b), "", _rng("smoke")
    line = lambda row, x: mid + row * (8 + 9 * max(0, (x - L) / (R - L)) ** 1.5)
    front = lambda u: L - 60 + u * (R - L + 120)                       # where a trail ends, right behind its jet
    for row in (-2, 2, -1, 1, 0):
        t, hue, cells = begin + abs(row) * .13, GOLD if row % 2 else "#ea3f3a", set()
        for x in range(L - 4, R + 6, 5):
            cells |= disc(x, line(row, x) + 1.4 * next(rnd) - .7, 4.6, 1.9 + 1.5 * (R - x) / (R - L) + .9 * next(rnd))
        trail = f'<g opacity=".88">{draw(shade({c for c in cells if L <= c[0] < R}, hue, mix(hue, "#ffffff", .38), mix(hue, "#a01a2a", .2)))}</g>'
        slide = lambda s, body: b.tl.add([(0, f"transform:translateX({s * (front(0) - R)}px)", "linear"), (t, f"transform:translateX({s * (front(0) - R)}px)", "linear"), (t + secs * (R - L + 60) / (R - L + 120), "transform:translateX(0)", "linear"), (b.when.lights, "transform:translateX(0)", "step-end"), (b.when.lights + .01, f"transform:translateX({s * (front(0) - R)}px)", "linear")], body, f' transform="translate({s * (front(0) - R)},0)"')
        out += slide(1, f'<g clip-path="url(#sheet)">{slide(-1, trail)}</g>')
        spot = lambda u: move(round(front(u) + 23), round(line(row, front(u)) - 4, 1))
        out += f'<g clip-path="url(#sheet)">{b.tl.show([(t, t + secs)], b.tl.add([(0, spot(0), "linear")] + [(t + secs * i / 8, spot(i / 8), "linear") for i in range(9)], f"""<g transform="scale(-1 1)">{draw(big_first(jet()))}</g>"""))}</g>'
    return out


SMALL = ["..#..", "#####", ".###.", ".#.#."]


def pennants(b):
    """A flag on two of the houses of every four weeks, as in every street on this day."""
    out = {}
    for k in range(13):
        for row in (k % 3, k % 3 + 3):
            tops, pix = {}, b.blocks.get((row, k), {})
            for x, y in (c for c, kind_ in pix.items() if kind_ in "ab"):
                tops[x] = min(tops.get(x, H), y)
            roofs = [x for x in tops if tops.get(x + 1) == tops[x]]
            if roofs:
                x = min(roofs, key=lambda x: (tops[x], x))
                art = {(x, tops[x] - j): "#f6ead0" for j in range(1, 11)}
                art.update({(x + 1 + a, tops[x] - 10 + c): GOLD if 2 <= a < 7 and 1 <= c < 5 and SMALL[c - 1][a - 2] == "#" else RED for a in range(9) for c in range(6)})
                out[row, k] = draw(big_first(art))
    return out


# ─────────────────────────────── by night ─────────────────────────────
HEART, REACH = (CX, 168), 63                    # the middle of the star, and how far its points reach


def star_of(n):
    """n places for drones: on outlines of a star, one inside the other."""
    rings = 6
    size = [REACH * (1 - i / (rings + .2)) for i in range(rings)]
    share = [n * r / sum(size) for r in size]
    many = [int(v) for v in share]
    for i in sorted(range(rings), key=lambda i: many[i] - share[i])[:n - sum(many)]:
        many[i] += 1
    out = []
    for r, m in zip(size, many):
        pts = [(x - .5, y - .5) for x, y in corners(r, .382)]
        for j in range(m):
            side, u = divmod(j * 10 / m, 1)
            (x1, y1), (x2, y2) = pts[int(side)], pts[(int(side) + 1) % 10]
            out.append((x1 + (x2 - x1) * u, y1 + (y2 - y1) * u))
    return out


def drones(b):
    """Every day with a contribution is a drone. Those of four weeks rise together, as a spark that unfolds, and the star grows from its left point to its right one. Then it waves with the flag."""
    count = [0] * 13
    for d, n in b.days:
        count[b.part(d)] += n > 0
    while sum(count) < 130:                                            # too few for a star
        count = [c + 1 for c in count]
    out, places, whole = "", sorted(star_of(sum(count))), poly(*corners(REACH + 1.5, .382))
    for k in range(13):
        some, places = places[:count[k]], places[count[k]:]
        if not some:
            continue
        piece = {c for c in whole if not places or c[0] < places[0][0]}
        whole -= piece
        x, y = round(sum(p[0] for p in some) / len(some)), round(sum(p[1] for p in some) / len(some))
        dots = "".join(f"M{round(a) - x} {round(c) - y}h2v2h-2z" for a, c in some)
        cloth = b.tl.add([(0, "opacity:0", "linear"), (b.full + .3, "opacity:0", "ease-in"), (b.full + 1.2, "opacity:1", "linear")], f'<path fill="#ffc31f" d="{area({(a - x, c - y) for a, c in piece})}"/><path fill="#fff1a6" d="{dots}"/>', ' opacity="0"') if piece else ""
        t, x0, x1, y1 = b.pulls[k] + .15, b.street[k], HEART[0] + x, HEART[1] + y
        spot = lambda x, y, s: f"{move(x, y)} scale({s})"
        way = [(0, spot(x0, 232, .04), "linear"), (t, spot(x0, 232, .04), "ease-out"), (t + .5, spot(x0 + (x1 - x0) * .4, min(206, y1 + 24), .16), "ease-in-out"), (t + 1.15, spot(x1, y1, 1), "linear")]
        wave = f'<g class="wind" style="animation-delay:{(x / 86) % 1 * 2.6 - 2.6:.2f}s">{{}}</g>'
        out += b.tl.show([(t, b.tl.total)], b.tl.add(way, wave.format(f'<path fill="#ff9a2e" opacity=".35" d="{dots.replace("h2v2h-2z", "h3v3h-3z")}"/><path fill="{GOLD}" d="{dots}"/>' + cloth)))
    return out


def windows(b):
    """Its windows are the red of the flag. A few are lit in the usual way before."""
    out = ""
    early = b.lights[0]
    if early:
        out += b.tl.add([(0, "opacity:0", "linear"), (b.when.nightfall + 1.5, "opacity:0", "linear"), (b.when.nightfall + 1.9, "opacity:1", "linear"), (b.dawn - .35, "opacity:1", "linear"), (b.dawn, "opacity:0", "linear")], f'<path fill="#ffd98a" d="{area(early)}"/>', ' opacity="0"')
    for k in range(13):
        panes, rnd = [c for (_, part), pix in sorted(b.blocks.items()) if part == k for c, kind_ in pix.items() if kind_ == "w"], _rng(f"red{k}")
        if panes:
            bright = {c for c in panes if next(rnd) < .3}
            art = f'<path fill="#ff3d3a" d="{area(set(panes) - bright)}"/>' + (f'<path fill="#ff7a5c" d="{area(bright)}"/>' if bright else "")
            out += b.tl.add([(0, "opacity:0", "linear"), (b.pulls[k], "opacity:0", "ease-out"), (b.pulls[k] + .3, "opacity:1", "linear"), (b.dawn - .35, "opacity:1", "linear"), (b.dawn, "opacity:0", "linear")], art, ' opacity="0"')
    return out


def red_sky(b):
    """When the star is there the sky behind it is the flag, and it waves."""
    sheet = f"M{L} {TOP}H{R}V{HINGE}H{L}z"
    waves = f'<g clip-path="url(#sheet)"><path class="blow" fill="url(#creases)" d="M{L - 86} {TOP}H{R}V{HINGE}H{L - 86}z"/></g>'
    return b.tl.add([(0, "opacity:0", "linear"), (b.full, "opacity:0", "ease-in"), (b.full + .9, "opacity:1", "linear")], f'<path fill="url(#flag)" d="{sheet}"/>{waves}', ' opacity="0"')


# ─────────────────────────────── around it ────────────────────────────
def label(b):
    """A card with a stripe of the other colour behind the numbers of the busiest day."""
    def card(paper, edge):
        return lambda left, top, right, low: f'<path fill="{edge}" d="M{left} {top}H{right}V{low}H{left}z"/><path fill="{paper}" d="M{left + 1} {top + 1}H{right - 1}V{low - 1}H{left + 1}z"/>'
    return plate(b, card("#fffaea", "#d8232a"), card("#2a0f1e", "#e0a92c"), 2)


def crew():
    """The kid wears the red shirt with the star that everybody has on this day, and waves a flag."""
    hand = {(x, y): "#ffd2a6" for x in (43, 44) for y in (80, 81)}
    def small(k):
        pix = {(46, y): "#e9d9b8" for y in range(64, 84)}
        for x in range(13):
            up = round(.9 * math.sin(x * .6 + k * math.pi) * min(1, x / 4))
            pix.update({(47 + x, 64 + y + up): GOLD if (x - 6, y - 4) in ((0, -2), (0, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (-1, 2), (1, 2)) else RED for y in range(9)})
        return {**pix, **hand}
    return flip(*(draw(outline(small(k), "#fff6e2")) for k in (0, 1)), .6)


def emblems():
    """The picture that stands on a flag: the star, red because that flag is the yellow one."""
    cells = {(x, y) for y, row in enumerate(STAR) for x, c in enumerate(row) if c == "#"}
    return {"*": draw(paint({c: RED for c in cells}, {(x, y) for x, y in cells if (x, y + 1) not in cells}, "#9c121c"))}


def defs(b):
    half = b.shape.half(STREET)
    return (f'<clipPath id="sheet"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath><clipPath id="way"><path d="M{L - half + 3:.1f} {STREET - 60}H{R + half - 3:.1f}V{STREET + 4}H{L - half + 3:.1f}z"/></clipPath>'
            '<linearGradient id="flag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b3121d"/><stop offset="1" stop-color="#e02a2c"/></linearGradient>'
            f'<linearGradient id="creases" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="86" y2="14" spreadMethod="repeat"><stop offset="0" stop-color="#3a000a" stop-opacity=".34"/><stop offset=".3" stop-color="#3a000a" stop-opacity="0"/><stop offset=".55" stop-color="#ffb0a0" stop-opacity=".24"/><stop offset=".8" stop-color="#3a000a" stop-opacity="0"/><stop offset="1" stop-color="#3a000a" stop-opacity=".34"/></linearGradient>')


CSS = (".hover{animation:hover 1.9s ease-in-out infinite alternate}@keyframes hover{from{transform:translateY(-1.2px)}to{transform:translateY(1.4px)}}"
       ".wind{animation:wind 2.6s ease-in-out infinite}@keyframes wind{0%,100%{transform:translateY(-1.8px)}50%{transform:translateY(1.8px)}}"
       ".blow{animation:blow 2.6s linear infinite}@keyframes blow{from{transform:translateX(0)}to{transform:translateX(86px)}}")


class QuocKhanh(Season):
    words = ("For Quốc khánh, the National Day, thirteen blocks of people march past the city, each behind a flag with the logo of a technology, and helicopters carry the national flag across the sky. "
             "By night every day with a contribution is a drone. Every technology sends up those of its four weeks and turns the windows below red, and when all of them are in the sky they are the yellow star on a flag as big as the page. ")
    day, dark, hero = DAY, DARK, HERO
    longer, lower, visitor, lamps = 2.6, 4, False, None
    flags, emblems = FLAGS, emblems()

    def dress(self, b):
        line_ = lambda paper, mark: b.shape.quad(302, STREET + 2, paper) + b.shape.quad(STREET + 1, STREET + 2, mark)
        return {"day": {"front": cloud(97, height(b) - 30, (0, 0, 9, 5), (-9, 2, 7, 4), (10, 2, 9, 4)) + f'<g clip-path="url(#sheet)">{squadron(b)}</g>' + smoke(b)}, "night": {"sky": "", "front": red_sky(b) + drones(b)},
                "floor": {"day": line_("#d9cdb2", "#b7a88a"), "night": line_("#33203c", "#4a3050")}, "roofs": {"d": pennants(b)}, "near": parade(b), "lit": windows(b), "sign": label(b), "shine": crew(), "over": {(37, 80): GOLD, (36, 81): GOLD, (37, 81): GOLD, (38, 81): GOLD, (37, 82): GOLD},
                "greeting": "QUOC*KHANH", "turned": b.full + 1.2, "cheer": b.full + 1, "defs": defs(b), "css": CSS}
