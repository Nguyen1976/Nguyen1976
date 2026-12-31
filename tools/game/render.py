"""Renders svg/commit-run.svg: a pixel platformer level built from recent contributions.

Every column is one day (busier = taller), days off are gaps over water, and the flag at the
end carries the current streak. Reads the data the city and stats scripts already fetched.

All synchronised animations share one duration (the loop), so everything stays in step.
Coordinates are "pixels" of the 320x120 pixel-art canvas, drawn at 3x.
"""
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from city.render import ROOT, _rng, mix  # noqa: E402

OUT = ROOT / "svg" / "commit-run.svg"
W, H = 320, 120
DAYS = 35                                  # length of the level
COL = 20                                   # width of one day
STEP = .42                                 # seconds to cross one column
INTRO = 1.8                                # pause on the title before running
START, END = 5, 11                         # flat columns before and after the level
LEVELS = ["#4a6fd1", "#5f8df0", "#7dcfff", "#9ece6a", "#e0af68", "#ff7eb6"]
INK, WHITE = "#16161e", "#f4f5ff"
TECH = [("REACT", "#61dafb"), ("NESTJS", "#ff4d6d"), ("NODE", "#8cc84b"),
        ("TYPESCRIPT", "#5aa2f0"), ("NEXTJS", "#ffffff"), ("REDUX", "#b48cf2")]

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
    "!": "#/#/#/./#", "?": "##./..#/.#./.../.#.", "+": ".../.#./###/.#./...", " ": "../../../../..",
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


def text_cells(s):
    cells, x = [], 0
    for ch in s.upper():
        g = GLYPHS[ch]
        cells += [(x + i, y) for y, row in enumerate(g) for i, c in enumerate(row) if c == "#"]
        x += len(g[0]) + 1
    return cells, x - 1


def text(s, x, y, color=WHITE, scale=1, anchor="start", shadow=INK):
    cells, w = text_cells(s)
    x -= {"start": 0, "middle": w * scale / 2, "end": w * scale}[anchor]
    d = rects(cells)
    under = f'<path fill="{shadow}" d="{d}" transform="translate(1 1)"/>' if shadow else ""
    return f'<g transform="translate({round(x)} {y}) scale({scale})">{under}<path fill="{color}" d="{d}"/></g>'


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


# ───────────────────────────────── level ──────────────────────────────
def levels(counts):
    """Column height 1–6 per day, 0 for a day off. Capped so one huge day doesn't flatten the rest."""
    nz = sorted(c for c in counts if c)
    if not nz:
        return [0] * len(counts)
    cap = nz[int((len(nz) - 1) * .9)]
    return [0 if not c else 1 + round(5 * (min(c, cap) / cap) ** .6) for c in counts]


def top_of(level):
    return H - 8 - 8 * level


def build(calendar, streak):
    tl = Timeline()
    days = [(datetime.date.fromisoformat(d), n) for d, n in calendar][-DAYS:]
    n_days = len(days)
    lv = levels([n for _, n in days])
    rnd = _rng(f"{days[-1][0]}")
    world = (START + n_days + END) * COL
    cx = lambda i: i * COL + COL / 2                                   # centre of column i

    # platforms: (column, top, day index or None, is cloud). Long breaks get clouds to hop across.
    plats = [(i, top_of(1), None, False) for i in range(1, START)]
    off = 0
    for k, level in enumerate(lv):
        off = 0 if level else off + 1
        if level:
            plats.append((START + k, top_of(level), k, False))
        elif off % 3 == 0:
            plats.append((START + k, top_of(2), k, True))
    goal = START + n_days
    plats += [(goal + i, top_of(1), None, False) for i in range(2)]

    # tech blocks: spread along the level, over the lowest single-column hops
    hops = [i for i in range(START - 1, len(plats) - 2)
            if plats[i + 1][0] - plats[i][0] == 1 and plats[i + 1][2] is not None]
    blocks = {}
    for b, tech in enumerate(TECH):
        part = [i for i in hops[b * len(hops) // len(TECH):(b + 1) * len(hops) // len(TECH)]
                if not any(abs(i - j) < 3 for j in blocks)]
        if part:
            blocks[max(part, key=lambda i: min(plats[i][1], plats[i + 1][1]))] = tech

    # the run: follow the platforms, hopping whenever the ground changes
    t, path, jumps, coins, landings = INTRO, [], [], [], {}
    path = [(0, cx(1), plats[0][1], "linear")]
    for i, (a, b) in enumerate(zip(plats, plats[1:])):
        xa, xb, gap = cx(a[0]), cx(b[0]), b[0] - a[0]
        dur = STEP * gap
        if a[1] == b[1] and gap == 1 and i not in blocks:
            path.append((t, xa, a[1], "linear"))
        else:
            peak = min(a[1], b[1]) - max(10 + 5 * (gap - 1), abs(a[1] - b[1]) / 3 + 3)
            path += [(t, xa, a[1], UP), (t + dur / 2, (xa + xb) / 2, peak, DOWN)]
            jumps.append((t, t + dur))
            if i in blocks:
                blocks[i] = (*blocks[i], (xa + xb) / 2, peak, t + dur / 2)
            else:
                coins.append(((xa + xb) / 2, peak - 8, t + dur / 2))
        t += dur
        landings[i + 1] = t

    # the flag: leap onto the pole, slide down, step off and celebrate
    pole, base = cx(goal + 3), top_of(1)
    x0 = cx(plats[-1][0])
    grab, slid, off_t = t + .5, t + 1.3, t + 2.0
    stand = pole + 38
    path += [(t, x0, base, UP), (grab, pole - 5, base - 40, "linear"), (slid, pole - 5, base, "linear"),
             (off_t, stand, base, "linear")]
    jumps.append((t, slid))
    for j in range(4):
        a = off_t + .3 + j * .6
        path += [(a, stand, base, UP), (a + .25, stand, base - 9, DOWN), (a + .5, stand, base, "linear")]
        jumps.append((a, a + .5))
    close = off_t + 3.4
    tl.total = close + 1.1

    # camera follows the hero, clamped to the level
    follow, cam_max = 112, world - W
    def when(x):
        for (ta, xa, *_), (tb, xb, *_) in zip(path, path[1:]):
            if xa <= x <= xb and xb > xa:
                return ta + (tb - ta) * (x - xa) / (xb - xa)
    cam = [(0, 0), (when(follow), 0), (when(cam_max + follow), cam_max)]
    pan = lambda f, body: tl.add([(s, f"transform:translateX({-c * f:.2f}px)", "linear") for s, c in cam], body)

    # ── backdrop ──
    run_end = t
    def sky(colors):
        bh = H / len(colors)
        return "".join(f'<rect width="{W}" y="{i * bh:g}" height="{bh + 1:g}" fill="{c}"/>' for i, c in enumerate(colors))
    ramp = lambda a, b, n=10: [mix(a, b, i / (n - 1)) for i in range(n)]
    day_t, dusk_t, night_t = run_end * .3, run_end * .58, run_end * .82
    fade_in = lambda s, d, body: tl.add([(0, "opacity:0", "linear"), (s, "opacity:0", "linear"),
                                         (s + d, "opacity:1", "linear")], body, ' opacity="0"')
    stars = {(int(next(rnd) * W), int(next(rnd) * 70)) for _ in range(70)}
    half = sorted(stars)
    disc = lambda r: [(x, y) for x in range(-r, r + 1) for y in range(-r, r + 1) if x * x + y * y <= r * r + r * .6]
    moon = [(x, y) for x, y in disc(9) if (x - 5) ** 2 + (y + 3) ** 2 > 62]
    sun = tl.add([(0, "transform:translateY(46px)", "ease-out"), (day_t, "transform:translateY(0px)", "ease-in"),
                  (night_t, "transform:translateY(80px)", "linear")],
                 at(236, 36, f'<path fill="#ffe7a8" opacity=".35" d="{rects(disc(14))}"/><path fill="#ffe08a" d="{rects(disc(10))}"/>'))
    backdrop = (sky(ramp("#4b3f8f", "#ff9eb5"))
                + fade_in(day_t - 3, 3, sky(ramp("#4f86e8", "#bfe3ff")))
                + fade_in(dusk_t - 2, 3, sky(ramp("#3b2f7a", "#ff8f6b")))
                + sun
                + fade_in(night_t - 2, 3, sky(ramp("#0b0d1f", "#33306b"))
                          + f'<path class="tw" fill="#fff" d="{rects(half[::2])}"/>'
                          + f'<path class="tw" style="animation-delay:-.9s" fill="#a9c1ff" d="{rects(half[1::2])}"/>'
                          + at(262, 34, f'<path fill="#fff3c4" d="{rects(moon)}"/>')))

    def skyline(width, lo, hi, color, op, lit):
        x, body, wins = 0, [], []
        while x < width:
            w, h = 10 + int(next(rnd) * 14), lo + int(next(rnd) * (hi - lo))
            body.append(f"M{x} {H}v-{h}h{w}v{h}z")
            wins += [(wx, wy) for wx in range(x + 2, x + w - 2, 3) for wy in range(H - h + 3, H - 10, 4) if next(rnd) < .4]
            x += w
        return (f'<path fill="{color}" opacity="{op}" d="{"".join(body)}"/>'
                + fade_in(dusk_t, 3, f'<path fill="{lit}" opacity=".75" d="{rects(wins)}"/>'))
    clouds = "".join(at(int(20 + i * 74 + next(rnd) * 30), int(20 + next(rnd) * 26), sprite(CLOUD, CLOUD_COLORS, False)) for i in range(9))
    backdrop += (pan(.12, f'<g opacity=".7">{clouds}</g>')
                 + pan(.2, skyline(W + int(cam_max * .2) + 20, 34, 72, "#3a4788", ".55", "#ffd98a"))
                 + pan(.42, skyline(W + int(cam_max * .42) + 20, 18, 44, "#232b5c", ".8", "#ffb86b")))

    # ── ground ──
    def column(i, level, label=None):
        x, y, c = i * COL, top_of(level), LEVELS[level - 1]
        h = H - y
        body, speck = mix(c, INK, .68), mix(c, INK, .55)
        s = (f'<rect x="{x}" y="{y}" width="{COL}" height="{h}" fill="{body}"/>'
             f'<rect x="{x + COL - 1}" y="{y}" width="1" height="{h}" fill="{INK}" opacity=".5"/>')
        dots = [(x + 1 + int(next(rnd) * 16), y + 13 + int(next(rnd) * max(1, h - 13))) for _ in range(h // 5)]
        s += f'<path fill="{speck}" d="{"".join(f"M{a} {b}h2v1h-2z" for a, b in dots)}"/>'
        drip = "".join(f"M{x + a} {y + 3}h2v{1 + int(next(rnd) * 3)}h-2z" for a in range(1, COL - 2, 5))
        s += (f'<path fill="{c}" d="M{x} {y}h{COL}v3h-{COL}z{drip}"/>'
              f'<rect x="{x}" y="{y}" width="{COL}" height="1" fill="{mix(c, "#ffffff", .5)}"/>')
        return s + (text(label, x + COL / 2, y + 8, mix(c, "#ffffff", .55), 1, "middle", None) if label else "")

    wave = "".join(f"M{x} 111h4v-1h4v1h4v9h-12z" for x in range(-12, world + 12, 12))
    ground = f'<g class="wave"><path fill="#4fa3e0" opacity=".85" d="{wave}"/><path fill="#2b5f9e" d="M-12 114h{world + 24}v6h-{world + 24}z"/></g>'
    ground += "".join(column(i, 1) for i in [*range(START), *range(goal, goal + END)])
    ground += "".join(column(START + k, level, str(days[k][1])) for k, level in enumerate(lv) if level)
    ground += "".join(at(p[0] * COL, p[1], sprite(CLOUD[2:], CLOUD_COLORS)) for p in plats if p[3])

    # ── things to hit ──
    items = ""
    for x, y, s in coins:
        burst = [(-5, 0), (5, 0), (0, -5), (0, 5), (-3, -3), (3, -3), (-3, 3), (3, 3)]
        items += tl.show([(0, s)], at(x - 2, y - 2, f'<g class="bob">{sprite(COIN, COIN_COLORS)}</g>'), 1)
        items += tl.show([(s, s + .18)], at(x, y, f'<path fill="#fff3c4" d="{rects(burst)}"/>'))
    for name, color, x, peak, s in (b for b in blocks.values() if len(b) == 5):
        by = peak - 16 - len(BLOCK)
        items += tl.pop(s, at(x, by - 1, tag(name, color)), 12, 1.7)
        items += tl.add([(0, "transform:translateY(0)", "linear"), (s, "transform:translateY(0)", "ease-out"),
                         (s + .08, "transform:translateY(-4px)", "ease-in"), (s + .2, "transform:translateY(0)", "linear")],
                        at(x - 6, by, sprite(BLOCK, USED_COLORS) + tl.show([(0, s)], sprite(BLOCK, BLOCK_COLORS), 1)))

    # bugs wait where the hero comes down from a hop
    spots = [i for i in range(START + 1, len(plats) - 2)
             if plats[i][2] is not None and not plats[i][3] and i not in blocks and i - 1 not in blocks
             and any(abs(j[1] - landings[i]) < .001 for j in jumps)]
    for q in range(4):
        part = spots[q * len(spots) // 4:(q + 1) * len(spots) // 4]
        if not part:
            continue
        i = part[len(part) // 2]
        x, y, s = cx(plats[i][0]), plats[i][1], landings[i] - .05
        items += tl.show([(0, s)], at(x - 4, y - 6, f'<g class="wig">{sprite(BUG, BUG_COLORS)}</g>'), 1)
        items += tl.show([(s, s + .5)], at(x - 4, y - 2, sprite(BUG_FLAT, BUG_COLORS)))
        items += tl.pop(s, at(x - 16, y - 16, tag("BUG FIXED!", "#f7768e")), 8, 1.2)

    # ── flag ──
    label = str(streak)
    fw = max(24, text_cells(label)[1] + 18)
    flame = ["..R...", ".RR.R.", ".RRRR.", "RRYYRR", "RYYYYR", ".RYYR."]
    flag = (f'<path fill="{INK}" d="M-1 -1h{fw + 2}v13h-{fw + 2}z"/><path fill="#bb9af7" d="M0 0h{fw}v11h-{fw}z"/>'
            + at(4, 2, sprite(flame, {"R": "#ff6b4a", "Y": "#ffe08a"}, False)) + text(label, 14, 3))
    items += (f'<rect x="{pole - 1}" y="{base - 58}" width="3" height="58" fill="{INK}"/>'
              f'<rect x="{pole}" y="{base - 58}" width="1" height="58" fill="#dfe5ff"/>'
              + at(pole, base - 60, f'<path fill="#ffc857" d="{rects(disc(2))}"/>')
              + tl.add([(0, "transform:translateY(0)", "linear"), (grab, "transform:translateY(0)", "linear"),
                        (slid, "transform:translateY(-41px)", "linear")], at(pole + 2, base - 14, flag)))

    # ── hero ──
    air = sorted(jumps)
    ground_spans, last = [], INTRO
    for a, b in air:
        if a > last + .001:
            ground_spans.append((last, a))
        last = b
    pose = lambda name: at(-6, -16, sprite(HERO[name], HERO_COLORS))
    legs = f'<g class="f1">{pose("run1")}</g><g class="f2">{pose("run2")}</g>'
    # merge touching jumps so the pose doesn't flicker on landing
    merged = []
    for a, b in air:
        if merged and a - merged[-1][1] < .001:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    idle = [(0, INTRO), *((b, b + .1) for a, b in air if a > off_t), (off_t, off_t + .3), (air[-1][1], tl.total)]
    running = [(a, b) for a, b in ground_spans if a < off_t - .01]
    hero = (tl.show(sorted(idle), pose("run2"), 1) + tl.show(running, legs) + tl.show(merged, pose("jump")))
    frames = []
    for s, x, y, ease in path:
        if frames and abs(frames[-1][0] - s) < 1e-6:
            frames.pop()
        frames.append((s, move(x, y), ease))
    # x must stay linear while y follows a parabola, so they live on two nested groups
    fx = [(f[0], f"transform:translateX({p:.2f}px)", "linear") for f, p in
          zip(frames, [float(f[1].split("(")[1].split("px")[0]) for f in frames])]
    fx.insert(1, (INTRO, fx[0][1], "linear")) if fx[1][0] > INTRO else None
    fy = [(f[0], "transform:translateY(" + f[1].split(",")[1], f[2]) for f in frames]
    hero = tl.add(fx, tl.add(fy, hero, f' transform="translate(0 {base})"'), f' transform="translate({cx(1):g} 0)"')

    # ── title and finale, painted into the world ──
    title = (text("NGUYEN1976", 160, 30, WHITE, 4, "middle", "#3a2f7a")
             + f'<g class="blink">{text(f"MY LAST {n_days} DAYS AS A LEVEL", 160, 58, "#ffe08a", 1, "middle")}</g>')
    title = tl.add([(0, "transform:translateY(0)", "linear"), (INTRO, "transform:translateY(0)", "ease-in"),
                    (INTRO + .9, "transform:translateY(-80px)", "linear")], title)
    fin = text(f"{streak} DAY STREAK!" if streak else "LEVEL CLEAR!", 160, 22, "#ffe08a", 3, "middle", "#7a3b1f")
    finale = tl.add([(0, "opacity:0;transform:translateY(-50px)", "step-end"),
                     (slid, "opacity:1;transform:translateY(-50px)", "cubic-bezier(.2,.9,.3,1.25)"),
                     (slid + .6, "opacity:1;transform:translateY(0)", "linear")], fin, ' opacity="0"')
    sparks = ""
    for j, (x, y, c) in enumerate([(52, 48, "#ff7eb6"), (268, 58, "#7dcfff"), (110, 60, "#9ece6a"), (226, 46, "#ffc857"), (30, 66, "#bb9af7")]):
        s = off_t + .2 + j * .5
        ring = [(round(r * dx), round(r * dy)) for r in (5, 10, 15) for dx, dy in
                ((1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7))]
        sparks += at(x, y, tl.add([(0, "opacity:0;transform:scale(.1)", "step-end"), (s, "opacity:1;transform:scale(.1)", "ease-out"),
                                   (s + .5, "opacity:1;transform:scale(1)", "linear"), (s + .9, "opacity:0;transform:scale(1.15)", "linear")],
                                  f'<path fill="{c}" d="{"".join(f"M{a - 1} {b - 1}h2v2h-2z" for a, b in ring)}"/>', ' opacity="0"'))

    # ── HUD: running total and today's date, as strips that step one row per day ──
    totals, dates, hits, acc = ["0"], [f"{days[0][0]:%b} {days[0][0].day}"], [], 0
    seen = 0
    for i, p in enumerate(plats):
        if p[2] is None:
            continue
        acc += sum(n for _, n in days[seen:p[2] + 1])
        seen = p[2] + 1
        totals.append(str(acc))
        dates.append(f"{days[p[2]][0]:%b} {days[p[2]][0].day}")
        hits.append(landings[i])
    if seen < n_days:                      # the level ended on days off: catch up at the finish
        totals.append(str(acc))
        dates.append(f"{days[-1][0]:%b} {days[-1][0].day}")
        hits.append(run_end)
    def strip(rows, x, anchor):
        body = "".join(text(r, x, 4 + 10 * j, WHITE, 1, anchor) for j, r in enumerate(rows))
        return tl.add([(0, "transform:translateY(0)", "step-end")]
                      + [(s, f"transform:translateY(-{10 * (j + 1)}px)", "step-end") for j, s in enumerate(hits)], body)
    hud = (f'<g clip-path="url(#row)">{at(6, 4, sprite(COIN, COIN_COLORS))}{strip(totals, 15, "start")}'
           f'{strip(dates, W - 6, "end")}</g>')

    # ── iris wipe between loops ──
    ring = "M-90000 -90000H90000V90000H-90000zM-400 0a400 400 0 1 0 800 0a400 400 0 1 0 -800 0z"
    ex, ey, sx, sy = stand - cam_max, base - 8, cx(1), base - 8
    iris = tl.add([(0, move(sx, sy), "step-end"), (2, move(ex, ey), "step-end")],
                  tl.add([(0, "transform:scale(.004)", "ease-in"), (.8, "transform:scale(1)", "linear"),
                          (close, "transform:scale(1)", "cubic-bezier(.1,.8,.4,1)"), (close + .7, "transform:scale(.04)", "step-end"),
                          (close + .95, "transform:scale(.0035)", "step-end")],
                         f'<path fill="{INK}" fill-rule="evenodd" d="{ring}"/>'))

    scene = backdrop + pan(1, ground + items + hero) + title + sparks + finale + hud + iris
    total = sum(n for _, n in days)
    desc = (f"Pixel platformer: a coder runs across the last {n_days} days of contributions, one column per day, "
            f"collecting {total:,} contributions and reaching a flag showing the current streak: {streak}.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W * 3}" height="{H * 3}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges" role="img" aria-labelledby="t d">
<title id="t">Commit Run</title>
<desc id="d">{desc}</desc>
<style>
.t{{animation-duration:{tl.total:.2f}s;animation-iteration-count:infinite;animation-timing-function:linear}}
@keyframes a{{0%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes bob{{50%{{transform:translateY(-1px)}}}}
@keyframes wig{{50%{{transform:translateX(2px)}}}}
@keyframes wave{{to{{transform:translateX(12px)}}}}
@keyframes tw{{50%{{opacity:.25}}}}
.f1,.f2{{animation:a .28s step-end infinite}}.f2{{animation-delay:-.14s}}
.bob{{animation:bob .6s step-end infinite}}.wig{{animation:wig .5s step-end infinite}}
.wave{{animation:wave 1.6s linear infinite}}.tw{{animation:tw 1.8s ease-in-out infinite}}
@keyframes blink{{75%,100%{{opacity:0}}}}.blink{{animation:blink 1.2s step-end infinite}}
{"".join(tl.css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs><clipPath id="card"><rect width="{W}" height="{H}" rx="3"/></clipPath><clipPath id="row"><rect width="{W}" height="10" y="2"/></clipPath></defs>
<g clip-path="url(#card)">{scene}</g>
</svg>
''', tl.total


def main():
    cal = json.loads((ROOT / "tools/city/data/calendar.json").read_text())
    stats = json.loads((ROOT / "tools/stats/data/stats.json").read_text())
    svg, seconds = build(cal["days"], stats["current_streak"][0])
    OUT.write_text(svg)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(svg) / 1024:.0f} KB, {seconds:.1f}s loop")


if __name__ == "__main__":
    main()
