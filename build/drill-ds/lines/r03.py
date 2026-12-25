"""
LINES · DS DRILL · ROUND 3 (singly linked list operations)
One plain-English reading for every code line the round 3 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: why a function takes the address of the head
    r'#include <stdio.h>':
        r'Copy in the standard header that declares `printf`. Without it, the compiler does not know what `printf` is.',
    r'struct cell { int val; struct cell *link; };':
        r'Declare the node type. A node holds a value, `val`, and `link`, a pointer to the next node. The pointer (`*`) holds an address. A `NULL` link marks the end of the list.',
    r'static void reset_copy(struct cell *front) { front = NULL; (void)front; }':
        r'A function that receives a copy of the head pointer and sets the copy to `NULL`. The caller’s pointer does not change. This is the trap the lesson shows. `(void)front;` only stops a compiler warning about an unused value.',
    r'static void reset_real(struct cell **front) { *front = NULL; }':
        r'The same job, but it takes the address of the caller’s pointer. `**` means "pointer to a pointer". `*front = NULL` writes through that address, so the caller’s own head becomes `NULL`.',
    r'int main(void) {':
        r'Start the program. `main` is where C begins running. `void` says it takes no arguments.',
    r'struct cell solo = {4, NULL};':
        r'Make one node holding 4 whose link is `NULL`. It is a one-node list.',
    r'struct cell *front = &solo;':
        r'Keep a pointer to the first node. `&solo` is the address of `solo`. This variable is the head. A function cannot change it unless it receives its address.',
    r'reset_copy(front);':
        r'Pass the head by value. The function gets a copy of the address and changes only the copy.',
    r'printf("after copy: %d\n", front != NULL);':
        r'Print whether the head still points at a node. `front != NULL` is 1 when true and 0 when false. It prints `after copy: 1`: the call did nothing to the caller’s head.',
    r'reset_real(&front);':
        r'Pass the address of the head variable, `&front`. Now the function can reach the caller’s variable and change which node is first.',
    r'printf("after address: %d\n", front != NULL);':
        r'Print the same test again. It prints `after address: 0`: the head is now `NULL`.',
    r'return 0;':
        r'End `main` and report success. 0 means "no error".',

    # Cell 2: insert at the front
    r'static void put_front(struct cell **front, struct cell *added) {':
        r'Start a function that adds node `added` at the front. It takes `front` as a pointer to the head variable, because the head must change. `added` is the node to insert.',
    r'added->link = *front;      /* 1: the new node points at the old first node */':
        r'Step 1: the new node takes over the old list. `*front` is the old first node. `->` means "follow this pointer, then take the field". On an empty list this stores `NULL`, which is right. Do this first, or the old list is lost.',
    r'*front = added;            /* 2: the head now names the new node */':
        r'Step 2: the head now names the new node. If you swap the two steps, `*front` is already the new node when step 1 reads it. The node would point at itself and the old list would be lost.',
    r'struct cell cat = {30, NULL}, bee = {20, NULL}, ant = {10, NULL};':
        r'Make three separate nodes with values 30, 20 and 10. None is linked yet. The insert calls link them.',
    r'struct cell *front = NULL;':
        r'The head of an empty list. An empty list is a head that points at nothing.',
    r'put_front(&front, &cat);':
        r'Insert `cat` (30) at the front. `&front` gives the function the address of the head. The list is now 30.',
    r'put_front(&front, &bee);':
        r'Insert `bee` (20) at the front. The list is now 20, 30.',
    r'put_front(&front, &ant);':
        r'Insert `ant` (10) at the front. The list is now 10, 20, 30. The last one pushed is first.',
    r'for (struct cell *spot = front; spot != NULL; spot = spot->link)':
        r'Walk the list. `spot` starts at the head and moves along the links. The loop stops when `spot` becomes `NULL`, after the last node. A copy is used, so `front` does not move.',
    r'printf("%d ", spot->val);':
        r'Print the value in the current node, then a space. `%d` prints a whole number.',
    r'printf("\n");':
        r'End the output line. The output is `10 20 30`.',

    # Cell 3: insert at the rear
    r'static int put_back(struct cell **front, struct cell *added) {':
        r'Start a function that adds `added` at the end. It returns the number of hops it made, so the lesson can show the cost. The head is passed by address, because an empty list needs it to change.',
    r'int hops = 0;':
        r'Count how many times the walk moves from one node to the next. This is the cost of the insert.',
    r'added->link = NULL;':
        r'Make the new node a valid end of the list. Its link must be `NULL`, because nothing follows it.',
    r'if (*front == NULL) {':
        r'Special case: the list is empty. The walk below would read `spot->link` through `NULL` and crash, so this case needs its own branch.',
    r'*front = added;':
        r'The new node is the whole list. The head now names it.',
    r'return hops;':
        r'Return the hop count, 0 here. Leaving the function here skips the walk below.',
    r'struct cell *spot = *front;':
        r'Start a walker on the first node. A copy is used, so the head itself does not move.',
    r'while (spot->link != NULL) {':
        r'Walk until `spot` is on the last node. This test looks at the link, not at `spot`. So the loop stops one node earlier than a walk to `NULL`. That is where the new node must attach.',
    r'spot = spot->link;':
        r'Move the walker to the next node.',
    r'hops++;':
        r'Count one hop. `++` means "add 1". A list of n nodes costs n - 1 hops.',
    r'spot->link = added;':
        r'Attach the new node after the last one. The old last node’s link, which was `NULL`, now names `added`.',
    r'struct cell cat = {3, NULL}, bee = {2, NULL}, ant = {1, NULL}, dog = {4, NULL};':
        r'Make four loose nodes with values 3, 2, 1 and 4. The calls below add them in the order ant, bee, cat, dog.',
    r'int h1 = put_back(&front, &ant);':
        r'Append `ant` (1) to an empty list. It returns 0 hops, because the empty case needs no walk.',
    r'int h2 = put_back(&front, &bee);':
        r'Append `bee` (2). The list has one node, so the walk makes 0 hops.',
    r'int h3 = put_back(&front, &cat);':
        r'Append `cat` (3). The list has two nodes, so the walk makes 1 hop.',
    r'int h4 = put_back(&front, &dog);':
        r'Append `dog` (4). The list has three nodes, so the walk makes 2 hops.',
    r'printf("hops: %d %d %d %d\n", h1, h2, h3, h4);':
        r'Print the four hop counts. The output `hops: 0 0 1 2` shows the cost grows with the list length. The next line printed is the list, `1 2 3 4`.',

    # Cell 4: insert at a position
    r'static void put_at(struct cell **front, int pos, struct cell *added) {':
        r'Start a function that puts `added` at position `pos`, counted from 0. The head is passed by address, because position 0 changes it.',
    r'if (pos == 0) {':
        r'Position 0 has no node before it. It is the front insert, so it gets its own branch.',
    r'added->link = *front;':
        r'The new node takes over the old list first. This is step 1 of the front insert.',
    r'return;':
        r'Leave the function. The position-0 case is done, so the walk below must not run.',
    r'struct cell *prev = *front;':
        r'`prev` is the walker. It will stop on the node just before the spot. Start on the first node.',
    r'for (int hop = 0; hop < pos - 1; hop++)':
        r'Move `pos - 1` times, so `prev` lands on the node at position `pos - 1`. You need the node before the spot. Walking `pos` times would go one place too far.',
    r'prev = prev->link;':
        r'Move `prev` to the next node. This is the loop body.',
    r'added->link = prev->link;        /* take over the rest first */':
        r'The new node takes over the rest of the list, which starts at `prev->link`. Do this first. If you re-point `prev` first, the rest of the list is lost.',
    r'prev->link = added;':
        r'Now the earlier node links to the new node. The new node is spliced in.',
    r'static void show(const struct cell *front) {':
        r'A helper that prints a list. `const` promises that the function does not change the nodes. It takes the head by value, because it only reads.',
    r'for (const struct cell *spot = front; spot != NULL; spot = spot->link)':
        r'The same walk as before, with a `const` pointer because the helper only reads.',
    r'struct cell cat = {30, NULL}, bee = {20, &cat}, ant = {10, &bee};':
        r'Build a three-node list, last node first. `&cat` is the address of `cat`, so `bee` points at `cat`, and `ant` points at `bee`. The list is 10, 20, 30.',
    r'struct cell nine = {99, NULL}, five = {5, NULL}, tail = {77, NULL};':
        r'Make three loose nodes to insert, holding 99, 5 and 77.',
    r'struct cell *front = &ant;':
        r'The head names the first node, `ant`.',
    r'put_at(&front, 2, &nine);  show(front);':
        r'Insert 99 at position 2, between 20 and 30. Then print the list. It prints `10 20 99 30`.',
    r'put_at(&front, 0, &five);  show(front);':
        r'Insert 5 at position 0. This takes the front branch. It prints `5 10 20 99 30`.',
    r'put_at(&front, 5, &tail);  show(front);':
        r'Insert 77 at position 5, equal to the length. The walk reaches the last node and appends. It prints `5 10 20 99 30 77`.',

    # Cell 5: walk, count and search
    r'static int length(const struct cell *front) {':
        r'Start a function that counts the nodes. A list stores no length, so the code must count. It takes the head by value, because it only reads.',
    r'int n = 0;':
        r'The count starts at 0. An empty list has length 0.',
    r'n++;':
        r'Add 1 for each node the walk reaches.',
    r'return n;':
        r'Give the count back to the caller.',
    r'static int find(const struct cell *front, int key) {':
        r'Start a function that looks for `key` and returns its position, or -1 if it is absent.',
    r'int pos = 0;':
        r'The position of the node being tested. The first node is position 0.',
    r'for (const struct cell *spot = front; spot != NULL; spot = spot->link, pos++)':
        r'Walk the list. The comma in the last part runs two things on each pass: move `spot` on, and add 1 to `pos`. So `pos` always matches `spot`.',
    r'if (spot->val == key)':
        r'Test the current node. `==` compares two values. Do not confuse it with `=`, which stores one.',
    r'return pos;':
        r'Found it. Return the position at once. This is the first match, so later copies of `key` are never reached.',
    r'return -1;':
        r'The loop ended without a match. -1 works as "absent" because no real position is negative.',
    r'printf("len=%d find20=%d find99=%d empty=%d\n", length(&ant), find(&ant, 20), find(&ant, 99), length(NULL));':
        r'Print four results of one three-node list and one empty list. The output `len=3 find20=1 find99=-1 empty=0` shows that `NULL` needs no special case: the loop does not run.',

    # Cell 6: the same walks with recursion
    r'static int size_rec(const struct cell *at) {':
        r'Start a function that counts the nodes by calling itself. A list is one node followed by a shorter list. So the function handles one node and calls itself for the rest.',
    r'return at == NULL ? 0 : 1 + size_rec(at->link);':
        r'The stop test and the answer in one line. `a ? b : c` means "if `a` then `b`, else `c`". An empty list has size 0. Any other list is 1 more than the list after its first node.',
    r'static void forward(const struct cell *at) {':
        r'Start a function that prints the list from front to back.',
    r'if (at == NULL) return;':
        r'The stop case. On an empty list, there is nothing to print, so the function ends. Without it the recursion never stops, and it crashes at `NULL`.',
    r'printf("%d ", at->val);          /* print, then the rest */':
        r'Print this node first, then (in the next line) handle the rest. Printing before the recursive call gives front-to-back order.',
    r'forward(at->link);':
        r'Call the function on the rest of the list, the node after this one.',
    r'static void backward(const struct cell *at) {':
        r'Start a function that prints the list from back to front, with no extra storage for the values.',
    r'backward(at->link);              /* the rest, then print */':
        r'Handle the rest of the list first. This call returns only when every later node has been printed. So the print below runs on the way back.',
    r'printf("%d ", at->val);':
        r'Print this node after the rest. The last node prints first, then the one before it, so the order reverses.',
    r'forward(&ant);':
        r'Run the forward print from the first node. It prints `10 20 30`.',
    r'printf("| ");':
        r'Print a separator, so the three results are easy to tell apart.',
    r'backward(&ant);':
        r'Run the backward print on the same list. It prints `30 20 10`.',
    r'printf("| %d\n", size_rec(&ant));':
        r'Print the separator, then the recursive node count. The output is `| 3`.',

    # Cell 7: delete the first node
    r'#include <stdlib.h>':
        r'Copy in the header that declares `malloc` and `free`, the two calls that reserve and release memory.',
    r'static void pop_front(struct cell **front) {':
        r'Start a function that deletes the first node. The head moves, so it is passed by address.',
    r'if (*front == NULL)':
        r'Check for an empty list. Without this guard, `old->link` below would read through `NULL` and crash.',
    r'return;                  /* nothing to delete */':
        r'Do nothing and leave. Deleting from an empty list is not an error here.',
    r'struct cell *old = *front;   /* 1: save */':
        r'Step 1: keep the address of the first node. After the head moves, this is the only pointer to it, and you need it to free the node.',
    r'*front = old->link;          /* 2: move */':
        r'Step 2: move the head to the second node. Do this before the free, because after `free` the node’s memory must not be read.',
    r'free(old);                   /* 3: free */':
        r'Step 3: give the old node back to the system. Without this line the node leaks: it is out of the list, but its memory is still held.',
    r'for (int v = 30; v >= 10; v -= 10) {':
        r'Build a list on the heap. `v` goes 30, 20, 10. `v -= 10` means "subtract 10 from `v`". Each pass makes one node and puts it at the front, so the list ends as 10, 20, 30.',
    r'struct cell *fresh = malloc(sizeof *fresh);':
        r'Ask the system for room for one node and keep its address in `fresh`. `sizeof *fresh` means "the size of what `fresh` points at".',
    r'if (fresh == NULL) return 1;':
        r'`malloc` returns `NULL` when it fails. Stop with a non-zero code, which tells the system the program failed.',
    r'fresh->val = v;':
        r'Store the value in the new node.',
    r'fresh->link = front;':
        r'The new node points at the old first node. This is the front insert, written inline.',
    r'front = fresh;':
        r'The head names the new node.',
    r'pop_front(&front);':
        r'Delete the first node. The head is passed by address because it changes. The first call removes 10.',
    r'printf("first is now %d\n", front->val);':
        r'Print the new first value. It prints `first is now 20`.',
    r'printf("empty: %d\n", front == NULL);':
        r'After the other two deletes, and a fourth on an empty list, print whether the list is empty. It prints `empty: 1`. The fourth delete is safe because of the guard.',

    # Cell 8: delete the last node
    r'static void pop_back(struct cell **front) {':
        r'Start a function that deletes the last node. It needs the head by address, because a one-node list becomes empty.',
    r'if ((*front)->link == NULL) {':
        r'The one-node case: the first node has no next node. It must be handled before the walk, because the walk test reads two links ahead. The parentheses are needed: `(*front)->link` means "the link of the node that `*front` names".',
    r'free(*front);':
        r'Release the only node.',
    r'*front = NULL;':
        r'The list is now empty, so the head must say so. Without this line the head would point at freed memory.',
    r'while (prev->link->link != NULL)   /* stop on the second-last node */':
        r'Walk until `prev` is on the second-last node. The test looks two links ahead: the node after `prev` is the last one if its own link is `NULL`. A singly linked node has no link back. Only a walk can find the node before the last.',
    r'free(prev->link);':
        r'Release the last node. `prev->link` still names it, so this is safe.',
    r'prev->link = NULL;':
        r'Cut the freed node out of the list. The second-last node becomes the last. Without this line its link would point at freed memory.',
    r'pop_back(&front);':
        r'Delete the last node. The first call removes 30, then the second removes 20.',
    r'printf("%d %d\n", front->val, front->link == NULL);':
        r'Print the value of the one remaining node, and whether its link is `NULL`. The output `10 1` shows one node is left.',

    # Cell 9: delete the first node with a value
    r'static void remove_val(struct cell **front, int key) {':
        r'Start a function that deletes the first node holding `key`. The head is passed by address, because the first node may be the one to go.',
    r'struct cell *prev = NULL, *now = *front;':
        r'Two walkers. `now` is the node being tested. `prev` is the node just behind it, `NULL` while `now` is on the first node. `prev` is the node whose link must change when `now` is deleted.',
    r'while (now != NULL && now->val != key) {':
        r'Keep walking while there is a node and it is not the one wanted. The order matters: `&&` stops at the first false part, so `now->val` is never read through `NULL`.',
    r'prev = now;':
        r'Move `prev` up to the node just tested. It must move first, before `now` moves.',
    r'now = now->link;':
        r'Move `now` to the next node. `prev` stays one step behind.',
    r'if (now == NULL)':
        r'The walk ran off the end, so the key is not in the list.',
    r'return;                      /* absent */':
        r'Leave with the list unchanged.',
    r'if (prev == NULL)':
        r'`prev` is still `NULL`, so the first node matched. Then no earlier node exists to re-link: the head itself must change.',
    r'*front = now->link;          /* the first node matched */':
        r'Move the head past the matched node. If you wrote `prev->link` here, it would read through `NULL`.',
    r'else':
        r'The match is further down the list.',
    r'prev->link = now->link;':
        r'Re-link around the matched node: `prev`, the node behind `now`, skips it. The node is out of the list but not yet freed.',
    r'free(now);':
        r'Release the removed node. This is the last use of `now`, so nothing reads it afterwards. Without it, the node leaks.',
    r'int vals[] = {10, 20, 20, 30};':
        r'An array of values for the test list. Two 20s show that only the first match goes.',
    r'for (int k = 3; k >= 0; k--) {':
        r'Count `k` down from 3 to 0. Each node goes in at the front, so the list ends in the same order as the array. `k--` means "subtract 1".',
    r'fresh->val = vals[k];':
        r'Store item `k` of the array in the new node.',
    r'show(front);':
        r'Print the list. The output `10 20 20 30 |` is the list before any delete.',
    r'remove_val(&front, 20);  show(front);':
        r'Delete the first 20. One 20 stays. It prints `10 20 30 |`.',
    r'remove_val(&front, 10);  show(front);':
        r'Delete 10, which is the first node. This takes the `prev == NULL` branch. It prints `20 30 |`.',
    r'remove_val(&front, 99);  show(front);':
        r'Try to delete a value that is absent. The list does not change. It prints `20 30 |`.',
    r'while (front != NULL) {':
        r'Clean up. Loop until the list is empty, so the program frees every node it made.',
    r'struct cell *gone = front;':
        r'Keep the first node, because the head is about to move.',
    r'front = front->link;':
        r'Move the head to the next node.',
    r'free(gone);':
        r'Release the kept node. Every `malloc` needs exactly one `free`.',

    # Cell 10: reverse
    r'static void reverse(struct cell **front) {':
        r'Start a function that reverses the list in place. The head changes to the old last node, so it is passed by address.',
    r'struct cell *behind = NULL, *now = *front;':
        r'Two of the three pointers. `behind` is the part already reversed: it starts empty (`NULL`). `now` is the node being flipped, and starts at the first node.',
    r'while (now != NULL) {':
        r'Do one flip per node. Stop when `now` runs off the end. An empty list needs no flips.',
    r'struct cell *ahead = now->link;   /* 1: keep the rest */':
        r'Step 1: the third pointer, `ahead`, holds the rest of the list. Step 2 destroys `now->link`, so this saves it first. Skip it, and the rest is lost.',
    r'now->link = behind;               /* 2: flip */':
        r'Step 2: make the node point backward, at the part already reversed.',
    r'behind = now;                     /* 3: advance */':
        r'Step 3: the flipped node joins the reversed part. `behind` now names it.',
    r'now = ahead;                      /* 4: advance */':
        r'Step 4: move on to the saved rest of the list.',
    r'*front = behind;':
        r'When the loop ends, `now` is `NULL` and `behind` is the old last node. Set the head to it. Using `now` here would set the head to `NULL`.',
    r'struct cell cat = {30, NULL}, bee = {20, &cat}, ant = {10, &bee}, lone = {7, NULL};':
        r'Build a three-node list (10, 20, 30) and a separate one-node list holding 7.',
    r'struct cell *three = &ant, *one = &lone, *none = NULL;':
        r'Three heads: the three-node list, the one-node list and an empty list. Each is an edge case for the reversal.',
    r'show(three);':
        r'Print the three-node list before it is reversed. It prints `10 20 30 |`.',
    r'reverse(&three);  show(three);':
        r'Reverse it and print. It prints `30 20 10 |`.',
    r'reverse(&one);    show(one);':
        r'Reverse the one-node list. It stays `7 |`.',
    r'reverse(&none);   show(none);':
        r'Reverse the empty list. The loop does not run and the head stays `NULL`. The list prints nothing before its `|`.',

    # Cell 11: cycle check
    r'static int has_cycle(const struct cell *front) {':
        r'Start a function that returns 1 if the list loops back on itself, else 0. A walk to `NULL` on such a list would never end.',
    r'const struct cell *tort = front, *hare = front;':
        r'Two walkers on the first node. The tortoise moves one node per step. The hare moves two.',
    r'while (hare != NULL && hare->link != NULL) {':
        r'Continue while the hare can still jump two nodes. If the list ends, the hare reaches `NULL` first and the loop stops. The order matters: `hare->link` is read only after `hare` is known to be a node.',
    r'tort = tort->link;':
        r'The tortoise moves one node.',
    r'hare = hare->link->link;':
        r'The hare moves two nodes.',
    r'if (tort == hare)':
        r'If both name the same node, the hare has lapped the tortoise. That can only happen inside a loop.',
    r'return 1;':
        r'Report that there is a cycle.',
    r'struct cell ring[5];':
        r'An array of five nodes, used here as raw storage for a list.',
    r'for (int slot = 0; slot < 5; slot++) {':
        r'Fill each of the five nodes in turn.',
    r'ring[slot].val = slot;':
        r'Give the node a value equal to its slot number. `ring[slot]` is a node, not a pointer, so `.` takes its field, not `->`.',
    r'ring[slot].link = slot < 4 ? &ring[slot + 1] : NULL;':
        r'Link each node to the next slot. The last node, slot 4, gets `NULL`. This makes a plain list of five nodes.',
    r'printf("%d ", has_cycle(&ring[0]));':
        r'Test the list from the first node and print the answer. The first call prints 0: no cycle.',
    r'ring[4].link = &ring[1];':
        r'Make the last node point back at node 1. This closes a loop. The same call now prints 1.',
    r'printf("%d\n", has_cycle(NULL));':
        r'Test the empty list. The loop never starts, so it prints 0. The whole output is `0 1 0`.',
}
