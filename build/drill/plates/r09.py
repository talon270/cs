"""
PLATES · r09 · searching and sorting
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
gdb's values, or the program's output. The row of chests is round 6's array;
the inserter reaches into the chest its index names, and every swap goes
through a third chest, as in r06.loops.

  · r09.linear   an inserter checks the chests one by one (gdb)
  · r09.binary   low and high close in on the key; mid's inserter reads the middle (gdb)
  · r09.trace    the deck's two searches, one row of the trace table per pass (gdb)
  · r09.select   find the smallest, then one swap to the front (gdb)
  · r09.bubble   neighbours swap; a pass with no swap ends the sort (gdb)
  · r09.insert   take the next item, shift the larger ones right (gdb)
  · r09.compare  each sort's comparisons on the same three rows, printed

Every proof but r09.compare is the lesson's own cell, read from
learn/r09.html, so the plate and the lesson can never show different code.
Two of them call a function twice in one printf; gcc works the calls out
right to left, and the notes say so: C leaves that order open.
"""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Callable

from machines import (START_NOTE, T, Plate, Proof, cell, chest, chest_frames, el, inserter, lamp, listing, lookup,
                      out_box, sign, spot, stateful, svg, txt)

LESSON = Path(__file__).resolve().parent.parent / "learn" / "r09.html"
CELLS = [html.unescape(c) for c in re.findall(r'<pre class="code"><code>(.*?)</code></pre>',
                                               # Idea 9, testing, has no plate: its cells come after these six.
                                               LESSON.read_text(encoding="utf-8").split('<h3 data-id="r09.testing">')[0], re.S)]
if len(CELLS) != 6:
    raise ValueError(f"learn/r09.html holds {len(CELLS)} code cells, not the 6 these plates prove")

NEXT = "The highlighted line runs next."
ONE_LINE = ("The for headers are on one line, as the lesson writes them: gdb stops once per line, so the start, "
            "the check and the step run as one step, and gdb never records the value that ends a loop.")
ORDER = ("gcc works out a call's arguments right to left. C leaves that order open: another compiler may make "
         "the calls the other way round, and the line printed is the same.")


def val(step: dict, name: str) -> str | None:
    """gdb's value for a chest's variable in one step, or None when it does not exist."""
    rec = lookup(step, name)
    return None if rec is None else rec["v"]


def frames(steps: list, chests: list[tuple[str, str]],
           notes: Callable[[dict | None, dict, dict | None], dict]) -> dict:
    """chest_frames, with the rest of each state written from whole recorded
    steps: notes(step that ran, step about to run, the one after) sees every
    frame. The step that ran is None at the start."""
    spec = chest_frames(steps, chests, lambda *_: {})
    for i, step in enumerate(steps):
        nxt = steps[i + 1] if i + 1 < len(steps) else None
        spec["states"][str(i)].update(notes(steps[i - 1] if i else None, step, nxt))
    return spec


def unknown(pid: str, ran: int | None, now: int | None) -> ValueError:
    return ValueError(f"{pid}: no note for line {ran} running before line {now}")


def marker(cx: float, y: float, k: str, label: str, label_y: float) -> str:
    """r03's ptr arrow, pointing up at the chest above it, with its label: it
    moves only by the transform a state gives it, like the inserter."""
    a, _ = stateful(k, "ptr", style="transform:translate(0px,0px)")
    return (f'<g {a}><polygon points="{cx - 7:g},{y + 16:g} {cx + 7:g},{y + 16:g} {cx:g},{y:g}"/>'
            + txt(cx, label_y, label) + "</g>")


def frames_readout(lines: list[str], legend: str, extra: str = "") -> str:
    return (listing(lines) + extra + el("p", "note", "", "note") + out_box()
            + f'<p class="legend">{legend}</p>')


def row_values(steps: list, name: str) -> list[str]:
    """An array's values as gdb read them once it exists: the row the chests hold."""
    for s in steps:
        v = val(s, name)
        if v is not None:
            return v
    raise ValueError(f"gdb never recorded {name}")


# --- 1 · linear search: one chest at a time -------------------------------------------------

LIN_LINES = CELLS[0].split("\n")
LINEAR = Proof(CELLS[0], trace=True)
LIN_X, LIN_DX = 96, 52            # chest a[k] at LIN_X + LIN_DX * k, 48 wide; the inserter follows i by LIN_DX


def lin_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    n = len(row_values(steps, "main:a"))
    calls = 0

    def notes(prev: dict | None, step: dict, nxt: dict | None) -> dict:
        nonlocal calls
        ran, now = (prev or {}).get("line"), step["line"]
        i, key = val(step, "find:i"), val(step, "find:key")
        st: dict = {"ins": {"s": f"transform:translate({LIN_DX * int(i or 0)}px,0px)",
                            **({"c": "ghost"} if i is None else {"c": "on"} if now == 6 else {})}}
        if ran == 6 and now == 7:
            st["lm"] = {"c": "on"}
        if ran is None:
            t = START_NOTE
        elif ran == 12:
            t = "main has begun."
        elif ran == 13:
            t = f"a holds {' '.join(val(step, 'main:a'))}: {n} chests in a row."
        elif now == 5 and val(prev, "find:key") is None:
            calls += 1
            t = (f"printf needs both results, so find runs twice. gcc calls find(a, 6, {key}) first: it works out "
                 "a call's arguments right to left, and C leaves that order open.") if calls == 1 else (
                f"find returned. Now the other call: find(a, 6, {key}).")
        elif ran == 9 and now == 5:
            calls += 1
            t = f"find returned. Now the other call: find(a, 6, {key})."
        elif ran == 5 and now == 6 and val(prev, "find:i") is None:
            t = f"The start set i to {i}: the inserter stands over a[{i}]."
        elif ran == 5 and now == 6:
            t = f"i++ made i {i}, and i < n is true: the inserter moves on to a[{i}]."
        elif ran == 5:
            t = ("i++, and then i < n failed: no chest is left to check. i belonged to the loop, so it is gone. "
                 "gdb never recorded the i that failed.")
        elif ran == 6 and now == 7:
            t = f"a[{i}] holds {key}, the key: a match, and the lamp lights."
        elif ran == 6:
            t = f"a[{val(prev, 'find:i')}] holds {val(prev, 'main:a')[int(val(prev, 'find:i'))]}, not {key}: no match, so the loop goes on."
        elif ran == 7:
            t = f"return i handed back {val(prev, 'find:i')} and left find at once: the first match wins."
        elif ran == 8:
            t = "return -1 ran only because the loop ended with no match."
        elif ran == 9:
            t = f"Both calls have returned, and printf printed {step['out'].strip()}."
        elif ran == 15:
            t = "return 0 ends main."
        elif ran == 16:
            t = "The program has ended."
        else:
            raise unknown("r09.linear", ran, now)
        st["note"] = {"t": t}
        return st

    chests = [("find:key", "ck"), ("find:i", "ci")] + [(f"main:a[{k}]", f"a{k}") for k in range(n)]
    return frames(steps, chests, notes)


def lin_draw(runs: list) -> str:
    n = len(row_values(runs[0]["steps"], "main:a"))
    body = [chest(8, 24, "ck", "", "key", w=64, h=56), chest(8, 120, "ci", "", "i", w=64, h=56)]
    body += [chest(LIN_X + LIN_DX * k, 104, f"a{k}", "", f"a[{k}]", w=48, h=56) for k in range(n)]
    body += [lamp(384, 28, "lm", s=24), txt(364, 33, "a[i] == key", anchor="end"),
             inserter(LIN_X + 24, 72, "ins")]
    return svg(17 * T, 9 * T, "Chests key and i, a row of six chests a[0] to a[5], an inserter over the row, and a "
               "lamp for a[i] == key", "".join(body))


LINEAR_PLATE = Plate(
    "r09.linear", "frames", "Linear search: an inserter checks the chests one by one.",
    "Step through the lesson's program. find moves its inserter along the row, one chest a pass, and the lamp "
    "lights at the first chest that holds the key.",
    "An inserter can see a whole chest's contents at a glance. find compares one value at a time, and in the "
    "worst case, a key that is not there, it compares every chest in the row.",
    LINEAR, lin_draw, lin_states,
    lambda runs: frames_readout(LIN_LINES, f"{NEXT} The inserter is outlined when the next line reads a[i]. "
                                           f"{ONE_LINE} {ORDER}"))


# --- 2 · binary search: low and high close in ------------------------------------------------

BIN_LINES = CELLS[1].split("\n")
BINARY = Proof(CELLS[1], trace=True)
BIN_X, BIN_DX, BIN_W = 12, 49, 44      # chest a[k] at BIN_X + BIN_DX * k
BIN_TOP = (("bin_search:key", "ck", "key"), ("bin_search:low", "cl", "low"), ("bin_search:mid", "cm", "mid"),
           ("bin_search:high", "ch", "high"))


def bin_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    n = len(row_values(steps, "main:a"))
    calls = 0

    def notes(prev: dict | None, step: dict, nxt: dict | None) -> dict:
        nonlocal calls
        ran, now = (prev or {}).get("line"), step["line"]
        key, low, high, mid = (val(step, f"bin_search:{v}") for v in ("key", "low", "high", "mid"))
        a = val(step, "main:a")
        st: dict = {"ins": {"s": f"transform:translate({BIN_DX * int(mid or 0)}px,0px)",
                            **({"c": "ghost"} if mid is None else {"c": "on"} if now in (8, 10) else {})}}
        for name, v in (("ml", low), ("mh", high)):
            st[name] = {"s": f"transform:translate({BIN_DX * int(v or 0)}px,0px)", **({"c": "gone"} if v is None else {})}
        if low is not None:
            for k in range(n):
                if not int(low) <= k <= int(high):
                    st[f"a{k}"] = {"c": "ghost"}      # thrown away: outside low..high
        if ran == 8 and now == 9:
            st["lm"] = {"c": "on"}
        pmid = val(prev, "bin_search:mid") if prev else None
        if ran is None:
            t = START_NOTE
        elif ran == 19:
            t = "main has begun."
        elif ran == 20:
            t = f"a holds {' '.join(a)}: sorted, smallest first."
        elif now == 5 and val(prev, "bin_search:key") is None:
            calls += 1
            t = (f"printf needs three results, so bin_search runs three times. gcc calls bin_search(a, 8, {key}) "
                 "first: it works out a call's arguments right to left, and C leaves that order open."
                 if calls == 1 else f"bin_search returned. The next call searches for {key}.")
        elif ran == 5:
            t = f"low = {low} and high = {high}: the whole row is in range."
        elif ran == 6 and now == 7:
            t = f"{low} <= {high} is true: chests a[{low}] to a[{high}] are still in range."
        elif ran == 6:
            t = f"{low} <= {high} is false: high has fallen below low, so no chest is left in range."
        elif ran == 7:
            t = f"mid = {mid}, the middle of the range. The inserter reaches into a[{mid}]."
        elif ran == 8 and now == 9:
            t = f"a[{mid}] holds {a[int(mid)]}, the key: found, and the lamp lights."
        elif ran == 8:
            t = f"a[{mid}] holds {a[int(mid)]}, not {key}."
        elif ran == 10 and now == 11:
            t = f"{key} < {a[int(mid)]} is true: the key can only be left of mid."
        elif ran == 10:
            t = f"{key} < {a[int(mid)]} is false: the key can only be right of mid."
        elif ran == 11:
            t = f"high = mid - 1 made high {high}: a[{pmid}] and every chest right of it are out of range."
        elif ran == 13:
            t = f"low = mid + 1 made low {low}: a[{pmid}] and every chest left of it are out of range."
        elif ran == 9:
            t = f"return mid handed back {pmid}."
        elif ran == 15:
            t = f"return -1: no chest held {val(prev, 'bin_search:key')}."
        elif ran == 16:
            t = f"All three calls have returned, and printf printed {step['out'].strip()}."
        elif ran == 22:
            t = "return 0 ends main."
        elif ran == 23:
            t = "The program has ended."
        else:
            raise unknown("r09.binary", ran, now)
        st["note"] = {"t": t}
        return st

    chests = [(name, k) for name, k, _ in BIN_TOP] + [(f"main:a[{k}]", f"a{k}") for k in range(n)]
    return frames(steps, chests, notes)


def bin_draw(runs: list) -> str:
    n = len(row_values(runs[0]["steps"], "main:a"))
    # 52 wide, 60 apart: the four end at 240, clear of the lamp's label from 247.
    body = [chest(8 + 60 * c, 4, k, "", name, w=52, h=52) for c, (_, k, name) in enumerate(BIN_TOP)]
    body += [chest(BIN_X + BIN_DX * k, 128, f"a{k}", "", f"a[{k}]", w=BIN_W, h=56) for k in range(n)]
    c0 = BIN_X + BIN_W / 2
    body += [lamp(384, 28, "lm", s=24), txt(364, 33, "a[mid] == key", anchor="end"), inserter(c0, 96, "ins"),
             marker(c0 - 9, 210, "ml", "low", 244), marker(c0 + 9, 210, "mh", "high", 266)]
    return svg(17 * T, 12 * T, "Chests key, low, mid and high; a sorted row of eight chests; an inserter over the "
               "row at mid, and two markers under it for low and high", "".join(body))


BINARY_PLATE = Plate(
    "r09.binary", "frames", "Binary search: low and high close in on the key.",
    "Step through the lesson's program. Each pass, the inserter reads the chest at mid; the half that cannot hold "
    "the key fades, and low or high jumps past mid.",
    "The faded chests are still there and still hold their values: the search only stops looking at them. That is "
    "safe only because the row is sorted; on an unsorted row the faded half may hold the key.",
    BINARY, bin_draw, bin_states,
    lambda runs: frames_readout(BIN_LINES, f"{NEXT} The inserter is outlined when the next line reads a[mid]; a "
                                           "chest outside low..high is faded. The lamp is a[mid] == key. "
                                           f"{ORDER}"))


# --- 3 · tracing binary search: one row per pass ---------------------------------------------

TRACE_LINES = CELLS[2].split("\n")
TRACE = Proof(CELLS[2], trace=True)
TRACE_TOP = (("k", "ck"), ("low", "cl"), ("high", "ch"), ("mid", "cm"), ("found", "cf"))
CELL_X, CELL_DX = 12, 49           # cell A[k] at CELL_X + CELL_DX * k, 44 wide


def trace_rows(steps: list) -> list[int]:
    """The line of each row the table gets: a printf of the loop (7) or a result (12)."""
    return [a["line"] for a, b in zip(steps, steps[1:]) if a["line"] in (7, 12)]


def trace_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    A = row_values(steps, "A")
    rows: dict[str, str] = {}
    done = 0

    def notes(prev: dict | None, step: dict, nxt: dict | None) -> dict:
        nonlocal done
        ran, now = (prev or {}).get("line"), step["line"]
        k, low, high, mid, found, t_ = (val(step, v) for v in ("k", "low", "high", "mid", "found", "t"))
        new: set[str] = set()
        if ran == 7:
            done += 1
            for col, v in (("k", k), ("l", low), ("h", high), ("m", mid), ("a", A[int(mid)])):
                rows[f"{col}{done}"] = v
                new.add(f"{col}{done}")
        elif ran == 12:
            done += 1
            rows[f"k{done}"] = val(prev, "k")       # k's scope has ended by the next step
            rows[f"r{done}"] = step["out"].splitlines()[-1]
            new |= {f"k{done}", f"r{done}"}
        st: dict = {key: {"t": v, **({"c": "new"} if key in new else {})} for key, v in rows.items()}
        if low is not None:
            for c in range(len(A)):
                if not int(low) <= c <= int(high):
                    st[f"A{c}"] = {"c": "ghost"}
                elif mid is not None and c == int(mid):
                    st[f"A{c}"] = {"c": "new"}
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"A holds the deck's {len(A)} sorted values."
        elif ran == 2:
            t = f"keys holds the two searches: {' '.join(val(step, 'keys'))}."
        elif ran == 3 and now == 4:
            t = f"t is {t_}: the next line takes keys[{t_}]."
        elif ran == 3:
            t = "t++, and then t < 2 failed: both searches are done."
        elif ran == 4:
            t = f"k = {k}. low = {low} and high = {high} cover the whole row; found is {found}."
        elif ran == 5 and now == 6:
            t = f"{low} <= {high} is true: the range still holds values."
        elif ran == 5:
            t = f"{low} <= {high} is false: the range is empty, and found is still {found}."
        elif ran == 6:
            t = f"mid = {mid}."
        elif ran == 7:
            t = "printf wrote this pass's line: one row of the trace table."
        elif ran == 8 and now == 12:
            t = f"A[mid] is {k}: found = 1, and break leaves the while at once."
        elif ran == 8:
            t = f"A[mid] is {A[int(mid)]}, not {k}."
        elif ran == 9 and now == 5:
            t = f"{k} < {A[int(val(prev, 'mid'))]} is true, so high = mid - 1 made high {high}."
        elif ran == 9:
            t = f"{k} < {A[int(mid)]} is false, so the else runs."
        elif ran == 10:
            t = f"low = mid + 1 made low {low}."
        elif ran == 12:
            t = "printf wrote the result line, the last row for this key."
        else:
            raise unknown("r09.trace", ran, now)
        st["note"] = {"t": t}
        return st

    return frames(steps, list(TRACE_TOP), notes)


def trace_draw(runs: list) -> str:
    A = row_values(runs[0]["steps"], "A")
    body = [chest(8 + 80 * c, 8, k, "", name, w=72, h=52) for c, (name, k) in enumerate(TRACE_TOP)]
    for c, v in enumerate(A):
        x = CELL_X + CELL_DX * c
        body += [cell(x, 112, 44, 36, f"A{c}", v), txt(x + 22, 168, f"[{c}]", "entry")]
    return svg(17 * T, 8 * T, "Chests k, low, high, mid and found over the eight sorted values of A",
               "".join(body))


def trace_table(runs: list) -> str:
    rows = ""
    for r, line in enumerate(trace_rows(runs[0]["steps"]), 1):
        # A pass row fills low to A[mid]; a result row fills only the result.
        cols = "klhma" if line == 7 else "kr"
        rows += "<tr>" + "".join(f"<td>{el('span', f'{c}{r}', '') if c in cols else ''}</td>" for c in "klhmar") + "</tr>"
    return ("<table><tr><th>k</th><th>low</th><th>high</th><th>mid</th><th>A[mid]</th><th>result</th></tr>"
            f"{rows}</table>")


TRACE_PLATE = Plate(
    "r09.trace", "frames", "Each pass of the search writes one row of the trace table.",
    "Step through the deck's example: 14, then 21. Every printf in the loop fills a row with low, high, mid and "
    "A[mid]; each search ends with a result row.",
    "The program prints its own trace here, so the table and the output agree line for line. In an exam you fill "
    "the table by hand, in the order the lines run; the program keeps no record of its passes.",
    TRACE, trace_draw, trace_states,
    lambda runs: frames_readout(TRACE_LINES, f"{NEXT} Values outside low..high fade; the cell at mid is outlined.",
                                trace_table(runs)))


# --- 4 · selection sort: find the smallest, swap it to the front -----------------------------

SEL_LINES = CELLS[3].split("\n")
SELECT = Proof(CELLS[3], trace=True)
SEL_X, SEL_DX = 24, 76            # chest a[k] at SEL_X + SEL_DX * k, 56 wide
SEL_TOP = (("i", "ci"), ("j", "cj"), ("pos", "cp"), ("t", "ct"))
SEL_READS = {"i": (10, 11), "j": (8,)}      # the lines that reach into a[i] and a[j]


def sel_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    n = len(row_values(steps, "main:a"))

    def notes(prev: dict | None, step: dict, nxt: dict | None) -> dict:
        ran, now = (prev or {}).get("line"), step["line"]
        i, j, pos, t_ = (val(step, f"selection_sort:{v}") for v in ("i", "j", "pos", "t"))
        a = val(step, "main:a")
        st: dict = {}
        for name, v in (("i", i), ("j", j)):
            st[f"in{name}"] = {"s": f"transform:translate({SEL_DX * int(v or 0)}px,0px)",
                               **({"c": "ghost"} if v is None else {"c": "on"} if now in SEL_READS[name] else {})}
        st["mp"] = {"s": f"transform:translate({SEL_DX * int(pos or 0)}px,0px)", **({"c": "gone"} if pos is None else {})}
        if ran == 8 and now == 9:
            st["lm"] = {"c": "on"}
        pj, ppos = (val(prev, f"selection_sort:{v}") if prev else None for v in ("j", "pos"))
        if ran is None:
            t = START_NOTE
        elif ran == 17:
            t = "main has begun."
        elif ran == 18:
            t = f"a holds {' '.join(a)}."
        elif ran == 19:
            t = "selection_sort gets a's stop, so every swap it makes lands in main's row."
        elif ran == 5 and now == 6 and val(prev, "selection_sort:i") is None:
            t = f"The start set i to {i}: a[{i}] is the place the smallest value goes."
        elif ran == 5 and now == 6:
            t = f"i++ made i {i}: a[0] to a[{int(i) - 1}] are sorted and stay put. The next smallest goes in a[{i}]."
        elif ran == 5:
            t = "i++, and then i < n - 1 failed: the last chest has nowhere else to be, so the row is sorted."
        elif ran == 6:
            t = f"pos = i: until a smaller value turns up, the smallest is a[{pos}], which holds {a[int(pos)]}."
        elif ran == 7 and now == 8:
            t = f"j = {j}: the inserter j checks a[{j}] against the smallest so far."
        elif ran == 7:
            t = f"j++, and then j < n failed: the search is over, and the smallest is a[{pos}], which holds {a[int(pos)]}."
        elif ran == 8 and now == 9:
            t = f"a[{j}] holds {a[int(j)]}, less than a[{pos}]'s {a[int(pos)]}: the lamp lights."
        elif ran == 8:
            t = f"a[{pj}] holds {a[int(pj)]}, not less than a[{pos}]'s {a[int(pos)]}."
        elif ran == 9:
            t = f"pos = j: the smallest so far is now a[{pos}], {a[int(pos)]}. The marker moves."
        elif ran == 10:
            t = f"t = a[i] copied {t_} into t. Only now, after the search, does the swap begin: one swap a pass."
        elif ran == 11:
            t = f"a[i] = a[pos] put {a[int(i)]} in a[{i}]: the front of the unsorted part."
        elif ran == 12:
            t = (f"a[pos] = t put {a[int(ppos)]} in a[{ppos}]: the swap is done." if ppos != i else
                 f"pos was i: the value was already in place, and the swap copied it over itself.")
        elif ran == 13:
            t = "The pass ends; t and pos are gone, and i++ runs next."
        elif ran == 14:
            t = f"selection_sort has returned. main's row holds {' '.join(a)}."
        elif ran in (20, 21):
            t = "The loop prints the row." if ran == 20 else f"printf printed a[{val(prev, 'i')}]."
        elif ran == 22:
            t = 'printf("\\n") ended the line.'
        elif ran == 23:
            t = "return 0 ends main."
        elif ran == 24:
            t = "The program has ended."
        else:
            raise unknown("r09.select", ran, now)
        st["note"] = {"t": t}
        return st

    chests = [(f"selection_sort:{v}", k) for v, k in SEL_TOP] + [(f"main:a[{k}]", f"a{k}") for k in range(n)]
    return frames(steps, chests, notes)


def sel_draw(runs: list) -> str:
    n = len(row_values(runs[0]["steps"], "main:a"))
    body = [chest(8 + 80 * c, 4, k, "", name, w=64, h=52) for c, (name, k) in enumerate(SEL_TOP)]
    body += [chest(SEL_X + SEL_DX * k, 152, f"a{k}", "", f"a[{k}]", w=56, h=56) for k in range(n)]
    c0 = SEL_X + 28
    body += [lamp(24, 284, "lm", s=24), txt(44, 289, "a[j] < a[pos]", anchor="start"),
             inserter(c0 - 15, 122, "ini", "i"), inserter(c0 + 15, 122, "inj", "j")]
    a, _ = stateful("mp", "ptr", style="transform:translate(0px,0px)")
    body.append(f'<g {a}><polygon points="{c0 - 7:g},250 {c0 + 7:g},250 {c0:g},234"/>'
                + txt(c0 + 12, 248, "pos", anchor="start") + "</g>")
    return svg(17 * T, 13 * T, "Chests i, j, pos and t; a row of five chests; inserters i and j over the row, a "
               "marker for pos under it, and a lamp for a[j] < a[pos]", "".join(body))


SELECT_PLATE = Plate(
    "r09.select", "frames", "Selection sort: find the smallest, then one swap to the front.",
    "Step through the lesson's program. Inserter j walks the unsorted part while the marker keeps the smallest "
    "so far; only when j has finished does the swap through t put it in a[i].",
    "A factory would pick the smallest item up and carry it. C has no hand: the swap is three copies through t, "
    "and the search reads every remaining chest even when the row is already sorted.",
    SELECT, sel_draw, sel_states,
    lambda runs: frames_readout(SEL_LINES, f"{NEXT} An inserter is outlined when the next line reads its chest; "
                                           "the marker under the row is pos. The lamp is a[j] &lt; a[pos]. "
                                           + ONE_LINE))


# --- 5 · bubble sort: neighbours swap, and a quiet pass stops it ------------------------------

BUB_LINES = CELLS[4].split("\n")
BUBBLE = Proof(CELLS[4], trace=True)
BUB_X, BUB_DX = 40, 72            # chest a[k] at BUB_X + BUB_DX * k, 56 wide
BUB_TOP = (("i", "ci"), ("j", "cj"), ("t", "ct"), ("swapped", "cs"), ("passes", "cp"))


def bub_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    n = len(row_values(steps, "main:a"))

    def notes(prev: dict | None, step: dict, nxt: dict | None) -> dict:
        ran, now = (prev or {}).get("line"), step["line"]
        i, j, t_, sw, passes = (val(step, f"bubble_sort:{v}") for v in ("i", "j", "t", "swapped", "passes"))
        a = val(step, "main:a")
        pj = val(prev, "bubble_sort:j") if prev else None
        st: dict = {"ins": {"s": f"transform:translate({BUB_DX * int(j or 0)}px,0px)",
                            **({"c": "ghost"} if j is None else {"c": "on"} if now in (10, 11, 12, 13) else {})}}
        if ran == 10 and now == 11:
            st["lm"] = {"c": "on"}
        if ran is None:
            t = START_NOTE
        elif ran == 23:
            t = "main has begun."
        elif ran == 24:
            t = f"a holds {' '.join(a)}."
        elif ran == 25:
            t = "bubble_sort gets a's stop, so its swaps land in main's row."
        elif ran == 5:
            t = f"passes = {passes}."
        elif ran == 6 and now == 7 and val(prev, "bubble_sort:i") is None:
            t = f"The start set i to {i}: pass 1 begins."
        elif ran == 6 and now == 7:
            t = f"i++ made i {i}: the last {i} chests hold the largest values in order, and this pass skips them."
        elif ran == 6:
            t = "i++, and then i < n - 1 failed: every pass has run."
        elif ran == 7:
            t = f"swapped = {sw}: no swap yet in this pass."
        elif ran == 8:
            t = f"passes++ made passes {passes}."
        elif ran == 9 and now == 10 and pj is None:
            t = f"The start set j to {j}: the inserters stand over a[{j}] and a[{int(j) + 1}]."
        elif ran == 9 and now == 10:
            t = f"j++ made j {j}: the inserters move one chest on."
        elif ran == 9:
            t = f"j++, and then j < n - 1 - i failed: this pass is over, and swapped is {sw}."
        elif ran == 10 and now == 11:
            t = f"a[{j}] holds {a[int(j)]}, more than a[{int(j) + 1}]'s {a[int(j) + 1]}: out of order, so they swap."
        elif ran == 10:
            t = f"a[{pj}] holds {a[int(pj)]} and a[{int(pj) + 1}] holds {a[int(pj) + 1]}: in order, no swap."
        elif ran == 11:
            t = f"t = a[j] copied {t_} into t."
        elif ran == 12:
            t = f"a[j] = a[j + 1] copied {a[int(j)]} into a[{j}]."
        elif ran == 13:
            t = f"a[j + 1] = t put {a[int(j) + 1]} in a[{int(j) + 1}]: the larger value moved one chest right."
        elif ran == 14:
            t = "swapped = 1: this pass changed the row."
        elif ran == 16 and now == 17:
            t = "!swapped is true: a whole pass made no swap, so the row is sorted."
        elif ran == 16:
            t = "swapped is 1: this pass moved something, so another pass runs."
        elif ran == 17:
            t = f"break leaves the outer loop early: {passes} passes instead of {n - 1}."
        elif ran == 19:
            t = f"return passes hands back {val(prev, 'bubble_sort:passes')}."
        elif ran == 20:
            t = f"bubble_sort has returned; p holds {val(step, 'main:p')}."
        elif ran in (26, 27):
            t = "The loop prints the row." if ran == 26 else f"printf printed a[{val(prev, 'main:i')}]."
        elif ran == 28:
            t = "printf printed the passes."
        elif ran == 29:
            t = "return 0 ends main."
        elif ran == 30:
            t = "The program has ended."
        else:
            raise unknown("r09.bubble", ran, now)
        st["note"] = {"t": t}
        return st

    chests = [(f"bubble_sort:{v}", k) for v, k in BUB_TOP] + [(f"main:a[{k}]", f"a{k}") for k in range(n)]
    return frames(steps, chests, notes)


def bub_draw(runs: list) -> str:
    n = len(row_values(runs[0]["steps"], "main:a"))
    body = [chest(8 + 80 * c, 4, k, "", name, w=64, h=52) for c, (name, k) in enumerate(BUB_TOP)]
    body += [chest(BUB_X + BUB_DX * k, 152, f"a{k}", "", f"a[{k}]", w=56, h=56) for k in range(n)]
    c0 = BUB_X + 28
    pair = inserter(c0 + BUB_DX, 122, "", "j + 1")
    body += [inserter(c0, 122, "ins", "j", extra=_inner(pair)),
             lamp(24, 264, "lm", s=24), txt(44, 269, "a[j] > a[j + 1]", anchor="start")]
    return svg(17 * T, 12 * T, "Chests i, j, t, swapped and passes; a row of five chests; a pair of inserters over "
               "a[j] and a[j + 1], and a lamp for a[j] > a[j + 1]", "".join(body))


def _inner(g: str) -> str:
    """The second inserter's shapes without its own group, so it moves with the first."""
    return re.sub(r"^<g [^>]*>|</g>$", "", g)


BUBBLE_PLATE = Plate(
    "r09.bubble", "frames", "Bubble sort: neighbours swap, and a pass with no swap ends it.",
    "Step through the lesson's program. Two inserters walk the row together over a[j] and a[j + 1], and swap them "
    "when they are out of order. Each pass carries the largest value left to the end.",
    "A bubble rises by itself. Here every move is a comparison and three copies, and the sort only knows the row "
    "is sorted after a whole pass with no swap: the flag, not the row, stops it.",
    BUBBLE, bub_draw, bub_states,
    lambda runs: frames_readout(BUB_LINES, f"{NEXT} The inserters are outlined while the next line reads or "
                                           "writes their chests. The lamp is a[j] &gt; a[j + 1]. " + ONE_LINE))


# --- 6 · insertion sort: take the next, shift the larger ones right --------------------------

INS_LINES = CELLS[5].split("\n")
INSERT = Proof(CELLS[5], trace=True)
INS_X, INS_DX = 72, 56            # chest a[k] at INS_X + INS_DX * k, 48 wide; a[-1]'s spot one place left
INS_TOP = (("i", "ci"), ("key", "ck"), ("j", "cj"))


def ins_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    n = len(row_values(steps, "a"))

    def notes(prev: dict | None, step: dict, nxt: dict | None) -> dict:
        ran, now = (prev or {}).get("line"), step["line"]
        i, key, j = (val(step, v) for v in ("i", "key", "j"))
        a = val(step, "a")
        pj = val(prev, "j") if prev else None
        st: dict = {"ins": {"s": f"transform:translate({INS_DX * int(j or 0)}px,0px)",
                            **({"c": "ghost"} if j is None else {"c": "on"} if now in (4, 5) else {})}}
        if ran == 4 and now == 5:
            st["l1"], st["l2"] = {"c": "on"}, {"c": "on"}
        elif ran == 4 and pj == "-1":
            st["l2"] = {"c": "ghost"}           # j >= 0 failed, so a[j] was never read
        elif ran == 4:
            st["l1"] = {"c": "on"}
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"a holds {' '.join(a)}, and n is {val(step, 'n')}."
        elif ran == 2 and now == 3 and val(prev, "i") is None:
            t = f"The start set i to {i}: a[0] alone is a sorted part."
        elif ran == 2 and now == 3:
            t = f"i++ made i {i}: a[0] to a[{int(i) - 1}] are sorted, and a[{i}] is next."
        elif ran == 2:
            t = "i++, and then i < n failed: every item has been placed."
        elif ran == 3:
            t = f"key = a[i] took {key} into the hand; j = {j} starts just left of it."
        elif ran == 4 and now == 5:
            t = f"j >= 0 is true and a[{j}] holds {a[int(j)]}, more than {key}: it shifts right."
        elif ran == 4 and pj == "-1":
            t = ("j >= 0 is false: j is -1, past the start of the row. && stops there, so a[-1] is never read; "
                 "that is why j >= 0 comes first.")
        elif ran == 4:
            t = f"a[{j}] holds {a[int(j)]}, not more than {key}: the gap is at a[{int(j) + 1}]."
        elif ran == 5:
            t = f"a[j + 1] = a[j] copied {a[int(j) + 1]} one chest right, into a[{int(j) + 1}]."
        elif ran == 6:
            t = f"j-- made j {j}." + (" There is no chest a[-1]: the inserter stands past the row's start."
                                       if j == "-1" else "")
        elif ran == 8:
            t = f"a[j + 1] = key put {val(prev, 'key')} in the gap, a[{int(pj) + 1}]."
        elif ran == 10 and now == 11:
            t = "The loop prints the row." if val(prev, "i") is None else f"i++ made i {i}."
        elif ran == 10:
            t = "i++, and then i < n failed."
        elif ran == 11:
            t = f"printf printed a[{val(prev, 'i')}]."
        elif ran == 12:
            t = 'printf("\\n") ended the line.'
        else:
            raise unknown("r09.insert", ran, now)
        st["note"] = {"t": t}
        return st

    chests = list(INS_TOP) + [(f"a[{k}]", f"a{k}") for k in range(n)]
    return frames(steps, chests, notes)


def ins_draw(runs: list) -> str:
    n = len(row_values(runs[0]["steps"], "a"))
    body = [chest(8 + 80 * c, 4, k, "", name, w=64, h=52) for c, (name, k) in enumerate(INS_TOP)]
    body.append(spot(INS_X - INS_DX, 152, 48, 56, "", "a[-1]"))
    body += [chest(INS_X + INS_DX * k, 152, f"a{k}", "", f"a[{k}]", w=48, h=56) for k in range(n)]
    body += [inserter(INS_X + 24, 122, "ins", "j"),
             lamp(24, 264, "l1", s=24), txt(44, 269, "j >= 0", anchor="start"),
             lamp(200, 264, "l2", s=24), txt(220, 269, "a[j] > key", anchor="start")]
    return svg(17 * T, 12 * T, "Chests i, key and j; an empty place for a[-1], then a row of six chests; an inserter "
               "j over the row, and lamps for j >= 0 and a[j] > key", "".join(body))


INSERT_PLATE = Plate(
    "r09.insert", "frames", "Insertion sort: take the next item, shift the larger ones right.",
    "Step through the lesson's cell. key takes a[i] into the hand; inserter j walks left, shifting each larger "
    "value one chest right, and key drops into the gap.",
    "Sorting a hand of cards, you slide one card in. C has no slide: each shift is one copy, a[j + 1] = a[j], and "
    "the value in key is the only copy of a[i] until it goes back in.",
    INSERT, ins_draw, ins_states,
    lambda runs: frames_readout(INS_LINES, f"{NEXT} The inserter is outlined when the next line reads a[j]. The "
                                           "lamps are the two halves of the while test; a faded lamp was never "
                                           "tested. " + ONE_LINE))


# --- 7 · comparing them: comparisons counted on the same rows --------------------------------

COMPARE_CODE = r"""#include <stdio.h>

int looks = 0;                      /* comparisons between two elements */

int greater(int x, int y)
{
    looks++;
    return x > y;
}

void selection_sort(int a[], int n)
{
    for (int i = 0; i < n - 1; i++) {
        int pos = i;
        for (int j = i + 1; j < n; j++)
            if (greater(a[pos], a[j]))
                pos = j;
        int t = a[i];
        a[i] = a[pos];
        a[pos] = t;
    }
}

void bubble_sort(int a[], int n)
{
    for (int i = 0; i < n - 1; i++) {
        int swapped = 0;
        for (int j = 0; j < n - 1 - i; j++)
            if (greater(a[j], a[j + 1])) {
                int t = a[j];
                a[j] = a[j + 1];
                a[j + 1] = t;
                swapped = 1;
            }
        if (!swapped)
            break;
    }
}

void insertion_sort(int a[], int n)
{
    for (int i = 1; i < n; i++) {
        int key = a[i], j = i - 1;
        while (j >= 0 && greater(a[j], key)) {
            a[j + 1] = a[j];
            j--;
        }
        a[j + 1] = key;
    }
}

int main(void)
{
    int rows[3][8] = {{9, 11, 14, 17, 19, 20, 23, 27},     /* sorted */
                      {27, 23, 20, 19, 17, 14, 11, 9},     /* reversed */
                      {17, 9, 27, 20, 11, 23, 14, 19}};    /* shuffled */
    for (int r = 0; r < 3; r++) {
        int a[8], b[8], c[8];
        for (int i = 0; i < 8; i++)
            a[i] = b[i] = c[i] = rows[r][i];
        looks = 0; selection_sort(a, 8); printf("%d ", looks);
        looks = 0; bubble_sort(b, 8);    printf("%d ", looks);
        looks = 0; insertion_sort(c, 8); printf("%d\n", looks);
    }
    return 0;
}"""
COMPARE = Proof(COMPARE_CODE)
CMP_ROWS = ("sorted", "reversed", "shuffled")       # the input rows, in the order main runs them
CMP_SORTS = ("selection", "bubble", "insertion")    # the three counts each line prints, in order


def cmp_counts(runs: list) -> list[list[str]]:
    got = [line.split() for line in runs[0]["out"].splitlines()]
    if len(got) != len(CMP_ROWS) or any(len(g) != len(CMP_SORTS) for g in got):
        raise ValueError(f"r09.compare printed {runs[0]['out']!r}, not three counts for each of three rows")
    return got


def cmp_draw(runs: list) -> str:
    counts = cmp_counts(runs)
    body = [txt(176 + 92 * c, 28, name) for c, name in enumerate(CMP_ROWS)]
    for r, sort in enumerate(CMP_SORTS):
        body.append(txt(124, 65 + 52 * r, sort, anchor="end"))
        body += [sign(136 + 92 * c, 40 + 52 * r, 80, 40, None, counts[c][r]) for c in range(len(CMP_ROWS))]
    body.append(txt(204, 208, "comparisons between two elements", "entry"))
    return svg(17 * T, 9 * T, "A grid of display signs: comparisons made by selection, bubble and insertion sort on a "
               "sorted, a reversed and a shuffled row of eight", "".join(body))


def cmp_readout(runs: list) -> str:
    rows = re.findall(r"\{([\d, ]+)\}", COMPARE_CODE)
    inputs = "".join(f"<li>{name}: <code>{r}</code></li>" for name, r in zip(CMP_ROWS, rows))
    return (f"<ul>{inputs}</ul>" + out_box(None, runs[0]["out"])
            + '<p class="legend">Each line of output is one row: selection, bubble and insertion sort. Every '
              "comparison of two elements goes through one function, greater(), which counts it.</p>")


COMPARE_PLATE = Plate(
    "r09.compare", "static", "The same rows through three sorts: comparisons counted.",
    "Each sort ran on the same three rows of eight. Selection sort makes the same count whatever the row; bubble "
    "sort with its flag and insertion sort do far less on a row that is already sorted.",
    "A count of comparisons is not a time. Swaps and shifts cost work too, and selection sort makes far fewer of "
    "them than bubble sort. The counts show how the work grows, not which sort is faster on your machine.",
    COMPARE, cmp_draw, None, cmp_readout)


PLATES = [LINEAR_PLATE, BINARY_PLATE, TRACE_PLATE, SELECT_PLATE, BUBBLE_PLATE, INSERT_PLATE, COMPARE_PLATE]
