"""
ROUND 12 · DS DRILL · hashing (CSD102 Lec 17)
The hash function and the slot, collisions, separate chaining, the load factor,
open addressing (linear, quadratic and double probing), deletion with a tombstone,
and which scheme to pick.

  · ITEMS    22 cards: 4 mcq, 4 multi, 7 out (1 compile error, 2 run-time errors),
             3 fixline, 4 code; item schema as PLAN-ds-drill.md B1 settles it

Written fresh on the lecture's ideas and the exam's shapes (a slot under linear
probing, chaining statistics, a set of probing statements), never copied from them
(PLAN-ds-drill.md A3). Conventions follow the audit (CSD102/digest/lectures-audit.md):
chaining inserts at the front of the chain and a card says so, because the slides'
own worked tables append; the home slot is `key % M`; a tombstone is -2 and EMPTY is
-1. Nothing here says which hash map a real language ships: the slides' claims about
Java and Python are unchecked and left out. AVL bins are named on one slide and never
taught (PLAN-ds-drill.md A1), so no card asks about them.

Programs carry no comments: build/drill_ds.py's copy check reads comment words. The
keys were picked from numbers the course text never lines up three in a row.
"""

from __future__ import annotations


def ln(code: str, needle: str, nth: int = 1) -> int:
    """The 1-based number of the nth line holding needle: a card's line numbers are
    counted by the program, so a miscount cannot ship."""
    return [i for i, l in enumerate(code.split("\n"), 1) if needle in l][nth - 1]


def ind(text: str) -> str:
    return "".join(("    " + l if l else l) + "\n" for l in text.strip("\n").split("\n"))


def prog(funcs: str, body: str) -> str:
    """A proof program: some helpers and a main that builds a table and prints."""
    return "#include <stdio.h>\n\n" + funcs.strip("\n") + "\n\nint main(void) {\n" + ind(body) + "    return 0;\n}\n"


# ---- the shared kits --------------------------------------------------------------------

OPEN = r"""
#define EMPTY (-1)
#define TOMB (-2)

int put_lin(int cells[], int m, int key) {
    int at = key % m;
    for (int tried = 0; tried < m; tried++) {
        if (cells[at] == EMPTY || cells[at] == TOMB) {
            cells[at] = key;
            return at;
        }
        at = (at + 1) % m;
    }
    return -1;
}

int put_quad(int cells[], int m, int key) {
    for (int probe = 0; probe < m; probe++) {
        int at = (key % m + probe * probe) % m;
        if (cells[at] == EMPTY || cells[at] == TOMB) {
            cells[at] = key;
            return at;
        }
    }
    return -1;
}

int put_dbl(int cells[], int m, int r, int key) {
    int step = r - key % r;
    for (int probe = 0; probe < m; probe++) {
        int at = (key % m + probe * step) % m;
        if (cells[at] == EMPTY || cells[at] == TOMB) {
            cells[at] = key;
            return at;
        }
    }
    return -1;
}

int find_lin(int cells[], int m, int key) {
    int at = key % m;
    for (int tried = 0; tried < m; tried++) {
        if (cells[at] == EMPTY)
            return -1;
        if (cells[at] == key)
            return at;
        at = (at + 1) % m;
    }
    return -1;
}
"""
CHAIN = r"""
struct entry { int key; struct entry *next; };

struct entry pool[32];
int used = 0;
struct entry *table[16];

void put_front(int m, int key) {
    struct entry *e = &pool[used++];
    e->key = key;
    e->next = table[key % m];
    table[key % m] = e;
}

int chain_len(int slot) {
    int n = 0;
    for (struct entry *e = table[slot]; e != NULL; e = e->next)
        n++;
    return n;
}
"""


def fresh(m: int) -> str:
    return f"int cells[{m}];\nfor (int cell = 0; cell < {m}; cell++)\n    cells[cell] = EMPTY;\n"


def fill(m: int, keys: str, count: int, how: str = "put_lin(cells, {m}, keys[turn])") -> str:
    return (fresh(m) + f"int keys[] = {{{keys}}};\nfor (int turn = 0; turn < {count}; turn++)\n    "
            + how.format(m=m) + ";\n")


def chain_fill(m: int, keys: str, count: int) -> str:
    return f"int keys[] = {{{keys}}};\nfor (int turn = 0; turn < {count}; turn++)\n    put_front({m}, keys[turn]);\n"


# ---- cards that show a whole program ----------------------------------------------------

CHAIN_TRACE = r"""#include <stdio.h>

#define M 6

struct entry { int key; struct entry *next; };

struct entry pool[8];
struct entry *table[M];

int main(void)
{
    int keys[] = {67, 93, 88, 30, 89, 11, 77, 18};
    for (int item = 0; item < 8; item++) {
        struct entry *e = &pool[item];
        e->key = keys[item];
        e->next = table[keys[item] % M];
        table[keys[item] % M] = e;
    }
    for (int bin = 0; bin < M; bin++) {
        printf("%d:", bin);
        for (struct entry *e = table[bin]; e != NULL; e = e->next)
            printf(" %d", e->key);
        printf("\n");
    }
    return 0;
}"""

LINEAR_TRACE = r"""#include <stdio.h>

#define M 8

int main(void)
{
    int cells[M];
    int keys[] = {20, 68, 93, 45, 62, 80};
    for (int cell = 0; cell < M; cell++)
        cells[cell] = -1;
    for (int turn = 0; turn < 6; turn++) {
        int at = keys[turn] % M;
        while (cells[at] != -1)
            at = (at + 1) % M;
        cells[at] = keys[turn];
    }
    for (int cell = 0; cell < M; cell++) {
        if (cells[cell] == -1)
            printf("_ ");
        else
            printf("%d ", cells[cell]);
    }
    printf("\n");
    return 0;
}"""

DOUBLE_TRACE = r"""#include <stdio.h>

#define M 11

int main(void)
{
    int cells[M];
    int keys[] = {25, 27, 41, 22, 11, 17};
    for (int cell = 0; cell < M; cell++)
        cells[cell] = -1;
    for (int turn = 0; turn < 6; turn++) {
        int step = 7 - keys[turn] % 7;
        int at = keys[turn] % M;
        while (cells[at] != -1)
            at = (at + step) % M;
        cells[at] = keys[turn];
    }
    for (int cell = 0; cell < M; cell++)
        if (cells[cell] != -1)
            printf("%d:%d ", cell, cells[cell]);
    printf("\n");
    return 0;
}"""

QUAD_FAIL = r"""#include <stdio.h>

#define M 7

int put_quad(int cells[], int key)
{
    for (int probe = 0; probe < M; probe++) {
        int at = (key % M + probe * probe) % M;
        if (cells[at] == -1) {
            cells[at] = key;
            return at;
        }
    }
    return -1;
}

int main(void)
{
    int cells[M];
    int keys[] = {9, 15, 11, 14, 35};
    int free_cells = 0;
    for (int cell = 0; cell < M; cell++)
        cells[cell] = -1;
    for (int turn = 0; turn < 5; turn++)
        printf("%d -> %d\n", keys[turn], put_quad(cells, keys[turn]));
    for (int cell = 0; cell < M; cell++)
        if (cells[cell] == -1)
            free_cells++;
    printf("%d cells empty\n", free_cells);
    return 0;
}"""

PUT_COMPILE = r"""#include <stdio.h>

#define M 8

struct table { int cells[M]; int used; };

void put(struct table *t, int key)
{
    int at = key % M;
    while (t->cells[at] != 0)
        at = (at + 1) % M;
    t->cells[at] = key;
    t.used++;
}

int main(void)
{
    struct table small = {{0}, 0};
    put(&small, 27);
    put(&small, 35);
    printf("%d keys\n", small.used);
    return 0;
}"""

NULL_BUCKET = r"""#include <stdio.h>

#define M 5

struct entry { int key; struct entry *next; };

struct entry pool[6];
struct entry *table[M];

void put(int key, int at)
{
    pool[at].key = key;
    pool[at].next = table[key % M];
    table[key % M] = &pool[at];
}

int steps(int key)
{
    struct entry *at = table[key % M];
    int seen = 1;
    while (at->key != key) {
        at = at->next;
        seen++;
    }
    return seen;
}

int main(void)
{
    int keys[] = {32, 17, 42, 9};
    for (int item = 0; item < 4; item++)
        put(keys[item], item);
    printf("%d\n", steps(32));
    printf("%d\n", steps(17));
    printf("%d\n", steps(14));
    return 0;
}"""

EMPTY_TABLE = r"""#include <stdio.h>

struct table { int cells[8]; int size; };

int slot_of(struct table *t, int key)
{
    return key % t->size;
}

int main(void)
{
    struct table grown = {{0}, 8};
    struct table fresh = {{0}, 0};
    printf("%d\n", slot_of(&grown, 29));
    printf("%d\n", slot_of(&fresh, 29));
    return 0;
}"""

FIX_CHAIN = r"""#include <stdio.h>

#define M 4

struct entry { int key; struct entry *next; };

struct entry pool[8];
struct entry *table[M];

void put(int key, int at)
{
    struct entry *e = &pool[at];
    e->key = key;
    e->next = NULL;
    table[key % M] = e;
}

int main(void)
{
    int keys[] = {13, 22, 9, 30, 17, 6};
    for (int item = 0; item < 6; item++)
        put(keys[item], item);
    for (int bin = 0; bin < M; bin++) {
        printf("%d:", bin);
        for (struct entry *e = table[bin]; e != NULL; e = e->next)
            printf(" %d", e->key);
        printf("\n");
    }
    return 0;
}"""

FIX_WRAP = r"""#include <stdio.h>

#define M 7

int main(void)
{
    int cells[M];
    int keys[] = {20, 13, 27, 6};
    for (int cell = 0; cell < M; cell++)
        cells[cell] = -1;
    for (int turn = 0; turn < 4; turn++) {
        int at = keys[turn] % M;
        while (cells[at] != -1)
            at = (at + 1) % (M - 1);
        cells[at] = keys[turn];
    }
    for (int cell = 0; cell < M; cell++) {
        if (cells[cell] == -1)
            printf("_ ");
        else
            printf("%d ", cells[cell]);
    }
    printf("\n");
    return 0;
}"""

FIX_TOMB = r"""#include <stdio.h>

#define M 7
#define EMPTY (-1)
#define TOMB (-2)

int find(int cells[], int key)
{
    int at = key % M;
    for (int tried = 0; tried < M; tried++) {
        if (cells[at] == EMPTY)
            return -1;
        if (cells[at] == key)
            return at;
        at = (at + 1) % M;
    }
    return -1;
}

void drop(int cells[], int key)
{
    int at = find(cells, key);
    if (at != -1)
        cells[at] = EMPTY;
}

int main(void)
{
    int cells[M];
    int keys[] = {19, 26, 40};
    for (int cell = 0; cell < M; cell++)
        cells[cell] = EMPTY;
    for (int turn = 0; turn < 3; turn++) {
        int at = keys[turn] % M;
        while (cells[at] != EMPTY)
            at = (at + 1) % M;
        cells[at] = keys[turn];
    }
    drop(cells, 26);
    printf("%d %d\n", find(cells, 19), find(cells, 40));
    return 0;
}"""


def harness(funcs: str, body: str) -> str:
    return "#include <stdio.h>\n\n" + (funcs.strip("\n") + "\n\n" if funcs else "") + "{a}\n\nint main(void) {\n" + ind(body) + "    return 0;\n}\n"


ENTRY = "struct entry { int key; struct entry *next; };"

ITEMS = [
    # ---- mcq ------------------------------------------------------------------------
    dict(id="r12.string-pair", see="r12.func", t="mcq",
         q="A hash function gives a string the <b>sum of its character codes</b>, and the slot is that sum mod M. "
           "Which pair of strings gets the same slot for <b>every</b> table size M?",
         opts=["`tape` and `pate`", "`tape` and `Tape`", "`tape` and `tap`", "`tape` and `tapa`"], a=0,
         proof=dict(code=prog("""
int sum(const char *s) {
    int total = 0;
    for (; *s != '\\0'; s++)
        total += (unsigned char)*s;
    return total;
}
""", r"""const char *left[] = {"tape", "tape", "tape", "tape"};
const char *right[] = {"pate", "Tape", "tap", "tapa"};
for (int pair = 0; pair < 4; pair++)
    putchar('0' + (sum(left[pair]) == sum(right[pair])));
printf("\n");"""), stdout="1000")),
    dict(id="r12.slot-linear", see="r12.linear", t="mcq",
         q="A table has 11 cells, and the home of a key is <code>key % 11</code>. Linear probing steps to the next cell, "
           "and past cell 10 it wraps to cell 0. The keys <code>63 56 85 12 96 76</code> are inserted in that order. "
           "In which cell does 76 end up?",
         opts=["0", "10", "1", "2"], a=0,
         proof=dict(code=prog(OPEN, fill(11, "63, 56, 85, 12, 96, 76", 5)
                              + 'printf("%d\\n", put_lin(cells, 11, keys[5]));'), stdout="0")),
    dict(id="r12.chain-stats", see="r12.chain", t="mcq",
         q="A table has 7 buckets with separate chaining, and the bucket of a key is <code>key % 7</code>. "
           "The keys <code>77 91 129 119 79 85 95 44</code> are inserted. What are the length of the longest chain "
           "and the number of empty buckets?",
         opts=["longest chain 3, 2 empty buckets", "longest chain 3, 3 empty buckets",
               "longest chain 4, 2 empty buckets", "longest chain 2, 2 empty buckets"], a=0,
         proof=dict(code=prog(CHAIN, chain_fill(7, "77, 91, 129, 119, 79, 85, 95, 44", 8)
                              + 'int longest = 0, empty = 0;\nfor (int bin = 0; bin < 7; bin++) {\n    if (chain_len(bin) > longest)\n        longest = chain_len(bin);\n'
                              + '    if (chain_len(bin) == 0)\n        empty++;\n}\nprintf("%d %d\\n", longest, empty);'), stdout="3 2")),
    dict(id="r12.true-stmt", see="r12.choose", t="mcq",
         q="Which statement about hash tables is true?",
         opts=["Separate chaining can hold more keys than the table has buckets",
               "Open addressing keeps working when the load factor is above 1",
               "In linear probing a deleted key's cell can always be marked EMPTY",
               "Quadratic probing leaves no clustering at all"], a=0,
         proof=[dict(code=prog(CHAIN, chain_fill(4, "10, 21, 6, 33, 18, 47, 52, 9, 71", 9)
                               + 'int stored = 0;\nfor (int bin = 0; bin < 4; bin++)\n    stored += chain_len(bin);\nprintf("%d %d\\n", stored, 4);'),
                     stdout="9 4"),
                dict(code=prog(OPEN, fill(7, "19, 26, 40", 3)
                               + 'cells[6] = EMPTY;\nprintf("%d\\n", find_lin(cells, 7, 40));'), stdout="-1")]),

    # ---- multi ----------------------------------------------------------------------
    dict(id="r12.hash-basics", see="r12.why", t="multi",
         q="Which statements about hashing are true? Choose all that apply.",
         opts=["Two different keys can land in the same slot",
               "A table of 20 slots that holds 21 different keys has at least one slot with two keys in it",
               "A table with more slots than keys never has a collision",
               "A good hash function may give the same key two different slots on two lookups",
               "In C, `key % M` can be negative when key is negative and M is positive"],
         a=[0, 1, 4],
         proofs=[
             dict(code=prog("", 'printf("%d %d\\n", 7 % 4, 11 % 4);'), stdout="3 3"),
             dict(code=prog("", r"""int count[20] = {0};
int most = 0;
for (int key = 0; key <= 20; key++) {
    count[key % 20]++;
    if (count[key % 20] > most)
        most = count[key % 20];
}
printf("%d\n", most);"""), stdout="2"),
             dict(code=prog("", 'printf("%d %d\\n", 6 % 10, 26 % 10);'), stdout="6 6"),
             dict(code=prog("int slot_of(int key) {\n    return key * 7 % 11;\n}\n",
                            'printf("%d %d\\n", slot_of(47), slot_of(47));'), stdout="10 10"),
             dict(code=prog("", 'printf("%d %d\\n", -17 % 6, -18 % 6);'), stdout="-5 0"),
         ]),
    dict(id="r12.probe-claims", see="r12.open", t="multi",
         q="A table has 11 cells. The home of a key is <code>key % 11</code>. The keys <code>17 60 87 54 82</code> are inserted "
           "in that order into an empty table, with the probing scheme named in each statement. "
           "Which statements are true? Choose all that apply.",
         opts=["Under linear probing the occupied cells, in increasing order, are 0, 5, 6, 7 and 10",
               "Under quadratic probing, cell <code>(key % 11 + i²) % 11</code> on probe i, the key 82 is placed in cell 9",
               "Under double hashing with the step <code>5 − key % 5</code>, the key 82 is placed in cell 7",
               "Under linear probing, if the cell holding 87 is then marked EMPTY, a search for 54 reports that 54 is absent",
               "Under linear probing, a search for 82 examines cells 5, 6, 7 and 8, in that order"],
         a=[0, 1, 3],
         proofs=[
             dict(code=prog(OPEN, fill(11, "17, 60, 87, 54, 82", 5)
                            + 'for (int cell = 0; cell < 11; cell++)\n    if (cells[cell] != EMPTY)\n        printf("%d ", cell);\nprintf("\\n");'),
                  stdout="0 5 6 7 10"),
             dict(code=prog(OPEN, fresh(11) + "int keys[] = {17, 60, 87, 54, 82};\nint where = 0;\nfor (int turn = 0; turn < 5; turn++)\n    where = put_quad(cells, 11, keys[turn]);\n"
                            + 'printf("%d\\n", where);'), stdout="9"),
             dict(code=prog(OPEN, fresh(11) + "int keys[] = {17, 60, 87, 54, 82};\nint where = 0;\nfor (int turn = 0; turn < 5; turn++)\n    where = put_dbl(cells, 11, 5, keys[turn]);\n"
                            + 'printf("%d\\n", where);'), stdout="8"),
             dict(code=prog(OPEN, fill(11, "17, 60, 87, 54, 82", 5)
                            + 'cells[10] = EMPTY;\nprintf("%d\\n", find_lin(cells, 11, 54));'), stdout="-1"),
             dict(code=prog(OPEN, fill(11, "17, 60, 87, 54, 82", 5)
                            + 'int at = 82 % 11;\nwhile (cells[at] != 82) {\n    printf("%d ", at);\n    at = (at + 1) % 11;\n}\nprintf("%d\\n", at);'),
                  stdout="5 6 7"),
         ]),
    dict(id="r12.chain-claims", see="r12.load", t="multi",
         q="Which statements about separate chaining, with each key inserted at the front of its bucket's list, are true? "
           "Choose all that apply.",
         opts=["Inserting a key at the front of its bucket does not depend on how long that bucket's list is",
               "A search for a key that is absent compares it with the keys of one bucket only",
               "After the number of buckets is doubled, every key must have its bucket worked out again",
               "With n keys in M buckets, the longest chain is always about n / M",
               "A load factor above 1 means some bucket holds two or more keys"],
         a=[0, 1, 2, 4],
         proofs=[
             dict(code=prog(CHAIN, chain_fill(3, "8, 17, 26, 44, 53", 5)
                            + 'put_front(3, 71);\nprintf("%d %d\\n", table[2]->key, table[2]->next->key);'), stdout="71 53"),
             dict(code=prog(CHAIN, chain_fill(4, "4, 9, 12, 21, 8, 16, 13, 24", 8)
                            + 'int absent = 20, compared = 0;\nfor (struct entry *e = table[absent % 4]; e != NULL; e = e->next)\n    compared++;\n'
                            + 'printf("%d %d\\n", compared, used);'), stdout="5 8"),
             dict(code=prog("", 'printf("%d %d %d %d\\n", 17 % 5, 17 % 10, 33 % 5, 33 % 10);'), stdout="2 7 3 3"),
             dict(code=prog(CHAIN, chain_fill(3, "21, 36, 51, 66, 81, 96", 6)
                            + 'printf("%d %d\\n", 6 / 3, chain_len(0));'), stdout="2 6"),
             dict(code=prog(CHAIN, chain_fill(3, "11, 24, 38, 40, 59, 62", 6)
                            + 'int stored = 0, longest = 0;\nfor (int bin = 0; bin < 3; bin++) {\n    stored += chain_len(bin);\n    if (chain_len(bin) > longest)\n        longest = chain_len(bin);\n}\nprintf("%d %.2f %d\\n", stored, (double)stored / 3, longest);'),
                  stdout="6 2.00 4"),
         ]),
    dict(id="r12.delete-claims", see="r12.delete", t="multi",
         q="A table has 7 cells, linear probing, and the home of a key is <code>key % 7</code>. The keys <code>19 26 40 12</code> are "
           "inserted in that order, then 26 is deleted. Which statements are true? Choose all that apply.",
         opts=["If the cell of 26 is marked EMPTY, a search for 40 reports that 40 is absent",
               "If the cell of 26 is marked as a tombstone, a search for 40 also reports that 40 is absent",
               "A search for 40 stops at a tombstone, as it does at an EMPTY cell",
               "After the tombstone is placed, inserting 54 (home cell 5) must skip the cell of the tombstone"],
         a=[0],
         proofs=[
             dict(code=prog(OPEN, fill(7, "19, 26, 40, 12", 4) + 'cells[6] = EMPTY;\nprintf("%d\\n", find_lin(cells, 7, 40));'), stdout="-1"),
             dict(code=prog(OPEN, fill(7, "19, 26, 40, 12", 4) + 'cells[6] = TOMB;\nprintf("%d\\n", find_lin(cells, 7, 40));'), stdout="0"),
             dict(code=prog(OPEN, fill(7, "19, 26, 40, 12", 4) + 'cells[6] = TOMB;\nint at = 40 % 7;\nwhile (cells[at] != 40) {\n    printf("%d ", at);\n    at = (at + 1) % 7;\n}\nprintf("%d\\n", at);'),
                  stdout="5 6 0"),
             dict(code=prog(OPEN, fill(7, "19, 26, 40, 12", 4) + 'cells[6] = TOMB;\nprintf("%d\\n", put_lin(cells, 7, 54));'), stdout="6"),
         ]),

    # ---- out ------------------------------------------------------------------------
    dict(id="r12.chain-trace", see="r12.chain", t="out",
         q="Each key is put at the <b>front</b> of its bucket's list. What does this print?",
         code=CHAIN_TRACE, a="0: 18 30\n1: 67\n2:\n3: 93\n4: 88\n5: 77 11 89"),
    dict(id="r12.linear-trace", see="r12.linear", t="out",
         q="What does this print? An empty cell prints as <code>_</code>.",
         code=LINEAR_TRACE, a="62 80 _ _ 20 68 93 45"),
    dict(id="r12.double-trace", see="r12.double", t="out",
         q="What does this print? Each cell that holds a key prints as <code>cell:key</code>.",
         code=DOUBLE_TRACE, a="0:22 3:25 5:27 6:11 8:41 10:17"),
    dict(id="r12.quad-fail", see="r12.quad", t="out",
         q="What does this print? <code>put_quad</code> gives up after M probes.",
         code=QUAD_FAIL, a="9 -> 2\n15 -> 1\n11 -> 4\n14 -> 0\n35 -> -1\n3 cells empty"),
    dict(id="r12.table-arrow", see="r12.open", t="out", code=PUT_COMPILE, a="", fails="compile",
         line=ln(PUT_COMPILE, "t.used++")),
    dict(id="r12.null-bucket", see="r12.chain", t="out", code=NULL_BUCKET, a="3\n2\n", fails="runtime",
         line=ln(NULL_BUCKET, "while (at->key != key)")),
    dict(id="r12.empty-table", see="r12.func", t="out", code=EMPTY_TABLE, a="5\n", fails="runtime",
         line=ln(EMPTY_TABLE, "return key % t->size;")),

    # ---- fixline --------------------------------------------------------------------
    dict(id="r12.fix-chain-front", see="r12.chain", t="fixline",
         q="<code>put</code> links a key at the front of its bucket. All six keys should stay in their lists. The program prints "
           "one key per bucket, not three, and it loses the rest. One line is wrong.",
         code=FIX_CHAIN, bad=ln(FIX_CHAIN, "e->next = NULL;"), fix="e->next = table[key % M];",
         expect="0:\n1: 17 9 13\n2: 6 30 22\n3:", broken=dict(stdout="0:\n1: 17\n2: 6\n3:")),
    dict(id="r12.fix-probe-wrap", see="r12.linear", t="fixline",
         q="Linear probing steps to the next cell and wraps past cell 6 to cell 0. The program should print "
           "<code>13 27 6 _ _ _ 20</code>. It prints <code>_ 13 27 6 _ _ 20</code>. One line is wrong.",
         code=FIX_WRAP, bad=ln(FIX_WRAP, "% (M - 1)"), fix="at = (at + 1) % M;",
         expect="13 27 6 _ _ _ 20", broken=dict(stdout="_ 13 27 6 _ _ 20")),
    dict(id="r12.fix-tombstone", see="r12.delete", t="fixline",
         q="<code>drop</code> deletes a key. Deleting 26 must not hide 40, which was placed after it. The program should "
           "print <code>5 0</code>. It prints <code>5 -1</code>. One line is wrong.",
         code=FIX_TOMB, bad=ln(FIX_TOMB, "cells[at] = EMPTY;"), fix="cells[at] = TOMB;",
         expect="5 0", broken=dict(stdout="5 -1")),

    # ---- code -----------------------------------------------------------------------
    dict(id="r12.code-slot-of", see="r12.func", t="code",
         q="Write <code>unsigned slot_of(const char *word, unsigned m)</code>: start a running value at 0; for each character, "
           "multiply the running value by 31 and add the character's code (as <code>unsigned char</code>); "
           "return the running value mod <code>m</code>.",
         a="unsigned slot_of(const char *word, unsigned m)\n{\n    unsigned acc = 0;\n    for (; *word != '\\0'; word++)\n"
           "        acc = acc * 31 + (unsigned char)*word;\n    return acc % m;\n}",
         test=harness("", r"""const char *w[] = {"tape", "pate", "x", "ordered"};
for (int word = 0; word < 4; word++)
    printf("%u ", slot_of(w[word], 11));
printf("\n");"""),
         expect="8 10 10 0"),
    dict(id="r12.code-put-front", see="r12.chain", t="code",
         q="Write <code>void put_front(struct entry *table[], int m, struct entry *e)</code>: link the node <code>e</code> at the "
           "front of the list in bucket <code>e->key % m</code>. Allocate nothing.",
         a="void put_front(struct entry *table[], int m, struct entry *e)\n{\n    e->next = table[e->key % m];\n    table[e->key % m] = e;\n}",
         test=harness(ENTRY, r"""int vals[] = {26, 13, 45, 8, 31, 22};
struct entry pool[6];
struct entry *table[5] = {NULL};
for (int item = 0; item < 6; item++) {
    pool[item].key = vals[item];
    pool[item].next = NULL;
    put_front(table, 5, &pool[item]);
}
for (int bin = 0; bin < 5; bin++) {
    printf("%d:", bin);
    for (struct entry *e = table[bin]; e != NULL; e = e->next)
        printf(" %d", e->key);
    printf("\n");
}"""),
         expect="0: 45\n1: 31 26\n2: 22\n3: 8 13\n4:"),
    dict(id="r12.code-put-lin", see="r12.linear", t="code",
         q="Write <code>int put_lin(int cells[], int m, int key)</code> for linear probing. A cell holding −1 is empty. "
           "Put <code>key</code> in the first empty cell from <code>key % m</code> on, wrapping past the last cell, "
           "and return that cell. If all m cells are taken, return −1, after at most m probes.",
         a="int put_lin(int cells[], int m, int key)\n{\n    int at = key % m;\n    for (int tried = 0; tried < m; tried++) {\n"
           "        if (cells[at] == -1) {\n            cells[at] = key;\n            return at;\n        }\n"
           "        at = (at + 1) % m;\n    }\n    return -1;\n}",
         test=harness("", r"""int cells[5];
int keys[] = {12, 7, 22, 3, 17, 27};
for (int cell = 0; cell < 5; cell++)
    cells[cell] = -1;
for (int turn = 0; turn < 6; turn++)
    printf("%d ", put_lin(cells, 5, keys[turn]));
printf("\n");"""),
         expect="2 3 4 0 1 -1"),
    dict(id="r12.code-find-lin", see="r12.delete", t="code",
         q="Write <code>int find_lin(int cells[], int m, int key)</code> for linear probing: the cell that holds <code>key</code>, "
           "or −1. A cell holding −1 is empty and ends the search; a cell holding −2 is a tombstone and does not. "
           "Stop after m probes, so a table with no empty cell still ends.",
         a="int find_lin(int cells[], int m, int key)\n{\n    int at = key % m;\n    for (int tried = 0; tried < m; tried++) {\n"
           "        if (cells[at] == -1)\n            return -1;\n        if (cells[at] == key)\n            return at;\n"
           "        at = (at + 1) % m;\n    }\n    return -1;\n}",
         test=harness("", r"""int part[7] = {-1, 36, -2, 43, 50, -1, -1};
int full[4] = {13, 22, 5, 38};
printf("%d %d %d %d\n", find_lin(part, 7, 43), find_lin(part, 7, 50), find_lin(part, 7, 57), find_lin(full, 4, 20));
int clash[3];
clash[0] = -1;
clash[1] = 1;
clash[2] = 4;
printf("%d %d\n", find_lin(clash, 3, 4), find_lin(clash, 3, 1));"""),
         expect="3 4 -1 -1\n2 1"),
]
