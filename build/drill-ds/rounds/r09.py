"""
ROUND 09 · DS DRILL · greedy graph algorithms: Kruskal, Prim, Dijkstra (CSD102 Lec 13)
What a spanning tree and a minimum spanning tree are, Kruskal with a label array,
Prim with a best-edge array, how to read their traces, the two compared (ties, sparse
and dense), Dijkstra's relaxation and its finalisation order, and where Dijkstra breaks.

  · ITEMS    23 cards: 5 mcq, 3 multi, 6 out (1 compile error, 2 run-time errors),
             4 fixline, 5 code; item schema as PLAN-ds-drill.md B1 settles it

Written fresh on the lecture's ideas and the exam's shapes, never copied from them
(PLAN-ds-drill.md A3). Conventions follow the audit (CSD102/digest/lectures-audit.md):
the slides give pseudocode with a heap and no union-find, so the cards use the shape the
quizzes' keys use, a label array `team[]` for Kruskal (idea 7 adds `find` on a parent
array, `boss[]`, as two practice papers print it), and plain arrays for Prim and
Dijkstra on a weight matrix (0 means no edge). "Rejected" means an edge Kruskal looks at
and refuses; Kruskal stops at V - 1 accepted edges, so an edge after that is neither
accepted nor rejected. Dijkstra relaxes only vertices not yet finalised: that is what
makes a negative edge break it. Heaps are used as a black box on the slides and never
built (PLAN-ds-drill.md A1), so no card asks for one. The slides' MST graphs have
endpoints no text recovers, and the slide-10 claim that every weight is distinct is
wrong (74 repeats); neither is used.

Names are deliberately unusual (`price`, `team`, `best`, `via`, `fixed`): the copy check
in build/drill_ds.py reads three identifiers in a row. Cards carry no comments, as the
check reads comment words as tokens too.
"""

from __future__ import annotations


def ln(code: str, needle: str, nth: int = 1) -> int:
    """The 1-based number of the nth line holding needle: a card's line numbers are
    counted by the program, so a miscount cannot ship."""
    return [i for i, l in enumerate(code.split("\n"), 1) if needle in l][nth - 1]


def ind(text: str) -> str:
    return "".join(("    " + l if l else l) + "\n" for l in text.strip("\n").split("\n"))


def head(n: int, extra: str = "") -> str:
    return f"#include <stdio.h>\n{extra}\n#define VERTS {n}\n#define BIG 1000\n\n"


STORE = r"""int price[VERTS][VERTS];
int pa[32], pb[32], pc[32], lines;

void tie(int p, int q, int cost) {
    price[p][q] = cost;
    price[q][p] = cost;
    pa[lines] = p;
    pb[lines] = q;
    pc[lines] = cost;
    lines++;
}

void arrow(int p, int q, int cost) {
    price[p][q] = cost;
}

void by_price(void) {
    for (int at = 1; at < lines; at++) {
        int p = pa[at], q = pb[at], cost = pc[at];
        int slot = at - 1;
        while (slot >= 0 && pc[slot] > cost) {
            pa[slot + 1] = pa[slot];
            pb[slot + 1] = pb[slot];
            pc[slot + 1] = pc[slot];
            slot--;
        }
        pa[slot + 1] = p;
        pb[slot + 1] = q;
        pc[slot + 1] = cost;
    }
}
"""
BUILD = r"""
void build(const char *text, int directed) {
    int p, q, cost, used;
    while (sscanf(text, " %1d%1d:%d%n", &p, &q, &cost, &used) == 3) {
        if (directed)
            arrow(p, q, cost);
        else
            tie(p, q, cost);
        text += used;
    }
}
"""
# What a card shows is only the helpers it uses; the proofs keep the full kit above.
SHOWN_BUILD = r"""
void build(const char *text) {
    int p, q, cost, used;
    while (sscanf(text, " %1d%1d:%d%n", &p, &q, &cost, &used) == 3) {
        tie(p, q, cost);
        text += used;
    }
}
"""
SHOWN_LIST = ("int pa[32], pb[32], pc[32], lines;\n\n" + STORE[STORE.index("void tie"):STORE.index("void arrow")]
              .replace("    price[p][q] = cost;\n    price[q][p] = cost;\n", "")
              + STORE[STORE.index("void by_price"):] + SHOWN_BUILD)
SHOWN_TABLE = """int price[VERTS][VERTS];

void tie(int p, int q, int cost) {
    price[p][q] = cost;
    price[q][p] = cost;
}
""" + SHOWN_BUILD
KRUSKAL = r"""
int accepted;

int kruskal(int show) {
    int team[VERTS], total = 0;
    int taken = 0;
    for (int at = 0; at < VERTS; at++)
        team[at] = at;
    by_price();
    for (int pick = 0; pick < lines && taken < VERTS - 1; pick++) {
        int mine = team[pa[pick]], yours = team[pb[pick]];
        if (mine == yours) {
            if (show)
                printf("%d-%d:%d no\n", pa[pick], pb[pick], pc[pick]);
            continue;
        }
        for (int at = 0; at < VERTS; at++)
            if (team[at] == yours)
                team[at] = mine;
        total += pc[pick];
        taken++;
        if (show)
            printf("%d-%d:%d yes\n", pa[pick], pb[pick], pc[pick]);
    }
    accepted = taken;
    return total;
}
"""
PRIM = r"""
int prim(int start, int show) {
    int total = 0;
    int best[VERTS], via[VERTS], inn[VERTS] = {0};
    for (int at = 0; at < VERTS; at++) {
        best[at] = BIG;
        via[at] = -1;
    }
    best[start] = 0;
    for (int round = 0; round < VERTS; round++) {
        int pick = -1;
        for (int at = 0; at < VERTS; at++)
            if (!inn[at] && (pick < 0 || best[at] < best[pick]))
                pick = at;
        inn[pick] = 1;
        total += best[pick];
        if (show && via[pick] >= 0)
            printf("%d-%d:%d\n", via[pick], pick, best[pick]);
        for (int at = 0; at < VERTS; at++)
            if (!inn[at] && price[pick][at] != 0 && price[pick][at] < best[at]) {
                best[at] = price[pick][at];
                via[at] = pick;
            }
    }
    return total;
}
"""
DIJKSTRA = r"""
void dijkstra(int src, int dist[], int show) {
    int fixed[VERTS] = {0};
    for (int at = 0; at < VERTS; at++)
        dist[at] = BIG;
    dist[src] = 0;
    for (int round = 0; round < VERTS; round++) {
        int pick = -1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && dist[at] < BIG && (pick < 0 || dist[at] < dist[pick]))
                pick = at;
        if (pick < 0)
            break;
        fixed[pick] = 1;
        if (show)
            printf("%d ", pick);
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && price[pick][at] != 0 && dist[pick] + price[pick][at] < dist[at])
                dist[at] = dist[pick] + price[pick][at];
    }
}
"""


DIJKSTRA_VIA = r"""
void with_parent(int src, int dist[], int via[]) {
    int fixed[VERTS] = {0};
    for (int at = 0; at < VERTS; at++) {
        dist[at] = BIG;
        via[at] = -1;
    }
    dist[src] = 0;
    for (int round = 0; round < VERTS; round++) {
        int pick = -1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && dist[at] < BIG && (pick < 0 || dist[at] < dist[pick]))
                pick = at;
        if (pick < 0)
            break;
        fixed[pick] = 1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && price[pick][at] != 0 && dist[pick] + price[pick][at] < dist[at]) {
                dist[at] = dist[pick] + price[pick][at];
                via[at] = pick;
            }
    }
}
"""


def prog(n: int, funcs: str, build: str, body: str) -> str:
    """A proof program: the weight matrix and edge list, some algorithms, a main that builds a graph and prints."""
    return (head(n) + STORE + BUILD + "\n" + funcs.strip("\n") + "\n\nint main(void) {\n" + ind(build) + ind(body)
            + "    return 0;\n}\n")


def tie_calls(edges: list[tuple[int, int, int]]) -> str:
    return "".join(f"tie({p}, {q}, {c});\n" for p, q, c in edges)


def ties(edges: list[tuple[int, int, int]]) -> str:
    """The edges as one string for build(): one token for the copy check, instead of a run of small numbers."""
    return 'build("' + " ".join(f"{p}{q}:{c}" for p, q, c in edges) + '", 0);\n'


def shown(edges: list[tuple[int, int, int]]) -> str:
    """ties() for a card: build() there takes no direction."""
    return ties(edges).replace(", 0);", ");")


def list_head(n: int) -> str:
    """head() without BIG, which Kruskal does not use."""
    return head(n).replace("#define BIG 1000\n", "")


def arrows(edges: list[tuple[int, int, int]]) -> str:
    return 'build("' + " ".join(f"{p}{q}:{c}" for p, q, c in edges) + '", 1);\n'


def listing(edges: list[tuple[int, int, int]]) -> str:
    return ", ".join(f"<code>{p}-{q}</code> ({c})" for p, q, c in edges)


def as_code(edges: list[tuple[int, int, int]], fn: str = "tie") -> str:
    return "\n".join(f"{fn}({p}, {q}, {c});" for p, q, c in edges)


# The graphs. Weights are distinct unless a card says otherwise; numbers are vertex numbers from 0.
GK = [(0, 1, 4), (0, 3, 7), (1, 2, 6), (1, 3, 3), (2, 3, 5), (2, 4, 9), (3, 4, 8), (4, 5, 2), (3, 5, 10)]
GM = [(0, 1, 2), (1, 2, 5), (0, 2, 3), (3, 4, 4), (4, 5, 7), (3, 5, 6), (2, 3, 8), (0, 5, 9), (1, 4, 11)]
GX = [(0, 1, 7), (1, 2, 4), (0, 2, 9), (3, 4, 3), (4, 5, 8), (3, 5, 5), (2, 3, 6), (0, 5, 2), (1, 4, 10)]
GY = [(0, 2, 5), (0, 4, 3), (1, 2, 6), (1, 3, 2), (2, 3, 7), (2, 5, 9), (3, 5, 4), (4, 5, 8), (1, 4, 10)]
GY_SHOWN = [(2, 0, 5), (0, 4, 3), (1, 2, 6), (1, 3, 2), (2, 3, 7), (2, 5, 9), (3, 5, 4), (4, 5, 8), (1, 4, 10)]
GZ = [(1, 0, 5), (0, 3, 6), (1, 2, 2), (1, 3, 8), (2, 3, 4), (2, 4, 9), (3, 4, 3), (4, 5, 7), (3, 5, 10)]
GD = [(0, 1, 7), (0, 2, 3), (2, 1, 2), (1, 3, 4), (2, 3, 8), (3, 4, 1), (2, 4, 11), (5, 4, 2)]

# ---- cards that show a whole program ------------------------------------------------------

KRUSKAL_TRACE = list_head(6) + SHOWN_LIST + KRUSKAL.replace("int accepted;\n\n", "").replace("    accepted = taken;\n", "") + "\n" + r"""int main(void) {
""" + ind(shown(GZ)) + r"""    int total = kruskal(1);
    printf("total %d\n", total);
    return 0;
}"""

PRIM_TRACE = head(6) + SHOWN_TABLE + PRIM + "\n" + r"""int main(void) {
""" + ind(shown(GX)) + r"""    int total = prim(3, 1);
    printf("total %d\n", total);
    return 0;
}"""

CONST_DIST = head(4) + r"""int price[VERTS][VERTS];

void shortest(int src, const int dist[]) {
    int fixed[VERTS] = {0};
    for (int at = 0; at < VERTS; at++)
        dist[at] = BIG;
    dist[src] = 0;
    for (int round = 0; round < VERTS; round++) {
        int pick = -1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && dist[at] < BIG && (pick < 0 || dist[at] < dist[pick]))
                pick = at;
        if (pick < 0)
            break;
        fixed[pick] = 1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && price[pick][at] != 0 && dist[pick] + price[pick][at] < dist[at])
                dist[at] = dist[pick] + price[pick][at];
    }
}

int main(void) {
    int dist[VERTS];
    price[2][3] = 12;
    price[3][1] = 13;
    price[1][0] = 18;
    price[2][0] = 30;
    shortest(2, dist);
    printf("%d %d\n", dist[1], dist[0]);
    return 0;
}"""

NO_CROSSING = head(6) + r"""struct edge { int p, q, cost; };

struct edge sheet[] = {{1, 2, 14}, {0, 2, 19}, {0, 1, 15}, {3, 4, 22}, {4, 5, 26}};

const struct edge *cheapest_crossing(const int inn[]) {
    const struct edge *best = NULL;
    for (int pick = 0; pick < 5; pick++)
        if (inn[sheet[pick].p] != inn[sheet[pick].q] && (best == NULL || sheet[pick].cost < best->cost))
            best = &sheet[pick];
    return best;
}

int main(void) {
    int inn[VERTS] = {1};
    for (int round = 0; round < 5; round++) {
        const struct edge *chosen = cheapest_crossing(inn);
        printf("take %d-%d\n", chosen->p, chosen->q);
        inn[chosen->p] = inn[chosen->q] = 1;
    }
    return 0;
}"""

MEAN_REJECTED = list_head(5) + SHOWN_LIST + r"""
int main(void) {
    build("34:2 13:5 12:6 01:4");
    int team[VERTS], accepted = 0, refused = 0, refused_total = 0;
    for (int at = 0; at < VERTS; at++)
        team[at] = at;
    by_price();
    for (int pick = 0; pick < lines; pick++) {
        int mine = team[pa[pick]], yours = team[pb[pick]];
        if (mine == yours) {
            refused++;
            refused_total += pc[pick];
            continue;
        }
        for (int at = 0; at < VERTS; at++)
            if (team[at] == yours)
                team[at] = mine;
        accepted++;
    }
    printf("accepted %d\n", accepted);
    printf("mean refused %d\n", refused_total / refused);
    return 0;
}"""

FIX_ACCEPT = list_head(6) + SHOWN_LIST + r"""
int kruskal(void) {
    int team[VERTS], total = 0;
    int taken = 0;
    for (int at = 0; at < VERTS; at++)
        team[at] = at;
    by_price();
    for (int pick = 0; pick < lines && taken < VERTS - 1; pick++) {
        int mine = team[pa[pick]], yours = team[pb[pick]];
        if (mine != yours)
            continue;
        for (int at = 0; at < VERTS; at++)
            if (team[at] == yours)
                team[at] = mine;
        total += pc[pick];
        taken++;
    }
    return total;
}

int main(void) {
""" + ind(shown(GY_SHOWN)) + r"""    printf("%d\n", kruskal());
    return 0;
}"""

FIX_PRIM = head(6) + SHOWN_TABLE + r"""
int prim(int start) {
    int total = 0;
    int best[VERTS], inn[VERTS] = {0};
    for (int at = 0; at < VERTS; at++)
        best[at] = BIG;
    best[start] = 0;
    for (int round = 0; round < VERTS; round++) {
        int pick = -1;
        for (int at = 0; at < VERTS; at++)
            if (!inn[at] && (pick < 0 || best[at] < best[pick]))
                pick = at;
        inn[pick] = 1;
        total += best[pick];
        for (int at = 0; at < VERTS; at++)
            if (!inn[at] && price[pick][at] != 0 && best[pick] + price[pick][at] < best[at])
                best[at] = price[pick][at];
    }
    return total;
}

int main(void) {
""" + ind(shown(GY_SHOWN)) + r"""    printf("%d\n", prim(0));
    return 0;
}"""

FIX_RELAX = head(6) + SHOWN_TABLE + r"""
void dijkstra(int src, int dist[]) {
    int fixed[VERTS] = {0};
    for (int at = 0; at < VERTS; at++)
        dist[at] = BIG;
    dist[src] = 0;
    for (int round = 0; round < VERTS; round++) {
        int pick = -1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && dist[at] < BIG && (pick < 0 || dist[at] < dist[pick]))
                pick = at;
        if (pick < 0)
            break;
        fixed[pick] = 1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && price[pick][at] != 0 && price[pick][at] < dist[at])
                dist[at] = dist[pick] + price[pick][at];
    }
}

int main(void) {
    int dist[VERTS];
""" + ind(shown(GY_SHOWN)) + r"""    dijkstra(0, dist);
    for (int at = 0; at < VERTS; at++)
        printf("%d ", dist[at]);
    printf("\n");
    return 0;
}"""

# Every proof that needs the true shortest distance by trying every path: three vertices, so two routes.
BRUTE = r"""
int count_trees(int verts, int *cheapest) {
    int best = BIG, many = 0;
    for (int mask = 0; mask < (1 << lines); mask++) {
        if (__builtin_popcount(mask) != verts - 1)
            continue;
        int team[VERTS], total = 0, loop = 0;
        for (int at = 0; at < verts; at++)
            team[at] = at;
        for (int pick = 0; pick < lines && !loop; pick++)
            if (mask >> pick & 1) {
                int mine = team[pa[pick]], yours = team[pb[pick]];
                if (mine == yours) {
                    loop = 1;
                    break;
                }
                for (int at = 0; at < verts; at++)
                    if (team[at] == yours)
                        team[at] = mine;
                total += pc[pick];
            }
        if (loop)
            continue;
        if (total < best) {
            best = total;
            many = 1;
        } else if (total == best)
            many++;
    }
    *cheapest = best;
    return many;
}
"""

# Code cards: the matrix, the edge list, BIG, and whatever the card gives.
CODE_HEAD = head(6)


def harness(funcs: str, body: str, tail: str = "") -> str:
    return CODE_HEAD + STORE + BUILD + "\n" + funcs.strip("\n") + "\n\n{a}\n\nint main(void) {\n" + ind(body) + tail + "    return 0;\n}\n"


FIND_CLIMB = """#include <stdio.h>

int find(const int boss[], int at, int *climbs) {
    while (boss[at] != at) {
        at = boss[at];
        (*climbs)++;
    }
    return at;
}

int main(void) {
    int boss[7];
    boss[0] = 3; boss[1] = 1; boss[2] = 0; boss[3] = 3; boss[4] = 1; boss[5] = 2; boss[6] = 6;
    for (int at = 0; at < 7; at++) {
        int climbs = 0;
        int top = find(boss, at, &climbs);
        printf("%d:%d ", top, climbs);
    }
    printf("\\n");
    return 0;
}
"""

FIX_TIE = """#include <stdio.h>

int pa[8], pb[8], pc[8], lines, boss[5];

void tie(int p, int q, int cost) {
    pa[lines] = p;
    pb[lines] = q;
    pc[lines++] = cost;
}

int find(int at) {
    while (boss[at] != at)
        at = boss[at];
    return at;
}

int main(void) {
    int taken = 0;
    int total = 0;
    tie(0, 1, 14);
    tie(2, 3, 17);
    tie(0, 2, 25);
    tie(1, 3, 38);
    tie(1, 4, 52);
    for (int at = 0; at < 5; at++)
        boss[at] = at;
    for (int pick = 0; pick < lines && taken < 4; pick++) {
        int mine = find(pa[pick]), yours = find(pb[pick]);
        if (mine == yours)
            continue;
        boss[pa[pick]] = yours;
        total += pc[pick];
        taken++;
    }
    printf("%d edges, total %d\\n", taken, total);
    return 0;
}
"""


ITEMS = [
    # ---- mcq ------------------------------------------------------------------------
    dict(id="r09.kruskal-reject", see="r09.kruskal", t="mcq",
         q="Kruskal's algorithm, with the edges sorted by weight, runs on an undirected graph with 6 vertices. Its edges, with the weight in "
           "brackets, are " + listing(GK) + ". Which edge does it <b>reject first</b>?",
         opts=["`1-2`", "`0-3`", "`2-4`", "`3-4`"], a=0,
         proof=dict(code=prog(6, KRUSKAL, ties(GK), "kruskal(1);"),
                    stdout="4-5:2 yes\n1-3:3 yes\n0-1:4 yes\n2-3:5 yes\n1-2:6 no\n0-3:7 no\n3-4:8 yes")),
    dict(id="r09.prim-third", see="r09.prim", t="mcq",
         q="Prim's algorithm starts at vertex 4 of an undirected graph with 6 vertices. Its edges, with the weight in brackets, are "
           + listing(GK) + ". Which edge does it add <b>third</b>?",
         opts=["`1-3`", "`3-4`", "`2-3`", "`0-1`"], a=0,
         proof=dict(code=prog(6, PRIM, ties(GK), "prim(4, 1);"), stdout="4-5:2\n4-3:8\n3-1:3\n1-0:4\n3-2:5")),
    dict(id="r09.dijkstra-dist", see="r09.dijkstra", t="mcq",
         q="Dijkstra's algorithm runs from vertex 0 on a directed graph with vertices 0 to 5. Its edges, written <code>from-to</code> with the "
           "cost in brackets, are " + listing(GD) + ". What is <code>dist[4]</code> when it ends?",
         opts=["10", "14", "11", "9"], a=0,
         proof=dict(code=prog(6, DIJKSTRA, arrows(GD), "int dist[VERTS];\ndijkstra(0, dist, 0);\nprintf(\"%d\\n\", dist[4]);"), stdout="10")),
    dict(id="r09.negative-edge", see="r09.limits", t="mcq",
         q="This directed graph has a negative edge: <code>0-1</code> (3), <code>0-2</code> (4), <code>2-1</code> (−2), each written <code>from-to</code>. "
           "The path 0 to 2 to 1 costs 2. Dijkstra's algorithm, as the lesson writes it, runs from vertex 0. What does it leave in <code>dist[1]</code>?",
         opts=["3, which is wrong: it finalised vertex 1 before it saw the cheaper way", "2, because it checks every path",
               "3, which is the true shortest distance", "4, because it adds the negative edge to the longer path"], a=0,
         proof=dict(code=prog(3, DIJKSTRA, arrows([(0, 1, 3), (0, 2, 4), (2, 1, -2)]),
                              "int dist[VERTS];\ndijkstra(0, dist, 0);\nprintf(\"%d %d\\n\", dist[1], price[0][2] + price[2][1]);"),
                    stdout="3 2")),

    # ---- multi ----------------------------------------------------------------------
    dict(id="r09.mixed-claims", see="r09.compare", t="multi",
         q="One undirected graph has 6 vertices and the edges, with the weight in brackets, " + listing(GM) + ". Kruskal and Prim use the weights "
           "as edge costs; Dijkstra runs from vertex 0 and uses them as path costs. Which statements are true? Choose all that apply.",
         opts=["Kruskal rejects `1-2` first",
               "The minimum spanning tree weighs 20",
               "Prim, started at vertex 3, adds `3-5` before `3-4`",
               "Dijkstra finalises the vertices in the order `0 1 2 5 3 4`",
               "The shortest path from 0 to 4 goes through vertex 5"],
         a=[0, 3],
         proofs=[
             dict(code=prog(6, KRUSKAL, ties(GM), "kruskal(1);"), stdout="0-1:2 yes\n0-2:3 yes\n3-4:4 yes\n1-2:5 no\n3-5:6 yes\n4-5:7 no\n2-3:8 yes"),
             dict(code=prog(6, KRUSKAL, ties(GM), "printf(\"%d\\n\", kruskal(0));"), stdout="23"),
             dict(code=prog(6, PRIM, ties(GM), "prim(3, 1);"), stdout="3-4:4\n3-5:6\n3-2:8\n2-0:3\n0-1:2"),
             dict(code=prog(6, DIJKSTRA, ties(GM), "int dist[VERTS];\ndijkstra(0, dist, 1);\nprintf(\"\\n\");"), stdout="0 1 2 5 3 4"),
             dict(code=prog(6, DIJKSTRA_VIA, ties(GM), "int dist[VERTS], via[VERTS];\nwith_parent(0, dist, via);\nprintf(\"dist %d, comes from %d\\n\", dist[4], via[4]);"),
                  stdout="dist 13, comes from 1"),
         ]),
    dict(id="r09.dijkstra-claims", see="r09.dijkstra", t="multi",
         q="Dijkstra's algorithm runs from vertex 0 on a directed graph with vertices 0 to 5. Its edges, written <code>from-to</code> with the "
           "cost in brackets, are " + listing(GD) + ". Which statements are true? Choose all that apply.",
         opts=["The vertices are finalised in the order `0 2 1 3 4`",
               "Right after vertex 2 is finalised, `dist[1]` is 7",
               "`dist[4]` is 14 when the algorithm ends",
               "Vertex 5 keeps the distance BIG, because no edge leads into it",
               "`dist[4]` is set to 14 first and improved to 10 later"],
         a=[0, 3, 4],
         proofs=[
             dict(code=prog(6, DIJKSTRA, arrows(GD), "int dist[VERTS];\ndijkstra(0, dist, 1);\nprintf(\"\\n\");"), stdout="0 2 1 3 4"),
             dict(code=prog(6, r"""
void dijkstra_two(int src, int dist[]) {
    int fixed[VERTS] = {0};
    for (int at = 0; at < VERTS; at++)
        dist[at] = BIG;
    dist[src] = 0;
    for (int round = 0; round < 2; round++) {
        int pick = -1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && dist[at] < BIG && (pick < 0 || dist[at] < dist[pick]))
                pick = at;
        fixed[pick] = 1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && price[pick][at] != 0 && dist[pick] + price[pick][at] < dist[at])
                dist[at] = dist[pick] + price[pick][at];
    }
}
""", arrows(GD), "int dist[VERTS];\ndijkstra_two(0, dist);\nprintf(\"%d\\n\", dist[1]);"), stdout="5"),
             dict(code=prog(6, DIJKSTRA, arrows(GD), "int dist[VERTS];\ndijkstra(0, dist, 0);\nprintf(\"%d\\n\", dist[4]);"), stdout="10"),
             dict(code=prog(6, DIJKSTRA, arrows(GD), "int dist[VERTS];\ndijkstra(0, dist, 0);\nprintf(\"%d\\n\", dist[5] == BIG);"), stdout="1"),
             dict(code=prog(6, r"""
void watch_four(int src, int dist[]) {
    int fixed[VERTS] = {0}, seen_first = 0;
    for (int at = 0; at < VERTS; at++)
        dist[at] = BIG;
    dist[src] = 0;
    for (int round = 0; round < VERTS; round++) {
        int pick = -1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && dist[at] < BIG && (pick < 0 || dist[at] < dist[pick]))
                pick = at;
        if (pick < 0)
            break;
        fixed[pick] = 1;
        for (int at = 0; at < VERTS; at++)
            if (!fixed[at] && price[pick][at] != 0 && dist[pick] + price[pick][at] < dist[at]) {
                dist[at] = dist[pick] + price[pick][at];
                if (at == 4 && !seen_first) {
                    printf("first %d ", dist[at]);
                    seen_first = 1;
                }
            }
    }
}
""", arrows(GD), "int dist[VERTS];\nwatch_four(0, dist);\nprintf(\"last %d\\n\", dist[4]);"), stdout="first 14 last 10"),
         ]),
    dict(id="r09.mst-facts", see="r09.compare", t="multi",
         q="Which statements are true? Choose all that apply.",
         opts=["A connected graph whose edges all have different weights can have two minimum spanning trees",
               "A graph with two equal edge weights always has more than one minimum spanning tree",
               "On one graph Kruskal and Prim can choose different edges, but the two totals are equal",
               "The tree of shortest paths from a vertex, found by Dijkstra, is always a minimum spanning tree",
               "Every spanning tree of a connected graph with 6 vertices has exactly 6 edges"],
         a=[2],
         proofs=[
             dict(code=prog(6, BRUTE, ties(GK), "int cheapest, many = count_trees(VERTS, &cheapest);\nprintf(\"weight %d, trees %d\\n\", cheapest, many);"),
                  stdout="weight 22, trees 1"),
             dict(code=prog(3, BRUTE, ties([(0, 1, 2), (1, 2, 2), (0, 2, 5)]), "int cheapest, many = count_trees(VERTS, &cheapest);\nprintf(\"weight %d, trees %d\\n\", cheapest, many);"),
                  stdout="weight 4, trees 1"),
             dict(code=prog(4, KRUSKAL + PRIM, ties([(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 0, 1), (0, 2, 3)]),
                            "int first = kruskal(1);\nprintf(\"-\\n\");\nint second = prim(0, 2);\nprintf(\"kruskal %d, prim %d\\n\", first, second);"),
                  stdout="0-1:1 yes\n1-2:1 yes\n2-3:1 yes\n-\n0-1:1\n1-2:1\n0-3:1\nkruskal 3, prim 3"),
             dict(code=prog(3, DIJKSTRA_VIA, ties([(0, 1, 4), (0, 2, 5), (1, 2, 3)]), r"""int dist[VERTS], via[VERTS];
with_parent(0, dist, via);
int shortest_tree = 0;
for (int at = 1; at < VERTS; at++)
    shortest_tree += price[via[at]][at];
printf("shortest-path tree %d, minimum spanning tree 7\n", shortest_tree);"""),
                  stdout="shortest-path tree 9, minimum spanning tree 7"),
             dict(code=prog(6, KRUSKAL, ties(GK), "int total = kruskal(0);\nprintf(\"%d vertices, %d edges accepted, weight %d\\n\", VERTS, accepted, total);"),
                  stdout="6 vertices, 5 edges accepted, weight 22"),
         ]),

    # ---- out ------------------------------------------------------------------------
    dict(id="r09.kruskal-trace", see="r09.kruskal", t="out",
         q="What does this print? The edges are sorted by weight, and the loop stops once V − 1 edges are accepted.",
         code=KRUSKAL_TRACE, a="1-2:2 yes\n3-4:3 yes\n2-3:4 yes\n1-0:5 yes\n0-3:6 no\n4-5:7 yes\ntotal 21"),
    dict(id="r09.prim-trace", see="r09.prim", t="out",
         q="What does this print? Each line is the edge Prim adds, as <code>from-to:weight</code>.",
         code=PRIM_TRACE, a="3-4:3\n3-5:5\n5-0:2\n3-2:6\n2-1:4\ntotal 20"),
    dict(id="r09.const-dist", see="r09.dijkstra", t="out", code=CONST_DIST, a="", fails="compile",
         line=ln(CONST_DIST, "dist[at] = BIG;")),
    dict(id="r09.no-crossing", see="r09.prim", t="out", code=NO_CROSSING, a="take 0-1\ntake 1-2\n", fails="runtime",
         line=ln(NO_CROSSING, 'printf("take')),
    dict(id="r09.mean-refused", see="r09.kruskal", t="out", code=MEAN_REJECTED, a="accepted 4\n", fails="runtime",
         line=ln(MEAN_REJECTED, "refused_total / refused")),

    # ---- fixline --------------------------------------------------------------------
    dict(id="r09.fix-accept", see="r09.kruskal", t="fixline",
         q="The program should print the weight of the minimum spanning tree, <code>20</code>. It prints <code>0</code>. One line is wrong.",
         code=FIX_ACCEPT, bad=ln(FIX_ACCEPT, "if (mine != yours)"), fix="if (mine == yours)",
         expect="20", broken=dict(stdout="0")),
    dict(id="r09.fix-prim-update", see="r09.prim", t="fixline",
         q="The program should print the weight of the minimum spanning tree that Prim builds from vertex 0, <code>20</code>. "
           "It prints a larger number. One line is wrong.",
         code=FIX_PRIM, bad=ln(FIX_PRIM, "best[pick] + price[pick][at] < best[at]"),
         fix="if (!inn[at] && price[pick][at] != 0 && price[pick][at] < best[at])",
         expect="20", broken=dict(stdout="25")),
    dict(id="r09.fix-relax", see="r09.dijkstra", t="fixline",
         q="The program should print the shortest distance from vertex 0 to every vertex, <code>0 11 5 12 3 11</code>. "
           "It prints other numbers for some vertices. One line is wrong.",
         code=FIX_RELAX, bad=ln(FIX_RELAX, "price[pick][at] < dist[at])"),
         fix="if (!fixed[at] && price[pick][at] != 0 && dist[pick] + price[pick][at] < dist[at])",
         expect="0 11 5 12 3 11", broken=dict(stdout="0 11 5 13 3 17")),

    # ---- code -----------------------------------------------------------------------
    dict(id="r09.code-pick-min", see="r09.dijkstra", t="code",
         q="Write <code>int pick_min(const int dist[], const int fixed[])</code>: the number of the vertex that is <b>not</b> finalised "
           "(<code>fixed[v] == 0</code>) and has the smallest <code>dist</code> below <code>BIG</code>. If there is none, return −1. "
           "<code>VERTS</code> is the number of vertices; on a tie take the lowest number.",
         a="int pick_min(const int dist[], const int fixed[])\n{\n    int pick = -1;\n    for (int at = 0; at < VERTS; at++)\n"
           "        if (!fixed[at] && dist[at] < BIG && (pick < 0 || dist[at] < dist[pick]))\n            pick = at;\n    return pick;\n}",
         test=harness("", r"""int dist[VERTS + 1] = {BIG, 7, 3, 3, BIG, 9, 0};
int fixed[VERTS + 1] = {0};
int first = pick_min(dist, fixed);
fixed[2] = 1;
int second = pick_min(dist, fixed);
fixed[3] = fixed[1] = 1;
int third = pick_min(dist, fixed);
fixed[5] = 1;
int fourth = pick_min(dist, fixed);
printf("%d %d %d %d\n", first, second, third, fourth);"""),
         expect="2 3 5 -1"),
    dict(id="r09.code-kruskal", see="r09.kruskal", t="code",
         q="The edges <code>pa[i]</code>, <code>pb[i]</code>, <code>pc[i]</code> (two ends and the weight), <code>i</code> from 0 to "
           "<code>lines - 1</code>, are <b>already sorted</b> by weight. Write <code>int kruskal(void)</code>: the weight of a minimum "
           "spanning tree of the connected graph. Keep a label for each vertex and merge labels when you accept an edge.",
         a="int kruskal(void)\n{\n    int team[VERTS], total = 0;\n    int taken = 0;\n    for (int at = 0; at < VERTS; at++)\n        team[at] = at;\n"
           "    for (int pick = 0; pick < lines && taken < VERTS - 1; pick++) {\n        int mine = team[pa[pick]], yours = team[pb[pick]];\n"
           "        if (mine == yours)\n            continue;\n        for (int at = 0; at < VERTS; at++)\n            if (team[at] == yours)\n"
           "                team[at] = mine;\n        total += pc[pick];\n        taken++;\n    }\n    return total;\n}",
         test=harness(r"""void load(const char *text, int directed) {
    int p, q, cost, used;
    while (sscanf(text, " %d %d %d%n", &p, &q, &cost, &used) == 3) {
        if (directed)
            arrow(p, q, cost);
        else
            tie(p, q, cost);
        text += used;
    }
}""", 'load("1 4 1 0 3 2 1 3 3 0 1 4 4 5 5 2 5 6 2 3 7 3 5 8", 0);\n' + 'printf("%d\\n", kruskal());'),
         expect="17"),
    dict(id="r09.code-prim", see="r09.prim", t="code",
         q="<code>price[p][q]</code> is the weight of the undirected edge between p and q, or 0 if there is none, and the graph is connected. "
           "Write <code>int prim(int start)</code>: the weight of a minimum spanning tree, built from <code>start</code>. Keep, for every vertex "
           "outside the tree, the cheapest edge that joins it to the tree; <code>BIG</code> is larger than any weight.",
         a="int prim(int start)\n{\n    int total = 0;\n    int best[VERTS], inn[VERTS] = {0};\n    for (int at = 0; at < VERTS; at++)\n        best[at] = BIG;\n"
           "    best[start] = 0;\n    for (int round = 0; round < VERTS; round++) {\n        int pick = -1;\n        for (int at = 0; at < VERTS; at++)\n"
           "            if (!inn[at] && (pick < 0 || best[at] < best[pick]))\n                pick = at;\n        inn[pick] = 1;\n        total += best[pick];\n"
           "        for (int at = 0; at < VERTS; at++)\n            if (!inn[at] && price[pick][at] != 0 && price[pick][at] < best[at])\n"
           "                best[at] = price[pick][at];\n    }\n    return total;\n}",
         test=harness(r"""void load(const char *text, int directed) {
    int p, q, cost, used;
    while (sscanf(text, " %d %d %d%n", &p, &q, &cost, &used) == 3) {
        if (directed)
            arrow(p, q, cost);
        else
            tie(p, q, cost);
        text += used;
    }
}""", 'load("0 2 6 0 4 2 1 2 5 1 3 3 2 3 9 3 5 4 4 5 7 2 4 8", 0);\n' + 'printf("%d %d\\n", prim(0), prim(5));'),
         expect="20 20"),
    dict(id="r09.code-dijkstra", see="r09.dijkstra", t="code",
         q="<code>price[p][q]</code> is the cost of the edge from p to q, or 0 if there is none; every cost is positive. "
           "Write <code>void dijkstra(int src, int dist[])</code>: fill <code>dist[v]</code> with the shortest distance from <code>src</code> to "
           "each vertex <code>v</code>, or <code>BIG</code> if <code>v</code> cannot be reached. Finalise one vertex per round, the one with the "
           "smallest distance, and relax its outgoing edges.",
         a="void dijkstra(int src, int dist[])\n{\n    int fixed[VERTS] = {0};\n    for (int at = 0; at < VERTS; at++)\n        dist[at] = BIG;\n"
           "    dist[src] = 0;\n    for (int round = 0; round < VERTS; round++) {\n        int pick = -1;\n        for (int at = 0; at < VERTS; at++)\n"
           "            if (!fixed[at] && dist[at] < BIG && (pick < 0 || dist[at] < dist[pick]))\n                pick = at;\n        if (pick < 0)\n            break;\n"
           "        fixed[pick] = 1;\n        for (int at = 0; at < VERTS; at++)\n            if (!fixed[at] && price[pick][at] != 0 && dist[pick] + price[pick][at] < dist[at])\n"
           "                dist[at] = dist[pick] + price[pick][at];\n    }\n}",
         test=harness(r"""void load(const char *text, int directed) {
    int p, q, cost, used;
    while (sscanf(text, " %d %d %d%n", &p, &q, &cost, &used) == 3) {
        if (directed)
            arrow(p, q, cost);
        else
            tie(p, q, cost);
        text += used;
    }
}""", 'load("0 1 5 0 2 2 2 1 1 1 3 4 2 3 7 3 4 3 5 3 1", 1);\n'
                      + 'int dist[VERTS + 1];\ndist[VERTS] = 77;\ndijkstra(0, dist);\nfor (int at = 0; at < VERTS; at++)\n    printf("%d ", dist[at] == BIG ? -1 : dist[at]);\nprintf("\\n%d\\n", dist[VERTS]);'),
         expect="0 3 2 7 10 -1\n77"),
    dict(id="r09.find-climb", see="r09.find", t="out", code=FIND_CLIMB, a="3:1 1:0 3:2 3:0 1:1 3:3 6:0",
         q="Each pair is root:climbs. What does this print?"),
    dict(id="r09.find-test", see="r09.find", t="mcq",
         q="<code>boss[v]</code> is the boss of vertex v, and a root is its own boss. <code>find(v)</code> returns the root of v’s group. "
           "Which test tells Kruskal that the edge p–q joins two different groups?",
         opts=["`find(p) != find(q)`", "`boss[p] != boss[q]`", "`p != q`", "`boss[p] != q`"], a=0,
         # 0 hangs under 1, 1 under 2: one group, so the edge 0-2 must be refused, and only find says so.
         proof=dict(stdout="0 1 1 1", code=r"""#include <stdio.h>

int boss[3];

int find(int at) {
    while (boss[at] != at)
        at = boss[at];
    return at;
}

int main(void) {
    int near = 0, far = 2;
    boss[0] = 1; boss[1] = 2; boss[2] = 2;
    printf("%d %d %d %d\n", find(near) != find(far), boss[near] != boss[far], near != far, boss[near] != far);
    return 0;
}
""")),
    dict(id="r09.fix-tie-root", see="r09.find", t="fixline",
         q="The edges are sorted by weight, and the program should print the edge count and the weight of a minimum spanning tree of 5 vertices: "
           "<code>4 edges, total 108</code>. One line is wrong.",
         code=FIX_TIE, bad=ln(FIX_TIE, "boss[pa[pick]] = yours;"), fix="boss[mine] = yours;", alt=["boss[yours] = mine;"],
         expect="4 edges, total 108", broken=dict(stdout="4 edges, total 94")),
    dict(id="r09.code-join", see="r09.find", t="code",
         q="<code>int find(const int boss[], int at)</code> exists and returns the root of the group of <code>at</code>. "
           "Write <code>int join(int boss[], int p, int q)</code>: if p and q are already in one group, change nothing and return 0. "
           "Otherwise merge the two groups and return 1.",
         a="int join(int boss[], int p, int q)\n{\n    int mine = find(boss, p), yours = find(boss, q);\n    if (mine == yours)\n        return 0;\n"
           "    boss[yours] = mine;\n    return 1;\n}",
         test=r"""#include <stdio.h>

int find(const int boss[], int at) {
    while (boss[at] != at)
        at = boss[at];
    return at;
}

{a}

int main(void) {
    int boss[7], left = 7;
    for (int at = 0; at < 7; at++)
        boss[at] = at;
    const char *ends = "01231302455435";
    for (int pick = 0; pick < 7; pick++) {
        int fresh = join(boss, ends[2 * pick] - '0', ends[2 * pick + 1] - '0');
        left -= fresh;
        printf("%d", fresh);
    }
    printf(" %d %d %d\n", left, find(boss, 0) == find(boss, 4), find(boss, 6) == find(boss, 0));
    return 0;
}
""", expect="1110101 2 1 0"),
]
