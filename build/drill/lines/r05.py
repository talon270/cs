"""
LINES · C DRILL · ROUND 5 (loops)
One plain-English reading for every code line the round 5 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    r'''for (start; condition; update)''':
        r'''The shape of a `for` loop. Three parts sit in the brackets, split by `;`. `start` runs once. `condition` is tested before each turn. `update` runs after each turn.''',
    r'''body;''':
        r'''The body: the one statement that repeats while the condition is true.''',
    r'''for (int i = 1; i <= 5; i++)''':
        r'''Count from 1 to 5. `int i = 1` makes the counter and starts it. `i <= 5` keeps the loop going. `i++` adds 1 after each turn. `i` exists only inside this loop.''',
    r'''printf("%d ", i);''':
        r'''Print the counter and one space. The body has no `\n`, so all five numbers stay on one line.''',
    r'''printf("\n");''':
        r'''Print one newline after the loop, to end the line. It sits outside the loop, so it runs once.''',
    r'''for (int d = 9; d >= 0; d -= 3)''':
        r'''Count down in steps of 3. The update `d -= 3` takes 3 off `d` each turn. So `d` goes 9, 6, 3, 0, and then -3 fails the test.''',
    r'''printf("%d ", d);''':
        r'''Print each value of `d` and a space.''',
    r'''int n, fact = 1;''':
        r'''Make `n` and `fact`. `fact` starts at 1, because it will be multiplied, and 0 would keep the product at 0.''',
    r'''for (n = 1; n <= 5; n++)''':
        r'''Count from 1 to 5, with `n` made before the loop. That is why `n` still exists after the loop, which the last print uses.''',
    r'''fact = fact * n;''':
        r'''Multiply `fact` by the counter. After the turns 1, 2, 3, 4, 5, it holds 120.''',
    r'''printf("Factorial of 5 is %d, and n ended at %d\n", fact, n);''':
        r'''Print the result and the counter. `n` ends at 6, not 5: the loop only stops after the update made the condition false.''',
    r'''start;''':
        r'''The setup of a `while` loop that does the same job as a `for`: `start` runs once, before the loop.''',
    r'''while (condition) {''':
        r'''A `while` tests the condition before each turn. The `{` opens the body.''',
    r'''update;''':
        r'''The update is now your job. You write it in the body, and if you forget it, the loop never ends.''',
    r'''int n = 573254, sum = 0;''':
        r'''Make a number to take apart and a running total. `sum` starts at 0 so the first addition is exact.''',
    r'''while (n != 0) {''':
        r'''Keep going until `n` has no digits left. `!=` means "is not equal to".''',
    r'''sum = sum + n % 10;     /* last digit */''':
        r'''`n % 10` is the last digit. Add it to `sum`. The text between `/*` and `*/` is a comment.''',
    r'''n = n / 10;             /* drop it */''':
        r'''Divide by 10 to drop the last digit. This is the update, and it also makes the loop end: `n` finally reaches 0.''',
    r'''printf("%d\n", sum);''':
        r'''Print the total of the digits, after the loop has finished.''',
    r'''double money = 10000.0;''':
        r'''Make the start amount, 10000.0. The decimal point makes it a `double`, which can hold the fractions that interest adds.''',
    r'''int months = 0;''':
        r'''Count the months from 0. A count of months is a whole number, so `months` is an `int`.''',
    r'''while (money < 20000.0) {''':
        r'''Keep going while the money is below 20000.0. The number of turns is not known beforehand, so `while` fits better than `for`.''',
    r'''money = money * 1.01;''':
        r'''Add 1 percent: multiplying by 1.01 raises the amount by a hundredth.''',
    r'''months++;''':
        r'''Count the month that just passed. `months++` adds 1.''',
    r'''printf("%d months, %.2f\n", months, money);''':
        r'''Print the count and the amount with 2 digits after the point. `%d` takes the int, and `%.2f` takes the double.''',
    r'''int a = 45, b = 12;''':
        r'''Make two numbers for Euclid's method: it finds the biggest number that divides both. 45 and 12 start the search.''',
    r'''while (b != 0) {''':
        r'''Keep going until `b` is 0. At that point `a` holds the answer.''',
    r'''int t = a % b;''':
        r'''Make `t` and put the remainder of `a / b` in it. It is made inside the body, so each turn gets a new `t`.''',
    r'''a = b;''':
        r'''Move `b` into `a`. The pair (a, b) becomes (b, a % b), as the rule says.''',
    r'''b = t;''':
        r'''Move the remainder into `b`. The pair shrinks each turn, so the loop always ends.''',
    r'''printf("%d\n", a);''':
        r'''Print `a`. For 45 and 12 it prints 3.''',
    r'''do {''':
        r'''The shape of a `do` loop. It runs the body first, then tests, so the body runs at least once.''',
    r'''} while (condition);      /* note the semicolon */''':
        r'''The test comes after the body. The `;` after the closing bracket is part of the syntax. If you leave it out, the code does not compile.''',
    r'''// input: -4 ⏎ 0 ⏎ 7''':
        r'''A note: the keyboard input is -4, then 0, then 7, each followed by Enter.''',
    r'''int n;''':
        r'''Make a variable to hold what the user types.''',
    r'''printf("Enter a positive number: ");''':
        r'''Print a prompt. The prompt ends with no `\n`, so the cursor stays on the same line.''',
    r'''scanf("%d", &n);''':
        r'''Read a whole number. `&n` gives `scanf` the address of `n`, so it can store the number there.''',
    r'''} while (n <= 0);''':
        r'''Go round again while `n` is 0 or below. The `do` loop prompts first, so it fits "ask until the answer is valid".''',
    r'''printf("\nGot %d\n", n);''':
        r'''Print the accepted value. `\n` before the text moves to a new line first, since the prompt left the cursor on the old line.''',
    r'''int i = 10;''':
        r'''Make a counter that already fails the test.''',
    r'''printf("%d\n", i);''':
        r'''Print the counter.''',
    r'''i++;''':
        r'''Add 1 to the counter.''',
    r'''} while (i < 5);''':
        r'''The test `i < 5` is false for 11, so the loop stops. But the body already ran once, so 10 prints. A `while` loop would print nothing.''',
    r'''for (int i = 1; i <= 10; i++) {''':
        r'''A loop with the counter `i` from 1 to 10. The body now sits inside braces, because it has more than one statement.''',
    r'''if (i == 6) break;''':
        r'''`break` leaves the loop at once. At `i == 6` the loop ends, so only 1 to 5 print.''',
    r'''printf("| ");''':
        r'''Print a separator after the first loop. It is a bar and a space.''',
    r'''if (i % 2 == 0) continue;''':
        r'''`continue` skips the rest of this turn and goes to the next. For an even `i`, the print below is skipped, so only odd numbers print.''',
    r'''int i = 0;''':
        r'''Make a counter before an endless loop.''',
    r'''while (1) {''':
        r'''`while (1)` is always true. Only a `break` can end it.''',
    r'''if (i < 5) continue;''':
        r'''Skip the print while `i` is below 5. `continue` jumps back to the check, `while (1)`. `i` was already increased above, so the loop still moves on.''',
    r'''if (i == 8) break;''':
        r'''Leave the loop when `i` reaches 8. The prints before it show 5, 6, 7, 8.''',
    r'''for (int i = 1; i <= 4; i++) {          /* row i */''':
        r'''The outer loop picks the row, 1 to 4. The comment says the same.''',
    r'''for (int j = 1; j <= i; j++)        /* i stars in row i */''':
        r'''The inner loop runs `i` times for row `i`. Each time the outer loop turns, the inner one starts again from 1.''',
    r'''printf("*");''':
        r'''Print one star, with no newline, so the stars of a row sit side by side.''',
    r'''for (int i = 1; i <= 3; i++) {''':
        r'''Outer loop, 1 to 3: the first number of each pair.''',
    r'''for (int j = 1; j <= 3; j++) {''':
        r'''Inner loop, 1 to 3: the second number of each pair. Braces hold its two lines.''',
    r'''if (j == i) break;''':
        r'''When `j` equals `i`, leave the inner loop only. The outer loop carries on with its next `i`.''',
    r'''printf("%d%d ", i, j);''':
        r'''Print the pair, `i` then `j`, and a space. `%d%d` has two slots with no gap between them.''',
    r'''for (int n = 1; n <= 20; n++) {''':
        r'''Test each number `n` from 1 to 20 to find the primes.''',
    r'''int prime = n > 1;''':
        r'''Assume `n` is prime if it is above 1. The comparison gives 1 for true and 0 for false, and that goes into `prime`.''',
    r'''for (int i = 2; i * i <= n; i++)''':
        r'''Try each divisor from 2 while `i * i <= n`. A number that has a divisor has one no bigger than its square root, so the loop can stop early.''',
    r'''if (n % i == 0) { prime = 0; break; }''':
        r'''If `i` divides `n`, clear the flag and stop trying. The `{ }` hold two statements on one line.''',
    r'''if (prime) printf("%d ", n);''':
        r'''After the divisor loop, print `n` if the flag is still set.''',
    r'''// input: 9''':
        r'''A note: the keyboard input is 9.''',
    r'''int n, i = 3;''':
        r'''Make `n` and a first divisor `i` of 3. The test starts at 3 and goes up in steps of 2, so it never tries 2. That is why it calls 4 a prime.''',
    r'''while (i < n) {''':
        r'''Try the odd divisors from 3 up to `n - 1`.''',
    r'''if (n % i == 0) {''':
        r'''If `i` divides `n`, `n` is not prime.''',
    r'''printf("%d is not a prime\n", n);''':
        r'''Print the verdict for a number that has a divisor.''',
    r'''break;''':
        r'''Leave the loop at once, because one divisor is enough. `break` leaves only the loop, so the line after the loop still runs.''',
    r'''i = i + 2;''':
        r'''Move to the next odd divisor. Even divisors, 2 among them, are never tried.''',
    r'''printf("%d is a prime\n", n);''':
        r'''This print sits after the loop and runs whatever happened inside it. So 9 is announced as both not prime and prime. The fix is a flag, as in the loop above.''',
    r'''double x = 0.0;''':
        r'''Start a double at 0.0.''',
    r'''for (int k = 0; k < 10; k++)''':
        r'''Run the body 10 times, with `k` from 0 to 9. The counter is an `int`, so the loop ends exactly. `x` is not the counter.''',
    r'''x += 0.2;''':
        r'''Add 0.2 each turn. `+=` is short for `x = x + 0.2`.''',
    r'''printf("%d %.17f\n", x == 2.0, x);''':
        r'''Print whether `x` equals 2.0, then `x` with 17 digits. The 0 shows it is not equal: ten 0.2s do not add to exactly 2.''',
    r'''long long f = 1;''':
        r'''Make a `long long`, a whole-number type with room for big values, and start the product at 1.''',
    r'''for (int i = 2; i <= 20; i++)''':
        r'''Loop `i` from 2 to 20.''',
    r'''f *= i;''':
        r'''Multiply `f` by `i`. `*=` is short for `f = f * i`. After the loop it holds 20 factorial.''',
    r'''printf("%lld\n", f);''':
        r'''Print a `long long`. `%lld` is the slot for it.''',
    r'''for (int i = 0; i < 20; i += 2)''':
        r'''Count in steps of 2 from 0, stopping before 20. The update `i += 2` adds 2 after each turn.''',
    r'''double x = 1.0, term = 1.0, sum = 0.0, t2 = 1.0, sum2 = 0.0;''':
        r'''Make five doubles to compare two ways to sum a series. `sum` and `term` run the deck's loop. `sum2` and `t2` run the correct series.''',
    r'''for (int count = 1; count <= 10; ++count) {''':
        r'''Run 10 turns. `++count` adds 1 to `count`, like `count++` here, because nothing uses the value of the expression.''',
    r'''sum += term;    term = x / count;          /* the deck's line */''':
        r'''The deck's version: add `term` to `sum`, then set `term` to `x / count`. That formula does not build on the previous term. The comment marks it.''',
    r'''sum2 += t2;     t2 = t2 * x / count;       /* the series */''':
        r'''The series version: add `t2` to `sum2`, then multiply `t2` by `x / count`. Each term is now the last term times `x / count`.''',
    r'''printf("deck %f, series %f\n", sum, sum2);''':
        r'''Print both sums. They differ: the deck's sum is 3.828968, and the series gives 2.718282.''',

    # Added 2026-12-25 with the lesson’s last part
    r'''// input: 20''':
        r'''A comment, not code. It shows what the user types when the program runs.''',
    r'''int n, steps = 0;''':
        r'''Make two variables. `steps = 0` is a box above the point where the back arrow lands, so it happens once.''',
    r'''while (n > 1) {''':
        r'''The diamond. It is asked before every pass. When `n` is 1 or less, the loop ends.''',
    r'''n = n / 2;''':
        r'''The first box of the body. Both sides are `int`, so the division drops the remainder: 5 / 2 is 2.''',
    r'''steps = steps + 1;''':
        r'''The second box of the body: count this halving. `steps++;` does the same.''',
    r'''printf("%d\n", steps);''':
        r'''The F arrow of the diamond leads here. Print the count after the loop has ended.''',
}
