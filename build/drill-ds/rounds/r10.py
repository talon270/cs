"""
ROUND 10 · DS DRILL · sorting basics (CSD102 Lec 14)
The promise of a sort (in place, stable), insertion sort by shifting, selection sort,
bubble sort and its two improvements (the carried maximum and the early-exit flag),
what each one counts, and which to pick.

  · ITEMS    20 cards: 3 mcq, 3 multi, 6 out (1 compile error, 2 run-time errors),
             4 fixline, 4 code; item schema as PLAN-ds-drill.md B1 settles it

Written fresh on the lecture's ideas and the exam's shapes, never copied from them
(PLAN-ds-drill.md A3). Conventions follow the audit (CSD102/digest/lectures-audit.md),
not the digest: the carried-maximum bubble sort does not "write less" on every input
(on a sorted array it rewrites every cell), so no card says it does; selection sort
makes at most n - 1 swaps that move data, and the comparisons are n(n-1)/2 on every
input. The slides' own examples are not used, and the sorts carry their own names
(`hole`, `held`, `carry`, `best`) so that build/drill_ds.py's copy check, which reads
runs of three words in code, finds no run the course text also holds.

The exam asks two sort variants the slides do not teach (binary insertion and a
two-ended selection sort, CSD102/digest/gaps.md G5 and G6), so r10.variants teaches
the one idea they share: keep the invariant, change only how a step is done.
"""

from __future__ import annotations


def ln(code: str, needle: str, nth: int = 1) -> int:
    """The 1-based number of the nth line holding needle: a card's line numbers are
    counted by the program, so a miscount cannot ship."""
    return [i for i, l in enumerate(code.split("\n"), 1) if needle in l][nth - 1]


def ind(text: str) -> str:
    return "".join(("    " + l if l else l) + "\n" for l in text.strip("\n").split("\n"))


def prog(funcs: str, body: str) -> str:
    """A proof program: some helpers, and a main that runs them and prints."""
    return ("#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n\n" + funcs.strip("\n")
            + "\n\nint main(void) {\n" + ind(body) + "    return 0;\n}\n")


# ---- shared code ------------------------------------------------------------------------

SWAP = r"""void swap_cells(int *p, int *q) {
    int hold = *p;
    *p = *q;
    *q = hold;
}"""
SHOW = r"""void show(const int *vals, int n) {
    for (int at = 0; at < n; at++)
        printf("%d ", vals[at]);
    printf("\n");
}"""
# Insertion by shifting, with a count of looks (comparisons) and shifts.
INS_COUNT = r"""int shifts, looks;

void ins_count(int *vals, int n) {
    for (int at = 1; at < n; at++) {
        int held = vals[at];
        int hole = at;
        while (hole > 0) {
            looks++;
            if (vals[hole - 1] <= held)
                break;
            vals[hole] = vals[hole - 1];
            shifts++;
            hole--;
        }
        vals[hole] = held;
    }
}"""
SEL_COUNT = SWAP + r"""

int sel_looks;

void sel_count(int *vals, int n) {
    for (int step = 0; step < n - 1; step++) {
        int best = step;
        for (int at = step + 1; at < n; at++) {
            sel_looks++;
            if (vals[at] < vals[best])
                best = at;
        }
        if (best != step)
            swap_cells(&vals[step], &vals[best]);
    }
}"""
BUB_PLAIN = SWAP + r"""

int plain_looks;

void bub_plain(int *vals, int n) {
    for (int edge = n - 1; edge > 0; edge--)
        for (int at = 0; at < edge; at++) {
            plain_looks++;
            if (vals[at] > vals[at + 1])
                swap_cells(&vals[at], &vals[at + 1]);
        }
}"""
# The carried-maximum bubble sort with the early-exit flag. `stop` is a knob for proofs only:
# a positive value ends the run after that many passes, so a proof can print a middle row.
BUB_FLAG = r"""int flag_looks, flag_moves;

int bub_flag(int *vals, int n, int stop) {
    int passes = 0;
    for (int edge = n - 1; edge > 0; edge--) {
        int carry = vals[0];
        int moved = 0;
        passes++;
        for (int at = 1; at <= edge; at++) {
            flag_looks++;
            if (vals[at] < carry) {
                vals[at - 1] = vals[at];
                moved = 1;
                flag_moves++;
            } else {
                vals[at - 1] = carry;
                carry = vals[at];
            }
        }
        vals[edge] = carry;
        if (!moved || passes == stop)
            break;
    }
    return passes;
}"""

# Records, to see which sorts keep equal keys in order. The tag is a letter that tells equal keys apart.
REC = r"""struct rec { int key; char tag; };

void show_tags(const struct rec *rows, int n) {
    for (int at = 0; at < n; at++)
        putchar(rows[at].tag);
    putchar('\n');
}

void ins_strict(struct rec *rows, int n) {
    for (int at = 1; at < n; at++) {
        struct rec held = rows[at];
        int hole = at;
        while (hole > 0 && rows[hole - 1].key > held.key) {
            rows[hole] = rows[hole - 1];
            hole--;
        }
        rows[hole] = held;
    }
}

void ins_loose(struct rec *rows, int n) {
    for (int at = 1; at < n; at++) {
        struct rec held = rows[at];
        int hole = at;
        while (hole > 0 && rows[hole - 1].key >= held.key) {
            rows[hole] = rows[hole - 1];
            hole--;
        }
        rows[hole] = held;
    }
}

void sel_rec(struct rec *rows, int n) {
    for (int step = 0; step < n - 1; step++) {
        int best = step;
        for (int at = step + 1; at < n; at++)
            if (rows[at].key < rows[best].key)
                best = at;
        struct rec hold = rows[step];
        rows[step] = rows[best];
        rows[best] = hold;
    }
}

void bub_rec(struct rec *rows, int n) {
    for (int edge = n - 1; edge > 0; edge--)
        for (int at = 0; at < edge; at++)
            if (rows[at].key > rows[at + 1].key) {
                struct rec hold = rows[at];
                rows[at] = rows[at + 1];
                rows[at + 1] = hold;
            }
}"""
REC_DATA = "struct rec base[5] = {{4, 'a'}, {4, 'b'}, {2, 'c'}, {3, 'd'}, {1, 'e'}};\nstruct rec w[5];\nmemcpy(w, base, sizeof w);\n"


def harness(head_funcs: str, body: str) -> str:
    """A code card's test: some helpers, the answer's placeholder, and a main."""
    return ("#include <stdio.h>\n\n" + (head_funcs.strip("\n") + "\n\n" if head_funcs else "")
            + "{a}\n\nint main(void) {\n" + ind(body) + "    return 0;\n}\n")


# ---- cards that show a whole program -------------------------------------------------------

INS_ROWS = r"""#include <stdio.h>

int main(void) {
    int cells[6] = {37, 14, 52, 29, 8, 45};
    for (int at = 1; at < 6; at++) {
        int held = cells[at];
        int hole = at;
        while (hole > 0 && cells[hole - 1] > held) {
            cells[hole] = cells[hole - 1];
            hole--;
        }
        cells[hole] = held;
        for (int show = 0; show < 6; show++)
            printf("%d ", cells[show]);
        printf("\n");
    }
    return 0;
}"""

SEL_ROWS = r"""#include <stdio.h>

int main(void) {
    int cells[6] = {44, 19, 67, 31, 52, 26};
    int moved = 0;
    for (int step = 0; step < 5; step++) {
        int best = step;
        for (int at = step + 1; at < 6; at++)
            if (cells[at] < cells[best])
                best = at;
        if (best != step) {
            int hold = cells[step];
            cells[step] = cells[best];
            cells[best] = hold;
            moved++;
        }
        printf("%d: ", best);
        for (int show = 0; show < 6; show++)
            printf("%d ", cells[show]);
        printf("\n");
    }
    printf("%d swaps\n", moved);
    return 0;
}"""

FLAG_ROWS = r"""#include <stdio.h>

int main(void) {
    int cells[6] = {31, 12, 31, 47, 9, 20};
    int passes = 0;
    for (int edge = 5; edge > 0; edge--) {
        int carry = cells[0];
        int moved = 0;
        passes++;
        for (int at = 1; at <= edge; at++) {
            if (cells[at] < carry) {
                cells[at - 1] = cells[at];
                moved = 1;
            } else {
                cells[at - 1] = carry;
                carry = cells[at];
            }
        }
        cells[edge] = carry;
        for (int show = 0; show < 6; show++)
            printf("%d ", cells[show]);
        printf("\n");
        if (!moved)
            break;
    }
    printf("%d passes\n", passes);
    return 0;
}"""

SWAP_VALUE = r"""#include <stdio.h>

void swap_cells(int *p, int *q) {
    int hold = *p;
    *p = *q;
    *q = hold;
}

int main(void) {
    int vals[4] = {70, 25, 40, 15};
    for (int step = 0; step < 3; step++) {
        int low = step;
        for (int at = step + 1; at < 4; at++)
            if (vals[at] < vals[low])
                low = at;
        swap_cells(vals[step], vals[low]);
    }
    printf("%d %d %d %d\n", vals[0], vals[1], vals[2], vals[3]);
    return 0;
}"""

EMPTY_FIRST = r"""#include <stdio.h>

void climb(int *vals, int n) {
    int before = vals[0];
    for (int at = 1; at < n; at++) {
        int held = vals[at];
        int hole = at;
        while (hole > 0 && vals[hole - 1] > held) {
            vals[hole] = vals[hole - 1];
            hole--;
        }
        vals[hole] = held;
    }
    printf("%d -> %d\n", before, vals[0]);
}

int main(void) {
    int run[4] = {38, 17, 55, 9};
    climb(run, 4);
    climb(NULL, 0);
    printf("done\n");
    return 0;
}"""

NULL_SLOT = r"""#include <stdio.h>

struct rec { int key; char tag; };

void order(struct rec **rows, int n) {
    for (int edge = n - 1; edge > 0; edge--)
        for (int at = 0; at < edge; at++)
            if (rows[at]->key > rows[at + 1]->key) {
                struct rec *hold = rows[at];
                rows[at] = rows[at + 1];
                rows[at + 1] = hold;
            }
}

int main(void) {
    struct rec p = {30, 'p'}, q = {10, 'q'}, r = {20, 'r'};
    struct rec *full[3] = {&p, &q, &r};
    struct rec *gap[3] = {&q, NULL, &p};
    order(full, 3);
    printf("%c%c%c\n", full[0]->tag, full[1]->tag, full[2]->tag);
    order(gap, 3);
    printf("%c%c%c\n", gap[0]->tag, gap[1]->tag, gap[2]->tag);
    return 0;
}"""

FIX_SLOT = r"""#include <stdio.h>

void insertion_sort(int *vals, int n) {
    for (int at = 1; at < n; at++) {
        int held = vals[at];
        int hole = at;
        while (hole > 0 && vals[hole - 1] > held) {
            vals[hole] = vals[hole - 1];
            hole--;
        }
        vals[at] = held;
    }
}

int main(void) {
    int run[6] = {46, 12, 81, 33, 12, 59};
    insertion_sort(run, 6);
    for (int at = 0; at < 6; at++)
        printf("%d ", run[at]);
    printf("\n");
    return 0;
}"""

FIX_START = r"""#include <stdio.h>

void selection_sort(int *vals, int n) {
    for (int step = 0; step < n - 1; step++) {
        int best = 0;
        for (int at = step + 1; at < n; at++)
            if (vals[at] < vals[best])
                best = at;
        if (best != step) {
            int hold = vals[step];
            vals[step] = vals[best];
            vals[best] = hold;
        }
    }
}

int main(void) {
    int run[6] = {52, 19, 86, 7, 61, 33};
    selection_sort(run, 6);
    for (int at = 0; at < 6; at++)
        printf("%d ", run[at]);
    printf("\n");
    return 0;
}"""

FIX_FLAG = r"""#include <stdio.h>

int bubble_flag(int *vals, int n) {
    int passes = 0;
    for (int edge = n - 1; edge > 0; edge--) {
        int carry = vals[0];
        int moved = 0;
        passes++;
        for (int at = 1; at <= edge; at++) {
            if (vals[at] < carry) {
                vals[at - 1] = vals[at];
                moved = 1;
            } else {
                vals[at - 1] = carry;
                carry = vals[at];
            }
        }
        vals[edge] = carry;
        if (moved)
            break;
    }
    return passes;
}

int main(void) {
    int run[6] = {35, 21, 8, 52, 16, 40};
    int passes = bubble_flag(run, 6);
    printf("%d passes:", passes);
    for (int at = 0; at < 6; at++)
        printf(" %d", run[at]);
    printf("\n");
    return 0;
}"""

FIX_ENDS = r"""#include <stdio.h>

void swap_cells(int *p, int *q) {
    int hold = *p;
    *p = *q;
    *q = hold;
}

void sort_ends(int *vals, int n) {
    for (int near = 0, far = n - 1; near < far; near++, far--) {
        int low = near, edge = near;
        for (int at = near + 1; at <= far; at++) {
            if (vals[at] < vals[low])
                low = at;
            if (vals[at] > vals[edge])
                edge = at;
        }
        swap_cells(&vals[near], &vals[low]);
        if (edge == near)
            edge = near;
        swap_cells(&vals[far], &vals[edge]);
    }
}

int main(void) {
    int run[6] = {90, 12, 47, 33, 58, 21};
    sort_ends(run, 6);
    for (int at = 0; at < 6; at++)
        printf("%d ", run[at]);
    printf("\n");
    return 0;
}"""

# The shape a sort of 200 readings takes when the three smallest were appended at the end.
TAIL = "int run[200];\nfor (int at = 0; at < 197; at++)\n    run[at] = 40 + at;\nrun[197] = 3;\nrun[198] = 1;\nrun[199] = 2;\nint save[200];\nmemcpy(save, run, sizeof save);\n"

ITEMS = [
    # ---- mcq ------------------------------------------------------------------------
    dict(id="r10.flag-passes", see="r10.bubble-flag", t="mcq",
         q="The flagged bubble sort carries the largest value forward in each pass and stops after a pass that moves nothing. "
           "It runs on <code>23 8 41 17 56 62 70</code>. How many passes does it run, counting the last one that moves nothing?",
         opts=["3", "2", "6", "4"], a=0,
         proof=dict(code=prog(BUB_FLAG, "int run[7] = {23, 8, 41, 17, 56, 62, 70};\nprintf(\"%d\\n\", bub_flag(run, 7, 0));"), stdout="3")),
    dict(id="r10.shift-total", see="r10.insert-cost", t="mcq",
         q="Insertion sort holds each value, shifts every larger value one place right, and drops the held value into the hole. "
           "It runs on <code>34 71 12 58 20 89 5</code>. How many one-place shifts does it make in total?",
         opts=["12", "6", "21", "7"], a=0,
         proof=dict(code=prog(INS_COUNT, "int run[7] = {34, 71, 12, 58, 20, 89, 5};\nins_count(run, 7);\nprintf(\"%d\\n\", shifts);"), stdout="12")),
    dict(id="r10.which-sort", see="r10.choose", t="mcq",
         q="2,000 readings arrive already in order, except that the three smallest were appended at the end. "
           "Which sort makes the fewest comparisons?",
         opts=["Insertion sort", "Selection sort", "The plain bubble sort", "The flagged bubble sort"], a=0,
         proof=dict(code=prog(INS_COUNT + "\n\n" + SEL_COUNT + "\n\n" + BUB_PLAIN.replace(SWAP + "\n\n", "") + "\n\n" + BUB_FLAG,
                              TAIL + "ins_count(run, 200);\nprintf(\"insertion %d\\n\", looks);\n"
                              + "memcpy(run, save, sizeof run);\nsel_count(run, 200);\nprintf(\"selection %d\\n\", sel_looks);\n"
                              + "memcpy(run, save, sizeof run);\nbub_plain(run, 200);\nprintf(\"plain %d\\n\", plain_looks);\n"
                              + "memcpy(run, save, sizeof run);\nbub_flag(run, 200, 0);\nprintf(\"flagged %d\\n\", flag_looks);"),
                    stdout="insertion 790\nselection 19900\nplain 19900\nflagged 19900")),

    # ---- multi ----------------------------------------------------------------------
    dict(id="r10.stable-claims", see="r10.stable", t="multi",
         q="A sort is <b>stable</b> when records with equal keys keep the order they had. Which statements are true? Choose all that apply.",
         opts=["Insertion sort that shifts a value only while its left neighbour is strictly larger is stable",
               "Selection sort that swaps the smallest value into place is stable",
               "Bubble sort that swaps a pair only when the left key is strictly larger is stable",
               "Changing the insertion sort's shift test from `>` to `>=` keeps it stable",
               "Sorting by tag first and then, with a stable sort, by key leaves equal keys in tag order"],
         a=[0, 2, 4],
         proofs=[
             dict(code=prog(REC, REC_DATA + "ins_strict(w, 5);\nshow_tags(w, 5);"), stdout="ecdab"),
             dict(code=prog(REC, REC_DATA + "sel_rec(w, 5);\nshow_tags(w, 5);"), stdout="ecdba"),
             dict(code=prog(REC, REC_DATA + "bub_rec(w, 5);\nshow_tags(w, 5);"), stdout="ecdab"),
             dict(code=prog(REC, REC_DATA + "ins_loose(w, 5);\nshow_tags(w, 5);"), stdout="ecdba"),
             dict(code=prog(REC, "struct rec two[5] = {{2, 'd'}, {1, 'b'}, {2, 'a'}, {1, 'c'}, {2, 'b'}};\n"
                                 "for (int pass = 0; pass < 2; pass++) {\n"
                                 "    for (int at = 1; at < 5; at++) {\n"
                                 "        struct rec held = two[at];\n"
                                 "        int hole = at;\n"
                                 "        while (hole > 0 && (pass ? two[hole - 1].key > held.key : two[hole - 1].tag > held.tag)) {\n"
                                 "            two[hole] = two[hole - 1];\n"
                                 "            hole--;\n"
                                 "        }\n"
                                 "        two[hole] = held;\n"
                                 "    }\n"
                                 "}\n"
                                 "for (int at = 0; at < 5; at++)\n"
                                 "    printf(\"%d%c \", two[at].key, two[at].tag);\n"
                                 "printf(\"\\n\");"), stdout="1b 1c 2a 2b 2d"),
         ]),
    dict(id="r10.bubble-trace", see="r10.bubble-flag", t="multi",
         q="The flagged bubble sort below runs on <code>52 17 83 31 64 9 76 40</code>. A <b>pass</b> is one run of the outer loop. "
           "Which statements are true? Choose all that apply.",
         code="int bubble_flag(int *vals, int n) {\n    int passes = 0;\n    for (int edge = n - 1; edge > 0; edge--) {\n"
              "        int carry = vals[0];\n        int moved = 0;\n        passes++;\n        for (int at = 1; at <= edge; at++) {\n"
              "            if (vals[at] < carry) {\n                vals[at - 1] = vals[at];\n                moved = 1;\n"
              "            } else {\n                vals[at - 1] = carry;\n                carry = vals[at];\n            }\n"
              "        }\n        vals[edge] = carry;\n        if (!moved)\n            break;\n    }\n    return passes;\n}",
         opts=["It runs 6 passes",
               "After pass 3 the array is `17 31 9 52 40 64 76 83`",
               "After pass 3 the array is `17 9 31 40 52 64 76 83`",
               "The branch that copies `vals[at]` one place left runs 14 times in total",
               "The array is sorted after pass 4, so pass 5 changes nothing"],
         a=[0, 1, 3],
         proofs=[
             dict(code=prog(BUB_FLAG, "int run[8] = {52, 17, 83, 31, 64, 9, 76, 40};\nprintf(\"%d\\n\", bub_flag(run, 8, 0));"), stdout="6"),
             dict(code=prog(BUB_FLAG + "\n\n" + SHOW, "int run[8] = {52, 17, 83, 31, 64, 9, 76, 40};\nbub_flag(run, 8, 3);\nshow(run, 8);"),
                  stdout="17 31 9 52 40 64 76 83"),
             dict(code=prog(BUB_FLAG + "\n\n" + SHOW, "int run[8] = {52, 17, 83, 31, 64, 9, 76, 40};\nbub_flag(run, 8, 3);\nshow(run, 8);"),
                  stdout="17 31 9 52 40 64 76 83"),
             dict(code=prog(BUB_FLAG, "int run[8] = {52, 17, 83, 31, 64, 9, 76, 40};\nbub_flag(run, 8, 0);\nprintf(\"%d\\n\", flag_moves);"), stdout="14"),
             dict(code=prog(BUB_FLAG + "\n\n" + SHOW, "int run[8] = {52, 17, 83, 31, 64, 9, 76, 40};\nbub_flag(run, 8, 4);\nshow(run, 8);"),
                  stdout="17 9 31 40 52 64 76 83"),
         ]),
    dict(id="r10.cost-claims", see="r10.choose", t="multi",
         q="Each sort below runs on 8 values. Which statements are true? Choose all that apply.",
         opts=["Insertion sort on an array that is already sorted makes n − 1 comparisons",
               "Selection sort makes as many comparisons on a sorted array as on a reversed one",
               "The plain bubble sort, with no flag, makes n(n − 1)/2 comparisons on a sorted array",
               "An array in decreasing order is insertion sort's worst case",
               "The flagged bubble sort on a sorted array makes n − 1 comparisons"],
         a=[0, 1, 2, 3, 4],
         proofs=[
             dict(code=prog(INS_COUNT, "int run[] = {11, 14, 20, 23, 31, 36, 42, 50};\nins_count(run, 8);\nprintf(\"%d\\n\", looks);"), stdout="7"),
             dict(code=prog(SEL_COUNT, "int up[] = {11, 14, 20, 23, 31, 36, 42, 50}, down[] = {50, 42, 36, 31, 23, 20, 14, 11};\n"
                                       "sel_count(up, 8);\nint first = sel_looks;\nsel_looks = 0;\nsel_count(down, 8);\n"
                                       "printf(\"%d %d\\n\", first, sel_looks);"), stdout="28 28"),
             dict(code=prog(BUB_PLAIN, "int run[] = {11, 14, 20, 23, 31, 36, 42, 50};\nbub_plain(run, 8);\nprintf(\"%d\\n\", plain_looks);"), stdout="28"),
             dict(code=prog(INS_COUNT, "int up[] = {11, 14, 20, 23, 31, 36, 42, 50}, down[] = {50, 42, 36, 31, 23, 20, 14, 11};\n"
                                       "ins_count(up, 8);\nint first = looks;\nlooks = 0;\nins_count(down, 8);\n"
                                       "printf(\"%d %d\\n\", first, looks);"), stdout="7 28"),
             dict(code=prog(BUB_FLAG, "int run[] = {11, 14, 20, 23, 31, 36, 42, 50};\nbub_flag(run, 8, 0);\nprintf(\"%d\\n\", flag_looks);"), stdout="7"),
         ]),

    # ---- out ------------------------------------------------------------------------
    dict(id="r10.insertion-rows", see="r10.insertion", t="out",
         q="What does this print?", code=INS_ROWS, a="14 37 52 29 8 45\n14 37 52 29 8 45\n14 29 37 52 8 45\n8 14 29 37 52 45\n8 14 29 37 45 52"),
    dict(id="r10.selection-rows", see="r10.selection", t="out",
         q="What does this print? Each row starts with the index the inner loop chose.", code=SEL_ROWS, a="1: 19 44 67 31 52 26\n5: 19 26 67 31 52 44\n3: 19 26 31 67 52 44\n5: 19 26 31 44 52 67\n4: 19 26 31 44 52 67\n4 swaps"),
    dict(id="r10.flag-rows", see="r10.bubble-flag", t="out",
         q="What does this print?", code=FLAG_ROWS, a="12 31 31 9 20 47\n12 31 9 20 31 47\n12 9 20 31 31 47\n9 12 20 31 31 47\n9 12 20 31 31 47\n5 passes"),
    dict(id="r10.swap-by-value", see="r10.selection", t="out", code=SWAP_VALUE, a="", fails="compile",
         line=ln(SWAP_VALUE, "swap_cells(vals[step], vals[low])")),
    dict(id="r10.empty-first", see="r10.insertion", t="out", code=EMPTY_FIRST, a="38 -> 9\n", fails="runtime",
         line=ln(EMPTY_FIRST, "int before = vals[0];")),
    dict(id="r10.null-slot", see="r10.stable", t="out", code=NULL_SLOT, a="qrp\n", fails="runtime",
         line=ln(NULL_SLOT, "if (rows[at]->key > rows[at + 1]->key)")),

    # ---- fixline --------------------------------------------------------------------
    dict(id="r10.fix-insert-slot", see="r10.insertion", t="fixline",
         q="<code>insertion_sort</code> sorts the six values in ascending order, so the program should print <code>12 12 33 46 59 81</code>. "
           "It prints a different row. One line is wrong.",
         code=FIX_SLOT, bad=ln(FIX_SLOT, "vals[at] = held;"), fix="vals[hole] = held;",
         expect="12 12 33 46 59 81", broken=dict(stdout="46 12 81 81 12 59")),
    dict(id="r10.fix-select-start", see="r10.selection", t="fixline",
         q="<code>selection_sort</code> should leave the values in ascending order and print <code>7 19 33 52 61 86</code>. "
           "It prints a different row. One line is wrong.",
         code=FIX_START, bad=ln(FIX_START, "int best = 0;"), fix="int best = step;",
         expect="7 19 33 52 61 86", broken=dict(stdout="86 7 19 33 52 61")),
    dict(id="r10.fix-flag-test", see="r10.bubble-flag", t="fixline",
         q="<code>bubble_flag</code> stops after the first pass that moves nothing. On this input the program should print "
           "<code>4 passes: 8 16 21 35 40 52</code>. It stops too soon and prints a different line. One line is wrong.",
         code=FIX_FLAG, bad=ln(FIX_FLAG, "if (moved)"), fix="if (!moved)", alt=["if (moved == 0)"],
         expect="4 passes: 8 16 21 35 40 52", broken=dict(stdout="1 passes: 21 8 35 16 40 52")),
    dict(id="r10.fix-two-ended", see="r10.variants", t="fixline",
         q="<code>sort_ends</code> is a two-ended selection sort: each round puts the smallest value at <code>near</code> and the largest at "
           "<code>far</code>. The program should print <code>12 21 33 47 58 90</code>. It prints a different row. One line is wrong.",
         code=FIX_ENDS, bad=ln(FIX_ENDS, "edge = near;", 2), fix="edge = low;",
         expect="12 21 33 47 58 90", broken=dict(stdout="21 58 47 90 33 12")),

    # ---- code -----------------------------------------------------------------------
    dict(id="r10.code-insertion", see="r10.insertion", t="code",
         q="Write <code>void insertion_sort(int *vals, int n)</code>: sort <code>vals[0..n-1]</code> in ascending order by insertion. "
           "Hold each value, shift every larger value in the sorted part one place right, and drop the held value into the hole. "
           "<code>n</code> of 0 or 1 changes nothing.",
         a="void insertion_sort(int *vals, int n)\n{\n    for (int at = 1; at < n; at++) {\n        int held = vals[at];\n        int hole = at;\n"
           "        while (hole > 0 && vals[hole - 1] > held) {\n            vals[hole] = vals[hole - 1];\n            hole--;\n        }\n"
           "        vals[hole] = held;\n    }\n}",
         test=harness(SHOW, "int a1[7] = {64, 21, 45, 21, 8, 53, 21};\nint a2[4] = {13, 27, 34, 59};\nint a3[4] = {59, 34, 27, 13};\nint a4[1] = {6};\n"
                            "insertion_sort(a1, 7);\nshow(a1, 7);\ninsertion_sort(a2, 4);\nshow(a2, 4);\ninsertion_sort(a3, 4);\nshow(a3, 4);\n"
                            "insertion_sort(a4, 1);\nshow(a4, 1);\ninsertion_sort(NULL, 0);"),
         expect="8 21 21 21 45 53 64\n13 27 34 59\n13 27 34 59\n6"),
    dict(id="r10.code-select-count", see="r10.selection", t="code",
         q="Write <code>int selection_sort(int *vals, int n)</code>: sort <code>vals[0..n-1]</code> in ascending order by selection, and return the "
           "number of swaps that moved data. In each round pick the first smallest value of the unsorted part, and do not swap an index with itself.",
         a="int selection_sort(int *vals, int n)\n{\n    int moved = 0;\n    for (int step = 0; step < n - 1; step++) {\n        int best = step;\n"
           "        for (int at = step + 1; at < n; at++)\n            if (vals[at] < vals[best])\n                best = at;\n"
           "        if (best != step) {\n            int hold = vals[step];\n            vals[step] = vals[best];\n            vals[best] = hold;\n"
           "            moved++;\n        }\n    }\n    return moved;\n}",
         test=harness(SHOW, "int a1[6] = {25, 12, 41, 12, 55, 6};\nint a2[5] = {14, 22, 31, 47, 58};\nint a3[5] = {58, 47, 31, 22, 14};\nint a4[4] = {33, 33, 33, 33};\n"
                            "printf(\"%d\\n\", selection_sort(a1, 6));\nshow(a1, 6);\nprintf(\"%d\\n\", selection_sort(a2, 5));\n"
                            "printf(\"%d\\n\", selection_sort(a3, 5));\nprintf(\"%d\\n\", selection_sort(a4, 4));\nprintf(\"%d\\n\", selection_sort(NULL, 0));"),
         expect="4\n6 12 12 25 41 55\n0\n2\n0\n0"),
    dict(id="r10.code-flag-bubble", see="r10.bubble-flag", t="code",
         q="Write <code>int bubble_flag(int *vals, int n)</code>: sort <code>vals[0..n-1]</code> in ascending order by bubble passes, stop after a pass that "
           "swaps nothing, and return the number of passes run, counting that last pass. A pass compares each adjacent pair in the part not yet "
           "fixed; with fewer than two values there is no pass.",
         a="int bubble_flag(int *vals, int n)\n{\n    int passes = 0;\n    for (int edge = n - 1; edge > 0; edge--) {\n        int moved = 0;\n"
           "        passes++;\n        for (int at = 0; at < edge; at++)\n            if (vals[at] > vals[at + 1]) {\n"
           "                int hold = vals[at];\n                vals[at] = vals[at + 1];\n                vals[at + 1] = hold;\n"
           "                moved = 1;\n            }\n        if (!moved)\n            break;\n    }\n    return passes;\n}",
         test=harness(SHOW, "int a1[6] = {37, 12, 28, 66, 49, 54};\nint a2[5] = {14, 22, 31, 47, 58};\nint a3[5] = {58, 47, 31, 22, 14};\nint a4[1] = {2};\n"
                            "printf(\"%d\\n\", bubble_flag(a1, 6));\nshow(a1, 6);\nprintf(\"%d\\n\", bubble_flag(a2, 5));\n"
                            "printf(\"%d\\n\", bubble_flag(a3, 5));\nprintf(\"%d\\n\", bubble_flag(a4, 1));\nprintf(\"%d\\n\", bubble_flag(NULL, 0));"),
         expect="2\n12 28 37 49 54 66\n1\n4\n0\n0"),
    dict(id="r10.code-bin-insert", see="r10.variants", t="code",
         q="Write <code>void sort_bin(struct rec *rows, int n)</code>: a <b>stable</b> insertion sort of the records by <code>key</code>. "
           "Find where the held record goes with a binary search over <code>rows[0..at-1]</code> using the half-open range <code>[lo, hi)</code>; "
           "when the search ends, <code>lo</code> is the first index whose key is larger than the held key. Then shift and drop.",
         a="void sort_bin(struct rec *rows, int n)\n{\n    for (int at = 1; at < n; at++) {\n        struct rec held = rows[at];\n"
           "        int lo = 0;\n        int hi = at;\n        while (lo < hi) {\n            int cut = lo + (hi - lo) / 2;\n"
           "            if (rows[cut].key > held.key)\n                hi = cut;\n            else\n                lo = cut + 1;\n        }\n"
           "        for (int hole = at; hole > lo; hole--)\n            rows[hole] = rows[hole - 1];\n        rows[lo] = held;\n    }\n}",
         test="#include <stdio.h>\n\nstruct rec { int key; char tag; };\n\n{a}\n\nint main(void) {\n"
              "    struct rec rows[7] = {{5, 'a'}, {2, 'b'}, {5, 'c'}, {2, 'd'}, {9, 'e'}, {5, 'f'}, {1, 'g'}};\n"
              "    sort_bin(rows, 7);\n    for (int at = 0; at < 7; at++)\n        printf(\"%d%c \", rows[at].key, rows[at].tag);\n"
              "    printf(\"\\n\");\n    sort_bin(NULL, 0);\n    return 0;\n}\n",
         expect="1g 2b 2d 5a 5c 5f 9e"),
]
