"""Renders svg/contribution-city.svg from data/calendar.json and refreshes its README alt text.

A pixel-art city at night, one building per day of the last year: weeks run left to right,
weekdays run toward the viewer, and busier days are taller and brighter. Run fetch.py first.

The idea and the window/RNG approach come from https://github.com/georgekobaidze/georgekobaidze
(tools/profile/render.py), shared by its author with "feel free to fork it and build your own skyline".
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

DATA = pathlib.Path(__file__).resolve().parent / "data"
OUT = ROOT / "svg" / "contribution-city.svg"
W, H = 480, 196
ROOFS = ["#3f5aa8", "#5c86dc", "#86b4f5", "#b9a5f5"]     # activity level 1–4
WEEK, ROW_X, ROW_Y = 8, -3, 5              # one week to the right; one weekday toward the viewer
BACK = 116                                 # ground line of the back row
HMAX = 78                                  # tallest building
ROAD = 152

UFO = ["......CCC......", "....CCCCCCC....", "..MMMMMMMMMMM..", "MMYMMYMMMYMMYMM", "..DDDDDDDDDDD.."]
UFO_COLORS = {"C": "#a8f0ff", "M": "#c9cfe8", "Y": GOLD, "D": "#7a82a8"}
CAR = ["...CCCCC...", "..CGGCGGC..", "CCCCCCCCCCL", "CCCCCCCCCCC", ".KK.....KK."]
CAL = ["#.....#", "#######", "#.....#", "#.#.#.#", "#.....#", "#######"]


def _levels(counts):
    """GitHub-style quartile thresholds over the non-zero days."""
    nz = sorted(c for c in counts if c > 0)
    if not nz:
        return [1, 1, 1]
    q = lambda f: nz[min(len(nz) - 1, int(len(nz) * f))]
    return [q(.25), q(.5), q(.75)]


def summary(days):
    total = sum(n for _, n in days)
    busiest_d, busiest_n = max(days, key=lambda t: t[1]) if days else (None, 0)
    return total, busiest_d, busiest_n, sum(1 for _, n in days if n)


def city_alt(days):
    total, busiest_d, busiest_n, active = summary(days)
    text = (f"Contribution city: a pixel-art skyline with one building per day of the last year, "
            f"taller and brighter for busier days. {total:,} contributions over {active} active days")
    if busiest_n:
        text += f", busiest day {busiest_d:%B} {busiest_d.day} with {busiest_n}"
    return text + "."


def build_city(calendar, updated):
    days = [(datetime.date.fromisoformat(d), n) for d, n in calendar]
    total, busiest_d, busiest_n, active = summary(days)
    lv, rnd = _levels([n for _, n in days]), _rng(f"{updated}-{total}")
    start = days[0][0]
    weeks = (days[-1][0] - start).days // 7 + 1
    x0 = (W - weeks * WEEK - 6 * ROW_X) // 2                   # back row, centred with the slant
    tl = Timeline()
    tl.total = 16

    # ── sky ──
    moon = [(x, y) for x in range(-9, 10) for y in range(-9, 10) if x * x + y * y <= 86 and (x - 5) ** 2 + (y + 3) ** 2 > 62]
    far, x = [], 0
    while x < W:
        w, h = 12 + int(next(rnd) * 18), 12 + int(next(rnd) * 36)
        far.append(f"M{x} {BACK}v-{h}h{w}v{h}z")
        x += w
    scene = (night(W, BACK + 6, "city") + at(34, 38, f'<path fill="#fff3c4" d="{rects(moon)}"/>')
             + '<g class="meteor"><path fill="#fff" d="M0 0h2v1h-2zM2 -1h2v1h-2zM4 -2h2v1h-2z"/>'
               '<path fill="#a9c1ff" opacity=".6" d="M6 -3h2v1h-2zM8 -4h2v1h-2zM10 -5h2v1h-2z"/></g>'
             + f'<path fill="#3a4788" opacity=".3" d="{"".join(far)}"/>')

    # ── ground, road and month names ──
    scene += f'<rect y="{BACK - 3}" width="{W}" height="{H}" fill="#1d2146"/>'
    for j in range(7):
        scene += f'<rect x="{x0 + j * ROW_X - 3}" y="{BACK - 3 + j * ROW_Y}" width="{weeks * WEEK + 6}" height="{ROW_Y}" fill="#2b3160"/>'
    dashes = "".join(f"M{a} {ROAD + 5}h6v1h-6z" for a in range(3, W, 14))
    scene += (f'<rect y="{ROAD - 1}" width="{W}" height="1" fill="#5a639c"/><rect y="{ROAD}" width="{W}" height="11" fill="#14162c"/>'
              f'<path fill="{GOLD}" opacity=".55" d="{dashes}"/>')
    seen = set()
    for d, _ in days:
        week = (d - start).days // 7
        if d.day <= 7 and (d.year, d.month) not in seen and week < weeks - 1:
            seen.add((d.year, d.month))
            scene += fine(f"{d:%b}", x0 + 6 * ROW_X + week * WEEK, ROAD + 15, "#7480bd")

    # ── buildings, back row first ──
    lots, blocks, target = [], [], None
    for d, n in sorted(days, key=lambda t: ((t[0].weekday() + 1) % 7, t[0])):
        week, row = (d - start).days // 7, (d.weekday() + 1) % 7
        x, y = x0 + week * WEEK + row * ROW_X, BACK + row * ROW_Y
        if not n:
            lots.append(f"M{x} {y - 2}h5v2h-5z")
            continue
        h = 3 + round((HMAX - 3) * math.sqrt(n / busiest_n))
        level = sum(n > t for t in lv)
        best = (d, n) == (busiest_d, busiest_n)
        roof = GOLD if best else ROOFS[level]
        body = (f'<path fill="{mix(roof, BOX, .5)}" d="M{x} {y}v-{h}h4v{h}z"/>'
                f'<path fill="{mix(roof, BOX, .75)}" d="M{x + 4} {y}v-{h + 1}h1v-1h1v{h}h-1v1h-1z"/>'
                f'<path fill="{roof}" d="M{x} {y - h}v-1h1v-1h5v1h-1v1z"/>')
        lit = [(wx, wy) for wy in range(y - h + 2, y - 1, 3) for wx in (x + 1, x + 3) if next(rnd) < .3 + .13 * level]
        if lit:
            twinkle = f' class="win" style="animation-delay:-{next(rnd) * 6:.1f}s"' if next(rnd) < .4 else ""
            body += f'<path fill="#ffe3a6" opacity=".8"{twinkle} d="{rects(lit)}"/>'
        if best:
            target = (x + 2, y - h - 2)
            body += f'<path fill="{WHITE}" d="M{x + 2} {y - h - 2}v-6h1v6z"/><rect class="blink" x="{x + 1}" y="{y - h - 9}" width="3" height="2" fill="#ff5d73"/>'
        blocks.append(f'<g class="b" style="animation-delay:{.2 + week * .02:.2f}s,{2.5 + week * .045:.2f}s">{body}</g>')
    scene += f'<path fill="#232850" d="{"".join(lots)}"/>' + "".join(blocks)

    # ── street life ──
    cars = [("#ff7a8a", ROAD + 1, 11, 0, True), ("#7dcfff", ROAD + 1, 11, 6, True), ("#9ece6a", ROAD + 6, 8, 2, False), (GOLD, ROAD + 6, 8, 5.5, False)]
    drive = lambda color, left: sprite([r[::-1] for r in CAR] if left else CAR,
                                       {"C": color, "G": "#cfe9ff", "L": "#fff6cf", "K": "#05060c"}, False)
    traffic = [f'<g class="{"west" if left else "east"}" style="animation-duration:{s}s;animation-delay:-{ago}s">{at(0, y, drive(c, left))}</g>'
               for c, y, s, ago, left in cars]
    runner = f'<g class="f1">{pose("run1")}</g><g class="f2">{pose("run2")}</g>'
    jog = f'<g class="east" style="animation-duration:15s;animation-delay:-3s">{at(0, ROAD, runner)}</g>'
    scene += jog + "".join(traffic)

    # ── a visitor inspects the busiest day ──
    if target:
        tx, ty = target
        hover = f"transform:translate({tx - 7}px,{max(ty - 27, 3)}px)"
        gap = ty - 4 - max(ty - 27, 3)
        beam = "".join(f"M{7 - 2 - r // 3} {5 + r}h{5 + 2 * (r // 3)}v1h-{5 + 2 * (r // 3)}z" for r in range(gap))
        ship = tl.show([(5, 8.8)], f'<path fill="#b9ffd8" opacity=".45" d="{beam}"/>') + f'<g class="bob">{sprite(UFO, UFO_COLORS)}</g>'
        scene += tl.add([(0, "transform:translate(500px,2px)", "linear"), (3, "transform:translate(500px,2px)", "ease-out"),
                         (4.8, hover, "linear"), (9, hover, "ease-in"), (10.6, "transform:translate(-30px,-20px)", "linear")],
                        ship, ' transform="translate(500 2)"')
        right = tx > 150
        scene += tl.show([(5.2, 8.8)], fine(f"{busiest_d:%b} {busiest_d.day} +{busiest_n}", tx + (-14 if right else 14), max(ty - 27, 3),
                                            "#b9ffd8", 1, "end" if right else "start"))

    # ── status bar ──
    bar = H - 15
    items = [(sprite(COIN, COIN_COLORS, False), 5, f"{total:,} THIS YEAR"),
             (glyph(["...#...", "..###..", ".#####.", "#######", "..###..", "..###.."], "#ff7eb6"), 7,
              f"BEST {busiest_d:%b} {busiest_d.day} +{busiest_n}" if busiest_n else "BEST DAY AHEAD"),
             (glyph(CAL, "#7dcfff"), 7, f"{active} ACTIVE DAYS")]
    scene += f'<rect y="{bar}" width="{W}" height="15" fill="{BOX}"/><rect y="{bar}" width="{W}" height="1" fill="#434b86"/>'
    for i, (icon, iw, label) in enumerate(items):
        w = iw + 5 + fine_width(label)
        left = round([14, (W - w) / 2, W - 14 - w][i])
        scene += at(left, bar + 5, icon) + fine(label, left + iw + 5, bar + 5, "#c3caf0")
    scene += fine("CONTRIBUTION CITY", 14, 12, GOLD)

    css = ("@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
           "@keyframes surge{0%,9%,100%{transform:scaleY(1)}4%{transform:scaleY(1.35)}}"
           ".b{transform-box:fill-box;transform-origin:50% 100%;animation:rise .6s cubic-bezier(.2,.8,.2,1) both,surge 8s ease-in-out infinite}"
           "@keyframes win{0%,60%,100%{opacity:1}70%,90%{opacity:.15}}.win{animation:win 6s step-end infinite}"
           ".blink{animation:a 1s step-end infinite}"
           "@keyframes bob{50%{transform:translateY(1px)}}.bob{animation:bob .8s step-end infinite}"
           ".f1,.f2{animation:a .28s step-end infinite}.f2{animation-delay:-.14s}"
           f"@keyframes east{{from{{transform:translateX(-20px)}}to{{transform:translateX({W + 20}px)}}}}"
           f"@keyframes west{{from{{transform:translateX({W + 20}px)}}to{{transform:translateX(-20px)}}}}"
           ".east,.west{transform:translateX(-20px);animation:east 9s linear infinite}.west{animation-name:west}"
           "@keyframes meteor{0%,86%{transform:translate(250px,8px);opacity:0}87%{opacity:1}94%,100%{transform:translate(130px,68px);opacity:0}}"
           ".meteor{opacity:0;animation:meteor 7s linear infinite}" + "".join(tl.css))
    return svg(W, H, city_alt(days), css, scene, tl.total)


def main():
    cal = json.loads((DATA / "calendar.json").read_text())
    OUT.write_text(build_city(cal["days"], cal["updated"]))
    print(f"wrote {OUT.relative_to(ROOT)}")

    # keep the README alt text in step with today's numbers, for screen readers
    alt = html.escape(city_alt([(datetime.date.fromisoformat(d), n) for d, n in cal["days"]]), quote=True)
    s, n = re.subn(r'(<img src="\./svg/contribution-city\.svg"[^>]*?alt=")[^"]*(")',
                   lambda m: m.group(1) + alt + m.group(2), README.read_text())
    if n:
        README.write_text(s)
        print("README alt text updated")


if __name__ == "__main__":
    main()
