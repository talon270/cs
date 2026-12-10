"""
PLATES · r07 · functions
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
gdb's values, the program's output, or gcc's own message. A function is an
assembler built from its recipe; a call builds it on top of the caller, runs
it, and tears it down at return. What goes in is a copy.

  · r07.call     the run detours into print_banner and comes back (gdb)
  · r07.define   an assembler: header = recipe, body = the machine
  · r07.return   an output port of the return type, or none
  · r07.proto    gcc reads top to bottom: the recipe card must come first
  · r07.value    copies go in; a swap inside swaps only the copies (gdb, two frames)
  · r07.locals   a loop body's chest is torn down at every pass's end (gdb)
  · r07.global   the main bus, and a local chest with the same label hiding it
  · r07.static   a chest bolted to the floor, never torn down (gdb)
  · r07.arrays   the machine gets a card with the row's stop, not the row
  · r07.lib      library machines, and gets, which gcc refuses
  · r07.build    a factory of small machines: gcd of gcds

Chests read a frame by name ("main:x", machines.lookup), so a caller's chests
stay on the plate while its callee runs.
"""

from __future__ import annotations

import re
from typing import Callable

from machines import (START_NOTE, T, Plate, Proof, belt, block, card, cell, chest, dust, el, first_error,
                      first_warning, frame, group, lamp, listing, lookup, out_box, run_frames, sign, stops, svg,
                      txt, unit)

NEXT = "The highlighted line runs next."


def val(step: dict | None, name: str) -> str | None:
    """gdb's value for a chest name ("x", "main:x") in one step, or None."""
    rec = lookup(step, name) if step else None
    return rec["v"] if rec else None


def fns(step: dict) -> list[str]:
    """The step's call stack, innermost first."""
    return [f["fn"] for f in step["stack"]]


def frames(steps: list, chests: list[tuple[str, str]], stations: dict, wires: dict,
           notes: Callable[[dict | None, dict], dict]) -> dict:
    """run_frames, with each state's rest written from the whole recorded step:
    notes(previous step, step) sees every frame, not only the innermost."""
    pairs = {(a["line"], b["line"]) for a, b in zip(steps, steps[1:])}
    missing = set(wires) - pairs
    if missing:
        raise ValueError(f"wires for jumps the run never made: {sorted(missing, key=str)}")
    spec = run_frames(steps, chests, stations, wires, lambda *_: {})
    for i, step in enumerate(steps):
        spec["states"][str(i)].update(notes(steps[i - 1] if i else None, step))
    return spec


def gcc_line() -> str:
    """What gcc -Wall said, the flag in a span of its own so it never breaks."""
    return '<p class="legend">gcc -Wall: ' + el("i", "wn", "") + " " + el("span", "wf", "", "flag") + "</p>"


def refusal(run: dict) -> str:
    """gcc's error message without its trailing [-W...] flag, which would break
    across lines in the readout; the message alone names the fault."""
    _, _, message = first_error(run["error"])
    return re.sub(r" \[-W[\w=-]+\]$", "", message)


def warned(run: dict) -> dict:
    message, flag = first_warning(run["warn"]) if run.get("warn") else ("no warning", "")
    return {"wn": {"t": message}, "wf": {"t": flag}}


# --- 1 · calling: a detour and back ----------------------------------------------------------------

CALL_LINES = ["#include <stdio.h>", "", "void print_banner(void)", "{", '    printf("********\\n");', "}", "",
              "int main(void)", "{", '    printf("Hi\\n");', "    print_banner();", '    printf("Guys\\n");',
              "    print_banner();", "    return 0;", "}"]
CALL = Proof("\n".join(CALL_LINES), trace=True)
CALL_UNITS = [(10, "printf Hi"), (11, "print_banner()"), (12, "printf Guys"), (13, "print_banner()"),
              (14, "return 0")]   # main's statements: unit i at y 36 + 34i
CALL_WIRES = {(11, 5): ("w0", 84), (6, 12): ("r0", 118), (13, 5): ("w1", 152), (6, 14): ("r1", 186)}


def call_states(runs: list) -> dict:
    stations = {line: f"s{i}" for i, (line, _) in enumerate(CALL_UNITS)} | {5: "cu", 6: "cu"}
    calls = 0

    def notes(prev: dict | None, step: dict) -> dict:
        nonlocal calls
        ran, now, stack = prev and prev["line"], step["line"], fns(step)
        st: dict = {"stk": {"t": ", ".join(stack)}}
        if "print_banner" not in stack:
            st["cf"] = {"c": "ghost"}
        if prev is None:
            t = START_NOTE
        elif ran == 10:
            t = "printf printed Hi. The next line is a call."
        elif now == 5:
            calls += 1
            t = ("The call: main waits on this line, and the run detours into print_banner, built on top of main."
                 if calls == 1 else "The second call: the same machine, a second detour. main waits again.")
        elif ran == 5:
            t = "print_banner's printf printed a row of stars."
        elif ran == 6:
            t = ("print_banner reached its closing brace and returned. The run is back in main, on the statement "
                 "right after the call.")
        elif ran == 12:
            t = "printf printed Guys. The next line calls print_banner again."
        elif ran == 14:
            t = "return 0 ends main, and with it the program."
        else:
            t = "The program has ended."
        st["note"] = {"t": t}
        return st

    return frames(runs[0]["steps"], [], stations, {k: w for k, (w, _) in CALL_WIRES.items()}, notes)


def call_draw(runs: list) -> str:
    body = [frame(4, 4, 184, 208, "main")]
    body += [unit(12, 36 + 34 * i, 164, 28, f"s{i}", label) for i, (_, label) in enumerate(CALL_UNITS)]
    body.append(group("cf", frame(236, 36, 168, 176, "print_banner") + unit(244, 68, 152, 136, "cu",
                                                                         "printf ********")))
    body += [dust([(176, y), (244, y)], w) for w, y in CALL_WIRES.values()]
    return svg(17 * T, 9 * T, "main's five statements as machines in a column, print_banner as a machine beside "
               "them, and four lines between: two calls out and two returns back", "".join(body))


CALL_PLATE = Plate(
    "r07.call", "frames", "A call is a detour that comes back.",
    "Step through the lesson's banner program. At each call the run leaves main, runs print_banner, and comes "
    "back to the statement after the call.",
    "A belt detour could rejoin anywhere downstream. A C call always returns to the exact place it left, and "
    "the caller waits there, doing nothing, until it does.",
    CALL, call_draw, call_states,
    lambda runs: (listing(CALL_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} A line lights when the run jumps along it. Call stack, innermost '
                    "first: " + el("b", "stk", "") + "</p>"))


# --- 2 · defining: an assembler and its recipe -----------------------------------------------------

ADD_LINES = ["#include <stdio.h>", "", "int add(int a, int b)", "{", "    return a + b;", "}", "", "int main(void)",
             "{", '    printf("%d\\n", add(5, 3));', "    return 0;", "}"]
ADD = Proof("\n".join(ADD_LINES))


def define_draw(runs: list) -> str:
    a, b = re.search(r"add\((\d+), (\d+)\)", ADD_LINES[9]).groups()
    body = [frame(104, 4, 200, 30), txt(204, 24, ADD_LINES[2]),
            chest(8, 40, None, a, "int a", w=56), chest(8, 124, None, b, "int b", w=56),
            belt(64, 160, 66), belt(64, 160, 150), unit(160, 40, 120, 136, None, "a + b"),
            belt(280, 316, 108), sign(316, 90, 84, 36, None, runs[0]["out"].strip()),
            txt(220, 196, "body"), txt(358, 148, "returns")]
    return svg(17 * T, 9 * T, "Two chests a and b on belts into a machine labelled a + b, under its recipe card "
               "int add(int a, int b), and a belt out to a sign", "".join(body))


DEFINE_PLATE = Plate(
    "r07.define", "static", "A function is an assembler and its recipe.",
    "The header is the recipe card: what goes in, of which types, and what comes out. The body is the machine "
    "that makes the one from the other.",
    "An assembler takes its inputs off belts by kind. A C function takes them by position: add(5, 3) puts 5 in "
    "a and 3 in b because they come first and second, whatever the arguments are called.",
    ADD, define_draw, None,
    lambda runs: (listing(ADD_LINES) + out_box(None, runs[0]["out"])
                  + '<p class="legend">5 and 3 are the call\'s arguments, as written in add(5, 3); in the chests '
                    "they are the parameters a and b. The 8 is what the program printed.</p>"))


# --- 3 · return values, and void -------------------------------------------------------------------

FACT_LINES = ["#include <stdio.h>", "", "int factorial(int m)", "{", "    int temp = 1;",
              "    for (int i = 2; i <= m; i++)", "        temp *= i;", "    return temp;", "}", "", "int main(void)",
              "{", "    for (int n = 1; n <= 5; n++)", '        printf("%d! = %d\\n", n, factorial(n));', "    return 0;",
              "}"]
HALF_LINES = ["#include <stdio.h>", "", "double half(int n)", "{",
              "    return n / 2;          /* int / int: the .5 is gone before the conversion */", "}", "",
              "int main(void)", "{", '    printf("%.1f %.1f\\n", half(7), half(8));', "    return 0;", "}"]
VOID_LINES = ["#include <stdio.h>", "", "void print_banner(void)", "{", '    printf("********\\n");', "}", "",
              "int main(void)", "{", "    int r = print_banner();", '    printf("%d\\n", r);', "    return 0;", "}"]
RET = [("int", FACT_LINES), ("double", HALF_LINES), ("void", VOID_LINES)]
RET_PROOF = Proof(tuple("\n".join(lines) for _, lines in RET),
                  compile_error=(None, None, "void value not ignored as it ought to be"))


def return_states(runs: list) -> dict:
    fact, half, void = runs
    n, v = re.findall(r"^(\d+)! = (\d+)$", fact["out"], re.M)[-1]
    h_arg = re.search(r"half\((\d+)\)", HALF_LINES[9]).group(1)
    h_out = half["out"].split()[0]
    _, _, refused = first_error(void["error"])
    no_block = {"bk": {"c": "gone"}}
    return {"order": [k for k, _ in RET], "start": "int", "states": {
        "int": {**no_block, "u-t": {"t": FACT_LINES[2]}, "arg-v": {"t": n}, "pt": {"t": "int"}, "sg": {"t": v},
                "say": {"t": "hands back an int"}, "out": {"t": fact["out"]},
                "note": {"t": f"factorial's port carries an int back to the call: factorial({n}) handed back {v}, "
                              "and printf printed it in place of the call."}},
        "double": {**no_block, "u-t": {"t": HALF_LINES[2]}, "arg-v": {"t": h_arg}, "pt": {"t": "double"},
                   "sg": {"t": h_out}, "say": {"t": "hands back a double"}, "out": {"t": half["out"]},
                   "note": {"t": f"half's port carries a double, but n / 2 ran first, in int: half({h_arg}) handed "
                                 f"back {h_out}. The .5 was gone before the port converted the result."}},
        "void": {"u-t": {"t": VOID_LINES[2]}, "u": {"c": "halt"}, "ag": {"c": "gone"}, "pb": {"c": "ghost"},
                 "sg-s": {"c": "ghost"}, "pt": {"t": "none"}, "say": {"t": "hands back nothing"},
                 "err": {"t": f"error: {refused}"},
                 "note": {"t": "print_banner has no output port, so there is nothing to put in r. gcc refuses the "
                               "program, and nothing runs."}},
    }}


def return_draw(runs: list) -> str:
    body = [group("ag", chest(8, 60, "arg", "", "input", w=56) + belt(64, 96, 86)), unit(96, 60, 216, 52, "u", ""),
            group("pb", belt(312, 340, 86) + sign(340, 68, 60, 36, "sg", "")),
            group("bk", block(314, 74, 24, 24)), txt(326, 50, "", "", "pt"), txt(204, 150, "", "", "say")]
    return svg(17 * T, 7 * T, "An input chest on a belt into a machine labelled with the function's header, "
               "and an output port to a sign, labelled with the return type", "".join(body))


RETURN_PLATE = Plate(
    "r07.return", "pick", "The return type is the machine's output port.",
    "Pick a function. Its return type is the port the result leaves by; <code>void</code> is a machine with no "
    "port.",
    "A port passes an item as it is. A C return converts the value to the return type, and the conversion happens "
    "after the body has worked it out: a fraction lost inside stays lost.",
    RET_PROOF, return_draw, return_states,
    lambda runs: el("p", "err", "", "err") + out_box() + el("p", "note", "", "note"))


# --- 4 · prototypes: the recipe card first ------------------------------------------------------------

SUM_LINES = ["#include <stdio.h>", "", "int sum(int a, int b);     /* prototype: names optional, types required */",
             "", "int main(void)", "{", '    printf("Sum = %d\\n", sum(4, 9));', "    return 0;", "}", "",
             "int sum(int a, int b)      /* definition, after the call */", "{", "    return a + b;", "}"]
NOPROTO_LINES = SUM_LINES[:2] + SUM_LINES[4:]
ABOVE_LINES = ["#include <stdio.h>", "", "int sum(int a, int b)", "{", "    return a + b;", "}", "", "int main(void)",
               "{", '    printf("Sum = %d\\n", sum(4, 9));', "    return 0;", "}"]
CARD_ROW, MAIN_ROW, DEF_ROW = "int sum(int a, int b);", "main: sum(4, 9)", "int sum(int a, int b) {...}"
PROTO = [("prototype first", SUM_LINES, [CARD_ROW, MAIN_ROW, DEF_ROW]),
         ("no prototype", NOPROTO_LINES, [None, MAIN_ROW, DEF_ROW]),
         ("defined first", ABOVE_LINES, [DEF_ROW, MAIN_ROW, None])]
PROTO_PROOF = Proof(tuple("\n".join(lines) for _, lines, _ in PROTO),
                    compile_error=(None, "implicit declaration of function 'sum'", None))


def proto_states(runs: list) -> dict:
    states = {}
    for (key, _, rows), run in zip(PROTO, runs):
        st: dict = {}
        for r, text in enumerate(rows):
            st[f"f{r}-t"] = {"t": text or ""}
            if text is None:
                st[f"f{r}"] = {"c": "ghost"}
        if "error" in run:
            refused = refusal(run)
            st.update({"f1": {"c": "halt"}, "al": {"c": "on"}, "gs": {"t": "refused"},
                       "err": {"t": f"error: {refused}"},
                       "note": {"t": "gcc reaches sum(4, 9) in main before anything has told it what sum is, and "
                                     "stops there. The definition further down comes too late."}})
        else:
            got = run["out"].strip()
            st.update({"gs": {"t": "built"}, "out": {"t": run["out"]}, "note": {"t": (
                "The card comes first, so at sum(4, 9) gcc already knows sum takes two ints and returns an "
                f"int. The machine itself can stand anywhere. The run printed {got}." if key == PROTO[0][0] else
                "No card is needed here: the whole machine stands above main, and its header tells gcc all that "
                f"a card would. The run printed {got}.")}})
        states[key] = st
    return {"order": [k for k, _, _ in PROTO], "start": PROTO[0][0], "states": states}


def proto_draw(runs: list) -> str:
    body = [unit(8, 24 + 52 * r, 272, 44, f"f{r}", "") for r in range(3)]
    body += [unit(300, 40, 100, 52, None, "gcc", funnel=True), lamp(350, 132, "al", cls="alarm"),
             txt(350, 180, "", "", "gs")]
    return svg(17 * T, 8 * T, "A file as three rows read from the top, holding the prototype, main and sum's "
               "definition in the picked order, and gcc's bots beside them with an alarm lamp", "".join(body))


PROTO_PLATE = Plate(
    "r07.proto", "pick", "The recipe card must be posted before the machine is used.",
    "Pick an order for the file. gcc's bots read it from the top, and at each call they must already know the "
    "function's recipe: from a prototype, or from the whole definition.",
    "Bots could look ahead for a machine placed further down. gcc does not: since gcc 14, a call to a name it has "
    "not seen yet is an error, even when the definition is a few lines below.",
    PROTO_PROOF, proto_draw, proto_states,
    lambda runs: el("p", "err", "", "err") + out_box() + el("p", "note", "", "note"))


# --- 5 · pass by value: copies go in ----------------------------------------------------------------

SWAP_LINES = ["#include <stdio.h>", "", "void interchange(int x, int y)", "{", "    int temp = x;", "    x = y;",
              "    y = temp;", '    printf("F: x = %d, y = %d\\n", x, y);', "}", "", "int main(void)", "{",
              "    int x = 10, y = 5;", "    interchange(x, y);", '    printf("M: x = %d, y = %d\\n", x, y);',
              "    return 0;", "}"]
SWAP = Proof("\n".join(SWAP_LINES), trace=True)
SWAP_CHESTS = [("main:x", "mx"), ("main:y", "my"), ("interchange:x", "fx"), ("interchange:y", "fy"),
               ("interchange:temp", "ft")]


def value_states(runs: list) -> dict:
    def notes(prev: dict | None, step: dict) -> dict:
        ran = prev and prev["line"]
        g = {name: val(step, name) for name, _ in SWAP_CHESTS}
        mx, my, fx, fy = g["main:x"], g["main:y"], g["interchange:x"], g["interchange:y"]
        st: dict = {}
        if "interchange" not in fns(step):
            st["cf"] = {"c": "ghost"}
        if prev is None:
            t = START_NOTE
        elif ran == 13:
            t = f"main built x = {mx} and y = {my}."
        elif ran == 14:
            st.update({"dx": {"c": "on"}, "dy": {"c": "on"}})
            t = (f"The call copies main's x and y into interchange's own x and y: new chests holding {fx} and {fy}, "
                 "built on top of main.")
        elif ran == 5:
            t = f"int temp = x; copied {g['interchange:temp']} into temp."
        elif ran == 6:
            t = f"x = y: interchange's x now holds {fx}. main's x still holds {mx}."
        elif ran == 7:
            t = f"y = temp: interchange's y now holds {fy}. Its two chests are swapped."
        elif ran == 8:
            t = f"printf printed interchange's x and y: {fx} and {fy}."
        elif ran == 9:
            t = (f"interchange returned, and its x, y and temp are torn down. main's x and y still hold {mx} and "
                 f"{my}: only the copies were swapped.")
        elif ran == 15:
            t = f"main printed its own x and y: {mx} and {my}."
        elif ran == 16:
            t = "return 0 ends main."
        else:
            t = "The program has ended."
        st["note"] = {"t": t}
        return st

    return frames(runs[0]["steps"], SWAP_CHESTS, {}, {}, notes)


def value_draw(runs: list) -> str:
    callee = (frame(4, 4, 400, 108, "interchange") + chest(48, 34, "fx", "", "int x", w=56)
              + chest(168, 34, "fy", "", "int y", w=56) + chest(288, 34, "ft", "", "int temp", w=56))
    body = [group("cf", callee), frame(4, 124, 400, 108, "main"),
            chest(48, 152, "mx", "", "int x", w=56), chest(168, 152, "my", "", "int y", w=56),
            dust([(48, 178), (40, 178), (40, 60), (48, 60)], "dx"),
            dust([(168, 178), (160, 178), (160, 60), (168, 60)], "dy")]
    return svg(17 * T, 10 * T, "interchange's machine, with chests x, y and temp, built on top of main's, with "
               "chests x and y, and a line from each of main's chests up to the one of the same name",
               "".join(body))


VALUE_PLATE = Plate(
    "r07.value", "frames", "Copies go in.",
    "Step through the lesson's interchange. The call builds interchange on top of main with chests of its own, "
    "and copies main's values into them; the swap works on those.",
    "Plates draw the call stack growing up, machine on machine. A real stack grows down in memory, and the "
    "callee's chests sit at lower addresses; the order of building and tearing down is the same.",
    SWAP, value_draw, value_states,
    lambda runs: (listing(SWAP_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} The two frames have chests with the same names, x and y: they are '
                    "four different variables. A dashed chest is not built yet, or torn down.</p>"))


# --- 6 · locals and lifetime: a chest per pass -------------------------------------------------------

LOC_LINES = ["for (int i = 0; i < 4; i++) {", "    int x = 0;          /* a new x, set to 0, every pass */",
             "    if (x == 2)", "        break;", '    printf("%d", x);',
             "    x++;                /* changes this pass's x, which is about to vanish */", "}", 'printf("\\n");']
LOC = Proof("\n".join(LOC_LINES), trace=True)


def locals_states(runs: list) -> dict:
    passes = 0

    def notes(prev: dict | None, step: dict) -> dict:
        nonlocal passes
        ran, now = prev and prev["line"], step["line"]
        i, x = val(step, "i"), val(step, "x")
        if prev is None:
            t = START_NOTE
        elif ran == 1 and now == 2 and val(prev, "i") is None:
            t = f"The start built i = {i}, and {i} < 4 is true: the first pass begins."
        elif ran == 1 and now == 2:
            t = f"i++ made i {i}, and {i} < 4 is true: a new pass begins."
        elif ran == 1:
            t = "i++, and then i < 4 failed: the loop is over, and i is torn down with it."
        elif ran == 2:
            passes += 1
            t = f"int x = 0; built a new x in the loop body, holding {x}." + (
                " The last pass's x was torn down at the brace: this is another chest." if passes > 1 else "")
        elif ran == 3:
            t = f"x == 2 is false: x is {x}, as it is at this line on every pass."
        elif ran == 5:
            t = f"printf printed {val(prev, 'x')}, with no space after it."
        elif ran == 6:
            t = ("x++ changed this pass's x, and the pass ends at the brace: x is torn down before any line reads "
                 "it. gdb never sees its new value.")
        else:
            t = f'printf("\\n") ended the line: {passes} passes, {passes} fresh chests, {step["out"].strip()}.'
        return {"note": {"t": t}}

    return frames(runs[0]["steps"], [("i", "ci"), ("x", "cx")], {}, {}, notes)


def locals_draw(runs: list) -> str:
    body = [chest(24, 60, "ci", "", "int i", w=56), frame(120, 8, 280, 128, "loop body"),
            chest(232, 48, "cx", "", "int x", w=56)]
    return svg(17 * T, 6 * T, "A chest i, and a frame for the loop body holding a chest x", "".join(body))


LOCALS_PLATE = Plate(
    "r07.locals", "frames", "A block's chests are torn down at its closing brace.",
    "Step through the lesson's loop. Every pass enters the body's block, builds x there, and tears it down at the "
    "closing brace; the next pass builds a new one.",
    "A torn-down chest is gone. A C local's bytes usually stay in memory after its block ends, but the name is "
    "gone, and nothing promises what the next chest built there will find.",
    LOC, locals_draw, locals_states,
    lambda runs: (listing(LOC_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} The header is on one line, as the lesson writes it, so i++ and the '
                    "check run as one step. A dashed chest is not built yet, or torn down.</p>"))


# --- 7 · globals and shadowing: the main bus ------------------------------------------------------------

GLOBAL_LINES = ["#include <stdio.h>", "", "int A;                     /* global, starts at 0 */", "",
                "void my_proc(void)", "{", "    A = 2;                 /* changes the one global A */", "}", "",
                "int main(void)", "{", '    printf("A = %d\\n", A);', "    A = 1;", "    my_proc();",
                '    printf("A = %d\\n", A);', "    return 0;", "}"]
SHADOW_LINES = (GLOBAL_LINES[:6] + ["    int A = 2;             /* a local A: the global is hidden here */",
                                    '    printf("my_proc: A = %d\\n", A);'] + GLOBAL_LINES[7:])
GLOBAL = [("global A", GLOBAL_LINES), ("local A in my_proc", SHADOW_LINES)]
GLOBAL_PROOF = Proof(tuple("\n".join(lines) for _, lines in GLOBAL))


def global_states(runs: list) -> dict:
    (g_key, _), (s_key, _) = GLOBAL
    g, s = runs
    g_first, g_last = re.findall(r"^A = (-?\d+)$", g["out"], re.M)
    s_first, s_last = re.findall(r"^A = (-?\d+)$", s["out"], re.M)
    local = re.search(r"^my_proc: A = (-?\d+)$", s["out"], re.M).group(1)
    return {"order": [g_key, s_key], "start": g_key, "states": {
        g_key: {"lg": {"c": "gone"}, "pt": {"t": "A = 2;"}, "dp": {"c": "on"}, "gA-v": {"t": g_last},
                "gA": {"c": "new"}, "out": {"t": g["out"]},
                "note": {"t": f"my_proc has no A of its own, so A there is the global: A = 2 changed the one chest "
                              f"on the main bus. main printed {g_first}, then {g_last}."}},
        s_key: {"pt": {"t": "int A = 2;"}, "lA-v": {"t": local}, "gA-v": {"t": s_last}, "out": {"t": s["out"]},
                "note": {"t": f"int A builds a chest inside my_proc, and there the name A means that chest: it "
                              f"printed {local}. The global was hidden, not touched: main printed {s_first}, then "
                              f"{s_last}."}},
    }}


def global_draw(runs: list) -> str:
    body = [chest(176, 8, "gA", "", "global A", w=56),
            dust([(102, 96), (102, 34), (176, 34)], on=True), dust([(306, 96), (306, 34), (232, 34)], "dp"),
            frame(8, 96, 188, 136, "main")]
    body += [txt(102, 142 + 26 * n, s) for n, s in enumerate(("print A", "A = 1;", "my_proc();", "print A"))]
    body += [frame(212, 96, 188, 136, "my_proc"), txt(306, 142, "", "", "pt"),
             group("lg", chest(278, 152, "lA", "", "local A", w=56))]
    return svg(17 * T, 10 * T, "A global chest A on the main bus, with lines down to two machines, main and "
               "my_proc; my_proc may hold a local chest A of its own", "".join(body))


GLOBAL_PLATE = Plate(
    "r07.global", "pick", "A global is a chest on the main bus.",
    "Pick what my_proc declares. A global chest is wired to every machine; a local chest with the same label "
    "hides it inside the one machine that builds it.",
    "A label on a chest is only a sign. A C name is resolved by scope: inside my_proc, A means the nearest "
    "declaration, and the global cannot be reached by that name there at all.",
    GLOBAL_PROOF, global_draw, global_states,
    lambda runs: out_box() + el("p", "note", "", "note"))


# --- 8 · static locals: a chest bolted to the floor ---------------------------------------------------

TICKET_LINES = ["#include <stdio.h>", "", "int next_ticket(void)", "{",
                "    static int n = 0;      /* initialised once, before the first call */", "    n++;",
                "    return n;", "}", "", "int main(void)", "{", "    int a = next_ticket();",
                "    int b = next_ticket();", "    int c = next_ticket();", '    printf("%d %d %d\\n", a, b, c);',
                "    return 0;", "}"]
PLAIN_LINES = (TICKET_LINES[:4] + ["    int n = 0;             /* an ordinary local: set to 0 on every call */"]
               + TICKET_LINES[5:])
TICKET = Proof(("\n".join(TICKET_LINES), "\n".join(PLAIN_LINES)), trace=True)
TICKET_INIT = re.search(r"static int n = (\d+);", TICKET_LINES[4]).group(1)   # the initialiser, as written
TICKET_WIRES = {(8, 12 + k): f"w{k}" for k in range(1, 4)}                     # each return, to a, b, c


def bolts(x: float, y: float, w: float, h: float) -> str:
    """Four bolts on brackets beside a chest's sides, clear of its name under it."""
    return "".join(f'<rect class="bolt" x="{bx:g}" y="{by:g}" width="8" height="8"/>'
                   for bx in (x - 10, x + w + 2) for by in (y + 6, y + h - 14))


def static_states(runs: list) -> dict:
    shown, calls, returns = TICKET_INIT, 0, 0

    def notes(prev: dict | None, step: dict) -> dict:
        nonlocal shown, calls, returns
        ran, now = prev and prev["line"], step["line"]
        n = val(step, "next_ticket:n")
        st: dict = {}
        if "next_ticket" not in fns(step):
            st["cf"] = {"c": "ghost"}
        if n is not None and n != shown:
            st["cn"] = {"c": "new"}
        shown = n if n is not None else shown
        st["cn-v"] = {"t": shown}
        if prev is None:
            t = (f"{START_NOTE} The static chest n already holds {TICKET_INIT}: it is built and set once, before "
                 "main starts.")
        elif now == 6 and ran in (12, 13, 14):
            calls += 1
            t = (f"main calls next_ticket, and its machine is built on top of main. n is not built with it: gdb "
                 f"reads {n}, the value set before main started." if calls == 1 else
                 f"Call {calls}: next_ticket is built again, but n is the same bolted chest, still holding {n}.")
        elif ran == 6:
            t = f"n++ made n {n}."
        elif ran == 7:
            t = f"return n hands {n} back to main."
        elif ran == 8:
            name = "abc"[returns]
            returns += 1
            t = (f"next_ticket returned and its machine is torn down. n stays bolted to the floor, holding {shown}; "
                 f"{name} got {val(step, 'main:' + name)}.")
        elif ran == 15:
            t = f"printf printed {step['out'].strip()}."
        elif ran == 16:
            t = "return 0 ends main."
        else:
            t = "The program has ended."
        st["note"] = {"t": t}
        return st

    chests = [(f"main:{c}", f"c{c}") for c in "abc"]
    return frames(runs[0]["steps"], chests, {6: "u", 7: "u"}, TICKET_WIRES, notes)


def static_draw(runs: list) -> str:
    body = [group("cf", frame(8, 8, 272, 92, "next_ticket") + unit(40, 40, 208, 44, "u", "n++; return n;")),
            chest(312, 28, "cn", TICKET_INIT, "static int n", w=72), bolts(312, 28, 72, 52),
            frame(8, 116, 392, 116, "main")]
    body += [chest(24 + 108 * k, 148, f"c{c}", "", f"int {c}", w=56) for k, c in enumerate("abc")]
    body += [dust([(52 + 108 * k, 100), (52 + 108 * k, 148)], f"w{k + 1}") for k in range(3)]
    return svg(17 * T, 10 * T, "next_ticket's machine on top of main's, a static chest n bolted to the floor beside "
               "it, and main's chests a, b and c with a line from next_ticket down to each", "".join(body))


STATIC_PLATE = Plate(
    "r07.static", "frames", "A static local is a chest bolted to the floor.",
    "Step through the lesson's next_ticket. The machine is built at each call and torn down at each return; its "
    "static chest n is never torn down, so it counts the calls.",
    "A bolted chest stands where everyone can see it. A static local lives as long as the program, but only its "
    "own function can use the name n: main cannot read it at all.",
    TICKET, static_draw, static_states,
    lambda runs: (listing(TICKET_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} gdb sees n only while next_ticket runs; between calls the chest shows '
                    "the value gdb read last. Without <code>static</code>, n is an ordinary local set to 0 on every "
                    f"call, and the same program printed <code>{runs[1]['out'].strip()}</code>.</p>"))


# --- 9 · passing arrays: a card, not the row -----------------------------------------------------------

DOUBLE_LINES = ["#include <stdio.h>", "", "void double_all(int a[], int n)", "{", "    for (int i = 0; i < n; i++)",
                "        a[i] *= 2;", "}", "", "int main(void)", "{", "    int v[] = {1, 2, 3, 4};",
                "    double_all(v, 4);", "    for (int i = 0; i < 4; i++)", '        printf("%d ", v[i]);',
                '    printf("\\n");', "    return 0;", "}"]
SIZEOF_LINES = ["#include <stdio.h>", "", "void show(int a[], int n)", "{",
                '    printf("inside: %zu, n = %d\\n", sizeof a, n);', "}", "", "int main(void)", "{",
                "    int v[] = {1, 2, 3, 4};", '    printf("main: %zu\\n", sizeof v);', "    show(v, 4);",
                "    return 0;", "}"]
ONE_LINES = ["#include <stdio.h>", "", "void double_one(int x)", "{", "    x *= 2;", "}", "", "int main(void)", "{",
             "    int v[] = {1, 2, 3, 4};", "    double_one(v[2]);", "    for (int i = 0; i < 4; i++)",
             '        printf("%d ", v[i]);', '    printf("\\n");', "    return 0;", "}"]
ARR = [("double_all(v, 4)", DOUBLE_LINES, "double_all"), ("sizeof inside", SIZEOF_LINES, "show"),
       ("double_one(v[2])", ONE_LINES, "double_one")]
ARR_PROOF = Proof(tuple("\n".join(lines) for _, lines, _ in ARR), trace=True)
V_X, V_DX = 24, 64       # main's chest v[k] at V_X + V_DX * k


def in_callee(run: dict, fn: str) -> list[dict]:
    """The recorded steps that run inside fn, called from main."""
    got = [s for s in run["steps"] if s["line"] is not None and fns(s)[:1] == [fn] and len(s["stack"]) == 2]
    if not got:
        raise ValueError(f"r07.arrays: the run never entered {fn}")
    return got


def card_stop(step: dict) -> str:
    """The stop on the callee's card: a's pointer, refused unless it names v's first stop."""
    callee, caller = step["stack"][0]["locals"], step["stack"][1]["locals"]
    s = stops({"v": caller["v"]["at"], "a": callee["a"]["p"]})
    if s["a"] != s["v"]:
        raise ValueError(f"r07.arrays: the card names {s['a']}, not v's first stop {s['v']}")
    return str(s["a"])


def arrays_states(runs: list) -> dict:
    (k_all, _, f_all), (k_size, _, f_size), (k_one, _, f_one) = ARR
    r_all, r_size, r_one = runs
    start = [str(v) for v in re.search(r"\{(.*)\}", DOUBLE_LINES[10]).group(1).split(", ")]

    def row(vals: list[str]) -> dict:
        st = {f"v{k}-v": {"t": v} for k, v in enumerate(vals)}
        st.update({f"v{k}": {"c": "new"} for k, v in enumerate(vals) if v != start[k]})
        return st

    def card_part(run: dict, fn: str) -> dict:
        last = in_callee(run, fn)[-1]
        return {"ca-v": {"t": card_stop(last)}, "cn-v": {"t": val(last, "n")}, "xg": {"c": "gone"}}

    outer = re.search(r"^main: (\d+)$", r_size["out"], re.M).group(1)
    inner = re.search(r"^inside: (\d+)", r_size["out"], re.M).group(1)
    one = in_callee(r_one, f_one)
    x0, x1 = val(one[0], "x"), val(one[-1], "x")
    return {"order": [k for k, _, _ in ARR], "start": k_all, "states": {
        k_all: {**row(r_all["out"].split()), **card_part(r_all, f_all), **warned(r_all), "fn": {"t": f_all},
                "dp": {"c": "on"}, "out": {"t": r_all["out"]},
                "note": {"t": "double_all gets a card holding v's first stop, not a copy of the row: its a[i] "
                              "reaches into main's own chests, so the changes stick. main printed "
                              f"{r_all['out'].strip()}."}},
        k_size: {**row(r_size["steps"][-1]["stack"][0]["locals"]["v"]["v"]), **card_part(r_size, f_size),
                 **warned(r_size), "fn": {"t": f_size}, "sa": {"t": f"sizeof a: {inner}"},
                 "sv": {"t": f"sizeof v: {outer}"}, "out": {"t": r_size["out"]},
                 "note": {"t": f"Inside show, a is a card, and sizeof a weighs the card: {inner} bytes. In main, "
                               f"sizeof v weighs the whole row: {outer} bytes. gcc warns about exactly this, so pass "
                               "the length."}},
        k_one: {**row(r_one["out"].split()), **warned(r_one), "fn": {"t": f_one}, "cg": {"c": "gone"},
                "cx-v": {"t": x1}, "dx": {"c": "on"}, "out": {"t": r_one["out"]},
                "note": {"t": f"v[2] is one int, passed by value as usual: double_one doubled its own copy, {x0} to "
                              f"{x1}, and main's row is untouched: {r_one['out'].strip()}."}},
    }}


def arrays_draw(runs: list) -> str:
    # Both frames first: a line from the callee to main's row runs over them, not under.
    # main's name sits right of centre: v[2]'s line to the copy rises at the centre.
    body = [frame(8, 8, 392, 116), frame(8, 136, 392, 112), txt(356, 158, "main", "boxname"),
            txt(204, 28, "", "boxname", "fn"),
            group("cg", card(24, 36, "ca", "", "int a[]") + chest(112, 44, "cn", "", "int n", w=56)
                  + dust([(84, 60), (96, 60), (96, 160), (52, 160), (52, 168)], "dp")),
            group("xg", chest(24, 44, "cx", "", "int x", w=56)
                  + dust([(180, 168), (180, 152), (96, 152), (96, 70), (80, 70)], "dx")),
            txt(300, 70, "", "", "sa"), txt(336, 200, "", "", "sv")]
    body += [chest(V_X + V_DX * k, 168, f"v{k}", "", f"v[{k}]", w=56) for k in range(4)]
    return svg(17 * T, 11 * T, "A called machine on top of main: it holds either a card naming the first stop of "
               "main's row v, or a chest with a copy of one element; main's four chests v[0] to v[3] below",
               "".join(body))


ARRAYS_PLATE = Plate(
    "r07.arrays", "pick", "A machine gets the row's stop, not the row.",
    "Pick a call. Passing <code>v</code> hands the machine a schedule card holding v's first stop, so it works "
    "on main's own chests. Passing <code>v[2]</code> hands it a copy of one item.",
    "Nothing on the card says how long the row is, and nothing checks it: the machine reaches as far as its own "
    "n tells it to. That is why the length travels as a second parameter.",
    ARR_PROOF, arrays_draw, arrays_states,
    lambda runs: gcc_line() + out_box() + el("p", "note", "", "note"))


# --- 10 · library functions, and gets ---------------------------------------------------------------------

LIB_LINES = ["// input: Hi!", "int c;", "while ((c = getchar()) != EOF && c != '\\n')", "    putchar(c + 1);",
             "putchar('\\n');"]
LIB_IN = "Hi!\n"
GETS_LINES = ["#include <stdio.h>", "", "int main(void)", "{", "    char name[8];", "    gets(name);",
              '    printf("%s\\n", name);', "    return 0;", "}"]
LIB = Proof(("\n".join(LIB_LINES), "\n".join(GETS_LINES)), stdin=(LIB_IN,),
            compile_error=(None, "implicit declaration of function 'gets'"))


def lib_draw(runs: list) -> str:
    keys = list(LIB_IN.strip())
    body = [cell(8 + 40 * i, 16, 36, 36, None, ch) for i, ch in enumerate(keys)]
    body += [belt(124, 156, 34), unit(156, 16, 108, 36, None, "getchar()"),
             dust([(210, 52), (210, 84)], on=True), txt(222, 73, "c", anchor="start"),
             unit(156, 84, 144, 36, None, "putchar(c + 1)"), belt(300, 324, 102),
             sign(324, 84, 76, 36, None, runs[0]["out"].strip()),
             txt(8, 179, "no size limit", "entry", anchor="start"), unit(156, 156, 108, 36, None, "gets(name)",
                                                                          cls="halt"),
             lamp(290, 174, s=24, on=True, cls="alarm"), txt(310, 179, "refused", anchor="start")]
    return svg(17 * T, 9 * T, "Keys H, i and ! on a belt into getchar, a line to putchar(c + 1), and a sign with "
               "the output; under them a halted gets machine and a lit alarm lamp", "".join(body))


def lib_readout(runs: list) -> str:
    refused = refusal(runs[1])
    return (listing(LIB_LINES) + out_box(None, runs[0]["out"]) + listing(GETS_LINES, prefix="G")
            + el("p", None, f"error: {refused}", "err")
            + '<p class="legend">getchar takes one key off the belt per call; putchar prints one character. gets '
              "would fill name with however many keys the line holds, so with -std=c11 gcc does not even know the "
              "name.</p>")


LIB_PLATE = Plate(
    "r07.lib", "static", "Library functions are machines someone else built.",
    "<code>getchar</code> takes one key off the keyboard belt and <code>putchar</code> prints one character. "
    "<code>gets</code> has no limit on how much it takes.",
    "A library machine comes with its recipe in a header, but the machine itself comes from the C library, which the "
    "linker joins to your program. And unlike a real machine, gets cannot refuse an overfull belt: C11 removed it instead.",
    LIB, lib_draw, None, lib_readout)


# --- 11 · building with functions: gcd of gcds -------------------------------------------------------------

GCD_LINES = ["#include <stdio.h>", "", "int gcd(int a, int b)", "{", "    while (b != 0) {", "        int t = a % b;",
             "        a = b;", "        b = t;", "    }", "    return a;", "}", "", "int main(void)", "{",
             "    int n1 = 10, n2 = 20, n3 = 55, n4 = 95;", '    printf("%d\\n", gcd(gcd(n1, n2), gcd(n3, n4)));',
             "    return 0;", "}"]
INNER_LINES = GCD_LINES[:15] + ['    printf("%d %d\\n", gcd(n1, n2), gcd(n3, n4));'] + GCD_LINES[16:]
GCD = Proof(("\n".join(GCD_LINES), "\n".join(INNER_LINES)))


def build_draw(runs: list) -> str:
    ns = re.findall(r"(n\d) = (\d+)", GCD_LINES[14])
    left, right = runs[1]["out"].split()
    body = [chest(24 + 96 * k, 8, None, v, name, w=56) for k, (name, v) in enumerate(ns)]
    # Each chest feeds its unit from the side, so no line crosses a chest's name.
    body += [dust([(80, 34), (92, 34), (92, 100)], on=True), dust([(120, 34), (108, 34), (108, 100)], on=True),
             dust([(272, 34), (284, 34), (284, 100)], on=True), dust([(312, 34), (300, 34), (300, 100)], on=True),
             unit(40, 100, 120, 36, None, "gcd(n1, n2)"), unit(232, 100, 120, 36, None, "gcd(n3, n4)"),
             dust([(140, 136), (140, 168)], on=True), txt(152, 158, left, anchor="start"),
             dust([(280, 136), (280, 168)], on=True), txt(268, 158, right, anchor="end"),
             unit(120, 168, 180, 36, None, f"gcd({left}, {right})"), belt(300, 320, 186),
             sign(320, 168, 80, 36, None, runs[0]["out"].strip())]
    return svg(17 * T, 9 * T, "Four chests n1 to n4 feeding two gcd machines in pairs, whose results feed a third "
               "gcd machine and a sign", "".join(body))


BUILD_PLATE = Plate(
    "r07.build", "static", "A program is a factory of small machines.",
    "A call is an expression, so one machine's output can go straight into another's input: two gcd machines "
    "feed a third.",
    "In a factory both inner machines run at once. In C each call runs to its end before the next starts, and C "
    "does not say which of gcd(n1, n2) and gcd(n3, n4) runs first.",
    GCD, build_draw, None,
    lambda runs: (listing(GCD_LINES) + out_box(None, runs[0]["out"])
                  + '<p class="legend">The chests hold the initialisers as written. The numbers on the two inner '
                    f"lines come from a second run that printed gcd(n1, n2) and gcd(n3, n4): "
                    f"<code>{runs[1]['out'].strip()}</code>.</p>"))


PLATES = [CALL_PLATE, DEFINE_PLATE, RETURN_PLATE, PROTO_PLATE, VALUE_PLATE, LOCALS_PLATE, GLOBAL_PLATE, STATIC_PLATE,
          ARRAYS_PLATE, LIB_PLATE, BUILD_PLATE]
