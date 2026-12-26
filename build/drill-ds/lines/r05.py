"""
LINES · DS DRILL · ROUND 5 (stacks and queues)
One plain-English reading for every code line the round 5 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: a stack on an array
    r'''int box[4];''':
        r"""Make an array `box` with room for 4 ints. It holds the stack items. A stack on an array is this one array and one integer.""",
    r'''int top = -1;''':
        r"""`top` is the index of the top item. -1 is not a valid index, so it means "empty". A push then moves it to 0, the first slot.""",
    r'''box[++top] = 10;''':
        r"""Push 10. `++top` adds 1 to `top` first, then the value is used as the index. So `top` moves up, and then the write goes there. `top` becomes 0.""",
    r'''box[++top] = 20;''':
        r"""Push 20. `top` becomes 1.""",
    r'''box[++top] = 30;''':
        r"""Push 30. `top` becomes 2. The stack holds 10, 20, 30, and 30 is the newest.""",
    r'''int got = box[top--];''':
        r"""Pop. `top--` uses the old value of `top` as the index, then subtracts 1. So the read comes first, and then `top` moves down. `got` is 30. Nothing is erased: `box[2]` still holds 30, but it is no longer part of the stack.""",
    r'''printf("popped %d, top is now %d, peek %d\n", got, top, box[top]);''':
        r"""Print the popped value, the new `top`, and the item now on top. `printf` prints text. Each `%d` takes the next argument as a whole number. Reading `box[top]` without moving `top` is a peek. It prints `popped 30, top is now 1, peek 20`.""",

    # Cell 2: a stack on a linked list
    r'''struct link { int val; struct link *below; };''':
        r"""Declare the node type. A node holds a value, `val`, and `below`, a pointer to the node under it. A pointer (`*`) holds an address. The first node is the top of the stack.""",
    r'''struct link *top = NULL;''':
        r"""The stack top. `NULL` is the address that points at nothing, so `NULL` means "empty". The list version has no capacity, so there is no full test.""",
    r'''for (int lap = 1; lap <= 3; lap++) {''':
        r"""Repeat three times, for `lap` = 1, 2, 3. Each pass pushes one node.""",
    r'''struct link *nd = malloc(sizeof *nd);''':
        r"""Ask the system for room for one node and keep its address in `nd`. `sizeof *nd` means "the size of what `nd` points at". This is the price of the list stack: one `malloc` per push. The cell skips the `NULL` check to stay short; real code needs it.""",
    r'''nd->val = lap * 10;''':
        r"""Store 10, 20 or 30 in the new node. `->` means "follow this pointer, then take the field".""",
    r'''nd->below = top;''':
        r"""The new node points at the old top. Do this before the next line. If you moved `top` first, the old stack would be lost.""",
    r'''top = nd;''':
        r"""The new node is the new top. Both writes touch only the head end, so a push is O(1).""",
    r'''struct link *gone = top;''':
        r"""Pop, step 1: keep the top node. `top` is about to move, and you need this node to free it.""",
    r'''int got = gone->val;''':
        r"""Pop, step 2: read the value now. After `free`, reading the node is a bug called use after free.""",
    r'''top = gone->below;''':
        r"""Pop, step 3: the node below becomes the top. This also must come before the `free`.""",
    r'''free(gone);''':
        r"""Pop, step 4: give the old node back to the system. Without this line the node leaks.""",
    r'''printf("popped %d, next is %d\n", got, top->val);''':
        r"""Print the popped value and the new top value. The output is `popped 30, next is 20`. On an empty stack `top->val` would read through `NULL` and crash.""",
    r'''while (top != NULL) {''':
        r"""Clean up. Loop until the stack is empty, so the program frees every node it made.""",
    r'''struct link *rest = top->below;''':
        r"""Keep the next node, because `free(top)` makes `top->below` unreadable.""",
    r'''free(top);''':
        r"""Release the current top node. Every `malloc` needs exactly one `free`.""",
    r'''top = rest;''':
        r"""Move on to the saved node.""",

    # Cell 3: reversing and matching brackets
    r'''const char *e = "[(x)]{y";''':
        r"""A text to check. `const char *` is a pointer to characters that the code does not change. A string literal is a row of characters ending in a zero character. The text has one `{` that is never closed.""",
    r'''char hold[16];''':
        r"""An array of characters used as the stack. It holds opening brackets that wait for their closers.""",
    r'''int ok = 1;''':
        r"""A flag that stays 1 while every closer has matched. Once a mismatch sets it to 0, it never goes back.""",
    r'''for (const char *ch = e; *ch != '\0'; ch++) {''':
        r"""Visit every character. `ch` points at the current character, and `*ch` is the character itself. `'\0'` is the zero character that ends a string, so the loop stops there. `ch++` moves to the next character.""",
    r'''if (*ch == '(' || *ch == '[' || *ch == '{') {''':
        r"""Is it an opening bracket? `||` means "or". An opener has nothing to match yet, so it must wait on the stack.""",
    r'''hold[++top] = *ch;''':
        r"""Push the character: `top` moves up, then the character is stored there. The same push as in the first idea, on a `char` array.""",
    r'''} else if (*ch == ')' || *ch == ']' || *ch == '}') {''':
        r"""Is it a closing bracket? A closer must match the opener that is newest and still open. That is the top of the stack.""",
    r'''char open = top >= 0 ? hold[top--] : '?';''':
        r"""Pop the newest opener. `a ? b : c` means "if `a` then `b`, else `c`". The test `top >= 0` guards the empty stack. A closer that meets an empty stack gets `'?'`, which matches nothing, so it counts as a mismatch.""",
    r'''ok = ok && ((*ch == ')' && open == '(') || (*ch == ']' && open == '[') || (*ch == '}' && open == '{'));''':
        r"""Check that the closer is the partner of the popped opener. `&&` means "and". The result is 1 only if `ok` was 1 and one of the three pairs matches. One bad pair makes `ok` 0 for good.""",
    r'''printf("mismatch: %d, left open: %d\n", !ok, top + 1);''':
        r"""Print two separate tests. `!ok` is 1 when there was a mismatch (`!` means "not"). `top + 1` is the number of openers still on the stack. The output `mismatch: 0, left open: 1` shows the trap: no mismatch, but `{` was never closed, so the text is still not balanced.""",

    # Cell 4: postfix evaluation
    r'''const char *e = "74+32-*";''':
        r"""A postfix text. Each digit is one operand and each of `+ - *` is an operator after its operands. It means (7 + 4) * (3 - 2).""",
    r'''int box[8];''':
        r"""An array used as a stack of numbers. It holds operands until an operator needs them.""",
    r'''if (*ch >= '0' && *ch <= '9') {''':
        r"""Is the character a digit? Characters are stored as codes, and the codes of the digits are in order, so this range test works.""",
    r'''box[++top] = *ch - '0';''':
        r"""Push the digit as a number. The code of `'7'` minus the code of `'0'` is the number 7.""",
    r'''} else {''':
        r"""It is not a digit, so it is an operator. Pop two operands, then push the result.""",
    r'''int rhs = box[top--];''':
        r"""The first pop is the right operand. The order matters for `-`: 3 - 2 is not 2 - 3.""",
    r'''int lhs = box[top--];''':
        r"""The second pop is the left operand.""",
    r'''box[++top] = *ch == '+' ? lhs + rhs : *ch == '-' ? lhs - rhs : lhs * rhs;''':
        r"""Compute left op right and push the result. A chain of `? :` picks the operation: `+`, else `-`, else multiply. The result goes back on the stack, so it can be an operand of the next operator.""",
    r'''printf("%d\n", box[top]);''':
        r"""Print the one number left on the stack. It is the answer. The output is 11.""",

    # Cell 5: infix to postfix
    r'''const char *in = "a-b*c-d";''':
        r"""The infix text to convert. `*` binds tighter than `-`, so it means a - (b * c) - d.""",
    r'''char hold[8];''':
        r"""A stack of operators. They wait here until their right operand has been output.""",
    r'''for (const char *ch = in; *ch != '\0'; ch++) {''':
        r"""Visit every character of the infix text, one by one. `ch` points at the current character and `*ch` is the character itself. The loop stops at the zero character that ends the string.""",
    r'''if (*ch >= 'a' && *ch <= 'z') {''':
        r"""Is it a letter? A letter is an operand.""",
    r'''putchar(*ch);''':
        r"""Print an operand at once. Operands keep their order from infix to postfix. Only the operators move. `putchar` prints one character.""",
    r'''int mine = *ch == '*' ? 2 : 1;''':
        r"""Rank the new operator: 2 for `*`, 1 for the rest. A higher rank binds tighter.""",
    r'''while (top >= 0 && (hold[top] == '*' ? 2 : 1) >= mine)''':
        r"""Look at the operator on top of the stack. While it ranks the same or higher, it must go to the output first. The `>=` is the tie rule: it makes a-b-c read as (a-b)-c. `top >= 0` guards the empty stack.""",
    r'''putchar(hold[top--]);''':
        r"""Pop the operator and print it, in one step. The read comes first, then `top` moves down.""",
    r'''while (top >= 0)''':
        r"""At the end of the text, empty the stack. Every operator that is still waiting goes to the output.""",
    r'''putchar('\n');''':
        r"""Print a newline. The full output is `abc*-d-`.""",

    # Cell 6: a queue on an array
    r'''front = 0;                           /* the first enqueue sets front */''':
        r"""The queue is about to get its first item, in slot 0. So the front is slot 0.""",
    r'''slots[++rear] = 10;                  /* enqueue 10, 20, 30 */''':
        r"""Enqueue 10. `++rear` adds 1 first, so `rear` goes from -1 to 0, and 10 goes into slot 0.""",
    r'''slots[++rear] = 20;''':
        r"""Enqueue 20 behind it, in slot 1.""",
    r'''slots[++rear] = 30;''':
        r"""Enqueue 30, in slot 2. `front` has not moved.""",
    r'''int got = slots[front++];            /* dequeue: read, then move front */''':
        r"""Dequeue. `front++` uses the old value, 0, as the index, and then adds 1. So `got` is 10, the oldest item, and `front` is now 1.""",
    r'''printf("got %d, front is now %d, rear %d\n", got, front, rear);''':
        r"""Print the item that came out and both indexes. Only `front` moved.""",
    r'''printf("next out: %d\n", slots[front]);''':
        r"""Read the item at the front without removing it: 20 is the oldest one left.""",
    r'''int slots[4];''':
        r"""An array of 4 slots for the queue items.""",
    r'''int front = -1;''':
        r"""`front` is the index where a dequeue reads. -1 means "empty".""",
    r'''int rear = -1;''':
        r"""`rear` is the index of the last item, where an enqueue writes. Both are -1 when the queue is empty.""",
    r'''for (int lap = 0; lap < 4; lap++) {''':
        r"""Enqueue four items, enough to fill the array.""",
    r'''front = front < 0 ? 0 : front;''':
        r"""On the first enqueue, set `front` to 0. After that, leave it alone. `a ? b : c` means "if `a` then `b`, else `c`".""",
    r'''slots[++rear] = lap * 5;''':
        r"""Enqueue: `rear` moves up by 1, then the item is stored there. The queue grows toward the high end.""",
    r'''front += 2;''':
        r"""Stand in for two dequeues. A dequeue only moves `front` up by 1. Nothing gives the space back, so slots 0 and 1 are empty but cannot be reused.""",
    r'''(void)slots;''':
        r"""Only stops a compiler warning about an array that is written but never read.""",
    r'''printf("refused: %d, items held: %d, lost slots: %d\n", rear == 3, rear - front + 1, front);''':
        r"""Print three numbers. First, whether the next enqueue is refused: `rear` is 3, the last index. Second, the items held, `rear - front + 1`. Third, `front`. It is an index, but in a linear queue it also counts the lost slots before it. The output `refused: 1, items held: 2, lost slots: 2` shows false overflow: two slots are empty, but the queue says full.""",

    # Cell 7: the circular queue
    r'''int front = 3;''':
        r"""Start with items in slots 3 and 4. `front` is 3.""",
    r'''int rear = 4;''':
        r"""`rear` is 4, the last slot. A linear queue would be full now.""",
    r'''int cap = 5;''':
        r"""The capacity: the number of slots.""",
    r'''int nxt = (1 + rear) % cap;''':
        r"""The slot after `rear`, with wrap-around. `%` gives the remainder after division, so 4 + 1 = 5 becomes 0. That is how `rear` goes past the last slot to slot 0.""",
    r'''if (nxt == front) {''':
        r"""The queue is full when advancing `rear` would land on `front`. Writing there would overwrite the oldest item.""",
    r'''printf("full at rear %d\n", rear);''':
        r"""Report the full queue and where `rear` stopped. It prints `full at rear 2`.""",
    r'''break;''':
        r"""Leave the loop. No more items fit.""",
    r'''rear = nxt;''':
        r"""There is room: advance `rear` to the free slot.""",
    r'''printf("stored in slot %d\n", rear);''':
        r"""Print the slot used. The output is slots 0, 1 and 2, then `full at rear 2`.""",

    # Cell 8: the linked queue
    r'''struct node { int val; struct node *next; };''':
        r"""Declare the node type: a value and a pointer to the next node. A queue node points toward the rear.""",
    r'''struct node *front = NULL;''':
        r"""The front pointer, where a dequeue works. `NULL` means "empty".""",
    r'''int served = 0;''':
        r"""A running total of the values taken out. It proves that every node was served.""",
    r'''struct node *rear = NULL;''':
        r"""The rear pointer, where an enqueue works. With two pointers, both ends are O(1) and no walk is needed.""",
    r'''for (int lap = 1; lap <= 2; lap++) {''':
        r"""Enqueue two nodes, for `lap` = 1 and 2.""",
    r'''struct node *nd = malloc(sizeof *nd);''':
        r"""Ask the system for room for one node and keep its address in `nd`. The cell skips the `NULL` check to stay short.""",
    r'''nd->val = lap * 4;''':
        r"""Store 4 or 8 in the new node. `->` means "follow this pointer, then take the field".""",
    r'''nd->next = NULL;''':
        r"""The new node will be last, so its link is `NULL`. `malloc` leaves garbage, and a garbage link would send a walk to a random address.""",
    r'''if (rear != NULL)''':
        r"""Is the queue non-empty? Then there is a rear node to link after.""",
    r'''rear->next = nd;''':
        r"""Link the new node after the old rear.""",
    r'''else''':
        r"""The queue was empty.""",
    r'''front = nd;''':
        r"""The new node is also the front. On an empty queue, one node is both ends.""",
    r'''rear = nd;''':
        r"""Either way, the new node is the new rear. This line runs on every enqueue.""",
    r'''while (front != NULL) {''':
        r"""Dequeue until the queue is empty.""",
    r'''struct node *gone = front;''':
        r"""Keep the front node, so it can be freed after the front moves.""",
    r'''struct node *after = gone->next;''':
        r"""Keep the node behind it. It will be the new front.""",
    r'''front = after;''':
        r"""Move the front to the next node.""",
    r'''if (!front)''':
        r"""`!front` means "front is `NULL`", so the queue is now empty.""",
    r'''rear = NULL;''':
        r"""Clear the rear too. Forget this, and `rear` points at a freed node. The next enqueue writes `rear->next`, which is a use after free.""",
    r'''served += gone->val;''':
        r"""Add the value to the total before the node is freed. `+=` means "add to this variable". The total is 4 + 8 = 12.""",
    r'''free(gone);''':
        r"""Release the node. Every `malloc` needs exactly one `free`.""",
    r'''printf("served total %d, rear is %s\n", served, rear == NULL ? "NULL" : "dangling");''':
        r"""Print the total and the state of `rear`. `%s` prints a string. The test picks the word `NULL` if `rear` was cleared, else `dangling`. A dangling pointer still names memory that was freed. The output is `served total 12, rear is NULL`.""",
}
