"""The pop-up book for Giỗ Tổ, the day of the Hùng Kings, which is the tenth of the third lunar month.

A bronze drum stands behind the city, and it is a calendar as well: its outer ring has a tooth for every week, as high as that
week was busy, and inside it a Lạc bird flies for every technology. By day every tab that is pulled pours the bronze of its four
weeks into the mould. By night it beats the drum: a ring goes out from the star in the middle, the city hops, and its bird
lights up. In the end the rings of the drum turn, the birds one way and the weeks the other.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

# a city the colour of old bronze on a misty morning, and a night lit by a fire
DAY = {"sky": ("#a9c6bd", "#dfe5cb", "#fbedc4"), "hills": ("#c3d3a4", "#a5bf8a"), "lawn": "#ecdfae", "page": "#fbf3da", "rows": ("#f3ecca", "#e4d9a9", "#d0c48b", "#b5ac74", "#979360", "#787a51", "#5d6446"), "best": "#c8452f", "hot": "#b93d2a",
       "ink": "#46382b", "soft": "#8a7a5c", "pane": ("#3d3320", .24), "cast": ("#3c3a20", .18), "mist": ("#fff8dc", .55), "trees": ("#a9cf9f", "#93c08d", "#7cb07c", "#659e6c", "#508b5e", "#3f7851", "#316646")}
DARK = {"sky": ("#0c1c24", "#1f4143", "#8d7a48"), "hills": ("#23474a", "#1d3c40"), "lawn": "#23403f", "page": "#15292f", "soft": "#a9bba0", "rows": ("#7d8763", "#69765a", "#566552", "#45554a", "#364642", "#293839", "#1e2b30"), "best": "#e0994a",
        "trees": ("#5c8a72", "#4e7c69", "#416e60", "#356056", "#2b524b", "#224541", "#1a3937"), "mist": ("#ffb765", .45)}
HERO = {"C": "#b5452f", "H": "#3b2a2c", "P": "#a8402c", "Q": "#7f2f24", "O": "#d9a24a"}
FLAGS = (("#b8402f", "#ffe9bd"), ("#e3b04b", "#5a2f20"), ("#5d7f6b", "#fff3d2"))

RIM = 62                                       # the radius of the drum
MIDDLES = (240, 206, 274, 176, 304, 150, 330, 134, 346)      # where it may stand, the usual place first
LEVEL = 150                                    # how high its middle is
LINES = (19.5, 28.5, 45.5)                     # the rings that are cast around the star, around the dots and around the birds
FLY = 37                                       # how far from the middle the birds fly
TOOTH = 46.5, 11.5                             # where the teeth begin, and how long the longest one is
BEATS = .7, 1.3, 1.6, 2.2                      # the last beats, in seconds after the last tab

# what the parts of the drum are made of: the mould, the bronze by day, and the old bronze by night
CLAY = {"base": "#e8d8ae", "line": "#d3bd8b", "star": "#d8c392", "dot": "#d3bd8b", "bird": "#d8c392", "tooth": "#dcc997", "rim": "#d3bd8b", "glow": "#dfcb9b"}
BRONZE = {"base": "#a8783a", "line": "#ecc77a", "star": "#ffe2a0", "dot": "#dcb064", "bird": "#f7d891", "tooth": "#e0b468", "rim": "#d09c50", "glow": "#8d602e"}
PATINA = {"base": "#254a4b", "line": "#5c8378", "star": "#8fb09a", "dot": "#4d756d", "bird": "#4f786f", "tooth": "#456d66", "rim": "#3b625e", "glow": "#1d3d40"}

# a Lạc bird that flies to the right, as strokes that are (x, y, half as wide as this) at either end: its neck, head, beak and crest, its tail, its body and its wings
BIRD = [(0, 0, .8, 5.2, .2, .7), (5.2, .3, 1.1, 5.5, .3, 1.1), (5.6, 0, .6, 8.3, -.5, .45), (4.6, 1, .5, 2.2, 2.3, .45), (-2, 0, .8, -6.8, 1.9, .55), (-2, 0, .8, -7.3, 0, .5), (-2, 0, .8, -6.8, -1.9, .55),
        (-2.2, 0, 1.3, 1, 0, 1.2), (.4, 0, 1.6, -.1, 3.4, 1.4), (-.1, 3.4, 1.4, -2.2, 6.4, .75), (.4, 0, 1.6, -.1, -3.4, 1.4), (-.1, -3.4, 1.4, -2.2, -6.4, .75)]
CAKE = ["...........", ".ggYggggYgg.", ".ggYggggYgg.", ".YYYYYYYYYY.", ".ggYggggYgg.", ".dgYggggYgd.", ".dgYggggYgd.", ".ggYggggYgg.", ".YYYYYYYYYY.", ".ggYggggYgg.", ".ddYddddYdd."]
TEMPLE = [".......r.......", ".r....rrr....r.", "..rrrrrrrrrrr..", "....wwwwwww....", ".r..wdwdwdw..r.", "..rrrrrrrrrrr..", "...wwwwwwwww...", "...wdwdddwdw...", "...wdwdddwdw...", "..sssssssssss.."]
TEMPLE_COLORS = {"d": {"r": "#a9472f", "w": "#fbeccb", "d": "#6d3a2a", "s": "#d9c590"}, "n": {"r": "#2a2f35", "w": "#8a7a52", "d": "#ffcf73", "s": "#35544f"}}
HILLTOPS = (378, 104, 352, 128, 396, 86)       # where the temple may stand
SUMMIT = 181
PALM = [".v.v.v.", "vvvvvvv", ".vvvvv.", "v.vkv.v", "...k...", "...k..."]


# ─────────────────────────────── the drum ─────────────────────────────
class Drum:
    """The face of the drum around (0, 0), pixel by pixel: [(x, y, the part that it belongs to, its week, its tab)]. The year begins at the top and runs clockwise."""
    def __init__(self, days):
        start = days[0][0]
        self.weeks = (days[-1][0] - start).days // 7 + 1
        busy, mine = [0] * self.weeks, {}
        for d, n in days:
            busy[(d - start).days // 7] += n
        for w in range(self.weeks):
            mine.setdefault(self.tab(w), []).append(w)
        most, first, far = max(busy) or 1, *TOOTH
        high = [far * (n / most) ** .65 if n else 0 for n in busy]
        centre = {k: (ws[0] + ws[-1] + 1) / 2 / self.weeks for k, ws in mine.items()}
        rays = [(4 * u, 4 * v, 1.6, 16.6 * u, 16.6 * v, .55) for u, v in ((math.sin(math.tau * i / 14), -math.cos(math.tau * i / 14)) for i in range(14))]      # as many as on the drum of Ngọc Lũ
        self.pixels = []
        for x, y in sorted(disc(0, 0, RIM)):
            r, turn = math.hypot(x + .5, y + .5), math.atan2(x + .5, -y - .5) / math.tau % 1
            w = min(self.weeks - 1, int(turn * self.weeks))
            k, across = self.tab(w), turn * self.weeks - w
            # where this pixel is for a bird in the middle of its tab: they all fly against the clock
            ahead, up = (centre[k] - turn) * math.tau * FLY, r - FLY
            what = ("star" if r < 6 or r < 18 and on(rays, x + .5, y + .5) else "line" if any(abs(r - line) < .6 for line in LINES) else "rim" if r > RIM - 2.6
                    else "dot" if abs(r - 24) < 1.3 and abs((turn * 26) % 1 - .5) * math.tau * 24 / 26 < 1.3
                    else "bird" if abs(r - FLY) < 8 and on(BIRD, ahead, up)
                    else "tooth" if high[w] and first <= r < first + 1 + high[w] and abs(across - .5) * math.tau * r / self.weeks < min(1.9, .36 * math.tau * r / self.weeks)
                    else "glow" if r < 18 else "base")
            self.pixels.append((x, y, what, w, k))

    def tab(self, week):
        return min(12, week * 13 // self.weeks)

    def draw(self, inks, *parts, tab=None):
        """These parts of the face, or all of them, perhaps only where they belong to one tab."""
        return draw(big_first({(x, y): inks[what] for x, y, what, _, k in self.pixels if (not parts or what in parts) and tab in (None, k)}))

    def area(self, *parts, tab=None):
        return area({(x, y) for x, y, what, _, k in self.pixels if (not parts or what in parts) and tab in (None, k)})


def on(strokes, x, y):
    """Whether a point lies on one of these strokes."""
    for x1, y1, r1, x2, y2, r2 in strokes:
        dx, dy = x2 - x1, y2 - y1
        t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - x1 - t * dx, y - y1 - t * dy) <= r1 + (r2 - r1) * t:
            return True
    return False


def stage(b):
    """Where the drum and the temple stand: clear of the sign on the busiest day, and the temple where few houses hide it."""
    x1, high, x2, _ = b.keep_off or (0, H, 0, 0)
    behind = lambda x, far: max(0, min(x2, x + far) + 3 - max(x1, x - far))
    wide = math.sqrt(max(0, RIM ** 2 - max(0, high - LEVEL) ** 2))     # half the width of the drum where the sign begins
    drum = min(MIDDLES, key=lambda x: (wide and behind(x, wide), MIDDLES.index(x)))
    roofs = [c for pix in b.blocks.values() for c in pix if c[1] < SUMMIT + 8]
    return drum, min(HILLTOPS, key=lambda x: (high < SUMMIT and behind(x, 10) > 0 or abs(x - drum) < RIM + 12, sum(abs(a - x) < 9 for a, _ in roofs) // 12, HILLTOPS.index(x)))


def casting(b, drum):
    """The drum by day: an empty mould, into which every tab pours its bronze. It is white hot at first and then cools down."""
    out = drum.draw(CLAY)
    for k in range(13):
        part = drum.area(tab=k)
        if part:
            when = LEAD + b.when.hops + k * HOP + .1
            out += f'<g class="t pour" style="animation-delay:{when:.2f}s">{drum.draw(BRONZE, tab=k)}</g><g class="t cool" style="animation-delay:{when:.2f}s" opacity="0"><path fill="#ff8a33" d="{part}"/></g><g class="t melt" style="animation-delay:{when:.2f}s" opacity="0"><path fill="#fff2b8" d="{part}"/></g>'
    return out


def drumming(b, drum, x, last):
    """The drum by night: every tab beats it and lights its bird and its weeks. After the `last` beat its rings turn."""
    def lit(part):
        out = ""
        for k, hue in enumerate(b.hues):
            d = drum.area(part, tab=k)
            if d:
                out += f'<path class="t lit" style="animation-delay:{LEAD + b.pulls[k] + .05:.2f}s" fill="{carry(hue) if part == "bird" else "#ffd277"}" d="{d}"/>'
        return out
    turn = lambda part, degrees: b.tl.add([(0, "transform:rotate(0deg)", "linear"), (b.full + BEATS[0], "transform:rotate(0deg)", "cubic-bezier(.3,0,.7,1)"), (b.dawn + .4, f"transform:rotate({degrees}deg)", "linear")], drum.draw(PATINA, part) + lit(part))
    flash = [(0, "opacity:0", "linear")]
    for t in [*b.pulls, *last]:
        flash += [(t, "opacity:0", "linear"), (t + .05, "opacity:1", "ease-out"), (t + .6, "opacity:.0", "linear")]
    bare = drum.draw({**PATINA, "bird": PATINA["base"], "tooth": PATINA["base"]})
    glow = b.tl.add([(0, "opacity:0", "linear"), (b.pulls[0], "opacity:0", "linear"), (b.pulls[-1], "opacity:1", "linear"), (b.dawn, "opacity:1", "linear"), (b.dawn + .6, "opacity:0", "linear")], '<circle r="104" fill="url(#fire)"/>', ' opacity="0"')
    beat = b.tl.add(hops(b, last, lambda v: f"transform:scale({1 + .035 * v:g})"), bare + turn("tooth", 360) + turn("bird", -360)
                    + b.tl.add(flash, f'<circle r="26" fill="url(#beat)"/><path fill="#fff6cf" d="{drum.area("star")}"/>', ' opacity="0"'))
    return glow + beat


def hops(b, last, state):
    """What every beat does, as frames: `state(1)` for a moment, and `state(0)` in between."""
    frames = [(0, state(0), "linear")]
    for t in [*b.pulls, *last]:
        frames += [(t, state(0), "ease-out"), (t + .07, state(1), "ease-in-out"), (t + .3, state(0), "linear")]
    return frames


def rings(b, x):
    """The sound of every beat, which runs over the sky in the colour of its tab."""
    return f'<g clip-path="url(#sky)">{at(x, LEVEL, "".join(f"""<circle class="t ring" style="animation-delay:{LEAD + t:.2f}s" r="{RIM}" fill="none" stroke="{carry(hue)}" stroke-width="1.1" opacity="0"/>""" for t, hue in zip(b.pulls, b.hues)))}</g>'


def thunder(x, last):
    """The last beats are heard outside the book as well."""
    return at(x, LEVEL, "".join(f'<circle class="t roar" style="animation-delay:{LEAD + t:.2f}s" r="{RIM}" fill="none" stroke="#ffe0a0" stroke-width=".7" opacity="0"/>' for t in last))


# ─────────────────────────────── the land ─────────────────────────────
def slopes():
    return mounds((92, 184, 58), (172, 190, 64), (262, 187, 70), (352, 181, 62), (420, 188, 50)), mounds((60, 200, 52), (134, 203, 50), (216, 206, 56), (300, 204, 52), (384, 200, 56))


def tea(name, pal, temple):
    """The tea hills of Phú Thọ, with the rows of bushes as thin lines, and the temple on top."""
    out, night = "", name == "n"
    for k, color in enumerate(pal["hills"]):
        row = mix(color, "#3f6b3c", .2) if not night else mix(color, "#9fc7a5", .1)
        out += f'<use href="#r{k}" y="-1" fill="{mix(color, "#ffffff", .18 if night else .5)}"/><use href="#r{k}" fill="{color}"/>'
        out += "".join(f'<use href="#r{k}" y="{5 * j + a}" fill="{ink}"/>' for j in range(1, 8) for a, ink in ((-1, row), (0, color)))
        if not k:
            out += at(temple - 7, slopes()[0][temple - L] + 1 - len(TEMPLE), draw(stamp(TEMPLE, TEMPLE_COLORS[name])))
    return out


def feathers():
    """The headdress that the people on the drum wear."""
    out = {}
    for (x, y), ink in (((29, 66), "#f3e3bd"), ((32, 62), "#c8452f"), ((36, 60), "#f3e3bd"), ((40, 61), "#e3b04b"), ((43, 65), "#f3e3bd")):
        quill = line((36, 72), (x, y))
        out.update({c: ink for c in quill | {(a + 1, c) for a, c in quill if c < 69}})
    return out


def stick(b, last):
    """The kid beats along: the stick is up, and for every beat it comes down."""
    pose = lambda end: draw(outline({**{c: "#8a5a34" for c in line((41, 80), end)}, **{c: "#c8452f" for c in disc(end[0] + .5, end[1] + .5, 1.9)}}, "#fff6e2"))
    down, spans, seen = [(t - .02, t + .17) for t in [*b.pulls, *last]], [], 0
    for a, z in down:
        spans, seen = spans + [(seen, a)], z
    return b.tl.show(spans + [(seen, b.tl.total)], pose((48, 70)), 1) + b.tl.show(down, pose((50, 79)))


def emblems():
    """The two pictures that stand on flags: the star of the drum, and a bánh chưng, the square cake that the eighteenth son of a Hùng King offered to his ancestors."""
    star = poly(*((r * math.sin(math.pi * k / 8) + 6.5, 6.5 - r * math.cos(math.pi * k / 8)) for k in range(16) for r in ((2.9 if k % 2 else 7),)))
    return {"*": f'<path fill="#ffe9bd" d="{area(star)}"/>', "o": draw(big_first(stamp(CAKE, {"g": "#8fb765", "d": "#6f9a52", "Y": "#f6e3ae"})))}


def defs():
    return ("".join(f'<path id="r{k}" d="{under(tops, HINGE + 46)}"/>' for k, tops in enumerate(slopes()))
            + f'<clipPath id="sky"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath>' + light("fire", "#ffb45a", .5) + light("beat", "#ffe39a", .9))


def css(loop, day_gone, night_gone):
    """How the pieces move. `*_gone`: seconds after which a piece is reset, unseen."""
    return (kind(loop, "pour", "opacity:0", [(.12, "opacity:1")], day_gone) + kind(loop, "melt", "opacity:0", [(.1, "opacity:1"), (.22, "opacity:1"), (.8, "opacity:0")], day_gone)
            + kind(loop, "cool", "opacity:0", [(.1, "opacity:1"), (.5, "opacity:1"), (2.1, "opacity:0")], day_gone) + kind(loop, "lit", "opacity:0", [(.12, "opacity:1")], night_gone)
            + kind(loop, "ring", "opacity:0;transform:scale(.3)", [(.08, "opacity:.8;transform:scale(.42)"), (1.5, "opacity:0;transform:scale(3.4)")], 2)
            + kind(loop, "roar", "opacity:0;transform:scale(.3)", [(.1, "opacity:.75;transform:scale(.6)"), (1.7, "opacity:0;transform:scale(6)")], 2))


class GioTo(Season):
    words = ("For Giỗ Tổ, the day of the Hùng Kings, a bronze drum stands behind the city: it has a tooth for every week of the year and a Lạc bird for every technology. By day every tab pours its part of the bronze, "
             "and by night it beats the drum, so that the city hops and its bird lights up. ")
    day, dark, hero = DAY, DARK, HERO
    longer, visitor = 3.4, False
    flags, emblems = FLAGS, emblems()

    def tree(self, x, y, week, luck):
        return {(x + a - 3, y + b - len(PALM)): c for b, row in enumerate(PALM) for a, c in enumerate(row) if c != "."}

    def dress(self, b):
        drum, (x, temple), last = Drum(b.days), stage(b), [b.full + t for t in BEATS]
        cheer = last[-1] + .5
        return {"day": {"sky": "", "hills": tea("d", b.sunny, temple), "front": "".join(clouds()) + at(x, LEVEL, casting(b, drum))},
                "night": {"sky": "", "hills": tea("n", b.starry, temple), "front": "".join(stars()) + rings(b, x) + at(x, LEVEL, drumming(b, drum, x, last))},
                "beat": lambda city: b.tl.add(hops(b, last, lambda v: f"transform:translateY({-1.6 * v:g}px)"), city),
                "air": thunder(x, last), "held": feathers(), "shine": stick(b, last), "greeting": "10*THANGo3", "turned": last[0], "cheer": cheer,
                "defs": defs(), "css": css(b.tl.total, b.when.dusk - b.when.hops + 1.6, b.dawn - b.pulls[0] + 2.1)}
