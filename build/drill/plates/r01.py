"""
PLATES · r01 · what C stores
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py).

  · r01.memory    the lesson's c, x and d as bytes at numbered stops (gdb)
  · r01.bits      every lever doubles the patterns
  · r01.byte      a byte is eight levers
  · r01.fraction  the doubling machine: 0.625 stops, 0.1 never does
  · r01.hex       four levers make one hex digit; the octal trap
  · r01.char      one chest, two signs: %d and %c
  · r01.sizes     how many byte slots each type takes
  · r01.twos      the same eight lamps read unsigned and signed
"""

from __future__ import annotations

import re

from machines import (STOP_BASE, T, Plate, Proof, belt, chest, dust, el, esc, lamp, lever, lever_icon, out_box, sign,
                      stateful, stops, svg, txt)


def bits_of(n: int, width: int = 8) -> list[int]:
    return [(n >> (width - 1 - i)) & 1 for i in range(width)]


def lamp_states(n: int, st: dict) -> dict:
    """Lamp i, its dust and its bit digit, as Machines' lamps() sets them."""
    for i, b in enumerate(bits_of(n)):
        for part in ("v", "l", "d"):
            st[f"{part}{i}"] = {"c": "on" if b else ""}
        st[f"b{i}"] = {"t": str(b)}
    return st


def lever_row(xs: list[float], lamp_y: float, lever_y: float, bit_y: float, labels: list[str]) -> list[str]:
    """A lamp over each lever, wired by dust, and the lever's bit under it."""
    return [part for i, cx in enumerate(xs) for part in (
        lamp(cx, lamp_y, f"l{i}"), dust([(cx, lamp_y + 16), (cx, lever_y - 12)], f"d{i}"),
        lever(cx, lever_y, f"v{i}", labels[i]), txt(cx, bit_y, "0", "bit", f"b{i}"))]


# --- 1 · memory: bytes at numbered stops --------------------------------------

# The lesson's table, as a real program: gdb gives where each variable sits,
# and the program prints each one's bytes, lowest address first.
MEMORY = Proof("""#include <stdio.h>

/* Print the n bytes that start at p, lowest address first. */
static void bytes(const void *p, size_t n) {
    const unsigned char *b = p;
    for (size_t i = 0; i < n; i++)
        printf("%d%c", b[i], i + 1 < n ? ' ' : '\\n');
}

int main(void) {
    int x = 45;
    char c = 'A';
    double d = 0.5;
    bytes(&x, sizeof x);
    bytes(&c, sizeof c);
    bytes(&d, sizeof d);
    return 0;
}
""", trace=True)
MEM_VARS = [("x", "int x", "45"), ("c", "char c", "'A'"), ("d", "double d", "0.5")]   # declared and printed in this order
ROW_H, MEM_TOP, LAMP_X0, LAMP_DX = 22, 16, 76, 24


def memory_rows(runs: list) -> tuple[list, dict, dict]:
    """One row per byte, lowest stop first: (stop, the byte's value or None, its variable)."""
    run = runs[0]
    main = next(f for f in run["steps"][-1]["stack"] if f["fn"] == "main")["locals"]
    at = {n: main[n]["at"] for n, _, _ in MEM_VARS}
    size = {n: main[n]["size"] for n, _, _ in MEM_VARS}
    val = {n: [int(v) for v in line.split()] for (n, _, _), line in zip(MEM_VARS, run["out"].splitlines())}
    for n in at:
        if len(val[n]) != size[n]:
            raise ValueError(f"r01.memory: {n} printed {len(val[n])} bytes, and gdb says it has {size[n]}")
    lo, hi = min(at.values()), max(at[n] + size[n] for n in at)
    rows = []
    for a in range(lo, hi):
        owner = next((n for n in at if at[n] <= a < at[n] + size[n]), None)
        rows.append((STOP_BASE + a - lo, val[owner][a - at[owner]] if owner else None, owner))
    return rows, stops(at), size


def memory_draw(runs: list) -> str:
    rows, num, size = memory_rows(runs)
    w, h = 17 * T, MEM_TOP + ROW_H * len(rows) + 10
    body = []
    for r, (stop_no, val, _) in enumerate(rows):
        y = MEM_TOP + ROW_H * r
        cy = y + ROW_H / 2
        body += [txt(56, cy + 5, str(stop_no), "addr", anchor="end"),
                 f'<rect class="byte" x="{LAMP_X0 - 14}" y="{y + 1}" width="{LAMP_DX * 7 + 28}" height="{ROW_H - 2}"/>']
        body += [lamp(LAMP_X0 + LAMP_DX * i, cy, s=14, on=val is not None and bool(val >> (7 - i) & 1), rays=False)
                 for i in range(8)]
        if val is not None:
            body.append(txt(300, cy + 5, str(val), "byteval", anchor="end"))
    for n, label, value in MEM_VARS:
        r0 = num[n] - STOP_BASE
        y0, y1 = MEM_TOP + ROW_H * r0 + 3, MEM_TOP + ROW_H * (r0 + size[n]) - 3
        mid = (y0 + y1) / 2
        body.append(f'<g class="owner"><path class="span" d="M310 {y0:g} h6 V{y1:g} h-6"/>')
        if size[n] > 1:
            body += [txt(324, mid - 3, label, "name", anchor="start"), txt(324, mid + 17, "= " + value, "valname", anchor="start")]
        else:
            body.append(txt(324, mid + 5, label, "name", anchor="start"))
        body.append("</g>")
    return svg(w, h, "Thirteen bytes at numbered stops, each a row of eight lamps; brackets name the bytes of c, x and d",
               "".join(body))


def memory_readout(runs: list) -> str:
    _, num, _ = memory_rows(runs)
    order = sorted(num, key=num.get)
    declared = [n for n, _, _ in MEM_VARS]
    placed = (f"gcc placed them {', '.join(order)}, lowest stop first"
              + ("." if order == declared else ", which is not the order the code declares them in: "
                 "the compiler chooses where each variable sits."))
    return (out_box(None, runs[0]["out"])
            + f'<p class="legend">The program printed the bytes of x, then c, then d, each lowest stop first: '
              f'an int keeps its lowest byte first on this machine. {esc(placed)} Stop numbers are this run\'s '
              f'real addresses, counted from 1000.</p>')


MEMORY_PLATE = Plate(
    "r01.memory", "static", "Memory is one long row of bytes.",
    "One row per byte, each at its own stop, its eight lamps lit for 1. A variable is a name for a run of "
    "bytes side by side: the lesson's <code>c</code>, <code>x</code> and <code>d</code>, as gcc really laid them out.",
    "Memory has no lamps and no labels. The lamps only show the bits, and the names <code>c</code>, "
    "<code>x</code> and <code>d</code> live in your code, not in memory. Real addresses are long numbers "
    "that change from run to run; only the gaps between them are this run's own.",
    MEMORY, memory_draw, None, memory_readout,
    label="Thirteen bytes at numbered stops")


# --- 2 · bits: every lever doubles the patterns -------------------------------

BITS = Proof("""for (int n = 1; n <= 8; n++) {
    printf("%d %d %d", n, 1 << n, (1 << n) - 1);
    if (n <= 3)
        for (int p = 0; p < 1 << n; p++) {
            putchar(' ');
            for (int b = n - 1; b >= 0; b--)
                putchar('0' + ((p >> b) & 1));
        }
    putchar('\\n');
}""")
DOT, GRID_X, GRID_Y = 13, 24, 92    # one dot per pattern, 16 to a row


def bits_states(runs: list) -> dict:
    states, labels = {}, {}
    for line in runs[0]["out"].splitlines():
        n, count, top, *pats = line.split()
        n, count = int(n), int(count)
        st: dict = {"count": {"t": str(count)}, "range": {"t": f"0 to {top}"}}
        for i in range(n, 8):
            st[f"k{i}"] = {"c": "ghost"}
        for j in range(min(count, 16)):
            st[f"p{j}"] = {"c": "on"}
        for r in range(1, count // 16):
            st[f"r{r}"] = {"c": "on"}
        what = f"{n} bit{'s' if n > 1 else ''} make{'s' if n == 1 else ''} {count} patterns"
        st["note"] = {"t": what + (": " + " ".join(pats) + "." if pats
                                   else f", one dot each, so one byte of {n} bits counts 0 to {top}." if n == 8
                                   else f", one dot each: twice as many as {n - 1} bits.")}
        states[str(n)], labels[str(n)] = st, f"{n} bit{'s' if n > 1 else ''}"
    return {"order": list(states), "start": "8", "labels": labels, "states": states}


def bits_draw(runs: list) -> str:
    w, h = 17 * T, 13 * T
    body = [lever_icon(36 + 48 * i, 52, f"k{i}") for i in range(8)]
    for r in range(16):
        dots = "".join(f'<circle class="dot" cx="{GRID_X + DOT * c + DOT / 2:g}" cy="{GRID_Y + DOT * r + DOT / 2:g}" r="4.5"/>'
                       for c in range(16) if r)
        if r:
            a, _ = stateful(f"r{r}", "dots")
            body.append(f"<g {a}>{dots}</g>")
        else:
            for c in range(16):
                a, _ = stateful(f"p{c}", "dot")
                body.append(f'<circle {a} cx="{GRID_X + DOT * c + DOT / 2:g}" cy="{GRID_Y + DOT / 2:g}" r="4.5"/>')
    body += [txt(320, 166, "", "count", "count"), txt(320, 204, "patterns", "unit"),
             txt(320, 244, "", "range", "range")]
    return svg(w, h, "Eight levers, one per bit, over a grid of 256 dots, one per pattern the bits can make", "".join(body))


def bits_readout(runs: list) -> str:
    return el("p", "note", "", "note")


BITS_PLATE = Plate(
    "r01.bits", "pick", "Every bit doubles the count.",
    "Pick how many bits. Each lit dot is one pattern those bits can make; adding a bit gives every old "
    "pattern a 0 version and a 1 version.",
    "A lamp has two states, and so does a bit; but memory hands out bits eight at a time. There is no "
    "3-bit variable in C: a type takes whole bytes, even when it needs fewer patterns.",
    BITS, bits_draw, bits_states, bits_readout,
    label="Levers for the chosen bits over a grid of dots, one dot per pattern")


# --- 3 · binary: a byte is eight levers ----------------------------------------

BYTE_START = 45   # the lesson's own example, 00101101

# One line per input 0..255, first lever highest: what Machines.fn.byte must print.
BYTE_TABLE = Proof("""for (int i = 0; i < 256; i++) {
    unsigned char n = i;
    printf("%d %X %d\\n", n, n, (signed char)n);
}""")


def byte_states(runs: list) -> dict:
    dec, hx, sg = runs[0]["out"].splitlines()[BYTE_START].split()
    b, st = bits_of(BYTE_START), lamp_states(BYTE_START, {})
    st["sum"] = {"t": " + ".join(str(1 << (7 - i)) for i in range(8) if b[i]) + " = " + dec}
    st["decl"] = {"t": f"unsigned char n = {dec};"}
    st["dec"], st["hex"], st["signed"] = {"t": dec}, {"t": hx}, {"t": sg}
    return {"order": ["start"], "start": "start", "states": {"start": st}}


def byte_draw(runs: list) -> str:
    w, h, ml, cw = 17 * T, 8 * T, T // 2, 2 * T
    body = []
    for i in range(8):
        cx, place = ml + cw * i + cw / 2, 1 << (7 - i)
        body += [txt(cx, 18, str(place), "place"), lamp(cx, 44, f"l{i}"),
                 dust([(cx, 60), (cx, 134)], f"d{i}"), lever(cx, 146, f"v{i}", f"Bit worth {place}"),
                 txt(cx, h - 10, "0", "bit", f"b{i}")]
    return svg(w, h, "Eight levers, each wired to its own lamp; the lamps are worth 128 down to 1", "".join(body))


def byte_readout(runs: list) -> str:
    return (el("p", "sum", "", "sum")
            + "<p>" + el("code", "decl", "") + " prints " + el("code", "dec", "") + " with <code>%d</code> and "
            + el("code", "hex", "") + " with <code>%X</code>.</p>")


BYTE = Plate(
    "r01.byte", "levers", "One byte, eight levers.",
    "Flip a lever. Each lit lamp adds the number above it, and the row of lamps is the number. "
    "The levers start at the lesson's 45.",
    "Redstone dust carries a strength from 0 to 15; a bit is only off or on. And a real byte has no "
    "levers: a program sets all eight bits at once, never one at a time.",
    BYTE_TABLE, byte_draw, byte_states, byte_readout, fn="byte")


# --- 4 · fractions: the doubling machine --------------------------------------

# The lesson's method in C: double, take the whole part, keep the rest.
# Doubling a double and taking away its whole part are both exact, so these
# are the true digits of the stored value; for 0.1 that value is already
# rounded, but its first 52 binary digits are 0.1's own.
FRACTION = Proof("""double start[2] = {0.625, 0.1};
for (int k = 0; k < 2; k++) {
    double x = start[k];
    for (int turn = 1; turn <= 8 && x != 0; turn++) {
        double y = x * 2;
        int digit = (int)y;
        x = y - digit;
        printf("%d %d %g %d %g\\n", k, turn, y, digit, x);
    }
}""")
TURNS = 8
LANES = [("a", "0.625", 16), ("b", "0.1", 128)]    # key, starting fraction, lane top


def fraction_turns(runs: list) -> list[list[dict]]:
    turns: list[list[dict]] = [[], []]
    for line in runs[0]["out"].splitlines():
        k, _, y, digit, x = line.split()
        turns[int(k)].append({"y": y, "d": digit, "x": x})
    return turns


def fraction_states(runs: list) -> dict:
    turns, states = fraction_turns(runs), {}
    for t in range(TURNS + 1):
        st: dict = {}
        for li, (lk, start, _) in enumerate(LANES):
            ran, done = turns[li], turns[li][:t]
            digits = "0." + "".join(x["d"] for x in done)
            if not done:
                st[f"{lk}n"] = {"t": f"{start} waits in the chest. Step to double it."}
                continue
            last = done[-1]
            st[f"{lk}c-v"] = {"t": last["x"]}
            st[f"{lk}y"] = {"t": last["y"]}
            st[f"{lk}d"] = {"t": last["d"]}
            st[f"{lk}bits"] = {"t": digits}
            if last["d"] == "1":
                st[f"{lk}L"] = {"c": "on"}
            if len(done) == t:                       # this lane ran turn t
                st[f"{lk}c"] = {"c": "new"}
                was = start if t == 1 else done[-2]["x"]
                note = (f"Turn {t}: {was} × 2 = {last['y']}. The whole part, {last['d']}, is the next digit; "
                        f"{last['x']} goes back in.")
                seen = [i for i, x in enumerate(done[:-1], 1) if x["x"] == last["x"]]
                if last["x"] == "0":
                    note += f" Nothing is left: {start} is exactly {digits} in binary."
                elif seen:
                    note += (f" That is {last['x']} again, as after turn {seen[0]}, so turns {seen[0] + 1} to {t} "
                             f"repeat forever.")
                st[f"{lk}n"] = {"t": note}
            else:
                st[f"{lk}n"] = {"t": f"Stopped after {len(ran)} turns: {start} is exactly {digits} in binary."}
        states[str(t)] = st
    return {"order": list(states), "start": "0", "states": states}


def fraction_draw(runs: list) -> str:
    w, h = 17 * T, 9 * T
    body = []
    for lk, start, y0 in LANES:
        # The chest is 56 tall: its window must hold an 18-unit value, ascent and descent (24 units).
        cy = y0 + 32
        body += [chest(12, y0 + 4, f"{lk}c", start, "left", w=72, h=56),
                 belt(84, 100, cy),
                 f'<g class="comb"><rect x="100" y="{y0 + 12}" width="48" height="40"/>' + txt(124, cy + 5, "× 2") + "</g>",
                 belt(148, 168, cy),
                 sign(168, y0 + 12, 64, 40, f"{lk}y", ""),
                 belt(232, 250, cy),
                 lamp(268, cy, f"{lk}L", s=28),
                 txt(268, y0 + 77, "", "digit", f"{lk}d"),
                 txt(300, y0 + 26, f"{start} =", "lane", anchor="start"),
                 txt(300, y0 + 50, "0.", "bits", f"{lk}bits", anchor="start")]
    return svg(w, h, "Two doubling machines, for 0.625 and 0.1: a chest, a times-two combinator, a sign and a digit lamp",
               "".join(body))


def fraction_readout(runs: list) -> str:
    return el("p", "an", "", "note") + el("p", "bn", "", "note")


FRACTION_PLATE = Plate(
    "r01.fraction", "frames", "Doubling pulls out the digits.",
    "Step both machines one turn at a time. Each turn doubles what is in the chest; the whole part lights "
    "the lamp as the next binary digit, and the rest goes back in.",
    "The machine for 0.1 would run forever. A <code>double</code> cannot: it keeps 52 binary digits after "
    "the leading 1 and rounds the rest away, and that rounding is the tail <code>%.20f</code> shows.",
    FRACTION, fraction_draw, fraction_states, fraction_readout,
    label="Two doubling machines, one for 0.625 and one for 0.1")


# --- 5 · hex: four levers make one digit ---------------------------------------

HEX_START = 0xBC   # the lesson's 1011 1100
HEX = Proof(("""for (int i = 0; i < 256; i++)
    printf("%d %X %X\\n", i, i >> 4, i & 15);""",
             """printf("%d %d\\n", 010, 017);"""))
HEX_XS = [30 + 48 * i for i in range(4)] + [234 + 48 * i for i in range(4)]


def hex_states(runs: list) -> dict:
    n, hi, lo = runs[0]["out"].splitlines()[HEX_START].split()
    st = lamp_states(HEX_START, {})
    st["hi"], st["lo"] = {"t": f"{hi} = {HEX_START >> 4}"}, {"t": f"{lo} = {HEX_START & 15}"}
    st["sum"] = {"t": f"0x{hi}{lo} = {HEX_START >> 4} × 16 + {HEX_START & 15} = {n}"}
    return {"order": ["start"], "start": "start", "states": {"start": st}}


def hex_draw(runs: list) -> str:
    w, h = 17 * T, 11 * T
    body = [sign(12, 8, 180, 48, "hi", ""), sign(216, 8, 180, 48, "lo", "")]
    body += [txt(cx, 82, str(8 >> (i % 4)), "place") for i, cx in enumerate(HEX_XS)]
    body += lever_row(HEX_XS, 110, 212, 254, [f"{'Sixteens' if i < 4 else 'Ones'} digit, bit worth {8 >> (i % 4)}"
                                              for i in range(8)])
    return svg(w, h, "Two groups of four levers; each group drives a sign showing one hex digit", "".join(body))


def hex_readout(runs: list) -> str:
    eight, fifteen = runs[1]["out"].split()
    return (el("p", "sum", "", "sum")
            + f'<p>The octal trap: <code>printf("%d %d\\n", 010, 017);</code> prints <code>{eight} {fifteen}</code>. '
              f'A leading 0 tells C to read the digits in base 8.</p>')


HEX_PLATE = Plate(
    "r01.hex", "levers", "Four levers make one hex digit.",
    "Each group of four levers is worth 0 to 15 on its own, with places 8, 4, 2 and 1, and its sign shows "
    "that as one digit. The left group counts sixteens. The levers start at the lesson's 1011 1100.",
    "The groups are the same eight bits as any byte: hex is a way of writing them, not a different way of "
    "storing them. And C has no sign that shows binary: <code>printf</code> prints hex with <code>%X</code> "
    "and decimal with <code>%d</code>.",
    HEX, hex_draw, hex_states, hex_readout, fn="nibble",
    label="Two groups of four levers driving two hex digit signs")


# --- 6 · characters are numbers -------------------------------------------------

CHARS = ("A", "a", "0", "7")
CHAR = Proof("""char c;
scanf("%c", &c);
printf("%d %c\\n", c, c);""", stdin=tuple(ch + "\n" for ch in CHARS))


def char_states(runs: list) -> dict:
    states, labels = {}, {}
    for run in runs:
        ch = run["stdin"][0]
        code, shown = run["out"].split()
        st = {"cv-v": {"t": code}, "sd": {"t": code}, "sc": {"t": shown}}
        st["note"] = {"t": f"'{ch}' is stored as the number {code}. %d prints that number; %c prints the "
                           f"character whose code it is, {shown}."}
        states[ch], labels[ch] = st, f"'{ch}'"
    return {"order": list(states), "start": "A", "labels": labels, "states": states}


def char_draw(runs: list) -> str:
    w, h = 17 * T, 8 * T
    body = [chest(24, 24, "cv", "", "char c", w=72, h=132),
            belt(96, 200, 54), belt(96, 200, 138),
            sign(200, 30, 184, 48, "sd", "", "%d"), sign(200, 114, 184, 48, "sc", "", "%c")]
    return svg(w, h, "One chest holding a number, wired to a %d sign and a %c sign", "".join(body))


def char_readout(runs: list) -> str:
    return el("p", "note", "", "note")


CHAR_PLATE = Plate(
    "r01.char", "pick", "One chest, two signs.",
    "Pick a character. The chest only ever holds its number; the <code>%d</code> sign shows that number and "
    "the <code>%c</code> sign shows the character with that code.",
    "A chest holds an item, and the item is what it is. A <code>char</code> holds only a number: "
    "<code>'A'</code> and <code>65</code> are the same value, and nothing in memory marks it as a letter.",
    CHAR, char_draw, char_states, char_readout,
    label="A char chest wired to a %d sign and a %c sign")


# --- 7 · sizes: byte slots per type ---------------------------------------------

# The lesson's own sizeof cell, word for word.
SIZES = Proof("""printf("char %zu, short %zu, int %zu, long %zu\\n",
       sizeof(char), sizeof(short), sizeof(int), sizeof(long));
printf("float %zu, double %zu, long long %zu\\n",
       sizeof(float), sizeof(double), sizeof(long long));""")
SIZE_ROW = 30


def sizes_of(runs: list) -> list[tuple[str, int]]:
    return [(name, int(n)) for name, n in re.findall(r"([a-z][a-z ]*?) (\d+)", runs[0]["out"])]


def sizes_draw(runs: list) -> str:
    sizes = sizes_of(runs)
    w, h = 17 * T, 24 + SIZE_ROW * len(sizes)
    body = []
    for r, (name, n) in enumerate(sizes):
        cy = 24 + SIZE_ROW * r + SIZE_ROW / 2 - 6
        body.append(txt(112, cy + 5, name, "name", anchor="end"))
        body += [f'<rect class="slot" x="{124 + 24 * i}" y="{cy - 11}" width="22" height="22"/>' for i in range(n)]
        body.append(txt(330, cy + 5, f"{n} byte{'s' if n > 1 else ''}", "size", anchor="start"))
    return svg(w, h, "Each type as a row of byte slots: char 1, short 2, int 4, long 8, float 4, double 8, long long 8",
               "".join(body))


SIZES_PLATE = Plate(
    "r01.sizes", "static", "Each type is a chest of fixed width.",
    "One slot per byte, as <code>sizeof</code> printed them on this machine with gcc and clang.",
    "A chest's slots each hold a separate item. A type's bytes are read together as one number, so the "
    "name <code>x</code> never gives you one byte of an <code>int</code>. And only <code>char</code> is "
    "fixed at 1: on Windows a <code>long</code> is 4 bytes, not 8.",
    SIZES, sizes_draw, None, None,
    label="Each C type as a row of byte slots")


# --- 8 · two's complement: the same lamps, two readings --------------------------

COUNT_START = 255   # all ones: the lesson's -1
COUNT = Proof("""for (int i = 0; i < 256; i++) {
    unsigned char u = i;
    printf("%d %d %d %d\\n", u, (signed char)u, (unsigned char)(u + 1), (unsigned char)(u - 1));
}""")


def twos_states(runs: list) -> dict:
    u, s, up, down = runs[0]["out"].splitlines()[COUNT_START].split()
    st = lamp_states(COUNT_START, {})
    st["u"], st["s"], st["up"], st["down"] = {"t": u}, {"t": s}, {"t": up}, {"t": down}
    return {"order": ["start"], "start": "start", "states": {"start": st}}


def twos_draw(runs: list) -> str:
    w, h, ml, cw = 17 * T, 9 * T, T // 2, 2 * T
    xs = [ml + cw * i + cw / 2 for i in range(8)]
    body = [txt(cx, 18, str(1 << (7 - i)), "place") for i, cx in enumerate(xs)]
    body.append(txt(xs[0], 38, "−128", "place neg"))
    body += lever_row(xs, 68, 170, 206, [f"Bit worth {1 << (7 - i)}" for i in range(8)])
    return svg(w, h, "Eight levers and lamps; the first lamp is worth 128 unsigned and minus 128 signed", "".join(body))


def twos_readout(runs: list) -> str:
    return ('<p class="sum">' + "unsigned " + el("span", "u", "") + " · signed " + el("span", "s", "") + "</p>"
            + "<p>As an <code>unsigned char</code>, +1 stores " + el("code", "up", "") + " and −1 stores "
            + el("code", "down", "") + ".</p>")


TWOS_PLATE = Plate(
    "r01.twos", "levers", "The same lamps, read two ways.",
    "To an <code>unsigned char</code> the first lamp is worth 128; to a <code>signed char</code> it is worth "
    "−128, and every other lamp is worth the same to both. The levers start at all ones.",
    "The lamps never change when the reading does: the same bits are 255 or −1 depending on the type. "
    "Turning 128 or more into a <code>signed char</code> is left to the compiler by the standard; gcc and "
    "clang both keep the bits, as shown. And +1 on a <code>signed char</code> holding 127 first makes the "
    "<code>int</code> 128: only storing it back gives −128.",
    COUNT, twos_draw, twos_states, twos_readout, fn="count", extra={"count": True},
    label="Eight levers and lamps read as unsigned and as signed")


PLATES = [MEMORY_PLATE, BITS_PLATE, BYTE, FRACTION_PLATE, HEX_PLATE, CHAR_PLATE, SIZES_PLATE, TWOS_PLATE]
