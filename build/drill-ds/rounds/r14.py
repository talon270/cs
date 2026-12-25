"""
ROUND 14 · DS DRILL · heaps, heap sort and priority queues (CSD102 outline, week 13;
no lecture on disk)
The heap as heap complete tree in an array, the index arithmetic, sift up for insert,
sift down for remove-max, building heap heap bottom up, heap sort in place, and the
priority queue the heap is built for.

  · ITEMS    17 cards: 4 mcq, 3 multi, 4 out (1 compile error, 1 run-time error),
             2 fixline, 4 code; item schema as PLAN-ds-drill.md B1 settles it

No lecture carries this round (PLAN-ds-drill.md A1): the outline lists heap sort and
priority queues in week 13, and the slides name heap sort only in heap comparison row.
The round teaches the textbook algorithm, so heap card proves what its program does, but
not that the course will teach it the same way. Conventions: heap max-heap, indices from
0, children of i here 2i + 1 and 2i + 2, parent here (i - 1) / 2; heap sort builds the
heap bottom up and sorts into increasing order.

Programs carry no comments: build/drill_ds.py's copy check reads comment words.
"""

from __future__ import annotations


def ln(code: str, needle: str, nth: int = 1) -> int:
    """The 1-based number of the nth line holding needle: a card's line numbers are
    counted by the program, so a miscount cannot ship."""
    return [i for i, l in enumerate(code.split("\n"), 1) if needle in l][nth - 1]


def ind(text: str) -> str:
    return "".join(("    " + l if l else l) + "\n" for l in text.strip("\n").split("\n"))


KIT = r"""
int swaps = 0;

void trade(int heap[], int one, int two) {
    int keep = heap[one];
    heap[one] = heap[two];
    heap[two] = keep;
    swaps++;
}

void sift_up(int heap[], int here) {
    while (here != 0 && heap[(here - 1) / 2] < heap[here]) {
        trade(heap, here, (here - 1) / 2);
        here = (here - 1) / 2;
    }
}

void sift_down(int heap[], int n, int here) {
    for (;;) {
        int big = here, left = 2 * here + 1, right = 2 * here + 2;
        if (left < n && heap[left] > heap[big])
            big = left;
        if (right < n && heap[right] > heap[big])
            big = right;
        if (big == here)
            return;
        trade(heap, here, big);
        here = big;
    }
}

void heapify(int heap[], int n) {
    for (int here = n / 2; here >= 0; here--)
        sift_down(heap, n, here);
}

int take_max(int heap[], int *n) {
    int top = heap[0];
    (*n)--;
    heap[0] = heap[*n];
    sift_down(heap, *n, 0);
    return top;
}

void put(int heap[], int *n, int key) {
    heap[*n] = key;
    sift_up(heap, *n);
    (*n)++;
}

void heap_sort(int heap[], int n) {
    heapify(heap, n);
    for (int end = n - 1; end > 0; end--) {
        trade(heap, 0, end);
        sift_down(heap, end, 0);
    }
}

int heap_ok(const int heap[], int n) {
    for (int here = 1; here < n; here++)
        if (heap[(here - 1) / 2] < heap[here])
            return 0;
    return 1;
}

void list(const int heap[], int n) {
    for (int here = 0; here < n; here++)
        printf("%d ", heap[here]);
    printf("\n");
}
"""

# Heap sort on keys of the form key * 10 + arrival, comparing the key alone (a / 10),
# so the last digit shows whether two equal keys kept their order.
STABLE = r"""
void sink_tens(int heap[], int n, int here) {
    for (;;) {
        int big = here, left = 2 * here + 1, right = 2 * here + 2;
        if (left < n && heap[left] / 10 > heap[big] / 10)
            big = left;
        if (right < n && heap[right] / 10 > heap[big] / 10)
            big = right;
        if (big == here)
            return;
        int keep = heap[here];
        heap[here] = heap[big];
        heap[big] = keep;
        here = big;
    }
}

void by_tens(int heap[], int n) {
    for (int here = n / 2; here >= 0; here--)
        sink_tens(heap, n, here);
    for (int end = n - 1; end > 0; end--) {
        int keep = heap[0];
        heap[0] = heap[end];
        heap[end] = keep;
        sink_tens(heap, end, 0);
    }
}
"""


def prog(funcs: str, body: str) -> str:
    """A proof program: some helpers and a main that builds heaps and prints."""
    return ("#include <stdio.h>\n\n" + funcs.strip("\n") + "\n\nint main(void) {\n" + ind(body)
            + "    return 0;\n}\n")


# ---- cards that show a whole program ----------------------------------------------------

UP_TRACE = r"""#include <stdio.h>

int main(void)
{
    int heap[8], size = 0;
    int keys[] = {27, 64, 19, 52, 81, 36};
    for (int turn = 0; turn < 6; turn++) {
        int here = size++;
        heap[here] = keys[turn];
        while (here > 0 && heap[(here - 1) / 2] < heap[here]) {
            int parent = (here - 1) / 2, keep = heap[parent];
            heap[parent] = heap[here];
            heap[here] = keep;
            here = parent;
        }
        for (int cell = 0; cell < size; cell++)
            printf("%d ", heap[cell]);
        printf("\n");
    }
    return 0;
}"""

SORT_PASSES = r"""#include <stdio.h>

void sink(int heap[], int n, int here)
{
    while (2 * here + 1 < n) {
        int kid = 2 * here + 1;
        if (kid + 1 < n && heap[kid + 1] > heap[kid])
            kid++;
        if (heap[here] >= heap[kid])
            return;
        int keep = heap[here];
        heap[here] = heap[kid];
        heap[kid] = keep;
        here = kid;
    }
}

int main(void)
{
    int heap[] = {46, 17, 73, 38, 59, 12, 29};
    int n = 7;
    for (int here = n / 2; here >= 0; here--)
        sink(heap, n, here);
    for (int end = n - 1; end >= n - 3; end--) {
        int keep = heap[0];
        heap[0] = heap[end];
        heap[end] = keep;
        sink(heap, end, 0);
        for (int cell = 0; cell < n; cell++)
            printf("%d ", heap[cell]);
        printf("\n");
    }
    return 0;
}"""

ARRAY_COPY = r"""#include <stdio.h>

struct heap { int keys[8]; int size; };

int main(void)
{
    struct heap full = {{93, 71, 86, 24, 65}, 5};
    struct heap copy;
    copy.keys = full.keys;
    copy.size = full.size;
    printf("%d %d\n", copy.keys[0], copy.size);
    return 0;
}"""

NULL_HEAP = r"""#include <stdio.h>

struct heap { int keys[8]; int size; };

struct heap *busier(struct heap *one, struct heap *two)
{
    if (one->size > two->size)
        return one;
    if (two->size > one->size)
        return two;
    return NULL;
}

int main(void)
{
    struct heap jobs = {{58, 31, 42}, 3};
    struct heap mail = {{77, 18}, 2};
    struct heap late = {{64, 29}, 2};
    printf("%d\n", busier(&jobs, &mail)->keys[0]);
    printf("%d\n", busier(&mail, &late)->keys[0]);
    return 0;
}"""

FIX_LEFT = r"""#include <stdio.h>

void sift_down(int heap[], int n, int here)
{
    for (;;) {
        int big = here, left = 2 * here, right = left + 1;
        if (left < n && heap[left] > heap[big])
            big = left;
        if (right < n && heap[right] > heap[big])
            big = right;
        if (big == here)
            return;
        int keep = heap[here];
        heap[here] = heap[big];
        heap[big] = keep;
        here = big;
    }
}

int main(void)
{
    int heap[] = {15, 42, 8, 33, 61, 27, 50};
    for (int here = 2; here >= 0; here--)
        sift_down(heap, 7, here);
    for (int cell = 0; cell < 7; cell++)
        printf("%d ", heap[cell]);
    printf("\n");
    return 0;
}"""

FIX_SORT = r"""#include <stdio.h>

void sift_down(int heap[], int n, int here)
{
    for (;;) {
        int big = here, left = 2 * here + 1, right = 2 * here + 2;
        if (left < n && heap[left] > heap[big])
            big = left;
        if (right < n && heap[right] > heap[big])
            big = right;
        if (big == here)
            return;
        int keep = heap[here];
        heap[here] = heap[big];
        heap[big] = keep;
        here = big;
    }
}

int main(void)
{
    int heap[] = {34, 81, 16, 57, 23, 68};
    int n = 6;
    for (int here = n / 2; here >= 0; here--)
        sift_down(heap, n, here);
    for (int end = n - 1; end > 0; end--) {
        int keep = heap[0];
        heap[0] = heap[end];
        heap[end] = keep;
        sift_down(heap, n, 0);
    }
    for (int cell = 0; cell < n; cell++)
        printf("%d ", heap[cell]);
    printf("\n");
    return 0;
}"""


def harness(funcs: str, body: str) -> str:
    return ("#include <stdio.h>\n\n" + (funcs.strip("\n") + "\n\n" if funcs else "") + "{a}\n\nint main(void) {\n"
            + ind(body) + "    return 0;\n}\n")


SHOW = r"""
void list(const int heap[], int n) {
    for (int here = 0; here < n; here++)
        printf("%d ", heap[here]);
    printf("\n");
}
"""

GIVEN_DOWN = r"""
void sift_down(int heap[], int n, int here) {
    for (;;) {
        int big = here, left = 2 * here + 1, right = 2 * here + 2;
        if (left < n && heap[left] > heap[big])
            big = left;
        if (right < n && heap[right] > heap[big])
            big = right;
        if (big == here)
            return;
        int keep = heap[here];
        heap[here] = heap[big];
        heap[big] = keep;
        here = big;
    }
}
""" + SHOW

ITEMS = [
    # ---- mcq ------------------------------------------------------------------------
    dict(id="r14.parent-of", see="r14.shape", t="mcq",
         q="A heap is stored in an array from index 0. Which index holds the <b>parent</b> of the key at index 13?",
         opts=["6", "7", "5", "12"], a=0,
         proof=dict(code=prog("", 'int here = 13, up = (here - 1) / 2;\nprintf("%d %d %d\\n", up, 2 * up + 1, 2 * up + 2);'),
                    stdout="6 13 14")),
    dict(id="r14.build-result", see="r14.build", t="mcq",
         q="The array <code>15 38 23 59 9 42 64 31</code> is made into a max-heap bottom up: sift down each index from "
           "<code>n / 2 − 1</code> down to 0. What is the array afterwards?",
         opts=["64 59 42 38 9 15 23 31", "64 59 42 31 9 15 23 38", "64 38 59 31 9 42 23 15", "64 59 23 38 9 42 15 31"], a=0,
         proof=dict(code=prog(KIT, "int heap[] = {15, 38, 23, 59, 9, 42, 64, 31};\nheapify(heap, 8);\nlist(heap, 8);"),
                    stdout="64 59 42 38 9 15 23 31")),
    dict(id="r14.after-take", see="r14.down", t="mcq",
         q="The max-heap <code>74 62 35 26 49 18</code> loses its largest key: the last key moves to index 0 and sifts down. "
           "What is the array of the five keys left?",
         opts=["62 49 35 26 18", "62 35 49 26 18", "62 26 35 18 49", "18 62 35 26 49"], a=0,
         proof=dict(code=prog(KIT, "int heap[] = {74, 62, 35, 26, 49, 18};\nint n = 6;\nprintf(\"%d | \", take_max(heap, &n));\nlist(heap, n);"),
                    stdout="74 | 62 49 35 26 18")),
    dict(id="r14.which-heap", see="r14.shape", t="mcq",
         q="Which array, read from index 0, is a max-heap?",
         opts=["91 66 83 24 51 79", "91 66 83 70 51 79", "91 83 66 51 24 79", "66 91 83 24 51 79"], a=0,
         proof=dict(code=prog(KIT, "int rows[4][6] = {{91, 66, 83, 24, 51, 79}, {91, 66, 83, 70, 51, 79},\n"
                                   "                   {91, 83, 66, 51, 24, 79}, {66, 91, 83, 24, 51, 79}};\n"
                                   "for (int row = 0; row < 4; row++)\n    printf(\"%d\", heap_ok(rows[row], 6));\nprintf(\"\\n\");"),
                    stdout="1000")),

    # ---- multi ----------------------------------------------------------------------
    dict(id="r14.heap-facts", see="r14.shape", t="multi",
         q="The keys of a max-heap are distinct and stored from index 0. Which statements are true? Choose all that apply.",
         opts=["The largest key is at index 0",
               "The smallest key is at a leaf, a node with no children",
               "The array is sorted in decreasing order",
               "A heap of 10 keys has height 3, counting edges",
               "The second-largest key is always at index 1"],
         a=[0, 1, 3],
         proofs=[
             dict(code=prog(KIT, "int heap[] = {33, 7, 81, 54, 26, 90, 12, 68};\nheapify(heap, 8);\nint most = heap[0];\n"
                            "for (int here = 1; here < 8; here++)\n    if (heap[here] > most)\n        most = heap[here];\nprintf(\"%d %d\\n\", heap[0], most);"),
                  stdout="90 90"),
             dict(code=prog(KIT, "int heap[] = {33, 7, 81, 54, 26, 90, 12, 68, 45, 19};\nheapify(heap, 10);\nint least = 0;\n"
                            "for (int here = 1; here < 10; here++)\n    if (heap[here] < heap[least])\n        least = here;\n"
                            "printf(\"%d %d\\n\", least, 2 * least + 1 >= 10);"), stdout="7 1"),
             dict(code=prog(KIT, "int heap[] = {33, 7, 81, 54, 26, 90};\nheapify(heap, 6);\nlist(heap, 6);"), stdout="90 54 81 7 26 33"),
             dict(code=prog("", "int n = 10, height = 0;\nwhile ((2 << height) <= n)\n    height++;\nprintf(\"%d\\n\", height);"),
                  stdout="3"),
             dict(code=prog(KIT, "int heap[] = {33, 7, 81, 54, 26, 90};\nheapify(heap, 6);\nprintf(\"%d %d %d\\n\", heap[1], heap[2], heap[2] > heap[1]);"),
                  stdout="54 81 1"),
         ]),
    dict(id="r14.sort-facts", see="r14.sort", t="multi",
         q="Heap sort here builds a max-heap, then swaps index 0 with the last cell of the heap and sifts down, "
           "one cell shorter each time. Which statements are true? Choose all that apply.",
         opts=["It leaves the array in increasing order",
               "It is stable: two equal keys keep their order",
               "After the first swap and sift down, the largest key is in the last cell",
               "On an array that is already sorted, it moves no keys",
               "Building the heap bottom up makes fewer than n swaps, for every array of n keys"],
         a=[0, 2, 4],
         proofs=[
             dict(code=prog(KIT, "int heap[] = {52, 18, 77, 33, 64, 9, 41};\nheap_sort(heap, 7);\nlist(heap, 7);"),
                  stdout="9 18 33 41 52 64 77"),
             dict(code=prog(STABLE, "int heap[] = {51, 32, 52, 13};\nby_tens(heap, 4);\nfor (int here = 0; here < 4; here++)\n"
                            "    printf(\"%d \", heap[here]);\nprintf(\"\\n\");"), stdout="13 32 52 51"),
             dict(code=prog(KIT, "int heap[] = {52, 18, 77, 33, 64, 9, 41};\nheapify(heap, 7);\ntrade(heap, 0, 6);\nsift_down(heap, 6, 0);\nlist(heap, 7);"),
                  stdout="64 41 52 33 18 9 77"),
             dict(code=prog(KIT, "int heap[] = {12, 24, 36, 48, 60, 72, 84};\nheap_sort(heap, 7);\nprintf(\"%d\\n\", swaps);"),
                  stdout="16"),
             dict(code=prog(KIT, "int heap[1000];\nint worst = 0;\nfor (int pass = 0; pass < 3; pass++) {\n"
                            "    for (int here = 0; here < 1000; here++)\n        heap[here] = pass == 0 ? here : pass == 1 ? 1000 - here : (here * 37) % 1000;\n"
                            "    swaps = 0;\n    heapify(heap, 1000);\n    if (swaps > worst)\n        worst = swaps;\n}\n"
                            "printf(\"%d\\n\", worst < 1000);"), stdout="1"),
         ]),
    dict(id="r14.queue-claims", see="r14.queue", t="multi",
         q="A priority queue is kept as a max-heap: insert puts a key in the next cell and sifts it up; remove-max takes "
           "index 0, moves the last key there and sifts it down. Which statements are true? Choose all that apply.",
         opts=["Inserting a key larger than every key in the queue moves it to index 0",
               "Calling remove-max again and again gives the keys in decreasing order",
               "Remove-max followed by an insert of the same key always gives back the array it started from",
               "Reading the largest key without removing it reads one cell"],
         a=[0, 1, 3],
         proofs=[
             dict(code=prog(KIT, "int heap[8] = {70, 45, 61, 20, 38};\nint n = 5;\nput(heap, &n, 99);\nlist(heap, n);"),
                  stdout="99 45 70 20 38 61"),
             dict(code=prog(KIT, "int heap[8] = {0};\nint n = 0;\nint keys[] = {29, 83, 14, 56, 71, 40};\n"
                            "for (int turn = 0; turn < 6; turn++)\n    put(heap, &n, keys[turn]);\nwhile (n > 0) {\n"
                            "    int top = take_max(heap, &n);\n    printf(\"%d \", top);\n}\nprintf(\"\\n\");"), stdout="83 71 56 40 29 14"),
             dict(code=prog(KIT, "int heap[8] = {90, 80, 50, 70, 60, 40};\nint n = 6;\nint top = take_max(heap, &n);\nput(heap, &n, top);\nlist(heap, n);"),
                  stdout="90 70 80 40 60 50"),
             dict(code=prog(KIT, "int heap[8] = {80, 72, 54, 31, 66};\nprintf(\"%d\\n\", heap[0]);"), stdout="80"),
         ]),

    # ---- out ------------------------------------------------------------------------
    dict(id="r14.up-trace", see="r14.up", t="out",
         q="Each key goes into the next free cell and swaps with its parent while it is larger. What does this print?",
         code=UP_TRACE, a="27\n64 27\n64 27 19\n64 52 19 27\n81 64 19 27 52\n81 64 36 27 52 19"),
    dict(id="r14.sort-passes", see="r14.sort", t="out",
         q="This is heap sort, stopped after three passes. What does it print?",
         code=SORT_PASSES, a="59 38 46 29 17 12 73\n46 38 12 29 17 59 73\n38 29 12 17 46 59 73"),
    dict(id="r14.array-copy", see="r14.shape", t="out", code=ARRAY_COPY, a="", fails="compile",
         line=ln(ARRAY_COPY, "copy.keys = full.keys;")),
    dict(id="r14.null-heap", see="r14.queue", t="out", code=NULL_HEAP, a="58\n", fails="runtime",
         line=ln(NULL_HEAP, "busier(&mail, &late)")),

    # ---- fixline --------------------------------------------------------------------
    dict(id="r14.fix-left-child", see="r14.down", t="fixline",
         q="The heap is stored from index 0. Sifting down indices 2, 1 and 0 should give the max-heap "
           "<code>61 42 50 33 15 27 8</code>. It gives another array. One line is wrong.",
         code=FIX_LEFT, bad=ln(FIX_LEFT, "left = 2 * here, right"), fix="int big = here, left = 2 * here + 1, right = left + 1;",
         alt=["int big = here, left = here * 2 + 1, right = left + 1;"],
         expect="61 42 50 33 15 27 8", broken=dict(stdout="61 42 27 33 8 15 50")),
    dict(id="r14.fix-sort-size", see="r14.sort", t="fixline",
         q="Heap sort should print <code>16 23 34 57 68 81</code>. It prints another order. One line is wrong.",
         code=FIX_SORT, bad=ln(FIX_SORT, "sift_down(heap, n, 0);"), fix="sift_down(heap, end, 0);",
         expect="16 23 34 57 68 81", broken=dict(stdout="81 68 57 34 23 16")),

    # ---- code -----------------------------------------------------------------------
    dict(id="r14.code-sift-up", see="r14.up", t="code",
         q="Write <code>void sift_up(int heap[], int here)</code> for a max-heap stored from index 0: while the key at "
           "<code>here</code> is not at the root and is larger than its parent, swap the two and move <code>here</code> up.",
         a="void sift_up(int heap[], int here)\n{\n    while (here != 0 && heap[(here - 1) / 2] < heap[here]) {\n"
           "        int up = (here - 1) / 2, keep = heap[up];\n        heap[up] = heap[here];\n        heap[here] = keep;\n        here = up;\n    }\n}",
         test=harness(SHOW, r"""int heap[10] = {0};
int keys[] = {38, 72, 15, 90, 61, 44, 97, 8};
for (int count = 0; count < 8; count++) {
    heap[count] = keys[count];
    sift_up(heap, count);
}
list(heap, 8);
int b[4] = {50, 40, 30, 45};
sift_up(b, 3);
list(b, 4);"""),
         expect="97 72 90 38 61 15 44 8\n50 45 30 40"),
    dict(id="r14.code-sift-down", see="r14.down", t="code",
         q="Write <code>void sift_down(int heap[], int n, int here)</code> for a max-heap of <code>n</code> keys stored from index 0: "
           "while the key at <code>here</code> is smaller than its larger child, swap it with that child and follow it down. "
           "A child at an index of <code>n</code> or more does not exist.",
         a="void sift_down(int heap[], int n, int here)\n{\n    for (;;) {\n        int big = here, left = 2 * here + 1, right = 2 * here + 2;\n"
           "        if (left < n && heap[left] > heap[big])\n            big = left;\n        if (right < n && heap[right] > heap[big])\n"
           "            big = right;\n        if (big == here)\n            return;\n        int keep = heap[here];\n        heap[here] = heap[big];\n"
           "        heap[big] = keep;\n        here = big;\n    }\n}",
         test=harness(SHOW, r"""int heap[] = {12, 87, 64, 53, 79, 21, 40, 95};
sift_down(heap, 7, 0);
list(heap, 8);
int b[] = {5, 30, 20, 99};
sift_down(b, 3, 0);
list(b, 4);
int c[] = {44, 61};
sift_down(c, 2, 0);
list(c, 2);"""),
         expect="87 79 64 53 12 21 40 95\n30 5 20 99\n61 44"),
    dict(id="r14.code-heap-sort", see="r14.sort", t="code",
         q="Write <code>void heap_sort(int heap[], int n)</code> that sorts <code>heap</code> into increasing order: build a max-heap "
           "bottom up with the given <code>sift_down(heap, n, here)</code>, then repeatedly swap index 0 with the last cell of "
           "the heap and sift down the shorter heap. Touch no cell at index n or beyond.",
         a="void heap_sort(int heap[], int n)\n{\n    for (int here = n / 2; here >= 0; here--)\n        sift_down(heap, n, here);\n"
           "    for (int end = n - 1; end > 0; end--) {\n        int keep = heap[0];\n        heap[0] = heap[end];\n        heap[end] = keep;\n"
           "        sift_down(heap, end, 0);\n    }\n}",
         test=harness(GIVEN_DOWN, r"""struct { int heap[7]; int guard[3]; } box = {{48, 13, 92, 37, 70, 5, 63}, {-11, -77, -29}};
heap_sort(box.heap, 7);
list(box.heap, 7);
list(box.guard, 3);
int one[] = {42};
heap_sort(one, 1);
int twin[] = {26, 26, 9, 26};
heap_sort(twin, 4);
list(twin, 4);
printf("%d\n", one[0]);"""),
         expect="5 13 37 48 63 70 92\n-11 -77 -29\n9 26 26 26\n42"),
    dict(id="r14.code-is-heap", see="r14.shape", t="code",
         q="Write <code>int is_max_heap(const int heap[], int n)</code>: 1 if the <code>n</code> keys from index 0 form a max-heap "
           "(no key is larger than its parent), else 0. Read no cell at index n or beyond. An empty array is a heap.",
         a="int is_max_heap(const int heap[], int n)\n{\n    for (int here = 1; here < n; here++)\n        if (heap[(here - 1) / 2] < heap[here])\n"
           "            return 0;\n    return 1;\n}",
         test=harness("", r"""int good[] = {88, 47, 73, 12, 30, 66, 99};
int flat[] = {35, 35, 35};
int bad[] = {88, 47, 73, 52, 30, 66};
int low[] = {40, 51};
printf("%d %d %d %d\n", is_max_heap(good, 6), is_max_heap(good, 7), is_max_heap(flat, 3), is_max_heap(bad, 6));
printf("%d %d %d\n", is_max_heap(low, 2), is_max_heap(low, 1), is_max_heap(low, 0));"""),
         expect="1 0 1 0\n0 1 1"),
]
