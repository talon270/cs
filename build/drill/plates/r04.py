"""
PLATES · r04 · decisions
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py).
"""

from __future__ import annotations

import re

from machines import (T, Plate, Proof, belt, block, cell, chest, dust, el, esc, first_warning, frame, group, lamp,
                      lever, lever_states, listing, out_box, sign, stateful, svg, torch, txt, unit)


def on(v: bool) -> dict:
    return {"c": "on" if v else ""}


# --- 1 and 2. if and if-else: one lever, read two ways -----------------------------------

# The lesson's if with braces and without, and its if-else, for both settings of
# the lever. said1 and said2 stand for the printf("Emergency\n") of each if.
GATE = Proof("""for (int c = 0; c < 2; c++) {
    int temp = c ? 104 : 96, said1 = 0, e1 = 0, said2 = 0, e2 = 0;
    if (temp > 100) {
        said1 = 1;
        e1 = 1;
    }
    if (temp > 100)
        said2 = 1;
        e2 = 1;
    int num = c ? 4 : 5, even = 0, odd = 0;
    if (num % 2 == 0)
        even = 1;
    else
        odd = 1;
    printf("%d %d %d %d %d %d %d %d %d %d\\n", temp, temp > 100, said1, e1, said2, e2, num, num % 2 == 0, even, odd);
}""")


def gate_state(line: str) -> dict:
    """Machines.fn.gate's state for one line of GATE's table. The page computes
    the same from the lever, and the verifier holds the two to each other."""
    temp, hot, said1, e1, said2, e2, num, is_even, even, odd = line.split()
    h, ev = hot == "1", is_even == "1"

    def printed(s: str, e: str) -> dict:
        return {"t": ("Emergency\n" if s == "1" else "") + f"emergency={e}\n"}

    return {"tv": {"t": f"temp = {temp}"}, "cl": on(h), "cr": on(h),
            "p1": on(h), "q1": on(not h), "a1": on(said1 == "1"), "b1": on(e1 == "1"), "o1": printed(said1, e1),
            "p2": on(h), "q2": on(not h), "a2": on(said2 == "1"), "b2": on(e2 == "1"), "o2": printed(said2, e2),
            "nv": {"t": f"num = {num}"}, "de": on(ev), "dt": on(ev), "tq": on(not ev), "dq": on(not ev),
            "le": on(even == "1"), "ln": on(odd == "1"), "L2": {"c": "now" if even == "1" else ""},
            "L4": {"c": "now" if odd == "1" else ""}, "out": {"t": f"{num} is {'even' if even == '1' else 'odd'}\n"}}


def gate_states(start: int):
    """The plate's first state: the lever at start, the line of the table for it."""
    def states(runs: list) -> dict:
        line = runs[0]["out"].splitlines()[start]
        return {"order": ["start"], "start": "start", "states": {"start": lever_states([start], gate_state(line))}}
    return states


IF_COLS = (60, 348)       # each machine's line: braces on the left, none on the right
IF_ROWS = [(180, 'printf("Emergency\\n");'), (242, "emergency = 1;")]   # each statement's lamp row


def if_draw(runs: list) -> str:
    L, R = IF_COLS
    body = [txt(L, 22, "with braces", "boxname"), txt(R, 22, "no braces", "boxname"), frame(30, 148, 60, 124),
            dust([(192, 63), (L, 63), (L, 88)], "cl"), dust([(216, 63), (R, 63), (R, 88)], "cr"),
            # Braces: both statements are in the block; the wire round it rejoins below both.
            dust([(L, 136), (L, 286)], "p1"), dust([(L - 24, 112), (16, 112), (16, 286), (L, 286)], "q1"),
            dust([(L, 286), (L, 306)], on=True),
            # No braces: the wire round rejoins between them, so the second statement is after the if.
            dust([(R, 136), (R, 211)], "p2"), dust([(R + 24, 112), (392, 112), (392, 211), (R, 211)], "q2"),
            dust([(R, 211), (R, 306)], on=True),
            unit(L - 24, 88, 48, 48, None, "if", cls="big"), unit(R - 24, 88, 48, 48, None, "if", cls="big")]
    for (y, stmt), (a, b) in zip(IF_ROWS, (("a1", "a2"), ("b1", "b2"))):
        body += [lamp(L, y, a, s=28), lamp(R, y, b, s=28), txt(204, y + 5, stmt)]
    body += [lever(204, 62, "v0", "temp > 100"), txt(204, 100, "temp > 100", "boxname"),
             txt(204, 122, "", "entry", "tv")]
    return svg(17 * T, 13 * T, "One lever, temp > 100, wired to two if gates. On the left, braces put both "
               "statements in the block; on the right only the first is in it", "".join(body))


def if_readout(runs: list) -> str:
    return (el("p", None, "With braces, it prints:", "legend") + out_box("o1")
            + el("p", None, "No braces, it prints:", "legend") + out_box("o2")
            + '<p class="legend">gcc -Wall on the second if: <i>{}</i> <span class="flag">{}</span></p>'.format(
                *map(esc, first_warning(runs[0]["warn"]))))


IF_PLATE = Plate(
    "r04.if", "levers", "if is a gate on the program line.",
    "Flip the lever. On, the signal runs into the block and lights what is in it; off, it takes the wire round "
    "the block. With braces both statements are in the block. Without, only the first is, and the second lights "
    "either way.",
    "A gate passes power for as long as its lever stays on. An if tests its condition once, when the program "
    "reaches it, and then runs its block once or not at all.",
    GATE, if_draw, gate_states(1), if_readout, fn="gate",
    # emergency = 1 without braces is after the if: it runs whatever the lever says.
    extra={"steady": ("b2",)})


IFELSE_LINES = ["if (num % 2 == 0)", '    printf("%d is even\\n", num);', "else", '    printf("%d is odd\\n", num);']


def ifelse_draw(runs: list) -> str:
    body = [txt(8, 30, "num % 2 == 0", "boxname", anchor="start"),
            dust([(60, 101), (120, 101), (120, 50), (284, 50)], "de"),
            dust([(120, 101), (120, 150), (164, 150)], "dt"), block(164, 138, 24, 24), torch(198, 150, "tq"),
            dust([(212, 150), (284, 150)], "dq"),
            lamp(300, 50, "le", s=28), txt(322, 55, "even", anchor="start"),
            lamp(300, 150, "ln", s=28), txt(322, 155, "odd", anchor="start"),
            txt(200, 72, "if", "boxname"), txt(250, 172, "else", "boxname"),
            lever(48, 100, "v0", "num % 2 == 0"), txt(8, 152, "", "entry", "nv", anchor="start")]
    return svg(17 * T, 8 * T, "A lever, num % 2 == 0, wired straight to the if lamp and through a block and a "
               "redstone torch to the else lamp", "".join(body))


IFELSE_PLATE = Plate(
    "r04.ifelse", "levers", "else is a torch: lit exactly when the lever is off.",
    "Flip the lever. The if lamp takes the lever's signal straight. The else lamp takes it through a torch, which "
    "is on only while its block is off. One lamp is lit, never both, never neither.",
    "A torch answers its block for as long as the lever stays set. An if-else tests the condition once, when the "
    "program reaches it, and runs one of its two statements once.",
    GATE, ifelse_draw, gate_states(0),
    lambda runs: listing(IFELSE_LINES) + out_box() + '<p class="legend">The highlighted line is the one that ran.</p>',
    fn="gate")


# --- 3. the else-if ladder: filter splitters in a row ----------------------------------------

LADDERS = [("right order", [(">= 90", "A"), (">= 80", "B"), (">= 70", "C"), ("else", "F")]),
           ("wrong order", [(">= 60", "D"), (">= 90", "A"), ("else", "F")])]
LADDER_XS = {4: [86, 164, 242, 320], 3: [86, 164, 320]}    # else stands last on both belts
LADDER_Y = (0, 140)
SCORES = ["95", "85", "72", "65", "40"]
LADDER = Proof("""int marks;
scanf("%d", &marks);
if (marks >= 90)
    printf("A ");
else if (marks >= 80)
    printf("B ");
else if (marks >= 70)
    printf("C ");
else
    printf("F ");
if (marks >= 60)
    printf("D\\n");
else if (marks >= 90)
    printf("A\\n");
else
    printf("F\\n");""", stdin=tuple(f"{m}\n" for m in SCORES))


def ladder_says(stations: list, hit: int) -> str:
    test, grade = stations[hit]
    missed = [t for t, _ in stations[:hit]]
    if not missed:
        return f"the first test, {test}, is true: {grade}"
    falses = missed[0] if len(missed) == 1 else ", ".join(missed[:-1]) + " and " + missed[-1]
    verb = "is" if len(missed) == 1 else "are"
    return f"{falses} {verb} false, " + (f"so else: {grade}" if test == "else" else f"then {test} is true: {grade}")


def ladder_states(runs: list) -> dict:
    states = {}
    for run in runs:
        m, got = run["stdin"].strip(), run["out"].split()
        st: dict = {"out": {"t": run["out"]}}
        says = []
        for r, ((name, stations), grade) in enumerate(zip(LADDERS, got)):
            hit = [g for _, g in stations].index(grade)      # each belt's grades differ
            st[f"m{r}"] = {"t": m}
            for i in range(len(stations)):
                if i == hit:
                    st[f"s{r}{i}"], st[f"d{r}{i}"], st[f"l{r}{i}"] = {"c": "on"}, {"c": "on"}, {"c": "on"}
                elif i > hit:                                # never reached: the item left the belt
                    st[f"s{r}{i}"], st[f"l{r}{i}"] = {"c": "ghost"}, {"c": "ghost"}
            says.append(f"{name.capitalize()}: {ladder_says(stations, hit)}.")
        st["note"] = {"t": f"marks = {m}. " + " ".join(says)}
        states[m] = st
    return {"order": SCORES, "start": "85", "states": states}


def ladder_draw(runs: list) -> str:
    body = []
    for r, (name, stations) in enumerate(LADDERS):
        y0 = LADDER_Y[r]
        xs = LADDER_XS[len(stations)]
        body += [txt(8, y0 + 18, name, "boxname", anchor="start"), sign(8, y0 + 28, 60, 36, f"m{r}", "")]
        # The belt runs between the splitters, not under them: a faded splitter would show it through.
        body += [belt(a, b, y0 + 46) for a, b in zip([68] + [x + 64 for x in xs], xs + [400])]
        for i, ((test, grade), x) in enumerate(zip(stations, xs)):
            cx = x + 32
            body += [dust([(cx, y0 + 64), (cx, y0 + 82)], f"d{r}{i}"), unit(x, y0 + 28, 64, 36, f"s{r}{i}", test),
                     lamp(cx, y0 + 96, f"l{r}{i}", s=28), txt(cx + 24, y0 + 102, grade, "digit", anchor="start")]
    return svg(17 * T, 11 * T, "Two belts of filter splitters. Each takes the score off the belt at the first "
               "filter it matches and lights that grade", "".join(body))


LADDER_PLATE = Plate(
    "r04.ladder", "pick", "An else-if ladder is a row of filter splitters.",
    "Pick a score. It rides each belt until a filter matches, and that filter takes it off the belt; the filters "
    "after it never see it. In the wrong order, A's lamp can never light: every score that is >= 90 is also "
    ">= 60.",
    "A splitter tests each item as it passes, and a factory sends a stream of them. An else-if ladder tests one "
    "value, once, top to bottom, and stops at the first true test.",
    LADDER, ladder_draw, ladder_states, lambda runs: el("p", "note", "", "note") + out_box(),
    # The wrong order's A is the lesson's point: no score reaches it.
    extra={"steady": ("l11",)})


# --- 4. the dangling else: which gate the else wire hangs on ---------------------------------

DANGLE = Proof("""int x;
scanf("%d", &x);
printf("as written:");
if (x >= 0)
    if (x <= 100)
        printf(" ABC");
else
    printf(" XYZ");
printf("\\nwith braces:");
if (x >= 0) {
    if (x <= 100)
        printf(" ABC");
} else
    printf(" XYZ");
printf("\\n");""", stdin=("-20\n", "50\n", "150\n"))
DANGLE_ROWS = ("as written", "with braces")
DANGLE_Y = (0, 136)
ELSE_ON = (2, 1)          # the gate each row's else hangs on: the inner if as written, the outer with braces
FALSE_X = {1: 128, 2: 240}


def dangle_states(runs: list) -> dict:
    states = {}
    for run in runs:
        x = int(run["stdin"])
        g1, g2 = x >= 0, x <= 100
        said = [line.split(":", 1)[1].strip() for line in run["out"].splitlines()]
        st: dict = {"out": {"t": run["out"]}}
        for r, hang in enumerate(ELSE_ON):
            # The row as drawn: ABC behind both gates, XYZ on the false side of the gate the else hangs on.
            want = "ABC" if g1 and g2 else "XYZ" if (not g1 if hang == 1 else g1 and not g2) else ""
            if said[r] != want:
                raise ValueError(f"x = {x}: the {DANGLE_ROWS[r]} row is wired to print {want!r}; C printed {said[r]!r}")
            st.update({f"x{r}": {"t": str(x)}, f"t1{r}": on(g1), f"t2{r}": on(g1 and g2), f"f1{r}": on(not g1),
                       f"f2{r}": on(g1 and not g2), f"a{r}": on(said[r] == "ABC"), f"z{r}": on(said[r] == "XYZ")})
            if not g1:
                st[f"g2{r}"] = {"c": "ghost"}
        tests = f"x >= 0 is {int(g1)} and x <= 100 is {int(g2)}" if g1 else "x >= 0 is 0, so x <= 100 never runs"
        rows = " ".join(f"{name.capitalize()}, it prints {said[r] or 'nothing'}." for r, name in enumerate(DANGLE_ROWS))
        st["note"] = {"t": f"x = {x}: {tests}. {rows}"}
        states[str(x)] = st
    return {"order": ["-20", "50", "150"], "start": "-20", "states": states}


def dangle_draw(runs: list) -> str:
    body = []
    for r, name in enumerate(DANGLE_ROWS):
        y0 = DANGLE_Y[r]
        body += [txt(8, y0 + 18, name, "boxname", anchor="start"), sign(8, y0 + 28, 56, 36, f"x{r}", ""),
                 dust([(64, y0 + 46), (88, y0 + 46)], on=True), dust([(168, y0 + 46), (192, y0 + 46)], f"t1{r}"),
                 dust([(288, y0 + 46), (318, y0 + 46)], f"t2{r}"),
                 lamp(334, y0 + 46, f"a{r}", s=28), txt(356, y0 + 51, "ABC", anchor="start")]
        for g, x in FALSE_X.items():
            if g == ELSE_ON[r]:     # the else: the false side runs down to XYZ
                body += [dust([(x, y0 + 64), (x, y0 + 90)], f"f{g}{r}"), lamp(x, y0 + 104, f"z{r}", s=28),
                         txt(x + 24, y0 + 109, "XYZ", anchor="start"), txt(x - 24, y0 + 82, "else", "boxname", anchor="end")]
            else:                   # no else on this gate: its false side stops at a stone block
                body += [dust([(x, y0 + 64), (x, y0 + 84)], f"f{g}{r}"), block(x - 12, y0 + 84, 24, 24)]
        body += [unit(88, y0 + 28, 80, 36, f"g1{r}", "x >= 0"), unit(192, y0 + 28, 96, 36, f"g2{r}", "x <= 100")]
    return svg(17 * T, 11 * T, "The deck's nested if twice: as written the else wire hangs on x <= 100, with "
               "braces it hangs on x >= 0", "".join(body))


DANGLE_PLATE = Plate(
    "r04.dangle", "pick", "The else wire hangs on the nearest gate.",
    "Pick x. Both machines have the same two gates; only the else wire differs. As written, it hangs on x <= 100, "
    "the nearest if; braces close that gate off, so it hangs on x >= 0. A false side with no else stops at a "
    "stone block.",
    "In a machine you can see which gate a wire is on. In C you cannot: the indentation says one thing, the "
    "compiler reads another, and only braces settle it.",
    DANGLE, dangle_draw, dangle_states, lambda runs: el("p", "note", "", "note") + out_box())


# --- 5. three traps that compile ----------------------------------------------------------

TRAPS = [("if (x = 5)", """int x = 3;
if (x = 5)
    printf("x is 5\\n");
printf("x = %d\\n", x);"""),
         ("if (...);", """int x = 0;
if (2 != 1 + 1);
    x = 5;
printf("%d\\n", x);"""),
         # clang refuses 0 < x < 10 outright (the lesson says so); the brackets are how C reads it, and
         # gcc's warning for them is the one that names the trap.
         ("0 < x < 10", """int x = 50;
if ((0 < x) < 10)
    printf("in range\\n");
else
    printf("out of range\\n");""")]
TRAPS_PROOF = Proof(tuple(code for _, code in TRAPS))
TRAP_Y = (0, 104, 208)


def traps_states(runs: list) -> dict:
    states = {}
    assign, semi, chain = runs
    x_after = re.search(r"x = (-?\d+)", assign["out"])
    if not x_after:
        raise ValueError(f"the x = 5 run printed no x: {assign['out']!r}")
    x_after = x_after.group(1)
    notes = [f"x held 3. = is an inserter: it puts 5 into x, and the if tests what went in. 5 is not 0, so the "
             f"branch runs, and x is now {x_after}. Every value but 0 would pass the same way.",
             f"The semicolon is the if's whole body: an empty statement. 2 != 1 + 1 is 0, so the if skips it, and "
             f"x = 5 comes after the if: it runs either way. x is {semi['out'].strip()}.",
             "0 < x gives 1, and the second gate tests 1 < 10, which holds whatever x is. Write the range as "
             "0 < x && x < 10."]
    lit = ["x is 5" in assign["out"], semi["out"].strip() == "5", "in range" in chain["out"]]
    for i, ((key, _), run) in enumerate(zip(TRAPS, runs)):
        st: dict = {f"r{j}": {"c": "ghost"} for j in range(3) if j != i}
        message, flag = first_warning(run["warn"])
        st.update({"out": {"t": run["out"]}, "wn": {"t": message}, "wf": {"t": flag},
                   "note": {"t": notes[i]}, f"l{i}": on(lit[i])})
        if i == 0:
            st["cx-v"] = {"t": x_after}
        if i == 1:
            st["q1"] = {"c": "on"}       # 2 != 1 + 1 is 0: the program goes round the empty statement
        states[key] = st
    return {"order": [k for k, _ in TRAPS], "start": TRAPS[0][0], "states": states}


def traps_draw(runs: list) -> str:
    y0, y1, y2 = TRAP_Y
    r0 = [txt(8, y0 + 18, "if (x = 5)", "boxname", anchor="start"),
          sign(8, y0 + 32, 40, 36, None, "5"), belt(48, 92, y0 + 50), txt(70, y0 + 78, "=", "boxname"),
          chest(92, y0 + 22, "cx", "", "int x", w=56, h=56),
          dust([(148, y0 + 50), (184, y0 + 50)], on=True), unit(184, y0 + 26, 48, 48, None, "if", cls="big"),
          dust([(232, y0 + 50), (300, y0 + 50)], on=True), lamp(316, y0 + 50, "l0", s=28),
          txt(338, y0 + 55, "x is 5", anchor="start")]
    r1 = [txt(8, y1 + 18, "if (2 != 1 + 1);", "boxname", anchor="start"),
          dust([(8, y1 + 50), (40, y1 + 50)], on=True), unit(40, y1 + 26, 48, 48, None, "if", cls="big"),
          # The path into the empty statement and out again: never lit, since 2 != 1 + 1 is 0. It stops
          # at the cell, so a faded row does not show the wire through the ";".
          dust([(88, y1 + 50), (112, y1 + 50)]), cell(112, y1 + 34, 28, 32, None, ";"), dust([(140, y1 + 50), (168, y1 + 50)]),
          dust([(64, y1 + 74), (64, y1 + 86), (168, y1 + 86), (168, y1 + 50)], "q1"),
          dust([(168, y1 + 50), (300, y1 + 50)], on=True), lamp(316, y1 + 50, "l1", s=28),
          txt(338, y1 + 55, "x = 5", anchor="start")]
    r2 = [txt(8, y2 + 18, "0 < x < 10, read as (0 < x) < 10", "boxname", anchor="start"),
          sign(8, y2 + 32, 80, 36, None, "50", label="x"), dust([(88, y2 + 50), (104, y2 + 50)], on=True),
          unit(104, y2 + 32, 72, 36, None, "0 < x"), dust([(176, y2 + 50), (192, y2 + 50)], on=True),
          cell(192, y2 + 34, 28, 32, None, "1"), dust([(220, y2 + 50), (236, y2 + 50)], on=True),
          unit(236, y2 + 32, 80, 36, None, "1 < 10"), dust([(316, y2 + 50), (334, y2 + 50)], on=True),
          lamp(350, y2 + 50, "l2", s=28), txt(350, y2 + 92, "in range")]
    return svg(17 * T, 13 * T, "Three machines: an inserter feeding an if, an if whose body is an empty slot, and "
               "two comparisons in a row", group("r0", "".join(r0)) + group("r1", "".join(r1)) + group("r2", "".join(r2)))


TRAPS_PLATE = Plate(
    "r04.traps", "pick", "Three machines that look right and are wired wrong.",
    "Pick a trap. Each compiles, runs, and gives an answer you did not mean; gcc -Wall warns about all three.",
    "These machines show the wiring C reads, not the program you meant to write. A compiler can warn; it cannot "
    "know what you meant.",
    TRAPS_PROOF, traps_draw, traps_states,
    lambda runs: ('<p class="legend">gcc -Wall: ' + el("i", "wn", "") + " " + el("span", "wf", "", "flag") + "</p>"
                  + out_box() + el("p", "note", "", "note")))


# --- 6. building conditions: the leap-year circuit ----------------------------------------------

LEAP_SRC = """#include <stdio.h>

static int ran[3];

static int test(int i, int v) {
    ran[i] = 1;
    return v;
}

int main(void) {
    int y;
    scanf("%d", &y);
    int leap = (test(0, y % 4 == 0) && test(1, y % 100 != 0)) || test(2, y % 400 == 0);
    printf("%d %d %d %d %d %d %d\\n", y % 4 == 0, y % 100 != 0, y % 400 == 0, ran[0], ran[1], ran[2], leap);
    return 0;
}"""
YEARS = ["1900", "2000", "2024", "2023"]
LEAP = Proof(LEAP_SRC, stdin=tuple(f"{y}\n" for y in YEARS))
LEAP_TESTS = [("y % 4 == 0", 90), ("y % 100 != 0", 142), ("y % 400 == 0", 214)]


def leap_states(runs: list) -> dict:
    states = {}
    for run in runs:
        y = run["stdin"].strip()
        a, b, c, ra, rb, rc, leap = run["out"].split()
        ab = a == "1" and rb == "1" and b == "1"
        if int(ab or (rc == "1" and c == "1")) != int(leap):
            raise ValueError(f"{y}: the gates as drawn give {int(ab or c == '1')}, C gave {leap}")
        st: dict = {"yr": {"t": y}, "wa": on(a == "1"), "wb": on(rb == "1" and b == "1"), "wn": on(ab),
                    "wc": on(rc == "1" and c == "1"), "wl": on(leap == "1"), "leap": on(leap == "1")}
        for i, (v, ran) in enumerate(((a, ra), (b, rb), (c, rc))):
            if ran == "1":
                st[f"o{i}"], st[f"l{i}"] = on(v == "1"), on(v == "1")
            else:                    # short-circuit: this test never ran
                st[f"t{i}"], st[f"l{i}"] = {"c": "ghost"}, {"c": "ghost"}
        both = (f"y % 4 == 0 is {a} and y % 100 != 0 is {b}, so && gives {int(ab)}" if rb == "1"
                else f"y % 4 == 0 is {a}, so && gives 0 without testing y % 100 != 0")
        last = f"|| tests y % 400 == 0: {c}" if rc == "1" else "|| needs no more: y % 400 == 0 never runs"
        st["note"] = {"t": f"{y}: {both}. {last}. {'A leap year.' if leap == '1' else 'Not a leap year.'}"}
        states[y] = st
    return {"order": YEARS, "start": "1900", "states": states}


def leap_draw(runs: list) -> str:
    body = [sign(8, 12, 128, 44, "yr", "", label="y ="),
            dust([(174, 90), (188, 90), (188, 108), (204, 108)], "wa"),
            dust([(174, 142), (188, 142), (188, 124), (204, 124)], "wb"),
            dust([(252, 116), (296, 116), (296, 144)], "wn"), dust([(174, 214), (296, 214), (296, 192)], "wc"),
            dust([(320, 168), (338, 168)], "wl")]
    for i, (test, cy) in enumerate(LEAP_TESTS):
        body += [dust([(136, cy), (146, cy)], f"o{i}"), unit(8, cy - 18, 128, 36, f"t{i}", test),
                 lamp(160, cy, f"l{i}", s=28)]
    body += [unit(204, 92, 48, 48, None, "&&", cls="big"), unit(272, 144, 48, 48, None, "||", cls="big"),
             lamp(356, 168, "leap", s=32), txt(356, 210, "leap year")]
    return svg(17 * T, 10 * T, "Three tests on the year feed an && gate and an || gate, which light the leap-year "
               "lamp", "".join(body))


LEAP_PLATE = Plate(
    "r04.leap", "pick", "A condition is a circuit of gates.",
    "Pick a year. The first two tests feed &&, whose answer and the third test feed ||. A faded test is one that "
    "never ran: && and || stop as soon as they know their answer, as in round 3.",
    "Every gate in a circuit is powered all the time. C stops evaluating the moment the answer is known, so a "
    "test after the deciding one does not run at all.",
    LEAP, leap_draw, leap_states, lambda runs: el("p", "note", "", "note"))


# --- 7. switch: a line you join part-way down --------------------------------------------------

# The lesson's fall-through cell, with n read in so that each pick is one run.
SWITCH = Proof("""int n;
scanf("%d", &n);
switch (n) {
case 1: printf("one ");
case 2: printf("two ");
case 3: printf("three ");
    break;
case 4: printf("four ");
}
printf("\\n");""", stdin=("1\n", "2\n", "3\n", "4\n", "5\n"))

WORDS = ["one", "two", "three", "four"]
BREAK_AFTER = 2          # index of the case whose printf is followed by break
SW_YS = [3 * T + 2 * T * i for i in range(4)]
FRAME_W = 4.5 * T  # holds "switch (n)", 90 units of 15-unit text
BUS = 8 * T        # far enough right of the frame that "break" fits between them
LAMP_X = 13 * T    # clear of the longest case label, "case 1:", 63 units from BUS + 20


def switch_states(runs: list) -> dict:
    states, labels = {}, {}
    for run in runs:
        n = run["stdin"].strip()
        said = run["out"].split()
        lit = [w in said for w in WORDS]
        st: dict = {"out": {"t": run["out"]}}
        if n.isdigit() and 1 <= int(n) <= 4:
            st[f"e{int(n) - 1}"] = {"c": "on"}
        for i, is_on in enumerate(lit):
            if is_on:
                st[f"b{i}"], st[f"L{i}"], st[f"w{i}"] = {"c": "on"}, {"c": "on"}, {"c": "said"}
        for i in range(BREAK_AFTER):
            if lit[i] and lit[i + 1]:
                st[f"s{i}"] = {"c": "on"}
        if lit[BREAK_AFTER]:
            st["s2"] = {"c": "on"}
        if not said:
            st["note"] = {"t": f"n = {n} matches no case, and there is no default: only the last newline prints."}
        else:
            first = WORDS.index(said[0]) + 1
            st["note"] = {"t": f"n = {n} enters at case {first} and runs down through {len(said)} "
                               f"case{'s' if len(said) > 1 else ''}"
                               + (" until the break." if lit[BREAK_AFTER] else " to the closing brace.")}
        states[n], labels[n] = st, f"n = {n}"
    return {"order": list(states), "start": "2", "labels": labels, "states": states}


def switch_draw(runs: list) -> str:
    w, h = 17 * T, 11 * T
    body = [frame(T // 2, T, FRAME_W, 9 * T, "switch (n)")]
    for i, word in enumerate(WORDS):
        y = SW_YS[i]
        body += [txt(T // 2 + FRAME_W / 2, y + 5, f"n == {i + 1}", "entry"),
                 dust([(T // 2 + FRAME_W, y), (BUS, y)], f"e{i}"),
                 txt(BUS + 20, y - 9, f"case {i + 1}:", "case", anchor="start"),
                 dust([(BUS, y), (LAMP_X - 16, y)], f"b{i}"),
                 lamp(LAMP_X, y, f"L{i}"),
                 txt(LAMP_X + 26, y + 5, word, "word", f"w{i}", anchor="start")]
    # The line between cases. After case 3 it meets a stone block: the break.
    body += [dust([(BUS, SW_YS[0]), (BUS, SW_YS[1])], "s0"), dust([(BUS, SW_YS[1]), (BUS, SW_YS[2])], "s1")]
    gap0, gap1 = SW_YS[2] + 12, SW_YS[3] - 12
    body += [dust([(BUS, SW_YS[2]), (BUS, gap0)], "s2"), block(BUS - 12, gap0, 24, gap1 - gap0),
             txt(BUS - 16, (gap0 + gap1) / 2 + 5, "break", "brk", anchor="end")]
    return svg(w, h, "A redstone line runs down past four case lamps; a stone block after case 3 is the break",
               "".join(body))


def switch_readout(runs: list) -> str:
    return el("p", "note", "", "note") + out_box()


SWITCH_PLATE = Plate(
    "r04.switch", "pick", "switch is a line you join part-way down.",
    "Pick n. The signal enters at the matching case and lights every lamp below it, until it meets the "
    "stone block.",
    "A real switch jumps straight to its case; no signal runs past the cases above it. The machine shows "
    "which statements run, and in what order, not how the CPU gets there.",
    SWITCH, switch_draw, switch_states, switch_readout)


# --- 8. the math library: an assembler, and a number line --------------------------------------

# (button, the function's name on the assembler, the argument it is given, the argument on the number line)
MATH = [("sqrt(10)", "sqrt", "10", None), ("pow(2, 10)", "pow", "2, 10", None), ("fabs(-2.5)", "fabs", "-2.5", -2.5),
        ("ceil(2.1)", "ceil", "2.1", 2.1), ("ceil(3.0)", "ceil", "3.0", 3.0), ("floor(3.0)", "floor", "3.0", 3.0),
        ("floor(-2.5)", "floor", "-2.5", -2.5), ("(int) -2.5", "(int)", "-2.5", -2.5)]
MATH_SRC = """#include <stdio.h>
#include <math.h>

int main(void) {
    printf("FMT\\n", EXPR);
    return 0;
}"""
MATH_PROOF = Proof(tuple(MATH_SRC.replace("FMT", "%d" if e.startswith("(int)") else "%.2f").replace("EXPR", e)
                         for e, *_ in MATH))
MATH_NOTES = {
    "sqrt(10)": "sqrt takes a double and gives a double: {r}.",
    "pow(2, 10)": "pow(2, 10) is 2 to the power 10. Both arguments are whole, and the result is still a double: {r}.",
    "fabs(-2.5)": "fabs gives the distance from 0: {r}.",
    "ceil(2.1)": "ceil goes up to the nearest whole number: {r}.",
    "ceil(3.0)": "3.0 is already whole, so ceil stays put: {r}. The deck's \"exceeds\" would give 4.",
    "floor(3.0)": "floor stays put too: {r}. A whole number does not move.",
    "floor(-2.5)": "floor goes down, and down from -2.5 is {r}.",
    "(int) -2.5": "A cast to int goes toward 0: {r}. floor(-2.5) went the other way, to {floor}.",
}
LINE_X0, LINE_STEP = 36, 48        # -3 at x = 36, one whole number every 48 units, 4 at 372


def line_x(v: float) -> float:
    return LINE_X0 + (v + 3) * LINE_STEP


def math_states(runs: list) -> dict:
    got = {key: run["out"].strip() for (key, *_), run in zip(MATH, runs)}
    states = {}
    for (key, name, arg, v), run in zip(MATH, runs):
        r = got[key]
        st: dict = {"ai": {"t": arg}, "fu-t": {"t": name}, "ro": {"t": r}, "out": {"t": run["out"]},
                    "note": {"t": MATH_NOTES[key].format(r=r, floor=got["floor(-2.5)"])}}
        if v is None:                # off the line's -3 to 4: the line fades and its marks go
            st["scl"], st["pa"], st["pr"] = {"c": "ghost"}, {"c": "gone"}, {"c": "gone"}
        else:
            st["pa"] = {"s": f"transform:translate({line_x(v) - line_x(0):g}px,0px)"}
            st["pr"] = {"s": f"transform:translate({line_x(float(r)) - line_x(0):g}px,0px)"}
        states[key] = st
    return {"order": [m[0] for m in MATH], "start": "ceil(3.0)", "states": states}


def math_draw(runs: list) -> str:
    pa, _ = stateful("pa", "ptr arg", style="transform:translate(0px,0px)")
    pr, _ = stateful("pr", "ptr", style="transform:translate(0px,0px)")
    x0 = line_x(0)
    scale = ('<line class="ruler" x1="24" y1="128" x2="384" y2="128"/>'
             + "".join(f'<line class="tick" x1="{line_x(v):g}" y1="120" x2="{line_x(v):g}" y2="136"/>'
                       + txt(line_x(v), 176, str(v), "entry") for v in range(-3, 5))
             + f'<g {pa}><polygon points="{x0 - 8:g},100 {x0 + 8:g},100 {x0:g},116"/></g>'
             + f'<g {pr}><polygon points="{x0 - 8:g},156 {x0 + 8:g},156 {x0:g},140"/></g>')
    body = [sign(8, 16, 96, 44, "ai", ""), belt(104, 136, 38), unit(136, 14, 128, 48, "fu", "", cls="big"),
            belt(264, 296, 38), sign(296, 16, 104, 44, "ro", ""), group("scl", scale)]
    return svg(17 * T, 8 * T, "An assembler set to a math function, its argument going in and its result coming "
               "out, over a number line from -3 to 4", "".join(body))


MATH_PLATE = Plate(
    "r04.math", "pick", "Each math function is an assembler with one recipe.",
    "Pick a call. A double goes in and a double comes out. On the number line the upper mark is the argument "
    "and the lower mark the result: ceil moves up, floor moves down, a cast moves toward 0.",
    "An assembler gives an exact product. A double is not exact: sqrt(10) is the double nearest the true root, "
    "and printf shows it to the 2 places it was asked for.",
    MATH_PROOF, math_draw, math_states, lambda runs: out_box() + el("p", "note", "", "note"))


PLATES = [IF_PLATE, IFELSE_PLATE, LADDER_PLATE, DANGLE_PLATE, TRAPS_PLATE, LEAP_PLATE, SWITCH_PLATE, MATH_PLATE]
