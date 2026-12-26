"""
ROUND r02 · SINGLY LINKED LISTS: THE NODE AND THE WALK (CSD102 Lec 5)
The List ADT, what an array costs, nodes scattered in memory, the node struct,
malloc for one node, the head pointer, the walk, array against list.

  · ITEMS   19 cards: 5 mcq, 2 multi, 5 out (2 compile errors, 1 crash), 3 fixline, 4 code
  · schema  PLAN-ds-drill.md B1 as built (see r01.py). Every item is written fresh:
            the node is `struct cell { int val; struct cell *link; }`, not the deck's.

Every answer is a claim that build/drill_ds.py proves by compiling and running it under
gcc and clang. Where a card quotes a size, the proof prints it on this machine (64-bit);
a card never asks for a size.
"""
from __future__ import annotations


def multi(**kw) -> dict:
    return dict(t="multi", proof=kw["proofs"], **kw)


CELL = "struct cell { int val; struct cell *link; };"

# Three nodes 10 -> 20 -> 30, as a proof program's opening, and the walk shapes a multi tests.
WALK_OPEN = r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell cat = {30, NULL}, bee = {20, &cat}, ant = {10, &bee};
    struct cell *front = &ant, *spot;
    int cnt = 0;
"""
WALK_CLOSE = r"""    (void)spot;
    printf("%d %d\n", cnt, front == NULL);
    return 0;
}
"""


def walk(body: str, **kw) -> dict:
    return dict(code=WALK_OPEN + body + "\n" + WALK_CLOSE, **kw)


def decl(text: str, use: str) -> str:
    return "#include <stdio.h>\n" + text + "\nint main(void) {\n" + use + "\n    return 0;\n}\n"


ITEMS = [
    # ---- choose one -------------------------------------------------------
    dict(id="r02.hops-needed", see="r02.costs", t="mcq",
         q="A list has 1000 nodes. Positions are counted from 0, and you hold only <code>head</code>. How many <code>link</code> hops take you to the node at position 799?",
         opts=["799", "800", "1", "1000"], a=0,
         proof=dict(code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
static struct cell pool[1000];
int main(void) {
    for (int s = 0; s < 1000; s++) {
        pool[s].val = s;
        pool[s].link = s + 1 < 1000 ? &pool[s + 1] : NULL;
    }
    struct cell *spot = &pool[0];
    int hops = 0;
    while (spot->val != 799) {
        spot = spot->link;
        hops++;
    }
    printf("%d\n", hops);
    return 0;
}
""", stdout="799")),
    dict(id="r02.after-is-cheap", see="r02.costs", t="mcq",
         q="You hold a pointer <code>spot</code> to a node in the middle of a singly linked list. Which job then takes a fixed number of steps, however long the list is? No value is copied from one node to another.",
         opts=["Insert a new node right after the node spot points to",
               "Insert a new node right before the node spot points to",
               "Delete the node spot points to",
               "Find the node that comes before spot"], a=0,
         proof=dict(code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell cat = {30, NULL}, ant = {10, &cat}, fresh = {20, NULL};
    struct cell *spot = &ant;
    fresh.link = spot->link;
    spot->link = &fresh;
    for (struct cell *it = &ant; it != NULL; it = it->link)
        printf("%d ", it->val);
    printf("\n");
    return 0;
}
""", stdout="10 20 30")),
    dict(id="r02.empty-list", see="r02.build", t="mcq",
         q="How does C code say that a singly linked list has no nodes?",
         opts=["The head pointer is NULL",
               "The head points to a node whose val is 0",
               "The head points to a node whose link is NULL",
               "The head pointer is left uninitialised"], a=0,
         proof=dict(code="struct cell { int val; struct cell *link; };\nstruct cell *head = NULL;\nint count = 0;\nfor (struct cell *spot = head; spot != NULL; spot = spot->link)\n    count++;\n" + r'printf("%d\n", count);', stdout="0")),
    dict(id="r02.alloc-arg", see="r02.make", t="mcq",
         q="<pre class=\"code\"><code>struct cell *c = malloc(&#8230;);</code></pre>Which argument gives the node exactly the room it needs, and keeps working if a field is added?",
         opts=["`sizeof *c`", "`sizeof c`", "`sizeof(struct cell *)`", "`sizeof(int)`"], a=0,
         proof=dict(code=r"""#include <stdio.h>
#include <stdlib.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell *c = malloc(sizeof *c);
    if (c == NULL) return 1;
    c->val = 7;
    c->link = NULL;
    printf("%d %d\n", c->val, c->link == NULL);
    free(c);
    return 0;
}
""", stdout="7 1")),
    dict(id="r02.array-or-list", see="r02.costs", t="mcq",
         q="Which pair describes an array and a linked list correctly?",
         opts=["Array: contiguous, size fixed when declared. List: nodes scattered, grows and shrinks at run time",
               "Array: nodes scattered, size fixed. List: contiguous, grows at run time",
               "Array: contiguous, grows at run time. List: scattered, size fixed when declared",
               "Both are contiguous; only the list stores a pointer per element, so only the list can grow"], a=0),

    # ---- choose all that apply -------------------------------------------
    multi(id="r02.declares", see="r02.node",
          q="Which of these node declarations compile?",
          opts=["`struct cell { int val; struct cell *link; };`",
                "`struct cell { int val; struct cell link; };`",
                "`struct cell { int val; cell *link; };`",
                "`typedef struct cell { int val; struct cell *link; } cell;`",
                "`struct cell { int val; struct cell *link; }`"],
          a=[0, 3],
          proofs=[dict(code=decl("struct cell { int val; struct cell *link; };", "    struct cell cat = {5, NULL};\n" + r'    printf("%d\n", cat.val);'), stdout="5"),
                  dict(code=decl("struct cell { int val; struct cell link; };", "    struct cell c;\n    (void)c;"), error="incomplete type"),
                  dict(code=decl("struct cell { int val; cell *link; };", "    struct cell c;\n    (void)c;"), error="unknown type name"),
                  dict(code=decl("typedef struct cell { int val; struct cell *link; } cell;", "    cell cat = {6, NULL};\n" + r'    printf("%d\n", cat.val);'), stdout="6"),
                  dict(code=decl("struct cell { int val; struct cell *link; }", "    struct cell c;\n    (void)c;"), error="identifier or")]),
    multi(id="r02.walks", see="r02.walk",
          q="A list 10 → 20 → 30 starts at <code>front</code>, and <code>spot</code> is a spare pointer. Each program prints the number of nodes it counted, then 1 if <code>front</code> is NULL afterwards. Which loops visit every node once and leave <code>front</code> pointing at the first node?",
          opts=["`for (spot = front; spot != NULL; spot = spot->link) cnt++;`",
                "`for (spot = front; spot->link != NULL; spot = spot->link) cnt++;`",
                "`for (spot = front; spot; spot = spot->link) cnt++;`",
                "`for (; front != NULL; front = front->link) cnt++;`",
                "`spot = front; while (spot != NULL) { cnt++; spot = spot->link->link; }`"],
          a=[0, 2],
          proofs=[walk("    for (spot = front; spot != NULL; spot = spot->link) cnt++;", stdout="3 0"),
                  walk("    for (spot = front; spot->link != NULL; spot = spot->link) cnt++;", stdout="2 0"),
                  walk("    for (spot = front; spot; spot = spot->link) cnt++;", stdout="3 0"),
                  walk("    for (; front != NULL; front = front->link) cnt++;", stdout="3 1"),
                  walk("    spot = front;\n    while (spot != NULL) { cnt++; spot = spot->link->link; }", ub="null pointer")]),

    # ---- output, compile error, crash ------------------------------------
    dict(id="r02.walk-from-second", see="r02.walk", t="out",
         code=CELL + "\nstruct cell cat = {3, NULL}, bee = {8, &cat}, ant = {5, &bee};\nint sum = 0, count = 0;\nfor (struct cell *spot = &bee; spot != NULL; spot = spot->link) {\n    sum += spot->val;\n    count++;\n}\n" + r'printf("%d %d %d\n", sum, count, ant.val);',
         a="11 2 5"),
    dict(id="r02.cut-out", see="r02.build", t="out",
         code=CELL + "\nstruct cell dog = {40, NULL}, cat = {30, &dog}, bee = {20, &cat}, ant = {10, &bee};\nant.link = &cat;\nfor (struct cell *spot = &ant; spot != NULL; spot = spot->link)\n    printf(\"%d \", spot->val);\n" + r'printf("| %d\n", bee.val);',
         a="10 30 40 | 20"),
    dict(id="r02.struct-word", see="r02.node", t="out", fails="compile", line=4, a="",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    cell cat = {7, NULL};
    printf("%d\n", cat.val);
    return 0;
}
"""),
    dict(id="r02.dot-on-pointer", see="r02.walk", t="out", fails="compile", line=6, a="",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell tail = {9, NULL};
    struct cell *spot = &tail;
    printf("%d\n", spot.val);
    return 0;
}
"""),
    dict(id="r02.past-the-end", see="r02.walk", t="out", fails="runtime", line=10, a="4\n12\n",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell bee = {12, NULL}, ant = {4, &bee};
    struct cell *spot = &ant;
    printf("%d\n", spot->val);
    spot = spot->link;
    printf("%d\n", spot->val);
    spot = spot->link;
    printf("%d\n", spot->val);
    return 0;
}
"""),

    # ---- find the wrong line ---------------------------------------------
    dict(id="r02.fix-alloc", see="r02.make", t="fixline",
         q="The program must print <code>7</code>. One line is wrong; the program is not safe even if it happens to print 7.",
         code=r"""#include <stdio.h>
#include <stdlib.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell *c = malloc(sizeof(struct cell *));
    if (c == NULL) return 1;
    c->val = 7;
    c->link = NULL;
    printf("%d\n", c->val);
    free(c);
    return 0;
}
""", bad=5, fix="struct cell *c = malloc(sizeof(struct cell));", alt=["struct cell *c = malloc(sizeof *c);", "struct cell *c = malloc(sizeof(*c));"],
         expect="7\n", broken=dict(ub="heap-buffer-overflow")),
    dict(id="r02.fix-last-node", see="r02.walk", t="fixline",
         q="The program must print the sum of all three values, 19. One line is wrong.",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell cat = {6, NULL}, bee = {9, &cat}, ant = {4, &bee};
    struct cell *spot = &ant;
    int total = 0;
    while (spot->link != NULL) {
        total += spot->val;
        spot = spot->link;
    }
    printf("%d\n", total);
    return 0;
}
""", bad=7, fix="while (spot != NULL) {", alt=["while (spot) {", "while (NULL != spot) {"],
         expect="19\n", broken=dict(stdout="13\n")),
    dict(id="r02.fix-nth", see="r02.walk", t="fixline",
         q="<code>nth(spot, k)</code> must return the value k hops from <code>spot</code>, so <code>nth(spot, 0)</code> is the first node's value. The program must print <code>10 20 30</code>. One line is wrong.",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
static int nth(const struct cell *spot, int k) {
    while (k > 1) {
        spot = spot->link;
        k--;
    }
    return spot->val;
}
int main(void) {
    struct cell cat = {30, NULL}, bee = {20, &cat}, ant = {10, &bee};
    printf("%d %d %d\n", nth(&ant, 0), nth(&ant, 1), nth(&ant, 2));
    return 0;
}
""", bad=4, fix="while (k > 0) {", alt=["while (k != 0) {", "while (0 < k) {"],
         expect="10 20 30\n", broken=dict(stdout="10 10 20\n")),

    # ---- write code -------------------------------------------------------
    dict(id="r02.make-cell", see="r02.make", t="code",
         q="Write <code>static struct cell *make(int v)</code>: allocate one node on the heap, set its <code>val</code> to v and its <code>link</code> to NULL, and return it. If <code>malloc</code> fails, return NULL.",
         a="static struct cell *make(int v) {\n    struct cell *fresh = malloc(sizeof *fresh);\n    if (fresh != NULL) {\n        fresh->val = v;\n        fresh->link = NULL;\n    }\n    return fresh;\n}",
         test=r"""#include <stdio.h>
#include <stdlib.h>
struct cell { int val; struct cell *link; };
{a}
int main(void) {
    struct cell *c = make(41);
    if (c == NULL) return 1;
    printf("%d %d\n", c->val, c->link == NULL);
    free(c);
    return 0;
}
""", expect="41 1"),
    dict(id="r02.count-cells", see="r02.walk", t="code",
         q="<code>struct cell *head</code> is the first node of a list, or NULL for an empty list, and <code>int count</code> is 0. Make <code>count</code> the number of nodes. Do not change <code>head</code>.",
         a="for (struct cell *spot = head; spot != NULL; spot = spot->link)\n    count++;",
         test=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell eel = {5, NULL}, dog = {4, &eel}, cat = {3, &dog}, bee = {2, &cat};
    struct cell *starts[] = {NULL, &eel, &bee};
    for (int turn = 0; turn < 3; turn++) {
        struct cell *head = starts[turn];
        int count = 0;
        {a}
        printf("%d ", count);
    }
    printf("\n");
    return 0;
}
""", expect="0 1 4"),
    dict(id="r02.sum-cells", see="r02.walk", t="code",
         q="<code>struct cell *head</code> is the first node of a list, or NULL, and <code>int total</code> is 0. Make <code>total</code> the sum of every <code>val</code>. Do not change <code>head</code>.",
         a="for (struct cell *spot = head; spot != NULL; spot = spot->link)\n    total += spot->val;",
         test=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell eel = {5, NULL}, dog = {4, &eel}, cat = {3, &dog}, bee = {2, &cat};
    struct cell *starts[] = {NULL, &eel, &bee};
    for (int turn = 0; turn < 3; turn++) {
        struct cell *head = starts[turn];
        int total = 0;
        {a}
        printf("%d ", total);
    }
    printf("\n");
    return 0;
}
""", expect="0 5 14"),
    dict(id="r02.last-val", see="r02.walk", t="code",
         q="<code>struct cell *head</code> is the first node of a list with at least one node, and <code>int last</code> is 0. Make <code>last</code> the <code>val</code> of the final node, the one whose <code>link</code> is NULL.",
         a="struct cell *spot = head;\nwhile (spot->link != NULL)\n    spot = spot->link;\nlast = spot->val;",
         test=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell twin = {6, NULL}, pair = {1, &twin};
    struct cell eel = {7, NULL}, dog = {4, &eel}, cat = {3, &dog};
    struct cell *starts[] = {&eel, &cat, &pair};
    for (int turn = 0; turn < 3; turn++) {
        struct cell *head = starts[turn];
        int last = 0;
        {a}
        printf("%d ", last);
    }
    printf("\n");
    return 0;
}
""", expect="7 7 6"),
]
