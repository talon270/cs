"""Mock papers for the C drill (PLAN-c-drill-exam.md B3, D3, D4, D6).

A paper is timed and marked like a printed one: every question on one page,
one answer box per part, each box with its own marks and no partial credit
inside a box. Every program here is new, modelled on a past paper's question
type and the trap it sets, never on its text; `verify_drill.py --content`
fails the build if one shares 3 consecutive lines with any paper on disk or
with any card. Its answers are what gcc and clang print, checked by the same
machinery as the output cards.

  · ids are mN.slug and are never renamed: a sitting stores answers by id
  · see  — the idea a missed question links to (B2's addresses)
  · out  — the program's whole output is the parts' answers, one line each,
           so a two-box question prints two lines
  · blank — `a` and `alt` are the accepted forms, spaces ignored; `test` runs
           an answer spliced in at {a} and must print `expect`; each of
           `wrong` must not, nor may a flip or swap of `a` unless `alt`
           lists it (it would then be an equally right answer)
  · code — a program to write: `a` is the model answer, `points` the marking
           points you mark yourself by when it cannot be run; `test` and
           `expect` as for a blank, with {a} alone on its line
  · blind — on a blank or code box: a wrong answer no output can show, which
           the in-page check (xcc, no sanitizer) would pass; said beside a match
"""

MOCKS = [
    {
        "id": "m1", "title": "Midsem", "mins": 90, "marks": 40,
        "rounds": ["r01", "r02", "r03", "r04", "r05", "r06", "r07"],
        # The result sentence's limit: what the paper is a model of.
        "model": "a paper modelled on three past CSD101 midsems",
        "questions": [
            {"id": "m1.doubles", "see": "r06.chars",
             "q": "What does this print? Give each line in its own box.",
             "code": 'char w[] = "Bookkeeper";\n'
                     "int n = 0, pairs = 0;\n"
                     "for (int i = 0; w[i] != '\\0'; i++) {\n"
                     "    n++;\n"
                     "    if (w[i] == w[i + 1])\n"
                     "        pairs++;\n"
                     "}\n"
                     'printf("%d\\n%d\\n", n, pairs);',
             "parts": [{"t": "out", "marks": 1, "label": "Line 1", "a": "10"},
                       {"t": "out", "marks": 2, "label": "Line 2", "a": "3"}]},
            {"id": "m1.truthy", "see": "r05.while",
             "q": "What does this print?",
             "code": "int k = 11, steps = 0;\n"
                     "while (k % 4) {\n"
                     "    k += 3;\n"
                     "    steps++;\n"
                     "}\n"
                     'printf("%d %d\\n", k, steps);',
             "parts": [{"t": "out", "marks": 2, "a": "20 3"}]},
            {"id": "m1.postdec", "see": "r03.incdec",
             "q": "What does this print?",
             "code": "int t = 5;\n"
                     "for (;;) {\n"
                     "    if (t-- == 2)\n"
                     "        break;\n"
                     '    printf("%d ", t);\n'
                     "}\n"
                     'printf("| %d\\n", t);',
             "parts": [{"t": "out", "marks": 2, "a": "4 3 2 | 1"}]},
            {"id": "m1.once", "see": "r05.dowhile",
             "q": "What does this print?",
             "code": "int n = 40, rounds = 0;\n"
                     "do {\n"
                     "    n = n / 3;\n"
                     "    rounds++;\n"
                     "} while (n > 50);\n"
                     'printf("%d %d\\n", n, rounds);',
             "parts": [{"t": "out", "marks": 2, "a": "13 1"}]},
            {"id": "m1.tally", "see": "r07.static",
             "q": "What does this program print?",
             "code": "#include <stdio.h>\n"
                     "\n"
                     "int tally(int step) {\n"
                     "    static int total = 0;\n"
                     "    total += step;\n"
                     "    return total;\n"
                     "}\n"
                     "\n"
                     "int main(void) {\n"
                     "    int a = tally(4);\n"
                     "    int b = tally(3);\n"
                     "    tally(10);\n"
                     '    printf("%d %d %d\\n", a, b, tally(0));\n'
                     "    return 0;\n"
                     "}",
             "parts": [{"t": "out", "marks": 3, "a": "4 7 17"}]},
            {"id": "m1.assign-if", "see": "r04.traps", "warn": "-Wparentheses",
             "q": "What does this print?",
             "code": "int x = 5;\n"
                     "if (x = 0)\n"
                     '    printf("zero\\n");\n'
                     "else\n"
                     '    printf("x is %d\\n", x);',
             "parts": [{"t": "out", "marks": 2, "a": "x is 0"}]},
            {"id": "m1.skip", "see": "r05.jumps",
             "q": "What does this print?",
             "code": "for (int i = 10; i > 0; i -= 2) {\n"
                     "    if (i == 6)\n"
                     "        continue;\n"
                     "    if (i < 3)\n"
                     "        break;\n"
                     '    printf("%d ", i);\n'
                     "}\n"
                     'printf("end\\n");',
             "parts": [{"t": "out", "marks": 3, "a": "10 8 4 end"}]},
            {"id": "m1.rows", "see": "r06.grid",
             "q": "What does this print?",
             "code": "int g[3][4] = {{3, 1, 4, 1}, {5, 9, 2, 6}, {5, 3, 5, 8}};\n"
                     "int best = 0, row = -1;\n"
                     "for (int r = 0; r < 3; r++) {\n"
                     "    int s = 0;\n"
                     "    for (int c = 0; c < 4; c++)\n"
                     "        s += g[r][c];\n"
                     "    if (s > best) {\n"
                     "        best = s;\n"
                     "        row = r;\n"
                     "    }\n"
                     "}\n"
                     'printf("row %d: %d\\n", row, best);',
             "parts": [{"t": "out", "marks": 3, "a": "row 1: 22"}]},
            {"id": "m1.power", "see": "r05.traps",
             "q": "Fill the blank so <code>power(base, exp)</code> returns base to the power exp, for any exp of 0 or more.",
             "code": "int power(int base, int exp) {\n"
                     "    int result = 1;\n"
                     "    for (int i = 0; ____; i++)\n"
                     "        result *= base;\n"
                     "    return result;\n"
                     "}",
             "parts": [{"t": "blank", "marks": 3, "a": "i < exp",
                        "alt": ["exp > i", "i <= exp - 1", "i != exp"],
                        "wrong": ["i <= exp", "i < base"],
                        "test": "#include <stdio.h>\n"
                                "int power(int base, int exp) {\n"
                                "    int result = 1;\n"
                                "    for (int i = 0; {a}; i++)\n"
                                "        result *= base;\n"
                                "    return result;\n"
                                "}\n"
                                "int main(void) {\n"
                                '    printf("%d %d %d %d\\n", power(2, 10), power(3, 0), power(-2, 3), power(5, 1));\n'
                                "    return 0;\n"
                                "}\n",
                        "expect": "1024 1 -8 5"}]},
            {"id": "m1.fallthrough", "see": "r04.switch", "warn": "-Wimplicit-fallthrough",
             "q": "What does this print?",
             "code": "for (int k = 1; k <= 4; k++) {\n"
                     "    switch (k % 3) {\n"
                     "    case 0:\n"
                     '        printf("x");\n'
                     "    case 1:\n"
                     '        printf("y");\n'
                     "        break;\n"
                     "    default:\n"
                     '        printf("z");\n'
                     "    }\n"
                     "}\n"
                     'printf("\\n");',
             "parts": [{"t": "out", "marks": 3, "a": "yzxyy"}]},
            {"id": "m1.biggest", "see": "r06.loops",
             "q": "Fill the blank so this prints the index of the largest element, the first one if it appears twice.",
             "code": "int v[8] = {4, 9, 2, 9, 7, 1, 8, 3};\n"
                     "int big = 0;\n"
                     "for (int i = 1; i < 8; i++)\n"
                     "    if (____)\n"
                     "        big = i;\n"
                     'printf("%d\\n", big);',
             "parts": [{"t": "blank", "marks": 3, "a": "v[i] > v[big]",
                        "alt": ["v[big] < v[i]"],
                        "wrong": ["v[i] > big", "v[i] > v[i - 1]"],
                        "test": "#include <stdio.h>\n"
                                "static int pick(const int v[], int n) {\n"
                                "    int big = 0;\n"
                                "    for (int i = 1; i < n; i++)\n"
                                "        if ({a})\n"
                                "            big = i;\n"
                                "    return big;\n"
                                "}\n"
                                "int main(void) {\n"
                                "    int v[8] = {4, 9, 2, 9, 7, 1, 8, 3}, w[5] = {-3, -1, -7, -1, -2}, u[3] = {5, 5, 5};\n"
                                '    printf("%d %d %d\\n", pick(v, 8), pick(w, 5), pick(u, 3));\n'
                                "    return 0;\n"
                                "}\n",
                        "expect": "1 1 0"}]},
            {"id": "m1.digits", "see": "r05.patterns",
             "q": "Fill the blank so <code>digits(n)</code> returns how many digits n has. <code>digits(0)</code> is 1, and a minus sign is not a digit.",
             "code": "int digits(int n) {\n"
                     "    int count = 0;\n"
                     "    do {\n"
                     "        count++;\n"
                     "        n = ____;\n"
                     "    } while (n != 0);\n"
                     "    return count;\n"
                     "}",
             "parts": [{"t": "blank", "marks": 3, "a": "n / 10",
                        "alt": [],
                        "wrong": ["n / 100"],
                        "test": "#include <stdio.h>\n"
                                "int digits(int n) {\n"
                                "    int count = 0;\n"
                                "    do {\n"
                                "        count++;\n"
                                "        n = {a};\n"
                                "    } while (n != 0);\n"
                                "    return count;\n"
                                "}\n"
                                "int main(void) {\n"
                                '    printf("%d %d %d %d\\n", digits(0), digits(7), digits(12345), digits(-408));\n'
                                "    return 0;\n"
                                "}\n",
                        "expect": "1 1 5 3"}]},
            {"id": "m1.clamp", "see": "r03.cond",
             "q": "Fill the blank so <code>clamp</code> returns x moved into the range lo to hi: lo if x is below it, hi if x is above it, else x.",
             "code": "int clamp(int x, int lo, int hi) {\n"
                     "    return x < lo ? lo : ____;\n"
                     "}",
             "parts": [{"t": "blank", "marks": 3, "a": "x > hi ? hi : x",
                        "alt": ["x >= hi ? hi : x", "hi < x ? hi : x", "x < hi ? x : hi", "x <= hi ? x : hi"],
                        "wrong": ["x > hi ? x : hi", "hi"],
                        "test": "#include <stdio.h>\n"
                                "int clamp(int x, int lo, int hi) {\n"
                                "    return x < lo ? lo : {a};\n"
                                "}\n"
                                "int main(void) {\n"
                                '    printf("%d %d %d %d %d\\n", clamp(-5, 0, 10), clamp(15, 0, 10), clamp(7, 0, 10), clamp(10, 0, 10), clamp(0, 0, 10));\n'
                                "    return 0;\n"
                                "}\n",
                        "expect": "0 10 7 10 0"}]},
            {"id": "m1.steps", "see": "r05.nested",
             "q": "What does this print?",
             "code": "int count = 0;\n"
                     "for (int i = 1; i <= 4; i++)\n"
                     "    for (int j = i; j <= 8; j += i)\n"
                     "        count++;\n"
                     'printf("%d\\n", count);',
             "parts": [{"t": "out", "marks": 3, "a": "16"}]},
            {"id": "m1.casts", "see": "r03.mixed",
             "q": "What does this print?",
             "code": "int a = 7, b = 2;\n"
                     "double r = a / b * 2 + (double) a / b;\n"
                     'printf("%.2f\\n", r);',
             "parts": [{"t": "out", "marks": 2, "a": "9.50"}]},
        ],
    },
    {
        "id": "m2", "title": "Full syllabus", "mins": 120, "marks": 60,
        "rounds": ["r01", "r02", "r03", "r04", "r05", "r06", "r07", "r08", "r09", "r10", "r11", "r12"],
        # No end-semester paper is on disk (D4), so M2's shape is an assumption:
        # the midsem's question types, two-thirds of the marks on rounds 8-12.
        "model": "a paper in the style of the midsems, with no past end-sem to model it on",
        "questions": [
            {"id": "m2.fmt", "see": "r02.printf",
             "q": "What does this print?",
             "code": 'printf("[%5.1f][%-4d][%03d]\\n", 3.14159, 42, 7);',
             "parts": [{"t": "out", "marks": 2, "a": "[  3.1][42  ][007]"}]},
            {"id": "m2.bits", "see": "r03.bitwise",
             "q": "What does this print?",
             "code": "unsigned x = 0x5A;\n"
                     'printf("%u %u %u\\n", x >> 2, x & 0xF, x ^ 0xFF);',
             "parts": [{"t": "out", "marks": 2, "a": "22 10 165"}]},
            {"id": "m2.short", "see": "r03.short",
             "q": "What does this print?",
             "code": "int a = 0, b = 3;\n"
                     "int r = a++ && b++;\n"
                     'printf("%d %d %d\\n", r, a, b);',
             "parts": [{"t": "out", "marks": 2, "a": "0 1 3"}]},
            {"id": "m2.dangle", "see": "r04.dangle", "warn": "-Wdangling-else",
             "q": "What does this print?",
             "code": "int x = 4, y = 9;\n"
                     "if (x > 5)\n"
                     "    if (y > 5)\n"
                     '        printf("A\\n");\n'
                     "else\n"
                     '    printf("B\\n");\n'
                     'printf("C\\n");',
             "parts": [{"t": "out", "marks": 2, "a": "C"}]},
            {"id": "m2.grades", "see": "r04.ladder",
             "q": "What does this print?",
             "code": "int marks[] = {91, 75, 38, 60};\n"
                     "for (int i = 0; i < 4; i++) {\n"
                     "    int m = marks[i];\n"
                     "    if (m >= 40)\n"
                     "        putchar('P');\n"
                     "    else if (m >= 60)\n"
                     "        putchar('B');\n"
                     "    else if (m >= 90)\n"
                     "        putchar('A');\n"
                     "    else\n"
                     "        putchar('F');\n"
                     "}\n"
                     "putchar('\\n');",
             "parts": [{"t": "out", "marks": 3, "a": "PPFP"}]},
            {"id": "m2.insert", "see": "r06.shift",
             "q": "Fill the blank so <code>push_front</code> moves every element one place right and puts x at index 0. The array has room for n + 1 elements.",
             "code": "void push_front(int a[], int n, int x) {\n"
                     "    for (int i = n; i > 0; i--)\n"
                     "        a[i] = ____;\n"
                     "    a[0] = x;\n"
                     "}",
             "parts": [{"t": "blank", "marks": 3, "a": "a[i - 1]",
                        "alt": ["*(a + i - 1)"],
                        "wrong": ["a[i + 1]", "a[i]", "a[n - 1]"],
                        "test": "#include <stdio.h>\n"
                                "void push_front(int a[], int n, int x) {\n"
                                "    for (int i = n; i > 0; i--)\n"
                                "        a[i] = {a};\n"
                                "    a[0] = x;\n"
                                "}\n"
                                "int main(void) {\n"
                                "    int a[6] = {4, 7, 1, 9}, b[2] = {5};\n"
                                "    push_front(a, 4, 2);\n"
                                "    push_front(a, 5, 8);\n"
                                "    push_front(b, 0, 3);\n"
                                '    printf("%d %d %d %d %d %d | %d\\n", a[0], a[1], a[2], a[3], a[4], a[5], b[0]);\n'
                                "    return 0;\n"
                                "}\n",
                        "expect": "8 2 4 7 1 9 | 3"}]},
            {"id": "m2.shadow", "see": "r07.global",
             "q": "What does this program print?",
             "code": "#include <stdio.h>\n"
                     "\n"
                     "int n = 10;\n"
                     "\n"
                     "void bump(int n) {\n"
                     "    n += 5;\n"
                     '    printf("%d ", n);\n'
                     "}\n"
                     "\n"
                     "int main(void) {\n"
                     "    int k = n;\n"
                     "    bump(k);\n"
                     "    {\n"
                     "        int n = 3;\n"
                     "        bump(n);\n"
                     "    }\n"
                     '    printf("%d %d\\n", n, k);\n'
                     "    return 0;\n"
                     "}",
             "parts": [{"t": "out", "marks": 3, "a": "15 8 10 10"}]},
            {"id": "m2.scale", "see": "r07.arrays",
             "q": "What does this program print?",
             "code": "#include <stdio.h>\n"
                     "\n"
                     "void scale(int v[], int n, int k) {\n"
                     "    for (int i = 0; i < n; i++)\n"
                     "        v[i] *= k;\n"
                     "    k = 0;\n"
                     "}\n"
                     "\n"
                     "int main(void) {\n"
                     "    int v[3] = {1, 2, 3}, k = 3;\n"
                     "    scale(v, 3, k);\n"
                     '    printf("%d %d %d %d\\n", v[0], v[1], v[2], k);\n'
                     "    return 0;\n"
                     "}",
             "parts": [{"t": "out", "marks": 3, "a": "3 6 9 3"}]},
            {"id": "m2.deref", "see": "r08.deref",
             "q": "What does this print?",
             "code": "int a = 4, b = 9;\n"
                     "int *p = &a, *q = &b;\n"
                     "*p = *q + 1;\n"
                     "p = q;\n"
                     "*p *= 2;\n"
                     'printf("%d %d %d\\n", a, b, *p);',
             "parts": [{"t": "out", "marks": 3, "a": "10 18 18"}]},
            {"id": "m2.incr", "see": "r08.incr",
             "q": "What does this print?",
             "code": "int v[] = {5, 10, 15};\n"
                     "int *p = v;\n"
                     "int x = *p++;\n"
                     "int y = (*p)++;\n"
                     "int z = ++*p;\n"
                     'printf("%d %d %d | %d %d %d\\n", x, y, z, v[0], v[1], v[2]);',
             "parts": [{"t": "out", "marks": 3, "a": "5 10 12 | 5 12 15"}]},
            {"id": "m2.order", "see": "r08.swap",
             "q": "Fill the blank so <code>order</code> leaves the smaller value in <code>*lo</code> and the larger in <code>*hi</code>.",
             "code": "void order(int *lo, int *hi) {\n"
                     "    if (*lo > *hi) {\n"
                     "        int t = *lo;\n"
                     "        *lo = *hi;\n"
                     "        ____;\n"
                     "    }\n"
                     "}",
             "parts": [{"t": "blank", "marks": 3, "a": "*hi = t",
                        "alt": ["hi[0] = t", "*(hi) = t"],
                        "wrong": ["hi = &t", "*lo = t", "t = *hi"],
                        "test": "#include <stdio.h>\n"
                                "void order(int *lo, int *hi) {\n"
                                "    if (*lo > *hi) {\n"
                                "        int t = *lo;\n"
                                "        *lo = *hi;\n"
                                "        {a};\n"
                                "    }\n"
                                "}\n"
                                "int main(void) {\n"
                                "    int a = 9, b = 2, c = -1, d = 6, e = 4, f = 4;\n"
                                "    order(&a, &b);\n"
                                "    order(&c, &d);\n"
                                "    order(&e, &f);\n"
                                '    printf("%d %d %d %d %d %d\\n", a, b, c, d, e, f);\n'
                                "    return 0;\n"
                                "}\n",
                        "expect": "2 9 -1 6 4 4"}]},
            {"id": "m2.search", "see": "r09.binary",
             "q": "What does this print?",
             "code": "int a[] = {3, 8, 12, 17, 23, 31, 40, 52};\n"
                     "int lo = 0, hi = 7, key = 40, probes = 0;\n"
                     "while (lo <= hi) {\n"
                     "    int mid = (lo + hi) / 2;\n"
                     "    probes++;\n"
                     '    printf("%d ", a[mid]);\n'
                     "    if (a[mid] == key)\n"
                     "        break;\n"
                     "    else if (a[mid] < key)\n"
                     "        lo = mid + 1;\n"
                     "    else\n"
                     "        hi = mid - 1;\n"
                     "}\n"
                     'printf("| %d\\n", probes);',
             "parts": [{"t": "out", "marks": 3, "a": "17 31 40 | 3"}]},
            {"id": "m2.isort", "see": "r09.insert",
             "q": "Fill the blank so <code>isort</code> sorts the array into ascending order by insertion.",
             "code": "void isort(int a[], int n) {\n"
                     "    for (int i = 1; i < n; i++) {\n"
                     "        int key = a[i], j = i - 1;\n"
                     "        while (____) {\n"
                     "            a[j + 1] = a[j];\n"
                     "            j--;\n"
                     "        }\n"
                     "        a[j + 1] = key;\n"
                     "    }\n"
                     "}",
             "parts": [{"t": "blank", "marks": 3, "a": "j >= 0 && a[j] > key",
                        "alt": ["j >= 0 && key < a[j]", "0 <= j && a[j] > key", "j > -1 && a[j] > key"],
                        "wrong": ["a[j] > key && j >= 0", "a[j] > key", "j >= 0 && a[j] < key"],
                        "test": "#include <stdio.h>\n"
                                "void isort(int a[], int n) {\n"
                                "    for (int i = 1; i < n; i++) {\n"
                                "        int key = a[i], j = i - 1;\n"
                                "        while ({a}) {\n"
                                "            a[j + 1] = a[j];\n"
                                "            j--;\n"
                                "        }\n"
                                "        a[j + 1] = key;\n"
                                "    }\n"
                                "}\n"
                                "int main(void) {\n"
                                # a is sorted as the tail of a longer array, so a loop that walks
                                # off the front copies the 99 in, and the output shows it even
                                # under xcc. b is sorted from its real start, so gcc's sanitizer
                                # stops any read of b[-1].
                                "    int a[8] = {99, 5, 2, 9, 1, 5, 6, 0}, b[3] = {4, 1, 3};\n"
                                "    isort(a + 1, 7);\n"
                                "    isort(b, 3);\n"
                                "    for (int i = 0; i < 8; i++)\n"
                                '        printf("%d ", a[i]);\n'
                                '    printf("| %d %d %d\\n", b[0], b[1], b[2]);\n'
                                "    return 0;\n"
                                "}\n",
                        "expect": "99 0 1 2 5 5 6 9 | 1 3 4",
                        "blind": "Testing a[j] before j &gt;= 0 prints the same output, whatever a[-1] holds: "
                                 "only a sanitizer sees that read, and xcc has none. Make sure yours tests j first."}]},
            {"id": "m2.sizes", "see": "r10.size",
             "q": "What does this print?",
             "code": 'char s[20] = "pointer";\n'
                     "char *t = s + 3;\n"
                     'printf("%zu %zu %zu %c\\n", sizeof s, strlen(s), strlen(t), *t);',
             "parts": [{"t": "out", "marks": 3, "a": "20 7 4 n"}]},
            {"id": "m2.reverse", "see": "r10.walk",
             "q": "Fill the blank so <code>reverse</code> reverses s in place. It must work for an empty string too.",
             "code": "void reverse(char s[]) {\n"
                     "    for (int i = 0, j = ____; i < j; i++, j--) {\n"
                     "        char t = s[i];\n"
                     "        s[i] = s[j];\n"
                     "        s[j] = t;\n"
                     "    }\n"
                     "}",
             "parts": [{"t": "blank", "marks": 3, "a": "strlen(s) - 1",
                        "alt": ["(int) strlen(s) - 1", "(int) (strlen(s) - 1)"],
                        "wrong": ["strlen(s)", "sizeof s - 1"],
                        "test": "#include <stdio.h>\n"
                                "#include <string.h>\n"
                                "void reverse(char s[]) {\n"
                                "    for (int i = 0, j = {a}; i < j; i++, j--) {\n"
                                "        char t = s[i];\n"
                                "        s[i] = s[j];\n"
                                "        s[j] = t;\n"
                                "    }\n"
                                "}\n"
                                "int main(void) {\n"
                                '    char a[] = "drill", b[] = "ab", c[] = "", d[] = "x";\n'
                                "    reverse(a);\n"
                                "    reverse(b);\n"
                                "    reverse(c);\n"
                                "    reverse(d);\n"
                                '    printf("[%s][%s][%s][%s]\\n", a, b, c, d);\n'
                                "    return 0;\n"
                                "}\n",
                        "expect": "[llird][ba][][x]"}]},
            {"id": "m2.squeeze", "see": "r10.mine",
             "q": "Write <code>void squeeze(char *s, char c)</code>, which removes every <code>c</code> from the string s in place. "
                  "<code>squeeze</code> on <code>\"banana\"</code> and <code>'a'</code> leaves <code>\"bnn\"</code>. "
                  "Use no other array, and no library function.",
             "code": "void squeeze(char *s, char c);",
             "parts": [{"t": "code", "marks": 8, "label": "Your function",
                        "a": "void squeeze(char *s, char c) {\n"
                             "    int w = 0;\n"
                             "    for (int r = 0; s[r] != '\\0'; r++)\n"
                             "        if (s[r] != c)\n"
                             "            s[w++] = s[r];\n"
                             "    s[w] = '\\0';\n"
                             "}",
                        "points": ["Two positions in one array: one reads every character, one writes only the kept ones",
                                   "The loop stops at the <code>'\\0'</code>, not at a length you guessed",
                                   "A character is copied only when it is not <code>c</code>, and the write position moves only then",
                                   "A <code>'\\0'</code> is written after the last kept character",
                                   "It works on an empty string, and when every character is <code>c</code>"],
                        "wrong": ["void squeeze(char *s, char c) {\n"
                                  "    int w = 0;\n"
                                  "    for (int r = 0; s[r] != '\\0'; r++)\n"
                                  "        if (s[r] != c)\n"
                                  "            s[w++] = s[r];\n"
                                  "}",
                                  "void squeeze(char *s, char c) {\n"
                                  "    for (int i = 0; s[i] != '\\0'; i++)\n"
                                  "        if (s[i] == c)\n"
                                  "            for (int k = i; s[k] != '\\0'; k++)\n"
                                  "                s[k] = s[k + 1];\n"
                                  "}"],
                        "test": "#include <stdio.h>\n"
                                "#include <string.h>\n"
                                "{a}\n"
                                "int main(void) {\n"
                                '    const char *in[] = {"mississippi", "aaa", "", "banana", "xyz", "baaad"};\n'
                                "    const char cs[] = {'s', 'a', 'q', 'a', 'z', 'a'};\n"
                                "    for (int i = 0; i < 6; i++) {\n"
                                "        char buf[16];\n"
                                "        strcpy(buf, in[i]);\n"
                                "        squeeze(buf, cs[i]);\n"
                                '        printf("[%s]\\n", buf);\n'
                                "    }\n"
                                "    return 0;\n"
                                "}\n",
                        "expect": "[miiippi]\n[]\n[]\n[bnn]\n[xy]\n[bd]"}]},
            {"id": "m2.calls", "see": "r11.count",
             "q": "What does this program print?",
             "code": "#include <stdio.h>\n"
                     "\n"
                     "int calls = 0;\n"
                     "\n"
                     "int f(int n) {\n"
                     "    calls++;\n"
                     "    if (n < 2)\n"
                     "        return n;\n"
                     "    return f(n - 1) + f(n - 2);\n"
                     "}\n"
                     "\n"
                     "int main(void) {\n"
                     "    int r = f(5);\n"
                     '    printf("%d %d\\n", r, calls);\n'
                     "    return 0;\n"
                     "}",
             "parts": [{"t": "out", "marks": 3, "a": "5 15"}]},
            {"id": "m2.mirror", "see": "r11.order",
             "q": "What does this program print?",
             "code": "#include <stdio.h>\n"
                     "\n"
                     "void show(int n) {\n"
                     "    if (n == 0)\n"
                     "        return;\n"
                     '    printf("%d", n);\n'
                     "    show(n - 1);\n"
                     '    printf("%d", n);\n'
                     "}\n"
                     "\n"
                     "int main(void) {\n"
                     "    show(3);\n"
                     '    printf("\\n");\n'
                     "    return 0;\n"
                     "}",
             "parts": [{"t": "out", "marks": 3, "a": "321123"}]},
            {"id": "m2.copy", "see": "r12.assign",
             "q": "What does this print?",
             "code": "struct pt { int x, y; };\n"
                     "struct pt a = {1, 2}, b;\n"
                     "b = a;\n"
                     "b.x = 7;\n"
                     "struct pt *p = &a;\n"
                     "p->y += 10;\n"
                     'printf("%d %d %d %d\\n", a.x, a.y, b.x, b.y);',
             "parts": [{"t": "out", "marks": 3, "a": "1 12 7 2"}]},
            {"id": "m2.byvalue", "see": "r12.pass",
             "q": "What does this program print?",
             "code": "#include <stdio.h>\n"
                     "\n"
                     "struct acct { int id; int bal; };\n"
                     "\n"
                     "void pay(struct acct a, int amt) { a.bal -= amt; }\n"
                     "void pay_p(struct acct *a, int amt) { a->bal -= amt; }\n"
                     "\n"
                     "int main(void) {\n"
                     "    struct acct s = {7, 100};\n"
                     "    pay(s, 30);\n"
                     "    pay_p(&s, 20);\n"
                     '    printf("%d\\n", s.bal);\n'
                     "    return 0;\n"
                     "}",
             "parts": [{"t": "out", "marks": 2, "a": "80"}]},
        ],
    },
]
