"""
CONTENT · C DRILL
Every question the drill asks, round by round, in CSD101's lecture order and
then two rounds past it.

  · ROUNDS   fourteen rounds: id, title, source, minutes, items
  · items    one dict per card — authored here, or reused by `src` (a CSD101
             trace) or `err` (an error transcript)

Item fields:

  id        rNN.slug — a card's identity in the saved schedule. Never rename
            one after it ships; its history hangs on it.
  see       the idea that teaches the card: an idea address from a lesson
            (rNN.slug, as B2 gives them), in the card's round or an earlier
            one. Feedback, the stubborn list and a session's missed list
            open it in the idea sheet. The build refuses a card without one.
  t         mcq | out | code
  q         question HTML. Optional on `out`, which defaults to "What does
            this print?"
  code      the code shown. A fragment with no `main` runs inside the prelude
            in build/verify_drill.py: stdio, stdlib, string, limits, stdbool,
            and an `int main(void)` around it.
  opts, a   mcq: four options and the index of the right one. Backticks in
            an option render as code; an option with a newline renders as a
            code block.
  a         out: the exact stdout. code: the model answer.
  stdin     out: what scanf reads.
  args      out: the command-line arguments the program is run with.
  warn      out: the gcc or clang flag the program warns under, because the
            warning is part of the lesson.
  test      code: a program with {a} where the model answer goes.
  expect    code: the exact output of that program.
  proof     mcq: dict(code=..., stdout=...), dict(code=..., error=...), or
            dict(code=..., warns="-Wflag, -Wflag") for undefined behaviour, or
            dict(code=..., ub="text") when the sanitizers must name a run-time failure.
            Required whenever the right option is a claim about what a
            program does.

What the content means: the answers here are claims. build/verify_drill.py
compiles and runs every one of them under gcc and clang; an answer that has
not passed it is not shipped as true.
"""

from __future__ import annotations

ROUNDS = [
    dict(id="r01", title="How a computer stores numbers", src="CSD101 Lec 1–2", mins="25 + 10", items=[
        dict(id="r01.bin-13", see="r01.byte", t="mcq", q="What is 13 written in binary?",
             opts=["1101", "1011", "1110", "0111"], a=0),
        dict(id="r01.bin-read", see="r01.byte", t="mcq", q="What is the binary number <code>01011010</code> in decimal?",
             opts=["90", "45", "180", "26"], a=0),
        dict(id="r01.frac-binary", see="r01.fraction", t="mcq", q="What is 0.375 in binary?",
             opts=["0.011", "0.110", "0.101", "0.0375"], a=0),
        dict(id="r01.hex-group", see="r01.hex", t="mcq", q="What is the binary number <code>01101110</code> in hexadecimal?",
             opts=["6E", "E6", "110", "6D"], a=0),
        dict(id="r01.byte-values", see="r01.bits", t="mcq", q="How many different values can one byte hold?",
             opts=["256", "255", "128", "8"], a=0),
        dict(id="r01.neg-one", see="r01.twos", t="mcq", q="In two's complement, which 8 bits store −1?",
             opts=["11111111", "10000001", "00000001", "01111111"], a=0,
             proof=dict(code=r'signed char s = -1;' + "\n" + r'printf("%x\n", (unsigned char)s);', stdout="ff")),
        dict(id="r01.sizeof-int", see="r01.sizes", t="out", code=r'printf("%zu\n", sizeof(int));', a="4"),
        dict(id="r01.hex-print", see="r01.hex", t="out", code=r'printf("%x %X %d\n", 255, 171, 0x10);', a="ff AB 16"),
        dict(id="r01.octal-trap", see="r01.hex", t="out", code="int n = 010 + 10;\n" + r'printf("%d\n", n);', a="18"),
        dict(id="r01.char-math", see="r01.char", t="out", code="char c = 'C';\n" + r'printf("%d %c\n", c, c + 1);', a="67 D"),
        dict(id="r01.digit-value", see="r01.char", t="out", code="char a = '4', b = '2';\n" + r'printf("%d %d\n", a + b, (a - ' + "'0') + (b - '0'));", a="102 6"),
        dict(id="r01.uchar-wrap", see="r01.twos", t="out", code="unsigned char u = 250;\nu = u + 10;\n" + r'printf("%d\n", u);', a="4"),
        dict(id="r01.upper", see="r01.char", t="code",
             q="<code>char c</code> holds a lowercase letter. Change it to the same letter in uppercase using ASCII arithmetic, without <code>toupper</code>.",
             a="c = c - 'a' + 'A';",
             test=r"""#include <stdio.h>
int main(void) {
    const char *in = "gaz";
    for (int t = 0; t < 3; t++) {
        char c = in[t];
        {a}
        putchar(c);
    }
    putchar('\n');
    return 0;
}
""", expect="GAZ"),
    ]),
    dict(id="r02", title="First program, types, printf and scanf", src="CSD101 Lec 3–4", mins="30 + 10", items=[
        dict(id="r02.ident-valid", see="r02.names", t="mcq", q="Which of these is a valid C identifier?",
             opts=["`_total2`", "`2total`", "`total-2`", "`int`"], a=0,
             proof=dict(code="int _total2 = 1;\n" + r'printf("%d\n", _total2);', stdout="1")),
        dict(id="r02.const-assign", see="r02.consts", t="mcq",
             q="What happens when this is compiled?<pre class=\"code\"><code>const int n = 5;\nn = 6;</code></pre>",
             opts=["A compile error: n is read-only", "It compiles, and n becomes 6", "It compiles, and n stays 5", "It compiles, then crashes when run"], a=0,
             proof=dict(code="const int n = 5;\nn = 6;\n" + r'printf("%d\n", n);', error="read-only variable")),
        dict(id="r02.scanf-amp", see="r02.scanf", t="mcq", q="Why does <code>scanf(\"%d\", &amp;n)</code> need the <code>&amp;</code>?",
             opts=["scanf needs n's address, so it can store into n", "`&` tells scanf the input is an integer", "`&` makes n available to printf afterwards", "It does not: `scanf(\"%d\", n)` works the same"], a=0),
        dict(id="r02.lf-scanf", see="r02.scanf", t="mcq", q="<code>double d;</code> Which call reads a decimal number into <code>d</code> correctly?",
             opts=["`scanf(\"%lf\", &d);`", "`scanf(\"%f\", &d);`", "`scanf(\"%d\", &d);`", "`scanf(\"%lf\", d);`"], a=0,
             proof=dict(code="double d;\n" + r'scanf("%lf", &d);' + "\n" + r'printf("%.1f\n", d);', stdin="2.5\n", stdout="2.5")),
        dict(id="r02.width", see="r02.printf", t="out", code=r'printf("[%5d][%-5d][%05d]\n", 42, 7, 42);', a="[   42][7    ][00042]"),
        dict(id="r02.precision", see="r02.printf", t="out", code=r'printf("%.2f|%8.3f|%.1f\n", 2.71828, 3.14159, 0.25);', a="2.72|   3.142|0.2"),
        dict(id="r02.float-e", see="r02.printf", t="out", code="float f = 2E-4f;\n" + r'printf("%f %e\n", f, f);', a="0.000200 2.000000e-04"),
        dict(id="r02.char-string-size", see="r02.types", t="out", code=r"""printf("%zu %zu\n", sizeof('A'), sizeof("AB"));""", a="4 3"),
        dict(id="r02.percent-escape", see="r02.escapes", t="out", code=r'printf("50%% off\\n\n");', a=r"50% off\n"),
        dict(id="r02.define-trap", see="r02.consts", t="out", code="#define N 3 + 2\n" + r'printf("%d\n", N * 2);', a="7"),
        dict(id="r02.scanf-count", see="r02.scanf", t="out", stdin="12 x\n",
             code="int a = 0, b = 0;\nint got = scanf(\"%d %d\", &a, &b);\n" + r'printf("%d %d %d\n", got, a, b);', a="1 12 0"),
        dict(id="r02.leftover-newline", see="r02.scanf", t="out", stdin="5\ny\n",
             code="int n; char c;\nscanf(\"%d\", &n);\nscanf(\"%c\", &c);\n" + r'printf("%d [%d]\n", n, c);', a="5 [10]"),
        dict(id="r02.hello", see="r02.shape", t="code", q="Write a complete program, <code>#include</code> to closing brace, that prints <code>Hello, C!</code> on its own line.",
             a="#include <stdio.h>\n\nint main(void)\n{\n    printf(\"Hello, C!\\n\");\n    return 0;\n}",
             test="{a}\n", expect="Hello, C!"),
        dict(id="r02.sum-avg", see="r02.printf", t="code", stdin="7 4\n",
             q="Read two <code>int</code>s and print their sum and their average to 2 decimals, as <code>sum=11 avg=5.50</code> for the input <code>7 4</code>.",
             a="int a, b;\nscanf(\"%d %d\", &a, &b);\nprintf(\"sum=%d avg=%.2f\\n\", a + b, (a + b) / 2.0);",
             test="#include <stdio.h>\nint main(void) {\n    {a}\n    return 0;\n}\n", expect="sum=11 avg=5.50"),
        dict(id="r02.circle", see="r02.consts", t="code", stdin="2\n",
             q="Declare <code>PI</code> as a <code>const double</code> equal to 3.14159, read a radius into a <code>double</code>, and print the circle's area to 3 decimals.",
             a="const double PI = 3.14159;\ndouble r;\nscanf(\"%lf\", &r);\nprintf(\"%.3f\\n\", PI * r * r);",
             test="#include <stdio.h>\nint main(void) {\n    {a}\n    return 0;\n}\n", expect="12.566"),
        dict(id="r02.t30", see="r01.char", src="T30"),
        dict(id="r02.t31", see="r02.types", src="T31"),
        dict(id="r02.t32", see="r02.types", src="T32"),
        dict(id="r02.err-format", see="r02.printf", err="c-format"),
        dict(id="r02.err-implicit", see="r02.build", err="c-implicit"),
    ]),
    dict(id="r03", title="Operators and expressions", src="CSD101 Lec 5", mins="30 + 15", items=[
        dict(id="r03.t2-rule", see="r03.divide", t="mcq",
             q="<pre class=\"code\"><code>int a = 5, b = 2;\nprintf(\"%d %.2f\\n\", a / b, a / b);</code></pre>What does the <code>%.2f</code> print?",
             opts=["Nothing reliable: an int passed to `%f` is undefined behaviour", "2.50", "2.00", "Nothing: it is a compile error"], a=0,
             proof=dict(code="int a = 5, b = 2;\n" + r'printf("%d %.2f\n", a / b, a / b);', warns="-Wformat")),
        dict(id="r03.t3-rule", see="r03.incdec", t="mcq",
             q="<pre class=\"code\"><code>int i = 5;\nprintf(\"%d %d\\n\", i++, ++i);</code></pre>What is the right answer in an exam?",
             opts=["No single output: i changes twice unsequenced, which is undefined behaviour", "5 7", "6 7", "5 6"], a=0,
             proof=dict(code="int i = 5;\n" + r'printf("%d %d\n", i++, ++i);', warns="-Wsequence-point, -Wunsequenced")),
        dict(id="r03.true-value", see="r03.logic", t="mcq", q="What is the value of <code>(7 &gt; 3) + (2 &gt; 9) + (5 == 5)</code>?",
             opts=["2", "3", "1", "Any non-zero number: true is not always 1"], a=0,
             proof=dict(code=r'printf("%d\n", (7 > 3) + (2 > 9) + (5 == 5));', stdout="2")),
        dict(id="r03.mod-float", see="r03.divide", t="mcq", q="Which of these does not compile?",
             opts=["`7.5 % 2`", "`7 % 2`", "`-7 % 2`", "`7 / 2.0`"], a=0,
             proof=dict(code=r'printf("%f\n", 7.5 % 2);', error="invalid operands to binary %")),
        dict(id="r03.float-equal", see="r03.float", t="mcq", q="What is the value of <code>0.1 + 0.2 == 0.3</code> in C?",
             opts=["0, because neither side is stored exactly", "1", "A compile error", "Undefined behaviour"], a=0,
             proof=dict(code=r'printf("%d\n", 0.1 + 0.2 == 0.3);', stdout="0")),
        dict(id="r03.int-div", see="r03.divide", t="out", code=r'printf("%d %d %d\n", 17 / 5, 17 % 5, -17 / 5);', a="3 2 -3"),
        dict(id="r03.neg-mod", see="r03.divide", t="out", code=r'printf("%d %d\n", -17 % 5, 17 % -5);', a="-2 2"),
        dict(id="r03.mixed", see="r03.mixed", t="out", code=r'printf("%.1f %.1f %d\n", 3 / 2 * 5.0, 5 + 25 / 4 * 2.0 + 3, 9 / 5);', a="5.0 20.0 1"),
        dict(id="r03.cast-place", see="r03.mixed", t="out",
             code="int a = 10, b = 4;\nfloat x = a / b, y = (float)a / b, z = (float)(a / b);\n" + r'printf("%.1f %.1f %.1f\n", x, y, z);',
             a="2.0 2.5 2.0"),
        dict(id="r03.compound", see="r03.assign", t="out", code="int a = 100;\na += 10;\na *= 2;\na /= 3;\na %= 7;\n" + r'printf("%d\n", a);', a="3"),
        dict(id="r03.pre-post", see="r03.incdec", t="out",
             code="int a = 10, b = 20, x;\nx = 50 + ++a;\n" + r'printf("%d %d ", x, a);' + "\nx = a++ + --b;\n" + r'printf("%d %d %d\n", x, a, b);',
             a="61 11 30 12 19"),
        dict(id="r03.short-circuit", see="r03.short", t="out",
             code="int a = 0, b = 5;\nif (a != 0 && b / a > 1)\n    b = 0;\nint c = (a == 0 || ++b);\n" + r'printf("%d %d\n", b, c);',
             a="5 1"),
        dict(id="r03.assign-and", see="r03.prec", t="out", code="int a, b = 0;\na = 3 && (b = 4);\n" + r'printf("%d %d\n", a, b);', a="1 4"),
        dict(id="r03.bitwise", see="r03.bitwise", t="out", code=r'printf("%d %d %d %d\n", 12 & 10, 12 | 10, 12 ^ 10, 1 << 4);', a="8 14 6 16"),
        dict(id="r03.bit-prec", see="r03.bitwise", t="out", warn="-Wparentheses",
             code="int x = 6;\n" + r'printf("%d %d\n", x & 1 == 0, (x & 1) == 0);', a="0 1"),
        dict(id="r03.ternary", see="r03.cond", t="out",
             code="int m = 5, n = 9;\nint big = m > n ? m : n;\n" + r'printf("%d %s\n", big, big % 2 ? "odd" : "even");', a="9 odd"),
        dict(id="r03.t1", see="r03.prec", src="T1"),
        dict(id="r03.avg3", see="r03.mixed", t="code", stdin="1 2 2\n",
             q="Read three <code>int</code>s and print their average to 2 decimals. The input <code>1 2 2</code> prints <code>1.67</code>.",
             a="int a, b, c;\nscanf(\"%d %d %d\", &a, &b, &c);\nprintf(\"%.2f\\n\", (a + b + c) / 3.0);",
             test="#include <stdio.h>\nint main(void) {\n    {a}\n    return 0;\n}\n", expect="1.67"),
        dict(id="r03.digit-sum", see="r03.divide", t="code",
             q="<code>int n</code> is a three-digit positive number. Print the sum of its digits using only <code>/</code> and <code>%</code>. 472 prints 13.",
             a="printf(\"%d\\n\", n / 100 + n / 10 % 10 + n % 10);",
             test=r"""#include <stdio.h>
int main(void) {
    int tests[] = {472, 100, 999};
    for (int t = 0; t < 3; t++) {
        int n = tests[t];
        {a}
    }
    return 0;
}
""", expect="13\n1\n27"),
        dict(id="r03.swap", see="r02.vars", t="code", q="Swap the values of <code>int a</code> and <code>int b</code>.",
             a="int tmp = a;\na = b;\nb = tmp;",
             test="#include <stdio.h>\nint main(void) {\n    int a = 3, b = 8;\n    {a}\n    printf(\"%d %d\\n\", a, b);\n    return 0;\n}\n",
             expect="8 3"),
        dict(id="r03.even-bit", see="r03.bitwise", t="code",
             q="Set <code>int even</code> to 1 if <code>int n</code> is even and 0 if odd, using a bitwise operator instead of <code>%</code>. It must work for negative n.",
             a="even = (n & 1) == 0;",
             test=r"""#include <stdio.h>
int main(void) {
    int tests[] = {4, 7, 0, -3, -8};
    for (int t = 0; t < 5; t++) {
        int n = tests[t], even;
        {a}
        printf("%d", even);
    }
    printf("\n");
    return 0;
}
""", expect="10101"),
    ]),
    dict(id="r04", title="Decisions: if, else, switch", src="CSD101 Lec 6", mins="35 + 20", items=[
        dict(id="r04.dangling-mcq", see="r04.dangle", t="mcq",
             q="<pre class=\"code\"><code>if (x &gt;= 0)\n    if (x &lt;= 100)\n        printf(\"ABC\\n\");\nelse\n    printf(\"XYZ\\n\");</code></pre>What prints when x is −20?",
             opts=["Nothing", "XYZ", "ABC", "ABC, then XYZ"], a=0,
             proof=dict(code="int x;\nscanf(\"%d\", &x);\nif (x >= 0)\n    if (x <= 100)\n        printf(\"ABC\\n\");\nelse\n    printf(\"XYZ\\n\");",
                        stdin="-20\n", stdout="", warn="-Wdangling-else, -Wparentheses")),
        dict(id="r04.switch-double", see="r04.switch", t="mcq", q="Which <code>switch</code> does <b>not</b> compile?",
             opts=["`double x = 2.0; switch (x) { … }`", "`char c = 'a'; switch (c) { … }`", "`int n = 7; switch (n % 3) { … }`", "`int a = 1, b = 2; switch (a + b) { … }`"], a=0,
             proof=dict(code="double x = 2.0;\nswitch (x) {\ncase 2: printf(\"two\\n\");\n}", error="switch quantity not an integer")),
        dict(id="r04.case-label", see="r04.switch", t="mcq", q="Which <code>case</code> label is legal C?",
             opts=["`case 'A':`", "`case n:` where `n` is an `int` variable", "`case 1 ... 5:`", "`case x > 3:`"], a=0,
             proof=dict(code="int n = 2, x = 2;\nswitch (x) {\ncase n: printf(\"two\\n\");\n}", error="integer constant")),
        dict(id="r04.stdio-case", see="r04.void-main", t="mcq", q="On Linux, what does <code>#include &lt;Stdio.h&gt;</code>, with a capital S, do?",
             opts=["Stops the build: no file Stdio.h, because file names are case-sensitive", "The same as `<stdio.h>`", "Builds, with a warning", "Includes an older version of stdio"], a=0,
             proof=dict(code="#include <Stdio.h>\nint main(void) { return 0; }\n", error="Stdio.h: No such file")),
        dict(id="r04.ceil-floor", see="r04.math", t="mcq", q="What are <code>ceil(3.0)</code> and <code>floor(-2.5)</code>?",
             opts=["3 and −3", "4 and −2", "3 and −2", "4 and −3"], a=0,
             proof=dict(code="#include <stdio.h>\n#include <math.h>\nint main(void) {\n    printf(\"%.0f %.0f\\n\", ceil(3.0), floor(-2.5));\n    return 0;\n}\n", stdout="3 -3")),
        dict(id="r04.k-puzzle", see="r04.ifelse", t="out",
             code="int j = 0, y = 4, k = 7;\nif (y == 4) {\n    k++;\n    j = k * k;\n} else\n    j = k;\n" + r'printf("%d %d\n", j, k);', a="64 8"),
        dict(id="r04.stray-semicolon", see="r04.traps", t="out", warn="-Wempty-body",
             code="int x = 0;\nif (3 > 4);\n    x = 9;\n" + r'printf("%d\n", x);', a="9"),
        dict(id="r04.chain-compare", see="r04.traps", t="mcq",
             q="<code>int x = -5;</code> What does gcc make of <code>if (-10 &lt; x &lt; -1)</code>?",
             opts=["False: `-10 < x` is 1, and `1 < -1` is 0", "True: −5 is between −10 and −1", "True: any non-zero comparison is true", "A syntax error in every compiler"], a=0,
             proof=dict(code="int x = -5;\nif (-10 < x < -1)\n    printf(\"in\\n\");\nelse\n    printf(\"out\\n\");",
                        stdout="out", warn="-Wbool-compare, -Wparentheses", clang_rejects=True)),
        dict(id="r04.ladder-order", see="r04.ladder", t="out",
             code="int marks = 92;\nif (marks >= 60)\n    printf(\"D\\n\");\nelse if (marks >= 75)\n    printf(\"B\\n\");\nelse if (marks >= 90)\n    printf(\"A\\n\");\nelse\n    printf(\"F\\n\");",
             a="D"),
        dict(id="r04.dangling-out", see="r04.dangle", t="out", warn="-Wdangling-else, -Wparentheses",
             code="int n = 4, a = 1, b = 2, z = 0;\nif (n > 0)\n    if (a > b)\n        z = a;\nelse\n    z = b;\n" + r'printf("%d\n", z);', a="2"),
        dict(id="r04.default-first", see="r04.switch", t="out", warn="-Wimplicit-fallthrough",
             code="int n = 9;\nswitch (n) {\ndefault: printf(\"d \");\ncase 1: printf(\"1 \");\n    break;\ncase 2: printf(\"2 \");\n}\nprintf(\"\\n\");", a="d 1"),
        dict(id="r04.vowel-switch", see="r04.switch", t="out",
             code="char ch = 'k';\nswitch (ch) {\ncase 'a': case 'e': case 'i': case 'o': case 'u':\n    printf(\"vowel\\n\");\n    break;\ndefault:\n    printf(\"consonant\\n\");\n}", a="consonant"),
        dict(id="r04.leap-out", see="r04.leap", t="out",
             code="int y = 2100;\n" + r'printf("%d ", (y % 4 == 0 && y % 100 != 0) || y % 400 == 0);' + "\ny = 2024;\n" + r'printf("%d\n", (y % 4 == 0 && y % 100 != 0) || y % 400 == 0);',
             a="0 1"),
        dict(id="r04.t6", see="r04.traps", src="T6"),
        dict(id="r04.t7", see="r04.switch", src="T7", warn="-Wimplicit-fallthrough"),
        dict(id="r04.err-assign", see="r04.traps", err="c-assign"),
        dict(id="r04.max3", see="r04.ladder", t="code",
             q="Set <code>int max</code> to the largest of <code>int a, b, c</code>, using if / else if. Ties must still work.",
             a="if (a >= b && a >= c)\n    max = a;\nelse if (b >= c)\n    max = b;\nelse\n    max = c;",
             test=r"""#include <stdio.h>
int main(void) {
    int v[][3] = {{3, 9, 4}, {7, 7, 2}, {1, 2, 3}, {5, 5, 5}, {8, 1, 8}};
    for (int t = 0; t < 5; t++) {
        int a = v[t][0], b = v[t][1], c = v[t][2], max;
        {a}
        printf("%d ", max);
    }
    printf("\n");
    return 0;
}
""", expect="9 7 3 5 8"),
        dict(id="r04.grade", see="r04.ladder", t="code",
             q="Print one letter with <code>putchar</code> for <code>int marks</code>: A for 90 and above, B for 80–89, C for 70–79, D for 60–69, F below 60.",
             a="if (marks >= 90)\n    putchar('A');\nelse if (marks >= 80)\n    putchar('B');\nelse if (marks >= 70)\n    putchar('C');\nelse if (marks >= 60)\n    putchar('D');\nelse\n    putchar('F');",
             test=r"""#include <stdio.h>
int main(void) {
    int v[] = {95, 90, 89, 79, 60, 59, 0};
    for (int t = 0; t < 7; t++) {
        int marks = v[t];
        {a}
    }
    putchar('\n');
    return 0;
}
""", expect="AABCDFF"),
        dict(id="r04.calc", see="r04.switch", t="code",
             q="<code>char op</code> is one of <code>+ - * /</code>. Using a <code>switch</code>, set <code>double r</code> to <code>a op b</code>. For <code>/</code> with <code>b == 0</code>, print <code>div by zero</code> and leave r alone.",
             a="switch (op) {\ncase '+': r = a + b; break;\ncase '-': r = a - b; break;\ncase '*': r = a * b; break;\ncase '/':\n    if (b == 0)\n        printf(\"div by zero\\n\");\n    else\n        r = a / b;\n    break;\n}",
             test=r"""#include <stdio.h>
int main(void) {
    const char *ops = "+-*//";
    double a = 7, b = 2;
    for (int t = 0; t < 5; t++) {
        char op = ops[t];
        if (t == 4)
            b = 0;
        double r = -1;
        {a}
        printf("%.1f\n", r);
    }
    return 0;
}
""", expect="9.0\n5.0\n14.0\n3.5\ndiv by zero\n-1.0"),
        dict(id="r04.leap", see="r04.leap", t="code",
             q="Set <code>int leap</code> to 1 if <code>int year</code> is a leap year and 0 if not: divisible by 4, except century years, which must be divisible by 400.",
             a="leap = (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;",
             test=r"""#include <stdio.h>
int main(void) {
    int v[] = {2024, 2023, 1900, 2000, 2100};
    for (int t = 0; t < 5; t++) {
        int year = v[t], leap;
        {a}
        printf("%d", leap);
    }
    printf("\n");
    return 0;
}
""", expect="10010"),
        dict(id="r04.flow-shape", see="r04.flowchart", t="mcq",
             q="In a flowchart, which shape asks a question and has two arrows out?",
             opts=["The diamond", "The rectangle", "The slanted box", "The rounded box"], a=0),
        dict(id="r04.flow-trace", see="r04.flowchart", t="mcq",
             q="n is 9 when this flowchart starts. What does it print?<!--flow:steps-->",
             opts=["4", "27", "12", "9"], a=0,
             proof=dict(code="int n = 9;\nif (n % 2 == 0)\n    n = n / 2;\nelse if (n > 5)\n    n = n - 5;\nelse\n    n = n * 3;\n" + r'printf("%d\n", n);', stdout="4")),
        dict(id="r04.flow-code", see="r04.flowchart", t="mcq",
             q="Which code does exactly what this flowchart does?<!--flow:choose-->",
             opts=["if (p > q) {\n    if (q > 0)\n        k = 1;\n} else if (p > 0)\n    k = 2;",
                   "if (p > q)\n    if (q > 0)\n        k = 1;\n    else if (p > 0)\n        k = 2;",
                   "if (p > q && q > 0)\n    k = 1;\nelse if (p > 0)\n    k = 2;",
                   "if (p > q)\n    k = 1;\nelse\n    k = 2;"], a=0,
             # The chart and the four options over 25 pairs of values: how often each agrees with the chart.
             proof=dict(warn="-Wdangling-else, -Wparentheses", stdout="25 16 19 4", code=r"""#include <stdio.h>
int main(void) {
    int same[4] = {0};
    for (int p = -2; p <= 2; p++)
        for (int q = -2; q <= 2; q++) {
            int chart = p > q ? (q > 0 ? 1 : 0) : (p > 0 ? 2 : 0), k;
            k = 0;
            if (p > q) {
                if (q > 0)
                    k = 1;
            } else if (p > 0)
                k = 2;
            same[0] += k == chart;
            k = 0;
            if (p > q)
                if (q > 0)
                    k = 1;
                else if (p > 0)
                    k = 2;
            same[1] += k == chart;
            k = 0;
            if (p > q && q > 0)
                k = 1;
            else if (p > 0)
                k = 2;
            same[2] += k == chart;
            k = 0;
            if (p > q)
                k = 1;
            else
                k = 2;
            same[3] += k == chart;
        }
    printf("%d %d %d %d\n", same[0], same[1], same[2], same[3]);
    return 0;
}
""")),
        dict(id="r04.flow-write", see="r04.flowchart", t="code",
             q="Write the C for this flowchart, down to the shape above <b>print fare</b>. The ints <code>age</code>, <code>day</code> and <code>fare</code> already exist.<!--flow:fare-->",
             a="if (age < 5)\n    fare = 0;\nelse if (age >= 60)\n    fare = 15;\nelse\n    fare = 30;\nif (day == 7)\n    fare = fare + 5;",
             test=r"""#include <stdio.h>
static int price(int age, int day) {
    int fare = -1;
    {a}
    return fare;
}
int main(void) {
    printf("%d %d %d %d ", price(4, 1), price(5, 1), price(59, 2), price(60, 6));
    printf("%d %d %d\n", price(3, 7), price(30, 7), price(72, 7));
    return 0;
}
""", expect="0 30 30 15 5 35 20"),
    ]),
    dict(id="r05", title="Loops", src="CSD101 Lec 7–8", mins="40 + 20", items=[
        dict(id="r05.iterations", see="r05.trace", t="mcq", q="How many times does the body of <code>for (i = 10; i &gt; 0; i -= 3)</code> run?",
             opts=["4", "3", "10", "It never stops"], a=0,
             proof=dict(code="int i, n = 0;\nfor (i = 10; i > 0; i -= 3)\n    n++;\n" + r'printf("%d\n", n);', stdout="4")),
        dict(id="r05.do-once", see="r05.dowhile", t="mcq", q="<code>int i = 10;</code> then <code>do { … } while (i &lt; 5);</code> with no change to i in the body. How many times does the body run?",
             opts=["Once", "Never", "5 times", "Forever"], a=0,
             proof=dict(code="int i = 10, n = 0;\ndo {\n    n++;\n} while (i < 5);\n" + r'printf("%d\n", n);', stdout="1")),
        dict(id="r05.float-loop", see="r05.traps", t="mcq", q="Why can <code>for (double x = 0.0; x != 2.0; x += 0.2)</code> run forever?",
             opts=["0.2 is not exact in binary, so x steps past 2.0 without ever equalling it", "`!=` cannot compare doubles", "`x += 0.2` is done in integers", "It cannot: it stops after 10 passes"], a=0,
             proof=dict(code="double x = 0.0;\nfor (int k = 0; k < 10; k++)\n    x += 0.2;\n" + r'printf("%d\n", x == 2.0);', stdout="0")),
        dict(id="r05.even-slide", see="r05.slide-errors", t="out", code="for (int i = 0; i < 20; i += 2)\n    printf(\"%d \", i);\nprintf(\"\\n\");", a="0 2 4 6 8 10 12 14 16 18"),
        dict(id="r05.break", see="r05.jumps", t="out", code="for (int i = 1; i <= 10; i++) {\n    if (i % 4 == 0)\n        break;\n    printf(\"%d \", i);\n}\nprintf(\"\\n\");", a="1 2 3"),
        dict(id="r05.continue", see="r05.jumps", t="out", code="for (int i = 1; i <= 7; i++) {\n    if (i % 3 == 0)\n        continue;\n    printf(\"%d \", i);\n}\nprintf(\"\\n\");", a="1 2 4 5 7"),
        dict(id="r05.while-one", see="r05.jumps", t="out",
             code="int i = 0;\nwhile (1) {\n    i++;\n    if (i < 3)\n        continue;\n    printf(\"%d \", i);\n    if (i == 5)\n        break;\n}\nprintf(\"\\n\");", a="3 4 5"),
        dict(id="r05.nested", see="r05.nested", t="out", code="for (int i = 1; i <= 3; i++) {\n    for (int j = 1; j <= i; j++)\n        printf(\"%d\", j);\n    printf(\"\\n\");\n}", a="1\n12\n123"),
        dict(id="r05.nested-break", see="r05.nested", t="out",
             code="int count = 0;\nfor (int i = 0; i < 3; i++)\n    for (int j = 0; j < 5; j++) {\n        if (j == 2)\n            break;\n        count++;\n    }\n" + r'printf("%d\n", count);', a="6"),
        dict(id="r05.reverse", see="r05.patterns", t="out", code="int n = 1230, rev = 0;\nwhile (n != 0) {\n    rev = rev * 10 + n % 10;\n    n /= 10;\n}\n" + r'printf("%d\n", rev);', a="321"),
        dict(id="r05.do-false", see="r05.dowhile", t="out", code="int i = 10;\ndo {\n    printf(\"%d \", i);\n    i++;\n} while (i < 5);\nprintf(\"%d\\n\", i);", a="10 11"),
        dict(id="r05.prime-flaw", see="r05.patterns", t="out", stdin="15\n",
             code="int n, i = 3;\nscanf(\"%d\", &n);\nwhile (i < n) {\n    if (n % i == 0) {\n        printf(\"%d is not a prime\\n\", n);\n        break;\n    }\n    i = i + 2;\n}\nprintf(\"%d is a prime\\n\", n);",
             a="15 is not a prime\n15 is a prime"),
        dict(id="r05.comma", see="r05.for", t="out", code="int i, sum;\nfor (sum = 0, i = 1; i <= 4; i++)\n    sum += i * i;\n" + r'printf("%d %d\n", sum, i);', a="30 5"),
        dict(id="r05.gcd", see="r05.while", t="out", code="int a = 84, b = 36;\nwhile (b != 0) {\n    int t = a % b;\n    a = b;\n    b = t;\n}\n" + r'printf("%d\n", a);', a="12"),
        dict(id="r05.t4", see="r05.for", src="T4"),
        dict(id="r05.t5", see="r05.traps", src="T5"),
        dict(id="r05.sum-squares", see="r05.patterns", t="code", stdin="4\n",
             q="Read <code>int n</code> and print the sum of the squares 1² + 2² + … + n². The input 4 prints 30.",
             a="int n, sum = 0;\nscanf(\"%d\", &n);\nfor (int i = 1; i <= n; i++)\n    sum += i * i;\nprintf(\"%d\\n\", sum);",
             test="#include <stdio.h>\nint main(void) {\n    {a}\n    return 0;\n}\n", expect="30"),
        dict(id="r05.factorial", see="r05.patterns", t="code",
             q="<code>int n</code> is between 0 and 20. Compute n! in a <code>long long fact</code>. 0! is 1.",
             a="long long fact = 1;\nfor (int i = 2; i <= n; i++)\n    fact *= i;",
             test=r"""#include <stdio.h>
int main(void) {
    int v[] = {0, 1, 5, 20};
    for (int t = 0; t < 4; t++) {
        int n = v[t];
        {a}
        printf("%lld\n", fact);
    }
    return 0;
}
""", expect="1\n1\n120\n2432902008176640000"),
        dict(id="r05.count-digits", see="r05.dowhile", t="code",
             q="Count the digits of the non-negative <code>int n</code> into <code>int d</code>. 0 has one digit.",
             a="d = 0;\ndo {\n    d++;\n    n /= 10;\n} while (n != 0);",
             test=r"""#include <stdio.h>
int main(void) {
    int v[] = {0, 7, 10, 12345};
    for (int t = 0; t < 4; t++) {
        int n = v[t], d;
        {a}
        printf("%d ", d);
    }
    printf("\n");
    return 0;
}
""", expect="1 1 2 5"),
        dict(id="r05.is-prime", see="r05.patterns", t="code",
             q="Set <code>int prime</code> to 1 if <code>int n</code> is prime and 0 if not. 0 and 1 are not prime. Try divisors only up to √n.",
             a="prime = n > 1;\nfor (int i = 2; i * i <= n; i++)\n    if (n % i == 0) {\n        prime = 0;\n        break;\n    }",
             test=r"""#include <stdio.h>
int main(void) {
    int v[] = {0, 1, 2, 3, 4, 9, 17, 25, 97};
    for (int t = 0; t < 9; t++) {
        int n = v[t], prime;
        {a}
        printf("%d", prime);
    }
    printf("\n");
    return 0;
}
""", expect="001100101"),
        dict(id="r05.triangle", see="r05.nested", t="code",
             q="Print a triangle of <code>int n</code> rows: row k holds k stars and no spaces. n = 3 prints <code>*</code>, <code>**</code>, <code>***</code> on three lines.",
             a="for (int i = 1; i <= n; i++) {\n    for (int j = 1; j <= i; j++)\n        putchar('*');\n    putchar('\\n');\n}",
             test="#include <stdio.h>\nint main(void) {\n    int n = 4;\n    {a}\n    return 0;\n}\n", expect="*\n**\n***\n****"),
        dict(id="r01.print-bits", see="r05.patterns", t="code",
             q="<code>unsigned char x</code> holds a value. Print its 8 bits, highest bit first, with no spaces.",
             a="for (int i = 7; i >= 0; i--)\n    putchar((x >> i) & 1 ? '1' : '0');",
             test=r"""#include <stdio.h>
int main(void) {
    unsigned char tests[] = {13, 0, 255};
    for (int t = 0; t < 3; t++) {
        unsigned char x = tests[t];
        {a}
        putchar('\n');
    }
    return 0;
}
""", expect="00001101\n00000000\n11111111"),
        dict(id="r05.flow-back", see="r05.flow-loop", t="mcq",
             q="What in a flowchart tells you that some of its steps repeat?",
             opts=["An arrow that goes back up to a point already passed", "Two diamonds, one below the other",
                   "A rectangle with two arrows out", "A diamond whose F arrow has no box on it"], a=0),
        dict(id="r05.flow-count", see="r05.flow-loop", t="mcq",
             q="What does this flowchart print?<!--flow:sum-->",
             opts=["12", "5", "22", "28"], a=0,
             proof=dict(code="int s = 0, i = 1;\nwhile (i <= 7) {\n    s = s + i;\n    i = i + 3;\n}\n" + r'printf("%d\n", s);', stdout="12")),
        dict(id="r05.flow-below", see="r05.flow-loop", t="mcq",
             q="Which code does exactly what this flowchart does, for every value of k?<!--flow:below-->",
             opts=["do {\n    printf(\"%d \", k);\n    k = k * 3;\n} while (k < 20);",
                   "while (k < 20) {\n    printf(\"%d \", k);\n    k = k * 3;\n}",
                   "do {\n    k = k * 3;\n    printf(\"%d \", k);\n} while (k < 20);",
                   "if (k < 20) {\n    printf(\"%d \", k);\n    k = k * 3;\n}"], a=0,
             # k = 25 tells the first option from the second and the fourth, k = 2 from the third.
             proof=dict(stdout="25 | | 75 | |\n2 6 18 | 2 6 18 | 6 18 54 | 2 |", code=r"""for (int start = 25; start > 0; start -= 23) {
    int k = start;
    do { printf("%d ", k); k = k * 3; } while (k < 20);
    printf("| ");
    k = start;
    while (k < 20) { printf("%d ", k); k = k * 3; }
    printf("| ");
    k = start;
    do { k = k * 3; printf("%d ", k); } while (k < 20);
    printf("| ");
    k = start;
    if (k < 20) { printf("%d ", k); k = k * 3; }
    printf("|\n");
}""")),
        dict(id="r05.flow-while", see="r05.flow-loop", t="code",
             q="Write the C for this flowchart, down to the shape above <b>print c</b>. The int <code>n</code> already has a value. Declare <code>c</code> yourself.<!--flow:sevens-->",
             a="int c = 0;\nwhile (n > 0) {\n    if (n % 10 == 7)\n        c = c + 1;\n    n = n / 10;\n}",
             test=r"""#include <stdio.h>
static int sevens(int n) {
    {a}
    return c;
}
int main(void) {
    printf("%d %d %d %d %d\n", sevens(7), sevens(1772), sevens(0), sevens(123), sevens(70707));
    return 0;
}
""", expect="1 2 0 0 3"),
    ]),
    dict(id="r06", title="Arrays", src="CSD101 Lec 9–10", mins="35 + 15", items=[
        dict(id="r06.last-index", see="r06.declare", t="mcq", q="<code>int x[10];</code> Which is the last element?",
             opts=["`x[9]`", "`x[10]`", "`x[11]`", "`x[-1]`"], a=0),
        dict(id="r06.vla-init", see="r06.init", t="mcq", q="Inside <code>main</code>: <code>const int n = 5; int a[n] = {0};</code> What happens?",
             opts=["Compile error: `a` is a variable-length array, which cannot be initialised", "It compiles, and `a` holds five zeros", "It compiles, but `a` holds garbage", "It compiles, and crashes when run"], a=0,
             proof=dict(code="const int n = 5;\nint a[n] = {0};\n" + r'printf("%d\n", a[0]);', error="variable-sized object may not be initialized")),
        dict(id="r06.array-assign", see="r06.whole", t="mcq", q="<code>int a[3] = {1, 2, 3}, b[3];</code> Which copies a into b?",
             opts=["`for (i = 0; i < 3; i++) b[i] = a[i];`", "`b = a;`", "`b[] = a[];`", "`b[3] = a[3];`"], a=0,
             proof=dict(code="int a[3] = {1, 2, 3}, b[3];\nb = a;", error="assignment to expression with array type")),
        dict(id="r06.bounds-ub", see="r06.bounds", t="mcq", q="<code>int m[5]; m[8] = 75;</code> What does C guarantee will happen?",
             opts=["Nothing: it is undefined behaviour, and may crash, corrupt another variable, or seem to work", "A compile error", "A runtime error message naming the line", "`m` grows to nine elements"], a=0),
        dict(id="r06.size-count", see="r06.walk", t="out", code="int a[] = {5, 3, 8, 1, 9, 2};\n" + r'printf("%zu %zu\n", sizeof a, sizeof a / sizeof a[0]);', a="24 6"),
        dict(id="r06.reverse-print", see="r06.walk", t="out", code="int a[] = {2, 4, 6, 8};\nfor (int i = 3; i >= 0; i--)\n    printf(\"%d\", a[i]);\nprintf(\"\\n\");", a="8642"),
        dict(id="r06.min-loop", see="r06.loops", t="out",
             code="int a[] = {4, 9, -1, 6, -1};\nint min = a[0], at = 0;\nfor (int i = 1; i < 5; i++)\n    if (a[i] < min) {\n        min = a[i];\n        at = i;\n    }\n" + r'printf("%d at %d\n", min, at);',
             a="-1 at 2"),
        dict(id="r06.shift-left", see="r06.shift", t="out",
             code="int a[5] = {1, 2, 3, 4, 5};\nfor (int i = 0; i < 4; i++)\n    a[i] = a[i + 1];\nfor (int i = 0; i < 5; i++)\n    printf(\"%d\", a[i]);\nprintf(\"\\n\");", a="23455"),
        dict(id="r06.shift-wrong", see="r06.shift", t="out",
             code="int a[5] = {6, 7, 8, 9, 10};\nfor (int i = 1; i < 5; i++)\n    a[i] = a[i - 1];\nfor (int i = 0; i < 5; i++)\n    printf(\"%d \", a[i]);\nprintf(\"\\n\");", a="6 6 6 6 6"),
        dict(id="r06.index-expr", see="r06.declare", t="out",
             code="int a[] = {10, 20, 30, 40, 50};\nint i = 1;\n" + r'printf("%d %d %d\n", a[i + 2], a[i] + 2, a[a[0] / 10 + 2]);', a="40 22 40"),
        dict(id="r06.2d-partial", see="r06.grid", t="out",
             code="int m[3][3] = {{1}, {2, 3}};\n" + r'printf("%d %d %d %d\n", m[0][0], m[0][1], m[1][1], m[2][2]);', a="1 0 3 0"),
        dict(id="r06.2d-flat", see="r06.grid", t="out", warn="-Wmissing-braces",
             code="int m[2][3] = {1, 2, 3, 4};\n" + r'printf("%d %d %d\n", m[0][2], m[1][0], m[1][2]);', a="3 4 0"),
        dict(id="r06.diagonals", see="r06.grid", t="out",
             code="int m[3][3] = {{1, 2, 3}, {4, 5, 6}, {7, 8, 9}}, s = 0;\nfor (int i = 0; i < 3; i++)\n    s += m[i][i] + m[i][2 - i];\n" + r'printf("%d\n", s);', a="30"),
        dict(id="r06.t8", see="r06.init", src="T8"),
        dict(id="r06.t9", see="r06.grid", src="T9"),
        dict(id="r06.t10", see="r06.walk", src="T10"),
        dict(id="r06.err-bounds", see="r06.bounds", err="c-bounds"),
        dict(id="r06.err-asan-stack", see="r06.bounds", err="c-asan-stack"),
        dict(id="r06.sum-avg", see="r06.loops", t="code",
             q="<code>int a[]</code> holds <code>int n</code> values. Print their sum and their average to 1 decimal, as <code>sum=18 avg=4.5</code>.",
             a="int sum = 0;\nfor (int i = 0; i < n; i++)\n    sum += a[i];\nprintf(\"sum=%d avg=%.1f\\n\", sum, (double)sum / n);",
             test="#include <stdio.h>\nint main(void) {\n    int a[] = {3, 5, 8, 2}, n = 4;\n    {a}\n    return 0;\n}\n", expect="sum=18 avg=4.5"),
        dict(id="r06.reverse", see="r06.loops", t="code", q="Reverse <code>int a[]</code> of length <code>n</code> in place, without a second array.",
             a="for (int i = 0, j = n - 1; i < j; i++, j--) {\n    int t = a[i];\n    a[i] = a[j];\n    a[j] = t;\n}",
             test=r"""#include <stdio.h>
int main(void) {
    int x[] = {1, 2, 3, 4, 5}, y[] = {7, 8, 9, 10};
    {
        int *a = x, n = 5;
        {a}
    }
    {
        int *a = y, n = 4;
        {a}
    }
    for (int i = 0; i < 5; i++) printf("%d", x[i]);
    printf(" ");
    for (int i = 0; i < 4; i++) printf("%d ", y[i]);
    printf("\n");
    return 0;
}
""", expect="54321 10 9 8 7"),
        dict(id="r06.above-avg", see="r06.loops", t="code",
             q="Set <code>int count</code> to how many elements of <code>int a[]</code> (length <code>n</code>) are strictly greater than the array's average.",
             a="long sum = 0;\nfor (int i = 0; i < n; i++)\n    sum += a[i];\ncount = 0;\nfor (int i = 0; i < n; i++)\n    if ((long)a[i] * n > sum)\n        count++;",
             test=r"""#include <stdio.h>
int main(void) {
    int a[] = {2, 9, 4, 7, 3, 1000}, n = 5, count;   /* a[5] is past the n elements: a loop that reads it gets a wrong average */
    {a}
    printf("%d\n", count);
    return 0;
}
""", expect="2"),
        dict(id="r06.transpose", see="r06.grid", t="code",
             q="Print the transpose of <code>int m[2][3]</code>: 3 rows of 2 numbers, each number followed by a space, a new line after each row.",
             a="for (int j = 0; j < 3; j++) {\n    for (int i = 0; i < 2; i++)\n        printf(\"%d \", m[i][j]);\n    printf(\"\\n\");\n}",
             test="#include <stdio.h>\nint main(void) {\n    int m[2][3] = {{1, 2, 3}, {4, 5, 6}};\n    {a}\n    return 0;\n}\n",
             expect="1 4\n2 5\n3 6"),
        dict(id="r01.to-binary", see="r06.chars", t="code",
             q="Print the non-negative <code>int n</code> in binary by repeated division by 2: store each remainder as a character, then print them in reverse. 0 prints as <code>0</code>.",
             a="char bits[32];\nint k = 0;\ndo {\n    bits[k++] = '0' + n % 2;\n    n /= 2;\n} while (n > 0);\nwhile (k > 0)\n    putchar(bits[--k]);",
             test=r"""#include <stdio.h>
int main(void) {
    int tests[] = {0, 1, 37, 255};
    for (int t = 0; t < 4; t++) {
        int n = tests[t];
        {a}
        putchar('\n');
    }
    return 0;
}
""", expect="0\n1\n100101\n11111111"),
    ]),
    dict(id="r07", title="Functions and scope", src="CSD101 Lec 11–12", mins="40 + 20", items=[
        dict(id="r07.prototype-why", see="r07.proto", t="mcq", q="When does a C file need a prototype such as <code>int sum(int, int);</code>?",
             opts=["When a call to sum comes before sum's definition in the file", "Always, for every function", "Only for functions that return void", "Only for functions with parameters"], a=0,
             proof=dict(code="#include <stdio.h>\nint main(void) {\n    printf(\"%d\\n\", sum(2, 3));\n    return 0;\n}\nint sum(int a, int b) { return a + b; }\n", error="implicit declaration of function")),
        dict(id="r07.gets", see="r07.lib", t="mcq", q="Why does a program that calls <code>gets(name)</code> fail to build with <code>gcc -std=c11</code>?",
             opts=["C11 removed gets: it cannot know the array's size, so long input overflows it", "gets needs `<string.h>`", "gets only reads numbers", "It builds: gets is the standard way to read a line"], a=0,
             proof=dict(code="char name[20];\ngets(name);\nputs(name);", error="implicit declaration of function")),
        dict(id="r07.return-one", see="r07.return", t="mcq", q="How many values can one <code>return</code> statement hand back to the caller?",
             opts=["One", "As many as you list, separated by commas", "None: results come back through printf", "Two"], a=0),
        dict(id="r07.array-param", see="r07.arrays", t="mcq", q="Which is true of <code>void f(int a[], int n)</code>, called as <code>f(v, 5)</code>?",
             opts=["`f` receives the address of `v[0]`, so setting `a[0]` changes `v[0]`", "`f` receives a copy of the whole array", "`f` can find the length as `sizeof a / sizeof a[0]`", "The call must be written `f(v[], 5)`"], a=0,
             proof=dict(code="#include <stdio.h>\nvoid f(int a[], int n) { a[0] = 9; (void)n; }\nint main(void) {\n    int v[5] = {1, 2, 3, 4, 5};\n    f(v, 5);\n    printf(\"%d\\n\", v[0]);\n    return 0;\n}\n", stdout="9")),
        dict(id="r07.deck-init", see="r07.arrays", t="mcq", q="The deck writes <code>int x[5];</code> and on the next line <code>x[] = {10, 20, 30, 40, 50};</code>. What happens?",
             opts=["A compile error: a brace list only works in the declaration", "`x` gets the five values", "Only `x[0]` is set", "It compiles with a warning"], a=0,
             proof=dict(code="int x[5];\nx[] = {10, 20, 30, 40, 50};", error="expected expression")),
        dict(id="r07.change-return", see="r07.value", t="out",
             code="#include <stdio.h>\n\nint change(int x)\n{\n    x = x * 3;\n    return x + 1;\n}\n\nint main(void)\n{\n    int x = 4, b;\n    b = change(x);\n    printf(\"%d %d\\n\", x, b);\n    return 0;\n}",
             a="4 13"),
        dict(id="r07.function1", see="r07.value", t="out",
             code="#include <stdio.h>\n\nint function1(int x)\n{\n    x = 3;\n    printf(\"Out1 = %d\\n\", x);\n    return x + 1;\n}\n\nint main(void)\n{\n    int x = 7, y;\n    y = function1(x);\n    printf(\"Out2 = %d\\n\", x);\n    printf(\"Out3 = %d\\n\", y);\n    return 0;\n}",
             a="Out1 = 3\nOut2 = 7\nOut3 = 4"),
        dict(id="r07.interchange", see="r07.value", t="out",
             code="#include <stdio.h>\n\nvoid interchange(int x, int y)\n{\n    int temp = x;\n    x = y;\n    y = temp;\n    printf(\"F: %d %d\\n\", x, y);\n}\n\nint main(void)\n{\n    int x = 3, y = 8;\n    interchange(x, y);\n    printf(\"M: %d %d\\n\", x, y);\n    return 0;\n}",
             a="F: 8 3\nM: 3 8"),
        dict(id="r07.block-scope", see="r07.locals", t="out",
             code="for (int i = 0; i < 3; i++) {\n    int x = 5;\n    x += i;\n    printf(\"%d\", x);\n}\nprintf(\"\\n\");", a="567"),
        dict(id="r07.shadow-block", see="r07.global", t="out", code="int x = 1;\n{\n    int x = 2;\n    x++;\n    printf(\"%d \", x);\n}\nprintf(\"%d\\n\", x);", a="3 1"),
        dict(id="r07.array-modify", see="r07.arrays", t="out",
             code="#include <stdio.h>\n\nvoid zero_even(int a[], int n)\n{\n    for (int i = 0; i < n; i += 2)\n        a[i] = 0;\n}\n\nint main(void)\n{\n    int v[] = {1, 2, 3, 4, 5};\n    zero_even(v, 5);\n    for (int i = 0; i < 5; i++)\n        printf(\"%d \", v[i]);\n    printf(\"\\n\");\n    return 0;\n}",
             a="0 2 0 4 0"),
        dict(id="r07.nested-calls", see="r07.call", t="out",
             code="#include <stdio.h>\n\nint sq(int x) { return x * x; }\nint add(int a, int b) { return a + b; }\n\nint main(void)\n{\n    printf(\"%d\\n\", add(sq(2), sq(add(1, 2))));\n    return 0;\n}",
             a="13"),
        dict(id="r07.global-modify", see="r07.global", t="out",
             code="#include <stdio.h>\n\nint count;\n\nvoid bump(int n)\n{\n    count += n;\n    n = 0;\n}\n\nint main(void)\n{\n    int n = 5;\n    bump(n);\n    bump(n);\n    printf(\"%d %d\\n\", count, n);\n    return 0;\n}",
             a="10 5"),
        dict(id="r07.half", see="r07.return", t="out",
             code="#include <stdio.h>\n\ndouble avg2(int a, int b)\n{\n    return (a + b) / 2;\n}\n\nint main(void)\n{\n    printf(\"%.1f\\n\", avg2(3, 4));\n    return 0;\n}",
             a="3.0"),
        dict(id="r07.t11", see="r07.value", src="T11"),
        dict(id="r07.t12", see="r07.static", src="T12"),
        dict(id="r07.t13", see="r07.global", src="T13"),
        dict(id="r07.err-undefref", see="r07.proto", err="c-undefref"),
        dict(id="r07.find-min", see="r07.arrays", t="code", q="Write <code>int find_min(int a[], int n)</code>, which returns the smallest of the n elements.",
             a="int find_min(int a[], int n)\n{\n    int min = a[0];\n    for (int i = 1; i < n; i++)\n        if (a[i] < min)\n            min = a[i];\n    return min;\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int x[] = {7, 3, 9, 3, 8}, y[] = {-4}, z[] = {5, -1, -9};
    printf("%d %d %d\n", find_min(x, 5), find_min(y, 1), find_min(z, 3));
    return 0;
}
""", expect="3 -4 -9"),
        dict(id="r07.is-prime-fn", see="r07.return", t="code", q="Write <code>int is_prime(int n)</code>, returning 1 if n is prime and 0 if not. 0 and 1 are not prime.",
             a="int is_prime(int n)\n{\n    if (n < 2)\n        return 0;\n    for (int i = 2; i * i <= n; i++)\n        if (n % i == 0)\n            return 0;\n    return 1;\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    for (int n = 0; n <= 30; n++)
        if (is_prime(n))
            printf("%d ", n);
    printf("\n");
    return 0;
}
""", expect="2 3 5 7 11 13 17 19 23 29"),
        dict(id="r07.power", see="r07.define", t="code", q="Write <code>long long power(int base, int exp)</code> for exp ≥ 0, with a loop and without <code>pow</code>. Anything to the power 0 is 1.",
             a="long long power(int base, int exp)\n{\n    long long r = 1;\n    for (int i = 0; i < exp; i++)\n        r *= base;\n    return r;\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    printf("%lld %lld %lld %lld\n", power(2, 10), power(7, 0), power(-3, 3), power(10, 15));
    return 0;
}
""", expect="1024 1 -27 1000000000000000"),
        dict(id="r07.gcd4", see="r07.build", t="code", q="<code>int gcd(int a, int b)</code> exists. Print the GCD of <code>n1, n2, n3, n4</code> in one statement.",
             a="printf(\"%d\\n\", gcd(gcd(n1, n2), gcd(n3, n4)));",
             test=r"""#include <stdio.h>
int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
int main(void) {
    int n1 = 12, n2 = 18, n3 = 30, n4 = 45;
    {a}
    return 0;
}
""", expect="3"),
        dict(id="r07.topdown-first", see="r07.topdown", t="mcq",
             q="In top-down design, what do you write first?",
             opts=["main, as calls to functions that do not exist yet", "The smallest function, then the ones that call it",
                   "Every variable that the program will need", "The whole program inside main, to split up later"], a=0),
        dict(id="r07.stub-out", see="r07.topdown", t="out",
             q="The finished <code>discount</code> will take 10 off a total under 200, and 50 off any other. Now it is still a stub. What does the program print?",
             code=r"""#include <stdio.h>

int pay(int total);
int discount(int total);

int main(void)
{
    printf("%d %d\n", pay(80), pay(300));
    return 0;
}

int pay(int total)
{
    return total - discount(total);
}

int discount(int total)
{
    return total > 0 ? 10 : 0;
}""", a="70 290"),
        dict(id="r07.day-of-year", see="r07.topdown", t="code",
             q="<code>int days_in(int m, int y)</code> exists and gives the number of days in month m of year y. Use it to write <code>int day_of_year(int d, int m, int y)</code>, which returns 1 for 1 January and 32 for 1 February.",
             a="int day_of_year(int d, int m, int y)\n{\n    int total = d;\n    for (int i = 1; i < m; i++)\n        total += days_in(i, y);\n    return total;\n}",
             test=r"""#include <stdio.h>
static int is_leap(int y) {
    return (y % 4 == 0 && y % 100 != 0) || y % 400 == 0;
}
static int days_in(int m, int y) {
    if (m == 2)
        return is_leap(y) ? 29 : 28;
    return m == 4 || m == 6 || m == 9 || m == 11 ? 30 : 31;
}
{a}
int main(void) {
    printf("%d %d %d ", day_of_year(1, 1, 2025), day_of_year(1, 2, 2025), day_of_year(1, 3, 2025));
    printf("%d %d %d\n", day_of_year(1, 3, 2024), day_of_year(31, 12, 2025), day_of_year(31, 12, 2024));
    return 0;
}
""", expect="1 32 60 61 365 366"),
    ]),
    dict(id="r08", title="Pointers", src="CSD101 Lec 13–14", mins="40 + 15", items=[
        dict(id="r08.decl-trap", see="r08.vars", t="mcq", q="<code>int* p, q;</code> What is <code>q</code>?",
             opts=["A plain `int`", "A pointer to `int`", "A compile error", "A pointer set equal to `p`"], a=0,
             proof=dict(code="int* p, q;\nq = 5;\np = &q;\n" + r'printf("%d %zu\n", *p, sizeof q);', stdout="5 4")),
        dict(id="r08.arr-increment", see="r08.arrays", t="mcq", q="<code>int arr[100];</code> Which line does <b>not</b> compile?",
             opts=["`arr++;`", "`int *p = arr; p++;`", "`arr[0]++;`", "`(*arr)++;`"], a=0,
             proof=dict(code="int arr[100] = {0};\narr++;", error="lvalue required as increment operand")),
        dict(id="r08.int-to-ptr", see="r08.vars", t="mcq", q="With gcc 16, what does <code>int *iptr; iptr = 50;</code> do?",
             opts=["A compile error: an int is not an address without a cast", "iptr points at address 50", "iptr points at a new int holding 50", "It compiles; reading `*iptr` gives 50"], a=0,
             proof=dict(code="int *iptr;\niptr = 50;\n" + r'printf("%p\n", (void *)iptr);', error="makes pointer from integer without a cast")),
        dict(id="r08.return-local", see="r08.dangle", t="mcq", q="What is wrong with <code>int *f(void) { int x = 5; return &amp;x; }</code>?",
             opts=["x is destroyed when f returns, so the caller gets a dangling address", "Nothing: the caller can read 5 through it", "A function cannot return a pointer", "It must be written `return *x;`"], a=0,
             proof=dict(code="#include <stdio.h>\nint *f(void) { int x = 5; return &x; }\nint main(void) { printf(\"%d\\n\", f() != 0); return 0; }\n", warns="-Wreturn-local-addr, -Wreturn-stack-address")),
        dict(id="r08.ptr-ops", see="r08.scale", t="mcq", q="<code>p1</code> and <code>p2</code> both point into the same <code>int</code> array. Which expression is <b>not</b> allowed?",
             opts=["`p1 + p2`", "`p2 - p1`", "`p1 + 3`", "`p1 < p2`"], a=0,
             proof=dict(code="int a[4];\nint *p1 = a, *p2 = a + 2;\nint *p3 = p1 + p2;\n(void)p3;", error="invalid operands to binary +")),
        dict(id="r08.deref-write", see="r08.deref", t="out",
             code="int c = 5, a, b;\nint *p = &c;\na = 4 * (c + 5);\nb = 4 * (*p + 5);\n*p = 7;\n" + r'printf("%d %d %d\n", a, b, c);', a="40 40 7"),
        dict(id="r08.var1-var2", see="r08.deref", t="out",
             code="int *iptr, var1, var2;\niptr = &var1;\n*iptr = 25;\n*iptr += 10;\nvar2 = *iptr;\niptr = &var2;\n*iptr += 20;\n" + r'printf("%d %d\n", var1, var2);', a="35 55"),
        dict(id="r08.copy-vs-alias", see="r08.deref", t="out",
             code="int x = 3;\nint *p = &x;\nint y = *p;\n*p = 8;\ny++;\n" + r'printf("%d %d %d\n", x, y, *p);', a="8 4 8"),
        dict(id="r08.sizeof-ptr", see="r08.arrays", t="out", code="double a[6];\ndouble *p = a;\n" + r'printf("%zu %zu %zu\n", sizeof a, sizeof p, sizeof *p);', a="48 8 8"),
        dict(id="r08.ptr-diff", see="r08.scale", t="out",
             code="int a[8];\nint *p = &a[1], *q = &a[6];\n" + r'printf("%d %d\n", (int)(q - p), (int)((char *)q - (char *)p));', a="5 20"),
        dict(id="r08.paren-incr", see="r08.incr", t="out",
             code="int a[] = {5, 10, 15};\nint *p = a;\nint v1 = (*p)++;\nint v2 = *p++;\nint v3 = ++*p;\n" + r'printf("%d %d %d %d\n", v1, v2, v3, a[0] + a[1]);', a="5 6 11 17"),
        dict(id="r08.walk", see="r08.arrays", t="out",
             code="int a[] = {2, 7, 1, 8, 2}, n = 5, best = 0;\nfor (int *p = a; p < a + n; p++)\n    if (*p > best)\n        best = *p;\n" + r'printf("%d\n", best);', a="8"),
        dict(id="r08.out-params", see="r08.swap", t="out",
             code="#include <stdio.h>\n\nvoid divide(int a, int b, int *q, int *r)\n{\n    *q = a / b;\n    *r = a % b;\n}\n\nint main(void)\n{\n    int q = 0, r = 0;\n    divide(29, 4, &q, &r);\n    printf(\"%d %d\\n\", q, r);\n    return 0;\n}",
             a="7 1"),
        dict(id="r08.ptr-to-ptr", see="r08.pp", t="out", code="int x = 7, y = 1;\nint *p = &x;\nint **pp = &p;\n*pp = &y;\n**pp = 4;\n" + r'printf("%d %d %d\n", x, y, *p);', a="7 4 4"),
        dict(id="r08.t14", see="r08.deref", src="T14"),
        dict(id="r08.t15", see="r08.arrays", src="T15"),
        dict(id="r08.t16", see="r08.incr", src="T16"),
        dict(id="r08.t17", see="r08.incr", src="T17"),
        dict(id="r08.t18", see="r08.swap", src="T18"),
        dict(id="r08.err-intconv", see="r08.vars", err="c-intconv"),
        dict(id="r08.err-incompat", see="r08.vars", err="c-incompat"),
        dict(id="r08.err-segv", see="r08.null", err="c-segv"),
        dict(id="r08.err-asan-segv", see="r08.null", err="c-asan-segv"),
        dict(id="r08.swap", see="r08.swap", t="code", q="Write <code>void swap(int *x, int *y)</code>, which exchanges the two ints it points to.",
             a="void swap(int *x, int *y)\n{\n    int t = *x;\n    *x = *y;\n    *y = t;\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int a = 1, b = 2, c[2] = {30, 40};
    swap(&a, &b);
    swap(&c[0], &c[1]);
    printf("%d %d %d %d\n", a, b, c[0], c[1]);
    return 0;
}
""", expect="2 1 40 30"),
        dict(id="r08.min-max", see="r08.swap", t="code",
             q="Write <code>void min_max(int a[], int n, int *min, int *max)</code>, storing the smallest and largest of the n elements through the two pointers.",
             a="void min_max(int a[], int n, int *min, int *max)\n{\n    *min = *max = a[0];\n    for (int i = 1; i < n; i++) {\n        if (a[i] < *min)\n            *min = a[i];\n        if (a[i] > *max)\n            *max = a[i];\n    }\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int v[] = {4, -2, 9, 0, 9, -7}, lo, hi;
    min_max(v, 6, &lo, &hi);
    printf("%d %d\n", lo, hi);
    min_max(v, 1, &lo, &hi);
    printf("%d %d\n", lo, hi);
    return 0;
}
""", expect="-7 9\n4 4"),
        dict(id="r08.reverse-ptr", see="r08.arrays", t="code", q="Reverse <code>int a[]</code> of length <code>n</code> in place using two pointers and no <code>[]</code> indexing.",
             a="int *lo = a, *hi = a + n - 1;\nwhile (lo < hi) {\n    int t = *lo;\n    *lo++ = *hi;\n    *hi-- = t;\n}",
             test=r"""#include <stdio.h>
int main(void) {
    int a[] = {1, 2, 3, 4, 5, 6}, n = 6;
    {a}
    for (int i = 0; i < 6; i++) printf("%d", a[i]);
    printf("\n");
    return 0;
}
""", expect="654321"),
        dict(id="r08.read-point", see="r08.swap", t="code", stdin="3 -4\n",
             q="Write <code>void read_point(int *x, int *y)</code>, which reads two ints with scanf straight into the caller's variables.",
             a="void read_point(int *x, int *y)\n{\n    scanf(\"%d %d\", x, y);\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int px = 0, py = 0;
    read_point(&px, &py);
    printf("%d %d\n", px, py);
    return 0;
}
""", expect="3 -4"),
    ]),
    dict(id="r09", title="Searching and sorting", src="CSD101 Lec 15–16", mins="42 + 20", items=[
        dict(id="r09.binary-needs", see="r09.binary", t="mcq", q="Binary search only works when the array is …",
             opts=["sorted", "of even length", "free of repeated values", "declared global"], a=0),
        dict(id="r09.binary-steps", see="r09.binary", t="mcq", q="In a sorted array of 1,000 ints, at most how many elements does binary search look at?",
             opts=["10", "500", "1,000", "32"], a=0,
             proof=dict(code="int a[1000];\nfor (int i = 0; i < 1000; i++) a[i] = i;\nint worst = 0;\nfor (int key = -1; key <= 1000; key++) {\n    int low = 0, high = 999, steps = 0;\n    while (low <= high) {\n        int mid = low + (high - low) / 2;\n        steps++;\n        if (a[mid] == key) break;\n        if (key < a[mid]) high = mid - 1; else low = mid + 1;\n    }\n    if (steps > worst) worst = steps;\n}\n" + r'printf("%d\n", worst);', stdout="10")),
        dict(id="r09.selection-pass", see="r09.select", t="mcq", q="Selection sort, ascending, on <code>64 25 12 22 11</code>. What is the array after the first pass?",
             opts=["11 25 12 22 64", "25 12 22 11 64", "11 64 25 12 22", "12 25 22 11 64"], a=0,
             proof=dict(code="int a[] = {64, 25, 12, 22, 11}, pos = 0;\nfor (int j = 1; j < 5; j++)\n    if (a[j] < a[pos]) pos = j;\nint t = a[0]; a[0] = a[pos]; a[pos] = t;\nfor (int i = 0; i < 5; i++) printf(\"%d \", a[i]);\nprintf(\"\\n\");", stdout="11 25 12 22 64")),
        dict(id="r09.bubble-pass", see="r09.bubble", t="mcq", q="Bubble sort, ascending, on <code>5 1 4 2 8</code>. What is the array after the first pass?",
             opts=["1 4 2 5 8", "1 2 4 5 8", "1 5 4 2 8", "1 4 5 2 8"], a=0,
             proof=dict(code="int a[] = {5, 1, 4, 2, 8};\nfor (int j = 0; j < 4; j++)\n    if (a[j] > a[j + 1]) { int t = a[j]; a[j] = a[j + 1]; a[j + 1] = t; }\nfor (int i = 0; i < 5; i++) printf(\"%d \", a[i]);\nprintf(\"\\n\");", stdout="1 4 2 5 8")),
        dict(id="r09.linear-first", see="r09.linear", t="out",
             code="int a[] = {4, 15, 8, 16, 23, 15}, n = 6, key = 15, at = -1;\nfor (int i = 0; i < n; i++)\n    if (a[i] == key) {\n        at = i;\n        break;\n    }\n" + r'printf("%d\n", at);', a="1"),
        dict(id="r09.linear-nobreak", see="r09.linear", t="out",
             code="int a[] = {4, 15, 8, 16, 23, 15}, n = 6, key = 15, at = -1;\nfor (int i = 0; i < n; i++)\n    if (a[i] == key)\n        at = i;\n" + r'printf("%d\n", at);', a="5"),
        dict(id="r09.binary-trace", see="r09.trace", t="out",
             code="int A[] = {3, 8, 12, 19, 25, 31, 40}, n = 7, k = 31;\nint low = 0, high = n - 1;\nwhile (low <= high) {\n    int mid = low + (high - low) / 2;\n    printf(\"%d %d %d\\n\", low, high, mid);\n    if (A[mid] == k)\n        break;\n    if (k < A[mid])\n        high = mid - 1;\n    else\n        low = mid + 1;\n}",
             a="0 6 3\n4 6 5"),
        dict(id="r09.binary-miss", see="r09.trace", t="out",
             code="int A[] = {3, 8, 12, 19, 25, 31, 40}, n = 7, k = 10;\nint low = 0, high = n - 1;\nwhile (low <= high) {\n    int mid = low + (high - low) / 2;\n    if (A[mid] == k)\n        break;\n    if (k < A[mid])\n        high = mid - 1;\n    else\n        low = mid + 1;\n}\n" + r'printf("%d %d\n", low, high);',
             a="2 1"),
        dict(id="r09.selection-two", see="r09.select", t="out",
             code="int a[] = {7, 12, 5, 15, 17, 9}, n = 6;\nfor (int i = 0; i < 2; i++) {\n    int pos = i;\n    for (int j = i + 1; j < n; j++)\n        if (a[j] < a[pos])\n            pos = j;\n    int t = a[i]; a[i] = a[pos]; a[pos] = t;\n}\nfor (int i = 0; i < n; i++)\n    printf(\"%d \", a[i]);\nprintf(\"\\n\");",
             a="5 7 12 15 17 9"),
        dict(id="r09.bubble-early", see="r09.bubble", t="out",
             code="int a[] = {1, 2, 4, 3, 5}, n = 5, passes = 0;\nfor (int i = 0; i < n - 1; i++) {\n    int swapped = 0;\n    passes++;\n    for (int j = 0; j < n - 1 - i; j++)\n        if (a[j] > a[j + 1]) {\n            int t = a[j]; a[j] = a[j + 1]; a[j + 1] = t;\n            swapped = 1;\n        }\n    if (!swapped)\n        break;\n}\n" + r'printf("%d\n", passes);',
             a="2"),
        dict(id="r09.insertion-two", see="r09.insert", t="out",
             code="int a[] = {5, 2, 4, 6, 1}, n = 5;\nfor (int i = 1; i <= 2; i++) {\n    int key = a[i], j = i - 1;\n    while (j >= 0 && a[j] > key) {\n        a[j + 1] = a[j];\n        j--;\n    }\n    a[j + 1] = key;\n}\nfor (int i = 0; i < n; i++)\n    printf(\"%d \", a[i]);\nprintf(\"\\n\");",
             a="2 4 5 6 1"),
        dict(id="r09.descending", see="r09.bubble", t="out",
             code="int a[] = {3, 9, 1, 7}, n = 4;\nfor (int i = 0; i < n - 1; i++)\n    for (int j = 0; j < n - 1 - i; j++)\n        if (a[j] < a[j + 1]) {\n            int t = a[j]; a[j] = a[j + 1]; a[j + 1] = t;\n        }\nfor (int i = 0; i < n; i++)\n    printf(\"%d \", a[i]);\nprintf(\"\\n\");",
             a="9 7 3 1"),
        dict(id="r09.t28", see="r09.binary", src="T28"),
        dict(id="r09.t29", see="r09.bubble", src="T29"),
        dict(id="r09.find", see="r09.linear", t="code", q="Write <code>int find(int a[], int n, int key)</code>, returning the index of the first element equal to key, or −1.",
             a="int find(int a[], int n, int key)\n{\n    for (int i = 0; i < n; i++)\n        if (a[i] == key)\n            return i;\n    return -1;\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int a[] = {7, 3, 9, 3, 5};   /* a[4] is past the 4 elements: a loop that reads it finds 5 */
    printf("%d %d %d %d\n", find(a, 4, 7), find(a, 4, 3), find(a, 4, 9), find(a, 4, 5));
    return 0;
}
""", expect="0 1 2 -1"),
        dict(id="r09.bin-search", see="r09.binary", t="code", q="Write <code>int bin_search(int a[], int n, int key)</code> for an ascending array, returning an index holding key, or −1.",
             a="int bin_search(int a[], int n, int key)\n{\n    int low = 0, high = n - 1;\n    while (low <= high) {\n        int mid = low + (high - low) / 2;\n        if (a[mid] == key)\n            return mid;\n        if (key < a[mid])\n            high = mid - 1;\n        else\n            low = mid + 1;\n    }\n    return -1;\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int a[] = {2, 5, 8, 12, 16, 23, 38};
    for (int k = 0; k <= 40; k++) {
        int r = bin_search(a, 7, k);
        if (r != -1) printf("%d@%d ", k, r);
    }
    printf("%d %d\n", bin_search(a, 1, 2), bin_search(a, 0, 2));
    return 0;
}
""", expect="2@0 5@1 8@2 12@3 16@4 23@5 38@6 0 -1"),
        dict(id="r09.selection-sort", see="r09.select", t="code", q="Write <code>void selection_sort(int a[], int n)</code>, sorting ascending with one swap per pass.",
             a="void selection_sort(int a[], int n)\n{\n    for (int i = 0; i < n - 1; i++) {\n        int pos = i;\n        for (int j = i + 1; j < n; j++)\n            if (a[j] < a[pos])\n                pos = j;\n        int t = a[i];\n        a[i] = a[pos];\n        a[pos] = t;\n    }\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int a[] = {29, -3, 10, 14, 37, 14, 0};
    selection_sort(a, 7);
    for (int i = 0; i < 7; i++) printf("%d ", a[i]);
    printf("\n");
    return 0;
}
""", expect="-3 0 10 14 14 29 37"),
        dict(id="r09.bubble-sort", see="r09.bubble", t="code", q="Write <code>void bubble_sort(int a[], int n)</code>, sorting ascending, and stopping as soon as a pass makes no swap.",
             a="void bubble_sort(int a[], int n)\n{\n    for (int i = 0; i < n - 1; i++) {\n        int swapped = 0;\n        for (int j = 0; j < n - 1 - i; j++)\n            if (a[j] > a[j + 1]) {\n                int t = a[j];\n                a[j] = a[j + 1];\n                a[j + 1] = t;\n                swapped = 1;\n            }\n        if (!swapped)\n            break;\n    }\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int a[] = {5, 1, 4, 2, 8, -6}, b[] = {1, 2, 3};
    bubble_sort(a, 6);
    bubble_sort(b, 3);
    for (int i = 0; i < 6; i++) printf("%d ", a[i]);
    for (int i = 0; i < 3; i++) printf("%d ", b[i]);
    printf("\n");
    return 0;
}
""", expect="-6 1 2 4 5 8 1 2 3"),
        dict(id="r09.error-kind", see="r09.testing", t="mcq",
             q="A program compiles with no warning, runs to the end, and prints an average of 2.00 where 2.50 is right. What kind of error is it?",
             opts=["A logic error: only a test finds it", "A compile error", "A run-time error", "No error: 2.00 is 2.50 rounded"], a=0),
        dict(id="r09.test-edge", see="r09.testing", t="mcq",
             q="A binary search uses <code>while (lo &lt; hi)</code> by mistake, in place of <code>lo &lt;= hi</code>. The array <code>a</code> is 2 5 9. Which test shows the bug?",
             opts=["`bin_search(a, 3, 2)` should be 0", "`bin_search(a, 3, 5)` should be 1", "`bin_search(a, 3, 7)` should be -1",
                   "`bin_search(a, 0, 5)` should be -1"], a=0,
             proof=dict(stdout="-1 1 -1 -1", code=r"""#include <stdio.h>
static int bin_search(const int a[], int n, int key) {
    int lo = 0, hi = n - 1;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] == key)
            return mid;
        if (a[mid] < key)
            lo = mid + 1;
        else
            hi = mid - 1;
    }
    return -1;
}
int main(void) {
    int a[] = {2, 5, 9};
    printf("%d %d %d %d\n", bin_search(a, 3, 2), bin_search(a, 3, 5), bin_search(a, 3, 7), bin_search(a, 0, 5));
    return 0;
}
""")),
        dict(id="r09.assert-false", see="r09.testing", t="mcq",
             q="n is 0 when the program reaches <code>assert(n &gt; 0);</code> What happens?",
             opts=["It prints the file, the line and `n > 0`, and stops", "It prints a warning and goes on to the next line",
                   "It sets n to 1 and goes on", "Nothing: `assert` works only inside a debugger"], a=0,
             proof=dict(ub="Assertion `n > 0' failed", code=r"""#include <assert.h>
#include <stdio.h>
int main(int argc, char *argv[]) {
    int n = argc - 1;
    (void)argv;
    assert(n > 0);
    printf("go\n");
    return 0;
}
""")),
        dict(id="r09.is-sorted", see="r09.testing", t="code",
             q="A sort needs a test. Write <code>int is_sorted(const int a[], int n)</code>: 1 if every element is at least as big as the one before it, otherwise 0. An empty array and an array of one element are sorted.",
             a="int is_sorted(const int a[], int n)\n{\n    for (int i = 1; i < n; i++)\n        if (a[i - 1] > a[i])\n            return 0;\n    return 1;\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int up[] = {1, 4, 4, 9}, last[] = {1, 4, 9, 8}, first[] = {5, 1, 2, 3}, one[] = {7};
    printf("%d %d %d ", is_sorted(up, 4), is_sorted(last, 4), is_sorted(first, 4));
    printf("%d %d\n", is_sorted(one, 1), is_sorted(one, 0));
    return 0;
}
""", expect="1 0 0 1 1"),
    ]),
    dict(id="r10", title="Strings", src="CSD101 Lec 17", mins="35 + 15", items=[
        dict(id="r10.strcmp-sign", see="r10.cmp", t="mcq", q="What does the C standard promise about the value of <code>strcmp(\"beautiful\", \"how\")</code>?",
             opts=["Only that it is negative", "That it is exactly −1", "That it is 'b' − 'h', which is −6", "That it is positive, because the first string is longer"], a=0,
             proof=dict(code=r'char s1[] = "beautiful", s2[] = "how";' + "\n" + r'printf("%d\n", strcmp(s1, s2) < 0);', stdout="1")),
        dict(id="r10.literal-write", see="r10.literal", t="mcq", q="<code>char *p = \"abc\"; p[0] = 'x';</code> What does C say about the second statement?",
             opts=["Undefined behaviour: a string literal must not be changed", "p now points at \"xbc\"", "A compile error", "It changes a private copy of the literal"], a=0),
        dict(id="r10.scanf-word", see="r10.io", t="mcq", q="<code>char name[20]; scanf(\"%19s\", name);</code> The user types <code>Ada Lovelace</code>. What is in name?",
             opts=["\"Ada\"", "\"Ada Lovelace\"", "\"Ada Lovelace\" and a new line", "Nothing: it needed `&name`"], a=0,
             proof=dict(code="char name[20];\nscanf(\"%19s\", name);\n" + r'printf("%s\n", name);', stdin="Ada Lovelace\n", stdout="Ada")),
        dict(id="r10.size-strlen", see="r10.size", t="out", code="char s[20] = \"hello\";\n" + r'printf("%zu %zu\n", sizeof s, strlen(s));', a="20 5"),
        dict(id="r10.embedded-null", see="r10.size", t="out", code="char s[] = \"ab\\0cd\";\n" + r'printf("%zu %zu %s\n", sizeof s, strlen(s), s + 3);', a="6 2 cd"),
        dict(id="r10.ex1", see="r10.deck-exercises", t="out",
             code="char s1[] = \"beautiful big sky country\", s2[] = \"how now brown cow\";\n" + r'printf("%zu %zu\n", strlen(s1), strlen(s2 + 8));' + "\nstrcpy(s1 + 10, s2 + 8);\nstrcat(s1, \"s!\");\n" + r'printf("%s\n", s1);',
             a="25 9\nbeautiful brown cows!"),
        dict(id="r10.ex3", see="r10.deck-exercises", t="out", code="char check[100] = \"12345678\\090\";\n" + r'printf("%zu\n", strlen(check));', a="8"),
        dict(id="r10.ex5", see="r10.cmp", t="out", warn="-Warray-compare, -Wtautological-compare",
             code="char str1[] = \"Hello\", str2[] = \"Hello\";\nif (str1 == str2)\n    printf(\"Equal\\n\");\nelse\n    printf(\"Unequal\\n\");", a="Unequal"),
        dict(id="r10.ptr-literal", see="r10.literal", t="out", code="char *p = \"abcd\";\n" + r'printf("%s %c %zu\n", p + 2, p[1], strlen(p + 4));', a="cd b 0"),
        dict(id="r10.count-char", see="r10.walk", t="out",
             code="char w[] = \"Mississippi\";\nint count = 0;\nfor (int i = 0; w[i] != '\\0'; i++)\n    if (w[i] == 's')\n        count++;\n" + r'printf("%d\n", count);', a="4"),
        dict(id="r10.cat-cpy", see="r10.lib", t="out",
             code="char buf[20] = \"C\";\nstrcat(buf, \"at\");\nstrcat(buf, \"s\");\nstrcpy(buf + 1, \"ow\");\n" + r'printf("%s %zu\n", buf, strlen(buf));', a="Cow 3"),
        dict(id="r10.fgets-keeps", see="r10.io", t="out", stdin="hi there\n",
             code="char line[20];\nfgets(line, sizeof line, stdin);\n" + r'printf("[%s] %zu\n", line, strlen(line));', a="[hi there\n] 9"),
        dict(id="r10.upper-loop", see="r10.walk", t="out",
             code="char s[] = \"c99 & C11\";\nfor (int i = 0; s[i]; i++)\n    if (s[i] >= 'a' && s[i] <= 'z')\n        s[i] = s[i] - 'a' + 'A';\n" + r'printf("%s\n", s);', a="C99 & C11"),
        dict(id="r10.strcmp-case", see="r10.cmp", t="out",
             code=r'printf("%d %d %d\n", strcmp("apple", "Apple") > 0, strcmp("app", "apple") < 0, strcmp("b", "abc") > 0);', a="1 1 1"),
        dict(id="r10.t19", see="r10.size", src="T19"),
        dict(id="r10.t20", see="r10.literal", src="T20"),
        dict(id="r10.t21", see="r10.cmp", src="T21"),
        dict(id="r10.my-strlen", see="r10.mine", t="code", q="Write <code>int my_strlen(const char *s)</code> without using <code>&lt;string.h&gt;</code>.",
             a="int my_strlen(const char *s)\n{\n    int n = 0;\n    while (s[n] != '\\0')\n        n++;\n    return n;\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    printf("%d %d %d\n", my_strlen("hello"), my_strlen(""), my_strlen("a b\tc"));
    return 0;
}
""", expect="5 0 5"),
        dict(id="r10.my-strcpy", see="r10.mine", t="code", q="Write <code>void my_strcpy(char *dst, const char *src)</code>, copying src into dst including its <code>'\\0'</code>.",
             a="void my_strcpy(char *dst, const char *src)\n{\n    while ((*dst++ = *src++) != '\\0')\n        ;\n}",
             test=r"""#include <stdio.h>
#include <string.h>
{a}
int main(void) {
    char buf[16] = "XXXXXXXXXXXXXXX";
    my_strcpy(buf, "copy");
    printf("%s %zu %c\n", buf, strlen(buf), buf[5]);
    my_strcpy(buf, "");
    printf("[%s]\n", buf);
    return 0;
}
""", expect="copy 4 X\n[]"),
        dict(id="r10.palindrome", see="r10.walk", t="code", q="Write <code>int is_palindrome(const char s[])</code>, returning 1 if s reads the same backwards and 0 if not. The empty string counts as a palindrome.",
             a="int is_palindrome(const char s[])\n{\n    int n = 0;\n    while (s[n] != '\\0')\n        n++;\n    for (int i = 0; i < n / 2; i++)\n        if (s[i] != s[n - 1 - i])\n            return 0;\n    return 1;\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    const char *w[] = {"level", "abba", "abc", "a", "", "ab"};
    for (int i = 0; i < 6; i++) printf("%d", is_palindrome(w[i]));
    printf("\n");
    return 0;
}
""", expect="110110"),
        dict(id="r10.shift2", see="r10.walk", t="code", q="Shift every lowercase letter in <code>char s[]</code> two places along the alphabet, in place: a→c, …, y→a, z→b. Leave other characters alone.",
             a="for (int i = 0; s[i] != '\\0'; i++)\n    if (s[i] >= 'a' && s[i] <= 'z')\n        s[i] = 'a' + (s[i] - 'a' + 2) % 26;",
             test=r"""#include <stdio.h>
int main(void) {
    char s[] = "xyz abc, Zoo!";
    {a}
    printf("%s\n", s);
    return 0;
}
""", expect="zab cde, Zqq!"),
        dict(id="r10.strip-newline", see="r10.io", t="code", stdin="first line\n",
             q="<code>fgets(line, sizeof line, stdin)</code> has just read into <code>char line[]</code>. Remove the trailing new line, if there is one.",
             a="line[strcspn(line, \"\\n\")] = '\\0';",
             test=r"""#include <stdio.h>
#include <string.h>
int main(void) {
    char line[40], full[8];
    fgets(line, sizeof line, stdin);
    {a}
    printf("[%s]\n", line);
    strcpy(full, "abc");          /* no new line in this one: must be left alone */
    {
        char *keep = line;
        char line[8];
        strcpy(line, full);
        {a}
        printf("[%s] %s\n", line, keep);
    }
    return 0;
}
""", expect="[first line]\n[abc] first line"),
    ]),
    dict(id="r11", title="Recursion", src="CSD101 Lec 19–20", mins="30 + 15", items=[
        dict(id="r11.base-case", see="r11.fact", t="mcq", q="What must a recursive function have so that it stops?",
             opts=["A base case that every chain of calls eventually reaches", "A `void` return type", "A `static` local variable", "A loop around the recursive call"], a=0),
        dict(id="r11.fact-zero", see="r11.never", t="mcq",
             q="<code>long fact(int n) { if (n == 1) return 1; return n * fact(n - 1); }</code> What happens for <code>fact(0)</code>?",
             opts=["n goes 0, −1, −2, … and never reaches 1, until the stack overflows", "It returns 1", "It returns 0", "A compile error"], a=0,
             proof=dict(code="#include <stdio.h>\nlong fact(int n) { if (n == 1) return 1; return n * fact(n - 1); }\nint main(void) { printf(\"%ld\\n\", fact(0)); return 0; }\n", ub="stack-overflow")),
        dict(id="r11.deck-gcd", see="r11.gcd", t="mcq",
             q="The deck defines gcd(m, m) = m, gcd(m, n) = gcd(m % n, n) when m &gt; n, and gcd(n, n % m) when m &lt; n. What happens for gcd(6, 3)?",
             opts=["It reaches gcd(0, 3), then computes 3 % 0: a division by zero", "It returns 3", "It returns 0", "It recurses forever without crashing"], a=0,
             proof=dict(code="#include <stdio.h>\nint gcd(int m, int n) { if (m == n) return m; if (m > n) return gcd(m % n, n); return gcd(n, n % m); }\nint main(void) { printf(\"%d\\n\", gcd(6, 3)); return 0; }\n", ub="division by zero")),
        dict(id="r11.fun-seven", see="r11.steps", t="out",
             code="#include <stdio.h>\n\nint fun(int n)\n{\n    if (n == 0)\n        return 1;\n    return 7 + fun(n - 2);\n}\n\nint main(void)\n{\n    printf(\"%d\\n\", fun(6));\n    return 0;\n}",
             a="22"),
        dict(id="r11.rec-ab", see="r11.steps", t="out",
             code="#include <stdio.h>\n\nint rec(int a, int b)\n{\n    if (a == 0)\n        return b;\n    return rec(a - 1, a + b);\n}\n\nint main(void)\n{\n    printf(\"%d\\n\", rec(3, 4));\n    return 0;\n}",
             a="10"),
        dict(id="r11.get-calls", see="r11.count", t="out",
             code="#include <stdio.h>\n\nint calls = 0;\n\nvoid get(int n)\n{\n    calls++;\n    if (n < 1)\n        return;\n    get(n - 1);\n    get(n - 3);\n}\n\nint main(void)\n{\n    get(5);\n    printf(\"%d\\n\", calls);\n    return 0;\n}",
             a="17"),
        dict(id="r11.print-after", see="r11.order", t="out",
             code="#include <stdio.h>\n\nvoid f(int n)\n{\n    if (n > 0) {\n        f(n - 2);\n        printf(\"%d \", n);\n    }\n}\n\nint main(void)\n{\n    f(7);\n    printf(\"\\n\");\n    return 0;\n}",
             a="1 3 5 7"),
        dict(id="r11.rev-digits", see="r11.order", t="out",
             code="#include <stdio.h>\n\nvoid rev(int n)\n{\n    if (n == 0)\n        return;\n    printf(\"%d\", n % 10);\n    rev(n / 10);\n}\n\nint main(void)\n{\n    rev(1204);\n    printf(\"\\n\");\n    return 0;\n}",
             a="4021"),
        dict(id="r11.halvings", see="r11.steps", t="out",
             code="#include <stdio.h>\n\nint depth(int n)\n{\n    if (n <= 1)\n        return 0;\n    return 1 + depth(n / 2);\n}\n\nint main(void)\n{\n    printf(\"%d %d\\n\", depth(40), depth(1));\n    return 0;\n}",
             a="5 0"),
        dict(id="r11.sum-array", see="r11.steps", t="out",
             code="#include <stdio.h>\n\nint sum(const int a[], int n)\n{\n    return n == 0 ? 0 : a[n - 1] + sum(a, n - 1);\n}\n\nint main(void)\n{\n    int a[] = {6, -2, 9, 4};\n    printf(\"%d %d\\n\", sum(a, 4), sum(a, 2));\n    return 0;\n}",
             a="17 4"),
        dict(id="r11.fib-calls", see="r11.fib", t="out",
             code="#include <stdio.h>\n\nint calls = 0;\n\nint fib(int n)\n{\n    calls++;\n    if (n < 2)\n        return n;\n    return fib(n - 1) + fib(n - 2);\n}\n\nint main(void)\n{\n    int f = fib(6);\n    printf(\"%d %d\\n\", f, calls);\n    return 0;\n}",
             a="8 25"),
        dict(id="r11.fast-power", see="r11.steps", t="out",
             code="#include <stdio.h>\n\nlong p(long b, int e)\n{\n    if (e == 0)\n        return 1;\n    long h = p(b, e / 2);\n    return e % 2 ? h * h * b : h * h;\n}\n\nint main(void)\n{\n    printf(\"%ld %ld\\n\", p(3, 5), p(2, 10));\n    return 0;\n}",
             a="243 1024"),
        dict(id="r11.t22", see="r11.fact", src="T22"),
        dict(id="r11.t23", see="r11.order", src="T23"),
        dict(id="r11.t24", see="r11.fib", src="T24"),
        dict(id="r11.fact-rec", see="r11.fact", t="code", q="Write <code>long fact(int n)</code> recursively for n ≥ 0. 0! is 1.",
             a="long fact(int n)\n{\n    if (n <= 1)\n        return 1;\n    return n * fact(n - 1);\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    printf("%ld %ld %ld %ld\n", fact(0), fact(1), fact(6), fact(15));
    return 0;
}
""", expect="1 1 720 1307674368000"),
        dict(id="r11.gcd-rec", see="r11.gcd", t="code", q="Write <code>int gcd(int a, int b)</code> recursively: gcd(a, 0) is a, and otherwise gcd(a, b) = gcd(b, a % b).",
             a="int gcd(int a, int b)\n{\n    if (b == 0)\n        return a;\n    return gcd(b, a % b);\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    printf("%d %d %d %d %d\n", gcd(45, 12), gcd(6, 3), gcd(3, 6), gcd(7, 0), gcd(17, 5));
    return 0;
}
""", expect="3 3 3 7 1"),
        dict(id="r11.digit-sum", see="r11.steps", t="code", q="Write <code>int digit_sum(int n)</code> recursively for n ≥ 0: the sum of n's decimal digits.",
             a="int digit_sum(int n)\n{\n    if (n < 10)\n        return n;\n    return n % 10 + digit_sum(n / 10);\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    printf("%d %d %d %d\n", digit_sum(0), digit_sum(7), digit_sum(573254), digit_sum(1000));
    return 0;
}
""", expect="0 7 26 1"),
        dict(id="r11.bs-rec", see="r11.steps", t="code",
             q="Write <code>int bs(const int a[], int lo, int hi, int key)</code>: a recursive binary search of the sorted range a[lo..hi], returning an index of key or −1.",
             a="int bs(const int a[], int lo, int hi, int key)\n{\n    if (lo > hi)\n        return -1;\n    int mid = lo + (hi - lo) / 2;\n    if (a[mid] == key)\n        return mid;\n    if (key < a[mid])\n        return bs(a, lo, mid - 1, key);\n    return bs(a, mid + 1, hi, key);\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int a[] = {1, 4, 9, 16, 25, 36};
    printf("%d %d %d %d\n", bs(a, 0, 5, 1), bs(a, 0, 5, 36), bs(a, 0, 5, 16), bs(a, 0, 5, 10));
    return 0;
}
""", expect="0 5 3 -1"),
        dict(id="r11.binary-rec", see="r11.order", t="code", q="Write <code>void binary(int n)</code>, printing n ≥ 0 in binary with recursion and no array. <code>binary(0)</code> prints <code>0</code>.",
             a="void binary(int n)\n{\n    if (n > 1)\n        binary(n / 2);\n    putchar('0' + n % 2);\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    int v[] = {0, 1, 2, 37, 255};
    for (int i = 0; i < 5; i++) { binary(v[i]); putchar(' '); }
    putchar('\n');
    return 0;
}
""", expect="0 1 10 100101 11111111"),
    ]),
    dict(id="r12", title="Structures", src="CSD101 Lec 21–22", mins="35 + 15", items=[
        dict(id="r12.single-quote", see="r12.init", t="mcq",
             q="<code>struct student { int roll; char name[20]; float marks; };</code> and the deck's <code>struct student s2 = {2, 'Jenny', 80.42};</code> What does s2.name hold?",
             opts=["Not \"Jenny\": 'Jenny' is an int constant, so name gets stray bytes and marks gets nothing", "\"Jenny\"", "\"J\"", "Nothing: it is a compile error"], a=0,
             proof=dict(code="struct student { int roll; char name[20]; float marks; };\nstruct student s2 = {2, 'Jenny', 80.42};\n" + r'printf("[%s] %.2f\n", s2.name, s2.marks);',
                        stdout="[yP] 0.00", warn="-Woverflow, -Wmultichar")),
        dict(id="r12.compare", see="r12.assign", t="mcq", q="<code>struct P { int x, y; } a, b;</code> Which tests whether a and b hold the same values?",
             opts=["`a.x == b.x && a.y == b.y`", "`a == b`", "`strcmp(a, b) == 0`", "`&a == &b`"], a=0,
             proof=dict(code="struct P { int x, y; } a = {1, 2}, b = {1, 2};\n" + r'printf("%d\n", a == b);', error="invalid operands to binary ==")),
        dict(id="r12.record-types", see="r12.assign", t="mcq",
             q="<code>struct R1 { int age; } r1;</code> and <code>struct R2 { int age; } r2;</code> have identical members. What does <code>r1 = r2;</code> do?",
             opts=["A compile error: R1 and R2 are different types", "Copies age across", "Compiles with a warning", "Copies nothing, silently"], a=0,
             proof=dict(code="struct R1 { int age; } r1;\nstruct R2 { int age; } r2 = {5};\nr1 = r2;", error="incompatible types when assigning")),
        dict(id="r12.arrow", see="r12.arrow", t="mcq", q="<code>struct student *p = &amp;s;</code> Which expression is s's roll member?",
             opts=["`p->roll`", "`p.roll`", "`*p.roll`", "`&p->roll`"], a=0,
             proof=dict(code="struct student { int roll; } s = {42};\nstruct student *p = &s;\n" + r'printf("%d %d\n", p->roll, (*p).roll);', stdout="42 42")),
        dict(id="r12.basic-access", see="r12.dot", t="out",
             code="struct student { char name[20]; int roll; } s = {\"Meera\", 101};\ns.roll += 5;\ns.name[0] = 'V';\n" + r'printf("%s %d %c\n", s.name, s.roll, s.name[2]);', a="Veera 106 e"),
        dict(id="r12.copy-member-array", see="r12.assign", t="out",
             code="struct T { int v[3]; } a = {{1, 2, 3}}, b;\nb = a;\nb.v[0] = 9;\n" + r'printf("%d %d %d\n", a.v[0], b.v[0], b.v[2]);', a="1 9 3"),
        dict(id="r12.designated", see="r12.init", t="out",
             code="struct pt { int x, y, z; } p = {.z = 5, .x = 1};\n" + r'printf("%d %d %d\n", p.x, p.y, p.z);', a="1 0 5"),
        dict(id="r12.table-best", see="r12.array", t="out",
             code="struct st { int roll; float marks; };\nstruct st s[3] = {{1, 72.5f}, {2, 88.0f}, {3, 88.0f}};\nint best = 0;\nfor (int i = 1; i < 3; i++)\n    if (s[i].marks > s[best].marks)\n        best = i;\n" + r'printf("%d %.1f\n", s[best].roll, s[best].marks);',
             a="2 88.0"),
        dict(id="r12.nested", see="r12.dot", t="out",
             code="struct date { int d, m, y; };\nstruct person { char name[10]; struct date dob; } p = {\"Ana\", {4, 9, 2003}};\np.dob.y++;\n" + r'printf("%s %02d/%02d/%d\n", p.name, p.dob.d, p.dob.m, p.dob.y);',
             a="Ana 04/09/2004"),
        dict(id="r12.ptr-modify", see="r12.pass", t="out",
             code="#include <stdio.h>\n\nstruct person { char name[10]; int age; };\n\nvoid older(struct person p) { p.age += 10; }\nvoid older_ptr(struct person *p) { p->age++; }\n\nint main(void)\n{\n    struct person a = {\"Ravi\", 20};\n    older(a);\n    older_ptr(&a);\n    older(a);\n    printf(\"%d\\n\", a.age);\n    return 0;\n}",
             a="21"),
        dict(id="r12.return-struct", see="r12.pass", t="out",
             code="#include <stdio.h>\n\nstruct P { int x, y; };\n\nstruct P make(int x, int y)\n{\n    struct P p = {x, y};\n    return p;\n}\n\nint main(void)\n{\n    struct P q = make(3, 4);\n    q.x *= 2;\n    printf(\"%d %d\\n\", q.x, q.y);\n    return 0;\n}",
             a="6 4"),
        dict(id="r12.typedef", see="r12.typedef", t="out",
             code="typedef struct { int num, den; } Frac;\nFrac f = {3, 4}, g = f;\ng.num = 1;\n" + r'printf("%d/%d %d/%d\n", f.num, f.den, g.num, g.den);', a="3/4 1/4"),
        dict(id="r12.padding", see="r12.size", t="out",
             code="struct A { char a; int b; char c; };\nstruct B { int b; char a; char c; };\n" + r'printf("%zu %zu\n", sizeof(struct A), sizeof(struct B));', a="12 8"),
        dict(id="r12.union", see="r12.union", t="out",
             code="union U { int i; unsigned char c[4]; } u;\nu.i = 0x01020304;\n" + r'printf("%zu %d %d\n", sizeof u, u.c[0], u.c[3]);', a="4 4 1"),
        dict(id="r12.t25", see="r12.pass", src="T25"),
        dict(id="r12.t26", see="r12.size", src="T26"),
        dict(id="r12.t27", see="r12.assign", src="T27"),
        dict(id="r12.err-nomember", see="r12.dot", err="c-nomember"),
        dict(id="r12.define-read", see="r12.define", t="code", stdin="Asha 17 8.6\n",
             q="Define <code>struct student</code> with a name (up to 19 characters), an <code>int roll</code> and a <code>float cgpa</code>. Read one student as <code>name roll cgpa</code> and print it as <code>Asha (17): 8.60</code>.",
             a="struct student {\n    char name[20];\n    int roll;\n    float cgpa;\n};\nstruct student s;\nscanf(\"%19s %d %f\", s.name, &s.roll, &s.cgpa);\nprintf(\"%s (%d): %.2f\\n\", s.name, s.roll, s.cgpa);",
             test="#include <stdio.h>\nint main(void) {\n    {a}\n    return 0;\n}\n", expect="Asha (17): 8.60"),
        dict(id="r12.find-roll", see="r12.pass", t="code",
             q="<code>struct student { char name[20]; int roll; float cgpa; };</code> Write <code>int find_roll(const struct student s[], int n, int roll)</code>, returning the index of the student with that roll, or −1.",
             a="int find_roll(const struct student s[], int n, int roll)\n{\n    for (int i = 0; i < n; i++)\n        if (s[i].roll == roll)\n            return i;\n    return -1;\n}",
             test=r"""#include <stdio.h>
struct student { char name[20]; int roll; float cgpa; };
{a}
int main(void) {
    struct student s[] = {{"Asha", 17, 8.6f}, {"Bo", 4, 7.1f}, {"Cyd", 30, 9.2f}, {"Dev", 5, 6.0f}};   /* s[3] is past the 3 students: a loop that reads it finds roll 5 */
    printf("%d %d %d\n", find_roll(s, 3, 4), find_roll(s, 3, 30), find_roll(s, 3, 5));
    return 0;
}
""", expect="1 2 -1"),
        dict(id="r12.sort-marks", see="r12.array", t="code",
             q="<code>struct st { int roll; float marks; };</code> Sort <code>struct st s[]</code> of length n by marks, highest first, swapping whole structs.",
             a="for (int i = 0; i < n - 1; i++)\n    for (int j = 0; j < n - 1 - i; j++)\n        if (s[j].marks < s[j + 1].marks) {\n            struct st t = s[j];\n            s[j] = s[j + 1];\n            s[j + 1] = t;\n        }",
             test=r"""#include <stdio.h>
struct st { int roll; float marks; };
int main(void) {
    struct st s[] = {{1, 72.5f}, {2, 88.0f}, {3, 64.5f}, {4, 91.0f}, {5, 70.0f}};
    int n = 5;
    {a}
    for (int i = 0; i < n; i++) printf("%d ", s[i].roll);
    printf("\n");
    return 0;
}
""", expect="4 2 1 5 3"),
        dict(id="r12.midpoint", see="r12.pass", t="code",
             q="<code>struct point { double x, y; };</code> Write <code>struct point midpoint(struct point a, struct point b)</code>.",
             a="struct point midpoint(struct point a, struct point b)\n{\n    struct point m;\n    m.x = (a.x + b.x) / 2;\n    m.y = (a.y + b.y) / 2;\n    return m;\n}",
             test=r"""#include <stdio.h>
struct point { double x, y; };
{a}
int main(void) {
    struct point p = {0, 0}, q = {4, 6}, r = {-3, 1.5};
    struct point m = midpoint(p, q), k = midpoint(q, r);
    printf("%.2f %.2f %.2f %.2f\n", m.x, m.y, k.x, k.y);
    return 0;
}
""", expect="2.00 3.00 0.50 3.75"),
    ]),
    dict(id="r13", title="Memory you ask for: malloc and free", src="K&R ch. 5–7 · beyond CSD101", mins="35 + 15", items=[
        dict(id="r13.sizeof-idiom", see="r13.malloc", t="mcq", q="<code>double *d;</code> Which call allocates room for n doubles, and stays right if d's type changes later?",
             opts=["`d = malloc(n * sizeof *d);`", "`d = malloc(n);`", "`d = malloc(sizeof d);`", "`d = malloc(n * sizeof(int));`"], a=0),
        dict(id="r13.realloc-fail", see="r13.realloc", t="mcq", q="<code>q = realloc(p, huge);</code> fails and returns NULL. What has happened to the block p points to?",
             opts=["Nothing: it is still allocated and unchanged, so p must still be freed", "realloc freed it, as the deck says", "It was shrunk to fit", "Its contents were cleared"], a=0,
             proof=dict(code="int *p = malloc(4 * sizeof *p);\nif (p == NULL) return 1;\np[0] = 7;\nint *q = realloc(p, (size_t)-1);\n" + r'printf("%d %d\n", q == NULL, p[0]);' + "\nfree(p);",
                        stdout="1 7", warn="-Walloc-size-larger-than")),
        dict(id="r13.after-free", see="r13.free", t="mcq", q="After <code>free(p);</code>, what is true of p?",
             opts=["It still holds the old address, but the memory is no longer yours to use", "It is set to NULL", "It points at zeroed memory", "Using `*p` gives the last value stored"], a=0),
        dict(id="r13.strdup-size", see="r13.return", t="mcq", q="To copy the string s into new memory, how many bytes must you ask malloc for?",
             opts=["`strlen(s) + 1`", "`strlen(s)`", "`sizeof s`", "`sizeof(char *)`"], a=0),
        dict(id="r13.free-null", see="r13.free", t="mcq", q="What does <code>free(NULL);</code> do?",
             opts=["Nothing: the standard defines it as a no-op", "Crashes", "Undefined behaviour", "Frees the most recent block"], a=0,
             proof=dict(code="int *p = NULL;\nfree(p);\n" + r'printf("ok\n");', stdout="ok")),
        dict(id="r13.basic", see="r13.malloc", t="out",
             code="int n = 4;\nint *a = malloc(n * sizeof *a);\nif (a == NULL) return 1;\nfor (int i = 0; i < n; i++)\n    a[i] = (i + 1) * 10;\na[n - 1] += a[0];\n" + r'printf("%d %d\n", a[1], a[3]);' + "\nfree(a);", a="20 50"),
        dict(id="r13.calloc", see="r13.calloc", t="out",
             code="int *c = calloc(5, sizeof *c);\nif (c == NULL) return 1;\nc[2] = 9;\nint sum = 0;\nfor (int i = 0; i < 5; i++)\n    sum += c[i];\n" + r'printf("%d %d\n", sum, c[4]);' + "\nfree(c);", a="9 0"),
        dict(id="r13.realloc-keeps", see="r13.realloc", t="out",
             code="int *p = malloc(2 * sizeof *p);\nif (p == NULL) return 1;\np[0] = 3; p[1] = 4;\nint *q = realloc(p, 5 * sizeof *p);\nif (q == NULL) { free(p); return 1; }\np = q;\np[4] = p[0] + p[1];\n" + r'printf("%d %d %d\n", p[0], p[1], p[4]);' + "\nfree(p);", a="3 4 7"),
        dict(id="r13.sizeof-heap", see="r13.malloc", t="out",
             code="int fixed[10];\nint *heap = malloc(10 * sizeof *heap);\nif (heap == NULL) return 1;\n" + r'printf("%zu %zu\n", sizeof fixed, sizeof heap);' + "\nfree(heap);", a="40 8"),
        dict(id="r13.strdup", see="r13.return", t="out",
             code="#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n\nchar *dup(const char *s)\n{\n    char *c = malloc(strlen(s) + 1);\n    if (c != NULL)\n        strcpy(c, s);\n    return c;\n}\n\nint main(void)\n{\n    char orig[] = \"heap\";\n    char *copy = dup(orig);\n    if (copy == NULL) return 1;\n    copy[0] = 'k';\n    printf(\"%s %s\\n\", orig, copy);\n    free(copy);\n    return 0;\n}",
             a="heap keap"),
        dict(id="r13.grow", see="r13.grow", t="out", stdin="5 1 9 2 8\n",
             code="int cap = 1, n = 0, x, grows = 0;\nint *a = malloc(cap * sizeof *a);\nif (a == NULL) return 1;\nwhile (scanf(\"%d\", &x) == 1) {\n    if (n == cap) {\n        int *b = realloc(a, 2 * cap * sizeof *a);\n        if (b == NULL) { free(a); return 1; }\n        a = b;\n        cap *= 2;\n        grows++;\n    }\n    a[n++] = x;\n}\n" + r'printf("%d %d %d\n", n, cap, grows);' + "\nfree(a);",
             a="5 8 3"),
        dict(id="r13.err-uaf", see="r13.free", err="c-asan-uaf"),
        dict(id="r13.err-leak", see="r13.leak", err="c-leak"),
        dict(id="r13.make-array", see="r13.return", t="code",
             q="Write <code>int *make_array(int n, int value)</code>: allocate n ints, set each to value, return the pointer — or NULL if malloc fails. The caller frees it.",
             a="int *make_array(int n, int value)\n{\n    int *a = malloc(n * sizeof *a);\n    if (a == NULL)\n        return NULL;\n    for (int i = 0; i < n; i++)\n        a[i] = value;\n    return a;\n}",
             test=r"""#include <stdio.h>
#include <stdlib.h>
{a}
int main(void) {
    int *a = make_array(4, 7);
    if (a == NULL) return 1;
    printf("%d %d\n", a[0], a[3]);
    free(a);
    return 0;
}
""", expect="7 7"),
        dict(id="r13.my-strdup", see="r13.return", t="code",
             q="Write <code>char *my_strdup(const char *s)</code>, returning a new heap copy of s, or NULL if malloc fails.",
             a="char *my_strdup(const char *s)\n{\n    char *c = malloc(strlen(s) + 1);\n    if (c == NULL)\n        return NULL;\n    strcpy(c, s);\n    return c;\n}",
             test=r"""#include <stdio.h>
#include <stdlib.h>
#include <string.h>
{a}
int main(void) {
    char *a = my_strdup("pointer"), *b = my_strdup("");
    if (a == NULL || b == NULL) return 1;
    a[0] = 'P';
    printf("%s [%s] %zu\n", a, b, strlen(a));
    free(a);
    free(b);
    return 0;
}
""", expect="Pointer [] 7"),
        dict(id="r13.safe-grow", see="r13.realloc", t="code",
             q="<code>int *a</code> holds a heap block of <code>cap</code> ints. Double its capacity with realloc so that, if realloc fails, a still points at the old block. Set <code>ok</code> to 1 on success, 0 on failure.",
             a="int *bigger = realloc(a, 2 * cap * sizeof *a);\nif (bigger == NULL) {\n    ok = 0;\n} else {\n    a = bigger;\n    cap *= 2;\n    ok = 1;\n}",
             test=r"""#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int cap = 3, ok = -1;
    int *a = malloc(cap * sizeof *a);
    if (a == NULL) return 1;
    a[0] = 11;
    {a}
    a[cap - 1] = 66;
    printf("%d %d %d %d\n", ok, cap, a[0], a[cap - 1]);
    free(a);
    return 0;
}
""", expect="1 6 11 66"),
        dict(id="r13.matrix", see="r13.malloc", t="code",
             q="Allocate an <code>rows × cols</code> grid of ints as one block of <code>rows * cols</code> ints in <code>int *g</code>, and set the element at row r, column c to <code>r * 10 + c</code>. (The test frees it.)",
             a="int *g = malloc(rows * cols * sizeof *g);\nif (g == NULL)\n    return 1;\nfor (int r = 0; r < rows; r++)\n    for (int c = 0; c < cols; c++)\n        g[r * cols + c] = r * 10 + c;",
             test=r"""#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int rows = 3, cols = 4;
    {a}
    printf("%d %d %d\n", g[0], g[1 * cols + 2], g[2 * cols + 3]);
    free(g);
    return 0;
}
""", expect="0 12 23"),
    ]),
    dict(id="r14", title="Files and the command line", src="K&R ch. 7 · CSD101 week 12 plan, no deck", mins="42 + 20", items=[
        dict(id="r14.getc-int", see="r14.fgetc", t="mcq", q="Why must the variable holding <code>fgetc(f)</code>'s result be an <code>int</code>, not a <code>char</code>?",
             opts=["EOF must be a value different from every one of the 256 possible bytes", "fgetc returns a pointer", "A char cannot hold letters", "It need not: a char works the same"], a=0),
        dict(id="r14.mode-w", see="r14.open", t="mcq", q="<code>log.txt</code> has 10 lines. A program runs <code>fopen(\"log.txt\", \"w\")</code>, writes one line and closes it. How many lines does the file have now?",
             opts=["1: \"w\" empties the file when it opens", "11: writes go at the end", "10: fopen fails because the file exists", "10: the new line overwrites the first"], a=0,
             proof=dict(code="FILE *f = fopen(\"log.txt\", \"w\");\nif (f == NULL) return 1;\nfor (int i = 0; i < 10; i++) fprintf(f, \"line %d\\n\", i);\nfclose(f);\nf = fopen(\"log.txt\", \"w\");\nif (f == NULL) return 1;\nfputs(\"new\\n\", f);\nfclose(f);\nf = fopen(\"log.txt\", \"r\");\nif (f == NULL) return 1;\nint c, lines = 0;\nwhile ((c = fgetc(f)) != EOF) if (c == '\\n') lines++;\nfclose(f);\n" + r'printf("%d\n", lines);', stdout="1")),
        dict(id="r14.argc", see="r14.args", t="mcq", q="The program is run as <code>./prog in.txt 5</code>. What are <code>argc</code> and <code>argv[1]</code>?",
             opts=["3 and \"in.txt\"", "2 and \"in.txt\"", "3 and \"./prog\"", "2 and \"5\""], a=0,
             proof=dict(code="#include <stdio.h>\nint main(int argc, char *argv[]) {\n    printf(\"%d %s\\n\", argc, argv[1]);\n    return 0;\n}\n", args=["in.txt", "5"], stdout="3 in.txt")),
        dict(id="r14.feof-trap", see="r14.feof", t="mcq",
             q="A file holds two lines, <code>a</code> and <code>b</code>. What does this print?<pre class=\"code\"><code>while (!feof(f)) {\n    fgets(buf, sizeof buf, f);\n    printf(\"%s\", buf);\n}</code></pre>",
             opts=["a, b, then b again", "a and b", "a only", "Nothing"], a=0,
             proof=dict(code="FILE *f = fopen(\"ab.txt\", \"w\");\nif (f == NULL) return 1;\nfputs(\"a\\nb\\n\", f);\nfclose(f);\nf = fopen(\"ab.txt\", \"r\");\nif (f == NULL) return 1;\nchar buf[16];\nwhile (!feof(f)) {\n    fgets(buf, sizeof buf, f);\n    printf(\"%s\", buf);\n}\nfclose(f);", stdout="a\nb\nb")),
        dict(id="r14.write-read", see="r14.write", t="out",
             code="FILE *f = fopen(\"n.txt\", \"w\");\nif (f == NULL) return 1;\nfor (int i = 1; i <= 4; i++)\n    fprintf(f, \"%d\\n\", i * i);\nfclose(f);\nf = fopen(\"n.txt\", \"r\");\nif (f == NULL) return 1;\nint x, sum = 0;\nwhile (fscanf(f, \"%d\", &x) == 1)\n    sum += x;\nfclose(f);\n" + r'printf("%d\n", sum);', a="30"),
        dict(id="r14.append", see="r14.open", t="out",
             code="FILE *f = fopen(\"a.txt\", \"w\");\nif (f == NULL) return 1;\nfputs(\"one\\n\", f);\nfclose(f);\nf = fopen(\"a.txt\", \"a\");\nif (f == NULL) return 1;\nfputs(\"two\\n\", f);\nfclose(f);\nf = fopen(\"a.txt\", \"r\");\nif (f == NULL) return 1;\nchar line[16];\nint n = 0;\nwhile (fgets(line, sizeof line, f) != NULL)\n    n++;\nfclose(f);\n" + r'printf("%d %s", n, line);', a="2 two"),
        dict(id="r14.count-chars", see="r14.fgetc", t="out",
             code="FILE *f = fopen(\"t.txt\", \"w\");\nif (f == NULL) return 1;\nfputs(\"hi\\nyou\\n\", f);\nfclose(f);\nf = fopen(\"t.txt\", \"r\");\nif (f == NULL) return 1;\nint c, chars = 0, lines = 0;\nwhile ((c = fgetc(f)) != EOF) {\n    chars++;\n    if (c == '\\n')\n        lines++;\n}\nfclose(f);\n" + r'printf("%d %d\n", chars, lines);', a="7 2"),
        dict(id="r14.fscanf-stop", see="r14.lines", t="out",
             code="FILE *f = fopen(\"d.txt\", \"w\");\nif (f == NULL) return 1;\nfputs(\"4 8 15 16 ? 23 42\\n\", f);\nfclose(f);\nf = fopen(\"d.txt\", \"r\");\nif (f == NULL) return 1;\nint x, count = 0, last = 0;\nwhile (fscanf(f, \"%d\", &x) == 1) {\n    count++;\n    last = x;\n}\nfclose(f);\n" + r'printf("%d %d\n", count, last);', a="4 16"),
        dict(id="r14.argv-sum", see="r14.args", t="out", args=["3", "4", "5"],
             code="#include <stdio.h>\n#include <stdlib.h>\n\nint main(int argc, char *argv[])\n{\n    int sum = 0;\n    for (int i = 1; i < argc; i++)\n        sum += atoi(argv[i]);\n    printf(\"%d %d\\n\", argc, sum);\n    return 0;\n}",
             a="4 12"),
        dict(id="r14.missing-file", see="r14.exit", t="out",
             code="#include <stdio.h>\n#include <string.h>\n#include <errno.h>\n\nint main(void)\n{\n    FILE *f = fopen(\"missing.txt\", \"r\");\n    if (f == NULL) {\n        printf(\"%d %s\\n\", f == NULL, strerror(errno));\n        return 1;\n    }\n    fclose(f);\n    return 0;\n}",
             a="1 No such file or directory"),
        dict(id="r14.stdin-words", see="r14.streams", t="out", stdin="to be\nor not to be\n",
             code="char w[32];\nint n = 0, longest = 0;\nwhile (scanf(\"%31s\", w) == 1) {\n    n++;\n    if ((int)strlen(w) > longest)\n        longest = (int)strlen(w);\n}\n" + r'printf("%d %d\n", n, longest);', a="6 3"),
        dict(id="r14.count-lines", see="r14.fgetc", t="code",
             q="Write <code>int count_lines(const char *path)</code>: the number of <code>'\\n'</code> characters in the file, or −1 if it cannot be opened.",
             a="int count_lines(const char *path)\n{\n    FILE *f = fopen(path, \"r\");\n    if (f == NULL)\n        return -1;\n    int c, n = 0;\n    while ((c = fgetc(f)) != EOF)\n        if (c == '\\n')\n            n++;\n    fclose(f);\n    return n;\n}",
             test=r"""#include <stdio.h>
{a}
int main(void) {
    FILE *f = fopen("x.txt", "w");
    if (f == NULL) return 1;
    fputs("a\nbb\n\nccc\n", f);
    fclose(f);
    printf("%d %d\n", count_lines("x.txt"), count_lines("nope.txt"));
    return 0;
}
""", expect="4 -1"),
        dict(id="r14.copy-upper", see="r14.fgetc", t="code",
             q="Copy <code>in.txt</code> to <code>out.txt</code>, character by character with <code>fgetc</code> and <code>fputc</code>, turning letters into capitals with <code>toupper</code>. Check both fopen calls.",
             a="FILE *in = fopen(\"in.txt\", \"r\");\nif (in == NULL)\n    return 1;\nFILE *out = fopen(\"out.txt\", \"w\");\nif (out == NULL) {\n    fclose(in);\n    return 1;\n}\nint c;\nwhile ((c = fgetc(in)) != EOF)\n    fputc(toupper(c), out);\nfclose(in);\nfclose(out);",
             test=r"""#include <stdio.h>
#include <ctype.h>
int main(void) {
    FILE *t = fopen("in.txt", "w");
    if (t == NULL) return 1;
    fputs("Hello, file 42!\nbye\n", t);
    fclose(t);
    {
        {a}
    }
    t = fopen("out.txt", "r");
    if (t == NULL) return 1;
    int c;
    while ((c = fgetc(t)) != EOF) putchar(c);
    fclose(t);
    return 0;
}
""", expect="HELLO, FILE 42!\nBYE"),
        dict(id="r14.args-max", see="r14.args", t="code", args=["7", "-3", "12", "5"],
             q="Write <code>int main(int argc, char *argv[])</code> that prints the largest of its integer arguments, or <code>no numbers</code> if there are none.",
             a="#include <stdio.h>\n#include <stdlib.h>\n\nint main(int argc, char *argv[])\n{\n    if (argc < 2) {\n        printf(\"no numbers\\n\");\n        return 1;\n    }\n    int max = atoi(argv[1]);\n    for (int i = 2; i < argc; i++)\n        if (atoi(argv[i]) > max)\n            max = atoi(argv[i]);\n    printf(\"%d\\n\", max);\n    return 0;\n}",
             test="{a}\n", expect="12"),
        dict(id="r14.bin-size", see="r14.binary", t="mcq",
             q="The int 1000000 is saved twice: with <code>fprintf(f, \"%d\", n)</code> in a text file, and with <code>fwrite(&amp;n, sizeof n, 1, f)</code> in a binary file. How many bytes does each file hold?",
             opts=["7 as text, 4 as binary", "4 as text, 7 as binary", "4 in both", "7 in both"], a=0,
             proof=dict(stdout="7 4", code=r"""int n = 1000000, text = 0, bin = 0;
FILE *f = fopen("n.txt", "w");
if (f == NULL) return 1;
fprintf(f, "%d", n);
fclose(f);
f = fopen("n.bin", "wb");
if (f == NULL) return 1;
fwrite(&n, sizeof n, 1, f);
fclose(f);
f = fopen("n.txt", "rb");
if (f == NULL) return 1;
while (fgetc(f) != EOF) text++;
fclose(f);
f = fopen("n.bin", "rb");
if (f == NULL) return 1;
while (fgetc(f) != EOF) bin++;
fclose(f);
printf("%d %d\n", text, bin);""")),
        dict(id="r14.fread-count", see="r14.binary", t="out",
             code=r"""int a[5] = {1, 2, 3, 4, 5}, buf[2];
FILE *f = fopen("five.bin", "wb");
if (f == NULL) return 1;
fwrite(a, sizeof a[0], 5, f);
fclose(f);

f = fopen("five.bin", "rb");
if (f == NULL) return 1;
size_t got;
while ((got = fread(buf, sizeof buf[0], 2, f)) > 0)
    printf("%zu ", got);
fclose(f);
printf("last %d\n", buf[0]);""", a="2 2 1 last 5"),
        dict(id="r14.seek-record", see="r14.binary", t="out",
             code=r"""int a[4] = {10, 20, 30, 40}, x = 0, y = 0;
FILE *f = fopen("four.bin", "wb");
if (f == NULL) return 1;
fwrite(a, sizeof a[0], 4, f);
fclose(f);

f = fopen("four.bin", "rb");
if (f == NULL) return 1;
fseek(f, 2 * (long)sizeof x, SEEK_SET);
size_t one = fread(&x, sizeof x, 1, f);
size_t two = fread(&y, sizeof y, 1, f);
fclose(f);
printf("%zu %zu %d %d\n", one, two, x, y);""", a="1 1 30 40"),
        dict(id="r14.load-records", see="r14.binary", t="code",
             q="<code>struct item { char code[8]; int qty; };</code> is defined. Write <code>int load(const char *name, struct item v[], int max)</code>: read up to <code>max</code> records from the binary file <code>name</code> into <code>v</code>, and return how many were read. Return 0 if the file does not open. Close the file.",
             a="int load(const char *name, struct item v[], int max)\n{\n    FILE *f = fopen(name, \"rb\");\n    if (f == NULL)\n        return 0;\n    int n = 0;\n    while (n < max && fread(&v[n], sizeof v[n], 1, f) == 1)\n        n++;\n    fclose(f);\n    return n;\n}",
             test=r"""#include <stdio.h>
struct item { char code[8]; int qty; };
{a}
int main(void) {
    struct item out[3] = {{"nut", 40}, {"bolt", 25}, {"cog", 6}}, in[5] = {{"", 0}};
    FILE *f = fopen("stock.bin", "wb");
    if (f == NULL) return 1;
    fwrite(out, sizeof out[0], 3, f);
    fclose(f);
    int n = load("stock.bin", in, 5);
    printf("%d %s %d %s %d %d\n", n, in[0].code, in[0].qty, in[2].code, in[2].qty, in[3].qty);
    struct item few[3] = {{"", 0}};
    n = load("stock.bin", few, 2);
    printf("%d %s %d\n", n, few[1].code, few[2].qty);
    printf("%d\n", load("missing.bin", in, 5));
    return 0;
}
""", expect="3 nut 40 cog 6 0\n2 bolt 0\n0"),
    ]),
]
