"""
PLATES · r03 · operators
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
the program's output, a gdb recording, or UBSan's report. Two lever plates
compute in the page, and verify_drill.py checks each function against C on
every input.
"""

from __future__ import annotations

import re

from machines import (START_NOTE, T, Plate, Proof, belt, cell, chest, chest_frames, dust, el, group, lamp, lever, lever_states,
                      listing, out_box, sign, stateful, svg, txt, unit)


def bits_of(n: int, width: int) -> list[int]:
    return [(n >> (width - 1 - i)) & 1 for i in range(width)]


# --- 1. integer division: an arithmetic combinator -----------------------------------

# (button, a, b, the operator the combinator is set to); the lesson's own six.
DIVS = [("17 / 5", 17, 5, "/"), ("17 % 5", 17, 5, "%"), ("-17 / 5", -17, 5, "/"), ("-17 % 5", -17, 5, "%"),
        ("17 % -5", 17, -5, "%"), ("19 / 10", 19, 10, "/")]
DIVIDE = Proof(tuple(f'int a = {a}, b = {b};\nprintf("%d %d %d\\n", a / b, a % b, (a / b) * b + a % b);'
                     for _, a, b, _ in DIVS))


def divide_states(runs: list) -> dict:
    states = {}
    for (key, a, b, op), r in zip(DIVS, runs):
        q, m, back = r["out"].split()
        what = ("Both sides are int, so / drops the fraction: it truncates toward zero." if op == "/"
                else "% gives the remainder, which takes the sign of the left side.")
        states[key] = {"a": {"t": str(a)}, "b": {"t": str(b)}, "op-t": {"t": op}, "r": {"t": q if op == "/" else m},
                       "note": {"t": f"{what} Check: ({a} / {b}) × {b} + {a} % {b} = {q} × {b} + {m} "
                                     f"= {back}."}}
    return {"order": [d[0] for d in DIVS], "start": DIVS[0][0], "states": states}


def divide_draw(runs: list) -> str:
    body = [sign(12, 12, 104, 40, "a", "", label="a"), sign(12, 68, 104, 40, "b", "", label="b"),
            belt(116, 148, 32), belt(116, 148, 88), unit(148, 12, 96, 96, "op", "", cls="big"),
            belt(244, 272, 60), sign(272, 36, 124, 48, "r", "")]
    return svg(17 * T, 5 * T, "Two signs, a and b, wired into an arithmetic combinator and out to a result sign",
               "".join(body))


DIVIDE_PLATE = Plate(
    "r03.divide", "pick", "An arithmetic combinator on whole numbers.",
    "Pick a sum. a and b go in, the combinator applies / or %, and the result comes out.",
    "A combinator in a game works on whole-number signals, so it has no other choice. C divides this way only "
    "when both sides are integers: make one side a double and the fraction comes back.",
    DIVIDE, divide_draw, divide_states, lambda runs: el("p", "note", "", "note"),
    label="Signs a and b, an arithmetic combinator, and a result sign")


# --- 2. mixed types and casts: converters on the inputs --------------------------------

# (expression, printf format, A, A's type, B or None, B's type, the converters on A, on B and on the
#  result, the result's type, what happened). A cast is a converter the code places; an int that
#  meets a double gets one from the operator itself.
MIXED = [("1 / 2", "%d", "1", "int", "2", "int", "", "", "", "int",
          "Both are int, so the division is in int: {out}."),
         ("1.0 / 2", "%.1f", "1.0", "double", "2", "int", "", "→ double", "", "double",
          "1.0 is a double, so the operator converts the 2 first and divides in double: {out}."),
         ("(double)1 / 2", "%.1f", "1", "int", "2", "int", "(double)", "→ double", "", "double",
          "The cast converts the 1 before the division, and the 2 then converts to meet it: {out}."),
         ("(double)(1 / 2)", "%.1f", "1", "int", "2", "int", "", "", "(double)", "double",
          "The brackets divide first, in int, which gives 0. The cast then converts that 0: {out}."),
         ("(int)3.9", "%d", "3.9", "double", None, "", "(int)", "", "", "int",
          "A cast to int drops the fraction: {out}."),
         ("(int)-7.9", "%d", "-7.9", "double", None, "", "(int)", "", "", "int",
          "It truncates toward zero: -7.9 becomes {out}, not -8.")]
MIXED_PROOF = Proof(tuple(f'printf("{m[1]}\\n", {m[0]});' for m in MIXED))


def mixed_states(runs: list) -> dict:
    states = {}
    for (key, _, a, at, b, bt, ca, cb, co, rt, what), r in zip(MIXED, runs):
        out = r["out"].strip()
        st: dict = {"A": {"t": a}, "At": {"t": at}, "R": {"t": out}, "Rt": {"t": rt}, "out": {"t": r["out"]},
                    "note": {"t": what.format(out=out)}}
        if b is None:
            st["Bg"], st["op"] = {"c": "ghost"}, {"c": "ghost"}
        else:
            st["B"], st["Bt"], st["op-t"] = {"t": b}, {"t": bt}, {"t": "/"}
        for k, text in (("ca", ca), ("cb", cb), ("co", co)):
            if text:
                st[k], st[f"{k}-t"] = {"c": "on"}, {"t": text}
            else:
                st[k] = {"c": "ghost"}
        states[key] = st
    return {"order": [m[0] for m in MIXED], "start": MIXED[0][0], "states": states}


def mixed_draw(runs: list) -> str:
    b_row = (sign(12, 104, 64, 40, "B", "") + txt(44, 164, "", "entry", "Bt") + belt(76, 90, 124)
             + unit(90, 108, 84, 32, "cb", "") + belt(174, 188, 124))
    body = [sign(12, 24, 64, 40, "A", ""), txt(44, 84, "", "entry", "At"), belt(76, 90, 44),
            unit(90, 28, 84, 32, "ca", ""), belt(174, 188, 44), group("Bg", b_row),
            unit(188, 24, 40, 120, "op", "", cls="big"), belt(228, 242, 84), unit(242, 68, 84, 32, "co", ""),
            belt(326, 340, 84), sign(340, 64, 60, 40, "R", ""), txt(370, 124, "", "entry", "Rt")]
    return svg(17 * T, 7 * T, "Two inputs, each with a converter, an operator, and a converter on the result",
               "".join(body))


MIXED_PLATE = Plate(
    "r03.mixed", "pick", "Converters stand on the inputs.",
    "Pick an expression. A converter lights where a value changes type: placed by a cast, or added by the "
    "operator when an int meets a double.",
    "A converter in a factory is a machine you place once. In C each operator checks its own two inputs when "
    "it runs, so one expression can convert halfway through, after a fraction is already lost.",
    MIXED_PROOF, mixed_draw, mixed_states, lambda runs: out_box() + el("p", "note", "", "note"),
    label="Two typed inputs with converters, an operator, and a converter on the result")


# --- 3. precedence: combinators wired in order -----------------------------------------

EXPR = "(9 + 5 * -3) + 5 / 4"
# Each combinator in the order C evaluates it: the sub-expression it computes, and why it runs then.
PREC = [("-3", "Unary minus binds tightest: it turns 3 into {v}."),
        ("5 * -3", "* comes before +, so 5 * -3 runs next: {v}."),
        ("9 + 5 * -3", "The + inside the brackets takes 9 and that product: {v}."),
        ("5 / 4", "/ also comes before +, so 5 / 4 runs before the last +: {v}, in int."),
        (EXPR, "The last + joins the two sides: {v}.")]
PREC_PROOF = Proof("\n".join(f'printf("%d\\n", {e});' for e, _ in PREC))
# The constants, each a cell at the left: (text, centre y).
LEAVES = [("9", 40), ("5", 100), ("3", 140), ("5", 200), ("4", 240)]
NODE_W, NODE_H = 44, 48
# The combinators in evaluation order: key, left x, centre y, symbol, where its result is
# written (x, y, anchor), and its input wires. Each output runs straight into the next
# combinator's input, so a result reads beside its own wire: above it, except where a bent
# wire's box would cover the label (the overlap check measures a polyline by its box).
NODES = [("n1", 76, 140, "-", (128, 128, "start"), [[(44, 140), (76, 140)]]),
         ("n2", 172, 120, "*", (222, 108, "start"), [[(44, 100), (172, 100)], [(120, 140), (172, 140)]]),
         ("n3", 268, 100, "+", (318, 88, "start"), [[(44, 40), (254, 40), (254, 80), (268, 80)],
                                                     [(216, 120), (268, 120)]]),
         ("n4", 268, 220, "/", (316, 244, "start"), [[(44, 200), (268, 200)], [(44, 240), (268, 240)]]),
         ("n5", 352, 120, "+", (374, 168, None), [[(312, 100), (352, 100)],
                                                   [(312, 220), (336, 220), (336, 140), (352, 140)]])]


def prec_states(runs: list) -> dict:
    vals = runs[0]["out"].split()
    states = {"0": {"note": {"t": f"Nothing has fired. Step to fire the combinators in the order C evaluates "
                                  f"{EXPR}."}}}
    for i in range(1, len(NODES) + 1):
        st: dict = {}
        for j, (key, *_, wires) in enumerate(NODES[:i]):
            st[f"{key}-r"] = {"t": vals[j]}
            for w in range(len(wires)):
                st[f"{key}w{w}"] = {"c": "on"}
        st[NODES[i - 1][0]] = {"c": "on"}
        st["note"] = {"t": f"Step {i}: " + PREC[i - 1][1].format(v=vals[i - 1])}
        states[str(i)] = st
    return {"order": list(states), "start": "0", "states": states}


def prec_draw(runs: list) -> str:
    body = [cell(8, y - 16, 36, 32, None, v) for v, y in LEAVES]
    for key, x, cy, sym, (rx, ry, anchor), wires in NODES:
        body += [dust(w, f"{key}w{n}") for n, w in enumerate(wires)]
        body += [unit(x, cy - NODE_H // 2, NODE_W, NODE_H, key, sym, cls="big"),
                 txt(rx, ry, "", "digit", f"{key}-r", anchor)]
    return svg(17 * T, 11 * T, f"Five combinators wired as C evaluates {EXPR}", "".join(body))


PREC_PLATE = Plate(
    "r03.prec", "frames", "Precedence is the wiring.",
    f"Step through {EXPR}. Each combinator fires once both its inputs are ready, and its result travels "
    "along its wire into the next.",
    "A real circuit fires every combinator on every tick. C evaluates each operator once, and precedence "
    "only fixes how the expression is bracketed: which operand's own work runs first is not fixed.",
    PREC_PROOF, prec_draw, prec_states,
    lambda runs: f"<p class=\"sum\"><code>{EXPR}</code></p>" + el("p", "note", "", "note"),
    label="Five combinators wired in precedence order")


# --- 4. assignment short forms: a loop-back inserter ----------------------------------------

ASSIGN_LINES = ["int a = 100;", 'a += 10; printf("%d ", a);', 'a -= 10; printf("%d ", a);',
                'a *= 10; printf("%d ", a);', 'a /= 10; printf("%d ", a);', 'a %= 10; printf("%d\\n", a);']
ASSIGN = Proof("\n".join(ASSIGN_LINES), trace=True)


def assign_states(runs: list) -> dict:
    def extra(ran: int | None, before: dict, after: dict) -> dict:
        if ran is None:
            return {"note": {"t": START_NOTE}}
        if ran == 1:
            return {"note": {"t": f"int a = 100; placed chest a and put {after['a']} in it."}}
        op = ASSIGN_LINES[ran - 1].split(";")[0][2:]          # "+= 10"
        sym, n = op[0], op.split()[1]
        return {"op": {"t": f"a {op}"}, "op-s": {"c": "new"},
                "note": {"t": f"a {op} took {before['a']} out of a, applied {sym} {n}, put {after['a']} back, "
                              "and printed it."}}
    return chest_frames(runs[0]["steps"], [("a", "ca")], extra)


def assign_draw(runs: list) -> str:
    body = [chest(40, 24, "ca", "", "int a", w=96, h=60), belt(136, 200, 40), belt(200, 136, 68),
            sign(200, 28, 120, 48, "op", "")]
    return svg(17 * T, 5 * T, "Chest a with a belt out to a combinator and a belt back", "".join(body))


ASSIGN_PLATE = Plate(
    "r03.assign", "frames", "A compound assignment is a loop-back inserter.",
    "Step through the lesson's lines. Each takes the value out of a, works on it, and puts the result back.",
    "An inserter moves the item itself, and the chest stands empty for a moment. C reads the value, computes a "
    "new one and stores it: a is never empty, and a += 10 is exactly a = a + 10.",
    ASSIGN, assign_draw, assign_states,
    lambda runs: listing(ASSIGN_LINES) + el("p", "note", "", "note") + out_box()
    + '<p class="legend">The highlighted line runs next. The sign shows the line that just ran.</p>')


# --- 5. comparisons and logic: gates on two levers ------------------------------------

LOGIC_TABLE = Proof("""for (int i = 0; i < 4; i++) {
    int a = (i >> 1) & 1, b = i & 1;
    printf("%d %d %d %d %d\\n", a, b, a && b, a || b, !a);
}""")
LOGIC_START = (1, 0)
GATES = [("and", "A && B", 16), ("or", "A || B", 66), ("not", "!A", 116)]    # key, label, top y


def logic_states(runs: list) -> dict:
    a, b = LOGIC_START
    vals = runs[0]["out"].splitlines()[a * 2 + b].split()
    st = lever_states([a, b], {"va": {"t": vals[0]}, "vb": {"t": vals[1]}})
    for (g, _, _), v in zip(GATES, vals[2:]):
        st[g] = {"c": "on" if v == "1" else ""}
        st[f"d{g}"] = {"c": "on" if v == "1" else ""}
        st[f"r{g}"] = {"t": v}
    return {"order": ["start"], "start": "start", "states": {"start": st}}


def logic_draw(runs: list) -> str:
    body = []
    for i, (name, x) in enumerate((("A", 40), ("B", 96))):
        body += [txt(x, 30, name, "boxname"), lever(x, 96, f"v{i}", f"Lever {name}"),
                 txt(x, 152, "", "bit", f"v{name.lower()}")]
    for g, label, y in GATES:
        body += [unit(168, y, 96, 36, None, label), dust([(264, y + 18), (284, y + 18)], f"d{g}"),
                 lamp(304, y + 18, g, s=28), txt(340, y + 24, "", "digit", f"r{g}")]
    return svg(17 * T, 7 * T, "Two levers, A and B, and three gates, A && B, A || B and !A, each lighting a lamp",
               "".join(body))


LOGIC_PLATE = Plate(
    "r03.logic", "levers", "&&, || and ! are gates.",
    "Flip A and B. Each gate lights its lamp when its answer is 1.",
    "A lever is only off or on. In C any value can be tested, and every value that is not 0 counts as true; "
    "what the gates give back is always exactly 1 or 0.",
    LOGIC_TABLE, logic_draw, logic_states,
    lambda runs: '<p class="legend">The C proof runs all four settings; the page computes the same table and is '
                 "checked against it.</p>", fn="logic")


# --- 6. short-circuit: the second machine powers only when needed ------------------------

SHORT = [("0 && 1", "&&", 0, 1), ("1 && 1", "&&", 1, 1), ("1 || 0", "||", 1, 0), ("0 || 1", "||", 0, 1)]
SHORT_SRC = """#include <stdio.h>

static int ran1 = 0, ran2 = 0;
static int first(int v) { ran1++; return v; }
static int second(int v) { ran2++; return v; }

int main(void) {
    int r = first(A) OP second(B);
    printf("%d %d %d\\n", r, ran1, ran2);
    return 0;
}"""
SHORT_PROOF = Proof(tuple(SHORT_SRC.replace("first(A)", f"first({a})").replace(" OP ", f" {op} ")
                          .replace("second(B)", f"second({b})") for _, op, a, b in SHORT))


def times(n: str) -> str:
    return f"ran {n} time" + ("" if n == "1" else "s")


def short_states(runs: list) -> dict:
    states = {}
    for (key, op, a, b), run in zip(SHORT, runs):
        r, r1, r2 = run["out"].split()
        settled = r2 == "0"
        if settled:
            why = (f"{op} knew the answer from first({a}) alone: "
                   + ("a 0 makes && false" if op == "&&" else "a 1 makes || true") + ", so second never ran.")
        else:
            why = f"first({a}) did not settle {op}, so second({b}) ran too."
        st: dict = {"m1-t": {"t": f"first({a})"}, "m2-t": {"t": f"second({b})"}, "opx": {"t": op},
                    "c1": {"t": times(r1)}, "c2": {"t": times(r2)}, "out": {"t": run["out"]},
                    "note": {"t": f"{why} The answer is {r}."}}
        if settled:
            st["m2"] = {"c": "ghost"}
            if r == "1":
                st["wb"] = {"c": "on"}           # || settled by a 1: power goes round the second machine
        else:
            st["w"] = {"c": "on"}
            if r == "1":
                st["w2"] = {"c": "on"}
        if r == "1":
            st["res"] = {"c": "on"}
        states[key] = st
    return {"order": [s[0] for s in SHORT], "start": SHORT[0][0], "states": states}


def short_draw(runs: list) -> str:
    body = [dust([(68, 56), (68, 16), (340, 16), (340, 60)], "wb"),
            unit(12, 56, 112, 48, "m1", ""), dust([(124, 80), (176, 80)], "w"), txt(150, 104, "", "digit", "opx"),
            unit(176, 56, 112, 48, "m2", ""), dust([(288, 80), (318, 80)], "w2"), lamp(340, 80, "res", s=32),
            txt(68, 128, "", "", "c1"), txt(232, 128, "", "", "c2")]
    return svg(17 * T, 6 * T, "Two machines in series, first and second, each with a run counter, a result "
               "lamp, and a wire round the second machine", "".join(body))


SHORT_PLATE = Plate(
    "r03.short", "pick", "The second machine powers only when it is needed.",
    "Pick an expression. Each machine counts its runs, and the program prints the answer and both counts.",
    "A machine in series always receives power. In C the right side of && or || is code that never runs when "
    "the left side settles the answer: a call in it is never made, and a ++ in it never happens.",
    SHORT_PROOF, short_draw, short_states, lambda runs: out_box() + el("p", "note", "", "note")
    + '<p class="legend">The program prints the answer, then how many times first and second ran.</p>',
    label="Two machines in series with run counters, and a result lamp")


# --- 7. ++ and --: the ticket dispenser -------------------------------------------------

INC_LINES = ["int a = 10, b = 20, x;", 'x = 50 + ++a;  printf("x=%d a=%d\\n", x, a);',
             'x = 50 + a++;  printf("x=%d a=%d\\n", x, a);', 'x = a++ + --b; printf("x=%d a=%d b=%d\\n", x, a, b);']
INCDEC = Proof("\n".join(INC_LINES), trace=True)


def tickets(ran: int, before: dict, after: dict) -> str:
    """What each ++ or -- handed the expression on the line that ran: a prefix
    form hands out the new value, a postfix form the old one."""
    if ran == 2:
        return f"++a gave {after['a']}"
    if ran == 3:
        return f"a++ gave {before['a']}"
    return f"a++ gave {before['a']}, --b gave {after['b']}"


def inc_states(runs: list) -> dict:
    def extra(ran: int | None, before: dict, after: dict) -> dict:
        if ran is None:
            return {"note": {"t": START_NOTE}}
        if ran == 1:
            return {"note": {"t": "int a = 10, b = 20, x; placed three chests. x has no value yet: ? marks "
                                   "leftover bits."}}
        tk = tickets(ran, before, after)
        return {"tk": {"t": tk}, "tk-s": {"c": "new"},
                "note": {"t": f"{tk}, so x = {after['x']}; a is now {after['a']}."}}
    return chest_frames(runs[0]["steps"], [("a", "ca"), ("b", "cb"), ("x", "cx")], extra)


def inc_draw(runs: list) -> str:
    body = [chest(x, 20, key, "", f"int {name}", w=96, h=60)
            for name, key, x in (("a", "ca", 20), ("b", "cb", 156), ("x", "cx", 292))]
    body.append(sign(20, 108, 368, 32, "tk", ""))
    return svg(17 * T, 6 * T, "Three chests, a, b and x, and a sign that shows what ++ and -- handed out",
               "".join(body))


INCDEC_PLATE = Plate(
    "r03.incdec", "frames", "++ is a ticket dispenser.",
    "Step through the lesson's lines. a++ hands out the number it holds, then advances; ++a advances first.",
    "A dispenser hands out one ticket at a time. Change a variable twice in one expression, as in a++ - ++a, "
    "and C fixes no order at all: that is undefined behaviour, not a jam.",
    INCDEC, inc_draw, inc_states,
    lambda runs: listing(INC_LINES) + el("p", "note", "", "note") + out_box()
    + '<p class="legend">The sign shows what each ++ or -- handed to the expression on the line that just '
      "ran.</p>")


# --- 8. bitwise operators: gates column by column ------------------------------------------

BITS_TABLE = Proof("""for (int i = 0; i < 256; i++) {
    int a = i >> 4, b = i & 15;
    printf("%d %d %d %d %d %d %d %d\\n", a, b, a & b, a | b, a ^ b, ~a, a << 1, a >> 1);
}""")
BITS_START = (12, 10)          # the lesson's own 1100 and 1010
COLS = [132, 180, 228, 276]    # one column per bit, worth 8, 4, 2, 1
ROWS = [("n", "a & b", 214), ("o", "a | b", 250), ("x", "a ^ b", 286)]    # key, label, lamp centre y


def bits_states(runs: list) -> dict:
    a, b = BITS_START
    v = runs[0]["out"].splitlines()[a * 16 + b].split()
    st = lever_states(bits_of(a, 4) + bits_of(b, 4), {})
    for (r, _, _), val in zip(ROWS, v[2:5]):
        for i, bit in enumerate(bits_of(int(val), 4)):
            st[f"{r}{i}"] = {"c": "on" if bit else ""}
        st[f"{r}v"] = {"t": f"= {val}"}
    st["av"], st["bv"] = {"t": f"= {v[0]}"}, {"t": f"= {v[1]}"}
    st["na"], st["sl"], st["sr"] = {"t": v[5]}, {"t": v[6]}, {"t": v[7]}
    return {"order": ["start"], "start": "start", "states": {"start": st}}


def bits_draw(runs: list) -> str:
    body = [txt(cx, 16, str(8 >> i), "place") for i, cx in enumerate(COLS)]
    for row, (name, cy) in enumerate((("a", 72), ("b", 156))):
        body += [txt(12, cy + 6, name, "boxname", anchor="start"), txt(304, cy + 6, "", "", f"{name}v", "start")]
        body += [lever(cx, cy, f"v{row * 4 + i}", f"Bit worth {8 >> i} of {name}") for i, cx in enumerate(COLS)]
    for r, label, y in ROWS:
        body += [txt(12, y + 6, label, "entry", anchor="start"), txt(304, y + 6, "", "", f"{r}v", "start")]
        body += [lamp(cx, y, f"{r}{i}", s=24, rays=False) for i, cx in enumerate(COLS)]
    return svg(17 * T, 13 * T, "Two rows of four levers, a and b, over three rows of lamps for a & b, a | b and "
               "a ^ b", "".join(body))


BITS_PLATE = Plate(
    "r03.bitwise", "levers", "Bitwise operators work column by column.",
    "Flip the levers of a and b. Each lamp row compares the two levers in its column: & lights where both are "
    "on, | where either is, ^ where they differ. They start at the lesson's 12 and 10.",
    "These rows are 4 bits wide to stay readable. A real int has 32 columns and ~ flips all of them, which is "
    "why ~a comes out negative here, not as a 4-bit number.",
    BITS_TABLE, bits_draw, bits_states,
    lambda runs: ("<p>~a is " + el("b", "na", "") + ", a &lt;&lt; 1 is " + el("b", "sl", "")
                  + ", and a &gt;&gt; 1 is " + el("b", "sr", "") + ".</p>"), fn="bits")


# --- 9. the conditional operator: a selector ----------------------------------------------

COND = [(5, 9), (12, 9), (7, 7)]
COND_PROOF = Proof(tuple(f'int m = {m}, n = {n};\nint big = m > n ? m : n;\nprintf("%d %d\\n", m > n, big);'
                         for m, n in COND))


def cond_key(m: int, n: int) -> str:
    return f"m = {m}, n = {n}"


def cond_states(runs: list) -> dict:
    states = {}
    for (m, n), r in zip(COND, runs):
        test, big = r["out"].split()
        side = "m" if test == "1" else "n"
        st: dict = {"m": {"t": str(m)}, "n": {"t": str(n)}, "big": {"t": big}, f"d{side}": {"c": "on"},
                    "dout": {"c": "on"},
                    "note": {"t": f"m > n is {test}, so ?: passes {side}: big = {big}. Only that side is "
                                  "evaluated."}}
        if test == "1":
            st["c"] = st["dc"] = {"c": "on"}
        states[cond_key(m, n)] = st
    return {"order": [cond_key(m, n) for m, n in COND], "start": cond_key(*COND[0]), "states": states}


def cond_draw(runs: list) -> str:
    body = [unit(12, 12, 96, 40, None, "m > n"), lamp(136, 32, "c", s=24),
            dust([(150, 32), (212, 32), (212, 62)], "dc"),
            sign(12, 72, 96, 36, "m", "", label="m"), sign(12, 116, 96, 36, "n", "", label="n"),
            dust([(108, 90), (180, 90)], "dm"), dust([(108, 134), (180, 134)], "dn"),
            unit(180, 64, 64, 92, None, "?:", cls="big"),
            dust([(244, 110), (272, 110)], "dout"), sign(272, 88, 124, 44, "big", "", label="big")]
    return svg(17 * T, 7 * T, "A condition and its lamp, inputs m and n, a selector, and the sign it passes the "
               "chosen input to", "".join(body))


COND_PLATE = Plate(
    "r03.cond", "pick", "?: is a selector.",
    "Pick two numbers. The condition lamp decides which input the selector passes on.",
    "A selector in a factory passes signals, and both inputs are always there. C evaluates only the chosen "
    "side, so a call or a ++ on the other side never happens.",
    COND_PROOF, cond_draw, cond_states, lambda runs: el("p", "note", "", "note"),
    label="A condition lamp, two inputs, a selector and its output")


# --- 10. floating point and overflow: a scale and a counter ------------------------------

F_EQ = """#include <math.h>
#include <stdio.h>

int main(void) {
    double s = 0.1 + 0.2;
    printf("%d %.17f %.17f %.17f %.2g\\n", s == 0.3, s, 0.3, nextafter(0.3, 1.0), nextafter(0.3, 1.0) - 0.3);
    return 0;
}"""
F_TOL = """double s = 0.1 + 0.2, diff = s - 0.3;
if (diff < 0) diff = -diff;
printf("%d %.2g\\n", diff < 1e-9, diff);"""
U_WRAP = """unsigned u = UINT_MAX;
u = u + 1;
printf("%u %u\\n", UINT_MAX, u);"""
I_OVER = """int i = INT_MAX;
i = i + 1;
printf("%d\\n", i);"""
FLOATS = [("0.1 + 0.2 == 0.3", F_EQ), ("within 1e-9", F_TOL), ("UINT_MAX + 1", U_WRAP), ("INT_MAX + 1", I_OVER)]
FLOAT_PROOF = Proof(tuple(c for _, c in FLOATS), sanitize=(False, False, False, True))
MARKS = [64, 144, 224, 304]       # four neighbouring doubles; 0.3's own is the second


def float_states(runs: list) -> dict:
    eq, tol, wrap, over = runs
    same, s, three, nxt, gap = eq["out"].split()
    at = {three: MARKS[1], nxt: MARKS[2]}.get(s)
    if at is None:
        raise ValueError(f"0.1 + 0.2 printed {s}: on neither mark the plate draws")
    ok, diff = tol["out"].split()
    top, wrapped = wrap["out"].split()
    report = next(line for line in over["report"] if "runtime error: " in line)
    found = re.search(r"overflow: (\d+) \+ 1 cannot", report)
    if not found:
        raise ValueError(f"UBSan's report names no overflow of a + 1: {report}")
    scale = {"ctr": {"c": "ghost"}, "ps": {"s": f"transform:translate({at - MARKS[1]}px,0px)"}}
    counter = {"scl": {"c": "ghost"}}
    return {"order": [f[0] for f in FLOATS], "start": FLOATS[0][0], "states": {
        "0.1 + 0.2 == 0.3": {**scale, "out": {"t": eq["out"]},
                             "note": {"t": f"s == 0.3 gives {same}: 0.3 is stored as {three} and 0.1 + 0.2 as "
                                           f"{s}, two neighbouring marks {gap} apart, and == wants the same "
                                           "mark."}},
        "within 1e-9": {**scale, "band": {"c": "on"}, "out": {"t": tol["out"]},
                        "note": {"t": f"The difference is {diff}, under 1e-9, so the test gives {ok}. Compare "
                                      "doubles with a tolerance, never with ==."}},
        "UINT_MAX + 1": {**counter, "n0": {"t": "unsigned u"}, "n1": {"t": "u + 1"}, "c0": {"t": top},
                         "c1": {"t": wrapped}, "out": {"t": wrap["out"]},
                         "note": {"t": f"An unsigned int wraps by definition: {top} + 1 is {wrapped}."}},
        "INT_MAX + 1": {**counter, "n0": {"t": "int i"}, "n1": {"t": "i + 1"}, "c0": {"t": found.group(1)},
                        "c1": {"t": "?"}, "al": {"c": "on"}, "err": {"t": "UBSan: " + report.split(": ", 1)[1]},
                        "note": {"t": "A signed int has no rule for this: the overflow is undefined behaviour, "
                                      "so the plate shows no value. UBSan stops the run and says why."}},
    }}


def float_draw(runs: list) -> str:
    pa, _ = stateful("ps", "ptr", style="transform:translate(0px,0px)")
    ba, _ = stateful("band", "band")
    scale = (f'<rect {ba} x="56" y="50" width="256" height="28"/>'
             '<line class="ruler" x1="24" y1="64" x2="344" y2="64"/>'
             + "".join(f'<line class="tick" x1="{x}" y1="54" x2="{x}" y2="74"/>' for x in MARKS)
             + txt(MARKS[1], 98, "0.3", "entry")
             + f'<g {pa}><polygon points="{MARKS[1] - 8},28 {MARKS[1] + 8},28 {MARKS[1]},44"/>'
             + txt(MARKS[1], 20, "0.1 + 0.2", "entry") + "</g>")
    counter = (sign(24, 120, 160, 44, "c0", "") + txt(104, 184, "", "entry", "n0")
               + belt(184, 224, 142) + lamp(204, 108, "al", s=24, cls="alarm")
               + sign(224, 120, 160, 44, "c1", "") + txt(304, 184, "", "entry", "n1"))
    return svg(17 * T, 8 * T, "A scale with marks only at the doubles near 0.3, and a counter that adds one past "
               "its largest value", group("scl", scale) + group("ctr", counter))


FLOAT_PLATE = Plate(
    "r03.float", "pick", "A double is a scale with marks; an int is a counter.",
    "Pick a case. A double can land only on a mark of its scale. An unsigned counter rolls over; a signed one "
    "has no rule for it.",
    "The real marks are far closer together than these four. And a signed counter does not jam: past INT_MAX "
    "the program has no meaning at all, which is why the plate shows UBSan's report, not a value.",
    FLOAT_PROOF, float_draw, float_states,
    lambda runs: out_box() + el("p", "err", "", "err") + el("p", "note", "", "note"),
    label="A scale of doubles near 0.3, and a counter at its largest value")


PLATES = [DIVIDE_PLATE, MIXED_PLATE, PREC_PLATE, ASSIGN_PLATE, LOGIC_PLATE, SHORT_PLATE, INCDEC_PLATE, BITS_PLATE,
          COND_PLATE, FLOAT_PLATE]
