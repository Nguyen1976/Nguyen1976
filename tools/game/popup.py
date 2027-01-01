"""Renders the profile as a pop-up book: svg/popup.svg, plus svg/ribbon-*.svg, and refreshes its README alt text.

The cover opens by itself and the commit city folds up out of the page, one sheet of paper per weekday.
Then the page turns to the same city by night, which the thirteen tabs on the book's sides light four weeks at a time.
Run city/fetch.py and stats/fetch.py first. On some days of the year the book looks different: see seasons.py.
"""
import datetime
import html
import json
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from city.render import UFO, UFO_COLORS, _levels, summary  # noqa: E402
from game import seasons  # noqa: E402
from game.canvas import *  # noqa: E402,F403
from game.sections import CONTACTS, MONO, QUOTES, SVG, TECH  # noqa: E402
from stats.render import alt_text as totals, day  # noqa: E402

W, H, CX = 480, 398, 240
L, R, TOP = 68, 412, 56                    # the page that stands up
HINGE, EDGE, OUT = 234, 368, 34            # the fold, the front edge of the flat page, and how much wider it is there
ROW0, ROWS = 242, 10                       # the back row, and one weekday toward the viewer
TALLEST = 84
TABW, TABH = 57, 23
PAPER, SHADE, RED, GILT = "#f8ecd2", "#dcc9a3", "#a5443b", "#efc677"

# seconds: the cover opens, then a loop of a day and a night, each ending with a turn of the page
LEAD, HOPS, HOP = 1.7, 2.6, .75
DUSK = 13.2
NIGHTFALL, LIGHTS, LIT = DUSK + 2, DUSK + 4.4, 1.05
DAWN = 35.4
LOOP = DAWN + 2.2

# the sheets run from the far row to the near one, each in its own colour
DAY = {"sky": ("#7fc1cb", "#cbe5d8", "#fdebc8"), "hills": ("#b7dad0", "#a3cdc6"), "lawn": "#f3dfb4", "page": "#faf0d9", "ink": "#453a5e", "soft": "#93816f", "hot": "#cc523d",
       "rows": ("#f7d9b6", "#f3c8a1", "#edb48e", "#e49f80", "#d88977", "#c67372", "#b0606e"), "trees": ("#c6d8b4", "#b2cca8", "#9cc09c", "#86b291", "#70a387", "#5b9480", "#478676"),
       "best": "#f6b02e", "rim": ("#fffaf0", .9), "pane": ("#5f2f48", .2), "cast": ("#5b2f45", .18), "mist": ("#fff6e2", .5)}
DARK = {"sky": ("#111739", "#302c69", "#7a5596"), "hills": ("#4a3f83", "#40397a"), "lawn": "#2b2a5f", "page": "#21244f", "ink": "#fff0cf", "soft": "#a7abdd", "hot": "#ffcf6b",
        "rows": ("#7862ab", "#6858a2", "#584e98", "#49458c", "#3c3c7e", "#30326e", "#25295d"), "trees": ("#5c6aa0", "#4e5f97", "#41548b", "#35497d", "#2b3f6f", "#223560", "#1b2b50"),
        "best": "#e0a445", "rim": ("#cfc6ff", .5), "pane": ("#0a0d2c", .34), "cast": ("#05081f", .4), "mist": ("#ffa08a", .55)}


def base(row):
    return ROW0 + row * ROWS


def spot(week, row, weeks):
    """Left edge of a house; the rows spread out toward the viewer like the page they stand on."""
    return round(CX + (week - weeks / 2) * (6 + row / 6))


# ─────────────────────────────── the city ─────────────────────────────
def houses(days, blossom=False):
    """The year in paper: {(weekday, part): {pixel: kind}}, where a part is four weeks, one thirteenth of the year."""
    start, counts = days[0][0], [n for _, n in days]
    weeks = (days[-1][0] - start).days // 7 + 1
    lv, top, best = _levels(counts), max(counts) or 1, counts.index(max(counts))
    rnd, blocks, peak = _rng("paper"), {}, None
    usual = math.sqrt(sorted(n for n in counts if n)[sum(map(bool, counts)) // 2] / top) if any(counts) else 0
    bend = 1 if usual <= .25 else math.log(.25) / math.log(min(usual, .9))
    for i, (d, n) in enumerate(days):
        week, row = (d - start).days // 7, (d.weekday() + 1) % 7
        part = min(12, week * 13 // weeks)
        x, y, pix, luck = spot(week, row, weeks), base(row), blocks.setdefault((row, part), {}), next(rnd)
        wide = spot(week + 1, row, weeks) - x
        if not n:                                                      # a day off is a tree
            pix.update({(x + 3, y - 1): "k", (x + 3, y - 2): "k"})
            crown = disc(x + 3.5, y - 5, 2.6, 3) if luck < .6 or blossom else disc(x + 3.5, y - 6, 1.7, 4.2)
            pix.update({c: "h" if blossom and (c[0] * 2 + c[1] * 3 + week) % 7 == 0 else "v" for c in crown})
            continue
        h, level = 6 + round((TALLEST - 6) * (math.sqrt(n / top) ** bend if usual < 1 or i == best else .3)), 5 if i == best else 1 + sum(n > t for t in lv)
        roof, gable = y - h, level < 3 and luck < .55
        body = {(x + a, yy) for a in range(wide) for yy in range(roof + 2 * gable, y)}
        if gable:
            body |= {(x + a, roof + 1 - k) for k in range(2) for a in range(1 + k, wide - 1 - k)}
        elif level == 3 and luck < .5:
            body |= {(x + a, roof - k) for k in (1, 2) for a in range(1, wide - 1)}
        elif level == 4 and luck < .6:
            body |= {(x + a, roof - k) for k in (1, 2, 3) for a in range(2, wide - 2)} | {(x + 2, roof - k) for k in range(4, 8)}
        elif luck > .8 and level < 5:
            body |= {(x + wide - 2, roof - k) for k in (1, 2)}
        pix.update({c: "b" if level < 5 else "a" for c in body})
        pix.update({(x + a, wy + b): "w" for wy in range(roof + 3 + gable, y - 2, 4) for a in (1, wide - 3) for b in (0, 1)})
        if i == best:
            peak = (x + 2, roof, part)
    seen = {}
    for key_ in sorted(blocks):
        seen.update({c: key_ for c in blocks[key_]})
    gold = {c for pix in blocks.values() for c, kind in pix.items() if kind == "a"}
    panes = [[] for _ in range(13)]
    for key_, pix in blocks.items():
        for c in [c for c, kind in pix.items() if kind == "w"]:
            if seen[c] == key_:
                panes[key_[1]].append(c)
            else:                                                      # a window that other houses hide is never drawn
                pix[c] = "a" if (c[0] - 1, c[1]) in gold else "b"
    return blocks, panes, weeks, peak


def sheet(pix):
    """A piece of cut paper: its shadow on the sheet behind, the bright cut edge, the paper itself and its windows."""
    solid, glass = set(pix), {c for c, kind in pix.items() if kind == "w"}
    cast = {(x + a, y + 1) for x, y in solid for a in (1, 2)}
    rim = {(x, y - 1) for x, y in solid} - solid
    paper = big_first({c: "b" if kind == "w" else kind for c, kind in pix.items()})
    return (f'<path class="c" d="{area(cast)}"/><path class="e" d="{area(rim | {(x, y + 1) for x, y in rim})}"/>{draw(paper, "class")}'
            + (f'<path class="w" d="{area(glass)}"/>' if glass else ""))


def skyline(blocks, name):
    """Seven sheets from back to front with a little mist between them. The night reuses the shapes of the day."""
    out = ""
    for row in range(7):
        parts = ""
        for part in range(13):
            if (row, part) in blocks:
                body = f'<g id="h{row}-{part}">{sheet(blocks[row, part])}</g>' if name == "d" else f'<use href="#h{row}-{part}"/>'
                anim = f"{name}{part if name == 'd' else ''}"
                parts += f'<g class="pop" style="transform-origin:0 {base(row)}px;animation-name:{anim};animation-delay:{LEAD + part * .07 + row * .045:.3f}s">{body}</g>'
        out += (f'<ellipse class="t {name}m" cx="{CX}" cy="{base(row) - 8 if name == "d" else base(row) - 2}" rx="{176 + row * 4}" ry="{15 if name == "d" else 22}" fill="url(#{name}mist)"/>' if row else "") + f'<g class="{name}{row}">{parts}</g>'
    return f'<g class="{"day" if name == "d" else "night"}">{out}</g>'


def inks(day_, dark):
    """The colours of both spreads as custom properties, so that one set of shapes can wear either."""
    out = "".join(f".{k}{{fill:var(--{k})}}" for k in "bvka") + "".join(f".{k}{{fill:var(--{k});opacity:var(--{k}o)}}" for k in "cew")
    for name, group, pal in (("d", "day", day_), ("n", "night", dark)):
        out += f".{group}{{--a:{pal['best']};" + ";".join(f"--{k}:{pal[v][0]};--{k}o:{pal[v][1]}" for k, v in (("c", "cast"), ("e", "rim"), ("w", "pane"))) + "}"
        if "bloom" in pal:
            out += f".{group}{{--h:{pal['bloom']}}}" + ".h{fill:var(--h)}" * (name == "d")
        out += "".join(f".{name}{row}{{--b:{pal['rows'][row]};--v:{pal['trees'][row]};--k:{mix(pal['trees'][row], '#4a2d3a', .4)}}}" for row in range(7))
    return out


def springs(dawn, loop):
    """Keyframes of the folding: up with a bounce, a small hop when the tab is pulled, and flat again when the page turns."""
    def frames(name, up, hop, flat_):
        steps = [(0, 0, "linear")] * (up > 0) + [(up, 0, "cubic-bezier(.2,.8,.35,1)"), (up + .5, 1.1, "ease-in-out"), (up + .74, .96, "ease-in-out"), (up + .95, 1, "linear")]
        if hop:
            steps += [(hop, 1, "ease-out"), (hop + .2, 1.1, "ease-in-out"), (hop + .55, 1, "linear")]
        steps += [(flat_, 1, "ease-in"), (flat_ + .35, 0, "linear"), (loop, 0, "linear")]
        return f"@keyframes {name}{{" + "".join(f"{t / loop * 100:.2f}%{{transform:scaleY({v}){'' if e == 'linear' else ';animation-timing-function:' + e}}}" for t, v, e in steps) + "}"
    return "".join(frames(f"d{k}", 0, HOPS + k * HOP - k * .07, DUSK) for k in range(13)) + frames("n", NIGHTFALL, None, dawn)


# ─────────────────────────────── the pages ────────────────────────────
def half(y):
    """How much wider the flat page is at this height than at the fold."""
    return OUT * (y - HINGE) / (EDGE - HINGE)


def quad(y1, y2, color, more=0):
    """A strip across the flat page, `more` pixels wider than the paper."""
    a, b = half(y1) + more, half(y2) + more
    return f'<path fill="{color}" d="M{L - a:.1f} {y1}H{R + a:.1f}L{R + b:.1f} {y2}H{L - b:.1f}z"/>'


def months(days, weeks, color):
    out, seen = "", set()
    for d, _ in days:
        week = (d - days[0][0]).days // 7
        if d.day <= 7 and (d.year, d.month) not in seen and week < weeks - 1:
            seen.add((d.year, d.month))
            x = spot(week, 6, weeks) + 1
            out += fine(f"{d:%b}", x, 304, color) if x + 15 < R + half(304) else ""
    return out


def numbers(s, year, active, pal):
    """Every number, printed in two rows on the margin in front of the city."""
    this = datetime.date.fromisoformat(s["updated"]).year
    (now, since, _), (most, a, b) = s["current_streak"], s["longest_streak"]
    month = lambda iso: f"{datetime.date.fromisoformat(iso):%b %Y}"
    idle = "LIGHT IT TODAY"
    began = idle if not now else f"SINCE {month(since)}" if now > 364 else f"SINCE {day(since, int(since[:4]))}"
    for record in ((day(a, this) if most == 1 else f"{day(a, this)} - {day(b, this)}", f"{month(a)} - {month(b)}") if most else (idle,)):
        heads = [(now, "DAY STREAK", began, pal["hot"]), (most, "DAY RECORD", record, pal["ink"]), (year, "PAST YEAR", f"{active} ACTIVE DAYS", pal["ink"]),
                 (s["contributions"], "ALL TIME", f"SINCE {day(s['first_day'], None)}" if s["first_day"] else "CONTRIBUTIONS", pal["ink"])]
        wide = [max(fine_width(f"{n:,}") * 2 + 4 + fine_width(t), fine_width(note)) for n, t, note, _ in heads]
        if sum(wide) <= 340:
            break
    gap, x, out = (372 - sum(wide)) / 3, 54, ""
    for (n, label, note, color), w in zip(heads, wide):
        out += fine(f"{n:,}", x, 318, color, 2) + fine(label, x + fine_width(f"{n:,}") * 2 + 4, 325, pal["soft"]) + fine(note, x, 335, pal["soft"])
        x += w + gap
    rest = [(s["contributed_to"], "REPOS PAST YEAR"), (s["issues"], "ISSUES"), (s["stars"], "STARS"), (s["prs"], "PULL REQUESTS"), (s["commits"], "COMMITS")]
    wide = [fine_width(f"{n:,}") + 3 + fine_width(t) for n, t in rest]
    gap, x = (384 - sum(wide)) / 4, 48
    for (n, label), w in zip(rest, wide):
        out += fine(f"{n:,}", x, 353, pal["ink"]) + fine(label, x + fine_width(f"{n:,}") + 3, 353, pal["soft"])
        x += w + gap
    return out


def flat(pal, days, weeks, s, year, active):
    """The page that lies down: the ground under the city, and a margin with the numbers."""
    return quad(HINGE, EDGE, pal["page"]) + quad(HINGE, 302, pal["lawn"]) + f'<path fill="url(#fold)" d="M{L} {HINGE}H{R}l2 8H{L - 2}z"/>' + months(days, weeks, pal["soft"]) + numbers(s, year, active, pal)


def sun():
    rays = set()
    for k in range(8):
        c, n = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
        rays |= poly(*((c * r - n * q, n * r + c * q) for r, q in ((11, -4), (18.5, 0), (11, 4))))
    return draw(paint(paint({c: "#ef8455" for c in rays}, disc(0, 0, 11.5), "#f7b13c"), disc(-.5, -.5, 9), "#ffca62"))


def moon():
    full = disc(0, 0, 12)
    pix = {c: "#ffe9c4" for c in full}
    for m in ((-4, -3, 2.4), (3.5, 3, 3), (-3, 5, 1.5), (5, -5, 1.4)):
        paint(pix, disc(*m) & full, "#eccb9c")
    return draw(pix)


def cloud(x, y, *puffs):
    """A paper cloud on a thread."""
    cells = set().union(*(disc(*p) for p in puffs))
    pix = paint({c: "#fffaf0" for c in cells}, {(a, b) for a, b in cells if (a, b + 1) not in cells}, "#dfe6dc")
    return at(x, y, f'<g class="sway"><path fill="#fff" opacity=".6" d="M0 {TOP - y}h.6V-4h-.6z"/><path fill="#3f6f7a" opacity=".16" d="{area({(a + 2, b + 2) for a, b in cells})}"/>{draw(pix)}</g>')


def star(x, y, k):
    pix = {(0, a): "#ffe7ae" for a in range(-k, k + 1)} | {(a, 0): "#ffe7ae" for a in range(-k, k + 1)} | {(0, 0): "#ffffff"}
    return at(x, y, f'<g class="sway"><path fill="#c9b8ff" opacity=".35" d="M.2 {TOP - y}h.6V{-k}h-.6z"/>{draw(pix)}</g>')


def ridge(seed, low, high):
    """Steep limestone hills, cut from one sheet."""
    rnd, tops, x = _rng(seed), [low] * (R - L), -10
    while x < R - L + 10:
        h, w = (low - high) * (.35 + .65 * next(rnd)), 12 + 16 * next(rnd)
        for a in range(max(0, round(x - w)), min(R - L, round(x + w) + 1)):
            tops[a] = min(tops[a], round(low - h * max(0, 1 - ((a - x) / w) ** 2) ** .625))
        x += w * (.9 + .9 * next(rnd))
    return f"M{L} {HINGE}V{tops[0]}" + "".join(f"H{L + x}V{tops[x]}" for x in range(1, R - L) if tops[x] != tops[x - 1]) + f"H{R}V{HINGE}z"


def upright(pal, name, line, tet=False):
    """The page that stands up: the sky, whatever hangs in it, and the quote in one of its two languages."""
    out = f'<rect x="{L}" y="{TOP}" width="{R - L}" height="{HINGE - TOP}" fill="url(#{name}sky)"/>'
    if name == "n":
        rnd, dots = _rng("holes"), []
        while len(dots) < 46:
            x, y = L + 4 + int(next(rnd) * (R - L - 8)), TOP + 4 + int(next(rnd) * 110)
            if not (95 < x < 385 and 64 < y < 84):
                dots.append((x, y))
        out += f'<path fill="#fff" opacity=".7" d="{area(dots)}"/><ellipse class="t nm" cx="{CX}" cy="{HINGE}" rx="{R - CX + 20}" ry="86" fill="url(#city)"/>'
    # sun and moon travel on a paper arm that turns on the fold; the last night of the lunar year has no moon
    out += "" if tet and name == "n" else f'<g class="t {name}arc" style="transform-origin:{CX}px 262px"><path fill="{pal["ink"]}" opacity=".22" d="M{CX - .4} 138h.8V{HINGE}h-.8z"/>{at(CX, 130, sun() if name == "d" else moon())}</g>'
    for k, (low, high) in enumerate(((226, 176), (232, 192))):
        d = ridge(f"ridge{k}", low, high)
        out += f'<path fill="{mix(pal["hills"][k], "#ffffff", .35 if name == "d" else .18)}" d="{d}" transform="translate(0 -1)"/><path fill="{pal["hills"][k]}" d="{d}"/>'
    if name == "d":
        out += cloud(97, 112, (0, 0, 9, 5), (-9, 2, 7, 4), (10, 2, 9, 4)) + ("" if tet else cloud(379, 126, (2, 0, 8, 5), (-7, 2, 8, 3.5), (12, 2, 6, 3)))
    elif tet:
        out += seasons.lantern(78, 98) + seasons.lantern(92, 128, 1)
    else:
        out += star(77, 100, 3) + star(90, 124, 2) + star(390, 118, 2) + star(403, 96, 3)      # threads clear of the quote, 98 to 382 in the widest font
    return out + f'<text x="{CX}" y="80" text-anchor="middle" style="font:400 9px {MONO}" fill="{pal["ink"]}">{html.escape(line)}</text>'


# ─────────────────────────────── the book ─────────────────────────────
def hue_of(tech):
    """The colour of a technology: its tile, unless that is too dark to shine."""
    _, bg, fg, _ = tech
    return fg if sum(int(bg[k:k + 2], 16) for k in (1, 3, 5)) < 330 else bg


def tab(k, state):
    """An index tab on the side of the book, six on the left and seven on the right: idle, in the dark, or pulled."""
    name, _, _, rows = TECH[k]
    left = k < 6
    x, y = (L - 4 - TABW, 84 + k * 25) if left else (R + 4, 59 + (k - 6) * 25)
    hue = hue_of(TECH[k])
    outer = x if left else x + TABW - 1
    shape = {(x + a, y + b) for a in range(0 if left else -5, TABW + (5 if left else 0)) for b in range(TABH)} - {(outer, y), (outer, y + TABH - 1)}
    if state == "dark":
        return f'<path fill="#16142f" d="{area(shape)}"/>'
    face = mix(hue, PAPER, .12) if state == "on" else mix(hue, "#e9dcbd", .72)
    ink = ("#3a2f4c" if light(hue, 130) else "#fff8e6") if state == "on" else mix("#4a3d55", face, .25)
    pix = {c: face for c in shape}
    paint(pix, {(a, b) for a, b in shape if (a, b + 1) not in shape}, mix(face, "#5b3a33", .3))
    paint(pix, {(a, b) for a, b in shape if (a, b - 1) not in shape}, mix(face, "#ffffff", .5))
    return draw(pix) + at(x + TABW // 2 - 6, y + 1 + (len(rows) < 12), glyph(rows, ink)) + fine(name, x + TABW / 2, y + 15, ink, 1, "middle")


def bunting(turn=None):
    """The name, one letter per flag. In a season, `turn` = (timeline, greeting, when the flags turn over, and when they turn back)."""
    name, out = "NGUYEN1976", ""
    string = lambda x: 9 + 15 * (1 - ((x - CX) / CX) ** 2)
    def flag(c, x, y, color, ink):
        cells = {(x + a, y + b) for a in range(-10, 11) for b in range(22) if b < 22 - max(0, 4 - abs(a))}
        pix = {k: color for k in cells}
        paint(pix, {(a, b) for a, b in cells if (a, b + 1) not in cells}, mix(color, "#3a1f2c", .25))
        paint(pix, {(a, b) for a, b in cells if b < y + 2}, mix(color, "#ffffff", .25))
        return draw(pix) + (fine(c, x + .5, y + 4, ink, 2, "middle") if c != "*" else at(x - 6.5, y + 4, f'<g transform="scale(2)">{draw(stamp(seasons.BLOSSOM, seasons.BOUGH))}</g>'))
    for i, c in enumerate(name):
        x = round(CX + (i - (len(name) - 1) / 2) * 25)
        y = round(string(x))
        if turn:
            tl, greeting, over, back = turn
            over, back = over + i * .07, back + i * .05
            side = lambda up, body: tl.add([(0, f"transform:scaleY({up})", "linear"), (over + .16 * (1 - up), f"transform:scaleY({up})", "ease-in" if up else "ease-out"), (over + .16 + .2 * (1 - up), f"transform:scaleY({1 - up})", "linear"),
                                            (back + .16 * up, f"transform:scaleY({1 - up})", "ease-out" if up else "ease-in"), (back + .16 + .2 * up, f"transform:scaleY({up})", "linear")], body, f' style="transform-origin:0 {y}px"')
            body = side(1, flag(c, x, y, *seasons.FLAGS[i % 2])) + side(0, flag(greeting[i], x, y, *seasons.FLAGS[1 - i % 2])).replace('class="t ', 'class="late t ')
        else:
            body = flag(c, x, y, ("#cf5d48", "#e6b04f", "#4d928d", PAPER)[i % 4], "#3d3156" if i % 4 in (1, 3) else "#fff6e2")
        out += f'<g class="wave" style="transform-origin:{x}px {y}px;animation-delay:-{i * .45:.2f}s">{body}</g>'
    line = "".join(f"{'L' if i else 'M'}{i * 8} {string(i * 8):.1f}" for i in range(61))
    return f'<path d="{line}" fill="none" stroke="#e8d6b0"/>' + out


def cover(days):
    """The closed book: a red cover with gilt lettering, seen from the same low angle as the flat page."""
    top, bottom = HINGE, EDGE + 11
    title = lambda text_, y, k: f'<path fill="{GILT}" d="{rects(text_cells(text_, FINE)[0])}" transform="translate({CX - text_cells(text_, FINE)[1] * k / 2:g} {y}) scale({k} {k * .8:g})"/>'
    line = lambda y1, y2, a: f"M{L - half(y1) + a:.1f} {y1}H{R + half(y1) - a:.1f}L{R + half(y2) - a:.1f} {y2}H{L - half(y2) + a:.1f}z"
    first, last = days[0][0], days[-1][0]
    return (quad(top, bottom, RED, 4) + f'<path fill="none" stroke="{GILT}" opacity=".8" d="{line(top + 10, bottom - 11, 8)}"/>' + quad(bottom - 2, bottom, "#7d2f2b", 4)
            + title("THE COMMIT CITY", 278, 3) + title(f"{first:%b %Y} - {last:%b %Y}", 318, 1.5))


def label(days, peak, blocks):
    """What to write beside the busiest day and where: clear of the roofs around it."""
    px, py, _ = peak
    top = max(days, key=lambda t: t[1])
    date = f"{top[0]:%b} {top[0].day}"
    wide = fine_width(date)
    x = px + 9 if px + 11 + wide < R else px - 6 - wide
    low = min([py - 3] + [b - 10 for pix in blocks.values() for a, b in pix if x - 3 < a < x + wide + 2])
    return top, date, wide, x, low


def best_day(days, peak, pal, blocks):
    """A flag on the busiest day, with its number beside it."""
    px, py, _ = peak
    top, date, _, x, low = label(days, peak, blocks)
    cloth = "".join(f'<path class="{c}" fill="{pal["hot"]}" d="{d}"/>' for c, d in (("f1", f"M{px + 1} {py - 9}h3v1h3v3h-3v-1h-3z"), ("f2", f"M{px + 1} {py - 8}h3v-1h3v3h-3v1h-3z")))
    return f'<path fill="{pal["ink"]}" d="M{px} {py - 10}h1v10h-1z"/>{cloth}' + fine(f"+{top[1]}", x, low - 10, pal["hot"]) + fine(date, x, low, pal["ink"])


def build_popup(cal, s, season=""):
    days = [(datetime.date.fromisoformat(d), n) for d, n in cal["days"]]
    year, active = sum(n for _, n in days), sum(1 for _, n in days if n)
    tet = season == "tet"
    sunny, starry = ({**DAY, **seasons.TET_DAY}, {**DARK, **seasons.TET_DARK}) if tet else (DAY, DARK)
    dawn = DAWN + seasons.LONGER * tet
    loop = dawn + LOOP - DAWN
    blocks, panes, weeks, peak = houses(days, tet)
    tl = Timeline()
    tl.total = loop
    during = lambda a, b, body, soft=.35, base_=0: tl.add([(0, "opacity:0", "linear"), (a, "opacity:0", "linear"), (a + soft, "opacity:1", "linear"), (b - soft, "opacity:1", "linear"), (b, "opacity:0", "linear")], body, f' opacity="{base_}"')
    def turn(body, shape, frames):
        gloom = tl.add([(t, f"opacity:{.5 - v * .5:g}", e) for t, v, e in frames], f'<path fill="#1a1030" d="{shape}"/>', ' opacity="0"')
        return tl.add([(t, f"transform:scaleY({v})", e) for t, v, e in frames], body + gloom, f' style="transform-origin:0 {HINGE}px"')

    # the day page falls over, its back is the ground of the night, and at dawn it is turned back again
    day_sky = turn(upright(sunny, "d", " ".join(QUOTES[0]), tet) + f'<path fill="#fff8e6" d="M{L} {TOP}H{R}v1H{L}z"/>', f"M{L} {TOP}H{R}V{HINGE}H{L}z", [(0, 1, "linear"), (DUSK + 1.3, 1, "ease-in"), (DUSK + 1.75, 0, "linear"), (dawn + 1.7, 0, "ease-out"), (dawn + 2.1, 1, "linear")])
    night_ground = turn(flat(starry, days, weeks, s, year, active), f"M{L} {HINGE}H{R}L{R + OUT} {EDGE}H{L - OUT}z", [(0, 0, "linear"), (DUSK + 1.75, 0, "ease-out"), (DUSK + 2.1, 1, "linear"), (dawn + 1.3, 1, "ease-in"), (dawn + 1.7, 0, "linear")]).replace('class="t ', 'class="late t ')

    # pulling a tab makes its four weeks hop by day and lights them by night
    tabs, rnd = "", _rng("lights")
    lights = [[], *([] for _ in range(13))]
    for k, cells in enumerate(panes):
        for c in cells:
            luck = next(rnd)
            if luck < .56:
                lights[0 if luck < .06 else k + 1].append(c)
    glow = during(NIGHTFALL + 1.5, dawn, f'<path fill="#ffd98a" d="{area(lights[0])}"/>') if lights[0] else ""
    for k in range(13):
        away = -3 if k < 6 else 3
        a, b, c = HOPS + k * HOP, LIGHTS + k * LIT, LIGHTS + 13 * LIT + .3 + k * .05
        beats = [(0, 0, "linear"), (a, 0, "ease-out"), (a + .2, 1, "linear"), (a + .5, 1, "ease-in-out"), (a + .9, 0, "linear"), (b, 0, "ease-out"), (b + .2, 1, "linear"), (b + .8, 1, "ease-in-out"), (b + 1.25, 0, "linear"),
                 (c, 0, "ease-out"), (c + .3, 1, "linear"), (dawn - .4, 1, "ease-in-out"), (dawn, 0, "linear")]
        on = tl.add([(t, f"opacity:{v}", e) for t, v, e in beats], tab(k, "on")).replace('class="t ', 'class="on t ')
        dark = tl.add([(0, "opacity:0", "linear"), (DUSK + 1.2, "opacity:0", "ease-in-out"), (DUSK + 2.6, "opacity:.55", "linear"), (dawn + .9, "opacity:.55", "ease-in-out"), (dawn + 2.1, "opacity:0", "linear")], tab(k, "dark"), ' opacity="0"')
        pull = tl.add([(t, f"transform:translateX({v * away}px)", e) for t, v, e in beats], tab(k, "idle") + dark + on)
        tabs += f'<g class="tab" style="--x:{-away * 14}px;animation-delay:{1.75 + k * .045:.3f}s">{pull}</g>'
        if lights[k + 1]:
            glow += tl.add([(0, "opacity:0", "linear"), (b, "opacity:0", "ease-out"), (b + .3, "opacity:1", "linear"), (dawn - .35, "opacity:1", "linear"), (dawn, "opacity:0", "linear")],
                           f'<path fill="#ffd98a" d="{area(lights[k + 1])}"/>', ' opacity="0"')

    # the busiest day flies a flag, and at night something comes down on a thread to look at it
    flags = visitor = ""
    if peak:
        px, py, part = peak
        flags = during(1.7, DUSK, best_day(days, peak, sunny, blocks), .25, 1) + during(NIGHTFALL + 1.9, dawn, best_day(days, peak, starry, blocks), .25)
    if peak and not tet:
        there, gap = LIGHTS + part * LIT, 20
        up, down = move(px - 7, -40), move(px - 7, py - 36)
        beam = "".join(f"M{5 - r // 4} {5 + r}h{5 + 2 * (r // 4)}v1h-{5 + 2 * (r // 4)}z" for r in range(gap))
        ship = tl.show([(there + .3, there + 4)], f'<path fill="url(#ufo)" d="{beam}"/>') + '<path fill="#e8d6b0" opacity=".7" d="M7.2-300h.6V0h-.6z"/>' + draw(outline(stamp(UFO, UFO_COLORS), "#fff6e2"))
        visitor = tl.add([(0, up, "linear"), (there - 1.6, up, "cubic-bezier(.2,.7,.3,1.15)"), (there, down, "linear"), (there + 4.2, down, "ease-in"), (there + 5.6, up, "linear")], ship, f' transform="translate({px - 7} -40)"')

    # Tết: every tab sends up a firework in its own colour, and at midnight the flags turn over
    sparks = boughs = drift = ""
    midnight, turn_ = LIGHTS + 13 * LIT + .3, None
    if tet:
        street = [sum(w) / len(w) for w in ([spot(week, 0, weeks) + 3 for week in range(weeks) if min(12, week * 13 // weeks) == k] for k in range(13))]
        shots = seasons.evening([LIGHTS + k * LIT for k in range(13)], street, [hue_of(t) for t in TECH], midnight)
        sparks = seasons.sky_flowers(shots, LEAD)
        _, _, wide, x, low = label(days, peak, blocks) if peak else (0,) * 5
        keep_off = peak and (min(x, peak[0]) - 3, min(low, peak[1]) - 14, max(x + wide, peak[0]) + 4, 400)
        boughs = seasons.branch(tl, "d", .5, DUSK, LEAD, keep_off) + seasons.branch(tl, "n", NIGHTFALL + .3, dawn, LEAD, keep_off)
        drift = f'<g class="drift">{seasons.petals()}</g>'
        turn_ = (tl, f"HAPPY*{days[-1][0].year}", midnight + .1, dawn + .7)

    hero = outline({**stamp(KITTEN, KITTEN_COLORS, 20, 77), **stamp(SITTING, {**HERO_COLORS, **(seasons.TET_HERO if tet else {})}, 31, 71)}, "#fff6e2")
    cheer = draw(hero)
    if tet:
        hops = [(midnight + .3 + k * .22, -5 * (k % 2), "ease-in" if k % 2 else "ease-out") for k in range(9)]
        cheer = tl.add([(0, "transform:translateY(0)", "linear")] + [(t, f"transform:translateY({y}px)", e) for t, y, e in hops], cheer)
    grain = "".join(f'<path fill="#3b2018" opacity=".13" d="M{x} {y}h{w}v1h-{w}z"/>' for x, y, w in ((0, 246, 40), (430, 259, 50), (0, 291, 30), (452, 316, 28), (0, 347, 22), (60, 389, 120), (250, 394, 150), (0, 383, 50), (420, 385, 60)))
    room = (f'<rect width="{W}" height="225" fill="url(#wall)"/><rect y="224" width="{W}" height="{H - 222}" fill="url(#desk)"/><rect y="224" width="{W}" height="1" fill="#c08a5c"/>{grain}'
            f'<rect width="{W}" height="{H}" fill="url(#lamp)"/>' + tl.add([(0, "opacity:0", "linear"), (DUSK + 1.2, "opacity:0", "ease-in-out"), (DUSK + 2.6, "opacity:1", "linear"), (dawn + .9, "opacity:1", "ease-in-out"), (dawn + 2.1, "opacity:0", "linear")],
                                                                                f'<rect width="{W}" height="{H}" fill="url(#dim)"/>', ' opacity="0"') + f'<ellipse cx="{CX}" cy="{EDGE + 7}" rx="236" ry="15" fill="#1d0f12" opacity=".32"/>')
    back = (f'<rect x="{L - 5}" y="{TOP - 5}" width="{R - L + 10}" height="{HINGE - TOP + 5}" fill="{RED}"/><rect x="{L - 5}" y="{TOP - 5}" width="{R - L + 10}" height="1" fill="#d0705f"/>'
            f'<rect x="{L - 2}" y="{TOP - 2}" width="{R - L + 4}" height="{HINGE - TOP + 2}" fill="{SHADE}"/>')
    block = quad(HINGE, EDGE + 11, RED, 4) + quad(EDGE, EDGE + 8, SHADE) + "".join(quad(EDGE + k, EDGE + k + 1, "#b9a27c") for k in (2, 4, 6))
    tails = "".join(ribbon(i * 96 + 48, EDGE + 9, H + 2, cloth(color)) for i, (_, _, color, _) in enumerate(CONTACTS))
    scene = (room + tails + tabs + f'<g class="stand">{back}{upright(starry, "n", " ".join(QUOTES[1]), tet)}{day_sky}</g>' + block + flat(sunny, days, weeks, s, year, active) + night_ground
             + sparks + boughs + skyline(blocks, "d") + skyline(blocks, "n") + glow + flags + visitor + drift + f'<g class="cover">{cover(days)}</g><g class="crew"><g class="nod">{cheer}</g></g>' + bunting(turn_))

    grad = lambda i, *stops: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else "") + "/>" for o, c, *a in stops) + "</linearGradient>"
    glow_ = lambda i, c, a, more="": f'<radialGradient id="{i}"{more}><stop offset="0" stop-color="{c}" stop-opacity="{a}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    defs = (grad("wall", (0, "#1d3d42"), (1, "#33605b")) + grad("desk", (0, "#8f6041"), (1, "#6a4431")) + grad("dsky", *zip((0, .5, .85), sunny["sky"])) + grad("nsky", *zip((0, .5, .9), starry["sky"]))
            + grad("fold", (0, "#3a1f2c", .28), (1, "#3a1f2c", 0)) + grad("ufo", (0, "#c9ffe2", .62), (1, "#b9ffd8", .1)) + grad("dim", (0, "#0a0c1e", .62), (.8, "#0a0c1e", .5), (1, "#0a0c1e", 0))
            + glow_("city", "#ff9f7d", .62) + glow_("dmist", *sunny["mist"]) + glow_("nmist", *starry["mist"]) + glow_("lamp", "#e6f0b8", .17, ' cx=".16" cy="0" r=".8"')
            + (seasons.defs(shots) if tet else "") + f'<clipPath id="page"><path d="M0 {H + 2}V5a5 5 0 0 1 5 -5H{W - 5}a5 5 0 0 1 5 5V{H + 2}z"/></clipPath>')
    pct = lambda t: f"{t / loop * 100:.2f}%"
    swing = lambda name, a, b, r: f".{name}{{animation-name:{name}}}@keyframes {name}{{0%,{pct(a)}{{transform:rotate({-r}deg)}}{pct(b)}{{transform:rotate({r}deg)}}{pct(b + .02)},100%{{transform:rotate({-r}deg)}}}}"
    css = (f".t{{animation-duration:{loop}s;animation-iteration-count:infinite;animation-timing-function:linear;animation-fill-mode:both;animation-delay:{LEAD}s}}"
           f".pop{{animation-duration:{loop}s;animation-iteration-count:infinite;animation-timing-function:linear;animation-fill-mode:both}}" + springs(dawn, loop) + inks(sunny, starry)
           + f".dm{{animation-name:dm}}@keyframes dm{{0%,{pct(1.2)}{{opacity:0}}{pct(2.2)},{pct(DUSK - .3)}{{opacity:1}}{pct(DUSK)},100%{{opacity:0}}}}"
           + f".nm{{opacity:0;animation-name:nm}}@keyframes nm{{0%,{pct(NIGHTFALL + 1.3)}{{opacity:0}}{pct(LIGHTS)}{{opacity:.3}}{pct(LIGHTS + 13 * LIT + .6)},{pct(dawn - .4)}{{opacity:1}}{pct(dawn)},100%{{opacity:0}}}}"
           + swing("darc", 0, DUSK + 1.76, 32) + swing("narc", DUSK, dawn + 2.12, 30)
           # the opening: the cover lifts to the fold, the far page rises from there, the tabs slide out
           + ".cover{opacity:0;transform-origin:0 " + f"{HINGE}px;animation:cover 1.25s linear}}@keyframes cover{{0%,52%{{opacity:1;transform:scaleY(1);animation-timing-function:ease-in}}99%{{opacity:1;transform:scaleY(0)}}100%{{opacity:0;transform:scaleY(0)}}}}"
           + f".stand{{transform-origin:0 {HINGE}px;animation:stand .6s cubic-bezier(.2,.9,.35,1.12) 1.22s both}}@keyframes stand{{from{{transform:scaleY(0)}}}}"
           + ".tab{animation:tab .5s cubic-bezier(.2,.9,.3,1.2) both}@keyframes tab{0%{opacity:0;transform:translateX(var(--x))}30%{opacity:1}}"
           + ".crew{transform-origin:0 84px;animation:crew .5s cubic-bezier(.2,.9,.3,1.3) 2.5s both}@keyframes crew{from{transform:scaleY(0)}}"
           + ".nod{animation:nod 4s step-end infinite}@keyframes nod{0%{transform:translateY(0)}50%{transform:translateY(1px)}}"
           + ".wave{animation:wave 5s ease-in-out infinite}@keyframes wave{0%,100%{transform:rotate(-2.2deg)}50%{transform:rotate(2.2deg)}}"
           + ".sway{animation:sway 7s ease-in-out infinite}@keyframes sway{0%,100%{transform:translateX(-2px)}50%{transform:translateX(2px)}}"
           + ".f1,.f2{animation:flag 1s step-end infinite}.f2{opacity:0;animation-delay:-.5s}@keyframes flag{0%{opacity:1}50%,100%{opacity:0}}" + (seasons.css(loop, DUSK, dawn - NIGHTFALL) if tet else "") + "".join(tl.css))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W * 2}" height="{H * 2}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">{html.escape(s["name"])}: a pop-up book with a city built from a year of contributions</title>
<style>{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.late,.night{{display:none}}.on{{opacity:1}}}}
</style>
<defs>{defs}</defs>
<g clip-path="url(#page)">{scene}</g>
</svg>
'''


# ─────────────────────────────── the ribbons ──────────────────────────
def ribbon(x, y1, y2, color, a=25):
    """A stretch of bookmark ribbon with stitched edges."""
    return (f'<path fill="{color}" d="M{x - a} {y1}H{x + a}V{y2}H{x - a}z"/>'
            + "".join(f'<path fill="{mix(color, "#3a1f2c" if light(color) else "#ffffff", .22)}" d="M{b} {y1}h1V{y2}h-1z"/>' for b in (x - a + 2, x + a - 3)))


def cloth(color):
    """A brand colour as woven ribbon: white turns to cream, the rest warms up a little."""
    return PAPER if light(color) else mix(color, "#c98a6a", .2)


def light(color, limit=150):
    return sum(int(color[i:i + 2], 16) * f for i, f in ((1, .3), (3, .59), (5, .11))) > limit


def build_ribbon(i, name, color, icon):
    """One fifth of the desk's front, with a bookmark that carries a link."""
    w, h, last, x = W // len(CONTACTS), 76, len(CONTACTS) - 1, 48
    left = f"V{h - 5}a5 5 0 0 0 5 5" if i == 0 else f"H-2V{h}"
    right = f"H{w - 5}a5 5 0 0 0 5 -5V-2" if i == last else f"H{w + 2}V-2"
    a, end, color = 25, 64, cloth(color)
    hang = (f'<path fill="{color}" d="M{x - a} 3H{x + a}V{end}L{x} {end - 8}L{x - a} {end}z"/><path fill="#1d0f12" opacity=".12" d="M{x - a} 3H{x + a}V{end}L{x} {end - 8}L{x - a} {end}z"/>'
            + "".join(f'<path fill="{mix(color, "#3a1f2c" if light(color) else "#ffffff", .22)}" d="M{b} 3h1V{end - 7}h-1z"/>' for b in (x - a + 2, x + a - 3))
            + at(x - 8, 14, icon) + fine(name, x, 40, "#3a2f4c" if light(color) else "#fff8e6", 1, "middle"))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w * 2}" height="{h * 2}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">
<title id="t">{name.title()}</title>
<style>
.sway{{transform-origin:{x}px 3px;animation:sway 5s ease-in-out {-i * 1.1:.1f}s infinite}}
@keyframes sway{{0%,100%{{transform:skewX(-2.4deg)}}50%{{transform:skewX(2.4deg)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs><clipPath id="c"><path d="M0 -2{left}{right}z"/></clipPath><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#53331f"/><stop offset="1" stop-color="#3a2318"/></linearGradient></defs>
<g clip-path="url(#c)"><rect x="-2" y="-2" width="{w + 4}" height="6" fill="#6a4431"/><rect x="-2" y="2" width="{w + 4}" height="1" fill="#b27d54"/><rect x="-2" y="3" width="{w + 4}" height="{h}" fill="url(#g)"/>
{ribbon(x, -2, 3, color)}<g class="sway"><path fill="#1d0f12" opacity=".28" d="M{x - a + 3} 3H{x + a + 3}V{end + 2}L{x + 3} {end - 6}L{x - a + 3} {end + 2}z"/>{hang}</g></g>
</svg>
'''


def alt_text(cal, s, season=""):
    """Everything on the page in words."""
    total, top, most, active = summary([(datetime.date.fromisoformat(d), n) for d, n in cal["days"]])
    busiest = f", busiest day {top:%B} {top.day} with {most}" if most else ""
    return ("A pop-up book in pixel art: it opens by itself and a paper city folds up out of the page, one building per day of my last year of contributions, "
            f"then the page turns and the same city lights up at night. {total:,} contributions over {active} active days in the past year{busiest}. {totals(s)} "
            "The tabs on its sides are my stack: VS Code, Git, HTML5, CSS3, Bootstrap, Tailwind, JavaScript, Redux, React, Node.js, TypeScript, Next.js, NestJS. "
            + "For Tết, the lunar new year, the trees are in peach blossom and every technology sends up a firework in its own colour. " * (season == "tet")
            + " / ".join(" ".join(lines) for lines in QUOTES))


def main():
    cal = json.loads((ROOT / "tools/city/data/calendar.json").read_text())
    stats = json.loads((ROOT / "tools/stats/data/stats.json").read_text())
    season = seasons.season((datetime.datetime.now(datetime.timezone.utc) + seasons.HANOI).date())
    (SVG / "popup.svg").write_text(build_popup(cal, stats, season))
    print(f"wrote svg/popup.svg{season and ' for ' + season}: {(SVG / 'popup.svg').stat().st_size / 1024:.0f} KB")
    for i, (slug, *rest) in enumerate(CONTACTS):
        (SVG / f"ribbon-{slug}.svg").write_text(build_ribbon(i, *rest))

    # keep the README alt text in step with today's numbers, for screen readers
    alt = html.escape(alt_text(cal, stats, season), quote=True)
    page, n = re.subn(r'(<img src="\./svg/popup\.svg"[^>]*?alt=")[^"]*(")', lambda m: m.group(1) + alt + m.group(2), README.read_text())
    if n:
        README.write_text(page)
        print("README alt text updated")


if __name__ == "__main__":
    main()
