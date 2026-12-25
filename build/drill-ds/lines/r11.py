"""
LINES · DS DRILL · ROUND 11 (merge sort and quick sort)
One plain-English reading for every code line the round 11 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: half-open ranges and the middle
    r'#include <stdio.h>':
        r'Copy in the standard header that declares `printf`. Without it, the compiler does not know what `printf` is.',
    r'int main(void) {':
        r'Start the program. `main` is where C begins running. `void` says it takes no arguments.',
    r'int starts[3] = {0, 0, 4};':
        r'The first index of three ranges. Each range is half-open: it includes its start.',
    r'int stops[3] = {7, 8, 9};':
        r'The stop of the same three ranges. A stop is the first index the range does not include. So `[0, 7)` holds 7 values.',
    r'for (int at = 0; at < 3; at++) {':
        r'Take the three ranges one by one. `at` is the position in both arrays.',
    r'int cut = (starts[at] + stops[at]) / 2;':
        r'Find the middle. `/` between two ints drops the fraction, so an odd range cuts one place left of the exact middle. The left half is then the shorter one.',
    r'printf("[%d, %d) splits at %d: %d values and %d values\n", starts[at], stops[at], cut, cut - starts[at], stops[at] - cut);':
        r'Print the range, the cut and the two sizes. Each `%d` takes the next argument in order. `cut - start` is the left size and `stop - cut` the right size. They add up to the whole range, with nothing left out or counted twice.',
    r'return 0;':
        r'End `main` and report success. 0 means "no error".',

    # Cell 2: merging two sorted ranges
    r'int lhs[4] = {12, 31, 47, 60};':
        r'The left sorted range, 4 values. A merge needs both inputs in order.',
    r'int rhs[3] = {9, 31, 55};':
        r'The right sorted range, 3 values. It has a 31, the same as the left one, to show the tie rule.',
    r'int out[7];':
        r'Room for the result: 4 + 3 values. A merge writes to a new place, not over its inputs.',
    r'int ia = 0, ib = 0, put = 0;':
        r'Three indices. `ia` is the front of the left range, `ib` the front of the right, and `put` the next free slot in `out`.',
    r'while (ia < 4 && ib < 3) {':
        r'Go on while both ranges still have values. `&&` means "and". When one range runs out, this loop ends.',
    r'if (rhs[ib] < lhs[ia]) {':
        r'Compare the two fronts. The test is strict `<`: the right value goes first only when it is smaller. On a tie the left value goes first, which keeps equal keys in order.',
    r'printf("right %d\n", rhs[ib]);':
        r'Print which side wins, so the output traces the merge. `\n` ends the line.',
    r'out[put++] = rhs[ib++];':
        r'Copy the right front to the output, then move both indices on. `put++` gives the old value to the index and then adds 1. So this line writes at `put`, reads at `ib`, and advances both.',
    r'} else {':
        r'The left front is smaller or equal, so it wins.',
    r'printf("left %d\n", lhs[ia]);':
        r'Print the left winner.',
    r'out[put++] = lhs[ia++];':
        r'Copy the left front to the output and move on, in the same way.',
    r'while (ia < 4) {':
        r'Drain the left range. If the right range ran out first, what is left on the left is in order and larger than all that was written. Copy it all.',
    r'printf("rest of left %d\n", lhs[ia]);':
        r'Print each value copied without a comparison. In this run, only `60` shows here.',
    r'while (ib < 3) {':
        r'Drain the right range in the same way. In this run it does nothing, as the right range ran out first. Leaving out both drain loops would lose the waiting values.',
    r'printf("rest of right %d\n", rhs[ib]);':
        r'Print each value of the right range copied without a comparison.',
    r'for (put = 0; put < 7; put++)':
        r'Reuse `put` as a loop counter, from 0 to 6, to print the whole result.',
    r'printf("%d ", out[put]);':
        r'Print one result value and a space. Together the results show one sorted row, `9 12 31 31 47 55 60`.',
    r'printf("\n");':
        r'End the row of numbers with a new line.',

    # Cell 3: merge sort
    r'void merge_runs(int *vals, int start, int cut, int stop, int *spare) {':
        r'Merge the sorted ranges `[start, cut)` and `[cut, stop)` of `vals`. `int *vals` is the address of the array, so the function changes the caller’s data. `spare` is a second array of the same size.',
    r'int lft = start, rgt = cut, put = start;':
        r'`lft` is the front of the left range, `rgt` the front of the right. `put` is the next free slot in `spare`, and it starts at `start` so the result lines up with where it came from.',
    r'while (lft < cut && rgt < stop) {':
        r'Go on while both ranges have values. The left ends at `cut` and the right at `stop`, both excluded.',
    r'if (vals[rgt] < vals[lft])':
        r'Compare the two fronts. Strict `<` takes the right value first only if it is smaller, so a tie goes left and the merge stays stable.',
    r'spare[put++] = vals[rgt++];':
        r'Copy the right front into `spare`, then move `put` and `rgt` on by one. The `++` after a name adds 1 after the value is used.',
    r'else':
        r'Otherwise the left front is smaller or equal.',
    r'spare[put++] = vals[lft++];':
        r'Copy the left front into `spare` and move on.',
    r'while (lft < cut)':
        r'Drain the left range. Its values are in order and larger than all that was written.',
    r'while (rgt < stop)':
        r'Drain the right range in the same way. Only one of the two drain loops ever runs.',
    r'for (put = start; put < stop; put++)':
        r'Copy the merged result back over `[start, stop)`. The next merge up reads from `vals`, so the data must go back.',
    r'vals[put] = spare[put];':
        r'Copy one value from `spare` back to its own index. Slots outside the range are untouched.',
    r'void merge_sort(int *vals, int start, int stop, int *spare) {':
        r'Sort `[start, stop)`. It uses `spare` for the merges. `spare` is passed down so the whole sort allocates it once.',
    r'if (stop - start < 2)':
        r'Check for the base case. A range of 0 or 1 values is already sorted, so the recursion stops. This test comes first, so it always runs before anything else.',
    r'return;':
        r'Leave the function at once. `void` functions return nothing.',
    r'int cut = (start + stop) / 2;':
        r'Find the middle. `/` drops the fraction, so the left half is the shorter one on an odd range. The halves are `[start, cut)` and `[cut, stop)`.',
    r'merge_sort(vals, start, cut, spare);':
        r'Sort the left half by the same method. The call returns when the half is sorted. The left side is always done first.',
    r'merge_sort(vals, cut, stop, spare);':
        r'Sort the right half. It starts at `cut`, not `cut + 1`: with half-open ranges `cut` is the first value of the right half.',
    r'merge_runs(vals, start, cut, stop, spare);':
        r'Combine the two sorted halves into one sorted range. The merge is the hard step in merge sort.',
    r'printf("[%d, %d):", start, stop);':
        r'Print the range that was just merged. This is a trace line. There is no new-line yet, so the values follow on the same row.',
    r'for (int show = start; show < stop; show++)':
        r'Walk over the range that was merged, to print it.',
    r'printf(" %d", vals[show]);':
        r'Print one value after a space. The leading space separates the values.',
    r'int run[7] = {53, 17, 38, 90, 24, 61, 8};':
        r'Seven unsorted values to sort.',
    r'int spare[7];':
        r'The extra array, as large as the data. This is why merge sort uses O(n) extra memory.',
    r'merge_sort(run, 0, 7, spare);':
        r'Sort the whole array, the range `[0, 7)`. The merges print as they finish.',

    # Cell 4: hybrid with a cutoff
    r'int calls, looks;':
        r'Two global counters. `calls` counts calls of `hybrid_sort`, and `looks` counts comparisons in merges. They are global so `main` can read and reset them.',
    r'void insertion_sort(int *vals, int start, int stop) {':
        r'Insertion sort on the range `[start, stop)`. The recursion hands it small ranges. It is the version from round 10, with the start moved from 0 to `start`.',
    r'for (int at = start + 1; at < stop; at++) {':
        r'One step per value after the first of the range. The first value is a sorted part of size 1.',
    r'int held = vals[at];':
        r'Hold the value to insert, as the shifting overwrites its slot.',
    r'int hole = at;':
        r'The hole is the free slot. It starts where the held value came from and moves left.',
    r'while (hole > start && vals[hole - 1] > held) {':
        r'Shift while there is a left neighbour inside this range and it is larger. The bound is `start`, not 0: the range must not read values that belong to another range.',
    r'vals[hole] = vals[hole - 1];':
        r'Shift the larger neighbour one place right, into the hole.',
    r'hole--;':
        r'Move the hole one place left. `--` means "subtract 1 from this variable".',
    r'vals[hole] = held;':
        r'Drop the held value into the hole, where the shifting stopped.',
    r'looks++;':
        r'Count one comparison in the merge. The count is added to `merge_runs` here, just before the comparison, so every front-against-front test is counted.',
    r'void hybrid_sort(int *vals, int start, int stop, int *spare, int cutoff) {':
        r'Merge sort that stops recursing on small ranges. `cutoff` is the size at or below which it uses insertion sort.',
    r'calls++;':
        r'Count this call. A call costs a stack frame, which is what the cutoff tries to save.',
    r'if (stop - start <= cutoff) {':
        r'Is the range small enough? `stop - start` is its number of values. If so, insertion sort is cheaper than more calls. The test uses `<=`, so a range exactly of cutoff size is also handed over.',
    r'insertion_sort(vals, start, stop);':
        r'Sort the small range directly. The stop is the same half-open `stop`, with no `- 1`.',
    r'hybrid_sort(vals, start, cut, spare, cutoff);':
        r'Sort the left half by the same method, with the same cutoff.',
    r'hybrid_sort(vals, cut, stop, spare, cutoff);':
        r'Sort the right half.',
    r'void fill(int *vals, int style) {':
        r'Fill the 16 slots with one of three kinds of input. `style` picks the kind. The sort changes the data, so each run needs a fresh fill.',
    r'for (int at = 0; at < 16; at++)':
        r'Visit all 16 slots.',
    r'vals[at] = style == 0 ? at : style == 1 ? 15 - at : (at * 7) % 16;':
        r'Pick the value by style. `x ? p : q` gives `p` if `x` is true, otherwise `q`. Style 0 gives sorted values, style 1 gives reversed ones. Style 2 gives `(at * 7) % 16`. `%` is the remainder after division by 16. It shuffles the numbers 0 to 15, each used once.',
    r'int run[16], spare[16];':
        r'The data and the spare array, 16 values each.',
    r'for (int style = 0; style < 3; style++) {':
        r'Try the three kinds of input: sorted, reversed and mixed.',
    r'fill(run, style);':
        r'Rebuild the input for this style.',
    r'calls = 0;':
        r'Reset the call counter, so each run counts only its own calls.',
    r'looks = 0;':
        r'Reset the comparison counter for the same reason.',
    r'hybrid_sort(run, 0, 16, spare, 1);':
        r'Sort the whole range with cutoff 1. A range of 1 is the base case, so this is the pure merge sort.',
    r'printf("%s: %d calls, %d merge comparisons\n", style == 0 ? "sorted" : style == 1 ? "reversed" : "mixed", calls, looks);':
        r'Print a label and the two counts. `%s` prints a string, and the `? :` chain picks the label. The counts are 31 calls each time, but the comparisons depend on the input.',
    r'fill(run, 2);':
        r'Rebuild the mixed input (style 2) for each cutoff, as the last sort left it in order.',
    r'for (int cutoff = 1; cutoff <= 8; cutoff *= 2) {':
        r'Try cutoffs 1, 2, 4 and 8. `*= 2` doubles the variable each time round.',
    r'hybrid_sort(run, 0, 16, spare, cutoff);':
        r'Sort the mixed input with this cutoff. Only the call count matters for this table.',
    r'printf("cutoff %d: %d calls\n", cutoff, calls);':
        r'Print the cutoff and the number of calls. A larger cutoff gives fewer calls: 31, 15, 7, 3.',

    # Cell 5: median of three
    r'int med_idx(const int *vals, int start, int stop) {':
        r'Return the index of the median of three candidates. `const` promises that the function does not change `vals`. It returns an index, not a value.',
    r'int pick[3] = {start, (start + stop) / 2, stop - 1};':
        r'The three candidate indices: the first, the middle and the last. The last is `stop - 1`, since `stop` is not in the range.',
    r'for (int outer = 0; outer < 2; outer++)':
        r'A bubble sort of three items, in two passes. It sorts the indices in `pick`, not the data.',
    r'for (int inner = 0; inner < 2 - outer; inner++)':
        r'Compare the neighbour pairs of `pick`. The range shortens by 1 each pass, since the largest has sunk to the end.',
    r'if (vals[pick[inner]] > vals[pick[inner + 1]]) {':
        r'Compare the values the two candidate indices point at. If the left is larger, swap the two indices.',
    r'int hold = pick[inner];':
        r'Save one index for the swap.',
    r'pick[inner] = pick[inner + 1];':
        r'Copy the other index into its place.',
    r'pick[inner + 1] = hold;':
        r'Put the saved index on the right. Now the candidate values are in order.',
    r'return pick[1];':
        r'After sorting, the middle of the three is `pick[1]`. It is the index of the median value, not the value itself.',
    r'int mixed[9] = {62, 14, 88, 35, 71, 20, 49, 93, 56};':
        r'A mixed input. Its candidates are 62, 71 and 56.',
    r'int sorted[9] = {10, 22, 31, 40, 55, 63, 70, 84, 97};':
        r'A sorted input. Its candidates are 10, 55 and 97, and the middle one is the true median.',
    r'printf("mixed: first %d, middle %d, last %d, pivot %d at %d\n", mixed[0], mixed[4], mixed[8], mixed[med_idx(mixed, 0, 9)], med_idx(mixed, 0, 9));':
        r'Print the three candidates, then the pivot value and its index. The pivot value is `mixed[med_idx(...)]`, and the index is the call itself. They differ: 62 and 0.',
    r'printf("sorted: first %d, middle %d, last %d, pivot %d at %d\n", sorted[0], sorted[4], sorted[8], sorted[med_idx(sorted, 0, 9)], med_idx(sorted, 0, 9));':
        r'The same for the sorted input. The pivot is 55 at index 4: the middle of the range, an exact halving.',

    # Cell 6: partition
    r'void swap_cells(int *p, int *q) {':
        r'A helper that swaps two ints, given their addresses. Passing addresses lets the function change the caller’s values.',
    r'int hold = *p;':
        r'Save the value that `p` points at. `*p` means "the value at this address".',
    r'*p = *q;':
        r'Copy the value at `q` into the place `p` points at.',
    r'*q = hold;':
        r'Put the saved value where `q` points. The swap is done.',
    r'int run[9] = {52, 17, 84, 31, 66, 25, 70, 40, 12};':
        r'Nine values to partition. The pivot will be the first, 52.',
    r'int pv = run[0];':
        r'Keep the pivot value in `pv`. The pivot stays at index 0 while the pointers work, so nothing moves it by mistake.',
    r'int lft = 1;':
        r'The left pointer starts just after the pivot.',
    r'int rgt = 8;':
        r'The right pointer starts at the last index.',
    r'while (lft <= rgt) {':
        r'Go on until the pointers cross. When `lft` passes `rgt`, every value has been put on its side.',
    r'while (lft <= rgt && run[lft] < pv)':
        r'Move `lft` right over values that are already on the correct side, those smaller than the pivot. The test `lft <= rgt` stops it running past `rgt`.',
    r'lft++;':
        r'Step the left pointer one place right.',
    r'while (lft <= rgt && run[rgt] > pv)':
        r'Move `rgt` left over values larger than the pivot. They are already on the correct side. A value equal to the pivot stops both pointers.',
    r'rgt--;':
        r'Step the right pointer one place left.',
    r'printf("lft %d, rgt %d\n", lft, rgt);':
        r'Print where the pointers stopped, just before the swap decision. This gives the three trace lines.',
    r'if (lft <= rgt) {':
        r'Are the pointers still in order? If so, `run[lft]` is too large for the left and `run[rgt]` too small for the right, so they swap.',
    r'swap_cells(&run[lft], &run[rgt]);':
        r'Swap the two wrong-side values. `&run[lft]` is the address of that slot, which is what the helper takes.',
    r'swap_cells(&run[0], &run[rgt]);':
        r'Put the pivot in its final place. It goes to `rgt`, the last index of the small side, not to `lft`. `lft` has run past `rgt` and may hold a larger value.',
    r'printf("pivot %d lands at %d:", pv, rgt);':
        r'Print the pivot and where it landed. It prints `pivot 52 lands at 5:`.',
    r'for (int show = 0; show < 9; show++)':
        r'Walk over the array to print it.',
    r'printf(" %d", run[show]);':
        r'Print one value after a space. Smaller values are before the pivot and larger values after it, but neither side is sorted inside.',

    # Cell 7: quick sort
    r'int split(int *vals, int start, int stop) {':
        r'Partition `[start, stop)` and return the final index of the pivot. It is the same two-pointer partition, with the pivot chosen by the median of three.',
    r'swap_cells(&vals[start], &vals[med_idx(vals, start, stop)]);':
        r'Swap the median of three into the first place. The partition always works with the pivot at `vals[start]`.',
    r'int pv = vals[start];':
        r'Read the pivot value now that it is at the front.',
    r'int lft = start + 1;':
        r'The left pointer starts just after the pivot.',
    r'int rgt = stop - 1;':
        r'The right pointer starts at the last value of the range. It is `stop - 1`, as `stop` is excluded.',
    r'while (lft <= rgt && vals[lft] < pv)':
        r'Move `lft` right over values smaller than the pivot.',
    r'while (lft <= rgt && vals[rgt] > pv)':
        r'Move `rgt` left over values larger than the pivot.',
    r'swap_cells(&vals[lft], &vals[rgt]);':
        r'Swap the two wrong-side values.',
    r'swap_cells(&vals[start], &vals[rgt]);':
        r'Put the pivot at `rgt`, its final place.',
    r'return rgt;':
        r'Hand back the pivot’s index, so `quick_sort` can see where the two sides begin and end.',
    r'void quick_sort(int *vals, int start, int stop) {':
        r'Sort `[start, stop)` with no spare array. All the work happens in the partition.',
    r'int p = split(vals, start, stop);':
        r'Partition the range. After this the pivot is final at index `p`, with smaller values before it and larger after.',
    r'printf("[%d, %d): pivot %d now at %d\n", start, stop, vals[p], p);':
        r'Print the range and the pivot that was fixed. The lines come in pre-order: pivot first, then the whole left side, then the right side.',
    r'quick_sort(vals, start, p);':
        r'Sort the left side `[start, p)`. The pivot at `p` is excluded.',
    r'quick_sort(vals, p + 1, stop);':
        r'Sort the right side `[p + 1, stop)`. A call that included the pivot could receive the same range again and never stop.',
    r'int run[8] = {71, 20, 55, 9, 83, 36, 47, 62};':
        r'Eight unsorted values.',
    r'quick_sort(run, 0, 8);':
        r'Sort the whole range `[0, 8)`. Each line printed is one pivot finding its place.',
    r'for (int show = 0; show < 8; show++)':
        r'Walk over the sorted array to print it.',
    r'printf("%d ", run[show]);':
        r'Print one value and a space. The final row is in order.',

    # Cell 8: counting comparisons
    r'int looks;':
        r'A global comparison counter, so the small `smaller` function can add to it.',
    r'int smaller(int x, int y) {':
        r'Compare two ints and count the comparison. Every comparison in the partition goes through it, so the counter is exact.',
    r'return x < y;':
        r'Give back 1 if `x` is smaller and 0 if not.',
    r'int split(int *vals, int start, int stop, int use_median) {':
        r'The partition again. `use_median` chooses the pivot: 0 takes the first value, 1 takes the median of three.',
    r'if (use_median)':
        r'A number is true when it is not 0. When the flag is on, do the median swap below. When it is off, the first value stays the pivot.',
    r'while (lft <= rgt && smaller(vals[lft], pv))':
        r'Move `lft` over values smaller than the pivot. The test goes through `smaller`, so it is counted.',
    r'while (lft <= rgt && smaller(pv, vals[rgt]))':
        r'Move `rgt` over values larger than the pivot. `smaller(pv, vals[rgt])` means "pivot is smaller than this value".',
    r'void quick_sort(int *vals, int start, int stop, int use_median) {':
        r'Quick sort that passes the choice of pivot down to each partition.',
    r'int p = split(vals, start, stop, use_median);':
        r'Partition with the chosen pivot rule. The pivot is final at `p`.',
    r'quick_sort(vals, start, p, use_median);':
        r'Sort the left side, with the same rule.',
    r'quick_sort(vals, p + 1, stop, use_median);':
        r'Sort the right side, with the same rule.',
    r'int run[64];':
        r'Room for 64 values.',
    r'for (int use_median = 0; use_median < 2; use_median++) {':
        r'Run twice: first with the first value as pivot, then with the median of three.',
    r'for (int at = 0; at < 64; at++)':
        r'Fill all 64 slots.',
    r'run[at] = at;':
        r'Fill with 0, 1, 2, up to 63: a sorted array. This is the worst case for a first-value pivot.',
    r'quick_sort(run, 0, 64, use_median);':
        r'Sort the sorted array and count the comparisons.',
    r'printf("%s: %d comparisons\n", use_median ? "median of three" : "first value as pivot", looks);':
        r'Print a label and the count. `%s` prints a string, and `x ? p : q` picks `p` if `x` is true. It prints 2079 for the first value and 295 for the median of three.',

    # Cell 9: three-way partition
    r'int run[7] = {6, 2, 6, 9, 1, 6, 4};':
        r'Seven values with three 6s. The 6s are the pivot value.',
    r'int pv = 6;':
        r'The pivot value. The partition groups the values smaller than, equal to and larger than it.',
    r'int small_end = 0;':
        r'The end of the smaller region. The smaller region is `[0, small_end)`, empty at the start.',
    r'int at = 0;':
        r'The next value to look at. The equal region is `[small_end, at)`.',
    r'int large_end = 6;':
        r'The last index not yet looked at. Everything after it is larger than the pivot.',
    r'while (at <= large_end) {':
        r'Go on while there are values not yet looked at. The region `[at, large_end]` shrinks each step.',
    r'if (run[at] < pv) {':
        r'Is this value smaller than the pivot? Then it belongs in the smaller region.',
    r'int hold = run[small_end];':
        r'Save the first value of the equal region. It is about to be swapped out.',
    r'run[small_end++] = run[at];':
        r'Put the small value at the end of the smaller region, then grow that region by 1. `small_end++` uses the old value, then adds 1.',
    r'run[at++] = hold;':
        r'Put the saved equal value at `at`, then move on. The value that came from the equal region is known to be equal, so it needs no second look.',
    r'} else if (run[at] > pv) {':
        r'Otherwise, is this value larger than the pivot? Then it belongs at the right end.',
    r'int hold = run[large_end];':
        r'Save the last unlooked value. It is about to move to `at`.',
    r'run[large_end--] = run[at];':
        r'Put the large value at the right end, then shrink the unlooked region by 1. `large_end--` uses the old value, then subtracts 1.',
    r'run[at] = hold;':
        r'The saved value from the right lands at `at`. `at` does not advance, since that value has not been compared yet.',
    r'} else':
        r'Otherwise the value equals the pivot.',
    r'at++;':
        r'Leave it in the equal region and look at the next value.',
    r'for (int show = 0; show < 7; show++)':
        r'Walk over the array to print it. The row `2 4 1 6 6 6 9` shows the three regions in order.',
    r'printf("smaller [0, %d), equal [%d, %d], larger (%d, 7)\n", small_end, small_end, large_end, large_end);':
        r'Print the three regions from the final indices. The brackets are text: `[` includes an end and `)` or `(` excludes it. It prints `smaller [0, 3), equal [3, 5], larger (5, 7)`.',

    # Cell 10: quick sort is not stable
    r'struct rec { int key; char tag; };':
        r'A record type: a `key` to sort by and a one-letter `tag` that rides along. The tag shows the order of equal keys.',
    r"struct rec rows[5] = {{5, 'p'}, {8, 'a'}, {2, 'c'}, {8, 'b'}, {1, 'd'}};":
        r'Five records. The two with key 8 are tagged `a` and `b`, in that order, so you can see if their order holds. The pivot key is 5.',
    r'int pv = rows[0].key;':
        r'The pivot key is the key of the first record. `.key` reads the key field of a record.',
    r'int rgt = 4;':
        r'The right pointer starts at the last record.',
    r'while (lft <= rgt && rows[lft].key < pv)':
        r'Move `lft` over records with a smaller key.',
    r'while (lft <= rgt && rows[rgt].key > pv)':
        r'Move `rgt` over records with a larger key.',
    r'struct rec hold = rows[lft];':
        r'Save a whole record for the swap, key and tag together.',
    r'rows[lft] = rows[rgt];':
        r'Copy one whole record over another. A record assigns in one statement.',
    r'rows[rgt] = hold;':
        r'Put the saved record on the right. This long swap sends 8a past 8b and breaks their order.',
    r'struct rec hold = rows[0];':
        r'Save the pivot record, to swap it into its final place after the pointers cross.',
    r'rows[0] = rows[rgt];':
        r'Move the last record of the small side to the front.',
    r'for (int at = 0; at < 5; at++)':
        r'Walk over the records to print them.',
    r'printf("%c", rows[at].tag);':
        r'Print only the tag. `%c` is the print code for one character. The row `cdpba` shows `b` before `a`, the reverse of the order they went in.',
}
