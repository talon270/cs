"""
ROUND 07 · DS DRILL · binary search trees (CSD102 Lec 11)
The ordering rule, how insertion order sets the shape, minimum / maximum / find, insert,
the three delete cases, in-order as the sorted order, questions that skip subtrees,
and what it all costs.

  · ITEMS    19 cards: 4 mcq, 3 multi, 5 out (1 compile error, 2 run-time errors),
             3 fixline, 4 code; item schema as PLAN-ds-drill.md B1 settles it

Written fresh on the lecture's ideas and the exam's shapes, never copied from them
(PLAN-ds-drill.md A3). Conventions follow the audit (CSD102/digest/lectures-audit.md),
not the digest: keys are distinct, an equal key leaves the tree unchanged, and delete
copies up the smallest key of the right subtree. The slides' exercise tree and its
"hard ceiling" claim are wrong (the audit ran it) and are not used. Cards avoid the
slides' keys, and carry no comments: build/drill_ds.py's copy check reads comment words
and short runs of small numbers as tokens, so the keys here were picked from numbers
the course text never pairs with `NULL, NULL`.

AVL and Red-Black trees are named on one slide and never taught (PLAN-ds-drill.md A1),
so no card asks about rotations or balance.
"""

from __future__ import annotations

NODE = "struct node { int key; struct node *lc, *rc; };"


def ln(code: str, needle: str, nth: int = 1) -> int:
    """The 1-based number of the nth line holding needle: a card's line numbers are
    counted by the program, so a miscount cannot ship."""
    return [i for i, l in enumerate(code.split("\n"), 1) if needle in l][nth - 1]


def ind(text: str) -> str:
    return "".join(("    " + l if l else l) + "\n" for l in text.strip("\n").split("\n"))


def prog(funcs: str, body: str) -> str:
    """A proof program: the node, some helpers, and a main that builds trees and prints."""
    return ("#include <stdio.h>\n#include <stdlib.h>\n\n" + NODE + "\n\n" + funcs.strip("\n")
            + "\n\nint main(void) {\n" + ind(body) + "    return 0;\n}\n")


ADD = r"""
struct node *add_key(struct node *t, int key) {
    if (t == NULL) {
        struct node *made = malloc(sizeof *made);
        made->key = key;
        made->lc = NULL;
        made->rc = NULL;
        return made;
    }
    if (key < t->key)
        t->lc = add_key(t->lc, key);
    else if (key > t->key)
        t->rc = add_key(t->rc, key);
    return t;
}
"""
ERASE = r"""
struct node *erase(struct node *t, int key) {
    if (t == NULL)
        return NULL;
    if (key < t->key) {
        t->lc = erase(t->lc, key);
        return t;
    }
    if (key > t->key) {
        t->rc = erase(t->rc, key);
        return t;
    }
    if (t->lc == NULL) {
        struct node *up = t->rc;
        free(t);
        return up;
    }
    if (t->rc == NULL) {
        struct node *up = t->lc;
        free(t);
        return up;
    }
    struct node *heir = t->rc;
    while (heir->lc != NULL)
        heir = heir->lc;
    t->key = heir->key;
    t->rc = erase(t->rc, heir->key);
    return t;
}
"""
SHOW = r"""
void pre(struct node *here) {
    if (here == NULL)
        return;
    printf("%d ", here->key);
    pre(here->lc);
    pre(here->rc);
}

void sorted(struct node *here) {
    if (here == NULL)
        return;
    sorted(here->lc);
    printf("%d ", here->key);
    sorted(here->rc);
}
"""
MEASURE = r"""
int height(struct node *t) {
    if (t == NULL)
        return -1;
    int under_l = height(t->lc), under_r = height(t->rc);
    return 1 + (under_l > under_r ? under_l : under_r);
}

int ends(struct node *t) {
    if (t == NULL)
        return 0;
    if (t->lc == NULL && t->rc == NULL)
        return 1;
    return ends(t->lc) + ends(t->rc);
}

int total(struct node *t) {
    return t == NULL ? 0 : 1 + total(t->lc) + total(t->rc);
}

void drop(struct node *t) {
    if (t == NULL)
        return;
    drop(t->lc);
    drop(t->rc);
    free(t);
}

int has_key(struct node *t, int key) {
    while (t != NULL && t->key != key)
        t = key < t->key ? t->lc : t->rc;
    return t != NULL;
}
"""
FILL = "struct node *top = NULL;\nfor (int at = 0; at < COUNT; at++)\n    top = add_key(top, keys[at]);\n"


def filled(keys: str, count: int) -> str:
    return "int keys[] = {" + keys + "};\n" + FILL.replace("COUNT", str(count))


# ---- cards that show a whole program ------------------------------------------------------

POOL_ADD = r"""struct node pool[16];
int used = 0;

struct node *add_key(struct node *t, int key) {
    if (t == NULL) {
        pool[used].key = key;
        return &pool[used++];
    }
    if (key < t->key)
        t->lc = add_key(t->lc, key);
    else if (key > t->key)
        t->rc = add_key(t->rc, key);
    return t;
}"""
POOL_PRE = r"""void pre(struct node *here) {
    if (here == NULL)
        return;
    printf("%d ", here->key);
    pre(here->lc);
    pre(here->rc);
}"""
HEAD = "#include <stdio.h>\n\n" + NODE + "\n\n"

ADD_TRACE = HEAD + POOL_ADD + "\n\n" + POOL_PRE + r"""

int main(void) {
    int keys[] = {44, 27, 61, 15, 33, 52, 27, 90, 33};
    struct node *top = NULL;
    for (int at = 0; at < 9; at++)
        top = add_key(top, keys[at]);
    pre(top);
    printf("\n%d nodes\n", used);
    return 0;
}"""

ERASE_TRACE = HEAD + POOL_ADD + r"""

struct node *erase(struct node *t, int key) {
    if (t == NULL)
        return NULL;
    if (key < t->key)
        t->lc = erase(t->lc, key);
    else if (key > t->key)
        t->rc = erase(t->rc, key);
    else if (t->lc == NULL)
        return t->rc;
    else if (t->rc == NULL)
        return t->lc;
    else {
        struct node *heir = t->rc;
        while (heir->lc != NULL)
            heir = heir->lc;
        t->key = heir->key;
        t->rc = erase(t->rc, heir->key);
    }
    return t;
}

""" + POOL_PRE + r"""

int main(void) {
    int keys[] = {56, 31, 78, 22, 44, 63, 91, 70};
    struct node *top = NULL;
    for (int at = 0; at < 8; at++)
        top = add_key(top, keys[at]);
    top = erase(top, 56);
    top = erase(top, 100);
    pre(top);
    printf("\n");
    return 0;
}"""

ADD_VOID = r"""#include <stdio.h>
#include <stdlib.h>

struct node { int key; struct node *lc, *rc; };

void add_key(struct node *t, int key) {
    if (t == NULL) {
        t = malloc(sizeof *t);
        t->key = key;
        t->lc = NULL;
        t->rc = NULL;
    } else if (key < t->key)
        add_key(t->lc, key);
    else
        add_key(t->rc, key);
}

int main(void) {
    struct node *base = NULL;
    int first = 41;
    base = add_key(base, first);
    printf("%d\n", base->key);
    return 0;
}"""

LEAST_EMPTY = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

int least(struct node *t) {
    while (t->lc)
        t = t->lc;
    return t->key;
}

int main(void) {
    struct node n22 = {22, NULL, NULL}, n88 = {88, NULL, NULL};
    struct node n41 = {41, &n22, &n88};
    printf("%d\n", least(&n41));
    printf("%d\n", least(NULL));
    return 0;
}"""

ERASE_ABSENT = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

struct node *erase_leaf(struct node *t, int key) {
    if (key < t->key)
        t->lc = erase_leaf(t->lc, key);
    else if (key > t->key)
        t->rc = erase_leaf(t->rc, key);
    else
        return NULL;
    return t;
}

int main(void) {
    struct node n18 = {18, NULL, NULL}, n66 = {66, NULL, NULL};
    struct node n37 = {37, &n18, &n66};
    struct node *top = &n37;
    top = erase_leaf(top, 18);
    printf("first done\n");
    top = erase_leaf(top, 23);
    printf("second done\n");
    return 0;
}"""

FIX_FIND = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

int has_key(struct node *t, int key) {
    if (t == NULL)
        return 0;
    if (key == t->key)
        return 1;
    if (key < t->key)
        return has_key(t->lc, key);
    return has_key(t->lc, key);
}

int main(void) {
    struct node n34 = {34, NULL, NULL}, n81 = {81, NULL, NULL};
    struct node n58 = {58, &n34, &n81};
    printf("%d %d %d %d\n", has_key(&n58, 58), has_key(&n58, 34), has_key(&n58, 81), has_key(&n58, 99));
    return 0;
}"""

FIX_HEIR = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

struct node *erase(struct node *t, int key) {
    if (t == NULL)
        return NULL;
    if (key < t->key) {
        t->lc = erase(t->lc, key);
        return t;
    }
    if (key > t->key) {
        t->rc = erase(t->rc, key);
        return t;
    }
    if (t->lc == NULL)
        return t->rc;
    if (t->rc == NULL)
        return t->lc;
    struct node *heir = t->lc;
    while (heir->lc != NULL)
        heir = heir->lc;
    t->key = heir->key;
    t->rc = erase(t->rc, heir->key);
    return t;
}

void sorted(struct node *here) {
    if (here == NULL)
        return;
    sorted(here->lc);
    printf("%d ", here->key);
    sorted(here->rc);
}

int main(void) {
    struct node n22 = {22, NULL, NULL}, n44 = {44, NULL, NULL};
    struct node n64 = {64, NULL, NULL}, n91 = {91, NULL, NULL};
    struct node n31 = {31, &n22, &n44}, n78 = {78, &n64, &n91};
    struct node n53 = {53, &n31, &n78};
    struct node *top = erase(&n53, 53);
    sorted(top);
    printf("\n");
    return 0;
}"""

FIX_RANGE = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

int between(struct node *t, int lo, int hi) {
    if (t == NULL)
        return 0;
    if (t->key <= lo)
        return between(t->rc, lo, hi);
    if (t->key > hi)
        return between(t->lc, lo, hi);
    return 1 + between(t->lc, lo, hi) + between(t->rc, lo, hi);
}

int main(void) {
    struct node n12 = {12, NULL, NULL}, n34 = {34, NULL, NULL};
    struct node n54 = {54, NULL, NULL}, n72 = {72, NULL, NULL};
    struct node n26 = {26, &n12, &n34}, n65 = {65, &n54, &n72};
    struct node n43 = {43, &n26, &n65};
    printf("%d\n", between(&n43, 34, 65));
    return 0;
}"""

# The tree the harnesses of the code cards share: 43 (26 (12, 34), 65 (54, 72)), on the stack.
LOCALS = """struct node n12 = {12, NULL, NULL}, n34 = {34, NULL, NULL};
struct node n54 = {54, NULL, NULL}, n72 = {72, NULL, NULL};
struct node n26 = {26, &n12, &n34}, n65 = {65, &n54, &n72};
struct node n43 = {43, &n26, &n65};"""


def harness(head_funcs: str, body: str, stdlib: bool = False) -> str:
    inc = "#include <stdio.h>\n" + ("#include <stdlib.h>\n" if stdlib else "")
    return inc + "\n" + NODE + "\n\n" + (head_funcs.strip("\n") + "\n\n" if head_funcs else "") + "{a}\n\nint main(void) {\n" + ind(body) + "    return 0;\n}\n"


SORTED = r"""void sorted(struct node *here) {
    if (here == NULL)
        return;
    sorted(here->lc);
    printf("%d ", here->key);
    sorted(here->rc);
}"""
DROP = r"""void drop(struct node *t) {
    if (t == NULL)
        return;
    drop(t->lc);
    drop(t->rc);
    free(t);
}"""

ITEMS = [
    # ---- mcq ------------------------------------------------------------------------
    dict(id="r07.insert-height", see="r07.shape", t="mcq",
         q="The keys <code>52 30 71 18 44 60 85 49</code> are inserted, in that order, into an empty binary search tree. "
           "What are its height and its number of leaves?",
         opts=["height 3, 4 leaves", "height 3, 3 leaves", "height 4, 4 leaves", "height 2, 4 leaves"], a=0,
         proof=dict(code=prog(ADD + MEASURE, filled("52, 30, 71, 18, 44, 60, 85, 49", 8)
                              + 'printf("%d %d\\n", height(top), ends(top));\ndrop(top);'), stdout="3 4")),
    dict(id="r07.preorder-valid", see="r07.inorder", t="mcq",
         q="Which of these lists can be the pre-order of a binary search tree with distinct keys?",
         opts=["`44 26 11 35 61 52 78`", "`44 26 11 35 61 78 52`", "`44 61 26 11 35 52 78`", "`44 26 35 11 61 52 78`"], a=0,
         proof=dict(code=prog(ADD + MEASURE + r"""
int cursor;

void collect(struct node *t, int *out) {
    if (t == NULL)
        return;
    out[cursor++] = t->key;
    collect(t->lc, out);
    collect(t->rc, out);
}
""", r"""int lists[4][7];
int src[28] = {44, 26, 11, 35, 61, 52, 78, 44, 26, 11, 35, 61, 78, 52,
               44, 61, 26, 11, 35, 52, 78, 44, 26, 35, 11, 61, 52, 78};
for (int row = 0; row < 4; row++) {
    struct node *top = NULL;
    for (int col = 0; col < 7; col++) {
        lists[row][col] = src[row * 7 + col];
        top = add_key(top, lists[row][col]);
    }
    int back[7];
    cursor = 0;
    collect(top, back);
    int same = 1;
    for (int col = 0; col < 7; col++)
        if (back[col] != lists[row][col])
            same = 0;
    putchar('0' + same);
    drop(top);
}
printf("\n");"""), stdout="1000")),
    dict(id="r07.delete-root", see="r07.delete", t="mcq",
         q="<pre>          40\n        /    \\\n      20      70\n     /  \\    /  \\\n   10   30  50   90\n           /  \\\n          45   60</pre>"
           "The root is deleted by copying up the smallest key of its right subtree. What is the root's key afterwards?",
         opts=["45", "50", "60", "30"], a=0,
         proof=dict(code=prog(ADD + ERASE + MEASURE, filled("40, 20, 70, 30, 10, 50, 90, 45, 60", 9)
                              + 'top = erase(top, 40);\nprintf("%d\\n", top->key);\ndrop(top);'), stdout="45")),
    dict(id="r07.sorted-height", see="r07.cost", t="mcq",
         q="The keys <code>12 25 31 47 58 62 79 83</code> are inserted, in that order, into an empty binary search tree. What is its height?",
         opts=["7", "3", "8", "4"], a=0,
         proof=dict(code=prog(ADD + MEASURE, filled("12, 25, 31, 47, 58, 62, 79, 83", 8)
                              + 'printf("%d\\n", height(top));\ndrop(top);'), stdout="7")),

    # ---- multi ----------------------------------------------------------------------
    dict(id="r07.rule-true", see="r07.rule", t="multi",
         q="Which statements about binary search trees (distinct keys) are true? Choose all that apply.",
         opts=["Every key in a node's left subtree is smaller than the node's key",
               "A tree in which each node is larger than its left child and smaller than its right child is always a binary search tree",
               "Inserting a key that is already in the tree leaves the tree unchanged",
               "The empty tree is a binary search tree",
               "The smallest key is always a leaf"],
         a=[0, 2, 3],
         proofs=[
             dict(code=prog(ADD + MEASURE + r"""
int all_below(struct node *t, int limit) {
    if (t == NULL)
        return 1;
    return t->key < limit && all_below(t->lc, limit) && all_below(t->rc, limit);
}

int rule_holds(struct node *t) {
    if (t == NULL)
        return 1;
    return all_below(t->lc, t->key) && rule_holds(t->lc) && rule_holds(t->rc);
}
""", filled("48, 29, 71, 14, 36, 55, 90, 32", 8) + 'printf("%d\\n", rule_holds(top));\ndrop(top);'), stdout="1"),
             dict(code=prog(r"""
int local_ok(struct node *t) {
    if (t == NULL)
        return 1;
    if (t->lc != NULL && t->lc->key >= t->key)
        return 0;
    if (t->rc != NULL && t->rc->key <= t->key)
        return 0;
    return local_ok(t->lc) && local_ok(t->rc);
}

int global_ok(struct node *t, long low, long high) {
    if (t == NULL)
        return 1;
    if (t->key <= low || t->key >= high)
        return 0;
    return global_ok(t->lc, low, t->key) && global_ok(t->rc, t->key, high);
}
""", r"""struct node n66 = {66, NULL, NULL};
struct node n30 = {30, NULL, &n66};
struct node n50 = {50, &n30, NULL};
printf("%d %d\n", local_ok(&n50), global_ok(&n50, -1000000, 1000000));"""), stdout="1 0"),
             dict(code=prog(ADD + MEASURE, filled("46, 21, 83, 12, 34", 5)
                            + 'int before = total(top);\ntop = add_key(top, 34);\ntop = add_key(top, 46);\n'
                            + 'printf("%d %d\\n", before, total(top));\ndrop(top);'), stdout="5 5"),
             dict(code=prog(r"""
int global_ok(struct node *t, long low, long high) {
    if (t == NULL)
        return 1;
    if (t->key <= low || t->key >= high)
        return 0;
    return global_ok(t->lc, low, t->key) && global_ok(t->rc, t->key, high);
}
""", 'printf("%d\\n", global_ok(NULL, -1000000, 1000000));'), stdout="1"),
             dict(code=prog(ADD + MEASURE, filled("34, 12, 21", 3)
                            + 'struct node *least = top;\nwhile (least->lc != NULL)\n    least = least->lc;\n'
                            + 'printf("%d %d\\n", least->key, least->rc != NULL);\ndrop(top);'), stdout="12 1"),
         ]),
    dict(id="r07.erase-effects", see="r07.delete", t="multi",
         q="A binary search tree was built by inserting <code>50 30 70 40 20 60 80 75</code> in that order. "
           "Then the keys 20 and 70 are deleted, in that order, each by the usual three cases "
           "(a node with two children takes the smallest key of its right subtree). Which statements are true? Choose all that apply.",
         opts=["The root is still 50", "75 is now the right child of the root", "70 is still in the tree",
               "80 is now a leaf", "The height is 3"],
         a=[0, 1, 3],
         proofs=[
             dict(code=prog(ADD + ERASE + MEASURE, filled("50, 30, 70, 40, 20, 60, 80, 75", 8)
                            + 'top = erase(top, 20);\ntop = erase(top, 70);\nprintf("%d\\n", top->key);\ndrop(top);'), stdout="50"),
             dict(code=prog(ADD + ERASE + MEASURE, filled("50, 30, 70, 40, 20, 60, 80, 75", 8)
                            + 'top = erase(top, 20);\ntop = erase(top, 70);\nprintf("%d\\n", top->rc->key);\ndrop(top);'), stdout="75"),
             dict(code=prog(ADD + ERASE + MEASURE, filled("50, 30, 70, 40, 20, 60, 80, 75", 8)
                            + 'top = erase(top, 20);\ntop = erase(top, 70);\nprintf("%d\\n", has_key(top, 70));\ndrop(top);'), stdout="0"),
             dict(code=prog(ADD + ERASE + MEASURE, filled("50, 30, 70, 40, 20, 60, 80, 75", 8)
                            + 'top = erase(top, 20);\ntop = erase(top, 70);\nstruct node *eighty = top->rc->rc;\n'
                            + 'printf("%d %d\\n", eighty->key, eighty->lc == NULL && eighty->rc == NULL);\ndrop(top);'), stdout="80 1"),
             dict(code=prog(ADD + ERASE + MEASURE, filled("50, 30, 70, 40, 20, 60, 80, 75", 8)
                            + 'top = erase(top, 20);\ntop = erase(top, 70);\nprintf("%d\\n", height(top));\ndrop(top);'), stdout="2"),
         ]),
    dict(id="r07.walk-claims", see="r07.find", t="multi",
         q="<pre>          50\n        /    \\\n      30      80\n     /  \\    /  \\\n   20   40  65   90\n              \\\n               70</pre>"
           "Which statements about this binary search tree are true? Choose all that apply.",
         opts=["Searching for 70 compares it with 50, 80, 65 and 70, in that order",
               "Searching for 55 ends at the empty left slot of 65, after comparing with 50, 80 and 65",
               "The successor of 50, the next larger key, is 65",
               "In-order visits 70 before 80",
               "Pre-order is `50 30 20 40 80 90 65 70`"],
         a=[0, 1, 2, 3],
         proofs=[
             dict(code=prog(ADD + MEASURE + SHOW, filled("50, 30, 80, 20, 40, 65, 90, 70", 8)
                            + 'for (struct node *at = top; at != NULL; at = 70 < at->key ? at->lc : at->rc) {\n    printf("%d ", at->key);\n    if (at->key == 70)\n        break;\n}\nprintf("\\n");\ndrop(top);'),
                  stdout="50 80 65 70"),
             dict(code=prog(ADD + MEASURE + SHOW, filled("50, 30, 80, 20, 40, 65, 90, 70", 8)
                            + 'struct node *at = top, *last = NULL;\nwhile (at) {\n    printf("%d ", at->key);\n    last = at;\n    at = 55 < at->key ? at->lc : at->rc;\n}\n'
                            + 'printf("%s\\n", 55 < last->key ? "left" : "right");\ndrop(top);'),
                  stdout="50 80 65 left"),
             dict(code=prog(ADD + MEASURE + SHOW, filled("50, 30, 80, 20, 40, 65, 90, 70", 8)
                            + 'struct node *heir = top->rc;\nwhile (heir->lc != NULL)\n    heir = heir->lc;\nprintf("%d\\n", heir->key);\ndrop(top);'),
                  stdout="65"),
             dict(code=prog(ADD + MEASURE + SHOW, filled("50, 30, 80, 20, 40, 65, 90, 70", 8)
                            + 'sorted(top);\nprintf("\\n");\ndrop(top);'), stdout="20 30 40 50 65 70 80 90"),
             dict(code=prog(ADD + MEASURE + SHOW, filled("50, 30, 80, 20, 40, 65, 90, 70", 8)
                            + 'pre(top);\nprintf("\\n");\ndrop(top);'), stdout="50 30 20 40 80 65 70 90"),
         ]),

    # ---- out ------------------------------------------------------------------------
    dict(id="r07.add-trace", see="r07.insert", t="out",
         q="What does this print? The nodes come from the array <code>pool</code>, so nothing is freed.",
         code=ADD_TRACE, a="44 27 15 33 61 52 90\n7 nodes"),
    dict(id="r07.erase-trace", see="r07.delete", t="out",
         q="What does this print? The nodes come from the array <code>pool</code>, so nothing is freed.",
         code=ERASE_TRACE, a="63 31 22 44 78 70 91"),
    dict(id="r07.add-void", see="r07.insert", t="out", code=ADD_VOID, a="", fails="compile",
         line=ln(ADD_VOID, "base = add_key(base, first)")),
    dict(id="r07.least-empty", see="r07.find", t="out", code=LEAST_EMPTY, a="22\n", fails="runtime",
         line=ln(LEAST_EMPTY, "while (t->lc)")),
    dict(id="r07.erase-absent", see="r07.delete", t="out", code=ERASE_ABSENT, a="first done\n", fails="runtime",
         line=ln(ERASE_ABSENT, "if (key < t->key)")),

    # ---- fixline --------------------------------------------------------------------
    dict(id="r07.fix-find-side", see="r07.find", t="fixline",
         q="<code>has_key</code> returns 1 when the key is in the tree and 0 when it is not. The program should print <code>1 1 1 0</code>; "
           "it prints <code>1 1 0 0</code>. One line is wrong.",
         code=FIX_FIND, bad=ln(FIX_FIND, "return has_key(t->lc, key);", 2), fix="return has_key(t->rc, key);",
         expect="1 1 1 0", broken=dict(stdout="1 1 0 0")),
    dict(id="r07.fix-heir-side", see="r07.delete", t="fixline",
         q="<code>erase</code> deletes a key. A node with two children takes the smallest key of its right subtree, so the program should "
           "print the keys in ascending order, <code>22 31 44 64 78 91</code>. It prints <code>22 31 44 22 64 78 91</code>. One line is wrong.",
         code=FIX_HEIR, bad=ln(FIX_HEIR, "struct node *heir = t->lc;"), fix="struct node *heir = t->rc;",
         expect="22 31 44 64 78 91", broken=dict(stdout="22 31 44 22 64 78 91")),
    dict(id="r07.fix-range-count", see="r07.prune", t="fixline",
         q="<code>between(t, lo, hi)</code> counts the keys k with <code>lo &lt;= k &lt;= hi</code>, skipping any subtree that cannot hold one. "
           "For the range 34 to 65 this tree has 4 such keys, but the program prints 3. One line is wrong.",
         code=FIX_RANGE, bad=ln(FIX_RANGE, "t->key <= lo"), fix="if (t->key < lo)",
         expect="4", broken=dict(stdout="3")),

    # ---- code -----------------------------------------------------------------------
    dict(id="r07.code-has-key", see="r07.find", t="code",
         q="Write <code>int has_key(struct node *t, int key)</code> for a binary search tree: 1 if <code>key</code> is in the tree rooted at "
           "<code>t</code>, else 0. Use a loop, not recursion. The empty tree holds nothing.",
         a="int has_key(struct node *t, int key)\n{\n    while (t != NULL) {\n        if (key == t->key)\n            return 1;\n"
           "        t = key < t->key ? t->lc : t->rc;\n    }\n    return 0;\n}",
         test=harness("", LOCALS + '\nprintf("%d %d %d %d %d\\n", has_key(&n43, 43), has_key(&n43, 72), has_key(&n43, 12), has_key(&n43, 50), has_key(NULL, 7));'),
         expect="1 1 1 0 0"),
    dict(id="r07.code-add-key", see="r07.insert", t="code",
         q="Write <code>struct node *add_key(struct node *t, int key)</code>: insert <code>key</code> into the binary search tree rooted at "
           "<code>t</code> and return the root. A key already present changes nothing. Make a new node with <code>malloc</code>.",
         a="struct node *add_key(struct node *t, int key)\n{\n    if (t == NULL) {\n        struct node *made = malloc(sizeof *made);\n"
           "        made->key = key;\n        made->lc = NULL;\n        made->rc = NULL;\n        return made;\n    }\n"
           "    if (key < t->key)\n        t->lc = add_key(t->lc, key);\n    else if (key > t->key)\n        t->rc = add_key(t->rc, key);\n    return t;\n}",
         test=harness(SORTED + "\n\n" + DROP,
                      'int keys[] = {41, 17, 63, 29, 17, 8, 63, 52};\nstruct node *top = NULL;\nfor (int at = 0; at < 8; at++)\n    top = add_key(top, keys[at]);\nsorted(top);\nprintf("\\n");\ndrop(top);',
                      stdlib=True),
         expect="8 17 29 41 52 63"),
    dict(id="r07.code-below", see="r07.prune", t="code",
         q="Write <code>int below(struct node *t, int x)</code>: the largest key in the binary search tree rooted at <code>t</code> that is "
           "strictly smaller than <code>x</code>, or −1 if there is none. Use one walk down from the root.",
         a="int below(struct node *t, int x)\n{\n    int best = -1;\n    while (t != NULL) {\n        if (t->key < x) {\n            best = t->key;\n"
           "            t = t->rc;\n        } else\n            t = t->lc;\n    }\n    return best;\n}",
         test=harness("", LOCALS + '\nprintf("%d %d %d %d %d\\n", below(&n43, 43), below(&n43, 12), below(&n43, 100), below(&n43, 55), below(NULL, 9));'),
         expect="34 -1 72 54 -1"),
    dict(id="r07.code-erase", see="r07.delete", t="code",
         q="Write <code>struct node *erase(struct node *t, int key)</code>: delete <code>key</code> from the binary search tree rooted at "
           "<code>t</code> and return the root. A node with two children takes the smallest key of its right subtree. "
           "Free every node you remove. A key that is absent changes nothing.",
         a=ERASE.strip("\n").replace("struct node *erase(struct node *t, int key) {", "struct node *erase(struct node *t, int key)\n{"),
         test=harness(ADD + "\n" + SORTED + "\n\n" + DROP,
                      'int keys[] = {47, 23, 82, 14, 35, 61, 95, 28, 40};\nstruct node *top = NULL;\nfor (int at = 0; at < 9; at++)\n    top = add_key(top, keys[at]);\n'
                      'int gone[] = {14, 23, 47, 99};\nfor (int at = 0; at < 4; at++) {\n    top = erase(top, gone[at]);\n    sorted(top);\n    printf("\\n");\n}\ndrop(top);',
                      stdlib=True),
         expect="23 28 35 40 47 61 82 95\n28 35 40 47 61 82 95\n28 35 40 61 82 95\n28 35 40 61 82 95"),
]
