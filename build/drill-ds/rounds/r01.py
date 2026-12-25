"""
ROUND r01 · TIME COMPLEXITY (CSD102 Lec 4)
Counting steps, loops, doubling and halving, recursion, the growth classes,
dropping terms, O / Omega / Theta, best and worst case.

  · ITEMS   19 cards: 5 mcq, 2 multi, 5 out (2 compile errors, 1 crash), 3 fixline, 4 code
  · schema  PLAN-ds-drill.md B1 as built: `multi` carries `proofs` (and `proof`, which
            drill_ds.py reads); an error `out` carries `fails` and `line`, and its `a` is
            what printed before the crash. Every item is written fresh.

Every answer here is a claim that build/drill_ds.py proves by compiling and running it
under gcc and clang. A card that claims a growth class carries a program that counts
the steps, because a class cannot be run but a count can.
"""
from __future__ import annotations


def multi(**kw) -> dict:
    return dict(t="multi", proof=kw["proofs"], **kw)


def count_loop(header: str, n: int = 12) -> dict:
    """A proof that prints how many times a loop's body runs for n."""
    return dict(code=f"int n = {n}, c = 0;\n{header}\n    c++;\n" + r'printf("%d\n", c);')


ITEMS = [
    # ---- choose one -------------------------------------------------------
    dict(id="r01.upper-bound", see="r01.bounds", t="mcq",
         q="<code>f(n) = 4n² + 8n + 30</code>. Which statement is true?",
         opts=["f is O(n²), and it is also O(n³)",
               "f is O(n), because 8n + 30 is linear",
               "f is Θ(n³), because O(n³) is the tightest bound that holds",
               "f is O(n²) but not O(n³), because n³ grows faster"], a=0),
    dict(id="r01.simplify-sum", see="r01.simplify", t="mcq",
         q="What is <code>7n + 5 log n + 300</code> in big-O?",
         opts=["O(n)", "O(n log n)", "O(log n)", "O(7n)"], a=0),
    dict(id="r01.rank-classes", see="r01.classes", t="mcq",
         q="Which list is in increasing order of growth?",
         opts=["log n, n, n log n, n², 2ⁿ, n!",
               "log n, n, n², n log n, 2ⁿ, n!",
               "n, log n, n log n, n², n³, 2ⁿ",
               "log n, n log n, n, n², 2ⁿ, n!"], a=0),
    dict(id="r01.call-count", see="r01.recursion", t="mcq",
         q="<pre class=\"code\"><code>int calls = 0;\nint spread(int n) {\n    calls++;\n    if (n == 0) return 1;\n    return spread(n - 1) + spread(n - 1);\n}</code></pre>After <code>spread(3)</code> returns, what is <code>calls</code>?",
         opts=["15", "4", "8", "7"], a=0,
         proof=dict(code=r"""#include <stdio.h>
static int calls = 0;
static int spread(int n) {
    calls++;
    if (n == 0) return 1;
    return spread(n - 1) + spread(n - 1);
}
int main(void) {
    spread(3);
    printf("%d\n", calls);
    return 0;
}
""", stdout="15")),
    dict(id="r01.best-worst", see="r01.cases", t="mcq",
         q="A scan stops at the first element greater than 100. For an array of 8 elements, how many comparisons does it make in the best case and in the worst case?",
         opts=["1 and 8", "1 and 4", "4 and 8", "8 and 8"], a=0,
         proof=dict(code=r"""#include <stdio.h>
static int scan(const int *a, int n) {
    int c = 0;
    for (int tick = 0; tick < n; tick++) {
        c++;
        if (a[tick] > 100) break;
    }
    return c;
}
int main(void) {
    int best[8] = {500, 37, 12, 58, 23, 71, 46, 19};
    int worst[8] = {41, 17, 64, 29, 52, 8, 35, 73};
    printf("%d %d\n", scan(best, 8), scan(worst, 8));
    return 0;
}
""", stdout="1 8")),

    # ---- choose all that apply -------------------------------------------
    multi(id="r01.exactly-n", see="r01.loops",
          q="<code>n = 12</code>. Which loops run their body exactly 12 times?",
          opts=["`for (int tick = 0; tick < n; tick++)`",
                "`for (int tick = 1; tick <= n; tick++)`",
                "`for (int tick = 0; tick < 2 * n; tick += 2)`",
                "`for (int tick = 0; tick <= n; tick++)`",
                "`for (int tick = n; tick > 0; tick--)`"],
          a=[0, 1, 2, 4],
          proofs=[dict(**count_loop("for (int tick = 0; tick < n; tick++)"), stdout="12"),
                  dict(**count_loop("for (int tick = 1; tick <= n; tick++)"), stdout="12"),
                  dict(**count_loop("for (int tick = 0; tick < 2 * n; tick += 2)"), stdout="12"),
                  dict(**count_loop("for (int tick = 0; tick <= n; tick++)"), stdout="13"),
                  dict(**count_loop("for (int tick = n; tick > 0; tick--)"), stdout="12")]),
    multi(id="r01.doubling-test", see="r01.loops",
          q="Each program prints its step count for n = 10, then for n = 20. Which loop nests take about <b>four</b> times as many steps when n doubles?",
          opts=["`for tick < n: for hop < n: step`",
                "`for tick < n: for hop < tick: step`",
                "`for tick < n: step;  then  for hop < n: step`",
                "`for tick < n: for hop = 1; hop < n; hop *= 2: step`",
                "`for tick < n: for hop < n / 2: step`"],
          a=[0, 1, 4],
          proofs=[dict(code=r"""#include <stdio.h>
static int steps(int n) { int c = 0; for (int tick = 0; tick < n; tick++) for (int hop = 0; hop < n; hop++) c++; return c; }
int main(void) { printf("%d %d\n", steps(10), steps(20)); return 0; }
""", stdout="100 400"),
                  dict(code=r"""#include <stdio.h>
static int steps(int n) { int c = 0; for (int tick = 0; tick < n; tick++) for (int hop = 0; hop < tick; hop++) c++; return c; }
int main(void) { printf("%d %d\n", steps(10), steps(20)); return 0; }
""", stdout="45 190"),
                  dict(code=r"""#include <stdio.h>
static int steps(int n) { int c = 0; for (int tick = 0; tick < n; tick++) c++; for (int hop = 0; hop < n; hop++) c++; return c; }
int main(void) { printf("%d %d\n", steps(10), steps(20)); return 0; }
""", stdout="20 40"),
                  dict(code=r"""#include <stdio.h>
static int steps(int n) { int c = 0; for (int tick = 0; tick < n; tick++) for (int hop = 1; hop < n; hop *= 2) c++; return c; }
int main(void) { printf("%d %d\n", steps(10), steps(20)); return 0; }
""", stdout="40 100"),
                  dict(code=r"""#include <stdio.h>
static int steps(int n) { int c = 0; for (int tick = 0; tick < n; tick++) for (int hop = 0; hop < n / 2; hop++) c++; return c; }
int main(void) { printf("%d %d\n", steps(10), steps(20)); return 0; }
""", stdout="50 200")]),

    # ---- output, compile error, crash ------------------------------------
    dict(id="r01.tri-steps", see="r01.loops", t="out",
         code="int steps = 0;\nfor (int tick = 0; tick < 6; tick++)\n    for (int hop = tick; hop < 6; hop++)\n        steps++;\n" + r'printf("%d\n", steps);',
         a="21"),
    dict(id="r01.base-three", see="r01.log", t="out",
         code="int n = 40, passes = 0, last = 0;\nfor (int v = 1; v < n; v *= 3) {\n    passes++;\n    last = v;\n}\n" + r'printf("%d %d\n", passes, last);',
         a="4 27"),
    dict(id="r01.scope-ends", see="r01.count", t="out", fails="compile", line=6, a="",
         code=r"""#include <stdio.h>
int main(void) {
    int total = 0;
    for (int tick = 1; tick <= 4; tick++)
        total += tick;
    printf("%d %d\n", total, tick);
    return 0;
}
"""),
    dict(id="r01.few-args", see="r01.count", t="out", fails="compile", line=9, a="",
         code=r"""#include <stdio.h>
static int steps(int n, int stride) {
    int c = 0;
    for (int tick = 0; tick < n; tick += stride)
        c++;
    return c;
}
int main(void) {
    printf("%d\n", steps(100));
    return 0;
}
"""),
    dict(id="r01.empty-mean", see="r01.count", t="out", fails="runtime", line=6, a="first\n8\n",
         code=r"""#include <stdio.h>
static int mean(const int *vals, int n) {
    int sum = 0;
    for (int tick = 0; tick < n; tick++)
        sum += vals[tick];
    return sum / n;
}
int main(void) {
    int vals[3] = {13, 2, 9};
    printf("first\n");
    printf("%d\n", mean(vals, 3));
    printf("%d\n", mean(vals, 0));
    return 0;
}
"""),

    # ---- find the wrong line ---------------------------------------------
    dict(id="r01.fix-pairs", see="r01.loops", t="fixline",
         q="<code>pairs(n)</code> must return how many pairs <code>tick &lt; hop</code> there are among n items: 6 for n = 4, 45 for n = 10. One line is wrong.",
         code=r"""#include <stdio.h>
static int pairs(int n) {
    int c = 0;
    for (int tick = 0; tick < n; tick++)
        for (int hop = tick; hop < n; hop++)
            c++;
    return c;
}
int main(void) {
    printf("%d %d\n", pairs(4), pairs(10));
    return 0;
}
""", bad=5, fix="for (int hop = tick + 1; hop < n; hop++)", alt=["for (int hop = tick + 1; hop < n; ++hop)", "for (int hop = 1 + tick; hop < n; hop++)"],
         expect="6 45\n", broken=dict(stdout="10 55\n")),
    dict(id="r01.fix-halve", see="r01.log", t="fixline",
         q="<code>halvings(n)</code> counts how many times n can be halved before it reaches 1: 0, 3 and 9 for n = 1, 8 and 1000. One line is wrong.",
         code=r"""#include <stdio.h>
static int halvings(int rest) {
    int tick = 0;
    while (rest > 1) {
        rest = rest - 2;
        tick++;
    }
    return tick;
}
int main(void) {
    printf("%d %d %d\n", halvings(1), halvings(8), halvings(1000));
    return 0;
}
""", bad=5, fix="rest = rest / 2;", alt=["rest /= 2;", "rest >>= 1;"],
         expect="0 3 9\n", broken=dict(stdout="0 4 500\n")),
    dict(id="r01.fix-bound", see="r01.loops", t="fixline",
         q="The program must print the sum of the five numbers, 43. One line is wrong.",
         code=r"""#include <stdio.h>
int main(void) {
    int w[5] = {17, 6, 13, 2, 5};
    int sum = 0;
    for (int tick = 0; tick <= 5; tick++)
        sum += w[tick];
    printf("%d\n", sum);
    return 0;
}
""", bad=5, fix="for (int tick = 0; tick < 5; tick++)", alt=["for (int tick = 0; tick != 5; tick++)", "for (int tick = 0; tick <= 4; tick++)"],
         expect="43\n", broken=dict(ub="out of bounds")),

    # ---- write code -------------------------------------------------------
    dict(id="r01.halvings", see="r01.log", t="code",
         q="<code>int rest</code> is at least 1 and <code>int halves</code> is 0. Make <code>halves</code> the number of times <code>rest</code> can be halved (integer division) before it reaches 1. Use a loop that runs about log n times.",
         a="while (rest > 1) {\n    rest /= 2;\n    halves++;\n}",
         test=r"""#include <stdio.h>
int main(void) {
    int sizes[] = {1, 3, 12, 100, 4096};
    for (int turn = 0; turn < 5; turn++) {
        int rest = sizes[turn];
        int halves = 0;
        {a}
        printf("%d ", halves);
    }
    printf("\n");
    return 0;
}
""", expect="0 1 3 6 12"),
    dict(id="r01.pair-sum", see="r01.loops", t="code",
         q="<code>int vals[]</code> holds <code>n</code> numbers and <code>count</code> is 0. Make <code>count</code> the number of pairs <code>row &lt; col</code> with <code>vals[row] + vals[col] == target</code>. This is the O(n²) way: two nested loops.",
         a="for (int row = 0; row < n; row++)\n    for (int col = row + 1; col < n; col++)\n        if (vals[row] + vals[col] == target)\n            count++;",
         test=r"""#include <stdio.h>
int main(void) {
    int vals[] = {14, 7, 19, 3, 11, 8};
    int n = 6;
    int goals[] = {22, 18, 100};
    for (int turn = 0; turn < 3; turn++) {
        int target = goals[turn];
        int count = 0;
        {a}
        printf("%d ", count);
    }
    printf("\n");
    return 0;
}
""", expect="2 1 0"),
    dict(id="r01.probes", see="r01.log", t="code",
         q="<code>int sorted[]</code> holds <code>n</code> numbers in increasing order. Binary search for <code>target</code>, adding 1 to <code>probes</code> each time you look at an element, and stop as soon as you find it.",
         a="int start = 0, stop = n - 1;\nwhile (start <= stop) {\n    int center = (start + stop) / 2;\n    probes++;\n    if (sorted[center] == target)\n        break;\n    if (sorted[center] < target)\n        start = center + 1;\n    else\n        stop = center - 1;\n}",
         test=r"""#include <stdio.h>
int main(void) {
    int sorted[] = {3, 8, 14, 21, 25, 32, 38, 44, 49, 53, 60, 67, 71, 78, 84, 90};
    int n = 16;
    int goals[] = {44, 3, 90, 5};
    for (int turn = 0; turn < 4; turn++) {
        int target = goals[turn];
        int probes = 0;
        {a}
        printf("%d ", probes);
    }
    printf("\n");
    return 0;
}
""", expect="1 4 5 4"),
    dict(id="r01.powers", see="r01.log", t="code",
         q="<code>int n</code> is at least 1. Print every power of 2 below n (1, 2, 4, …) on one line, separated by single spaces, using a loop that runs about log n times.",
         a="for (int pw = 1; pw < n; pw *= 2) {\n    if (pw > 1)\n        putchar(' ');\n    printf(\"%d\", pw);\n}",
         test=r"""#include <stdio.h>
int main(void) {
    int bounds[] = {2, 5, 70};
    for (int turn = 0; turn < 3; turn++) {
        int n = bounds[turn];
        {a}
        putchar('\n');
    }
    return 0;
}
""", expect="1\n1 2 4\n1 2 4 8 16 32 64"),
]
