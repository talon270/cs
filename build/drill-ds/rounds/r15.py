"""
ROUND 15 · DS DRILL · dynamic programming (CSD102 outline, design strategies; no lecture
on disk)
Overlapping subproblems, memoization, tabulation, the recipe (state, recurrence, base
case, order), fewest coins and where greedy fails, the longest common subsequence,
0/1 knapsack, and how DP differs from divide and conquer and from greedy.

  · ITEMS    16 cards: 4 mcq, 3 multi, 4 out (1 compile error, 1 run-time error),
             2 fixline, 3 code; item schema as PLAN-ds-drill.md B1 settles it

No lecture carries this round (PLAN-ds-drill.md A1): the outline lists dynamic
programming among its design strategies, and "dynamic programming" is in 0 lectures
on disk. The round teaches the textbook method on textbook problems, so a card proves
what its program does, but not that the course will ask the same problems.
Conventions: Fibonacci starts fib(0) = 0, fib(1) = 1; "ways" counts ordered step
sequences, with one way to climb 0 stairs.

Programs carry no comments: build/drill_ds.py's copy check reads comment words.
"""

from __future__ import annotations


def ln(code: str, needle: str, nth: int = 1) -> int:
    """The 1-based number of the nth line holding needle: a card's line numbers are
    counted by the program, so a miscount cannot ship."""
    return [i for i, l in enumerate(code.split("\n"), 1) if needle in l][nth - 1]


def ind(text: str) -> str:
    return "".join(("    " + l if l else l) + "\n" for l in text.strip("\n").split("\n"))


def prog(funcs: str, body: str) -> str:
    """A proof program: some helpers and a main that prints."""
    return ("#include <stdio.h>\n#include <string.h>\n\n" + funcs.strip("\n") + "\n\nint main(void) {\n" + ind(body)
            + "    return 0;\n}\n")


KIT = r"""
long visits = 0;
long memo[64];

long slow_fib(int n) {
    visits++;
    if (n < 2)
        return n;
    return slow_fib(n - 1) + slow_fib(n - 2);
}

long kept_fib(int n) {
    visits++;
    if (n < 2)
        return n;
    if (memo[n] != 0)
        return memo[n];
    memo[n] = kept_fib(n - 1) + kept_fib(n - 2);
    return memo[n];
}

int fewest_of(const int coin[], int kinds, int amount) {
    int best[200];
    best[0] = 0;
    for (int sum = 1; sum <= amount; sum++) {
        best[sum] = -1;
        for (int pick = 0; pick < kinds; pick++) {
            int rest = sum - coin[pick];
            if (rest >= 0 && best[rest] != -1 && (best[sum] == -1 || best[rest] + 1 < best[sum]))
                best[sum] = best[rest] + 1;
        }
    }
    return best[amount];
}

int greedy_of(const int coin[], int kinds, int amount) {
    int used = 0;
    for (int pick = kinds - 1; pick >= 0; pick--)
        while (amount >= coin[pick]) {
            amount -= coin[pick];
            used++;
        }
    return amount == 0 ? used : -1;
}

int common(const char *one, const char *two) {
    int len1 = strlen(one), len2 = strlen(two);
    int grid[40][40];
    for (int row = 0; row <= len1; row++)
        for (int col = 0; col <= len2; col++) {
            if (row == 0 || col == 0)
                grid[row][col] = 0;
            else if (one[row - 1] == two[col - 1])
                grid[row][col] = grid[row - 1][col - 1] + 1;
            else
                grid[row][col] = grid[row - 1][col] > grid[row][col - 1] ? grid[row - 1][col] : grid[row][col - 1];
        }
    return grid[len1][len2];
}

int knap(const int kg[], const int worth[], int items, int cap) {
    int best[128] = {0};
    for (int item = 0; item < items; item++)
        for (int room = cap; room >= kg[item]; room--)
            if (best[room - kg[item]] + worth[item] > best[room])
                best[room] = best[room - kg[item]] + worth[item];
    return best[cap];
}
"""

# ---- cards that show a whole program ----------------------------------------------------

MEMO_TRACE = r"""#include <stdio.h>

int seen[40];
int calls = 0;

int ways(int n)
{
    calls++;
    if (n <= 1)
        return 1;
    if (seen[n] != 0)
        return seen[n];
    seen[n] = ways(n - 1) + ways(n - 2);
    return seen[n];
}

int main(void)
{
    int stairs[] = {6, 11, 13};
    for (int pick = 0; pick < 3; pick++) {
        calls = 0;
        int found = ways(stairs[pick]);
        printf("%d stairs: %d ways, %d calls\n", stairs[pick], found, calls);
    }
    return 0;
}"""

COIN_TABLE = r"""#include <stdio.h>

int main(void)
{
    int coin[] = {1, 6, 10};
    int best[13];
    best[0] = 0;
    for (int sum = 1; sum <= 12; sum++) {
        best[sum] = sum;
        for (int pick = 1; pick < 3; pick++)
            if (coin[pick] <= sum && best[sum - coin[pick]] + 1 < best[sum])
                best[sum] = best[sum - coin[pick]] + 1;
    }
    for (int sum = 0; sum <= 12; sum++)
        printf("%d ", best[sum]);
    printf("\n");
    return 0;
}"""

VLA_INIT = r"""#include <stdio.h>

long climb(int n)
{
    long count[n + 1] = {0};
    count[0] = 1;
    for (int step = 1; step <= n; step++) {
        count[step] = count[step - 1];
        if (step >= 2)
            count[step] += count[step - 2];
    }
    return count[n];
}

int main(void)
{
    printf("%ld\n", climb(10));
    return 0;
}"""

ROWS_NULL = r"""#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void)
{
    const char *one = "SPRING", *two = "STRIP";
    int rows = strlen(one) + 1, cols = strlen(two) + 1;
    int **grid = calloc(rows, sizeof *grid);
    printf("rows %d, cols %d\n", rows, cols);
    for (int row = 0; row < rows; row++)
        grid[row][0] = 0;
    printf("first column cleared\n");
    free(grid);
    return 0;
}"""

FIX_MEMO = r"""#include <stdio.h>

long table[50];
long calls = 0;

long fib(int n)
{
    calls++;
    if (n < 2)
        return n;
    if (table[n] != 0)
        return table[n];
    return fib(n - 1) + fib(n - 2);
}

int main(void)
{
    printf("%ld\n", fib(24));
    printf("%ld calls\n", calls);
    return 0;
}"""

FIX_KNAP = r"""#include <stdio.h>

int main(void)
{
    int kg[] = {5, 11, 3};
    int worth[] = {8, 17, 4};
    int best[14] = {0};
    for (int item = 0; item < 3; item++)
        for (int room = kg[item]; room <= 13; room++)
            if (best[room - kg[item]] + worth[item] > best[room])
                best[room] = best[room - kg[item]] + worth[item];
    for (int room = 0; room <= 13; room++)
        printf("%d ", best[room]);
    printf("\n");
    return 0;
}"""


def harness(funcs: str, body: str) -> str:
    return ("#include <stdio.h>\n\n" + (funcs.strip("\n") + "\n\n" if funcs else "") + "{a}\n\nint main(void) {\n"
            + ind(body) + "    return 0;\n}\n")


ITEMS = [
    # ---- mcq ------------------------------------------------------------------------
    dict(id="r15.fib-calls", see="r15.overlap", t="mcq",
         q="<code>fib(n)</code> returns n when n &lt; 2 and <code>fib(n - 1) + fib(n - 2)</code> otherwise, with no table. "
           "How many calls of <code>fib</code> does <code>fib(10)</code> make, counting the first?",
         opts=["177", "89", "55", "11"], a=0,
         proof=dict(code=prog(KIT, 'slow_fib(10);\nprintf("%ld\\n", visits);'), stdout="177")),
    dict(id="r15.greedy-coins", see="r15.coins", t="mcq",
         q="Coins of value 1, 13, 14 and 20, as many of each as you like, must make 27. What is the fewest coins, and how many "
           "does the greedy rule use (always take the largest coin that still fits)?",
         opts=["Fewest 2, greedy 8", "Fewest 3, greedy 8", "Fewest 2, greedy 2", "Fewest 8, greedy 2"], a=0,
         proof=dict(code=prog(KIT, 'int coin[] = {1, 13, 14, 20};\nprintf("%d %d\\n", fewest_of(coin, 4, 27), greedy_of(coin, 4, 27));'),
                    stdout="2 8")),
    dict(id="r15.lcs-len", see="r15.lcs", t="mcq",
         q="A subsequence keeps letters in order but may skip some. What is the length of the longest common subsequence "
           "of <code>PLANET</code> and <code>LATENT</code>?",
         opts=["4", "3", "5", "2"], a=0,
         proof=dict(code=prog(KIT, 'printf("%d\\n", common("PLANET", "LATENT"));'), stdout="4")),
    dict(id="r15.loop-order", see="r15.table", t="mcq",
         q="A table <code>ways</code> of 11 cells starts all 0, with <code>ways[0] = 1</code> and <code>ways[1] = 1</code>. "
           "Which loop fills it so that <code>ways[10]</code> is the number of ways to climb 10 stairs one or two at a time?",
         opts=["`for (int i = 2; i <= 10; i++) ways[i] = ways[i - 1] + ways[i - 2];`",
               "`for (int i = 10; i >= 2; i--) ways[i] = ways[i - 1] + ways[i - 2];`",
               "`for (int i = 2; i < 10; i++) ways[i] = ways[i - 1] + ways[i - 2];`",
               "`for (int i = 2; i <= 10; i++) ways[i] = ways[i - 1] * ways[i - 2];`"], a=0,
         proof=dict(code=prog("", "long up[11] = {1, 1}, down[11] = {1, 1}, short_run[11] = {1, 1}, mult[11] = {1, 1};\n"
                                  "for (int step = 2; step <= 10; step++)\n    up[step] = up[step - 1] + up[step - 2];\n"
                                  "for (int step = 10; step >= 2; step--)\n    down[step] = down[step - 1] + down[step - 2];\n"
                                  "for (int step = 2; step < 10; step++)\n    short_run[step] = short_run[step - 1] + short_run[step - 2];\n"
                                  "for (int step = 2; step <= 10; step++)\n    mult[step] = mult[step - 1] * mult[step - 2];\n"
                                  'printf("%ld %ld %ld %ld\\n", up[10], down[10], short_run[10], mult[10]);'),
                    stdout="89 0 0 1")),

    # ---- multi ----------------------------------------------------------------------
    dict(id="r15.dp-claims", see="r15.memo", t="multi",
         q="Which statements are true? Choose all that apply.",
         opts=["With a memo table, <code>fib(30)</code> makes fewer than 100 calls",
               "Without one, <code>fib(30)</code> makes more than a million calls",
               "Merge sort is dynamic programming, because it splits a problem into smaller ones",
               "Taking the largest coin that fits, again and again, always gives the fewest coins",
               "Filling Fibonacci bottom up needs only the last two values, not a whole table"],
         a=[0, 1, 4],
         proofs=[
             dict(code=prog(KIT, 'kept_fib(30);\nprintf("%ld\\n", visits);'), stdout="59"),
             dict(code=prog(KIT, 'slow_fib(30);\nprintf("%ld\\n", visits);'), stdout="2692537"),
             dict(code=prog(r"""
int solved[16][16];

void split(int from, int to) {
    solved[from][to]++;
    if (to - from < 2)
        return;
    int cut = (from + to) / 2;
    split(from, cut);
    split(cut, to);
}
""", "split(0, 13);\nint most = 0;\nfor (int lo = 0; lo < 16; lo++)\n    for (int hi = 0; hi < 16; hi++)\n"
     "        if (solved[lo][hi] > most)\n            most = solved[lo][hi];\nprintf(\"%d\\n\", most);"), stdout="1"),
             dict(code=prog(KIT, 'int coin[] = {1, 15, 25};\nprintf("%d %d\\n", greedy_of(coin, 3, 30), fewest_of(coin, 3, 30));'),
                  stdout="6 2"),
             dict(code=prog("", "long older = 0, newer = 1;\nfor (int step = 2; step <= 40; step++) {\n    long next = older + newer;\n"
                                "    older = newer;\n    newer = next;\n}\nprintf(\"%ld\\n\", newer);"), stdout="102334155"),
         ]),
    dict(id="r15.knap-claims", see="r15.knap", t="multi",
         q="0/1 knapsack: each item is packed whole or left out, at most once. Four items weigh 52, 31, 43 and 21 kg and are worth "
           "11, 6, 8 and 2; the bag holds 74 kg. Which statements are true? Choose all that apply.",
         opts=["The best total worth is 14",
               "Packing the item with the best worth per kg first, then the next best that fits, gives the best total",
               "If the one-array version runs its capacity loop upward, it can pack one item twice",
               "The two-dimensional table has (4 + 1) × (74 + 1) cells, and each is filled in O(1)"],
         a=[0, 2, 3],
         proofs=[
             dict(code=prog(KIT, 'int kg[] = {52, 31, 43, 21}, worth[] = {11, 6, 8, 2};\nprintf("%d\\n", knap(kg, worth, 4, 74));'),
                  stdout="14"),
             dict(code=prog(KIT, "int kg[] = {52, 31, 43, 21}, worth[] = {11, 6, 8, 2};\nint room = 74, got = 0;\n"
                                 "for (int item = 0; item < 4; item++)\n    if (kg[item] <= room) {\n"
                                 "        room -= kg[item];\n        got += worth[item];\n    }\n"
                                 'printf("%d %d\\n", got, knap(kg, worth, 4, 74));'), stdout="13 14"),
             dict(code=prog("", "int best[75] = {0};\nfor (int room = 31; room <= 74; room++)\n"
                                "    if (best[room - 31] + 6 > best[room])\n        best[room] = best[room - 31] + 6;\n"
                                'printf("%d\\n", best[74]);'), stdout="12"),
             dict(code=prog("", "int kg[] = {52, 31, 43, 21}, worth[] = {11, 6, 8, 2};\nint grid[5][75], filled = 0;\n"
                                "for (int item = 0; item <= 4; item++)\n    for (int room = 0; room <= 74; room++) {\n"
                                "        filled++;\n        if (item == 0)\n            grid[item][room] = 0;\n"
                                "        else {\n            grid[item][room] = grid[item - 1][room];\n"
                                "            int lighter = room - kg[item - 1];\n"
                                "            if (lighter >= 0 && grid[item - 1][lighter] + worth[item - 1] > grid[item][room])\n"
                                "                grid[item][room] = grid[item - 1][lighter] + worth[item - 1];\n        }\n    }\n"
                                'printf("%d %d\\n", filled, grid[4][74]);'), stdout="375 14"),
         ]),
    dict(id="r15.lcs-claims", see="r15.lcs", t="multi",
         q="LCS(x, y) is the length of the longest common subsequence of the strings x and y. Which statements are true? "
           "Choose all that apply.",
         opts=["LCS of any string and the empty string is 0",
               "LCS(x, y) is never more than the length of the shorter string",
               "If x and y end in the same letter, LCS(x, y) is 1 + the LCS of x and y with that letter removed from both",
               "The letters of a common subsequence must sit next to each other in both strings",
               "LCS of a string with itself is shorter than the string when a letter repeats"],
         a=[0, 1, 2],
         proofs=[
             dict(code=prog(KIT, 'printf("%d %d\\n", common("HARBOUR", ""), common("", "QUAY"));'), stdout="0 0"),
             dict(code=prog(KIT, 'printf("%d %d %d\\n", common("CAB", "ABACUS"), common("TRIM", "MITRE"), common("OX", "BOXER"));'),
                  stdout="2 2 2"),
             dict(code=prog(KIT, 'printf("%d %d\\n", common("GARDEN", "WARDEN"), common("GARDE", "WARDE") + 1);'), stdout="5 5"),
             dict(code=prog(KIT, 'printf("%d\\n", common("CRANE", "CARBON"));'), stdout="3"),
             dict(code=prog(KIT, 'printf("%d %d\\n", common("BANANA", "BANANA"), (int)strlen("BANANA"));'), stdout="6 6"),
         ]),

    # ---- out ------------------------------------------------------------------------
    dict(id="r15.memo-trace", see="r15.memo", t="out",
         q="<code>seen</code> is a global array, so it starts all 0 and keeps its values between the three calls. "
           "What does this print?",
         code=MEMO_TRACE, a="6 stairs: 13 ways, 11 calls\n11 stairs: 144 ways, 11 calls\n13 stairs: 377 ways, 5 calls"),
    dict(id="r15.coin-table", see="r15.coins", t="out",
         q="<code>best[sum]</code> starts as <code>sum</code> ones and is improved with a 6 or a 10. What does this print?",
         code=COIN_TABLE, a="0 1 2 3 4 5 1 2 3 4 1 2 2"),
    dict(id="r15.vla-init", see="r15.table", t="out", code=VLA_INIT, a="", fails="compile",
         line=ln(VLA_INIT, "long count[n + 1] = {0};")),
    dict(id="r15.rows-null", see="r15.lcs", t="out", code=ROWS_NULL, a="rows 7, cols 6\n", fails="runtime",
         line=ln(ROWS_NULL, "grid[row][0] = 0;")),

    # ---- fixline --------------------------------------------------------------------
    dict(id="r15.fix-memo-store", see="r15.memo", t="fixline",
         q="<code>fib</code> is meant to remember each answer, so <code>fib(24)</code> takes 47 calls. It prints the right "
           "number after 150,049 calls. One line is wrong.",
         code=FIX_MEMO, bad=ln(FIX_MEMO, "return fib(n - 1) + fib(n - 2);"), fix="return table[n] = fib(n - 1) + fib(n - 2);",
         alt=["return (table[n] = fib(n - 1) + fib(n - 2));"],
         expect="46368\n47 calls", broken=dict(stdout="46368\n150049 calls")),
    dict(id="r15.fix-knap-loop", see="r15.knap", t="fixline",
         q="0/1 knapsack in one array: items of 5, 11 and 3 kg worth 8, 17 and 4, each packed at most once. "
           "<code>best[room]</code> should be the best worth for a bag of <code>room</code> kg, and the program should print "
           "<code>0 0 0 4 4 8 8 8 12 12 12 17 17 17</code>. It packs some items twice. One line is wrong.",
         code=FIX_KNAP, bad=ln(FIX_KNAP, "for (int room = kg[item]; room <= 13; room++)"),
         fix="for (int room = 13; room >= kg[item]; room--)",
         expect="0 0 0 4 4 8 8 8 12 12 12 17 17 17", broken=dict(stdout="0 0 0 4 4 8 8 8 12 12 16 17 17 20")),

    # ---- code -----------------------------------------------------------------------
    dict(id="r15.code-ways", see="r15.table", t="code",
         q="Write <code>int ways(int n)</code>: the number of ways to climb <code>n</code> stairs taking 1, 2 or 3 at a time, "
           "where order counts. There is one way to climb 0 stairs. Work bottom up; <code>n</code> is at most 30.",
         a="int ways(int n)\n{\n    int count[31];\n    count[0] = 1;\n    for (int step = 1; step <= n; step++) {\n"
           "        count[step] = count[step - 1];\n        if (step >= 2)\n            count[step] += count[step - 2];\n"
           "        if (step >= 3)\n            count[step] += count[step - 3];\n    }\n    return count[n];\n}",
         test=harness("", r"""for (int stairs = 0; stairs <= 30; stairs += 5)
    printf("[%d]", ways(stairs));
printf("\n%d %d %d\n", ways(1), ways(2), ways(3));"""),
         expect="[1][13][274][5768][121415][2555757][53798080]\n1 2 4"),
    dict(id="r15.code-fewest-coins", see="r15.coins", t="code",
         q="Write <code>int fewest_coins(const int coin[], int kinds, int amount)</code>: the fewest coins that make "
           "<code>amount</code> exactly, with as many of each of the <code>kinds</code> values as needed, or −1 if no mix "
           "makes it. <code>amount</code> is at most 1000. Make 0 with 0 coins.",
         a="int fewest_coins(const int coin[], int kinds, int amount)\n{\n    int best[1001];\n    best[0] = 0;\n"
           "    for (int sum = 1; sum <= amount; sum++) {\n        best[sum] = -1;\n        for (int pick = 0; pick < kinds; pick++) {\n"
           "            int rest = sum - coin[pick];\n"
           "            if (rest >= 0 && best[rest] != -1 && (best[sum] == -1 || best[rest] + 1 < best[sum]))\n"
           "                best[sum] = best[rest] + 1;\n        }\n    }\n    return best[amount];\n}",
         test=harness("", r"""int odd[] = {16, 11, 1, 9};
int even[] = {4, 10};
int big[] = {7, 25, 40};
printf("%d %d %d\n", fewest_coins(odd, 4, 20), fewest_coins(odd, 4, 29), fewest_coins(odd, 4, 0));
printf("%d %d %d\n", fewest_coins(even, 2, 22), fewest_coins(even, 2, 9), fewest_coins(big, 3, 79));"""),
         expect="2 3 0\n4 -1 4"),
    dict(id="r15.code-lcs", see="r15.lcs", t="code",
         q="Write <code>int lcs(const char *one, const char *two)</code>: the length of the longest common subsequence of the "
           "two strings, each at most 30 characters. <code>&lt;string.h&gt;</code> is included.",
         a="int lcs(const char *one, const char *two)\n{\n    int len1 = strlen(one), len2 = strlen(two);\n    int grid[31][31];\n"
           "    for (int row = 0; row <= len1; row++)\n        for (int col = 0; col <= len2; col++) {\n"
           "            if (row == 0 || col == 0)\n                grid[row][col] = 0;\n"
           "            else if (one[row - 1] == two[col - 1])\n                grid[row][col] = grid[row - 1][col - 1] + 1;\n"
           "            else if (grid[row - 1][col] > grid[row][col - 1])\n                grid[row][col] = grid[row - 1][col];\n"
           "            else\n                grid[row][col] = grid[row][col - 1];\n        }\n    return grid[len1][len2];\n}",
         test=harness("#include <string.h>", r"""printf("%d %d %d\n", lcs("PLANET", "LATENT"), lcs("ORBIT", "ORBIT"), lcs("WOLF", ""));
printf("%d %d %d\n", lcs("ACCRUE", "CURE"), lcs("XYZ", "ZYX"), lcs("MISSISSIPPI", "SIPS"));"""),
         expect="4 5 0\n3 1 3"),
]
