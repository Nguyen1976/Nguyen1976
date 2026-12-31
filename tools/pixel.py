"""Shared pixel-art toolkit for the profile images: font, sprites, windows and loop timing."""
import hashlib
import html
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
INK, WHITE, GOLD, BOX = "#16161e", "#f4f5ff", "#ffc857", "#1c1f3d"


def mix(c1, c2, t):
    """Blend two #rrggbb colours: t=0 gives c1, t=1 gives c2."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _rng(seed):
    """Tiny deterministic PRNG, so the same data always draws the same windows."""
    state = int(hashlib.sha256(seed.encode()).hexdigest()[:16], 16)
    while True:
        state = (state * 6364136223846793005 + 1442695040888963407) % 2**64
        yield (state >> 11) / 2**53


# ─────────────────────────────── pixel art ────────────────────────────
GLYPHS = {k: v.split("/") for k, v in {
    "A": ".#./#.#/###/#.#/#.#", "B": "##./#.#/##./#.#/##.", "C": ".##/#../#../#../.##", "D": "##./#.#/#.#/#.#/##.",
    "E": "###/#../##./#../###", "F": "###/#../##./#../#..", "G": ".###/#.../#.##/#..#/.###", "H": "#.#/#.#/###/#.#/#.#",
    "I": "###/.#./.#./.#./###", "J": "..#/..#/..#/#.#/.#.", "K": "#.#/#.#/##./#.#/#.#", "L": "#../#../#../#../###",
    "M": "#...#/##.##/#.#.#/#...#/#...#", "N": "#..#/##.#/#.##/#..#/#..#", "O": ".#./#.#/#.#/#.#/.#.", "P": "##./#.#/##./#../#..",
    "Q": ".#./#.#/#.#/##./.##", "R": "##./#.#/##./#.#/#.#", "S": ".##/#../.#./..#/##.", "T": "###/.#./.#./.#./.#.",
    "U": "#.#/#.#/#.#/#.#/###", "V": "#.#/#.#/#.#/#.#/.#.", "W": "#...#/#...#/#.#.#/##.##/#...#", "X": "#.#/#.#/.#./#.#/#.#",
    "Y": "#.#/#.#/.#./.#./.#.", "Z": "###/..#/.#./#../###", "0": "###/#.#/#.#/#.#/###", "1": ".#./##./.#./.#./###",
    "2": "###/..#/###/#../###", "3": "###/..#/.##/..#/###", "4": "#.#/#.#/###/..#/..#", "5": "###/#../###/..#/###",
    "6": "###/#../###/#.#/###", "7": "###/..#/..#/.#./.#.", "8": "###/#.#/###/#.#/###", "9": "###/#.#/###/..#/###",
    ",": "../../../../.#/#.", "-": ".../.../###/.../...", "!": "#/#/#/./#", "?": "##./..#/.#./.../.#.", "+": ".../.#./###/.#./...", " ": "../../../../..",
}.items()}

# a slender 4x7 face for the finer 480-pixel-wide images
FINE = {k: v.split("/") for k, v in {
    "A": ".##./#..#/#..#/####/#..#/#..#/#..#", "B": "###./#..#/#..#/###./#..#/#..#/###.", "C": ".##./#..#/#.../#.../#.../#..#/.##.",
    "D": "###./#..#/#..#/#..#/#..#/#..#/###.", "E": "####/#.../#.../###./#.../#.../####", "F": "####/#.../#.../###./#.../#.../#...",
    "G": ".##./#..#/#.../#.##/#..#/#..#/.###", "H": "#..#/#..#/#..#/####/#..#/#..#/#..#", "I": "###/.#./.#./.#./.#./.#./###",
    "J": "..##/...#/...#/...#/...#/#..#/.##.", "K": "#..#/#..#/#.#./##../#.#./#..#/#..#", "L": "#.../#.../#.../#.../#.../#.../####",
    "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#", "N": "#..#/##.#/##.#/#.##/#.##/#..#/#..#", "O": ".##./#..#/#..#/#..#/#..#/#..#/.##.",
    "P": "###./#..#/#..#/###./#.../#.../#...", "Q": ".##./#..#/#..#/#..#/#..#/#.#./.#.#", "R": "###./#..#/#..#/###./#.#./#..#/#..#",
    "S": ".###/#.../#.../.##./...#/...#/###.", "T": "#####/..#../..#../..#../..#../..#../..#..", "U": "#..#/#..#/#..#/#..#/#..#/#..#/.##.",
    "V": "#...#/#...#/#...#/#...#/.#.#./.#.#./..#..", "W": "#...#/#...#/#...#/#.#.#/#.#.#/#.#.#/.#.#.", "X": "#...#/#...#/.#.#./..#../.#.#./#...#/#...#",
    "Y": "#...#/#...#/.#.#./..#../..#../..#../..#..", "Z": "####/...#/..#./.#../#.../#.../####",
    "0": ".##./#..#/#..#/#..#/#..#/#..#/.##.", "1": ".#./##./.#./.#./.#./.#./###", "2": ".##./#..#/...#/..#./.#../#.../####",
    "3": "###./...#/...#/.##./...#/...#/###.", "4": "#..#/#..#/#..#/####/...#/...#/...#", "5": "####/#.../###./...#/...#/#..#/.##.",
    "6": ".##./#.../#.../###./#..#/#..#/.##.", "7": "####/...#/...#/..#./..#./.#../.#..", "8": ".##./#..#/#..#/.##./#..#/#..#/.##.",
    "9": ".##./#..#/#..#/.###/...#/...#/.##.", ",": "../../../../../../.#/#.", "-": ".../.../.../###/.../.../...",
    "+": ".../.../.#./###/.#./.../...", "!": "#/#/#/#/#/./#", " ": "../../../../../../..",
}.items()}

HEAD = ["....HHHH....",
        "..CCCCCCHH..",
        "..HHHHHHHH..",
        ".HHHHSSSS...",
        ".CCHSSESES..",
        ".CCHSSESES..",
        "..HSSSSSSS..",
        "...SSSSSS..."]
HERO = {
    "run1": HEAD + [".OOPPPPP....", ".OOPPQPPP...", ".OOPPQPPSS..", ".OOPPPPP....", "...PPPPP....",
                    "...BBBBBB...", "..BBB..BBB..", ".WWW....WW.."],
    "run2": HEAD + [".OOPPPPP....", ".OOPPQPP....", ".OOPPSSP....", ".OOPPPPP....", "...PPPPP....",
                    "....BBBB....", "....BBB.....", "....WWWW...."],
    "jump": HEAD + [".OOPPPPP.SS.", ".OOPPPPPPP..", ".OOPPPPP....", ".OOPPPPP....", "...PPPPP....",
                    "...BBBBBBB..", "..BBB..BWW..", ".WWW........"],
}
HERO_COLORS = {"H": "#6b4470", "C": "#7dcfff", "S": "#ffd2a6", "E": INK, "P": "#bb9af7", "Q": "#8a63d2",
               "O": "#ff9e64", "B": "#4a6fd1", "W": WHITE}
BUG = [".R.....R.", "..R...R..", "..RRRRR..", ".RWERWER.", "RRRRRRRRR", ".R.R.R.R."]
BUG_FLAT = ["RRRRRRRRR", ".RRRRRRR."]
BUG_COLORS = {"R": "#f7768e", "W": WHITE, "E": INK}
COIN = [".YYY.", "YYLYY", "YLYYY", "YYYYY", ".YYY."]
COIN_COLORS = {"Y": "#ffc857", "L": "#fff3c4"}
BLOCK = ["YYYYYYYYYYYY", "YLLLLLLLLLLD", "YLYYYYYYYYYD", "YLYYIIIIYYYD", "YLYYYYYIYYYD", "YLYYYYIIYYYD",
         "YLYYYYIYYYYD", "YLYYYYYYYYYD", "YLYYYYIYYYYD", "YLYYYYYYYYYD", "YDDDDDDDDDDD"]
BLOCK_COLORS = {"Y": "#ffb454", "L": "#ffd68a", "D": "#c9772e", "I": INK}
USED_COLORS = {"Y": "#6f5a63", "L": "#85707a", "D": "#4d3d47", "I": "#6f5a63"}
CLOUD = ["......WWWWW.........", "...WWWWWWWWWW.......", ".WWWWWWWWWWWWWWWW...", "WWWWWWWWWWWWWWWWWWWW", ".LLLLLLLLLLLLLLLLLL."]
CLOUD_COLORS = {"W": WHITE, "L": "#b9c3ea"}


def rects(cells):
    """One path for a set of (x, y) pixels, merged into horizontal runs."""
    out, cells = [], set(cells)
    for x, y in sorted(cells, key=lambda c: (c[1], c[0])):
        if (x - 1, y) in cells:
            continue
        n = 1
        while (x + n, y) in cells:
            n += 1
        out.append(f"M{x} {y}h{n}v1h-{n}z")
    return "".join(out)


def sprite(rows, colors, outline=True):
    by = {}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                by.setdefault(c, []).append((x, y))
    solid = {p for ps in by.values() for p in ps}
    edge = {(x + dx, y + dy) for x, y in solid for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - solid
    return ((f'<path fill="{INK}" d="{rects(edge)}"/>' if outline else "")
            + "".join(f'<path fill="{colors[c]}" d="{rects(ps)}"/>' for c, ps in by.items()))


def text_cells(s, font=GLYPHS):
    cells, x = [], 0
    for ch in s.upper():
        g = font[ch]
        cells += [(x + i, y) for y, row in enumerate(g) for i, c in enumerate(row) if c == "#"]
        x += len(g[0]) + 1
    return cells, x - 1


def text(s, x, y, color=WHITE, scale=1, anchor="start", shadow=INK):
    cells, w = text_cells(s)
    x -= {"start": 0, "middle": w * scale / 2, "end": w * scale}[anchor]
    d = rects(cells)
    under = f'<path fill="{shadow}" d="{d}" transform="translate(1 1)"/>' if shadow else ""
    return f'<g transform="translate({round(x)} {y}) scale({scale})">{under}<path fill="{color}" d="{d}"/></g>'


def fine(s, x, y, color=WHITE, scale=1, anchor="start"):
    """Slender text without a shadow, for the 480-wide images."""
    cells, w = text_cells(s, FINE)
    x -= {"start": 0, "middle": w * scale / 2, "end": w * scale}[anchor]
    return f'<path fill="{color}" d="{rects(cells)}" transform="translate({round(x)} {y}) scale({scale})"/>'


def fine_width(s):
    return text_cells(s, FINE)[1]


def tag(s, color, ink=INK):
    """A small outlined label, centred on x = 0."""
    w = text_cells(s)[1]
    x = round(-w / 2)
    return (f'<rect x="{x - 4}" y="-1" width="{w + 8}" height="11" fill="{INK}"/>'
            f'<rect x="{x - 3}" y="0" width="{w + 6}" height="9" fill="{color}"/>' + text(s, x, 2, ink, 1, "start", None))


def at(x, y, body):
    return f'<g transform="translate({x:g} {y:g})">{body}</g>'


# ─────────────────────────────── animation ────────────────────────────
class Timeline:
    """Collects @keyframes that all run for the whole loop."""

    def __init__(self):
        self.css, self.total, self.n = [], 0, 0

    def add(self, frames, body, extra=""):
        """frames: [(seconds, css, easing to the next frame)]"""
        self.n += 1
        name = f"k{self.n}"
        if frames[-1][0] < self.total:
            frames = frames + [(self.total, frames[-1][1], "linear")]
        steps = "".join(f"{t / self.total * 100:.3f}%{{{css}"
                        + (f";animation-timing-function:{ease}" if ease != "linear" else "") + "}"
                        for t, css, ease in frames)
        self.css.append(f"@keyframes {name}{{{steps}}}.{name}{{animation-name:{name}}}")
        return f'<g class="t {name}"{extra}>{body}</g>'

    def show(self, spans, body, base=0):
        """Visible only during the given (from, to) spans."""
        frames = [(0, "opacity:0", "step-end")]
        for a, b in spans:
            if frames[-1][0] == a:
                frames.pop()
            frames += [(a, "opacity:1", "step-end"), (b, "opacity:0", "step-end")]
        frames = [f for f in frames if f[0] < self.total] + [(self.total, "opacity:0", "linear")]
        return self.add(frames, body, f' opacity="{base}"')

    def pop(self, t, body, rise=14, hold=1.1):
        """Springs up at time t, lingers, then vanishes."""
        return self.add([(0, "opacity:0;transform:translateY(0)", "step-end"),
                         (t, "opacity:1;transform:translateY(0)", "cubic-bezier(.2,.9,.3,1.3)"),
                         (t + .3, f"opacity:1;transform:translateY(-{rise}px)", "linear"),
                         (t + hold, f"opacity:1;transform:translateY(-{rise + 2}px)", "step-end"),
                         (t + hold + .01, "opacity:0;transform:translateY(0)", "linear")], body, ' opacity="0"')


UP, DOWN = "cubic-bezier(.333,.667,.667,1)", "cubic-bezier(.333,0,.667,.333)"     # exact parabola halves


def move(x, y):
    return f"transform:translate({x:.2f}px,{y:.2f}px)"


def glyph(rows, color):
    return f'<path fill="{color}" d="{rects((x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#")}"/>'


def key(size, color, body, depth=3):
    """A chunky keycap: outline, face, highlight and a darker lip."""
    n = size
    return (f'<path fill="{INK}" d="M1 -1h{n - 2}v1h1v1h1v{n + depth - 2}h-1v1h-1v1h-{n - 2}v-1h-1v-1h-1v-{n + depth - 2}h1v-1h1z"/>'
            f'<path fill="{mix(color, INK, .45)}" d="M0 {n - 3}h{n}v{depth + 2}h-1v1h-{n - 2}v-1h-1z"/>'
            f'<path fill="{color}" d="M1 0h{n - 2}v1h1v{n - 2}h-1v1h-{n - 2}v-1h-1v-{n - 2}h1z"/>'
            f'<path fill="{mix(color, "#ffffff", .4)}" d="M1 0h{n - 2}v1h-{n - 2}z"/>' + body)


def night(w, h, seed):
    rnd = _rng(seed)
    bands = 8
    s = "".join(f'<rect width="{w}" y="{i * h / bands:g}" height="{h / bands + 1:g}" fill="{mix("#0f1126", "#322f68", i / (bands - 1))}"/>'
                for i in range(bands))
    pts = sorted({(int(next(rnd) * w), int(next(rnd) * h * .8)) for _ in range(46)})
    return (s + f'<path class="tw" fill="#fff" d="{rects(pts[::2])}"/>'
              + f'<path class="tw" style="animation-delay:-.9s" fill="#a9c1ff" d="{rects(pts[1::2])}"/>')


def svg(w, h, title, css, body, seconds=0, rx=3):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 3}" height="{h * 3}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges" role="img" aria-labelledby="t">
<title id="t">{html.escape(title)}</title>
<style>
.t{{animation-duration:{seconds:.2f}s;animation-iteration-count:infinite;animation-timing-function:linear}}
@keyframes tw{{50%{{opacity:.25}}}}.tw{{animation:tw 1.8s ease-in-out infinite}}
@keyframes a{{0%{{opacity:1}}50%,100%{{opacity:0}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs><clipPath id="card"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath></defs>
<g clip-path="url(#card)">{body}</g>
</svg>
'''


def pose(name):
    return at(-6, -16, sprite(HERO[name], HERO_COLORS))


def panel(x, y, w, h, fill, edge="#bb9af7", title="", left=None):
    """A window with a hairline border; the title sits in a gap in the top edge."""
    body = (f'<path fill="{edge}" d="M{x + 1} {y}h{w - 2}v1h1v{h - 2}h-1v1h-{w - 2}v-1h-1v-{h - 2}h1z"/>'
            f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" fill="{fill}"/>')
    if title:
        tw = fine_width(title)
        tx = x + left if left is not None else x + round((w - tw) / 2)
        body += f'<rect x="{tx - 4}" y="{y}" width="{tw + 8}" height="1" fill="{fill}"/>' + fine(title, tx, y - 3, edge)
    return body
