"""
ROUND 13 · DS DRILL · AVL trees (CSD102 outline, week 8; no lecture on disk)
Why a BST needs balancing, height and the balance factor, the single and double
rotations, insertion with rebalancing, the four cases, how tall an AVL tree can be,
and what it all costs.

  · ITEMS    21 cards: 5 mcq, 4 multi, 5 out (1 compile error, 1 run-time error),
             2 fixline, 5 code; item schema as PLAN-ds-drill.md B1 settles it

No lecture carries this round (PLAN-ds-drill.md A1): the outline lists AVL trees in
week 8, and the slides on disk name them on one line. The round teaches the textbook
algorithm, so a card proves what its program does, but not that the course will
teach it the same way. Conventions are the ones r06 and r07 use: the height of an
empty tree is -1 and of a leaf 0, keys are distinct, and an equal key changes
nothing. The balance factor is height(left) - height(right). Deletion (section 7 of the lesson, four cards at the end of ITEMS)
uses the BST delete of r07, then the same rebalance on the way up.

Programs carry no comments: build/drill_ds.py's copy check reads comment words.
Nodes come from a static pool, so nothing is freed and the leak check stays quiet.
"""

from __future__ import annotations


def ln(code: str, needle: str, nth: int = 1) -> int:
    """The 1-based number of the nth line holding needle: a card's line numbers are
    counted by the program, so a miscount cannot ship."""
    return [i for i, l in enumerate(code.split("\n"), 1) if needle in l][nth - 1]


def ind(text: str) -> str:
    return "".join(("    " + l if l else l) + "\n" for l in text.strip("\n").split("\n"))


NODE = "struct node { int key; int ht; struct node *lc, *rc; };"

# The AVL kit every proof builds on: a pool of nodes, stored heights, both rotations,
# the rebalance step and insert. `turns` counts single rotations, `fixes` rebalances.
KIT = r"""
struct node { int key; int ht; struct node *lc, *rc; };

struct node pool[80];
int used = 0, turns = 0, fixes = 0;

int ht(struct node *t) {
    return t == NULL ? -1 : t->ht;
}

int bigger(int one, int two) {
    return one > two ? one : two;
}

void fix_ht(struct node *t) {
    t->ht = 1 + bigger(ht(t->lc), ht(t->rc));
}

int tilt(struct node *t) {
    return ht(t->lc) - ht(t->rc);
}

struct node *turn_right(struct node *top) {
    struct node *up = top->lc;
    top->lc = up->rc;
    up->rc = top;
    fix_ht(top);
    fix_ht(up);
    turns++;
    return up;
}

struct node *turn_left(struct node *top) {
    struct node *up = top->rc;
    top->rc = up->lc;
    up->lc = top;
    fix_ht(top);
    fix_ht(up);
    turns++;
    return up;
}

struct node *rebalance(struct node *t) {
    fix_ht(t);
    if (tilt(t) > 1) {
        fixes++;
        if (tilt(t->lc) < 0)
            t->lc = turn_left(t->lc);
        return turn_right(t);
    }
    if (tilt(t) < -1) {
        fixes++;
        if (tilt(t->rc) > 0)
            t->rc = turn_right(t->rc);
        return turn_left(t);
    }
    return t;
}

struct node *fresh(int key) {
    struct node *made = &pool[used++];
    made->key = key;
    made->ht = 0;
    made->lc = NULL;
    made->rc = NULL;
    return made;
}

struct node *avl_add(struct node *t, int key) {
    if (t == NULL)
        return fresh(key);
    if (key < t->key)
        t->lc = avl_add(t->lc, key);
    else if (key > t->key)
        t->rc = avl_add(t->rc, key);
    else
        return t;
    return rebalance(t);
}

struct node *bst_add(struct node *t, int key) {
    if (t == NULL)
        return fresh(key);
    if (key < t->key)
        t->lc = bst_add(t->lc, key);
    else if (key > t->key)
        t->rc = bst_add(t->rc, key);
    fix_ht(t);
    return t;
}

void pre(struct node *here) {
    if (here == NULL)
        return;
    printf("%d ", here->key);
    pre(here->lc);
    pre(here->rc);
}

void in_order(struct node *here) {
    if (here == NULL)
        return;
    in_order(here->lc);
    printf("%d ", here->key);
    in_order(here->rc);
}

int all_level(struct node *t) {
    if (t == NULL)
        return 1;
    return tilt(t) >= -1 && tilt(t) <= 1 && all_level(t->lc) && all_level(t->rc);
}
"""

FEWEST = r"""
int fewest(int h) {
    if (h < 0)
        return 0;
    if (h == 0)
        return 1;
    return 1 + fewest(h - 1) + fewest(h - 2);
}
"""


def prog(funcs: str, body: str) -> str:
    """A proof program: some helpers and a main that builds trees and prints."""
    return ("#include <stdio.h>\n\n" + funcs.strip("\n") + "\n\nint main(void) {\n" + ind(body)
            + "    return 0;\n}\n")


def build(keys: str, count: int, how: str = "avl_add") -> str:
    return (f"int keys[] = {{{keys}}};\nstruct node *root = NULL;\nfor (int turn = 0; turn < {count}; turn++)\n"
            f"    root = {how}(root, keys[turn]);\n")


# ---- cards that show a whole program ----------------------------------------------------

LEFT_TURN = r"""#include <stdio.h>

struct node { int key; int ht; struct node *lc, *rc; };

int ht(struct node *t)
{
    return t == NULL ? -1 : t->ht;
}

void fix_ht(struct node *t)
{
    int left = ht(t->lc), right = ht(t->rc);
    t->ht = 1 + (left > right ? left : right);
}

struct node *turn_left(struct node *top)
{
    struct node *up = top->rc;
    top->rc = up->lc;
    up->lc = top;
    fix_ht(top);
    fix_ht(up);
    return up;
}

void show(struct node *here)
{
    if (here == NULL)
        return;
    printf("%d/%d ", here->key, here->ht);
    show(here->lc);
    show(here->rc);
}

int main(void)
{
    struct node a = {4, 0, NULL, NULL}, b = {23, 0, NULL, NULL}, c = {47, 0, NULL, NULL};
    struct node d = {36, 1, &b, &c};
    struct node e = {9, 2, &a, &d};
    struct node *root = turn_left(&e);
    show(root);
    printf("\n");
    return 0;
}"""

TILTS = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

struct node pool[10];
int used = 0;

struct node *put(struct node *t, int key)
{
    if (t == NULL) {
        pool[used].key = key;
        return &pool[used++];
    }
    if (key < t->key)
        t->lc = put(t->lc, key);
    else
        t->rc = put(t->rc, key);
    return t;
}

int height(struct node *t)
{
    if (t == NULL)
        return -1;
    int left = height(t->lc), right = height(t->rc);
    return 1 + (left > right ? left : right);
}

void tilts(struct node *here)
{
    if (here == NULL)
        return;
    printf("%d:%d ", here->key, height(here->lc) - height(here->rc));
    tilts(here->lc);
    tilts(here->rc);
}

int main(void)
{
    int keys[] = {58, 31, 77, 19, 44, 26, 90};
    struct node *root = NULL;
    for (int turn = 0; turn < 7; turn++)
        root = put(root, keys[turn]);
    tilts(root);
    printf("\n");
    return 0;
}"""

NO_MEMBER = r"""#include <stdio.h>

struct node { int key; int ht; struct node *lc, *rc; };

struct node *turn_right(struct node *top)
{
    struct node *up = top->lc;
    top->lc = up->rc;
    up->rc = top;
    return up;
}

struct node *turn_left(struct node *top)
{
    struct node *up = top->right;
    top->rc = up->lc;
    up->lc = top;
    return up;
}

int main(void)
{
    struct node low = {11, 0, NULL, NULL};
    struct node high = {62, 1, &low, NULL};
    struct node *root = turn_right(&high);
    printf("%d\n", root->key);
    root = turn_left(root);
    printf("%d\n", root->key);
    return 0;
}"""

NULL_TURN = r"""#include <stdio.h>

struct node { int key; int ht; struct node *lc, *rc; };

struct node *turn_right(struct node *top)
{
    struct node *up = top->lc;
    top->lc = up->rc;
    up->rc = top;
    return up;
}

int main(void)
{
    struct node c = {81, 0, NULL, NULL};
    struct node b = {67, 1, NULL, &c};
    struct node a = {52, 2, NULL, &b};
    printf("root %d\n", a.key);
    printf("right %d\n", a.rc->key);
    struct node *root = turn_right(&a);
    printf("new root %d\n", root->key);
    return 0;
}"""

FIX_TURN = r"""#include <stdio.h>

struct node { int key; struct node *lc, *rc; };

struct node *turn_right(struct node *top)
{
    struct node *up = top->lc;
    top->lc = up->lc;
    up->rc = top;
    return up;
}

void pre(struct node *here)
{
    if (here == NULL)
        return;
    printf("%d ", here->key);
    pre(here->lc);
    pre(here->rc);
}

void in_order(struct node *here)
{
    if (here == NULL)
        return;
    in_order(here->lc);
    printf("%d ", here->key);
    in_order(here->rc);
}

int main(void)
{
    struct node a = {18, NULL, NULL}, b = {29, NULL, NULL}, c = {71, NULL, NULL};
    struct node d = {24, &a, &b};
    struct node e = {53, &d, &c};
    struct node *root = turn_right(&e);
    pre(root);
    printf("| ");
    in_order(root);
    printf("\n");
    return 0;
}"""

FIX_CASE = r"""#include <stdio.h>

struct node { int key; int ht; struct node *lc, *rc; };

struct node pool[8];
int used = 0;

int ht(struct node *t)
{
    return t == NULL ? -1 : t->ht;
}

void fix_ht(struct node *t)
{
    int left = ht(t->lc), right = ht(t->rc);
    t->ht = 1 + (left > right ? left : right);
}

int tilt(struct node *t)
{
    return ht(t->lc) - ht(t->rc);
}

struct node *turn_right(struct node *top)
{
    struct node *up = top->lc;
    top->lc = up->rc;
    up->rc = top;
    fix_ht(top);
    fix_ht(up);
    return up;
}

struct node *turn_left(struct node *top)
{
    struct node *up = top->rc;
    top->rc = up->lc;
    up->lc = top;
    fix_ht(top);
    fix_ht(up);
    return up;
}

struct node *add(struct node *t, int key)
{
    if (t == NULL) {
        pool[used] = (struct node){key, 0, NULL, NULL};
        return &pool[used++];
    }
    if (key < t->key)
        t->lc = add(t->lc, key);
    else
        t->rc = add(t->rc, key);
    fix_ht(t);
    if (tilt(t) > 1) {
        if (tilt(t->lc) > 0)
            t->lc = turn_left(t->lc);
        return turn_right(t);
    }
    if (tilt(t) < -1) {
        if (tilt(t->rc) > 0)
            t->rc = turn_right(t->rc);
        return turn_left(t);
    }
    return t;
}

void pre(struct node *here)
{
    if (here == NULL)
        return;
    printf("%d ", here->key);
    pre(here->lc);
    pre(here->rc);
}

int main(void)
{
    int keys[] = {64, 38, 50, 71};
    struct node *root = NULL;
    for (int turn = 0; turn < 4; turn++)
        root = add(root, keys[turn]);
    pre(root);
    printf("\n");
    return 0;
}"""


def harness(funcs: str, body: str) -> str:
    return ("#include <stdio.h>\n\n" + (funcs.strip("\n") + "\n\n" if funcs else "") + "{a}\n\nint main(void) {\n"
            + ind(body) + "    return 0;\n}\n")


HT_KIT = NODE + r"""

int ht(struct node *t) {
    return t == NULL ? -1 : t->ht;
}

void fix_ht(struct node *t) {
    int left = ht(t->lc), right = ht(t->rc);
    t->ht = 1 + (left > right ? left : right);
}

void show(struct node *here) {
    if (here == NULL)
        return;
    printf("%d/%d ", here->key, here->ht);
    show(here->lc);
    show(here->rc);
}
"""

PLAIN_KIT = r"""
struct node { int key; struct node *lc, *rc; };
"""

DEL_KIT = KIT + r"""
struct node *avl_del(struct node *t, int key) {
    if (t == NULL)
        return NULL;
    if (key < t->key)
        t->lc = avl_del(t->lc, key);
    else if (key > t->key)
        t->rc = avl_del(t->rc, key);
    else {
        if (t->lc == NULL)
            return t->rc;
        if (t->rc == NULL)
            return t->lc;
        struct node *heir = t->rc;
        while (heir->lc != NULL)
            heir = heir->lc;
        t->key = heir->key;
        t->rc = avl_del(t->rc, heir->key);
    }
    return rebalance(t);
}
"""

OUT_DEL = r"""#include <stdio.h>

struct node { int key; int ht; struct node *lc, *rc; };

struct node pool[8];
int used = 0;

int ht(struct node *t)
{
    return t == NULL ? -1 : t->ht;
}

void fix_ht(struct node *t)
{
    int left = ht(t->lc), right = ht(t->rc);
    t->ht = 1 + (left > right ? left : right);
}

int tilt(struct node *t)
{
    return ht(t->lc) - ht(t->rc);
}

struct node *turn_right(struct node *top)
{
    struct node *up = top->lc;
    top->lc = up->rc;
    up->rc = top;
    fix_ht(top);
    fix_ht(up);
    return up;
}

struct node *turn_left(struct node *top)
{
    struct node *up = top->rc;
    top->rc = up->lc;
    up->lc = top;
    fix_ht(top);
    fix_ht(up);
    return up;
}

struct node *rebalance(struct node *t)
{
    fix_ht(t);
    if (tilt(t) > 1) {
        if (tilt(t->lc) < 0)
            t->lc = turn_left(t->lc);
        return turn_right(t);
    }
    if (tilt(t) < -1) {
        if (tilt(t->rc) > 0)
            t->rc = turn_right(t->rc);
        return turn_left(t);
    }
    return t;
}

struct node *add(struct node *t, int key)
{
    if (t == NULL) {
        pool[used] = (struct node){key, 0, NULL, NULL};
        return &pool[used++];
    }
    if (key < t->key)
        t->lc = add(t->lc, key);
    else
        t->rc = add(t->rc, key);
    return rebalance(t);
}

struct node *del(struct node *t, int key)
{
    if (t == NULL)
        return NULL;
    if (key < t->key)
        t->lc = del(t->lc, key);
    else if (key > t->key)
        t->rc = del(t->rc, key);
    else {
        if (t->lc == NULL)
            return t->rc;
        if (t->rc == NULL)
            return t->lc;
        struct node *next = t->rc;
        while (next->lc != NULL)
            next = next->lc;
        t->key = next->key;
        t->rc = del(t->rc, next->key);
    }
    return rebalance(t);
}

void show(struct node *here)
{
    if (here == NULL)
        return;
    printf("%d/%d ", here->key, here->ht);
    show(here->lc);
    show(here->rc);
}

int main(void)
{
    int keys[] = {71, 30, 16, 20, 86, 78, 61};
    struct node *root = NULL;
    for (int turn = 0; turn < 7; turn++)
        root = add(root, keys[turn]);
    root = del(root, 16);
    show(root);
    printf("\n");
    root = del(root, 71);
    show(root);
    printf("\n");
    return 0;
}"""

ITEMS = [
    # ---- mcq ------------------------------------------------------------------------
    dict(id="r13.tilt-root", see="r13.factor", t="mcq",
         q="The keys <code>52 33 74 21 41 12</code> are inserted, in that order, into a plain BST with no rebalancing. "
           "The balance factor of a node is the height of its left subtree minus the height of its right subtree. "
           "What is the balance factor of the root?",
         opts=["2", "1", "3", "−2"], a=0,
         proof=dict(code=prog(KIT, build("52, 33, 74, 21, 41, 12", 6, "bst_add") + 'printf("%d\\n", tilt(root));'),
                    stdout="2")),
    dict(id="r13.sorted-five", see="r13.insert", t="mcq",
         q="The keys <code>13 26 39 52 65</code> are inserted, in that order, into an empty AVL tree. "
           "What is the tree in pre-order?",
         opts=["26 13 52 39 65", "39 26 13 52 65", "26 13 39 52 65", "52 26 13 39 65"], a=0,
         proof=dict(code=prog(KIT, build("13, 26, 39, 52, 65", 5) + 'pre(root);\nprintf("\\n");'),
                    stdout="26 13 52 39 65")),
    dict(id="r13.zigzag", see="r13.double", t="mcq",
         q="The keys <code>50 20 35</code> are inserted, in that order, into an empty AVL tree. "
           "What does the insertion of 35 do?",
         opts=["A left rotation at 20, then a right rotation at 50; 35 becomes the root",
               "One right rotation at 50; 20 becomes the root",
               "One left rotation at 20; 50 stays the root",
               "Nothing: the tree stays 50, with 20 on its left and 35 right of 20"], a=0,
         proof=dict(code=prog(KIT, build("50, 20, 35", 3) + 'pre(root);\nprintf("| %d\\n", turns);'),
                    stdout="35 20 50 | 2")),
    dict(id="r13.fewest-four", see="r13.height", t="mcq",
         q="Height counts edges, so a single node has height 0. What is the <b>fewest</b> nodes an AVL tree of height 4 can have?",
         opts=["12", "9", "16", "31"], a=0,
         proof=dict(code=prog(FEWEST, 'printf("%d %d\\n", fewest(3), fewest(4));'), stdout="7 12")),

    # ---- multi ----------------------------------------------------------------------
    dict(id="r13.avl-claims", see="r13.insert", t="multi",
         q="Which statements about AVL trees are true? Choose all that apply.",
         opts=["An AVL tree is a binary search tree, so an in-order walk prints its keys in increasing order",
               "Inserting 1 to 15 in increasing order into an empty AVL tree gives a tree of height 14",
               "One insertion can need a rotation at every level from the new leaf up to the root",
               "A node whose balance factor is 0 has two children",
               "After every insertion, every node has a balance factor of −1, 0 or 1"],
         a=[0, 4],
         proofs=[
             dict(code=prog(KIT, build("61, 18, 92, 7, 33, 75, 40, 26, 88, 3", 10) + 'in_order(root);\nprintf("\\n");'),
                  stdout="3 7 18 26 33 40 61 75 88 92"),
             dict(code=prog(KIT, "struct node *root = NULL;\nfor (int key = 1; key <= 15; key++)\n    root = avl_add(root, key);\n"
                            + 'printf("%d\\n", root->ht);'), stdout="3"),
             dict(code=prog(KIT, "struct node *root = NULL;\nint most = 0, key = 7;\nfor (int turn = 0; turn < 70; turn++) {\n"
                            "    fixes = 0;\n    key = (key * 53 + 17) % 997;\n    root = avl_add(root, key);\n"
                            "    if (fixes > most)\n        most = fixes;\n}\n" + 'printf("%d %d\\n", most, used);'),
                  stdout="1 70"),
             dict(code=prog(KIT, "struct node *root = avl_add(NULL, 42);\n"
                            + 'printf("%d %d\\n", tilt(root), (root->lc != NULL) + (root->rc != NULL));'), stdout="0 0"),
             dict(code=prog(KIT, "struct node *root = NULL;\nint key = 5, level = 1;\nfor (int turn = 0; turn < 70; turn++) {\n"
                            "    key = (key * 29 + 3) % 97;\n    root = avl_add(root, key);\n    level = level && all_level(root);\n}\n"
                            + 'printf("%d\\n", level);'), stdout="1"),
         ]),
    dict(id="r13.rotate-claims", see="r13.rotate", t="multi",
         q="<code>turn_right(top)</code> lifts <code>up = top->lc</code> into top's place. Which statements are true? "
           "Choose all that apply.",
         opts=["After the rotation, <code>up</code> is the root of the subtree",
               "The old right subtree of <code>up</code> becomes the left subtree of <code>top</code>",
               "The rotation changes the order of the subtree's keys in an in-order walk",
               "The height of <code>top</code> must be worked out before the height of <code>up</code>",
               "The right subtree of <code>top</code> stays as it was"],
         a=[0, 1, 3, 4],
         proofs=[
             dict(code=prog(KIT, build("40, 20, 50, 10, 30", 5) + 'struct node *up = root->lc;\nroot = turn_right(root);\n'
                            + 'printf("%d\\n", root == up);'), stdout="1"),
             dict(code=prog(KIT, build("40, 20, 50, 10, 30", 5) + 'struct node *inner = root->lc->rc;\nstruct node *top = root;\n'
                            + 'root = turn_right(root);\nprintf("%d %d\\n", inner->key, top->lc->key);'), stdout="30 30"),
             dict(code=prog(KIT, build("40, 20, 50, 10, 30", 5) + 'in_order(root);\nprintf("| ");\nroot = turn_right(root);\n'
                            + 'in_order(root);\nprintf("\\n");'), stdout="10 20 30 40 50 | 10 20 30 40 50"),
             dict(code=prog(KIT, build("40, 20, 50, 10, 30", 5) + 'struct node *top = root, *up = root->lc;\n'
                            "top->lc = up->rc;\nup->rc = top;\nfix_ht(up);\nfix_ht(top);\n"
                            + 'printf("%d ", up->ht);\nfix_ht(up);\nprintf("%d\\n", up->ht);'), stdout="3 2"),
             dict(code=prog(KIT, build("40, 20, 50, 10, 30", 5) + 'struct node *before = root->rc;\nstruct node *top = root;\n'
                            + 'root = turn_right(root);\nprintf("%d\\n", top->rc == before);'), stdout="1"),
         ]),
    dict(id="r13.height-claims", see="r13.height", t="multi",
         q="Height counts edges, so a single node has height 0. Which statements about AVL trees are true? "
           "Choose all that apply.",
         opts=["An AVL tree with 12 nodes can have height 4",
               "An AVL tree of height 5 has at least 20 nodes",
               "An AVL tree with 7 nodes cannot have height 4",
               "A perfect binary tree, every level full, is an AVL tree",
               "An AVL tree with n nodes can have a height above log₂ n"],
         a=[0, 1, 2, 3, 4],
         proofs=[
             dict(code=prog(FEWEST, 'printf("%d\\n", fewest(4));'), stdout="12"),
             dict(code=prog(FEWEST, 'printf("%d\\n", fewest(5));'), stdout="20"),
             dict(code=prog(FEWEST, 'printf("%d\\n", fewest(4));'), stdout="12"),
             dict(code=prog(KIT, build("43, 21, 65, 12, 32, 54, 76", 7, "bst_add") + 'printf("%d %d\\n", root->ht, all_level(root));'),
                  stdout="2 1"),
             dict(code=prog("#include <math.h>\n" + FEWEST, 'printf("%d %.2f\\n", 4, log2(fewest(4)));'), stdout="4 3.58"),
         ]),

    # ---- out ------------------------------------------------------------------------
    dict(id="r13.left-turn", see="r13.rotate", t="out",
         q="What does this print? Each node prints as <code>key/height</code>, in pre-order.",
         code=LEFT_TURN, a="36/2 9/1 4/0 23/0 47/0"),
    dict(id="r13.tilts", see="r13.factor", t="out",
         q="This is a plain BST, with no rebalancing. Each node prints as <code>key:balance factor</code>, in pre-order. "
           "What does it print?",
         code=TILTS, a="58:1 31:1 19:-1 26:0 44:0 77:-1 90:0"),
    dict(id="r13.no-member", see="r13.rotate", t="out", code=NO_MEMBER, a="", fails="compile",
         line=ln(NO_MEMBER, "top->right")),
    dict(id="r13.null-turn", see="r13.which", t="out", code=NULL_TURN, a="root 52\nright 67\n", fails="runtime",
         line=ln(NULL_TURN, "top->lc = up->rc;")),

    # ---- fixline --------------------------------------------------------------------
    dict(id="r13.fix-turn", see="r13.rotate", t="fixline",
         q="<code>turn_right</code> should lift 24 above 53 and keep every key. The program should print "
           "<code>24 18 53 29 71 | 18 24 29 53 71</code>. It loses 29. One line is wrong.",
         code=FIX_TURN, bad=ln(FIX_TURN, "top->lc = up->lc;"), fix="top->lc = up->rc;",
         expect="24 18 53 29 71 | 18 24 29 53 71", broken=dict(stdout="24 18 53 18 71 | 18 24 18 53 71")),
    dict(id="r13.fix-case", see="r13.which", t="fixline",
         q="<code>add</code> is an AVL insert. The keys <code>64 38 50 71</code> should give the tree "
           "<code>50 38 64 71</code> in pre-order. It gives another. One line is wrong.",
         code=FIX_CASE, bad=ln(FIX_CASE, "if (tilt(t->lc) > 0)"), fix="if (tilt(t->lc) < 0)",
         alt=["if (tilt(t->lc) == -1)", "if (tilt(t->lc) <= -1)"],
         expect="50 38 64 71", broken=dict(stdout="64 38 50 71")),

    # ---- code -----------------------------------------------------------------------
    dict(id="r13.code-turn-left", see="r13.rotate", t="code",
         q="Write <code>struct node *turn_left(struct node *top)</code>: lift top's right child into top's place, give top "
           "the lifted node's old left subtree as its right subtree, update the stored heights with <code>fix_ht</code> "
           "(lower node first), and return the new root of the subtree.",
         a="struct node *turn_left(struct node *top)\n{\n    struct node *up = top->rc;\n    top->rc = up->lc;\n"
           "    up->lc = top;\n    fix_ht(top);\n    fix_ht(up);\n    return up;\n}",
         test=harness(HT_KIT, r"""struct node a = {2, 0, NULL, NULL}, b = {27, 0, NULL, NULL}, c = {45, 0, NULL, NULL};
struct node d = {38, 1, &b, &c};
struct node e = {5, 2, &a, &d};
struct node *root = turn_left(&e);
show(root);
printf("\n");
struct node f = {70, 0, NULL, NULL};
struct node g = {60, 1, NULL, &f};
struct node h = {50, 2, NULL, &g};
root = turn_left(&h);
show(root);
printf("\n");"""),
         expect="38/2 5/1 2/0 27/0 45/0\n60/1 50/0 70/0"),
    dict(id="r13.code-avl-height", see="r13.factor", t="code",
         q="Write <code>int avl_height(struct node *t)</code>. Work the heights out from the tree, not from a stored field. "
           "Return the height of <code>t</code> (−1 for an empty tree, 0 for a single node) if every node of <code>t</code> "
           "has a balance factor of −1, 0 or 1, and −2 if any node does not.",
         a="int avl_height(struct node *t)\n{\n    if (t == NULL)\n        return -1;\n"
           "    int l_ht = avl_height(t->lc), r_ht = avl_height(t->rc);\n"
           "    if (l_ht == -2 || r_ht == -2 || l_ht - r_ht > 1 || r_ht - l_ht > 1)\n        return -2;\n"
           "    return 1 + (l_ht > r_ht ? l_ht : r_ht);\n}",
         test=harness(PLAIN_KIT, r"""struct node a = {3, NULL, NULL}, b = {9, NULL, NULL}, c = {15, NULL, NULL};
struct node d = {6, &a, &b};
struct node e = {12, &d, &c};
struct node f = {22, NULL, NULL};
struct node g = {18, NULL, &f};
struct node h = {16, NULL, &g};
struct node k = {30, NULL, NULL};
struct node m = {25, &h, &k};
struct node w = {1, NULL, NULL};
struct node x = {2, &w, NULL};
struct node q = {8, &x, NULL};
struct node y = {50, &h, &e};
printf("%d %d %d %d %d\n", avl_height(NULL), avl_height(&a), avl_height(&e), avl_height(&g), avl_height(&h));
printf("%d %d %d\n", avl_height(&m), avl_height(&q), avl_height(&y));"""),
         expect="-1 0 2 1 -2\n-2 -2 -2"),
    dict(id="r13.code-fewest", see="r13.height", t="code",
         q="Write <code>int fewest(int h)</code>: the fewest nodes an AVL tree of height <code>h</code> can have. "
           "A single node has height 0, and the empty tree has height −1 and 0 nodes.",
         a="int fewest(int h)\n{\n    if (h < 0)\n        return 0;\n    if (h == 0)\n        return 1;\n"
           "    return 1 + fewest(h - 1) + fewest(h - 2);\n}",
         test=harness("", r"""for (int level = -1; level <= 9; level++)
    printf("%d ", fewest(level));
printf("\n");"""),
         expect="0 1 2 4 7 12 20 33 54 88 143"),
    dict(id="r13.code-is-tilted", see="r13.which", t="code",
         q="Write <code>int needs_fix(struct node *t)</code> for a node whose stored heights are up to date: "
           "return 1 if its balance factor is above 1 or below −1, else 0. An empty tree needs no fix. "
           "Use <code>ht</code>, which gives −1 for NULL.",
         a="int needs_fix(struct node *t)\n{\n    if (t == NULL)\n        return 0;\n"
           "    int lean = ht(t->lc) - ht(t->rc);\n    return lean > 1 || lean < -1;\n}",
         test=harness(HT_KIT, r"""struct node a = {4, 0, NULL, NULL}, b = {11, 1, &a, NULL};
struct node c = {19, 2, &b, NULL};
struct node d = {30, 0, NULL, NULL};
struct node e = {25, 1, NULL, &d};
struct node f = {21, 2, NULL, &e};
struct node g = {8, 1, &a, &d};
struct node k = {13, 0, NULL, NULL};
struct node m = {16, 1, NULL, &k};
printf("%d %d %d %d %d %d\n", needs_fix(NULL), needs_fix(&a), needs_fix(&b), needs_fix(&c), needs_fix(&f), needs_fix(&g));
printf("%d\n", needs_fix(&m));"""),
         expect="0 0 0 1 1 0\n0"),

    # ---- deletion: added after the first release, appended so no shipped card moves ----
    dict(id="r13.del-flat", see="r13.delete", t="mcq",
         q="The keys <code>86 96 53 18 49</code> are inserted, in that order, into an empty AVL tree. Then 86, the root, is "
           "deleted: the smallest key of its right subtree, 96, takes its place, and the tree is repaired. "
           "What is the tree in pre-order?",
         opts=["49 18 96 53", "53 49 18 96", "96 49 18 53", "18 49 53 96"], a=0,
         proof=dict(code=prog(DEL_KIT, build("86, 96, 53, 18, 49", 5) + 'turns = 0;\nroot = avl_del(root, 86);\n'
                              + 'pre(root);\nprintf("| %d\\n", turns);'),
                    stdout="49 18 96 53 | 1")),
    dict(id="r13.del-claims", see="r13.delete", t="multi",
         q="Which statements about deleting a key from an AVL tree are true? The tree is repaired on the way back up, "
           "as after an insertion. Choose all that apply.",
         opts=["Deleting a leaf can make some node's balance factor +2 or −2",
               "A node with factor +2 whose left child has factor 0 is repaired by one right rotation",
               "One delete never needs more than one rotation, so it is repaired at one level at most",
               "After the repair, the subtree always has the height it had before the delete",
               "After every delete and repair, every node has a balance factor of −1, 0 or 1"],
         a=[0, 1, 4],
         proofs=[
             dict(code=prog(DEL_KIT, build("47, 70, 61, 28, 24, 58, 78", 7) + 'fixes = 0;\nroot = avl_del(root, 24);\n'
                            + 'printf("%d\\n", fixes);'), stdout="1"),
             dict(code=prog(DEL_KIT, build("86, 96, 53, 18, 49", 5) + 'turns = 0;\nroot = avl_del(root, 86);\n'
                            + 'printf("%d %d %d\\n", turns, root->key, all_level(root));'), stdout="1 49 1"),
             dict(code=prog(DEL_KIT, build("28, 19, 37, 13, 25, 34, 40, 10, 16, 22, 31, 7", 12, "bst_add")
                            + 'fixes = 0;\nroot = avl_del(root, 40);\nprintf("%d %d\\n", fixes, turns);'), stdout="2 2"),
             dict(code=prog(DEL_KIT, build("47, 70, 61, 28, 24, 58, 78", 7) + 'int before = root->ht;\nroot = avl_del(root, 47);\n'
                            + 'printf("%d %d\\n", before, root->ht);'), stdout="3 2"),
             dict(code=prog(DEL_KIT, "struct node *root = NULL;\nint key = 11, level = 1;\nfor (int turn = 0; turn < 60; turn++) {\n"
                            "    key = (key * 31 + 7) % 89;\n    root = avl_add(root, key);\n}\n"
                            "key = 3;\nfor (int turn = 0; turn < 60; turn++) {\n    key = (key * 37 + 5) % 89;\n"
                            "    root = avl_del(root, key);\n    level = level && all_level(root);\n}\n"
                            + 'printf("%d\\n", level);'), stdout="1"),
         ]),
    dict(id="r13.del-trace", see="r13.delete", t="out",
         q="<code>del</code> removes a key with the BST rule (a node with two children takes the smallest key of its right "
           "subtree) and then repairs each node on the way back up. Each node prints as <code>key/height</code>, in pre-order. "
           "What does this print?",
         code=OUT_DEL, a="71/2 30/1 20/0 61/0 78/1 86/0\n78/2 30/1 20/0 61/0 86/0"),
    dict(id="r13.code-chop-min", see="r13.delete", t="code",
         q="Write <code>struct node *chop_min(struct node *t)</code>: remove the smallest key of an AVL tree whose stored "
           "heights are up to date, repair each node on the way back up with <code>rebalance</code> (it recomputes the node's "
           "height and turns it if needed), and return the new root of the subtree. An empty tree gives NULL.",
         a="struct node *chop_min(struct node *t)\n{\n    if (t == NULL)\n        return NULL;\n    if (t->lc == NULL)\n"
           "        return t->rc;\n    t->lc = chop_min(t->lc);\n    return rebalance(t);\n}",
         test=harness(KIT, r"""int keys[] = {47, 70, 61, 28, 24, 58, 78};
struct node *root = NULL;
for (int turn = 0; turn < 7; turn++)
    root = avl_add(root, keys[turn]);
for (int turn = 0; turn < 4; turn++) {
    root = chop_min(root);
    pre(root);
    printf("| %d\n", all_level(root));
}
printf("%d\n", chop_min(NULL) == NULL);"""),
         expect="61 47 28 58 70 78 | 1\n61 47 58 70 78 | 1\n61 58 70 78 | 1\n70 61 78 | 1\n1"),
]
