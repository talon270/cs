"""
LINES · C DRILL · ROUND 8 (pointers)
One plain-English reading for every code line the round 8 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: every variable has a size and an address
    r"char a = 'A';":
        r"Make a variable `a` that holds one character. A `char` takes one byte of memory. The quotes mark a single character.",
    r"int b = 100;":
        r"Make a variable `b` that holds a whole number. An `int` takes four bytes here.",
    r"double e = 100.0;":
        r"Make a variable `e` that holds a number with a decimal part. A `double` takes eight bytes. These three sizes differ on purpose, so the next lines can show them.",
    r'printf("a: %zu byte,  content %c\n", sizeof a, a);':
        r"Print the size and the content of `a`. `printf` prints text. `%zu` takes a size, `%c` takes one character, and `\n` ends the line. `sizeof a` is the number of bytes `a` takes.",
    r'printf("b: %zu bytes, content %d\n", sizeof b, b);':
        r"Do the same for `b`. `%d` takes a whole number. The size is 4 because `b` is an `int`.",
    r'printf("e: %zu bytes, content %.1f\n", sizeof e, e);':
        r"Do the same for `e`. `%.1f` prints a decimal number with one digit after the point. The size is 8 because `e` is a `double`.",

    # Cell 2: a pointer variable
    r"int xyz = 50;":
        r"Make an ordinary `int` that holds 50. It has an address, and the next lines will store that address.",
    r"int *p;          /* p can hold the address of an int */":
        r"Declare a pointer `p`. The `*` before the name makes `p` a pointer, and `int` names the type at its address. Inside a function, `p` holds garbage until it gets an address.",
    r"p = &xyz;        /* now p points to xyz */":
        r"Store the address of `xyz` in `p`. `&` means 'the address of'. After this line, `p` holds that address and points at `xyz`.",

    # Cell 3: dereferencing
    r"int x = 10;":
        r"Make an `int` named `x` that holds 10. The pointer in the next line will point at it.",
    r"int *ptr = &x;":
        r"Declare a pointer `ptr` and set it in one step. `*` in a declaration means `ptr` holds an address. `&x` is the address of `x`, so `ptr` points at `x`.",
    r"int y = *ptr;       /* read through ptr: y = 10 */":
        r"Read the `int` that `ptr` points at. Here `*` is the dereference operator: it means 'the thing at this address'. The value 10 is copied into `y`. `y` is a separate variable.",
    r"*ptr = 25;          /* write through ptr: x is now 25 */":
        r"Write through the pointer. `*ptr` on the left of `=` names the place `ptr` points at, which is `x`. So `x` changes and `ptr` stays the same.",
    r'printf("%d %d %d\n", x, y, *ptr);':
        r"Print `x`, `y` and the value `ptr` points at. The three values show that `y` kept the old copy, while `x` and `*ptr` are the same place.",

    # Cell 4: *p in an expression
    r"int c = 5, a, b;":
        r"Make three `int` variables in one line. Only `c` gets a value, 5. `a` and `b` get their values below.",
    r"int *p = &c;":
        r"Make a pointer `p` that holds the address of `c`. It points at `c`.",
    r"a = 4 * (c + 5);":
        r"Compute with `c` directly. This is the plain version, so the next line has something to compare with.",
    r"b = 4 * (*p + 5);":
        r"Compute the same sum through the pointer. `*p` is the value at the address, which is `c`. So `*p` works like `c` in any expression.",
    r'printf("a=%d b=%d\n", a, b);':
        r"Print both results. They match, because `*p` and `c` name the same place.",

    # Cell 5: NULL
    r"int *p = NULL;":
        r"Set a pointer to `NULL`. `NULL` is the address that points at nothing. A pointer you have not yet aimed should hold `NULL`, not garbage.",
    r"if (p == NULL)":
        r"Test the pointer before you use it. `==` compares two values. Reading through `NULL` is undefined behaviour and usually crashes, so this guard comes first.",
    r'printf("nothing to point at yet\n");':
        r"Run only when the test is true. It prints a message and never reads through `p`.",

    # Cell 6: swap
    r"#include <stdio.h>":
        r"Copy in the standard header that declares `printf`. Without it, the compiler does not know `printf`.",
    r"void swap(int *x, int *y)":
        r"Start a function `swap`. Its two parameters are pointers: each holds the address of an `int`. The caller passes addresses, so the function can reach the caller's variables. `void` means it returns nothing.",
    r"int t = *x;":
        r"Copy the value `x` points at into a spare variable `t`. This saves it. The next line is about to overwrite it.",
    r"*x = *y;":
        r"Copy the value at `y` into the place at `x`. This changes the caller's variable. A plain `int` parameter would only change a copy.",
    r"*y = t;":
        r"Put the saved value into the place at `y`. The swap is now complete.",
    r"int main(void)":
        r"Start the program. `main` is where C begins running. `void` says it takes no arguments.",
    r"int a = 10, b = 5;":
        r"Make two `int` variables, `a` and `b`. They belong to `main`, so only a pointer can let `swap` change them.",
    r"swap(&a, &b);":
        r"Call `swap` and pass the address of each variable. `&a` is the address of `a`. The function gets copies of the addresses, and each copy still points at the original.",
    r'printf("%d %d\n", a, b);':
        r"Print `a` and `b` to check that the values moved.",
    r"return 0;":
        r"End `main` and report success. 0 means no error.",

    # Cell 7: two results from one function
    r"void divide(int a, int b, int *q, int *r)":
        r"Start a function that gives back two results. A function can return only one value, so `q` and `r` are pointers. Each holds the address of a variable in the caller. The function writes the answers there.",
    r"*q = a / b;":
        r"Store the whole-number quotient in the place `q` points at. `/` on two ints drops the remainder.",
    r"*r = a % b;":
        r"Store the remainder in the place `r` points at. `%` gives what is left after the division.",
    r"int quot, rem;":
        r"Make two `int` variables in the caller, with no values yet. They are the places that `divide` will fill.",
    r"divide(17, 5, &quot, &rem);":
        r"Call `divide` and pass the addresses of `quot` and `rem`. After the call, both variables hold their answers.",
    r'printf("%d r %d\n", quot, rem);':
        r"Print the quotient, then the letter r, then the remainder.",

    # Cell 8: pointer arithmetic
    r"int a[5] = {10, 20, 30, 40, 50};":
        r"Make an array of 5 `int`. The items sit one after another in memory, each 4 bytes on.",

    # Cell 9: the size of a step
    r"double d[3] = {1.5, 2.5, 3.5};":
        r"Make an array of 3 `double`. Its items are 8 bytes each. The different item size is the point of this cell.",
    r"int *p = a;":
        r"Make an `int` pointer that holds the address of the first item. In this position, the array name `a` means the address of `a[0]`. No `&` is needed.",
    r'printf("%d %d %d\n", *p, *(p + 1), *(p + 2));':
        r"Print the first three items. `p + 1` is the address one item on, and `p + 2` is two items on. The brackets make the move happen first. `*` then reads the item there.",
    r"double *q = d;":
        r"Make a `double` pointer that holds the address of `d[0]`. A pointer's type tells the compiler how big a step is.",
    r'printf("%d %.1f\n", *(p + 2), *(q + 2));':
        r"Print the item two places on from each start. `p + 2` is the address of the third item, not the address plus 2 bytes. `*` then reads the value there.",
    r'printf("%d %d\n", (int)((char *)(p + 1) - (char *)p), (int)((char *)(q + 1) - (char *)q));':
        r"Measure one step in bytes. `(char *)` is a cast: it makes the compiler read the address as a byte address. The difference then counts bytes. The outer `(int)` casts the result so `%d` fits it.",

    # Cell 10: pointer subtraction
    r"int a[8];":
        r"Make an array of 8 `int`. Its items are never set, because only their positions matter here.",
    r"int *p = &a[1], *q = &a[6];":
        r"Make two pointers in one line. Each `*` belongs to its own name. `&a[1]` is the address of item 1, and `&a[6]` is the address of item 6.",
    r'printf("%d\n", (int)(q - p));':
        r"Subtract the pointers. The answer counts items, not bytes: the distance from item 1 to item 6. The `(int)` cast makes it fit `%d`.",

    # Cell 11: a[i] is *(a + i)
    r"int x[5] = {1, 2, 3, 4, 5};":
        r"Make an array of 5 `int` that holds 1 to 5. Item 2 holds 3, so each of the four reads below prints 3.",
    r"int *p = x;":
        r"Point `p` at the first item of `x`. This lets the next line use both `x` and `p` the same way.",
    r'printf("%d %d %d %d\n", x[2], *(x + 2), p[2], *(p + 2));':
        r"Read item 2 four ways. `[2]` on a pointer or an array means 'go 2 items on, then read'. It is the same as `*(x + 2)`. All four spellings name one place.",

    # Cell 12: sizeof on an array and a pointer
    r"int a[10];":
        r"Make an array of 10 `int`. The array is real storage, so `sizeof` can see all of it.",
    r'printf("%zu %zu %zu\n", sizeof a, sizeof p, sizeof *p);':
        r"Print three sizes. `sizeof a` is the whole array. `sizeof p` is the size of the pointer, which is just an address. `sizeof *p` is the size of the `int` it points at.",

    # Cell 13: walking with a pointer
    r"int a[] = {3, 1, 4, 1, 5}, n = 5, sum = 0;":
        r"Make an array of 5 `int`, a count `n`, and a running total `sum` that starts at 0. The empty `[]` lets the compiler count the items.",
    r"for (int *p = a; p < a + n; p++)":
        r"Walk the array with a pointer. `p` starts at the first item. The loop runs while `p` is below `a + n`, the address just past the last item. `p++` moves `p` on by one item.",
    r"sum += *p;":
        r"Add the item `p` points at to the total. `+=` means 'add to'. `*p` reads the item, not the address.",
    r'printf("%d\n", sum);':
        r"Print the total after the loop ends.",

    # Cell 14: *p++, (*p)++, ++*p
    r"int a[] = {5, 10, 15};":
        r"Make an array of 3 `int`. The next line, read above, points `p` at `a[0]`. The three lines after it each move `p` or change an item.",
    r"int v1 = (*p)++;     /* a[0] becomes 6, v1 = 5 */":
        r"The parentheses make `*p` happen first. `++` then adds 1 to the item, not to `p`. `v1` gets the old value, and `p` stays put.",
    r"int v2 = *p++;       /* v2 = 6, p moves to a[1] */":
        r"Without parentheses, `++` binds to `p`, not to the item. Read the item first, then move the pointer on by one item. The item itself does not change.",
    r"int v3 = ++*p;       /* a[1] becomes 11, v3 = 11 */":
        r"The `++` in front adds 1 to the item `p` points at, now `a[1]`. `v3` gets the new value. `p` does not move.",
    r'printf("%d %d %d | %d %d %d\n", v1, v2, v3, a[0], a[1], a[2]);':
        r"Print the three results, then the whole array. The array shows which items the three forms changed.",

    # Cell 15: a dangling pointer
    r"int *bad(void)":
        r"Start a function that returns a pointer to an `int`. The `*` before `bad` is part of the return type. This function is a mistake, as the next lines show.",
    r"int x = 5;":
        r"Make a local variable. It lives only while the function runs, then its memory is reused.",
    r"return &x;          /* x dies here; the address outlives it */":
        r"This line is the mistake. It returns the address of a local variable. When the function ends, `x` is gone, so the caller gets a dangling pointer. Reading through it is undefined behaviour.",

    # Cell 16: pointer to pointer
    r"int x = 7;":
        r"Make an `int` that holds 7. The two pointers below both lead to it.",
    r"int *p = &x;":
        r"Make a pointer `p` that holds the address of `x`. It is the first link of the chain.",
    r"int **pp = &p;":
        r"Make a pointer to a pointer. `**` in a declaration means `pp` holds the address of an `int *`. Here that is the address of `p`, so `pp` points at `p`.",
    r"**pp = 9;":
        r"Follow two arrows. The first `*` goes from `pp` to `p`. The second goes from `p` to `x`. So this writes 9 into `x`.",
    r'printf("%d %d %d\n", x, *p, **pp);':
        r"Print `x`, then the same value through one arrow, then through two. All three name the same place.",

    # Cell 17: a function that moves its caller's pointer
    r"void next_a(int *p)":
        r"Start a function that takes a pointer. `p` is a copy of the caller's pointer, as every parameter is a copy.",
    r"p++;                    /* moves the copy */":
        r"Move `p` on by one item. Only this function's copy moves.",
    r'printf("F: %d\n", *p);':
        r"Print the item the copy points at now. The F marks a line printed inside a function.",
    r"void next_b(int **pp)":
        r"Start a function that takes the address of a pointer. `int **` says that `pp` leads to an `int *`.",
    r"*pp = *pp + 1;          /* moves main's own pointer */":
        r"`*pp` is the caller's pointer itself. Take the address it holds, move one item on, and store the result back in it.",
    r"int a[2] = {10, 20};":
        r"Make an array of 2 `int`. The two values differ, so the output shows which item a pointer is at.",
    r"int *q = a;":
        r"Point `q` at the first item, the 10. This is the pointer that both functions try to move.",
    r"next_a(q);":
        r"Pass `q` itself. The function gets a copy of the address, so it cannot change `q`.",
    r'printf("M: %d\n", *q);':
        r"Print the item `q` points at, from `main`. The same line runs again after the second call, so the two results can be compared.",
    r"next_b(&q);":
        r"Pass the address of `q`. `&q` has the type `int **`, because `q` is an `int *`.",
}
