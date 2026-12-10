"""
PLATES · r05 · loops
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py).
A loop is a clock with a counter: a ring of wire the run goes round, one pass
per pulse. Seven plates step through a gdb recording. Where a plate shows the
start, the check and the step of a for apart, its header is split over three
lines, because gdb stops once per line: on one line all three run in one step.
"""

from __future__ import annotations

from machines import (START_NOTE, T, Plate, Proof, belt, block, cell, chest, dust, el, first_warning, group, lamp,
                      listing, out_box, run_frames, sign, svg, txt, unit)


def machine(parts: list, wires: dict) -> str:
    """A loop's machine: its wires, then its parts on top. A part is (key, x, y,
    w, h, label, the lines it runs); a wire is {(line that ran, line next):
    (key, points)}."""
    return ("".join(dust(pts, key) for key, pts in wires.values())
            + "".join(unit(x, y, w, h, key, label) for key, x, y, w, h, label, _ in parts))


def stations(parts: list) -> dict[int, str]:
    return {line: key for key, *_, lines in parts for line in lines}


def wire_keys(wires: dict) -> dict:
    return {move: key for move, (key, _) in wires.items()}


def check_runs(steps: list, check: int, body: int) -> list[bool]:
    """Each run of a check's line, in order: True when the body ran next."""
    return [b["line"] == body for a, b in zip(steps, steps[1:]) if a["line"] == check]


def loop_readout(lines: list[str], legend: str, extra: str = "") -> str:
    return (listing(lines) + extra + el("p", "note", "", "note") + out_box()
            + f'<p class="legend">{legend}</p>')


NEXT = "The highlighted line runs next, and its part of the machine is outlined."


# --- 1. for: a clock with a counter ------------------------------------------------------

FOR_LINES = ["for (int i = 1;", "     i <= 5;", "     i++)", '    printf("%d ", i);', 'printf("\\n");']
FOR = Proof("\n".join(FOR_LINES), trace=True)
FOR_PARTS = [("s1", 8, 20, 104, 40, "int i = 1", (1,)), ("s2", 152, 20, 96, 40, "i <= 5", (2,)),
             ("s4", 296, 20, 104, 40, "printf", (4,)), ("s3", 296, 116, 104, 40, "i++", (3,)),
             ("s5", 112, 188, 128, 40, 'printf("\\n")', (5,))]
FOR_WIRES = {(1, 2): ("w12", [(112, 40), (152, 40)]), (2, 4): ("w24", [(248, 40), (296, 40)]),
             (4, 3): ("w43", [(348, 60), (348, 116)]), (3, 2): ("w32", [(296, 136), (216, 136), (216, 60)]),
             (2, 5): ("w25", [(176, 60), (176, 188)])}


def for_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    checks, bodies = sum(s["line"] == 2 for s in steps), sum(s["line"] == 4 for s in steps)

    def say(ran: int | None, now: int | None, before: dict, after: dict) -> dict:
        i = after.get("i")
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"The start ran: it built the counter i and set it to {i}. It never runs again."
        elif ran == 2 and now == 4:
            t = f"The check {i} <= 5 is true, so the pulse goes on to the body."
        elif ran == 2:
            t = (f"The check {before['i']} <= 5 is false, so the loop ends. i was declared in the for, so it "
                 "is gone now.")
        elif ran == 4:
            t = f"The body ran: printf printed {i}."
        elif ran == 3:
            t = f"The step ran: i++ moved the counter to {i}. The pulse goes back round to the check."
        else:
            t = f"printf(\"\\n\") ended the line. The body ran {bodies} times; the check ran {checks} times."
        return {"note": {"t": t}}

    return run_frames(steps, [("i", "ci")], stations(FOR_PARTS), wire_keys(FOR_WIRES), say)


def for_draw(runs: list) -> str:
    body = [machine(FOR_PARTS, FOR_WIRES), txt(272, 29, "true"), txt(184, 172, "false", anchor="start"),
            chest(28, 88, "ci", "", "int i", w=64, h=56)]
    return svg(17 * T, 10 * T, "A clock ring: the start feeds the check, the check feeds the body, the body the step, "
               "and the step goes back to the check; the counter i is a chest", "".join(body))


FOR_PLATE = Plate(
    "r05.for", "frames", "A for loop is a clock with a counter.",
    "Step through the lesson's loop. The start runs once; then each pulse goes round the ring: check, body, step, "
    "and back to the check.",
    "A clock pulses for ever. A for loop runs its check before every pass and stops the first time the check is "
    "false, and the counter is an ordinary variable that the step changes.",
    FOR, for_draw, for_states,
    lambda runs: loop_readout(FOR_LINES, NEXT + " The header is split over three lines so that the start, the check "
                                                "and the step each have a line of their own."))


# --- 2. tracing a loop: one row per pulse ---------------------------------------------------

FACT_LINES = ["int n, fact = 1;", "for (n = 1;", "     n <= 5;", "     n++)", "    fact = fact * n;",
              'printf("Factorial of 5 is %d, and n ended at %d\\n", fact, n);']
FACT = Proof("\n".join(FACT_LINES), trace=True)
FACT_LAMP_X, FACT_LAMP_DX = 224, 32       # the first check's lamp, and the step to the next


def fact_tested(steps: list) -> list[str]:
    """n at each run of the check, as gdb read it."""
    return [s["stack"][0]["locals"]["n"]["v"] for s in steps if s["line"] == 3]


def fact_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    passed = check_runs(steps, 3, 5)
    rows: dict[str, str] = {}
    done = 0      # checks run so far

    def say(ran: int | None, now: int | None, before: dict, after: dict) -> dict:
        nonlocal done
        new: set[str] = set()
        n, fact = after.get("n"), after.get("fact")
        if ran == 3:
            done += 1
            ok = passed[done - 1]
            rows[f"p{done}"] = str(done) if ok else "\u2014"
            rows[f"t{done}"] = f"{n} \u2264 5 \u2713" if ok else f"{n} \u2264 5 \u2717, stop"
            new |= {f"p{done}", f"t{done}"}
            if not ok:
                rows[f"f{done}"] = fact
                new.add(f"f{done}")
        if ran == 5:
            rows[f"f{done}"] = fact
            new.add(f"f{done}")
        st: dict = {k: {"t": v, **({"c": "new"} if k in new else {})} for k, v in rows.items()}
        for r, ok in enumerate(passed, 1):
            if r > done:
                st[f"g{r}"] = {"c": "ghost"}
            elif ok:
                st[f"l{r}"] = {"c": "on"}
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"fact holds {fact}. n holds leftover bits, shown as {n}: the start has not run."
        elif ran == 2:
            t = f"The start set n to {n}. It runs once."
        elif ran == 3 and passed[done - 1]:
            t = f"Check {done}: {n} <= 5 is true. Row {done} gets its test, and the body runs."
        elif ran == 3:
            t = (f"Check {done}: {n} <= 5 is false. This last row is the one people forget: the body does not "
                 f"run, and n stays at {n}.")
        elif ran == 5:
            t = f"The body ran: fact = fact * n made fact {fact}. Row {done} is complete."
        elif ran == 4:
            t = f"The step moved n to {n}."
        else:
            t = f"printf printed fact and n. n ended at {n}, one step past the last value the body used."
        st["note"] = {"t": t}
        return st

    return run_frames(steps, [("n", "cn"), ("fact", "cf")], {3: "s3"}, {}, say)


def fact_draw(runs: list) -> str:
    steps = runs[0]["steps"]
    body = [chest(16, 12, "cn", "", "int n", w=72, h=56), chest(104, 12, "cf", "", "int fact", w=88, h=56),
            unit(232, 8, 96, 36, "s3", "n <= 5")]
    for r, (n, ok) in enumerate(zip(fact_tested(steps), check_runs(steps, 3, 5)), 1):
        x = FACT_LAMP_X + FACT_LAMP_DX * (r - 1)
        # The check that ends the loop never lights its lamp: only its group changes (steady, below).
        body.append(group(f"g{r}", lamp(x, 72, f"l{r}" if ok else "lend", s=24, rays=False) + txt(x, 104, n)))
    return svg(17 * T, 5 * T, "Chests n and fact, the check n <= 5, and one lamp for each time the check runs",
               "".join(body))


def fact_table(runs: list) -> str:
    rows = "".join(f"<tr><td>{el('span', f'p{r}', '')}</td><td>{el('span', f't{r}', '')}</td>"
                   f"<td>{el('span', f'f{r}', '')}</td></tr>"
                   for r in range(1, len(fact_tested(runs[0]["steps"])) + 1))
    return f"<table><tr><th>Pass</th><th>n (test)</th><th>fact after body</th></tr>{rows}</table>"


TRACE_PLATE = Plate(
    "r05.trace", "frames", "Each pulse writes one row of the trace table.",
    "Step through the lesson's factorial loop. Every check lights a lamp and starts a row; the body finishes it.",
    "The table is yours, not the machine's: the program keeps no record of its passes. Filling it in by hand, "
    "in the order the lines run, is how you predict what a loop prints.",
    FACT, fact_draw, fact_states,
    lambda runs: loop_readout(FACT_LINES, "The highlighted line runs next. Each check lights one lamp, labelled "
                                          "with the n it tested; a lamp stays dark when its test failed.",
                              fact_table(runs)),
    extra={"steady": ("lend",)})


# --- 3. while: a gated clock -------------------------------------------------------------------

WHILE_LINES = ["int n = 573254, sum = 0;", "while (n != 0) {", "    sum = sum + n % 10;     /* last digit */",
               "    n = n / 10;             /* drop it */", "}", 'printf("%d\\n", sum);']
WHILE = Proof("\n".join(WHILE_LINES), trace=True)
WHILE_PARTS = [("s2", 16, 20, 96, 40, "n != 0", (2,)), ("s3", 176, 20, 176, 40, "sum = sum + n % 10", (3,)),
               ("s4", 176, 92, 176, 40, "n = n / 10", (4,)), ("s6", 8, 196, 96, 40, "printf", (6,))]
WHILE_WIRES = {(2, 3): ("w23", [(112, 40), (176, 40)]), (3, 4): ("w34", [(264, 60), (264, 92)]),
               (4, 2): ("w42", [(176, 112), (64, 112), (64, 60)]), (2, 6): ("w26", [(32, 60), (32, 196)])}


def while_states(runs: list) -> dict:
    def say(ran: int | None, now: int | None, before: dict, after: dict) -> dict:
        n, s = after.get("n"), after.get("sum")
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"Chest n holds {n} and chest sum holds {s}."
        elif ran == 2 and now == 3:
            t = f"The gate checks n != 0: {n} is not 0, so the gate is open and the clock pulses."
        elif ran == 2:
            t = "The gate checks n != 0: n is 0, so the gate shuts and the clock stops."
        elif ran == 3:
            t = f"sum took the last digit of n: sum is now {s}."
        elif ran == 4:
            t = f"n = n / 10 dropped that digit: n is now {n}. The pulse goes back to the gate."
        else:
            t = f"printf printed the sum of the digits, {s}."
        return {"note": {"t": t}}

    return run_frames(runs[0]["steps"], [("n", "cn"), ("sum", "cs")], stations(WHILE_PARTS), wire_keys(WHILE_WIRES),
                      say)


def while_draw(runs: list) -> str:
    body = [machine(WHILE_PARTS, WHILE_WIRES), txt(144, 30, "true"), txt(40, 160, "false", anchor="start"),
            chest(168, 168, "cn", "", "int n", w=104, h=56), chest(296, 168, "cs", "", "int sum", w=96, h=56)]
    return svg(17 * T, 11 * T, "A gate, n != 0, in front of a ring through two machines: one adds the last digit to "
               "sum, the other drops it from n", "".join(body))


WHILE_PLATE = Plate(
    "r05.while", "frames", "while is a gated clock.",
    "Step through the lesson's digit sum. The clock pulses only while the gate is open, and nothing says in "
    "advance how many pulses that takes.",
    "The gate is checked only when the pulse comes round to it. Change n in the middle of the body and nothing "
    "happens until the next check.",
    WHILE, while_draw, while_states, lambda runs: loop_readout(WHILE_LINES, NEXT))


# --- 4. do-while: the body stands before the gate ----------------------------------------------

DO_LINES = ["int i = 10;", "while (i < 5) {", '    printf("while %d\\n", i);', "    i++;", "}", "do {",
            '    printf("do %d\\n", i);', "    i++;", "} while (i < 5);", 'printf("i = %d\\n", i);']
DO = Proof("\n".join(DO_LINES), trace=True)
DO_PARTS = [("ga", 40, 32, 88, 40, "i < 5", (2,)), ("ba", 176, 32, 112, 40, "body", (3, 4)),
            ("bb", 16, 152, 112, 40, "body", (7, 8)), ("gb", 160, 152, 88, 40, "i < 5", (9,)),
            ("af", 304, 152, 96, 40, "printf", (10,))]
DO_WIRES = {(1, 2): ("w1", [(8, 52), (40, 52)]), (2, 3): ("wat", [(128, 52), (176, 52)]),
            (4, 2): ("war", [(232, 72), (232, 88), (84, 88), (84, 72)]), (2, 7): ("wax", [(56, 72), (56, 152)]),
            (8, 9): ("wb1", [(128, 172), (160, 172)]), (9, 7): ("wbr", [(204, 192), (204, 208), (72, 208), (72, 192)]),
            (9, 10): ("wbx", [(248, 172), (304, 172)])}


def do_states(runs: list) -> dict:
    def say(ran: int | None, now: int | None, before: dict, after: dict) -> dict:
        i = after.get("i")
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"i holds {i}. The while loop's gate stands first: it checks i < 5 before its body can run."
        elif ran == 2:
            t = f"{i} < 5 is false, so the while body never runs. The run goes on to the do-while."
        elif ran == 7:
            t = f"The do-while body runs first, with no check in front of it: printf printed do {i}."
        elif ran == 8:
            t = f"i++ made i {i}. Only now does the gate check i < 5."
        elif ran == 9 and now == 7:
            t = f"{i} < 5 is true, so the pulse goes round to the body again."
        elif ran == 9:
            t = f"{i} < 5 is false, so the do-while ends. Its body ran once."
        else:
            t = f"printf printed i: {i}."
        return {"note": {"t": t}}

    return run_frames(runs[0]["steps"], [("i", "ci")], stations(DO_PARTS), wire_keys(DO_WIRES), say)


def do_draw(runs: list) -> str:
    body = [txt(8, 20, "while: gate first", "boxname", anchor="start"),
            txt(72, 140, "do-while: body first", "boxname", anchor="start"),
            machine(DO_PARTS, DO_WIRES), txt(152, 42, "true"), txt(64, 112, "false", anchor="start"),
            txt(138, 226, "true"), txt(276, 162, "false"), chest(320, 28, "ci", "", "int i", w=72, h=56)]
    return svg(17 * T, 10 * T, "Two loops with the same check, i < 5: a while, whose gate stands before its body, and "
               "a do-while, whose body stands before its gate", "".join(body))


DO_PLATE = Plate(
    "r05.dowhile", "frames", "A do-while puts the body in front of the gate.",
    "Step through a while and a do-while with the same check, i < 5, and i = 10. The while's gate refuses at "
    "once; the do-while's body has already run when its gate refuses.",
    "Both loops test the same condition the same way. The only difference is where the test stands: a do-while "
    "has no check before its first pass.",
    DO, do_draw, do_states, lambda runs: loop_readout(DO_LINES, NEXT))


# --- 5. break and continue: a stone block, and a skipped pulse ----------------------------------

JUMP_LINES = ["for (int i = 1;", "     i <= 6;", "     i++) {", "    if (i == 2) continue;", "    if (i == 5) break;",
              '    printf("%d ", i);', "}", 'printf("\\n");']
JUMP = Proof("\n".join(JUMP_LINES), trace=True)
JUMP_PARTS = [("s1", 8, 16, 96, 40, "int i = 1", (1,)), ("s2", 8, 88, 96, 40, "i <= 6", (2,)),
              ("s3", 8, 224, 96, 56, "i++", (3,)), ("s4", 152, 88, 96, 40, "i == 2", (4,)),
              ("s5", 152, 160, 96, 40, "i == 5", (5,)), ("s6", 152, 244, 96, 40, "printf", (6,)),
              ("s8", 280, 232, 120, 40, 'printf("\\n")', (8,))]
JUMP_WIRES = {(1, 2): ("w12", [(56, 56), (56, 88)]), (2, 4): ("w24", [(104, 108), (152, 108)]),
              (4, 5): ("w45", [(200, 128), (200, 160)]), (5, 6): ("w56", [(200, 200), (200, 244)]),
              (6, 3): ("w63", [(152, 264), (104, 264)]), (3, 2): ("w32", [(20, 224), (20, 128)]),
              # continue: from the first if straight to the step, round the rest of the body
              (4, 3): ("w43", [(164, 128), (164, 144), (128, 144), (128, 236), (104, 236)]),
              # break: from the second if out of the loop
              (5, 8): ("w58", [(248, 180), (336, 180), (336, 232)]),
              (2, 8): ("w28", [(88, 88), (88, 72), (376, 72), (376, 232)])}


def jump_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    by_check = any(a["line"] == 2 and b["line"] == 8 for a, b in zip(steps, steps[1:]))
    broke = False

    def say(ran: int | None, now: int | None, before: dict, after: dict) -> dict:
        nonlocal broke
        i = after.get("i", before.get("i"))
        st: dict = {}
        if ran == 5 and now == 8:
            broke = True
        if not broke:
            st["bk"] = {"c": "gone"}
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"The start built the counter i and set it to {i}."
        elif ran == 2 and now == 4:
            t = f"The check {i} <= 6 is true, so the pulse goes into the body."
        elif ran == 2:
            t = f"The check {i} <= 6 is false, so the loop ends."
        elif ran == 4 and now == 3:
            st.update({"s5": {"c": "ghost"}, "s6": {"c": "ghost"}})
            t = f"{i} == 2 is true: continue skips the rest of this pass. The step still runs."
        elif ran == 4:
            t = f"{i} == 2 is false: no skip."
        elif ran == 5 and now == 8:
            t = (f"{i} == 5 is true: break drops a stone block on the ring. The clock stops, and the run goes on "
                 "after the loop.")
        elif ran == 5:
            t = f"{i} == 5 is false: no stop."
        elif ran == 6:
            t = f"printf printed {i}."
        elif ran == 3:
            t = f"The step moved i to {i}."
        else:
            t = ('printf("\\n") ended the line. ' + ("The check ended the loop." if by_check else
                                                     "The check never failed: break ended the loop."))
        st["note"] = {"t": t}
        return st

    return run_frames(steps, [("i", "ci")], stations(JUMP_PARTS), wire_keys(JUMP_WIRES), say)


def jump_draw(runs: list) -> str:
    body = [machine(JUMP_PARTS, JUMP_WIRES), txt(116, 190, "continue", anchor="end"), txt(292, 198, "break"),
            txt(248, 60, "false"), group("bk", block(8, 164, 24, 24)), chest(288, 88, "ci", "", "int i", w=64, h=52)]
    return svg(17 * T, 13 * T, "A clock ring whose body is two ifs and a printf: the first if can send the pulse "
               "straight to the step, the second can send it out of the loop", "".join(body))


JUMP_PLATE = Plate(
    "r05.jumps", "frames", "break is a stone block; continue skips a pulse.",
    "Step through a loop with both. continue sends the pulse straight to the step; break drops a block on the "
    "ring, and the clock stops for good.",
    "A block stops one line. break leaves only the innermost loop or switch it stands in; a loop round this one "
    "would go on.",
    JUMP, jump_draw, jump_states,
    lambda runs: loop_readout(JUMP_LINES, NEXT + " A faded machine is skipped on this pass; a faded chest "
                                                 "no longer exists."))


# --- 6. nested loops: a slow clock drives a fast one ---------------------------------------------

NEST_LINES = ["for (int i = 1; i <= 2; i++) {", "    for (int j = 1; j <= 3; j++)", '        printf("%d%d ", i, j);',
              "}", 'printf("\\n");']
NEST = Proof("\n".join(NEST_LINES), trace=True)
NEST_PARTS = [("so", 8, 28, 120, 40, "i <= 2", (1,)), ("fa", 160, 28, 120, 40, "j <= 3", (2,)),
              ("bd", 160, 100, 120, 40, "printf", (3,)), ("af", 8, 184, 120, 40, 'printf("\\n")', (5,))]
NEST_WIRES = {(1, 2): ("wsf", [(128, 48), (160, 48)]), (2, 3): ("wfb", [(220, 68), (220, 100)]),
              (3, 2): ("wbf", [(280, 120), (300, 120), (300, 48), (280, 48)]),
              (2, 1): ("wfs", [(176, 68), (176, 86), (68, 86), (68, 68)]), (1, 5): ("wsa", [(24, 68), (24, 184)])}
# The lamp grid: x of each j, y of each i. Columns 64 apart, so "j = 1" and "j = 2" read as two labels.
NEST_COLS, NEST_ROWS = (236, 300, 364), (184, 216)


def nest_pairs(steps: list) -> list[tuple[str, str]]:
    """(i, j) at each run of the body, as gdb read them."""
    return [(s["stack"][0]["locals"]["i"]["v"], s["stack"][0]["locals"]["j"]["v"]) for s in steps if s["line"] == 3]


def nest_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    pairs = nest_pairs(steps)
    rows = list(dict.fromkeys(i for i, _ in pairs))
    cols = list(dict.fromkeys(j for _, j in pairs))
    slow = sum(a["line"] == 1 and b["line"] == 2 for a, b in zip(steps, steps[1:]))
    lit: list[str] = []

    def say(ran: int | None, now: int | None, before: dict, after: dict) -> dict:
        i, j = after.get("i"), after.get("j")
        if ran == 3:
            lit.append(f"m{rows.index(i)}{cols.index(j)}")
        st: dict = {k: {"c": "on"} for k in lit}
        if ran is None:
            t = START_NOTE
        elif ran == 1 and now == 2:
            t = (f"The slow clock starts: i = {i}, and {i} <= 2 is true." if "i" not in before else
                 f"The slow clock ticks: i++ made i {i}, and {i} <= 2 is true.")
        elif ran == 1:
            t = "i++, and then i <= 2 failed: the slow clock stops too."
        elif ran == 2 and now == 3:
            t = (f"The fast clock starts a cycle: j = {j}, and {j} <= 3 is true." if "j" not in before else
                 f"The fast clock ticks: j++ made j {j}, and {j} <= 3 is true.")
        elif ran == 2:
            t = "j++, and then j <= 3 failed: the fast cycle is over, and j is gone. Back to the slow clock."
        elif ran == 3:
            t = f"printf printed {i}{j}: the lamp for i = {i}, j = {j} lights."
        else:
            t = (f'printf("\\n") ended the line. {slow} slow ticks, each a full cycle of {len(pairs) // slow} fast '
                 f"ticks: {len(pairs)} prints.")
        st["note"] = {"t": t}
        return st

    return run_frames(steps, [("i", "ci"), ("j", "cj")], stations(NEST_PARTS), wire_keys(NEST_WIRES), say)


def nest_draw(runs: list) -> str:
    pairs = nest_pairs(runs[0]["steps"])
    rows = list(dict.fromkeys(i for i, _ in pairs))
    cols = list(dict.fromkeys(j for _, j in pairs))
    if len(rows) > len(NEST_ROWS) or len(cols) > len(NEST_COLS):
        raise ValueError(f"r05.nested: the run gives {len(rows)} x {len(cols)} prints; the grid holds "
                         f"{len(NEST_ROWS)} x {len(NEST_COLS)}")
    body = [txt(68, 16, "slow clock", "entry"), txt(220, 16, "fast clock", "entry"), machine(NEST_PARTS, NEST_WIRES),
            chest(48, 104, "ci", "", "int i", w=56, h=52), chest(320, 28, "cj", "", "int j", w=64, h=52)]
    body += [txt(x, 164, f"j = {j}") for x, j in zip(NEST_COLS, cols)]
    body += [txt(196, y + 5, f"i = {i}", anchor="end") for y, i in zip(NEST_ROWS, rows)]
    body += [lamp(x, y, f"m{r}{c}", s=24, rays=False)
             for r, y in enumerate(NEST_ROWS[:len(rows)]) for c, x in enumerate(NEST_COLS[:len(cols)])]
    return svg(17 * T, 10 * T, "A slow clock for i driving a fast clock for j, and a grid of lamps, one for each "
               "pair printed", "".join(body))


NEST_PLATE = Plate(
    "r05.nested", "frames", "A slow clock drives a fast one.",
    "Step through the lesson's two loops. Each tick of the slow clock runs the fast clock through a full cycle; "
    "each fast tick prints one pair and lights its lamp.",
    "Real clocks tick side by side. Here the slow clock waits while the fast one runs its whole cycle, and j "
    "is built again from 1 on every slow tick.",
    NEST, nest_draw, nest_states,
    lambda runs: loop_readout(NEST_LINES, NEXT + " Each header holds its start, check and step on one line, so "
                                                 "gdb stops there once per tick."))


# --- 7. loop patterns: accumulator, counter, max-keeper ------------------------------------------

PAT_LINES = ["int x, sum = 0, count = 0, max;", "for (int k = 0; k < 4; k++) {", '    scanf("%d", &x);',
             "    sum += x;", "    if (x > 5) count++;", "    if (k == 0 || x > max) max = x;", "}",
             'printf("sum %d, over 5: %d, max %d\\n", sum, count, max);']
PAT_IN = "4 9 2 7\n"
PAT = Proof("\n".join(PAT_LINES), stdin=(PAT_IN,), trace=True)
PAT_PARTS = [("s2", 276, 14, 68, 40, "k < 4", (2,)), ("s4", 8, 104, 120, 40, "sum + x", (4,)),
             ("s5", 144, 104, 120, 40, "x > 5", (5,)), ("s6", 280, 104, 120, 40, "x > max", (6,))]
PAT_KEYS = PAT_IN.split()
PAT_KEY_X, PAT_KEY_DX, PAT_KEY_W = 92, 44, 36      # 36 units: the cell part's 22 px digit fits


def pat_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    reads = sum(s["line"] == 3 for s in steps)
    taken = 0

    def say(ran: int | None, now: int | None, before: dict, after: dict) -> dict:
        nonlocal taken
        if ran == 3:
            taken += 1
        st: dict = {f"k{j}": {"c": "gone"} for j in range(taken)}
        if now == 3:
            st[f"k{taken}"] = {"c": "new"}      # the key scanf takes next
        x, s, c, m, k = (after.get(v) for v in ("x", "sum", "count", "max", "k"))
        if ran is None:
            t = START_NOTE
        elif ran == 1:
            t = f"x and max hold leftover bits, shown as ?. sum and count start at {s} and {c}."
        elif ran == 2 and now == 3:
            t = f"k = {k}: the clock checks {k} < 4, which is true."
        elif ran == 2:
            t = f"k++, and then k < 4 failed: {reads} values read, so the clock stops."
        elif ran == 3:
            t = f"scanf took {x} off the belt and put it in x."
        elif ran == 4:
            t = f"The accumulator added x: sum is now {s}."
        elif ran == 5:
            t = (f"{x} > 5, so the counter added 1: count is {c}." if c != before.get("count") else
                 f"{x} is not over 5, so count stays {c}.")
        elif ran == 6 and k == "0":
            t = f"k == 0: the first value goes straight into max, which held junk. max is {m}."
        elif ran == 6:
            t = (f"{x} beats the old max, so max is now {m}." if m != before.get("max") else
                 f"{x} is not above max, so max keeps {m}.")
        else:
            t = f"printf printed the three chests: sum {s}, {c} over 5, max {m}."
        st["note"] = {"t": t}
        return st

    return run_frames(steps, [("x", "cx"), ("k", "ck"), ("sum", "cs"), ("count", "cc"), ("max", "cm")],
                      stations(PAT_PARTS), {}, say)


def pat_draw(runs: list) -> str:
    body = [belt(PAT_KEY_X + PAT_KEY_DX * len(PAT_KEYS), 80, 34),
            chest(8, 8, "cx", "", "int x", w=72, h=56), chest(352, 8, "ck", "", "int k", w=48, h=56),
            machine(PAT_PARTS, {}),
            chest(28, 168, "cs", "", "int sum", w=80, h=56), chest(164, 168, "cc", "", "int count", w=80, h=56),
            chest(300, 168, "cm", "", "int max", w=80, h=56)]
    body += [cell(PAT_KEY_X + PAT_KEY_DX * j, 16, PAT_KEY_W, PAT_KEY_W, f"k{j}", v) for j, v in enumerate(PAT_KEYS)]
    return svg(17 * T, 11 * T, "A keyboard belt holding 4, 9, 2 and 7 feeding chest x, the clock k < 4, and three "
               "machines, each over its chest: sum, count and max", "".join(body))


PAT_PLATE = Plate(
    "r05.patterns", "frames", "Three machines watch the same stream.",
    "Step through four passes over 4, 9, 2, 7. Each pass, x passes the accumulator, the counter and the "
    "max-keeper in turn.",
    "These machines keep their chests between pulses only because the chests are declared before the loop. "
    "Declared inside the body, sum would start again from 0 on every pass.",
    PAT, pat_draw, pat_states,
    lambda runs: loop_readout(PAT_LINES, NEXT + " A key fades once scanf has taken it. ? marks a chest that "
                                                "holds leftover bits."))


# --- 8. traps: the stray semicolon, one pass too many, a float counter ----------------------------

TRAPS = [("for (...);", """int i;
for (i = 0; i < 5; i++);
    printf("%d\\n", i);"""),
         ("i <= 5", """int passes = 0;
for (int i = 0; i <= 5; i++)
    passes++;
printf("%d\\n", passes);"""),
         ("x += 0.2", """double x = 0.0;
for (int k = 0; k < 10; k++)
    x += 0.2;
printf("%d %.17f\\n", x == 2.0, x);""")]
TRAPS_PROOF = Proof(tuple(code for _, code in TRAPS))
TRAP_Y = (0, 104, 208)
PASS_X, PASS_DX = 24, 36        # the <= row: one lamp per pass


def traps_states(runs: list) -> dict:
    semi, over, drift = runs
    eq, x = drift["out"].split()
    notes = [f"The semicolon is the loop's whole body: an empty statement. The clock pulses through it until "
             f"i < 5 fails; then printf, indented as if it were inside, runs once and prints {semi['out'].strip()}.",
             f"<= lets i = 5 through as well: i runs from 0 to 5, so the body runs {over['out'].strip()} times. "
             f"Count the passes with the smallest case.",
             f"0.2 is not exact in binary, so ten additions give {x}, and x == 2.0 is {eq}. A loop on x != 2.0 "
             f"would step straight past 2.0 and never stop. Count with an int."]
    states = {}
    for r, ((key, _), run) in enumerate(zip(TRAPS, runs)):
        message, flag = first_warning(run["warn"]) if run["warn"] else ("no warning", "")
        st: dict = {f"r{j}": {"c": "ghost"} for j in range(3) if j != r}
        st.update({"out": {"t": run["out"]}, "wn": {"t": message}, "wf": {"t": flag}, "note": {"t": notes[r]}})
        if r == 0:
            st["p0"] = {"t": semi["out"].strip()}
        if r == 1:
            st["p1"] = {"t": over["out"].strip()}
            st.update({f"ps{p}": {"c": "on"} for p in range(int(over["out"]))})
        if r == 2:
            st["cx-v"] = {"t": x}
        states[key] = st
    return {"order": [k for k, _ in TRAPS], "start": TRAPS[0][0], "states": states}


def traps_draw(runs: list) -> str:
    y0, y1, y2 = TRAP_Y
    passes = int(runs[1]["out"])
    lit = runs[2]["out"].split()[0] == "1"
    r0 = [txt(8, y0 + 18, "for (i = 0; i < 5; i++);", "boxname", anchor="start"),
          # 36 tall: the ";" tail hangs below its baseline, and the way back leaves from under it.
          cell(40, y0 + 32, 28, 36, None, ";"), dust([(96, y0 + 50), (68, y0 + 50)], on=True),
          unit(96, y0 + 32, 72, 36, None, "i < 5"),
          dust([(54, y0 + 68), (54, y0 + 84), (132, y0 + 84), (132, y0 + 68)], on=True),
          dust([(168, y0 + 50), (216, y0 + 50)], on=True), sign(216, y0 + 32, 88, 36, "p0", "", label="%d"),
          txt(260, y0 + 90, "printf runs once")]
    r1 = [txt(8, y1 + 18, "for (i = 0; i <= 5; i++) passes++;", "boxname", anchor="start")]
    r1 += [lamp(PASS_X + PASS_DX * p, y1 + 52, f"ps{p}", s=24, rays=False) + txt(PASS_X + PASS_DX * p, y1 + 86, str(p))
           for p in range(passes)]
    r1 += [sign(264, y1 + 34, 128, 36, "p1", "", label="passes")]
    r2 = [txt(8, y2 + 18, "for (k = 0; k < 10; k++) x += 0.2;", "boxname", anchor="start"),
          # A chest, not a sign: x is a variable, and its 19 characters fit a chest's 18 px value, not a sign's 22.
          chest(8, y2 + 28, "cx", "", "double x", w=232, h=52), dust([(240, y2 + 54), (256, y2 + 54)], on=True),
          unit(256, y2 + 36, 88, 36, None, "x == 2.0"), dust([(344, y2 + 54), (360, y2 + 54)], on=lit),
          lamp(376, y2 + 54, "eq", s=28, on=lit), txt(376, y2 + 96, "equal")]
    return svg(17 * T, 13 * T, "Three loops: one whose body is an empty slot, one that runs a pass too many, and a "
               "float counter that misses 2.0", group("r0", "".join(r0)) + group("r1", "".join(r1))
               + group("r2", "".join(r2)))


TRAPS_PLATE = Plate(
    "r05.traps", "pick", "Three loops that run, and do something you did not mean.",
    "Pick a trap. Each compiles and runs; gcc -Wall warns about only the first.",
    "These machines show the wiring C reads, not the loop you meant. A compiler can warn about a semicolon; it "
    "cannot know how many passes you wanted.",
    TRAPS_PROOF, traps_draw, traps_states,
    lambda runs: ('<p class="legend">gcc -Wall: ' + el("i", "wn", "") + " " + el("span", "wf", "", "flag") + "</p>"
                  + out_box() + el("p", "note", "", "note")),
    # x == 2.0 is 0 in this run: the lamp stays dark, and that is the trap.
    extra={"steady": ("eq",)})


PLATES = [FOR_PLATE, TRACE_PLATE, WHILE_PLATE, DO_PLATE, JUMP_PLATE, NEST_PLATE, PAT_PLATE, TRAPS_PLATE]
