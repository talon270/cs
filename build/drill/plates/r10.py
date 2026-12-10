"""
PLATES · r10 · strings
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
gdb's values, the program's output, gcc's own message, or ASan's report. A
string is round 6's row of letter chests, ending in a '\\0' block, and every
string function walks the row until it meets the block.

  · r10.what     "Calcutta" in a 15-chest row: the block, then zeros (gdb)
  · r10.size     sizeof counts the chests, strlen the letters before the block (gdb)
  · r10.io       scanf stops at a space; fgets keeps the new line (gdb, stdin given)
  · r10.walk     an inserter walks the row until the block (gdb)
  · r10.lib      strcpy, strcat and strlen, one line at a time (gdb)
  · r10.cmp      == compares stops; strcmp compares letters (gdb)
  · r10.literal  a literal is a sign bolted to the wall: read it, never write it
  · r10.mine     my_strcpy and my_strlen, stepped, with trains for the pointers (gdb)
  · r10.ctype    the ctype tests as filters over one row of letters

Every proof is the lesson's own cell, read from learn/r10.html, except
r10.cmp's second word pair and r10.ctype's per-letter program, which the
lesson's lines do not print. gdb records a char as "83 'S'": a chest shows
the letter, and the byte where a plate prints it. A "?" is a byte never
written: its fill pattern, not a value.
"""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Callable

from machines import (START_NOTE, T, Plate, Proof, card, cell, chest, chest_frames, dust, el, first_warning, frame,
                      group, inserter, lamp, listing, lookup, out_box, rail, sign, spot, stops, svg, train,
                      txt, unit)

LESSON = Path(__file__).resolve().parent.parent / "learn" / "r10.html"
CELLS = [html.unescape(c) for c in re.findall(r'<pre class="code"><code>(.*?)</code></pre>',
                                               LESSON.read_text(encoding="utf-8"), re.S)]
if len(CELLS) != 16:
    raise ValueError(f"learn/r10.html holds {len(CELLS)} code cells, not the 16 these plates read")

NEXT = "The highlighted line runs next."
ONE_LINE = ("The for header is on one line, as the lesson writes it: gdb stops once per line, so the start, the "
            "check and the step run as one step, and gdb never records the i that ends the loop.")
CHAR = re.compile(r"^(-?\d+) '(.*)'$")
GLYPHS = {"\\000": "\\0", " ": "·", "\\n": "\\n", "\\'": "'", "\\\\": "\\"}   # gdb's char escapes, as a chest shows them


def letter(v: str) -> tuple[str, str]:
    """gdb's record of one char as (byte, what its chest shows): a space as a
    dot, as r02's printf slots draw it; "?" for a byte never written."""
    if v == "?":
        return "?", "?"
    found = CHAR.match(v)
    if not found:
        raise ValueError(f"not a char as gdb records one: {v!r}")
    return found.group(1), GLYPHS.get(found.group(2), found.group(2))


def shown(v: str) -> str:
    return letter(v)[1]


def end_locals(run: dict, frame_no: int = 0) -> dict:
    """gdb's record of the variables once the run has ended."""
    return run["steps"][-1]["stack"][frame_no]["locals"]


def after(steps: list, line: int) -> tuple[dict, dict]:
    """The steps just before and just after line ran: the state a pick shows,
    and what it changed from."""
    for i in range(1, len(steps)):
        if steps[i - 1]["line"] == line:
            return steps[i - 1], steps[i]
    raise ValueError(f"line {line} never ran")


def val(step: dict | None, name: str) -> str | list | None:
    rec = lookup(step, name) if step else None
    return None if rec is None else rec["v"]


def bracket(x0: float, x1: float, tip: float, bar: float) -> str:
    """r06's bracket over the parts from x0 to x1, its ends bent towards them."""
    return f'<path class="span" d="M{x0 + 3:g} {tip:g} V{bar:g} H{x1 - 3:g} V{tip:g}"/>'


def bolts(x: float, y: float, w: float, h: float) -> str:
    """r07's four bolts beside a part's sides: it is fixed where it stands."""
    return "".join(f'<rect class="bolt" x="{bx:g}" y="{by:g}" width="8" height="8"/>'
                   for bx in (x - 10, x + w + 2) for by in (y + 6, y + h - 14))


def asan_fault(report: list[str]) -> str:
    """The fault ASan names on its error line, such as SEGV on unknown address."""
    for line in report:
        found = re.search(r"ERROR: AddressSanitizer: (.+?)(?: \(|$)", line)
        if found:
            return re.sub(r" 0x\.\.\.$", "", found.group(1))
    raise ValueError(f"no AddressSanitizer error line in {report!r}")


def unknown(pid: str, ran: int | None, now: int | None) -> ValueError:
    return ValueError(f"{pid}: no note for line {ran} running before line {now}")


def frames(steps: list, chests: list[tuple[str, str]], value: Callable[[str, dict], str],
           notes: Callable[[dict | None, dict, dict | None], dict]) -> dict:
    """chest_frames, with the rest of each state written from whole recorded
    steps: notes(step that ran, step about to run, the one after)."""
    spec = chest_frames(steps, chests, lambda *_: {}, value)
    for i, step in enumerate(steps):
        nxt = steps[i + 1] if i + 1 < len(steps) else None
        spec["states"][str(i)].update(notes(steps[i - 1] if i else None, step, nxt))
    return spec


def chars_value(name: str, rec: dict) -> str:
    """A chest's text: the letter for an element of a char array, gdb's value otherwise."""
    return shown(rec["v"]) if "[" in name else rec["v"]


# --- 1 · what a string is: letter chests ending in the block ----------------------------------

WHAT_LINES = [CELLS[0], 'char dob[] = "12-10-1975";', 'printf("%zu\\n", sizeof dob);']
WHAT = Proof("\n".join(WHAT_LINES), trace=True)
WHAT_X, WHAT_DX, WHAT_ROW = 12, 48, 8      # chest k at WHAT_X + WHAT_DX * (k % 8), a second row from [8]


def what_draw(runs: list) -> str:
    city = end_locals(runs[0])["city"]["v"]
    if len(city) > 2 * WHAT_ROW:
        raise ValueError(f"r10.what: city has {len(city)} chests, more than two rows hold")
    body = [txt(WHAT_X, 18, CELLS[0], "boxname", anchor="start")]
    for k, v in enumerate(city):
        byte, g = letter(v)
        x, y = WHAT_X + WHAT_DX * (k % WHAT_ROW), 28 if k < WHAT_ROW else 150
        body += [chest(x, y, None, g, f"[{k}]", w=44), txt(x + 22, y + 91, byte, "entry")]
    return svg(17 * T, 11 * T, "Fifteen chests in two rows: eight holding C, a, l, c, u, t, t, a and the 0 block, "
               "and seven more holding 0, each with its byte under it", "".join(body))


def what_readout(runs: list) -> str:
    return (listing(WHAT_LINES) + out_box(None, runs[0]["out"])
            + '<p class="legend">Each chest shows what gdb read in city once the line had run, and under its '
              "index the byte. dob's size was left out, so C sized it to the text plus the block: the program "
              "printed sizeof dob.</p>")


WHAT_PLATE = Plate(
    "r10.what", "static", "A string is letter chests that end in a '\\0' block.",
    "<code>char city[15] = \"Calcutta\";</code> fills eight letter chests and puts the <code>'\\0'</code> block "
    "in the ninth. The list ran out there, so C filled the other six with 0 as well.",
    "A block is something you can see from across the factory. '\\0' is the byte 0, the same as every zero "
    "after it here: only the first one ends the string, because the string functions stop at the first 0 they "
    "meet.",
    WHAT, what_draw, None, what_readout)


# --- 2 · sizeof against strlen: the row against the letters before the block -----------------

def size_code(decl: str, name: str) -> str:
    return f'{decl}\nprintf("%zu %zu\\n", sizeof {name}, strlen({name}));'


SIZES = [("a[20]", CELLS[1].split("\n")[0], "a"), ("b[]", CELLS[1].split("\n")[1], "b"),
         ('"ab\\0cd"', CELLS[2].split("\n")[0], "s")]
SIZE = Proof(tuple(size_code(decl, name) for _, decl, name in SIZES), trace=True)
SIZE_X, SIZE_DX, SIZE_ROW, SIZE_MAX = 12, 39, 10, 20     # chest k at SIZE_X + SIZE_DX * (k % 10), two rows


def size_states(runs: list) -> dict:
    states = {}
    for (key, decl, name), run in zip(SIZES, runs):
        row = end_locals(run)[name]["v"]
        size, length = run["out"].split()
        if int(size) != len(row) or len(row) > SIZE_MAX:
            raise ValueError(f"r10.size: {name} printed sizeof {size}, gdb read {len(row)} chests")
        st: dict = {"sz": {"t": size}, "sl": {"t": length}, "out": {"t": run["out"]}}
        for k in range(SIZE_MAX):
            if k < len(row):
                st[f"c{k}-v"] = {"t": shown(row[k])}
            else:
                st[f"g{k}"] = {"c": "gone"}
        for j in range(len(SIZES)):
            if SIZES[j][0] != key:
                st[f"br{j}"] = {"c": "gone"}
        rest = ("Letters go on past the first block, and strlen never looks at them."
                if any(shown(v) != "\\0" for v in row[int(length):]) else "")
        st["note"] = {"t": f"{decl} sizeof counts every chest of the row, {size}; strlen counts the letters "
                           f"before the first '\\0' block, {length}. {rest}".strip()}
        states[key] = st
    return {"order": [k for k, _, _ in SIZES], "start": SIZES[0][0], "states": states}


def size_draw(runs: list) -> str:
    body = []
    for k in range(SIZE_MAX):
        x, y = SIZE_X + SIZE_DX * (k % SIZE_ROW), 36 if k < SIZE_ROW else 128
        body.append(group(f"g{k}", chest(x, y, f"c{k}", "", str(k), w=36)))
    for j, run in enumerate(runs):
        length = int(run["out"].split()[1])
        x1 = SIZE_X + SIZE_DX * (length - 1) + 36
        body.append(group(f"br{j}", bracket(SIZE_X, x1, 30, 24)
                          + txt(SIZE_X, 16, "strlen counts these", "entry", anchor="start")))
    body += [sign(8, 214, 192, 40, "sz", "", "sizeof"), sign(208, 214, 192, 40, "sl", "", "strlen")]
    return svg(17 * T, 11 * T, "Up to twenty letter chests in two rows, a bracket over the letters before the first "
               "0 block, and two signs: sizeof and strlen", "".join(body))


SIZE_PLATE = Plate(
    "r10.size", "pick", "sizeof counts the chests; strlen counts the letters before the block.",
    "Pick an array from the lesson. The signs show the two numbers the program printed for it.",
    "A machine could read a row's length off a label. strlen has no label to read: it walks from [0] and counts "
    "until the first 0 byte, so a block in the middle cuts the string there, and a row with no block sends it "
    "on past the end.",
    SIZE, size_draw, size_states,
    lambda runs: out_box() + el("p", "note", "", "note")
    + '<p class="legend">sizeof is worked out when gcc builds the program; strlen runs when the program does.</p>')


# --- 3 · printing and reading: scanf stops at a space, fgets keeps the new line ----------------

IO_IN = "Ada Lovelace\n"
IO = Proof((CELLS[3], CELLS[4]), stdin=(IO_IN,), trace=True)
KEYS = [*IO_IN.rstrip("\n"), "⏎"]            # what was typed, Enter drawn as its key
IO_CALLS = {"scanf %19s": 'scanf("%19s", first)', "fgets": "fgets(line, sizeof line, stdin)",
            "cut at \\n": 'line[strcspn(line, "\\n")] = \'\\0\''}
IO_KEY_X, IO_KEY_DX = 9, 30      # key k at IO_KEY_X + IO_KEY_DX * k, 28 wide
IO_X, IO_DX, IO_ROW = 12, 56, 7  # chest k at IO_X + IO_DX * (k % 7), a second row from [7]
IO_SHOWN = 2 * IO_ROW


def taken(row: list[str]) -> int:
    """How many keys the read took: the letters it stored before the block,
    each checked against the key typed in its place."""
    n = 0
    while n < len(row) and shown(row[n]) != "\\0":
        want = {" ": "·", "⏎": "\\n"}.get(KEYS[n], KEYS[n])
        if shown(row[n]) != want:
            raise ValueError(f"r10.io: chest [{n}] holds {shown(row[n])!r}, but the key typed there was {KEYS[n]!r}")
        n += 1
    return n


def io_states(runs: list) -> dict:
    scan, fget = runs
    for call, cell in zip(IO_CALLS.values(), (CELLS[3], CELLS[4], CELLS[4])):
        if call not in cell:
            raise ValueError(f"r10.io: {call!r} is not in the lesson's cell")
    # Each pick: its line, the line that read the keys, and the printf after it, whose
    # output the pick shows. The cut reads no keys: the belt is as fgets left it.
    picks = [("scanf %19s", "first", scan, 3, 3, 4), ("fgets", "line", fget, 3, 3, 4),
             ("cut at \\n", "line", fget, 5, 3, 6)]
    states = {}
    for key, name, run, line, read, shows in picks:
        before, now = after(run["steps"], line)
        row, old = val(now, name), val(before, name)
        took = taken(val(after(run["steps"], read)[1], name))
        st: dict = {"u-t": {"t": IO_CALLS[key]}, "u": {"c": "on"}, "out": {"t": after(run["steps"], shows)[1]["out"]}}
        for k in range(len(KEYS)):
            if k < took:
                st[f"k{k}"] = {"c": "gone"}
            elif KEYS[k] == " ":
                st[f"k{k}"] = {"c": "pad"}
        for k in range(IO_SHOWN):
            st[f"c{k}-v"] = {"t": shown(row[k])}
            if row[k] != old[k]:
                st[f"c{k}"] = {"c": "new"}
        left = "".join(KEYS[took:]).replace("⏎", "")
        st["note"] = {"t": {
            "scanf %19s": f"%s took one word, {''.join(KEYS[:took])}, and stopped at the space. It added the "
                          f"'\\0' block itself. The space and \"{left.strip()}\" are still on the belt for the next "
                          "read.",
            "fgets": "fgets took the whole line, the space and the new line too, and added the block after them. "
                     "It was told the row's size, so it could never write past the end.",
            "cut at \\n": "strcspn found the new line's index, and storing '\\0' there turned the new line into the "
                          "block: the string now ends one letter sooner.",
        }[key]}
        states[key] = st
    return {"order": [p[0] for p in picks], "start": picks[0][0], "states": states}


def io_draw(runs: list) -> str:
    body = [cell(IO_KEY_X + IO_KEY_DX * k, 8, 28, 36, f"k{k}", "·" if ch == " " else ch) for k, ch in enumerate(KEYS)]
    body.append(unit(8, 60, 392, 36, "u", ""))
    for k in range(IO_SHOWN):
        body.append(chest(IO_X + IO_DX * (k % IO_ROW), 116 if k < IO_ROW else 200, f"c{k}", "", f"[{k}]"))
    return svg(17 * T, 12 * T, "Thirteen typed keys, Ada Lovelace and Enter, over a reading machine, and fourteen "
               "letter chests in two rows that the read fills", "".join(body))


IO_PLATE = Plate(
    "r10.io", "pick", "scanf stops at a space; fgets keeps the new line.",
    "The keyboard belt holds <code>Ada Lovelace</code> and Enter. Pick a read: the keys it takes leave the belt, "
    "and the chests show the array's first 14 bytes as gdb read them after that line.",
    "A belt hands over whole items. A read works on characters: %s and fgets decide where to stop by what they "
    "meet, a space or a new line, and only the size you pass stops them at the end of the row.",
    IO, io_draw, io_states,
    lambda runs: out_box() + el("p", "note", "", "note")
    + '<p class="legend">A key that leaves the belt was read. "?" is a byte no line has written yet.</p>')


# --- 4 · walking a string: an inserter runs until the block -----------------------------------

WALK_LINES = CELLS[5].split("\n")
WALK = Proof(CELLS[5], trace=True)
WALK_X, WALK_DX, WALK_ROW, WALK_DY = 12, 56, 7, 120    # name[k] at WALK_X + WALK_DX * (k % 7), rows WALK_DY apart
WALK_CHECK, WALK_BODY, WALK_IF, WALK_COUNT = 3, 4, 5, 6   # the cell's for header, length++, the if, count++


def walk_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    n = len(end_locals(runs[0])["name"]["v"])

    def notes(prev: dict | None, step: dict, nxt: dict | None) -> dict:
        ran, now = (prev or {}).get("line"), step["line"]
        i, pi = val(step, "i"), val(prev, "i")
        row = val(step, "name")
        st: dict = {"ins": {"s": (f"transform:translate({WALK_DX * (int(i) % WALK_ROW)}px,"
                                  f"{WALK_DY * (int(i) // WALK_ROW)}px)" if i is not None else
                                  "transform:translate(0px,0px)"),
                            **({"c": "ghost"} if i is None else {"c": "on"} if ran == WALK_CHECK or now == WALK_IF
                               else {})}}
        # After the loop the inserter is taken away: drawn faint over [0], it read as a walk begun again.
        if i is None and ran is not None and ran >= WALK_CHECK:
            st["ig"] = {"c": "gone"}
        if ran == WALK_CHECK and now == WALK_BODY:
            st["lz"] = {"c": "on"}
        if ran == WALK_IF and now == WALK_COUNT:
            st["la"] = {"c": "on"}
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"name holds its letters and the '\\0' block: {n} chests, sized by the text."
        elif ran == 2:
            t = "length and count start at 0."
        elif ran == WALK_CHECK and now == WALK_BODY and pi is None:
            t = f"i = {i}, and name[{i}] holds {shown(row[int(i)])}, not '\\0': the walk begins."
        elif ran == WALK_CHECK and now == WALK_BODY:
            t = f"i++ made i {i}, and name[{i}] holds {shown(row[int(i)])}, not '\\0', so the loop goes on."
        elif ran == WALK_CHECK:
            t = ("i++, and then name[i] != '\\0' failed: the inserter reached the block. The loop's i is gone, so "
                 "gdb never recorded the i that met it.")
        elif ran == WALK_BODY:
            t = f"length++ made length {val(step, 'length')}."
        elif ran == WALK_IF and now == WALK_COUNT:
            t = f"name[{i}] holds a: the lamp lights, and count++ runs next."
        elif ran == WALK_IF:
            t = f"name[{i}] holds {shown(row[int(i)])}, not a."
        elif ran == WALK_COUNT:
            t = f"count++ made count {val(step, 'count')}."
        elif ran == 8:
            t = f"printf printed {step['out'].strip()}. The loop never needed the length first."
        else:
            raise unknown("r10.walk", ran, now)
        st["note"] = {"t": t}
        return st

    chests = [("i", "ci"), ("length", "cl"), ("count", "cc")] + [(f"name[{k}]", f"a{k}") for k in range(n)]
    return frames(steps, chests, chars_value, notes)


def walk_draw(runs: list) -> str:
    n = len(end_locals(runs[0])["name"]["v"])
    if n > 2 * WALK_ROW:
        raise ValueError(f"r10.walk: name has {n} chests, more than two rows hold")
    body = [chest(8 + 72 * c, 4, k, "", name, w=64) for c, (k, name) in enumerate((("ci", "i"), ("cl", "length"),
                                                                                    ("cc", "count")))]
    body += [chest(WALK_X + WALK_DX * (k % WALK_ROW), 126 + WALK_DY * (k // WALK_ROW), f"a{k}", "", f"[{k}]")
             for k in range(n)]
    body += [lamp(384, 20, "lz", s=24), txt(364, 25, "name[i] != '\\0'", anchor="end"),
             lamp(384, 52, "la", s=24), txt(364, 57, "name[i] == 'a'", anchor="end"),
             group("ig", inserter(WALK_X + 24, 96, "ins"))]
    return svg(17 * T, 14 * T, "Chests i, length and count, fourteen letter chests holding Satyanarayana and the "
               "0 block in two rows, an inserter over the row, and lamps for the loop's check and the if",
               "".join(body))


WALK_PLATE = Plate(
    "r10.walk", "frames", "Walking a string: the inserter runs until the block.",
    "Step through the lesson's loop. The inserter reads one letter chest a pass and stops at the '\\0' block; "
    "nobody tells it the length first.",
    "An inserter can see the end of a row. The loop cannot: it stops only because it finds a 0 byte. Take the "
    "block away and the same loop reads on into whatever chests come next.",
    WALK, walk_draw, walk_states,
    lambda runs: (listing(WALK_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} The inserter is outlined when its line reads name[i]. {ONE_LINE}</p>'))


# --- 5 · the string library: one line at a time -----------------------------------------------

LIB_LINES = CELLS[8].split("\n")
LIB = Proof(CELLS[8], trace=True)
LIB_PICKS = [("strcpy name1", 2), ("strcpy name2", 3), ("strcat", 4), ("strlen", 5)]   # each pick: after that line
LIB_X, LIB_DX, LIB_SHOWN = 12, 39, 10       # chest k of each row at LIB_X + LIB_DX * k


def lib_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    # Only name1's first ten chests are drawn: the rest must stay unwritten throughout.
    for s in steps:
        rest = val(s, "name1")
        if rest is not None and any(v != "?" for v in rest[LIB_SHOWN:]):
            raise ValueError(f"r10.lib: name1 past [{LIB_SHOWN - 1}] holds {rest[LIB_SHOWN:]}, not junk")
    states = {}
    says = {
        2: "strcpy copied \"Amit \", the space too, and then the '\\0' block into name1. The chests after the "
           "block still hold junk: strcpy writes only what it copies.",
        3: "strcpy copied \"Roy\" and its block into name2. name1 is untouched.",
        4: "strcat walked name1 to its block, wrote \"Roy\" from there on, and put a new block at the end. It never "
           "checked name1's size: 20 chests have room, but nothing would stop a longer name2.",
        5: "strlen walked name1 and counted the letters before the block. Nothing was written.",
    }
    for key, line in LIB_PICKS:
        before, now = after(steps, line)
        st: dict = {"u-t": {"t": LIB_LINES[line - 1].rstrip(";")}, "u": {"c": "on"}, "out": {"t": now["out"]},
                    "note": {"t": says[line]}}
        for arr, p in (("name1", "a"), ("name2", "b")):
            row, old = val(now, arr), val(before, arr)
            for k in range(LIB_SHOWN):
                st[f"{p}{k}-v"] = {"t": shown(row[k])}
                if row[k] != old[k]:
                    st[f"{p}{k}"] = {"c": "new"}
        states[key] = st
    return {"order": [k for k, _ in LIB_PICKS], "start": LIB_PICKS[0][0], "states": states}


def lib_draw(runs: list) -> str:
    body = [txt(LIB_X, 18, "name1, the first 10 of its 20 chests", "boxname", anchor="start"),
            unit(8, 112, 392, 40, "u", ""), txt(LIB_X, 180, "name2", "boxname", anchor="start")]
    body += [chest(LIB_X + LIB_DX * k, 26, f"a{k}", "", f"[{k}]", w=36) for k in range(LIB_SHOWN)]
    body += [chest(LIB_X + LIB_DX * k, 188, f"b{k}", "", f"[{k}]", w=36) for k in range(LIB_SHOWN)]
    return svg(17 * T, 11 * T, "Ten letter chests of name1, a library machine labelled with the line that runs, "
               "and ten letter chests of name2", "".join(body))


LIB_PLATE = Plate(
    "r10.lib", "pick", "The string library: machines that walk to the block.",
    "Pick a line of the lesson's program. The machine shows the call; the chests show name1 and name2 as gdb read "
    "them after that line, outlined where it wrote.",
    "A factory machine stops when its output chest is full. strcpy and strcat never ask how big the destination "
    "is: they copy until the source's block, and making room is your job.",
    LIB, lib_draw, lib_states,
    lambda runs: out_box() + el("p", "note", "", "note")
    + '<p class="legend">A space shows as a dot. "?" is a byte no line has written. name1[10] to name1[19] hold '
      "junk in every step.</p>")


# --- 6 · strcmp, and why == fails ------------------------------------------------------------

ZOO = 'char w1[] = "Zoo", w2[] = "apple";\nprintf("%d\\n", strcmp(w1, w2) < 0);'
CMP = Proof((CELLS[10], ZOO), trace=True)
CMP_X, CMP_DX, CMP_N, CMP_Y = 104, 48, 6, (32, 150)    # chest k of a row at CMP_X + CMP_DX * k


def compared(top: list[str], bottom: list[str]) -> int:
    """How many pairs strcmp looks at: up to the first pair that differs, or
    the pair of blocks. Equality on gdb's bytes only; the result is the run's."""
    k = 0
    while top[k] == bottom[k] and shown(top[k]) != "\\0":
        k += 1
    return k + 1


def cmp_states(runs: list) -> dict:
    same, zoo = runs
    picks = [("str1 == str2", same, ("str1", "str2")), ("strcmp(str1, str2)", same, ("str1", "str2")),
             ('strcmp("Zoo", "apple")', zoo, ("w1", "w2"))]
    states = {}
    for key, run, names in picks:
        loc = end_locals(run)
        rows = [loc[n]["v"] for n in names]
        num = stops({n: loc[n]["at"] for n in names})
        st: dict = {"h1": {"t": names[0]}, "h2": {"t": names[1]}, "s1": {"t": f"stop {num[names[0]]}"},
                    "s2": {"t": f"stop {num[names[1]]}"}, "out": {"t": run["out"]}}
        for r, row in enumerate(rows, 1):
            for k in range(CMP_N):
                if k < len(row):
                    st[f"c{r}{k}-v"] = {"t": shown(row[k])}
                else:
                    st[f"g{r}{k}"] = {"c": "gone"}
        if run["warn"]:
            st["wn"], st["wf"] = ({"t": t} for t in first_warning(run["warn"]))
        else:
            st["wn"], st["wf"] = {"t": "no warning"}, {"t": ""}
        word1, word2 = run["out"].split()[0], run["out"].split()[-1]
        if key == "str1 == str2":
            st.update({"u-t": {"t": "compares stops"}, "lt": {"t": "str1 == str2"}})
            if word1 == "Equal":
                st["lm"] = {"c": "on"}
            t = (f"== compared the rows' first stops, {num['str1']} and {num['str2']}. Two arrays never share a "
                 f"stop, so it printed {word1}, though every letter matches.")
        else:
            looked = compared(*rows)
            st.update({f"d{k}": {"c": "on"} for k in range(looked)})
            st.update({"u-t": {"t": "compares letters"}})
            if key.startswith("strcmp(str1"):
                st["lt"] = {"t": "strcmp == 0"}
                if word2 == "Equal":
                    st["lm"] = {"c": "on"}
                t = (f"strcmp compared letter with letter, up to the pair of blocks. Every pair matches, so it "
                     f"returned 0, and the program printed {word2}.")
            else:
                st["lt"] = {"t": "strcmp < 0"}
                if word2 == "1":
                    st["lm"] = {"c": "on"}
                b1, b2 = (letter(r[looked - 1]) for r in rows)
                t = (f"strcmp stopped at the first pair that differs: {b1[1]} is byte {b1[0]}, {b2[1]} is byte "
                     f"{b2[0]}. The program printed {word2}, so the result was negative: every capital comes "
                     "before every small letter.")
        st["note"] = {"t": t}
        states[key] = st
    return {"order": [k for k, _, _ in picks], "start": picks[0][0], "states": states}


def cmp_draw(runs: list) -> str:
    body = []
    for r, y in enumerate(CMP_Y, 1):
        body += [txt(8, y + 22, "", "boxname", f"h{r}", anchor="start"), txt(8, y + 44, "", "entry", f"s{r}",
                                                                            anchor="start")]
        for k in range(CMP_N):
            x = CMP_X + CMP_DX * k
            wire = dust([(x + 22, 110), (x + 22, 146)], f"d{k}") if r == 1 else ""
            body.append(group(f"g{r}{k}", chest(x, y, f"c{r}{k}", "", f"[{k}]", w=44) + wire))
    body += [lamp(24, 254, "lm", s=24), txt(44, 259, "", "", "lt", anchor="start"), unit(232, 236, 168, 36, "u", "")]
    return svg(17 * T, 12 * T, "Two rows of letter chests, each with its name and its stop, a dust line from each "
               "chest down to the one under it, a lamp for the result, and a comparing machine", "".join(body))


CMP_PLATE = Plate(
    "r10.cmp", "pick", "== compares stops; strcmp compares letters.",
    "Pick a comparison. The dust between the rows lights for each pair of letters strcmp looked at.",
    "A comparator reads two signals in one tick. strcmp walks the rows a pair at a time and stops at the first "
    "difference, and C promises only the sign of what it returns, never the number.",
    CMP, cmp_draw, cmp_states,
    lambda runs: ('<p class="legend">gcc -Wall: ' + el("i", "wn", "") + " " + el("span", "wf", "", "flag") + "</p>"
                  + out_box() + el("p", "note", "", "note")
                  + '<p class="legend">Stops are real gaps from gdb, counted from 1000. The first two picks are the '
                    "lesson's one program; its line prints both answers.</p>"))


# --- 7 · literals and char pointers: a sign bolted to the wall --------------------------------

LIT_LINES = ['char s[] = "abc";', 'char *p = "abc";', "s[0] = 'x';", 'printf("%s %zu %zu\\n", s, sizeof s, sizeof p);']
LIT_WRITE = ['char *p = "abc";', "p[0] = 'x';"]
LIT = Proof((CELLS[11], "\n".join(LIT_LINES), "\n".join(LIT_WRITE)), sanitize=(False, False, "address"))


def lit_draw(runs: list) -> str:
    read, copy, write = runs
    text, size_s, size_p = copy["out"].split()
    held = [*text, "\\0"]             # %s printed up to the block, so the block follows the last letter
    body = [frame(8, 8, 192, 224, LIT_LINES[0])]
    body += [chest(16 + 44 * k, 52, None, ch, f"s[{k}]", w=40) for k, ch in enumerate(held)]
    body += [txt(104, 160, f"sizeof s: {size_s}"), txt(104, 196, "s[0] = 'x': fine"),
             frame(208, 8, 192, 224, LIT_LINES[1]), card(216, 44, None, '"abc"', "p"),
             sign(296, 52, 90, 40, None, "abc"), bolts(296, 52, 90, 40), txt(341, 114, "read-only", "entry"),
             txt(304, 160, f"sizeof p: {size_p}"), lamp(226, 196, s=24, on=True, cls="alarm"),
             txt(244, 201, "p[0] = 'x' fails", anchor="start")]
    if asan_fault(write["report"]).split()[0] != "SEGV":
        raise ValueError(f"r10.literal: ASan reported {write['report']}, not a SEGV")
    return svg(17 * T, 10 * T, "Left, four chests holding x, b, c and the 0 block, an array's own copy. Right, a card "
               "naming a sign bolted to the wall that reads abc, and a lit alarm lamp for the write", "".join(body))


def lit_readout(runs: list) -> str:
    read, copy, write = runs
    return (listing(CELLS[11].split("\n"), prefix="R") + out_box(None, read["out"])
            + listing(LIT_LINES, prefix="S") + out_box(None, copy["out"]) + listing(LIT_WRITE, prefix="W")
            + el("p", None, f"AddressSanitizer: {asan_fault(write['report'])}", "err")
            + '<p class="legend">The third program ran under ASan. On Linux the literal sits in memory the program '
              "may only read, so the write stopped the run. C itself only calls it undefined.</p>")


LIT_PLATE = Plate(
    "r10.literal", "static", "A literal is a sign bolted to the wall.",
    "<code>char s[] = \"abc\";</code> builds four chests of its own and copies the letters in. "
    "<code>char *p = \"abc\";</code> builds only a card naming the literal, which stays where gcc put it.",
    "A bolted sign stays readable to everyone. Writing to a literal is undefined in C, not just refused: here it "
    "crashed, and nothing promises it will. Write const char *p, and gcc refuses the write before it runs.",
    LIT, lit_draw, None, lit_readout)


# --- 8 · writing strlen and strcpy: your own machines, stepped --------------------------------

MINE_LINES = CELLS[12].split("\n")
MINE = Proof(CELLS[12], trace=True)
MINE_WORD = re.search(r'my_strcpy\(buf, "(\w+)"\)', CELLS[12]).group(1)
MINE_X, MINE_DX, MINE_SHOWN, MINE_BUF = 12, 39, 10, 16    # byte k of each row at MINE_X + MINE_DX * k
MINE_LIT_Y, MINE_BUF_Y = 84, 214                           # the two rails: the literal's, buf's


def mine_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    buf_at = next(lookup(s, "main:buf")["at"] for s in steps if lookup(s, "main:buf"))
    lit_at = next(lookup(s, "my_strcpy:src")["p"] for s in steps if lookup(s, "my_strcpy:src"))
    end = val(steps[-1], "main:buf")
    if len(end) != MINE_BUF or any(v != "?" for v in end[MINE_SHOWN:]):
        raise ValueError(f"r10.mine: buf past [{MINE_SHOWN - 1}] holds {end[MINE_SHOWN:]}, not junk")

    def place(step: dict, name: str, base: int) -> int | None:
        """The byte a pointer names: gdb's address, less its row's first."""
        rec = lookup(step, name)
        return None if rec is None else rec["p"] - base

    def notes(prev: dict | None, step: dict, nxt: dict | None) -> dict:
        ran, now = (prev or {}).get("line"), step["line"]
        st: dict = {}
        for k, name, base in (("src", "my_strcpy:src", lit_at), ("dst", "my_strcpy:dst", buf_at),
                              ("s", "my_strlen:s", buf_at)):
            at = place(step, name, base)
            st[k] = {"s": f"transform:translate({MINE_DX * (at or 0)}px,0px)", **({"c": "ghost"} if at is None else {})}
        buf = val(step, "main:buf")
        s_at, n = place(step, "my_strlen:s", buf_at), val(step, "my_strlen:n")
        if ran is None:
            t = START_NOTE
        elif ran == 18:
            t = "main has begun."
        elif ran == 19:
            t = f"buf is {MINE_BUF} chests of junk: no line has written them yet."
        elif ran == 20:
            t = f"my_strcpy begins: dst names buf[0], src the first letter of the literal \"{MINE_WORD}\"."
        elif ran == 13:
            t = ("The copy loop is one line, so gdb ran it as one step: it copied every letter, then the '\\0' "
                 "block, and stopped. Both pointers stand one past the last byte they copied.")
        elif ran == 15:
            t = "my_strcpy returned, and its pointers are gone with it. buf holds the word and its block."
        elif ran == 21:
            t = "printf needs my_strlen(buf) first, so my_strlen runs: s names buf[0]."
        elif ran == 5:
            t = "n = 0."
        elif ran == 6 and now == 7:
            t = (f"*s++ read buf[{s_at - 1}], {shown(buf[s_at - 1])}, not '\\0', and s moved on to buf[{s_at}].")
        elif ran == 6:
            t = "*s++ read the '\\0' block, and the loop ended. s moved on anyway: it stands one past the block."
        elif ran == 7:
            t = f"n++ made n {n}."
        elif ran == 8:
            t = f"return n hands back {val(prev, 'my_strlen:n')}."
        elif ran == 9:
            t = f"my_strlen returned, and printf printed {step['out'].strip()}."
        elif ran == 22:
            t = "return 0 ends main."
        elif ran == 23:
            t = "The program has ended."
        else:
            raise unknown("r10.mine", ran, now)
        st["note"] = {"t": t}
        return st

    chests = [(f"main:buf[{k}]", f"b{k}") for k in range(MINE_SHOWN)] + [("my_strlen:n", "cn")]
    return frames(steps, chests, chars_value, notes)


def mine_draw(runs: list) -> str:
    word = [*MINE_WORD, "\\0"]
    body = [txt(MINE_X, 16, f'the literal "{MINE_WORD}": read-only', "boxname", anchor="start")]
    body += [cell(MINE_X + MINE_DX * k, 24, 36, 36, None, ch) for k, ch in enumerate(word)]
    body += [spot(MINE_X + MINE_DX * len(word), 24, 36, 36), rail(8, 400, MINE_LIT_Y),
             train(MINE_X + 18, MINE_LIT_Y, "src", "src"), txt(MINE_X, 112, "buf", "boxname", anchor="start")]
    body += [chest(MINE_X + MINE_DX * k, 120, f"b{k}", "", f"[{k}]", w=36) for k in range(MINE_SHOWN)]
    body += [rail(8, 400, MINE_BUF_Y), train(MINE_X + 18, MINE_BUF_Y, "dst", "dst"),
             train(MINE_X + 18, MINE_BUF_Y, "s", "s"), chest(8, 236, "cn", "", "n", w=64)]
    return svg(17 * T, 13 * T, "The literal pointer as eight read-only cells with a rail and the train src under "
               "them; ten chests of buf with a rail and the trains dst and s under them; a chest n", "".join(body))


MINE_PLATE = Plate(
    "r10.mine", "frames", "Your own strcpy and strlen: two pointers on rails.",
    "Step through the lesson's program. A train stands under the byte its pointer names: src on the literal's "
    "rail, dst and s on buf's.",
    "A train needs a rail that ends. These pointers have none: my_strcpy stops only because it copied a 0 byte, "
    "and my_strlen only because it read one. Neither knows buf is 16 bytes.",
    MINE, mine_draw, mine_states,
    lambda runs: (listing(MINE_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} A train shows the byte its pointer names: gdb\'s address, less the '
                    "row's first. buf[10] to buf[15] hold junk throughout. gdb stops once per line, so the copy "
                    "loop, all on one line, runs as one step.</p>"))


# --- 9 · ctype.h: filters over one row of letters ---------------------------------------------

CT_WORD = re.search(r'const char \*s = "(.*?)";', CELLS[13]).group(1)
CT_TESTS = ("isalpha", "isdigit", "isspace")
CT_LOOP = '    for (int i = 0; s[i]; i++)\n'
CT_CODE = ("#include <stdio.h>\n#include <ctype.h>\n\nint main(void)\n{\n"
           f'    const char *s = "{CT_WORD}";\n'
           + "".join(f'{CT_LOOP}        printf("%d", {t}((unsigned char)s[i]) != 0);\n    printf("\\n");\n'
                     for t in CT_TESTS)
           + f'{CT_LOOP}        putchar(toupper((unsigned char)s[i]));\n    printf("\\n");\n    return 0;\n}}')
CTYPE = Proof((CELLS[13], CT_CODE))
CT_SAY = {"isalpha": "isalpha: is it a letter?", "isdigit": "isdigit: is it '0' to '9'?",
          "isspace": "isspace: is it a space?", "toupper": "toupper: its capital, or itself"}
CT_X, CT_DX = 9, 30          # chest k at CT_X + CT_DX * k, 28 wide


def ct_states(runs: list) -> dict:
    lines = runs[1]["out"].splitlines()
    if len(lines) != len(CT_TESTS) + 1 or any(len(l) != len(CT_WORD) for l in lines):
        raise ValueError(f"r10.ctype printed {runs[1]['out']!r}, not one mark per letter for each test")
    states = {}
    for test, line in zip(CT_TESTS, lines):
        st: dict = {"u-t": {"t": CT_SAY[test]}, "up": {"c": "gone"}, "out": {"t": line + "\n"},
                    "note": {"t": f"{test} handed back non-zero for each character whose lamp is lit; the program "
                                  "printed 1 for those and 0 for the rest."}}
        st.update({f"l{k}": {"c": "on"} for k, mark in enumerate(line) if mark == "1"})
        states[test] = st
    upper = lines[-1]
    st = {"u-t": {"t": CT_SAY["toupper"]}, "lamps": {"c": "gone"}, "out": {"t": upper + "\n"},
          "note": {"t": "toupper hands back a small letter's capital and every other character unchanged. It "
                        "returns a new character: s itself is never written."}}
    for k, ch in enumerate(upper):
        st[f"u{k}-v"] = {"t": "·" if ch == " " else ch}
        if ch != CT_WORD[k]:
            st[f"u{k}"] = {"c": "new"}
    states["toupper"] = st
    return {"order": [*CT_TESTS, "toupper"], "start": CT_TESTS[0], "states": states}


def ct_draw(runs: list) -> str:
    body = [unit(8, 8, 392, 36, "u", "")]
    body += [chest(CT_X + CT_DX * k, 60, None, "·" if ch == " " else ch, "", w=28) for k, ch in enumerate(CT_WORD)]
    body.append(group("lamps", "".join(lamp(CT_X + CT_DX * k + 14, 132, f"l{k}", s=20, rays=False)
                                       for k in range(len(CT_WORD)))))
    body.append(group("up", "".join(chest(CT_X + CT_DX * k, 160, f"u{k}", "", "", w=28) for k in range(len(CT_WORD)))))
    return svg(17 * T, 10 * T, "A filter machine over a row of thirteen letter chests holding R2-D2 says hi, a lamp "
               "under each chest, and a second row for what toupper hands back", "".join(body))


CTYPE_PLATE = Plate(
    "r10.ctype", "pick", "ctype.h: filter inserters.",
    "Pick a test. Each character of the lesson's string goes through the filter, and a lamp lights under every "
    "character it lets through.",
    "A filter inserter refuses an item and leaves it where it is. A ctype test only answers, zero or non-zero, "
    "and toupper hands back a new character; nothing moves. Pass each char as unsigned char: a negative one is "
    "undefined.",
    CTYPE, ct_draw, ct_states,
    lambda runs: (out_box() + el("p", "note", "", "note")
                  + f'<p class="legend">The output is one line of a program that prints each test\'s answer for '
                    f"every character. The lesson's own program counts them: {html.escape(runs[0]['out'].strip())}.</p>"),
    # '-' is no letter, digit or space: its lamp stays dark in every test, and that is the point.
    extra={"steady": tuple(f"l{k}" for k, ch in enumerate(CT_WORD) if ch == "-")})


PLATES = [WHAT_PLATE, SIZE_PLATE, IO_PLATE, WALK_PLATE, LIB_PLATE, CMP_PLATE, LIT_PLATE, MINE_PLATE, CTYPE_PLATE]
