"""The two shapes that the picture comes in: wide for a computer, and tall for a phone, where the book is closer and everything that is read is bigger.

The page that stands up and the city are in the same place in both, so no season has to care. What differs is the furniture:
the flags, the quote, the numbers on the flat page, the tabs, the desk, and where the two sit who watch it all.
"""
import datetime
import html
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403
from game.book import *  # noqa: E402,F403
from game.canvas import *  # noqa: E402,F403
from game.sections import MONO, QUOTES, TECH  # noqa: E402
from stats.render import day  # noqa: E402

PAPER, SHADE, RED, GILT = "#f8ecd2", "#dcc9a3", "#a5443b", "#efc677"


def light(color, limit=150):
    return sum(int(color[i:i + 2], 16) * f for i, f in ((1, .3), (3, .59), (5, .11))) > limit


def hue_of(tech):
    """The colour of a technology: its tile, unless that is too dark to shine."""
    _, bg, fg, _ = tech
    return fg if sum(int(bg[k:k + 2], 16) for k in (1, 3, 5)) < 330 else bg


def cloth(color):
    """A brand colour as woven ribbon: white turns to cream, the rest warms up a little."""
    return PAPER if light(color) else mix(color, "#c98a6a", .2)


def ribbon(x, y1, y2, color, a=25):
    """A stretch of bookmark ribbon with stitched edges."""
    return (f'<path fill="{color}" d="M{x - a} {y1}H{x + a}V{y2}H{x - a}z"/>'
            + "".join(f'<path fill="{mix(color, "#3a1f2c" if light(color) else "#ffffff", .22)}" d="M{b} {y1}h1V{y2}h-1z"/>' for b in (x - a + 2, x + a - 3)))


class Wide:
    """For a computer: the tabs are on both sides of the book, and the quote is printed in its sky."""
    name = ""
    left, top, right, low = 0, 0, W, H         # what the picture shows
    edge, out, spread = EDGE, OUT, 6           # the front edge of the flat page, how much wider it is there than at the fold, and over how many weekdays a week gets one pixel wider
    size, date = 1, 1                          # of the small letters, and of the months under the city
    crew = 0, 0, 1                             # how far the two are moved from the first tab on the left, and how much bigger they are
    flags = 0, 0, 1                            # the same for the flags
    grain = (0, 246, 40), (430, 259, 50), (0, 291, 30), (452, 316, 28), (0, 347, 22), (60, 389, 120), (250, 394, 150), (0, 383, 50), (420, 385, 60)
    pull = staticmethod(lambda k: ("X", -3 if k < 6 else 3))     # which way a tab is pulled, and how far
    tails, ribbon = EDGE + 9, 25               # where the ribbons come out from under the book, and half their width
    slip = 76, 64, (14, 1), (40, 1)            # of a ribbon's own picture: its height, where the ribbon ends, and where its icon and its name are and how big
    window = 424, 17, 40, 39, 1                # the window in the wall: its place, its size, and how big the temperature is written
    bare = True                                # whether the lower corners of the picture are empty
    fastened = True                            # whether the tabs are fastened to the book, and with them the two who sit on the first one

    def spot(self, week, row, weeks):
        """Left edge of a house; the rows spread out toward the viewer like the page they stand on."""
        return round(CX + (week - weeks / 2) * (6 + row / self.spread))

    def half(self, y):
        """How much wider the flat page is at this height than at the fold."""
        return self.out * (y - HINGE) / (self.edge - HINGE)

    def quad(self, y1, y2, color, more=0):
        """A strip across the flat page, `more` pixels wider than the paper."""
        a, b = self.half(y1) + more, self.half(y2) + more
        return f'<path fill="{color}" d="M{L - a:.1f} {y1}H{R + a:.1f}L{R + b:.1f} {y2}H{L - b:.1f}z"/>'

    def room(self, y):
        """The whole width of the picture down to this height, with round corners at the top."""
        t = self.top
        return f"M{self.left} {y}V{t + 5}a5 5 0 0 1 5 -5H{self.right - 5}a5 5 0 0 1 5 5V{y}z"

    def gaze(self, k):
        """In which direction a tab lies, as seen from the middle of the page: from -1 to 1 for right and down."""
        return (-1, (k - 2.5) / 3) if k < 6 else (1, (k - 9) / 3)

    def corner(self):
        """The attributes of a rectangle that covers the whole picture."""
        return (f' x="{self.left}" y="{self.top}"' if self.left else "") + f' width="{self.right - self.left}" height="{self.low - self.top}"'

    def seat(self, x, y):
        """Where something is in the picture that is at (x, y) for the two who sit on the tab."""
        a, b, k = self.crew
        return x * k + a, y * k + b

    def rope(self, x, y):
        """The same for what is at (x, y) for the garland."""
        a, b, k = self.flags
        return x * k + a, y * k + b

    def taken(self):
        """Where nothing may lie in front of the picture, apart from the book: [(left, top, right, low)] of the flags, the tabs, and the two who sit on them."""
        return (104, 0, 376, 50), (0, 82, L, 236), (R, 57, W, 236), (14, 56, 58, 92)

    def ledges(self):
        """Every edge on which snow can lie: [(from x, to x, y)]."""
        return [(L - 5, R + 5, TOP - 5)] + [(L - 63, L - 5, 84 + k * 25) for k in range(6)] + [(R + 5, R + 63, 59 + k * 25) for k in range(7)]

    # ─────────────────────────── what is printed ─────────────────────────
    def months(self, days, weeks):
        """Where the name of every month is printed: [(name, x)]."""
        out, seen = [], set()
        for d, _ in days:
            week = (d - days[0][0]).days // 7
            if d.day <= 7 and (d.year, d.month) not in seen and week < weeks - 1:
                seen.add((d.year, d.month))
                x = self.spot(week, 6, weeks) + 1
                if x + 15 * self.date < R + self.half(304):
                    out.append((f"{d:%b}", x))
        return out

    def heads(self, s, year, active, pal, fits):
        """The four big numbers, each as (number, what it counts, a note, colour); the notes are shortened until they fit."""
        this = datetime.date.fromisoformat(s["updated"]).year
        (now, since, _), (most, a, b) = s["current_streak"], s["longest_streak"]
        month = lambda iso: f"{datetime.date.fromisoformat(iso):%b %Y}"
        idle = "LIGHT IT TODAY"
        began = idle if not now else f"SINCE {month(since)}" if now > 364 else f"SINCE {day(since, int(since[:4]))}"
        for record in ((day(a, this) if most == 1 else f"{day(a, this)} - {day(b, this)}", f"{month(a)} - {month(b)}") if most else (idle,)):
            heads = [(now, "DAY STREAK", began, pal["hot"]), (most, "DAY RECORD", record, pal["ink"]), (year, "PAST YEAR", f"{active} ACTIVE DAYS", pal["ink"]),
                     (s["contributions"], "ALL TIME", f"SINCE {day(s['first_day'], None)}" if s["first_day"] else "CONTRIBUTIONS", pal["ink"])]
            if fits(heads):
                break
        return heads

    def rest(self, s):
        return [(s["contributed_to"], "REPOS PAST YEAR"), (s["issues"], "ISSUES"), (s["stars"], "STARS"), (s["prs"], "PULL REQUESTS"), (s["commits"], "COMMITS")]

    def numbers(self, s, year, active, pal):
        """Every number, printed in two rows on the margin in front of the city."""
        width = lambda heads: [max(fine_width(f"{n:,}") * 2 + 4 + fine_width(t), fine_width(note)) for n, t, note, _ in heads]
        heads = self.heads(s, year, active, pal, lambda heads: sum(width(heads)) <= 340)
        wide = width(heads)
        gap, x, out = (372 - sum(wide)) / 3, 54, ""
        for (n, label, note, color), w in zip(heads, wide):
            out += fine(f"{n:,}", x, 318, color, 2) + fine(label, x + fine_width(f"{n:,}") * 2 + 4, 325, pal["soft"]) + fine(note, x, 335, pal["soft"])
            x += w + gap
        rest = self.rest(s)
        wide = [fine_width(f"{n:,}") + 3 + fine_width(t) for n, t in rest]
        gap, x = (384 - sum(wide)) / 4, 48
        for (n, label), w in zip(rest, wide):
            out += fine(f"{n:,}", x, 353, pal["ink"]) + fine(label, x + fine_width(f"{n:,}") + 3, 353, pal["soft"])
            x += w + gap
        return out

    def quote(self, k, pal):
        """The quote in one of its two languages, as it is printed in the sky of a page."""
        return f'<text x="{CX}" y="80" text-anchor="middle" style="font:400 9px {MONO}" fill="{pal["ink"]}">{html.escape(" ".join(QUOTES[k]))}</text>'

    def motto(self, tl, dusk, dawn):
        """The quote where it is not on a page."""
        return ""

    def title(self):
        """The two lines on the cover: (size, y) of each."""
        return (3, 278), (1.5, 318)

    # ─────────────────────────── what sticks out ─────────────────────────
    def tab(self, k, state):
        """An index tab on the side of the book, six on the left and seven on the right: idle, in the dark, or pulled."""
        tabw, tabh = 57, 23
        name, _, _, rows = TECH[k]
        left = k < 6
        x, y = (L - 4 - tabw, 84 + k * 25) if left else (R + 4, 59 + (k - 6) * 25)
        outer = x if left else x + tabw - 1
        shape = {(x + a, y + b) for a in range(0 if left else -5, tabw + (5 if left else 0)) for b in range(tabh)} - {(outer, y), (outer, y + tabh - 1)}
        if state == "dark":
            return f'<path fill="#16142f" d="{area(shape)}"/>'
        pix, ink = self.card(shape, hue_of(TECH[k]), state)
        return draw(pix) + at(x + tabw // 2 - 6, y + 1 + (len(rows) < 12), glyph(rows, ink)) + fine(name, x + tabw / 2, y + 15, ink, 1, "middle")

    def card(self, shape, hue, state):
        """The paper of a tab, and the colour of what is printed on it."""
        face = mix(hue, PAPER, .12) if state == "on" else mix(hue, "#e9dcbd", .72)
        pix = {c: face for c in shape}
        paint(pix, {(a, b) for a, b in shape if (a, b + 1) not in shape}, mix(face, "#5b3a33", .3))
        paint(pix, {(a, b) for a, b in shape if (a, b - 1) not in shape}, mix(face, "#ffffff", .5))
        return pix, ("#3a2f4c" if light(hue, 130) else "#fff8e6") if state == "on" else mix("#4a3d55", face, .25)

    def label(self, days, peak, blocks):
        """What to write beside the busiest day and where: clear of the roofs around it."""
        (px, py, _), k = peak, self.size
        top = max(days, key=lambda t: t[1])
        date = f"{top[0]:%b} {top[0].day}"
        wide = math.ceil(fine_width(date) * k)
        x = px + 9 if px + 11 + wide < R else px - 6 - wide
        low = min([py + 4 - math.ceil(7 * k)] + [b - 3 - math.ceil(7 * k) for pix in blocks.values() for a, b in pix if x - 3 < a < x + wide + 2])
        return top, date, wide, x, low


class Tall(Wide):
    """For a phone: the quote moves to the wall, the numbers get two rows more, and the tabs lie on the desk in front of the book."""
    name = "-phone"
    left, top, right, low = 48, -62, 432, 592
    edge, out, spread = 452, 12, 12
    size, date = 1.5, 1.25
    crew = 31, 51 - 84 * 1.4, 1.4              # on the upper edge of the book
    flags = CX * (1 - 1.45), -62, 1.45
    grain = (48, 246, 12), (420, 262, 12), (48, 318, 9), (423, 331, 9), (48, 402, 7), (424, 428, 8), (52, 467, 60), (330, 468, 84), (48, 507, 40), (370, 546, 62), (60, 586, 90), (280, 588, 110)
    pull = staticmethod(lambda k: ("Y", -3))
    tails, ribbon, bare, fastened = 580, 30, False, False
    slip = 80, 69, (11, 1.5), (42, 1.25)
    window = 383, 5, 45, 43, 1.4
    ROWS = (0, 4), (4, 9), (9, 13)             # the tabs in three rows
    TABH = 35

    def places(self):
        """Left edge, upper edge and width of every tab; the rows are all as wide as the book."""
        out, room_ = [], 368
        for j, (a, b) in enumerate(self.ROWS):
            words = [math.ceil(fine_width(TECH[k][0]) * self.size) for k in range(a, b)]
            slack, x = (room_ - 6 * (b - a - 1) - sum(words)) / (b - a), CX - room_ / 2
            for word in words:
                end = x + word + slack
                out.append((round(x), 470 + j * 39, round(end) - round(x)))
                x = end + 6
        return out

    def gaze(self, k):
        x, _, w = self.places()[k]
        return max(-1, min(1, (x + w / 2 - CX) / 120)), 1

    def taken(self):
        return (104, 10, 394, 48), (52, 466, 428, 590)

    def ledges(self):
        return [(L - 5, R + 5, TOP - 5)] + [(x, x + w, y) for x, y, w in self.places()]

    def tab(self, k, state):
        (name, _, _, rows), (x, y, w), h = TECH[k], self.places()[k], self.TABH
        shape = {(x + a, y + b) for a in range(w) for b in range(h)} - {(x + a, y + b) for a in (0, w - 1) for b in (0, h - 1)}
        if state == "dark":
            return f'<path fill="#16142f" d="{area(shape)}"/>'
        pix, ink = self.card(shape, hue_of(TECH[k]), state)
        under = f'<path fill="#1d0f12" opacity=".3" d="M{x + 1} {y + h}h{w}v2h-{w}z"/>' if state == "idle" else ""
        picture = f'<g transform="translate({x + w / 2 - 9:g} {y + 2 + 1.5 * (len(rows) < 12):g}) scale(1.5)">{glyph(rows, ink)}</g>'
        return under + draw(pix) + picture + fine(name, x + w / 2, y + 22, ink, self.size, "middle")

    def quote(self, k, pal):
        return ""

    def motto(self, tl, dusk, dawn):
        """In chalk on the wall. It changes its language when the page is turned."""
        lines = lambda k: "".join(f'<text x="{CX + 8}" y="{y}" text-anchor="middle" style="font:400 13.5px {MONO}" fill="#f4ead0">{html.escape(text)}</text>' for y, text in zip((25, 42), QUOTES[k]))
        fade = lambda frames, body, base_, late="": tl.add([(t, f"opacity:{o}", "linear") for t, o in frames], body, f' opacity="{base_}"').replace('class="t ', f'class="{late}t ')
        return (fade([(0, 1), (dusk + 1.3, 1), (dusk + 1.7, 0), (dawn + 1.7, 0), (dawn + 2.1, 1)], lines(0), 1)
                + fade([(0, 0), (dusk + 1.7, 0), (dusk + 2.1, 1), (dawn + 1.3, 1), (dawn + 1.7, 0)], lines(1), 0, "late "))

    def title(self):
        return (3.4, 300), (2, 352)

    def numbers(self, s, year, active, pal):
        """Every number: the four big ones in two columns, and the others in two rows under them."""
        k, out = self.size, ""
        width = lambda heads: [max(max(fine_width(f"{n:,}") * 3 + 6 + fine_width(t) * k, fine_width(note) * k) for n, t, note, _ in heads[i::2]) for i in (0, 1)]
        heads = self.heads(s, year, active, pal, lambda heads: sum(width(heads)) <= 322)
        wide = width(heads)
        gap = (340 - sum(wide)) / 3                                    # as much beside the columns as between them
        for i, (n, label, note, color) in enumerate(heads):
            x, y = CX - 170 + gap + (wide[0] + gap) * (i % 2), 324 + 46 * (i // 2)
            out += fine(f"{n:,}", x, y, color, 3) + fine(label, x + fine_width(f"{n:,}") * 3 + 6, y + 21 - 7 * k, pal["soft"], k) + fine(note, x, y + 25, pal["soft"], k)
        rest = self.rest(s)
        for y, some in ((417, rest[:3]), (434, rest[3:])):
            wide = [(fine_width(f"{n:,}") + 4 + fine_width(t)) * k for n, t in some]
            gap = min(26, (344 - sum(wide)) / (len(some) - 1))
            x = CX - (sum(wide) + gap * (len(some) - 1)) / 2
            for (n, label), w in zip(some, wide):
                out += fine(f"{n:,}", x, y, pal["ink"], k) + fine(label, x + (fine_width(f"{n:,}") + 4) * k, y, pal["soft"], k)
                x += w + gap
        return out


WIDE, TALL = Wide(), Tall()
