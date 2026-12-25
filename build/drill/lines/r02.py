"""
LINES · C DRILL · ROUND 2 (variables, types and input)
One plain-English reading for every code line the round 2 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    r'''#include <stdio.h>      /* lets the program use printf and scanf */''':
        r'''Ask the compiler to paste in the header that holds `printf` and `scanf`. Without it, the compiler does not know those two names. The text between `/*` and `*/` is a comment that the compiler ignores.''',
    r'''int main(void)          /* every program starts running here */''':
        r'''Start the function `main`, where every C program begins to run. `int` says it hands back a whole number. `void` says it takes no inputs. Its `{` sits on the next line, which C allows.''',
    r'''printf("Hello, World!\n");''':
        r'''Print the text `Hello, World!` and end the line. The text goes between double quotes. `\n` is the newline, so the next output starts on a fresh line.''',
    r'''return 0;           /* 0 tells the system: finished without error */''':
        r'''End `main` and report 0 to the system, which means "finished without error". Any other number would signal a fault.''',
    r'''gcc -std=c11 -Wall -Wextra hello.c -o hello    # translate into a program called hello''':
        r'''The shell command that runs the compiler `gcc` on `hello.c`. `-o hello` names the program it makes. `-Wall -Wextra` turn on warnings, and `-std=c11` picks the C language version. The text after `#` is a note for you.''',
    r'''./hello                                         # run it''':
        r'''Run the program that the compiler made. `./` means "in this folder".''',
    r'''int _count = 3, Count = 4;''':
        r'''Make two variables. A name may start with an underscore. Upper and lower case make different names, so `_count` and `Count` are separate.''',
    r'''printf("%d %d\n", _count, Count);''':
        r'''Print both values. The output, 3 and 4, shows that `_count` and `Count` are two different variables.''',
    r'''int speed = 30;         /* declare and initialise */''':
        r'''Make `speed` and put 30 in it at once. Giving a variable its first value in the same line is called initialising.''',
    r'''int time, distance;     /* declare two, no values yet */''':
        r'''Make two more variables in one line. They have no value yet, so reading them now would give a leftover number.''',
    r'''time = 4;               /* assign */''':
        r'''Store 4 in `time`. This is assignment: the variable already exists and now gets a value.''',
    r'''distance = speed * time;''':
        r'''Multiply the two variables and store the result in `distance`. `*` means times.''',
    r'''printf("%d\n", distance);''':
        r'''Print the result, 120, to show the earlier lines worked.''',
    r'''printf("%zu %zu\n", sizeof(long), sizeof(long int));''':
        r'''Print the size of `long` and of `long int`. They are two names for the same type, so both sizes are 8.''',
    r'''float f = 1234567.89f;''':
        r'''Make a `float` and store 1234567.89 in it. The `f` after the number marks it as a float value, not the larger double.''',
    r'''double d = 1234567.89;''':
        r'''Make a `double` with the same number. A `double` keeps more digits than a `float`.''',
    r'''printf("%.2f %.2f\n", f, d);''':
        r'''Print both with 2 digits after the point. The two outputs differ: the `float` ran out of digits and stored the nearest value it could.''',
    r'''printf("%zu %zu %zu\n", sizeof('C'), sizeof("C"), sizeof("Hi there"));''':
        r'''Print three sizes. `'C'` takes 4 bytes, because a character constant has type `int` in C. `"C"` takes 2: the letter, plus the zero byte that ends it. `"Hi there"` takes 9: eight characters plus that byte.''',
    r'''const double PI = 3.14159;''':
        r'''Make a variable that the program may not change. `const` makes the compiler reject any later assignment to `PI`. Capital letters are a habit for fixed values.''',
    r'''double r = 2.0;''':
        r'''Make a radius for the circle.''',
    r'''printf("%.4f\n", PI * r * r);''':
        r'''Print the area, pi times r times r, with 4 digits after the point.''',
    r'''#define SIDE 3 + 1''':
        r'''Define a name by text replacement. Before compiling, C swaps each `SIDE` for the text `3 + 1`, with no brackets. No `;` ends a `#define`.''',
    r'''#define SIDE_OK (3 + 1)''':
        r'''Define the same value with brackets round it. The brackets make the replacement behave as one number.''',
    r'''printf("%d %d\n", SIDE * SIDE, SIDE_OK * SIDE_OK);''':
        r'''Print the square of each. Without brackets `SIDE * SIDE` becomes `3 + 1 * 3 + 1`, which is 7. With brackets it is 4 * 4, which is 16.''',
    r'''int n = 7; double x = 2.5; char c = 'q';''':
        r'''Make three variables of different types on one line: a whole number, a decimal and a character.''',
    r'''printf("n=%d x=%f c=%c pct=%d%%\n", n, x, c, 50);''':
        r'''Print all three, then 50 as a percent. Each `%` pairs with the next value. `%%` is how you print a real `%` sign. `%f` prints the double with 6 digits after the point.''',
    r'''printf("[%5d][%-5d][%05d]\n", 42, 42, 42);''':
        r'''Print 42 three ways inside square brackets, so you see the spaces. `%5d` pads to width 5 on the left. `%-5d` puts the number at the left. `%05d` pads with zeros.''',
    r'''printf("[%.2f][%8.3f][%e]\n", 3.14159, 3.14159, 3.14159);''':
        r'''Print one number three ways. `%.2f` keeps 2 digits after the point. `%8.3f` keeps 3 digits and pads to width 8. `%e` uses scientific notation.''',
    r'''printf("[%s][%8s][%-8s][%c]\n", "hi", "hi", "hi", 'q');''':
        r'''Print a string at three widths and one character, inside brackets. `%s` prints a string. `%8s` pads on the left to 8. `%-8s` pads on the right to 8.''',
    r'''printf("She said \"C:\\temp\"\n");''':
        r'''Print a quote and a backslash. A `\"` inside the text prints a double quote, and `\\` prints one backslash. Without the backslash, the quote would end the text.''',
    r'''printf("%d %d\n", '\n', '\0');''':
        r'''Print the numeric value of two special characters. `'\n'` is the newline, whose code is 10. `'\0'` is the zero byte that ends a string.''',
    r'''// input: 15 20''':
        r'''A note, not C code: it tells you what the keyboard input is in this example. The `//` starts a comment to the end of the line.''',
    r'''int x, y;''':
        r'''Make two variables to receive the numbers that will be typed.''',
    r'''scanf("%d %d", &x, &y);''':
        r'''Read two whole numbers from the keyboard. `%d %d` says what to expect. `&x` is the address of `x`: it tells `scanf` where to store the number. Without the `&`, `scanf` cannot change your variable.''',
    r'''printf("Sum = %d\n", x + y);''':
        r'''Print the sum of the two numbers that were read.''',
    r'''// input: 12 x''':
        r'''A note: the keyboard input is the number 12, then the letter x.''',
    r'''int a = 0, b = 0;''':
        r'''Make two variables and start both at 0, so you can see which one `scanf` changes.''',
    r'''int got = scanf("%d %d", &a, &b);''':
        r'''Read two numbers and keep the count that `scanf` returns, the number of values it stored. The input has only one valid number, so `got` is 1.''',
    r'''printf("%d %d %d\n", got, a, b);''':
        r'''Print the count and both variables. `a` holds the 12 that was read. `b` keeps its 0, because the second read failed.''',
    r'''// input: 5 ⏎ y''':
        r'''A note: the input is 5, then Enter, then the letter y.''',
    r'''int n; char c;''':
        r'''Make a variable for the number and one for the character.''',
    r'''scanf("%d", &n);''':
        r'''Read the number. It stops at the Enter key and leaves the Enter in the input.''',
    r'''scanf("%c", &c);''':
        r'''Read one character with `%c`. `%c` takes the very next character, even a space or an Enter. So it takes the Enter that `%d` left behind.''',
    r'''printf("%d [%d]\n", n, c);''':
        r'''Print the number, then the character code inside brackets. The code is 10, the newline: `y` was never read.''',
    r'''scanf(" %c", &c);''':
        r'''Read a character again, but with a space before `%c`. The space tells `scanf` to skip any whitespace first, so it finds the `y`.''',
    r'''printf("%d [%c]\n", n, c);''':
        r'''Print the same line. This time the bracket holds the letter `y`.''',
}
