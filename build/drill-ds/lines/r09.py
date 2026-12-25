"""
LINES · DS DRILL · ROUND 9 (weighted graphs: Kruskal, Prim and Dijkstra)
One plain-English reading for every code line the round 9 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: the weighted graph and its edge list
    r'#include <stdio.h>':
        r'Load the header that declares `printf`. `#include` pastes a header file into the program.',
    r'#define VERTS 6':
        r'Name the number of vertices once. `#define` makes the compiler replace `VERTS` with 6 everywhere. Arrays and loops then change in one place.',
    r'#define BIG 1000':
        r'A stand-in for "infinity", larger than any real cost here. A vertex not reached yet has cost `BIG`, so any real cost beats it.',
    r'int price[VERTS][VERTS];':
        r'A 6-by-6 table of edge costs. `price[p][q]` is the row `p`, column `q` cell. 0 means "no edge", so a real edge must not cost 0.',
    r'int ends_a[16], ends_b[16], cost[16], lines;':
        r'The edge list as three parallel arrays: the two ends and the cost of edge number `i`. `lines` counts the edges stored. A global starts at 0. Kruskal needs the edges as a list.',
    r'void tie(int p, int q, int c) {':
        r'Start a function that adds one undirected edge `p`-`q` with cost `c`. It stores the edge in both forms.',
    r'price[p][q] = c;':
        r'Store the cost in the table, for lookups by pair of vertices.',
    r'price[q][p] = c;':
        r'Store the mirror cell too. An undirected edge goes both ways.',
    r'ends_a[lines] = p;':
        r'Store one end of the edge in the next free slot of the list.',
    r'ends_b[lines] = q;':
        r'Store the other end in the same slot of the second array.',
    r'cost[lines++] = c;':
        r'Store the weight in the next free slot. `lines++` gives the old value to the index, then adds 1, so the next edge goes one slot on.',
    r'void lesson_graph(void) {':
        r'Start a function that builds the lesson’s graph. The traces of all three algorithms use it, so they use the same eight edges.',
    r'tie(0, 2, 2);':
        r'Add the edge between 0 and 2 with cost 2. The edges are added from the cheapest up, which is the order Kruskal needs.',
    r'tie(2, 4, 3);':
        r'Add the edge 2-4 with cost 3.',
    r'tie(0, 1, 4);':
        r'Add the edge 0-1 with cost 4.',
    r'tie(1, 2, 5);':
        r'Add the edge 1-2 with cost 5. Together with 0-1 and 0-2 it closes a cycle.',
    r'tie(3, 5, 6);':
        r'Add the edge 3-5 with cost 6.',
    r'tie(3, 4, 7);':
        r'Add the edge 3-4 with cost 7.',
    r'tie(4, 5, 9);':
        r'Add the edge 4-5 with cost 9.',
    r'tie(1, 3, 10);':
        r'Add the edge 1-3 with cost 10, the dearest edge.',
    r'int main(void) {':
        r'The start of the program. `main` is the function that runs first.',
    r'lesson_graph();':
        r'Build the graph before anything uses it.',
    r'for (int at = 0; at < lines; at++)':
        r'Go through the stored edges, one by one.',
    r'printf("%d-%d:%d ", ends_a[at], ends_b[at], cost[at]);':
        r'Print each edge as `end-end:cost`. `printf` prints text. Each `%d` takes the next argument as a whole number.',
    r'printf("\n%d vertices, %d edges, a tree would have %d\n", VERTS, lines, VERTS - 1);':
        r'Compare the edge count with the count of a tree, V - 1. The graph has more, so some edges must be left out. `\n` ends a line.',
    r'return 0;':
        r'End `main` and report success to the system.',

    # Cell 2: Kruskal
    r'int team[VERTS], taken = 0, total = 0;':
        r'`team[v]` is the label of the group that vertex `v` is in. `taken` counts accepted edges. `total` is the cost of the tree so far.',
    r'for (int at = 0; at < VERTS; at++)':
        r'Go through every vertex.',
    r'team[at] = at;':
        r'Start with each vertex alone in its own group, labelled by its own number.',
    r'for (int pick = 0; pick < lines && taken < VERTS - 1; pick++) {':
        r'Take the edges in order, cheapest first. `&&` means "and". Stop early once V - 1 edges are accepted, because a tree is then complete.',
    r'int mine = team[ends_a[pick]], yours = team[ends_b[pick]];':
        r'Look up the group label of each end of this edge. Equal labels mean the two ends are already joined.',
    r'printf("%d-%d:%d ", ends_a[pick], ends_b[pick], cost[pick]);':
        r'Print the edge being judged.',
    r'if (mine == yours) {':
        r'Same group: reject. `==` tests for equality. Taking this edge would close a cycle.',
    r'printf("no   ");':
        r'Print the verdict: rejected.',
    r'} else {':
        r'Different groups: accept the edge. It joins two groups, and the groups must merge.',
    r'if (team[at] == yours)':
        r'Find every vertex in the other group. Compare labels, not whether a vertex was seen before.',
    r'team[at] = mine;':
        r'Give it the first group’s label. The two groups are now one.',
    r'total += cost[pick];':
        r'Add the accepted edge’s cost to the total. `+=` adds to a variable.',
    r'taken++;':
        r'Count one more accepted edge. `++` means "add 1".',
    r'printf("yes  ");':
        r'Print the verdict: accepted.',
    r'printf("%d", team[at]);':
        r'Print the label of each vertex, so you see the groups change after each edge.',
    r'printf("\n");':
        r'End the line, one line per edge.',
    r'printf("total %d\n", total);':
        r'Print the cost of the tree.',

    # Cell 3: Prim
    r'int best[VERTS], via[VERTS], inn[VERTS] = {0}, total = 0;':
        r'`best[v]` is the cost of the cheapest edge from the tree to `v`. `via[v]` is the tree vertex at the other end of that edge. `inn[v]` is 1 once `v` is in the tree. `{0}` sets all of `inn` to 0.',
    r'for (int at = 0; at < VERTS; at++) {':
        r'Go through every vertex to set the starting values.',
    r'best[at] = BIG;':
        r'No edge to this vertex is known yet, so its cost is "infinite".',
    r'via[at] = -1;':
        r'No tree vertex leads to it yet. -1 is not a real vertex.',
    r'best[0] = 0;':
        r'Make vertex 0 the cheapest, at cost 0, so it is picked first. This is the start of the tree.',
    r'for (int round = 0; round < VERTS; round++) {':
        r'Each round adds one vertex, so V rounds add all of them.',
    r'int pick = -1;':
        r'The vertex chosen this round. -1 means none yet.',
    r'if (!inn[at] && (pick < 0 || best[at] < best[pick]))':
        r'Look only at vertices not in the tree. `!` means "not". `||` means "or". Take the first one found, or any one cheaper than the best so far.',
    r'pick = at;':
        r'Remember it as the cheapest.',
    r'inn[pick] = 1;':
        r'Put the chosen vertex in the tree.',
    r'total += best[pick];':
        r'Add the cost of the edge that joined it. The start vertex adds 0.',
    r'if (via[pick] >= 0)':
        r'Ask whether an edge led here. Only the start vertex has none.',
    r'printf("add %d-%d:%d  ", via[pick], pick, best[pick]);':
        r'Print the edge that joined the vertex: its tree end, itself and its cost.',
    r'else':
        r'`else` runs the next line when the `if` test above is false. Here no edge led to `pick`, so it is the start vertex.',
    r'printf("start %d      ", pick);':
        r'Print that the tree starts here.',
    r'if (!inn[at] && price[pick][at] != 0 && price[pick][at] < best[at]) {':
        r'Update the neighbours of the new tree vertex. They must be outside the tree. There must be an edge (`!= 0` means a cost is stored). The edge must be cheaper than the cost kept so far. Compare the edge cost alone, not a path cost.',
    r'best[at] = price[pick][at];':
        r'Keep the cheaper edge cost.',
    r'via[at] = pick;':
        r'Remember which tree vertex that edge comes from.',
    r'if (inn[at])':
        r'Print a table of `best`. A vertex already in the tree has no cost to show.',
    r'printf("   *");':
        r'Print a star for a vertex in the tree.',
    r'else if (best[at] == BIG)':
        r'Check for a vertex with no edge yet.',
    r'printf("   -");':
        r'Print a dash for "no edge known yet".',
    r'printf("%4d", best[at]);':
        r'Print the cost, right-aligned in 4 columns. `%4d` pads a number to width 4.',

    # Cell 4: Dijkstra
    r'int dist[VERTS], fixed[VERTS] = {0};':
        r'`dist[v]` is the cheapest known cost from the start to `v`. `fixed[v]` is 1 once that cost is final. `{0}` sets all of `fixed` to 0.',
    r'dist[at] = BIG;':
        r'No path is known yet, so the distance is "infinite".',
    r'dist[0] = 0;':
        r'The start is at distance 0 from itself.',
    r'if (!fixed[at] && dist[at] < BIG && (pick < 0 || dist[at] < dist[pick]))':
        r'Choose the unfinished vertex with the smallest known distance. `dist[at] < BIG` skips vertices that cannot be reached yet. `&&` means "and". `||` means "or".',
    r'if (pick < 0)':
        r'Nothing was picked: no unfinished vertex can be reached.',
    r'break;':
        r'Leave the loop. The vertices left are unreachable, so they keep `BIG`.',
    r'fixed[pick] = 1;':
        r'Finalise the vertex. Its distance is now the shortest, as long as no cost is negative. Dijkstra never looks at it again.',
    r'printf("fix %d at %2d  ", pick, dist[pick]);':
        r'Print the vertex and its final distance. `%2d` pads a number to width 2.',
    r'if (!fixed[at] && price[pick][at] != 0 && dist[pick] + price[pick][at] < dist[at])':
        r'Relax each edge from the new vertex. The target must not be final. An edge must exist. The path through `pick` must be cheaper than the best known. Here the path cost is `dist[pick]` plus the edge cost, unlike Prim, which compares the edge alone.',
    r'dist[at] = dist[pick] + price[pick][at];':
        r'Store the cheaper path cost.',
    r'if (fixed[at])':
        r'Print a table of `dist`. A final vertex shows a star.',
    r'else if (dist[at] == BIG)':
        r'Check for a vertex not reached yet.',
    r'printf("%4d", dist[at]);':
        r'Print the distance in 4 columns.',

    # Cell 5: where Dijkstra fails
    r'#define VERTS 3':
        r'This example has 3 vertices.',
    r'price[0][1] = 3;':
        r'Set the edge from 0 to 1 to cost 3. Only one cell is set, so the edge goes one way. Dijkstra follows the arrows.',
    r'price[0][2] = 4;':
        r'Set the edge from 0 to 2 to cost 4.',
    r'price[2][1] = -2;':
        r'Set the edge from 2 to 1 to cost -2. A negative cost is the fault the lesson shows. The path 0, 2, 1 costs 2, cheaper than the direct edge at 3.',
    r'int dist[VERTS] = {0, BIG, BIG}, fixed[VERTS] = {0};':
        r'Start with the distances set by hand: 0 for the start, `BIG` for the rest. Nothing is final yet.',
    r'printf("dist to 1: %d, but 0 to 2 to 1 costs %d\n", dist[1], price[0][2] + price[2][1]);':
        r'Print what the algorithm found for vertex 1, next to the real cost of the path through 2. They differ, because 1 was finalised before the negative edge could help.',

    # Added 2026-12-25 with the lesson’s last part
    r'''int ends_a[] = {0, 2, 0, 1, 3, 3, 4, 1};''':
        r'''One end of each of the 8 edges. Slot `pick` of all three arrays describes one edge.''',
    r'''int ends_b[] = {2, 4, 1, 2, 5, 4, 5, 3};''':
        r'''The other end of each edge.''',
    r'''int cost[] = {2, 3, 4, 5, 6, 7, 9, 10};''':
        r'''The weight of each edge. They are already sorted from the lightest to the heaviest, as Kruskal needs.''',
    r'''int find(const int boss[], int at) {''':
        r'''A function that returns the root of the group that vertex `at` is in. `const` means that it only reads the array.''',
    r'''while (boss[at] != at)''':
        r'''A root is its own boss. While `at` is not a root, keep climbing.''',
    r'''at = boss[at];''':
        r'''Move up one step, to the boss. `at` is the function’s own copy, so the caller’s variable does not change.''',
    r'''return at;''':
        r'''The climb has stopped, so `at` is the root.''',
    r'''int boss[VERTS], taken = 0, total = 0;''':
        r'''One boss slot per vertex, the number of accepted edges, and the weight of the tree so far.''',
    r'''boss[at] = at;''':
        r'''At the start every vertex is alone: it is its own boss, and so a root.''',
    r'''for (int pick = 0; pick < 8 && taken < VERTS - 1; pick++) {''':
        r'''Take the 8 edges in order, and stop early when the tree has V − 1 of them.''',
    r'''int mine = find(boss, ends_a[pick]), yours = find(boss, ends_b[pick]);''':
        r'''Climb from both ends of the edge. `mine` and `yours` are roots, not vertices of the edge.''',
    r'''printf("%d-%d:%d roots %d %d ", ends_a[pick], ends_b[pick], cost[pick], mine, yours);''':
        r'''Print the edge, its weight and the two roots.''',
    r'''boss[yours] = mine;''':
        r'''Merge the groups with one write: the root of one group gets the other root as its boss.''',
    r'''printf("%d", boss[at]);''':
        r'''Print the boss of each vertex. The digits are direct bosses, not roots.''',
}
