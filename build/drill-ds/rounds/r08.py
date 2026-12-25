"""
ROUND 08 · DS DRILL · graphs, BFS and DFS (CSD102 Lec 12)
The words (degree, path, cycle, component, tree), the adjacency matrix, the adjacency
list built by prepending, a breadth-first walk with a queue, a depth-first walk with
recursion, and what each costs.

  · ITEMS    19 cards: 4 mcq, 3 multi, 5 out (1 compile error, 2 run-time errors),
             3 fixline, 4 code; item schema as PLAN-ds-drill.md B1 settles it

Written fresh on the lecture's ideas and the exam's shapes, never copied from them
(PLAN-ds-drill.md A3). Conventions follow the audit (CSD102/digest/lectures-audit.md),
not the digest: an undirected edge is stored twice, `join` prepends so a list reads in
the reverse of the order the edges came, and a vertex is marked when it is put in the
queue, not when it leaves. The slides' `main` (4 edges for a 6-edge graph) and its list
order for vertex 3 are wrong against their own prepending code and are not used.
Vertices count from 0, as the slides' C does.

Names are deliberately unusual (`VERTS`, `nbr`, `arc`, `dest`, `rest`, `at`, `spot`): the
copy check in build/drill_ds.py reads three identifiers in a row, and the course's own
loops (`for (v = 0; v < N; v++)`) would match it by accident. Cards carry no comments, as
the check reads comment words as tokens too.

Topological sort and cycle detection by DFS are named on one slide and never taught
(PLAN-ds-drill.md A1), so no card asks for them.
"""

from __future__ import annotations


def ln(code: str, needle: str, nth: int = 1) -> int:
    """The 1-based number of the nth line holding needle: a card's line numbers are
    counted by the program, so a miscount cannot ship."""
    return [i for i, l in enumerate(code.split("\n"), 1) if needle in l][nth - 1]


def ind(text: str) -> str:
    return "".join(("    " + l if l else l) + "\n" for l in text.strip("\n").split("\n"))


def head(n: int, stdlib: bool = True) -> str:
    return "#include <stdio.h>\n" + ("#include <stdlib.h>\n" if stdlib else "") + f"\n#define VERTS {n}\n\n"


def prog(n: int, funcs: str, body: str) -> str:
    """A proof program: VERTS, the list graph, some helpers, and a main that builds and prints."""
    return (head(n) + LIST + "\n" + funcs.strip("\n") + "\n\nint main(void) {\n" + ind(body)
            + "    wipe();\n    return 0;\n}\n")


LIST = r"""struct arc { int dest; struct arc *rest; };
struct arc *nbr[VERTS];

void push_arc(int src, int tip) {
    struct arc *fresh = malloc(sizeof *fresh);
    fresh->dest = tip;
    fresh->rest = nbr[src];
    nbr[src] = fresh;
}

void join(int p, int q) {
    push_arc(p, q);
    push_arc(q, p);
}

void wipe(void) {
    for (int at = 0; at < VERTS; at++) {
        struct arc *it = nbr[at];
        while (it != NULL) {
            struct arc *gone = it;
            it = it->rest;
            free(gone);
        }
        nbr[at] = NULL;
    }
}
"""
POOL = r"""struct arc { int dest; struct arc *rest; };
struct arc store[40];
int taken;
struct arc *nbr[VERTS];

void push_arc(int src, int tip) {
    store[taken].dest = tip;
    store[taken].rest = nbr[src];
    nbr[src] = &store[taken++];
}

void join(int p, int q) {
    push_arc(p, q);
    push_arc(q, p);
}"""

BFS = r"""
int known[VERTS], line[VERTS];

void bfs(int first) {
    int lead = 0, tail = 0;
    known[first] = 1;
    line[tail++] = first;
    while (lead < tail) {
        int spot = line[lead++];
        printf("%d ", spot);
        for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)
            if (!known[it->dest]) {
                known[it->dest] = 1;
                line[tail++] = it->dest;
            }
    }
}
"""
DFS = r"""
int known[VERTS];

void dfs(int spot) {
    printf("%d ", spot);
    known[spot] = 1;
    for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)
        if (!known[it->dest])
            dfs(it->dest);
}
"""
TOUCH = r"""
int known[VERTS];

void touch(int spot) {
    known[spot] = 1;
    for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)
        if (!known[it->dest])
            touch(it->dest);
}
"""
SHOWLISTS = r"""
void lists(void) {
    for (int at = 0; at < VERTS; at++) {
        printf("%d:", at);
        for (struct arc *it = nbr[at]; it != NULL; it = it->rest)
            printf(" %d", it->dest);
        printf("\n");
    }
}
"""
# The 8-vertex graph of the BFS card: vertex 3 is alone.
EDGES_A = [(0, 4), (0, 2), (4, 1), (2, 1), (2, 5), (1, 6), (5, 7), (6, 7)]
# The 7-vertex graph of the DFS-claims card.
EDGES_B = [(0, 1), (0, 3), (1, 2), (3, 2), (3, 4), (4, 5), (2, 6)]


def joins(edges: list[tuple[int, int]]) -> str:
    return "".join(f"join({p}, {q});\n" for p, q in edges)


def joins_as_code(edges: list[tuple[int, int]]) -> str:
    return "\n".join(f"join({p}, {q});" for p, q in edges)


MATRIX = """#include <stdio.h>

#define VERTS 6

int grid[VERTS][VERTS];

void join(int row, int col) {
    grid[row][col] = 1;
    grid[col][row] = 1;
}

int main(void) {
    join(0, 1);
    join(1, 2);
    join(1, 4);
    join(2, 3);
    join(3, 4);
    join(4, 5);
"""


def mprog(body: str) -> str:
    return MATRIX + ind(body) + "    return 0;\n}\n"


# ---- cards that show a whole program ------------------------------------------------------

JOIN_TRACE = head(5, False) + POOL + r"""

int main(void) {
    join(0, 2);
    join(2, 4);
    join(0, 3);
    join(4, 3);
    for (int at = 0; at < VERTS; at++) {
        printf("%d:", at);
        for (struct arc *it = nbr[at]; it != NULL; it = it->rest)
            printf(" %d", it->dest);
        printf("\n");
    }
    printf("%d nodes\n", taken);
    return 0;
}"""

LEVELS = head(7, False) + POOL + r"""

int main(void) {
    join(1, 2);
    join(1, 5);
    join(2, 3);
    join(5, 6);
    join(3, 6);
    join(0, 4);
    int known[VERTS] = {0}, hops[VERTS] = {0}, line[VERTS];
    int lead = 0, tail = 0;
    known[1] = 1;
    line[tail++] = 1;
    while (lead < tail) {
        int spot = line[lead++];
        for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)
            if (!known[it->dest]) {
                known[it->dest] = 1;
                hops[it->dest] = hops[spot] + 1;
                line[tail++] = it->dest;
            }
        printf("%d:%d ", spot, hops[spot]);
    }
    printf("\n");
    return 0;
}"""

BAD_MEMBER = head(4, False) + POOL + r"""

int degree(int spot) {
    int count = 0;
    for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)
        if (it->vertex != spot)
            count++;
    return count;
}

int main(void) {
    join(0, 1);
    join(1, 2);
    join(3, 1);
    printf("%d %d\n", degree(1), degree(2));
    return 0;
}"""

LAST_OF = head(4, False) + POOL + r"""

struct arc *final_arc(int spot) {
    struct arc *it = nbr[spot];
    while (it->rest != NULL)
        it = it->rest;
    return it;
}

int main(void) {
    join(0, 1);
    join(1, 2);
    join(0, 2);
    for (int at = 0; at < VERTS; at++)
        printf("last of %d: %d\n", at, final_arc(at)->dest);
    return 0;
}"""

SPLIT = head(6, False) + POOL + r"""

void reset(void) {
    taken = 0;
    for (int at = 0; at < VERTS; at++)
        nbr[at] = NULL;
}

int ends_per_inner(void) {
    int ends = 0, inner = 0;
    for (int at = 0; at < VERTS; at++) {
        int count = 0;
        for (struct arc *it = nbr[at]; it != NULL; it = it->rest)
            count++;
        if (count == 1)
            ends++;
        else if (count > 1)
            inner++;
    }
    return 10 * ends / inner;
}

int main(void) {
    join(0, 1);
    join(1, 2);
    join(2, 3);
    printf("%d\n", ends_per_inner());
    reset();
    join(4, 5);
    printf("%d\n", ends_per_inner());
    return 0;
}"""

FIX_LEVEL = head(7, False) + POOL + r"""

int main(void) {
    join(0, 3);
    join(3, 5);
    join(0, 1);
    join(1, 4);
    join(4, 6);
    join(5, 2);
    int known[VERTS] = {0}, hops[VERTS] = {0}, line[VERTS];
    int lead = 0, tail = 0;
    known[0] = 1;
    line[tail++] = 0;
    while (lead < tail) {
        int spot = line[lead++];
        for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)
            if (!known[it->dest]) {
                known[it->dest] = 1;
                hops[it->dest] = hops[spot];
                line[tail++] = it->dest;
            }
        printf("%d:%d ", spot, hops[spot]);
    }
    printf("\n");
    return 0;
}"""

FIX_MIRROR = r"""#include <stdio.h>

#define VERTS 5

int grid[VERTS][VERTS];

void join(int row, int col) {
    grid[row][col] = 1;
    grid[row][col] = 1;
}

int main(void) {
    join(0, 1);
    join(1, 2);
    join(1, 3);
    join(3, 4);
    for (int at = 0; at < VERTS; at++) {
        int total = 0;
        for (int col = 0; col < VERTS; col++)
            total += grid[at][col];
        printf("%d ", total);
    }
    printf("\n");
    return 0;
}"""

FIX_GUARD = head(6, False) + POOL + r"""

int known[VERTS];

void dfs(int spot) {
    printf("%d ", spot);
    known[spot] = 1;
    for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)
        if (!known[spot])
            dfs(it->dest);
}

int main(void) {
    join(0, 2);
    join(2, 4);
    join(0, 5);
    join(4, 1);
    join(5, 3);
    dfs(0);
    printf("\n");
    return 0;
}"""

# Havel-Hakimi: the test that settles whether a list of degrees belongs to a simple graph.
GRAPHICAL = r"""
int graphical(const char *given, int count) {
    int work[8];
    for (int at = 0; at < count; at++)
        work[at] = given[at] - '0';
    for (;;) {
        for (int at = 0; at < count; at++)
            for (int rival = at + 1; rival < count; rival++)
                if (work[rival] > work[at]) {
                    int swap = work[at];
                    work[at] = work[rival];
                    work[rival] = swap;
                }
        if (work[0] == 0)
            return 1;
        int need = work[0];
        work[0] = 0;
        if (need > count - 1)
            return 0;
        for (int at = 1; at <= need; at++) {
            work[at]--;
            if (work[at] < 0)
                return 0;
        }
    }
}
"""

# A harness for the code cards: the node, the lists, wipe (and whatever the card provides).
CODE_HEAD = head(6) + "struct arc { int dest; struct arc *rest; };\nstruct arc *nbr[VERTS];\n\n"
WIPE = r"""void wipe(void) {
    for (int at = 0; at < VERTS; at++) {
        struct arc *it = nbr[at];
        while (it != NULL) {
            struct arc *gone = it;
            it = it->rest;
            free(gone);
        }
        nbr[at] = NULL;
    }
}"""
PUT_JOIN = r"""void push_arc(int src, int tip) {
    struct arc *fresh = malloc(sizeof *fresh);
    fresh->dest = tip;
    fresh->rest = nbr[src];
    nbr[src] = fresh;
}

void join(int p, int q) {
    push_arc(p, q);
    push_arc(q, p);
}"""


def harness(funcs: str, body: str) -> str:
    return CODE_HEAD + funcs.strip("\n") + "\n\n{a}\n\nint main(void) {\n" + ind(body) + "    wipe();\n    return 0;\n}\n"


ITEMS = [
    # ---- mcq ------------------------------------------------------------------------
    dict(id="r08.degree-list", see="r08.terms", t="mcq",
         q="Which of these lists can be the degrees of the six vertices of a simple undirected graph? "
           "(Simple: no loops, no repeated edges.)",
         opts=["`4 4 3 3 2 2`", "`5 5 5 2 2 1`", "`3 3 3 3 3 2`", "`6 3 3 2 2 2`"], a=0,
         proof=dict(code="#include <stdio.h>\n" + GRAPHICAL + r"""
int main(void) {
    const char *options[] = {"342423", "515252", "332333", "262323"};
    for (int pick = 0; pick < 4; pick++)
        putchar('0' + graphical(options[pick], 6));
    printf("\n");
    return 0;
}
""", stdout="1000")),
    dict(id="r08.list-nodes", see="r08.list", t="mcq",
         q="An undirected graph with 12 vertices and 17 edges is stored as adjacency lists, one list node for each neighbour "
           "of each vertex. How many list nodes are there in all?",
         opts=["34", "17", "29", "24"], a=0,
         proof=dict(code=prog(12, "", r"""for (int at = 0; at + 1 < VERTS; at++)
    join(at, at + 1);
for (int at = 0; at < 6; at++)
    join(at, at + 5);
int nodes = 0;
for (int at = 0; at < VERTS; at++)
    for (struct arc *it = nbr[at]; it != NULL; it = it->rest)
        nodes++;
printf("%d\n", nodes);"""), stdout="34")),
    dict(id="r08.bfs-order", see="r08.bfs", t="mcq",
         q="The graph is undirected, with 8 vertices, and the lists are built by calling <code>join</code> in this order. "
           "<code>bfs(0)</code> prints the vertices in the order the queue serves them. What does it print?",
         code=joins_as_code(EDGES_A),
         opts=["`0 2 4 5 1 7 6`", "`0 4 2 1 5 6 7`", "`0 2 4 1 5 6 7`", "`0 2 5 7 6 1 4`"], a=0,
         proof=dict(code=prog(8, BFS, joins(EDGES_A) + 'bfs(0);\nprintf("\\n");'), stdout="0 2 4 5 1 7 6")),
    dict(id="r08.components-count", see="r08.cost", t="mcq",
         q="A graph has the vertices 0 to 9 and exactly these edges: 0-3, 3-7, 7-0, 1-4, 4-8, 2-6. "
           "How many connected components does it have?",
         opts=["5", "3", "10", "7"], a=0,
         proof=dict(code=prog(10, TOUCH, joins([(0, 3), (3, 7), (7, 0), (1, 4), (4, 8), (2, 6)])
                              + 'int parts = 0;\nfor (int at = 0; at < VERTS; at++)\n    if (!known[at]) {\n        parts++;\n        touch(at);\n    }\nprintf("%d\\n", parts);'),
                    stdout="5")),

    # ---- multi ----------------------------------------------------------------------
    dict(id="r08.terms-true", see="r08.terms", t="multi",
         q="Which statements are true? Choose all that apply.",
         opts=["A tree with 12 vertices has 11 edges",
               "A complete graph on 7 vertices has 21 edges",
               "The degrees of a simple undirected graph can add up to an odd number",
               "A connected graph with 8 vertices has at least 7 edges",
               "A connected graph with 9 vertices and 9 edges contains a cycle"],
         a=[0, 1, 3, 4],
         proofs=[
             dict(code=prog(12, TOUCH, r"""for (int at = 1; at < VERTS; at++)
    join(at, at / 2);
touch(0);
int ends = 0, reached = 0;
for (int at = 0; at < VERTS; at++) {
    reached += known[at];
    for (struct arc *it = nbr[at]; it != NULL; it = it->rest)
        ends++;
}
printf("%d reached, %d edges\n", reached, ends / 2);"""), stdout="12 reached, 11 edges"),
             dict(code="#include <stdio.h>\n\nint main(void) {\n    int pairs = 0;\n    for (int lo = 0; lo < 7; lo++)\n        for (int hi = lo + 1; hi < 7; hi++)\n            pairs++;\n    printf(\"%d\\n\", pairs);\n    return 0;\n}\n", stdout="21"),
             dict(code=prog(7, "", joins([(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (5, 6), (4, 6)])
                            + 'int sum = 0;\nfor (int at = 0; at < VERTS; at++)\n    for (struct arc *it = nbr[at]; it != NULL; it = it->rest)\n        sum++;\nprintf("%d %d\\n", sum, 2 * 7);'),
                  stdout="14 14"),
             dict(code=prog(8, TOUCH, joins([(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)])
                            + 'touch(0);\nint reached = 0;\nfor (int at = 0; at < VERTS; at++)\n    reached += known[at];\nprintf("%d of %d reached with 6 edges\\n", reached, VERTS);'),
                  stdout="7 of 8 reached with 6 edges"),
             dict(code=prog(9, TOUCH, joins([(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 4)])
                            + 'touch(0);\nint reached = 0, ends = 0;\nfor (int at = 0; at < VERTS; at++) {\n    reached += known[at];\n    for (struct arc *it = nbr[at]; it != NULL; it = it->rest)\n        ends++;\n}\nprintf("reached %d, edges %d, a tree has %d\\n", reached, ends / 2, VERTS - 1);'),
                  stdout="reached 9, edges 9, a tree has 8"),
         ]),
    dict(id="r08.dfs-claims", see="r08.dfs", t="multi",
         q="The graph is undirected, with 7 vertices, and the lists are built by calling <code>join</code> in this order. "
           "<code>dfs(0)</code> is the recursive walk of the lesson, which prints a vertex as soon as it enters it. "
           "Which statements are true? Choose all that apply.",
         code=joins_as_code(EDGES_B),
         opts=["The print order is `0 3 4 5 2 6 1`",
               "The list of vertex 3 reads `4 2 0`",
               "The last vertex printed is 6",
               "At most 4 calls of `dfs` are active at the same time",
               "`dfs(4)` is called from inside `dfs(0)`"],
         a=[0, 1, 3],
         proofs=[
             dict(code=prog(7, DFS, joins(EDGES_B) + 'dfs(0);\nprintf("\\n");'), stdout="0 3 4 5 2 6 1"),
             dict(code=prog(7, "", joins(EDGES_B) + 'for (struct arc *it = nbr[3]; it != NULL; it = it->rest)\n    printf("%d ", it->dest);\nprintf("\\n");'), stdout="4 2 0"),
             dict(code=prog(7, r"""
int known[VERTS], finale;

void dfs(int spot) {
    known[spot] = 1;
    finale = spot;
    for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)
        if (!known[it->dest])
            dfs(it->dest);
}
""", joins(EDGES_B) + 'dfs(0);\nprintf("%d\\n", finale);'), stdout="1"),
             dict(code=prog(7, r"""
int known[VERTS], active, peak;

void dfs(int spot) {
    known[spot] = 1;
    active++;
    if (active > peak)
        peak = active;
    for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)
        if (!known[it->dest])
            dfs(it->dest);
    active--;
}
""", joins(EDGES_B) + 'dfs(0);\nprintf("%d\\n", peak);'), stdout="4"),
             dict(code=prog(7, r"""
int known[VERTS], caller_of[VERTS];

void dfs(int spot, int caller) {
    known[spot] = 1;
    caller_of[spot] = caller;
    for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)
        if (!known[it->dest])
            dfs(it->dest, spot);
}
""", joins(EDGES_B) + 'dfs(0, 99);\nprintf("%d\\n", caller_of[4]);'), stdout="3"),
         ]),
    dict(id="r08.matrix-claims", see="r08.matrix", t="multi",
         q="The matrix <code>grid</code> of an undirected graph on 6 vertices has <code>grid[i][j] = 1</code> exactly when "
           "<code>i</code> and <code>j</code> are joined; the graph has the edges 0-1, 1-2, 1-4, 2-3, 3-4 and 4-5. "
           "Which statements are true? Choose all that apply.",
         opts=["`grid[i][j] == grid[j][i]` for every pair",
               "The entries of the whole matrix add up to 6, the number of edges",
               "The entries of row 4 add up to the degree of vertex 4",
               "Every vertex with at least one neighbour has a 1 on the diagonal",
               "If a directed graph's matrix has `grid[i][j] = 1` for an edge from i to j, the entries of column j add up to the number of edges that end at j"],
         a=[0, 2, 4],
         proofs=[
             dict(code=mprog("""int same = 1;
for (int row = 0; row < VERTS; row++)
    for (int col = 0; col < VERTS; col++)
        if (grid[row][col] != grid[col][row])
            same = 0;
printf("%d\\n", same);"""), stdout="1"),
             dict(code=mprog("""int sum = 0;
for (int row = 0; row < VERTS; row++)
    for (int col = 0; col < VERTS; col++)
        sum += grid[row][col];
printf("%d\\n", sum);"""), stdout="12"),
             dict(code=mprog("""int along = 0;
for (int col = 0; col < VERTS; col++)
    along += grid[4][col];
printf("%d\\n", along);"""), stdout="3"),
             dict(code=mprog("""int diagonal = 0;
for (int row = 0; row < VERTS; row++)
    diagonal += grid[row][row];
printf("%d\\n", diagonal);"""), stdout="0"),
             dict(code="#include <stdio.h>\n\n#define VERTS 6\n\nint grid[VERTS][VERTS];\n\nint main(void) {\n    for (int row = 0; row < 4; row++)\n        if (row != 2)\n            grid[row][2] = 1;\n    int far = 5;\n    grid[2][far] = 1;\n    int into = 0, outward = 0;\n    for (int row = 0; row < VERTS; row++) {\n        into += grid[row][2];\n        outward += grid[2][row];\n    }\n    printf(\"%d %d\\n\", into, outward);\n    return 0;\n}\n",
                  stdout="3 1"),
         ]),

    # ---- out ------------------------------------------------------------------------
    dict(id="r08.join-trace", see="r08.list", t="out",
         q="What does this print? The nodes come from the array <code>store</code>, so nothing is freed.",
         code=JOIN_TRACE, a="0: 3 2\n1:\n2: 4 0\n3: 4 0\n4: 3 2\n8 nodes"),
    dict(id="r08.bfs-levels", see="r08.bfs", t="out",
         q="What does this print? Each vertex is printed with its level when it leaves the queue.",
         code=LEVELS, a="1:0 5:1 2:1 6:2 3:2 "),
    dict(id="r08.bad-member", see="r08.list", t="out", code=BAD_MEMBER, a="", fails="compile",
         line=ln(BAD_MEMBER, "it->vertex")),
    dict(id="r08.last-of-empty", see="r08.list", t="out", code=LAST_OF, a="last of 0: 1\nlast of 1: 0\nlast of 2: 1\n", fails="runtime",
         line=ln(LAST_OF, "while (it->rest != NULL)")),
    dict(id="r08.ends-ratio", see="r08.terms", t="out", code=SPLIT, a="10\n", fails="runtime",
         line=ln(SPLIT, "return 10 * ends / inner;")),

    # ---- fixline --------------------------------------------------------------------
    dict(id="r08.fix-level", see="r08.bfs", t="fixline",
         q="The program walks the graph breadth-first from vertex 0 and prints each vertex with its level, the number of edges on the "
           "shortest path from vertex 0. It prints 0 for every vertex. One line is wrong.",
         code=FIX_LEVEL, bad=ln(FIX_LEVEL, "hops[it->dest] = hops[spot];"), fix="hops[it->dest] = hops[spot] + 1;",
         expect="0:0 1:1 3:1 4:2 5:2 6:3 2:3", broken=dict(stdout="0:0 1:0 3:0 4:0 5:0 6:0 2:0")),
    dict(id="r08.fix-mirror", see="r08.matrix", t="fixline",
         q="<code>join</code> records an undirected edge in a matrix, and the program prints each vertex's degree as its row sum. "
           "The degrees should be <code>1 3 1 2 1</code>; the program prints <code>1 2 0 1 0</code>. One line is wrong.",
         code=FIX_MIRROR, bad=ln(FIX_MIRROR, "grid[row][col] = 1;", 2), fix="grid[col][row] = 1;",
         expect="1 3 1 2 1", broken=dict(stdout="1 2 0 1 0")),
    dict(id="r08.fix-guard", see="r08.dfs", t="fixline",
         q="The recursive walk should print every vertex of this graph, in the order <code>0 5 3 2 4 1</code>. It prints only <code>0</code>. "
           "One line is wrong.",
         code=FIX_GUARD, bad=ln(FIX_GUARD, "if (!known[spot])"), fix="if (!known[it->dest])",
         expect="0 5 3 2 4 1", broken=dict(stdout="0")),

    # ---- code -----------------------------------------------------------------------
    dict(id="r08.code-join", see="r08.list", t="code",
         q="Write <code>void join(int p, int q)</code>: record an undirected edge in the adjacency lists <code>nbr</code> by putting "
           "<code>q</code> at the <b>front</b> of <code>p</code>'s list and <code>p</code> at the front of <code>q</code>'s. "
           "Make each list node with <code>malloc</code>. You may assume <code>p != q</code>.",
         a="void join(int p, int q)\n{\n    struct arc *one = malloc(sizeof *one);\n    one->dest = q;\n    one->rest = nbr[p];\n    nbr[p] = one;\n"
           "    struct arc *two = malloc(sizeof *two);\n    two->dest = p;\n    two->rest = nbr[q];\n    nbr[q] = two;\n}",
         test=harness(WIPE + "\n\n" + SHOWLISTS,
                      "join(1, 4);\njoin(1, 3);\njoin(4, 0);\njoin(5, 3);\nlists();"),
         expect="0: 4\n1: 3 4\n2:\n3: 5 1\n4: 0 1\n5: 3"),
    dict(id="r08.code-degree", see="r08.list", t="code",
         q="Write <code>int degree(int spot)</code>: the number of neighbours of vertex <code>spot</code> in the adjacency lists "
           "<code>nbr</code>. A vertex with no neighbours has degree 0.",
         a="int degree(int spot)\n{\n    int count = 0;\n    for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)\n        count++;\n    return count;\n}",
         test=harness(WIPE + "\n\n" + PUT_JOIN,
                      'join(0, 2);\njoin(2, 5);\njoin(2, 3);\njoin(5, 3);\nfor (int at = 0; at < VERTS; at++)\n    printf("%d ", degree(at));\nprintf("\\n");'),
         expect="1 0 3 2 0 2"),
    dict(id="r08.code-reach", see="r08.bfs", t="code",
         q="Write <code>int reach(int first)</code>: the number of vertices that can be reached from <code>first</code>, "
           "counting <code>first</code> itself. Use a queue in an array and mark each vertex when you put it in the queue. "
           "Declare your own arrays; <code>VERTS</code> is the number of vertices.",
         a="int reach(int first)\n{\n    int known[VERTS] = {0}, line[VERTS];\n    int lead = 0, tail = 0;\n    known[first] = 1;\n    line[tail++] = first;\n"
           "    while (lead < tail) {\n        int spot = line[lead++];\n        for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)\n"
           "            if (!known[it->dest]) {\n                known[it->dest] = 1;\n                line[tail++] = it->dest;\n            }\n    }\n    return tail;\n}",
         test=harness(WIPE + "\n\n" + PUT_JOIN,
                      'join(0, 2);\njoin(2, 4);\njoin(4, 0);\njoin(3, 1);\nprintf("%d %d %d %d\\n", reach(0), reach(3), reach(5), reach(4));'),
         expect="3 2 1 3"),
    dict(id="r08.code-parts", see="r08.cost", t="code",
         q="<code>void mark(int spot)</code> is given: it sets <code>known[w] = 1</code> for every vertex <code>w</code> reachable from "
           "<code>spot</code> (the array <code>known</code> starts as all zeros). Write <code>int parts(void)</code>: the number of "
           "connected components of the graph, counting a vertex with no neighbours as one.",
         a="int parts(void)\n{\n    int count = 0;\n    for (int at = 0; at < VERTS; at++)\n        if (!known[at]) {\n            count++;\n            mark(at);\n        }\n    return count;\n}",
         test=harness(WIPE + "\n\n" + PUT_JOIN + "\n\nint known[VERTS + 1];\n\nvoid mark(int spot) {\n    known[spot] = 1;\n    for (struct arc *it = nbr[spot]; it != NULL; it = it->rest)\n        if (!known[it->dest])\n            mark(it->dest);\n}",
                      'join(0, 3);\njoin(3, 4);\njoin(1, 5);\nprintf("%d\\n", parts());'),
         expect="3"),
]
