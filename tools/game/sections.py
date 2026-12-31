"""Renders the other pixel-art pieces of the profile, in the style of the commit-run banner:
svg/tech.svg (the hero hops across the stack), svg/quote.svg (an RPG dialogue box) and
svg/contact-*.svg (one button per link, since a README image can only carry one link).
"""
import html
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from pixel import *  # noqa: E402,F403

SVG = ROOT / "svg"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
FIVE = ["..########..", "..########..", "..##........", "..##........", "..#######...", "..########..",
        "........##..", "........##..", "..##....##..", "..########..", "...######..."]
THREE = ["..########..", "..########..", "........##..", "........##..", "...#######..", "...#######..",
         "........##..", "........##..", "..##....##..", "..########..", "...######..."]
S7 = [".####", "##...", "##...", ".###.", "...##", "...##", "####."]
JS = [""] * 4 + [a + "." + b for a, b in zip(["...##", "...##", "...##", "...##", "##.##", "##.##", ".###."], S7)]
TS = [""] * 4 + [a + "." + b for a, b in zip(["######"] + ["..##.."] * 6, S7)]

# name, tile colour, glyph colour, 12x12 glyph
TECH = [
    ("VS CODE", "#1b3a57", "#3fb4ff", ["............", "........##..", ".......###..", ".#....####..", ".##..##.##..", "..####..##..",
                                       "..####..##..", ".##..##.##..", ".#....####..", ".......###..", "........##.."]),
    ("GIT", "#40201a", "#ff6a45", [".....##.....", "....####....", "...#.####...", "..###.####..", ".####..####.", "#####.#..###",
                                   "#####.##.###", ".####.#####.", "..##...###..", "...#...##...", "....####....", ".....##....."]),
    ("HTML5", "#e8592b", WHITE, FIVE),
    ("CSS3", "#2f7fe0", WHITE, THREE),
    ("BOOTSTRAP", "#7b3ff2", WHITE, ["..#######...", "..########..", "..##....##..", "..##....##..", "..#######...", "..########..",
                                     "..##.....##.", "..##.....##.", "..##.....##.", "..#########.", "..########.."]),
    ("TAILWIND", "#12303f", "#38d5f8", ["............", "....####....", "...######..#", "..##..#####.", "..#....###..", "............",
                                        ".####.......", "######..#...", "#...#####...", ".....###...."]),
    ("JAVASCRIPT", "#f7df1e", INK, JS),
    ("REDUX", "#2d2150", "#a98bf0", ["....####....", "...##..##...", "...#....#...", "...#.##.##..", "..##.##..#..", "..#..#...##.",
                                     ".##.#.....#.", ".#..#..##.#.", "##.###.##.#.", "#..###...##.", "##...#####..", ".####......."]),
    ("REACT", "#16293b", "#61dafb", ["..###..###..", "..#..##..#..", "..#..##..#..", ".####..####.", "#..#....#..#", "#....##....#",
                                     "#....##....#", "#..#....#..#", ".####..####.", "..#..##..#..", "..#..##..#..", "..###..###.."]),
    ("NODE", "#1d3a22", "#8cc84b", [".....##.....", "...##..##...", ".##......##.", "#..........#", "#...#..#...#", "#...##.#...#",
                                    "#...#.##...#", "#...#..#...#", "#..........#", ".##......##.", "...##..##...", ".....##....."]),
    ("TYPESCRIPT", "#3178c6", WHITE, TS),
    ("NEXTJS", "#07080d", WHITE, ["............", "..##....##..", "..###...##..", "..####..##..", "..##.##.##..", "..##.##.##..",
                                  "..##..####..", "..##...###..", "..##....##..", "..##....##.."]),
    ("NESTJS", "#e0234e", WHITE, ["............", "..#......#..", "..##....##..", "..########..", ".##########.", ".##..##..##.",
                                  ".##..##..##.", ".##########.", "..###..###..", "...######...", "....####...."]),
]


def build_tech():
    w, h, top, hop, n = 480, 74, 33, .5, len(TECH)
    tl = Timeline()
    xs = [240 + (i - (n - 1) / 2) * 35 for i in range(n)]
    land = [.6 + i * hop for i in range(n)]
    waves = [land[-1] + 1.6, land[-1] + 3.4]
    tl.total = land[-1] + 5.6
    tiles = labels = ""
    for i, (name, bg, fg, rows) in enumerate(TECH):
        y = lambda v: f"transform:translateY({v}px)"
        s = land[i]
        frames = [(0, y(0), "linear"), (s, y(0), "ease-out"), (s + .08, y(3), "ease-in"), (s + .25, y(0), "linear")]
        for start in waves:                # a stadium wave once the hero has left
            u = start + i * .08
            frames += [(u, y(0), "ease-out"), (u + .2, y(-9), "ease-in"), (u + .4, y(1), "ease-out"), (u + .5, y(0), "linear")]
        tiles += at(xs[i] - 8, top, tl.add(frames, key(16, bg, at(2, 2, glyph(rows, fg)))))
        labels += tl.show([(s, s + hop + (.7 if i == n - 1 else 0))], fine(name, min(max(xs[i], 32), w - 32), 59, GOLD, 1, "middle"))
    stops = [xs[0] - 34, *xs, xs[-1] + 40]
    times = [land[0] - hop, *land, land[-1] + hop]
    fx = [(0, f"transform:translateX({stops[0]}px)", "linear")] + [(t, f"transform:translateX({x:g}px)", "linear") for t, x in zip(times, stops)]
    fy = [(0, "transform:translateY(0px)", "linear")]
    for a, b in zip(times, times[1:]):
        fy += [(a, "transform:translateY(0px)", UP), ((a + b) / 2, "transform:translateY(-13px)", DOWN)]
    fy.append((times[-1], "transform:translateY(0px)", "linear"))
    hero = tl.add(fx, tl.add(fy, at(0, top, pose("jump"))), f' transform="translate({stops[0]} 0)"')
    names = ", ".join(t[0].title() for t in TECH)
    return svg(w, h, f"Technologies and tools: {names}", "".join(tl.css), night(w, h, "tech") + tiles + labels + hero, tl.total)


QUOTES = [["“An ounce of action", "is worth a ton of theory!”"],
          ["“Một chút hành động", "đáng giá hơn cả tấn lý thuyết!”"]]


def build_quote():
    w, h, cps, cw, fs = 480, 82, 17, 8.4, 14
    bx, by, bw, bh = 74, 14, 394, 56       # dialogue box
    box = "#1c1f3d"
    tl = Timeline()
    tl.total = 1 + sum(len(line) for q in QUOTES for line in q) / cps + 3.4 * len(QUOTES)
    t, words, talking, waiting = .6, "", [], []
    for q in QUOTES:
        begin, body = t, ""
        for j, line in enumerate(q):
            n, y = len(line), by + 25 + j * 20
            done = t + n / cps
            body += (f'<text x="{bx + 16}" y="{y}" textLength="{n * cw:.1f}" class="q">{html.escape(line)}</text>'
                     # a cover slides off one character at a time, with the cursor on its edge
                     + tl.add([(0, "transform:translateX(0px)", "linear"), (t, "transform:translateX(0px)", f"steps({n},end)"),
                               (done, f"transform:translateX({n * cw:.1f}px)", "step-end"),
                               (done + .01, "transform:translateX(480px)", "linear")],
                              f'<rect x="{bx + 16}" y="{y - 15}" width="380" height="20" fill="{box}"/>'
                              + tl.show([(t, done)], f'<rect x="{bx + 17}" y="{y - 11}" width="1" height="13" fill="#ffc857"/>'),
                              ' transform="translate(480 0)"'))
            talking.append((t, done))
            t = done + .12
        words += tl.show([(begin, t + 2.9)], body, 1 if q is QUOTES[0] else 0)
        waiting.append((t, t + 2.9))
        t += 3.2
    arrow = f'<g class="nod">{at(bx + bw - 14, by + bh - 9, glyph(["#####", ".###.", "..#.."], "#ffc857"))}</g>'
    skin, mouth = HERO_COLORS["S"], "#a4485c"
    face = (sprite(HERO["run2"][:13], HERO_COLORS)
            + f'<g class="wink"><path fill="{skin}" d="M6 4h1v2h-1zM8 4h1v2h-1z"/><path fill="{INK}" d="M6 5h1v1h-1zM8 5h1v1h-1z" opacity=".55"/></g>'
            + tl.show(talking, f'<g class="talk"><path fill="{mouth}" d="M7 6h2v1h-2z"/></g>'))
    portrait = (panel(12, by, 52, bh, "#2f2b63", "#6f78b8") + '<g clip-path="url(#pic)"><g class="nod">'
                + at(20, by + 16, f'<g transform="scale(3)">{face}</g>') + "</g></g>")
    body = (night(w, h, "quote") + portrait + panel(bx, by, bw, bh, box, "#6f78b8") + f'<rect x="{bx + 12}" y="{by}" width="{fine_width("NGUYEN") + 8}" height="1" fill="{box}"/>' + fine("NGUYEN", bx + 16, by - 3, GOLD)
            + f'<g clip-path="url(#box)">{words}</g>' + tl.show(waiting, arrow))
    css = (f".q{{font:400 {fs}px {MONO};fill:{WHITE}}}"
           "@keyframes nod{50%{transform:translateY(1px)}}.nod{animation:nod .8s step-end infinite}"
           "@keyframes wink{0%,94%{opacity:0}95%,100%{opacity:1}}.wink{opacity:0;animation:wink 3.1s step-end infinite}"
           ".talk{animation:a .24s step-end infinite}" + "".join(tl.css))
    out = svg(w, h, " / ".join(" ".join(q) for q in QUOTES), css, body, tl.total)
    return out.replace("</defs>", f'<clipPath id="box"><rect x="{bx + 2}" y="{by + 2}" width="{bw - 4}" height="{bh - 4}"/></clipPath>'
                                  f'<clipPath id="pic"><rect x="13" y="{by + 2}" width="50" height="{bh - 4}"/></clipPath></defs>')


def ring():
    """Phenikaa's mark: a navy ring with an orange crest."""
    pts = [(x, y) for x in range(16) for y in range(16) if 5.2 <= ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** .5 <= 7.9]
    crest = [p for p in pts if p[1] < 4 and p[0] > 3]
    return f'<path fill="#2b3f86" d="{rects(set(pts) - set(crest))}"/><path fill="#ff7a2f" d="{rects(crest)}"/>'


CONTACTS = [
    ("facebook", "FACEBOOK", "#1877f2", glyph(["................", ".......#####....", "......######....", "......###.......", "......###.......",
                                               "....########....", "....########....", "......###.......", "......###.......", "......###.......",
                                               "......###.......", "......###.......", "......###......."], WHITE)),
    ("email", "EMAIL", "#f4f5ff", glyph(["", "", "################", "##............##", "###..........###", "#.##........##.#", "#..##......##..#",
                                         "#...##....##...#", "#....######....#", "#......##......#", "#..............#", "#..............#", "################"], "#e2453c")),
    ("linkedin", "LINKEDIN", "#0a66c2", glyph(["", "..###...........", "..###...........", "..###...........", "................", "..###.###.###...",
                                               "..###.#########.", "..###.####..###.", "..###.###...###.", "..###.###...###.", "..###.###...###.",
                                               "..###.###...###.", "..###.###...###."], WHITE)),
    ("phenikaa", "PHENIKAA", "#f4f5ff", ring()),
    ("leetcode", "LEETCODE", "#2a2d3e", glyph([".........##.....", "........##......", ".......##.......", "......##........", ".....##.........", "....##..........",
                                               "...##...........", "...##...........", "...##......##...", "....##....##....", ".....##..##.....", "......####......"], "#ffa116")
     + '<path fill="#e4e6f1" d="M7 7h8v2h-8z"/>'),
]


def build_contact(i, name, color, icon):
    n, seconds = 20, 3.6
    css = (f"@keyframes hop{{0%,30%,100%{{transform:translateY(0)}}8%{{transform:translateY(-6px)}}16%{{transform:translateY(1px)}}22%{{transform:translateY(-2px)}}}}"
           f".hop{{animation:hop {seconds}s ease-in-out {.4 + i * .18:.2f}s infinite}}"
           f"@keyframes sq{{0%,30%,100%{{transform:scaleX(1)}}8%{{transform:scaleX(.7)}}}}.sq{{animation:sq {seconds}s ease-in-out {.4 + i * .18:.2f}s infinite}}")
    body = (at(25, 33, f'<g class="sq"><rect x="-9" width="18" height="2" fill="{INK}" opacity=".35"/></g>')
            + f'<g class="hop">{at(15, 8, key(n, color, at(2, 2, icon)))}</g>' + fine(name, 25, 38, "#7380bd", 1, "middle"))
    return svg(50, 48, name.title(), css, body)


def main():
    out = {"tech": build_tech(), "quote": build_quote()}
    out.update({f"contact-{slug}": build_contact(i, *rest) for i, (slug, *rest) in enumerate(CONTACTS)})
    for name, body in out.items():
        (SVG / f"{name}.svg").write_text(body)
        print(f"wrote svg/{name}.svg: {len(body) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
