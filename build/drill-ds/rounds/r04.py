"""
ROUND 04 · DS DRILL · circular and doubly linked lists (CSD102 Lec 7)
  · a circular list tracked by its rear: front = rear->next, no NULL in the loop
  · walking one lap, and why `while (p != NULL)` never ends there
  · inserting and deleting at the ends of a ring, and why only delete-rear walks
  · a doubly node: prev and next, one more pointer for two-way travel
  · inserting after a node, unlinking a node, the ends, and the four wiring bugs
  · the elimination game (Josephus) on a ring: a practice paper asks it, no slide does

Written fresh on the lecture's ideas and the exam's question shapes, never copied
from either (PLAN-ds-drill.md A3). Cards use struct cell / struct seg with the
names v, prev and next, and every program owns its nodes on the stack, so a
program that goes wrong never leaks and a proof never trips the leak check.
Every answer is run under gcc and clang by build/drill_ds.py.
"""

from __future__ import annotations


def _ln(code: str, needle: str) -> int:
    """The 1-based line of the first line that contains needle: a card names its
    line by what it says, so editing the code never leaves the number behind."""
    for n, line in enumerate(code.split("\n"), 1):
        if needle in line:
            return n
    raise ValueError(f"no line holds {needle!r}")


# ---- shared code ---------------------------------------------------------

# A three-node ring 1 -> 2 -> 3 -> back to 1, rear on the node holding 3.
RING3 = """struct cell { int v; struct cell *next; };
struct cell r1 = {.v = 1}, r2 = {.v = 2}, r3 = {.v = 3};
r1.next = &r2; r2.next = &r3; r3.next = &r1;
struct cell *rear = &r3;"""

# Four segments a-b-c-d, doubly linked, with b unlinked by repairing only the forward link.
SEG4 = """struct seg { int v; struct seg *prev, *next; };
struct seg d = {.v = 4}, c = {.v = 3, .next = &d}, b = {.v = 2, .next = &c}, a = {.v = 1, .next = &b};
b.prev = &a; c.prev = &b; d.prev = &c;
a.next = b.next;"""

FRONT_FIRST = """struct cell { int v; struct cell *next; };
struct cell r1 = {.v = 1}, r2 = {.v = 2}, r3 = {.v = 3}, fresh = {.v = 9};
r1.next = &r2; r2.next = &r3; r3.next = &r1;
struct cell *rear = &r3;
"""
LAP4 = """struct cell *it = rear->next;
for (int lap = 0; lap < 4; lap++) {
    printf("%d ", it->v);
    it = it->next;
}
printf("\\n");"""

CHAIN5 = """struct seg { int v; struct seg *prev, *next; };
int vals[5] = {17, 4, 29, 63, 11};
struct seg row[5] = {{.v = 0}};
for (int idx = 0; idx < 5; idx++) {
    row[idx].v = vals[idx];
    if (idx > 0) {
        row[idx].prev = &row[idx - 1];
        row[idx - 1].next = &row[idx];
    }
}
struct seg *head = &row[0];"""

# ---- whole programs -------------------------------------------------------

RING_TRACE = """#include <stdio.h>

struct cell {
    int v;
    struct cell *next;
};

struct cell *add_front(struct cell *rear, struct cell *nd) {
    if (rear == NULL) {
        nd->next = nd;
        return nd;
    }
    struct cell *first = rear->next;
    nd->next = first;
    rear->next = nd;
    return rear;
}

struct cell *add_back(struct cell *rear, struct cell *nd) {
    rear = add_front(rear, nd);
    return nd;
}

int main(void) {
    struct cell pool[4] = {{.v = 5}, {.v = 6}, {.v = 7}, {.v = 8}};
    struct cell *rear = NULL;
    rear = add_back(rear, &pool[0]);
    rear = add_front(rear, &pool[1]);
    rear = add_back(rear, &pool[2]);
    rear = add_front(rear, &pool[3]);
    printf("rear=%d front=%d\\n", rear->v, rear->next->v);
    struct cell *it = rear;
    for (int hop = 0; hop < 6; hop++) {
        it = it->next;
        printf("%d ", it->v);
    }
    printf("\\n");
    return 0;
}"""

DBACK = """#include <stdio.h>

struct seg {
    char ch;
    struct seg *prev, *next;
};

void join(struct seg *x, struct seg *y) {
    x->next = y;
    y->prev = x;
}

int main(void) {
    struct seg seq[5] = {{.ch = 'm'}, {.ch = 'a'}, {.ch = 'p'}, {.ch = 'l'}, {.ch = 'e'}};
    for (int idx = 0; idx < 4; idx++)
        join(&seq[idx], &seq[idx + 1]);
    seq[2].prev->next = seq[2].next;
    seq[2].next->prev = seq[2].prev;
    for (struct seg *it = &seq[4]; it != NULL; it = it->prev)
        putchar(it->ch);
    putchar('\\n');
    printf("%c%c\\n", seq[3].prev->ch, seq[1].next->ch);
    return 0;
}"""

NO_PREV = """#include <stdio.h>

struct cell {
    int v;
    struct cell *next;
};

int main(void) {
    struct cell x = {.v = 1}, y = {.v = 2};
    x.next = &y;
    y.next = &x;
    printf("%d\\n", y.next->next->v);
    printf("%d\\n", x.next->prev->v);
    return 0;
}"""

DROP_ONLY = """#include <stdio.h>
#include <stdlib.h>

struct seg {
    int v;
    struct seg *prev, *next;
};

void drop_first(struct seg **start) {
    struct seg *gone = *start;
    *start = gone->next;
    free(gone);
    (*start)->prev = NULL;
}

int main(void) {
    struct seg *h = calloc(1, sizeof *h);
    h->v = 7;
    printf("one node: %d\\n", h->v);
    drop_first(&h);
    printf("done\\n");
    return 0;
}"""

POP_TO_EMPTY = """#include <stdio.h>

struct cell {
    int v;
    struct cell *next;
};

struct cell *pop_first(struct cell *rear) {
    struct cell *first = rear->next;
    printf("popped %d\\n", first->v);
    if (first == rear)
        return NULL;
    rear->next = first->next;
    return rear;
}

void show(struct cell *rear) {
    struct cell *it = rear->next;
    do {
        printf("%d;", it->v);
        it = it->next;
    } while (it != rear->next);
    printf("\\n");
}

int main(void) {
    struct cell x = {.v = 4}, y = {.v = 9};
    x.next = &y;
    y.next = &x;
    struct cell *rear = &y;
    rear = pop_first(rear);
    show(rear);
    rear = pop_first(rear);
    show(rear);
    return 0;
}"""

ADD_REAR = """#include <stdio.h>

struct cell {
    int v;
    struct cell *next;
};

void add_rear(struct cell **end, struct cell *nd) {
    nd->next = *end;
    (*end)->next = nd;
    *end = nd;
}

void show(struct cell *end, int count) {
    struct cell *it = end->next;
    for (int hop = 0; hop < count; hop++) {
        printf("%d ", it->v);
        it = it->next;
    }
    printf("\\n");
}

int main(void) {
    struct cell x = {.v = 10}, y = {.v = 20}, z = {.v = 30};
    struct cell *end = &x;
    x.next = &x;
    add_rear(&end, &y);
    add_rear(&end, &z);
    show(end, 3);
    return 0;
}"""

PUT_AFTER = """#include <stdio.h>

struct seg {
    int v;
    struct seg *prev, *next;
};

void put_after(struct seg *at, struct seg *nd) {
    nd->prev = at;
    nd->next = at->next;
    if (at->next != NULL)
        at->next->prev = at;
    at->next = nd;
}

int main(void) {
    struct seg a = {.v = 1}, b = {.v = 2}, c = {.v = 3}, x = {.v = 9};
    a.next = &b;
    b.prev = &a;
    b.next = &c;
    c.prev = &b;
    put_after(&b, &x);
    for (struct seg *it = &c; it != NULL; it = it->prev)
        printf("%d ", it->v);
    printf("\\n");
    return 0;
}"""

LAP = """#include <stdio.h>

struct cell {
    int v;
    struct cell *next;
};

void show(struct cell *rear) {
    if (rear == NULL)
        return;
    struct cell *it = rear->next;
    do {
        printf("%d ", it->v);
        it = it->next;
    } while (it != rear);
    printf("\\n");
}

int main(void) {
    struct cell x = {.v = 10}, y = {.v = 20}, z = {.v = 30};
    x.next = &y;
    y.next = &z;
    z.next = &x;
    show(&z);
    return 0;
}"""


JOS_TRACE = """#include <stdio.h>

struct cell {
    int v;
    struct cell *next;
};

int main(void) {
    struct cell seat[6];
    for (int idx = 0; idx < 6; idx++) {
        seat[idx].v = idx + 1;
        seat[idx].next = &seat[(idx + 1) % 6];
    }
    struct cell *pred = &seat[5];
    while (pred->next != pred) {
        pred = pred->next;
        printf("%d ", pred->next->v);
        pred->next = pred->next->next;
    }
    printf("wins %d\\n", pred->v);
    return 0;
}
"""

JOS_FIX = """#include <stdio.h>

struct cell {
    int v;
    struct cell *next;
};

int main(void) {
    struct cell seat[6];
    int hop = 4;
    for (int idx = 0; idx < 6; idx++) {
        seat[idx].v = 10 * (idx + 1);
        seat[idx].next = &seat[(idx + 1) % 6];
    }
    struct cell *pred = &seat[5];
    while (pred != pred->next) {
        for (int moved = 0; moved < hop; moved++)
            pred = pred->next;
        printf("%d ", pred->next->v);
        pred->next = pred->next->next;
    }
    printf("wins %d\\n", pred->v);
    return 0;
}
"""


ITEMS = [
    # ---- choose one, or choose all ------------------------------------
    dict(id="r04.ring-facts", see="r04.ring", t="multi",
         q="A circular singly linked list has three nodes, and <code>rear</code> points at the last node. "
           "Which statements are true? Choose all that apply.",
         opts=["`rear->next` is the first node",
               "No node in the list has `next == NULL`",
               "A walk `for (it = rear->next; it != NULL; it = it->next)` stops after the third node",
               "Putting a new node in front of the first node needs a walk to the end",
               "Three steps along `next`, from any node, land on that node again"],
         a=[0, 1, 4],
         proofs=[
             dict(code=RING3 + "\n" + r'printf("%d\n", rear->next->v);', stdout="1"),
             dict(code=RING3 + "\n(void)rear;\nint nulls = (NULL == r1.next) + (NULL == r2.next) + (NULL == r3.next);\n" + r'printf("%d\n", nulls);',
                  stdout="0"),
             dict(code=RING3 + "\nint steps = 0;\nfor (struct cell *it = rear->next; it != NULL && steps < 20; it = it->next)\n    steps++;\n"
                       + r'printf("%d\n", steps);', stdout="20"),
             dict(code=RING3 + "\nstruct cell nd = {.v = 9};\nstruct cell *first = rear->next;\nnd.next = first;\nrear->next = &nd;\n"
                       + r'printf("%d %d\n", rear->next->v, first->v);', stdout="9 1"),
             dict(code=RING3 + "\nstruct cell *it = &r2;\nfor (int hop = 0; hop < 3; hop++)\n    it = it->next;\n(void)rear;\n" + r'printf("%d\n", it == &r2);', stdout="1"),
         ]),
    dict(id="r04.unlink-half", see="r04.ddel", t="multi",
         q="Four segments are doubly linked <code>a b c d</code>. This code unlinks <code>b</code> but repairs only one of the two links. "
           "After it runs, which statements are true? Choose all that apply.",
         code="a.next = b.next;",
         opts=["Walking forward from `a` prints `1 3 4`",
               "Walking backward from `d` prints `4 3 1`",
               "Walking backward from `d` still reaches `b`",
               "`c.prev` is `&a`",
               "After one more statement, `c.prev = b.prev;`, walking backward from `d` prints `4 3 1`"],
         a=[0, 2, 4],
         proofs=[
             dict(code=SEG4 + "\nfor (struct seg *it = &a; it != NULL; it = it->next)\n    " + r'printf("%d ", it->v);' + "\n" + r'printf("\n");',
                  stdout="1 3 4"),
             dict(code=SEG4 + "\nfor (struct seg *it = &d; it != NULL; it = it->prev)\n    " + r'printf("%d ", it->v);' + "\n" + r'printf("\n");',
                  stdout="4 3 2 1"),
             dict(code=SEG4 + "\nint seen = 0;\nfor (struct seg *it = &d; it != NULL; it = it->prev)\n    seen += (it == &b);\n"
                       + r'printf("%d\n", seen);', stdout="1"),
             dict(code=SEG4 + "\n" + r'printf("%d\n", c.prev == &a);', stdout="0"),
             dict(code=SEG4 + "\nc.prev = b.prev;\nfor (struct seg *it = &d; it != NULL; it = it->prev)\n    " + r'printf("%d ", it->v);'
                       + "\n" + r'printf("\n");', stdout="4 3 1"),
         ]),
    dict(id="r04.walk-count", see="r04.ring", t="mcq",
         q="The list is 31, 12, 47, 8 and back to 31, and <code>rear</code> points at the node holding 8. What does <code>it->v</code> read afterwards?"
           "<pre class=\"code\"><code>struct cell *it = rear;\nfor (int hop = 0; hop &lt; 7; hop++)\n    it = it-&gt;next;</code></pre>",
         opts=["47", "31", "12", "8"], a=0,
         proof=dict(code="struct cell { int v; struct cell *next; };\n"
                         "struct cell ring[4] = {{.v = 31}, {.v = 12}, {.v = 47}, {.v = 8}};\n"
                         "for (int idx = 0; idx < 4; idx++)\n    ring[idx].next = &ring[(idx + 1) % 4];\n"
                         "struct cell *rear = &ring[3];\nstruct cell *it = rear;\nfor (int hop = 0; hop < 7; hop++)\n    it = it->next;\n"
                         r'printf("%d\n", it->v);', stdout="47")),
    dict(id="r04.front-order", see="r04.ring-ops", t="mcq",
         q="<code>nd</code> is a new node, and <code>rear</code> tracks a non-empty circular list. Which two statements, run in this order, put <code>nd</code> in front of the first node?",
         opts=["`nd->next = rear->next;` then `rear->next = nd;`",
               "`rear->next = nd;` then `nd->next = rear->next;`",
               "`nd->next = rear;` then `rear->next = nd;`",
               "`rear->next = nd->next;` then `nd->next = rear;`"], a=0,
         proof=dict(code=FRONT_FIRST.replace("fresh", "nd") + "struct cell *first = rear->next;\nnd.next = first;\nrear->next = &nd;\n" + LAP4, stdout="9 1 2 3")),
    dict(id="r04.d-chain", see="r04.dnode", t="mcq",
         q="The doubly linked list is 17, 4, 29, 63, 11 from <code>head</code>. What does <code>u->v</code> read after this runs?"
           "<pre class=\"code\"><code>struct seg *u = head;\nu = u-&gt;next;\nu = u-&gt;next;\nu = u-&gt;prev;\nu = u-&gt;next;\nu = u-&gt;next;</code></pre>",
         opts=["63", "29", "4", "11"], a=0,
         proof=dict(code=CHAIN5 + "\nstruct seg *u = head;\nu = u->next;\nu = u->next;\nu = u->prev;\nu = u->next;\nu = u->next;\n" + r'printf("%d\n", u->v);', stdout="63")),
    dict(id="r04.which-walks", see="r04.ring-ops", t="mcq",
         q="A circular list is tracked by <code>rear</code> only. Which operation must walk through the nodes to finish?",
         opts=["Delete the last node", "Delete the first node", "Insert at the front", "Insert at the rear"], a=0,
         proof=dict(code=RING3 + "\nint hops = 0;\nstruct cell *pred = rear->next;\nwhile (pred->next != rear) {\n    pred = pred->next;\n    hops++;\n}\n"
                         r'printf("%d %d\n", hops, pred->v);', stdout="1 2")),

    # ---- what does it print, or what goes wrong ----------------------------
    dict(id="r04.ring-trace", see="r04.ring-ops", t="out", code=RING_TRACE, a="rear=7 front=8\n8 6 5 7 8 6 \n"),
    dict(id="r04.d-back", see="r04.ddel", t="out", code=DBACK, a="elam\nal\n"),
    dict(id="r04.no-prev", see="r04.dnode", t="out", code=NO_PREV, a="", fails="compile", line=_ln(NO_PREV, "x.next->prev")),
    dict(id="r04.drop-only", see="r04.ddel", t="out", code=DROP_ONLY, a="one node: 7\n", fails="runtime",
         line=_ln(DROP_ONLY, "(*start)->prev = NULL")),
    dict(id="r04.pop-to-empty", see="r04.ring-guard", t="out", code=POP_TO_EMPTY, a="popped 4\n9;\npopped 9\n", fails="runtime",
         line=_ln(POP_TO_EMPTY, "struct cell *it = rear->next;")),

    # ---- one line is wrong ------------------------------------------------
    dict(id="r04.add-rear", see="r04.ring-ops", t="fixline", 
         q="<code>add_rear</code> puts a node at the rear of the ring. The program should print <code>10 20 30</code>. One line is wrong.",
         code=ADD_REAR,
         bad=_ln(ADD_REAR, "nd->next = *end;"), fix="nd->next = (*end)->next;", alt=[],
         expect="10 20 30", broken=dict(stdout="20 30 20")),
    dict(id="r04.put-after", see="r04.dins", t="fixline", 
         q="<code>put_after</code> puts the node <code>nd</code> straight after <code>at</code>. The walk back from the last node should print <code>3 9 2 1</code>. One line is wrong.",
         code=PUT_AFTER,
         bad=_ln(PUT_AFTER, "at->next->prev = at;"), fix="at->next->prev = nd;", alt=[],
         expect="3 9 2 1", broken=dict(stdout="3 2 1")),
    dict(id="r04.lap-end", see="r04.ring-guard", t="fixline", 
         q="<code>show</code> prints each node of the ring once. The program should print <code>10 20 30</code>. One line is wrong.",
         code=LAP,
         bad=_ln(LAP, "} while (it != rear);"), fix="} while (it != rear->next);", alt=[],
         expect="10 20 30", broken=dict(stdout="10 20")),

    # ---- write the code ---------------------------------------------------
    dict(id="r04.show-ring", see="r04.ring-guard", t="code",
         q="<code>rear</code> points at the last node of a circular list, or is <code>NULL</code> for an empty list. "
           "Print every value once, starting at the first node, each followed by a space, and print nothing for an empty list. "
           "The caller prints the newline.",
         a="if (rear == NULL)\n    return;\nstruct cell *it = rear->next;\ndo {\n    printf(\"%d \", it->v);\n    it = it->next;\n} while (it != rear->next);",
         test=r"""#include <stdio.h>

struct cell {
    int v;
    struct cell *next;
};

void show(struct cell *rear) {
    {a}
}

int main(void) {
    struct cell x = {.v = 1}, y = {.v = 2}, z = {.v = 3}, solo = {.v = 7};
    x.next = &y;
    y.next = &z;
    z.next = &x;
    solo.next = &solo;
    show(&z);
    printf("\n");
    show(NULL);
    printf("\n");
    show(&solo);
    printf("\n");
    show(&x);
    printf("\n");
    return 0;
}
""", expect="1 2 3\n\n7\n2 3 1"),
    dict(id="r04.add-back", see="r04.ring-ops", t="code",
         q="Write the body of <code>add_back</code>. It puts the node <code>nd</code> after the rear of a circular list and returns the new rear. "
           "The list may be empty (<code>rear</code> is <code>NULL</code>).",
         a="if (rear == NULL) {\n    nd->next = nd;\n    return nd;\n}\nstruct cell *first = rear->next;\nnd->next = first;\nrear->next = nd;\nreturn nd;",
         test=r"""#include <stdio.h>

struct cell {
    int v;
    struct cell *next;
};

struct cell *add_back(struct cell *rear, struct cell *nd) {
    {a}
}

int main(void) {
    struct cell pool[4] = {{.v = 5}, {.v = 6}, {.v = 7}, {.v = 8}};
    struct cell *rear = NULL;
    for (int idx = 0; idx < 4; idx++) {
        rear = add_back(rear, &pool[idx]);
        printf("%d:%d ", rear->v, rear->next->v);
    }
    printf("\n");
    struct cell *it = rear->next;
    for (int lap = 0; lap < 4; lap++) {
        printf("%d ", it->v);
        it = it->next;
    }
    printf("\n");
    return 0;
}
""", expect="5:5 6:5 7:5 8:5\n5 6 7 8"),
    dict(id="r04.unlink", see="r04.ddel", t="code",
         q="Write the body of <code>unlink_node</code>. It removes <code>dead</code> from a doubly linked list whose first node is <code>*start</code>, "
           "whether <code>dead</code> is first, last or in the middle. Do not free it.",
         a="if (dead->prev != NULL)\n    dead->prev->next = dead->next;\nelse\n    *start = dead->next;\nif (dead->next != NULL)\n    dead->next->prev = dead->prev;",
         test=r"""#include <stdio.h>

struct seg {
    int v;
    struct seg *prev, *next;
};

void unlink_node(struct seg **start, struct seg *dead) {
    {a}
}

static void show(struct seg *start) {
    struct seg *last = NULL;
    for (struct seg *it = start; it != NULL; it = it->next) {
        printf("%d ", it->v);
        last = it;
    }
    printf("| ");
    for (struct seg *it = last; it != NULL; it = it->prev)
        printf("%d ", it->v);
    printf("\n");
}

int main(void) {
    struct seg row[4] = {{.v = 1}, {.v = 2}, {.v = 3}, {.v = 4}};
    for (int idx = 0; idx < 3; idx++) {
        row[idx].next = &row[idx + 1];
        row[idx + 1].prev = &row[idx];
    }
    struct seg *start = &row[0];
    unlink_node(&start, &row[1]);
    show(start);
    unlink_node(&start, &row[0]);
    show(start);
    unlink_node(&start, &row[3]);
    show(start);
    return 0;
}
""", expect="1 3 4 | 4 3 1\n3 4 | 4 3\n3 | 3"),
    dict(id="r04.palin", see="r04.dnode", t="code",
         q="Write the body of <code>is_pal</code>. It returns 1 when the values of a doubly linked list read the same forwards and backwards, "
           "and 0 when they do not. An empty list and a one-node list are palindromes. Use two pointers that walk towards each other, "
           "one by <code>next</code> and one by <code>prev</code>.",
         a="if (start == NULL)\n    return 1;\nstruct seg *lo = start, *hi = start;\nwhile (hi->next != NULL)\n    hi = hi->next;\n"
           "while (lo != hi && hi->next != lo) {\n    if (lo->v != hi->v)\n        return 0;\n    lo = lo->next;\n    hi = hi->prev;\n}\nreturn 1;",
         test=r"""#include <stdio.h>

struct seg {
    int v;
    struct seg *prev, *next;
};

int is_pal(struct seg *start) {
    {a}
}

static void run(const int *vals, int count) {
    struct seg row[6];
    for (int idx = 0; idx < count; idx++) {
        row[idx].v = vals[idx];
        row[idx].prev = idx > 0 ? &row[idx - 1] : NULL;
        row[idx].next = idx + 1 < count ? &row[idx + 1] : NULL;
    }
    struct seg *start = count > 0 ? row : NULL;
    int verdict = is_pal(start);
    printf("%d", verdict);
}

int main(void) {
    int p1[] = {71, 38, 5, 38, 71}, p2[] = {14, 27, 27, 14}, p3[] = {12, 40, 33}, p4[] = {7}, p5[] = {16, 22, 22, 16, 16, 18};
    run(p1, 5);
    run(p2, 4);
    run(p3, 3);
    run(p4, 1);
    run(p5, 6);
    run(p5, 0);
    printf("\n");
    return 0;
}
""", expect="110101"),
    dict(id="r04.jos-trace", see="r04.josephus", t="out", code=JOS_TRACE, a="2 4 6 3 1 wins 5"),
    dict(id="r04.jos-count", see="r04.josephus", t="fixline", code=JOS_FIX,
         q="Six players hold the values 10 to 60. Counting starts at 10, and every 4th player leaves, so 40 must leave first. "
           "The program should print <code>40 20 10 30 60 wins 50</code>. One line is wrong.",
         bad=_ln(JOS_FIX, "moved < hop"), fix="for (int moved = 1; moved < hop; moved++)",
         alt=["for (int moved = 0; moved < hop - 1; moved++)"],
         expect="40 20 10 30 60 wins 50", broken=dict(stdout="50 40 60 20 30 wins 10")),
    dict(id="r04.jos-last", see="r04.josephus", t="code",
         q="<code>rear</code> is the last node of a circular list with at least one node. Counting starts at the front, and every k-th node leaves "
           "until one is left (k ≥ 1). Write the body of <code>last_left</code>: return the value of the node that is left. "
           "The nodes are not from <code>malloc</code>, so do not free them.",
         a="struct cell *pred = rear;\nwhile (pred->next != pred) {\n    for (int moved = 1; moved < k; moved++)\n        pred = pred->next;\n"
           "    pred->next = pred->next->next;\n}\nreturn pred->v;",
         test=r"""#include <stdio.h>

struct cell {
    int v;
    struct cell *next;
};

int last_left(struct cell *rear, int k) {
    {a}
}

static int play(int count, int k) {
    struct cell seat[10];
    for (int idx = 0; idx < count; idx++) {
        seat[idx].v = idx + 1;
        seat[idx].next = &seat[(idx + 1) % count];
    }
    return last_left(&seat[count - 1], k);
}

int main(void) {
    printf("%d %d %d ", play(5, 3), play(7, 1), play(10, 2));
    printf("%d %d %d\n", play(1, 4), play(2, 2), play(4, 9));
    return 0;
}
""", expect="4 7 5 1 1 3"),
]
