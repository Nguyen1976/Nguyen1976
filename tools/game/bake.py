"""The last step of a picture: Firefox gets its pixel art as small embedded PNGs.

Chrome leaves the drawing to the graphics card. Firefox paints an animated SVG on the processor, edge by edge, and all of it
again for every frame. The city alone has tens of thousands of edges, which kept eight cores busy. A PNG of the same pixels
costs next to nothing, however many houses it shows, so every piece of art that does not change within itself comes twice:
as shapes, and as a PNG that only Firefox shows instead. The SVG moves either of them about in exactly the same way.
"""
import base64
import re
import struct
import types
import zlib

FINER = 3                                  # the PNGs are this much finer than the pixel art, which is about what a sharp screen shows of it
# only Firefox knows -moz-appearance. Opened by itself the file is as wide as the window, and GitHub forbids it to show any PNG then: back to shapes
CSS = ".png{display:none}@supports(-moz-appearance:none){@media(min-aspect-ratio:%d/100) and (max-aspect-ratio:%d/100){.png{display:inline;image-rendering:optimizeQuality}.cut{display:none}}}"
TAG = re.compile(r'<(/?)([\w:]+)((?: [\w:-]+="[^"]*")*)(/?)>')
WHOLE = re.compile(r"(?:M-?\d+ -?\d+(?:[hvHV]-?\d+)+z)+")
MOVED = re.compile(r"(?:translate\((-?\d+) (-?\d+)\))? ?(?:scale\((\d+)\))?")
KNOWN = {"path": {"d"}, "rect": {"x", "y", "width", "height"}, "use": {"x", "y", "href"}, "g": set()}


# ─────────────────────────────── reading ──────────────────────────────
def tree(src):
    """The elements of an SVG, each with the places in the text where it starts, where its contents lie, and where it ends."""
    root = types.SimpleNamespace(tag="", attrs={}, kids=[], start=0, inner=0, outer=len(src), end=len(src))
    path = [root]
    for m in TAG.finditer(src):
        if m[1]:
            path[-1].outer, path[-1].end = m.start(), m.end()
            path.pop()
            continue
        node = types.SimpleNamespace(tag=m[2], attrs=dict(re.findall(r'([\w:-]+)="([^"]*)"', m[3])), kids=[], start=m.start(), inner=m.end(), outer=m.end(), end=m.end())
        path[-1].kids.append(node)
        if not m[4]:
            path.append(node)
    return root


def styles(css):
    """What every class declares, and which classes do more than colour something."""
    rules, live = {}, set()
    for names, body in re.findall(r"([^{}]+)\{((?:[^{}]|\{[^{}]*\})*)\}", css):
        if names.strip().startswith("@"):
            live |= set(re.findall(r"\.([a-zA-Z][\w-]*)", body)) if "@media" in names else set()
            continue
        said = dict(part.split(":", 1) for part in body.split(";") if part)
        for name in names.strip().split(","):
            plain = re.fullmatch(r"\.[\w-]+", name)
            if plain:
                rules.setdefault(name[1:], {}).update(said)
            if not plain or not all(k in ("fill", "opacity") or k.startswith("--") for k in said):
                live |= set(re.findall(r"\.([a-zA-Z][\w-]*)", name))
    return rules, live


def corners(d):
    """The corners of every shape in a path of whole numbers, or nothing if one of its sides is slanted."""
    shapes = []
    for x, y, rest in re.findall(r"M(-?\d+) (-?\d+)([^Mz]+)z", d) if WHOLE.fullmatch(d) else ():
        shape = [(int(x), int(y))]
        for way, n in re.findall(r"([hvHV])(-?\d+)", rest):
            x, y = shape[-1]
            shape.append((x + int(n), y) if way == "h" else (x, y + int(n)) if way == "v" else (int(n), y) if way == "H" else (x, int(n)))
        if shape[-1][0] != shape[0][0] and shape[-1][1] != shape[0][1]:
            return []
        shapes.append(shape)
    return shapes


# ─────────────────────────────── painting ─────────────────────────────
def filled(shapes):
    """The pixels inside these shapes."""
    turns = {}
    for shape in shapes:
        for (x, y), (_, to) in zip(shape, shape[1:] + shape[:1]):
            for row in range(min(y, to), max(y, to)):
                turns.setdefault(row, []).append((x, 1 if to > y else -1))
    for y, edges in turns.items():
        inside, edges = 0, sorted(edges)
        for (a, turn), (b, _) in zip(edges, edges[1:]):
            inside += turn
            yield from ((x, y) for x in range(a, b) if inside)


def over(top, under):
    """One colour on another, both as (red, green, blue, opacity)."""
    if under is None or top[3] == 1:
        return top
    a = top[3] + under[3] * (1 - top[3])
    return (*((t * top[3] + u * under[3] * (1 - top[3])) / a for t, u in zip(top[:3], under[:3])), a)


def box(pix):
    xs, ys = [x for x, _ in pix], [y for _, y in pix]
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def space(box_):
    return (box_[2] - box_[0]) * (box_[3] - box_[1])


def png(pix):
    """An <image> of {(x, y): (red, green, blue, opacity)}."""
    left, top, right, low = box(pix)
    pix = {c: (*(round(v) for v in ink[:3]), round(ink[3] * 255)) for c, ink in pix.items()}
    clear = (0, 0, 0, 0)
    inks = sorted({clear, *pix.values()}, key=lambda ink: (ink[3], ink))
    many, number = len(inks) > 256, {ink: i for i, ink in enumerate(inks)}
    bits = 8 if len(inks) > 16 else 4 if len(inks) > 4 else 2 if len(inks) > 2 else 1
    rows = bytearray()
    for y in range(top, low):
        line = [pix.get((x, y), clear) for x in range(left, right) for _ in range(FINER)]
        if many:
            packed = bytes(v for ink in line for v in ink)
        else:
            row = "".join(f"{number[ink]:0{bits}b}" for ink in line)
            packed = int(row.ljust(-(-len(row) // 8) * 8, "0"), 2).to_bytes(-(-len(row) // 8), "big")
        rows += b"\0" + packed + (b"\2" + bytes(len(packed))) * (FINER - 1)          # the other rows say: the same as above
    chunk = lambda name, data: struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
    colours = b"" if many else chunk(b"PLTE", b"".join(bytes(ink[:3]) for ink in inks)) + chunk(b"tRNS", bytes(ink[3] for ink in inks if ink[3] < 255))
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", (right - left) * FINER, (low - top) * FINER, bits, 6 if many else 3, 0, 0, 0))
            + colours + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))
    return f'<image class="png" x="{left}" y="{top}" width="{right - left}" height="{low - top}" href="data:image/png;base64,{base64.b64encode(data).decode()}"/>'


# ─────────────────────────────── the whole ────────────────────────────
def bake(src):
    """The same picture, with a PNG beside every still piece of pixel art that is worth one."""
    rules, live = styles(re.search(r"<style>(.*?)</style>", src, re.S)[1])
    root, names = tree(src), {}
    queue = [root]
    for node in queue:
        queue += node.kids
        if "id" in node.attrs:
            names["#" + node.attrs["id"]] = node

    def look(node, ink, vars_):
        """What an element wears: its colour, its opacity, and the colours it hands down."""
        said = {k: node.attrs[k] for k in ("fill", "opacity") if k in node.attrs}
        for name in node.attrs.get("class", "").split():
            said.update(rules.get(name, {}))
        vars_ = {**vars_, **{k: v for k, v in said.items() if k.startswith("--")}}
        value = lambda text: re.sub(r"var\((--[\w-]+)\)", lambda m: vars_.get(m[1], ""), text)
        return value(said.get("fill", ink)), value(said.get("opacity", "1")), vars_

    def still(node, ink, vars_):
        """Whether an element is nothing but whole pixels in plain colours."""
        a = node.attrs
        if node.tag not in KNOWN or set(a) - KNOWN[node.tag] - {"class", "fill", "opacity", "transform", "id"} or not MOVED.fullmatch(a.get("transform", "")):
            return False
        if any(name in live or name not in rules for name in a.get("class", "").split()):
            return False
        ink, _, vars_ = look(node, ink, vars_)
        if node.tag == "g":
            return bool(node.kids) and all(still(kid, ink, vars_) for kid in node.kids)
        if not all(re.fullmatch(r"-?\d+", a.get(k, "0")) for k in ("x", "y", "width", "height")):
            return False
        if node.tag == "use":
            return a["href"] in names and still(names[a["href"]], ink, vars_)
        return bool(re.fullmatch(r"#(?:[\da-f]{3}){1,2}", ink)) and (node.tag == "rect" or bool(corners(a["d"])))

    def paint(node, ink, vars_):
        """The pixels of a still element, and how many edges it has as shapes."""
        a, pix, edges = node.attrs, {}, 0
        ink, opacity, vars_ = look(node, ink, vars_)
        if node.tag in ("g", "use"):
            for kid in node.kids if node.tag == "g" else [names[a["href"]]]:
                more, n = paint(kid, ink, vars_)
                edges += n
                pix.update({c: over(v, pix.get(c)) for c, v in more.items()})
        else:
            shapes = corners(a["d"] if node.tag == "path" else f"M{a.get('x', 0)} {a.get('y', 0)}h{a['width']}v{a['height']}h-{a['width']}z")
            ink = ink[1:] if len(ink) == 7 else "".join(v * 2 for v in ink[1:])
            pix, edges = dict.fromkeys(filled(shapes), (*(int(ink[i:i + 2], 16) for i in (0, 2, 4)), 1)), sum(map(len, shapes))
        if float(opacity) != 1:
            pix = {c: (*v[:3], v[3] * float(opacity)) for c, v in pix.items()}
        x, y, k = (int(v or n) for v, n in zip(MOVED.fullmatch(a.get("transform", "")).groups(), (0, 0, 1)))
        if node.tag == "use":
            x, y = x + int(a.get("x", 0)) * k, y + int(a.get("y", 0)) * k
        return ({(x + u * k + i, y + v * k + j): c for (u, v), c in pix.items() for i in range(k) for j in range(k)} if (x, y, k) != (0, 0, 1) else pix), edges

    def press(run, ink, vars_):
        """Still elements that follow each other, as few PNGs. What has hardly any edges, or spreads them out thinly, stays as it is."""
        heaps = []
        for node in run:
            pix, edges = paint(node, ink, vars_)
            size, last = box(pix), heaps[-1] if heaps else None
            both = last and [f(p, q) for f, p, q in zip((min, min, max, max), last.size, size)]
            if both and space(both) <= space(last.size) + space(size) + 400:
                last.pix.update({c: over(v, last.pix.get(c)) for c, v in pix.items()})
                last.size, last.edges, last.end = both, last.edges + edges, node.end
            else:
                heaps.append(types.SimpleNamespace(pix=pix, size=size, edges=edges, start=node.start, end=node.end))
        return "".join(f'<g class="cut">{src[h.start:h.end]}</g>{png(h.pix)}' if h.edges > 12 + space(h.size) / 100 else src[h.start:h.end] for h in heaps)

    def walk(node, ink, vars_):
        if node.tag in ("defs", "style", "title", "text", "use") or not node.kids:
            return src[node.start:node.end]
        ink, _, vars_ = look(node, ink, vars_)
        out, run, seen = src[node.start:node.inner], [], node.inner
        for kid in node.kids:
            if still(kid, ink, vars_):
                run.append(kid)
            else:
                out, run = out + press(run, ink, vars_) + src[seen:kid.start] + walk(kid, ink, vars_), []
            seen = kid.end
        return out + press(run, ink, vars_) + src[seen:node.end]

    wide, high = map(int, re.search(r'viewBox="-?\d+ -?\d+ (\d+) (\d+)"', src).groups())
    return walk(root, "#000000", {}).replace("</style>", CSS % (100 * wide // high - 1, -(-100 * wide // high) + 1) + "</style>", 1)
