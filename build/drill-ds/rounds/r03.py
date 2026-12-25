"""
ROUND r03 · SINGLY LINKED LIST OPERATIONS (CSD102 Lec 6)
Why a function takes a pointer to the head, insert at the front, the rear and a
position, the walk-based jobs and their recursive forms, delete from the front, the
rear and by value, reversal, and the cycle check.

  · ITEMS   19 cards: 5 mcq, 2 multi, 5 out (2 compile errors, 1 crash), 3 fixline, 4 code
  · schema  PLAN-ds-drill.md B1 as built (see r01.py). Every item is written fresh:
            the node is `struct cell { int val; struct cell *link; }`, and a function
            that changes the head takes `struct cell **front`.
  · cycle   Lec 6 has no cycle check. It is here because the graded-lab sample asks for
            one; the lesson says so in its own words.

Every answer is a claim that build/drill_ds.py proves by compiling and running it under
gcc and clang. A broken program that leaks is proved by LeakSanitizer naming the leak,
so "it printed the right list" is never the evidence that a list function is right.
"""
from __future__ import annotations


def multi(**kw) -> dict:
    return dict(t="multi", proof=kw["proofs"], **kw)


# The three insert jobs on nodes that already exist, so a proof needs no malloc.
# External linkage on purpose: a proof that calls only one of them must not trip -Wunused-function.
OPS = r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
void put_front(struct cell **front, struct cell *added) {
    added->link = *front;
    *front = added;
}
void put_back(struct cell **front, struct cell *added) {
    added->link = NULL;
    if (*front == NULL) {
        *front = added;
        return;
    }
    struct cell *spot = *front;
    while (spot->link != NULL)
        spot = spot->link;
    spot->link = added;
}
void put_at(struct cell **front, int pos, struct cell *added) {
    if (pos == 0) {
        put_front(front, added);
        return;
    }
    struct cell *prev = *front;
    for (int hop = 0; hop < pos - 1; hop++)
        prev = prev->link;
    added->link = prev->link;
    prev->link = added;
}
int main(void) {
    struct cell cat = {30, NULL}, bee = {20, &cat}, ant = {10, &bee}, five = {5, NULL};
    struct cell *front = &ant;
"""
OPS_CLOSE = r"""    for (struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("\n");
    return 0;
}
"""


def ops(body: str, **kw) -> dict:
    return dict(code=OPS + body + "\n" + OPS_CLOSE, **kw)


# Pop bodies: a list 10 -> 20 -> 30 on the heap, one pop, the rest printed and freed.
POP_OPEN = r"""#include <stdio.h>
#include <stdlib.h>
struct cell { int val; struct cell *link; };
static void pop(struct cell **front) {
"""
POP_CLOSE = r"""}
static struct cell *build(void) {
    struct cell *list = NULL;
    for (int v = 30; v >= 10; v -= 10) {
        struct cell *n = malloc(sizeof *n);
        if (n == NULL) abort();
        n->val = v;
        n->link = list;
        list = n;
    }
    return list;
}
int main(void) {
    struct cell *front = build();
    pop(&front);
    for (struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("\n");
    while (front != NULL) {
        struct cell *gone = front;
        front = front->link;
        free(gone);
    }
    return 0;
}
"""


def pop(body: str, **kw) -> dict:
    return dict(code=POP_OPEN + body + "\n" + POP_CLOSE, **kw)


ITEMS = [
    # ---- choose one -------------------------------------------------------
    dict(id="r03.why-address", see="r03.address", t="mcq",
         q="<code>void push_front(struct cell **front, int v)</code> takes the address of the head pointer. Why?",
         opts=["It must change the caller's head, and a copy of the pointer cannot do that",
               "It makes the new node doubly linked",
               "<code>malloc</code> returns a pointer to a pointer, so the argument must match",
               "It saves memory, because the head is not copied"], a=0,
         proof=dict(code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
static void reset_copy(struct cell *front) { front = NULL; (void)front; }
static void reset_real(struct cell **front) { *front = NULL; }
int main(void) {
    struct cell solo = {4, NULL};
    struct cell *front = &solo;
    reset_copy(front);
    printf("%d ", front != NULL);
    reset_real(&front);
    printf("%d\n", front != NULL);
    return 0;
}
""", stdout="1 0")),
    dict(id="r03.front-order", see="r03.front", t="mcq",
         q="Inside <code>push_front</code>, <code>n</code> is the new node and <code>*front</code> is the first node of the list. Which two lines, in this order, insert n at the front?",
         opts=["n->link = *front;\n*front = n;",
               "*front = n;\nn->link = *front;",
               "n->link = NULL;\n*front = n;",
               "(*front)->link = n;\n*front = n;"], a=0,
         proof=dict(code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell cat = {30, NULL}, bee = {20, &cat}, ant = {10, &bee}, extra = {5, NULL};
    struct cell *front = &ant;
    struct cell *n = &extra;
    n->link = front;
    front = n;
    for (struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("\n");
    return 0;
}
""", stdout="5 10 20 30")),
    dict(id="r03.rear-cost", see="r03.rear", t="mcq",
         q="Appending a node at the rear of a singly linked list of n nodes. What does it cost with only a head pointer, and with a head and a tail pointer?",
         opts=["O(n) with the head alone, O(1) with a tail pointer",
               "O(1) either way, because a list never needs to be walked",
               "O(n) either way, because the new node must be linked in",
               "O(log n) with the head alone, O(1) with a tail pointer"], a=0,
         proof=dict(code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
int main(void) {
    struct cell n5 = {6, NULL}, n4 = {5, &n5}, n3 = {4, &n4}, n2 = {3, &n3}, n1 = {2, &n2}, n0 = {1, &n1};
    struct cell extra = {7, NULL};
    struct cell *front = &n0;
    int walked = 0;
    struct cell *spot = front;
    while (spot->link != NULL) {
        spot = spot->link;
        walked++;
    }
    spot->link = &extra;
    printf("%d\n", walked);
    return 0;
}
""", stdout="5")),
    dict(id="r03.free-order", see="r03.delete-front", t="mcq",
         q="<code>pop_front</code> removes the first node of a list and frees it. Which order is right?",
         opts=["Save the old head, move head to its link, then free the saved node",
               "Free the head first, then move head to its link",
               "Move head to its link, then free head",
               "Free the head; the head moves forward by itself"], a=0,
         proof=pop("    struct cell *old = *front;\n    *front = old->link;\n    free(old);", stdout="20 30")),
    dict(id="r03.first-match", see="r03.delete-value", t="mcq",
         q="<code>remove_val(&amp;front, 20)</code> deletes the first node holding 20. The list is 10 → 20 → 20 → 30. What is the list afterwards?",
         opts=["10 → 20 → 30", "10 → 30", "10 → 20 → 20 → 30", "20 → 20 → 30"], a=0,
         proof=dict(code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
static void remove_val(struct cell **front, int key) {
    while (*front != NULL && (*front)->val != key)
        front = &(*front)->link;
    if (*front != NULL)
        *front = (*front)->link;
}
int main(void) {
    struct cell dog = {30, NULL}, cat = {20, &dog}, bee = {20, &cat}, ant = {10, &bee};
    struct cell *front = &ant;
    remove_val(&front, 20);
    for (struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("\n");
    return 0;
}
""", stdout="10 20 30")),

    # ---- choose all that apply -------------------------------------------
    multi(id="r03.five-in-front", see="r03.insert-pos",
          q="The list is 10 → 20 → 30, <code>front</code> points at it, and <code>five</code> is a node holding 5. Which statements leave the list as 5 → 10 → 20 → 30?",
          opts=["`put_front(&front, &five);`",
                "`put_at(&front, 0, &five);`",
                "`put_at(&front, 1, &five);`",
                "`put_back(&front, &five);`",
                "`five.link = front; front = &five;`"],
          a=[0, 1, 4],
          proofs=[ops("    put_front(&front, &five);", stdout="5 10 20 30"),
                  ops("    put_at(&front, 0, &five);", stdout="5 10 20 30"),
                  ops("    put_at(&front, 1, &five);", stdout="10 5 20 30"),
                  ops("    put_back(&front, &five);", stdout="10 20 30 5"),
                  ops("    five.link = front;\n    front = &five;", stdout="5 10 20 30")]),
    multi(id="r03.pop-bodies", see="r03.delete-front",
          q="Each body goes inside <code>pop(struct cell **front)</code>, which must remove the first node of 10 → 20 → 30, free it, and leave 20 → 30. The program frees what is left at the end. Which bodies are correct?",
          opts=["`struct cell *old = *front; *front = old->link; free(old);`",
                "`free(*front); *front = (*front)->link;`",
                "`*front = (*front)->link;`",
                "`struct cell *old = *front; *front = old->link; free(old); old = NULL;`",
                "`struct cell *old = *front; free(old); *front = NULL;`"],
          a=[0, 3],
          proofs=[pop("    struct cell *old = *front;\n    *front = old->link;\n    free(old);", stdout="20 30"),
                  pop("    free(*front);\n    *front = (*front)->link;", ub="heap-use-after-free"),
                  pop("    *front = (*front)->link;", ub="LeakSanitizer"),
                  pop("    struct cell *old = *front;\n    *front = old->link;\n    free(old);\n    old = NULL;", stdout="20 30"),
                  pop("    struct cell *old = *front;\n    free(old);\n    *front = NULL;", ub="LeakSanitizer")]),

    # ---- output, compile error, crash ------------------------------------
    dict(id="r03.drop-head", see="r03.costs", t="out",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
static void put_front(struct cell **front, struct cell *n) {
    n->link = *front;
    *front = n;
}
int main(void) {
    struct cell ant = {1, NULL}, bee = {2, NULL}, cat = {3, NULL};
    struct cell *front = NULL;
    put_front(&front, &ant);
    put_front(&front, &bee);
    put_front(&front, &cat);
    front = front->link;
    for (struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("| %d\n", cat.val);
    return 0;
}
""", a="2 1 | 3"),
    dict(id="r03.print-order", see="r03.recursion", t="out",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
static void forward(const struct cell *at) {
    if (at == NULL) return;
    printf("%d ", at->val);
    forward(at->link);
}
static void backward(const struct cell *at) {
    if (at == NULL) return;
    backward(at->link);
    printf("%d ", at->val);
}
int main(void) {
    struct cell cat = {30, NULL}, bee = {20, &cat}, ant = {10, &bee};
    forward(&ant);
    printf("| ");
    backward(&ant);
    printf("\n");
    return 0;
}
""", a="10 20 30 | 30 20 10"),
    dict(id="r03.arrow-on-address", see="r03.address", t="out", fails="compile", line=4, a="",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
static void drop_first(struct cell **front) {
    *front = front->link;
}
int main(void) {
    struct cell bee = {2, NULL}, ant = {1, &bee};
    struct cell *front = &ant;
    drop_first(&front);
    printf("%d\n", front->val);
    return 0;
}
"""),
    dict(id="r03.wrong-name", see="r03.front", t="out", fails="compile", line=11, a="",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
static void push_front(struct cell **front, struct cell *n) {
    n->link = *front;
    *front = n;
}
int main(void) {
    struct cell one = {1, NULL}, two = {2, NULL};
    struct cell *front = NULL;
    push_front(&front, &one);
    insert_front(&front, &two);
    printf("%d\n", front->val);
    return 0;
}
"""),
    dict(id="r03.pop-empty", see="r03.delete-front", t="out", fails="runtime", line=6, a="7\n",
         code=r"""#include <stdio.h>
#include <stdlib.h>
struct cell { int val; struct cell *link; };
static int pop_front(struct cell **front) {
    struct cell *old = *front;
    int v = old->val;
    *front = old->link;
    free(old);
    return v;
}
int main(void) {
    struct cell *front = malloc(sizeof *front);
    if (front == NULL) return 1;
    front->val = 7;
    front->link = NULL;
    printf("%d\n", pop_front(&front));
    printf("%d\n", pop_front(&front));
    return 0;
}
"""),

    # ---- find the wrong line ---------------------------------------------
    dict(id="r03.fix-push", see="r03.front", t="fixline",
         q="The program must print <code>10 20 30</code> and free every node it made. One line is wrong; the program as shown prints a short list and loses nodes.",
         code=r"""#include <stdio.h>
#include <stdlib.h>
struct cell { int val; struct cell *link; };
static void push_front(struct cell **front, int v) {
    struct cell *fresh = malloc(sizeof *fresh);
    if (fresh == NULL) return;
    fresh->val = v;
    fresh->link = NULL;
    *front = fresh;
}
int main(void) {
    struct cell *front = NULL;
    push_front(&front, 30);
    push_front(&front, 20);
    push_front(&front, 10);
    for (struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("\n");
    while (front != NULL) {
        struct cell *gone = front;
        front = front->link;
        free(gone);
    }
    return 0;
}
""", bad=8, fix="fresh->link = *front;", alt=["(*fresh).link = *front;"],
         expect="10 20 30 \n", broken=dict(ub="LeakSanitizer")),
    dict(id="r03.fix-drop-last", see="r03.delete-rear", t="fixline",
         q="<code>drop_last</code> unlinks the last node. The program must print <code>10 20</code>. One line is wrong.",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
static void drop_last(struct cell **front) {
    if (*front == NULL) return;
    if ((*front)->link == NULL) {
        *front = NULL;
        return;
    }
    struct cell *prev = *front;
    while (prev->link != NULL)
        prev = prev->link;
    prev->link = NULL;
}
int main(void) {
    struct cell cat = {30, NULL}, bee = {20, &cat}, ant = {10, &bee};
    struct cell *front = &ant;
    drop_last(&front);
    for (struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("\n");
    return 0;
}
""", bad=10, fix="while (prev->link->link != NULL)", alt=["while (prev->link->link)"],
         expect="10 20 \n", broken=dict(stdout="10 20 30 \n")),
    dict(id="r03.fix-put-at", see="r03.insert-pos", t="fixline",
         q="<code>put_at(&amp;front, pos, n)</code> puts n so that it ends up at position pos, counting from 0. The program must print <code>10 20 99 30</code>. One line is wrong.",
         code=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
static void put_at(struct cell **front, int pos, struct cell *n) {
    if (pos == 0) {
        n->link = *front;
        *front = n;
        return;
    }
    struct cell *prev = *front;
    for (int hop = 0; hop < pos; hop++)
        prev = prev->link;
    n->link = prev->link;
    prev->link = n;
}
int main(void) {
    struct cell cat = {30, NULL}, bee = {20, &cat}, ant = {10, &bee}, extra = {99, NULL};
    struct cell *front = &ant;
    put_at(&front, 2, &extra);
    for (struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("\n");
    return 0;
}
""", bad=10, fix="for (int hop = 0; hop < pos - 1; hop++)", alt=["for (int hop = 1; hop < pos; hop++)", "for (int hop = 0; hop + 1 < pos; hop++)"],
         expect="10 20 99 30 \n", broken=dict(stdout="10 20 30 99 \n")),

    # ---- write code -------------------------------------------------------
    dict(id="r03.write-push", see="r03.front", t="code",
         q="Write <code>static void push_front(struct cell **front, int v)</code>: make a node holding v and put it at the front of the list. If <code>malloc</code> fails, change nothing.",
         a="static void push_front(struct cell **front, int v) {\n    struct cell *fresh = malloc(sizeof *fresh);\n    if (fresh == NULL)\n        return;\n    fresh->val = v;\n    fresh->link = *front;\n    *front = fresh;\n}",
         test=r"""#include <stdio.h>
#include <stdlib.h>
struct cell { int val; struct cell *link; };
{a}
int main(void) {
    struct cell *front = NULL;
    for (int amt = 4; amt <= 12; amt += 4)
        push_front(&front, amt);
    for (struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("\n");
    while (front != NULL) {
        struct cell *gone = front;
        front = front->link;
        free(gone);
    }
    return 0;
}
""", expect="12 8 4"),
    dict(id="r03.write-remove", see="r03.delete-value", t="code",
         q="Write <code>static void remove_val(struct cell **front, int key)</code>: delete the <b>first</b> node whose <code>val</code> is key, and free it. If no node holds key, change nothing. It must work when the match is the first node.",
         a="static void remove_val(struct cell **front, int key) {\n    struct cell *prev = NULL, *now = *front;\n    while (now != NULL && now->val != key) {\n        prev = now;\n        now = now->link;\n    }\n    if (now == NULL)\n        return;\n    if (prev == NULL)\n        *front = now->link;\n    else\n        prev->link = now->link;\n    free(now);\n}",
         test=r"""#include <stdio.h>
#include <stdlib.h>
struct cell { int val; struct cell *link; };
{a}
static void show(const struct cell *front) {
    for (const struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("| ");
}
int main(void) {
    struct cell *front = NULL;
    int vals[] = {6, 3, 9, 6};
    for (int turn = 0; turn < 4; turn++) {
        struct cell *fresh = malloc(sizeof *fresh);
        if (fresh == NULL) return 1;
        fresh->val = vals[turn];
        fresh->link = front;
        front = fresh;
    }
    show(front);
    remove_val(&front, 6);
    show(front);
    remove_val(&front, 3);
    show(front);
    remove_val(&front, 90);
    show(front);
    printf("\n");
    while (front != NULL) {
        struct cell *gone = front;
        front = front->link;
        free(gone);
    }
    return 0;
}
""", expect="6 9 3 6 | 9 3 6 | 9 6 | 9 6 |"),
    dict(id="r03.write-reverse", see="r03.reverse", t="code",
         q="Write <code>static void reverse(struct cell **front)</code>: reverse the list in place by changing links. Make no new nodes. Use a fixed number of extra pointers.",
         a="static void reverse(struct cell **front) {\n    struct cell *behind = NULL, *now = *front;\n    while (now != NULL) {\n        struct cell *ahead = now->link;\n        now->link = behind;\n        behind = now;\n        now = ahead;\n    }\n    *front = behind;\n}",
         test=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
{a}
static void show(const struct cell *front) {
    for (const struct cell *spot = front; spot != NULL; spot = spot->link)
        printf("%d ", spot->val);
    printf("| ");
}
int main(void) {
    struct cell cat = {30, NULL}, bee = {20, &cat}, ant = {10, &bee}, lone = {7, NULL};
    struct cell *three = &ant, *one = &lone, *none = NULL;
    reverse(&three);
    reverse(&one);
    reverse(&none);
    show(three);
    show(one);
    show(none);
    printf("\n");
    return 0;
}
""", expect="30 20 10 | 7 | |"),
    dict(id="r03.write-cycle", see="r03.cycle", t="code",
         q="Write <code>static int has_cycle(const struct cell *front)</code>: return 1 if following <code>link</code> from front never reaches NULL, and 0 otherwise. Use two pointers and no extra memory: one moves one node at a time, the other two.",
         a="static int has_cycle(const struct cell *front) {\n    const struct cell *tort = front, *hare = front;\n    while (hare != NULL && hare->link != NULL) {\n        tort = tort->link;\n        hare = hare->link->link;\n        if (tort == hare)\n            return 1;\n    }\n    return 0;\n}",
         test=r"""#include <stdio.h>
struct cell { int val; struct cell *link; };
{a}
int main(void) {
    struct cell ring[6];
    for (int slot = 0; slot < 6; slot++) {
        ring[slot].val = slot * 11;
        ring[slot].link = slot < 5 ? &ring[slot + 1] : NULL;
    }
    int plain = has_cycle(&ring[0]);
    int nothing = has_cycle(NULL);
    ring[5].link = &ring[2];
    int looped = has_cycle(&ring[0]);
    ring[5].link = &ring[0];
    int whole = has_cycle(&ring[0]);
    printf("%d %d %d %d\n", plain, nothing, looped, whole);
    return 0;
}
""", expect="0 0 1 1"),
]
