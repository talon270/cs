"""
LINES · DS DRILL · ROUND 14 (heaps, heap sort and priority queues)
One plain-English reading for every code line the round 14 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The heap
starts at index 0, so the children of `i` are `2 * i + 1` and `2 * i + 2` and the
parent is `(i - 1) / 2`. The build refuses a missing reading and a reading for a
line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: a complete tree stored in an array
    r'#include <stdio.h>':
        r'Load the declarations for `printf`, the print function this lesson uses.',
    r'int main(void) {':
        r'Start of the program. Every C program begins to run at `main`.',
    r'int heap[] = {93, 68, 81, 27, 54, 75, 12};':
        r'Store a max-heap of 7 keys in an array. Index 0 is the root, then each level in turn from left to right. No pointers are needed, because the index numbers give the links.',
    r'for (int here = 0; here < 7; here++) {':
        r'Visit every index from 0 to 6 once. `here` is the index of the key now shown.',
    r'printf("index %d holds %d", here, heap[here]);':
        r'Print the index and the key in it. `printf` prints text. Each `%d` takes the next argument as a whole number. There is no `\n`, so the next `printf` continues the same line.',
    r'if (here > 0)':
        r'Index 0 is the root and has no parent. Every other index has one, so skip the parent line for the root only.',
    r'printf(", parent %d", heap[(here - 1) / 2]);':
        r'Print the parent key. The parent of index `here` is at `(here - 1) / 2`. Integer division drops the fraction, so index 1 and index 2 both give 0, and index 5 and 6 both give 2.',
    r'if (2 * here + 1 < 7)':
        r'Test whether the left child exists. The left child sits at `2 * here + 1`. If that index is 7 or more, it is past the end of the heap, so the node is a leaf.',
    r'printf(", children %d and %d", heap[2 * here + 1], heap[2 * here + 2]);':
        r'Print both children. The left child is at `2 * here + 1` and the right is the next cell, `2 * here + 2`. The test above is enough for both here, because 7 keys fill the last level.',
    r'printf("\n");':
        r'End the output line. `\n` is the newline character.',
    r'return 0;':
        r'End the program and tell the system that it succeeded.',

    # Cell 2: insert, sift up
    r'void sift_up(int heap[], int here) {':
        r'Start the function that moves a key at index `here` up until its parent is larger. It changes the array in place, so it returns nothing.',
    r'while (here != 0 && heap[(here - 1) / 2] < heap[here]) {':
        r'Keep going while the key is not at the root and is larger than its parent. `&&` means "and". The root test comes first, so the parent index is never worked out for index 0. The loop stops under a larger parent.',
    r'int up = (here - 1) / 2, keep = heap[up];':
        r'Work out the parent index, `up`, and keep a copy of the parent’s key in `keep`. The copy is needed, because the next line overwrites that cell.',
    r'heap[up] = heap[here];':
        r'Put the larger key into the parent’s cell.',
    r'heap[here] = keep;':
        r'Put the old parent key into the child cell. These three lines are one swap.',
    r'here = up;':
        r'Move up one level. The key now sits at the parent’s index, so test it against its new parent next.',
    r'void list(const int heap[], int n) {':
        r'Start a function that prints the first `n` cells. `const` promises that this function does not change the array.',
    r'for (int here = 0; here < n; here++)':
        r'Visit each of the `n` cells in use. Cells after `n` hold nothing useful.',
    r'printf("%d ", heap[here]);':
        r'Print one key and a space, so the keys stay apart on one line.',
    r'int heap[8], n = 0;':
        r'Make room for 8 keys and say that none is in use yet. `n` counts the keys in the heap.',
    r'int keys[] = {35, 72, 18, 64, 90};':
        r'Five keys to insert, one at a time.',
    r'for (int turn = 0; turn < 5; turn++) {':
        r'Insert one key per pass.',
    r'heap[n] = keys[turn];':
        r'Put the new key in the first free cell, index `n`. This keeps the tree complete. Only the order rule can fail now, on the path up from this cell.',
    r'sift_up(heap, n);':
        r'Repair the order rule. The new key is at index `n`, so the call starts there.',
    r'n++;':
        r'Count the new key. This comes after the sift, so `n` was the index of the new cell during it.',
    r'printf("+%d: ", keys[turn]);':
        r'Print which key was added. The `+` is plain text.',
    r'list(heap, n);':
        r'Print the heap after the insert. The output shows 90 at the front at the end.',

    # Cell 3: remove the largest, sift down
    r'void sift_down(int heap[], int n, int here) {':
        r'Start the function that moves a key down until both children are smaller. It takes `n`, the number of cells in the heap, so it never reads past the end.',
    r'for (;;) {':
        r'Loop with no condition. `for (;;)` means "repeat until a `return` leaves". The stop test sits inside the loop, after the children are known.',
    r'int big = here, left = 2 * here + 1, right = 2 * here + 2;':
        r'Work out both child indexes. `big` records the index of the largest of the three nodes. It starts as the node itself.',
    r'if (left < n && heap[left] > heap[big])':
        r'If the left child exists and beats the current largest, it is the new candidate. The `left < n` test comes first, so a missing child is never read.',
    r'big = left;':
        r'Remember the left child as the largest so far.',
    r'if (right < n && heap[right] > heap[big])':
        r'Do the same for the right child. It is compared with `big`, which may now be the left child, so `big` ends as the larger child.',
    r'big = right;':
        r'Remember the right child as the largest.',
    r'if (big == here)':
        r'Test whether the key already beats both children. If so, the order rule holds here and below.',
    r'return;':
        r'Stop the sift. Nothing more needs to move.',
    r'int keep = heap[here];':
        r'Keep a copy of the key at `here`, so the swap does not lose it.',
    r'heap[here] = heap[big];':
        r'Lift the larger child into this cell. Choosing the larger child is what keeps the rule: the child that rises beats its sibling.',
    r'heap[big] = keep;':
        r'Put the small key into the child’s cell.',
    r'here = big;':
        r'Follow the key down one level and test it against its new children.',
    r'int heap[] = {90, 72, 50, 35, 64, 18};':
        r'A max-heap of 6 keys. The lesson takes the largest key three times.',
    r'int n = 6;':
        r'The heap holds all 6 keys. `n` will shrink as keys are taken.',
    r'while (n > 3) {':
        r'Remove three keys, then stop. The loop ends when 3 keys are left.',
    r'int top = heap[0];':
        r'Save the largest key, which is at the root. The next steps overwrite the root.',
    r'n--;':
        r'The heap is now one cell shorter. The last cell, index `n` after this line, is the one to move.',
    r'heap[0] = heap[n];':
        r'Move the last key into the root. This keeps the shape complete. Lifting a child instead would leave a hole lower down.',
    r'sift_down(heap, n, 0);':
        r'Repair the order from the root. The moved key is small, so it sinks. The call gets the new `n`, so the old last cell is not read.',
    r'printf("took %d: ", top);':
        r'Print the key that was taken. The keys come out largest first: 90, 72, 64.',

    # Cell 4: build bottom up
    r'int heap[] = {21, 47, 13, 66, 38, 92, 55, 30};':
        r'Eight keys in any order. This array is not a heap yet.',
    r'int n = 8;':
        r'The array holds 8 keys.',
    r'for (int here = n / 2 - 1; here >= 0; here--) {':
        r'Start at the last node that has a child, index `n / 2 - 1`, and count down to 0. Cells after it are leaves, and a leaf is already a heap. The index counts down, so the tree is fixed from the bottom up. Both subtrees under a node are then heaps when it is sifted.',
    r'sift_down(heap, n, here);':
        r'Sink this node into place. It works because its two subtrees are already heaps.',
    r'printf("sifted %d: ", here);':
        r'Print which index was just sifted.',

    # Cell 5: heap sort
    r'int heap[] = {44, 19, 72, 36, 58, 11};':
        r'Six keys to sort, in any order.',
    r'for (int here = n / 2 - 1; here >= 0; here--)':
        r'Build the max-heap bottom up, as in the last section. The loop body is the next line.',
    r'printf("heap:  ");':
        r'Print a label. The two spaces line up the labels in the output.',
    r'for (int end = n - 1; end > 0; end--) {':
        r'`end` is the index of the last cell of the heap. Run it from `n - 1` down to 1. Each pass places one key in its final cell. When `end` is 0, one key is left and it is already in place.',
    r'int keep = heap[0];':
        r'Keep the largest key left, at the root.',
    r'heap[0] = heap[end];':
        r'Move the last key of the heap to the root.',
    r'heap[end] = keep;':
        r'Put the largest key in cell `end`. This is its final place. Together the three lines are a swap.',
    r'sift_down(heap, end, 0);':
        r'Repair the heap of the first `end` cells. The size is `end`, not `n`, so the sift never touches the sorted tail.',
    r'printf("end %d: ", end);':
        r'Print the pass number. The next `list` call shows the whole array, with the sorted tail at the back.',

    # Cell 6: priority queue
    r'int jobs[] = {3, 8, 5, 1, 9};':
        r'Five jobs. A larger number means a more urgent job.',
    r'heap[n] = jobs[turn];':
        r'Put the new job in the first free cell, then sift it up, as for any insert.',
    r'printf("peek: %d\n", heap[0]);':
        r'Peek at the most urgent job. This reads index 0 and removes nothing. The output shows 9.',
    r'printf("served:");':
        r'Print a label. There is no `\n`, so each job follows on the same line.',
    r'while (n > 0) {':
        r'Keep serving jobs until the heap is empty.',
    r'printf(" %d", heap[0]);':
        r'Print the most urgent job, then remove it with the lines below. The output shows 9 8 5 3 1, most urgent first.',

    # Cell 7: what it costs
    r'int swaps = 0;':
        r'A counter for swaps. It is global so `sift_down` can add to it.',
    r'swaps++;':
        r'Count one swap each time `sift_down` swaps. `++` means "add 1".',
    r'int heap[1024];':
        r'Make room for the largest test, 1024 keys.',
    r'for (int n = 128; n <= 1024; n *= 2) {':
        r'Test sizes 128, 256, 512 and 1024. `n *= 2` doubles `n` each time. Doubling shows how the cost grows.',
    r'heap[here] = here;':
        r'Fill the array with 0, 1, 2, ... in sorted order. The lesson uses sorted input, which is not a heap, so the build has work to do.',
    r'swaps = 0;':
        r'Reset the counter for this size.',
    r'int built = swaps;':
        r'Save the swap count of the build alone, before the sort pass adds more.',
    r'printf("n %4d: build %4d swaps, whole sort %5d swaps\n", n, built, swaps);':
        r'Print the size, the build swaps and the total swaps. `%4d` is a whole number padded to 4 wide, and `%5d` to 5 wide, so the columns line up. The output shows the build stays below `n` while the whole sort grows faster.',
}
