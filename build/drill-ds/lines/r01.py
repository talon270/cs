"""
LINES · DS DRILL · ROUND 1 (time complexity)
One plain-English reading for every code line the round 1 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: counting steps
    r'int n = 8, steps = 0;':
        r'Make two whole-number variables. `n` is the input size. `steps` is the counter. The program counts its own work, so you read the cost from the output and do not guess it.',
    r'for (int i = 0; i < n; i++)':
        r'A loop that runs `n` times. `i` starts at 0 and goes up by 1 (`i++`) while `i < n` is true. The next line is its body.',
    r'steps++;':
        r'Add 1 to `steps` on each pass. `++` means "add 1 to this variable". After the loop, `steps` equals the number of passes.',
    r'printf("n=%d steps=%d\n", n, steps);':
        r'Print `n` and the step count side by side. `printf` prints text. Each `%d` takes the next argument as a whole number. `\n` ends the line. Here both numbers are 8, so the cost grows in step with `n`.',

    # Cell 2: loops in a row, nested, dependent
    r'int N = 3, M = 4, seq = 0, nest = 0, tri = 0;':
        r'Set two loop sizes, `N` and `M`, and three counters. `seq` counts loops in a row. `nest` counts a loop inside a loop. `tri` counts the loop whose inner range grows.',
    r'for (int i = 0; i < N; i++) seq++;':
        r'The first loop of the pair in a row. It adds `N` = 3 to `seq`.',
    r'for (int j = 0; j < M; j++) seq++;':
        r'The second loop, run after the first has ended. It adds `M` = 4 to the same counter. Loops in a row add: 3 + 4 = 7.',
    r'for (int i = 0; i < N; i++)':
        r'The outer loop of a nested pair. It runs 3 times. The next line is its body, which is a whole inner loop.',
    r'for (int j = 0; j < M; j++) nest++;':
        r'The inner loop. It runs 4 times for each pass of the outer loop, so `nest` grows by 4 three times. Nested loops multiply: 3 x 4 = 12.',
    r'for (int i = 0; i < 6; i++)':
        r'The outer loop of the third pair. It runs for `i` = 0 to 5, six passes.',
    r'for (int j = 0; j <= i; j++) tri++;':
        r'The inner loop stops at `i`, not at a fixed size. Pass 0 adds 1, pass 1 adds 2, up to pass 5 adds 6. `<=` includes `i`. The total is 1 + 2 + ... + 6 = 21, the shape of n(n+1)/2.',
    r'printf("%d %d %d\n", seq, nest, tri);':
        r'Print the three counts. `%d` prints a whole number. The output `7 12 21` matches N + M, N x M and 6 x 7 / 2.',

    # Cell 3: doubling the input
    r'for (int n = 10; n <= 20; n += 10) {':
        r'Run the test twice, once for `n` = 10 and once for `n` = 20. `n += 10` means "add 10 to `n`". Comparing two sizes shows how the cost grows.',
    r'int line = 0, square = 0;':
        r'Two fresh counters for this size. `line` counts one loop. `square` counts a loop inside a loop. Declaring them inside the braces resets them to 0 for each `n`.',
    r'for (int i = 0; i < n; i++) line++;':
        r'One loop of `n` passes. `line` ends equal to `n`.',
    r'for (int j = 0; j < n; j++) square++;':
        r'The inner loop of the nested pair. For each pass of the outer loop it runs `n` times, so `square` ends at n x n.',
    r'printf("n=%d line=%d square=%d\n", n, line, square);':
        r'Print the size and both counts. Doubling `n` from 10 to 20 doubles `line` (10 to 20) and quadruples `square` (100 to 400). That is the quick test for a quadratic loop.',

    # Cell 4: halving and doubling
    r'int k = 0;':
        r'A counter for the halving loop below.',
    r'for (int n = 1000; n > 1; n /= 2)':
        r'Start at 1000 and halve `n` on each pass. `n /= 2` means "divide `n` by 2". Whole-number division drops the fraction. The loop ends when `n` reaches 1. The counter does not visit 1000 values: it jumps.',
    r'k++;':
        r'Count one halving. After the loop, `k` is 9, about log2(1000).',
    r'int d = 0;':
        r'A counter for the doubling loop below.',
    r'for (int i = 1; i < 1000; i *= 2)':
        r'The same count seen from below. `i` starts at 1 and doubles each pass: 1, 2, 4, ..., 512. `i *= 2` means "multiply `i` by 2". The loop stops when `i` reaches 1024, which is not below 1000.',
    r'd++;':
        r'Count one doubling. There are ten values from 1 to 512, so `d` is 10.',
    r'int big = 0;':
        r'A counter for the same halving on a much larger input.',
    r'for (int n = 1000000; n > 1; n /= 2)':
        r'Halve from one million. The input is 1000 times larger than before, yet the loop needs only about ten more passes.',
    r'big++;':
        r'Count one halving. After the loop, `big` is 19.',
    r'printf("%d %d %d\n", k, d, big);':
        r'Print the three counts. The output `9 10 19` shows that a thousand times more input costs ten more steps. That is the meaning of O(log n).',

    # Cell 5: recursion, calls and depth
    r'#include <stdio.h>':
        r'Copy in the standard header that declares `printf`. Without it, the compiler does not know what `printf` is.',
    r'static int calls, depth, deepest;':
        r'Three counters shared by all the functions. `calls` counts every call ever made. `depth` counts calls open right now. `deepest` keeps the largest `depth` seen. A variable outside every function starts at 0, so no reset is needed. `static` keeps them private to this file.',
    r'static void down(int n) {          /* one call: n, then n - 1 */':
        r'Start a function that calls itself once, on `n - 1`. `void` means it returns no value. A function that calls itself is recursive. The comment names the shape of the calls.',
    r'calls++; depth++;':
        r'On entry, count this call, and note that one more call is now open. Two statements share a line here. The same line starts each of the three functions.',
    r'if (depth > deepest) deepest = depth;':
        r'Keep the record. If the open-call count is higher than any seen so far, store it. After the run, `deepest` is the stack depth: the longest chain of open calls.',
    r'if (n > 0) down(n - 1);':
        r'The recursive call, and the stop test. While `n` is above 0, call `down` again on a smaller value. At 0 the calls stop. From `n` = 10 that gives 11 calls.',
    r'depth--;':
        r'On exit, one call is no longer open, so take 1 off `depth`. `--` means "subtract 1 from this variable". This is why `depth` counts the chain and not the total.',
    r'static void twice(int n) {         /* two calls: n - 1 and n - 1 */':
        r'Start a function that calls itself twice on `n - 1`. Each call makes two more, so the count doubles at each level.',
    r'if (n > 0) { twice(n - 1); twice(n - 1); }':
        r'Two recursive calls. The braces group them under one `if`. The first call finishes before the second starts, so only one branch is open at a time. The depth stays n + 1, but the call count is 2047.',
    r'static void half(int n) {          /* one call: n / 2 */':
        r'Start a function that calls itself once on `n / 2`. The input halves each time, as in the halving loop.',
    r'if (n > 1) half(n / 2);':
        r'Call again on half the value while `n` is above 1. From 1024 the values are 1024, 512, ..., 1: eleven calls.',
    r'int main(void) {':
        r'Start the program. `main` is where C begins running. `void` says it takes no arguments.',
    r'calls = deepest = 0; down(10);   printf("down  %d calls, depth %d\n", calls, deepest);':
        r'Reset both counters to 0, run `down` on 10, then print the totals. `a = b = 0` sets both variables to 0. It prints `down  11 calls, depth 11`. `depth` needs no reset: it returns to 0 by itself when the run ends.',
    r'calls = deepest = 0; twice(10);  printf("twice %d calls, depth %d\n", calls, deepest);':
        r'The same test for `twice`. It prints `twice 2047 calls, depth 11`: the calls grow as 2 to the power n, but the depth grows only as n.',
    r'calls = deepest = 0; half(1024); printf("half  %d calls, depth %d\n", calls, deepest);':
        r'The same test for `half`. It prints `half  11 calls, depth 11`: both grow as log2 of the input.',
    r'return 0;':
        r'End `main` and report success. 0 means "no error".',

    # Cell 6: the classes, ranked
    r'int n = 20;':
        r'The input size for the comparison.',
    r'unsigned long long fact = 1, pow2 = 1;':
        r'Two accumulators for n! and 2 to the power n. `unsigned long long` is a whole-number type with no sign and at least 64 bits. 20! is about 2.4 x 10^18, far past what a 32-bit `int` holds, so the wide type is needed. Both start at 1 because they are products.',
    r'for (int i = 1; i <= n; i++) { fact *= i; pow2 *= 2; }':
        r'Build both values in one loop. `fact *= i` multiplies by 1, then 2, up to `n`, which gives n!. `pow2 *= 2` doubles `n` times, which gives 2 to the power n.',
    r'printf("n=%d n^2=%d n^3=%d 2^n=%llu n!=%llu\n", n, n * n, n * n * n, pow2, fact);':
        r'Print all five values for n = 20. `%d` prints an `int`. `%llu` prints an `unsigned long long`: a whole-number type with no sign and at least 64 bits. The output shows 400, 8000, 1048576 and 2432902008176640000: the last two have already left the others far behind.',

    # Cell 7: dropping small terms
    r'int n = 1000;':
        r'The input size at which to test the claim that small terms stop mattering.',
    r'double f = 7.0 * n + 5.0 * 10 + 300;      /* 7n + 5 log2(n) + 300, with log2(1000) taken as 10 */':
        r'Compute the step count 7n + 5 log n + 300. A `double` is a number that can hold a fraction. The `5.0 * 10` stands for 5 log2(1000), with the log taken as 10. The `.0` forces fractional arithmetic. The result is 7350.',
    r'printf("%.0f  of which 7n is %.0f%%\n", f, 100.0 * 7 * n / f);':
        r'Print the total, then the share that the 7n term holds. `%.0f` prints a `double` with no decimals. `%%` prints one literal percent sign. It prints `7350  of which 7n is 95%`.',

    # Cell 8: finding n0 for a bound
    r'int n0 = 0;':
        r'Where the answer goes: the first `n` from which the bound holds. It starts at 0.',
    r'for (int n = 1; n <= 100000; n++)':
        r'Try every `n` from 1 to 100000. The check is by brute force, so it covers only this range.',
    r'if (4L * n * n + 8 * n + 30 > 5L * n * n)':
        r'Test whether the bound fails at this `n`: is 4n^2 + 8n + 30 above 5n^2? The `L` makes 4 and 5 a `long`, 64 bits on this machine. Then each product is done in 64 bits and cannot overflow at large `n`.',
    r'n0 = n + 1;':
        r'The bound fails at `n`, so it can hold only from `n + 1`. The last failure sets the final answer, because the loop goes upward.',
    r'printf("%d\n", n0);':
        r'Print `n0`. It prints 11: the bound fails at 10 and holds from 11, as the algebra shows.',

    # Cell 9: best case and worst case
    r'int first[6] = {500, 1, 2, 3, 4, 5};':
        r'An array of 6 numbers whose first one is over 100. A scan for "bigger than 100" stops at once on it. This is the best case.',
    r'int none[6] = {1, 2, 3, 4, 5, 6};':
        r'An array with no number over 100. The scan must look at all six. This is the worst case.',
    r'int *cases[2] = {first, none};':
        r'An array that holds the two arrays above, so one loop can run both tests. `int *` means "pointer to int". An array name stands for the address of its first item.',
    r'for (int k = 0; k < 2; k++) {':
        r'Run the scan once for each test array. `k` picks the array.',
    r'int c = 0;':
        r'A fresh comparison counter for this array.',
    r'for (int i = 0; i < 6; i++) {':
        r'The scan itself: look at items 0 to 5 in order.',
    r'c++;':
        r'Count one comparison. The count comes before the test, so the item that stops the scan is counted too.',
    r'if (cases[k][i] > 100) break;':
        r'Stop the scan as soon as an item is over 100. `cases[k][i]` is item `i` of array `k`. `break` leaves the loop at once. This early exit is why the two inputs cost different amounts.',
    r'printf("%d ", c);':
        r'Print this run’s comparison count, then a space, so both counts sit on one line.',
    r'printf("\n");':
        r'End the line after both counts. The output `1 6` shows best case 1 and worst case 6.',
}
