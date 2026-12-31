"""Renders svg/github-stats.svg from data/stats.json and refreshes its README alt text.

A role-playing-game status screen: profile totals as a menu on the left, and total
contributions plus streaks as three item cards on the right. Run fetch.py first.
"""
import datetime
import html
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403

DATA = pathlib.Path(__file__).resolve().parent / "data"
OUT = ROOT / "svg" / "github-stats.svg"
W, H = 480, 118
TOP, TALL = 14, 90

ICONS = {
    "star": (GOLD, ["...#...", "...#...", "#######", ".#####.", "..###..", ".##.##.", ".#...#."]),
    "commit": ("#7dcfff", [".......", "..###..", "..#.#..", "###.###", "..#.#..", "..###..", "......."]),
    "pr": ("#9ece6a", ["##..#..", "##.##..", "#...##.", "#....#.", "#....#.", "##..###", "##..###"]),
    "issue": ("#ff7a8a", ["..###..", ".#...#.", "#.....#", "#..#..#", "#.....#", ".#...#.", "..###.."]),
    "repo": ("#bb9af7", [".######", "#.....#", "#.....#", "#######", "#.....#", "###.###", "..#.#.."]),
}
FLAMES = [["......R.....", ".....RR.....", "....RRR..R..", "..R.RRRR.R..", "..RRROORRR..", ".RRROOORRRR.", ".RROOYOOORR.",
           "RRROYYYOORRR", "RROOYYYYOORR", "RROYYWWYYORR", ".ROYYWWYYOR.", ".RROYWWYORR.", "..RROOOORR.."],
          [".....R......", "....RR...R..", "..R.RRR.RR..", "..RRRRR.R...", ".RRROORRRR..", ".RROOOORRRR.", "RRROYOOORRR.",
           "RROOYYYOORRR", "RROYYYYYOORR", "RROYYWWYYORR", ".ROYYWWYYOR.", ".RROYWWYORR.", "..RROOOORR.."],
          [".......R....", "..R...RR....", "..RR.RRR....", "...RRRRRR.R.", "..RRROORRRR.", ".RRROOOORRR.", ".RROOOYORRRR",
           "RRROYYYYORRR", "RROOYYYYOORR", "RROYYWWYYORR", ".ROYYWWYYOR.", ".RROYWWYORR.", "..RROOOORR.."]]
FLAME_COLORS = {"R": "#ff5a4a", "O": "#ff9e4a", "Y": "#ffd75e", "W": "#fff6cf"}
TROPHY = ["..GGGGGGGG..", "GGGLGGGGDGGG", "G.GLGGGGDG.G", "G.GLGGGGDG.G", "GGGLGGGGDGGG", "..GLGGGGDG..", "...GGGGGD...",
          "....GGGD....", ".....GD.....", ".....GD.....", "...GGGGDD...", "...BBBBBB...", "..BBBBBBBB.."]
TROPHY_COLORS = {"G": GOLD, "L": "#fff3c4", "D": "#d08a2e", "B": "#6b4470"}
COINS = [["...GGGGGG...", "..GLLLLLGD..", ".GLGGGGGGGD.", "GLGGGDDGGGGD", "GLGGDGGLGGGD", "GLGGDGGGGGGD", "GLGGDGGGGGGD",
          "GLGGDGGLGGGD", "GLGGGDDGGGGD", ".GGGGGGGGGD.", "..GGGGGGGD..", "...DDDDDD..."],
         ["....GGGG....", "...GLLGGD...", "...GLGGGD...", "..GLGGDGGD..", "..GLGDGGGD..", "..GLGDGGGD..", "..GLGDGGGD..",
          "..GLGDGGGD..", "..GLGGDGGD..", "...GGGGGD...", "...GGGGGD...", "....DDDD...."],
         [".....GG.....", ".....LD.....", ".....LD.....", ".....LD.....", ".....LD.....", ".....LD.....", ".....LD.....",
          ".....LD.....", ".....LD.....", ".....LD.....", ".....LD.....", ".....DD....."]]


def day(iso, this_year):
    d = datetime.date.fromisoformat(iso)
    return f"{d:%b} {d.day}" + ("" if d.year == this_year else f" {d.year}")


def span(run, this_year):
    """A run of days as two short lines."""
    n, first, last = run
    if not n:
        return ["START", "TODAY!"]
    return [day(first, this_year) + (" -" if n > 1 and first[:4] == str(this_year) else ""), day(last, this_year) if n > 1 else "TODAY" if n == 1 else ""]


def alt_text(s):
    return (f"GitHub stats for {s['name']}: {s['contributions']:,} contributions, {s['commits']:,} commits, "
            f"{s['prs']:,} pull requests, {s['issues']:,} issues, {s['stars']:,} stars. "
            f"Current streak {s['current_streak'][0]} days, longest streak {s['longest_streak'][0]} days.")


def flip(frames, order, secs, colors):
    """A looping flip-book; `order` lists the frame shown in each beat."""
    out = ""
    for i, k in enumerate(order):
        out += (f'<g class="flip{len(order)}"{"" if i == 0 else " opacity=" + chr(34) + "0" + chr(34)} '
                f'style="animation-duration:{secs}s;animation-delay:{i * secs / len(order) - secs:.3f}s">{sprite(frames[k], colors, False)}</g>')
    return out


def build_card(s):
    year = datetime.date.fromisoformat(s["updated"]).year
    tl = Timeline()
    rows = [("star", "STARS", s["stars"]), ("commit", "COMMITS", s["commits"]), ("pr", "PULL REQUESTS", s["prs"]),
            ("issue", "ISSUES", s["issues"]), ("repo", "REPOS THIS YEAR", s["contributed_to"])]
    beat = 1.3
    tl.total = beat * len(rows)
    x, w, pitch = 12, 216, 15
    body = night(W, H, "stats") + panel(x, TOP, w, TALL, BOX, "#6f78b8", "PLAYER STATS", 14)
    spots = []
    for i, (icon, label, value) in enumerate(rows):
        y, on = TOP + 12 + i * pitch, [(i * beat, (i + 1) * beat)]
        spots.append((i * beat, f"transform:translateY({i * pitch}px)", "step-end"))
        color, art = ICONS[icon]
        amount = f"{value:,}"
        lx, rx = x + 33, x + w - 12
        a, b = lx + fine_width(label) + 5, rx - fine_width(amount) - 5
        dots = "".join(f"M{d} {y + 6}h1v1h-1z" for d in range(a + -a % 5, b, 5))
        hop = tl.add([(0, "transform:translateY(0)", "linear"), (i * beat, "transform:translateY(0)", "ease-out"),
                      (i * beat + .14, "transform:translateY(-3px)", "ease-in"), (i * beat + .3, "transform:translateY(0)", "linear")],
                     at(x + 19, y, glyph(art, color)))
        words = lambda c, v: fine(label, lx, y, c) + fine(amount, rx, y, v, 1, "end")
        body += (f'<path fill="#434b86" d="{dots}"/>' + hop
                 + tl.show([(0, on[0][0]), (on[0][1], tl.total)][i == 0:], words("#9aa5e0", "#dfe4ff"), 1) + tl.show(on, words(GOLD, GOLD)))
    cursor = f'<g class="nod">{at(x + 9, TOP + 13, glyph(["#..", "##.", "###", "##.", "#.."], GOLD))}</g>'
    body += tl.add(spots, cursor)

    cards = [("TOTAL", "#7dcfff", flip(COINS, [0, 1, 2, 1], 1.2, {"G": GOLD, "L": "#fff3c4", "D": "#d08a2e"}), s["contributions"],
              ["SINCE", day(s["first_day"], None)] if s["first_day"] else ["", ""]),
             ("STREAK", "#ff9e64", flip(FLAMES, [0, 1, 2], .45, FLAME_COLORS), s["current_streak"][0], span(s["current_streak"], year)),
             ("RECORD", "#bb9af7", sprite(TROPHY, TROPHY_COLORS, False)
              + f'<g class="glint"><path fill="{WHITE}" d="M9 -2h1v5h-1zM7 0h5v1h-5z"/></g>', s["longest_streak"][0], span(s["longest_streak"], year))]
    cw = 72
    for i, (name, edge, art, value, dates) in enumerate(cards):
        left = 240 + i * (cw + 6)
        cx = left + cw // 2
        body += panel(left, TOP, cw, TALL, BOX, mix(edge, BOX, .3), name) + at(cx - 6, TOP + 13, art)
        body += fine(f"{value:,}", cx, TOP + 36, "#eef0ff", 2, "middle")
        body += "".join(fine(line, cx, TOP + 60 + j * 11, "#7f8ac8", 1, "middle") for j, line in enumerate(dates))
    css = ("@keyframes flip3{0%{opacity:1}33.34%,100%{opacity:0}}@keyframes flip4{0%{opacity:1}25%,100%{opacity:0}}"
           ".flip3{animation:flip3 1s step-end infinite}.flip4{animation:flip4 1s step-end infinite}"
           "@keyframes nod{50%{transform:translateX(1px)}}.nod{animation:nod .6s step-end infinite}"
           "@keyframes glint{0%,70%,100%{opacity:0}75%,85%{opacity:1}}.glint{opacity:0;animation:glint 2.4s step-end infinite}"
           + "".join(tl.css))
    return svg(W, H, alt_text(s), css, body, tl.total)


def main():
    s = json.loads((DATA / "stats.json").read_text())
    OUT.write_text(build_card(s))
    print(f"wrote {OUT.relative_to(ROOT)}")

    # keep the README alt text in step with today's numbers, for screen readers
    alt = html.escape(alt_text(s), quote=True)
    text_, n = re.subn(r'(<img src="\./svg/github-stats\.svg"[^>]*?alt=")[^"]*(")',
                       lambda m: m.group(1) + alt + m.group(2), README.read_text())
    if n:
        README.write_text(text_)
        print("README alt text updated")


if __name__ == "__main__":
    main()
