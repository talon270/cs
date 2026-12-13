"""
ROUND 11 · DS DRILL · merge sort and quick sort (CSD102 Lec 15)
Divide and conquer in two flavours, merging two sorted ranges, merge sort on half-open
ranges and its insertion-sort cutoff, the median-of-three pivot, the in-place two-pointer
partition, quick sort's recursion, its worst case, and the three-way partition.

  · ITEMS    20 cards: 3 mcq, 3 multi, 6 out (1 compile error, 2 run-time errors),
             4 fixline, 4 code; item schema as PLAN-ds-drill.md B1 settles it

Written fresh on the lecture's ideas and the exam's shapes, never copied from them
(PLAN-ds-drill.md A3). Conventions follow the audit (CSD102/digest/lectures-audit.md),
not the digest: ranges are half-open `[start, stop)`; the middle of a range is
`(start + stop) / 2`, which is the exam's own choice (the slides disagree with each
other on an even-length range); the slides' `merge` takes the right value on a tie and
so is not stable, and no card here leans on it; the slides' "11 swaps" total is not
reproduced by a run and is not used. Names are this drill's own (`start`, `stop`, `cut`,
`pv`, `lft`, `rgt`, `spare`), so that build/drill_ds.py's copy check, which reads runs of
three words in code, finds no run the course text also holds.

The exam asks one thing the slides do not teach, a three-way partition (CSD102/digest/
gaps.md G4), so r11.three-way teaches it from the partition's own invariant. AVL, heap
sort and priority queues are named by the slides and never taught (PLAN-ds-drill.md A1),
so no card asks about them.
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
# Merge two sorted ranges [start, cut) and [cut, stop) through a spare array. A tie takes the
# left value, so equal keys keep their order; `merges` and `looks` count the work for proofs.
MERGE = r"""int merges, looks;

void merge_runs(int *vals, int start, int cut, int stop, int *spare) {
    int lft = start, rgt = cut, put = start;
    merges++;
    while (lft < cut && rgt < stop) {
        looks++;
        if (vals[rgt] < vals[lft])
            spare[put++] = vals[rgt++];
        else
            spare[put++] = vals[lft++];
    }
    while (lft < cut)
        spare[put++] = vals[lft++];
    while (rgt < stop)
        spare[put++] = vals[rgt++];
    for (put = start; put < stop; put++)
        vals[put] = spare[put];
}"""
MSORT = MERGE + r"""

void merge_sort(int *vals, int start, int stop, int *spare) {
    if (stop - start < 2)
        return;
    int cut = (start + stop) / 2;
    merge_sort(vals, start, cut, spare);
    merge_sort(vals, cut, stop, spare);
    merge_runs(vals, start, cut, stop, spare);
}"""
# The index of the median of the first, middle and last value of the range, found by ordering the
# three indices by their values.
MEDIAN = r"""int med_idx(const int *vals, int start, int stop) {
    int pick[3] = {start, (start + stop) / 2, stop - 1};
    for (int outer = 0; outer < 2; outer++)
        for (int inner = 0; inner < 2 - outer; inner++)
            if (vals[pick[inner]] > vals[pick[inner + 1]]) {
                int hold = pick[inner];
                pick[inner] = pick[inner + 1];
                pick[inner + 1] = hold;
            }
    return pick[1];
}"""
# The in-place partition of the exam's shape: the median moves to the front and becomes the pivot,
# two pointers move inward and swap wrong-side pairs, and the pivot is swapped into `rgt`.
SPLIT = SWAP + "\n\n" + MEDIAN + r"""

int swaps, last_lft;

int split(int *vals, int start, int stop) {
    swap_cells(&vals[start], &vals[med_idx(vals, start, stop)]);
    int pv = vals[start];
    int lft = start + 1;
    int rgt = stop - 1;
    while (lft <= rgt) {
        while (lft <= rgt && vals[lft] < pv)
            lft++;
        while (lft <= rgt && vals[rgt] > pv)
            rgt--;
        if (lft <= rgt) {
            swap_cells(&vals[lft], &vals[rgt]);
            swaps++;
            lft++;
            rgt--;
        }
    }
    last_lft = lft;
    swap_cells(&vals[start], &vals[rgt]);
    return rgt;
}"""
QSORT = SPLIT + r"""

void quick_sort(int *vals, int start, int stop) {
    if (stop - start < 2)
        return;
    int p = split(vals, start, stop);
    quick_sort(vals, start, p);
    quick_sort(vals, p + 1, stop);
}"""
# Quick sort with the first value as the pivot, counting comparisons, for the worst-case proofs.
FIRST_PIVOT = SWAP + r"""

int cmp_count;

int split_first(int *vals, int start, int stop) {
    int pv = vals[start];
    int lft = start + 1;
    int rgt = stop - 1;
    while (lft <= rgt) {
        while (lft <= rgt && (cmp_count++, vals[lft] < pv))
            lft++;
        while (lft <= rgt && (cmp_count++, vals[rgt] > pv))
            rgt--;
        if (lft <= rgt) {
            swap_cells(&vals[lft], &vals[rgt]);
            lft++;
            rgt--;
        }
    }
    swap_cells(&vals[start], &vals[rgt]);
    return rgt;
}

void quick_first(int *vals, int start, int stop) {
    if (stop - start < 2)
        return;
    int p = split_first(vals, start, stop);
    quick_first(vals, start, p);
    quick_first(vals, p + 1, stop);
}"""


def harness(head_funcs: str, body: str) -> str:
    """A code card's test: some helpers, the answer's placeholder, and a main."""
    return ("#include <stdio.h>\n\n" + (head_funcs.strip("\n") + "\n\n" if head_funcs else "")
            + "{a}\n\nint main(void) {\n" + ind(body) + "    return 0;\n}\n")


# ---- cards that show a whole program -------------------------------------------------------

MERGE_ROWS = r"""#include <stdio.h>

void merge_runs(int *vals, int start, int cut, int stop, int *spare) {
    int lft = start, rgt = cut, put = start;
    while (lft < cut && rgt < stop) {
        if (vals[rgt] < vals[lft])
            spare[put++] = vals[rgt++];
        else
            spare[put++] = vals[lft++];
    }
    while (lft < cut)
        spare[put++] = vals[lft++];
    while (rgt < stop)
        spare[put++] = vals[rgt++];
    for (put = start; put < stop; put++)
        vals[put] = spare[put];
    for (int show = 0; show < 6; show++)
        printf("%d ", vals[show]);
    printf("\n");
}

void merge_sort(int *vals, int start, int stop, int *spare) {
    if (stop - start < 2)
        return;
    int cut = (start + stop) / 2;
    merge_sort(vals, start, cut, spare);
    merge_sort(vals, cut, stop, spare);
    merge_runs(vals, start, cut, stop, spare);
}

int main(void) {
    int run[6] = {48, 15, 72, 31, 9, 56};
    int spare[6];
    merge_sort(run, 0, 6, spare);
    return 0;
}"""

SPLIT_ROWS = r"""#include <stdio.h>

void swap_cells(int *p, int *q) {
    int hold = *p;
    *p = *q;
    *q = hold;
}

int main(void) {
    int run[9] = {36, 71, 14, 58, 22, 90, 45, 29, 63};
    int pv = run[0];
    int lft = 1;
    int rgt = 8;
    while (lft <= rgt) {
        while (lft <= rgt && run[lft] < pv)
            lft++;
        while (lft <= rgt && run[rgt] > pv)
            rgt--;
        if (lft <= rgt) {
            swap_cells(&run[lft], &run[rgt]);
            printf("swap %d and %d\n", lft, rgt);
            lft++;
            rgt--;
        }
    }
    swap_cells(&run[0], &run[rgt]);
    printf("pivot at %d:", rgt);
    for (int show = 0; show < 9; show++)
        printf(" %d", run[show]);
    printf("\n");
    return 0;
}"""

QUICK_ROWS = r"""#include <stdio.h>

void swap_cells(int *p, int *q) {
    int hold = *p;
    *p = *q;
    *q = hold;
}

int split(int *vals, int start, int stop) {
    int pv = vals[start];
    int lft = start + 1;
    int rgt = stop - 1;
    while (lft <= rgt) {
        while (lft <= rgt && vals[lft] < pv)
            lft++;
        while (lft <= rgt && vals[rgt] > pv)
            rgt--;
        if (lft <= rgt) {
            swap_cells(&vals[lft], &vals[rgt]);
            lft++;
            rgt--;
        }
    }
    swap_cells(&vals[start], &vals[rgt]);
    return rgt;
}

void quick_sort(int *vals, int start, int stop) {
    if (stop - start < 2)
        return;
    int p = split(vals, start, stop);
    printf("pivot %d at %d\n", vals[p], p);
    quick_sort(vals, start, p);
    quick_sort(vals, p + 1, stop);
}

int main(void) {
    int run[7] = {44, 18, 63, 27, 9, 51, 35};
    quick_sort(run, 0, 7);
    for (int show = 0; show < 7; show++)
        printf("%d ", run[show]);
    printf("\n");
    return 0;
}"""

FEW_ARGS = r"""#include <stdio.h>

void swap_cells(int *p, int *q) {
    int hold = *p;
    *p = *q;
    *q = hold;
}

int split(int *vals, int start, int stop) {
    int pv = vals[start];
    int lft = start + 1;
    int rgt = stop - 1;
    while (lft <= rgt) {
        while (lft <= rgt && vals[lft] < pv)
            lft++;
        while (lft <= rgt && vals[rgt] > pv)
            rgt--;
        if (lft <= rgt) {
            swap_cells(&vals[lft], &vals[rgt]);
            lft++;
            rgt--;
        }
    }
    swap_cells(&vals[start], &vals[rgt]);
    return rgt;
}

int main(void) {
    int run[5] = {40, 12, 66, 25, 53};
    int p = split(run, 5);
    printf("%d\n", p);
    return 0;
}"""

NULL_SPARE = r"""#include <stdio.h>

void merge_runs(int *vals, int start, int cut, int stop, int *spare) {
    int lft = start, rgt = cut, put = start;
    while (lft < cut && rgt < stop) {
        if (vals[rgt] < vals[lft])
            spare[put++] = vals[rgt++];
        else
            spare[put++] = vals[lft++];
    }
    while (lft < cut)
        spare[put++] = vals[lft++];
    while (rgt < stop)
        spare[put++] = vals[rgt++];
    for (put = start; put < stop; put++)
        vals[put] = spare[put];
}

int main(void) {
    int run[4] = {17, 52, 9, 38};
    int spare[4];
    int *scratch = NULL;
    int mid_at = 2;
    merge_runs(run, 0, mid_at, 4, spare);
    printf("%d %d\n", run[0], run[1]);
    int span = 3;
    merge_runs(run, 1, span, 4, scratch);
    printf("%d %d\n", run[1], run[2]);
    return 0;
}"""

EMPTY_LIST = r"""#include <stdio.h>

struct node { int data; struct node *next; };

void print_list(struct node *at) {
    for (; at != NULL; at = at->next)
        printf("%d%c", at->data, at->next ? ' ' : '\n');
}

struct node *merge_lists(struct node *xs, struct node *ys) {
    struct node *root = xs->data <= ys->data ? xs : ys;
    struct node *last_n = root;
    if (root == xs)
        xs = xs->next;
    else
        ys = ys->next;
    while (xs != NULL && ys != NULL) {
        if (xs->data <= ys->data) {
            last_n->next = xs;
            xs = xs->next;
        } else {
            last_n->next = ys;
            ys = ys->next;
        }
        last_n = last_n->next;
    }
    last_n->next = xs != NULL ? xs : ys;
    return root;
}

int main(void) {
    struct node a2 = {12, NULL}, a1 = {5, &a2};
    struct node b2 = {20, NULL}, b1 = {8, &b2};
    struct node c1 = {31, NULL};
    print_list(merge_lists(&a1, &b1));
    print_list(merge_lists(&c1, NULL));
    printf("done\n");
    return 0;
}"""

FIX_BACK = r"""#include <stdio.h>

void merge_runs(int *vals, int start, int cut, int stop, int *spare) {
    int lft = start, rgt = cut, put = start;
    while (lft < cut && rgt < stop) {
        if (vals[rgt] < vals[lft])
            spare[put++] = vals[rgt++];
        else
            spare[put++] = vals[lft++];
    }
    while (lft < cut)
        spare[put++] = vals[lft++];
    while (rgt < stop)
        spare[put++] = vals[rgt++];
    for (put = start; put < stop - 1; put++)
        vals[put] = spare[put];
}

int main(void) {
    int run[7] = {13, 64, 17, 22, 29, 41, 58};
    int spare[7];
    merge_runs(run, 0, 2, 7, spare);
    for (int show = 0; show < 7; show++)
        printf("%d ", run[show]);
    printf("\n");
    return 0;
}"""

FIX_HALF = r"""#include <stdio.h>

void merge_runs(int *vals, int start, int cut, int stop, int *spare) {
    int lft = start, rgt = cut, put = start;
    while (lft < cut && rgt < stop) {
        if (vals[rgt] < vals[lft])
            spare[put++] = vals[rgt++];
        else
            spare[put++] = vals[lft++];
    }
    while (lft < cut)
        spare[put++] = vals[lft++];
    while (rgt < stop)
        spare[put++] = vals[rgt++];
    for (put = start; put < stop; put++)
        vals[put] = spare[put];
}

void merge_sort(int *vals, int start, int stop, int *spare) {
    if (stop - start < 2)
        return;
    int cut = (start + stop) / 2;
    merge_sort(vals, start, cut, spare);
    merge_sort(vals, cut + 1, stop, spare);
    merge_runs(vals, start, cut, stop, spare);
}

int main(void) {
    int run[7] = {89, 42, 55, 77, 13, 69, 41};
    int spare[7];
    merge_sort(run, 0, 7, spare);
    for (int show = 0; show < 7; show++)
        printf("%d ", run[show]);
    printf("\n");
    return 0;
}"""

FIX_CUTOFF = r"""#include <stdio.h>

void swap_cells(int *p, int *q) {
    int hold = *p;
    *p = *q;
    *q = hold;
}

void insertion_sort(int *vals, int start, int stop) {
    for (int at = start + 1; at < stop; at++) {
        int held = vals[at];
        int hole = at;
        while (hole > start && vals[hole - 1] > held) {
            vals[hole] = vals[hole - 1];
            hole--;
        }
        vals[hole] = held;
    }
}

int split(int *vals, int start, int stop) {
    int pv = vals[start];
    int lft = start + 1;
    int rgt = stop - 1;
    while (lft <= rgt) {
        while (lft <= rgt && vals[lft] < pv)
            lft++;
        while (lft <= rgt && vals[rgt] > pv)
            rgt--;
        if (lft <= rgt) {
            swap_cells(&vals[lft], &vals[rgt]);
            lft++;
            rgt--;
        }
    }
    swap_cells(&vals[start], &vals[rgt]);
    return rgt;
}

void quick_sort(int *vals, int start, int stop) {
    if (stop - start <= 3) {
        insertion_sort(vals, start, stop - 1);
        return;
    }
    int p = split(vals, start, stop);
    quick_sort(vals, start, p);
    quick_sort(vals, p + 1, stop);
}

int main(void) {
    int run[9] = {18, 78, 36, 6, 32, 57, 40, 28, 54};
    quick_sort(run, 0, 9);
    for (int show = 0; show < 9; show++)
        printf("%d ", run[show]);
    printf("\n");
    return 0;
}"""

FIX_PIVOT = r"""#include <stdio.h>

void swap_cells(int *p, int *q) {
    int hold = *p;
    *p = *q;
    *q = hold;
}

int split(int *vals, int start, int stop) {
    int pv = vals[start];
    int lft = start + 1;
    int rgt = stop - 1;
    while (lft <= rgt) {
        while (lft <= rgt && vals[lft] < pv)
            lft++;
        while (lft <= rgt && vals[rgt] > pv)
            rgt--;
        if (lft <= rgt) {
            swap_cells(&vals[lft], &vals[rgt]);
            lft++;
            rgt--;
        }
    }
    swap_cells(&vals[start], &vals[lft]);
    return rgt;
}

int main(void) {
    int run[9] = {45, 72, 18, 91, 33, 60, 27, 54, 80};
    int p = split(run, 0, 9);
    printf("%d:", p);
    for (int show = 0; show < 9; show++)
        printf(" %d", run[show]);
    printf("\n");
    return 0;
}"""

# Records, to show that the exam's partition can reorder equal keys.
REC_SPLIT = r"""struct rec { int key; char tag; };

int split_rec(struct rec *rows, int start, int stop) {
    int pv = rows[start].key;
    int lft = start + 1;
    int rgt = stop - 1;
    while (lft <= rgt) {
        while (lft <= rgt && rows[lft].key < pv)
            lft++;
        while (lft <= rgt && rows[rgt].key > pv)
            rgt--;
        if (lft <= rgt) {
            struct rec hold = rows[lft];
            rows[lft] = rows[rgt];
            rows[rgt] = hold;
            lft++;
            rgt--;
        }
    }
    struct rec hold = rows[start];
    rows[start] = rows[rgt];
    rows[rgt] = hold;
    return rgt;
}"""

# Run the partition on these 8 values for the trace card. The median of 30, 62 and 55 is 55, the last one.
TRACE_DATA = "int run[8] = {30, 12, 85, 47, 62, 18, 71, 55};\nint n = 8;\n"
SPLIT_SHOW = SPLIT + "\n\n" + SHOW

ITEMS = [
    # ---- mcq ------------------------------------------------------------------------
    dict(id="r11.pivot-median", see="r11.pivot", t="mcq",
         q="Quick sort chooses the median of the first, the middle and the last value of a range as its pivot. "
           "The middle of the range <code>[0, 9)</code> is index <code>(0 + 9) / 2</code>. "
           "Which value is the pivot for <code>40 83 29 16 57 72 95 11 63</code>?",
         opts=["57", "40", "63", "83"], a=0,
         proof=dict(code=prog(MEDIAN, "int run[9] = {40, 83, 29, 16, 57, 72, 95, 11, 63};\nprintf(\"%d\\n\", run[med_idx(run, 0, 9)]);"),
                    stdout="57")),
    dict(id="r11.merge-trace", see="r11.merge", t="mcq",
         q="<code>merge_runs(run, 0, 3, 6, spare)</code> is called on <code>19 5 13 9 17 3</code>. Neither half is sorted. "
           "What does <code>run</code> hold afterwards?",
         code=MERGE.replace("int merges, looks;\n\n", "").replace("    merges++;\n", "").replace("        looks++;\n", ""),
         opts=["9 17 3 19 5 13", "3 5 9 13 17 19", "19 5 13 9 17 3", "9 17 3 5 13 19"], a=0,
         proof=dict(code=prog(MERGE + "\n\n" + SHOW, "int run[6] = {19, 5, 13, 9, 17, 3};\nint spare[6];\nmerge_runs(run, 0, 3, 6, spare);\nshow(run, 6);"),
                    stdout="9 17 3 19 5 13")),
    dict(id="r11.merge-calls", see="r11.msort-cost", t="mcq",
         q="Merge sort splits a range until it holds one value, then merges back. How many times does it call <code>merge_runs</code> "
           "when it sorts 16 values?",
         opts=["15", "16", "31", "4"], a=0,
         proof=dict(code=prog(MSORT, "int run[16];\nint spare[16];\nfor (int at = 0; at < 16; at++)\n    run[at] = (at * 7) % 16;\n"
                                     "merge_sort(run, 0, 16, spare);\nprintf(\"%d\\n\", merges);"), stdout="15")),

    # ---- multi ----------------------------------------------------------------------
    dict(id="r11.merge-claims", see="r11.merge", t="multi",
         q="<code>merge_runs(vals, start, cut, stop, spare)</code> merges the ranges <code>[start, cut)</code> and <code>[cut, stop)</code>. "
           "A tie takes the left value. Which statements are true? Choose all that apply.",
         opts=["If both halves are sorted, the merged range is sorted",
               "Merging two sorted halves of 4 values each makes at most 7 comparisons",
               "If every left value is smaller than every right value, the merge makes as many comparisons as the left half has values",
               "If the left half is not sorted, the merged range is still sorted",
               "Taking the right value on a tie keeps equal keys in their original order"],
         a=[0, 1, 2],
         proofs=[
             dict(code=prog(MERGE + "\n\n" + SHOW, "int run[8] = {12, 35, 51, 70, 20, 33, 64, 90};\nint spare[8];\nmerge_runs(run, 0, 4, 8, spare);\nshow(run, 8);"),
                  stdout="12 20 33 35 51 64 70 90"),
             dict(code=prog(MERGE, "int run[8] = {12, 35, 51, 70, 20, 33, 64, 90};\nint spare[8];\nmerge_runs(run, 0, 4, 8, spare);\nprintf(\"%d\\n\", looks);"),
                  stdout="7"),
             dict(code=prog(MERGE, "int run[8] = {12, 15, 18, 21, 40, 43, 47, 50};\nint spare[8];\nmerge_runs(run, 0, 4, 8, spare);\nprintf(\"%d\\n\", looks);"),
                  stdout="4"),
             dict(code=prog(MERGE + "\n\n" + SHOW, "int run[6] = {34, 12, 26, 18, 29, 41};\nint spare[6];\nmerge_runs(run, 0, 3, 6, spare);\nshow(run, 6);"),
                  stdout="18 29 34 12 26 41"),
             dict(code=prog(r"""struct rec { int key; char tag; };

void merge_right_first(struct rec *rows, int start, int cut, int stop, struct rec *spare) {
    int lft = start, rgt = cut, put = start;
    while (lft < cut && rgt < stop) {
        if (rows[rgt].key <= rows[lft].key)
            spare[put++] = rows[rgt++];
        else
            spare[put++] = rows[lft++];
    }
    while (lft < cut)
        spare[put++] = rows[lft++];
    while (rgt < stop)
        spare[put++] = rows[rgt++];
    for (put = start; put < stop; put++)
        rows[put] = spare[put];
}""", "struct rec rows[5] = {{3, 'a'}, {8, 'b'}, {3, 'c'}, {8, 'd'}, {9, 'e'}};\nstruct rec spare[5];\nint cut = 2;\nmerge_right_first(rows, 0, cut, 5, spare);\n"
      "for (int at = 0; at < 5; at++)\n    putchar(rows[at].tag);\nputchar('\\n');"), stdout="cadbe"),
         ]),
    dict(id="r11.partition-trace", see="r11.partition", t="multi",
         q="<code>split(run, 0, n)</code> partitions the range <code>[0, 8)</code> of <code>30 12 85 47 62 18 71 55</code>. "
           "The pivot is the median of the first, middle and last values, moved to the front first. Which statements are true? Choose all that apply.",
         code=SPLIT.split("int swaps, last_lft;\n\n")[1].replace("    last_lft = lft;\n", "").replace("            swaps++;\n", ""),
         opts=["The pivot is 55",
               "<code>split</code> returns 4",
               "The loop swaps two pairs",
               "When the loops end, <code>lft</code> is 4",
               "The values left of the pivot are in ascending order"],
         a=[0, 1, 2],
         proofs=[
             dict(code=prog(SPLIT, "int run[8] = {30, 12, 85, 47, 62, 18, 71, 55};\nint n = 8;\nprintf(\"%d\\n\", run[med_idx(run, 0, n)]);"), stdout="55"),
             dict(code=prog(SPLIT, "int run[8] = {30, 12, 85, 47, 62, 18, 71, 55};\nint n = 8;\nprintf(\"%d\\n\", split(run, 0, n));"), stdout="4"),
             dict(code=prog(SPLIT, "int run[8] = {30, 12, 85, 47, 62, 18, 71, 55};\nint n = 8;\nsplit(run, 0, n);\nprintf(\"%d\\n\", swaps);"), stdout="2"),
             dict(code=prog(SPLIT, "int run[8] = {30, 12, 85, 47, 62, 18, 71, 55};\nint n = 8;\nsplit(run, 0, n);\nprintf(\"%d\\n\", last_lft);"), stdout="5"),
             dict(code=prog(SPLIT_SHOW, "int run[8] = {30, 12, 85, 47, 62, 18, 71, 55};\nint n = 8;\nsplit(run, 0, n);\nshow(run, 4);"), stdout="18 12 30 47"),
         ]),
    dict(id="r11.worst-inputs", see="r11.quick-cost", t="multi",
         q="Quick sort takes the <b>first</b> value of each range as its pivot, with the partition of the lesson. "
           "Which inputs of 64 values make it compare about n²/2 times? Choose all that apply.",
         opts=["The values already in ascending order",
               "The values in descending order",
               "Every value equal",
               "A shuffled order"],
         a=[0, 1],
         proofs=[
             dict(code=prog(FIRST_PIVOT, "int run[64];\nfor (int at = 0; at < 64; at++)\n    run[at] = at;\nquick_first(run, 0, 64);\nprintf(\"%d\\n\", cmp_count);"),
                  stdout="2079"),
             dict(code=prog(FIRST_PIVOT, "int run[64];\nfor (int at = 0; at < 64; at++)\n    run[at] = 64 - at;\nquick_first(run, 0, 64);\nprintf(\"%d\\n\", cmp_count);"),
                  stdout="2047"),
             dict(code=prog(FIRST_PIVOT, "int run[64];\nfor (int at = 0; at < 64; at++)\n    run[at] = 7;\nquick_first(run, 0, 64);\nprintf(\"%d\\n\", cmp_count);"),
                  stdout="270"),
             dict(code=prog(FIRST_PIVOT, "int run[64];\nfor (int at = 0; at < 64; at++)\n    run[at] = (at * 37) % 64;\nquick_first(run, 0, 64);\nprintf(\"%d\\n\", cmp_count);"),
                  stdout="416"),
         ]),

    # ---- out ------------------------------------------------------------------------
    dict(id="r11.merge-rows", see="r11.msort", t="out",
         q="What does this print? The row is printed at the end of each merge.", code=MERGE_ROWS, a="48 15 72 31 9 56\n15 48 72 31 9 56\n15 48 72 31 9 56\n15 48 72 9 31 56\n9 15 31 48 56 72"),
    dict(id="r11.partition-rows", see="r11.partition", t="out",
         q="What does this print?", code=SPLIT_ROWS, a="swap 1 and 7\nswap 3 and 4\npivot at 3: 22 29 14 36 58 90 45 71 63"),
    dict(id="r11.quick-rows", see="r11.quick", t="out",
         q="What does this print? <code>split</code> uses the first value of the range as the pivot.", code=QUICK_ROWS, a="pivot 44 at 4\npivot 9 at 0\npivot 18 at 1\npivot 35 at 3\npivot 51 at 5\n9 18 27 35 44 51 63"),
    dict(id="r11.few-args", see="r11.partition", t="out", code=FEW_ARGS, a="", fails="compile",
         line=ln(FEW_ARGS, "int p = split(run, 5);")),
    dict(id="r11.null-spare", see="r11.merge", t="out", code=NULL_SPARE, a="9 17\n", fails="runtime",
         line=ln(NULL_SPARE, "spare[put++] = vals[lft++];")),
    dict(id="r11.empty-list", see="r11.merge", t="out", code=EMPTY_LIST, a="5 8 12 20\n", fails="runtime",
         line=ln(EMPTY_LIST, "struct node *root = xs->data <= ys->data ? xs : ys;")),

    # ---- fixline --------------------------------------------------------------------
    dict(id="r11.fix-copy-back", see="r11.merge", t="fixline",
         q="<code>merge_runs</code> merges the sorted ranges <code>[0, 2)</code> and <code>[2, 7)</code>, so the program should print "
           "<code>13 17 22 29 41 58 64</code>. It prints a different row. One line is wrong.",
         code=FIX_BACK, bad=ln(FIX_BACK, "put < stop - 1"), fix="for (put = start; put < stop; put++)",
         expect="13 17 22 29 41 58 64", broken=dict(stdout="13 17 22 29 41 58 58")),
    dict(id="r11.fix-half", see="r11.msort", t="fixline",
         q="<code>merge_sort</code> sorts the half-open range <code>[0, 7)</code>, so the program should print <code>13 41 42 55 69 77 89</code>. "
           "It prints a different row. One line is wrong.",
         code=FIX_HALF, bad=ln(FIX_HALF, "merge_sort(vals, cut + 1, stop, spare);"), fix="merge_sort(vals, cut, stop, spare);",
         expect="13 41 42 55 69 77 89", broken=dict(stdout="42 55 77 13 69 41 89")),
    dict(id="r11.fix-cutoff", see="r11.quick", t="fixline",
         q="<code>quick_sort</code> hands any range of 3 values or fewer to <code>insertion_sort</code>. The program should print "
           "<code>6 18 28 32 36 40 54 57 78</code>. It prints a different row. One line is wrong.",
         code=FIX_CUTOFF, bad=ln(FIX_CUTOFF, "insertion_sort(vals, start, stop - 1);"), fix="insertion_sort(vals, start, stop);",
         expect="6 18 28 32 36 40 54 57 78", broken=dict(stdout="6 18 32 28 36 54 40 57 78")),
    dict(id="r11.fix-pivot-home", see="r11.partition", t="fixline",
         q="<code>split</code> puts the pivot in its final place and returns that index. The program should print "
           "<code>3: 33 27 18 45 91 60 72 54 80</code>. It prints a different line. One line is wrong.",
         code=FIX_PIVOT, bad=ln(FIX_PIVOT, "swap_cells(&vals[start], &vals[lft]);"), fix="swap_cells(&vals[start], &vals[rgt]);",
         expect="3: 33 27 18 45 91 60 72 54 80", broken=dict(stdout="3: 91 27 18 33 45 60 72 54 80")),

    # ---- code -----------------------------------------------------------------------
    dict(id="r11.code-merge-two", see="r11.merge", t="code",
         q="Write <code>void merge_two(const int *lhs, int nl, const int *rhs, int nr, int *out)</code>: <code>lhs</code> holds <code>nl</code> values "
           "and <code>rhs</code> holds <code>nr</code>, each in ascending order. Write all <code>nl + nr</code> values into <code>out</code> in ascending order. "
           "Compare the two fronts and copy the smaller, taking the left one on a tie; then copy what is left of the side that did not run out. "
           "Either side may be empty.",
         a="void merge_two(const int *lhs, int nl, const int *rhs, int nr, int *out)\n{\n    int ia = 0, ib = 0, put = 0;\n"
           "    while (ia < nl && ib < nr) {\n        if (rhs[ib] < lhs[ia])\n            out[put++] = rhs[ib++];\n        else\n"
           "            out[put++] = lhs[ia++];\n    }\n    while (ia < nl)\n        out[put++] = lhs[ia++];\n    while (ib < nr)\n"
           "        out[put++] = rhs[ib++];\n}",
         test=harness(SHOW, "int one[4] = {12, 30, 30, 71};\nint two[3] = {5, 30, 90};\nint out[7];\nmerge_two(one, 4, two, 3, out);\nshow(out, 7);\n"
                            "merge_two(one, 4, two, 0, out);\nshow(out, 4);\nmerge_two(one, 0, two, 3, out);\nshow(out, 3);\n"
                            "merge_two(two, 3, one, 4, out);\nshow(out, 7);"),
         expect="5 12 30 30 30 71 90\n12 30 30 71\n5 30 90\n5 12 30 30 30 71 90"),
    dict(id="r11.code-merge-sort", see="r11.msort", t="code",
         q="<code>merge_runs(vals, start, cut, stop, spare)</code> is given: it merges the sorted ranges <code>[start, cut)</code> and <code>[cut, stop)</code> "
           "of <code>vals</code> back into <code>vals</code>, using <code>spare</code> as scratch space. "
           "Write <code>void merge_sort(int *vals, int start, int stop, int *spare)</code>: sort the half-open range <code>[start, stop)</code> in ascending order. "
           "A range of 0 or 1 values is already sorted.",
         a="void merge_sort(int *vals, int start, int stop, int *spare)\n{\n    if (stop - start < 2)\n        return;\n"
           "    int cut = (start + stop) / 2;\n    merge_sort(vals, start, cut, spare);\n    merge_sort(vals, cut, stop, spare);\n"
           "    merge_runs(vals, start, cut, stop, spare);\n}",
         test=harness(MERGE.replace("int merges, looks;\n\n", "").replace("    merges++;\n", "").replace("        looks++;\n", "") + "\n\n" + SHOW,
                      "int a1[9] = {64, 21, 45, 21, 8, 53, 77, 30, 12};\nint a2[5] = {14, 22, 31, 47, 58};\nint a3[1] = {6};\nint spare[9];\n"
                      "merge_sort(a1, 0, 9, spare);\nshow(a1, 9);\nmerge_sort(a2, 0, 5, spare);\nshow(a2, 5);\nmerge_sort(a3, 0, 1, spare);\nshow(a3, 1);\n"
                      "int a4[6] = {90, 80, 70, 60, 50, 40};\nmerge_sort(a4, 1, 5, spare);\nshow(a4, 6);"),
         expect="8 12 21 21 30 45 53 64 77\n14 22 31 47 58\n6\n90 50 60 70 80 40"),
    dict(id="r11.code-three-way", see="r11.three-way", t="code",
         q="Write <code>void split3(int *vals, int n, int pv, int *lt, int *gt)</code>: rearrange <code>vals[0..n-1]</code> in one scan so that "
           "<code>vals[0..*lt-1]</code> are all smaller than <code>pv</code>, <code>vals[*lt..*gt]</code> are all equal to <code>pv</code>, and "
           "<code>vals[*gt+1..n-1]</code> are all larger. Store the two boundaries in <code>*lt</code> and <code>*gt</code>. "
           "Keep three regions: smaller, equal and larger, with the unexamined values between the equal and the larger ones.",
         a="void split3(int *vals, int n, int pv, int *lt, int *gt)\n{\n    int small_end = 0;\n    int at = 0;\n    int large_end = n - 1;\n    while (at <= large_end) {\n"
           "        if (vals[at] < pv) {\n            int hold = vals[small_end];\n            vals[small_end++] = vals[at];\n            vals[at++] = hold;\n"
           "        } else if (vals[at] > pv) {\n            int hold = vals[large_end];\n            vals[large_end--] = vals[at];\n            vals[at] = hold;\n"
           "        } else\n            at++;\n    }\n    *lt = small_end;\n    *gt = large_end;\n}",
         test=harness("", "int run[10] = {44, 13, 44, 71, 8, 44, 90, 25, 44, 60};\nint lt, gt;\nsplit3(run, 10, 44, &lt, &gt);\n"
                          "int ok = 1;\nfor (int at = 0; at < 10; at++) {\n    if (at < lt && !(run[at] < 44))\n        ok = 0;\n"
                          "    if (at >= lt && at <= gt && run[at] != 44)\n        ok = 0;\n    if (at > gt && !(run[at] > 44))\n        ok = 0;\n}\n"
                          "printf(\"%d %d %d\\n\", lt, gt, ok);\nint none[3] = {8, 19, 14};\nsplit3(none, 3, 11, &lt, &gt);\nprintf(\"%d %d\\n\", lt, gt);\n"
                          "int all[3] = {64, 64, 64};\nsplit3(all, 3, 64, &lt, &gt);\nprintf(\"%d %d\\n\", lt, gt);"),
         expect="3 6 1\n1 0\n0 2"),
    dict(id="r11.code-median", see="r11.pivot", t="code",
         q="Write <code>int med_idx(const int *vals, int start, int stop)</code>: return the <b>index</b> of the median of the three values "
           "<code>vals[start]</code>, <code>vals[(start + stop) / 2]</code> and <code>vals[stop - 1]</code>. The three values are distinct. "
           "The range holds at least 3 values.",
         a="int med_idx(const int *vals, int start, int stop)\n{\n    int f = start, m = (start + stop) / 2, l = stop - 1;\n"
           "    int va = vals[f], vb = vals[m], vc = vals[l];\n    if ((va < vb && vb < vc) || (vc < vb && vb < va))\n        return m;\n"
           "    if ((vb < va && va < vc) || (vc < va && va < vb))\n        return f;\n    return l;\n}",
         test=harness("", "int run[9] = {40, 83, 29, 16, 57, 72, 95, 11, 63};\nint back[5] = {50, 10, 30, 20, 40};\n"
                          "printf(\"%d %d %d\\n\", med_idx(run, 0, 9), med_idx(run, 1, 8), med_idx(back, 0, 5));\n"
                          "int up[3] = {15, 25, 35}, down[3] = {95, 55, 25}, bent[3] = {72, 11, 43};\n"
                          "printf(\"%d %d %d\\n\", med_idx(up, 0, 3), med_idx(down, 0, 3), med_idx(bent, 0, 3));"),
         expect="4 4 4\n1 1 2"),
]
