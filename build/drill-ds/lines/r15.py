"""
LINES · DS DRILL · ROUND 15 (dynamic programming)
One plain-English reading for every code line the round 15 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. Each table
cell is described by what it means and by which earlier cells it reads, and each
loop says why it runs up or down. The build refuses a missing reading and a
reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: plain recursive Fibonacci, and how many calls it makes
    r'#include <stdio.h>':
        r'Load the declarations for `printf`, the print function this lesson uses.',
    r'long calls = 0;':
        r'A global counter for calls to `fib`. `long` is a whole-number type that holds larger values than `int` does. Plain `fib(45)` makes over 3.6 billion calls, more than an `int` holds.',
    r'long fib(int n) {':
        r'Start the function that returns the Fibonacci number `n`. The result is `long` because `fib(47)` is already too large for an `int`.',
    r'calls++;':
        r'Count this call, as the very first step. It runs on every call, so the counter shows the true cost. `++` means "add 1".',
    r'if (n < 2)':
        r'Test for the two base cases, `fib(0)` and `fib(1)`. They need no recursion.',
    r'return n;':
        r'For `n` 0 or 1 the answer is `n` itself: `fib(0)` is 0 and `fib(1)` is 1.',
    r'return fib(n - 1) + fib(n - 2);':
        r'The recurrence itself. Each call makes two smaller calls, and both repeat work the other one does. This overlap is why the call count explodes.',
    r'int main(void) {':
        r'Start of the program. Every C program begins to run at `main`.',
    r'for (int n = 10; n <= 30; n += 5) {':
        r'Try `n` = 10, 15, 20, 25 and 30. `n += 5` adds 5 each time. The steps show how the call count grows.',
    r'calls = 0;':
        r'Reset the counter, so each `n` is counted alone.',
    r'long value = fib(n);':
        r'Run the plain recursion and keep the answer.',
    r'printf("fib(%d) = %ld after %ld calls\n", n, value, calls);':
        r'Print `n`, the answer and the call count. `printf` prints text. `%d` takes a whole `int`. `%ld` takes a `long`. `\n` ends the line. The output shows 2692537 calls for `fib(30)`.',
    r'return 0;':
        r'End the program and tell the system that it succeeded.',

    # Cell 2: memoization
    r'long known[100];':
        r'The memo table. `known[n]` holds `fib(n)` once it is computed. A global array starts all zeros, so 0 means "not computed yet". That is safe, because `fib(n)` for `n` 2 or more is never 0.',
    r'if (known[n] != 0)':
        r'Look the answer up first. A non-zero cell means this subproblem is already solved.',
    r'return known[n];':
        r'Return the stored answer at once. This single line cuts off the whole repeated subtree of calls.',
    r'known[n] = fib(n - 1) + fib(n - 2);':
        r'Compute the answer once, and store it before returning. Without the store the answer stays right but the cost stays exponential.',
    r'long value = fib(30);':
        r'Ask for `fib(30)` with the memo in place.',
    r'printf("fib(30) = %ld after %ld calls\n", value, calls);':
        r'Print the answer and the call count. The output shows 59 calls, not 2.7 million.',
    r'value = fib(31);':
        r'Ask for the next number. Its two inputs are already in the table, so almost nothing runs.',
    r'printf("fib(31) = %ld after %ld more calls\n", value, calls);':
        r'Print the answer and the calls since the reset. The output shows 3 more calls: `fib(31)` itself, then two lookups.',

    # Cell 3: tabulation
    r'long table[41];':
        r'The table for bottom-up filling. `table[k]` means `fib(k)`. It has 41 cells, for 0 to 40.',
    r'table[0] = 0;':
        r'Base case: `fib(0)` is 0. The loop cannot compute it, because it would read below index 0.',
    r'table[1] = 1;':
        r'Base case: `fib(1)` is 1.',
    r'for (int k = 2; k <= 40; k++)':
        r'Fill the cells from 2 up to 40. The loop goes upward because `table[k]` reads the two cells below it, and those must be filled first.',
    r'table[k] = table[k - 1] + table[k - 2];':
        r'Each cell is the sum of the two cells before it. This is the same recurrence as `fib`, now with no call.',
    r'printf("table: fib(40) = %ld\n", table[40]);':
        r'Print the last cell. The output shows 102334155.',
    r'long older = 0, newer = 1;':
        r'Keep only the last two values, not the whole table. `older` is `fib(k - 2)` and `newer` is `fib(k - 1)`. Each cell reads only those two, so no older value is needed.',
    r'for (int k = 2; k <= 40; k++) {':
        r'The same 39 steps, but with two variables instead of 41 cells.',
    r'long next = older + newer;':
        r'Work out the next number from the two kept values.',
    r'older = newer;':
        r'Slide the window one step: the newer value becomes the older one. This runs before the next line, or `newer` would be lost.',
    r'newer = next;':
        r'The new number becomes the newer value.',
    r'printf("two values: fib(40) = %ld\n", newer);':
        r'Print the result. The output shows the same 102334155 as the table, in O(1) memory.',

    # Cell 4: grid paths
    r'''int ways[6];''':
        r"""The state: `ways[k]` is the number of ways to climb k stairs. There are 6 cells, for 0 to 5 stairs.""",
    r'''ways[0] = 1;                         /* base cases */''':
        r"""There is one way to climb 0 stairs: do nothing.""",
    r'''ways[1] = 1;''':
        r"""There is one way to climb 1 stair: one step of 1.""",
    r'''for (int k = 2; k <= 5; k++)         /* smallest first */''':
        r"""The order: go upward from 2, so that the two smaller cells are full before cell k reads them.""",
    r'''ways[k] = ways[k - 1] + ways[k - 2];''':
        r"""The recurrence. If the last step was 1, you stood on stair k - 1 before it. If it was 2, you stood on stair k - 2. Add the two counts.""",
    r'''for (int k = 0; k <= 5; k++)''':
        r"""Go through all six cells to print them.""",
    r'''printf("%d ", ways[k]);''':
        r"""Print one count and a space. The last one, `ways[5]`, is the answer for 5 stairs.""",
    r'int open[5][5] = {{1, 1, 1, 1, 1},':
        r'A 5 by 5 map. 1 means the cell is open and 0 means blocked. The first row is shown here, and the next four rows follow.',
    r'{1, 0, 1, 1, 1},':
        r'Row 1. The 0 in column 1 is a blocked cell.',
    r'{1, 1, 1, 0, 1},':
        r'Row 2. Column 3 is blocked.',
    r'{1, 1, 1, 1, 1},':
        r'Row 3. All cells are open.',
    r'{0, 1, 1, 1, 1}};':
        r'Row 4. The bottom-left cell is blocked. The `}};` closes the rows and the array.',
    r'long paths[5][5];':
        r'The DP table. `paths[row][col]` means the number of ways to reach that cell from the top-left corner, moving only right or down.',
    r'for (int row = 0; row < 5; row++)':
        r'Go through the rows from top to bottom. A cell reads the cell above it, so the rows above must be done first.',
    r'for (int col = 0; col < 5; col++) {':
        r'Go through each row from left to right. A cell also reads the cell to its left, so that one must be done first.',
    r'if (!open[row][col])':
        r'Test for a blocked cell. `!` means "not", so this is true when the cell holds 0.',
    r'paths[row][col] = 0;':
        r'No path can pass through a blocked cell, so its count is 0.',
    r'else if (row == 0 && col == 0)':
        r'Test for the start corner. `&&` means "and".',
    r'paths[row][col] = 1;':
        r'Base case: there is exactly one way to be at the start, which is to do nothing.',
    r'else':
        r'Every other open cell.',
    r'paths[row][col] = (row > 0 ? paths[row - 1][col] : 0) + (col > 0 ? paths[row][col - 1] : 0);':
        r'A path into this cell came from above or from the left, so add the two counts. `a ? b : c` means "if `a` use `b`, else `c`". The tests `row > 0` and `col > 0` give 0 for a neighbour that is off the grid, so no read goes outside the array.',
    r'for (int row = 0; row < 5; row++) {':
        r'Print the table, one row per pass.',
    r'for (int col = 0; col < 5; col++)':
        r'Print each cell of the row.',
    r'printf("%3ld", paths[row][col]);':
        r'Print one count, right-aligned in 3 spaces. `%ld` is a `long` number and the 3 is the width. The columns line up. The bottom-right cell shows 17.',
    r'printf("\n");':
        r'End the row.',

    # Cell 5: fewest coins
    r'int coin[] = {1, 3, 4};':
        r'The coin values. With 1, 3 and 4 the greedy rule fails, which the output shows.',
    r'int best[11], first[11];':
        r'Two tables for sums 0 to 10. `best[s]` is the fewest coins that make `s`. `first[s]` is one coin used in that best answer, so the coins can be read back.',
    r'best[0] = 0;':
        r'Base case: zero coins make the sum 0. Every other cell is built on this one.',
    r'for (int sum = 1; sum <= 10; sum++) {':
        r'Fill the sums upward. `best[sum]` reads cells for smaller sums, and those are already done.',
    r'best[sum] = sum + 1;':
        r'Start with a value that is larger than any real answer. The set has a 1 coin, so no sum needs more than `sum` coins. Any real candidate then beats it.',
    r'for (int pick = 0; pick < 3; pick++)':
        r'Try each coin as the last coin used.',
    r'if (coin[pick] <= sum && best[sum - coin[pick]] + 1 < best[sum]) {':
        r'The coin must fit, and using it must beat the best so far. Using coin `c` costs `best[sum - c] + 1`: the best for the rest, plus this one coin. The fit test comes first, so the index never goes below 0.',
    r'best[sum] = best[sum - coin[pick]] + 1;':
        r'Record the new best count.',
    r'first[sum] = coin[pick];':
        r'Record which coin gave it, so the answer can be traced back.',
    r'printf("%2d: %d coins:", sum, best[sum]);':
        r'Print the sum and the fewest coins. `%2d` is a whole number in 2 spaces, so the sums line up.',
    r'for (int left = sum; left > 0; left -= first[left])':
        r'Read the coins back. Start with the whole sum in `left`, then subtract the coin recorded for it, and repeat until nothing is left. `left -= x` means "subtract `x` from `left`".',
    r'printf(" %d", first[left]);':
        r'Print the coin that the table recorded for what is left.',
    r'int greedy = 0;':
        r'A counter for the greedy method, for comparison.',
    r'for (int left = sum, pick = 2; left > 0; )':
        r'Greedy: start from the largest coin, index 2, with the whole sum left. The loop has no step part, because the body changes `left` or `pick` itself.',
    r'if (coin[pick] <= left) {':
        r'If the coin fits, take it.',
    r'left -= coin[pick];':
        r'Subtract the coin from what is left.',
    r'greedy++;':
        r'Count the coin. Greedy never undoes a choice, which is why it can be wrong.',
    r'} else':
        r'The coin is too big to fit.',
    r'pick--;':
        r'Move to the next smaller coin.',
    r'printf("   greedy %d\n", greedy);':
        r'Print the greedy count. For 6 it shows 3 coins (4, 1, 1), while the DP count is 2 (3, 3).',

    # Cell 6: longest common subsequence
    r'#include <string.h>':
        r'Load the declarations for `strlen`, which counts the letters in a string.',
    r'const char *top = "STONE", *side = "NOTES";':
        r'Two words, held as text. `top` runs along the columns and `side` down the rows. `const char *` is a pointer to text that the code does not change.',
    r'int wide = strlen(top), tall = strlen(side);':
        r'Count the letters in each: 5 and 5. `wide` is the number of columns and `tall` the number of rows, not counting the empty prefix.',
    r'int t[6][6];':
        r'The table. `t[i][j]` means the LCS length of the first `i` letters of `side` and the first `j` of `top`. The size is 6 by 6, one more than the word length, for the empty prefix at index 0.',
    r'for (int i = 0; i <= tall; i++)':
        r'Go down the rows from 0. Each cell reads the row above, so rows go in increasing order.',
    r'for (int j = 0; j <= wide; j++) {':
        r'Go along each row from 0. A cell also reads the cell to its left.',
    r'if (i == 0 || j == 0)':
        r'Test for the empty prefix: row 0 or column 0. `||` means "or".',
    r't[i][j] = 0;':
        r'Nothing in common with an empty string, so the length is 0.',
    r'else if (side[i - 1] == top[j - 1])':
        r'Compare the last letters of the two prefixes. Table index `i` means `i` letters, so the letter is at string index `i - 1`.',
    r't[i][j] = t[i - 1][j - 1] + 1;':
        r'The letters match, so they extend the best answer for both shorter prefixes by 1. This reads the cell up and to the left.',
    r't[i][j] = t[i - 1][j] > t[i][j - 1] ? t[i - 1][j] : t[i][j - 1];':
        r'The letters differ, so at least one of them is not used. Take the larger of the cell above and the cell to the left. `a ? b : c` means "if `a` use `b`, else `c`", so this is a max.',
    r'printf("    ");':
        r'Print blanks to leave room for the row letters in the header line.',
    r'for (int j = 0; j < wide; j++)':
        r'Walk along `top` to print its letters as column headers.',
    r'printf(" %c", top[j]);':
        r'Print one letter. `%c` takes a single character.',
    r'for (int i = 1; i <= tall; i++) {':
        r'Print the table rows 1 to `tall`. The empty row and column are not printed.',
    r'printf("  %c ", side[i - 1]);':
        r'Print the row letter at the start of the row. It is at `i - 1`, as before.',
    r'for (int j = 1; j <= wide; j++)':
        r'Print each cell of the row.',
    r'printf(" %d", t[i][j]);':
        r'Print one table cell, after a space that keeps the numbers apart.',
    r'printf("LCS length %d\n", t[tall][wide]);':
        r'Print the answer, the bottom-right cell. It covers both whole words. The output shows 2.',

    # Cell 7: 0/1 knapsack
    r'''int best[4][10] = {0};               /* row 0: no items, so 0 */''':
        r"""The table: 4 rows for 0 to 3 items, and 10 columns for bag sizes 0 to 9. `{0}` fills it with 0. Row 0 is already right, because no items are worth nothing.""",
    r'''for (int i = 1; i <= 3; i++)''':
        r"""Fill one row for each item. Row i may use the first i items.""",
    r'''for (int w = 0; w <= 9; w++) {''':
        r"""Go through every bag size, from 0 to 9.""",
    r'''best[i][w] = best[i - 1][w];                 /* leave item i out */''':
        r"""First choice: leave item i out. The best is then the cell above, which used only the items before it.""",
    r'''if (kg[i - 1] <= w) {''':
        r"""Can the item go in at all? Its weight is `kg[i - 1]`, because arrays count from 0.""",
    r'''int packed = value[i - 1] + best[i - 1][w - kg[i - 1]];''':
        r"""Second choice: pack it. You get its value, plus the best for the space that is left, from the row above. The row above cannot contain item i, so the item is packed at most once.""",
    r'''if (packed > best[i][w])                 /* or pack it */''':
        r"""Is packing better than leaving it out?""",
    r'''best[i][w] = packed;''':
        r"""Yes: keep the larger value.""",
    r'''for (int i = 0; i <= 3; i++) {''':
        r"""Print the table, one row for each number of items.""",
    r'''for (int w = 2; w <= 9; w++)''':
        r"""Go along the row, one bag size at a time. Start at 2, the lightest item, because every value before it is 0.""",
    r'''printf("%3d", best[i][w]);''':
        r"""Print the value in 3 columns, so the numbers line up.""",
    r'int kg[] = {4, 3, 2};':
        r'The weight of each of 3 items, in kg.',
    r'int value[] = {9, 7, 4};':
        r'The value of each item. Item 0 weighs 4 kg and is worth 9.',
    r'int down[10] = {0}, up[10] = {0};':
        r'Two one-dimensional tables for bag sizes 0 to 9, both all zeros. `{0}` fills the whole array with 0. One loop runs the capacity downward and one upward, to show the difference.',
    r'for (int item = 0; item < 3; item++) {':
        r'Add the items one at a time. Each pass updates both tables for one more item.',
    r'for (int room = 9; room >= kg[item]; room--)':
        r'Go through the bag sizes from 9 down to the item’s weight. Smaller bags cannot hold it. Running downward means `down[room - kg[item]]` still holds the value from before this item, so the item is packed at most once.',
    r'if (down[room - kg[item]] + value[item] > down[room])':
        r'Would packing the item beat leaving it out? Packing gives the value of the item plus the best for the space left over. Leaving it out keeps `down[room]`.',
    r'down[room] = down[room - kg[item]] + value[item];':
        r'Store the better value.',
    r'for (int room = kg[item]; room <= 9; room++)':
        r'The same loop, but upward. This is the trap. A cell lower down was already changed for this item, so it is read after the item was added.',
    r'if (up[room - kg[item]] + value[item] > up[room])':
        r'The same test on the other table. Here `up[room - kg[item]]` may already include this item.',
    r'up[room] = up[room - kg[item]] + value[item];':
        r'Store the value. The item can now be packed twice or more, which a 0/1 bag does not allow.',
    r'printf("bag 9, each item once: %d\n", down[9]);':
        r'Print the best value for a 9 kg bag. The output shows 20.',
    r'printf("bag 9, loop run upward: %d\n", up[9]);':
        r'Print the upward result. The output shows 21, a value that 0/1 packing cannot reach, so the upward loop is wrong here.',
}
