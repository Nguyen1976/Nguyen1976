"""Today's weather in Hanoi, on top of whatever season the book is in.

A small window in the wall behind the book looks out over the roofs of Hanoi, and the sky that is seen there is also in the book:
clouds hang over the paper city, mist creeps through it, or it rains, though only between the pages, so that the numbers stay dry.
Every morning tools/weather/fetch.py finds out what it is like. If it could not, there is no window, and the book is as it always was.
"""
import json
import math
import pathlib
import sys
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from pixel import _rng  # noqa: E402
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403

SKIES = {"clear": "the sky is clear", "clouds": "it is cloudy", "fog": "it is foggy", "drizzle": "it drizzles", "rain": "it rains", "thunder": "there is a thunderstorm"}
CLOUDS, WET = 92, 302                          # from where the rain falls, which is under the quote, and the front edge of the ground that the city stands on

# what the sky is like, by day and by night: its two colours in the window, the sheets of clouds over the city, and the colour that lies over the page and how much of it
DAY = {"clear": (("#7cc6e2", "#c9ebe6"), (), None), "clouds": (("#a9c0cb", "#d3dfe0"), ("#e9eeec", "#d6dfe1"), ("#8fa3b0", .14)), "fog": (("#c3cccb", "#dfe3dd"), ("#eceeea",), ("#eff0e8", .34)),
       "drizzle": (("#9fb4bf", "#c4d2d5"), ("#dfe6e6", "#c9d4d8"), ("#8499a8", .2)), "rain": (("#7f98a7", "#a8bcc5"), ("#ccd6da", "#b7c4cb"), ("#6d8496", .28)), "thunder": (("#5d7385", "#8799a6"), ("#b9c4cb", "#a9b6be"), ("#4f657a", .34))}
DARK = {"clear": (("#111a3d", "#2a3566"), (), None), "clouds": (("#1a2240", "#323c5f"), ("#353a5e", "#2a2e50"), ("#1b2140", .16)), "fog": (("#2c344c", "#4a526b"), ("#41476a",), ("#7c86ab", .2)),
        "drizzle": (("#1b2440", "#333e5c"), ("#32385a", "#272c4b"), ("#1a2140", .2)), "rain": (("#161d36", "#2b3550"), ("#2b304e", "#212542"), ("#141a33", .28)), "thunder": (("#12172c", "#252c44"), ("#262a45", "#1c2039"), ("#10152b", .34))}
# the sheets of streaks: how many, how long, how many seconds for one fall, and how clear
FALLS = {"drizzle": (("mizzle", 96, 4, 1.3, .5),), "rain": (("near", 64, 10, .64, .62), ("far", 52, 6, .9, .42)), "thunder": (("near", 82, 11, .55, .66), ("far", 60, 7, .82, .44))}

TOWER = ["....#....", "...###...", "..#####..", "..#.#.#..", ".#######.", ".##.#.##.", ".##.#.##.", "#########"]     # the one on its island in the Lake of the Returned Sword


def today(date):
    """What fetch.py has found out about this day, as (sky, lowest and highest temperature), or None."""
    try:
        found = json.loads((ROOT / "tools/weather/data/today.json").read_text())
        sky, low, high = found["sky"], int(found["low"]), int(found["high"])
        return (sky, low, high) if found["date"] == date.isoformat() and sky in SKIES and -9 <= low <= high <= 60 else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def words(weather):
    """The same for somebody who cannot see it."""
    if not weather:
        return ""
    sky, low, high = weather
    return f"A small window behind the book shows the real weather of the day, and the paper city has it too: in Hanoi {SKIES[sky]}, {f'{low} to ' if low < high else ''}{high} °C. "


# ─────────────────────────────── the window ───────────────────────────
def puff(*puffs):
    """A small cloud with a flat bottom, as pixels around its middle."""
    return {(x, y) for a, b, rx, ry in puffs for x, y in disc(a, b, rx, ry) if y < 3}


def outlook(name, sky, x, y, w, low, far, roofs):
    """What is seen through the glass by day or by night: the sky over the `roofs`, which begin at about the height `far`."""
    (top, near), sheets, _ = (DAY if name == "d" else DARK)[sky]
    right, mid, out = x + w, x + w / 2, ""
    for i in range(5):                                                 # the sky, in strips that get lighter toward the roofs
        a, b = y + (low - y - 8) * i // 5, low if i == 4 else y + (low - y - 8) * (i + 1) // 5
        out += f'<path fill="{mix(top, near, i / 4)}" d="M{x} {a}H{right}V{b}H{x}z"/>'
    grey = sheets or ("#ffffff",)
    if sky in ("clear", "clouds"):
        if name == "d":
            rays = {(round(6 * math.cos(a) - .01), round(6 * math.sin(a) - .01)) for a in (math.tau * k / 8 for k in range(8))}
            body = draw(paint({c: "#ffe7a0" for c in rays}, disc(.5, .5, 4), "#ffd65a"))
        else:
            body = draw({c: "#ffedc4" for c in disc(.5, .5, 4.2) - disc(2.6, -1, 3.8)})
        out += at(right - 9, y + 7, body)
    if sky != "clear":
        big, small = puff((-5, 1, 5, 4), (1, -1, 5.5, 5), (7, 1.5, 4.5, 3.6)), puff((-3, 1.5, 4, 3), (2, .5, 4, 3.6))
        out += "".join(f'<g class="aloft{i}">{at(a, b, draw({c: mix(grey[0], "#ffffff" if name == "d" else "#8088b0", .35 - .2 * (i % 2)) for c in cells}))}</g>' for i, (cells, a, b) in enumerate(((big, right - 13, y + 11), (small, x + 7, y + 6)) if sky == "clouds" else ((big, right - 9, y + 3), (big, x + 9, y + 4), (small, mid, y + 2))))
    if sky in FALLS:
        rnd, tall, size = _rng("pane"), low - y, 2 if sky == "drizzle" else 4
        drops = [(x + int(next(rnd) * (w + 4)), y + int(next(rnd) * tall)) for _ in range(w * tall // 30)]
        out += f'<path class="shower" style="--x:-4px;--y:{tall}px;animation-duration:{1.1 if size == 2 else .6}s" fill="{"#f2f8fb" if name == "d" else "#a9bddd"}" opacity=".75" d="{"".join(f"M{a + c} {b + d}h1v{size}h-1z" for a, b in drops for c, d in ((0, 0), (4, -tall)))}"/>'
    if sky == "thunder":
        out += f'<path class="bolt" fill="#fff6b8" opacity="0" d="M{mid + 4:g} {y + 8}h3l-2 4h3l-6 8l1.500-6h-2.500z"/>'
    out += f'<path fill="{"#3c6070" if name == "d" else "#1a2342"}" d="{area(roofs[0])}"/>' + (f'<path fill="#ffd98a" d="{area(roofs[1])}"/>' if name == "n" else "")
    if sky == "fog":
        out += "".join(f'<path class="aloft{i % 2}" fill="{"#eef0ea" if name == "d" else "#7f8aac"}" opacity=".{(45, 6, 7)[i]}" d="M{x + a} {far + b}h{c}v{h}h-{c}z"/>' for i, (a, b, c, h) in enumerate(((3, -5, w - 12, 2), (-8, -2, w + 4, 2), (-4, 1, w + 12, 2))))
    return out


def window(weather, shape, tl, when):
    """The window in the wall, with the temperature written on the roofs."""
    sky, cold, warm = weather
    x, y, w, h, k = shape.window
    left, top, right, low = x + 2, y + 2, x + w - 2, y + h - 4         # the glass
    write = low - 1 - math.ceil(7 * k)                                 # where the temperature is written
    name, digits = (fine_width("HANOI") * min(k, 1.25), 7 * min(k, 1.25)), f"{cold}-{warm}" if cold < warm else f"{warm}"
    far, rnd, roofs = write - math.ceil(name[1]) - 3, _rng("hanoi"), set()
    a = left
    while a < right:                                                   # narrow houses side by side, and the tower over them
        wide, high = 3 + int(next(rnd) * 3), int(next(rnd) * 4)
        roofs |= {(b, c) for b in range(a, min(a + wide, right)) for c in range(far - high, low)}
        a += wide
    tower = {(left + w // 2 - 11 + a, far - 8 + b) for b, row in enumerate(TOWER) for a, c in enumerate(row) if c == "#"}
    panes = {c for c in roofs if c[1] < far + 1 and (c[0] * 5 + c[1] * 3) % 7 == 0 and (c[0], c[1] - 1) in roofs}
    roofs = roofs | tower, panes - tower
    frame = lambda wood, light_: (f'<path fill="{wood}" fill-rule="evenodd" d="M{x} {y}H{x + w}V{y + h - 2}H{x}zM{left} {top}V{low}H{right}V{top}z"/><path fill="{light_}" d="M{x} {y}h{w}v1h-{w}zM{x - 1} {y + h - 2}h{w + 2}v1h-{w + 2}z"/>'
                                  f'<path fill="{mix(wood, "#000000", .3)}" d="M{x - 1} {y + h - 1}h{w + 2}v1h-{w + 2}zM{left} {top}h{w - 4}v1h-{w - 4}z"/>')
    side = lambda name_, wood, light_: f'<g clip-path="url(#pane)">{outlook(name_, sky, left, top, w - 4, low, far, roofs)}</g>' + frame(wood, light_)
    dark = tl.add([(0, "opacity:0", "linear"), (when.dusk + 1.2, "opacity:0", "ease-in-out"), (when.dusk + 2.6, "opacity:1", "linear"), (when.dawn + .9, "opacity:1", "ease-in-out"), (when.dawn + 2.1, "opacity:0", "linear")], side("n", "#4a3330", "#6b4a3e"), ' opacity="0"')
    hue, wide = "#ffc79a" if warm >= 36 else "#a9dcff" if cold <= 12 else "#fff3d4", (fine_width(digits) + 4) * k
    mid = (left + right) / 2
    label = (fine("HANOI", mid - name[0] / 2, write - 1 - math.ceil(name[1]), "#d8e4dc", min(k, 1.25)) + fine(digits, mid - wide / 2, write, hue, k)
             + f'<path fill="{hue}" transform="translate({round(mid - wide / 2) + (fine_width(digits) + 1) * k:g} {write}) scale({k})" d="M1 0h1v1h-1zM0 1h1v1h-1zM2 1h1v1h-1zM1 2h1v1h-1z"/>')
    return f'<path fill="#0d1f24" opacity=".3" d="M{x + 2} {y + 2}h{w}v{h}h-{w}z"/>' + side("d", "#8a5a3e", "#b88459") + dark + label, f'<clipPath id="pane"><path d="M{left} {top}H{right}V{low}H{left}z"/></clipPath>'


# ─────────────────────────────── in the book ──────────────────────────
def bank(name, sheets, edge):
    """Clouds of paper along the upper edge of the page, behind everything that hangs there. `edge` is the colour that their lower edges go towards."""
    out, rnd = "", _rng("bank")
    for i, color in enumerate(sheets):
        low, x, cells = (103, 88)[i], L - 16, set()
        while x < R + 16:
            wide = 16 + 12 * next(rnd)
            cells |= disc(x, low - 9 * next(rnd), wide, 10 + 5 * next(rnd))
            x += wide * 1.2
        cells = {c for c in cells if c[1] >= TOP} | {(a, b) for a in range(L - 16, R + 16) for b in range(TOP, low - 8)}
        rim = {(a, b) for a, b in cells if (a, b + 2) not in cells}
        night = name == "n"
        out += (f'<g class="overcast{i}"><path fill="{"#0a0f24" if night else "#31566b"}" opacity=".13" d="{area({(a, b + 3) for a, b in rim} - cells)}"/><path fill="{color}" d="{area(cells - rim)}"/>'
                f'<path fill="{mix(color, edge, .22)}" d="{area(rim)}"/></g>')
    return f'<g clip-path="url(#above)">{out}</g>' if out else ""


def rain(name, n, size, secs, faint):
    """A sheet of streaks, drawn twice, that slides down by its own height and a little to the left."""
    rnd, tall, aside = _rng(name), WET - CLOUDS + 12, 34
    spots = [(L - OUT + int(next(rnd) * (R - L + 2 * OUT + aside)), CLOUDS + int(next(rnd) * tall)) for _ in range(n)]
    half = size // 2
    d = "".join(f"M{x + a} {y + b}h1v{half}h-1zM{x + a - 1} {y + b + half}h1v{half}h-1z" for x, y in spots for a, b in ((0, 0), (aside, -tall)))
    return f'<path class="shower" style="--x:{-aside}px;--y:{tall}px;animation-duration:{secs}s" opacity="{faint}" d="{d}"/>'


def storm(tl, when, full, sign, strikes):
    """Lightning behind the city: when it strikes, the whole sky is bright for a moment."""
    hits = [when.hops + 2.3 + 4.9 * k for k in range(9) if "d" in strikes and when.hops + 3 + 4.9 * k < when.dusk] + [when.lights + 1.2 + 5.3 * k for k in range(9) if "n" in strikes and when.lights + 2 + 5.3 * k < min(when.dawn, full + 4)]
    x1, _, x2, _ = sign or (0, 0, 0, 0)
    rnd, places = _rng("bolt"), [x for x in (118, 352, 226, 160, 300, 392) if not x1 - 16 < x < x2 + 16]
    sheet = [(0, "opacity:0", "linear")]
    for t in hits:
        sheet += [(t, "opacity:0", "linear"), (t + .05, "opacity:.62", "linear"), (t + .15, "opacity:.16", "linear"), (t + .21, "opacity:.42", "linear"), (t + .8, "opacity:0", "linear")]
    out = tl.add(sheet, f'<path fill="#eaf1ff" d="M{L} {TOP}H{R}V{HINGE}H{L}z"/>', ' opacity="0"')
    for i, x in enumerate(places[:3]):
        cells, a, b, twig = set(), x, 84, None
        while b < 214:
            c, d = a + round(16 * next(rnd) - 8), b + 9 + round(9 * next(rnd))
            cells |= {(p + q, r) for p, r in line((a, b), (c, d)) for q in (0, 1)}
            if twig is None and b > 120:
                twig = c + (9 if i % 2 else -9), d + 14
                cells |= line((c, d), twig) | line(twig, (twig[0] + (5 if i % 2 else -5), twig[1] + 12))
            a, b = c, d
        out += tl.show([(t, t + .12) for t in hits[i::3]] + [(t + .19, t + .3) for t in hits[i::3]], f'<path fill="#fffdf0" d="{area({c for c in cells if c[1] < HINGE})}"/>')
    return out


def layers(weather, b, mood):
    """Everything the weather adds to the picture, by the place where it goes. The season, `mood`, says when there may be rain and lightning, and what the clouds are made of."""
    out = types.SimpleNamespace(window="", bank={"d": "", "n": ""}, veil={"d": "", "n": ""}, behind="", front="", defs="", css="")
    if not weather:
        return out
    sky, tl, when = weather[0], b.tl, b.when
    out.window, out.defs = window(weather, b.shape, tl, when)
    half = b.shape.half(WET)
    out.defs += f'<clipPath id="above"><path d="M{L} {TOP}H{R}V{HINGE}H{L}z"/></clipPath><clipPath id="wet"><path d="M{L} {CLOUDS}H{R}V{HINGE}L{R + half:.1f} {WET}H{L - half:.1f}L{L} {HINGE}z"/></clipPath>'
    out.css = (".shower{animation:shower linear infinite}@keyframes shower{to{transform:translate(var(--x),var(--y))}}"
               ".aloft0,.aloft1,.aloft2{animation:aloft 9s ease-in-out infinite alternate}.aloft1{animation-duration:13s;animation-direction:alternate-reverse}.aloft2{animation-duration:11s}@keyframes aloft{from{transform:translateX(-3px)}to{transform:translateX(3px)}}"
               ".overcast0,.overcast1{animation:overcast 17s ease-in-out infinite alternate}.overcast1{animation-duration:23s;animation-direction:alternate-reverse}@keyframes overcast{from{transform:translateX(-9px)}to{transform:translateX(9px)}}")
    tinted = lambda name, color: mix(color, mood.tint[name][0], .8) if name in mood.tint else color
    other = lambda name, k, usual: mood.tint[name][k] if name in mood.tint else usual
    for name, pal in (("d", DAY), ("n", DARK)):
        _, sheets, veil = pal[sky]
        out.bank[name] = bank(name, [tinted(name, color) for color in sheets], other(name, 1, "#55788e" if name == "d" else "#6a72a0"))
        if veil:
            out.defs += f'<linearGradient id="{name}veil" gradientUnits="userSpaceOnUse" x1="0" y1="{CLOUDS - 8}" x2="0" y2="{CLOUDS + 26}"><stop offset="0" stop-color="{tinted(name, veil[0])}" stop-opacity="0"/><stop offset="1" stop-color="{tinted(name, veil[0])}" stop-opacity="{veil[1]}"/></linearGradient>'
            out.veil[name] = f'<path fill="url(#{name}veil)" d="M{L} {CLOUDS - 8}H{R}V{HINGE}H{L}z"/>'
    # between the page that stands up and the sign on the busiest day: whatever falls or creeps there, as long as the page is not turning
    spans = {"d": (1, when.dusk - .1), "n": (when.nightfall + .2, when.dawn + .1)}
    shown = lambda name, body: tl.add([(0, "opacity:0", "linear"), (spans[name][0], "opacity:0", "linear"), (spans[name][0] + .9, "opacity:1", "linear"), (spans[name][1] - .5, "opacity:1", "linear"), (spans[name][1], "opacity:0", "linear")], body, ' opacity="0"')
    body = ""
    if sky in FALLS:
        for name, color in (("d", "#6f9ab6"), ("n", "#b9d2f2")):
            if name in mood.wet:
                body += shown(name, f'<g fill="{color}">{"".join(rain(*sheet) for sheet in FALLS[sky])}</g>')
    elif sky == "fog":
        for name, color in (("d", "#fbfaf2"), ("n", "#a3aed0")):
            out.defs += light(f"{name}haze", other(name, 2, color), .85 if name == "d" else .6)
            body += shown(name, "".join(f'<ellipse class="mist{i % 2}" cx="{CX + (-46, 52, -30, 38, 0)[i]}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{name}haze)"/>' for i, (y, rx, ry) in enumerate(((172, 150, 20), (204, 190, 19), (236, 170, 18), (264, 210, 17), (290, 190, 13)))))
        out.css += ".mist0,.mist1{animation:mist 21s ease-in-out infinite alternate}.mist1{animation-duration:27s;animation-direction:alternate-reverse}@keyframes mist{from{transform:translateX(-44px)}to{transform:translateX(44px)}}"
    elif sky == "clouds":
        out.defs += light("shade", "#22304a", .34)
        body += shown("d", f'<g class="shadow"><ellipse cx="-60" cy="262" rx="120" ry="40" fill="url(#shade)"/><ellipse cx="{CX + 60}" cy="250" rx="96" ry="34" fill="url(#shade)"/></g>')
        out.css += f".shadow{{animation:shadow 19s linear infinite}}@keyframes shadow{{from{{transform:translateX(-{CX}px)}}to{{transform:translateX({W}px)}}}}"
    if body:
        out.front = f'<g clip-path="url(#wet)">{body}</g>'
    if sky == "thunder":
        out.behind = storm(tl, when, b.full, b.keep_off, mood.bolts)
        out.css += ".bolt{animation:bolt 5.3s linear 2.2s infinite}@keyframes bolt{0%,3%{opacity:1}3.1%,4.5%{opacity:0}4.6%,7%{opacity:1}7.1%,100%{opacity:0}}"
    return out
