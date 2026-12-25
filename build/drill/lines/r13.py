"""
LINES · C DRILL · ROUND 13 (malloc and free)
One plain-English reading for every code line the round 13 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: malloc, one int
    r"int *p = malloc(sizeof(int));        /* 4 bytes on the heap */":
        r"Ask for a block of memory while the program runs. `malloc` takes a size in bytes and returns the address of the first byte, which `p` keeps. `*` in the declaration means `p` holds the address of an `int`. `sizeof(int)` is the size of one `int`, 4 bytes here.",
    r"if (p == NULL) return 1;":
        r"Check that the request worked. When no memory is left, `malloc` returns `NULL`, the address that points at nothing. Writing through `NULL` is undefined behaviour and usually crashes the program. `return 1` leaves `main` at once and reports a failure.",
    r"*p = 12;":
        r"Store 12 in the `int` that `p` points at. The block starts with junk in it, so it must be written before it is read.",
    r'printf("%d\n", *p);':
        r"Read the `int` back through `p` and print it.",
    r"free(p);":
        r"Give the block back to the system. Every successful `malloc` needs one `free`, or the memory leaks. After this line, `p` still holds the old address, and you must not use it.",

    # Cell 2: malloc, n ints
    r"// input: 5":
        r"A comment, not code. It shows what the user types when the program runs. The size of the array is known only at that moment.",
    r"int n;":
        r"Make a variable `n` that will hold the count the user types.",
    r'scanf("%d", &n);':
        r"Read a whole number from the keyboard into `n`. `&n` is the address of `n`. `scanf` needs an address to know where to store the number.",
    r"int *a = malloc(n * sizeof *a);      /* room for n ints, n known only now */":
        r"Ask for room for `n` ints. `sizeof *a` is the size of the `int` that `a` will point at, so `n * sizeof *a` is the size of `n` of them. `a` keeps the address of the first one.",
    r"if (a == NULL) {":
        r"Check the request before you use the block. The braces hold the two steps for a failure.",
    r'printf("out of memory\n");':
        r"Tell the user why the program stops.",
    r"return 1;":
        r"Leave `main` at once. A non-zero value tells the system that the program failed.",
    r"for (int i = 0; i < n; i++)":
        r"Visit each of the `n` slots. `i` is the slot number.",
    r"a[i] = i * i;                    /* use it exactly like an array */":
        r"Store a value in slot `i`. `a[i]` works on a pointer just as on an array name. The block starts with junk in it, so each slot must be written before it is read.",
    r'printf("%d ", a[i]);':
        r"Print one slot and a space. The loop runs again to print them all on one line.",
    r'printf("\n");':
        r"End the line once, after the loop.",
    r"free(a);":
        r"Give the whole block back with one call, however many ints it holds.",

    # Cell 3: free and a dangling pointer
    r"double *d = malloc(3 * sizeof *d);":
        r"Ask for room for 3 `double` values. `d` holds the address of the block. `sizeof *d` stays right if the type of `d` changes later.",
    r"if (d == NULL) return 1;":
        r"Stop if the request failed. The check is on one line here.",
    r"d[0] = 1.5;":
        r"Store a value in the first slot of the block.",
    r'printf("%.1f\n", d[0]);':
        r"Print it with one digit after the point.",
    r"free(d);":
        r"Give the block back. `d` still holds the old address, so it is now a dangling pointer: it points at memory that is no longer yours.",
    r"d = NULL;              /* a dangling pointer, made harmless */":
        r"Overwrite the dead address with `NULL`. A later use through `d` then usually crashes at once, instead of quietly reading memory that something else may own.",
    r"free(d);               /* free(NULL) is defined to do nothing */":
        r"Call `free` on `NULL`. This is safe by definition: it does nothing. Without the line before, this second `free` would be a double free, which is undefined behaviour.",
    r'printf("%s\n", d == NULL ? "freed" : "?");':
        r"Print `freed` when `d` is `NULL`. `a ? b : c` gives `b` if `a` is true, and `c` if not.",

    # Cell 4: calloc
    r"int *counts = calloc(10, sizeof *counts);   /* ten zeros */":
        r"Ask for 10 `int` slots that start at zero. `calloc` takes a count and a size. Unlike `malloc`, it clears the block, so the counters need no loop to reset them.",
    r"if (counts == NULL) return 1;":
        r"Stop if the request failed. `calloc` can fail just as `malloc` can.",
    r"int digits[] = {3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5};":
        r"Make an array of the digits to count. The empty `[]` lets the compiler count the items.",
    r"for (int i = 0; i < 11; i++)":
        r"Visit each of the 11 digits.",
    r"counts[digits[i]]++;":
        r"Use the digit as a slot number, and add 1 to that slot. So `counts[3]` counts the 3s. This works because the slots start at zero.",
    r"for (int d = 0; d < 10; d++)":
        r"Visit each digit from 0 to 9.",
    r'printf("%d", counts[d]);':
        r"Print how many times the digit `d` appeared. There is no space, so the ten counts form one row of numbers.",
    r"free(counts);":
        r"Give the block back. A `calloc` block needs one `free`, just like a `malloc` block.",

    # Cell 5: realloc, a block that grows
    r"int *p = malloc(2 * sizeof *p);":
        r"Ask for room for 2 `int` values. `p` holds the address of the block.",
    r"p[0] = 7;":
        r"Store a value that the later lines can check.",
    r"p[1] = 8;":
        r"Fill the second slot. The block is now full.",
    r"int *q = realloc(p, 4 * sizeof *p);  /* room for 4 ints now */":
        r"Ask to resize the block to 4 ints. `realloc` takes the old address and the new total size in bytes. It returns the new address, which goes in a second pointer `q`, not in `p`.",
    r"if (q == NULL) { free(p); return 1; }":
        r"If the resize failed, the old block still exists. Give it back, then stop.",
    r"p = q;":
        r"The resize worked, so `p` takes the new address. The block may have moved, and then the old address is no longer valid.",
    r"p[2] = 9;":
        r"Use the third slot. It exists only since the block grew.",
    r'printf("%d %d %d\n", p[0], p[1], p[2]);':
        r"Print the two old values and the new one. The old two show that `realloc` kept the contents.",

    # Cell 6: realloc, a request that fails
    r"// warns: -Walloc-size-larger-than":
        r"A comment, not code. It names the compiler warning that the huge size in the next lines triggers on purpose.",
    r"int *p = malloc(4 * sizeof *p);":
        r"Ask for room for 4 `int` values. `p` holds the address of the block.",
    r"int *q = realloc(p, (size_t)-1);         /* far too big: this realloc fails */":
        r"Ask to resize the block to an impossible size. The cast `(size_t)-1` turns -1 into the largest size number. The result goes in a second pointer `q`, not in `p`, so a failure cannot lose the old address.",
    r'printf("failed=%d, old block still holds %d\n", q == NULL, p[0]);':
        r"Show that the request failed and that the old block was not freed. `q == NULL` gives 1 for true. `p[0]` still holds the stored value.",
    r"q = realloc(p, 8 * sizeof *p);           /* a size that works */":
        r"Ask to resize the block to 8 slots. `realloc` keeps the old contents. It may move the block, so it returns the new address.",
    r"if (q != NULL) {":
        r"Test the answer before you use it. `!=` means 'is not equal to'. The braces hold every step that needs the new block, so none of them runs when the resize failed.",
    r"p = q;                               /* only now replace the old pointer */":
        r"Replace the old address only when the resize worked. If `p` took `NULL` here, the block would be lost, and that is a leak.",
    r"p[7] = 70;":
        r"Use the new last slot. It exists now that the block holds 8, and this line runs only when the resize worked.",
    r'printf("%d %d\n", p[0], p[7]);':
        r"Print the first slot and the last. The first shows that the old content survived the resize.",

    # Cell 7: functions that return memory
    r"#include <stdio.h>":
        r"Copy in the standard header that declares `printf`. Without it, the compiler does not know `printf`.",
    r"#include <stdlib.h>":
        r"Copy in the header that declares `malloc` and `free`.",
    r"#include <string.h>":
        r"Copy in the header that declares `strlen` and `strcpy`.",
    r"char *my_strdup(const char *s)      /* the caller must free the result */":
        r"Start a function that returns a pointer to a new copy of a text. `char *` before the name is the return type: an address of a `char`. `const` promises not to change the input. The block is on the heap, so the caller must free it.",
    r"char *copy = malloc(strlen(s) + 1);     /* +1 for the '\0' */":
        r"Ask for room for the whole text. `strlen` does not count the end marker `\0`, so the `+ 1` adds a slot for it. Without it, the copy would write one byte past the block.",
    r"if (copy != NULL)":
        r"Copy only when the request worked.",
    r"strcpy(copy, s);":
        r"Copy the text, with its `\0`, into the new block.",
    r"return copy;":
        r"Hand the address to the caller. The block is on the heap, so it outlives the function, unlike a local variable. If `malloc` failed, the caller gets `NULL`.",
    r"int *range(int n)                   /* 0, 1, …, n-1, on the heap */":
        r"Start a function that returns a block of `n` whole numbers. The `*` before `range` is part of the return type.",
    r"int *a = malloc(n * sizeof *a);":
        r"Ask for room for `n` `int` values.",
    r"if (a != NULL)":
        r"Fill the block only when the request worked.",
    r"a[i] = i;":
        r"Fill each slot with its own position. The loop around this line is the same loop shape as before.",
    r"return a;":
        r"Hand the block to the caller, who must free it.",
    r"int main(void)":
        r"Start the program. `main` is where C begins running. `void` says it takes no arguments.",
    r'char *name = my_strdup("Ada");':
        r"Get a heap copy of the text. `name` now owns a block and must free it.",
    r"int *r = range(4);":
        r"Get a heap block of 4 numbers. `r` owns it.",
    r"if (name == NULL || r == NULL) {":
        r"Check both results. `||` means 'or'. If either request failed, the program cannot go on.",
    r"free(name);":
        r"Give the text block back. This line also appears below, on the normal path. Here it runs on the failure path, where `name` may be `NULL`. `free(NULL)` does nothing, so the call is safe.",
    r"free(r);":
        r"Give the number block back, for the same reasons. Each block gets exactly one `free` on each path out of `main`.",
    r"name[0] = 'E';":
        r"Change the first letter. This is allowed because the copy is on the heap and belongs to the program. A text literal would not allow it.",
    r'printf("%s %d %d\n", name, r[3], (int)strlen(name));':
        r"Print the text, the last of the 4 numbers, and the text length. The `(int)` cast turns the size into an `int` so `%d` fits.",
    r"return 0;":
        r"End `main` and report success. 0 means no error.",

    # Cell 8: a growing array
    r"// input: 4 8 15 16 23 42 7":
        r"A comment, not code. It shows what the user types: seven numbers. The program does not know the count beforehand.",
    r"int cap = 2, n = 0, x;":
        r"Make three variables. `cap` is the capacity: how many slots the block has. `n` is how many are in use. `x` holds each number as it is read.",
    r"int *a = malloc(cap * sizeof *a);":
        r"Start with a small block, room for `cap` numbers.",
    r"if (a == NULL) return 1;":
        r"Stop if the request failed.",
    r'while (scanf("%d", &x) == 1) {':
        r"Read numbers until the input ends or is not a number. `scanf` returns how many values it stored, so `== 1` means one more number arrived. `&x` is the address `scanf` writes to.",
    r"if (n == cap) {":
        r"Test whether the block is full. When every slot is in use, there is no room for the next number.",
    r"int *bigger = realloc(a, 2 * cap * sizeof *a);":
        r"Ask for a block twice as big. The result goes in `bigger`, not in `a`, so a failure cannot lose the old block. Doubling keeps the total copying small.",
    r"if (bigger == NULL) { free(a); return 1; }":
        r"If the resize failed, give back the old block and stop. The old block still exists after a failed `realloc`, so it must be freed.",
    r"a = bigger;":
        r"Switch to the new block. `realloc` may have moved it, so the old address in `a` may no longer be valid.",
    r"cap *= 2;":
        r"Record the new capacity. `*=` means 'multiply this variable by'.",
    r'printf("[grew to %d] ", cap);':
        r"Print a note each time the block grows, so you can see when it happens.",
    r"a[n++] = x;":
        r"Store the number in the next free slot. `n++` gives the old value to the index, then adds 1. So the next number goes one slot on.",
    r'printf("\n%d items, capacity %d, last %d\n", n, cap, a[n - 1]);':
        r"Print the count in use, the capacity, and the last item read. `a[n - 1]` is the last slot in use, since `n` counts items.",
}
