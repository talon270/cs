"""
LINES · C DRILL · ROUND 3 (operators and expressions)
One plain-English reading for every code line the round 3 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    r'''printf("%d %d %d\n", 17 / 5, 17 % 5, 19 / 10);''':
        r'''Print three divisions on whole numbers. `/` between two ints drops the fraction, so 17 / 5 is 3 and 19 / 10 is 1. `%` gives the remainder, so 17 % 5 is 2.''',
    r'''printf("%d %d %d\n", -17 / 5, -17 % 5, 17 % -5);''':
        r'''Do the same with negative numbers. C cuts the fraction toward zero, so -17 / 5 is -3. The remainder takes the sign of the left number: -17 % 5 is -2, and 17 % -5 is 2.''',
    r'''printf("%.1f %.1f %.1f\n", 3 / 2 * 5.0, 30.0 + 26 / 10 + 2 * 3.0, 5 + 25 / 4 * 2.0 + 3);''':
        r'''Print three mixed sums, one decimal each. `3 / 2` runs first, on two ints, and gives 1. Only then does `* 5.0` make it 5.0. The line shows that a decimal later in a sum cannot rescue a division that already ran.''',
    r'''int a = 10, b = 4, c;''':
        r'''Make `a` and `b` as ints and `c` as an int with no value yet. `c` will catch the result of a division.''',
    r'''float x;''':
        r'''Make `x` a `float`, so it can hold a fraction.''',
    r'''c = a / b;''':
        r'''Divide 10 by 4. Both are ints, so the answer is 2, with the fraction dropped, and `c` stores 2.''',
    r'''x = a / b;''':
        r'''The same division, stored in the float. The division still runs on ints first and gives 2, and only then is the 2 turned into 2.0.''',
    r'''printf("%d %.1f\n", c, x);''':
        r'''Print both. They show that a float variable on the left does not rescue the division.''',
    r'''int a = 10, b = 4;''':
        r'''Make two ints for the cast examples.''',
    r'''printf("%.1f %.1f %.1f\n", (float)a / b, (float)(a / b), a / (float)b);''':
        r'''Print three versions with a cast. `(float)a` turns `a` into a decimal before the division, so the division keeps the fraction. `(float)(a / b)` casts too late, after the whole-number division. `a / (float)b` casts the other side, with the same fix as the first.''',
    r'''printf("%d\n", (9 + 5 * -3) + 5 / 4);''':
        r'''Print one sum to show the order of work. `*` goes before `+`, and `5 * -3` is -15, so 9 + -15 is -6. Then 5 / 4 is 1, and -6 + 1 is -5.''',
    r'''int a = 100;''':
        r'''Start a variable at 100 to try the shortcut operators.''',
    r'''a += 10; printf("%d ", a);''':
        r'''`a += 10` is short for `a = a + 10`. Then print the new value. `printf("%d ", a)` ends with a space, not a newline, so the five results stay on one line.''',
    r'''a -= 10; printf("%d ", a);''':
        r'''`-=` takes 10 away and stores the result back in `a`.''',
    r'''a *= 10; printf("%d ", a);''':
        r'''`*=` multiplies `a` by 10 and stores it back.''',
    r'''a /= 10; printf("%d ", a);''':
        r'''`/=` divides `a` by 10 and stores it back, with whole-number division.''',
    r'''a %= 10; printf("%d\n", a);''':
        r'''`%=` stores the remainder of `a / 10` back in `a`. 100 divided by 10 leaves 0.''',
    r'''int p = 7, q = 9;''':
        r'''Make two non-zero ints to test the comparisons.''',
    r'''printf("%d %d %d %d\n", 10 > 20, 25 < 35.5, 32 != 21, p && q);''':
        r'''Print four comparisons. Each gives 1 for true and 0 for false. `>` and `<` compare sizes, and `!=` means "is not equal to". `&&` means "and": it is true when both sides are non-zero.''',
    r'''int a = 0, b = 5;''':
        r'''Start `a` at 0 and `b` at 5, to show that some operators skip their right side.''',
    r'''if (a != 0 && b / a > 1)     /* b / a never runs, so no division by zero */''':
        r'''Test `a != 0` first, then `b / a`. `&&` stops as soon as the left side is false, so the division by zero never runs. The `if` makes the next line run only when this condition is true.''',
    r'''printf("big\n");''':
        r'''This print would run only if the condition were true. It does not run, so nothing prints.''',
    r'''int c = (a == 0 || ++b);        /* ++b never runs */''':
        r'''`||` is "or": it stops as soon as the left side is true. `a == 0` is true, so `++b` is never evaluated and `b` stays 5. `==` tests for equal, while a single `=` stores a value.''',
    r'''printf("%d %d\n", b, c);''':
        r'''Print `b` and `c`. `b` is still 5, which proves `++b` never ran, and `c` is 1 for true.''',
    r'''int a, b = 0;''':
        r'''Make two ints, with `b` at 0, to show that `&&` can still run its right side.''',
    r'''a = 3 && (b = 4);''':
        r'''`&&` binds tighter than `=`, so `a` gets the value of the whole `&&`. The left side, 3, is true, so `&&` goes on to run `(b = 4)`. That stores 4 in `b`, and 4 is also true, so `a` is 1.''',
    r'''printf("%d %d\n", a, b);''':
        r'''Print both. `a` is 1, not 3, and `b` is 4: the right side did run.''',
    r'''int a = 10, b = 20, x;''':
        r'''Make three ints to compare `++a` and `a++`.''',
    r'''x = 50 + ++a;  printf("x=%d a=%d\n", x, a);''':
        r'''`++a` adds 1 to `a` first, and then the sum uses the new value, 11. So `x` is 61 and `a` is 11.''',
    r'''x = 50 + a++;  printf("x=%d a=%d\n", x, a);''':
        r'''`a++` uses the old value, 11, in the sum and adds 1 afterwards. So `x` is 61 and `a` is 12.''',
    r'''x = a++ + --b; printf("x=%d a=%d b=%d\n", x, a, b);''':
        r'''Mix both on one line: `a++` gives 12, then `a` becomes 13. `--b` takes 1 off `b` first, so it gives 19. The sum is 31.''',
    r'''printf("%d %d %d %d %d %d\n", 12 & 10, 12 | 10, 12 ^ 10, ~0, 3 << 2, 100 >> 2);''':
        r'''Print six bit operations, to check them against the table above. `&` keeps the bits that are on in both numbers. `|` keeps the bits on in either. `^` keeps the bits on in just one. `~0` flips every bit and gives -1. `<<` moves the bits left, and `>>` moves them right.''',
    r'''// warns: -Wparentheses, -Wshift-op-parentheses''':
        r'''A note: the compiler warns about the next line because it may not do what a reader expects.''',
    r'''printf("%d %d\n", 1 << 2 + 1, (1 << 2) + 1);''':
        r'''Print `1 << 2 + 1` beside the bracketed version. `+` goes before `<<`, so the first is 1 shifted by 3, which is 8. The brackets make it (1 << 2) + 1, which is 5.''',
    r'''int m = 5, n = 9;''':
        r'''Make two ints to compare.''',
    r'''int big = m > n ? m : n;''':
        r'''`?:` is a short if-else inside an expression. It reads: if `m > n`, take `m`, else take `n`. The result goes into `big`.''',
    r'''printf("%d is %s\n", big, big % 2 ? "odd" : "even");''':
        r'''Print the larger number and the word "odd" or "even". `%s` prints a string. `big % 2` is 1 for an odd number, which counts as true, so the first text is chosen.''',
    r'''double s = 0.1 + 0.2;''':
        r'''Add 0.1 and 0.2 in a `double`. Neither fraction is exact in binary, so the sum is slightly off.''',
    r'''printf("%d %.17f\n", s == 0.3, s);''':
        r'''Print whether `s == 0.3`, then `s` with 17 digits. The 0 shows the comparison is false, and the digits show why.''',
    r'''double s = 0.1 + 0.2, diff = s - 0.3;''':
        r'''Store the same sum, and the gap to 0.3 in `diff`. The gap is the tiny error.''',
    r'''if (diff < 0) diff = -diff;''':
        r'''If `diff` is below zero, flip its sign. This makes `diff` the size of the gap, whichever side it was on.''',
    r'''printf("%d\n", diff < 1e-9);''':
        r'''Print 1 if the gap is below 1e-9, a tiny limit written in scientific notation. Compare doubles by "close enough", not by `==`.''',
    r'''float cent = 36.5f, fahr;''':
        r'''Make two floats. `cent` holds a temperature in Celsius, and the `f` after 36.5 marks it as a float value.''',
    r'''fahr = cent * (9.0 / 5.0) + 32;''':
        r'''Apply the conversion formula. `9.0 / 5.0` has decimal points on purpose: with `9 / 5` the division would drop to 1.''',
    r'''printf("%f\n", fahr);''':
        r'''Print the Fahrenheit value. The output, 97.699997, ends in noise because a `float` holds only about 7 digits.''',
}
