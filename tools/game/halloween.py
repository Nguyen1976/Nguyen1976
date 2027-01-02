"""The pop-up book at Halloween.

By day a pumpkin grows on the hill behind the city: every tab that is pulled feeds it, and the busier those four weeks were, the
more it grows. By night it has taken the place of the moon, and every tab carves one of the thirteen holes of its face. Nobody
sees what comes next: it leaps out of the page. The days without a commit are small pumpkins, and their ghosts rise when it is over.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# a plum-coloured city with lights in its windows even by day, under a pale sky
DAY = {"sky": ("#9fb3bd", "#d8d6cb", "#f6e3b6"), "hills": ("#c9bfc0", "#ac9eab"), "lawn": "#dccdb2", "page": "#f8efdc", "rows": ("#dccbd0", "#bfa9b7", "#a18a9f", "#846e88", "#68556f", "#50415a", "#3c3047"), "best": "#e8792f", "hot": "#c4501e",
       "ink": "#3c2c45", "soft": "#857384", "pane": ("#ffa63d", .72), "cast": ("#2c1c38", .2), "mist": ("#fff3dc", .5), "trees": ("#f2b27c", "#f0a062", "#ec8f4b", "#e57f3a", "#db7030", "#cd6229", "#bb5524")}
DARK = {"sky": ("#120d28", "#33204f", "#7a3f68"), "hills": ("#3a2650", "#2d1d43"), "lawn": "#2b2040", "page": "#1b1430", "soft": "#b7a0c4", "rows": ("#6d5788", "#5b4877", "#4b3a66", "#3d2f56", "#302547", "#251c39", "#1b142c"), "best": "#e8843c",
        "trees": ("#b3683f", "#a85d38", "#9a5233", "#8a482f", "#793f2b", "#673628", "#552d24"), "mist": ("#83e6b6", .36)}
HERO = {"C": "#3a2a4d", "P": "#8e5fb0", "Q": "#6a4489", "O": "#e8843c"}
CAT = {"O": "#40344f", "E": "#ffd65c", "P": "#a86f8a", "W": "#675678"}
FLAGS = (("#e8843c", "#35203d"), ("#654672", "#ffe4bd"), ("#3b8480", "#fff1d8"))

LEVEL, WIDE, GROUND = 153, 50, 194             # how high the middle of the big pumpkin is, half its width, and where it stands
MIDDLES = (240, 206, 274, 176, 304, 150, 330)  # where it may stand, the usual place first
LEAP, BACK, RISE = 1.1, 1.95, 2.5              # seconds after the last tab: it is in front of the book, it is back, and the first ghost rises
GHOSTS = 90                                    # more of them than this would be a crowd

SQUASH = ["...k...", ".vvvvv.", "vvvvvvv", "vvvvvvv", "vvvvvvv", ".vvvvv."]
GHOST = ["..###..", ".#####.", ".#o#o#.", ".#####.", ".#####.", "#######", "#.###.#"]
LEAF = ["..#.#..", ".#####.", "#######", ".#####.", "..###..", "...#..."]
HAT = [".......##...", "......###...", ".....##.....", ".....###....", "....####....", "....#####...", "...######...", "..ooooooooo.", "############"]
BARE = ["#.....#....#..", ".#..#..#..#...", "..#..#.#.#..#.", "...#..##..##..", ".#..#.##.#....", "..##..###.....", "....####......", ".....##.......", ".....##.......", ".....##.......", ".....##.......", ".....###......", "....#####....."]
HOUSE = ["......r......", ".....rrr...c.", "....rrrrr..c.", "...rrrrrrr.c.", "..rrrrrrrrrr.", "...wwwwwwww..", "...wdwwwwdw..", "...wwwwwwww..", "...wwwddwww..", "...wdwddwdw..", "...wwwddwww.."]
SPIDER = ["..k.......k..", ".k..k...k..k.", "k..k.kkk.k..k", "..k.kkkkk.k..", ".k.kkekekk.k.", "k..kkkkkkk..k", "..k.kkkkk.k..", ".k.k.....k.k.", "k..........k."]


# ─────────────────────────────── the pumpkin ──────────────────────────
def pumpkin(inks):
    """The big one around (0, 0), made of five lobes that overlap, with its stalk. `inks`: the crease, the skin, where the light falls, the brightest spot, the stalk and its dark side."""
    crease, skin, lit, bright, stalk, dark = inks
    pix = {(x, y): stalk if x < 2 else dark for x, y in poly((-4, -36), (-2.4, -43), (-6, -49), (-1.5, -52), (3.4, -44), (5, -36))}
    for cx, rx, ry in ((-33, 17, 30), (33, 17, 30), (-18, 19, 36), (18, 19, 36), (0, 18, 39)):
        for x, y in disc(cx, 0, rx, ry):
            side, high = (x + .5 - cx) / rx, (y + .5) / ry
            edge = math.hypot(side, high)
            pix[x, y] = crease if edge > .93 else bright if -.5 < side < -.2 and -.72 < high < -.38 else lit if side < .1 and high < .12 and edge < .84 else skin
    return pix


def face():
    """The thirteen holes, in the order in which they are carved: two eyes, a nose, and a grin in ten pieces."""
    eye = lambda s: {(x if s > 0 else -x - 1, y) for x, y in poly((8, -3), (27, -7), (14, -21))}
    grin = {(x, y) for x in range(-34, 34) for y in range(-2, 32) if 10 - 9 * ((x + .5) / 34) ** 2 <= y + .5 <= 27 - 22 * ((x + .5) / 34) ** 2}
    tooth = lambda a, b, y1, y2: {(x, y) for x in range(a, b) for y in range(y1, y2)}
    grin -= tooth(-15, -8, 0, 15) | tooth(8, 15, 0, 15) | tooth(-4, 4, 20, 32) | tooth(-26, -20, 11, 30) | tooth(20, 26, 11, 30)
    cuts = [-34 + 6.8 * i for i in range(11)]
    return [eye(-1), eye(1), poly((-4.5, 5), (4.5, 5), (0, -2))] + [{c for c in grin if a <= c[0] < b} for a, b in zip(cuts, cuts[1:])]


def hole(cells):
    """A hole that is lit from inside: along its upper left edge one sees how thick the shell is."""
    return f'<path fill="#c96a22" d="{area(cells)}"/><path fill="#ffe588" d="{area({(x, y) for x, y in cells if (x - 1, y) in cells and (x, y - 1) in cells})}"/>'


NIGHT_INKS = "#8f3f28", "#b4552b", "#c9662f", "#e28a4a", "#6d6a45", "#4f4c38"
PUPILS = {(s * 16 + a, -11 + b) for s in (-1, 1) for a in range(-2, 2) for b in range(4)}


def stage(b):
    """Where the big pumpkin stands: clear of the sign on the busiest day."""
    x1, high, x2, _ = b.keep_off or (0, H, 0, 0)
    return min(MIDDLES, key=lambda x: (high < GROUND - 6 and x1 - WIDE - 3 < x < x2 + WIDE + 3, MIDDLES.index(x)))


# ─────────────────────────────── by day ───────────────────────────────
def crest():
    return mounds((84, 183, 60), (168, 191, 62), (250, 190, 72), (346, 184, 64), (418, 189, 46)), mounds((66, 201, 56), (150, 206, 54), (236, 207, 60), (322, 205, 54), (396, 201, 52))


def moor(name, pal, x, sign):
    """Two ranges of hills with a bare tree and a crooked house, both clear of the pumpkin and of the sign on the busiest day."""
    far, near = crest()
    night, (x1, _, x2, _) = name == "n", sign or (0, 0, 0, 0)
    free = lambda a, *others: abs(a - x) > WIDE + 10 and not x1 - 10 < a < x2 + 10 and all(abs(a - c) > 22 for c in others)
    tree_ = next((a for a in (96, 384, 124, 356, 152, 328, 180, 300) if free(a)), 96)
    house = next((a for a in (388, 92, 362, 128, 336, 154, 310, 180) if free(a, tree_)), 388)
    wood, roof, wall, pane = ("#1c1230", "#1c1230", "#2b1c40", "#ffb84d") if night else ("#6d5868", "#5b4763", "#b9a3ab", "#5b4763")
    return (f'<path fill="{mix(pal["hills"][0], "#ffffff", .2 if night else .4)}" d="{under(far)}" transform="translate(0 -1)"/><path fill="{pal["hills"][0]}" d="{under(far)}"/>'
            + at(tree_ - 6, far[tree_ - L] + 1 - len(BARE), glyph(BARE, wood)) + at(house - 6, far[house - L] + 1 - len(HOUSE), draw(stamp(HOUSE, {"r": roof, "c": roof, "w": wall, "d": pane})))
            + f'<path fill="{mix(pal["hills"][1], "#ffffff", .16 if night else .35)}" d="{under(near)}" transform="translate(0 -1)"/><path fill="{pal["hills"][1]}" d="{under(near)}"/>')


def garden(b, x):
    """The pumpkin by day. It lies on the hill with its vine, which gets a leaf for every tab, and grows by the share that those four weeks have in the year."""
    far, hops_, out = crest()[0], [b.when.hops + k * HOP for k in range(13)], ""
    x1, high, x2, _ = b.keep_off or (0, H, 0, 0)
    wave = lambda a: far[a - L] - 1 + round(1.6 * math.sin(a / 5.5))
    free = lambda a: not x1 - 3 < a < x2 + 3 or wave(a) < high - 8     # behind the sign on the busiest day there is none
    left, right = ([a for a in side if free(a)] for side in (range(L + 4, x - 20), range(R - 5, x + 20, -1)))
    vine = set().union(*(line((a, wave(a)), (a + s, wave(a + s))) for side, s in ((left, 1), (right, -1)) for a in side))
    out += f'<path fill="#6f7f45" d="{area(vine)}"/>'
    for k, when in enumerate(hops_):                                   # half of the leaves on either side, from the edge of the page to the pumpkin
        side, i, n = (left, k, 6) if k < 6 else (right, k - 6, 7)
        a = side[round((i + .5) * (len(side) - 24) / n)]
        out += at(a, wave(a), f'<g class="t grow" style="animation-delay:{LEAD + when:.2f}s">{at(-3.5, -6, glyph(LEAF, ("#7f9a4d", "#6b8843")[k % 2]))}</g>')
    size, fed, share = [.2], 0, [sum(n for d, n in b.days if b.part(d) == k) for k in range(13)]
    for n in share:
        fed += n
        size.append(.2 + .8 * (fed / sum(share)) ** .6 if fed else size[-1] + .8 / 13)
    size[-1] = 1
    grown = lambda k, more=0: f"transform:scale({size[k] * (1 + more):.3f},{size[k] * (1 - more * .8):.3f})"
    frames = [(0, grown(0), "linear")]
    for k, when in enumerate(hops_):
        frames += [(when + .05, grown(k), "ease-out"), (when + .2, grown(k + 1, .07), "ease-in-out"), (when + .36, grown(k + 1, -.04), "ease-in-out"), (when + .52, grown(k + 1), "linear")]
    return out + at(x, GROUND, b.tl.add(frames, '<ellipse rx="42" ry="5" fill="#5f4a5c" opacity=".28"/>' + at(0, LEVEL - GROUND, draw(big_first(pumpkin(("#b9521f", "#e97c2d", "#f4923f", "#ffb765", "#8a8a4c", "#6a6b3f")))))))


# ─────────────────────────────── by night ─────────────────────────────
def carving(b, x):
    """The pumpkin by night. Every tab cuts out one more piece of its face, and its eyes follow the tabs."""
    holes, out = face(), draw(big_first(pumpkin(NIGHT_INKS)))
    for k, cells in enumerate(holes):
        when = f'style="animation-delay:{LEAD + b.pulls[k] + .1:.2f}s"'
        out += f'<g class="t carved" {when}>{hole(cells)}</g><path class="t c{k % 2}" {when} fill="{NIGHT_INKS[2]}" opacity="0" d="{area(cells)}"/>'
    eyes = lambda dx, dy, seen=1: f"opacity:{seen};transform:translate({dx * 3:.1f}px,{dy * 2:.1f}px)"
    looks, t = [b.shape.gaze(k) for k in range(13)], b.pulls[1] + .3    # both eyes are open by then
    look = [(0, eyes(*looks[1], 0), "linear"), (t, eyes(*looks[1], 0), "linear"), (t + .1, eyes(*looks[1]), "linear")]
    for k in range(2, 13):
        look += [(b.pulls[k] - .25, eyes(*looks[k - 1]), "ease-in-out"), (b.pulls[k] - .05, eyes(*looks[k]), "linear")]
    look += [(b.full + .35, eyes(*looks[12]), "ease-in-out"), (b.full + .55, eyes(0, 0), "linear")]
    out += b.tl.add(look, f'<path fill="#4a1f2b" d="{area(PUPILS)}"/>', ' opacity="0"')
    light_ = b.tl.add([(0, "opacity:0", "linear"), (b.pulls[0], "opacity:0", "linear"), (b.pulls[-1], "opacity:1", "linear"), (b.dawn, "opacity:1", "linear"), (b.dawn + .8, "opacity:0", "linear")], '<g class="flick"><circle r="112" fill="url(#candle)"/></g>', ' opacity="0"')
    sway = b.tl.add([(0, "transform:translateY(6px)", "linear"), (b.when.nightfall, "transform:translateY(6px)", "ease-in-out"), (b.pulls[-1], "transform:translateY(0)", "linear")], out)
    leap = b.full + LEAP
    return at(x, LEVEL, light_ + b.tl.show([(0, leap - .22), (b.full + BACK, b.tl.total)], sway, 1))


def boo(b, x):
    """It leaps out of the page, right in front of whoever is looking, and goes back as if nothing had happened."""
    leap, back, (mx, my) = b.full + LEAP, b.full + BACK, (CX, (b.shape.top + b.shape.low) / 2 - 6)
    far = f"transform:translate({x}px,{LEVEL}px) scale(1)"
    near = lambda k, a=0, y=0: f"transform:translate({mx}px,{my + y:g}px) scale({k}) rotate({a}deg)"
    frames = [(0, far, "linear"), (leap - .22, far, "ease-out"), (leap - .1, f"transform:translate({x}px,{LEVEL + 7}px) scale(1.06,.84)", "cubic-bezier(.3,.1,.3,1)"), (leap + .1, near(3.2, -4, -8), "ease-in-out")]
    frames += [(leap + .1 + .07 * (i + 1), near(3.05 + .05 * (i % 2), (3, -3, 2, -2, 1)[i], (4, -3, 3, -2, 0)[i]), "ease-in-out") for i in range(5)]
    frames += [(back - .28, near(3.1), "ease-in"), (back, far, "linear")]
    word = f'<g transform="translate({mx:g} {my + 98:g})">' + "".join(text("BOO!", a, c, ink, 9, "middle", None) for a, c, ink in ((4, 4, "#2b1637"), (0, 0, "#ffe9c0"))) + "</g>"
    shout = b.tl.add([(0, "opacity:0;transform:scale(.4)", "linear"), (leap, "opacity:0;transform:scale(.4)", "ease-out"), (leap + .16, "opacity:1;transform:scale(1.1)", "ease-in-out"), (leap + .26, "opacity:1;transform:scale(1)", "linear"), (back - .3, "opacity:1;transform:scale(1)", "ease-in"), (back - .16, "opacity:0;transform:scale(.9)", "linear")],
                     word, f' opacity="0" style="transform-origin:{mx:g}px {my + 120:g}px"')
    dark = b.tl.add([(0, "opacity:0", "linear"), (leap - .1, "opacity:0", "linear"), (leap + .08, "opacity:.62", "linear"), (back - .3, "opacity:.62", "linear"), (back, "opacity:0", "linear")], f'<rect{b.shape.corner()} fill="#150b24"/>', ' opacity="0"')
    return b.tl.show([(leap - .22, back)], dark + b.tl.add(frames, '<circle r="88" fill="url(#candle)"/><use href="#jack"/>') + shout)


def squashes(b):
    """The small pumpkins that stand on the days without a commit: [(tab, x, y, what of its face can be seen)]."""
    seen, out = {}, []
    for (row, _), pix in sorted(b.blocks.items()):
        seen.update(dict.fromkeys(pix, row))
    for d, n in b.days:
        if not n:
            x, y, row = b.place(d)
            grin = {(x + a, y + c) for a, c in ((-2, -4), (2, -4), (-1, -2), (0, -2), (1, -2))}
            out.append((b.part(d), x, y, {c for c in grin if seen.get(c) == row}))
    return out


def ghosts(b, small):
    """One rises from every day without a commit, from left to right; if there are too many, from every second or third."""
    some, rnd, out = sorted(small, key=lambda s: s[1])[::max(1, -(-len(small) // GHOSTS))], _rng("ghosts"), ""
    for i, (_, x, y, _) in enumerate(some):
        k, size = i % 3, .8 + .5 * next(rnd)
        out += at(x, y - 3, f'<g class="t h{k}" style="--y:{-46 - 50 * next(rnd):.0f}px;animation-delay:{LEAD + b.full + RISE + 1.5 * (x - L) / (R - L) + .5 * next(rnd):.2f}s" opacity="0"><use href="#ghost" transform="scale({size:.2f})"/></g>')
    return out


def emblems():
    """The picture that stands on a flag: a pumpkin with a face."""
    body = disc(6.5, 7.2, 6.4, 4.9)
    pix = paint({c: "#ef8a35" for c in body}, {c for c in body if c[0] in (3, 9)}, "#cf6a25")
    paint(pix, {(6, 1), (6, 2), (7, 1)}, "#7f9a4d")
    return {"*": draw(big_first(paint(pix, {(3, 5), (4, 6), (3, 6), (9, 5), (8, 6), (9, 6), (3, 9), (4, 9), (5, 10), (6, 9), (7, 10), (8, 9), (9, 9)}, "#3a1d33")))}


def defs():
    jack = draw(big_first(pumpkin(NIGHT_INKS))) + "".join(hole(cells) for cells in face()) + f'<path fill="#4a1f2b" d="{area(PUPILS)}"/>'
    ghost = {(x - 3, y - 5): "#f6f2ff" if c == "#" else "#3a2a4d" for y, row in enumerate(GHOST) for x, c in enumerate(row) if c != "."}
    return f'<g id="jack">{jack}</g><g id="ghost">{draw(ghost)}</g>' + light("candle", "#ff9a3c", .62)


def css(loop, day_gone, night_gone):
    """How the pieces move. `*_gone`: seconds after which a piece is reset, unseen."""
    pct = lambda t: f"{t / loop * 100:.3f}%"
    def drift(name, way, secs=3.3, n=10):
        """A ghost pops up, sways upward and fades."""
        at_ = lambda s: f"opacity:{min(1, 5 * s, 2.4 * (1 - s)):.2f};transform:translate({way * 7 * math.sin(math.tau * 1.3 * s):.1f}px,calc(var(--y)*{s ** .8:.3f})) scale({min(1, .3 + 3 * s):.2f})"
        return f".{name}{{animation-name:{name}}}@keyframes {name}{{" + "".join(f"{pct(secs * i / n)}{{{at_(i / n)}}}" for i in range(n + 1)) + f"100%{{{at_(0)}}}}}"
    fall = lambda name, way: kind(loop, name, "opacity:0;transform:translate(0,0)", [(.03, "opacity:1;transform:translate(0,0)"), (.28, f"opacity:1;transform:translate({5 * way}px,3px) rotate({6 * way}deg) scale(1.12)"), (.85, f"opacity:0;transform:translate({13 * way}px,58px) rotate({52 * way}deg) scale(1.1)")], 1.2)
    return (kind(loop, "grow", "transform:scale(0)", [(.2, "transform:scale(1.25)"), (.4, "transform:scale(1)")], day_gone) + kind(loop, "carved", "opacity:0", [(.06, "opacity:1")], night_gone) + kind(loop, "lit", "opacity:0", [(.3, "opacity:1")], night_gone)
            + fall("c0", -1) + fall("c1", 1) + drift("h0", 1) + drift("h1", -1) + drift("h2", .55)
            + ".flick{animation:flick 2.3s ease-in-out infinite}@keyframes flick{0%,100%{opacity:1}22%{opacity:.8}40%{opacity:.96}63%{opacity:.74}80%{opacity:.9}}")


class Halloween(Season):
    words = ("For Halloween a pumpkin grows behind the city by day, and every technology feeds it with the commits of its four weeks. By night it is the moon, and every technology carves one of the thirteen holes of its face, "
             "until it leaps out of the page and ghosts rise from the days without a commit. ")
    day, dark, hero, kitten = DAY, DARK, HERO, CAT
    longer = 3.2
    visitor = at(1, 0, draw(outline(stamp(SPIDER, {"k": "#241733", "e": "#ffb84d"}), "#fff6e2")))
    flags, emblems = FLAGS, emblems()

    def tree(self, x, y, week, luck):
        return {(x + a - 3, y + b - len(SQUASH)): c for b, row in enumerate(SQUASH) for a, c in enumerate(row) if c != "."}

    def dress(self, b):
        x, small = stage(b), squashes(b)
        shine = ""
        for k in range(13):
            cells = set().union(*(grin for part, _, _, grin in small if part == k))
            if cells:
                shine += f'<path class="t lit" style="animation-delay:{LEAD + b.pulls[k] + .1:.2f}s" fill="#ffd35e" d="{area(cells)}"/>'
        hat = {(a + 31, c + 64): "#e8843c" if v == "o" else "#3a2a4d" for c, row in enumerate(HAT) for a, v in enumerate(row) if v != "."}
        return {"day": {"sky": "", "hills": moor("d", b.sunny, x, b.keep_off), "front": "".join(clouds()) + garden(b, x)}, "night": {"sky": "", "hills": moor("n", b.starry, x, b.keep_off), "front": "".join(stars()) + carving(b, x)},
                "lit": shine, "air": b.tl.show([(b.full + RISE, b.dawn + 1)], ghosts(b, small)) + boo(b, x), "over": hat, "greeting": "HALLOWEEN*", "turned": b.full + LEAP, "cheer": b.full + LEAP + .1,
                "defs": defs(), "css": css(b.tl.total, b.when.dusk - b.when.hops + 1.6, b.dawn - b.pulls[0] + 2.1)}
