"""
PLATES · r11 · recursion
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
gdb's values, the program's output, gcc's own message, or a sanitizer's
report. A recursive function is a machine that builds a smaller copy of
itself on top of itself; each copy has its own chests, and waits until the
copy above it is torn down.

  · r11.fact     fact(4) builds fact(3) on top of itself, down to fact(0) (gdb)
  · r11.stack    the stack of frames, each call's n, depth and r in its own row (gdb)
  · r11.steps    the four steps: smaller problem, base case, trust the call, combine
  · r11.order    a print before the call runs on the way up the stack; after it, on the way down
  · r11.fib      fib(5)'s call tree, drawn from a run that prints each call
  · r11.gcd      gcd's stack, then the deck's definition dying of a division by zero (gdb)
  · r11.count    a tally counter: get(n)'s calls are 1 + get(n - 1)'s + get(n - 3)'s
  · r11.never    three towers that reach the height limit: ASan's stack-overflow report
  · r11.loop     a tower of 25 machines against one clock

Every proof is the lesson's own cell, read from learn/r11.html, except r11.fact's
main (one call, so five machines, not eleven), r11.steps' second printf, r11.fib's
tree printer, r11.gcd's deck definition, r11.never's three mistakes and
r11.loop's depth counter. A stack row reads its chests by call number
("fact#0:n" is the outermost call, machines.lookup), so a call's chests keep
their row while deeper calls are built over it.
"""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Callable

from machines import (START_NOTE, T, Plate, Proof, belt, calls, chest, chest_frames, dust, el, first_warning,
                      frame, group, lamp, listing, lookup, out_box, sign, svg, txt, unit, vbelt)

LESSON = Path(__file__).resolve().parent.parent / "learn" / "r11.html"
CELLS = [html.unescape(c) for c in re.findall(r'<pre class="code"><code>(.*?)</code></pre>',
                                               LESSON.read_text(encoding="utf-8"), re.S)]
if len(CELLS) != 9:
    raise ValueError(f"learn/r11.html holds {len(CELLS)} code cells, not the 9 these plates read")

NEXT = "The highlighted line runs next."
ROW_H, ROW_PITCH = 60, 64       # a stack row: a frame 60 high holding 52-high chests, rows 64 apart


def val(step: dict | None, name: str) -> str | None:
    """gdb's value for a chest name ("n", "fact#0:n") in one step, or None."""
    rec = lookup(step, name) if step else None
    return None if rec is None else rec["v"]


def frames(steps: list, chests: list[tuple[str, str]],
           notes: Callable[[dict | None, dict], dict]) -> dict:
    """chest_frames, with the rest of each state written from whole recorded
    steps: notes(step that ran, step about to run) sees every frame."""
    spec = chest_frames(steps, chests, lambda *_: {})
    for i, step in enumerate(steps):
        spec["states"][str(i)].update(notes(steps[i - 1] if i else None, step))
    return spec


def unknown(pid: str, ran: int | None, now: int | None) -> ValueError:
    return ValueError(f"{pid}: no note for line {ran} running before line {now}")


def slab(x: float, y: float, w: float, h: float) -> str:
    """One machine in a tower, too thin to label: a unit with no text."""
    return f'<g class="unit"><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/></g>'


def summary(report: list[str]) -> str:
    """A sanitizer's SUMMARY line, or its runtime-error line, without the tool's prefix."""
    for line in report:
        if line.startswith("SUMMARY:"):
            return line.removeprefix("SUMMARY: ")
    for line in report:
        if "runtime error:" in line:
            return line
    raise ValueError(f"no summary in {report!r}")


def overflow(report: list[str]) -> str:
    """ASan's stack-overflow fault and the function it named. The report's line
    number is left out: the stack runs out at a different line from run to run
    (p.c:7, then p.c:4, for the same fact)."""
    found = re.search(r"SUMMARY: AddressSanitizer: (stack-overflow) \S+ in (\w+)$", "\n".join(report), re.M)
    if not found:
        raise ValueError(f"no stack-overflow summary in {report!r}")
    return f"AddressSanitizer: {found.group(1)} in {found.group(2)}"


def stack_row(k: int, y: float, name: str, cols: list[tuple[str, float]], key: str) -> str:
    """One call's row in a stack of frames: its frame, its name, a chest per
    column (no names: the head row names them), and a status text."""
    inner = [frame(4, y, 400, ROW_H), txt(16, y + 36, name, "boxname", f"{key}{k}-n", anchor="start")]
    inner += [chest(x, y + 4, f"{c}{k}", "", None, w=64) for c, x in cols]
    inner.append(txt(392, y + 36, "", "entry", f"{key}{k}-s", anchor="end"))
    return group(f"{key}{k}", "".join(inner))


# --- 1 · factorial: a machine that builds a smaller copy of itself ----------------------------

FACT_LINES = CELLS[0].replace('printf("%ld %ld %ld\\n", fact(0), fact(4), fact(10));',
                              'printf("%ld\\n", fact(4));').split("\n")
if FACT_LINES == CELLS[0].split("\n"):
    raise ValueError("r11.fact: the lesson's printf line changed; the plate's main no longer matches it")
FACT = Proof("\n".join(FACT_LINES), trace=True)
FACT_MAX = 5           # fact(4) down to fact(0): one unit per call


def fact_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    shown = [""] * FACT_MAX      # each unit's label: kept, ghosted, after its call returns

    def notes(prev: dict | None, step: dict) -> dict:
        ran, now = prev and prev["line"], step["line"]
        h, was = calls(step, "fact"), calls(prev, "fact") if prev else 0
        if h > FACT_MAX:
            raise ValueError(f"r11.fact: {h} calls on the stack, the plate draws {FACT_MAX}")
        st: dict = {}
        for k in range(FACT_MAX):
            n = val(step, f"fact#{k}:n")
            if n is not None:
                shown[k] = f"fact({n})"
            st[f"u{k}-t"] = {"t": shown[k]}
            if k >= h:
                st[f"u{k}"] = {"c": "ghost"}
        if h:
            st[f"u{h - 1}"] = {"c": "on"}
        else:
            st["um"] = {"c": "on"}
        n = val(step, "fact:n")
        if prev is None:
            t = START_NOTE
        elif ran == 12 and h == 1:
            t = f"main calls fact({n}): a fact machine is built on top of main, with its own n = {n}."
        elif ran == 5 and now == 7:
            t = f"n == 0 is false for n = {n}, so the base case is passed over."
        elif ran == 7 and h > was:
            t = (f"fact({val(step, f'fact#{h - 2}:n')}) needs fact(n - 1) to finish its multiplication. It waits, "
                 f"and a smaller copy of itself is built on top: fact({n}).")
        elif ran == 5 and now == 6:
            t = "n == 0 is true: the base case. This copy builds nothing more."
        elif ran == 6:
            t = "fact(0) answers with return 1, as written, and returns."
        elif ran == 8 and h < was and h:
            t = f"{shown[h]} is torn down. fact({n}) gets its answer, finishes n * fact(n - 1), and returns in turn."
        elif ran == 8 and not h:
            t = f"fact({val(prev, 'fact:n')}) is torn down too: only main is left, and it printed the answer."
        elif ran == 13:
            t = "return 0 ends main."
        elif now is None:
            t = "The program has ended."
        else:
            raise unknown("r11.fact", ran, now)
        st["note"] = {"t": t}
        return st

    return frames(steps, [], notes)


def fact_draw(runs: list) -> str:
    body = [unit(8, 196, 392, 32, "um", "main: printf fact(4)")]
    body += [unit(8 + 40 * k, 158 - 38 * k, 392 - 80 * k, 32, f"u{k}", "") for k in range(FACT_MAX)]
    return svg(17 * T, 10 * T, "main's machine at the bottom, and five fact machines stacked on it, each one smaller "
               "than the one under it", "".join(body))


FACT_PLATE = Plate(
    "r11.fact", "frames", "A recursive function builds a smaller copy of itself.",
    "Step through fact(4). Each call builds a copy of the fact machine on top of the one that called it, one size "
    "smaller, until fact(0) can answer without building another.",
    "A copy in a factory is a second machine of the same kind. A recursive call is the same function's code run "
    "again with a new frame of its own: the code is not copied, only the frame with n in it.",
    FACT, fact_draw, fact_states,
    lambda runs: (listing(FACT_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} The lesson\'s main prints fact(0), fact(4) and fact(10); this one '
                    "prints fact(4) only, so the stack holds five fact machines, not eleven. A dashed machine is "
                    "not built yet, or torn down.</p>"))


# --- 2 · the call stack: machines stacked, each with its own n ---------------------------------

STACK_LINES = CELLS[1].split("\n")
STACK = Proof(CELLS[1], trace=True)
STACK_MAX = 4                                     # fact(3) down to fact(0)
STACK_COLS = [("n", 96), ("depth", 176), ("r", 256)]
STACK_TOP = 220                                   # call 0's row; call k's is ROW_PITCH * k higher


def stack_states(runs: list) -> dict:
    steps = runs[0]["steps"]
    chests = [(f"fact#{k}:{c}", f"{c}{k}") for k in range(STACK_MAX) for c, _ in STACK_COLS]

    def notes(prev: dict | None, step: dict) -> dict:
        ran, now = prev and prev["line"], step["line"]
        h, was = calls(step, "fact"), calls(prev, "fact") if prev else 0
        if h > STACK_MAX:
            raise ValueError(f"r11.stack: {h} calls on the stack, the plate draws {STACK_MAX}")
        st: dict = {}
        for k in range(STACK_MAX):
            if k >= h:
                st[f"f{k}"] = {"c": "ghost"}
            else:
                st[f"f{k}-s"] = {"t": "running" if k == h - 1 else "waiting"}
        n, r = val(step, "fact:n"), val(step, "fact:r")
        if prev is None:
            t = START_NOTE
        elif ran == 13:
            t = (f"main calls fact({n}, {val(step, 'fact:depth')}): the first fact machine is built on top of "
                 "main, with its own n and depth.")
        elif ran == 5:
            t = f"printf printed fact({n})'s entry line, indented by its depth."
        elif ran == 6 and h > was:
            t = (f"int r needs fact(n - 1, depth + 1) first. fact({val(step, f'fact#{h - 2}:n')}) waits on this "
                 f"line, and a new machine is built on top with its own n = {n}: two chests named n, two "
                 "variables.")
        elif ran == 6:
            t = f"n is 0, so r gets 1 without another call: the base case. r now holds {r}."
        elif ran == 7:
            t = f"fact({n}) printed its exit line: it returns {r}."
        elif ran == 8:
            t = f"return r hands {val(prev, 'fact:r')} back to the machine underneath."
        elif ran == 9 and h:
            t = (f"The machine on top is torn down. fact({n}) gets the value back, finishes n * fact(n - 1, "
                 f"depth + 1), and r now holds {r}.")
        elif ran == 9:
            t = "The last fact machine is torn down: only main is left."
        elif ran == 14:
            t = "return 0 ends main."
        elif now is None:
            t = "The program has ended."
        else:
            raise unknown("r11.stack", ran, now)
        st["note"] = {"t": t}
        return st

    return frames(steps, chests, notes)


def stack_draw(runs: list) -> str:
    body = [txt(x + 32, 20, c, "name") for c, x in STACK_COLS]
    body += [stack_row(k, STACK_TOP - ROW_PITCH * k, "fact", STACK_COLS, "f") for k in range(STACK_MAX)]
    body += [frame(4, 288, 400, 40), txt(16, 313, "main: fact(3, 0);", "boxname", anchor="start")]
    return svg(17 * T, 14 * T, "A stack of four fact frames on top of main's, each frame a row with its own chests "
               "n, depth and r", "".join(body))


STACK_PLATE = Plate(
    "r11.stack", "frames", "The call stack: machines stacked, each with its own n.",
    "Step through the lesson's fact(n, depth). Each call is a row built on top of its caller, with chests of its "
    "own; a row lower down waits until every row above it is torn down.",
    "Plates draw the stack growing up, as r07's did. A real stack grows down in memory, and it is small: a deep "
    "enough recursion runs out of room (section 8).",
    STACK, stack_draw, stack_states,
    lambda runs: (listing(STACK_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} Every row has chests named n, depth and r: one set per call. r is '
                    "dashed until its line has run in that call.</p>"))


# --- 3 · four steps: smaller problem, base case, trust the call, combine ------------------------

ARG = re.search(r"digit_sum\((\d+)\)", CELLS[2]).group(1)       # the lesson's argument, as written
STEPS_PRINT = f'    printf("%d %d %d %d\\n", digit_sum({ARG}), {ARG} / 10, {ARG} % 10, digit_sum({ARG} / 10));'
STEPS_LINES = [STEPS_PRINT if l.strip().startswith("printf(") else l for l in CELLS[2].split("\n")]
STEPS = Proof((CELLS[2], "\n".join(STEPS_LINES)))


def steps_parts(runs: list) -> tuple[str, str, str, str]:
    """The second run's four numbers: the answer, the smaller problem, the last
    digit, and what the trusted call returned."""
    whole, smaller, last, trusted = runs[1]["out"].split()
    if whole != runs[0]["out"].split()[0]:
        raise ValueError(f"r11.steps: the two runs disagree: {runs[0]['out']!r} and {runs[1]['out']!r}")
    return whole, smaller, last, trusted


def steps_draw(runs: list) -> str:
    whole, smaller, last, trusted = steps_parts(runs)
    body = [chest(8, 24, None, ARG, "int n", w=80), belt(88, 112, 50), unit(112, 32, 80, 36, None, "n / 10"),
            belt(192, 216, 50), unit(216, 24, 100, 52, None, "digit_sum"), belt(316, 340, 50),
            sign(340, 32, 60, 36, None, trusted), txt(152, 24, "step 1"), txt(266, 16, "step 3"), txt(266, 96, "trust it"),
            vbelt(48, 100, 159), belt(41, 112, 166), unit(112, 148, 80, 36, None, "n % 10"), belt(192, 216, 166),
            sign(216, 148, 60, 36, None, last), belt(276, 340, 166), vbelt(370, 68, 148),
            unit(340, 148, 60, 36, None, "+"), txt(296, 206, "step 4"), vbelt(370, 184, 212),
            sign(340, 212, 60, 36, None, whole)]
    return svg(17 * T, 11 * T, f"A chest n holding {ARG}, split into n / 10, which goes into a sealed digit_sum "
               "machine, and n % 10; the two results meet in a + machine", "".join(body))


def steps_readout(runs: list) -> str:
    whole, smaller, last, trusted = steps_parts(runs)
    return (listing(CELLS[2].split("\n")) + out_box(None, runs[0]["out"])
            + "<ol>"
            f"<li><b>Smaller problem:</b> n / 10, here {smaller}: the same question for a number one digit "
            "shorter.</li>"
            "<li><b>Base case:</b> <code>if (n &lt; 10) return n;</code> A one-digit number is its own sum.</li>"
            f"<li><b>Trust the call:</b> digit_sum({smaller}) returned {trusted}. You do not trace it.</li>"
            f"<li><b>Combine:</b> the last digit, {last}, plus {trusted}: the program printed {whole}.</li></ol>"
            f'<p class="legend">The four numbers come from a second run of the same program, its printf changed '
            f"to <code>{html.escape(STEPS_PRINT.strip())}</code>, which printed <code>{runs[1]['out'].strip()}"
            "</code>.</p>")


STEPS_PLATE = Plate(
    "r11.steps", "static", "Write one in four steps, and trust the call.",
    "digit_sum splits n in two: the last digit, which it handles itself, and a smaller number, which it hands to "
    "a sealed copy of itself and trusts.",
    "A sealed machine in a factory was built and tested once. The trusted call is not tested yet when you write "
    "it: the trust holds only if every path reaches the base case, step 4 of the lesson.",
    STEPS, steps_draw, None, steps_readout)


# --- 4 · work before the call, work after it ---------------------------------------------------

ORDER_LINES = CELLS[3].split("\n")
ORDER = Proof(CELLS[3])
ORDER_PICKS = [("before the call", "down"), ("after the call", "up")]
ORDINAL = ["1st", "2nd", "3rd", "4th"]


def order_halves(run: dict) -> list[list[str]]:
    halves = [h.split() for h in run["out"].split("|")]
    if len(halves) != 2 or sorted(halves[0]) != sorted(halves[1]) or len(halves[0]) != len(ORDINAL):
        raise ValueError(f"r11.order: not two orders of the same four numbers: {run['out']!r}")
    return halves


def order_states(runs: list) -> dict:
    halves = order_halves(runs[0])
    calls_made = halves[0]        # down prints on entry, so its order is the order of the calls
    states = {}
    for (key, fn), printed in zip(ORDER_PICKS, halves):
        st: dict = {"out": {"t": " ".join(printed)}, "top": {"t": f"{fn}(0) returns at once"}}
        for i, n in enumerate(calls_made):
            st[f"r{i}-n"] = {"t": f"{fn}({n})"}
            st[f"r{i}-o"] = {"t": f"printed {ORDINAL[printed.index(n)]}"}
            st[f"s{i}"] = {"t": n}
        way = ("as each call is built, before the next: the first call printed first"
               if fn == "down" else "as each call finishes, after the call above it is torn down: the last call "
               "built printed first")
        st["note"] = {"t": f"{fn} prints {way}. The output: {' '.join(printed)}."}
        states[key] = st
    return {"order": [k for k, _ in ORDER_PICKS], "start": ORDER_PICKS[0][0], "states": states}


def order_draw(runs: list) -> str:
    body = [frame(4, 20, 300, 40), txt(16, 45, "", "entry", "top", anchor="start")]
    for i in range(len(ORDINAL)):
        y = 196 - 44 * i
        body += [frame(4, y, 300, 40), txt(16, y + 25, "", "boxname", f"r{i}-n", anchor="start"),
                 txt(292, y + 25, "", "entry", f"r{i}-o", anchor="end"), sign(320, y + 2, 80, 36, f"s{i}", "")]
    return svg(17 * T, 10 * T, "Five calls stacked, the first at the bottom; beside each of the four that print, a "
               "sign with its number and the order it printed in", "".join(body))


ORDER_PLATE = Plate(
    "r11.order", "pick", "Work before the call runs as the stack is built; after it, as the stack comes down.",
    "Pick where the printf sits. The stack is built the same way both times; only the moment each call prints "
    "changes.",
    "The plate draws one stack for both functions. The program runs down's four calls to the end, prints the "
    "bar, and only then builds up's: the two stacks never stand at once.",
    ORDER, order_draw, order_states,
    lambda runs: (listing(ORDER_LINES) + out_box() + el("p", "note", "", "note")
                  + f'<p class="legend">The program printed <code>{runs[0]["out"].strip()}</code>: each pick shows '
                    "its half.</p>"))


# --- 5 · Fibonacci: the call tree of fib(5) -----------------------------------------------------

TREE_LINES = ["#include <stdio.h>", "", "int fib(int n, int depth)", "{", '    printf("%d %d\\n", depth, n);',
              "    if (n < 2)", "        return n;", "    return fib(n - 1, depth + 1) + fib(n - 2, depth + 1);", "}",
              "", "int main(void)", "{", '    printf("= %d\\n", fib(5, 0));', "    return 0;", "}"]
FIB = Proof((CELLS[5], "\n".join(TREE_LINES)))
NODE_W, NODE_H, LEAF_DX, LEAF_X0 = 44, 28, 50, 29


def fib_tree(run: dict) -> list[dict]:
    """fib(5)'s calls in the order they ran, each with its depth and n as the
    program printed them, its parent and its children: the tree is read off
    the run, never worked out here."""
    nodes: list[dict] = []
    for line in run["out"].splitlines():
        if line.startswith("="):
            continue
        d, n = (int(x) for x in line.split())
        parent = next((i for i in range(len(nodes) - 1, -1, -1) if nodes[i]["d"] == d - 1), None) if d else None
        nodes.append({"d": d, "n": n, "parent": parent, "kids": []})
        if parent is not None:
            nodes[parent]["kids"].append(len(nodes) - 1)
    leaf = 0

    def place(i: int) -> float:
        nonlocal leaf
        kids = nodes[i]["kids"]
        if kids:
            xs = [place(k) for k in kids]
            nodes[i]["x"] = (xs[0] + xs[-1]) / 2
        else:
            nodes[i]["x"] = LEAF_X0 + LEAF_DX * leaf
            leaf += 1
        return nodes[i]["x"]

    place(0)
    return nodes


def fib_draw(runs: list) -> str:
    nodes = fib_tree(runs[1])
    seen: set[int] = set()
    repeat: list[int] = []        # roots of subtrees whose call already ran earlier, outer repeats only

    def under(i: int) -> list[int]:
        return [i] + [j for k in nodes[i]["kids"] for j in under(k)]

    inside: set[int] = set()
    for i, nd in enumerate(nodes):
        if nd["kids"] and nd["n"] in seen and i not in inside:
            repeat.append(i)
            inside.update(under(i))
        seen.add(nd["n"])
    y = lambda d: 8 + 48 * d
    body = []
    for i in repeat:
        sub = under(i)
        x0 = min(nodes[j]["x"] for j in sub) - NODE_W / 2 - 2
        x1 = max(nodes[j]["x"] for j in sub) + NODE_W / 2 + 2
        y1 = max(y(nodes[j]["d"]) for j in sub) + NODE_H + 6
        body.append(f'<rect class="band on" x="{x0:g}" y="{y(nodes[i]["d"]) - 6:g}" width="{x1 - x0:g}" '
                    f'height="{y1 - y(nodes[i]["d"]) + 6:g}"/>')
    for nd in nodes:
        for k in nd["kids"]:
            body.append(dust([(nd["x"], y(nd["d"]) + NODE_H), (nodes[k]["x"], y(nodes[k]["d"]))]))
    for nd in nodes:
        body.append(unit(nd["x"] - NODE_W / 2, y(nd["d"]), NODE_W, NODE_H, None, str(nd["n"])))
    return svg(17 * T, 10 * T, f"fib(5)'s call tree: {len(nodes)} machines, each labelled with its n, and shaded "
               "bands behind the calls that already ran once", "".join(body))


def fib_readout(runs: list) -> str:
    return (listing(CELLS[5].split("\n")) + out_box(None, runs[0]["out"])
            + '<p class="legend">Each box is one call, labelled with its n, built in the order the second program '
              "printed them: the lesson's fib with <code>printf(\"%d %d\\n\", depth, n);</code> as its first line. "
              "A shaded band covers a call that already ran once, with everything it called: the work is done "
              "again from scratch.</p>")


FIB_PLATE = Plate(
    "r11.fib", "static", "Two calls per machine: fib(5)'s call tree.",
    "Every fib(n) above 1 builds two smaller copies, fib(n − 1) and fib(n − 2), and neither knows what the other "
    "worked out. The same calls are built again and again.",
    "A factory would keep a finished part and reuse it. fib keeps nothing: each call starts from scratch. Keeping "
    "the last two values, as the lesson's loop does, is the fix.",
    FIB, fib_draw, None, fib_readout)


# --- 6 · GCD, and the deck's definition that divides by zero -----------------------------------

GCD_LINES = CELLS[7].split("\n")
DECK_LINES = ["#include <stdio.h>", "", "int gcd(int m, int n)        /* the deck's definition */", "{",
              "    if (m == n)", "        return m;", "    if (m > n)", "        return gcd(m % n, n);",
              "    return gcd(n, n % m);", "}", "", "int main(void)", "{", '    printf("%d\\n", gcd(6, 3));',
              "    return 0;", "}"]
GCD = Proof(("\n".join(GCD_LINES), "\n".join(DECK_LINES)), trace=True, sanitize=(False, True))
GCD_MAX = 4
GCD_COLS = [("a", 96), ("b", 176)]
DECK_NAMES = {"m": "a", "n": "b"}          # the deck's m and n shown in the a and b chests


def deck_steps(steps: list) -> list:
    """The deck run's steps with m and n relabelled a and b, so one set of
    chests shows both runs. Only the names change; every value is gdb's."""
    out = []
    for s in steps:
        stack = [{**f, "locals": {DECK_NAMES.get(k, k): v for k, v in f["locals"].items()}} for f in s["stack"]]
        out.append({**s, "stack": stack})
    return out


def gcd_states(runs: list) -> dict:
    good, deck = runs
    first = len(good["steps"])
    steps = good["steps"] + deck_steps(deck["steps"])
    chests = [(f"gcd#{k}:{c}", f"{c}{k}") for k in range(GCD_MAX) for c, _ in GCD_COLS]
    crash = summary(deck["report"])
    i = 0

    def notes(prev: dict | None, step: dict) -> dict:
        nonlocal i
        i += 1
        ours = i <= first                      # this state is the lesson's run, not the deck's
        ran = prev and prev["line"]
        if not ours and i - 1 == first:
            ran = None                         # the deck's run starts afresh
        now, h = step["line"], calls(step, "gcd")
        was = calls(prev, "gcd") if prev and ran is not None else 0
        if h > GCD_MAX:
            raise ValueError(f"r11.gcd: {h} calls on the stack, the plate draws {GCD_MAX}")
        st: dict = {}
        for k in range(GCD_MAX):
            if k >= h:
                st[f"g{k}"] = {"c": "ghost"}
            else:
                st[f"g{k}-s"] = {"t": "running" if k == h - 1 else "waiting"}
        if not ours:
            st.update({"h0": {"t": "m"}, "h1": {"t": "n"}, "mn": {"t": "main: gcd(6, 3)"}})
            if now is not None:
                st[f"D{now}"] = {"c": "now"}
        a, b = val(step, "gcd:a"), val(step, "gcd:b")
        if ours:
            if prev is None:
                t = START_NOTE
            elif ran == 10 and h == 1:
                t = (f"main's printf needs three gcd calls. gcc runs them right to left, so gcd({a}, {b}) is "
                     "built first.")
            elif ran == 5 and h > was:
                t = (f"b is not 0, so gcd calls itself with (b, a % b): gcd({a}, {b}) is built on top, and the "
                     "call under it waits.")
            elif ran == 5 and h == was and now == 6:
                t = f"b == 0: the base case. gcd({a}, {b}) returns a, {a}, without another call."
            elif ran == 6 and 0 < h < was:
                t = f"The machine on top is torn down. gcd({a}, {b}) returns the same answer, unchanged."
            elif ran == 6 and h == was and now == 5:
                t = (f"That gcd returned its answer to main, and in the same step main built its next call: "
                     f"gcd({a}, {b}).")
            elif ran == 6 and h == 0:
                t = f"The last gcd is torn down. main printed all three answers: {step['out'].strip()}."
            elif ran == 11:
                t = "return 0 ends main. Step on to run the deck's definition."
            elif now is None:
                t = "The lesson's gcd has ended. Step on to run the deck's definition."
            else:
                raise unknown("r11.gcd", ran, now)
        else:
            m, n = a, b
            if ran is None:
                t = "The deck's definition, gcd(m, n), called with gcd(6, 3). Its m and n show in the same chests."
            elif ran == 14:
                t = f"main calls gcd({m}, {n})."
            elif ran in (5, 7) and now in (7, 8, 9):
                t = f"m is {m} and n is {n}: " + ("m > n." if now == 8 else "not m == n." if now == 7 else
                                                   "m < n.")
            elif ran == 8 and h > was:
                t = f"gcd(m % n, n) builds gcd({m}, {n}) on top. m % n came to {m}: n divided m exactly."
            elif ran == 9 and now == 9:
                t = (f"Still on the line: gcd(n, n % m) must work out n % m first, and m is {m}. The run stops "
                     "on this division.")
            elif now is None:
                st.update({"al": {"c": "on"}, "err": {"t": crash}})
                t = (f"n % m with m = {m}: a division by zero. The program is killed here, two machines high: "
                     "this definition never climbs far, it divides by zero first.")
            else:
                raise unknown("r11.gcd deck", ran, now)
        st["note"] = {"t": t}
        return st

    spec = chest_frames(steps, chests, lambda *_: {})
    for j, step in enumerate(steps):
        st = spec["states"][str(j)]
        if j >= first:
            st.pop(f"L{step['line']}", None)
        st.update(notes(steps[j - 1] if j else None, step))
    return spec


def gcd_draw(runs: list) -> str:
    body = [txt(x + 32, 20, c, "name", f"h{i}") for i, (c, x) in enumerate(GCD_COLS)]
    body += [stack_row(k, STACK_TOP - ROW_PITCH * k, "gcd", GCD_COLS, "g") for k in range(GCD_MAX)]
    body += [frame(4, 288, 400, 40), txt(16, 313, "main", "boxname", "mn", anchor="start"),
             lamp(200, 308, "al", s=24, cls="alarm"), txt(218, 313, "division by zero", anchor="start")]
    return svg(17 * T, 14 * T, "A stack of up to four gcd frames on top of main's, each with chests a and b, and an "
               "alarm lamp in main's row for a division by zero", "".join(body))


GCD_PLATE = Plate(
    "r11.gcd", "frames", "GCD stacks up and back down; the deck's version divides by zero.",
    "Step through the lesson's gcd, then the deck's definition on gcd(6, 3). The first reaches b == 0 every time. "
    "The second never checks for 0 before it divides.",
    "A machine that divides by zero would jam. In C it is undefined behaviour: on this machine the run is killed "
    "by a signal, and nothing promises even that.",
    GCD, gcd_draw, gcd_states,
    lambda runs: (listing(GCD_LINES) + listing(DECK_LINES, prefix="D") + el("p", "note", "", "note") + out_box()
                  + el("p", "err", "", "err")
                  + f'<p class="legend">{NEXT} The deck\'s run is built with both sanitizers; its report line shows '
                    "at the crash. gdb recorded the crash on the same line.</p>"))


# --- 7 · counting calls: a tally counter ----------------------------------------------------------

GET_LINES = CELLS[8].replace("    get(6);", '    int n;\n    scanf("%d", &n);\n    get(n);').split("\n")
if GET_LINES == CELLS[8].split("\n"):
    raise ValueError("r11.count: the lesson's get(6) line changed; the plate's main no longer matches it")
GET_NS = tuple(range(-2, 7))            # get(n) for every n a pick or its two calls need
GET = Proof("\n".join(GET_LINES), stdin=tuple(f"{n}\n" for n in GET_NS))
GET_PICKS = (1, 2, 3, 4, 5, 6)


def count_states(runs: list) -> dict:
    got = {n: run["out"].strip() for n, run in zip(GET_NS, runs)}
    states = {}
    for n in GET_PICKS:
        total, a, b = got[n], got[n - 1], got[n - 3]
        if int(total) != 1 + int(a) + int(b):       # a guard on C's numbers, never a number shown
            raise ValueError(f"r11.count: get({n}) printed {total}, not 1 + {a} + {b}")
        states[f"get({n})"] = {
            "cnt": {"t": total}, "s1": {"t": a}, "s2": {"t": b}, "l1": {"t": f"get({n - 1})"},
            "l2": {"t": f"get({n - 3})"}, "out": {"t": runs[GET_NS.index(n)]["out"]},
            "note": {"t": f"get({n}) counts itself, then calls get({n - 1}) and get({n - 3}), which made {a} and "
                          f"{b} calls when run on their own. The program printed {total}."}}
    return {"order": list(states), "start": "get(6)", "states": states}


def count_draw(runs: list) -> str:
    body = [frame(132, 4, 144, 100, "calls"), txt(204, 84, "", "count", "cnt"),
            sign(8, 140, 112, 40, None, "1"), txt(134, 166, "+"), sign(148, 140, 112, 40, "s1", ""),
            txt(274, 166, "+"), sign(288, 140, 112, 40, "s2", ""),
            txt(64, 204, "this call"), txt(204, 204, "", "", "l1"), txt(344, 204, "", "", "l2")]
    return svg(17 * T, 9 * T, "A tally counter showing the calls get(n) made, over three signs: 1 for the call "
               "itself, and the counts of its two recursive calls", "".join(body))


COUNT_PLATE = Plate(
    "r11.count", "pick", "Count calls with a recurrence: a tally counter.",
    "Pick n. get(n) adds one to the counter for itself, then runs get(n − 1) and get(n − 3), each of which adds "
    "its own count. The three signs are counts the program printed for those calls.",
    "A tally counter only goes up. calls is a global int that the program sets to 0 once: run get twice in one "
    "program without resetting it, and the second count includes the first.",
    GET, count_draw, count_states,
    lambda runs: (listing(GET_LINES) + out_box() + el("p", "note", "", "note")
                  + '<p class="legend">The lesson\'s get(6), with n read from the keyboard. Each n is its own run: '
                    "for n below 1, get returns after counting itself, and the program printed "
                    f"<code>{runs[GET_NS.index(0)]['out'].strip()}</code>.</p>"))


# --- 8 · when recursion never stops: the build height limit ---------------------------------------

NEVER = [("no base case",
          ["#include <stdio.h>", "", "long badFactorial(int x)", "{", "    return x * badFactorial(x - 1);", "}", "",
           "int main(void)", "{", '    printf("%ld\\n", badFactorial(4));', "    return 0;", "}"]),
         ("skips it",
          ["#include <stdio.h>", "", "int count_down(int x)", "{", "    if (x == 0)", "        return 0;",
           "    return count_down(x - 2);", "}", "", "int main(void)", "{", '    printf("%d\\n", count_down(5));',
           "    return 0;", "}"]),
         ("too high",
          ["#include <stdio.h>", "", "long fact(int n)", "{", "    if (n == 1)", "        return 1;",
           "    return n * fact(n - 1);", "}", "", "int main(void)", "{", '    printf("%ld\\n", fact(0));',
           "    return 0;", "}"])]
NEVER_PROOF = Proof(tuple("\n".join(lines) for _, lines in NEVER), sanitize="address")
SLABS = 10


def never_draw(runs: list) -> str:
    for run in runs:
        overflow(run["report"])          # refuses a report that is not a stack overflow
    body = ['<path class="spot" d="M8 48 H400"/>', txt(204, 36, "height limit")]
    for c, (label, _) in enumerate(NEVER):
        x = 8 + 132 * c
        body += [slab(x, 198 - 16 * j, 128, 14) for j in range(SLABS)]
        body.append(txt(x + 64, 236, label))
    return svg(17 * T, 11 * T, "Three towers of machines, one per mistake, each reaching the dashed height limit",
               "".join(body))


def never_readout(runs: list) -> str:
    out = []
    for i, ((label, lines), run) in enumerate(zip(NEVER, runs)):
        warn = run.get("warn") or ""
        said = ("gcc -Wall: " + html.escape(first_warning(warn)[0]) + ' <span class="flag">'
                + first_warning(warn)[1] + "</span>") if "warning:" in warn else "gcc -Wall: no warning"
        out.append(f"<p><b>{label.capitalize()}.</b> {said}</p>" + listing(lines, prefix=f"N{i}")
                   + el("p", None, overflow(run["report"]), "err"))
    return "".join(out) + ('<p class="legend">All three built and ran under ASan alone. Each was stopped when its '
                           "stack ran out, and none printed anything.</p>")


NEVER_PLATE = Plate(
    "r11.never", "static", "Recursion that never stops hits the height limit.",
    "Each of the deck's three mistakes keeps building copies on top of copies. None of them ever reaches its base "
    "case, so the tower grows until the stack is full, and the program dies.",
    "The limit is the stack's size, set by the system, not by the program. A bigger stack only "
    "moves the crash; the fix is a base case every input reaches.",
    NEVER_PROOF, never_draw, None, never_readout)


# --- 9 · recursion or a loop: a tower against one clock --------------------------------------------

DEEP_LINES = ["#include <stdio.h>", "", "int depth = 0, deepest = 0;", "", "int fib(int n)", "{", "    depth++;",
              "    if (depth > deepest)", "        deepest = depth;", "    int f = n < 2 ? n : fib(n - 1) + fib(n - 2);",
              "    depth--;", "    return f;", "}", "", "int main(void)", "{", "    int f = fib(25);",
              '    printf("%d %d\\n", f, deepest);', "    return 0;", "}"]
LOOP = Proof((CELLS[5], CELLS[6], "\n".join(DEEP_LINES)))
LOOP_N = re.search(r"i < (\d+)", CELLS[6]).group(1)       # the loop's bound, as written


def loop_numbers(runs: list) -> tuple[str, str, str, str]:
    rec, loop, deep = runs
    found = re.search(rf"fib\({LOOP_N}\) = (\d+) in (\d+) calls", rec["out"])
    if not found:
        raise ValueError(f"r11.loop: the recursion printed no fib({LOOP_N}): {rec['out']!r}")
    value, total = found.groups()
    f, deepest = deep["out"].split()
    if not value == f == loop["out"].strip():
        raise ValueError(f"r11.loop: the runs disagree: {value}, {f}, {loop['out']!r}")
    return value, total, deepest, loop["out"].strip()


def loop_draw(runs: list) -> str:
    value, total, deepest, looped = loop_numbers(runs)
    body = [txt(56, 20, "recursion")]
    body += [slab(16, 222 - 8 * j, 80, 6) for j in range(int(deepest))]
    body += [txt(150, 54, "deepest"), sign(104, 62, 92, 36, None, deepest),
             txt(150, 134, "calls"), sign(104, 142, 92, 36, None, total),
             txt(310, 20, "loop"), unit(232, 62, 160, 52, None, f"clock: i < {LOOP_N}"),
             txt(312, 134, f"fib({LOOP_N})"), sign(232, 142, 160, 36, None, looped)]
    return svg(17 * T, 10 * T, f"Left, a tower of {deepest} machines with signs for the deepest stack and the calls "
               "made; right, one clock machine and a sign with the loop's answer", "".join(body))


def loop_readout(runs: list) -> str:
    value, total, deepest, looped = loop_numbers(runs)
    return (listing(CELLS[6].split("\n")) + out_box(None, runs[1]["out"])
            + f'<p class="legend">The recursion\'s numbers: the lesson\'s fib printed <code>fib({LOOP_N}) = {value} '
              f"in {total} calls</code>, and the same fib with a depth counter added printed <code>"
              f"{runs[2]['out'].strip()}</code>: {deepest} machines high at the deepest. The loop prints the same "
              f"{looped} with one frame and two chests.</p>")


LOOP_PLATE = Plate(
    "r11.loop", "static", "Recursion or a loop: a tower against one clock.",
    f"Both work out fib({LOOP_N}). The recursion builds a tower of machines, one per waiting call, and builds "
    "and tears down copies thousands of times. The loop is one clock going round.",
    "A tower and a clock can make the same part. The cost differs: every call takes time and stack, a pass of a "
    "loop takes neither. Recursion is for clarity, not speed.",
    LOOP, loop_draw, None, loop_readout)


PLATES = [FACT_PLATE, STACK_PLATE, STEPS_PLATE, ORDER_PLATE, FIB_PLATE, GCD_PLATE, COUNT_PLATE, NEVER_PLATE,
          LOOP_PLATE]
