"""
PLATES · r08 · pointers
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
gdb's values and addresses, the program's output, gcc's own message, or ASan's
report. A pointer is a chest that holds a schedule card naming a stop; *p sends
the train to that stop. Nothing checks that a chest still stands there.

  · r08.address  variables are byte slots at numbered stops (gdb)
  · r08.vars     a pointer is a chest holding a card; the * belongs to the name (gdb)
  · r08.deref    follow the card, then read or write the chest there (gdb)
  · r08.null     a junk card, a card for stop 0, and a test of the card (ASan)
  · r08.swap     swap through cards: it works (gdb, two frames)
  · r08.scale    p + 1 moves by one element's size: 1, 4, 8
  · r08.arrays   x is chest 0's stop; x[i] and *(x + i) reach one chest
  · r08.incr     *p++, (*p)++, ++*p and *++p as one dispenser and a card
  · r08.dangle   a card for a torn-down chest: gcc warns, and writes 0 instead
  · r08.pp       a card naming a chest that holds a card (gdb)

Stop numbers are the run's real distances in bytes, counted from 1000
(machines.stops). NULL is shown as 0, the address itself, not as a stop.
"""

from __future__ import annotations

import re
from typing import Callable

from machines import (START_NOTE, STOP_BASE, T, Plate, Proof, belt, card, chest, chest_frames, dust, el, first_error,
                      first_warning, frame, group, lamp, listing, lookup, out_box, rail, sign, spot, stateful, stop,
                      stops, svg, train, txt, unit)

NEXT = "The highlighted line runs next."
STOPS = "Stop numbers are the run's real distances in bytes, counted from 1000."


def end_locals(run: dict, frame_no: int = 0) -> dict:
    """gdb's record of one frame's variables once the run has ended."""
    return run["steps"][-1]["stack"][frame_no]["locals"]


def gcc_line() -> str:
    """What gcc -Wall said, the flag in a span of its own so it never breaks."""
    return '<p class="legend">gcc -Wall: ' + el("i", "wn", "") + " " + el("span", "wf", "", "flag") + "</p>"


def warned(run: dict) -> dict:
    message, flag = first_warning(run["warn"]) if run.get("warn") else ("no warning", "")
    return {"wn": {"t": message}, "wf": {"t": flag}}


def asan_line(report: list[str]) -> str:
    """ASan's error line without its addresses: "AddressSanitizer: SEGV on unknown address"."""
    for line in report:
        found = re.search(r"ERROR: (AddressSanitizer: .+?)(?: 0x\.\.\.| \(|$)", line)
        if found:
            return found.group(1)
    raise ValueError(f"no AddressSanitizer error line in {report!r}")


def walk(steps: list, chests: list[tuple[str, str]], value: Callable[[str, dict], str] | None,
         notes: Callable[[dict | None, dict], dict]) -> dict:
    """chest_frames, with each state's rest written from the whole recorded
    step: notes(previous step, step) sees every frame, not only the innermost."""
    spec = chest_frames(steps, chests, lambda *_: {}, value)
    for i, step in enumerate(steps):
        spec["states"][str(i)].update(notes(steps[i - 1] if i else None, step))
    return spec


def val(step: dict, name: str) -> str | None:
    rec = lookup(step, name)
    return rec["v"] if rec else None


# --- 1 · every variable has an address -----------------------------------------------------

ADDR_LINES = ["char a = 'A';", "int b = 100;", "double e = 100.0;",
              'printf("a: %zu byte,  content %c\\n", sizeof a, a);',
              'printf("b: %zu bytes, content %d\\n", sizeof b, b);',
              'printf("e: %zu bytes, content %.1f\\n", sizeof e, e);']
ADDR = Proof("\n".join(ADDR_LINES), trace=True)
BYTE_X, BYTE_W, BYTES = 72, 24, 13        # byte b of the row at BYTE_X + BYTE_W * b


def address_draw(runs: list) -> str:
    loc = end_locals(runs[0])
    printed = re.findall(r"^(\w): (\d+) bytes?,\s+content (.+)$", runs[0]["out"], re.M)
    types = dict((n, t) for t, n in re.findall(r"^(\w+) (\w) =", "\n".join(ADDR_LINES[:3]), re.M))
    # Every declared variable must be on the row: a missed one shifts every stop
    # (a's line, with two spaces before "content", once went unread and b drew at 1000).
    if sorted(n for n, _, _ in printed) != sorted(types):
        raise ValueError(f"r08.address: read {[n for n, _, _ in printed]} from the output, declared {sorted(types)}")
    num = stops({n: loc[n]["at"] for n, _, _ in printed})
    span = max(num[n] - STOP_BASE + int(size) for n, size, _ in printed)
    if span > BYTES:
        raise ValueError(f"r08.address: the three variables span {span} bytes, more than the {BYTES} drawn")
    body = [txt(8, 96, "name", "entry", anchor="start"), txt(8, 120, "type", "entry", anchor="start"),
            txt(8, 144, "stop", "entry", anchor="start"), txt(8, 168, "bytes", "entry", anchor="start")]
    held = set()
    for n, size, content in printed:
        if int(size) != loc[n]["size"]:
            raise ValueError(f"r08.address: {n} printed {size} bytes, gdb read {loc[n]['size']}")
        first, size = num[n] - STOP_BASE, int(size)
        held |= set(range(first, first + size))
        x0, w = BYTE_X + BYTE_W * first, BYTE_W * size - 2
        cx = x0 + w / 2
        # A byte boundary is a notch at the top and bottom edge, so it never cuts the value.
        dividers = "".join(f'<line class="slot" x1="{x0 + BYTE_W * b - 1:g}" y1="{y0}" x2="{x0 + BYTE_W * b - 1:g}" '
                           f'y2="{y1}"/>' for b in range(1, size) for y0, y1 in ((40, 47), (65, 72)))
        body.append(f'<g><rect class="slot" x="{x0:g}" y="40" width="{w:g}" height="32"/>{dividers}'
                    + txt(cx, 61, content) + "</g>")
        body += [txt(cx, 96, n), txt(cx, 120, types[n]), txt(cx, 144, str(num[n])), txt(cx, 168, str(size))]
    body += [f'<rect class="spot" x="{BYTE_X + BYTE_W * b}" y="40" width="22" height="32"/>'
             for b in range(span) if b not in held]
    return svg(17 * T, 8 * T, "A row of byte slots: a one-byte char a, a four-byte int b and an eight-byte double e, "
               "each under its name, type, stop number and size", "".join(body))


ADDRESS_PLATE = Plate(
    "r08.address", "static", "Every variable stands at a numbered stop.",
    "A variable is a run of byte slots, and its stop is the number of its first byte. <code>&amp;b</code> reads "
    "b's stop number.",
    "Stops start at 1000 here to stay short. A real address is a long number that changes on every run, and the "
    "compiler, not the order of your lines, decides where each variable stands.",
    ADDR, address_draw, None,
    lambda runs: (listing(ADDR_LINES) + out_box(None, runs[0]["out"])
                  + '<p class="legend">A notch marks each byte inside a variable. The stops are where gdb found each variable, counted '
                    "from 1000; the sizes and contents are what the program printed.</p>"))


# --- 2 · pointer variables: a chest holding a card -------------------------------------------

VARS_LINES = ["int xyz = 50;", "int *p;          /* p can hold the address of an int */",
              "p = &xyz;        /* now p points to xyz */"]
TWO_LINES = ["int* p, q;", 'printf("%zu %zu\\n", sizeof p, sizeof q);']
VARS = Proof(("\n".join(VARS_LINES), "\n".join(TWO_LINES)), trace=True)


def vars_draw(runs: list) -> str:
    loc, two = end_locals(runs[0]), end_locals(runs[1])
    if loc["p"].get("p") != loc["xyz"]["at"]:
        raise ValueError("r08.vars: p's card does not name xyz's stop")
    num = stops({"xyz": loc["xyz"]["at"], "p": loc["p"]["at"]})
    sp, sq = runs[1]["out"].split()
    body = [frame(8, 8, 236, 224, "p = &xyz;"), chest(24, 44, None, loc["xyz"]["v"], "int xyz", w=2.5 * T, h=66),
            card(156, 44, None, str(num["xyz"]), "int *p"), rail(16, 236, 210),
            stop(54, 196, str(num["xyz"])), stop(186, 196, str(num["p"])),
            frame(256, 8, 144, 224, "int* p, q;"), card(264, 44, None, two["p"]["v"], "p"),
            chest(332, 44, None, two["q"]["v"], "q", w=2.5 * T, h=66),
            txt(294, 160, f"{sp} bytes"), txt(362, 184, f"{sq} bytes")]
    return svg(17 * T, 10 * T, "Chest xyz and chest p at two stops, p holding a card that names xyz's stop; beside "
               "them a card p and a plain chest q, with their sizes", "".join(body))


VARS_PLATE = Plate(
    "r08.vars", "static", "A pointer is a chest that holds a schedule card.",
    "<code>p = &amp;xyz;</code> writes xyz's stop number on a card in p's chest. p stands at a stop of its own, "
    "and in <code>int* p, q;</code> only p gets a card chest: q is a plain <code>int</code>.",
    "A card names any stop you write on it. C's type does more: an <code>int *</code> may only name an int's "
    "stop, gcc refuses the wrong kind, and the type says how many bytes *p reads there.",
    VARS, vars_draw, None,
    lambda runs: (listing(VARS_LINES) + listing(TWO_LINES, prefix="Q") + out_box(None, runs[1]["out"])
                  + '<p class="legend">The chests show what gdb read once each program\'s lines had run. In the '
                    "second, p and q are never set: ? is leftover bits. Its output is sizeof p and sizeof q. "
                    f"{STOPS}</p>"))


# --- 3 · dereferencing: follow the card ---------------------------------------------

# The lesson's own cell, recorded step by step under gdb.
DEREF_LINES = ["int x = 10;", "int *ptr = &x;", "int y = *ptr;", "*ptr = 25;", 'printf("%d %d %d\\n", x, y, *ptr);']
DEREF = Proof("\n".join(DEREF_LINES), trace=True)
SLOTS = [2.5 * T, 8.5 * T, 14.5 * T]    # where the three chests stand, left to right
RAIL_Y = 7.5 * T

# What each line did, in machine terms. The numbers are filled in from the run.
DEREF_NOTES = {
    1: "int x = 10; built chest x at stop {sx} and put 10 in it.",
    2: "int *ptr = &x; built chest ptr at stop {sp}. It holds no copy of x, only a card: go to {sx}.",
    3: "int y = *ptr; sent the train along ptr's card to stop {sx}. It read the {x3} there and put a copy in the new chest y.",
    4: "*ptr = 25; sent the train to stop {sx} again and swapped the item: x is now {x4}. y keeps its copy, {y4}.",
    5: "printf read x, then y, then *ptr, which is x again, and printed them.",
}


def deref_layout(runs: list) -> dict:
    """Stop numbers from the run's real addresses, and the chests placed left
    to right in address order."""
    end = runs[0]["steps"][-1]["stack"][0]["locals"]
    at = {name: end[name]["at"] for name in ("x", "ptr", "y")}
    num = stops(at)
    order = sorted(num, key=num.get)
    return {"at": at, "num": num, "slot": {name: SLOTS[i] for i, name in enumerate(order)}}


def deref_states(runs: list) -> dict:
    lay = deref_layout(runs)
    num, slot = lay["num"], lay["slot"]
    by_at = {a: name for name, a in lay["at"].items()}

    def value(name: str, v: dict) -> str:
        # ptr's chest shows its card: the stop number of the address it holds.
        return str(num[by_at[v["p"]]]) if name == "ptr" and "p" in v else v["v"]

    def extra(ran: int | None, before: dict, after: dict) -> dict:
        st: dict = {}
        if ran is not None and "*ptr" in DEREF_LINES[ran - 1]:
            st["tr"] = {"s": f"transform:translate({slot['x'] - slot['ptr']:g}px,0px)"}
            st["rt"] = {"c": "on"}
        elif "ptr" not in after:
            st["tr"] = {"c": "ghost"}
        fill = {"sx": num["x"], "sp": num["ptr"], "x3": after.get("x", ""), "x4": after.get("x", ""),
                "y4": after.get("y", "")}
        st["note"] = {"t": START_NOTE if ran is None else DEREF_NOTES[ran].format(**fill)}
        return st

    return chest_frames(runs[0]["steps"], [("x", "cx"), ("ptr", "cp"), ("y", "cy")], extra, value)


def deref_draw(runs: list) -> str:
    w, h = 17 * T, 9 * T
    lay = deref_layout(runs)
    num, slot = lay["num"], lay["slot"]
    body = [rail(T // 2, w - T // 2, RAIL_Y)]
    for name in ("x", "ptr", "y"):
        body.append(stop(slot[name], RAIL_Y - 14, str(num[name])))
    # All three chests the card's size, so they read as one row and the names sit on one line.
    cw, ch = 2.5 * T, 2.75 * T
    body += [chest(slot["x"] - cw / 2, T, "cx", "", "int x", w=cw, h=ch), card(slot["ptr"] - cw / 2, T, "cp", "", "int *ptr", h=ch),
             chest(slot["y"] - cw / 2, T, "cy", "", "int y", w=cw, h=ch),
             train(slot["ptr"], RAIL_Y, "tr", "*ptr")]
    lo, hi = sorted((slot["ptr"], slot["x"]))
    a, _ = stateful("rt", "route")
    body.append(f'<path {a} d="M{lo + 28:g} {RAIL_Y - 22:g} L{hi - 28:g} {RAIL_Y - 22:g}"/>')
    return svg(w, h, "Three chests at numbered train stops: x, ptr holding a card that names x's stop, and y", "".join(body))


def deref_readout(runs: list) -> str:
    return (listing(DEREF_LINES) + el("p", "note", "", "note") + out_box()
            + '<p class="legend">The highlighted line runs next. A blue outline marks what the last line changed. '
              'Stop numbers are the run\'s real distances in bytes, counted from 1000.</p>')


DEREF_PLATE = Plate(
    "r08.deref", "frames", "A pointer is a schedule card.",
    "Step through the lesson's five lines. Every *ptr sends the train to the stop on ptr's card.",
    "Real addresses are long numbers that change from run to run, and nothing travels: the CPU reads "
    "the address and goes straight there. The card is the part that carries over.",
    DEREF, deref_draw, deref_states, deref_readout)


# --- 4 · garbage and NULL ------------------------------------------------------------

NULL = [("int *p;", ["int *p;", "*p = 5;"]), ("p = NULL", ["int *p = NULL;", "*p = 5;"]),
        ("test p", ["int *p = NULL;", "if (p == NULL)", '    printf("nothing to point at yet\\n");'])]
# The two writes run under ASan alone, as the round's error cards do; gdb records
# what each card holds before the write.
NULL_PROOF = Proof(tuple("\n".join(lines) for _, lines in NULL), trace=True,
                   sanitize=("address", "address", False))
NULL_HOME, NULL_ZERO, NULL_JUNK = 38, 150, 330     # the train's x: under the card, at stop 0, at stop ?


def null_states(runs: list) -> dict:
    states = {}
    for (key, lines), run in zip(NULL, runs):
        rec = end_locals(run)["p"]
        held = str(rec["p"]) if "p" in rec else rec["v"]
        st: dict = {**warned(run), "cp-v": {"t": held}}
        st.update({f"L{i}": {"t": lines[i - 1] if i <= len(lines) else ""} for i in (1, 2, 3)})
        if run.get("report"):
            where = NULL_JUNK if held == "?" else NULL_ZERO
            st.update({"al": {"c": "on"}, "nl": {"c": "ghost"}, "err": {"t": asan_line(run["report"])},
                       "tr": {"s": f"transform:translate({where - NULL_HOME}px,0px)"}})
            st["note"] = {"t": (
                "p was never set: its card holds leftover bits, shown as ?, and gcc warned. *p = 5 sent the train "
                "to whatever stop those bits name. Here nothing stood there, and ASan stopped the run." if held == "?"
                else f"p's card holds {held}: NULL, the one address where nothing ever stands. *p = 5 sent the train "
                     "there, and ASan stopped the run at once.")}
        else:
            st.update({"nl": {"c": "on"}, "out": {"t": run["out"]},
                       "note": {"t": f"p's card holds {held}, NULL again, but nothing follows it: p == NULL only "
                                     "reads the card. The test is true, and printf ran."}})
        states[key] = st
    return {"order": [k for k, _ in NULL], "start": NULL[0][0], "states": states}


def null_draw(runs: list) -> str:
    body = [card(8, 20, "cp", "", "int *p"), rail(8, 400, 150),
            spot(NULL_ZERO - 28, 24, 56, 52, "none"), stop(NULL_ZERO, 136, "0"),
            spot(NULL_JUNK - 28, 24, 56, 52, "?"), stop(NULL_JUNK, 136, "?"),
            train(NULL_HOME, 150, "tr", "*p"),
            lamp(24, 186, "al", s=24, cls="alarm"), txt(48, 191, "ASan stopped the run", anchor="start"),
            lamp(252, 186, "nl", s=24), txt(276, 191, "p == NULL", anchor="start")]
    return svg(17 * T, 9 * T, "A card p, a rail with stop 0 and a stop marked ?, where no chest stands, a train "
               "that follows the card, an alarm lamp for ASan and a lamp for the test p == NULL", "".join(body))


NULL_PLATE = Plate(
    "r08.null", "pick", "A card can name a stop where nothing stands.",
    "Pick a card. A card never written holds junk; a NULL card names stop 0, where nothing ever stands. "
    "Following either one is a fault; reading the card is not.",
    "A train sent to an empty stop just stops. A C program that follows a bad pointer has undefined behaviour: "
    "with NULL it crashes at once, but a junk card can name a real chest, and the write then corrupts it quietly.",
    NULL_PROOF, null_draw, null_states,
    lambda runs: (listing(["", "", ""], vary=frozenset({1, 2, 3})) + gcc_line() + el("p", "err", "", "err")
                  + out_box() + el("p", "note", "", "note")
                  + '<p class="legend">The card shows what gdb read in p before the next line ran. NULL is 0, '
                    "the address itself, not a stop counted from 1000. The two writes ran under ASan.</p>"))


# --- 5 · pointers as parameters: swap through cards ------------------------------------------

SWAP_LINES = ["#include <stdio.h>", "", "void swap(int *x, int *y)", "{", "    int t = *x;", "    *x = *y;",
              "    *y = t;", "}", "", "int main(void)", "{", "    int a = 10, b = 5;", "    swap(&a, &b);",
              '    printf("%d %d\\n", a, b);', "    return 0;", "}"]
SWAP = Proof("\n".join(SWAP_LINES), trace=True)
SWAP_CHESTS = [("main:a", "ca"), ("main:b", "cb"), ("swap:x", "cx"), ("swap:y", "cy"), ("swap:t", "ct")]


def swap_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    main = end_locals(runs[0])
    num = stops({"a": main["a"]["at"], "b": main["b"]["at"]})
    by_at = {main[n]["at"]: num[n] for n in num}

    def value(name: str, rec: dict) -> str:
        # A card shows the stop of the address it holds: one of main's chests.
        return str(by_at[rec["p"]]) if "p" in rec else rec["v"]

    def notes(prev: dict | None, step: dict) -> dict:
        ran = prev and prev["line"]
        a, b, t = val(step, "main:a"), val(step, "main:b"), val(step, "swap:t")
        st: dict = {}
        if "swap" not in [f["fn"] for f in step["stack"]]:
            st["cf"] = {"c": "ghost"}
        if prev is None:
            text = START_NOTE
        elif ran == 11:
            text = "main begins."
        elif ran == 12:
            text = f"main built a = {a} at stop {num['a']} and b = {b} at stop {num['b']}."
        elif ran == 13:
            st.update({"dx": {"c": "on"}, "dy": {"c": "on"}})
            text = (f"The call copies &a and &b onto swap's cards: x names stop {num['a']}, y names stop {num['b']}. "
                    "The cards are copies; the chests they name are main's own.")
        elif ran == 5:
            st["dx"] = {"c": "on"}
            text = f"int t = *x; followed x's card to a and copied its {t} into t."
        elif ran == 6:
            st.update({"dx": {"c": "on"}, "dy": {"c": "on"}})
            text = f"*x = *y; followed y's card to b, read {b}, and followed x's card to put it in a: a is now {a}."
        elif ran == 7:
            st["dy"] = {"c": "on"}
            text = f"*y = t; put t's {val(prev, 'swap:t')} in the chest y's card names: b is now {b}."
        elif ran == 8:
            text = (f"swap returned, and its cards and t are torn down. main's a and b stay swapped: {a} and {b}. "
                    "They were changed in place.")
        elif ran == 14:
            text = f"printf printed {a} {b}."
        elif ran == 15:
            text = "return 0 ends main."
        else:
            text = "The program has ended."
        st["note"] = {"t": text}
        return st

    return walk(steps, SWAP_CHESTS, value, notes)


def swap_draw(runs: list) -> str:
    main = end_locals(runs[0])
    num = stops({"a": main["a"]["at"], "b": main["b"]["at"]})
    callee = (frame(4, 4, 400, 124, "swap") + card(48, 32, "cx", "", "int *x") + card(168, 32, "cy", "", "int *y")
              + chest(288, 32, "ct", "", "int t", w=2.5 * T, h=66))
    body = [group("cf", callee), frame(4, 140, 400, 112, "main"),
            chest(48, 168, "ca", "", "int a", w=2.5 * T), chest(168, 168, "cb", "", "int b", w=2.5 * T),
            txt(248, 196, f"a: stop {num['a']}", anchor="start"), txt(248, 220, f"b: stop {num['b']}", anchor="start"),
            dust([(48, 65), (36, 65), (36, 194), (48, 194)], "dx"),
            dust([(168, 65), (156, 65), (156, 194), (168, 194)], "dy")]
    return svg(17 * T, 11 * T, "swap's machine, with cards x and y and a chest t, built on top of main's, with chests "
               "a and b, and a line from each card down to the chest it names", "".join(body))


SWAP_PLATE = Plate(
    "r08.swap", "frames", "Pass the cards, and the swap works.",
    "Step through the lesson's swap. The call hands swap two cards naming main's chests, so every *x and *y "
    "reaches back into main.",
    "The cards are still copies: C passes everything by value, and swap could rewrite its own cards without "
    "main noticing. Only following a card reaches main's chests.",
    SWAP, swap_draw, swap_states,
    lambda runs: (listing(SWAP_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} A line lights when the run follows that card. A dashed chest is not '
                    f"built yet, or torn down. {STOPS}</p>"))


# --- 6 · arithmetic and the scale factor -------------------------------------------------

SCALE_PRINT = 'printf("%d %d\\n", (int)((char *)(p + 1) - (char *)p), (int)((char *)(p + 2) - (char *)p));'
SCALE = [("char", "char a[3] = {'A', 'B', 'C'};", "char *p = a;"),
         ("int", "int a[3] = {10, 20, 30};", "int *p = a;"),
         ("double", "double a[3] = {1.5, 2.5, 3.5};", "double *p = a;")]
SCALE_PROOF = Proof(tuple(f"{decl}\n{ptr}\n{SCALE_PRINT}" for _, decl, ptr in SCALE))
SC_CARD_X = [40, 172, 304]       # card k's left edge; its centre is 30 further
SC_BEND = [108, 120, 132]        # card k's line turns at this height: no two lines cross
SC_BYTE_X, SC_BYTE_DX, SC_BYTES = 12, 16, 24


def scale_parts(run: dict, decl: str) -> tuple[list[int], int, list[str]]:
    """The byte distances of p, p + 1 and p + 2, one element's size, and the items as written."""
    d1, d2 = (int(v) for v in run["out"].split())
    items = [i.strip("'") for i in re.search(r"\{(.*)\}", decl).group(1).split(", ")]
    return [0, d1, d2], d1, items


def scale_states(runs: list) -> dict:
    states = {}
    for (key, decl, ptr), run in zip(SCALE, runs):
        dist, size, _ = scale_parts(run, decl)
        st: dict = {f"c{k}-v": {"t": str(STOP_BASE + d)} for k, d in enumerate(dist)}
        st.update({f"g{other}": {"c": "gone"} for other, _, _ in SCALE if other != key})
        st.update({"L1": {"t": decl}, "L2": {"t": ptr}, "out": {"t": run["out"]}, "note": {"t": (
            f"One {key} is {size} byte{'s' if size != 1 else ''}, so p + 1 names the stop {dist[1]} "
            f"byte{'s' if dist[1] != 1 else ''} on, and p + 2 the stop {dist[2]} bytes on. The + counts chests, "
            "not bytes.")}})
        states[key] = st
    return {"order": [k for k, _, _ in SCALE], "start": SCALE[0][0], "states": states}


def scale_draw(runs: list) -> str:
    body = []
    for k, label in enumerate(("p", "p + 1", "p + 2")):
        body += [txt(SC_CARD_X[k] + 30, 20, label), card(SC_CARD_X[k], 28, f"c{k}", "", "")]
    for (key, decl, _), run in zip(SCALE, runs):
        dist, size, items = scale_parts(run, decl)
        if dist[2] + size > SC_BYTES:
            raise ValueError(f"r08.scale: three {key}s do not fit {SC_BYTES} byte slots")
        parts = []
        for k, (d, item) in enumerate(zip(dist, items)):
            x0, w = SC_BYTE_X + SC_BYTE_DX * d, SC_BYTE_DX * size - 2
            to, cx = x0 + 7, SC_CARD_X[k] + 30
            parts.append(f'<g><rect class="slot" x="{x0:g}" y="150" width="{w:g}" height="28"/>'
                         + txt(x0 + w / 2, 169, item) + "</g>")
            parts.append(dust([(cx, 94), (cx, SC_BEND[k]), (to, SC_BEND[k]), (to, 150)], on=True))
        body.append(group(f"g{key}", "".join(parts)))
    body += [f'<line class="tick" x1="{SC_BYTE_X + SC_BYTE_DX * b - 1}" y1="184" x2="{SC_BYTE_X + SC_BYTE_DX * b - 1}" '
             f'y2="192"/>' for b in range(SC_BYTES + 1)]
    body.append(txt(204, 211, "one byte between ticks"))
    return svg(17 * T, 9 * T, "Three cards, p, p + 1 and p + 2, each with a line down to the first byte of an "
               "element in a row of byte slots, over a ruler with a tick at every byte", "".join(body))


SCALE_PLATE = Plate(
    "r08.scale", "pick", "p + 1 moves one chest, whatever its size.",
    "Pick an element type. p + 1 names the next chest's stop, so the step in bytes is one chest's size: the "
    "<b>scale factor</b>.",
    "A train moves to the next stop. A pointer moves only inside one array, or to just past its end: p + 5 on a "
    "three-chest row is undefined even if nothing follows it.",
    SCALE_PROOF, scale_draw, scale_states,
    lambda runs: (listing(["", "", SCALE_PRINT], vary=frozenset({1, 2})) + out_box() + el("p", "note", "", "note")
                  + f'<p class="legend">The output is how many bytes p + 1 and p + 2 lie past p. {STOPS} The items '
                    "are the initialiser's, as written.</p>"))


# --- 7 · arrays and pointers: x is chest 0's stop -------------------------------------------

ARR_ROW = ["int x[5] = {1, 2, 3, 4, 5};", "for (int k = 0; k < 5; k++)",
           '    printf("%d ", (int)((char *)&x[k] - (char *)x));', 'printf("\\n");']


def arr_lines(i: int) -> list[str]:
    return ["int x[5] = {1, 2, 3, 4, 5};", "int *p = x;",
            f'printf("%d %d %d %d\\n", x[{i}], *(x + {i}), p[{i}], *(p + {i}));',
            f'printf("%d\\n", (int)((char *)(x + {i}) - (char *)x));']


ARR_PICKS = [0, 2, 4]
ARR_MOVE = ["int x[5] = {1, 2, 3, 4, 5};", "x++;"]
ARR = [(f"x[{i}]", arr_lines(i)) for i in ARR_PICKS] + [("x++", ARR_MOVE)]
# First the distance of each chest from x, for the stops; then one run per pick.
ARR_PROOF = Proof(("\n".join(ARR_ROW),) + tuple("\n".join(lines) for _, lines in ARR),
                  compile_error=(None,) * (1 + len(ARR_PICKS)) + ("lvalue required as increment operand",))
AX, ADX, A_RAIL = 56, 70, 198     # chest k at AX + ADX * k, 56 wide


def arrays_states(runs: list) -> dict:
    row, *picks = runs
    dist = row["out"].split()
    states = {}
    for (key, lines), run in zip(ARR, picks):
        st: dict = {f"L{n}": {"t": lines[n - 1] if n <= len(lines) else ""} for n in range(1, 5)}
        if "error" in run:
            _, _, message = first_error(run["error"])
            st.update({"u-t": {"t": key}, "u": {"c": "halt"}, "sg-s": {"c": "ghost"}, "sg": {"t": ""},
                       "err": {"t": f"error: {message}"}, "note": {"t": (
                           "x is not a chest holding a card: it is the row's own stop, and nothing can move it. gcc "
                           "refuses x++. A pointer copied from it, p = x, is a card in a chest, and p++ is fine.")}})
        else:
            i = int(re.search(r"\[(\d+)\]", key).group(1))
            values, d = run["out"].split("\n")[0].split(), run["out"].split("\n")[1]
            if d != dist[i]:
                raise ValueError(f"r08.arrays: x + {i} is {d} bytes on, but chest {i} stands {dist[i]} bytes on")
            stop_no = str(STOP_BASE + int(d))
            st.update({"u-t": {"t": f"x + {i}"}, "sg": {"t": stop_no}, f"a{i}": {"c": "new"},
                       "tr": {"s": f"transform:translate({ADX * i}px,0px)"}, "out": {"t": run["out"]},
                       "note": {"t": f"x is chest 0's stop, {STOP_BASE + int(dist[0])}. x + {i} is {d} bytes on: "
                                     f"stop {stop_no}, chest x[{i}]. x[{i}], *(x + {i}), p[{i}] and *(p + {i}) all "
                                     f"reached it and printed {values[0]}."}})
        states[key] = st
    return {"order": [k for k, _ in ARR], "start": ARR[0][0], "states": states}


def arrays_draw(runs: list) -> str:
    dist = runs[0]["out"].split()
    items = re.search(r"\{(.*)\}", ARR_ROW[0]).group(1).split(", ")
    body = [unit(8, 8, 140, 36, "u", ""), belt(148, 188, 26), sign(188, 8, 84, 36, "sg", ""),
            txt(8, 87, "x", "boxname", anchor="start"), rail(8, 400, A_RAIL)]
    for k, (d, item) in enumerate(zip(dist, items)):
        cx = AX + ADX * k + 28
        body += [chest(AX + ADX * k, 56, f"a{k}", item, f"x[{k}]", w=56), stop(cx, A_RAIL - 14, str(STOP_BASE + int(d)))]
    body.append(train(AX + 28, A_RAIL, "tr", "x + i"))
    return svg(17 * T, 9 * T, "A machine that works out x + i and a sign with the stop it names; five chests x[0] to "
               "x[4] at stops on a rail, and a train that goes to the stop", "".join(body))


ARRAYS_PLATE = Plate(
    "r08.arrays", "pick", "An array's name is chest 0's stop.",
    "Pick an index. x + i is a stop number i chests on, and x[i] means exactly *(x + i): follow that stop. "
    "A card copied from x, p, reaches the same chests.",
    "x is a stop number, not a card in a chest, so it cannot be moved, and sizeof x weighs the whole row "
    "where sizeof p weighs one card. Only in a parameter, int a[], is the name really a card.",
    ARR_PROOF, arrays_draw, arrays_states,
    lambda runs: (listing(["", "", "", ""], vary=frozenset({1, 2, 3, 4})) + el("p", "err", "", "err") + out_box()
                  + el("p", "note", "", "note")
                  + f'<p class="legend">{STOPS} The chests hold the initialiser\'s items, as written; a second run '
                    "printed each chest's distance from x.</p>"))


# --- 8 · *p++, (*p)++, ++*p: a dispenser and a card ----------------------------------------

INC_ROW = ["int a[] = {5, 10, 15};", "for (int k = 0; k < 3; k++)",
           '    printf("%d ", (int)((char *)&a[k] - (char *)a));', 'printf("\\n");']
INC_EXPRS = ["*p++", "(*p)++", "++*p", "*++p"]
INC_PRINT = 'printf("%d %d | %d %d %d\\n", v, (int)((char *)p - (char *)a), a[0], a[1], a[2]);'
INC_PROOF = Proof(("\n".join(INC_ROW),) + tuple(f"int a[] = {{5, 10, 15}};\nint *p = a;\nint v = {e};\n{INC_PRINT}"
                                                for e in INC_EXPRS))
IX, IDX, I_RAIL = 122, 96, 180    # chest k at IX + IDX * k, 60 wide

INC_NOTES = {
    "*p++": "*p++ groups as *(p++): it hands out *p, the {v} at stop {s0}, and p moves on to stop {s}. The row is "
            "unchanged.",
    "(*p)++": "(*p)++ hands out a[0]'s old {v}, then a[0] goes up by 1. p stays at stop {s}.",
    "++*p": "++*p groups as ++(*p): a[0] goes up by 1 first, and the new {v} is handed out. p stays at stop {s}.",
    "*++p": "*++p groups as *(++p): p moves first, to stop {s}, and hands out what is there, {v}.",
}


def incr_states(runs: list) -> dict:
    row, *picks = runs
    dist = row["out"].split()
    start = re.search(r"\{(.*)\}", INC_ROW[0]).group(1).split(", ")
    states = {}
    for expr, run in zip(INC_EXPRS, picks):
        v, d, bar, *after = run["out"].split()
        if bar != "|" or d not in dist:
            raise ValueError(f"r08.incr: {expr} printed {run['out']!r}, not v, a chest's distance, | and the row")
        k = dist.index(d)
        st: dict = {"cp-v": {"t": str(STOP_BASE + int(d))}, "tr": {"s": f"transform:translate({IDX * k}px,0px)"},
                    "sg": {"t": v}, "L3": {"t": f"int v = {expr};"}, "out": {"t": run["out"]},
                    "note": {"t": INC_NOTES[expr].format(v=v, s=STOP_BASE + int(d), s0=STOP_BASE + int(dist[0]))}}
        if d != dist[0]:
            st["cp"] = {"c": "new"}
        for j, item in enumerate(after):
            st[f"a{j}-v"] = {"t": item}
            if item != start[j]:
                st[f"a{j}"] = {"c": "new"}
        states[expr] = st
    return {"order": INC_EXPRS, "start": INC_EXPRS[0], "states": states}


def incr_draw(runs: list) -> str:
    dist = runs[0]["out"].split()
    body = [card(8, 24, "cp", "", "int *p"), rail(8, 400, I_RAIL)]
    for k, d in enumerate(dist):
        cx = IX + IDX * k + 30
        body += [chest(IX + IDX * k, 24, f"a{k}", "", f"a[{k}]", w=2.5 * T, h=66),
                 stop(cx, I_RAIL - 14, str(STOP_BASE + int(d)))]
    body += [train(IX + 30, I_RAIL, "tr", "p"), sign(120, 196, 280, 36, "sg", "", "v =")]
    return svg(17 * T, 10 * T, "A card p, three chests a[0] to a[2] at stops on a rail, a train at the stop p names, "
               "and a sign showing what the expression handed out", "".join(body))


INCR_PLATE = Plate(
    "r08.incr", "pick", "*p++ moves the card; (*p)++ changes the chest.",
    "Pick an expression. Each one hands a value to v, like r03's ticket dispenser, and either moves p's card "
    "to the next stop or changes the chest the card names.",
    "A dispenser does one thing per press. These expressions do two, a read and a change, and postfix ++ binds "
    "tighter than *: brackets are the only way to tell C which ++ you mean.",
    INC_PROOF, incr_draw, incr_states,
    lambda runs: (listing(["int a[] = {5, 10, 15};", "int *p = a;", ""], vary=frozenset({3})) + out_box()
                  + el("p", "note", "", "note")
                  + f'<p class="legend">The output is v, p\'s distance from a in bytes, and the row after the line. '
                    f"The train stands at the stop p names after it. {STOPS}</p>"))


# --- 9 · dangling pointers: a card for a torn-down chest --------------------------------------

DANGLE_LINES = ["#include <stdio.h>", "", "int *bad(void)", "{", "    int x = 5;",
                "    return &x;          /* x dies here; the address outlives it */", "}", "", "int main(void)", "{",
                "    int *p = bad();", "    (void)p;            /* never used: using it is undefined */",
                "    return 0;", "}"]
DANGLE = Proof("\n".join(DANGLE_LINES), trace=True)


def dangle_parts(runs: list) -> tuple[str, int, int]:
    """x's value and stop while bad ran, and what gdb read in p after the call."""
    inside = [s for s in runs[0]["steps"] if s["stack"] and s["stack"][0]["fn"] == "bad" and "x" in s["stack"][0]["locals"]]
    if not inside:
        raise ValueError("r08.dangle: gdb never saw x inside bad")
    x = inside[-1]["stack"][0]["locals"]["x"]
    held = end_locals(runs[0])["p"].get("p")
    if held != 0:
        raise ValueError(f"r08.dangle: the plate says gcc wrote 0 on the card; gdb read {held}")
    return x["v"], stops({"x": x["at"]})["x"], held


def dangle_draw(runs: list) -> str:
    x, sx, held = dangle_parts(runs)
    gone = (frame(8, 8, 392, 104, "bad") + chest(24, 36, None, x, "int x", w=56)
            + txt(100, 67, f"stood at stop {sx}", anchor="start"))
    body = [f'<g class="grp ghost">{gone}</g>', frame(8, 124, 392, 112, "main"), card(24, 148, None, str(held), "int *p"),
            txt(100, 178, f"gcc wrote {held} on the card:", anchor="start"),
            txt(100, 202, f"NULL, not the dead stop {sx}", anchor="start")]
    return svg(17 * T, 10 * T, "bad's machine, torn down, with its chest x; main below, with a card p that holds 0",
               "".join(body))


def dangle_readout(runs: list) -> str:
    message, flag = first_warning(runs[0]["warn"])
    return (listing(DANGLE_LINES) + f'<p class="legend">gcc -Wall: <i>{message}</i> <span class="flag">{flag}</span></p>'
            + '<p class="legend">x and its stop are what gdb read while bad ran; the card holds what gdb read in p '
              f"after the call. {STOPS}</p>")


DANGLE_PLATE = Plate(
    "r08.dangle", "static", "A card can outlive its chest.",
    "<code>return &amp;x;</code> hands back x's stop, and at the return x is torn down. gcc warns, and in this "
    "build goes further: it writes 0, NULL, on the card instead.",
    "NULL on the card is gcc's own choice, not C's rule: a use then crashes at once. Another compiler hands back "
    "the dead stop itself, where the next call builds its own chests, and *p reads whatever they hold.",
    DANGLE, dangle_draw, None, dangle_readout)


# --- 10 · pointers to pointers: a card that leads to a card --------------------------------------

PP_LINES = ["int x = 7;", "int *p = &x;", "int **pp = &p;", "**pp = 9;", 'printf("%d %d %d\\n", x, *p, **pp);']
PP = Proof("\n".join(PP_LINES), trace=True)
PP_NOTES = {
    1: "int x = 7; built chest x at stop {sx}.",
    2: "int *p = &x; built chest p at stop {sp}, holding a card: go to {sx}.",
    3: "int **pp = &p; built chest pp at stop {spp}. Its card names p's stop, {sp}: a card that leads to a card.",
    4: "**pp = 9; followed pp's card to p, then p's card to x, and put 9 there: x is now {x}.",
    5: "printf read x, *p and **pp: all three reach the same chest.",
}


def pp_layout(runs: list) -> dict:
    end = end_locals(runs[0])
    at = {name: end[name]["at"] for name in ("x", "p", "pp")}
    num = stops(at)
    order = sorted(num, key=num.get)
    if order[1] != "p":
        raise ValueError(f"r08.pp: p does not stand between x and pp ({order}); the routes would cross")
    return {"at": at, "num": num, "slot": {name: SLOTS[i] for i, name in enumerate(order)}}


def pp_states(runs: list) -> dict:
    lay = pp_layout(runs)
    num, slot = lay["num"], lay["slot"]
    by_at = {a: name for name, a in lay["at"].items()}

    def value(name: str, v: dict) -> str:
        return str(num[by_at[v["p"]]]) if "p" in v else v["v"]

    def extra(ran: int | None, before: dict, after: dict) -> dict:
        st: dict = {}
        if ran == 4:       # **pp = 9
            st.update({"tr": {"s": f"transform:translate({slot['x'] - slot['pp']:g}px,0px)"}, "r1": {"c": "on"},
                       "r2": {"c": "on"}})
        elif "pp" not in after:
            st["tr"] = {"c": "ghost"}
        fill = {"sx": num["x"], "sp": num["p"], "spp": num["pp"], "x": after.get("x", "")}
        st["note"] = {"t": START_NOTE if ran is None else PP_NOTES[ran].format(**fill)}
        return st

    return chest_frames(runs[0]["steps"], [("x", "cx"), ("p", "cp"), ("pp", "cq")], extra, value)


def pp_draw(runs: list) -> str:
    lay = pp_layout(runs)
    num, slot = lay["num"], lay["slot"]
    cw, ch = 2.5 * T, 2.75 * T
    body = [rail(T // 2, 17 * T - T // 2, RAIL_Y)]
    body += [stop(slot[n], RAIL_Y - 14, str(num[n])) for n in ("x", "p", "pp")]
    body += [chest(slot["x"] - cw / 2, T, "cx", "", "int x", w=cw, h=ch),
             card(slot["p"] - cw / 2, T, "cp", "", "int *p", h=ch), card(slot["pp"] - cw / 2, T, "cq", "", "int **pp", h=ch)]
    for k, (a, b) in (("r1", ("pp", "p")), ("r2", ("p", "x"))):
        lo, hi = sorted((slot[a], slot[b]))
        attrs, _ = stateful(k, "route")
        body.append(f'<path {attrs} d="M{lo + 28:g} {RAIL_Y - 22:g} L{hi - 28:g} {RAIL_Y - 22:g}"/>')
    body.append(train(slot["pp"], RAIL_Y, "tr", "**pp"))
    return svg(17 * T, 9 * T, "Chest x, card p naming x's stop and card pp naming p's stop, at stops on a rail, and a "
               "train that follows both cards", "".join(body))


PP_PLATE = Plate(
    "r08.pp", "frames", "A card can name a chest that holds a card.",
    "Step through the lesson's cell. pp's card names p's stop, and p's card names x's: **pp follows both.",
    "A real CPU makes two reads, one per *, and travels nowhere. The type counts the cards: int ** says two "
    "steps to an int, and gcc refuses an int ** where an int * is needed.",
    PP, pp_draw, pp_states,
    lambda runs: (listing(PP_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} A blue outline marks what the last line changed. {STOPS}</p>'))


PLATES = [ADDRESS_PLATE, VARS_PLATE, DEREF_PLATE, NULL_PLATE, SWAP_PLATE, SCALE_PLATE, ARRAYS_PLATE, INCR_PLATE,
          DANGLE_PLATE, PP_PLATE]
