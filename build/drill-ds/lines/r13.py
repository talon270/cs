"""
LINES · DS DRILL · ROUND 13 (AVL trees: balance factor, rotations, insert, delete)
One plain-English reading for every code line the round 13 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. Heights count
edges here: a leaf is 0 and the empty tree is -1. The build refuses a missing
reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: why a plain BST needs balancing
    r'#include <stdio.h>':
        r'Load the declarations for `printf`, the print function this lesson uses.',
    r'struct node { int key; int ht; struct node *lc, *rc; };':
        r'Declare the tree node. It holds a `key`, a stored height `ht`, and two pointers: `lc` to the left child, `rc` to the right child. A pointer holds the address of another node. Storing the height makes the balance factor one subtraction.',
    r'struct node pool[1100];':
        r'Reserve room for 1100 nodes up front. New nodes come from this array, so the code needs no `malloc`.',
    r'int used = 0;':
        r'Count how many pool slots are taken. The next new node goes in slot `used`.',
    r'int ht(struct node *t) {':
        r'Start a function that gives the height of the subtree at `t`. It also accepts an empty tree, where `t` is `NULL`, the "points to nothing" value.',
    r'return t == NULL ? -1 : t->ht;':
        r'Give -1 for an empty tree, and the stored height otherwise. `a ? b : c` means "if `a` is true use `b`, else `c`". The -1 makes a leaf work: `1 + max(-1, -1)` is 0. `t->ht` reads field `ht` through the pointer.',
    r'void fix_ht(struct node *t) {':
        r'Start a function that recomputes the stored height of one node from its two children. It trusts that the children are already right.',
    r'int left = ht(t->lc), right = ht(t->rc);':
        r'Read the heights of both child subtrees into two local variables. Using `ht` here, not `->ht`, means a missing child counts as -1.',
    r't->ht = 1 + (left > right ? left : right);':
        r'Set the height to one more than the taller child. The `?:` picks the larger of the two. The 1 counts the edge from this node down to that child.',
    r'int tilt(struct node *t) {':
        r'Start a function that gives the balance factor of node `t`. Every repair below decides from this one number.',
    r'return ht(t->lc) - ht(t->rc);':
        r'Return left height minus right height. A positive number means left-heavy. The AVL rule asks for -1, 0 or 1 at every node.',
    r'struct node *bst_add(struct node *t, int key) {':
        r'Start the plain BST insert. It takes the root of a subtree and returns the root of that subtree after the insert. The `*` before the name means the function returns a pointer.',
    r'if (t == NULL) {':
        r'Test for an empty spot. This is where the new key belongs, so the code makes a node here.',
    r'struct node *made = &pool[used++];':
        r'Take the next free slot from the pool and keep its address in `made`. `&` means "address of". `used++` gives the old value to the index, then adds 1, so the next node goes one slot on.',
    r'made->key = key;':
        r'Store the new key in the node.',
    r'made->ht = 0;':
        r'A new node is a leaf, and a leaf has height 0.',
    r'made->lc = NULL;':
        r'A leaf has no left child, so set the pointer to `NULL`.',
    r'made->rc = NULL;':
        r'A leaf has no right child either. Skipping both lines would leave junk addresses in the pointers.',
    r'return made;':
        r'Hand the new node back, so the caller can link it into the tree.',
    r'if (key < t->key)':
        r'A smaller key belongs in the left subtree, by the BST rule.',
    r't->lc = bst_add(t->lc, key);':
        r'Insert into the left subtree and store what comes back as the left child. The store matters: when the child was `NULL`, the returned new node is what links the leaf in.',
    r'else if (key > t->key)':
        r'A larger key belongs on the right. An equal key matches neither test, so a duplicate is ignored.',
    r't->rc = bst_add(t->rc, key);':
        r'Insert into the right subtree and store the returned root as the right child.',
    r'fix_ht(t);':
        r'Recompute this node’s height on the way back up. The insert may have made a child taller. Doing it after the recursive call means the children are already right.',
    r'return t;':
        r'Return this node unchanged as the root of its subtree. A plain BST never changes its root here.',
    r'int main(void) {':
        r'Start of the program. The two trees below use the same seven keys in different orders.',
    r'int mixed[] = {40, 20, 60, 10, 30, 50, 70};':
        r'List seven keys in an order that fills the tree level by level: the middle key comes first.',
    r'struct node *bushy = NULL, *chain = NULL;':
        r'Make two empty trees. Each starts as a `NULL` root pointer. `bushy` takes the mixed order and `chain` takes the sorted order.',
    r'for (int at = 0; at < 7; at++)':
        r'Count `at` from 0 to 6 to visit each of the 7 keys once.',
    r'bushy = bst_add(bushy, mixed[at]);':
        r'Insert one key and store the returned root. Store it every time, because the first insert changes the root from `NULL`.',
    r'for (int key = 10; key <= 70; key += 10)':
        r'Count `key` through 10, 20, ... 70. `key += 10` adds 10 each time. This is sorted order, the worst case for a BST.',
    r'chain = bst_add(chain, key);':
        r'Insert each key into the second tree. Every key is larger than the last, so every one goes right.',
    r'printf("mixed order: height %d\n", bushy->ht);':
        r'Print the root height of the first tree. `%d` takes the next argument as a whole number. `\n` ends the line. The root’s stored height is the height of the whole tree. The lesson’s output shows 2.',
    r'printf("sorted order: height %d\n", chain->ht);':
        r'Print the root height of the second tree. The output shows 6: seven nodes in a line, six edges.',
    r'return 0;':
        r'End the program and tell the system that it succeeded.',

    # Cell 2: balance factors
    r'void factors(struct node *here) {':
        r'Start a function that prints the balance factor of every node. It visits nodes in pre-order: node first, then left, then right.',
    r'if (here == NULL)':
        r'Test for an empty subtree. This is the stop case of the recursion.',
    r'return;':
        r'Leave at once. There is nothing to print for an empty subtree.',
    r'printf("%d:%d ", here->key, tilt(here));':
        r'Print the key, a colon, and the balance factor, then a space. The first `%d` takes `here->key` and the second takes `tilt(here)`.',
    r'factors(here->lc);':
        r'Visit the whole left subtree next.',
    r'factors(here->rc);':
        r'Then visit the whole right subtree.',
    r'int keys[] = {46, 23, 69, 12, 35, 8};':
        r'Six keys chosen so that 46 ends up leaning to the left by 2.',
    r'struct node *root = NULL;':
        r'Start with an empty tree.',
    r'for (int at = 0; at < 6; at++)':
        r'Count `at` from 0 to 5 to visit each of the 6 keys once.',
    r'root = bst_add(root, keys[at]);':
        r'Insert each key with the plain BST insert. No repair happens, so the tree may break the AVL rule.',
    r'factors(root);':
        r'Print the balance factors of the whole tree. The output shows 46 with factor 2, so the AVL rule fails at the root.',
    r'printf("\n");':
        r'End the output line.',

    # Cell 3: single rotations
    r'struct node *turn_right(struct node *top) {':
        r'Start a right rotation at `top`. It returns the node that takes `top`’s place as the root of this subtree.',
    r'struct node *up = top->lc;':
        r'Name the left child `up`. It is the node that rises.',
    r'top->lc = up->rc;':
        r'Move the right subtree of `up` across to be the left subtree of `top`. Its keys lie between `up` and `top`, so the BST rule still holds. Do this first, or the pointer is lost.',
    r'up->rc = top;':
        r'Make `top` the right child of `up`. Now `up` is above `top`.',
    r'fix_ht(top);':
        r'Recompute the height of `top` first. It is now below `up`, and `up`’s height depends on it.',
    r'fix_ht(up);':
        r'Then recompute `up`. Doing it in the other order would use a stale height for `top`.',
    r'return up;':
        r'Return `up` as the new subtree root. The caller must store it in the parent’s link, because the parent still points at `top`.',
    r'struct node *turn_left(struct node *top) {':
        r'Start a left rotation. It is the mirror of `turn_right`: every `lc` and `rc` swap.',
    r'struct node *up = top->rc;':
        r'Name the right child `up`. It rises.',
    r'top->rc = up->lc;':
        r'Move the left subtree of `up` across to be the right subtree of `top`. Its keys are above `top` and below `up`.',
    r'up->lc = top;':
        r'Make `top` the left child of `up`.',
    r'void show(struct node *here) {':
        r'Start a function that prints the keys in pre-order. The shape of the tree shows in this order.',
    r'printf("%d ", here->key);':
        r'Print this node’s key and a space. The node comes first, so the root leads the list.',
    r'show(here->lc);':
        r'Print the left subtree.',
    r'show(here->rc);':
        r'Print the right subtree.',
    r'void walk(struct node *here) {':
        r'Start a function that prints the keys in in-order: left, node, right. For a BST this is sorted order, so it proves the rotation kept the BST rule.',
    r'walk(here->lc);':
        r'Print the whole left subtree first.',
    r'walk(here->rc);':
        r'Print the right subtree last, after the node itself.',
    r'struct node a = {7, 0, NULL, NULL}, b = {19, 0, NULL, NULL}, c = {34, 0, NULL, NULL};':
        r'Build three leaves by hand. Each brace list fills `key`, `ht`, `lc`, `rc` in order. Leaves have height 0 and no children.',
    r'struct node d = {15, 1, &a, &b};':
        r'Build node 15 with height 1. `&a` and `&b` are the addresses of the two leaves, so 7 is its left child and 19 its right.',
    r'struct node e = {28, 2, &d, &c};':
        r'Build the root 28 with height 2. Its left child is 15 and its right child is the leaf 34.',
    r'struct node *root = &e;':
        r'Point `root` at the top node.',
    r'show(root);':
        r'Print the pre-order before the rotation: 28 15 7 19 34.',
    r'printf("| ");':
        r'Print a bar to separate the two lists.',
    r'walk(root);':
        r'Print the in-order. The output shows 7 15 19 28 34, sorted.',
    r'root = turn_right(root);':
        r'Rotate right at 28 and store the new root, 15. Without the store, `root` would still point at 28, which is now lower.',
    r'printf("\nroot %d, height %d\n", root->key, root->ht);':
        r'Print the new root key and its height. The output shows root 15 and height 2.',

    # Cell 4: double rotations
    r'struct node low = {30, 0, NULL, NULL};':
        r'Build a leaf 30. The three nodes make a zig-zag: 50 leans left to 10, and 10 leans right to 30.',
    r'struct node mid = {10, 1, NULL, &low};':
        r'Build 10 with only a right child, 30. Its height is 1.',
    r'struct node top = {50, 2, &mid, NULL};':
        r'Build 50 with only a left child, 10. Its height is 2 and its factor is +2.',
    r'struct node *once = turn_right(&top);':
        r'Try one right rotation at 50. This is the wrong fix for a zig-zag. `&top` passes the address of the node.',
    r'show(once);':
        r'Print the pre-order after that single rotation: 10 50 30.',
    r'printf("factor %d\n", tilt(once));':
        r'Print the new root’s balance factor. The output shows -2: the node is unbalanced again, now to the right.',
    r'struct node low2 = {30, 0, NULL, NULL};':
        r'Build the same three nodes again, as a fresh copy, for the correct fix.',
    r'struct node mid2 = {10, 1, NULL, &low2};':
        r'The same node 10 with right child 30.',
    r'struct node top2 = {50, 2, &mid2, NULL};':
        r'The same node 50 with left child 10.',
    r'top2.lc = turn_left(top2.lc);':
        r'First rotate the left child left. This turns the zig-zag into a straight line, 50 then 30 then 10. Store the result back in the left link.',
    r'struct node *twice = turn_right(&top2);':
        r'Now rotate right at 50. The line is straight, so one right rotation finishes it. This is the left-right double rotation.',
    r'show(twice);':
        r'Print the pre-order: 30 10 50. The middle key is on top.',
    r'printf("factor %d\n", tilt(twice));':
        r'Print the balance factor. The output shows 0: balanced.',

    # Cell 5: insert with repair
    r'struct node *rebalance(struct node *t) {':
        r'Start the repair function. It takes a subtree root, fixes it if needed, and returns the root of the result.',
    r'if (tilt(t) > 1) {':
        r'Test for factor +2, a left-heavy node. This is the left-left or left-right case.',
    r'if (tilt(t->lc) < 0)':
        r'Check the left child’s factor. A negative value means the left child leans right: the left-right zig-zag.',
    r't->lc = turn_left(t->lc);':
        r'Rotate the left child left first, to straighten the zig-zag. Store the new child root in `t->lc`.',
    r'return turn_right(t);':
        r'Rotate right at `t`. This is the whole fix for left-left, and the second step for left-right. Return the new subtree root.',
    r'if (tilt(t) < -1) {':
        r'Test for factor -2, a right-heavy node. This is the right-right or right-left case: the mirror of the block above.',
    r'if (tilt(t->rc) > 0)':
        r'A positive right child factor means it leans left: the right-left zig-zag.',
    r't->rc = turn_right(t->rc);':
        r'Rotate the right child right first, then store it in `t->rc`.',
    r'return turn_left(t);':
        r'Rotate left at `t` and return the new root.',
    r'struct node *fresh(int key) {':
        r'Start a function that makes one new leaf. This is the node-making code from `bst_add`, moved into its own function.',
    r'struct node *avl_add(struct node *t, int key) {':
        r'Start the AVL insert. It has the same shape as `bst_add`, but repairs on the way back up.',
    r'if (t == NULL)':
        r'Test for the empty spot where the key goes.',
    r'return fresh(key);':
        r'Make the new leaf and return it to be linked in.',
    r't->lc = avl_add(t->lc, key);':
        r'Insert on the left and store the returned root. The returned root may be a rotated one, so the store is needed.',
    r't->rc = avl_add(t->rc, key);':
        r'Insert on the right and store the returned root.',
    r'else':
        r'The key is equal to this node’s key, a duplicate.',
    r'return rebalance(t);':
        r'After the recursive call comes back, repair this node if needed. This runs at every node on the path, bottom to top. `rebalance` also recomputes the height.',
    r'int keys[] = {9, 18, 27, 36, 45, 54, 63};':
        r'Seven keys in sorted order, the worst case for a plain BST.',
    r'for (int at = 0; at < 7; at++) {':
        r'Insert the keys one at a time, and print the tree after each.',
    r'root = avl_add(root, keys[at]);':
        r'Insert one key and store the new root. Rotations can change the root, as they do at +27.',
    r'printf("+%d: ", keys[at]);':
        r'Print the key just added. The `+` is plain text.',
    r'printf("(height %d)\n", root->ht);':
        r'Print the tree height after the insert. The output shows height 2 at the end, a perfect tree of 7 nodes.',

    # Cell 6: the four cases
    r'int cases[4][3] = {{30, 20, 10}, {30, 10, 20}, {10, 20, 30}, {10, 30, 20}};':
        r'Make a table of 4 rows of 3 keys. Each row is one insert order that triggers one of the four cases.',
    r'const char *name[4] = {"left-left", "left-right", "right-right", "right-left"};':
        r'Keep four names as text, one per row of the table. `const char *` is a pointer to a text string that the code does not change.',
    r'for (int pick = 0; pick < 4; pick++) {':
        r'Run one case per pass. `pick` chooses the row.',
    r'for (int at = 0; at < 3; at++)':
        r'Visit the 3 keys of the chosen row.',
    r'root = avl_add(root, cases[pick][at]);':
        r'Insert key `at` of row `pick`. `root` starts `NULL` for each case, so each case builds its own tree.',
    r'printf("%-11s ", name[pick]);':
        r'Print the case name, padded on the right to 11 characters so the columns line up. `%s` prints text. The `-` means left-aligned, and `11` is the width.',

    # Cell 7: delete
    r'struct node pool[40];':
        r'A smaller pool. This program builds at most 12 nodes at a time, so 40 is enough.',
    r'int used = 0, turns = 0;':
        r'Two counters. `used` counts pool slots taken. `turns` counts the rotations, so the output can show how many a delete needs.',
    r'turns++;':
        r'Count one rotation. It sits inside `turn_right` and `turn_left`, so every rotation adds 1.',
    r'struct node *plain_add(struct node *t, int key) {':
        r'Start an insert that never repairs. Below it builds the thinnest valid AVL tree from picked keys. The last program uses it as a plain BST.',
    r't->lc = plain_add(t->lc, key);':
        r'Insert on the left with no repair, and store the returned root.',
    r't->rc = plain_add(t->rc, key);':
        r'Any other key goes right, and the root is stored in `t->rc`.',
    r'struct node *avl_del(struct node *t, int key) {':
        r'Start the AVL delete. It returns the root of the subtree after the delete.',
    r'return NULL;':
        r'The key is not in the tree. There is nothing to remove, so the empty subtree stays empty.',
    r't->lc = avl_del(t->lc, key);':
        r'The key is smaller, so delete from the left subtree and store the returned root.',
    r't->rc = avl_del(t->rc, key);':
        r'The key is larger, so delete from the right subtree.',
    r'else {':
        r'This node holds the key. It is the one to remove.',
    r'if (t->lc == NULL)':
        r'Test for no left child. This covers a leaf and a node with only a right child.',
    r'return t->rc;':
        r'Replace this node with its right child. The caller’s link then skips the removed node. For a leaf this returns `NULL`.',
    r'if (t->rc == NULL)':
        r'Test for no right child. Only a left child is left.',
    r'return t->lc;':
        r'Replace this node with its left child.',
    r'struct node *heir = t->rc;':
        r'The node has two children. Look for its heir, the smallest key in the right subtree, and start at the right child.',
    r'while (heir->lc != NULL)':
        r'Keep going left while there is a left child. The leftmost node holds the smallest key.',
    r'heir = heir->lc;':
        r'Step one node left.',
    r't->key = heir->key;':
        r'Copy the heir’s key into this node. The node stays, so the pointers around it do not change.',
    r't->rc = avl_del(t->rc, heir->key);':
        r'Delete the heir from the right subtree, where it now appears twice. It has no left child, so this is the easy case. Store the returned root.',
    r'int five[] = {86, 96, 53, 18, 49};':
        r'Five keys for the first example. Inserted with `avl_add`, they give a tree of height 2.',
    r'for (int at = 0; at < 5; at++)':
        r'Visit each of the 5 keys.',
    r'root = avl_add(root, five[at]);':
        r'Insert each key into the AVL tree and store the root.',
    r'printf("before: ");':
        r'Print a label before the tree. There is no `\n`, so the tree prints on the same line.',
    r'turns = 0;':
        r'Reset the rotation count, so only the delete’s rotations are counted.',
    r'root = avl_del(root, 86);':
        r'Delete the root, 86, and store the new root. The root has two children, so the heir 96 takes its place.',
    r'printf("-86:    ");':
        r'Print the label for the delete. The spaces line it up with "before: ".',
    r'printf("(height %d, rotations: %d)\n", root->ht, turns);':
        r'Print the height and the rotation count. The output shows height 2 and 1 rotation.',
    r'int thin[] = {28, 19, 13, 10, 7, 16, 25, 22, 37, 34, 31, 40};':
        r'Twelve keys, in an order picked so that `plain_add` builds the thinnest AVL tree of height 4.',
    r'used = 0;':
        r'Reuse the pool from slot 0. The first tree is no longer needed.',
    r'root = NULL;':
        r'Drop the old tree and start empty.',
    r'for (int at = 0; at < 12; at++)':
        r'Visit each of the 12 keys.',
    r'root = plain_add(root, thin[at]);':
        r'Insert with no repair. The shape is valid AVL anyway because of the chosen order.',
    r'root = avl_del(root, 40);':
        r'Delete the leaf 40. This shrinks a subtree, and the repair runs at two levels, so the output shows 2 rotations.',
    r'printf("-40:    ");':
        r'Print the label for the second delete.',

    # Cell 8: how tall can it get
    r'#include <math.h>':
        r'Load the declaration of `log2`, the base-2 logarithm.',
    r'int fewest[12];':
        r'Make a table of 12 ints. `fewest[h]` will hold the fewest nodes an AVL tree of height `h` can have.',
    r'fewest[0] = 1;':
        r'Height 0 needs one node, a lone leaf.',
    r'fewest[1] = 2;':
        r'Height 1 needs at least 2 nodes: a root with one child.',
    r'for (int h = 2; h < 12; h++)':
        r'Fill the table upward from height 2. Each entry reads two earlier ones, so those must exist first.',
    r'fewest[h] = 1 + fewest[h - 1] + fewest[h - 2];':
        r'The thinnest tree of height `h` has a root, one thinnest subtree of height `h - 1`, and one of height `h - 2`. The rule allows this difference of 1 and no more.',
    r'for (int h = 0; h < 12; h += 2)':
        r'Print every second height: 0, 2, 4, ... 10. `h += 2` adds 2 each time.',
    r'printf("height %2d: at least %3d nodes; log2 of that %.2f\n", h, fewest[h], log2(fewest[h]));':
        r'Print the height, the minimum node count and its log2. `%2d` is a whole number in a field 2 wide. `%3d` is 3 wide. `%.2f` is a decimal number with 2 digits after the point. Each is padded so the columns line up. The output shows height 10 needs 232 nodes.',

    # Cell 9: cost
    r'struct node *avl = NULL;':
        r'Start an empty AVL tree.',
    r'for (int key = 1; key <= 500; key++)':
        r'Count `key` from 1 to 500: sorted input, the worst case for a plain BST.',
    r'avl = avl_add(avl, key);':
        r'Insert each key with repair and store the root.',
    r'struct node *plain = NULL;':
        r'Start an empty plain BST for the comparison.',
    r'plain = plain_add(plain, key);':
        r'Insert the same 500 keys with no repair.',
    r'printf("500 sorted keys: AVL height %d, plain BST height %d\n", avl->ht, plain->ht);':
        r'Print both heights. The output shows 8 for the AVL tree and 499 for the plain BST: a chain of 500 nodes has 499 edges.',
}
