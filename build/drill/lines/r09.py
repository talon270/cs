"""
LINES · C DRILL · ROUND 9 (searching and sorting)
One plain-English reading for every code line the round 9 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: linear search
    r"#include <stdio.h>":
        r"Copy in the standard header that declares `printf`. Without it, the compiler does not know `printf`.",
    r"int find(int a[], int n, int key)":
        r"Start a function `find` that returns the position of `key` in the array. `int a[]` is an array parameter: the function receives the address of the first item, not a copy. `n` says how many items to look at.",
    r"for (int i = 0; i < n; i++)":
        r"Visit each position from 0 to `n - 1`, one at a time. `i` is the position. This is the whole cost of linear search: up to `n` looks.",
    r"if (a[i] == key)":
        r"Test the item at position `i`. `a[i]` is the item at that position. `==` compares it with the value you want.",
    r"return i;         /* first match wins */":
        r"Stop at the first match and give back its position. `return` leaves the function at once, so the loop never looks at later items.",
    r"return -1;                /* only reached when nothing matched */":
        r"Report 'not found'. -1 is never a real position, so the caller can tell it apart. This line runs only when the loop ends with no match.",
    r"int main(void)":
        r"Start the program. `main` is where C begins running. `void` says it takes no arguments.",
    r"int a[] = {4, 8, 15, 16, 23, 42};":
        r"Make an array of 6 `int`. The empty `[]` lets the compiler count the items.",
    r'printf("%d %d\n", find(a, 6, 16), find(a, 6, 5));':
        r"Search for one value that is in the array and one that is not. Each `%d` prints one result. The two results show a position and the -1 signal.",
    r"return 0;":
        r"End `main` and report success. 0 means no error.",

    # Cell 2: binary search
    r"int bin_search(int a[], int n, int key)":
        r"Start a function that returns the position of `key`, or -1. It needs a sorted array. Each look halves the range that is left.",
    r"int low = 0, high = n - 1;":
        r"Mark the live range. `low` is the first position that could hold `key`. `high` is the last one. At the start, that is the whole array.",
    r"while (low <= high) {":
        r"Keep going while the range holds at least one position. When `low` passes `high`, the range is empty and the key is not there.",
    r"int mid = low + (high - low) / 2;":
        r"Pick the middle position of the range. This form gives the same answer as `(low + high) / 2`, but it cannot overflow when `low` and `high` are both large.",
    r"if (a[mid] == key)":
        r"Look at the middle item. If it equals the key, the search is done.",
    r"return mid;":
        r"Give back the position where the key sits.",
    r"else if (key < a[mid])":
        r"The key is smaller than the middle item. Because the array is sorted, it can only be in the left half.",
    r"high = mid - 1;      /* left half */":
        r"Cut off the right half and `mid` itself. `mid` is already ruled out, so the new top is `mid - 1`. Using `mid` here could loop forever.",
    r"else":
        r"Otherwise the key is larger than the middle item.",
    r"low = mid + 1;       /* right half */":
        r"Cut off the left half and `mid` itself. The new bottom is `mid + 1`.",
    r"return -1;":
        r"The range became empty, so the key is not in the array. Report -1, as `find` did.",
    r"int a[] = {9, 11, 14, 17, 19, 20, 23, 27};":
        r"Make a sorted array of 8 `int`. Binary search gives wrong answers on an unsorted one.",
    r'printf("%d %d %d\n", bin_search(a, 8, 14), bin_search(a, 8, 27), bin_search(a, 8, 21));':
        r"Search for a value in the middle, the last value, and a value that is missing. Each result is a position or -1.",

    # Cell 3: tracing binary search
    r"int A[] = {9, 11, 14, 17, 19, 20, 23, 27}, n = 8;":
        r"Make the same sorted array, and a count `n` of 8. The code is spelled out in the loop below, so the trace can print each step.",
    r"int keys[] = {14, 21};":
        r"Make a list of two keys to search for: one present, one absent. The outer loop takes them in turn.",
    r"for (int t = 0; t < 2; t++) {":
        r"Run the whole search once for each key. `t` is the position in `keys`.",
    r"int k = keys[t], low = 0, high = n - 1, found = 0;":
        r"Start a search for key `k`. Reset the range to the whole array. `found` is a flag that holds 0 until a match appears.",
    r'printf("low=%d high=%d mid=%d A[mid]=%d\n", low, high, mid, A[mid]);':
        r"Print the state of the search at this step. Each line shows the range, the middle position and the item there.",
    r"if (A[mid] == k) { found = 1; break; }":
        r"On a match, set the flag and leave the loop with `break`. The flag lets the code after the loop tell 'found' from 'range empty'.",
    r"if (k < A[mid]) high = mid - 1;":
        r"If the key is smaller, drop the right half. This is the same rule as in `bin_search`.",
    r"else low = mid + 1;":
        r"Otherwise drop the left half.",
    r'printf("%d %s\n", k, found ? "is found" : "is not found");':
        r"Print the key and a verdict. `%s` takes a piece of text. `found ? a : b` picks `a` when `found` is non-zero and `b` when it is 0.",

    # Cell 4: selection sort
    r"void selection_sort(int a[], int n)":
        r"Start a function that sorts the array in place, smallest first. The array parameter is the caller's own array, so no value is returned. `void` means nothing comes back.",
    r"for (int i = 0; i < n - 1; i++) {":
        r"Fix one position per pass. Positions before `i` are already final. The loop stops at `n - 2`, because the last item is then in place.",
    r"int pos = i;                         /* where the minimum of a[i..n-1] is */":
        r"Assume the smallest item is at `i`. `pos` remembers the position of the smallest item seen so far.",
    r"for (int j = i + 1; j < n; j++)":
        r"Scan every later position, `j`, for something smaller. The scan starts at `i + 1` because `i` is the first guess.",
    r"if (a[j] < a[pos])":
        r"Test whether the item at `j` is smaller than the best so far.",
    r"pos = j;":
        r"Remember `j` as the new best. Only the position is saved, so no swap happens during the scan.",
    r"int t = a[i];                        /* one swap per pass, after the search */":
        r"Start the swap by saving `a[i]` in a spare variable `t`. The swap happens once per pass, after the scan has found the smallest item.",
    r"a[i] = a[pos];":
        r"Put the smallest item in position `i`.",
    r"a[pos] = t;":
        r"Put the old `a[i]` where the smallest item came from. The swap is done and position `i` is final.",
    r"int a[] = {64, 25, 12, 22, 11};":
        r"Make an unsorted array of 5 `int`.",
    r"selection_sort(a, 5);":
        r"Sort the array. The function changes `a` itself, since it got the address.",
    r"for (int i = 0; i < 5; i++)":
        r"Visit each of the 5 positions to print them.",
    r'printf("%d ", a[i]);':
        r"Print one item and a space. No `\n` here, so all items stay on one line.",
    r'printf("\n");':
        r"End the line once, after the loop.",

    # Cell 5: bubble sort
    r"int bubble_sort(int a[], int n)          /* returns the passes it took */":
        r"Start a function that sorts in place and returns the number of passes it needed. The return value lets the caller see how much work the data took.",
    r"int passes = 0;":
        r"Start the count of passes at 0.",
    r"int swapped = 0;":
        r"Reset a flag at the start of each pass. If the flag is still 0 at the end, nothing moved.",
    r"passes++;":
        r"Count this pass. `++` means 'add 1 to this variable'.",
    r"for (int j = 0; j < n - 1 - i; j++)":
        r"Compare each neighbouring pair. The range shrinks by `i` each pass, because the last `i` items are already in their final places.",
    r"if (a[j] > a[j + 1]) {":
        r"Test whether the pair is out of order. If the left item is larger, they must swap.",
    r"int t = a[j];":
        r"Save the left item in a spare variable `t`. The next line overwrites it.",
    r"a[j] = a[j + 1];":
        r"Copy the right item into the left place.",
    r"a[j + 1] = t;":
        r"Put the saved item in the right place. The pair is now in order.",
    r"swapped = 1;":
        r"Record that this pass moved something. One more pass is then needed to be sure.",
    r"if (!swapped)":
        r"Test the flag after the pass. `!` means 'not', so the test is true when nothing moved.",
    r"break;":
        r"Leave the outer loop. A pass with no swap proves the array is sorted, so more passes would be wasted work.",
    r"return passes;":
        r"Give back the pass count to the caller.",
    r"int a[] = {5, 1, 4, 2, 8};":
        r"Make an unsorted array of 5 `int`.",
    r"int p = bubble_sort(a, 5);":
        r"Sort the array and keep the pass count in `p`.",
    r'printf("| %d passes\n", p);':
        r"Print the pass count after a bar. The loop just before it printed the sorted array, so one line shows both results.",

    # Cell 6: insertion sort
    r"int a[] = {5, 2, 4, 6, 1, 3}, n = 6;":
        r"Make an unsorted array of 6 `int`, and a count `n`.",
    r"for (int i = 1; i < n; i++) {":
        r"Take each item from position 1 on. The part before `i` is already sorted. One item alone, position 0, counts as sorted.",
    r"int key = a[i], j = i - 1;":
        r"Pick up the item to insert, and call it `key`. `j` starts at the last item of the sorted part. Picking `key` up first frees its slot to be overwritten.",
    r"while (j >= 0 && a[j] > key) {":
        r"Keep moving left while there is an item to look at and that item is bigger than `key`. `&&` means 'and'. The `j >= 0` test comes first, so the code never reads before the start of the array.",
    r"a[j + 1] = a[j];       /* shift right: the round 6 direction rule */":
        r"Move the bigger item one place right, into the gap on its right. The first shift fills the slot `key` left. Each later shift fills the slot that the shift before it left.",
    r"j--;":
        r"Step one place left. `--` means 'subtract 1 from this variable'.",
    r"a[j + 1] = key;":
        r"Drop `key` into the gap. The loop stopped at an item that is not bigger, so `j + 1` is the right place.",

    # Added 2026-12-25 with the lesson’s last part
    r'''int bin_search(const int a[], int n, int key)''':
        r'''A function that looks for `key` in a sorted array of `n` ints. `const` means that it may read the array and not change it.''',
    r'''int lo = 0, hi = n - 1;''':
        r'''The part still to be searched runs from index `lo` to index `hi`, both included.''',
    r'''while (lo < hi) {''':
        r'''The line with the bug. It stops when `lo` and `hi` are equal, while one element is still unchecked.''',
    r'''int mid = lo + (hi - lo) / 2;''':
        r'''The index half way between them. This form cannot overflow, and `(lo + hi) / 2` can.''',
    r'''if (a[mid] < key)''':
        r'''The middle element is too small, so the key can only be to its right.''',
    r'''lo = mid + 1;''':
        r'''Drop the left half and the middle.''',
    r'''hi = mid - 1;''':
        r'''Drop the right half and the middle.''',
    r'''int a[] = {3, 8, 15, 22, 40};''':
        r'''The test data: five sorted ints. It is small enough to search by hand.''',
    r'''for (int i = 0; i < 5; i++) {''':
        r'''Search for every element once, so the first and the last are both tested.''',
    r'''int got = bin_search(a, 5, a[i]);''':
        r'''Run the function and keep its answer.''',
    r'''if (got != i)''':
        r'''The right answer is known before the call: element `a[i]` sits at index `i`.''',
    r'''printf("key %d: want %d, got %d\n", a[i], i, got);''':
        r'''Report a failure with the input, the right answer and the actual answer. A passing test prints nothing.''',
    r'''int a[] = {3, 8, 15, 22, 40}, key = 8;''':
        r'''The same data, and the smallest test that failed.''',
    r'''int lo = 0, hi = 4;''':
        r'''The two ends of the array, as the function would set them.''',
    r'''printf("lo %d, hi %d, mid %d\n", lo, hi, mid);''':
        r'''The debugging line. It shows, once per pass, the three variables that decide what the loop does.''',
    r'''printf("stopped with lo %d, hi %d\n", lo, hi);''':
        r'''Show the state after the loop. Here the two ends meet, and the element there was never compared.''',
    r'''#include <assert.h>''':
        r'''Bring in `assert`.''',
    r'''while (lo <= hi) {''':
        r'''The corrected line. With `<=`, a part that holds one element is searched too.''',
    r'''assert(bin_search(a, 5, 3) == 0);''':
        r'''Test the first element. If the comparison is false, the program stops here and names this line.''',
    r'''assert(bin_search(a, 5, 8) == 1);''':
        r'''The test that failed before the fix.''',
    r'''assert(bin_search(a, 5, 40) == 4);''':
        r'''Test the last element.''',
    r'''assert(bin_search(a, 5, 9) == -1);''':
        r'''Test a value that is absent. The right answer is -1.''',
    r'''assert(bin_search(a, 1, 3) == 0);''':
        r'''Test an array of one element. The length 1 makes the function look only at `a[0]`.''',
    r'''assert(bin_search(a, 0, 3) == -1);''':
        r'''Test an empty array. The length is 0, so nothing can be found.''',
    r'''printf("all tests passed\n");''':
        r'''This line runs only if every `assert` above was true.''',
}
