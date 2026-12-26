"""
LINES · DS DRILL · ROUND 7 (binary search trees)
One plain-English reading for every code line the round 7 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: the ordering rule, checked with a window
    r'#include <stdio.h>':
        r'Load the header that declares `printf`. `#include` pastes a header file into the program.',
    r'struct node { int key; struct node *lc, *rc; };':
        r'The node type: a number `key` and two pointers, `lc` for the left child and `rc` for the right. A `*` marks a pointer, which holds the address of another node. `NULL` in a pointer means "no node here".',
    r'int within(struct node *t, int low, int high) {':
        r'Start a function that asks if every key in this tree is strictly between `low` and `high`. It returns 1 for yes and 0 for no. The window `low` to `high` is what checking each node against its own children would miss.',
    r'if (t == NULL)':
        r'Check for the empty tree. The empty tree obeys the ordering rule, so it needs its own answer.',
    r'return 1;':
        r'The empty tree passes. This base case stops the recursion at every empty slot.',
    r'if (t->key <= low || t->key >= high)':
        r'Test whether this key is outside the window. `->` reads a field of the node that `t` points to. `||` means "or". `<=` and `>=` mean "at most" and "at least". Equal keys are not allowed, so the edges are out too.',
    r'return 0;':
        r'This key breaks the rule, so the whole tree fails. One bad node is enough.',
    r'return within(t->lc, low, t->key) && within(t->rc, t->key, high);':
        r'Check both subtrees with a narrower window. Left keys must be below this key, so `high` becomes `t->key`. Right keys must be above it, so `low` becomes `t->key`. `&&` means "and": both must pass.',
    r'int main(void) {':
        r'The start of the program. `main` is the function that runs first.',
    r'struct node n12 = {12, NULL, NULL}, n28 = {28, NULL, NULL};':
        r'Make two leaves, with keys 12 and 28. Each `{key, left, right}` sets the key and two empty child slots. Leaves are built first because a parent needs their addresses.',
    r'struct node n21 = {21, &n12, &n28};':
        r'Make node 21 with 12 on its left and 28 on its right. `&n12` is the address of `n12`.',
    r'struct node n48 = {48, NULL, NULL}, n81 = {81, NULL, NULL};':
        r'Make two more leaves, 48 and 81, for the right half.',
    r'struct node n64 = {64, &n48, &n81};':
        r'Make node 64 with 48 on its left and 81 on its right.',
    r'struct node good = {38, &n21, &n64};':
        r'Make the root 38. The tree below it is a valid search tree: left keys all below 38, right keys all above.',
    r'struct node n43 = {43, NULL, NULL};':
        r'Make a leaf with key 43. This is the key that will sit in the wrong place.',
    r'struct node n21b = {21, NULL, &n43};':
        r'Make a second node 21, with 43 as its right child. Against its parent, 43 looks right: it is larger than 21.',
    r'struct node bad = {38, &n21b, NULL};':
        r'Make a root 38 with this 21 on its left. Now 43 sits in the left subtree of 38 and is larger than 38. Only the window check sees it.',
    r'printf("%d %d\n", within(&good, -1000, 1000), within(&bad, -1000, 1000));':
        r'Check both trees and print the two answers. `-1000` and `1000` are wide limits that no key reaches. `%d` prints a whole number. `\n` ends the line.',

    # Cell 2: insert, and same keys with different shapes
    r'#include <stdlib.h>':
        r'Load the header that declares `malloc` and `free`, the calls that get memory and give it back.',
    r'struct node *add_key(struct node *t, int key) {':
        r'Start the insert function. It takes the root of a subtree and a key, and returns the root of that subtree after the insert. The caller stores the result.',
    r'if (t == NULL) {':
        r'Found an empty slot. This is where the search for the key ends, so the new node goes here.',
    r'struct node *made = malloc(sizeof *made);':
        r'Get memory for one node. `sizeof *made` is the size of what `made` points to. `malloc` returns the address of the memory.',
    r'made->key = key;':
        r'Store the key in the new node.',
    r'made->lc = NULL;':
        r'Set the left slot to empty. New memory holds junk, and a junk pointer would be followed later.',
    r'made->rc = NULL;':
        r'Set the right slot to empty. A new key always becomes a leaf.',
    r'return made;':
        r'Hand the new node back. The caller’s `t->lc = ...` or `t->rc = ...` puts it into the empty slot. This is also the base case that ends the recursion.',
    r'if (key < t->key)':
        r'A smaller key belongs somewhere in the left subtree.',
    r't->lc = add_key(t->lc, key);':
        r'Insert into the left subtree and store the returned root back in the left slot. If the subtree was empty, this fills the slot with the new node.',
    r'else if (key > t->key)':
        r'A larger key belongs in the right subtree. An equal key matches neither test, so nothing happens: the tree keeps keys distinct.',
    r't->rc = add_key(t->rc, key);':
        r'Insert into the right subtree and store the returned root back in the right slot.',
    r'return t;':
        r'Return this node unchanged as the root of its subtree, so the caller’s slot keeps pointing at it.',
    r'int height(struct node *t) {':
        r'Start a function that returns the height of the tree: the number of edges on the longest path down.',
    r'return -1;':
        r'The empty tree has height -1. A leaf then gives `1 + max(-1, -1)`, which is 0. It is also the base case.',
    r'int under_l = height(t->lc), under_r = height(t->rc);':
        r'Get the height of each subtree and keep both. Each call works on a smaller tree.',
    r'return 1 + (under_l > under_r ? under_l : under_r);':
        r'The height is 1 for the edge down, plus the taller side. `a ? b : c` means "if a, then b, else c", so this picks the larger value.',
    r'void drop(struct node *t) {':
        r'Start a function that frees the whole tree. `void` means it returns nothing.',
    r'return;':
        r'Stop at the empty tree. There is nothing to free, and this ends the recursion.',
    r'drop(t->lc);':
        r'Free the left subtree first. Children go before the parent, because after the parent is freed its pointers are lost.',
    r'drop(t->rc);':
        r'Free the right subtree.',
    r'free(t);':
        r'Give this node’s memory back, last. The fields must not be read after this.',
    r'int mixed[] = {38, 21, 64, 12, 28, 48, 81};':
        r'An array of keys in a middle-first order. Inserted in this order, they make a perfect tree.',
    r'int rising[] = {12, 21, 28, 38, 48, 64, 81};':
        r'The same seven keys in ascending order. Each new key is the largest so far, so it goes right every time.',
    r'struct node *one = NULL, *two = NULL;':
        r'Two empty trees, one for each order. `NULL` is the empty tree, and insert accepts it.',
    r'for (int at = 0; at < 7; at++) {':
        r'Go through the seven keys by position, 0 to 6, so both trees get their keys in step.',
    r'one = add_key(one, mixed[at]);':
        r'Insert the next mixed-order key. Store the result in `one`, because the root changes when the tree was empty.',
    r'two = add_key(two, rising[at]);':
        r'Insert the same position of the ascending list into the second tree.',
    r'printf("%d %d\n", height(one), height(two));':
        r'Print the two heights. Same keys, different insertion order, different shape.',
    r'drop(one);':
        r'Free the first tree. Every `malloc` needs a matching `free`.',
    r'drop(two);':
        r'Free the second tree.',

    # Cell 3: minimum, maximum, find
    r'int least(struct node *t) {':
        r'Start a function that returns the smallest key. It assumes the tree is not empty.',
    r'while (t->lc)':
        r'Keep going while a left child exists. A pointer is true when it is not `NULL`. The smallest key is the leftmost node.',
    r't = t->lc;':
        r'Step to the left child. `t` is a local copy of the pointer, so the caller’s tree is not changed.',
    r'return t->key;':
        r'No left child is left, so this node holds the minimum. Return its key.',
    r'int most(struct node *t) {':
        r'Start a function that returns the largest key. It mirrors `least`.',
    r'while (t->rc)':
        r'Keep going while a right child exists. The largest key is the rightmost node.',
    r't = t->rc;':
        r'Step to the right child.',
    r'int has_key(struct node *t, int key) {':
        r'Start a function that returns 1 if the key is in the tree and 0 if not.',
    r'while (t != NULL && t->key != key)':
        r'Keep walking while there is a node and it is not the one wanted. The `&&` checks `NULL` first, so `t->key` is never read through `NULL`. Each step drops a whole subtree.',
    r't = key < t->key ? t->lc : t->rc;':
        r'Choose the side. If the wanted key is smaller, go left. Otherwise go right. This works because of the ordering rule.',
    r'return t != NULL;':
        r'The loop ends at the key or at an empty slot. `t != NULL` is 1 if a node was found and 0 if the walk fell off the tree.',
    r'struct node top = {38, &n21, &n64};':
        r'Make the root 38 of the tree built above it in this cell. The `&` takes the address of each child.',
    r'printf("%d %d %d %d\n", least(&top), most(&top), has_key(&top, 48), has_key(&top, 50));':
        r'Print the smallest key, the largest key, and two find results. 48 is in the tree and 50 is not.',

    # Cell 4: pre-order print, with a duplicate key
    r'void pre(struct node *here) {':
        r'Start a pre-order walk: this node first, then the left subtree, then the right.',
    r'if (here == NULL)':
        r'Stop at an empty slot. `==` tests for equality.',
    r'printf("%d ", here->key);':
        r'Visit this node: print its key before going down.',
    r'pre(here->lc);':
        r'Walk the left subtree after the node. The node before its subtrees is what makes this pre-order.',
    r'pre(here->rc);':
        r'Walk the right subtree last, after everything on the left.',
    r'int keys[] = {38, 21, 64, 12, 28, 48, 81, 28};':
        r'The keys to insert in this order. The last one, 28, is a repeat on purpose. It tests that an equal key changes nothing.',
    r'struct node *top = NULL;':
        r'Start with the empty tree.',
    r'for (int at = 0; at < 8; at++)':
        r'Go through all eight keys, including the repeat.',
    r'top = add_key(top, keys[at]);':
        r'Insert each key and keep the returned root.',
    r'pre(top);':
        r'Print the tree in pre-order. The repeated 28 does not appear twice.',
    r'printf("\n");':
        r'End the output line.',
    r'drop(top);':
        r'Free the whole tree.',

    # Cell 5: delete
    r'''printf("-12: ");''':
        r"""Print a label for the first delete. The pre-order after it follows on the same line.""",
    r'''printf("-21: ");''':
        r"""Print a label for the second delete.""",
    r'''printf("-38: ");''':
        r"""Print a label for the third delete.""",
    r'struct node *erase(struct node *t, int key) {':
        r'Start the delete function. It returns the new root of this subtree after the key is removed. The caller stores the result.',
    r'return NULL;':
        r'The key is not here, because the walk reached an empty slot. Return the empty tree and change nothing.',
    r'if (key < t->key) {':
        r'The key is smaller than this node, so it can only be on the left.',
    r't->lc = erase(t->lc, key);':
        r'Delete from the left subtree and store its new root in the left slot.',
    r'if (key > t->key) {':
        r'The key is larger, so it can only be on the right.',
    r't->rc = erase(t->rc, key);':
        r'Delete from the right subtree and store its new root in the right slot.',
    r'if (t->lc == NULL) {':
        r'This is the node to delete, and it has no left child. That covers case 1 (no children) and case 2 (one child, on the right).',
    r'struct node *up = t->rc;':
        r'Remember the right subtree. It may be empty. It takes this node’s place.',
    r'return up;':
        r'Give the replacement to the caller, which puts it in the parent’s slot. The node is skipped over.',
    r'if (t->rc == NULL) {':
        r'There is a left child but no right child: case 2, with the child on the left.',
    r'struct node *up = t->lc;':
        r'Remember the left subtree. It takes this node’s place.',
    r'struct node *heir = t->rc;':
        r'Case 3, two children. Start at the right child to find the next key above this one, the heir.',
    r'while (heir->lc != NULL)':
        r'Walk left as far as possible. The smallest key of the right subtree sits at the end.',
    r'heir = heir->lc;':
        r'Step to the left child.',
    r't->key = heir->key;':
        r'Copy the heir’s key into this node. The node stays in the tree, so no pointers change here. Order is kept: the heir is above everything on the left and below everything else on the right.',
    r't->rc = erase(t->rc, heir->key);':
        r'Delete the heir’s old node from the right subtree. It has no left child, so it is case 1 or 2, never case 3 again.',
    r'int keys[] = {38, 21, 64, 12, 28, 48, 81};':
        r'The seven keys that build the starting tree.',
    r'for (int at = 0; at < 7; at++)':
        r'Go through the seven keys.',
    r'top = erase(top, 12);':
        r'Delete a leaf. Case 1: its parent’s slot becomes empty.',
    r'top = erase(top, 21);':
        r'Delete 21. After 12 is gone it has one child, so the child moves up. Case 2.',
    r'top = erase(top, 38);':
        r'Delete the root. It has two children, so case 3: its key is replaced by the heir’s key.',

    # Cell 6: which insertion orders give one shape
    r'int cursor;':
        r'A global counter, the next free slot of the output list. It is global so the recursive function can share it across calls.',
    r'void collect(struct node *here, int *out) {':
        r'Start a function that writes the keys into the array `out` in pre-order. `int *out` is a pointer to the first slot of that array.',
    r'out[cursor++] = here->key;':
        r'Store this key in the next free slot. `cursor++` gives the old value to the index, then adds 1.',
    r'collect(here->lc, out);':
        r'Collect the left subtree after this node.',
    r'collect(here->rc, out);':
        r'Collect the right subtree.',
    r'int fits(const int *list, int count) {':
        r'Start a function that answers: if the keys are inserted in this order, does pre-order give the same list back? `const` promises the list is not changed.',
    r'for (int at = 0; at < count; at++)':
        r'Go through the list.',
    r'top = add_key(top, list[at]);':
        r'Insert each key and keep the root. This builds the tree that the list produces.',
    r'int back[8];':
        r'Space for the keys that come back from the pre-order walk. 8 slots hold the 7 keys of this test.',
    r'cursor = 0;':
        r'Reset the counter before each collect, or the keys would land after the old ones.',
    r'collect(top, back);':
        r'Fill `back` with the pre-order of the new tree.',
    r'int same = 1;':
        r'Assume the lists match. Any difference sets this to 0.',
    r'if (back[at] != list[at])':
        r'Compare the two lists at this position. `!=` means "is not equal to".',
    r'same = 0;':
        r'A mismatch: this order does not reproduce itself.',
    r'return same;':
        r'Return 1 if every position matched, else 0.',
    r'int walk[] = {38, 21, 12, 28, 64, 48, 81};':
        r'A list written in pre-order of the perfect tree: a node, then its left subtree, then its right.',
    r'int rows[] = {38, 21, 64, 12, 28, 48, 81};':
        r'A list written level by level. It builds the same tree, but its list is not a pre-order.',
    r'printf("%d %d\n", fits(walk, 7), fits(rows, 7));':
        r'Print the two answers. The lesson shows that a pre-order list rebuilds itself.',

    # Cell 7: the largest key below x
    r'int below(struct node *t, int x) {':
        r'Start a function that returns the largest key smaller than `x`, or -1 if none exists.',
    r'int best = -1;':
        r'The best answer so far. -1 means "none yet", and it is also the answer when no key qualifies.',
    r'while (t != NULL) {':
        r'Walk down one path. Stop when you fall off the tree.',
    r'if (t->key < x) {':
        r'This key is a candidate, since it is below `x`.',
    r'best = t->key;':
        r'Remember it. A better candidate, if one exists, is larger and lies to the right.',
    r'} else':
        r'This key is `x` or larger, so it is not an answer. Everything on its right is larger still.',
    r'return best;':
        r'The last remembered key is the answer.',
    r'printf("%d %d %d\n", below(&top, 38), below(&top, 12), below(&top, 100));':
        r'Print three queries. `&top` is the address of the root. The second one has no smaller key, so it gives -1.',

    # Cell 8: counting the steps of a find
    r'int steps(struct node *t, int key) {':
        r'Start a function that counts how many nodes a find looks at.',
    r'int seen = 0;':
        r'The count of nodes looked at, starting at 0.',
    r'seen++;':
        r'Count this node. `++` means "add 1".',
    r'if (t->key == key)':
        r'Check whether this is the wanted key.',
    r'break;':
        r'Leave the loop at once. The key is found, so no more steps are needed.',
    r'return seen;':
        r'Return the number of nodes visited. This is the cost of the find.',
    r'printf("%d %d\n", steps(one, 81), steps(two, 81));':
        r'Print the cost of finding 81 in each tree. It prints `3 7`: the perfect tree looks at 3 nodes, the chain at all 7.',
}
