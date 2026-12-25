"""
LINES · DS DRILL · ROUND 6 (trees and binary trees)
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
    # Cell 1: a general tree as a parent array
    r'int par[8];':
        r'Make an array `par` of 8 ints. Slot `x` will hold the parent of node `x`, so the whole tree is stored as one list of numbers.',
    r'par[0] = -1; par[1] = 0; par[2] = 1; par[3] = 1; par[4] = 0; par[5] = 4; par[6] = 4; par[7] = 5;':
        r'Fill in each node’s parent. Node 0 gets `-1`, because the root has no parent and no real node is numbered -1. Nodes 1 and 4 have parent 0. Nodes 2 and 3 have parent 1. Nodes 5 and 6 have parent 4. Node 7 has parent 5.',
    r'int tallest = 0;':
        r'Keep the largest depth seen so far. It starts at 0, and the root is at depth 0, so no node can lose to it.',
    r'for (int node = 0; node < 8; node++) {':
        r'Take each node in turn, 0 to 7, so every node gets its depth measured once.',
    r'int depth = 0;':
        r'Start the step count for this node at 0. Depth counts edges from the root down to the node.',
    r'for (int up = node; par[up] != -1; up = par[up])':
        r'Climb from the node toward the root. `up` starts at the node. `par[up] != -1` asks "is there a parent?", and `!=` means "is not equal to". `up = par[up]` moves to that parent. The loop stops at the root.',
    r'depth++;':
        r'Count one edge for each climb step. `++` means "add 1". The number of steps up to the root is the depth.',
    r'printf("%d ", depth);':
        r'Print this node’s depth. `printf` prints text. `%d` is replaced by the next argument as a whole number.',
    r'if (depth > tallest)':
        r'Ask whether this node is deeper than any node so far. The height of the tree is the largest depth.',
    r'tallest = depth;':
        r'Replace the old record with this depth. After the last node, `tallest` is the height.',
    r'printf("\nheight %d\n", tallest);':
        r'Print the height of the tree. `\n` ends a line of output.',

    # Cell 2: the binary node
    r'struct node {':
        r'Start the definition of a new type named `struct node`. One of these is one node of a binary tree.',
    r'char key;':
        r'The label the node holds, here one letter. The lesson uses letters so you can name nodes in the output.',
    r'struct node *lc, *rc;':
        r'Two pointers to other nodes: `lc` for the left child and `rc` for the right child. A `*` marks a pointer, which holds the address of a node. An empty slot holds `NULL`, the "points to nothing" value.',

    # Cell 3: counting by recursion
    r'#include <stdio.h>':
        r'Load the standard input and output header. `#include` pastes a header file in. This one declares `printf`.',
    r'struct node { char key; struct node *lc, *rc; };':
        r'The same node type as before, on one line: a letter and two child pointers.',
    r'int nodes_in(struct node *t) {':
        r'Start a function that counts the nodes in the tree whose root is `t`. It takes a pointer to a node. The pointer may be `NULL`, which stands for the empty tree.',
    r'return t == NULL ? 0 : 1 + nodes_in(t->lc) + nodes_in(t->rc);':
        r'Return the count in one line. `a ? b : c` means "if a, then b, else c", and `==` tests equality. An empty tree has 0 nodes, and that base case stops the recursion. Otherwise count 1 for this node plus the counts of the two subtrees. `t->lc` means "the `lc` field of the node that `t` points to".',
    r'int ends_in(struct node *t) {':
        r'Start a function that counts the leaves, the nodes with no children, below `t`.',
    r'if (t == NULL)':
        r'Check for the empty tree first. Without this check the function would read through `NULL` and crash.',
    r'return 0;':
        r'An empty tree has no leaves, so answer 0. This is the base case: it ends the recursion at every empty slot.',
    r'if (t->lc == NULL && t->rc == NULL)':
        r'Test for a leaf. `&&` means "and", so both child slots must be empty. Use `&&` here: `||` would also count a one-child node as a leaf, which is a fault.',
    r'return 1;':
        r'This node is a leaf, so it counts as 1 and the function does not look further down.',
    r'return ends_in(t->lc) + ends_in(t->rc);':
        r'This node has at least one child. It is not a leaf itself. So the answer is the leaves on the left plus the leaves on the right.',
    r'int height_of(struct node *t) {':
        r'Start a function that returns the height of the tree at `t`. Height is the number of edges on the longest path down.',
    r'return -1;':
        r'The empty tree has height -1. This convention makes a lone leaf come out as `1 + max(-1, -1)`, which is 0. It also stops the recursion.',
    r'int under_l = height_of(t->lc), under_r = height_of(t->rc);':
        r'Ask each subtree for its height and keep the two answers. Each recursive call returns the height of a smaller tree.',
    r'return 1 + (under_l > under_r ? under_l : under_r);':
        r'The height is the taller side plus 1 for the edge down to it. `? :` picks the larger of the two heights.',
    r'int main(void) {':
        r'The start of the program. `main` is the function that runs first.',
    r"struct node a = {'A', NULL, NULL}, x = {'X', NULL, NULL}, q = {'Q', NULL, NULL};":
        r'Make three leaf nodes. Each `{key, left, right}` sets the letter and two empty child slots. These are the bottom of the tree, so they are built first.',
    r"struct node h = {'H', &a, NULL}, w = {'W', NULL, &q};":
        r'Make two one-child nodes. `&a` is the address of `a`, so `H` gets `A` as its left child. `W` gets `Q` as its right child. Each has one empty slot.',
    r"struct node c = {'C', &x, &h};":
        r'Make `C` with `X` on the left and `H` on the right. Children must exist before the parent points at them.',
    r"struct node m = {'M', &c, &w};":
        r'Make the root `M` with `C` on the left and `W` on the right. This is the tree LT of the lesson.',
    r'printf("%d %d %d\n", nodes_in(&m), ends_in(&m), height_of(&m));':
        r'Print the node count, the leaf count and the height of the whole tree, three numbers in one line. `&m` passes the address of the root.',

    # Cell 4: three depth-first orders
    r'void pre(struct node *t) {':
        r'Start the pre-order walk: visit the node first, then the left subtree, then the right. `void` means it returns no value.',
    r'return;':
        r'Stop at the empty tree. This base case ends the recursion; there is nothing to visit.',
    r'printf("%c ", t->key);':
        r'The visit: print this node’s letter. `%c` prints one character. The line’s place among the calls decides the order.',
    r'pre(t->lc);':
        r'Walk the whole left subtree before anything on the right.',
    r'pre(t->rc);':
        r'Then walk the whole right subtree.',
    r'void mid(struct node *t) {':
        r'Start the in-order walk: left subtree, then the node, then right subtree.',
    r'mid(t->lc);':
        r'Walk the left subtree first. The visit has not happened yet, so the node waits.',
    r'mid(t->rc);':
        r'Walk the right subtree after the visit. This is the call that comes after the print.',
    r'void post(struct node *t) {':
        r'Start the post-order walk: left subtree, right subtree, then the node.',
    r'post(t->lc);':
        r'Walk the left subtree first.',
    r'post(t->rc);':
        r'Walk the right subtree next. Only after both calls return does this node get its visit.',
    r'pre(&m);':
        r'Run the pre-order walk from the root `M`. The output is one line of letters.',
    r'printf("\n");':
        r'End the output line, so the next walk starts on a new line.',
    r'mid(&m);':
        r'Run the in-order walk on the same tree. Same tree, different order, only because the visit moved.',
    r'post(&m);':
        r'Run the post-order walk on the same tree.',

    # Cell 5: level order with a queue
    r'void level(struct node *root) {':
        r'Start the level-order walk: the root, then every node at depth 1, then depth 2, down to the last level. A queue fits, because a depth-first recursion goes deep first and this walk must go across.',
    r'struct node *line[16];':
        r'An array of 16 node pointers that serves as the queue. It holds nodes that are found but not yet visited. Each node enters once, so 16 slots hold this 7-node tree.',
    r'int front = 0, back = 0;':
        r'Two markers for the queue. `front` is the next node to take out. `back` is the next free slot. Both start at 0, so the queue is empty.',
    r'line[back++] = root;':
        r'Put the root in the queue. `back++` gives the old value to the index, then adds 1, so the next entry goes one slot on.',
    r'while (front < back) {':
        r'Repeat while the queue has something in it. `front < back` means at least one node is waiting.',
    r'struct node *cur = line[front++];':
        r'Take the oldest waiting node out of the queue. First in, first out is what keeps the walk in level order.',
    r'printf("%c ", cur->key);':
        r'Visit the node: print its letter.',
    r'if (cur->lc != NULL)':
        r'Check that the left child exists. A `NULL` child must not enter the queue.',
    r'line[back++] = cur->lc;':
        r'Put the left child at the back of the queue. It will be visited after every node already waiting.',
    r'if (cur->rc != NULL)':
        r'Check that the right child exists.',
    r'line[back++] = cur->rc;':
        r'Put the right child at the back of the queue, after the left one.',
    r'level(&m);':
        r'Run the level-order walk from the root.',

    # Cell 6: rebuilding a tree from two orders
    r'#include <stdlib.h>':
        r'Load the header that declares `malloc` and `free`, the calls that get and give back memory.',
    r'struct node *grow(const char *first, const char *mid, int count) {':
        r'Start a function that rebuilds a tree from its pre-order letters (`first`) and its in-order letters (`mid`). `count` is how many letters belong to this subtree. It returns the new root. `const char *` is a pointer to letters the function must not change.',
    r'if (count == 0)':
        r'Check for an empty subtree. Zero letters left means there is no node to build.',
    r'return NULL;':
        r'Return "no tree". This base case stops the recursion at every empty slot.',
    r'int cut = 0;':
        r'`cut` will hold the position of the root letter inside the in-order text. It is also the number of nodes in the left subtree.',
    r'while (mid[cut] != first[0])':
        r'Scan the in-order text for the root. The first pre-order letter is always the root. In-order puts the left subtree before it.',
    r'cut++;':
        r'Move one letter on in the scan.',
    r'struct node *top = malloc(sizeof *top);':
        r'Get memory for one node. `sizeof *top` is the size of what `top` points to, so the size follows the type. `malloc` returns the address of the new memory.',
    r'top->key = first[0];':
        r'Store the root letter in the new node. The first pre-order letter is the root of this subtree.',
    r'top->lc = grow(first + 1, mid, cut);':
        r'Build the left subtree. Its pre-order letters begin one after the root. Its in-order letters begin at `mid`. It holds `cut` letters. `first + 1` means "start one letter later".',
    r'top->rc = grow(first + 1 + cut, mid + cut + 1, count - 1 - cut);':
        r'Build the right subtree. Skip the root and the `cut` left letters in pre-order. Skip the left letters and the root in in-order. Whatever is left, `count - 1 - cut`, belongs here.',
    r'return top;':
        r'Give the finished subtree to the caller. The caller stores it in a child slot.',
    r'void after(struct node *t) {':
        r'Start a post-order walk. Here it checks that the rebuilt tree has the right shape.',
    r'after(t->lc);':
        r'Walk the left subtree first.',
    r'after(t->rc);':
        r'Then walk the right subtree, then print the node.',
    r'void release(struct node *t) {':
        r'Start a function that gives every node of the tree back to the system.',
    r'release(t->lc);':
        r'Free the whole left subtree first. A node must be freed after its children, or its child pointers are lost.',
    r'release(t->rc);':
        r'Free the whole right subtree.',
    r'free(t);':
        r'Give this node’s memory back. Do it last: after `free`, the node’s fields must not be read.',
    r'struct node *top = grow("MCXHAWQ", "XCAHMWQ", 7);':
        r'Rebuild the tree from its pre-order text and its in-order text. 7 is the number of letters.',
    r'after(top);':
        r'Print the rebuilt tree in post-order. The lesson uses this to show that two orders fix the whole tree.',
    r'release(top);':
        r'Free the tree, so the program leaves no memory in use.',

    # Cell 7: two orders that do not fix a tree
    r"struct node b1 = {'B', NULL, NULL}, b2 = {'B', NULL, NULL};":
        r'Make two separate leaves with the same letter `B`. One will be a left child, one a right child.',
    r"struct node on_left = {'A', &b1, NULL}, on_right = {'A', NULL, &b2};":
        r'Make two trees of two nodes each. In one, `B` is the left child of `A`. In the other, it is the right child. These are two different trees.',
    r'pre(&on_left);':
        r'Print the pre-order of the first tree.',
    r'printf("| ");':
        r'Print a bar to split what follows from what came before.',
    r'post(&on_left);':
        r'Print the post-order of the first tree.',
    r'pre(&on_right);':
        r'Print the pre-order of the second tree. Compare it with the first line: the letters match.',
    r'post(&on_right);':
        r'Print the post-order of the second tree. It also matches, so pre-order with post-order cannot tell the two trees apart.',

    # Cell 8: perfect trees
    r'int nodes = 0;':
        r'A running total of nodes. It starts at 0 and grows by one level at a time.',
    r'for (int lvl = 0; lvl <= 4; lvl++) {':
        r'Take each level from 0 to 4. A perfect tree has all its leaves at the last level.',
    r'nodes += 1 << lvl;':
        r'Add the nodes in this level. `<<` shifts bits left, so `1 << lvl` is 2 to the power `lvl`. Each level holds twice as many nodes as the one above. `+=` adds to the variable.',
    r'printf("%d ", nodes);':
        r'Print the total so far. It shows how fast a perfect tree grows with height.',

    # Added 2026-12-25 with the lesson’s last part
    r'''void pre_loop(struct node *root) {''':
        r'''A function that prints the tree in pre-order with a loop and no recursion.''',
    r'''struct node *pile[16];''':
        r'''Make an array of 16 node pointers. It is the stack: the nodes that are waiting for their turn.''',
    r'''int held = 0;''':
        r'''Count the pointers on the pile. The next free slot is `pile[held]`, and the top one is `pile[held - 1]`.''',
    r'''if (root != NULL)''':
        r'''An empty tree puts nothing on the pile, so the loop below never starts.''',
    r'''pile[held++] = root;''':
        r'''Put the root on the pile. `held++` uses the old value as the index, and then adds 1.''',
    r'''while (held > 0) {''':
        r'''Go on while a node is waiting.''',
    r'''struct node *cur = pile[--held];''':
        r'''Take the top node off. `--held` subtracts 1 first, so the index is that of the top item.''',
    r'''pile[held++] = cur->rc;''':
        r'''Put the right child on first. It will wait under the left one.''',
    r'''pile[held++] = cur->lc;''':
        r'''Put the left child on second, so it comes off next.''',
    r'''pre_loop(&m);''':
        r'''Run it on the whole tree. `&m` is the address of the root.''',
    r'''void mid_loop(struct node *root) {''':
        r'''A function that prints the tree in in-order with a loop.''',
    r'''struct node *pile[16], *cur = root;''':
        r'''Make the pile, and `cur`, the slot the loop stands on. It may be a node or an empty slot.''',
    r'''while (cur != NULL || held > 0) {''':
        r'''Go on while there is a node here, or one waiting on the pile. `||` means "or". Both must run out before the walk is over.''',
    r'''if (cur != NULL) {''':
        r'''The first move: we stand on a real node.''',
    r'''pile[held++] = cur;''':
        r'''Put this node on the pile without printing it. Its left side comes first.''',
    r'''cur = cur->lc;''':
        r'''Go left.''',
    r'''} else {''':
        r'''The second move: the slot is empty, so the left side of the top node is finished.''',
    r'''cur = pile[--held];''':
        r'''Take the top node off the pile.''',
    r'''cur = cur->rc;''':
        r'''Go to its right side. If that is empty, the next pass takes another node off the pile.''',
    r'''mid_loop(&m);''':
        r'''Run it on the whole tree.''',
    r'''void post_loop(struct node *root) {''':
        r'''A function that prints the tree in post-order with a loop.''',
    r'''struct node *pile[16], *cur = root, *done = NULL;''':
        r'''The same pile and `cur`, and one pointer more. `done` will hold the node printed most recently. Nothing is printed yet, so it starts as `NULL`.''',
    r'''struct node *high = pile[held - 1];''':
        r'''Look at the top node and leave it on the pile. It may have to wait for its right side.''',
    r'''if (high->rc != NULL && high->rc != done) {''':
        r'''Is there a right side that is still to do? It must exist, and its root must not be the node just printed.''',
    r'''cur = high->rc;''':
        r'''Go down the right side first. The top node stays and is met again later.''',
    r'''printf("%c ", high->key);''':
        r'''Both sides are finished, so print the node.''',
    r'''done = high;''':
        r'''Remember it. Its parent will compare its own right child with this pointer.''',
    r'''held--;''':
        r'''Take the node off the pile. Only now is it finished.''',
    r'''post_loop(&m);''':
        r'''Run it on the whole tree.''',
}
