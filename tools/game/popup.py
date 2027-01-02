"""Renders the profile as a pop-up book: svg/popup.svg and svg/ribbon-*.svg, and the same once more for phones, and refreshes the README alt text.

The cover opens by itself and the commit city folds up out of the page, one sheet of paper per weekday.
Then the page turns to the same city by night, which the thirteen tabs on the book's sides light four weeks at a time.
Run city/fetch.py and stats/fetch.py first. In some seasons the book looks different: see seasons.py.
"""
import datetime
import html
import json
import math
import pathlib
import re
import sys
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from city.render import UFO, UFO_COLORS, _levels, summary  # noqa: E402
from game import seasons, weather  # noqa: E402
from game.bake import bake  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403
from game.sections import CONTACTS, QUOTES, SVG, TECH  # noqa: E402
from game.shape import GILT, PAPER, RED, SHADE, TALL, WIDE, cloth, hue_of, light, ribbon  # noqa: E402
from stats.render import alt_text as totals  # noqa: E402

TALLEST = 84

# the sheets run from the far row to the near one, each in its own colour
DAY = {"sky": ("#7fc1cb", "#cbe5d8", "#fdebc8"), "hills": ("#b7dad0", "#a3cdc6"), "lawn": "#f3dfb4", "page": "#faf0d9", "ink": "#453a5e", "soft": "#93816f", "hot": "#cc523d",
       "rows": ("#f7d9b6", "#f3c8a1", "#edb48e", "#e49f80", "#d88977", "#c67372", "#b0606e"), "trees": ("#c6d8b4", "#b2cca8", "#9cc09c", "#86b291", "#70a387", "#5b9480", "#478676"),
       "best": "#f6b02e", "rim": ("#fffaf0", .9), "pane": ("#5f2f48", .2), "cast": ("#5b2f45", .18), "mist": ("#fff6e2", .5)}
DARK = {"sky": ("#111739", "#302c69", "#7a5596"), "hills": ("#4a3f83", "#40397a"), "lawn": "#2b2a5f", "page": "#21244f", "ink": "#fff0cf", "soft": "#a7abdd", "hot": "#ffcf6b",
        "rows": ("#7862ab", "#6858a2", "#584e98", "#49458c", "#3c3c7e", "#30326e", "#25295d"), "trees": ("#5c6aa0", "#4e5f97", "#41548b", "#35497d", "#2b3f6f", "#223560", "#1b2b50"),
        "best": "#e0a445", "rim": ("#cfc6ff", .5), "pane": ("#0a0d2c", .34), "cast": ("#05081f", .4), "mist": ("#ffa08a", .55)}


# ─────────────────────────────── the city ─────────────────────────────
def houses(days, mood, shape=WIDE):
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
        x, y, pix, luck = shape.spot(week, row, weeks), base(row), blocks.setdefault((row, part), {}), next(rnd)
        wide = shape.spot(week + 1, row, weeks) - x
        if not n:                                                      # a day off is a tree
            pix.update(mood.tree(x + 3, y, week, luck))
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
        pix.update({c: mood.wall(*c) for c, kind in pix.items() if kind == "a"})
    return blocks, panes, weeks, peak


def sheet(pix, drawn=False):
    """A piece of cut paper: its shadow on the sheet behind, the bright cut edge, the paper itself and its windows. If it is `drawn` there is no shadow, and a line that is not quite steady goes up and down its sides as well."""
    solid, glass = set(pix), {c for c, kind in pix.items() if kind == "w"}
    cast = {(x + a, y + 1) for x, y in solid for a in (1, 2)}
    rim = {(x, y - 1) for x, y in solid} - solid
    rim |= {(x, y + 1) for x, y in rim}
    if drawn:
        sides = {(x + a, y) for x, y in solid for a in (-1, 1)} - solid
        rim = {(x, y) for x, y in rim | sides if (x * 7 + y * 13) % 29} | {(x + a, y) for x, y in sides for a in (-1, 1)} & solid
    paper = big_first({c: "b" if kind == "w" else kind for c, kind in pix.items()})
    return ((f'<path class="c" d="{area(cast)}"/>' if not drawn else "") + f'<path class="e" d="{area(rim)}"/>{draw(paper, "class")}'
            + (f'<path class="w" d="{area(glass)}"/>' if glass else ""))


def skyline(blocks, name, roofs, drawn=False):
    """Seven sheets from back to front with a little mist between them. The night reuses the shapes of the day; `roofs` holds what lies on some blocks."""
    out = ""
    for row in range(7):
        parts = ""
        for part in range(13):
            if (row, part) in blocks:
                body = f'<g id="h{row}-{part}">{sheet(blocks[row, part], drawn)}</g>' if name == "d" else f'<use href="#h{row}-{part}"/>'
                anim = f"{name}{part if name == 'd' else ''}"
                parts += f'<g class="pop" style="transform-origin:0 {base(row)}px;animation-name:{anim};animation-delay:{LEAD + part * .07 + row * .045:.3f}s">{body}{roofs.get((row, part), "")}</g>'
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


def clock(mood):
    """When things happen in this season, in seconds since the loop began."""
    hops, dusk, nightfall, lights, dawn = (t + mood.wait for t in (HOPS, DUSK, NIGHTFALL, LIGHTS, DAWN))
    lights, dawn = lights + mood.linger, dawn + mood.longer
    dusk, nightfall, lights, dawn = (t + mood.evening for t in (dusk, nightfall, lights, dawn))
    return types.SimpleNamespace(hops=hops, dusk=dusk, nightfall=nightfall, lights=lights, dawn=dawn, loop=dawn + LOOP - DAWN)


def springs(when):
    """Keyframes of the folding: up with a bounce, a small hop when the tab is pulled, and flat again when the page turns."""
    loop = when.loop
    def frames(name, up, hop, flat_):
        steps = [(0, 0, "linear")] * (up > 0) + [(up, 0, "cubic-bezier(.2,.8,.35,1)"), (up + .5, 1.1, "ease-in-out"), (up + .74, .96, "ease-in-out"), (up + .95, 1, "linear")]
        if hop:
            steps += [(hop, 1, "ease-out"), (hop + .2, 1.1, "ease-in-out"), (hop + .55, 1, "linear")]
        steps += [(flat_, 1, "ease-in"), (flat_ + .35, 0, "linear"), (loop, 0, "linear")]
        return f"@keyframes {name}{{" + "".join(f"{t / loop * 100:.2f}%{{transform:scaleY({v}){'' if e == 'linear' else ';animation-timing-function:' + e}}}" for t, v, e in steps) + "}"
    return "".join(frames(f"d{k}", 0, when.hops + k * HOP - k * .07, when.dusk) for k in range(13)) + frames("n", when.nightfall, None, when.dawn)


def unseen(css):
    """Whatever is transparent for a while is hidden as well, because browsers go on painting it otherwise."""
    hide = lambda m: f"{m[0]};visibility:{'visible' if float(m[1]) else 'hidden'}"
    return re.sub(r"@keyframes [\w-]+\{(?:[^{}]|\{[^{}]*\})*\}", lambda m: re.sub(r"opacity:([\d.]+)", hide, m[0]) if re.search(r"opacity:0(?![.\d])", m[0]) else m[0], css)


# ─────────────────────────────── the pages ────────────────────────────
def flat(shape, pal, days, weeks, s, year, active, under="", lower=0):
    """The page that lies down: the ground under the city, and a margin with the numbers, which are printed over whatever is `under` them, the months `lower` than usual."""
    return (shape.quad(HINGE, shape.edge, pal["page"]) + shape.quad(HINGE, 302, pal["lawn"]) + f'<path fill="url(#fold)" d="M{L} {HINGE}H{R}l2 8H{L - 2}z"/>' + under
            + "".join(fine(name, x, 304 + lower, pal["soft"], shape.date) for name, x in shape.months(days, weeks)) + shape.numbers(s, year, active, pal))


def upright(shape, pal, name, dress, air):
    """The page that stands up: the sky, whatever hangs in it, and perhaps the quote. `air` is today's weather."""
    out = f'<rect x="{L}" y="{TOP}" width="{R - L}" height="{HINGE - TOP}" fill="url(#{name}sky)"/>' + dress.get("far", "")
    if name == "n" and "far" not in dress:
        rnd, dots = _rng("holes"), []
        while len(dots) < 46:
            x, y = L + 4 + int(next(rnd) * (R - L - 8)), TOP + 4 + int(next(rnd) * 110)
            if not (95 < x < 385 and 64 < y < 84):
                dots.append((x, y))
        out += f'<path fill="#fff" opacity=".7" d="{area(dots)}"/><ellipse class="t nm" cx="{CX}" cy="{HINGE}" rx="{R - CX + 20}" ry="86" fill="url(#city)"/>'
    out += air.bank[name]
    usual = {"sky": lambda: arc(name, pal, sun() if name == "d" else moon()), "hills": lambda: hills(name, pal), "front": lambda: "".join(clouds() if name == "d" else stars())}
    out += "".join(dress[part] if part in dress else usual[part]() for part in usual)
    return out + air.veil[name] + shape.quote("dn".index(name), pal)


# ─────────────────────────────── the book ─────────────────────────────
def bunting(turn=None, gone=None):
    """The name, one letter per flag. In a season, `turn` = (timeline, season, greeting, when the flags turn over, and when they turn back); `gone` = (a flag that somebody takes away, when, and when it is there again)."""
    out = ""
    for i, c in enumerate(NAME):
        x, y = hung(i)
        if turn:
            tl, season, greeting, over, back = turn
            over, back = over + i * .07, back + i * .05
            side = lambda up, body: tl.add([(0, f"transform:scaleY({up})", "linear"), (over + .16 * (1 - up), f"transform:scaleY({up})", "ease-in" if up else "ease-out"), (over + .16 + .2 * (1 - up), f"transform:scaleY({1 - up})", "linear"),
                                            (back + .16 * up, f"transform:scaleY({1 - up})", "ease-out" if up else "ease-in"), (back + .16 + .2 * up, f"transform:scaleY({up})", "linear")], body, f' style="transform-origin:0 {y}px"')
            body = side(1, flag(c, x, y, *season.flags[i % len(season.flags)], season.emblems)) + side(0, flag(greeting[i], x, y, *season.flags[(i + 1) % len(season.flags)], season.emblems)).replace('class="t ', 'class="late t ')
        else:
            body = flag(c, x, y, ("#cf5d48", "#e6b04f", "#4d928d", PAPER)[i % 4], "#3d3156" if i % 4 in (1, 3) else "#fff6e2", {})
        one = f'<g class="wave" style="transform-origin:{x}px {y}px;animation-delay:-{i * .45:.2f}s">{body}</g>'
        out += tl.show([(0, gone[1]), (gone[2], tl.total)], one, 1) if gone and i == gone[0] else one
    line = "".join(f"{'L' if i else 'M'}{i * 8} {string(i * 8):.1f}" for i in range(61))
    return f'<path d="{line}" fill="none" stroke="#e8d6b0"/>' + out


def cover(shape, days):
    """The closed book: a red cover with gilt lettering, seen from the same low angle as the flat page."""
    (top, bottom), quad, half, ((big, y1), (small, y2)) = (HINGE, shape.edge + 11), shape.quad, shape.half, shape.title()
    title = lambda text_, y, k: f'<path fill="{GILT}" d="{rects(text_cells(text_, FINE)[0])}" transform="translate({CX - text_cells(text_, FINE)[1] * k / 2:g} {y}) scale({k} {k * .8:g})"/>'
    line = lambda y1, y2, a: f"M{L - half(y1) + a:.1f} {y1}H{R + half(y1) - a:.1f}L{R + half(y2) - a:.1f} {y2}H{L - half(y2) + a:.1f}z"
    first, last = days[0][0], days[-1][0]
    return (quad(top, bottom, RED, 4) + f'<path fill="none" stroke="{GILT}" opacity=".8" d="{line(top + 10, bottom - 11, 8)}"/>' + quad(bottom - 2, bottom, "#7d2f2b", 4)
            + title("THE COMMIT CITY", y1, big) + title(f"{first:%b %Y} - {last:%b %Y}", y2, small))


def best_day(shape, days, peak, pal, blocks, roof, flown=True):
    """A flag on the busiest day, with its number beside it; the pole reaches down to the `roof`. If it is not `flown`, there is only the number."""
    (px, py, _), k = peak, shape.size
    top, date, _, x, low = shape.label(days, peak, blocks)
    cloth = "".join(f'<path class="{c}" fill="{pal["hot"]}" d="{d}"/>' for c, d in (("f1", f"M{px + 1} {py - 9}h3v1h3v3h-3v-1h-3z"), ("f2", f"M{px + 1} {py - 8}h3v-1h3v3h-3v1h-3z")))
    return (f'<path fill="{pal["ink"]}" d="M{px} {py - 10}h1v{roof - py + 10}h-1z"/>{cloth}' if flown else "") + fine(f"+{top[1]}", x, low - math.ceil(10 * k), pal["hot"], k) + fine(date, x, low, pal["ink"], k)


def build_popup(cal, s, season="", shape=WIDE, today=None):
    """The whole picture. `today` is the weather, as weather.today() knows it."""
    days = [(datetime.date.fromisoformat(d), n) for d, n in cal["days"]]
    year, active = sum(n for _, n in days), sum(1 for _, n in days if n)
    mood = seasons.DRESS[season]
    sunny, starry = {**DAY, **mood.day}, {**DARK, **mood.dark}
    when = clock(mood)
    hops, dusk, nightfall, dawn, loop = when.hops, when.dusk, when.nightfall, when.dawn, when.loop
    blocks, panes, weeks, peak = houses(days, mood, shape)
    tl = Timeline()
    tl.total = loop
    during = lambda a, b, body, soft=.35, base_=0: tl.add([(0, "opacity:0", "linear"), (a, "opacity:0", "linear"), (a + soft, "opacity:1", "linear"), (b - soft, "opacity:1", "linear"), (b, "opacity:0", "linear")], body, f' opacity="{base_}"')
    def turn(body, shape, frames):
        gloom = tl.add([(t, f"opacity:{.5 - v * .5:g}", e) for t, v, e in frames], f'<path fill="#1a1030" d="{shape}"/>', ' opacity="0"')
        return tl.add([(t, f"transform:scaleY({v})", e) for t, v, e in frames], body + gloom, f' style="transform-origin:0 {HINGE}px"')

    # the windows that will shine: a few as soon as it is dark, and the others with the tab of their four weeks
    lights, rnd = [[], *([] for _ in range(13))], _rng("lights")
    for k, cells in enumerate(panes):
        for c in cells:
            luck = next(rnd)
            if luck < (.9 if mood.off else .56):
                lights[0 if luck < .06 else k + 1].append(c)

    # what the season wants to know, and what it makes of it
    part_of = lambda d: min(12, (d - days[0][0]).days // 7 * 13 // weeks)
    full = when.lights + 13 * LIT + .3                                 # by then every tab has been pulled
    sign = peak and (peak[0], min(peak[1], mood.clear), peak[2])
    _, _, wide, x, low = shape.label(days, sign, blocks) if peak else (0,) * 5
    b = types.SimpleNamespace(
        tl=tl, shape=shape, today=today, days=days, part=part_of, place=lambda d: (shape.spot((d - days[0][0]).days // 7, (d.weekday() + 1) % 7, weeks) + 3, base((d.weekday() + 1) % 7), (d.weekday() + 1) % 7), blocks=blocks, lights=lights, months=shape.months(days, weeks), sunny=sunny, starry=starry, when=when, dawn=dawn, full=full, pulls=[when.lights + k * LIT for k in range(13)], hues=[hue_of(tech) for tech in TECH],
        street=[sum(w) / len(w) for w in ([shape.spot(week, 0, weeks) + 3 for week in range(weeks) if min(12, week * 13 // weeks) == k] for k in range(13))],
        keep_off=peak and (min(x, sign[0]) - 3, min(low, sign[1]) - 4 - math.ceil(10 * shape.size), max(x + wide, sign[0]) + 4, 400))
    more = mood.dress(b)
    air = weather.layers(today, b, mood)

    floor = more.get("floor", {})
    # the day page falls over, its back is the ground of the night, and at dawn it is turned back again
    day_sky = turn(upright(shape, sunny, "d", more.get("day", {}), air) + f'<path fill="#fff8e6" d="M{L} {TOP}H{R}v1H{L}z"/>', f"M{L} {TOP}H{R}V{HINGE}H{L}z", [(0, 1, "linear"), (dusk + 1.3, 1, "ease-in"), (dusk + 1.75, 0, "linear"), (dawn + 1.7, 0, "ease-out"), (dawn + 2.1, 1, "linear")])
    night_ground = turn(flat(shape, starry, days, weeks, s, year, active, floor.get("night", ""), mood.lower), f"M{L} {HINGE}H{R}L{R + shape.out} {shape.edge}H{L - shape.out}z", [(0, 0, "linear"), (dusk + 1.75, 0, "ease-out"), (dusk + 2.1, 1, "linear"), (dawn + 1.3, 1, "ease-in"), (dawn + 1.7, 0, "linear")]).replace('class="t ', 'class="late t ')

    # pulling a tab makes its four weeks hop by day and lights them by night
    tabs = ""
    glow = during(nightfall + 1.5, full + .3 if mood.off else dawn, f'<path fill="{mood.lamps}" d="{area(lights[0])}"/>') if lights[0] and mood.lamps else ""
    for k in range(13):
        way, away = shape.pull(k)
        a, b, c = hops + k * HOP, when.lights + k * LIT, full + k * .05
        beats = [(0, 0, "linear"), (a, 0, "ease-out"), (a + .2, 1, "linear"), (a + .5, 1, "ease-in-out"), (a + .9, 0, "linear"), (b, 0, "ease-out"), (b + .2, 1, "linear"), (b + .8, 1, "ease-in-out"), (b + 1.25, 0, "linear"),
                 (c, 0, "ease-out"), (c + .3, 1, "linear"), (dawn - .4, 1, "ease-in-out"), (dawn, 0, "linear")]
        shine = (b, 0, "ease-out"), (b + .3, 1, "linear"), (dawn - .35, 1, "linear"), (dawn, 0, "linear")
        if mood.off:                                                   # they are all out from the beginning, and pushed back in one by one
            early = nightfall + 1.5 + k * .04
            beats[5:] = [(early, 0, "ease-out"), (early + .3, 1, "linear"), (b, 1, "ease-in"), (b + .25, 0, "linear")]
            shine = (nightfall + 1.5, 0, "ease-out"), (nightfall + 1.9, 1, "linear"), (b + .1, 1, "ease-in"), (b + .5, 0, "linear")
        on = tl.add([(t, f"opacity:{v}", e) for t, v, e in beats], shape.tab(k, "on")).replace('class="t ', 'class="on t ')
        dark = tl.add([(0, "opacity:0", "linear"), (dusk + 1.2, "opacity:0", "ease-in-out"), (dusk + 2.6, "opacity:.55", "linear"), (dawn + .9, "opacity:.55", "ease-in-out"), (dawn + 2.1, "opacity:0", "linear")], shape.tab(k, "dark"), ' opacity="0"')
        pull = tl.add([(t, f"transform:translate{way}({v * away}px)", e) for t, v, e in beats], shape.tab(k, "idle") + dark + on)
        tabs += f'<g class="tab" style="--x:{-away * 14}px;animation-delay:{1.75 + k * .045:.3f}s">{pull}</g>'
        if lights[k + 1] and mood.lamps:
            glow += tl.add([(0, "opacity:0", "linear")] + [(t, f"opacity:{v}", e) for t, v, e in shine],
                           f'<path fill="{mood.lamps}" d="{area(lights[k + 1])}"/>', ' opacity="0"')

    # the busiest day flies a flag, and at night something comes down on a thread to look at it
    flags = visitor = ""
    if peak:
        px, py, part = peak
        flags = during(1.7, dusk, best_day(shape, days, sign, sunny, blocks, py, "d" in mood.flown), .25, 1) + during(nightfall + 1.9, dawn, best_day(shape, days, sign, starry, blocks, py, "n" in mood.flown), .25)
    if peak and mood.visitor:
        there, gap = when.lights + part * LIT, 20
        up, down = move(px - 7, shape.top - 40), move(px - 7, py - 36)
        beam = "".join(f"M{5 - r // 4} {5 + r}h{5 + 2 * (r // 4)}v1h-{5 + 2 * (r // 4)}z" for r in range(gap))
        thread = '<path fill="#e8d6b0" opacity=".7" d="M7.2-300h.6V0h-.6z"/>'
        ship = tl.show([(there + .3, there + 4)], f'<path fill="url(#ufo)" d="{beam}"/>') + thread + draw(outline(stamp(UFO, UFO_COLORS), "#fff6e2")) if mood.visitor is True else thread + mood.visitor
        visitor = tl.add([(0, up, "linear"), (there - 1.6, up, "cubic-bezier(.2,.7,.3,1.15)"), (there, down, "linear"), (there + 4.2, down, "ease-in"), (there + 5.6, up, "linear")], ship, f' transform="translate({px - 7} {shape.top - 40})"')

    kitten = stamp(KITTEN, {**KITTEN_COLORS, **mood.kitten}, 20, 77) if mood.kitten is not None else {}
    hero = outline({**more.get("held", {}), **kitten, **stamp(SITTING, {**HERO_COLORS, **mood.hero}, 31, 71), **more.get("over", {})}, "#fff6e2")
    cheer, turned = draw(hero) + more.get("shine", ""), None
    if more:
        hops = [(t + k * .22, -5 * (k % 2), "ease-in" if k % 2 else "ease-out") for t in more.get("jumps", (more["cheer"],)) for k in range(9)]
        cheer = tl.add([(0, "transform:translateY(0)", "linear")] + [(t, f"transform:translateY({y}px)", e) for t, y, e in hops], cheer)
        turned = tl, mood, more["greeting"], more["turned"], dawn + .7
    (left, top, right, low), room, quad, edge = (shape.left, shape.top, shape.right, shape.low), shape.room, shape.quad, shape.edge
    from_ = f' x="{left}"' if left else ""
    grain = "".join(f'<path fill="#3b2018" opacity=".13" d="M{x} {y}h{w}v1h-{w}z"/>' for x, y, w in shape.grain)
    desk = (f'<path d="{room(225)}" fill="url(#wall)"/><rect{from_} y="224" width="{right - left}" height="{low - 222}" fill="url(#desk)"/><rect{from_} y="224" width="{right - left}" height="1" fill="#c08a5c"/>{grain}'
            f'<path d="{room(low)}" fill="url(#lamp)"/>' + tl.add([(0, "opacity:0", "linear"), (dusk + 1.2, "opacity:0", "ease-in-out"), (dusk + 2.6, "opacity:1", "linear"), (dawn + .9, "opacity:1", "ease-in-out"), (dawn + 2.1, "opacity:0", "linear")],
                                                                  f'<path d="{room(low)}" fill="url(#dim)"/>', ' opacity="0"') + f'<ellipse cx="{CX}" cy="{edge + 7}" rx="{(right - left) // 2 - 4}" ry="15" fill="#1d0f12" opacity=".32"/>' + more.get("wall", "") + shape.motto(tl, dusk, dawn))
    back = (f'<rect x="{L - 5}" y="{TOP - 5}" width="{R - L + 10}" height="{HINGE - TOP + 5}" fill="{RED}"/><rect x="{L - 5}" y="{TOP - 5}" width="{R - L + 10}" height="1" fill="#d0705f"/>'
            f'<rect x="{L - 2}" y="{TOP - 2}" width="{R - L + 4}" height="{HINGE - TOP + 2}" fill="{SHADE}"/>')
    block = quad(HINGE, edge + 11, RED, 4) + quad(edge, edge + 8, SHADE) + "".join(quad(edge + k, edge + k + 1, "#b9a27c") for k in (2, 4, 6))
    each = (right - left) / len(CONTACTS)
    tails = "".join(ribbon(round(left + (i + .5) * each, 1) if left else i * 96 + 48, shape.tails, low + 2, cloth(color), shape.ribbon) for i, (_, _, color, _) in enumerate(CONTACTS))
    place = lambda where, body: body if where == (0, 0, 1) else f'<g transform="translate({where[0]:g} {where[1]:g}) scale({where[2]:g})">{body}</g>'
    roofs = more.get("roofs", {})
    city = skyline(blocks, "d", roofs.get("d", {}), mood.drawn) + more.get("beat", str)(skyline(blocks, "n", roofs.get("n", {})) + glow + more.get("lit", ""))
    whole = more.get("book", str)                                      # what the season does to the book as a whole, and to whatever is fastened to it
    crew = place(shape.crew, f'<g class="crew"><g class="nod">{cheer}</g></g>')
    scene = (desk + air.window + more.get("behind", "") + tails + ("" if shape.fastened else tabs) + whole((tabs if shape.fastened else "") + f'<g class="stand">{back}<g class="t under" opacity="0">{upright(shape, starry, "n", more.get("night", {}), air)}</g>{day_sky}</g>' + block + flat(shape, sunny, days, weeks, s, year, active, floor.get("day", ""), mood.lower) + night_ground
             + more.get("ground", "") + air.behind + city + more.get("near", "") + air.front + more.get("sign", "") + flags + visitor + (f'<g clip-path="url(#page)">{more["air"]}</g>' if "air" in more else "") + f'<g class="cover">{cover(shape, days)}</g>' + (crew if shape.fastened else "")) + ("" if shape.fastened else crew) + place(shape.flags, bunting(turned, more.get("gone")) + more.get("rope", "")))

    grad = lambda i, *stops: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else "") + "/>" for o, c, *a in stops) + "</linearGradient>"
    glow_ = lambda i, c, a, more="": f'<radialGradient id="{i}"{more}><stop offset="0" stop-color="{c}" stop-opacity="{a}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    defs = (grad("wall", (0, "#1d3d42"), (1, "#33605b")) + grad("desk", (0, "#8f6041"), (1, "#6a4431")) + grad("dsky", *zip((0, .5, .85), sunny["sky"])) + grad("nsky", *zip((0, .5, .9), starry["sky"]))
            + grad("fold", (0, "#3a1f2c", .28), (1, "#3a1f2c", 0)) + grad("ufo", (0, "#c9ffe2", .62), (1, "#b9ffd8", .1)) + grad("dim", (0, "#0a0c1e", .62), (.8, "#0a0c1e", .5), (1, "#0a0c1e", 0))
            + glow_("city", "#ff9f7d", .62) + glow_("dmist", *sunny["mist"]) + glow_("nmist", *starry["mist"]) + glow_("lamp", "#e6f0b8", .17, ' cx=".16" cy="0" r=".8"')
            + more.get("defs", "") + air.defs + f'<clipPath id="page"><path d="{room(low + 2)}"/></clipPath>')
    pct = lambda t: f"{t / loop * 100:.2f}%"
    swing = lambda name, a, b, r: f".{name}{{animation-name:{name}}}@keyframes {name}{{0%,{pct(a)}{{transform:rotate({-r}deg)}}{pct(b)}{{transform:rotate({r}deg)}}{pct(b + .02)},100%{{transform:rotate({-r}deg)}}}}"
    css = (f".t{{animation-duration:{loop}s;animation-iteration-count:infinite;animation-timing-function:linear;animation-fill-mode:both;animation-delay:{LEAD}s}}"
           f".pop{{animation-duration:{loop}s;animation-iteration-count:infinite;animation-timing-function:linear;animation-fill-mode:both}}" + springs(when) + inks(sunny, starry)
           + f".dm{{animation-name:dm}}@keyframes dm{{0%,{pct(1.2)}{{opacity:0}}{pct(2.2)},{pct(dusk - .3)}{{opacity:1}}{pct(dusk)},100%{{opacity:0}}}}"
           + (f".nm{{opacity:0;animation-name:nm}}@keyframes nm{{0%,{pct(nightfall + 1.3)}{{opacity:0}}{pct(nightfall + 2)},{pct(when.lights)}{{opacity:1}}{pct(when.lights + 13 * LIT)},100%{{opacity:0}}}}" if mood.off else
              f".nm{{opacity:0;animation-name:nm}}@keyframes nm{{0%,{pct(nightfall + 1.3)}{{opacity:0}}{pct(when.lights)}{{opacity:.3}}{pct(when.lights + 13 * LIT + .6)},{pct(dawn - .4)}{{opacity:1}}{pct(dawn)},100%{{opacity:0}}}}")
           + f".under{{animation-name:under}}@keyframes under{{0%,{pct(dusk + 1.2)}{{opacity:0}}{pct(dusk + 1.22)},{pct(dawn + 2.14)}{{opacity:1}}{pct(dawn + 2.16)},100%{{opacity:0}}}}"      # nothing of the night beside the page of the day
           + swing("darc", 0, dusk + 1.76, 32) + swing("narc", dusk, dawn + 2.12, 30)
           # the opening: the cover lifts to the fold, the far page rises from there, the tabs slide out
           + ".cover{opacity:0;transform-origin:0 " + f"{HINGE}px;animation:cover 1.25s linear}}@keyframes cover{{0%,52%{{opacity:1;transform:scaleY(1);animation-timing-function:ease-in}}99%{{opacity:1;transform:scaleY(0)}}100%{{opacity:0;transform:scaleY(0)}}}}"
           + f".stand{{transform-origin:0 {HINGE}px;animation:stand .6s cubic-bezier(.2,.9,.35,1.12) 1.22s both}}@keyframes stand{{from{{transform:scaleY(0)}}}}"
           + f".tab{{animation:tab .5s cubic-bezier(.2,.9,.3,1.2) both}}@keyframes tab{{0%{{opacity:0;transform:translate{way}(var(--x))}}30%{{opacity:1}}}}"
           + ".crew{transform-origin:0 84px;animation:crew .5s cubic-bezier(.2,.9,.3,1.3) 2.5s both}@keyframes crew{from{transform:scaleY(0)}}"
           + ".nod{animation:nod 4s step-end infinite}@keyframes nod{0%{transform:translateY(0)}50%{transform:translateY(1px)}}"
           + ".wave{animation:wave 5s ease-in-out infinite}@keyframes wave{0%,100%{transform:rotate(-2.2deg)}50%{transform:rotate(2.2deg)}}"
           + ".sway{animation:sway 7s ease-in-out infinite}@keyframes sway{0%,100%{transform:translateX(-2px)}50%{transform:translateX(2px)}}"
           + ".f1,.f2{animation:flag 1s step-end infinite}.f2{opacity:0;animation-delay:-.5s}@keyframes flag{0%{opacity:1}50%,100%{opacity:0}}" + more.get("css", "") + air.css + "".join(tl.css))
    return bake(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{(right - left) * 2}" height="{(low - top) * 2}" viewBox="{left} {top} {right - left} {low - top}" role="img" aria-labelledby="t">
<title id="t">{html.escape(s["name"])}: a pop-up book with a city built from a year of contributions</title>
<style>{unseen(css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.late,.night{{display:none}}.on{{opacity:1}}}}
</style>
<defs>{defs}</defs>
{scene}
</svg>
''')


# ─────────────────────────────── the ribbons ──────────────────────────
def build_ribbon(i, name, color, icon, shape=WIDE):
    """One fifth of the desk's front, with a bookmark that carries a link."""
    (h, end, (high, big), (y, size)), last = shape.slip, len(CONTACTS) - 1
    w = (shape.right - shape.left) / len(CONTACTS)
    w, x = int(w) if w == int(w) else w, w / 2
    x = int(x) if x == int(x) else x
    left = f"V{h - 5}a5 5 0 0 0 5 5" if i == 0 else f"H-2V{h}"
    right = f"H{w - 5}a5 5 0 0 0 5 -5V-2" if i == last else f"H{w + 2}V-2"
    a, color = shape.ribbon, cloth(color)
    hang = (f'<path fill="{color}" d="M{x - a} 3H{x + a}V{end}L{x} {end - 8}L{x - a} {end}z"/><path fill="#1d0f12" opacity=".12" d="M{x - a} 3H{x + a}V{end}L{x} {end - 8}L{x - a} {end}z"/>'
            + "".join(f'<path fill="{mix(color, "#3a1f2c" if light(color) else "#ffffff", .22)}" d="M{b} 3h1V{end - 7}h-1z"/>' for b in (x - a + 2, x + a - 3))
            + (at(x - 8, high, icon) if big == 1 else f'<g transform="translate({x - 8 * big:g} {high}) scale({big})">{icon}</g>') + fine(name, x, y, "#3a2f4c" if light(color) else "#fff8e6", size, "middle"))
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


def alt_text(cal, s, season="", today=None):
    """Everything on the page in words."""
    total, top, most, active = summary([(datetime.date.fromisoformat(d), n) for d, n in cal["days"]])
    busiest = f", busiest day {top:%B} {top.day} with {most}" if most else ""
    return ("A pop-up book in pixel art: it opens by itself and a paper city folds up out of the page, one building per day of my last year of contributions, "
            f"then the page turns and the same city lights up at night. {total:,} contributions over {active} active days in the past year{busiest}. {totals(s)} "
            "The tabs on its sides are my stack: VS Code, Git, HTML5, CSS3, Bootstrap, Tailwind, JavaScript, Redux, React, Node.js, TypeScript, Next.js, NestJS. "
            + seasons.DRESS[season].words + weather.words(today)
            + " / ".join(" ".join(lines) for lines in QUOTES))


def main():
    cal = json.loads((ROOT / "tools/city/data/calendar.json").read_text())
    stats = json.loads((ROOT / "tools/stats/data/stats.json").read_text())
    date = (datetime.datetime.now(datetime.timezone.utc) + seasons.HANOI).date()
    season, today = seasons.season(date), weather.today(date)
    for shape in (WIDE, TALL):
        out = SVG / f"popup{shape.name}.svg"
        out.write_text(build_popup(cal, stats, season, shape, today))
        print(f"wrote svg/{out.name}{season and ' for ' + season}{f' with {today[0]}' if today else ''}: {out.stat().st_size / 1024:.0f} KB")
        for i, (slug, *rest) in enumerate(CONTACTS):
            (SVG / f"ribbon-{slug}{shape.name}.svg").write_text(build_ribbon(i, *rest, shape))

    # keep the README alt text in step with today's numbers, for screen readers
    alt = html.escape(alt_text(cal, stats, season, today), quote=True)
    page, n = re.subn(r'(<img src="\./svg/popup\.svg"[^>]*?alt=")[^"]*(")', lambda m: m.group(1) + alt + m.group(2), README.read_text())
    if n:
        README.write_text(page)
        print("README alt text updated")


if __name__ == "__main__":
    main()
