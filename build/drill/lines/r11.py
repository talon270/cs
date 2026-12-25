"""
LINES · C DRILL · ROUND 11 (recursion)
One plain-English reading for every code line the round 11 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: factorial
    r"#include <stdio.h>":
        r"Copy in the standard header that declares `printf`. Without it, the compiler does not know `printf`.",
    r"long fact(int n)":
        r"Start a function `fact` that takes a whole number `n`. `long` is the return type, a whole number with more room than `int`, because factorials grow fast.",
    r"if (n == 0)                 /* base case: answered directly */":
        r"The base case. For `n` equal to 0 the answer is known at once, so the function makes no more calls. Without a base case, the function would call itself for ever.",
    r"return 1;":
        r"Give back 1, the factorial of 0. `return` leaves the function and hands the value to whoever called it.",
    r"return n * fact(n - 1);     /* recursive case: a smaller copy */":
        r"The recursive case. `fact` calls itself with a smaller `n`, and multiplies the answer by `n`. Each call has its own `n`, and each waits for the call below it to return.",
    r"int main(void)":
        r"Start the program. `main` is where C begins running. `void` says it takes no arguments.",
    r'printf("%ld %ld %ld\n", fact(0), fact(4), fact(10));':
        r"Print three results. `%ld` is the print code for a `long`. The calls start at the base case, a small case, then a larger one.",
    r"return 0;":
        r"End `main` and report success. 0 means no error.",

    # Cell 2: a traced factorial
    r"int fact(int n, int depth)":
        r"Start a version of `fact` with a second parameter, `depth`. It counts how many calls are open, so the trace can indent each level.",
    r'printf("%*scall fact(%d)\n", depth * 2, "", n);':
        r"Print one line when a call starts, indented by two spaces per level. `%*s` takes a width from the arguments: here `depth * 2`, then an empty string to pad. So the line starts `depth * 2` spaces in.",
    r"int r = (n == 0) ? 1 : n * fact(n - 1, depth + 1);":
        r"Compute the answer and keep it in `r`. `a ? b : c` gives `b` if `a` is true and `c` if not. Here the base case gives 1, else the recursive call runs one level deeper. The value is kept so the exit line can print it.",
    r'printf("%*sfact(%d) returns %d\n", depth * 2, "", n, r);':
        r"Print one line when a call ends, at the same indent as its start line. The pair of lines for a level surround all the deeper levels.",
    r"return r;":
        r"Hand the answer to the caller.",
    r"fact(3, 0);":
        r"Start the trace at depth 0 for `n` equal to 3. The result is thrown away, since only the printed lines matter here.",

    # Cell 3: digit_sum and array sum
    r"int digit_sum(int n)":
        r"Start a function that adds the digits of `n`. It shrinks `n` by one digit at each call.",
    r"if (n < 10)":
        r"The base case. A number below 10 has one digit.",
    r"return n;":
        r"Give back that digit. The sum of one digit is the digit.",
    r"return n % 10 + digit_sum(n / 10);":
        r"Split off the last digit. `n % 10` is the last digit. `n / 10` drops it, so the call below has one digit fewer. Add the two parts.",
    r"int sum(const int a[], int n)          /* sum of the first n elements */":
        r"Start a function that adds the first `n` items of an array. `const` promises not to change the array. The array parameter is an address, so the call passes no copy. `n` shrinks at each call.",
    r"if (n == 0)":
        r"The base case. With no items left, the sum is 0.",
    r"return a[n - 1] + sum(a, n - 1);":
        r"Take the last item that is still in range, and add the sum of all the items before it. The recursive call gets the same array and a smaller `n`.",
    r"int a[] = {3, 1, 4, 1, 5};":
        r"Make an array of 5 `int`. The empty `[]` lets the compiler count the items.",
    r'printf("%d %d\n", digit_sum(573254), sum(a, 5));':
        r"Print the two results. The first call takes a number. The second takes the array and its length.",

    # Cell 4: print order
    r'void down(int n) { if (n == 0) return; printf("%d ", n); down(n - 1); }':
        r"Print first, then call. The `if` is the base case: a bare `return;` ends a `void` function. Each level prints `n` before it goes deeper, so the numbers come out largest first.",
    r'void up(int n)   { if (n == 0) return; up(n - 1); printf("%d ", n); }':
        r"Call first, then print. Each level waits for the deeper levels to finish, then prints `n`. So the smallest number prints first. The only change from `down` is the order of two statements.",
    r'down(4); printf("| "); up(4); printf("\n");':
        r"Run both with 4, with a bar between them. The two outputs show how the order of the print and the call changes the order of the output.",

    # Cell 5: binary
    r"void binary(int n)":
        r"Start a function that prints `n` in base 2. It prints the higher digits first.",
    r"if (n > 1)":
        r"The test for 'more than one digit'. A value of 0 or 1 is one digit and needs no recursion.",
    r"binary(n / 2);       /* the higher digits first */":
        r"Print everything above the last digit first. `n / 2` is `n` with its last binary digit dropped. This call prints before the line below runs.",
    r"putchar('0' + n % 2);    /* then this one */":
        r"Print the last digit. `n % 2` is 0 or 1. Adding `'0'` turns that number into the character `0` or `1`. `putchar` prints one character.",
    r"binary(37); putchar(' ');":
        r"Print 37 in binary, then a space. Two statements share one line.",
    r"binary(0);  putchar('\n');":
        r"Print 0 in binary, then a new line. For 0 the `if` test is false, so the function makes no call and prints the single digit `0`.",

    # Cell 6: fib and call counts
    r"long calls = 0;":
        r"Make a counter outside every function. It is a global variable: all calls share this one counter, so it counts across the whole recursion.",
    r"int fib(int n)":
        r"Start a function for the Fibonacci number at position `n`. Each number is the sum of the two before it.",
    r"calls++;":
        r"Count this call. `++` means 'add 1 to this variable'. The count shows how much work the recursion does.",
    r"if (n < 2)":
        r"The base case. Positions 0 and 1 are known, and the value equals `n`.",
    r"return fib(n - 1) + fib(n - 2);":
        r"The recursive case, with two calls. Each call repeats work that the other call also does, so the count of calls grows very fast.",
    r"for (int n = 5; n <= 25; n += 10) {":
        r"Try three sizes. `n += 10` adds 10 each time. The loop gives the sizes 5, 15 and 25.",
    r"calls = 0;":
        r"Reset the counter before each run, so each size has its own count.",
    r"int f = fib(n);":
        r"Run `fib` and keep the result.",
    r'printf("fib(%d) = %d in %ld calls\n", n, f, calls);':
        r"Print the size, the value and the count of calls. The call count shows the cost of the two-call form.",

    # Cell 7: the loop version
    r"int a = 0, b = 1;            /* fib(0), fib(1) */":
        r"Start the two latest values. `a` is the number at position 0. `b` is the number at position 1.",
    r"for (int i = 0; i < 25; i++) {":
        r"Step 25 times. Each step moves both values one place on, so the loop does 25 additions and no repeated work.",
    r"int next = a + b;":
        r"Add the two latest values to get the next one. It goes in a spare variable, because `a` and `b` are about to change.",
    r"a = b;":
        r"Move the window one place on. `a` takes the value that `b` held.",
    r"b = next;":
        r"`b` takes the new value. The order of these two lines matters: if `b` changed first, `a` would copy the wrong value.",
    r'printf("%d\n", a);':
        r"Print `a`, the value at position 25, after the loop.",

    # Cell 8: gcd
    r"int gcd(int a, int b)":
        r"Start a function for the greatest common divisor of `a` and `b`. It uses the rule that `gcd(a, b)` equals `gcd(b, a % b)`.",
    r"return b == 0 ? a : gcd(b, a % b);":
        r"One line with both cases. If `b` is 0, the answer is `a`: the base case. Otherwise call `gcd` again with `b` and the remainder of `a / b`. The remainder is smaller than `b`, so the calls end.",
    r'printf("%d %d %d\n", gcd(45, 12), gcd(6, 3), gcd(7, 0));':
        r"Print three results. The last call starts at the base case. The other two take the recursive step.",

    # Cell 9: counting calls
    r"int calls = 0;":
        r"Make a global counter that starts at 0. Every call to `get` shares it.",
    r"void get(int n)":
        r"Start a function that only counts calls and returns nothing. `void` means no value comes back.",
    r"if (n < 1)":
        r"The base case. A call with `n` below 1 stops without making calls of its own.",
    r"return;":
        r"Leave the function. A bare `return;` carries no value, since the function is `void`.",
    r"get(n - 1);":
        r"The first recursive call, with `n` one smaller.",
    r"get(n - 3);":
        r"The second recursive call, with `n` three smaller. Each level now makes two calls, so the calls form a tree.",
    r"get(6);":
        r"Start the tree with 6.",
    r'printf("%d\n", calls);':
        r"Print the total of all calls, including the ones that stopped at the base case.",
}
