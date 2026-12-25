"""
ROUND 06 · DS DRILL · trees and binary trees (CSD102 Lec 9-10)
Rooted trees and their words, height, the parent array, the binary node, counting by
recursion, the three depth-first orders, level order, rebuilding a tree from two
orders, perfect trees, and the three orders with a loop and your own stack (the
practice end-semester papers ask for two of them; no slide has the code).

  · ITEMS    24 cards: 4 mcq, 3 multi, 7 out (1 compile error, 2 run-time errors),
             4 fixline, 6 code; item schema as PLAN-ds-drill.md B1 settles it

Written fresh on the lectures' ideas and the exam's shapes, never copied from them
(PLAN-ds-drill.md A3). The cards use the nine-letter tree TL and a few small ones;
the lesson uses the seven-letter tree LT. No card's code carries a comment, and the
names are not the slides': build/drill_ds.py's copy check reads comment words and
runs of small numbers as tokens, so a comment or a `{-1, 0, 0}` array fails it.
A card's spec goes in its question. Where the audit (CSD102/digest/lectures-audit.md)
and the digest disagree, the audit decides: the empty tree's height is -1 in Lec 9
and 0 in Lec 10's code, and the lesson says which this drill uses.
"""

from __future__ import annotations

NODE = "struct node { char key; struct node *lc, *rc; };"

# TL, the tree most cards use. Letters, so that no card can be answered by sorting:
#
#            K
#          /   \
#         F     R          pre   K F P B S G R D N
#        / \     \         in    P F S B G K R N D
#       P   B     D        post  P S G B F N D R K
#          / \   /         level K F R P B D S G N
#         S   G N          height 3, leaves P S G N, one-child nodes R and D
TL = """struct node p = {'P', NULL, NULL}, s = {'S', NULL, NULL}, g = {'G', NULL, NULL}, n = {'N', NULL, NULL};
struct node b = {'B', &s, &g}, d = {'D', &n, NULL};
struct node f = {'F', &p, &b}, r = {'R', NULL, &d};
struct node k = {'K', &f, &r};"""
DRAWING = "<pre>        K\n      /   \\\n     F     R\n    / \\     \\\n   P   B     D\n      / \\   /\n     S   G N</pre>"


def ln(code: str, needle: str, nth: int = 1) -> int:
    """The 1-based number of the nth line holding needle: a card's line numbers are
    counted by the program, so a miscount cannot ship."""
    return [i for i, l in enumerate(code.split("\n"), 1) if needle in l][nth - 1]


def ind(text: str) -> str:
    return "".join(("    " + l if l else l) + "\n" for l in text.strip("\n").split("\n"))


def whole(funcs: str, body: str, tree: str = TL, uses: str = "") -> str:
    """A proof program: the node, some functions, and a main that builds a tree and prints."""
    return ("#include <stdio.h>\n" + uses + "\n" + NODE + "\n\n" + funcs.strip("\n") + "\n\nint main(void) {\n"
            + ind(tree) + ind(body) + "    return 0;\n}\n")


# One walker for every order: when 0 is pre, 1 in, 2 post; only_ends prints leaves alone.
WALK = r"""
void walk(struct node *t, int when, int only_ends) {
    if (t == NULL)
        return;
    int is_end = t->lc == NULL && t->rc == NULL;
    if (when == 0 && (!only_ends || is_end))
        printf("%c ", t->key);
    walk(t->lc, when, only_ends);
    if (when == 1 && (!only_ends || is_end))
        printf("%c ", t->key);
    walk(t->rc, when, only_ends);
    if (when == 2 && (!only_ends || is_end))
        printf("%c ", t->key);
}
"""
LEVEL = r"""
void level(struct node *root) {
    struct node *line[16];
    int front = 0, back = 0;
    line[back++] = root;
    while (front < back) {
        struct node *cur = line[front++];
        printf("%c ", cur->key);
        if (cur->lc != NULL)
            line[back++] = cur->lc;
        if (cur->rc != NULL)
            line[back++] = cur->rc;
    }
    printf("\n");
}
"""
SHAPE = r"""
void scan(struct node *t, int *ends, int *inner, int *single) {
    if (t == NULL)
        return;
    if (t->lc == NULL && t->rc == NULL)
        (*ends)++;
    else
        (*inner)++;
    if ((t->lc == NULL) != (t->rc == NULL))
        (*single)++;
    scan(t->lc, ends, inner, single);
    scan(t->rc, ends, inner, single);
}

int height(struct node *t) {
    if (t == NULL)
        return -1;
    int under_l = height(t->lc), under_r = height(t->rc);
    return 1 + (under_l > under_r ? under_l : under_r);
}
"""
COUNTS = "int ends = 0, inner = 0, single = 0;\nscan(&k, &ends, &inner, &single);\n"

# R P Q S T U V W are nodes 1 3 5 7 2 6 0 4; the root is not at index 0, as an exam array need not be.
PAR = "int par[8];\npar[0] = 7; par[1] = -1; par[2] = 3; par[3] = 1; par[4] = 0; par[5] = 1; par[6] = 3; par[7] = 1;\n"

REBUILD = r"""
struct node *grow(const char *first, const char *mid, int count) {
    if (count == 0)
        return NULL;
    int cut = 0;
    while (mid[cut] != first[0])
        cut++;
    struct node *top = malloc(sizeof *top);
    top->key = first[0];
    top->lc = grow(first + 1, mid, cut);
    top->rc = grow(first + 1 + cut, mid + cut + 1, count - 1 - cut);
    return top;
}

void after(struct node *t) {
    if (t == NULL)
        return;
    after(t->lc);
    after(t->rc);
    printf("%c ", t->key);
}

void release(struct node *t) {
    if (t == NULL)
        return;
    release(t->lc);
    release(t->rc);
    free(t);
}
"""

# ---- cards that show a whole program ------------------------------------------------------

DEPTH_PRINT = ("#include <stdio.h>\n\n" + NODE + r"""

void show(struct node *t, int depth) {
    if (t == NULL)
        return;
    show(t->lc, depth + 1);
    if (depth == 0 || depth == 2)
        printf("%c ", t->key);
    show(t->rc, depth + 1);
}

int main(void) {
""" + ind(TL) + r"""    show(&k, 0);
    printf("\n");
    return 0;
}""")

COUNT_THREE = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

int nodes_in(struct node *t) {
    return t == NULL ? 0 : 1 + nodes_in(t->lc) + nodes_in(t->rc);
}

int ends_in(struct node *t) {
    if (t == NULL)
        return 0;
    if (t->lc == NULL && t->rc == NULL)
        return 1;
    return ends_in(t->lc) + ends_in(t->rc);
}

int height_of(struct node *t) {
    if (t == NULL)
        return -1;
    int under_l = height_of(t->lc), under_r = height_of(t->rc);
    return 1 + (under_l > under_r ? under_l : under_r);
}

int main(void) {
    struct node n46 = {46, NULL, NULL}, n65 = {65, NULL, NULL};
    struct node n74 = {74, &n65, NULL};
    struct node n23 = {23, NULL, &n46}, n98 = {98, NULL, &n74};
    struct node n57 = {57, &n23, &n98};
    printf("%d %d %d\n", nodes_in(&n57), ends_in(&n57), height_of(&n57));
    printf("%d %d\n", ends_in(NULL), height_of(&n65));
    return 0;
}"""

DOT_ARROW = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

int ends_in(struct node *t) {
    if (t == NULL)
        return 0;
    if (t.lc == NULL && t.rc == NULL)
        return 1;
    return ends_in(t->lc) + ends_in(t->rc);
}

int main(void) {
    struct node n34 = {34, NULL, NULL}, n56 = {56, NULL, NULL};
    struct node n77 = {77, &n34, &n56};
    printf("%d\n", ends_in(&n77));
    return 0;
}"""

SIZE_NO_BASE = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

int total(struct node *t) {
    return 1 + total(t->lc) + total(t->rc);
}

int main(void) {
    struct node n34 = {34, NULL, NULL}, n56 = {56, NULL, NULL};
    struct node n77 = {77, &n34, &n56};
    printf("counting\n");
    printf("%d\n", total(&n77));
    return 0;
}"""

PRE_GUARD = r"""#include <stdio.h>

struct node { char key; struct node *lc, *rc; };

void first_walk(struct node *t) {
    printf("%c\n", t->key);
    if (t->lc != NULL)
        first_walk(t->lc);
    first_walk(t->rc);
}

int main(void) {
    struct node e = {'E', NULL, NULL}, x = {'X', NULL, NULL};
    struct node t = {'T', &e, &x};
    first_walk(&t);
    return 0;
}"""

FIX_LEAF = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

int ends_in(struct node *t) {
    if (t == NULL)
        return 0;
    if (t->lc == NULL || t->rc == NULL)
        return 1;
    return ends_in(t->lc) + ends_in(t->rc);
}

int main(void) {
    struct node n71 = {71, NULL, NULL}, n84 = {84, NULL, NULL};
    struct node n55 = {55, NULL, NULL}, n66 = {66, NULL, NULL};
    struct node n42 = {42, &n71, &n84}, n38 = {38, &n55, &n66};
    struct node n24 = {24, NULL, &n42}, n10 = {10, &n24, &n38};
    printf("%d\n", ends_in(&n10));
    return 0;
}"""

FIX_HEIGHT = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

int height_of(struct node *t) {
    if (t == NULL)
        return 0;
    int under_l = height_of(t->lc), under_r = height_of(t->rc);
    return 1 + (under_l > under_r ? under_l : under_r);
}

int main(void) {
    struct node n18 = {18, NULL, NULL}, n29 = {29, NULL, NULL};
    struct node n45 = {45, &n18, &n29};
    struct node n68 = {68, &n45, NULL};
    printf("%d %d\n", height_of(&n68), height_of(&n29));
    return 0;
}"""

FIX_POST = r"""#include <stdio.h>

struct node { char key; struct node *lc, *rc; };

void after(struct node *t) {
    if (t == NULL)
        return;
    after(t->lc);
    after(t->lc);
    printf("%c ", t->key);
}

int main(void) {
    struct node b = {'B', NULL, NULL}, c = {'C', NULL, NULL};
    struct node a = {'A', &b, NULL};
    struct node r = {'R', &a, &c};
    after(&r);
    printf("\n");
    return 0;
}"""

ANS_HEIGHT = """int height(struct node *t)
{
    if (t == NULL)
        return -1;
    int under_l = height(t->lc), under_r = height(t->rc);
    return 1 + (under_l > under_r ? under_l : under_r);
}"""
DROP_HARNESS = r"""#include <stdio.h>
#include <stdlib.h>

struct node { int key; struct node *lc, *rc; };

struct node *mk(int key, struct node *lc, struct node *rc) {
    struct node *made = malloc(sizeof *made);
    made->key = key;
    made->lc = lc;
    made->rc = rc;
    return made;
}

{a}

int main(void) {
    struct node *top = mk(31, mk(52, NULL, mk(77, NULL, NULL)), mk(15, NULL, NULL));
    drop(top);
    drop(NULL);
    printf("freed\n");
    return 0;
}
"""


def harness(body: str) -> str:
    """The shared test: the node, the answer at file scope, TL built in main, then body."""
    return ("#include <stdio.h>\n\n" + NODE + "\n\n{a}\n\nint main(void) {\n" + ind(TL) + ind(body) + "    return 0;\n}\n")


# The left half of TL alone, for programs that start at F.
HALF = """struct node p = {'P', NULL, NULL}, s = {'S', NULL, NULL}, g = {'G', NULL, NULL};
struct node b = {'B', &s, &g};
struct node f = {'F', &p, &b};"""

PUSH_LEFT_FIRST = whole(r"""
void wander(struct node *root) {
    struct node *pile[16];
    int held = 0;
    pile[held++] = root;
    while (held > 0) {
        struct node *cur = pile[--held];
        printf("%c ", cur->key);
        if (cur->lc != NULL)
            pile[held++] = cur->lc;
        if (cur->rc != NULL)
            pile[held++] = cur->rc;
    }
    printf("\n");
}
""", "wander(&k);")

HELD_COUNT = whole(r"""
void mid_loop(struct node *root) {
    struct node *pile[16], *cur = root;
    int held = 0;
    while (cur != NULL || held > 0) {
        if (cur != NULL) {
            pile[held++] = cur;
            cur = cur->lc;
        } else {
            cur = pile[--held];
            printf("%c%d ", cur->key, held);
            cur = cur->rc;
        }
    }
    printf("\n");
}
""", "mid_loop(&f);", HALF)

FIX_DONE = whole(r"""
void post_loop(struct node *root) {
    struct node *pile[16], *cur = root, *done = NULL;
    int held = 0;
    while (cur != NULL || held > 0) {
        if (cur != NULL) {
            pile[held++] = cur;
            cur = cur->lc;
            continue;
        }
        struct node *high = pile[held - 1];
        if (high->rc != NULL && high->lc != done) {
            cur = high->rc;
            continue;
        }
        printf("%c ", high->key);
        done = high;
        held--;
    }
    printf("\n");
}
""", "post_loop(&f);", HALF)

LOOP_HARNESS = harness(r"""char seen[16] = {0};
int count = LOOPNAME(&k, seen);
printf("%d %s\n", count, seen);
struct node solo = {'Z', NULL, NULL}, low = {'Y', &solo, NULL}, high = {'X', NULL, &low};
char zig[8] = {0};
count = LOOPNAME(&high, zig);
printf("%d %s\n", count, zig);
printf("%d\n", LOOPNAME(NULL, zig));""")


ITEMS = [
    # ---- mcq ------------------------------------------------------------------------
    dict(id="r06.parent-height", see="r06.parent-array", t="mcq",
         q="A tree is stored as a parent array: <code>par[x]</code> is the parent of node <code>x</code>, and <code>-1</code> marks the root. "
           "<code>par = {2, 2, -1, 0, 0, 1, 4}</code>. What are the tree's height and its number of leaves?",
         opts=["height 3, 3 leaves", "height 3, 4 leaves", "height 4, 3 leaves", "height 2, 3 leaves"], a=0,
         proof=dict(code=r"""int par[7];
par[0] = 2; par[1] = 2; par[2] = -1; par[3] = 0; par[4] = 0; par[5] = 1; par[6] = 4;
int total = 7, tallest = 0, ends = 0;
for (int node = 0; node < total; node++) {
    int depth = 0, kids = 0;
    for (int up = node; par[up] != -1; up = par[up])
        depth++;
    for (int other = 0; other < total; other++)
        if (par[other] == node)
            kids++;
    if (depth > tallest)
        tallest = depth;
    if (kids == 0)
        ends++;
}
printf("%d %d\n", tallest, ends);""", stdout="3 3")),
    dict(id="r06.rebuild-post", see="r06.rebuild", t="mcq",
         q="A binary tree of distinct letters has pre-order <code>J E C G L N</code> and in-order <code>C E G J L N</code>. What is its post-order?",
         opts=["`C G E N L J`", "`C E G N L J`", "`C G E L N J`", "`G C E N L J`"], a=0,
         proof=dict(code=("#include <stdio.h>\n#include <stdlib.h>\n\n" + NODE + "\n" + REBUILD + r"""
int main(void) {
    struct node *top = grow("JECGLN", "CEGJLN", 6);
    after(top);
    printf("\n");
    release(top);
    return 0;
}"""), stdout="C G E N L J")),
    dict(id="r06.perfect-leaves", see="r06.perfect", t="mcq",
         q="A perfect binary tree has 16 leaves. How many nodes does it have?",
         opts=["31", "32", "15", "16"], a=0,
         proof=dict(code=r"""int leaves = 16, nodes = 0;
for (int row = 1; row <= leaves; row *= 2)
    nodes += row;
printf("%d\n", nodes);""", stdout="31")),
    dict(id="r06.chain-height", see="r06.perfect", t="mcq",
         q="A binary tree has 7 nodes. Every node has exactly one child except the last node, which has none. What is the tree's height?",
         opts=["6", "7", "3", "2"], a=0,
         proof=dict(code=r"""struct cell { struct cell *onward; } link[7];
for (int at = 0; at < 6; at++)
    link[at].onward = &link[at + 1];
link[6].onward = NULL;
int steps = 0;
for (struct cell *cur = &link[0]; cur->onward; cur = cur->onward)
    steps++;
printf("%d\n", steps);""", stdout="6")),

    # ---- multi ----------------------------------------------------------------------
    dict(id="r06.vocab", see="r06.words", t="multi",
         q="A rooted tree has the nodes <code>R P Q S T U V W</code>. R has the children P, Q and S. P has the children T and U. "
           "S has one child, V, and V has one child, W. Which statements are true? Choose all that apply.",
         opts=["`R` has degree 3", "`T` and `U` are siblings", "`S` is a leaf", "The tree has 7 edges", "`W` has depth 3"],
         a=[0, 1, 3, 4],
         proofs=[
             dict(code=PAR + "int kids = 0;\nfor (int x = 0; x < 8; x++)\n    if (par[x] == 1)\n        kids++;\n" + r'printf("%d\n", kids);',
                  stdout="3"),
             dict(code=PAR + r'printf("%d\n", par[2] == par[6]);', stdout="1"),
             dict(code=PAR + "int kids = 0;\nfor (int x = 0; x < 8; x++)\n    if (par[x] == 7)\n        kids++;\n" + r'printf("%d\n", kids);',
                  stdout="1"),
             dict(code=PAR + "int edges = 0;\nfor (int x = 0; x < 8; x++)\n    if (par[x] != -1)\n        edges++;\n" + r'printf("%d\n", edges);',
                  stdout="7"),
             dict(code=PAR + "int depth = 0;\nfor (int at = 4; par[at] != -1; at = par[at])\n    depth++;\n" + r'printf("%d\n", depth);',
                  stdout="3"),
         ]),
    dict(id="r06.shape", see="r06.binary", t="multi",
         q=DRAWING + "Which statements about this binary tree are true? Choose all that apply.",
         opts=["`R` is a full node", "The tree has 4 leaves", "The tree has 5 internal nodes",
               "It is a full binary tree", "Its height is 3"],
         a=[1, 2, 4],
         proofs=[
             dict(code=whole("", 'printf("%d\\n", (k.rc->lc != NULL) + (k.rc->rc != NULL));'), stdout="1"),
             dict(code=whole(SHAPE, COUNTS + 'printf("%d\\n", ends);'), stdout="4"),
             dict(code=whole(SHAPE, COUNTS + 'printf("%d\\n", inner);'), stdout="5"),
             dict(code=whole(SHAPE, COUNTS + 'printf("%d\\n", single);'), stdout="2"),
             dict(code=whole(SHAPE, 'printf("%d\\n", height(&k));'), stdout="3"),
         ]),
    dict(id="r06.orders-true", see="r06.dfs", t="multi",
         q=DRAWING + "Which statements about traversals of this tree are true? Choose all that apply.",
         opts=["Pre-order visits `B` before `R`", "Post-order visits `F` before `P`", "In-order visits `R` before `K`",
               "The leaves `P S G N` come in that same order in pre-order, in-order and post-order",
               "Level order is `K F R P B D S G N`"],
         a=[0, 3, 4],
         proofs=[
             dict(code=whole(WALK, 'walk(&k, 0, 0);\nprintf("\\n");'), stdout="K F P B S G R D N"),
             dict(code=whole(WALK, 'walk(&k, 2, 0);\nputchar(10);'), stdout="P S G B F N D R K"),
             dict(code=whole(WALK, 'walk(&k, 1, 0);\nprintf("\\n");'), stdout="P F S B G K R N D"),
             dict(code=whole(WALK, 'for (int when = 0; when < 3; when++) {\n    walk(&k, when, 1);\n    printf("\\n");\n}'),
                  stdout="P S G N\nP S G N\nP S G N"),
             dict(code=whole(LEVEL, "level(&k);"), stdout="K F R P B D S G N"),
         ]),

    # ---- out ------------------------------------------------------------------------
    dict(id="r06.depth-print", see="r06.dfs", t="out", code=DEPTH_PRINT, a="P B K D"),
    dict(id="r06.count-three", see="r06.count", t="out", code=COUNT_THREE, a="6 2 3\n0 0"),
    dict(id="r06.dot-or-arrow", see="r06.count", t="out", code=DOT_ARROW, a="", fails="compile",
         line=ln(DOT_ARROW, "t.lc == NULL")),
    dict(id="r06.size-no-base", see="r06.count", t="out", code=SIZE_NO_BASE, a="counting\n", fails="runtime",
         line=ln(SIZE_NO_BASE, "return 1 + total")),
    dict(id="r06.pre-guard", see="r06.dfs", t="out", code=PRE_GUARD, a="T\nE\n", fails="runtime",
         line=ln(PRE_GUARD, 'printf("%c\\n", t->key)')),

    # ---- fixline --------------------------------------------------------------------
    dict(id="r06.fix-leaf-test", see="r06.count", t="fixline",
         q="<code>ends_in</code> should return the number of leaves of the tree: a leaf has no child at all. "
           "This tree has 4 leaves, but the program prints 3. One line is wrong.",
         code=FIX_LEAF, bad=ln(FIX_LEAF, "t->lc == NULL ||"), fix="if (t->lc == NULL && t->rc == NULL)",
         expect="4", broken=dict(stdout="3")),
    dict(id="r06.fix-empty-height", see="r06.height", t="fixline",
         q="One lone node has height 0, so the empty tree has height −1. The program should print <code>2 0</code>: "
           "the height of the whole tree, then of a leaf. It prints <code>3 1</code>. One line is wrong.",
         code=FIX_HEIGHT, bad=ln(FIX_HEIGHT, "return 0;"), fix="return -1;",
         expect="2 0", broken=dict(stdout="3 1")),
    dict(id="r06.fix-post-twice", see="r06.dfs", t="fixline",
         q="<code>after</code> should print the left subtree, then the right subtree, then the node, so the program should print "
           "<code>B A C R</code>. One line is wrong.",
         code=FIX_POST, bad=ln(FIX_POST, "after(t->lc);", 2), fix="after(t->rc);",
         expect="B A C R", broken=dict(stdout="B B A B B A R")),

    # ---- code -----------------------------------------------------------------------
    dict(id="r06.code-height", see="r06.count", t="code",
         q="Write <code>int height(struct node *t)</code>: the height of the tree rooted at <code>t</code>, counted in edges. "
           "One lone node has height 0, so the empty tree has height −1.",
         a=ANS_HEIGHT,
         test=harness('struct node z = {\'Z\', &k, NULL};\nprintf("%d %d %d %d\\n", height(NULL), height(&p), height(&k), height(&z));'),
         expect="-1 0 3 4"),
    dict(id="r06.code-drop", see="r06.dfs", t="code",
         q="Write <code>void drop(struct node *t)</code>: free every node of the tree rooted at <code>t</code>. "
           "Every node was made by <code>mk</code>; the empty tree has nothing to free.",
         a="void drop(struct node *t)\n{\n    if (t == NULL)\n        return;\n    drop(t->lc);\n    drop(t->rc);\n    free(t);\n}",
         test=DROP_HARNESS, expect="freed"),
    dict(id="r06.code-level", see="r06.level", t="code",
         q="Write <code>void level(struct node *root)</code>: print the keys level by level, left to right, each followed by a space. "
           "Use an array of 16 pointers as the queue. An empty tree prints nothing.",
         a="void level(struct node *root)\n{\n    struct node *line[16];\n    int front = 0, back = 0;\n    if (root == NULL)\n        return;\n"
           "    line[back++] = root;\n    while (front < back) {\n        struct node *cur = line[front++];\n"
           "        printf(\"%c \", cur->key);\n        if (cur->lc != NULL)\n            line[back++] = cur->lc;\n"
           "        if (cur->rc != NULL)\n            line[back++] = cur->rc;\n    }\n}",
         test=harness('level(&k);\nprintf("\\n");\nlevel(NULL);\nprintf("end\\n");'),
         expect="K F R P B D S G N\nend"),
    dict(id="r06.code-at-depth", see="r06.height", t="code",
         q="Write <code>int at_depth(struct node *t, int d)</code>: the number of nodes exactly <code>d</code> edges below <code>t</code>. "
           "<code>at_depth(t, 0)</code> is 1 for a non-empty tree.",
         a="int at_depth(struct node *t, int d)\n{\n    if (t == NULL)\n        return 0;\n    if (d == 0)\n        return 1;\n"
           "    return at_depth(t->lc, d - 1) + at_depth(t->rc, d - 1);\n}",
         test=harness('for (int row = 0; row <= 4; row++)\n    printf("%d ", at_depth(&k, row));\nprintf("\\n");\nprintf("%d\\n", at_depth(NULL, 0));'),
         expect="1 2 3 3 0\n0"),
    dict(id="r06.push-order", see="r06.pre-loop", t="out", code=PUSH_LEFT_FIRST, a="K R D N F B G S P"),
    dict(id="r06.held-count", see="r06.post-loop", t="out", code=HELD_COUNT, a="P1 F0 S1 B0 G0"),
    dict(id="r06.fix-done", see="r06.post-loop", t="fixline",
         q="<code>post_loop</code> should print the tree in post-order without recursion, so the program should print "
           "<code>P S G B F</code>. One line is wrong.",
         code=FIX_DONE, bad=ln(FIX_DONE, "high->lc != done"), fix="if (high->rc != NULL && high->rc != done) {",
         alt=["if (high->rc != NULL && done != high->rc) {"],
         expect="P S G B F", broken=dict(stdout="P F")),
    dict(id="r06.code-pre-loop", see="r06.pre-loop", t="code",
         q="Write <code>int pre_loop(struct node *root, char out[])</code> <b>without recursion</b>: store the keys in <code>out</code> in pre-order, "
           "and return how many you stored. Use an array of 16 node pointers as the stack. An empty tree gives 0.",
         a="int pre_loop(struct node *root, char out[])\n{\n    struct node *pile[16];\n    int held = 0, count = 0;\n    if (root != NULL)\n"
           "        pile[held++] = root;\n    while (held > 0) {\n        struct node *cur = pile[--held];\n        out[count++] = cur->key;\n"
           "        if (cur->rc != NULL)\n            pile[held++] = cur->rc;\n        if (cur->lc != NULL)\n            pile[held++] = cur->lc;\n    }\n    return count;\n}",
         test=LOOP_HARNESS.replace("LOOPNAME", "pre_loop"), expect="9 KFPBSGRDN\n3 XYZ\n0"),
    dict(id="r06.code-post-loop", see="r06.post-loop", t="code",
         q="Write <code>int post_loop(struct node *root, char out[])</code> <b>without recursion</b>: store the keys in <code>out</code> in post-order, "
           "and return how many you stored. Use one array of 16 node pointers as the stack. An empty tree gives 0.",
         a="int post_loop(struct node *root, char out[])\n{\n    struct node *pile[16], *cur = root, *done = NULL;\n    int held = 0, count = 0;\n"
           "    while (cur != NULL || held > 0) {\n        if (cur != NULL) {\n            pile[held++] = cur;\n            cur = cur->lc;\n        } else {\n"
           "            struct node *high = pile[held - 1];\n            if (high->rc != NULL && high->rc != done) {\n                cur = high->rc;\n            } else {\n"
           "                out[count++] = high->key;\n                done = high;\n                held--;\n            }\n        }\n    }\n    return count;\n}",
         test=LOOP_HARNESS.replace("LOOPNAME", "post_loop"), expect="9 PSGBFNDRK\n3 ZYX\n0"),
]
