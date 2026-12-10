"""
PLATES · r02 · the shape of a program
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
the program's output, its exit status, gcc's own refusal, or a gdb recording.
The programs are the lesson's cells, or the lesson's examples one per option.
"""

from __future__ import annotations

import re

from machines import (START_NOTE, T, Plate, Proof, belt, cell, chest, chest_frames, doc, dust, el, first_error, frame,
                      group, lamp, lever_icon, listing, out_box, sign, svg, txt, unit)


# --- 1. the shape of a program ----------------------------------------------------

# The lesson's program without its comments: the same lines, so gcc's line
# numbers match the listing.
HELLO_LINES = ["#include <stdio.h>", " ", "int main(void)", "{", '    printf("Hello, World!\\n");', "    return 0;", "}"]
HELLO = "\n".join(HELLO_LINES)


def shape_draw(runs: list) -> str:
    r = runs[0]
    body = [txt(64, 20, "#include", "entry"),
            chest(12, 30, None, "printf", "stdio.h", w=104, h=60),
            belt(116, 148, 60),
            frame(148, 8, 252, 152, "main"),
            lever_icon(184, 84),
            txt(184, 122, "power", "entry"),
            dust([(198, 84), (224, 84)], on=True),
            unit(224, 64, 84, 40, None, "printf"),
            dust([(308, 84), (336, 84)], on=True),
            lamp(356, 84, None, s=32, on=r["status"] == 0),
            txt(356, 128, "return 0", "entry"),
            txt(356, 148, f"status {r['status']}")]
    return svg(17 * T, 7 * T, "A crate of parts named stdio.h feeds the main machine: power in, a printf machine, "
               "and a lamp lit by return 0", "".join(body))


def shape_readout(runs: list) -> str:
    r = runs[0]
    return (out_box(None, r["out"])
            + f'<p class="legend">The run printed this, then main returned {r["status"]}: the shell reads 0 as '
              "success, so the lamp is lit. Inside main's braces the statements run top to bottom, and a ; ends "
              "each one.</p>")


SHAPE_PLATE = Plate(
    "r02.shape", "static", "A program is a machine with one power inlet.",
    "#include brings in the parts printf needs. Power enters at main and passes through each statement in "
    "turn; return 0 lights the lamp the shell reads.",
    "A factory runs all its machines at once. A program runs one statement at a time, and #include delivers "
    "no part: it pastes text, the declarations, into the file before gcc reads it.",
    Proof(HELLO), shape_draw, readout=shape_readout,
    label="A crate of parts feeds the main machine, which ends at a lit lamp")


# --- 2. compiling and running -------------------------------------------------------

TYPO_LINE = 5
TYPO_LINES = HELLO_LINES[:TYPO_LINE - 1] + ['    printf("Hello, World!\\n")'] + HELLO_LINES[TYPO_LINE:]
BUILD = Proof((HELLO, "\n".join(TYPO_LINES)), compile_error=(None, "expected ';' before 'return'"))


def build_states(runs: list) -> dict:
    ok, bad = runs
    line, col, msg = first_error(bad["error"])
    typo = {"bp": {"c": "typo"}, f"L{TYPO_LINE}": {"t": TYPO_LINES[TYPO_LINE - 1]}, "fac": {"c": "ghost"}}
    states = {
        "0": {"fac": {"c": "ghost"},
              "note": {"t": "hello.c is a blueprint: text a person can read. Nothing can run it yet."}},
        "1": {"gcc": {"c": "on"}, "fac": {"c": "ghost"},
              "note": {"t": "gcc -Wall -Wextra hello.c -o hello: the bots read every line of the blueprint."}},
        "2": {"fac": {"c": "on"},
              "note": {"t": "They built hello, the machine code the processor runs. The blueprint is unchanged."}},
        "3": {"w": {"c": "on"}, "ok": {"c": "on"}, "st": {"t": f"status {ok['status']}"}, "out": {"t": ok["out"]},
              "note": {"t": f"./hello powers it on. It prints, then returns {ok['status']}, which lights the lamp."}},
        "4": {**typo, "note": {"t": f"Start again from a blueprint with the ; deleted from line {TYPO_LINE}."}},
        "5": {**typo, "gcc": {"c": "halt"}, "al": {"c": "on"}, "err": {"t": f"hello.c:{line}:{col}: error: {msg}"},
              f"L{line}": {**typo.get(f"L{line}", {}), "c": "now"},
              "note": {"t": f"The bots stop at line {line}, column {col}, and build nothing. Fix the line and "
                            "run gcc again."}},
    }
    return {"order": list(states), "start": "0", "states": states}


def build_draw(runs: list) -> str:
    body = [doc(12, 28, 72, 72, "bp", "hello.c", rules=5, bad=3),
            belt(84, 112, 64),
            lamp(148, 20, "al", s=24, cls="alarm"),
            unit(112, 40, 72, 48, "gcc", "gcc"),
            belt(184, 212, 64),
            unit(212, 36, 88, 56, "fac", "hello"),
            dust([(300, 64), (332, 64)], "w"),
            lamp(356, 64, "ok", s=32),
            txt(356, 108, "ok", "entry"),
            txt(356, 128, "", "", "st")]
    return svg(17 * T, 6 * T, "A blueprint called hello.c on a belt into gcc, then a program called hello, wired "
               "to a lamp; an alarm lamp sits on gcc", "".join(body))


def build_readout(runs: list) -> str:
    return (listing(HELLO_LINES, vary=frozenset({TYPO_LINE})) + el("p", "note", "", "note") + out_box()
            + el("p", "err", "", "err")
            + '<p class="legend">The red line at the last step is gcc\'s own message. gcc compiled the file '
              "as p.c, renamed here to hello.c.</p>")


BUILD_PLATE = Plate(
    "r02.build", "frames", "gcc's bots turn a blueprint into a machine.",
    "Step through a build and a run, then the same build with one ; missing.",
    "gcc reads the whole file before it builds anything, and a refusal names a line and a column, not a "
    "broken part. And the built program is a separate file: changing hello.c changes nothing until you run "
    "gcc again.",
    BUILD, build_draw, build_states, build_readout)


# --- 3. names -------------------------------------------------------------------

# (name, the text gcc's refusal must hold, or None when gcc accepts it; the lesson's rule)
NAMES = [("total", None, "A plain name: letters only."),
         ("_count", None, "An underscore may come first."),
         ("2total", "invalid suffix", "It starts with a digit, so gcc reads a number with letters stuck on."),
         ("my-name", "before '-' token", "A hyphen reads as minus: my, minus, name."),
         ("int", "two or more data types", "int is a keyword: C has taken that word."),
         ("simple interest", "before 'interest'", "A space ends a name, so gcc sees two.")]
NAMES_PROOF = Proof(tuple(f'int {n} = 5;\nprintf("%d\\n", {n});' for n, _, _ in NAMES),
                    compile_error=tuple(e for _, e, _ in NAMES))
KEYWORDS = ["int", "char", "void", "return", "if", "while"]


def keyword_row(x0: float, y: float) -> list[str]:
    """The keyword board: each word 9 units a letter, 14 units apart."""
    out, x = [], x0
    for wd in KEYWORDS:
        out.append(txt(x + 4.5 * len(wd), y, wd, "word", f"kw-{wd}"))
        x += 9 * len(wd) + 14
    return out


def names_states(runs: list) -> dict:
    states = {}
    for (name, refusal, rule), r in zip(NAMES, runs):
        st: dict = {"nm": {"t": name}}
        if refusal:
            st.update({"no": {"c": "on"}, "gcc": {"c": "halt"}, "msg": {"t": rule + " gcc refuses:"},
                       "err": {"t": first_error(r["error"])[2]}})
        else:
            st.update({"yes": {"c": "on"}, "msg": {"t": f"{rule} gcc built it, and it printed {r['out'].strip()}."}})
        if name in KEYWORDS:
            st[f"kw-{name}"] = {"c": "said"}
        states[name] = st
    return {"order": [n for n, _, _ in NAMES], "start": NAMES[0][0], "states": states}


def names_draw(runs: list) -> str:
    body = [sign(12, 12, 240, 48, "nm", ""),
            belt(252, 284, 36),
            unit(284, 12, 64, 48, "gcc", "gcc"),
            lamp(40, 100, "yes", s=28), txt(64, 106, "compiles", anchor="start"),
            lamp(220, 100, "no", s=28, cls="alarm"), txt(244, 106, "refused", anchor="start"),
            txt(12, 150, "keywords:", "entry", anchor="start")] + keyword_row(110, 150)
    return svg(17 * T, 7 * T, "A label maker prints the chosen name into gcc; one lamp for compiles, one for "
               "refused, and a board of keywords", "".join(body))


def names_readout(runs: list) -> str:
    return (el("p", "msg", "", "note") + el("p", "err", "", "err")
            + '<p class="legend">Each name is compiled as <code>int NAME = 5;</code> then printed. '
              "The red line is gcc's own message.</p>")


NAMES_PLATE = Plate(
    "r02.names", "pick", "The label maker has rules.",
    "Pick a name for a chest. gcc accepts it or refuses it, and a keyword on the board is refused too.",
    "A label maker stamps anything. gcc reads a name as a token, so 2total starts a number and my-name is a "
    "subtraction: the refusal is about how C reads the line, not about the label.",
    NAMES_PROOF, names_draw, names_states, names_readout,
    label="A label strip, gcc, two lamps and a keyword board")


# --- 4. variables ----------------------------------------------------------------

VARS_LINES = ["int speed = 30;", "int time, distance;", "time = 4;", "distance = speed * time;",
              'printf("%d\\n", distance);']
VARS = Proof("\n".join(VARS_LINES), trace=True)
VARS_CHESTS = [("speed", "cs", 20), ("time", "ct", 156), ("distance", "cd", 292)]
VARS_NOTES = {
    1: "int speed = 30; placed chest speed and put {speed} in it: declared and initialised in one line.",
    2: "int time, distance; placed two more chests and put nothing in them. ? marks the bits left there "
       "from before.",
    3: "time = 4; stored {time} in time. = means store: work out the right side, put it in the left.",
    4: "distance = speed * time; read {speed} and {time}, multiplied them and stored {distance}.",
    5: "printf read distance and printed it.",
}


def vars_states(runs: list) -> dict:
    return chest_frames(runs[0]["steps"], [(name, key) for name, key, _ in VARS_CHESTS],
                        lambda ran, before, after: {"note": {"t": START_NOTE if ran is None
                                                             else VARS_NOTES[ran].format(**after)}})


def vars_draw(runs: list) -> str:
    body = [chest(x, 20, key, "", f"int {name}", w=96, h=60) for name, key, x in VARS_CHESTS]
    return svg(17 * T, 5 * T, "Three chests: speed, time and distance", "".join(body))


def vars_readout(runs: list) -> str:
    return (listing(VARS_LINES) + el("p", "note", "", "note") + out_box()
            + '<p class="legend">The highlighted line runs next. A blue outline marks what the last line changed. '
              "? marks a chest holding leftover bits, not a value: reading it is undefined behaviour.</p>")


VARS_PLATE = Plate(
    "r02.vars", "frames", "Place a chest, fill it, swap the item.",
    "Step through the lesson's five lines: a declaration places a chest, = puts an item in it.",
    "A new chest in a game is empty. A new variable is not: its bytes hold whatever was there before, and "
    "nothing marks them as unused. The ? is gdb's reading of a pattern the recorder filled them with.",
    VARS, vars_draw, vars_states, vars_readout)


# --- 5. types ---------------------------------------------------------------------

# (button, type, variable, the literal written, printf format, what the filter did)
TYPES = [("3.9 → int", "int", "i", "3.9", "%d", "An int keeps no fraction: the .9 is dropped, not rounded."),
         ("3.9 → double", "double", "d", "3.9", "%f", "A double keeps the fraction; %f prints 6 decimals."),
         ("1234567.89 → float", "float", "f", "1234567.89f", "%.2f",
          "A float keeps about 7 significant digits: the last one comes out wrong."),
         ("1234567.89 → double", "double", "d", "1234567.89", "%.2f",
          "A double keeps about 15: all 9 come back."),
         ("−1 → unsigned", "unsigned int", "u", "-1", "%u",
          "An unsigned int has no negatives: −1 wraps to its largest value.")]
TYPES_PROOF = Proof(tuple(f'{ty} {v} = {lit};\nprintf("{fmt}\\n", {v});' for _, ty, v, lit, fmt, _ in TYPES))


def types_states(runs: list) -> dict:
    states = {}
    for (key, ty, v, lit, fmt, why), r in zip(TYPES, runs):
        states[key] = {"lit-t": {"t": lit}, "ty-t": {"t": ty.split()[0]}, "ch-v": {"t": r["out"].strip()},
                       "chn": {"t": f"{ty} {v}"}, "out": {"t": r["out"]},
                       "note": {"t": f'{ty} {v} = {lit}; then printf("{fmt}") read it back. {why}'}}
    return {"order": [t[0] for t in TYPES], "start": TYPES[0][0], "states": states,
            "labels": {t[0]: t[0] for t in TYPES}}


def types_draw(runs: list) -> str:
    body = [unit(12, 36, 112, 48, "lit", ""), txt(68, 108, "written", "entry"),
            belt(124, 148, 60),
            unit(148, 36, 100, 48, "ty", "", funnel=True), txt(198, 108, "the type", "entry"),
            belt(248, 264, 60),
            chest(264, 24, "ch", "", "", w=132, h=72), txt(330, 113, "", "name", "chn")]
    return svg(17 * T, 6 * T, "A value on a belt through a funnel named for the type into a chest", "".join(body))


def types_readout(runs: list) -> str:
    return out_box() + el("p", "note", "", "note")


TYPES_PLATE = Plate(
    "r02.types", "pick", "Each type is a filter in front of the chest.",
    "Pick a value and a type. The chest shows what printf read back from it.",
    "A filter throws away what does not fit. C does not throw an int's fraction away on purpose: it converts "
    "the value to the type, and each type converts by its own rule, which is why -1 does not just vanish.",
    TYPES_PROOF, types_draw, types_states, types_readout,
    label="A written value, a funnel for the type, and the chest it lands in")


# --- 6. constants -------------------------------------------------------------------

PI_READ = 'const double PI = 3.14159;\ndouble r = 2.0;\nprintf("%.4f\\n", PI * r * r);'
PI_WRITE = 'const double PI = 3.14159;\nPI = 3;\nprintf("%.4f\\n", PI);'
# #x turns a macro argument into a string: the program prints the text the preprocessor handed to gcc.
SHOW = "#define STR(x) #x\n#define SHOW(x) STR(x)\n"
SIDE = SHOW + '#define SIDE 3 + 1\nprintf("%s = %d\\n", SHOW(SIDE * SIDE), SIDE * SIDE);'
SIDE_OK = SHOW + '#define SIDE_OK (3 + 1)\nprintf("%s = %d\\n", SHOW(SIDE_OK * SIDE_OK), SIDE_OK * SIDE_OK);'
CONSTS = [("PI * r * r", PI_READ, None), ("PI = 3;", PI_WRITE, "assignment of read-only variable 'PI'"),
          ("SIDE * SIDE", SIDE, None), ("SIDE_OK * SIDE_OK", SIDE_OK, None)]
CONSTS_PROOF = Proof(tuple(c for _, c, _ in CONSTS), compile_error=tuple(e for _, _, e in CONSTS))


def consts_states(runs: list) -> dict:
    read, write, side, side_ok = runs
    states = {
        "PI * r * r": {"def": {"c": "ghost"}, "out": {"t": read["out"]},
                       "note": {"t": "Reading a locked chest is allowed: PI * r * r uses its 3.14159."}},
        "PI = 3;": {"def": {"c": "ghost"}, "al": {"c": "on"}, "pi": {"c": "new"},
                    "err": {"t": first_error(write["error"])[2]},
                    "note": {"t": "PI = 3; asks the bots to put a new item in a locked chest. gcc refuses, and "
                                  "builds nothing."}},
    }
    for key, r in (("SIDE * SIDE", side), ("SIDE_OK * SIDE_OK", side_ok)):
        text, value = r["out"].rstrip("\n").rsplit(" = ", 1)
        states[key] = {"pib": {"c": "ghost"}, "src-t": {"t": key}, "exp-t": {"t": text}, "res": {"t": f"= {value}"},
                       "out": {"t": r["out"]},
                       "note": {"t": f"#define pasted its text in before gcc read the line, so gcc read {text}, "
                                     f"which is {value}."}}
    return {"order": [k for k, _, _ in CONSTS], "start": CONSTS[0][0], "states": states}


def consts_draw(runs: list) -> str:
    cx = 12 + 60
    lock = (f'<g class="lock"><path d="M{cx - 7} 40 v-6 a7 7 0 0 1 14 0 v6"/>'
            f'<rect x="{cx - 12}" y="40" width="24" height="18"/></g>')
    pi = group("pib", chest(12, 46, "pi", "3.14159", "const double PI", w=120, h=64) + lock
             + lamp(156, 78, "al", s=24, cls="alarm"))
    define = group("def", txt(184, 20, "you write", "entry", anchor="start")
                   + unit(184, 28, 212, 36, "src", "")
                   + txt(184, 88, "gcc reads", "entry", anchor="start")
                   + unit(184, 96, 212, 36, "exp", "")
                   + sign(240, 140, 100, 40, "res", ""))
    return svg(17 * T, 8 * T, "A locked chest holding PI, with an alarm lamp, beside a find-and-replace strip for "
               "#define", pi + define)


def consts_readout(runs: list) -> str:
    return (out_box() + el("p", "err", "", "err") + el("p", "note", "", "note")
            + '<p class="legend">The #define options print their own expansion with #x, the text gcc '
              "read.</p>")


CONSTS_PLATE = Plate(
    "r02.consts", "pick", "const locks the chest; #define rewrites the blueprint.",
    "Pick a line. The locked chest can be read but not refilled; a #define name is replaced by its text "
    "before gcc reads anything.",
    "A padlock is checked when someone tries the chest. const is checked once, when gcc builds the program, "
    "and #define is not a chest at all: no name and no value is left by the time gcc reads the line.",
    CONSTS_PROOF, consts_draw, consts_states, consts_readout,
    label="A locked chest for const and a find-and-replace strip for #define")


# --- 7. printf width and precision -------------------------------------------------

FORMATS = [("%d", "42", "no width: just the digits."),
           ("%5d", "42", "at least 5 wide, right-aligned: {sp} spaces, then the digits."),
           ("%-5d", "42", "at least 5 wide, left-aligned: the digits, then {sp} spaces."),
           ("%05d", "42", "at least 5 wide, padded with zeros."),
           ("%2d", "12345", "at least 2 wide, but 12345 needs 5, so it gets 5: a width is a minimum."),
           ("%.2f", "3.14159", "2 decimals, rounded."),
           ("%8.3f", "3.14159", "8 wide in all and 3 decimals: {sp} spaces, then the number.")]
PRINTF = Proof(tuple(f'printf("[{f}]\\n", {v});' for f, v, _ in FORMATS))
SLOTS = 8
SLOT_X, SLOT_DX = 20, 47


def printf_states(runs: list) -> dict:
    states = {}
    for (fmt, v, what), r in zip(FORMATS, runs):
        shown = r["out"].strip()[1:-1]          # what printf put between the brackets
        if len(shown) > SLOTS:
            raise ValueError(f"{fmt}: {shown!r} needs more than {SLOTS} slots")
        st: dict = {"out": {"t": r["out"]},
                    "note": {"t": f"{fmt} of {v}: " + what.format(sp=shown.count(" ")) + f" {len(shown)} slots."}}
        for i in range(SLOTS):
            ch = shown[i] if i < len(shown) else ""
            st[f"s{i}"] = {"c": "pad"} if ch == " " else ({} if ch else {"c": "ghost"})
            st[f"s{i}-t"] = {"t": "·" if ch == " " else ch}
        states[fmt] = st
    return {"order": [f for f, _, _ in FORMATS], "start": FORMATS[0][0], "states": states}


def printf_draw(runs: list) -> str:
    body = [sign(12, 16, 384, 64, None, "")]
    body += [cell(SLOT_X + SLOT_DX * i, 24, 40, 48, f"s{i}", "") for i in range(SLOTS)]
    body += [txt(SLOT_X + 20 + SLOT_DX * i, 104, str(i + 1), "entry") for i in range(SLOTS)]
    return svg(17 * T, 5 * T, "A display sign of eight character slots, numbered; a space shows as a dot",
               "".join(body))


def printf_readout(runs: list) -> str:
    return out_box() + el("p", "note", "", "note")


PRINTF_PLATE = Plate(
    "r02.printf", "pick", "printf fills a sign, one slot per character.",
    "Pick a format. Each slot holds one character of what printf wrote between the brackets; a dot is a "
    "space it added.",
    "A sign has a fixed number of slots. printf has none: a width only pads a short value, and a long one "
    "takes all the room it needs.",
    PRINTF, printf_draw, printf_states, printf_readout,
    label="Eight numbered slots on a display sign")


# --- 8. escape sequences -----------------------------------------------------------

# (button, the escape as written in C, its character literal, what it does)
ESCAPES = [("\\n", r"\n", r"'\n'", "a new line: the output moves to the start of the next line."),
           ("\\t", r"\t", r"'\t'", "a tab: the output jumps to the next tab stop."),
           ("\\\\", r"\\", r"'\\'", "one backslash. A single one would start an escape."),
           ('\\"', r"\"", "'\"'", "a double quote that does not end the string.")]
ESC_PROOF = Proof(tuple(f'printf("[A{e}B]\\n");\nprintf("%d\\n", {c});' for _, e, c, _ in ESCAPES))
ESC_NAMES = {"\\n": "new line", "\\t": "tab", "\\\\": "backslash", '\\"': "quote"}


def esc_states(runs: list) -> dict:
    states = {}
    for (key, e, c, what), r in zip(ESCAPES, runs):
        effect, code = r["out"].rstrip("\n").rsplit("\n", 1)
        states[key] = {"w1-t": {"t": e[1]}, "item-t": {"t": code}, "eff": {"t": ESC_NAMES[key]},
                       "out": {"t": effect + "\n"},
                       "note": {"t": f"{key} is one character, code {code}: {what}"}}
    return {"order": [k for k, _, _, _ in ESCAPES], "start": ESCAPES[0][0], "states": states}


def esc_draw(runs: list) -> str:
    body = [cell(12, 28, 40, 48, None, "\\"), cell(56, 28, 40, 48, "w1", ""), txt(54, 100, "you write", "entry"),
            belt(96, 124, 52), unit(124, 28, 88, 48, None, "gcc"), belt(212, 240, 52),
            cell(240, 28, 64, 48, "item", ""), txt(272, 100, "you get", "entry"),
            txt(356, 58, "", "", "eff")]
    return svg(17 * T, 5 * T, "Two written characters go through gcc and come out as one character with its code",
               "".join(body))


def esc_readout(runs: list) -> str:
    return out_box() + el("p", "note", "", "note") + (
        '<p class="legend">Each option prints <code>[A</code>, the escape, <code>B]</code>; the item is the '
        "character's code, printed with %d.</p>")


ESC_PLATE = Plate(
    "r02.escapes", "pick", "A backslash makes two keys into one item.",
    "Pick an escape. You write two characters; the string holds one, and the output belt shows what it does.",
    "An item on a belt is a thing. A new line is not drawn anywhere: it is code 10 in the output, and the "
    "terminal is what moves to the next line.",
    ESC_PROOF, esc_draw, esc_states, esc_readout,
    label="Two written characters, gcc, and the single character that comes out")


# --- 9. scanf and the leftover newline ---------------------------------------------

SCANF_A = ["int n; char c;", 'scanf("%d", &n);', 'scanf("%c", &c);', 'printf("%d [%d]\\n", n, c);']
SCANF_B = SCANF_A[:2] + ['scanf(" %c", &c);', 'printf("%d [%c]\\n", n, c);']
TYPED = "5\ny\n"
SCANF = Proof(("\n".join(SCANF_A), "\n".join(SCANF_B)), stdin=(TYPED,), trace=True)
KEYS = ["5", "⏎", "y", "⏎"]            # what was typed, Enter drawn as its key


def char_of(v: str) -> str:
    """gdb's reading of a char, as the character it holds."""
    m = re.match(r"-?\d+ '(.*)'$", v)
    if not m:
        return v
    return {"\\n": "\n", "\\t": "\t", "\\\\": "\\"}.get(m.group(1), m.group(1))


def scanf_states(runs: list) -> dict:
    states = {}
    notes = {
        "a": {None: "Nothing has run yet. Typed and waiting: 5, Enter, y, Enter.",
              1: "int n; char c; placed two chests. ? marks the bits left there from before.",
              2: 'scanf("%d") took 5 and stopped at the Enter. The Enter is still waiting.',
              3: 'scanf("%c") takes the very next character, whatever it is: the Enter, code {code}. '
                 "The y is still waiting.",
              4: "printf printed n, and c's code."},
        "b": {None: "The same typing, with one space before %c.",
              1: "int n; char c; placed two chests again.",
              2: 'scanf("%d") took 5 and stopped at the Enter, as before.',
              3: 'scanf(" %c"): the space skips the Enter, and %c takes {ch}.',
              4: "printf printed n, and c as a character."},
    }
    for tag, run, lines in (("a", runs[0], SCANF_A), ("b", runs[1], SCANF_B)):
        ran = None
        for i, step in enumerate(run["steps"]):
            loc = step["stack"][0]["locals"] if step["stack"] else {}
            st: dict = {"out": {"t": step["out"]}, "L3": {"t": lines[2]}, "L4": {"t": lines[3]}}
            gone = 0
            for name, key in (("n", "cn"), ("c", "cc")):
                if name not in loc:
                    st[key] = {"c": "ghost"}
                    continue
                v = loc[name]["v"]
                st[f"{key}-v"] = {"t": v if v == "?" or name == "n" else str(ord(char_of(v)))}
            if loc.get("n", {}).get("v") == "5":
                gone = 1
            if "c" in loc and loc["c"]["v"] != "?":
                gone = 2 if char_of(loc["c"]["v"]) == "\n" else 3
            for j in range(len(KEYS)):
                if j < gone:
                    st[f"k{j}"] = {"c": "gone"}
            if step["line"] is not None:
                st[f"L{step['line']}"] = {**st.get(f"L{step['line']}", {}), "c": "now"}
            c = char_of(loc["c"]["v"]) if "c" in loc and loc["c"]["v"] != "?" else ""
            st["note"] = {"t": notes[tag][ran].format(code=ord(c) if c else "", ch=c)}
            states[f"{tag}{i}"], ran = st, step["line"]
    return {"order": list(states), "start": "a0", "states": states}


def scanf_draw(runs: list) -> str:
    body = [txt(12, 20, "typed", "entry", anchor="start"), belt(216, 12, 52)]
    body += [cell(24 + 48 * j, 32, 40, 40, f"k{j}", ch) for j, ch in enumerate(KEYS)]
    body += [chest(60, 92, "cn", "", "int n", w=96, h=56), chest(240, 92, "cc", "", "char c", w=96, h=56)]
    return svg(17 * T, 7 * T, "A keyboard belt holding 5, Enter, y, Enter, and two chests, n and c", "".join(body))


def scanf_readout(runs: list) -> str:
    return (listing(SCANF_A, vary=frozenset({3, 4})) + el("p", "note", "", "note") + out_box()
            + '<p class="legend">A key fades once a chest has taken it. c shows the code of the character it '
              "holds: 10 is Enter.</p>")


SCANF_PLATE = Plate(
    "r02.scanf", "frames", "scanf takes items off the keyboard belt.",
    "Step through the lesson's two programs with the same typing: 5, Enter, y, Enter.",
    "The belt is the input buffer: what you typed and nobody has read yet. It is real, but gdb cannot show "
    "it, so the plate fades a key once a chest holds it; that is read off the chests, not off the buffer.",
    SCANF, scanf_draw, scanf_states, scanf_readout)


PLATES = [SHAPE_PLATE, BUILD_PLATE, NAMES_PLATE, VARS_PLATE, TYPES_PLATE, CONSTS_PLATE, PRINTF_PLATE, ESC_PLATE,
          SCANF_PLATE]
