"""Renders svg/github-stats.svg from data/stats.json and refreshes its README alt text.

One card with the profile totals on the left and the streaks on the right, replacing the
hosted github-readme-stats and streak-stats images. Run fetch.py first.
"""
import datetime
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from city.render import BG, BORDER, FONT, ICON, ICONS, README, ROOT, TEXT, TITLE, e  # noqa: E402

DATA = pathlib.Path(__file__).resolve().parent / "data"
OUT = ROOT / "svg" / "github-stats.svg"
W, H = 960, 236                            # same width as the contribution city
COLS = (500, 680, 860)                     # centres of the three streak columns
CY, R = 100, 46                            # ring around the current streak

ICONS = {**ICONS,   # octicons, 16px
    "star": "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Zm0 2.445L6.615 5.5a.75.75 0 0 1-.564.41l-3.097.45 2.24 2.184a.75.75 0 0 1 .216.664l-.528 3.084 2.769-1.456a.75.75 0 0 1 .698 0l2.77 1.456-.53-3.084a.75.75 0 0 1 .216-.664l2.24-2.183-3.096-.45a.75.75 0 0 1-.564-.41L8 2.694Z",
    "pr": "M1.5 3.25a2.25 2.25 0 1 1 3 2.122v5.256a2.251 2.251 0 1 1-1.5 0V5.372A2.25 2.25 0 0 1 1.5 3.25Zm5.677-.177L9.573.677A.25.25 0 0 1 10 .854V2.5h1A2.5 2.5 0 0 1 13.5 5v5.628a2.251 2.251 0 1 1-1.5 0V5a1 1 0 0 0-1-1h-1v1.646a.25.25 0 0 1-.427.177L7.177 3.427a.25.25 0 0 1 0-.354ZM3.75 2.5a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5Zm0 9.5a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5Zm8.25.75a.75.75 0 1 0 1.5 0 .75.75 0 0 0-1.5 0Z",
    "issue": "M8 9.5a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3ZM8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM1.5 8a6.5 6.5 0 1 0 13 0 6.5 6.5 0 0 0-13 0Z",
    "repo": "M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z",
}


def day(iso, this_year):
    d = datetime.date.fromisoformat(iso)
    return f"{d:%b} {d.day}" + ("" if d.year == this_year else f", {d.year}")


def span(run, this_year):
    n, first, last = run
    if not n:
        return "—"
    return day(first, this_year) if first == last else f"{day(first, this_year)} – {day(last, this_year)}"


def icon(name, x, y, size, color):
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 16 16">'
            f'<path fill="{color}" fill-rule="evenodd" d="{ICONS[name]}"/></svg>')


def fade(delay, body):
    return f'<g class="fade" style="animation-delay:{delay:.2f}s">{body}</g>'


def alt_text(s):
    return (f"GitHub stats for {s['name']}: {s['contributions']:,} contributions, {s['commits']:,} commits, "
            f"{s['prs']:,} pull requests, {s['issues']:,} issues, {s['stars']:,} stars. "
            f"Current streak {s['current_streak'][0]} days, longest streak {s['longest_streak'][0]} days.")


def build_card(s):
    year = datetime.date.fromisoformat(s["updated"]).year
    rows = [("star", "Total stars:", s["stars"]), ("commit", "Total commits:", s["commits"]),
            ("pr", "Total PRs:", s["prs"]), ("issue", "Total issues:", s["issues"]),
            ("repo", "Contributed to (last year):", s["contributed_to"])]
    left = "".join(
        fade(.3 + i * .12, icon(ic, 25, 68 + i * 30, 17, ICON)
             + f'<text class="stat" x="54" y="{82 + i * 30}">{label}</text>'
               f'<text class="stat bold" x="280" y="{82 + i * 30}">{value:,}</text>')
        for i, (ic, label, value) in enumerate(rows))

    def column(x, delay, value, label, dates):
        return fade(delay, f'<text class="num" x="{x}" y="{CY + 12}">{value:,}</text>'
                           f'<text class="lab" x="{x}" y="176">{label}</text>'
                           f'<text class="dates" x="{x}" y="200">{dates}</text>')

    first = f"{day(s['first_day'], None)} – Present" if s["first_day"] else "—"
    total = column(COLS[0], .5, s["contributions"], "Total Contributions", first)
    longest = column(COLS[2], .9, s["longest_streak"][0], "Longest Streak", span(s["longest_streak"], year))
    x = COLS[1]
    current = (fade(.6, f'<circle cx="{x}" cy="{CY}" r="{R}" fill="none" stroke="{TITLE}" stroke-width="5"/>'
                        f'<circle cx="{x}" cy="{CY - R}" r="17" fill="{BG}"/>'
                        + icon("flame", x - 12, CY - R - 13, 24, TITLE))
               + '<g class="now">'
               + column(x, .7, s["current_streak"][0], "Current Streak", span(s["current_streak"], year)) + "</g>")
    lines = "".join(f'<line x1="{lx}" y1="34" x2="{lx}" y2="{H - 34}" stroke="{BORDER}" opacity=".35"/>'
                    for lx in (390, 590, 770))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">{e(s["name"])}'s GitHub Stats</title>
<desc id="d">{e(alt_text(s))}</desc>
<style>
.header{{font:600 18px {FONT};fill:{TITLE}}}
.stat{{font:600 15px {FONT};fill:{TEXT}}}.bold{{font-weight:700}}
.num{{font:700 32px {FONT};fill:{TITLE};text-anchor:middle}}
.lab{{font:400 16px {FONT};fill:{TITLE};text-anchor:middle}}
.dates{{font:400 13px {FONT};fill:{TEXT};text-anchor:middle}}
.now .num{{fill:{ICON}}}.now .lab{{fill:{ICON};font-weight:700}}
@keyframes fadeIn{{from{{opacity:0}}to{{opacity:1}}}}
.fade{{animation:fadeIn .6s ease-in-out both}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect x="0.5" y="0.5" rx="4.5" width="{W - 1}" height="{H - 1}" fill="{BG}" stroke="{BORDER}"/>
<text class="header" x="25" y="40">{e(s["name"])}'s GitHub Stats</text>
{left}
{lines}
{total}
{current}
{longest}
</svg>
'''


def main():
    s = json.loads((DATA / "stats.json").read_text())
    OUT.write_text(build_card(s))
    print(f"wrote {OUT.relative_to(ROOT)}")

    # keep the README alt text in step with today's numbers, for screen readers
    alt = e(alt_text(s), quote=True)
    text, n = re.subn(r'(<img src="\./svg/github-stats\.svg"[^>]*?alt=")[^"]*(")',
                      lambda m: m.group(1) + alt + m.group(2), README.read_text())
    if n:
        README.write_text(text)
        print("README alt text updated")


if __name__ == "__main__":
    main()
