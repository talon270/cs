"""
PLATES · r06 · arrays
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
gdb's values, the program's output, gcc's own message, or ASan's report. An
array is a row of identical chests at consecutive stops, and the inserter that
reaches into a chest by its index does not stop at the end of the row.

  · r06.declare  five chests and the floor past them; sizeof counts the bytes (gdb)
  · r06.memory   the chests' stops, one element's size apart
  · r06.init     an initialiser list poured into the chests (gdb)
  · r06.walk     an inserter walks the row by j (gdb)
  · r06.bounds   the inserter reaches past the row, and ASan stops the run
  · r06.whole    no whole-row inserter: b = a refused, a == b compares stops
  · r06.loops    reverse in place: two inserters walk towards each other (gdb)
  · r06.shift    one shift walked in both directions (gdb)
  · r06.grid     a 3 x 4 grid laid on one belt, row after row
  · r06.chars    letter chests ending in a '\\0' block, and a row without one

r06.bounds and r06.chars run under ASan alone, as the round's error cards do:
built with UBSan as well, UBSan's index check stops marks[5] = 75 first.
"""

from __future__ import annotations

import re

from machines import (CHEST_MIN_H, START_NOTE, STOP_BASE, T, Plate, Proof, belt, cell, chest, dust, el, first_error,
                      first_warning, group, inserter, lamp, listing, out_box, rail, run_frames, spot, stop, svg, txt,
                      unit)


def bracket(x0: float, x1: float, tip: float, bar: float) -> str:
    """A bracket under or over the parts from x0 to x1: its bar at y bar, both
    ends bent to y tip, towards the parts it groups. It stops 3 units short of
    each end, so brackets side by side read as separate brackets, not one ruler."""
    return f'<path class="span" d="M{x0 + 3:g} {tip:g} V{bar:g} H{x1 - 3:g} V{tip:g}"/>'


def lists(line: str) -> list[list[str]]:
    """Each initialiser list in a line of code, its items as written."""
    return [g.split(", ") for g in re.findall(r"\{(.*?)\}", line)]


def end_locals(run: dict) -> dict:
    """gdb's record of the cell's variables once the run has ended."""
    return run["steps"][-1]["stack"][0]["locals"]


def asan_fault(report: list[str]) -> str:
    """The fault ASan names on its error line, such as stack-buffer-overflow."""
    for line in report:
        found = re.search(r"ERROR: AddressSanitizer: ([\w-]+)", line)
        if found:
            return found.group(1)
    raise ValueError(f"no AddressSanitizer error line in {report!r}")


def gcc_line() -> str:
    """What gcc -Wall said, the flag in a span of its own so it never breaks."""
    return '<p class="legend">gcc -Wall: ' + el("i", "wn", "") + " " + el("span", "wf", "", "flag") + "</p>"


NEXT = "The highlighted line runs next."
SPLIT = (" Both headers are split over three lines, so the start, the check and the step each run as a step of "
         "their own.")


# --- 1 · declaring: a row of five chests --------------------------------------------------

DECLARE_LINES = ["int marks[5];",
                 'printf("%zu %zu %zu\\n", sizeof marks, sizeof marks[0], sizeof marks / sizeof marks[0]);']
DECLARE = Proof("\n".join(DECLARE_LINES), trace=True)
DECL_X, DECL_DX = 72, 56      # chest [i] at DECL_X + DECL_DX * i, 48 wide


def declare_draw(runs: list) -> str:
    whole, one, count = runs[0]["out"].split()
    vals = end_locals(runs[0])["marks"]["v"]
    n = len(vals)
    right = DECL_X + DECL_DX * (n - 1) + 2 * T
    body = [txt(8, 69, "marks", "boxname", anchor="start"),
            bracket(DECL_X, right, 36, 28), txt((DECL_X + right) / 2, 18, f"sizeof marks: {whole} bytes")]
    body += [chest(DECL_X + DECL_DX * i, 40, None, v, f"[{i}]") for i, v in enumerate(vals)]
    body += [spot(DECL_X + DECL_DX * n, 40, 2 * T, CHEST_MIN_H, "none", f"[{n}]"),
             txt(204, 134, f"each chest {one} bytes: {whole} / {one} = {count} chests")]
    return svg(17 * T, 6 * T, "Five chests in a row named marks, numbered 0 to 4, each holding ?, an empty place "
               "numbered 5 after them, and a bracket over the row for sizeof marks", "".join(body))


def declare_readout(runs: list) -> str:
    return (listing(DECLARE_LINES) + out_box(None, runs[0]["out"])
            + '<p class="legend">The chests show what gdb read right after <code>int marks[5];</code> ran: ? marks a '
              "chest that holds leftover bits. The program printed sizeof marks, sizeof marks[0] and their "
              "quotient.</p>")


DECLARE_PLATE = Plate(
    "r06.declare", "static", "An array is a row of identical chests.",
    "<code>int marks[5];</code> sets five <code>int</code> chests side by side under one name, numbered from 0. "
    "The place after the last one holds no chest.",
    "A row of real chests ends at a wall. Nothing in memory marks where an array ends: the place after [4] holds "
    "whatever comes next, and C lets an index reach it (section 5).",
    DECLARE, declare_draw, None, declare_readout)


# --- 2 · memory: chests at consecutive stops -------------------------------------------------

MEM_LINES = ["int data[4];", "for (int i = 0; i < 4; i++)",
             '    printf("%d ", (int)((char *)&data[i] - (char *)&data[0]));', 'printf("\\n");',
             'printf("%zu\\n", sizeof data[0]);']
MEMORY = Proof("\n".join(MEM_LINES))
SLOT_X, SLOT_DX, SLOTS = 17, 24, 16      # byte slot b at SLOT_X + SLOT_DX * b, 22 wide


def memory_draw(runs: list) -> str:
    dists, size = runs[0]["out"].splitlines()
    dist, per = [int(d) for d in dists.split()], int(size)
    if max(dist) + per > SLOTS:
        raise ValueError(f"r06.memory: distances {dist} of {per} bytes each do not fit {SLOTS} slots")
    body = [rail(8, 400, 60)]
    for i, d in enumerate(dist):
        x0, x1 = SLOT_X + SLOT_DX * d, SLOT_X + SLOT_DX * (d + per - 1) + 22
        body.append(stop(x0 + 11, 56, str(STOP_BASE + d)))
        body += [f'<rect class="slot" x="{SLOT_X + SLOT_DX * (d + b)}" y="76" width="22" height="22"/>'
                 for b in range(per)]
        body += [bracket(x0, x1, 104, 110), txt((x0 + x1) / 2, 128, f"data[{i}]")]
    return svg(17 * T, 6 * T, "A rail of byte slots, four to an element, with a numbered stop at the first byte of "
               "each element of data", "".join(body))


def memory_readout(runs: list) -> str:
    return (listing(MEM_LINES) + out_box(None, runs[0]["out"])
            + "<p class=\"legend\">The first line is each element's distance in bytes from data[0]; the second is "
              "sizeof data[0]. A stop number is that distance counted from 1000: the gaps are this run's, the 1000 "
              "is a label.</p>")


MEMORY_PLATE = Plate(
    "r06.memory", "static", "An array's chests stand at consecutive stops.",
    "Each <code>int</code> chest is a run of byte slots, and the next chest starts where the last one ends, so "
    "the stops step by the size of one element.",
    "Stops start at 1000 here to stay short. Real addresses are long numbers that change on every run; only the "
    "gaps between them, which this run printed, carry over.",
    MEMORY, memory_draw, None, memory_readout)


# --- 3 · initialising: a list poured into the chests -------------------------------------------

INIT = [("{72, 83, 65, 80, 76}", "int a[5] = {72, 83, 65, 80, 76};"), ("{24, -12, 35}", "int a[5] = {24, -12, 35};"),
        ("{0}", "int a[5] = {0};"), ("a[] = {1, 1, 1, 0}", "int a[] = {1, 1, 1, 0};"), ("no list", "int a[5];")]
INIT_COUNT = 'printf("%zu\\n", sizeof a / sizeof a[0]);'
INIT_PROOF = Proof(tuple(f"{decl}\n{INIT_COUNT}" for _, decl in INIT), trace=True)
INIT_X, INIT_DX, INIT_N = 56, 64, 5      # list cell and chest i at INIT_X + INIT_DX * i; places drawn


def init_note(decl: str, given: list[str], vals: list[str], count: str) -> str:
    """What the declaration did, checked against gdb's values: a note the run
    does not bear out refuses the build."""
    rest = vals[len(given):]
    if not given:
        claim, ok = "no list: each chest keeps leftover bits (?)", all(v == "?" for v in vals)
    elif "[]" in decl:
        claim, ok = f"no size: the {count} items set it", vals == given
    elif not rest:
        claim, ok = "one item for each chest", vals == given
    elif given == ["0"]:
        claim, ok = "one 0 given, and the rest became 0 too", all(v == "0" for v in vals)
    else:
        claim, ok = "the list ran out: the rest became 0", vals[:len(given)] == given and all(v == "0" for v in rest)
    if not ok:
        raise ValueError(f"r06.init: {decl} recorded {vals}, which does not bear out {claim!r}")
    return claim


def init_states(runs: list) -> dict:
    states = {}
    for (key, decl), run in zip(INIT, runs):
        given = lists(decl)[0] if "{" in decl else []
        vals, count = end_locals(run)["a"]["v"], run["out"].strip()
        if len(vals) > INIT_N:
            raise ValueError(f"r06.init: {decl} has {len(vals)} chests; the plate draws {INIT_N}")
        st: dict = {"L1": {"t": decl}, "out": {"t": run["out"]}, "nt": {"t": init_note(decl, given, vals, count)}}
        for i in range(INIT_N):
            if i < len(given):
                st[f"l{i}-t"] = {"t": given[i]}
                st[f"d{i}"] = {"c": "on"}
            else:
                st[f"l{i}"] = {"c": "ghost"}
            if i < len(vals):
                st[f"a{i}-v"] = {"t": vals[i]}
            else:
                st[f"x{i}"] = {"c": "gone"}
        states[key] = st
    return {"order": [k for k, _ in INIT], "start": INIT[0][0], "states": states}


def init_draw(runs: list) -> str:
    body = [txt(8, 47, "list", "entry", anchor="start")]
    for i in range(INIT_N):
        x = INIT_X + INIT_DX * i
        body.append(group(f"x{i}", cell(x, 24, 2 * T, 36, f"l{i}") + dust([(x + T, 64), (x + T, 96)], f"d{i}")
                          + chest(x, 96, f"a{i}", "", f"a[{i}]")))
    body.append(txt(204, 196, "", "", "nt"))
    return svg(17 * T, 9 * T, "Five list cells over five chests named a[0] to a[4], a dust line from each cell down "
               "to its chest", "".join(body))


INIT_PLATE = Plate(
    "r06.init", "pick", "An initialiser is a list poured into the chests.",
    "Pick a declaration. Each item in the list runs down its own line into the chest below it; what the chests "
    "then hold is what gdb read.",
    "A machine with nothing to give leaves a chest empty. C never does: a list that runs out fills the rest "
    "with 0, and with no list at all, inside a function, each chest keeps whatever bits were there.",
    INIT_PROOF, init_draw, init_states,
    lambda runs: (listing([INIT[0][1], INIT_COUNT], vary=frozenset({1})) + out_box()
                  + '<p class="legend">gdb read the chests right after the declaration ran. The program printed '
                    "sizeof a / sizeof a[0]: the number of chests.</p>"))


# --- 4 · reading and printing: an inserter walks the row --------------------------------------

WALK_LINES = ["double a[3];", "for (int j = 0;", "     j < 3;", "     j++)", '    scanf("%lf", &a[j]);',
              "for (int j = 0;", "     j < 3;", "     j++)", '    printf("%.2f ", a[j]);', 'printf("\\n");']
WALK_IN = "2.5 4 1.25\n"
WALK = Proof("\n".join(WALK_LINES), stdin=(WALK_IN,), trace=True)
WALK_KEYS = WALK_IN.split()
WALK_X, WALK_DX = 96, 80          # chest a[i] at WALK_X + WALK_DX * i, 64 wide; the inserter follows j by WALK_DX
KEY_X, KEY_DX = 64, 66            # input key i at KEY_X + KEY_DX * i, 60 wide
WALK_CHECKS = {3: 5, 7: 9}        # each loop's check, and the body line it leads to
WALK_REACH = (5, 9)               # the lines that reach into a[j]


def walk_states(runs: list) -> dict:
    taken, at = 0, 0      # keys scanf has taken; the index the inserter stands at

    def say(ran: int | None, now: int | None, before: dict, after: dict) -> dict:
        nonlocal taken, at
        if ran == 5:
            taken += 1
        st: dict = {f"k{i}": {"c": "gone"} for i in range(taken)}
        if "a" not in after:
            st["sp"] = {"c": "ghost"}           # no row yet, so no floor past its end
        if now == 5:
            st[f"k{taken}"] = {"c": "new"}       # the key scanf takes next
        j, a = after.get("j"), after.get("a")
        if j is not None:
            at = int(j)
        st["ins"] = {"s": f"transform:translate({WALK_DX * at}px,0px)",
                     **({"c": "ghost"} if j is None else {"c": "on"} if now in WALK_REACH else {})}
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = "double a[3]; built three chests in a row. They hold leftover bits, shown as ?."
        elif ran in (2, 6):
            t = f"The start built j and set it to {j}: the inserter stands over a[{j}]."
        elif ran in WALK_CHECKS and now == WALK_CHECKS[ran]:
            t = f"{j} < 3 is true, so the arm reaches into a[{j}]."
        elif ran in WALK_CHECKS:
            t = (f"{before['j']} < 3 is false, so the loop stops before the arm reaches in. j belonged to the "
                 "loop, so it is gone.")
        elif ran == 5:
            t = f"scanf took {a[at]} off the belt, and the inserter put it in a[{j}]."
        elif ran == 9:
            t = f"printf read a[{j}] and printed it with two decimals."
        elif ran in (4, 8):
            t = f"j++ made j {j}." + (f" There is no chest a[{j}]: the inserter stands past the row, and the check "
                                       "runs next." if at >= len(a) else "")
        else:
            t = 'printf("\\n") ended the line.'
        st["note"] = {"t": t}
        return st

    return run_frames(runs[0]["steps"], [("j", "cj")] + [(f"a[{i}]", f"a{i}") for i in range(3)], {}, {}, say)


def walk_draw(runs: list) -> str:
    body = [txt(8, 31, "input", "entry", anchor="start"), belt(KEY_X + KEY_DX * len(WALK_KEYS) - 6, KEY_X - 4, 26)]
    body += [cell(KEY_X + KEY_DX * i, 8, 60, 36, f"k{i}", v) for i, v in enumerate(WALK_KEYS)]
    body.append(chest(8, 104, "cj", "", "int j", w=56, h=56))
    body += [chest(WALK_X + WALK_DX * i, 104, f"a{i}", "", f"a[{i}]", w=64, h=56) for i in range(3)]
    body += [group("sp", spot(WALK_X + WALK_DX * 3, 104, 64, 56, "none", "a[3]")), inserter(WALK_X + 32, 72, "ins")]
    return svg(17 * T, 8 * T, "A keyboard belt holding 2.5, 4 and 1.25; chest j; chests a[0] to a[2] with an empty "
               "place after them; and an inserter over a[0]", "".join(body))


WALK_PLATE = Plate(
    "r06.walk", "frames", "A loop walks an inserter along the row.",
    "Step through the lesson's read-and-print cell. j moves the inserter one chest a pass: scanf fills the chest "
    "under it, and later printf reads it.",
    "A factory inserter stops at the last chest. Here only the check j &lt; 3 stops it, and the check runs before "
    "the arm reaches in: when j is 3, the inserter already stands past the row.",
    WALK, walk_draw, walk_states,
    lambda runs: (listing(WALK_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT}{SPLIT} The inserter is outlined when the next line reaches into a[j]; '
                    "a key leaves the belt once scanf has taken it.</p>"))


# --- 5 · bounds: the inserter reaches past the row --------------------------------------------

def bounds_code(index: int | None) -> str:
    """The lesson's marks[i] = 75 at one index, then the row printed. With no
    index, the row as the initialiser left it."""
    write = [] if index is None else [f"marks[{index}] = 75;"]
    return "\n".join(["int marks[5] = {0};", *write, "for (int i = 0; i < 5; i++)", '    printf("%d ", marks[i]);',
                      'printf("\\n");'])


BOUNDS = [("marks[4]", 4), ("marks[5]", 5), ("marks[8]", 8)]
# Each index once, past the end under ASan alone, as the error cards build; then the row
# with no write, whose values a run that ASan stopped shows in its chests.
BOUNDS_PROOF = Proof(tuple(bounds_code(i) for _, i in BOUNDS) + (bounds_code(None),),
                     sanitize=(False, "address", "address", False))
PLACE_X, PLACE_DX, PLACES = 8, 44, 9     # place p at PLACE_X + PLACE_DX * p, 40 wide: chests 0-4, then floor


def bounds_states(runs: list) -> dict:
    *picks, untouched = runs
    row = untouched["out"].split()
    states = {}
    for (key, index), run in zip(BOUNDS, picks):
        message, flag = first_warning(run["warn"]) if run["warn"] else ("no warning", "")
        st: dict = {"wn": {"t": message}, "wf": {"t": flag}}
        move = {"s": f"transform:translate({PLACE_DX * index}px,0px)"}
        built = "gcc built it without a word" if not run["warn"] else "gcc built it, with only a warning"
        if "report" in run:
            fault = asan_fault(run["report"])
            vals = row
            st.update({"al": {"c": "on"}, "err": {"t": f"AddressSanitizer: {fault}"}, "ins": move})
            note = (f"There is no chest at [{index}]. {built}, and the inserter reached past the row. ASan stopped "
                    f"the run at that write and named it: {fault}." if index == BOUNDS[1][1] else
                    f"[{index}] is further past the end: the same report. Without ASan, C promises nothing about "
                    "this write: it may crash, change another variable, or seem to work.")
        else:
            vals = run["out"].split()
            st.update({"ins": {**move, "c": "on"}, "out": {"t": run["out"]}})
            note = f"marks[{index}] is the last chest: the inserter put 75 in it, and the loop printed the row."
        for p, v in enumerate(vals):
            st[f"m{p}-v"] = {"t": v}
            if v != row[p]:
                st[f"m{p}"] = {"c": "new"}
        st["note"] = {"t": note}
        states[key] = st
    return {"order": [k for k, _ in BOUNDS], "start": BOUNDS[0][0], "states": states}


def bounds_draw(runs: list) -> str:
    n = len(runs[-1]["out"].split())      # the chests the untouched row printed
    body = [chest(PLACE_X + PLACE_DX * p, 64, f"m{p}", "", f"[{p}]", w=40) if p < n else
            spot(PLACE_X + PLACE_DX * p, 64, 40, CHEST_MIN_H, name=f"[{p}]") for p in range(PLACES)]
    end, last = PLACE_X + PLACE_DX * (n - 1) + 40, PLACE_X + PLACE_DX * (PLACES - 1) + 40
    body += [bracket(PLACE_X, end, 142, 148), txt((PLACE_X + end) / 2, 166, "int marks[5]"),
             bracket(end + 4, last, 142, 148), txt((end + 4 + last) / 2, 166, "past the end"),
             lamp(24, 192, "al", s=24, cls="alarm"), txt(48, 197, "ASan stopped the run", anchor="start"),
             inserter(PLACE_X + 20, 32, "ins")]
    return svg(17 * T, 9 * T, "Five chests numbered 0 to 4, four empty places numbered 5 to 8 after them, an "
               "inserter above the row, and an alarm lamp for ASan", "".join(body))


BOUNDS_PLATE = Plate(
    "r06.bounds", "pick", "C does not check the index.",
    "Pick an index for <code>marks[i] = 75;</code>. The inserter reaches to that place whether or not a chest "
    "stands there. This build carries ASan, which watches every reach.",
    "A factory inserter stops at the end of its row. C has no end-stop: past the end, the write is undefined. "
    "Built without ASan it may crash, change another variable, or seem to work, and nothing says which.",
    BOUNDS_PROOF, bounds_draw, bounds_states,
    lambda runs: gcc_line() + out_box() + el("p", "err", "", "err") + el("p", "note", "", "note"))


# --- 6 · whole arrays: no whole-row inserter ---------------------------------------------------

WHOLE = [("b = a;", "int a[3] = {1, 2, 3}, b[3];\nb = a;"),
         ("a == b", 'int a[3] = {1, 2, 3}, b[3] = {1, 2, 3};\nif (a == b)\n    printf("same\\n");\nelse\n'
                    '    printf("different\\n");'),
         ("copy loop", 'int a[3] = {1, 2, 3}, b[3];\nfor (int i = 0; i < 3; i++)\n    b[i] = a[i];\n'
                       'printf("%d %d %d\\n", b[0], b[1], b[2]);')]
WHOLE_PROOF = Proof(tuple(c for _, c in WHOLE), compile_error=("assignment to expression with array type", None, None))
WHOLE_X, WHOLE_DX = 48, 64        # chest i of each row at WHOLE_X + WHOLE_DX * i


def whole_states(runs: list) -> dict:
    assign, compare, copy = runs
    a_items, b_items = lists(WHOLE[1][1].split("\n")[0])
    _, _, refused = first_error(assign["error"])
    warned, flag = first_warning(compare["warn"])
    copied = copy["out"].split()
    off = {"sm": {"c": "gone"}}
    return {"order": [k for k, _ in WHOLE], "start": WHOLE[0][0], "states": {
        "b = a;": {**off, "u": {"c": "halt"}, "u-t": {"t": "b = a"}, "say": {"t": "gcc refuses it"},
                   **{f"b{i}": {"c": "ghost"} for i in range(3)},
                   "wn": {"t": "refused it"}, "err": {"t": f"error: {refused}"},
                   "note": {"t": "There is no whole-row inserter: = fills one chest, and an array is a row of them. "
                                 "gcc refuses the program, so nothing runs and b is never built."}},
        "a == b": {"u-t": {"t": "a == b"}, "say": {"t": "compares stops"},
                   **{f"b{i}-v": {"t": v} for i, v in enumerate(b_items)},
                   "wn": {"t": warned}, "wf": {"t": flag}, "out": {"t": compare["out"]},
                   "note": {"t": f"Both rows hold {' '.join(a_items)}, and still the run printed "
                                 f"{compare['out'].strip()}: a == b compares the rows' first stops, never the items "
                                 "in their chests."}},
        "copy loop": {**off, "u": {"c": "on"}, "u-t": {"t": "b[i] = a[i]"}, "say": {"t": "one chest a pass"},
                      **{f"w{i}": {"c": "on"} for i in range(3)},
                      **{f"b{i}-v": {"t": v} for i, v in enumerate(copied)},
                      **{f"b{i}": {"c": "new"} for i in range(3)},
                      "wn": {"t": first_warning(copy["warn"])[0] if copy["warn"] else "no warning"},
                      "out": {"t": copy["out"]},
                      "note": {"t": f"The loop copies one chest a pass, b[i] = a[i] for each i. The run printed b: "
                                    f"{copy['out'].strip()}."}},
    }}


def whole_draw(runs: list) -> str:
    a_items = lists(WHOLE[0][1].split("\n")[0])[0]
    body = []
    for i, v in enumerate(a_items):
        x = WHOLE_X + WHOLE_DX * i
        body += [chest(x, 16, None, v, f"a[{i}]"), dust([(x + T, 95), (x + T, 128)], f"w{i}"),
                 chest(x, 128, f"b{i}", "", f"b[{i}]")]
    body += [unit(256, 72, 136, 40, "u", ""), txt(324, 136, "", "", "say"),
             group("sm", lamp(344, 180, "same", s=24) + txt(316, 185, "same", anchor="end"))]
    return svg(17 * T, 9 * T, "A row of chests a over a row of chests b, a dust line from each a chest down to its b "
               "chest, a machine labelled with the code tried, and a lamp for same", "".join(body))


WHOLE_PLATE = Plate(
    "r06.whole", "pick", "There is no whole-row inserter.",
    "Pick what to try on two rows of three chests. <code>=</code> and <code>==</code> work on one chest at a "
    "time.",
    "A factory could swap a whole row of chests in one move. In C, b = a is refused outright, and in a == b each "
    "name stands for its row's first stop, so the comparison never looks inside a chest.",
    WHOLE_PROOF, whole_draw, whole_states,
    lambda runs: gcc_line() + el("p", "err", "", "err") + out_box() + el("p", "note", "", "note"),
    # a == b is false in this run: the lamp stays dark, and that is the lesson.
    extra={"steady": ("same",)})


# --- 7 · the standard loops: reverse in place ---------------------------------------------------

REV_LINES = ["int a[] = {1, 2, 3, 4, 5}, n = 5;", "for (int i = 0, j = n - 1;", "     i < j;", "     i++, j--) {",
             "    int t = a[i];", "    a[i] = a[j];", "    a[j] = t;", "}"]
REV = Proof("\n".join(REV_LINES), trace=True)
REV_X, REV_DX = 8, 64             # chest a[k] at REV_X + REV_DX * k, 56 wide
REV_REACH = {5: ("i",), 6: ("i", "j"), 7: ("j",)}     # the indexes each body line reaches with


def rev_states(runs: list) -> dict:
    at = {"i": 0, "j": 0}

    def say(ran: int | None, now: int | None, before: dict, after: dict) -> dict:
        st: dict = {}
        for name in at:
            v = after.get(name)
            if v is not None:
                at[name] = int(v)
            st[f"in{name}"] = {"s": f"transform:translate({REV_DX * at[name]}px,0px)",
                               **({"c": "ghost"} if v is None else
                                  {"c": "on"} if name in REV_REACH.get(now, ()) else {})}
        i, j, a = after.get("i"), after.get("j"), after.get("a")
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"a holds {' '.join(a)}, and n is {after['n']}."
        elif ran == 2:
            t = f"The start set i to {i} and j to {j}: one inserter at each end of the row."
        elif ran == 3 and now == 5:
            t = f"{i} < {j} is true: i and j have not met, so this pass swaps a[{i}] and a[{j}]."
        elif ran == 3:
            t = (f"{before['i']} < {before['j']} is false: the inserters have met in the middle, and the loop "
                 f"stops. a now holds {' '.join(a)}.")
        elif ran == 5:
            t = f"t = a[i] copied {after['t']} into t. a[{i}] still holds {a[at['i']]}: = copies, it does not move."
        elif ran == 6:
            t = f"a[i] = a[j] copied {a[at['i']]} into a[{i}]. Its old {after['t']} would be lost now, but t holds a copy."
        elif ran == 7:
            t = (f"a[j] = t put t's {before['t']} in a[{j}]: the swap is done. t belongs to the body, so it is gone "
                 "after the pass.")
        else:
            t = f"i++ and j-- moved the inserters one chest towards each other: i is {i}, j is {j}."
        st["note"] = {"t": t}
        return st

    steps = runs[0]["steps"]
    n = len(end_locals(runs[0])["a"]["v"])
    return run_frames(steps, [(f"a[{k}]", f"a{k}") for k in range(n)] + [("t", "ct")], {}, {}, say)


def rev_draw(runs: list) -> str:
    n = len(end_locals(runs[0])["a"]["v"])
    body = [chest(REV_X + REV_DX * k, 72, f"a{k}", "", f"a[{k}]", w=56, h=56) for k in range(n)]
    # Each inserter 15 units off a chest's centre, so both fit over one chest when i == j.
    body += [chest(344, 72, "ct", "", "int t", w=56, h=56),
             inserter(REV_X + 28 - 15, 44, "ini", "i"), inserter(REV_X + 28 + 15, 44, "inj", "j")]
    return svg(17 * T, 7 * T, "Five chests a[0] to a[4], a chest t, and two inserters labelled i and j above the "
               "row", "".join(body))


REV_PLATE = Plate(
    "r06.loops", "frames", "Reverse in place: two inserters walk towards each other.",
    "Step through the lesson's reverse loop. i starts at one end and j at the other; each pass swaps their two "
    "chests through t, and the loop stops when they meet.",
    "An inserter carries an item in its hand while it swaps. C has no hand: each = copies one value over "
    "another, so a swap needs a third chest, t, to keep the value the first copy overwrites.",
    REV, rev_draw, rev_states,
    lambda runs: (listing(REV_LINES) + el("p", "note", "", "note")
                  + f'<p class="legend">{NEXT} The header is split over three lines, so the start, the check and the '
                    "step each run as a step of their own. An inserter is outlined when the next line reaches into "
                    "its chest. Sum and maximum have their machine in round 5's loop patterns.</p>"))


# --- 8 · shifting, in both directions -------------------------------------------------------------

SHIFT_LINES = ["int a[5] = {1, 2, 3, 4, 5}, b[5] = {1, 2, 3, 4, 5};", "for (int i = 4; i > 0; i--)",
               "    a[i] = a[i - 1];", "for (int i = 1; i < 5; i++)", "    b[i] = b[i - 1];"]
SHIFT = Proof("\n".join(SHIFT_LINES), trace=True)
# Each row: how far down it is drawn, its loop's header and body lines, and its heading.
SHIFT_ROWS = {"a": (0, 2, 3, "a: walks right to left"), "b": (160, 4, 5, "b: walks left to right")}
SHIFT_X, SHIFT_DX = 88, 64        # chest k at SHIFT_X + SHIFT_DX * k, 48 wide; a mover follows i by SHIFT_DX


def shift_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    at = {}       # each row's mover: the index of the chest it writes, from the first i its loop has
    for name, (_, head, body, _) in SHIFT_ROWS.items():
        at[name] = next(int(s["stack"][0]["locals"]["i"]["v"]) for s in steps
                        if s["line"] in (head, body) and "i" in s["stack"][0]["locals"])
    shown: dict = {name: None for name in SHIFT_ROWS}
    passes = {name: 0 for name in SHIFT_ROWS}

    def say(ran: int | None, now: int | None, before: dict, after: dict) -> dict:
        st: dict = {}
        i = after.get("i")
        for name, (_, head, body, _) in SHIFT_ROWS.items():
            mine = i if now in (head, body) else None
            if mine is not None:
                at[name] = int(mine)
            st[f"m{name}"] = {"s": f"transform:translate({SHIFT_DX * at[name]}px,0px)",
                              **({"c": "ghost"} if mine is None else {"c": "on"} if now == body else {})}
            if mine is None:
                st[f"i{name}"] = {"c": "ghost"}
            else:
                st[f"i{name}-v"] = {"t": mine}
                if shown[name] != mine:
                    st[f"i{name}"] = {"c": "new"}
            shown[name] = mine
        a, b = after.get("a"), after.get("b")
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"a holds {' '.join(a)}, and so does b." if a == b else f"a holds {' '.join(a)}; b holds {' '.join(b)}."
        elif ran == 2 and now == 3:
            t = (f"Row a's loop starts at the right end: i = {i}, and {i} > 0 is true." if "i" not in before else
                 f"i-- made i {i}, and {i} > 0 is true.")
        elif ran == 3:
            passes["a"] += 1
            t = f"a[i] = a[i - 1] copied the item from the chest on its left: a[{i}] is now {a[at['a']]}."
        elif ran == 2:
            t = ("i--, and then i > 0 failed: row a is done, and its i is gone. Walking right to left, each item "
                 "was copied before anything overwrote it.")
        elif ran == 4 and now == 5:
            t = (f"Row b's loop builds a new i = {i}, and {i} < 5 is true." if "i" not in before else
                 f"i++ made i {i}, and {i} < 5 is true.")
        elif ran == 5:
            passes["b"] += 1
            t = (f"b[i] = b[i - 1] copied the item from the chest on its left: b[{i}] is now {b[at['b']]}"
                 + ("." if passes["b"] == 1 else ", the copy the pass before had just made."))
        else:
            if len(set(b)) != 1:
                raise ValueError(f"r06.shift: b ended {b}, not one item copied into every chest")
            t = (f"i++, and then i < 5 failed. a ends {' '.join(a)}: each item moved one chest right. b ends "
                 f"{' '.join(b)}: b[0]'s item, copied into every chest.")
        st["note"] = {"t": t}
        return st

    chests = [(f"{name}[{k}]", f"{name}{k}") for name in SHIFT_ROWS for k in range(5)]
    return run_frames(steps, chests, {}, {}, say)


def shift_draw(runs: list) -> str:
    body = []
    for name, (dy, _, _, heading) in SHIFT_ROWS.items():
        body += [txt(8, dy + 20, heading, "boxname", anchor="start"),
                 chest(8, dy + 76, f"i{name}", "", "int i")]
        body += [chest(SHIFT_X + SHIFT_DX * k, dy + 76, f"{name}{k}", "", f"{name}[{k}]")
                 for k in range(5)]
        # The mover is drawn for i = 0: its belt runs from the chest left of chest i to chest i.
        mid = SHIFT_X + T - SHIFT_DX / 2
        body.append(inserter(mid, dy + 46, f"m{name}", extra=belt(mid - SHIFT_DX / 2, mid + SHIFT_DX / 2, dy + 46)))
    return svg(17 * T, 13 * T, "Two rows of five chests, a and b, each with a chest for its own i and a mover that "
               "copies an item one chest right", "".join(body))


SHIFT_PLATE = Plate(
    "r06.shift", "frames", "Shifting right: the direction decides.",
    "Step through one shift, each chest copying from the chest on its left, walked two ways. Right to left moves "
    "every item; left to right copies the first item into every chest.",
    "A belt moves all its items at once. A loop copies one item per pass, and a later pass reads what earlier "
    "passes already wrote: that is the whole difference between the two rows.",
    SHIFT, shift_draw, shift_states,
    lambda runs: (listing(SHIFT_LINES) + el("p", "note", "", "note")
                  + f'<p class="legend">{NEXT} Each header is on one line, as the lesson writes it, so gdb stops there '
                    "once per pass: the step and the check run as one, and the i that fails the check is never "
                    "shown. The two rows' i are two different variables.</p>"))


# --- 9 · two-dimensional arrays: one belt, row after row -------------------------------------------

GRID_LINES = ["int m[3][4];", "for (int i = 0; i < 3; i++)", "    for (int j = 0; j < 4; j++)",
              '        printf("%d %d %d\\n", i, j, (int)((char *)&m[i][j] - (char *)&m[0][0]));']
GRID = Proof("\n".join(GRID_LINES))
GRID_PICKS = [(0, 3), (1, 0), (2, 1)]
CELL_X, CELL_DX, CELL_Y, CELL_DY = 72, 56, 28, 40     # grid cell (r, c) at CELL_X + CELL_DX * c, CELL_Y + CELL_DY * r
BELT_X, BELT_DX = 12, 32                             # belt slot n at BELT_X + BELT_DX * n, 28 wide


def grid_order(runs: list) -> list[tuple[int, int, int]]:
    """Each element as (row, column, distance from m[0][0]) in memory order: the
    belt's slots. Refuses a run in which a row's elements are not side by side."""
    order = sorted((tuple(int(v) for v in line.split()) for line in runs[0]["out"].splitlines()), key=lambda e: e[2])
    for r in {e[0] for e in order}:
        slots = [n for n, e in enumerate(order) if e[0] == r]
        if slots != list(range(slots[0], slots[-1] + 1)):
            raise ValueError(f"r06.grid: row {r}'s elements are not side by side in memory: slots {slots}")
    return order


def grid_states(runs: list) -> dict:
    order = grid_order(runs)
    slot = {(r, c): n for n, (r, c, _) in enumerate(order)}
    dist = {(r, c): d for r, c, d in order}
    if slot[(1, 0)] != slot[(0, 3)] + 1:
        raise ValueError("r06.grid: m[1][0] is not the slot after m[0][3]")
    say = {(0, 3): f"m[0][3], the last element of row 0, is {dist[(0, 3)]} bytes from m[0][0].",
           (1, 0): (f"m[1][0] starts row 1, {dist[(1, 0)]} bytes in: the slot right after m[0][3], at "
                    f"{dist[(0, 3)]}. Row 1 begins where row 0 ends."),
           (2, 1): f"m[2][1] is {dist[(2, 1)]} bytes in: all of rows 0 and 1 come first on the belt, then m[2][0]."}
    states = {f"m[{r}][{c}]": {f"g{r}{c}": {"c": "new"}, f"s{slot[(r, c)]}": {"c": "new"}, "note": {"t": say[(r, c)]}}
              for r, c in GRID_PICKS}
    return {"order": list(states), "start": next(iter(states)), "states": states}


def grid_draw(runs: list) -> str:
    order = grid_order(runs)
    rows, cols = 1 + max(r for r, _, _ in order), 1 + max(c for _, c, _ in order)
    body = [txt(CELL_X + CELL_DX * c + T, 20, f"[{c}]") for c in range(cols)]
    body += [txt(CELL_X - 8, CELL_Y + CELL_DY * r + 21, f"[{r}]", anchor="end") for r in range(rows)]
    body += [cell(CELL_X + CELL_DX * c, CELL_Y + CELL_DY * r, 2 * T, 32, f"g{r}{c}")
             for r in range(rows) for c in range(cols)]
    body.append(belt(8, 400, 182))
    for n, (_, _, d) in enumerate(order):
        body += [cell(BELT_X + BELT_DX * n, 168, 28, 28, f"s{n}"), txt(BELT_X + BELT_DX * n + 14, 214, str(d))]
    for r in range(rows):
        ns = [n for n, e in enumerate(order) if e[0] == r]
        x0, x1 = BELT_X + BELT_DX * ns[0], BELT_X + BELT_DX * ns[-1] + 28
        body += [bracket(x0, x1, 222, 228), txt((x0 + x1) / 2, 246, f"row {r}")]
    return svg(17 * T, 11 * T, "A grid of 3 rows and 4 columns, and below it a belt of 12 slots in memory order, "
               "each with its distance from m[0][0], bracketed by row", "".join(body))


GRID_PLATE = Plate(
    "r06.grid", "pick", "A 2-D array is laid on one belt, row after row.",
    "Pick an element. The grid is how you picture <code>int m[3][4]</code>; the belt is how it sits in memory, "
    "each slot at the distance the program printed.",
    "The grid exists only in the indexes. Memory is one row of bytes: m[1][0] sits right after m[0][3], and "
    "nothing between them marks where one row ends.",
    GRID, grid_draw, grid_states,
    lambda runs: (listing(GRID_LINES) + el("p", "note", "", "note")
                  + "<p class=\"legend\">The program printed i, j and each element's distance in bytes from m[0][0]. "
                    "The number under each slot is that distance, and the slots stand in its order.</p>"))


# --- 10 · char arrays: letter chests and the '\0' block -----------------------------------------

C2_LINES = ['char c2[8] = "abhijit";', "for (int k = 0; k < 8; k++)", '    printf("%d ", c2[k]);', 'printf("\\n");']
NAME_LINES = ["char name[4] = {'A', 'm', 'i', 't'};", 'printf("%s\\n", name);']
CHARS = Proof(("\n".join(C2_LINES), "\n".join(NAME_LINES)), sanitize=(False, "address"))
CHAR_X, CHAR_DX = 12, 48          # chest k at CHAR_X + CHAR_DX * k, 44 wide
PAST = 3                          # empty places drawn after name's last chest


def chars_draw(runs: list) -> str:
    c2, name = runs
    printed = c2["out"].split()
    word = re.search(r'"(.*)"', C2_LINES[0]).group(1)
    if len(printed) != len(word) + 1 or printed[-1] != "0":
        raise ValueError(f"r06.chars: c2 printed {printed}, not its letters and one 0 byte")
    letters = list(word) + ["\\0"]
    body = [txt(CHAR_X, 18, C2_LINES[0], "boxname", anchor="start")]
    for k, (ch, byte) in enumerate(zip(letters, printed)):
        x = CHAR_X + CHAR_DX * k
        body += [chest(x, 28, None, ch, f"[{k}]", w=44), txt(x + 22, 119, byte, "entry")]
    held = [c.strip("'") for c in lists(NAME_LINES[0])[0]]
    body.append(txt(CHAR_X, 146, NAME_LINES[0], "boxname", anchor="start"))
    body += [chest(CHAR_X + CHAR_DX * k, 156, None, ch, f"[{k}]", w=44) for k, ch in enumerate(held)]
    body += [spot(CHAR_X + CHAR_DX * k, 156, 44, CHEST_MIN_H) for k in range(len(held), len(held) + PAST)]
    end = CHAR_X + CHAR_DX * (len(held) - 1) + 44
    body += [dust([(end, 182), (356, 182)], on=True), lamp(372, 182, on=True, cls="alarm"),
             txt(204, 250, f"AddressSanitizer: {asan_fault(name['report'])}")]
    return svg(17 * T, 11 * T, "Eight letter chests holding abhijit and a 0 block, each with its byte under it; then "
               "four chests holding A, m, i and t with no block, a lit line running on past them to an alarm lamp",
               "".join(body))


def chars_readout(runs: list) -> str:
    c2, name = runs
    return (listing(C2_LINES) + out_box(None, c2["out"]) + listing(NAME_LINES, prefix="N")
            + el("p", None, f"AddressSanitizer: {asan_fault(name['report'])}", "err")
            + "<p class=\"legend\">The numbers under the first row are the bytes the program printed for c2[0] to "
              "c2[7]. %s reads chests until it meets a 0 byte; name has none, so printf read past [3], and ASan "
              "stopped the run there.</p>")


CHARS_PLATE = Plate(
    "r06.chars", "static", "A string is a row of letter chests that ends in a '\\0' block.",
    "<code>\"abhijit\"</code> fills seven letter chests and puts the <code>'\\0'</code> block in the eighth. "
    "<code>name</code> has four letters and no block.",
    "The block is not a wall: '\\0' is an ordinary byte, 0, that the string functions agree to stop at. Leave no "
    "room for it and %s reads on into whatever lies next.",
    CHARS, chars_draw, None, chars_readout)


PLATES = [DECLARE_PLATE, MEMORY_PLATE, INIT_PLATE, WALK_PLATE, BOUNDS_PLATE, WHOLE_PLATE, REV_PLATE, SHIFT_PLATE,
          GRID_PLATE, CHARS_PLATE]
