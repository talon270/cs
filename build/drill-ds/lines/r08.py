"""
LINES · DS DRILL · ROUND 8 (graphs: matrix, list, BFS and DFS)
One plain-English reading for every code line the round 8 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: degrees from an edge list
    r'#include <stdio.h>':
        r'Load the header that declares `printf`. `#include` pastes a header file into the program.',
    r'#define VERTS 6':
        r'Name the number of vertices once. `#define` makes the compiler replace `VERTS` with 6 everywhere. Arrays and loops then change in one place.',
    r'int main(void) {':
        r'The start of the program. `main` is the function that runs first.',
    r'const char *wires[] = {"01", "02", "12", "34", "35"};':
        r'The edge list. Each string holds two digits, the two ends of one edge: "01" joins vertex 0 and vertex 1. `const char *` points to characters that the program does not change. `[]` lets the compiler count the five strings.',
    r'int degree[VERTS] = {0};':
        r'One counter per vertex, all set to 0. Degree is the number of edges that touch a vertex. `{0}` sets every slot to 0.',
    r'for (int at = 0; at < 5; at++) {':
        r'Go through the five edges, one by one.',
    r"degree[wires[at][0] - '0']++;":
        r"Add 1 to the first end's degree. `wires[at][0]` is the first digit as a character. Subtracting `'0'` turns the character into the number it shows. `++` adds 1.",
    r"degree[wires[at][1] - '0']++;":
        r'Do the same for the second end. An undirected edge touches both vertices, so both degrees go up.',
    r'int sum = 0;':
        r'A total of all the degrees. It will be twice the number of edges, because each edge has two ends.',
    r'for (int at = 0; at < VERTS; at++) {':
        r'Go through every vertex, 0 to 5.',
    r'printf("%d ", degree[at]);':
        r'Print this vertex’s degree. `printf` prints text. `%d` takes the next argument as a whole number.',
    r'sum += degree[at];':
        r'Add the degree to the total. `+=` adds to the variable.',
    r'printf("\nsum %d, edges %d\n", sum, 5);':
        r'Print the total next to the edge count so you can see the sum is double. `\n` ends a line of output.',
    r'return 0;':
        r'End `main` and report success to the system.',

    # Cell 2: the adjacency matrix
    r'#define VERTS 5':
        r'This cell has 5 vertices, so `VERTS` is 5 here.',
    r'int grid[VERTS][VERTS];':
        r'A 5-by-5 table of ints. `grid[row][col]` is the cell in that row and column. The first index picks the row, the second the column. A global array starts at all 0, which means "no edge".',
    r'void join(int row, int col) {':
        r'Start a function that adds one undirected edge between two vertices. `void` means it returns nothing.',
    r'grid[row][col] = 1;':
        r'Mark the edge from `row` to `col`.',
    r'grid[col][row] = 1;':
        r'Mark the mirror cell too. An undirected edge goes both ways. If you forget this line, every edge points one way and the degrees come out too small.',
    r'join(0, 1);':
        r'Add the edge 0-1.',
    r'join(1, 2);':
        r'Add the edge 1-2.',
    r'join(1, 3);':
        r'Add the edge 1-3.',
    r'join(3, 4);':
        r'Add the edge 3-4. The four edges form a graph in which vertex 1 has three neighbours.',
    r'for (int row = 0; row < VERTS; row++) {':
        r'Take each row in turn. Row `r` shows every vertex that `r` is joined to.',
    r'int along = 0;':
        r'The sum of this row, starting at 0. A row sum is the degree of that vertex.',
    r'for (int col = 0; col < VERTS; col++) {':
        r'Take each column of the row. This is a loop over the whole row, even when the vertex has one neighbour.',
    r'printf("%d", grid[row][col]);':
        r'Print the cell, 0 or 1, with no space, so a row reads as one string of digits.',
    r'along += grid[row][col];':
        r'Add the cell to the row sum. Each 1 is one neighbour.',
    r'printf("  row sum %d\n", along);':
        r'Print the row sum after the row. This is the degree of the vertex.',

    # Cell 3: the adjacency list
    r'#include <stdlib.h>':
        r'Load the header that declares `malloc` and `free`, the calls that get memory and give it back.',
    r'struct arc { int dest; struct arc *rest; };':
        r'A list node for one neighbour. `dest` is the vertex it leads to. `rest` is a pointer, marked by `*`, to the next node in the same list. `NULL` in `rest` ends the list.',
    r'struct arc *nbr[VERTS];':
        r'An array of list heads. `nbr[p]` points to the first neighbour of `p`. A global array starts as all `NULL`, so every list starts empty.',
    r'void push_arc(int src, int tip) {':
        r'Start a function that puts `tip` into the list of `src`, at the front. This stores one direction of an edge.',
    r'struct arc *fresh = malloc(sizeof *fresh);':
        r'Get memory for one new list node. `sizeof *fresh` is the size of what `fresh` points to. `malloc` returns its address.',
    r'fresh->dest = tip;':
        r'Store the neighbour in the node. `->` reads or writes a field of the node that a pointer points to.',
    r'fresh->rest = nbr[src];':
        r'Make the new node point at the old first node. Do this before the next line, or the old list is lost.',
    r'nbr[src] = fresh;':
        r'Make the new node the head. Putting it at the front takes constant time, but it reverses the order the edges came in.',
    r'void join(int p, int q) {':
        r'Start a function that adds an undirected edge.',
    r'push_arc(p, q);':
        r'Add `q` to the list of `p`.',
    r'push_arc(q, p);':
        r'Add `p` to the list of `q`. The edge is stored twice, once for each end, so the lists hold 2E nodes.',
    r'void wipe(void) {':
        r'Start a function that frees every list node, so the program leaves no memory in use.',
    r'struct arc *it = nbr[at];':
        r'Start at the head of this vertex’s list. `it` is a pointer that walks along the list.',
    r'while (it != NULL) {':
        r'Keep going until the end of the list. `!=` means "is not equal to".',
    r'struct arc *gone = it;':
        r'Remember the current node before moving on, so it can be freed.',
    r'it = it->rest;':
        r'Step to the next node first. After `free`, the `rest` field must not be read.',
    r'free(gone);':
        r'Give the old node’s memory back.',
    r'nbr[at] = NULL;':
        r'Set the head to empty. Otherwise it would still point at freed memory.',
    r'join(1, 4);':
        r'Add the edge 1-4.',
    r'printf("%d:", at);':
        r'Print the vertex number and a colon, then its neighbours follow.',
    r'for (struct arc *it = nbr[at]; it != NULL; it = it->rest)':
        r'Walk one vertex’s list from the head to the end. This is the normal way to list the neighbours of a vertex.',
    r'printf(" %d", it->dest);':
        r'Print each neighbour. The order is the reverse of the order in which the edges were added.',
    r'printf("\n");':
        r'End the line, so each vertex gets its own row of output.',
    r'wipe();':
        r'Free all the list nodes.',

    # Cell 4: lists in a fixed array
    r'#define VERTS 8':
        r'This cell has 8 vertices.',
    r'struct arc store[40];':
        r'A fixed pool of 40 list nodes in one array. It replaces `malloc`, so there is nothing to free.',
    r'int taken;':
        r'How many nodes of the pool are used. A global starts at 0, so it also names the next free slot.',
    r'store[taken].dest = tip;':
        r'Use the next free pool node and set its neighbour.',
    r'store[taken].rest = nbr[src];':
        r'Point it at the old head of the list. Same idea as before: link first, then change the head.',
    r'nbr[src] = &store[taken++];':
        r'Make this pool node the new head. `&` takes its address. `taken++` uses the old value as the index, then adds 1, so the next node uses the next slot.',
    r'join(0, 2);':
        r'Add the edge 0-2.',
    r'join(2, 4);':
        r'Add the edge 2-4.',
    r'join(3, 5);':
        r'Add the edge 3-5.',
    r'join(4, 6);':
        r'Add the edge 4-6.',
    r'join(5, 7);':
        r'Add the edge 5-7.',
    r'printf("matrix cells %d, list nodes %d, list heads %d\n", VERTS * VERTS, taken, VERTS);':
        r'Compare the space of the two stores. A matrix needs V times V cells. The lists need the nodes used plus one head per vertex. Here the lists are smaller, because the graph has few edges.',

    # Cell 5: breadth-first search
    r'#define VERTS 7':
        r'This cell has 7 vertices.',
    r'join(2, 3);':
        r'Add the edge 2-3.',
    r'join(4, 5);':
        r'Add the edge 4-5. Vertex 6 gets no edge, so BFS from 0 will not reach it.',
    r'int known[VERTS] = {0}, hops[VERTS] = {0}, line[VERTS];':
        r'Three arrays. `known` marks a vertex already found. `hops` is the edge count from the start. `line` is the queue of vertices waiting to be visited. The marks keep each vertex from entering twice.',
    r'int lead = 0, tail = 0;':
        r'Two markers for the queue. `lead` is the next vertex to take out. `tail` is the next free slot. Equal markers mean an empty queue.',
    r'known[0] = 1;':
        r'Mark the start vertex as found before it enters the queue.',
    r'line[tail++] = 0;':
        r'Put the start vertex in the queue. `tail++` uses the old value as the index, then adds 1.',
    r'while (lead < tail) {':
        r'Repeat while the queue holds something. Each pass visits one vertex.',
    r'int spot = line[lead++];':
        r'Take the oldest vertex out of the queue. First in, first out is what makes BFS go level by level.',
    r'printf("%d:%d ", spot, hops[spot]);':
        r'Visit the vertex: print it with its distance in edges from the start.',
    r'for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)':
        r'Look at each neighbour of this vertex, by walking its list.',
    r'if (!known[it->dest]) {':
        r'Act only on a neighbour not found before. `!` means "not". Without the mark, a cycle would put vertices in the queue again and again.',
    r'known[it->dest] = 1;':
        r'Mark the neighbour as found now, when it enters the queue, not when it is visited.',
    r'hops[it->dest] = hops[spot] + 1;':
        r'The neighbour is one edge further from the start than this vertex.',
    r'line[tail++] = it->dest;':
        r'Put the neighbour at the back of the queue. It will be visited after every vertex already waiting.',

    # Cell 6: depth-first search
    r'int known[VERTS], active, peak;':
        r'`known` marks visited vertices. `active` counts calls of `dfs` that are running now. `peak` records the largest `active` seen. The last two exist to show the depth of the recursion. Globals start at 0, so no vertex starts marked.',
    r'void dfs(int spot) {':
        r'Start the recursive walk from one vertex. The waiting calls are the path from the start to here.',
    r'known[spot] = 1;':
        r'Mark this vertex as visited first, so no call comes back to it.',
    r'active++;':
        r'One more call is now running.',
    r'if (active > peak)':
        r'Check for a new record of waiting calls.',
    r'peak = active;':
        r'Store the record.',
    r'printf("%d ", spot);':
        r'Visit the vertex: print it.',
    r'if (!known[it->dest])':
        r'Take a neighbour only if it is not visited yet.',
    r'dfs(it->dest);':
        r'Go deep into that neighbour. This call must finish before the loop tries the next neighbour.',
    r'active--;':
        r'This call is done and returns, so one fewer call is waiting.',
    r'dfs(0);':
        r'Start the walk at vertex 0.',
    r'printf("\npeak %d active calls\n", peak);':
        r'Print the longest chain of waiting calls.',

    # Cell 7: depth-first search with an explicit stack
    r'int known[VERTS] = {0}, stack[VERTS], top = 0;':
        r'`known` marks visited vertices. `stack` holds the path from the start. `top` counts the items in it. This replaces the recursion with an array.',
    r'printf("0 ");':
        r'Visit the start vertex now, because it enters the stack already marked.',
    r'stack[top++] = 0;':
        r'Push the start vertex. `top++` uses the old value as the slot, then adds 1.',
    r'while (top > 0) {':
        r'Repeat while the stack is not empty. An empty stack means the walk has come back to the start with nothing left.',
    r'int spot = stack[top - 1];':
        r'Look at the vertex on top without removing it. It may have more neighbours to try.',
    r'struct arc *it = nbr[spot];':
        r'Start at the head of its neighbour list.',
    r'while (it != NULL && known[it->dest])':
        r'Skip neighbours that are already visited. `&&` means "and". The `NULL` test comes first, so `it->dest` is never read at the end of the list.',
    r'if (it == NULL)':
        r'The list ended with no unvisited neighbour. This vertex is finished.',
    r'top--;':
        r'Pop it. The walk goes back to the vertex below, as a recursive call would return.',
    r'else {':
        r'An unvisited neighbour exists, so go deeper.',
    r'printf("%d ", it->dest);':
        r'Visit it: print it.',
    r'stack[top++] = it->dest;':
        r'Push it. It is marked, so it is visited once. On the next pass it is the top.',

    # Cell 8: components
    r'int known[VERTS];':
        r'Marks for visited vertices. A global array starts as all 0.',
    r'void touch(int spot) {':
        r'Start a walk that marks every vertex reachable from `spot`. It is DFS without the printing.',
    r'touch(it->dest);':
        r'Go into each unvisited neighbour. The recursion reaches the whole component.',
    r'join(0, 5);':
        r'Add the edge 0-5.',
    r'join(5, 2);':
        r'Add the edge 5-2.',
    r'join(1, 6);':
        r'Add the edge 1-6.',
    r'join(3, 7);':
        r'Add the edge 3-7. The edges make separate groups of vertices.',
    r'int parts = 0;':
        r'A count of components, the separate pieces of the graph.',
    r'for (int at = 0; at < VERTS; at++)':
        r'Try every vertex as a start. This also finds vertices that no walk has reached.',
    r'if (!known[at]) {':
        r'If this vertex is still unmarked, no earlier walk reached it, so it lies in a new component.',
    r'parts++;':
        r'Count the new component.',
    r'touch(at);':
        r'Mark the whole component, so its other vertices are not counted again.',
    r'printf("component %d starts at %d\n", parts, at);':
        r'Print the number of the component and the first vertex found in it.',
}
