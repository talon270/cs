"""
LINES · DS DRILL · ROUND 2 (lists: array against linked list)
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
    # Cell 1: insert at the front of an array
    r'int a[7] = {20, 30, 40, 50, 60, 70}, n = 6, moves = 0;':
        r'Make an array `a` with room for 7 ints and put 6 values in it. The seventh slot is spare, so the insert has room to grow. `n` counts the items in use. `moves` counts how many items shift.',
    r'for (int s = n; s > 0; s--) {':
        r'Start `s` at the first free slot, `n`, and count down to 1. `s--` subtracts 1 from `s`. Going backward matters: a forward copy would overwrite an item before it moved.',
    r'a[s] = a[s - 1];':
        r'Copy the item one place to the left into slot `s`. Each copy moves one item one place on and opens the gap at the front.',
    r'moves++;':
        r'Add 1 to `moves` for each item copied. `++` means "add 1 to this variable". The final count is the cost of the insert.',
    r'a[0] = 10;':
        r'Put the new value in slot 0, which the loop has just freed. Without the shifting, this line would overwrite 20.',
    r'n++;':
        r'The list now holds one more item, so add 1 to `n`. The array does not track its own length, so your code must do it.',
    r'printf("moves=%d first=%d last=%d\n", moves, a[0], a[n - 1]);':
        r'Print the three numbers that prove the insert. `printf` prints text. Each `%d` takes the next argument as a whole number. `\n` ends the line. `a[n - 1]` is the last item in use, not the spare slot.',
    r'printf("%d %d\n", (int)((char *)&a[4] - (char *)&a[0]), (int)sizeof a[0]);':
        r'Show the address formula at work. `&a[4]` is the address of item 4. Casting to `char *` (a cast changes how a value is read) makes the subtraction count bytes, not items. `sizeof a[0]` is the size of one item in bytes. Each `(int)` makes the result an `int`, so `%d` can print it.',

    # Cell 2: the node type and its size
    r'struct cell { int val; struct cell *link; };':
        r'Declare a node type named `struct cell`. It holds a value, `val`, and a pointer, `link`. A pointer (`*`) holds the address of another node. This is how one node leads to the next.',
    r'printf("%zu %zu %zu\n", sizeof(int), sizeof(struct cell *), sizeof(struct cell));':
        r'Print three sizes in bytes. `sizeof` gives the size of a type. `%zu` is the print code for a size. The output shows the node is bigger than its two fields added together.',

    # Cell 3: making one node
    r'#include <stdio.h>':
        r'Copy in the standard header that declares `printf`. Without it, the compiler does not know what `printf` is.',
    r'#include <stdlib.h>':
        r'Copy in the header that declares `malloc` and `free`, the two calls that reserve and release memory.',
    r'static struct cell *make(int v) {':
        r'Start a function `make` that takes a value `v` and returns a pointer to a new node. The `*` before `make` belongs to the return type. `static` keeps the function private to this file.',
    r'struct cell *c = malloc(sizeof *c);':
        r'Ask the system for one block big enough for a node and keep its address in `c`. `sizeof *c` means "the size of what `c` points at", which stays right if you add fields later.',
    r'if (c != NULL) {':
        r'Check that `malloc` found room. It returns `NULL` (the address that points at nothing) when it fails. Writing through `NULL` would crash.',
    r'c->val = v;':
        r'Store the value in the new node. `->` means "follow this pointer, then take the field". It is shorthand for `(*c).val`.',
    r'c->link = NULL;':
        r'Set the link so the node is a valid end of a list. `malloc` leaves old garbage in the block, and a garbage link would send a walk to a random address.',
    r'return c;':
        r'Hand the address back to the caller. The block lives on the heap, the memory that `malloc` hands out. A heap block outlives the function. If `malloc` failed, `c` is `NULL` and the caller gets that.',
    r'int main(void) {':
        r'Start the program. `main` is where C begins running. `void` says it takes no arguments.',
    r'struct cell *c = make(5);':
        r'Build one node holding 5 and keep its address in `c`.',
    r'if (c == NULL) return 1;':
        r'Stop at once if the node could not be made. A non-zero return tells the system the program failed.',
    r'printf("%d %d\n", c->val, c->link == NULL);':
        r'Print the stored value, then the result of a test. `c->link == NULL` is 1 when true and 0 when false, so the second number proves the link was set. It prints `5 1`.',
    r'free(c);':
        r'Give the block back to the system. Every `malloc` needs one `free`, or the memory leaks.',
    r'return 0;':
        r'End `main` and report success. 0 means "no error".',

    # Cell 4: linking by hand and the first walk
    r'struct cell c = {30, NULL}, b = {20, &c}, a = {10, &b};':
        r'Build three nodes as ordinary variables, last first. `{30, NULL}` sets `val` and `link` in order. `&c` is the address of `c`, so `b` points at `c` and `a` points at `b`. The order lets each address exist when it is used.',
    r'struct cell *head = &a;':
        r'Keep a pointer to the first node. This is the head. It is the one thing you must hold: without it, no node can be reached.',
    r'for (struct cell *p = head; p != NULL; p = p->link)':
        r'Walk the list. `p` starts at the head. The loop runs while `p` points at a node. The last part moves `p` to the next node. After the last node, `p` becomes `NULL` and the loop stops.',
    r'printf("%d -> ", p->val);':
        r'Print the current node value and an arrow. The loop body is this one line, so it runs once per node.',
    r'printf("NULL\n");':
        r'End the picture with the word NULL, as the last link is NULL. `\n` starts a new line.',
    r'struct cell *none = NULL;':
        r'Make an empty list. An empty list is a head that points at nothing.',
    r'for (struct cell *p = none; p != NULL; p = p->link)':
        r'The same walk on the empty list. The test `p != NULL` fails on the first check, so the body never runs and no special case is needed.',
    r'printf("never printed\n");':
        r'This line is the proof: if the walk were wrong on an empty list, this text would appear. It does not.',
    r'printf("empty list: nothing above\n");':
        r'Print a marker after the empty walk. The output then shows that the loop ran zero times and the program went on.',

    # Cell 5: the walk skeleton
    r'for (p = head; p != NULL; p = p->link) {':
        r'The standard walk. Reuse this shape for every list job. `p` is a spare pointer, so `head` is never moved and the front of the list is never lost.',
    r'/* use p->val */':
        r'A comment, not code. It marks where the work on each node goes.',

    # Cell 6: three loops, three tests
    r'struct cell *head = &a, *p;':
        r'Declare the head and a spare pointer `p` in one line. Each name needs its own `*`.',
    r'int all = 0, short_by_one = 0;':
        r'Two counters, one per loop. Comparing them shows how the two tests differ.',
    r'for (p = head; p != NULL; p = p->link) all++;':
        r'Count every node with the safe test. `p != NULL` stops after the last node, so every node is counted. It counts 3.',
    r'for (p = head; p->link != NULL; p = p->link) short_by_one++;':
        r'Count with the other test. `p->link != NULL` stops while `p` is on the last node, so the body skips it. It counts 2. On an empty list `p->link` reads through `NULL` and crashes.',
    r'printf("%d %d\n", all, short_by_one);':
        r'Print both counts side by side. The output `3 2` shows the one-node difference.',
    r'for (p = head; p->link != NULL; p = p->link)':
        r'Use the stop-on-the-last-node test on purpose, to find the last node itself.',
    r';':
        r'An empty body. All the work is in the loop header, which moves `p` until it sits on the last node.',
    r'printf("last=%d\n", p->val);':
        r'After the loop, `p` is on the last node. Print its value. It prints `last=30`.',

    # Cell 7: reaching a position
    r'struct cell e = {50, NULL}, d = {40, &e}, c = {30, &d}, b = {20, &c}, a = {10, &b};':
        r'Build a five-node list, last node first, so each address exists before it is used. The values are 10, 20, 30, 40, 50.',
    r'struct cell *p = &a;':
        r'Start the walker on the first node. A list has no formula to jump to a position, so you start here and follow links.',
    r'int hops = 0;':
        r'Count the hops, the number of times `p` moves. The count is the cost of reaching a node.',
    r'while (p->val != 30) {':
        r'Keep going until `p` is on the node holding 30. A `while` loop fits because the stop depends on the data, not on a count.',
    r'p = p->link;':
        r'Move to the next node by following the link. This is the only way to go forward in a singly linked list.',
    r'hops++;':
        r'Count one hop for each move.',
    r'printf("hops=%d\n", hops);':
        r'Print the cost. It prints `hops=2`: the node holding 30 is 2 hops from the head. The node at position 799 would take 799 hops.',
}
