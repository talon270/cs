"""
LINES · C DRILL · ROUND 1 (what the machine holds)
One plain-English reading for every code line the round 1 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

Round 1 is for a reader who has never seen code, so these readings also explain
the scaffolding lines that the lesson only shows in its first cell. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Idea 1: the frame every cell runs inside
    r'#include <stdio.h>':
        r'Ask the compiler to paste in a header file, a list of ready-made tools. `stdio.h` holds the tools for input and output, such as `printf`. Without this line, `printf` is unknown.',
    r'#include <stdlib.h>':
        r'Paste in the header with general tools, such as memory handling. Later rounds use them. The frame includes it so no cell needs to.',
    r'#include <string.h>':
        r'Paste in the header with the tools that work on text. Later rounds use them.',
    r'#include <limits.h>':
        r'Paste in the header that names the biggest and smallest value of each type. Idea 8 uses `INT_MIN` and `INT_MAX` from it.',
    r'#include <stdbool.h>':
        r'Paste in the header that gives C the names `bool`, `true` and `false`. Later rounds use them.',
    r'int main(void) {':
        r'Every C program starts running at a function named `main`. `int` says it hands back a whole number when it ends. `void` means it takes no inputs. The `{` opens its body, and the matching `}` closes it.',
    r'/* the cell goes here */':
        r'A comment. The compiler ignores everything between `/*` and `*/`. Here it marks where each lesson cell sits inside `main`.',
    r'return 0;':
        r'End `main` and hand the number 0 back to the system. By convention 0 means "finished without error". The `;` ends the statement: every statement in C ends with one.',

    # Idea 4: binary, writing a number by dividing by 2
    r'int n = 37;':
        r'Make a variable named `n` that holds a whole number (`int`), and store 37 in it. The `=` here copies a value in. It does not mean "equals".',
    r'printf("%d %d\n", n % 2, n / 2);':
        r'Do step 1 of the table above: print the remainder and the quotient of 37 ÷ 2. `printf` prints text. Each `%d` is a slot that the next value after the comma fills, as a whole number. `\n` ends the line. `%` here is the remainder operator, and `/` on whole numbers drops the fraction.',

    # Idea 5: fractions in binary
    r'printf("%.20f\n", 0.1);':
        r'Print 0.1 with 20 digits after the point. `%f` prints a decimal number. The `.20` asks for 20 digits, enough to show that the stored value is only close to 0.1.',

    # Idea 6: hexadecimal and octal
    r'printf("%d %x %X\n", 0xBC, 188, 188);':
        r'Print the same number three ways. `%d` shows decimal. `%x` shows lower-case hex. `%X` shows upper-case hex. `0xBC` is hex written in the code, and it equals 188, so the first slot shows 188.',
    r'int a = 17, b = 017;':
        r'Make two variables in one line. `a` holds 17. `b` starts with a zero, so C reads it as octal (base 8) and stores 15. The leading zero is the trap this idea warns about.',
    r'printf("%d %d\n", a, b);':
        r'Print both variables as decimal. The line shows that `b` holds 15, not 17.',

    # Idea 7: characters are numbers
    r'''char c = 'A';''':
        r'Make a variable `c` of type `char`, a one-byte number, and store the code of the letter A in it. The single quotes turn the letter into its code, 65.',
    r'printf("%d %c %c\n", c, c, c + 2);':
        r'Print `c` three ways. `%d` prints the code. `%c` prints the character with that code. The last slot gets `c + 2`, which is 67, so it prints the letter C.',
    r'''char d = '7', s = 'g';''':
        r'Make two `char` variables. `d` holds the code of the digit character 7, which is 55. `s` holds the code of the letter g.',
    r'''printf("%d %d %c\n", d, d - '0', s - 'a' + 'A');''':
        r'''Print three values. `d` prints as its code, 55. `d - '0'` takes away the code of `'0'`, which leaves the digit's value, 7. `s - 'a'` gives the letter's place after `a`: 6 for `g`. Adding `'A'` gives the upper-case letter at that place, `G`.''',

    # Idea 8: sizes
    r'printf("char %zu, short %zu, int %zu, long %zu\n",':
        r'Print four type sizes, labelled. `short` and `long` are whole-number types, like `int`. `%zu` is the slot for a size. The line ends with a comma, so the call goes on to the next line.',
    r'sizeof(char), sizeof(short), sizeof(int), sizeof(long));':
        r'These are the four values for the slots. `sizeof` gives the size of a type in bytes. The `)` and `;` close the `printf` call from the line above.',
    r'printf("float %zu, double %zu, long long %zu\n",':
        r'Print three more sizes. `float` and `double` are the two types for numbers with a fraction. `double` has more digits and takes more bytes.',
    r'sizeof(float), sizeof(double), sizeof(long long));':
        r'The three values for these slots, again from `sizeof`. `long long` is a whole-number type of at least 8 bytes. On this machine `long` is 8 bytes too.',
    r'printf("%d %d\n", INT_MIN, INT_MAX);':
        r'Print the smallest and the largest value that an `int` can hold. `INT_MIN` and `INT_MAX` are names that `limits.h` gives you, so you do not type the long numbers yourself.',

    # Idea 9: two's complement
    r'unsigned char u = 255;':
        r'Make a one-byte variable that cannot be negative, and fill all 8 bits with ones. `unsigned` drops the sign, so the byte reads as 255.',
    r'signed char s = (signed char)u;':
        r'Make a one-byte variable that can be negative, and copy the bits of `u` into it. `(signed char)` is a cast: it tells C to read the same bits as a signed number. All ones read as -1.',
    r'printf("%d %d\n", u, s);':
        r'Print both variables. The bits are the same, but the two types read them differently, so the output shows 255 and -1.',
    r'u = u + 1;':
        r'Add 1 to 255 and store the result back. A byte cannot hold 256, so the value wraps around to 0.',
    r'printf("%d\n", u);':
        r'Print the wrapped value to prove it is 0.',
}
