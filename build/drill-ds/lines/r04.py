"""
LINES · DS DRILL · ROUND 4 (circular and doubly linked lists)
One plain-English reading for every code line the round 4 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: a circular list, the last node points at the first
    r'''struct cell { int v; struct cell *next; };''':
        r"""Declare the node type. A node holds a value, `v`, and `next`, a pointer to another node. A pointer (`*`) holds an address. In a ring, `next` is never `NULL`.""",
    r'''struct cell p = {.v = 10}, q = {.v = 20}, r = {.v = 30};''':
        r"""Make three nodes. `{.v = 10}` sets the field named `v` and gives every other field the value 0, so `next` starts as `NULL`. The links come next.""",
    r'''q.next = &r;''':
        r"""Link `q` to `r`. `&r` is the address of `r`. The dot is used because `q` is a node, not a pointer to one.""",
    r'''r.next = &p;                 /* closes the loop */''':
        r"""Link the last node back to the first. This one write makes the list a ring: no node has a `NULL` link now.""",
    r'''p.next = &q;''':
        r"""Link `p` to `q`. The ring is now p, q, r, and back to p.""",
    r'''struct cell *rear = &r;''':
        r"""Keep a pointer to the last node. A ring is tracked by its rear, not its front. From `rear`, the rear is one step away, and the front is `rear->next`, also one step.""",
    r'''printf("rear %d, front %d\n", rear->v, rear->next->v);''':
        r"""Print the rear value, then the front value. `->` means "follow this pointer, then take the field". `rear->next->v` follows two links. The output `rear 30, front 10` shows both ends reached in O(1).""",

    # Cell 2: walking one lap
    r'''struct cell x = {.v = 4}, y = {.v = 9}, z = {.v = 1};''':
        r"""Make three nodes with values 4, 9 and 1. The next line links them.""",
    r'''x.next = &y; y.next = &z; z.next = &x;''':
        r"""Link x to y to z, and z back to x. Three writes on one line make a closed ring. There is no `NULL` anywhere.""",
    r'''struct cell *rear = &z;''':
        r"""The rear is `z`, so the front is `x`. Only `rear` is kept.""",
    r'''if (rear != NULL) {                  /* an empty ring has no front */''':
        r"""Guard the empty ring first. An empty ring is `rear == NULL`. Then `rear->next` would read through `NULL` and crash.""",
    r'''struct cell *it = rear->next;''':
        r"""Start the walker on the front node. `it` is a copy, so `rear` does not move.""",
    r'''do {''':
        r"""Start a loop that runs its body first and tests afterward. The walk starts on the node where it must stop. A test before the first step would end the walk at once.""",
    r'''printf("%d ", it->v);''':
        r"""Print the value in the current node, then a space. `%d` prints a whole number.""",
    r'''it = it->next;''':
        r"""Move to the next node. After the last node, this lands on the front again, not on `NULL`.""",
    r'''} while (it != rear->next);      /* one lap done */''':
        r"""Test after the step: continue until `it` is back on the front, `rear->next`. Comparing with `rear` instead would stop one node early and never print the rear.""",
    r'''printf("\n");''':
        r"""End the output line. The output is `4 9 1`.""",

    # Cell 3: inserting and deleting at the ends of a ring
    r'''#include <stdio.h>''':
        r"""Load the header that declares `printf`. This cell is a whole program, because `show` is a function of its own.""",
    r'''int main(void) {''':
        r"""The start of the program. `main` is the function that runs first.""",
    r'''struct cell *rear = &y;''':
        r"""The rear is `y`, so the front is `x`.""",
    r'''return 0;''':
        r"""End `main` and report success. 0 means "no error".""",
    r'''static void show(const char *what, struct cell *rear) {''':
        r"""Start a function that prints one label and then the whole ring. `what` is the label text. `rear` is a copy of the pointer, which is enough for reading.""",
    r'''printf("%-13s", what);''':
        r"""Print the label, padded with spaces to 13 characters, so the lists line up. The `-` puts the text on the left.""",
    r'''} while (it != rear->next);''':
        r"""Stop when the walk is back on the front: one lap is done.""",
    r'''printf("(rear %d)\n", rear->v);''':
        r"""Print which node is the rear, then end the line.""",
    r'''show("start", rear);''':
        r"""Print the ring before any change: 2 3.""",
    r'''f.next = rear->next;                 /* front insert */''':
        r"""Step 1 of the front insert: the new node `f` points at the old front. This comes first, because `rear->next` is the only place that holds the address of the front.""",
    r'''rear->next = &f;''':
        r"""Step 2: the rear now points at `f`, so `f` is the new front.""",
    r'''show("front insert", rear);''':
        r"""Print the ring: 1 is the new front, and the rear is still 3.""",
    r'''g.next = rear->next;                 /* rear insert: the same two writes ... */''':
        r"""Step 1 again, for a rear insert: the new node `g` points at the front.""",
    r'''rear = &g;                           /* ... then rear moves on */''':
        r"""The one extra step of a rear insert: `g` becomes the rear. The front insert and the rear insert differ only here.""",
    r'''show("rear insert", rear);''':
        r"""Print the ring: 4 is last, and it is the rear.""",
    r'''rear->next = rear->next->next;       /* front delete */''':
        r"""The one write that deletes the front. Read the right side from the left: from the rear, go to the front, then to the node after it. The rear now points there, so the old front is out of the ring.""",
    r'''show("front delete", rear);''':
        r"""Print the ring: 1 is gone, and the front is 2.""",
    r'''struct cell *pred = rear->next;      /* rear delete: walk to the node before it */''':
        r"""Start a walker on the front. To delete the rear, you need the node before it. A ring has no link backward, so you must walk.""",
    r'''while (pred->next != rear)''':
        r"""Walk until the next node is the rear. Then `pred` is the second-last node, the one whose link must change.""",
    r'''pred->next = rear->next;''':
        r"""The second-last node points at the front, which keeps the ring closed. The old rear is now out of the ring.""",
    r'''show("rear delete", rear);''':
        r"""Print the ring: 4 is gone, and the rear is 3 again.""",
    r'''struct cell x = {.v = 2}, y = {.v = 3}, f = {.v = 1}, g = {.v = 4};''':
        r"""Make four nodes. `x` and `y` form the starting ring. `f` and `g` are new nodes to insert.""",
    r'''x.next = &y; y.next = &x;''':
        r"""Link x and y into a two-node ring. Each points at the other.""",
    r'''rear->next = &g;''':
        r"""The old rear points at `g`. Step 2 is the same as for the front insert.""",
    r'''pred = pred->next;''':
        r"""Move one node on.""",
    r'''rear = pred;''':
        r"""The second-last node becomes the rear.""",

    # Cell 4: a doubly linked node
    r'''struct seg { char ch; struct seg *prev, *next; };''':
        r"""Declare a doubly linked node. It holds a character, `ch`, and two pointers: `prev` to the node before, `next` to the node after. The price is one more pointer per node.""",
    r'''struct seg p = {.ch = 'p'}, q = {.ch = 'q'}, r = {.ch = 'r'};''':
        r"""Make three nodes holding the characters p, q and r. `'p'` in single quotes is one character. Both links of each start as `NULL`.""",
    r'''p.next = &q; q.prev = &p;''':
        r"""Link p and q in both directions. Every link is stored twice, so both writes are needed. With only one, the list would read differently forward and backward.""",
    r'''q.next = &r; r.prev = &q;''':
        r"""Link q and r in both directions. The first node's `prev` and the last node's `next` stay `NULL`.""",
    r'''for (struct seg *it = &p; it != NULL; it = it->next) putchar(it->ch);''':
        r"""Walk forward from `p`. `putchar` prints one character. The loop stops at `NULL`, after the last node. It prints `pqr`.""",
    r'''putchar('\n');''':
        r"""Print a newline character, so the next output starts on a new line.""",
    r'''for (struct seg *it = &r; it != NULL; it = it->prev) putchar(it->ch);''':
        r"""Walk backward from `r`, following `prev`. This is what the second pointer buys. It prints `rqp`.""",
    r'''printf("%c %c\n", q.prev->next->ch, q.next->prev->ch);''':
        r"""Go back then forward, and forward then back, from `q`. Each trip lands on `q` again. `%c` prints one character. The output is `q q`.""",

    # Cell 5: inserting after a node
    r'''struct seg { int v; struct seg *prev, *next; };''':
        r"""The same doubly linked node, with an `int` value this time.""",
    r'''struct seg a = {.v = 1}, b = {.v = 2}, c = {.v = 3}, nd = {.v = 9};''':
        r"""Make four nodes. `a`, `b` and `c` form a list. `nd` (9) is the new node to insert after `b`.""",
    r'''a.next = &b; b.prev = &a; b.next = &c; c.prev = &b;''':
        r"""Link the list 1, 2, 3 in both directions. That is four writes for two links.""",
    r'''struct seg *at = &b;''':
        r"""The node to insert after. It is `b`, which has a follower, `c`.""",
    r'''nd.prev = at;                        /* new node: back link */''':
        r"""Step 1: the new node points back at `at`. This write changes only `nd`, so it is always safe.""",
    r'''nd.next = at->next;                  /* its forward link */''':
        r"""Step 2: the new node points forward at the old follower. Read `at->next` now, before step 4 overwrites it.""",
    r'''if (at->next != NULL)''':
        r"""Check that `at` has a follower. On the last node, `at->next` is `NULL`, and writing through it would crash.""",
    r'''at->next->prev = &nd;            /* old follower: back link */''':
        r"""Step 3: the old follower points back at the new node. This is the write that gets forgotten. Without it, a forward walk still works, and only a backward walk skips 9.""",
    r'''at->next = &nd;                      /* predecessor links forward */''':
        r"""Step 4: `at` points forward at the new node. Do it last, because steps 2 and 3 read the old `at->next`.""",
    r'''for (struct seg *it = &c; it != NULL; it = it->prev)''':
        r"""Walk backward from `c` along `prev`. This is the walk that would show a missing step 3.""",

    # Cell 6: unlinking a node
    r'''struct seg d = {.v = 4}, c = {.v = 3, .next = &d}, b = {.v = 2, .next = &c}, a = {.v = 1, .next = &b};''':
        r"""Make four nodes, last first, setting each forward link as it is created. `.next = &d` is allowed because `d` is declared earlier on the same line. The back links come next.""",
    r'''b.prev = &a; c.prev = &b; d.prev = &c;''':
        r"""Set the back links. The first node, `a`, keeps `prev` as `NULL`. The list is 1, 2, 3, 4.""",
    r'''struct seg *start = &a;''':
        r"""The head: a pointer to the first node. It may need to change when the first node is removed.""",
    r'''struct seg *dead = &a;                   /* remove the head */''':
        r"""Name the node to remove. Here it is the first node. Because you hold it, no search is needed.""",
    r'''if (dead->prev != NULL)''':
        r"""Does the node have a predecessor? If it does, that predecessor must skip it.""",
    r'''dead->prev->next = dead->next;''':
        r"""The node before `dead` now points past it, to the node after.""",
    r'''else''':
        r"""No predecessor: the node is the first one.""",
    r'''start = dead->next;''':
        r"""Move the head to the second node. The head itself changes, because no earlier node holds a link to repair.""",
    r'''if (dead->next != NULL)''':
        r"""Does the node have a follower? On the last node it does not, and then nothing is written.""",
    r'''dead->next->prev = dead->prev;''':
        r"""The node after `dead` now points back past it, to the node before. For the first node, `dead->prev` is `NULL`, so the new first node gets `prev` = `NULL`.""",
    r'''for (struct seg *it = start; it != NULL; it = it->next)''':
        r"""Walk forward from the head to show the result.""",
    r'''printf("| start %d, its prev is %s\n", start->v, start->prev == NULL ? "NULL" : "set");''':
        r"""Print the first value and whether its `prev` is `NULL`. `%s` prints a string. `a ? b : c` means "if `a` then `b`, else `c`". The output `2 3 4 | start 2, its prev is NULL` shows the list repaired.""",

    # Added 2026-12-25 with the lesson’s last part
    r'''struct cell row[5] = {{.v = 1}, {.v = 2}, {.v = 3}, {.v = 4}, {.v = 5}};''':
        r'''Make five nodes in an array, holding the players 1 to 5. Their `next` pointers start as `NULL`.''',
    r'''for (int idx = 0; idx < 5; idx++)''':
        r'''Visit each node once, to give it its `next`.''',
    r'''row[idx].next = &row[(idx + 1) % 5];''':
        r'''Point each node at the one after it. `% 5` turns index 5 back into 0, so the last node points at the first and the ring is closed.''',
    r'''struct cell *pred = &row[4];             /* the rear */''':
        r'''Start on the rear, the node before player 1. `pred` is short for predecessor: the node before the one we care about.''',
    r'''int k = 3;''':
        r'''Every third player leaves.''',
    r'''while (pred->next != pred) {''':
        r'''Play while at least two nodes are left. A single node points at itself.''',
    r'''for (int step = 1; step < k; step++)''':
        r'''Repeat k − 1 times. It starts at 1 and stops before k.''',
    r'''struct cell *gone = pred->next;''':
        r'''The node after `pred` is the k-th player. Keep its address, because the next lines still need it.''',
    r'''printf("%d ", gone->v);''':
        r'''Print who leaves.''',
    r'''pred->next = gone->next;''':
        r'''Unlink: `pred` now skips over the node that left. `pred` itself stays where it is, just before the next count.''',
    r'''printf("| %d\n", pred->v);''':
        r'''The loop has ended, so `pred` is the only node in the ring: the winner.''',
}
