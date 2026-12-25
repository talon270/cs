"""
LINES · C DRILL · ROUND 6 (arrays)
One plain-English reading for every code line the round 6 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    r'''int marks[5];        /* five ints: marks[0] to marks[4] */''':
        r'''Make an array: five ints side by side in memory, under one name. The square brackets hold the count. The items are named `marks[0]` to `marks[4]`, because counting starts at 0.''',
    r'''// input: 4 ⏎ 1 2 3 4''':
        r'''A note: the keyboard input is 4, then four numbers: 1 2 3 4.''',
    r'''int n, A[100];''':
        r'''Make `n` for the count and an array `A` with room for up to 100 numbers. Only the first `n` slots will be used.''',
    r'''scanf("%d", &n);''':
        r'''Read how many numbers will follow. `&n` is the address of `n`, so `scanf` can store the value there.''',
    r'''for (int i = 0; i < n; ++i)''':
        r'''Loop over the slots 0 to `n - 1`. `++i` adds 1 to `i`, like `i++` here. The last slot is `n - 1`, not `n`.''',
    r'''scanf("%d", &A[i]);''':
        r'''Read one number into slot `i`. `&A[i]` is the address of that slot, so `scanf` can fill it.''',
    r'''for (int i = n - 1; i >= 0; --i)''':
        r'''Loop backward, from the last slot down to slot 0. `--i` takes 1 off `i`. Start at `n - 1`, because `A[n]` is past the end.''',
    r'''printf("%d ", A[i]);''':
        r'''Print each number and a space. Going backward prints the input in reverse order: 4 3 2 1.''',
    r'''printf("\n");''':
        r'''Print one newline to end the output line.''',
    r'''int data[4];''':
        r'''Make an array of four ints, to see where each slot sits in memory.''',
    r'''for (int i = 0; i < 4; i++)''':
        r'''Loop over the four slots.''',
    r'''printf("%d ", (int)((char *)&data[i] - (char *)&data[0]));''':
        r'''Print how many bytes slot `i` sits after slot 0. `&data[i]` is the address of slot `i`. `(char *)` is a cast that makes the addresses count in single bytes. Without it, the difference counts whole ints: 0 1 2 3. Round 8 explains this cast. The outer `(int)` turns the result into an int for `%d`. The output 0 4 8 12 shows 4 bytes per int.''',
    r'''int full[] = {3, 1, 4, 1, 5};''':
        r'''Make an array and let the compiler count the items. With `[]` empty, the size is 5, from the five values in braces.''',
    r'''int part[6] = {9, 8};''':
        r'''Make an array of 6 and give only two values. The other four slots are set to 0 by C.''',
    r'''printf("%d %d %d\n", full[2], part[1], part[5]);''':
        r'''Print three slots. `full[2]` is the third item, 4. `part[1]` is 8. `part[5]` is a slot that C filled with 0.''',
    r'''// input: 2.5 4 1.25''':
        r'''A note: the keyboard input is 2.5, then 4, then 1.25.''',
    r'''double a[3];''':
        r'''Make an array of three doubles.''',
    r'''for (int j = 0; j < 3; j++)''':
        r'''A loop that visits each slot, 0 to 2. Its body is the next line.''',
    r'''scanf("%lf", &a[j]);''':
        r'''Read one double into slot `j`. `scanf` needs `%lf` for a double, where `printf` takes `%f`.''',
    r'''printf("%.2f ", a[j]);''':
        r'''Print each slot with 2 digits after the point. A second loop does this, so the reads all finish first.''',
    r'''int a[] = {5, 3, 8, 1, 9, 2, 7};''':
        r'''Make an array of seven ints and let C count them.''',
    r'''int n = sizeof a / sizeof a[0];''':
        r'''Work out the number of items. `sizeof a` is the whole array in bytes, 28. `sizeof a[0]` is one item, 4. The division gives 7.''',
    r'''printf("%zu bytes, %d elements\n", sizeof a, n);''':
        r'''Print the total bytes and the item count, so you can see the two numbers that the division used.''',
    r'''int a[] = {72, 83, 65, 80, 76}, n = 5, sum = 0;''':
        r'''Make an array of five marks, the count, and a total that starts at 0.''',
    r'''for (int i = 0; i < n; i++)''':
        r'''Loop over every slot.''',
    r'''sum += a[i];''':
        r'''Add each mark to `sum`. `+=` is short for `sum = sum + a[i]`.''',
    r'''printf("%d %.1f\n", sum, (double)sum / n);''':
        r'''Print the total and the average. `(double)sum` is a cast: it makes the sum a double before the division, so the average keeps its fraction. Without it, the division would drop the fraction.''',
    r'''int a[] = {7, -2, 9, -5, 3}, n = 5;''':
        r'''Make an array that has negative values, and its count.''',
    r'''int min = a[0], at = 0;''':
        r'''Start with the first item as the smallest so far, and remember its index, 0. Starting from `a[0]` is safe for any values, negative ones included.''',
    r'''for (int i = 1; i < n; i++)''':
        r'''Loop from slot 1, because slot 0 is already the first candidate.''',
    r'''if (a[i] < min) {''':
        r'''If this item is smaller than the smallest so far, the block that follows runs.''',
    r'''min = a[i];''':
        r'''Save the new smallest value.''',
    r'''at = i;''':
        r'''Save where it sits, as the index.''',
    r'''printf("min %d at index %d\n", min, at);''':
        r'''Print the smallest value and its index after the loop.''',
    r'''int gp[] = {9, 8, 10, 7}, cr[] = {4, 3, 4, 2};''':
        r'''Make two arrays side by side: the grade points and the credits of four courses. Slot `i` in one array belongs with slot `i` in the other.''',
    r'''int gp_sum = 0, cr_sum = 0;''':
        r'''Make two totals that start at 0.''',
    r'''for (int i = 0; i < 4; i++) {''':
        r'''Loop over the four courses. The braces hold two statements.''',
    r'''gp_sum += gp[i] * cr[i];''':
        r'''Add grade points times credits. A course with more credits counts for more.''',
    r'''cr_sum += cr[i];''':
        r'''Add the credits to the credit total.''',
    r'''printf("CGPA %.2f\n", (double)gp_sum / cr_sum);''':
        r'''Print the weighted average with 2 digits after the point. The cast makes the division keep its fraction.''',
    r'''int a[] = {1, 2, 3, 4, 5}, n = 5;''':
        r'''Make an array and its length, ready to reverse in place.''',
    r'''for (int i = 0, j = n - 1; i < j; i++, j--) {''':
        r'''Run two counters at once: `i` from the front, `j` from the back. The `,` lets each part hold two things. They meet in the middle, and the loop stops when `i` reaches `j`.''',
    r'''int t = a[i];''':
        r'''Hold the front item in a spare variable, `t`. Without it, the next line would overwrite the only copy.''',
    r'''a[i] = a[j];''':
        r'''Copy the back item into the front slot.''',
    r'''a[j] = t;''':
        r'''Put the saved front item into the back slot. The two items have swapped places.''',
    r'''printf("%d", a[i]);''':
        r'''Print each number with no space. The output is 54321, so the array is reversed.''',
    r'''int a[5] = {1, 2, 3, 4, 5};''':
        r'''Make an array to shift to the left, with a size of 5 and five values.''',
    r'''a[i] = a[i + 1];''':
        r'''Copy the next item into slot `i`. Each item moves one place to the left, so the front item, 1, is lost. Slot 4 has no item to its right, so it keeps its 5. The output is 23455.''',
    r'''for (int i = 0; i < 5; i++)''':
        r'''A loop over all five slots to print them. It is a separate loop, since the one that shifts stops at 3.''',
    r'''for (int i = 1; i < 5; i++)     /* wrong direction */''':
        r'''The wrong loop direction: starting at slot 1 and walking up. The comment marks the fault.''',
    r'''a[i] = a[i - 1];''':
        r'''Copy the item on the left into slot `i`. Slot 1 gets 1 from slot 0. Slot 2 then gets 1 from slot 1. Slot 3 gets 1 from slot 2. Slot 4 gets 1 from slot 3. The output is 11111.''',
    r'''// warns: -Wmissing-braces''':
        r'''A note: the compiler warns that the next line leaves out the inner braces.''',
    r'''int a[2][3] = {1, 2, 3, 4, 5, 6};''':
        r'''Fill a 2 by 3 table, 2 rows and 3 columns, with six values in one flat list. C fills row by row. The compiler warns, because the inner braces are missing.''',
    r'''int b[2][3] = {{1, 2, 3}, {4, 5, 6}};''':
        r'''The same table, with one inner brace for each row. This is the clear form.''',
    r'''int c[][3] = {{1, 2, 3}, {4, 5, 6}};''':
        r'''The same table with the row count left out. C counts the rows, but needs the column count, 3.''',
    r'''printf("%d %d %d\n", a[1][0], b[1][1], c[0][2]);''':
        r'''Print three items. `a[1][0]` is row 1, column 0: the 4. `b[1][1]` is 5. `c[0][2]` is 3.''',
    r'''int a[2][3] = {{1, 2, 3}, {4, 5, 6}}, b[2][3] = {{10, 20, 30}, {40, 50, 60}};''':
        r'''Make two 2 by 3 tables, to add them cell by cell.''',
    r'''for (int i = 0; i < 2; i++) {''':
        r'''The outer loop goes down the rows. Braces hold the inner loop and the newline.''',
    r'''printf("%3d", a[i][j] + b[i][j]);''':
        r'''Print the sum of the cells. `%3d` pads each number to 3 characters, so columns line up. The inner loop that goes across columns is the line above.''',
    r'''char c1[8] = {'a', 'b', 'h', 'i', 'j', 'i', 't', '\0'};''':
        r'''Make a string by hand: seven letters, then `'\0'`. `'\0'` is the zero byte that marks the end of a string.''',
    r'''char c2[8] = "abhijit";''':
        r'''Make the same string with a short form. The compiler adds the `'\0'` for you. Seven letters need 8 slots.''',
    r'''printf("%s %s %zu\n", c1, c2, sizeof c2);''':
        r'''Print both with `%s`, which stops at the zero byte, and then the size of `c2`. Both print abhijit, and the size is 8.''',
}
