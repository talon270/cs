"""
LINES · DS DRILL · ROUND 10 (sorting basics: insertion, selection, bubble)
One plain-English reading for every code line the round 10 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: insertion sort, hold, shift, drop
    r'#include <stdio.h>':
        r'Copy in the standard header that declares `printf`. Without it, the compiler does not know what `printf` is.',
    r'void insertion_sort(int *vals, int n) {':
        r'Start a function that sorts `n` ints in place. `int *vals` is the address of the first int, so the function changes the caller’s array, not a copy. `void` means it returns nothing.',
    r'for (int at = 1; at < n; at++) {':
        r'One step per value from index 1 on. Index 0 alone is already a sorted part of size 1, so `at` starts at 1. Each step makes the sorted part one value longer.',
    r'int held = vals[at];':
        r'Hold the value to insert in a variable. The shifting below overwrites slot `at`, so without this copy the value would be lost.',
    r'int hole = at;':
        r'Track the hole: the slot that is free to receive a value. It starts at `at`, where the held value came from, and moves left as values shift.',
    r'while (hole > 0 && vals[hole - 1] > held) {':
        r'Keep shifting while there is a left neighbour and it is larger than the held value. `&&` means "and", and it stops at the first false part. So `hole > 0` goes first: it stops a read of `vals[-1]`. The strict `>` stops at an equal value, which keeps the sort stable.',
    r'vals[hole] = vals[hole - 1];':
        r'Shift the larger neighbour one place right, into the hole. The hole then sits where that neighbour was.',
    r'hole--;':
        r'Move the hole one place left. `--` means "subtract 1 from this variable".',
    r'vals[hole] = held;':
        r'Drop the held value into the hole, where the shifting stopped. Writing it to `vals[at]` instead would leave a value twice in the array and lose another.',
    r'for (int show = 0; show < n; show++)':
        r'Walk over the whole array to print it. This is only for the trace. It is not part of the sort.',
    r'printf("%d ", vals[show]);':
        r'Print one value and a space. `%d` is the print code for a whole number, and it takes the next argument. This makes the rows of the output.',
    r'printf("\n");':
        r'End the row. `\n` is the new-line character, so each step prints on its own line.',
    r'int main(void) {':
        r'Start the program. `main` is where C begins running. `void` says it takes no arguments.',
    r'int run[5] = {63, 18, 40, 25, 9};':
        r'Make an array of 5 ints and fill it. The 9 at the end must shift past all four values before it.',
    r'insertion_sort(run, 5);':
        r'Sort the array. `run` stands for the address of its first item, so the function works on this array itself. The rows print inside the function.',
    r'return 0;':
        r'End `main` and report success. 0 means "no error".',

    # Cell 2: counting comparisons and shifts
    r'int looks, shifts;':
        r'Two global counters, outside every function so that `main` can read them after the sort. `looks` counts comparisons. `shifts` counts values moved right.',
    r'void count_insertion(int *vals, int n) {':
        r'The same insertion sort, with counters added. It prints nothing, so the numbers are the cost.',
    r'looks = 0;':
        r'Reset the comparison counter, so each call counts only its own sort.',
    r'shifts = 0;':
        r'Reset the shift counter for the same reason.',
    r'while (hole > 0) {':
        r'Loop while a left neighbour exists. The comparison with the held value moves inside the loop, so it can be counted first.',
    r'looks++;':
        r'Count one comparison. It happens every time round, even when it finds nothing to shift.',
    r'if (vals[hole - 1] <= held)':
        r'Test whether the left neighbour is not larger. `<=` is "less than or equal". If so, the held value is in place.',
    r'break;':
        r'Leave the nearest loop at once. Here that is the `while`: the hole is where the value belongs. This one comparison is all a sorted input costs per step.',
    r'shifts++;':
        r'Count one shift. Each shift removes exactly one inversion, so the total equals the inversions in the input.',
    r'int sorted[6] = {12, 19, 26, 33, 41, 58};':
        r'The best case: already in order. Every step does one comparison and no shift.',
    r'int reversed[6] = {58, 41, 33, 26, 19, 12};':
        r'The worst case: every pair is inverted. Every held value passes all values before it.',
    r'int mixed[6] = {26, 58, 12, 41, 19, 33};':
        r'An input in between. The text lists its 8 inverted pairs.',
    r'count_insertion(sorted, 6);':
        r'Run the counting sort on the sorted array. The counters then hold its cost.',
    r'printf("sorted: %d comparisons, %d shifts\n", looks, shifts);':
        r'Print the two counters. Each `%d` takes the next argument in order. It prints 5 comparisons and 0 shifts: one comparison per step, 5 steps.',
    r'count_insertion(reversed, 6);':
        r'Run it on the reversed array. The sort changes that array, but the counters are what matter.',
    r'printf("reversed: %d comparisons, %d shifts\n", looks, shifts);':
        r'Print the cost of the worst case. Both numbers are 15, which is 6 · 5 / 2.',
    r'count_insertion(mixed, 6);':
        r'Run it on the in-between array.',
    r'printf("mixed: %d comparisons, %d shifts\n", looks, shifts);':
        r'Print the mixed cost. The 8 shifts equal the 8 inversions. The 12 comparisons are the shifts plus the 4 steps that stop on a smaller neighbour.',

    # Cell 3: selection sort
    r'int run[5] = {53, 17, 29, 61, 8};':
        r'Five values to sort. The smallest, 8, sits at the far end.',
    r'int moved = 0;':
        r'Count the swaps that move data. It starts at 0.',
    r'for (int step = 0; step < 4; step++) {':
        r'One round per place to fill, from index 0 to 3. After 4 rounds the fifth value has no other place to be, so there are n − 1 rounds.',
    r'int best = step;':
        r'Guess that the smallest value of the unsorted part is the first one. `best` holds the index of the smallest value seen so far.',
    r'for (int at = step + 1; at < 5; at++)':
        r'Look at every other value in the unsorted part, `[step, 5)`. The loop has no early exit, so it always makes the same comparisons.',
    r'if (run[at] < run[best])':
        r'Is this value smaller than the best so far? The strict `<` keeps the first of equal values.',
    r'best = at;':
        r'Remember this index as the new best. The loop body is only this one line, since the `if` and the assignment form one statement.',
    r'if (best != step) {':
        r'Swap only when the smallest is not already in place. A swap of an index with itself would move nothing, and this drill does not count it.',
    r'int hold = run[step];':
        r'Save the value at `step` in a temporary. A swap needs a third place to keep one value.',
    r'run[step] = run[best];':
        r'Copy the smallest value into its final place. That place is now final and no later round touches it.',
    r'run[best] = hold;':
        r'Put the old value of `step` where the smallest was. The swap is now done.',
    r'moved++;':
        r'Count one swap that moved data.',
    r'printf("round %d picked index %d:", step, best);':
        r'Print the round number and the index chosen. The first `%d` takes `step`, the second takes `best`. No new-line, so the array prints on the same row.',
    r'for (int show = 0; show < 5; show++)':
        r'Walk over the array to print it after the round.',
    r'printf(" %d", run[show]);':
        r'Print one value after a space. The leading space separates the values.',
    r'printf("%d swaps\n", moved);':
        r'After all rounds, print how many swaps moved data. It prints `2 swaps`, since rounds 1 and 2 found the smallest already in place.',

    # Cell 4: plain bubble sort
    r'int run[5] = {41, 14, 52, 23, 66};':
        r'Five values to sort.',
    r'int looks = 0;':
        r'Count comparisons.',
    r'for (int edge = 4; edge > 0; edge--) {':
        r'One pass per value that is not yet final. `edge` is the last index the pass reaches. It shrinks by 1 each pass, because the largest value of the pass has sunk to the right end.',
    r'for (int at = 0; at < edge; at++) {':
        r'Walk over the neighbour pairs `(at, at + 1)` up to `edge`. The range is `[0, edge)` so that `at + 1` never goes past `edge`.',
    r'if (run[at] > run[at + 1]) {':
        r'Is the left value larger than its right neighbour? Strict `>` means equal neighbours do not swap, which keeps the sort stable.',
    r'int hold = run[at];':
        r'Save the left value in a temporary, as a swap needs a third place.',
    r'run[at] = run[at + 1];':
        r'Copy the smaller value to the left.',
    r'run[at + 1] = hold;':
        r'Put the saved larger value on the right. Each such swap removes one inversion.',
    r'printf("%d ", run[show]);':
        r'Print one value and a space. After each pass the row shows the array, so you can trace it.',
    r'printf("%d comparisons\n", looks);':
        r'Print the total. It prints `10 comparisons`: 4 + 3 + 2 + 1.',

    # Cell 5: carried maximum and flag
    r'int bubble_flag(int *vals, int n) {':
        r'Start a function that sorts with the carried maximum and the flag. It returns the number of passes, so the caller can compare inputs.',
    r'int passes = 0;':
        r'Count the passes made, including the last one that finds nothing.',
    r'for (int edge = n - 1; edge > 0; edge--) {':
        r'One pass per round, `edge` as the last index of the unfixed part. At most `n - 1` passes are ever needed.',
    r'int carry = vals[0];':
        r'Pick up the first value. `carry` holds the largest value seen so far in this pass. It is held in a variable instead of being swapped step by step.',
    r'passes++;':
        r'Count this pass.',
    r'for (int at = 1; at <= edge; at++) {':
        r'Visit each slot from 1 to `edge`. The range is closed at the right, `<=`, because the last slot also gets a value written.',
    r'if (vals[at] < carry) {':
        r'Is the next value smaller than the carried one? Then the carried value is larger and must go on to the right.',
    r'vals[at - 1] = vals[at];':
        r'Copy the smaller value one place left, into the slot the carry left behind. The carry stays in hand.',
    r'moved = 1;':
        r'Set the flag: this pass changed something. A pass that leaves `moved` at 0 proves the array is sorted.',
    r'} else {':
        r'The next value is not smaller, so it takes over as the carry.',
    r'vals[at - 1] = carry;':
        r'Write the old carry into its place on the left, since the new value is at least as large.',
    r'carry = vals[at];':
        r'Pick up the new value as the carry. The carry now holds the largest value seen so far.',
    r'vals[edge] = carry;':
        r'Write the carry at the right end of the pass. It is the largest value of the part, so that slot is final.',
    r'if (!moved)':
        r'`!` means "not". It is true when `moved` is 0: no value was copied left in this pass. That proves the array is sorted, so `break` ends the sort early.',
    r'return passes;':
        r'Hand back the pass count. The cell prints it for three inputs.',
    r'int big_front[6] = {60, 10, 20, 30, 40, 50};':
        r'One large value at the front. It sinks to the end in the first pass.',
    r'int small_back[6] = {20, 30, 40, 50, 60, 10};':
        r'One small value at the back. A pass moves a small value left by only one place, so it needs many passes.',
    r'int sorted[6] = {10, 20, 30, 40, 50, 60};':
        r'An input that is already in order. The flag should stop it after one pass.',
    r'printf("%d %d %d\n", bubble_flag(big_front, 6), bubble_flag(small_back, 6), bubble_flag(sorted, 6));':
        r'Call the sort on all three arrays and print the pass counts. It prints `2 5 1`. The order in which C evaluates the arguments is not set, but each call sorts a separate array, so the answer does not change.',

    # Cell 6: stability with records
    r'#include <string.h>':
        r'Copy in the header that declares `memcpy`, which copies a block of bytes.',
    r'struct rec { int key; char tag; };':
        r'Declare a record type: a `key` to sort by and a one-letter `tag` that rides along. The tag lets you see the order of equal keys.',
    r'void by_insertion(struct rec *rows, int n) {':
        r'Insertion sort on records. The logic is the same as before. It compares `.key` and moves whole records.',
    r'struct rec held = rows[at];':
        r'Hold the whole record, key and tag together, so the tag travels with its key.',
    r'while (hole > 0 && rows[hole - 1].key > held.key) {':
        r'Shift while the left record has a strictly larger key. `.key` reads the key field. A record with an equal key stops the shift, so it is never passed. That strict `>` makes the sort stable.',
    r'rows[hole] = rows[hole - 1];':
        r'Shift a whole record one place right. A record assigns in one statement and copies every field.',
    r'rows[hole] = held;':
        r'Drop the held record into the hole.',
    r'void by_selection(struct rec *rows, int n) {':
        r'Selection sort on records, written as in idea 4.',
    r'for (int step = 0; step < n - 1; step++) {':
        r'One round per place, `n - 1` rounds in all.',
    r'for (int at = step + 1; at < n; at++)':
        r'Scan the rest of the array for a smaller key.',
    r'if (rows[at].key < rows[best].key)':
        r'Compare the keys only. A strictly smaller key replaces `best`.',
    r'struct rec hold = rows[step];':
        r'Save the whole record at `step` for the swap.',
    r'rows[step] = rows[best];':
        r'Copy the smallest record into place.',
    r'rows[best] = hold;':
        r'Put the saved record where the smallest was. This swap can jump over records with equal keys, so selection sort is not stable. Here it drops 4a behind 4b.',
    r"struct rec base[5] = {{4, 'a'}, {4, 'b'}, {2, 'c'}, {3, 'd'}, {1, 'e'}};":
        r'Five records. Each inner `{key, tag}` sets one record. The first two have the same key 4, tagged `a` and `b`, so you can see if their order holds.',
    r'struct rec one[5], two[5];':
        r'Two empty arrays of records, one for each sort.',
    r'memcpy(one, base, sizeof one);':
        r'Copy the bytes of `base` into `one`. `sizeof one` is the size of the whole array in bytes. This gives both sorts the same start.',
    r'memcpy(two, base, sizeof two);':
        r'Do the same for `two`.',
    r'by_insertion(one, 5);':
        r'Sort the first copy with insertion sort.',
    r'by_selection(two, 5);':
        r'Sort the second copy with selection sort.',
    r'for (int at = 0; at < 5; at++)':
        r'Walk over the sorted records to print them.',
    r'printf("%c", one[at].tag);':
        r'Print only the tag. `%c` is the print code for one character. The row of tags shows the order of equal keys. It prints `ecdab`.',
    r'printf("%c", two[at].tag);':
        r'Print the tags of the selection result. It prints `ecdba`: `b` now comes before `a`.',

    # Cell 7: binary insertion sort
    r'int linear_looks, binary_looks;':
        r'Two global counters. One counts the comparisons that binary search makes. The other adds what a scan back would have made.',
    r'int run[16];':
        r'An array of 16 ints, filled by the loop below.',
    r'for (int at = 0; at < 16; at++)':
        r'Fill all 16 slots.',
    r'run[at] = 90 - 4 * at;':
        r'Store 90, 86, 82, down to 30 at index 15. This makes a reversed input, the worst case for shifting.',
    r'for (int at = 1; at < 16; at++) {':
        r'The same insertion steps as before. Each step places `run[at]` into the sorted part before it.',
    r'int held = run[at];':
        r'Hold the value to insert.',
    r'int lo = 0;':
        r'The low end of the search range. The range is half-open, `[lo, hi)`, so `lo` is included.',
    r'int hi = at;':
        r'The high end of the search range. `hi` is not included. The sorted part is `[0, at)`, so the answer is in `lo..at`.',
    r'while (lo < hi) {':
        r'Search while the range holds at least one index. When `lo == hi` the range is empty and `lo` is the answer.',
    r'int cut = lo + (hi - lo) / 2;':
        r'Pick the middle index. `/` on ints drops the fraction. Writing it as `lo + (hi - lo) / 2` instead of `(lo + hi) / 2` cannot overflow for large indices.',
    r'binary_looks++;':
        r'Count one comparison of the binary search.',
    r'if (run[cut] > held)':
        r'Is the middle value larger than the held one? Strict `>` keeps equal keys in order.',
    r'hi = cut;':
        r'Yes: the place is at or before `cut`. Cut the range to `[lo, cut)`.',
    r'else':
        r'`else` runs the next line when the `if` test above is false. Here the middle value is not larger.',
    r'lo = cut + 1;':
        r'The place is after `cut`. Cut the range to `[cut + 1, hi)`.',
    r'linear_looks += at;':
        r'Add the comparisons that scanning back would need in the worst case: `at`. `+=` means "add to this variable". It is the baseline for the comparison.',
    r'for (int hole = at; hole > lo; hole--)':
        r'Shift the values from `lo` to `at - 1` one place right. The loop runs from the top, so no value is overwritten before it moves. Searching does not reduce this shifting.',
    r'run[hole] = run[hole - 1];':
        r'Copy a value one place right. This is the same shift as in the plain insertion sort.',
    r'run[lo] = held;':
        r'Drop the held value into the gap at `lo`.',
    r'printf("binary search: %d comparisons, scanning back: %d\n", binary_looks, linear_looks);':
        r'Print both counts. It prints 49 against 120. The comparisons fall, but the shifts do not.',
    r'printf("first %d, last %d\n", run[0], run[15]);':
        r'Show that the array is now in order at both ends. It prints `first 30, last 90`.',

    # Cell 8: two-ended selection sort
    r'void swap_cells(int *p, int *q) {':
        r'A helper that swaps two ints, given their addresses. Passing addresses lets the function change the caller’s values.',
    r'int hold = *p;':
        r'Save the value `p` points at. `*p` means "the value at this address".',
    r'*p = *q;':
        r'Copy the value at `q` into the place `p` points at.',
    r'*q = hold;':
        r'Put the saved value where `q` points. The swap is done.',
    r'void sort_ends(int *vals, int n) {':
        r'Start the two-ended selection sort. Each round fixes both the smallest and the largest value.',
    r'for (int near = 0, far = n - 1; near < far; near++, far--) {':
        r'Two indices at once, one at each end. The comma lets the loop declare two variables and move both. The unsorted part is `[near, far]`. It shrinks from both sides, so there are about n/2 rounds.',
    r'int low = near, edge = near;':
        r'Declare two indices that both start at `near`. `low` tracks the smallest value seen, `edge` the largest.',
    r'for (int at = near + 1; at <= far; at++) {':
        r'Scan the rest of the unsorted part. `far` is included, so the range is closed at both ends.',
    r'if (vals[at] < vals[low])':
        r'Is this value smaller than the smallest so far?',
    r'low = at;':
        r'Remember its index as the new smallest.',
    r'if (vals[at] > vals[edge])':
        r'Is this value larger than the largest so far?',
    r'edge = at;':
        r'Remember its index as the new largest.',
    r'swap_cells(&vals[near], &vals[low]);':
        r'Put the smallest at the left end. `&vals[near]` is the address of that slot, which is what the helper wants.',
    r'if (edge == near)':
        r'Was the largest value sitting at `near`? The swap above has just moved it to `low`.',
    r'edge = low;':
        r'Follow the largest value to its new place. Without this line, the next swap takes the wrong value to `far`. This is the bug the exam asks you to find.',
    r'swap_cells(&vals[far], &vals[edge]);':
        r'Put the largest at the right end. Both ends are now final.',
    r'int run[7] = {74, 20, 45, 31, 88, 12, 59};':
        r'Seven values to sort.',
    r'sort_ends(run, 7);':
        r'Sort the array with the two-ended sort.',
    r'for (int at = 0; at < 7; at++)':
        r'Walk over the array to print it.',
    r'printf("%d ", run[at]);':
        r'Print one value and a space. The output is `12 20 31 45 59 74 88`.',

    # Cell 9: the four sorts on one input
    r'int count_insertion(int *vals, int n) {':
        r'The insertion sort again. This time it returns its comparison count, `looks`, so `main` can print it.',
    r'return looks;':
        r'Hand back the number of comparisons.',
    r'int count_selection(int *vals, int n) {':
        r'Selection sort with a comparison counter. It returns that count.',
    r'for (int at = step + 1; at < n; at++) {':
        r'Scan the rest of the unsorted part. The braces hold two statements now: the count and the test.',
    r'if (vals[at] < vals[best])':
        r'Is this value smaller than the best so far?',
    r'if (best != step)':
        r'Swap only if the smallest is not already at `step`.',
    r'swap_cells(&vals[step], &vals[best]);':
        r'Swap the smallest into place with the helper. The helper takes addresses, so `&` is used.',
    r'int count_plain(int *vals, int n) {':
        r'Plain bubble sort with a comparison counter. It has no flag, so it never stops early.',
    r'for (int edge = n - 1; edge > 0; edge--)':
        r'One pass per round. The inner loop has braces, and this outer loop does not, since the inner `for` is its one statement.',
    r'if (vals[at] > vals[at + 1])':
        r'Is the left neighbour larger than the right?',
    r'swap_cells(&vals[at], &vals[at + 1]);':
        r'Swap the pair with the helper.',
    r'int count_flagged(int *vals, int n) {':
        r'Bubble sort with the flag and a comparison counter. It stops after a pass that moves nothing.',
    r'if (vals[at] > vals[at + 1]) {':
        r'Is the left neighbour larger? Here the braces hold two lines: the swap and the flag.',
    r'void fill(int *vals, int small_last) {':
        r'A helper that rebuilds the same input each time. Every sort needs a fresh array, as the sorts change it. `small_last` chooses which kind.',
    r'for (int at = 0; at < 100; at++)':
        r'Fill 100 slots.',
    r'vals[at] = 10 + at;':
        r'Store 10, 11, 12, up to 109 at index 99: an array already in order.',
    r'if (small_last)':
        r'Test the argument. C treats any number other than 0 as true, so 1 puts a small value at the back.',
    r'vals[99] = 5;':
        r'Put one small value at the back. It must move left through the whole array.',
    r'vals[0] = 500;':
        r'Otherwise put one large value at the front. It must move right through the whole array.',
    r'int run[100];':
        r'An array of 100 ints, filled by `fill`.',
    r'for (int small_last = 0; small_last < 2; small_last++) {':
        r'Run twice: with the flag at 0 (large value first), then at 1 (small value last).',
    r'fill(run, small_last);':
        r'Rebuild the array. This call is repeated before each sort, since each sort leaves the array sorted.',
    r'int a = count_insertion(run, 100);':
        r'Run insertion sort and keep its comparison count in `a`.',
    r'int b = count_selection(run, 100);':
        r'Run selection sort and keep its count in `b`.',
    r'int c = count_plain(run, 100);':
        r'Run plain bubble sort and keep its count in `c`.',
    r'int d = count_flagged(run, 100);':
        r'Run flagged bubble sort and keep its count in `d`.',
    r'printf("%s: insertion %d, selection %d, plain %d, flagged %d\n", small_last ? "small value last" : "large value first", a, b, c, d);':
        r'Print a label and the four counts. `%s` prints a string. `x ? p : q` gives `p` when `x` is true and `q` when not, so it picks the label. It prints 197, 4950, 4950 and 197 on the first row, then 4950 for the flagged sort on the second.',
}
