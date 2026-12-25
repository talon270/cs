"""
FLOW · C DRILL
The flowcharts of rounds 4 and 5, drawn as SVG from a list of shapes, so a chart
in a lesson and a chart on a card come from one place.

  · CHARTS   chart id -> (what it says in words, width, height, shapes)
  · place    <!--flow:id--> in a lesson or a question becomes that chart;
             build_drill.py calls it, and an unknown id refuses the build

Shapes: start (rounded), io (slanted), box, ask (diamond), each with a centre and a
half-width; line, a path of points that ends in an arrowhead unless told not to;
word, a loose T or F beside an arrow. Colours come from the page's own variables,
so a chart follows the theme. What a chart means: it is a drawing, and nothing runs
it. A card that asks about one carries a C proof of the same steps.
"""

from __future__ import annotations

import html
import re

MARK = re.compile(r"<!--flow:([a-z0-9-]+)-->")
H = 17          # half the height of a start, io or box
ASK = 32        # half the height of a diamond


def _text(x: float, y: float, s: str, cls: str = "") -> str:
    return f'<text x="{x:g}" y="{y:g}"{cls}>{html.escape(s)}</text>'


def start(x, y, s, w=42):
    return f'<rect class="s" x="{x - w:g}" y="{y - H}" width="{2 * w:g}" height="{2 * H}" rx="{H}"/>' + _text(x, y, s)


def box(x, y, s, w=52):
    return f'<rect class="s" x="{x - w:g}" y="{y - H}" width="{2 * w:g}" height="{2 * H}"/>' + _text(x, y, s)


def io(x, y, s, w=62):
    return (f'<polygon class="s" points="{x - w + 8:g},{y - H} {x + w + 8:g},{y - H} {x + w - 8:g},{y + H} {x - w - 8:g},{y + H}"/>'
            + _text(x, y, s))


def ask(x, y, s, w=88):
    return f'<polygon class="s q" points="{x},{y - ASK} {x + w:g},{y} {x},{y + ASK} {x - w:g},{y}"/>' + _text(x, y, s)


def line(*pts, head=True):
    out = f'<polyline class="l" points="{" ".join(f"{a:g},{b:g}" for a, b in pts)}"/>'
    if head:
        (a, b), (x, y) = pts[-2], pts[-1]
        dx, dy = (x > a) - (x < a), (y > b) - (y < b)       # every last leg is straight across or straight down or up
        out += (f'<polygon class="h" points="{x:g},{y:g} {x - 9 * dx - 5 * dy:g},{y - 9 * dy - 5 * dx:g} '
                f'{x - 9 * dx + 5 * dy:g},{y - 9 * dy + 5 * dx:g}"/>')
    return out


def word(x, y, s):
    return _text(x, y, s, ' class="w"')


CHARTS = {
    # ---- round 4, the lesson ------------------------------------------------
    "fee": ("Start. Read total. Is total at least 500? True: fee = 0. False: is total at least 200? True: fee = 20. "
            "False: fee = 50. All three lead to print fee, then stop.", 360, 474, [
        line((104, 37), (104, 58)), line((104, 92), (104, 118)),
        line((192, 150), (222, 150)), line((104, 182), (104, 218)),
        line((192, 250), (222, 250)), line((104, 282), (104, 318)), line((104, 352), (104, 378)),
        line((326, 150), (348, 150), (348, 395), (174, 395)), line((326, 250), (348, 250), head=False),
        line((104, 412), (104, 438)),
        start(104, 20, "Start"), io(104, 75, "read total"), ask(104, 150, "total ≥ 500"), box(274, 150, "fee = 0"),
        ask(104, 250, "total ≥ 200"), box(274, 250, "fee = 20"), box(104, 335, "fee = 50"), io(104, 395, "print fee"),
        start(104, 455, "Stop"),
        word(206, 139, "T"), word(206, 239, "T"), word(118, 199, "F"), word(118, 299, "F")]),
    "skip": ("r = 0. Is x greater than 10? False: r = 2, then print r. True: is y greater than 5? True: r = 1, then print r. "
             "False: go straight to print r, with no box on the way.", 360, 300, [
        line((90, 37), (90, 68)), line((90, 132), (90, 173)), line((90, 207), (90, 258)),
        line((154, 100), (196, 100)), line((260, 132), (260, 173)), line((260, 207), (260, 275), head=False),
        line((324, 100), (348, 100), (348, 275), (160, 275)),
        box(90, 20, "r = 0"), ask(90, 100, "x > 10", 64), ask(260, 100, "y > 5", 64), box(90, 190, "r = 2"),
        box(260, 190, "r = 1"), io(90, 275, "print r"),
        word(172, 89, "T"), word(104, 149, "F"), word(274, 149, "T"), word(336, 89, "F")]),
    # ---- round 4, the cards -------------------------------------------------
    "choose": ("Is p greater than q? True: is q greater than 0? True: k = 1. False: nothing. "
               "False: is p greater than 0? True: k = 2. False: nothing. All four paths meet at print k.", 360, 340, [
        line((116, 36), (94, 36), (94, 98)), line((244, 36), (266, 36), (266, 98)),
        line((94, 162), (94, 203)), line((266, 162), (266, 203)),
        line((94, 237), (94, 270), (180, 270), (180, 298)), line((266, 237), (266, 270), (180, 270), head=False),
        line((30, 130), (12, 130), (12, 270), (94, 270), head=False), line((330, 130), (348, 130), (348, 270), (266, 270), head=False),
        ask(180, 36, "p > q", 64), ask(94, 130, "q > 0", 64), ask(266, 130, "p > 0", 64),
        box(94, 220, "k = 1"), box(266, 220, "k = 2"), io(180, 315, "print k"),
        word(104, 25, "T"), word(256, 25, "F"), word(108, 179, "T"), word(280, 179, "T"), word(20, 119, "F"), word(341, 119, "F")]),
    "steps": ("Is n even? True: n = n / 2. False: is n greater than 5? True: n = n - 5. False: n = n * 3. "
              "All three lead to print n.", 360, 312, [
        line((192, 36), (220, 36)), line((104, 68), (104, 104)), line((192, 136), (220, 136)), line((104, 168), (104, 203)),
        line((104, 237), (104, 273)), line((332, 36), (350, 36), (350, 290), (174, 290)), line((332, 136), (350, 136), head=False),
        ask(104, 36, "n % 2 == 0"), box(276, 36, "n = n / 2", 56), ask(104, 136, "n > 5"), box(276, 136, "n = n - 5", 56),
        box(104, 220, "n = n * 3", 56), io(104, 290, "print n"),
        word(205, 25, "T"), word(118, 85, "F"), word(205, 125, "T"), word(118, 185, "F")]),
    "fare": ("Is age less than 5? True: fare = 0. False: is age at least 60? True: fare = 15. False: fare = 30. "
             "All three lead to a second question. Is day equal to 7? True: fare = fare + 5, then print fare. "
             "False: go straight to print fare.", 360, 446, [
        line((192, 36), (222, 36)), line((104, 68), (104, 104)), line((192, 136), (222, 136)), line((104, 168), (104, 203)),
        line((104, 237), (104, 288)), line((326, 36), (346, 36), (346, 262), (104, 262), head=False),
        line((326, 136), (346, 136), head=False),
        line((174, 320), (200, 320)), line((104, 352), (104, 403)), line((274, 337), (274, 420), (174, 420)),
        ask(104, 36, "age < 5"), box(274, 36, "fare = 0"), ask(104, 136, "age ≥ 60"), box(274, 136, "fare = 15"),
        box(104, 220, "fare = 30"), ask(104, 320, "day == 7", 70), box(274, 320, "fare = fare + 5", 74), io(104, 420, "print fare"),
        word(206, 25, "T"), word(118, 85, "F"), word(206, 125, "T"), word(118, 185, "F"), word(187, 309, "T"), word(118, 371, "F")]),
    # ---- round 5, the lesson ------------------------------------------------
    "halve": ("Start. Read n. steps = 0. Is n greater than 1? True: n = n / 2, then steps = steps + 1, then an arrow back up "
              "to the question. False: print steps, then stop.", 360, 420, [
        line((124, 37), (124, 58)), line((124, 92), (124, 118)), line((124, 152), (124, 208)),
        line((124, 272), (124, 308)), line((124, 342), (124, 368)),
        line((40, 385), (14, 385), (14, 180), (124, 180), head=False), line((188, 240), (214, 240)), line((284, 257), (284, 308)),
        start(124, 20, "Start"), io(124, 75, "read n"), box(124, 135, "steps = 0", 56), ask(124, 240, "n > 1", 64),
        box(124, 325, "n = n / 2", 56), box(124, 385, "steps = steps + 1", 84), io(284, 240, "print steps", 62), start(284, 325, "Stop"),
        word(138, 289, "T"), word(200, 229, "F"),
        '<polygon class="h" points="124,180 115,175 115,185"/>']),
    # ---- round 5, the cards -------------------------------------------------
    "sum": ("s = 0. i = 1. Is i at most 7? True: s = s + i, then i = i + 3, then an arrow back up to the question. "
            "False: print s.", 360, 336, [
        line((124, 37), (124, 58)), line((124, 92), (124, 138)), line((124, 202), (124, 228)), line((124, 262), (124, 288)),
        line((68, 305), (14, 305), (14, 115), (124, 115), head=False), line((188, 170), (214, 170)),
        box(124, 20, "s = 0"), box(124, 75, "i = 1"), ask(124, 170, "i ≤ 7", 64), box(124, 245, "s = s + i", 56),
        box(124, 305, "i = i + 3", 56), io(284, 170, "print s"),
        word(138, 214, "T"), word(200, 159, "F"),
        '<polygon class="h" points="124,115 115,110 115,120"/>']),
    "below": ("Read k. Print k. k = k * 3. Is k less than 20? True: an arrow back up to print k. False: stop.", 360, 340, [
        line((150, 37), (150, 78)), line((150, 112), (150, 143)), line((150, 177), (150, 208)), line((150, 272), (150, 303)),
        line((86, 240), (30, 240), (30, 57), (150, 57), head=False),
        io(150, 20, "read k"), io(150, 95, "print k"), box(150, 160, "k = k * 3", 56), ask(150, 240, "k < 20", 64), start(150, 320, "Stop"),
        word(74, 229, "T"), word(164, 287, "F"),
        '<polygon class="h" points="150,57 141,52 141,62"/>']),
    "sevens": ("c = 0. Is n greater than 0? False: print c. True: is n % 10 equal to 7? True: c = c + 1, then n = n / 10. "
               "False: go straight to n = n / 10. Then an arrow back up to the first question.", 360, 366, [
        line((116, 37), (116, 88)), line((116, 152), (116, 188)), line((116, 252), (116, 318)),
        line((206, 220), (226, 220)), line((282, 237), (282, 335), (172, 335)),
        line((60, 335), (12, 335), (12, 62), (116, 62), head=False), line((180, 120), (212, 120)),
        box(116, 20, "c = 0"), ask(116, 120, "n > 0", 64), ask(116, 220, "n % 10 == 7", 90), box(282, 220, "c = c + 1", 56),
        box(116, 335, "n = n / 10", 56), io(282, 120, "print c"),
        word(130, 169, "T"), word(194, 109, "F"), word(214, 209, "T"), word(130, 270, "F"),
        '<polygon class="h" points="116,62 107,57 107,67"/>']),
}


def chart(cid: str) -> str:
    say, w, h, parts = CHARTS[cid]
    return (f'<figure class="flow"><svg viewBox="0 0 {w} {h}" role="img" aria-label="Flowchart. {html.escape(say)}">'
            + "".join(parts) + "</svg></figure>")


def place(text: str, used: set[str] | None = None) -> str:
    def one(m: re.Match) -> str:
        if m.group(1) not in CHARTS:
            raise KeyError(f"no flowchart {m.group(1)!r} in drill/flow.py")
        if used is not None:
            used.add(m.group(1))
        return chart(m.group(1))
    return MARK.sub(one, text)


if __name__ == "__main__":
    for cid, (say, w, h, parts) in CHARTS.items():
        xs = [float(a) for p in parts for a, _ in re.findall(r"(-?[\d.]+),(-?[\d.]+)", p)]
        ys = [float(b) for p in parts for _, b in re.findall(r"(-?[\d.]+),(-?[\d.]+)", p)]
        assert min(xs) >= 0 and max(xs) <= w and min(ys) >= 0 and max(ys) <= h, (cid, min(xs), max(xs), min(ys), max(ys))
    print(f"flow: {len(CHARTS)} charts, every point inside its frame")
