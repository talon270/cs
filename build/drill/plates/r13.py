"""
PLATES · r13 · heap memory
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
gdb's values, the program's output, gcc's own message, or ASan's report. The
heap is the open field beside the machines: malloc has the bots build chests
there and hands back a card naming their stop; free takes them down. Every
block's address, its size and whether it still stands come from the heap log
the recorder links into a cell that allocates (gen_plates.HEAP_LOG); its
contents from gdb, read through the pointer that names it. A "?" is a byte
the program never set. Stops count from the lowest block's address on each
plate: the gaps are the run's, 1000 is the convention.

  · r13.where    three areas: static, the stack, the open field, at gdb's real addresses
  · r13.malloc   bots build n chests in the field and hand back a card (gdb)
  · r13.free     the deconstruction: the chests go, the card still names the stop (gdb)
  · r13.calloc   calloc's chests are built holding 0; malloc's hold junk (gdb)
  · r13.realloc  a failed realloc leaves the old block standing; a good one grows it (gdb)
  · r13.leak     a block that no card names; ASan's leak report
  · r13.return   a machine that hands back a card: the block outlives it (gdb)
  · r13.grow     the capacity doubles; the second time the block moves (gdb)

Every proof is the lesson's own cell, read from learn/r13.html. Cells 0 and 4, the
one-int malloc and the realloc that grows, have no plate. The exceptions:
r13.where's program, which the lesson's table has none of; r13.calloc's malloc
variant; r13.leak's cell, the lesson's "losing the pointer" row made to run.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

from machines import (START_NOTE, STOP_BASE, T, Plate, Proof, card, chest, el, field, frame, group,
                      held, lamp, listing, lookup, out_box, svg, txt, unit)

LESSON = Path(__file__).resolve().parent.parent / "learn" / "r13.html"
CELLS = [html.unescape(c) for c in re.findall(r'<pre class="code"><code>(.*?)</code></pre>',
                                               LESSON.read_text(encoding="utf-8"), re.S)]
if len(CELLS) != 8:
    raise ValueError(f"learn/r13.html holds {len(CELLS)} code cells, not the 8 these plates read")

NEXT = "The highlighted line runs next."
STOPS = "Stops count from the lowest block at 1000: the gaps are the run's, the start is a convention."


def line_of(lines: list[str], text: str, nth: int = 0) -> int:
    """The number of the nth line of a listing that starts with text, counted from 1."""
    found = [i for i, l in enumerate(lines, 1) if l.strip().startswith(text)]
    if len(found) <= nth:
        raise ValueError(f"no line starting {text!r}: the lesson's cell changed")
    return found[nth]


def shown(v: str) -> str:
    """One element as a chest shows it: a char's letter (gdb prints "65 'A'"),
    "\\0" for the terminator, anything else as gdb printed it."""
    found = re.fullmatch(r"(\d+) '(.*)'", v)
    if not found:
        return v
    return "\\0" if found.group(1) == "0" else found.group(2)


def base_of(steps: list) -> int:
    """The lowest block's address in a recording: stop 1000."""
    return min(b["at"] for b in steps[-1]["heap"])


def stop_of(p: int, base: int) -> str:
    if p < base:
        raise ValueError("a card names an address below every block: not a heap card")
    return str(STOP_BASE + p - base)


def card_text(rec: dict | None, base: int) -> str | None:
    """What a card shows for gdb's record of a pointer: None when the pointer
    does not exist, "?" before it is set, NULL for 0, else a stop."""
    if rec is None:
        return None
    if "p" not in rec:
        return "?"
    return "NULL" if rec["p"] == 0 else stop_of(rec["p"], base)


def reader(step: dict, at: int) -> list | None:
    """A live block's elements, read through any pointer gdb recorded naming its
    start. None when no pointer in any frame names it."""
    for f in step["stack"]:
        for rec in f["locals"].values():
            if rec.get("p") == at and rec.get("block"):
                return rec["block"]
    return None


def heap_states(steps: list, chests: list[tuple[str, str]], cards: list[tuple[str, str]],
                rows: list[tuple[int, str, int]], say, frames: list[tuple[str, str]] = (),
                route: str | None = None) -> dict:
    """A recording as frames over chests, cards and blocks in the field.
    chests and cards name variables as lookup() reads them; rows are (address,
    key, places): one row of chests per block address, chest k keyed key<k>.
    A row's chests are gone before its block is built, show gdb's values while
    it stands, and are ghost once freed: the outline of a deconstructed chest.
    frames (function, key) are ghost while the function is not on the stack.
    route, a card's key: its route is lit while the card names a stop.
    say(i, step, before, base) gives the note; base is the lowest block's
    address, stop 1000."""
    base = base_of(steps)
    states, prev = {}, {}
    for i, step in enumerate(steps):
        st: dict = {"out": {"t": step["out"]}}
        now: dict[str, str] = {}
        for name, key in chests:
            rec = lookup(step, name)
            if rec is None:
                st[key] = {"c": "ghost"}
                st[f"{key}-v"] = {"t": ""}
            else:
                now[key] = rec["v"]
        for name, key in cards:
            t = card_text(lookup(step, name), base)
            if t is None:
                st[key] = {"c": "ghost"}
                st[f"{key}-v"] = {"t": ""}
            else:
                now[key] = t
                if route == key and t not in ("?", "NULL"):
                    st["rt"] = {"c": "on"}
        for at, key, places in rows:
            log = [b for b in step.get("heap", []) if b["at"] == at]
            live = [b for b in log if b["live"]]
            vals = reader(step, at) if live else None
            if live and vals is None:
                raise ValueError(f"a live block at stop {stop_of(at, base)} with no pointer reading it, step {i}")
            if len(vals or []) > places:
                raise ValueError(f"a block of {len(vals)} elements in a row of {places} places")
            for k in range(places):
                ck = f"{key}{k}"
                if vals is not None and k < len(vals):
                    now[ck] = shown(vals[k])
                else:
                    st[ck] = {"c": "ghost" if log and not live and k < seen(steps, at) else "gone"}
                    st[f"{ck}-v"] = {"t": ""}
        for key, v in now.items():
            st[f"{key}-v"] = {"t": v}
            if prev.get(key) != v:
                st[key] = {"c": "new"}
        for fn, key in frames:
            if not any(f["fn"] == fn for f in step["stack"]):
                st[key] = {"c": "ghost"}
        if step["line"] is not None:
            st[f"L{step['line']}"] = {"c": "now"}
        st["note"] = {"t": say(i, step, steps[i - 1] if i else None, base)}
        states[str(i)], prev = st, now
    return {"order": list(states), "start": "0", "states": states}


def seen(steps: list, at: int) -> int:
    """The most elements gdb ever read from the block at an address: how many
    chests its deconstructed outline keeps."""
    return max((len(v) for s in steps if (v := reader(s, at)) is not None), default=0)


def row(x: float, y: float, key: str, places: int, w: float, gap: float, name: str | None = "",
        h: float = 52) -> str:
    """One block's chests in the field, chest k keyed key<k>, named name[k] under it."""
    return "".join(chest(x + (w + gap) * k, y, f"{key}{k}", "", f"{name}[{k}]" if name is not None else None, w=w, h=h)
                   for k in range(places))


def var_of(step: dict, name: str) -> str:
    rec = lookup(step, name)
    if rec is None:
        raise ValueError(f"no {name} at this step")
    return rec["v"]


# --- 1 · where memory comes from: three areas ------------------------------------------------

WHERE_SRC = """#include <stdio.h>
#include <stdlib.h>

int total = 0;

int main(void)
{
    int n = 3;
    int *a = malloc(n * sizeof *a);
    if (a == NULL)
        return 1;
    a[0] = 7;
    total = a[0] + n;
    printf("%d\\n", total);
    free(a);
    return 0;
}"""
WHERE_LINES = WHERE_SRC.split("\n")
WHERE = Proof(WHERE_SRC, trace=True)


def where_parts(runs: list) -> dict:
    """The step before printf runs: every area holds something."""
    step = next(s for s in runs[0]["steps"] if s["line"] == line_of(WHERE_LINES, "printf("))
    loc = step["stack"][0]["locals"]
    total, n, a = step["globals"]["total"], loc["n"], loc["a"]
    block = next(b for b in step["heap"] if b["at"] == a["p"] and b["live"])
    order = sorted([("stack", n["at"]), ("heap", block["at"]), ("static", total["at"])], key=lambda r: -r[1])
    if [r[0] for r in order] != ["stack", "heap", "static"]:
        raise ValueError(f"r13.where: the areas lie in the order {order}; the plate draws stack, heap, static")
    return {"total": total, "n": n, "a": a, "block": block, "vals": a["block"]}


def where_draw(runs: list) -> str:
    w = where_parts(runs)
    body = [frame(4, 4, 400, 100), txt(16, 28, "stack", "boxname", anchor="start"),
            txt(16, 52, hex(w["n"]["at"]), "entry", anchor="start"),
            chest(160, 24, None, w["n"]["v"], "n"), card(224, 14, None, "a[0]", "a"),
            field(4, 112, 400, 100, ""), txt(16, 136, "heap", "boxname", anchor="start"),
            txt(16, 160, hex(w["block"]["at"]), "entry", anchor="start"),
            "".join(chest(224 + 56 * k, 136, None, shown(v), f"a[{k}]") for k, v in enumerate(w["vals"])),
            '<polyline class="route on" points="284,51 300,51 300,124 248,124 248,136"/>',
            frame(4, 220, 400, 100), txt(16, 244, "static area", "boxname", anchor="start"),
            txt(16, 268, hex(w["total"]["at"]), "entry", anchor="start"),
            chest(224, 240, None, w["total"]["v"], "total")]
    return svg(17 * T, 14 * T, "Three areas, highest address at the top: the stack with n and the card a, the open "
               "field with a's block of chests, and the static area with total, each with gdb's address",
               "".join(body))


def where_readout(runs: list) -> str:
    w = where_parts(runs)
    return (listing(WHERE_LINES) + out_box(None, runs[0]["out"])
            + '<table><tr><th>Area</th><th>gdb read</th><th>Lives</th></tr>'
            f'<tr><td>stack</td><td><code>&amp;n</code> = <code>{hex(w["n"]["at"])}</code></td>'
            "<td>until main returns</td></tr>"
            f'<tr><td>heap</td><td><code>a</code> = <code>{hex(w["a"]["p"])}</code>, a block of '
            f'{w["block"]["size"]} bytes</td><td>until free</td></tr>'
            f'<tr><td>static</td><td><code>&amp;total</code> = <code>{hex(w["total"]["at"])}</code></td>'
            "<td>the whole run</td></tr></table>"
            '<p class="legend">The machine is drawn just before printf runs. The addresses are the ones gdb read '
            "in this run, not stop numbers: the three areas lie too far apart for one row of stops. a[1] and "
            "a[2] show ? because the program never set them.</p>")


WHERE_PLATE = Plate(
    "r13.where", "static", "Memory comes from three areas.",
    "The main bus holds globals for the whole run. Each machine's chests (the stack) last until its function "
    "returns. The open field (the heap) holds chests the bots built on request, until you take them down.",
    "A factory's areas are side by side on one floor. In memory they are far apart, and this program's numbers "
    "are this run's under gdb: another run, or another machine, puts them elsewhere.",
    WHERE, where_draw, None, where_readout)


# --- 2 · malloc: the bots build chests and hand back a card -------------------------------------------

MALLOC_LINES = CELLS[1].split("\n")
MALLOC_IN = re.search(r"// input: (.*)", CELLS[1]).group(1) + "\n"
MALLOC = Proof(CELLS[1], stdin=(MALLOC_IN,), trace=True)
M_DECL, M_SCAN, M_ALLOC, M_IF = (line_of(MALLOC_LINES, t) for t in ("int n;", "scanf(", "int *a = malloc", "if (a == NULL)"))
M_FOR1, M_FOR2 = line_of(MALLOC_LINES, "for ("), line_of(MALLOC_LINES, "for (", 1)
M_FILL, M_PRINT, M_NL, M_FREE = (line_of(MALLOC_LINES, t) for t in ('a[i] = i * i;', 'printf("%d ",',
                                                                    'printf("\\n")', "free(a);"))
M_PLACES = 5


def malloc_say(i: int, step: dict, before: dict | None, base: int) -> str:
    if before is None:
        return START_NOTE
    ran, now = before["line"], step["line"]
    if ran == M_DECL:
        return "n is declared. Its chest holds junk until scanf fills it, shown ?."
    if ran == M_SCAN:
        return f"scanf put {var_of(step, 'n')} in n: the size is known only now."
    if ran == M_ALLOC:
        b = step["heap"][-1]
        return (f"malloc asked for {b['size']} bytes. The bots built {len(held(step, 'a'))} chests at stop "
                f"{stop_of(b['at'], base)} in the open field and handed back a card naming it. Nobody has filled "
                "them: each shows ?.")
    if ran == M_IF:
        return "a is not NULL: the chests exist, so the check passes."
    if ran in (M_FOR1, M_FOR2) and now in (M_FILL, M_PRINT):
        return f"i is {var_of(step, 'i')}: i < n holds, so the body runs."
    if ran in (M_FOR1, M_FOR2):
        return "i++, and then i < n failed: the loop ends."
    if ran == M_FILL:
        k = var_of(before, "i")
        return f"a[i] = i * i put {shown(held(step, 'a')[int(k)])} in chest a[{k}]: the card works like an array's name."
    if ran == M_PRINT:
        return f"printf printed a[{var_of(before, 'i')}]."
    if ran == M_NL:
        return "printf ended the line."
    if ran == M_FREE:
        return ("free(a) took the chests down. The card a still names stop "
                f"{card_text(lookup(step, 'a'), base)}: a dangles, and nothing may be read through it now.")
    raise ValueError(f"r13.malloc: no note for line {ran} running before line {now}")


def malloc_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    return heap_states(steps, [("main:n", "n"), ("main:i", "i")], [("main:a", "a")],
                       [(base_of(steps), "h", M_PLACES)], malloc_say, route="a")


def card_field(cards: list[tuple[float, str, str]], chests: list[tuple[float, str]], places: int, name: str,
               route: str | None) -> list[str]:
    """r13.malloc's and r13.free's layout: main's chests and cards in a frame,
    one block in the field under it."""
    body = [frame(4, 4, 400, 112), txt(16, 28, "main", "boxname", anchor="start")]
    body += [chest(x, 24, k, "", k) for x, k in chests]
    body += [card(x, 20, k, "", label) for x, k, label in cards]
    body += [field(4, 128, 400, 124, ""), txt(392, 152, "heap: the open field", "boxname", anchor="end"),
             txt(16, 196, f"stop {STOP_BASE}", "entry", anchor="start"),
             row(116, 164, "h", places, 48, 8, name)]
    if route:
        body.append(route)
    return body


def malloc_draw(runs: list) -> str:
    body = card_field([(116, "a", "a")], [(240, "n"), (304, "i")], M_PLACES, "a",
                      '<polyline class="route" data-k="rt" data-base="route" points="158,86 158,164"/>')
    return svg(17 * T, 11 * T, "main's frame with chests n and i and a card a; under it the open field, where a "
               "block of five chests is built and taken down", "".join(body))


MALLOC_PLATE = Plate(
    "r13.malloc", "frames", "malloc: the bots build chests in the field and hand back a card.",
    "Step through it. Only once n is known does malloc ask for room: the bots build that many chests in the open "
    "field and hand back a card naming their stop. The card works like an array's name.",
    "Factory bots build exactly what you ask for, and a new chest is empty. malloc's block holds junk until you "
    "write it, and it can fail: then the card reads NULL and no chest exists.",
    MALLOC, malloc_draw, malloc_states,
    lambda runs: (listing(MALLOC_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} {STOPS} A dashed chest has been taken down.</p>'))


# --- 3 · free: deconstruction; the card still names the stop --------------------------------------------

FREE_LINES = CELLS[2].split("\n")
FREE = Proof(CELLS[2], trace=True)
F_ALLOC, F_IF, F_SET, F_PRINT, F_NULL, F_LAST = (line_of(FREE_LINES, t) for t in (
    "double *d = malloc", "if (d == NULL)", "d[0] = 1.5;", 'printf("%.1f', "d = NULL;", 'printf("%s'))
F_FREE1, F_FREE2 = line_of(FREE_LINES, "free(d);"), line_of(FREE_LINES, "free(d);", 1)
F_PLACES = 3


def free_say(i: int, step: dict, before: dict | None, base: int) -> str:
    if before is None:
        return START_NOTE
    ran, now = before["line"], step["line"]
    card_now = card_text(lookup(step, "d"), base)
    if ran == F_ALLOC:
        b = step["heap"][-1]
        return (f"malloc built {len(held(step, 'd'))} chests for doubles, {b['size']} bytes, at stop "
                f"{card_now}. d is the card.")
    if ran == F_IF:
        return "d is not NULL: the check passes."
    if ran == F_SET:
        return f"d[0] = 1.5 filled the first chest: it holds {shown(held(step, 'd')[0])}."
    if ran == F_PRINT:
        return "printf printed d[0]."
    if ran == F_FREE1:
        return (f"free(d) took the chests down. The card still names stop {card_now}: free cannot clear your card, "
                "and nothing there is yours any more.")
    if ran == F_NULL:
        return "d = NULL wiped the card. A use of d now crashes loudly instead of reading a stop that is gone."
    if ran == F_FREE2:
        return "free(NULL) does nothing: a second free through a wiped card is harmless."
    if ran == F_LAST:
        return "printf found d == NULL and printed freed."
    raise ValueError(f"r13.free: no note for line {ran} running before line {now}")


def free_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    return heap_states(steps, [], [("main:d", "d")], [(base_of(steps), "h", F_PLACES)], free_say, route="d")


def free_draw(runs: list) -> str:
    body = card_field([(116, "d", "d")], [], F_PLACES, "d",
                      '<polyline class="route" data-k="rt" data-base="route" points="158,86 158,164"/>')
    return svg(17 * T, 11 * T, "main's frame with a card d; under it the open field with a block of three chests "
               "for doubles, taken down by free while the card still names them", "".join(body))


FREE_PLATE = Plate(
    "r13.free", "frames", "free takes the chests down; the card still names the stop.",
    "Step through it. free is the deconstruction planner: the chests go, and the stop is free for the next build. "
    "Your card is not touched, so it still names that stop until you wipe it.",
    "Deconstructed chests leave empty floor. Freed memory may hold its old bytes for a while, so a read through a "
    "dangling card can seem to work: undefined behaviour, which ASan reports as heap-use-after-free.",
    FREE, free_draw, free_states,
    lambda runs: (listing(FREE_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} {STOPS} A dashed chest has been taken down. gdb never reads a block '
                    "once it is freed.</p>"))


# --- 4 · calloc: chests built holding 0 -------------------------------------------------------------

CALLOC_LINES = CELLS[3].split("\n")
C_CALL = "calloc(10, sizeof *counts);   /* ten zeros */"
if C_CALL not in CELLS[3]:
    raise ValueError("r13.calloc: the lesson's calloc line changed")
MALLOC_CUT = "\n".join(CALLOC_LINES[:2]).replace(C_CALL, "malloc(10 * sizeof *counts);") + "\nfree(counts);"
CALLOC = Proof((CELLS[3], MALLOC_CUT), trace=True)
C_PLACES = 10


def calloc_picks(runs: list) -> list[tuple[str, str, dict, str]]:
    """(label, function, step, note) for each pick: the step just after the
    allocation's line ran, and the one before free for the counts."""
    built = [next(s for s in r["steps"] if s["line"] == 2) for r in runs]
    counted = next(s for s in runs[0]["steps"] if s["line"] == line_of(CALLOC_LINES, "free(counts);"))
    return [("calloc, just built", "calloc", built[0],
             "calloc built every chest holding 0: the counts can start at once."),
            ("calloc, after counting", "calloc", counted,
             "counts[digits[i]]++ added one to the chest for each digit. Every chest started at 0, so each holds "
             "its digit's count."),
            ("malloc, just built", "malloc", built[1],
             "malloc built the same chests holding junk, shown ?. Counting from junk gives junk: zero them first, "
             "or use calloc.")]


def calloc_states(runs: list) -> dict:
    states = {}
    for label, fn, step, note in calloc_picks(runs):
        vals = held(step, "counts")
        b = next(b for b in step["heap"] if b["live"])
        st: dict = {"fn-t": {"t": fn}, "sz": {"t": f"block: {b['size']} bytes"}, "note": {"t": note}}
        for k in range(C_PLACES):
            st[f"h{k}-v"] = {"t": shown(vals[k])}
        if label == "calloc, after counting":
            st["out"] = {"t": runs[0]["out"]}
            for k in range(C_PLACES):
                if vals[k] != "0":
                    st[f"h{k}"] = {"c": "new"}
        states[label] = st
    keys = [p[0] for p in calloc_picks(runs)]
    return {"order": keys, "start": keys[0], "states": states}


def calloc_draw(runs: list) -> str:
    body = [unit(16, 16, 120, 40, "fn", ""), txt(152, 42, "", "entry", "sz", anchor="start"),
            field(4, 72, 400, 116), row(16, 112, "h", C_PLACES, 34, 4)]
    return svg(17 * T, 8 * T, "A calloc or malloc unit, the block's size, and ten chests in the open field "
               "holding zeros, counts or junk", "".join(body))


CALLOC_PLATE = Plate(
    "r13.calloc", "pick", "calloc builds the chests already holding 0.",
    "Pick a moment. calloc's chests arrive holding 0, so counting can start at once. malloc's arrive holding "
    "whatever was there before.",
    "A new chest in a factory is always empty. Only calloc's block is: malloc's holds junk, and a program that "
    "reads it before writing it reads junk.",
    CALLOC, calloc_draw, calloc_states,
    lambda runs: (listing(CALLOC_LINES) + out_box() + el("p", "note", "", "note")
                  + '<p class="legend">"malloc, just built" runs the same first two lines with '
                    "<code>malloc(10 * sizeof *counts)</code>, then frees the block. Its values are gdb's; ? is a "
                    "byte the program never set.</p>"))


# --- 5 · realloc: a failed one leaves the block; a good one grows it ---------------------------------------

REALLOC_LINES = CELLS[5].split("\n")
REALLOC = Proof(CELLS[5], trace=True)
R_ALLOC, R_IF, R_SET, R_FAIL, R_P1, R_OK, R_IF2, R_SWAP, R_SET2, R_P2, R_FREE = (line_of(REALLOC_LINES, t) for t in (
    "int *p = malloc", "if (p == NULL)", "p[0] = 7;", "int *q = realloc", 'printf("failed', "q = realloc",
    "if (q != NULL)", "p = q;", "p[7] = 70;", 'printf("%d %d', "free(p);"))
R_PLACES = 8


def realloc_say(i: int, step: dict, before: dict | None, base: int) -> str:
    if before is None:
        return START_NOTE
    ran, now = before["line"], step["line"]
    p = card_text(lookup(step, "p"), base)
    if ran == R_ALLOC:
        return f"malloc built {len(held(step, 'p'))} chests at stop {p}, {step['heap'][-1]['size']} bytes."
    if ran == R_IF:
        return "p is not NULL: the check passes."
    if ran == R_SET:
        return "p[0] = 7 filled the first chest."
    if ran == R_FAIL:
        return ("realloc could not get (size_t)-1 bytes and returned NULL: q reads NULL. The old block still "
                f"stands at stop {p}, with {shown(held(step, 'p')[0])} in its first chest.")
    if ran == R_P1:
        return "printf printed that the realloc failed and that p[0] still holds its value."
    if ran == R_OK:
        live = [b for b in step["heap"] if b["live"]]
        if lookup(step, "q")["p"] != lookup(before, "p")["p"]:
            raise ValueError("r13.realloc: this run's realloc moved the block; the plate draws it growing in place")
        return (f"realloc grew the block where it stood: {live[-1]['size']} bytes, {len(held(step, 'q'))} chests, "
                f"the first still holding {shown(held(step, 'q')[0])}. q names the same stop as p. Another run may "
                "move it: r13.grow's did.")
    if ran == R_IF2:
        return "q is not NULL: realloc worked."
    if ran == R_SWAP:
        return "p = q: only now is the old card replaced."
    if ran == R_SET2:
        return f"p[7] = 70 filled the last chest, one of the new ones: it holds {shown(held(step, 'p')[-1])}."
    if ran == R_P2:
        return "printf printed the first and the last chest."
    if ran == R_FREE:
        return "free(p) took the block down."
    raise ValueError(f"r13.realloc: no note for line {ran} running before line {now}")


def realloc_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    return heap_states(steps, [], [("main:p", "p"), ("main:q", "q")], [(base_of(steps), "h", R_PLACES)], realloc_say)


def realloc_draw(runs: list) -> str:
    body = [frame(4, 4, 400, 112), txt(16, 28, "main", "boxname", anchor="start"),
            card(96, 20, "p", "", "p"), card(200, 20, "q", "", "q"),
            field(4, 128, 400, 124, ""), txt(392, 148, "heap: the open field", "boxname", anchor="end"),
            txt(16, 148, f"stop {STOP_BASE}", "entry", anchor="start"),
            row(16, 168, "h", R_PLACES, 44, 4, "p")]
    return svg(17 * T, 11 * T, "main's frame with cards p and q; under it the open field with p's block of chests, "
               "which a successful realloc grows", "".join(body))


def gcc_warnings(warn: str) -> dict[str, str]:
    """Each gcc -Wall warning's message, by its flag, plain quotes."""
    found = re.findall(r"warning: (.+) \[(-W[\w=-]+)\]$", warn, re.M)
    return {flag: msg.replace("\u2018", "'").replace("\u2019", "'") for msg, flag in reversed(found)}


def realloc_readout(runs: list) -> str:
    w = gcc_warnings(runs[0]["warn"])
    size, uaf = w["-Walloc-size-larger-than="], w["-Wuse-after-free="]
    return (listing(REALLOC_LINES) + el("p", "note", "", "note") + out_box()
            + f"<p>gcc -Wall warns twice. On the failing realloc: <i>{html.escape(size)}</i> "
              '<span class="flag">[-Walloc-size-larger-than=]</span>. On the lines that read p after it: '
              f'<i>{html.escape(uaf)}</i> <span class="flag">[-Wuse-after-free=]</span>. gcc cannot know that this '
              "realloc fails; had it worked, p would name a block that may be gone.</p>"
            + f'<p class="legend">{NEXT} {STOPS}</p>')


REALLOC_PLATE = Plate(
    "r13.realloc", "frames", "realloc: a bigger site, or nothing changes.",
    "Step through it. A realloc that fails builds nothing and returns NULL: the old chests stand, untouched. One "
    "that works keeps the items and hands back a card for the bigger block, wherever it stands.",
    "A factory move is visible. realloc may grow the block in place or move it, and a moved block's old card is "
    "void: keep realloc's answer in a second card until you know it worked.",
    REALLOC, realloc_draw, realloc_states, realloc_readout)


# --- 6 · leaks: a block no card names ---------------------------------------------------------------

LEAK_SRC = """#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    int *p = malloc(4 * sizeof *p);
    if (p == NULL)
        return 1;
    p[0] = 1;
    p = malloc(8 * sizeof *p);      /* p's card now names the new block */
    if (p == NULL)
        return 1;
    p[0] = 2;
    printf("%d\\n", p[0]);
    free(p);
    return 0;
}"""
LEAK_LINES = LEAK_SRC.split("\n")
LEAK = Proof(LEAK_SRC, trace=True, sanitize="address")


def leak_parts(runs: list) -> dict:
    steps, report = runs[0]["steps"], runs[0]["report"]
    at = next(s for s in steps if s["line"] == line_of(LEAK_LINES, "free(p);"))
    lost_at = steps[-1]["heap"][0]["at"]   # the log lists blocks in the order they were built
    lost = next(b for b in at["heap"] if b["at"] == lost_at)
    kept = next(b for b in at["heap"] if b["at"] != lost_at)
    if not lost["live"] or lookup(at, "p")["p"] != kept["at"]:
        raise ValueError("r13.leak: the first block is not the live one that p no longer names")
    lost_vals = [s for s in steps if (lookup(s, "p") or {}).get("p") == lost_at and held(s, "p")][-1]
    leak = next(l for l in report if l.startswith("Direct leak"))
    nbytes = re.match(r"Direct leak of (\d+) byte", leak).group(1)
    if nbytes != str(lost["size"]):
        raise ValueError(f"r13.leak: ASan lost {nbytes} bytes, the heap log's block is {lost['size']}")
    frame_line = re.search(r"p\.c:(\d+)", next(l for l in report if l.startswith("#"))).group(1)
    base = min(lost_at, kept["at"])
    return {"lost": lost, "kept": kept, "lost_vals": held(lost_vals, "p"), "kept_vals": held(at, "p"),
            "leak": leak, "report_line": frame_line,
            "summary": next(l for l in report if l.startswith("SUMMARY")),
            "lost_stop": stop_of(lost_at, base), "kept_stop": stop_of(kept["at"], base)}


def leak_draw(runs: list) -> str:
    w = leak_parts(runs)
    body = [frame(4, 4, 96, 228), txt(52, 24, "main", "boxname"), card(22, 70, None, w["kept_stop"], "p"),
            field(108, 4, 296, 228),
            txt(120, 52, f"stop {w['lost_stop']}", "entry", anchor="start"),
            "".join(chest(120 + 34 * k, 60, None, shown(v), None, w=30) for k, v in enumerate(w["lost_vals"])),
            lamp(284, 86, None, s=24, on=True, cls="alarm"), txt(306, 91, "no card", anchor="start"),
            txt(120, 152, f"stop {w['kept_stop']}", "entry", anchor="start"),
            "".join(chest(120 + 34 * k, 160, None, shown(v), None, w=30) for k, v in enumerate(w["kept_vals"])),
            '<polyline class="route on" points="82,103 104,103 104,186 120,186"/>']
    return svg(17 * T, 10 * T, "main's card p naming the second block in the open field; the first block above it "
               "has no card naming it, and an alarm lamp beside it is lit", "".join(body))


def leak_readout(runs: list) -> str:
    w = leak_parts(runs)
    return (listing(LEAK_LINES) + out_box(None, runs[0]["steps"][-1]["out"])
            + f"<p>Built with <code>-fsanitize=address</code>, the run ends with LeakSanitizer's report: "
              f"<i>{html.escape(w['leak'])}</i> <code>main p.c:{w['report_line']}</code>, the first malloc's line, then "
              f"<i>{html.escape(w['summary'])}</i></p>"
            + f'<p class="legend">The machine is drawn just before <code>free(p)</code>; the free takes the second '
              "block down, and the first stays until the program exits. The output comes from gdb's run: "
              "LeakSanitizer ends the run before the output is written out.</p>")


LEAK_PLATE = Plate(
    "r13.leak", "static", "A leak: a block that no card names.",
    "The second malloc's card went into p, over the only card naming the first block. The first block still "
    "stands, and nothing can reach it or take it down. ASan's leak check lists it at exit, with the line that "
    "built it.",
    "A factory's chests are always on the map. A leaked block is lost to the program, though the system takes it "
    "back at exit: a leak matters in a loop, or in a program that runs for days.",
    LEAK, leak_draw, None, leak_readout)


# --- 7 · functions that return memory: a machine hands back a card ---------------------------------------

RET_LINES = CELLS[6].split("\n")
RET = Proof(CELLS[6], trace=True)
RL = {t: line_of(RET_LINES, t) for t in (
    "char *copy = malloc", "if (copy != NULL)", "strcpy(copy, s);", "return copy;", "int *a = malloc",
    "if (a != NULL)", "a[i] = i;", "return a;", "char *name = my_strdup", "int *r = range", "if (name == NULL",
    "name[0] = 'E';", 'printf("%s %d', "return 0;")}
RL["free(name);"], RL["free(r);"] = line_of(RET_LINES, "free(name);", 1), line_of(RET_LINES, "free(r);", 1)  # not the NULL path's
RL_FOR = line_of(RET_LINES, "for (")
if RET_LINES[RL["return copy;"]].strip() != "}" or RET_LINES[RL["return a;"]].strip() != "}":
    raise ValueError("r13.return: a function's closing brace no longer follows its return")
RET_PLACES = 4


def ret_say(i: int, step: dict, before: dict | None, base: int) -> str:
    if before is None:
        return START_NOTE
    ran, now = before["line"], step["line"]
    fns = [f["fn"] for f in step["stack"]]
    if ran == RL["char *name = my_strdup"] and fns[0] == "my_strdup":
        return "main calls my_strdup(\"Ada\"): its machine is built on top of main's."
    if ran == RL["char *copy = malloc"]:
        return (f"malloc built {len(held(step, 'copy'))} chests at stop {card_text(lookup(step, 'copy'), base)}: "
                "strlen(s) + 1, one more than the letters, for the '\\0'.")
    if ran in (RL["if (copy != NULL)"], RL["if (a != NULL)"]):
        return "The card is not NULL, so the block is filled."
    if ran == RL["strcpy(copy, s);"]:
        return f"strcpy copied {' '.join(shown(v) for v in held(step, 'copy'))} into the chests."
    if ran == RL["return copy;"]:
        return "return copy: my_strdup hands its card back to the caller."
    if ran == RL["return copy;"] + 1:
        return ("my_strdup returns its card, and its machine is torn down with the card copy in it. The chests "
                f"stay in the field: main's name now names stop {card_text(lookup(step, 'main:name'), base)}.")
    if ran == RL["int *r = range"] and fns[0] == "range":
        return "main calls range(4): a second machine on top of main's."
    if ran == RL["int *a = malloc"]:
        return (f"malloc built {len(held(step, 'a'))} chests at stop {card_text(lookup(step, 'a'), base)}, next to "
                "the string's block.")
    if ran == RL_FOR and now == RL["a[i] = i;"]:
        return f"i is {var_of(step, 'i')}: i < n holds."
    if ran == RL_FOR:
        return "i++, and then i < n failed: the loop ends."
    if ran == RL["a[i] = i;"]:
        k = var_of(before, "i")
        return f"a[i] = i filled chest {k} of the block."
    if ran == RL["return a;"]:
        return "return a: range hands its card back to the caller."
    if ran == RL["return a;"] + 1:
        return (f"range returns its card and is torn down. Its block stays: main's r names stop "
                f"{card_text(lookup(step, 'main:r'), base)}. main must free both blocks.")
    if ran == RL["if (name == NULL"]:
        return "Neither card is NULL: both blocks exist."
    if ran == RL["name[0] = 'E';"]:
        return f"name[0] = 'E' changed the copy. The \"Ada\" in the program is untouched: name names the copy."
    if ran == RL['printf("%s %d']:
        return "printf printed the string, r[3] and the string's length."
    if ran == RL["free(name);"]:
        return "free(name) took the string's block down."
    if ran == RL["free(r);"]:
        return "free(r) took the range's block down: every malloc has had its free."
    if ran == RL["return 0;"]:
        return "return 0 ends main."
    if now is None:
        return "The program has ended."
    raise ValueError(f"r13.return: no note for line {ran} running before line {now}")


def ret_rows(steps: list) -> list[tuple[int, str, int]]:
    ats = sorted({b["at"] for b in steps[-1]["heap"]})
    if len(ats) != 2:
        raise ValueError(f"r13.return: {len(ats)} block addresses, the plate draws 2")
    return [(ats[0], "s", RET_PLACES), (ats[1], "g", RET_PLACES)]


def ret_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    return heap_states(steps, [("range:n", "rn"), ("range:i", "ri")],
                       [("my_strdup:copy", "cp"), ("range:a", "ra"), ("main:name", "nm"), ("main:r", "rr")],
                       ret_rows(steps), ret_say, frames=[("my_strdup", "fs"), ("range", "fr")])


def ret_draw(runs: list) -> str:
    steps = runs[0]["steps"]
    base = base_of(steps)
    (s_at, _, _), (g_at, _, _) = ret_rows(steps)
    body = [group("fs", frame(4, 4, 192, 104) + txt(12, 28, "my_strdup", "boxname", anchor="start")
                  + card(124, 16, "cp", "", "copy")),
            group("fr", frame(4, 116, 192, 112) + txt(12, 140, "range", "boxname", anchor="start")
                  + chest(12, 152, "rn", "", "n", w=44) + chest(64, 152, "ri", "", "i", w=44)
                  + card(124, 128, "ra", "", "a")),
            frame(4, 236, 192, 116), txt(12, 260, "main", "boxname", anchor="start"),
            card(60, 248, "nm", "", "name"), card(128, 248, "rr", "", "r"),
            field(204, 4, 200, 348),
            txt(218, 64, f"stop {stop_of(s_at, base)}", "entry", anchor="start"), row(218, 72, "s", RET_PLACES, 40, 4, ""),
            txt(218, 200, f"stop {stop_of(g_at, base)}", "entry", anchor="start"), row(218, 208, "g", RET_PLACES, 40, 4, "")]
    return svg(17 * T, 15 * T, "Frames my_strdup, range and main down the left, each with its cards; the open field "
               "on the right with the string's block and the range's block, which outlive the functions that built "
               "them", "".join(body))


RET_PLATE = Plate(
    "r13.return", "frames", "A function can hand back a card to chests in the field.",
    "Step through it. my_strdup and range each have the bots build a block, then return the card. Their machines "
    "are torn down; the blocks are not. main holds the cards, so main must free the blocks.",
    "A card handed over in a factory comes with no note. In C too, nothing records who must free a block: write "
    "it in a comment beside the function.",
    RET, ret_draw, ret_states,
    lambda runs: (listing(RET_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} {STOPS} A dashed frame is not on the stack; a dashed chest has '
                    "been taken down.</p>"))


# --- 8 · a growing array: the capacity doubles ------------------------------------------------------------

GROW_LINES = CELLS[7].split("\n")
GROW_IN = re.search(r"// input: (.*)", CELLS[7]).group(1) + "\n"
GROW = Proof(CELLS[7], stdin=(GROW_IN,), trace=True)
GL = {t: line_of(GROW_LINES, t) for t in (
    "int cap = 2", "int *a = malloc", "if (a == NULL)", "while (scanf", "if (n == cap)", "int *bigger = realloc",
    "if (bigger == NULL)", "a = bigger;", "cap *= 2;", 'printf("[grew', "a[n++] = x;", 'printf("\\n%d items',
    "free(a);")}
G_PLACES = 8


def grow_say(i: int, step: dict, before: dict | None, base: int) -> str:
    if before is None:
        return START_NOTE
    ran, now = before["line"], step["line"]
    stop = lambda name: card_text(lookup(step, name), base)  # noqa: E731
    if ran == GL["int cap = 2"]:
        return f"cap is {var_of(step, 'cap')} and n is {var_of(step, 'n')}; x holds junk, shown ?."
    if ran == GL["int *a = malloc"]:
        return f"malloc built {len(held(step, 'a'))} chests at stop {stop('a')}: room for cap items."
    if ran == GL["if (a == NULL)"]:
        return "a is not NULL: the check passes."
    if ran == GL["while (scanf"] and now == GL["if (n == cap)"]:
        return f"scanf read {var_of(step, 'x')} into x and returned 1: the loop runs."
    if ran == GL["while (scanf"]:
        return "scanf found no more numbers and did not return 1: the loop ends."
    if ran == GL["if (n == cap)"] and now == GL["int *bigger = realloc"]:
        return f"n == cap: all {var_of(step, 'cap')} chests are full, so the block must grow."
    if ran == GL["if (n == cap)"]:
        return f"n is {var_of(step, 'n')} and cap is {var_of(step, 'cap')}: there is room."
    if ran == GL["int *bigger = realloc"]:
        k = len(held(step, "bigger"))
        if lookup(step, "bigger")["p"] == lookup(step, "a")["p"]:
            return (f"realloc grew the block where it stood: {k} chests at stop {stop('bigger')}, the items kept. "
                    "bigger names the same stop as a.")
        return (f"realloc found no room to grow at stop {stop('a')}. It built {k} chests at stop {stop('bigger')}, "
                "copied the items over and took the old block down: a still names a stop where nothing stands.")
    if ran == GL["if (bigger == NULL)"]:
        return "bigger is not NULL: realloc worked."
    if ran == GL["a = bigger;"]:
        return f"a = bigger: a's card now names stop {stop('a')}."
    if ran == GL["cap *= 2;"]:
        return f"cap *= 2: cap is {var_of(step, 'cap')}."
    if ran == GL['printf("[grew']:
        return "printf printed the new capacity."
    if ran == GL["a[n++] = x;"]:
        k = var_of(before, "n")
        return f"a[n++] = x put {var_of(step, 'x')} in chest a[{k}], and n became {var_of(step, 'n')}."
    if ran == GL['printf("\\n%d items']:
        return "printf printed the count, the capacity and the last item."
    if ran == GL["free(a);"]:
        return "free(a) took the last block down."
    raise ValueError(f"r13.grow: no note for line {ran} running before line {now}")


def grow_rows(steps: list) -> list[tuple[int, str, int]]:
    ats = sorted({b["at"] for b in steps[-1]["heap"]})
    if len(ats) != 2:
        raise ValueError(f"r13.grow: {len(ats)} block addresses, the plate draws 2 rows")
    return [(ats[0], "h", G_PLACES), (ats[1], "k", G_PLACES)]


def grow_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    return heap_states(steps, [("main:cap", "cap"), ("main:n", "n"), ("main:x", "x")],
                       [("main:a", "a"), ("main:bigger", "bg")], grow_rows(steps), grow_say)


def grow_draw(runs: list) -> str:
    steps = runs[0]["steps"]
    base = base_of(steps)
    (h_at, _, _), (k_at, _, _) = grow_rows(steps)
    body = [frame(4, 4, 400, 124), txt(12, 28, "main", "boxname", anchor="start"),
            chest(64, 40, "cap", "", "cap"), chest(120, 40, "n", "", "n"), chest(176, 40, "x", "", "x"),
            card(240, 34, "a", "", "a"), card(320, 34, "bg", "", "bigger"),
            field(4, 136, 400, 236, ""), txt(16, 156, "heap: the open field", "boxname", anchor="start"),
            txt(88, 180, f"stop {stop_of(h_at, base)}", "entry", anchor="start"), row(88, 190, "h", G_PLACES, 36, 3, ""),
            txt(88, 286, f"stop {stop_of(k_at, base)}", "entry", anchor="start"), row(88, 296, "k", G_PLACES, 36, 3, "")]
    return svg(17 * T, 16 * T, "main's frame with cap, n, x and the cards a and bigger; the open field with two "
               "rows of chests, the block at its first stop and the block it moved to", "".join(body))


GROW_PLATE = Plate(
    "r13.grow", "frames", "A growing array: when the chests are full, double them.",
    "Step through it. Each item goes into the next chest. When all are full, realloc asks for twice as many: it "
    "grows the block where it stands if it can, or builds a new one, copies the items over and takes the old one "
    "down.",
    "In a factory you would add one chest at a time. Here a move copies every item, so growing by one each time "
    "would copy far more in total than doubling does.",
    GROW, grow_draw, grow_states,
    lambda runs: (listing(GROW_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} {STOPS} The chests a block does not have yet are not drawn; a dashed '
                    "chest has been taken down.</p>"))


PLATES = [WHERE_PLATE, MALLOC_PLATE, FREE_PLATE, CALLOC_PLATE, REALLOC_PLATE, LEAK_PLATE, RET_PLATE, GROW_PLATE]
