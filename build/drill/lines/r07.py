"""
LINES · C DRILL · ROUND 7 (functions)
One plain-English reading for every code line the round 7 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    r'''#include <stdio.h>''':
        r'''Paste in the header for `printf`. Each full program in this lesson starts with it.''',
    r'''void print_banner(void)''':
        r'''Define a function of your own named `print_banner`. `void` before the name means it gives back no value. `void` in the brackets means it takes no inputs.''',
    r'''printf("********\n");''':
        r'''The body of the function: print a line of stars. Any code that calls `print_banner` runs this line, so you write it once.''',
    r'''int main(void)''':
        r'''The `main` function, where the program starts. Here it comes after `print_banner`, so the compiler knows that name when `main` uses it.''',
    r'''printf("Hi\n");''':
        r'''Print a greeting. The program runs `main` from the top, line by line.''',
    r'''print_banner();''':
        r'''Call the function. The `()` after the name runs it. Control jumps to `print_banner`, prints the stars, and comes back to the next line.''',
    r'''printf("Guys\n");''':
        r'''Print a word, then the next line calls the banner again. The output shows two banners, one for each call.''',
    r'''return 0;''':
        r'''End `main` and report 0 to the system, which means "finished without error".''',
    r'''int add(int a, int b)      /* header: return type, name, parameters */''':
        r'''The header of a function that adds. `int` is the type of the result. `add` is the name. `int a, int b` are the parameters: the two values the caller must give. The text between `/*` and `*/` is a comment.''',
    r'''return a + b;          /* body */''':
        r'''Hand `a + b` back to the caller. A call such as `add(2, 3)` is replaced by this value.''',
    r'''int factorial(int m)''':
        r'''Define `factorial`. It takes one int, `m`, and gives back an int. The factorial of `m`, written `m!`, is the product of the whole numbers from 1 to `m`.''',
    r'''int temp = 1;''':
        r'''Make a variable that starts at 1, because it will be multiplied. It is local: it exists only while this function runs.''',
    r'''for (int i = 2; i <= m; i++)''':
        r'''Loop from 2 up to `m`. Starting at 2 is enough, because multiplying by 1 changes nothing.''',
    r'''temp *= i;''':
        r'''Multiply `temp` by the counter. `*=` is short for `temp = temp * i`.''',
    r'''return temp;''':
        r'''Hand the product back to the caller.''',
    r'''for (int n = 1; n <= 5; n++)''':
        r'''In `main`, loop `n` from 1 to 5, to print the table of factorials.''',
    r'''printf("%d! = %d\n", n, factorial(n));''':
        r'''Print `n`, then `factorial(n)`. The call runs the function and the result fills the second slot. `%d!` prints a number followed by a real `!`.''',
    r'''double half(int n)''':
        r'''Define `half`. The `double` before the name says it gives back a decimal number.''',
    r'''return n / 2;          /* int / int: the .5 is gone before the conversion */''':
        r'''Return `n / 2`. Both numbers are ints, so the division drops the .5 first. Only then is the result turned into a double.''',
    r'''printf("%.1f %.1f\n", half(7), half(8));''':
        r'''Print `half(7)` and `half(8)` with one digit. The output shows 3.0 and 4.0, not 3.5: the fraction was lost inside the function.''',
    r'''int sum(int a, int b);     /* prototype: names optional, types required */''':
        r'''A prototype: the header with a `;` and no body. It tells the compiler what `sum` takes and gives back. The compiler needs this before the call, because the definition comes later.''',
    r'''printf("Sum = %d\n", sum(4, 9));''':
        r'''Call `sum` from `main`. Without the prototype above, the compiler would not know `sum` yet at this line. The `%d` prints the result, and 4 and 9 give 13.''',
    r'''int sum(int a, int b)      /* definition, after the call */''':
        r'''The definition: the same header as the prototype, now with a body below it. It comes after the call.''',
    r'''return a + b;''':
        r'''Return the sum of the two parameters.''',
    r'''int change(int x)''':
        r'''Define a function that changes its parameter. `x` is a copy of whatever the caller passes.''',
    r'''printf("F: before x = %d\n", x);''':
        r'''Print the parameter before it changes. The `F:` is a label that says the print comes from the function.''',
    r'''x = x / 2;''':
        r'''Halve the parameter. This changes only the copy inside the function.''',
    r'''printf("F: after x = %d\n", x);''':
        r'''Print the parameter after the change.''',
    r'''return x;''':
        r'''Hand the new value back, so the caller can use it.''',
    r'''int x = 10, b;''':
        r'''In `main`, make a variable `x` of 10, and a `b` for the result. This `x` is a different variable from the `x` inside `change`, though both have the same name.''',
    r'''b = change(x);''':
        r'''Call `change(x)`. C copies 10 into the function's `x`. The result, 5, is stored in `b`.''',
    r'''printf("M: x = %d, b = %d\n", x, b);''':
        r'''Print both. `x` is still 10: the function changed only its copy. `b` holds the value that the function returned.''',
    r'''void interchange(int x, int y)''':
        r'''Define `interchange`. It takes two ints and returns nothing, so it can only affect its own copies.''',
    r'''int temp = x;''':
        r'''Save `x` in a spare variable. Without the spare, the next line would destroy the first value.''',
    r'''x = y;''':
        r'''Copy `y` into `x`. Only the copy changes.''',
    r'''y = temp;''':
        r'''Put the saved value into `y`. Inside the function the two have swapped.''',
    r'''printf("F: x = %d, y = %d\n", x, y);''':
        r'''Print the pair inside the function. It shows 5 and 10: the swap worked there.''',
    r'''int x = 10, y = 5;''':
        r'''In `main`, make two variables of 10 and 5.''',
    r'''interchange(x, y);''':
        r'''Call the function with them. C copies the two values in, and nothing comes back.''',
    r'''printf("M: x = %d, y = %d\n", x, y);''':
        r'''Print `x` and `y` in `main`. They are still 10 and 5, so the swap never reached them.''',
    r'''for (int i = 0; i < 4; i++) {''':
        r'''Loop four times. Each turn is one pass. The `{` opens the loop body, which is a block.''',
    r'''int x = 0;          /* a new x, set to 0, every pass */''':
        r'''Make `x` inside the body. A variable made in a block is created again on every pass, and starts at 0 each time.''',
    r'''if (x == 2)''':
        r'''The test never succeeds: `x` is 0 on every pass.''',
    r'''break;''':
        r'''`break` leaves the loop, and it is never reached here.''',
    r'''printf("%d", x);''':
        r'''Print `x`. It prints 0 on each of the four passes, so the output is 0000.''',
    r'''x++;                /* changes this pass's x, which is about to vanish */''':
        r'''Add 1 to `x`. The change is lost when the pass ends, because this `x` is gone. The next pass makes a fresh one.''',
    r'''printf("\n");''':
        r'''Print a newline after the loop, to end the output line.''',
    r'''int A;                     /* global, starts at 0 */''':
        r'''Make a variable outside every function. It is global: every function can see it, and C starts it at 0.''',
    r'''void my_proc(void)''':
        r'''Define a function that takes nothing and returns nothing.''',
    r'''A = 2;                 /* changes the one global A */''':
        r'''Store 2 in the global `A`. There is no local `A`, so this changes the shared one. The text after `/*` is a comment.''',
    r'''printf("A = %d\n", A);''':
        r'''Print `A` from `main`. It shows 0, the starting value of a global.''',
    r'''A = 1;''':
        r'''Store 1 in `A`, before the call.''',
    r'''my_proc();''':
        r'''Call the function. It sets `A` to 2, and `main` sees the change, because both use the same variable.''',
    r'''int x = 1;''':
        r'''Make an outer `x` of 1.''',
    r'''int x = 2;          /* a different x, hiding the outer one */''':
        r'''Start a bare block with `{`, and make a second `x` of 2 inside it. The new name hides the outer one for as long as the block lasts.''',
    r'''x++;''':
        r'''Add 1 to the inner `x`. The outer `x` is untouched.''',
    r'''printf("%d ", x);''':
        r'''Print the inner value, 3, and a space, not a newline.''',
    r'''printf("%d\n", x);''':
        r'''After the block, print `x` again. It is the outer one, still 1. The output is `3 1`.''',
    r'''int next_ticket(void)''':
        r'''Define a function with no inputs that gives back a ticket number.''',
    r'''static int n = 0;      /* initialised once, before the first call */''':
        r'''Make a variable that keeps its value between calls. `static` means `n` is set to 0 once, before the first call, and then lives on. A plain local would be 0 again on every call.''',
    r'''n++;''':
        r'''Add 1 to the saved count.''',
    r'''return n;''':
        r'''Hand the count back.''',
    r'''int a = next_ticket();''':
        r'''Call it for the first time. It gives 1.''',
    r'''int b = next_ticket();''':
        r'''Call it again. The saved `n` was 1, so this gives 2.''',
    r'''int c = next_ticket();''':
        r'''A third call gives 3.''',
    r'''printf("%d %d %d\n", a, b, c);''':
        r'''Print the three results. The output is 1 2 3, and that proves `n` survived between the calls.''',
    r'''void double_all(int a[], int n)''':
        r'''Define a function that takes an array and its length. The empty `[]` in `int a[]` means "an array of ints, any size". The function cannot know the size, so it gets `n` as well.''',
    r'''for (int i = 0; i < n; i++)''':
        r'''Loop over the first `n` slots.''',
    r'''a[i] *= 2;''':
        r'''Double each slot. `*=` is short for `a[i] = a[i] * 2`. This changes the caller's array, not a copy.''',
    r'''int v[] = {1, 2, 3, 4};''':
        r'''In `main`, make an array of four ints.''',
    r'''double_all(v, 4);''':
        r'''Call the function with the array and its length. The array's own slots change in `main`, unlike a plain int parameter.''',
    r'''for (int i = 0; i < 4; i++)''':
        r'''Loop to print the array.''',
    r'''printf("%d ", v[i]);''':
        r'''Print each item and a space. The output is 2 4 6 8.''',
    r'''// input: Hi!''':
        r'''A note: the keyboard input is the text Hi!.''',
    r'''int c;''':
        r'''Make a variable to hold one character. It is an `int`, so it can also hold the special value `EOF`.''',
    r'''while ((c = getchar()) != EOF && c != '\n')''':
        r'''Read one character a turn. `getchar()` reads one character from the input. `EOF` is the value it gives when the input runs out. The loop also stops at the newline. The brackets round `c = getchar()` make the store happen first. Without them, `!=` would run before `=`. `&&` means "and".''',
    r'''putchar(c + 1);''':
        r'''Print the next character in the ASCII table. `putchar` prints one character. The `+ 1` moves each one on by one code. H becomes I, i becomes j, and ! becomes a double quote.''',
    r'''putchar('\n');''':
        r'''Print a newline to end the line.''',
    r'''int gcd(int a, int b)''':
        r'''Define `gcd`, the greatest common divisor, with two ints.''',
    r'''while (b != 0) {''':
        r'''Keep going until `b` is 0. This is Euclid's method.''',
    r'''int t = a % b;''':
        r'''Hold the remainder of `a / b` in a spare variable.''',
    r'''a = b;''':
        r'''Move `b` into `a`.''',
    r'''b = t;''':
        r'''Move the remainder into `b`. The pair gets smaller each turn.''',
    r'''return a;''':
        r'''Hand back `a`. When `b` is 0, `a` is the answer.''',
    r'''int n1 = 10, n2 = 20, n3 = 55, n4 = 95;''':
        r'''Make four numbers to find the greatest common divisor of all of them.''',
    r'''printf("%d\n", gcd(gcd(n1, n2), gcd(n3, n4)));''':
        r'''Print the result. The inner calls run first: `gcd(10, 20)` is 10, and `gcd(55, 95)` is 5. Then `gcd(10, 5)` is 5, so the output is 5.''',

    # Added 2026-12-25 with the lesson’s last part
    r'''int valid(int d, int m, int y);''':
        r'''A prototype: the header of `valid`, ended by a semicolon. It lets `main` call the function before its body appears.''',
    r'''int days_in(int m, int y);''':
        r'''The prototype of the second level. `valid` will call it.''',
    r'''int is_leap(int y);''':
        r'''The prototype of the third level. `days_in` will call it.''',
    r'''printf("%d %d %d\n", valid(29, 2, 2024), valid(31, 4, 2025), valid(29, 2, 2000));''':
        r'''Ask the top question about three dates, and print 1 for yes or 0 for no. This is the whole of `main`, and it was written first.''',
    r'''int valid(int d, int m, int y)''':
        r'''The header of level 1. It takes a day, a month and a year, and returns 1 or 0.''',
    r'''return m >= 1 && m <= 12 && d >= 1 && d <= days_in(m, y);''':
        r'''True only when all four parts are true. `&&` stops at the first false part, so `days_in` is never called with month 13.''',
    r'''int days_in(int m, int y)''':
        r'''The header of level 2. It needs the year too, because of February.''',
    r'''if (m == 2)''':
        r'''February is the one month whose length changes.''',
    r'''return is_leap(y) ? 29 : 28;''':
        r'''Hand the hard question to level 3. If `is_leap(y)` is not 0, return 29, otherwise 28.''',
    r'''if (m == 4 || m == 6 || m == 9 || m == 11)''':
        r'''April, June, September and November. `||` means "or".''',
    r'''return 30;''':
        r'''Those four months have 30 days.''',
    r'''return 31;''':
        r'''Every other month has 31. No `else` is needed, because each `return` above has already left the function.''',
    r'''int is_leap(int y)''':
        r'''The header of level 3. A stub and the finished function have the same header, so nothing that calls it has to change.''',
    r'''return y == 2024;          /* a stub: right for one year only */''':
        r'''The body of the stub. It gives 1 for 2024 and 0 for every other year: enough to run the levels above it.''',
    r'''return (y % 4 == 0 && y % 100 != 0) || y % 400 == 0;''':
        r'''The real rule. A leap year divides by 4 and not by 100, or it divides by 400.''',
    r'''printf("%d %d %d %d\n", is_leap(2024), is_leap(2025), is_leap(1900), is_leap(2000));''':
        r'''Test one year of each kind: an ordinary leap year, an ordinary year, a century that is not a leap year, and one that is.''',
}
