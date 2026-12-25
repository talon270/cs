"""
LINES · DS DRILL · ROUND 12 (hashing: chaining, probing, tombstones)
One plain-English reading for every code line the round 12 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: the chance of no collision
    r'double clear = 1.0;':
        r'The chance that no two keys have collided so far. It starts at 1.0, which means certain: with no keys there is nothing to collide. `double` is a number with a fraction.',
    r'int m = 100;':
        r'The number of slots in the table.',
    r'for (int n = 1; n <= 20; n++) {':
        r'Add the keys one at a time, from the first to the twentieth. `n` is the number of keys in the table after this key arrives.',
    r'clear *= (double)(m - (n - 1)) / m;':
        r'Multiply the chance by the chance that key number `n` misses the `n - 1` slots already taken. That chance is `(m - (n - 1)) / m`. `(double)` turns the top into a fraction first. Whole-number division would give 0 for every key after the first. `*=` means "multiply this variable by".',
    r'if (n == 5 || n == 12 || n == 20)':
        r'Print only for three sizes. `||` means "or". The other 17 rows would only fill the screen.',
    r'printf("%2d keys, %d slots: no collision with chance %.2f\n", n, m, clear);':
        r'Print the key count, the slot count and the chance. `%2d` prints a whole number at least 2 characters wide. `%.2f` prints a fraction with 2 digits after the point. It shows 0.90, 0.50 and 0.13.',

    # Cell 2: the sum hash against the rolling hash
    r'const char *w[] = {"tape", "pate", "tapes"};':
        r'Three words to hash. `w[]` is an array of strings. A string is the address of its first character, so the type is `char *`. `const` says the code will not change the letters. "tape" and "pate" are anagrams.',
    r'for (int word = 0; word < 3; word++) {':
        r'Take the three words one by one.',
    r'unsigned sum = 0, rolled = 0;':
        r'Two hash values for this word, both starting at 0. `unsigned` means a whole number that is never negative. This matters for `%`, which gives a negative answer for a negative number. `sum` adds the codes. `rolled` is the rolling hash.',
    r"for (const char *ch = w[word]; *ch != '\0'; ch++) {":
        r'Walk over the letters of the word. `ch` points at one letter. `*ch` is that letter. A string ends with the character `\0`, which has code 0, so the loop stops there. `ch++` moves the pointer to the next letter.',
    r'sum += (unsigned char)*ch;':
        r'Add the code of the letter to `sum`. `+=` means "add to this variable". The cast `(unsigned char)` makes the code a non-negative number. Addition ignores order, so anagrams give the same sum.',
    r'rolled = rolled * 31 + (unsigned char)*ch;':
        r'Multiply the running value by 31, then add the next code. The multiplication gives each position a different weight, so order changes the result. 31 is the constant this drill uses.',
    r'printf("%-6s sum %u -> slot %2u, rolled %u -> slot %2u\n", w[word], sum, sum % 11, rolled, rolled % 11);':
        r'Print the word, both hash values and both slots for a table of 11. `%-6s` prints a string, left-aligned in 6 characters. `%u` prints an unsigned number. `%2u` is `%u` at least 2 wide. `% 11` is the remainder after division by 11: the slot.',

    # Cell 3: % with a negative number
    r'printf("%d %d %d\n", -7 % 5, 7 % 5, ((-7 % 5) + 5) % 5);':
        r'Show how `%` treats a negative number. In C, `-7 % 5` is -2: the remainder takes the sign of the left side. `7 % 5` is 2. Adding 5 and taking `% 5` again turns -2 into 3, a valid slot. It prints `-2 2 3`.',

    # Cell 4: separate chaining
    r'struct entry { int key; struct entry *next; };':
        r'A chain node: a `key` and a pointer, `next`, to the next node in the same chain. `*` means "pointer". It holds the address of another node, or `NULL` at the end of the chain.',
    r'struct entry pool[8];':
        r'A fixed supply of 8 nodes. Using an array instead of `malloc` keeps the example short. Six are used.',
    r'struct entry *table[5] = {NULL};':
        r'The hash table: 5 slots, each a pointer to the head of a chain. `{NULL}` sets the first slot to `NULL`, and C sets all the rest to 0, which is also `NULL`. So every chain starts empty.',
    r'int keys[] = {18, 41, 23, 9, 36, 14};':
        r'The keys to insert, in order. The empty `[]` lets the compiler count them: 6.',
    r'for (int item = 0; item < 6; item++) {':
        r'Insert one key per turn.',
    r'struct entry *e = &pool[item];':
        r'Take the next free node. `&pool[item]` is the address of that node. `e` points at it.',
    r'e->key = keys[item];':
        r'Store the key in the node. `->` means "follow the pointer, then take this field".',
    r'e->next = table[keys[item] % 5];':
        r'Point the new node at the current head of its chain. `key % 5` is the slot. If the chain is empty, `next` becomes `NULL`. This must come first, or the old chain is lost.',
    r'table[keys[item] % 5] = e;':
        r'Make the new node the head of the chain. This is the insert at the front: O(1), with no walking. The newest key ends up first.',
    r'for (int bin = 0; bin < 5; bin++) {':
        r'Print every slot, from 0 to 4, so each chain shows on its own row. `bin` is one more name for a slot.',
    r'printf("%d:", bin);':
        r'Print the slot number and a colon. There is no new-line yet, so the chain follows on the same row.',
    r'for (struct entry *e = table[bin]; e != NULL; e = e->next)':
        r'Walk down the chain. Start at the head. Stop at `NULL`, the end. `e = e->next` moves to the next node. An empty slot is `NULL` at once, so the body never runs.',
    r'printf(" %d", e->key);':
        r'Print the key of this node. The space before it keeps the keys apart on the row.',
    r'printf("\n");':
        r'End the row. `\n` is the new-line character.',
    r'int compared = 0;':
        r'Count how many keys the search compares.',
    r'for (struct entry *e = table[19 % 5]; e != NULL; e = e->next)':
        r'Search for 19, which is not in the table. `19 % 5` is 4, its slot. The search walks the whole chain of slot 4, since the key is absent.',
    r'compared++;':
        r'Count one comparison per node. `++` means "add 1". Slot 4 holds 14 and 9, so this makes 2.',
    r'printf("search 19: %d comparisons, no match\n", compared);':
        r'Print the cost of the failed search. It prints `search 19: 2 comparisons, no match`.',

    # Cell 5: load factor and resizing
    r'int keys[] = {17, 33, 48, 52, 61, 74, 85, 96};':
        r'Eight keys to place in two table sizes.',
    r'int sizes[] = {5, 10};':
        r'The two table sizes to try: 5 slots, then 10.',
    r'for (int pass = 0; pass < 2; pass++) {':
        r'Run once per size.',
    r'int m = sizes[pass], longest = 0;':
        r'`m` is this table size. `longest` is the longest chain seen so far, starting at 0.',
    r'int count[10] = {0};':
        r'One counter per slot, all 0. It counts the chain lengths, so no list is needed to measure them. The array has 10 places, enough for both sizes.',
    r'for (int item = 0; item < 8; item++)':
        r'Take each key.',
    r'if (++count[keys[item] % m] > longest)':
        r'Add 1 to the counter of this key’s slot, then compare the new count with `longest`. `++` before the name adds first and uses the new value.',
    r'longest = count[keys[item] % m];':
        r'This slot now has the longest chain. Remember its length.',
    r'printf("M = %2d: load %.2f, longest chain %d\n", m, 8.0 / m, longest);':
        r'Print the size, the load factor and the longest chain. The load is keys over slots. `8.0` makes the division give a fraction. `%2d` is a whole number at least 2 wide. `%.2f` shows 2 digits after the point. It prints 1.60 and 0.80.',
    r'printf("key 17 moves from slot %d to slot %d\n", 17 % 5, 17 % 10);':
        r'Show why a resize re-inserts every key. 17 is in slot 2 when `M` is 5 and in slot 7 when `M` is 10. A lookup in the bigger table computes 7 and would not find the key if it were left in slot 2.',

    # Cell 6: probe sequences
    r'int m = 7, key = 38, r = 5;':
        r'The table size 7, the key 38, and the number `r` for the double-hash step. `r` is a prime below the table size.',
    r'int home = key % m, step = r - key % r;':
        r'`home` is the first cell to try: 38 % 7 = 3. `step` is the second hash for double hashing: 5 - 38 % 5 = 2. The step is never 0, because `key % r` is at most `r - 1`.',
    r'printf("linear:    ");':
        r'Print the label for the first row. The spaces line up the three rows.',
    r'for (int probe = 0; probe < 5; probe++)':
        r'Make five probes, numbered 0 to 4. `probe` is `i` in the formula `F(i)`.',
    r'printf("%d ", (home + probe) % m);':
        r'Print the cell for linear probing: `F(i) = i`. `% m` wraps the number back to 0 after the last cell. It prints `3 4 5 6 0`.',
    r'printf("\nquadratic: ");':
        r'Start a new row with the next label. The `\n` is at the start of this text, so the previous row ends here.',
    r'printf("%d ", (home + probe * probe) % m);':
        r'Print the cell for quadratic probing: `F(i) = i * i`. The jumps are 0, 1, 4, 9, 16. Cell 5 appears twice: 3 + 9 = 12 and 3 + 16 = 19 both leave 5 after `% 7`. It prints `3 4 0 5 5`.',
    r'printf("\ndouble:    ");':
        r'Start the third row.',
    r'printf("%d ", (home + probe * step) % m);':
        r'Print the cell for double hashing: `F(i) = i * step`. This key jumps 2 cells each time. It prints `3 5 0 2 4`.',

    # Cell 7: linear probing
    r'int keys[] = {30, 40, 51, 61, 57, 20};':
        r'The keys, in the order they arrive. Order decides who gets which cell.',
    r'int cells[10];':
        r'The table: 10 cells, each holding a key or the marker for empty.',
    r'for (int cell = 0; cell < 10; cell++)':
        r'Visit every cell once, to empty it.',
    r'cells[cell] = -1;':
        r'Mark the cell empty. `-1` works as the marker, since no key is negative. A new array holds garbage, so this step is required.',
    r'for (int turn = 0; turn < 6; turn++) {':
        r'Insert one key per turn.',
    r'int at = keys[turn] % 10;':
        r'Start at the home cell: the key mod the table size.',
    r'while (cells[at] != -1)':
        r'While this cell is taken, keep probing. The first empty cell on the sequence ends the loop.',
    r'at = (at + 1) % 10;':
        r'Move to the next cell. `% 10` wraps past cell 9 back to cell 0. The wrap uses the table size, 10, not 9.',
    r'cells[at] = keys[turn];':
        r'Store the key in the empty cell that was found.',
    r'printf("%2d:", keys[turn]);':
        r'Print the key just inserted. `%2d` is a whole number at least 2 wide.',
    r'for (int cell = 0; cell < 10; cell++) {':
        r'Print the whole table, to show it after each insert.',
    r'if (cells[cell] == -1)':
        r'Test for an empty cell. It prints as an underscore, so the gaps in the table show.',
    r'printf("  _");':
        r'Show an empty cell as an underscore, 3 characters wide to match the numbers.',
    r'else':
        r'Otherwise the cell holds a key.',
    r'printf(" %2d", cells[cell]);':
        r'Print the key, 3 characters wide in all, so the columns line up.',

    # Cell 8: quadratic reach
    r'int sizes[] = {7, 8, 11, 13};':
        r'Four table sizes to test. Three are prime and 8 is not.',
    r'for (int pick = 0; pick < 4; pick++) {':
        r'Test the four sizes.',
    r'int m = sizes[pick], seen[16] = {0}, reach = 0;':
        r'`m` is this size. `seen` marks cells already reached, all 0 at the start, with room for the largest size, 13. `reach` counts the different cells.',
    r'for (int probe = 0; probe < m; probe++)':
        r'Make `m` probes. That is enough to see every cell the sequence can ever reach.',
    r'if (!seen[probe * probe % m]) {':
        r'Is this cell new? `*` and `%` have the same rank, and C works them left to right. So this is `(probe * probe) % m`: the quadratic offset from home. `!` means "not". The home is 0 here.',
    r'seen[probe * probe % m] = 1;':
        r'Mark the cell as reached.',
    r'reach++;':
        r'Count one more different cell.',
    r'printf("M = %2d: %d of %d cells reachable\n", m, reach, m);':
        r'Print how many cells the sequence reaches. Primes give (M + 1) / 2: 4, 6 and 7. The size 8 reaches only 3.',

    # Cell 9: double hashing
    r'int keys[] = {32, 54, 87, 14};':
        r'Four keys. The first three share home cell 10.',
    r'int cells[11];':
        r'A table of 11 cells. 11 is prime, so every step reaches all cells.',
    r'for (int cell = 0; cell < 11; cell++)':
        r'Empty the table, as in the linear cell. The body is `cells[cell] = -1;`, which is the same as before.',
    r'for (int turn = 0; turn < 4; turn++) {':
        r'Insert one key per turn.',
    r'int home = keys[turn] % 11, step = 7 - keys[turn] % 7, at = home, probes = 1;':
        r'Four variables in one line. `home` is the first cell. `step` is the second hash: 7 minus the remainder mod 7, so it is 1 to 7, never 0. `at` is the cell being tried. `probes` counts probes and starts at 1 for the home cell.',
    r'while (cells[at] != -1) {':
        r'While this cell is taken, move on.',
    r'at = (at + step) % 11;':
        r'Jump by this key’s own step and wrap with `% 11`. Keys with the same home leave it in different directions.',
    r'probes++;':
        r'Count one more probe.',
    r'printf("%d: home %2d, step %d, cell %2d after %d probe(s)\n", keys[turn], home, step, at, probes);':
        r'Print the key, its home, its step, the cell it took and the probe count. The `%2d` fields give columns of at least 2 characters.',

    # Cell 10: tombstones
    r'int keys[] = {33, 40, 54};':
        r'Three keys that all have home 5 in a table of 7. They fill cells 5, 6 and 0 as one run.',
    r'int cells[7];':
        r'A table of 7 cells. `-1` means empty and `-2` will mean a tombstone.',
    r'for (int mode = 0; mode < 2; mode++) {':
        r'Run the test twice. Mode 0 deletes by marking the cell empty. Mode 1 deletes with a tombstone.',
    r'for (int cell = 0; cell < 7; cell++)':
        r'Empty the table before each run, with the same `cells[cell] = -1;` as before.',
    r'for (int turn = 0; turn < 3; turn++) {':
        r'Insert the three keys.',
    r'int at = keys[turn] % 7;':
        r'Start at the home cell.',
    r'at = (at + 1) % 7;':
        r'Probe to the next cell and wrap past cell 6 to 0. 33 takes 5, 40 takes 6, and 54 wraps to 0.',
    r'cells[6] = mode == 0 ? -1 : -2;':
        r'Delete key 40, which is in cell 6. `x ? p : q` gives `p` if `x` is true and `q` if not. So mode 0 writes -1 (empty) and mode 1 writes -2 (tombstone).',
    r'int at = 54 % 7, found = -1;':
        r'Search for 54. Start at its home, 5. `found` is -1 until the key is found, so -1 means "absent".',
    r'for (int tried = 0; tried < 7 && cells[at] != -1; tried++) {':
        r'Probe at most 7 times, and stop at the first empty cell. `&&` means "and". The limit of 7 is the table size: a full table has no empty cell to stop at. A tombstone, -2, is not -1, so the search goes on past it.',
    r'if (cells[at] == 54) {':
        r'Is this the key we want?',
    r'found = at;':
        r'Record the cell where 54 sits.',
    r'break;':
        r'Leave the loop at once. The key is found.',
    r'printf("%s: search for 54 gives %d\n", mode == 0 ? "marked EMPTY" : "tombstone   ", found);':
        r'Print the mode and the result. `%s` prints a string. The label picks itself by mode. With EMPTY it prints -1, because the search stops at cell 6. With a tombstone it prints 0, the true cell.',

    # Cell 11: probe counts at two loads
    r'static int cells[1009];':
        r'A table of 1,009 cells. `static` puts it in memory that lasts for the whole program and starts at 0. The size 1009 is prime.',
    r'unsigned state = 2024;':
        r'The seed of a pseudo-random generator. The same seed gives the same keys every run, so the numbers can be checked.',
    r'double loads[] = {0.5, 0.9};':
        r'The two loads to test: half full and nine-tenths full.',
    r'for (int pick = 0; pick < 2; pick++) {':
        r'Run once per load.',
    r'int m = 1009, n = (int)(loads[pick] * m), placed = 0;':
        r'`m` is the table size. `n` is how many keys to place: the load times `m`, cut to a whole number by `(int)`. `placed` counts the keys stored so far.',
    r'int mine[1000];':
        r'A list of the keys that went in, for the later search. 1000 is enough, since `n` is at most 908.',
    r'long hit = 0, miss = 0;':
        r'Two probe totals: one for present keys, one for absent keys. `long` has room for the sums.',
    r'for (int cell = 0; cell < m; cell++)':
        r'Empty the table again for this load, with `cells[cell] = -1;`.',
    r'while (placed < n) {':
        r'Keep inserting until `n` different keys are in.',
    r'state = state * 1103515245u + 12345u;':
        r'Make the next pseudo-random number. The `u` makes each constant unsigned. Unsigned arithmetic wraps around at 2 to the power 32, which is what this generator needs.',
    r'int key = (int)((state >> 8) % 100000);':
        r'Turn the number into a key from 0 to 99,999. `>> 8` shifts the bits right by 8, which drops the low 8 bits. In this generator bit 0 just flips every step, and bit 7 repeats every 256 steps. The higher bits vary more. `% 100000` limits the range.',
    r'int at = key % m;':
        r'Find the home cell.',
    r'while (cells[at] != -1 && cells[at] != key)':
        r'Probe on while the cell is taken by a different key. It also stops on the same key, so a repeated key is not inserted twice.',
    r'at = (at + 1) % m;':
        r'Move to the next cell, wrapping past the last with `% m`.',
    r'if (cells[at] == -1) {':
        r'Was an empty cell found? If not, the key was already there, and nothing is added.',
    r'cells[at] = key;':
        r'Store the new key.',
    r'mine[placed++] = key;':
        r'Remember the key, then count it. `placed++` uses the old value as the index, then adds 1.',
    r'for (int turn = 0; turn < n; turn++) {':
        r'Search for every key that was stored, once each, to find the average cost of a hit.',
    r'int at = mine[turn] % m;':
        r'Start at this key’s home cell.',
    r'hit++;':
        r'Count the first probe. Every search makes at least one.',
    r'while (cells[at] != mine[turn]) {':
        r'Probe on until the key is found. The key is in the table, so this ends.',
    r'for (int turn = 0; turn < 2000; turn++) {':
        r'Make 2000 searches for absent keys, to find the average cost of a miss.',
    r'int at = (int)(100000 + (state >> 8) % 900000) % m;':
        r'Pick an absent key and take its home cell. The key is at least 100000, and every stored key is below that, so it cannot be in the table. `>> 8` drops the low bits, as before.',
    r'miss++;':
        r'Count the first probe of the search.',
    r'double lam = loads[pick];':
        r'Keep the load in a short name for the formulas. `lam` stands for lambda, the load.',
    r'printf("load %.1f: present %.1f probes, absent %.1f probes (formulas %.1f and %.1f)\n", lam,':
        r'The start of the print. `%.1f` prints a fraction with 1 digit after the point. The arguments continue on the next line: C ignores the line break. `lam` is the first argument.',
    r'(double)hit / n, (double)miss / 2000, 0.5 * (1 + 1 / (1 - lam)), 0.5 * (1 + 1 / ((1 - lam) * (1 - lam))));':
        r'The other four arguments. The first two are the measured average probes: the total over the number of searches. `(double)` makes the division give a fraction. The last two are the formulas for a hit and a miss. The measured miss at load 0.9 is 28.3, well under the formula 50.5.',
}
