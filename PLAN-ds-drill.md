# DS drill — CSD102 Data Structures — plan

Written 2026-12-13, against `build/build_drill.py` (the `COURSES` table: `c`, `java`,
`linux`), `build/drill/shell.html` (1,689 lines), `build/drill/mocks.py` and
`c-drill.html` (2,719,159 bytes, built 2026-12-12 23:53).

Method: read the CSD1002 course outline (`academics/Boli laga bc/Monsoon 2026
PDFs/CSD1002_Monsoon2026.pdf`); unzipped `~/Downloads/CSD102.zip` (120 entries; the
`CSD102 (1).zip` beside it has the same sha256) into the session scratchpad and
listed it; ran `pdftotext` on the 16 lecture PDFs (25–79 pages each) and counted
topic words in them and in the three end-semester practice papers and five quiz papers;
read the first two pages of `Practice_Set_1.pdf` and of the Quiz 1 practice paper for
their shape; read the docstrings of `content.py`, `build_drill.py` and
`drill_linux.py`; ran `c-drill.html` in Playwright under a light and a dark OS (below).
I did not read any lecture end to end, and I did not run the page's `mocks.py` or the
shell's item renderer on a new item kind. **Nothing below is implemented — this is
the plan.**

**Status 2026-12-25 (W23, choose-all cards and paper covers):** 14 choose-all cards reworked, so "tick three" no longer wins, and the mock covers name their real rounds. Still 297 cards, no id changed. See W23.

**Status 2026-12-25 (W22, exam gaps): 15 rounds, 297 cards.** Four ideas teach what `CSD102/digest/gaps.md` lists as asked by the practice end-semester papers and shown on no slide: `r04.josephus` (G7), `r06.pre-loop` (G1), `r06.post-loop` (G2, with in-order) and `r09.find` (G14), with 12 cards. Each sits at the end of its round, so no idea number, card id or saved place moved. The mocks do not ask the new cards.

**Status 2026-12-14 (teach everything):** all 1,671 lesson code lines have a reading, every round opens with a "C you will see" strip linked to the C drill, and a cold review fixed five false lesson claims; `--content` and `--page` pass. See `PLAN-teach-everything.md`.

**Status 2026-12-14 (audit fixes):** `AUDIT-c-ds-drills.md` A1, A4 and A9 fixed. `r12.hash-basics` option 4 now reads "can be negative": `-18 % 6` is 0, so the old "is negative" was false. The r12 lesson and the card's explanation are corrected to match. `r14.sort-facts` option 4 says "swaps", and the proof counter is now `swaps`. `index.html` is rebuilt to 285 cards. No card id, answer set or count changed.

**Status 2026-12-14, 02:20 (W4): 15 rounds, 285 cards, the mocks ask r13 to r15, AVL deletion drilled.** r13 gained the lesson idea `r13.delete` (section 7; heights and cost are now 8 and 9) and four cards: `r13.del-flat`, `r13.del-claims`, `r13.del-trace`, `r13.code-chop-min`. Each mock swaps three cards for one each from r13, r14 and r15, of the same shape and marks, so M1 stays 19 questions, 30 marks, 60 min and M2 35 questions, 45 marks, 120 min; the 54 cards are still asked once. M1 swapped `r07.erase-effects`, `r05.cq-trace`, `r02.sum-cells` for `r13.del-claims`, `r14.sort-passes`, `r15.code-ways`; M2 swapped `r12.true-stmt`, `r10.bubble-trace`, `r11.fix-cutoff` for `r13.del-flat`, `r14.heap-facts`, `r15.fix-memo-store`. No shipped card id changed. `ds-drill.html` is 285 cards: 62 choose one, 42 choose all, 77 output or error (18 compile, 24 run-time), 44 fix one line, 60 write the code. **Not done after W4:** `site/ds-drill.html` and `index.html` still show the old counts until a rebuild and deploy, which need a yes; a sitting in progress loses the saved answers of the six swapped questions; nothing is committed. The W1 status follows unchanged.

**Status 2026-12-14, 01:20 (W1): 15 rounds, Gate 2 passed again.** W1 appended r13 (AVL trees), r14 (heaps, heap sort, priority queues) and r15 (dynamic programming), 50 cards, taught from the textbook because no lecture on disk covers them (see W1 result). `ds-drill.html` is now 1,415,526 bytes, sha256 `9a0e0d68…`: 15 rounds and 281 cards, 61 choose one, 41 choose all, 76 output or error (18 compile, 24 run-time), 44 fix one line, 59 write the code. The mocks still ask only r01 to r12. **Not done after W1:** `site/ds-drill.html` is the old page until a rebuild and deploy, which need a yes; AVL deletion is not drilled (W4 added it); nothing is committed. The W20 status follows unchanged.

**Status 2026-12-13, 19:35 (W20): built, Gate 2 passed.** `ds-drill.html` (1,278,128 bytes at W19's runs; rebuilt 18:57 to 1,279,565 bytes, sha256 `fce825ed…`, after W20's link fix) holds 12 rounds (Lec 4 to 17) and 231 cards: 49 choose one, 32 choose all, 64 output or error (15 compile, 21 run-time), 38 fix one line, 48 write the code. M1 (19 questions, 30 marks, 60 min) and M2 (35 questions, 45 marks, 120 min) are built from 54 of those cards, none asked twice. The README section, the `md/STATE-projects.md` row and the index card are in, and every number they print matches the build. Passing: `sched.test.js`, `guard.test.js`, `test_drill_ds.py`, `verify_drill.py --course ds --content`, `--mocks`, `--ideas`, `--cc`, `--page`, and `--course c --page`; 0 console errors on both pages over 1,376 views; no sideways overflow and no self-scrolling box. **Not done:** `c-drill.html` was not rebuilt, so it lacks the 3 inert CSS lines that `shell.html` now holds (see W20 result). No r13: no Lec 16, no AVL, heap sort or dynamic-programming slide has arrived. W15 to W18 left no result in this file. Nothing is committed.

**Your goal (stated 2026-12-13):** take CSD102 from January (end-semester in May), with
complete CSD101 knowledge and at least half of CSD102 behind you. "Half" is rounds
r01–r07 (Lec 4–11, outline weeks 2–7, through binary search trees): that is Batch 1 to
Batch 3 below. r08–r12 follow, and each is useful while the lecture is still ahead.

> For agentic workers: execute with `superpowers:executing-plans` or
> `superpowers:subagent-driven-development`, step by step. Do not commit — commits
> happen only when asked.

**Goal:** a drill that teaches CSD102's lectures 1–17 in rounds, drills them on the
exam's own question shapes, and checks every answer by compiling and running C.

**The C page is in dark mode when the OS asks for it, and not otherwise.**
Checked 2026-12-13 with a fresh profile: OS dark gives `rgb(0, 0, 0)`; OS light gives
`rgb(247, 240, 214)`; OS light plus *Dark* picked gives `rgb(0, 0, 0)` and
`data-theme="dark"`; 0 page errors. The switch defaults to *System*, and your OS reads
`prefer-dark`, so a fresh browser opens dark.

---

## Phase 0 — shape

| Question | Answer |
|---|---|
| **Who opens it, and when?** | You, daily, up to CSD102's end-semester. The date is not on disk: D5. |
| **The one thing it must never get wrong** | **A card's schedule**, as in the C drill. And **never mark a wrong answer right**: every output, compile-error and run-time-error answer comes from gcc and clang, and a code check says what it ran, never "correct". |
| **Honest confidence of its central number** | A mock score is a self-test on cards you wrote, not a prediction of the exam. The page says so, as the C drill's mock sheet does. The exam's own marking (1.5 marks, all boxes exact, no part marks) is copied into the mock, so a mock mark is comparable in shape. |
| **When its data source dies** | There is no source at run time. The page is one file. |

---

## Part A — findings, ranked

### A1 · DESIGN RISK (high): the slides and the exam disagree with the outline

The outline lists AVL trees (week 8), heap sort and priority queues (week 13), and
divide and conquer, greedy and dynamic programming as strategies. The 16 lectures on
disk are Lec 1–15 and Lec 17; **there is no Lec 16.** "AVL" appears once in
Lec 11 (a line saying AVL and Red-Black trees exist), once in Lec 17, and in 0 of the 8
papers. "Heap" is in 4 of the 8 papers but 1–2 times each. "Dynamic programming" is in
0 lectures. What the papers test, by word count over the three end-semester sets:
Dijkstra 7+2+2, Kruskal 1+7+8, Prim 2+2+1, hashing 1+3+0, merge sort in the three Quiz 3
papers 12+7+7.
**Fix:** build the rounds the lectures and papers carry (r01–r12). Leave AVL, heap sort
and dynamic programming out and say so on the page's Today screen, in a line that names
the outline and the evidence. If a Lec 16 turns up, it becomes r13 (B6). This is the
smallest fix because a round with no lecture is guessed content, and the drill's
rule is that every answer is proven.

### A2 · MODEL GAP (high): the exam's question shapes are not the C drill's

`Practice_Set_1.pdf` has 27 questions in five sections: A one-correct MCQ (1 mark);
B **multi-correct** MCQ, all crossed boxes exact (1.5); C **find the one wrong line and
write it corrected** (2); D exact output, or `COMPILE ERROR` plus the line, or
`RUNTIME ERROR` plus the line plus the output before the crash (2); E fill blanks in
code (1 per blank). The C drill has `mcq` (one answer), `out` and `code` (`content.py`
docstring). A drill that asks only those trains the wrong skill for B, C and the error
outcomes of D.
**Fix:** three new item kinds (B2), each proven by running: `multi` (B), `fixline` (C),
and an `out` answer of the form `COMPILE ERROR <line>` or `RUNTIME ERROR <line>
<output>`. The C drill's `proof` already has `error` and `ub` for compile and run-time
failures, so the proof side exists; the page side does not (unconfirmed: I did not
open the renderer for `multi`).

### A3 · DESIGN RISK (high): course material must not reach a public repo

`Agents.md` and the linux plan's A8 set the rule: nothing personal in a public repo.
The slides, the quiz keys and the practice papers are the lecturer's. `c-drill.html`
ships from `talon270/cs`. Copying a snippet or a question from them into the page
publishes them.
**Fix:** the sources stay in `academics/CS/CSD102/` outside the build, and `.gitignore`
names that folder. Every item is authored fresh, on the same idea and shape, with its
own code. `verify_drill.py --course ds` refuses a card whose code matches a line of the
extracted lecture text of three or more tokens that is not a keyword (a shingle check;
B3). Which repo is public is not on disk: D6.

### A4 · INCONSISTENCY (medium): a second page means a second schedule and a second streak

A card in `ds-drill.html` and a card in `c-drill.html` that teach one idea (a
singly-linked insert after `malloc`) have two histories. `STATE-projects.md` shows Java
and Linux already work this way, so the cost is known: separate streaks, one index card
each.
**Fix:** accept it, and link across: each DS round's lesson links to the C round that
teaches its C (DS r02–r04 to the C drill's r08, r12 and r13; DS r11 to its r11 recursion; DS r12 to its r09 arrays), as an
anchor to `c-drill.html#idea=…` that opens the idea sheet. The link is a plain `<a>`
and writes nothing.

### A5 · DESIGN RISK (medium): another plan is mid-flight in the same files

`PLAN-c-drill-exam.md` has B7 open (README, vacation plan, Gate 2); `PLAN-linux-drill.md`
has W6 open. Both edit `shell.html` and `build_drill.py`, and 12 of the 14 modified
files in `git status` are theirs, uncommitted.
**Fix:** B1 to B3 of this plan edit `shell.html` only to add the three item kinds. Do
that in a scratch copy of `build/` and merge after B7 ships, so a failed merge costs a
copy, not the C drill. Backup first, as always (`tar` of `build/drill/` and the page).

### A6 · COSMETIC (low): the outline calls it CSD1002, the papers call it CSD2001

Outline: `CSD1002`. Papers and quiz keys: `CSD2001`. `Boli laga bc` already stores the
cross-list as `CSD102/CSD1002`. The page's banner is **DS DRILL** and its course line is
"CSD102 / CSD1002 / CSD2001"; a card never carries a code.

---

## Decisions at Gate 1 — defaults chosen, override any

| # | Decision | Default | Why, in numbers |
|---|---|---|---|
| D1 | Where the rounds live | **New page `ds-drill.html`**, a fourth `COURSES` entry (`key="studyTools.dsdrill.v1"`) | `c-drill.html` is 2.7 MB and its `--page` run takes 889 s. Twelve more rounds in it would add ~85 more cards to the one thing it must never get wrong (the saved schedule) and a schema bump. A new page leaves `c-drill.html`'s storage byte-identical (asserted in B3) and reuses the shell, `sched.js`, xcc and `mocks.py` unchanged. Java and Linux were built this way. |
| D2 | Rounds | r01–r12 below | One round per lecture, with the two tree lectures and the two sort lectures split by what the papers test. |
| D3 | Question mix | Per round about 6 `mcq`/`multi`, 5 `out` (3 of them compile or crash), 3 `fixline`, 4 `code`/blanks | Follows the shape of the papers' five sections. About 18 cards a round, about 215 in all. The C drill has 281 in 14 rounds. |
| D4 | Mock papers | M1 (60 min, 30 marks, Quiz shape) and M2 (120 min, 45 marks, End-sem shape, a code bank) | Same engine as the C drill's M1 and M2; marked the way the papers mark. |
| D5 | Deadline | **Course from January, end-semester May (stated 2026-12-13). Build in lecture order, so each round is ready before its lecture** | Replaces the exam-weight order; the exam-weight order served a deadline that is now 5 months out. |
| D6 | Public or private repo | Treat `talon270/cs` as public until you say it is not | A3. |
| D7 | Look of the DS page | **Built 2026-12-13 (W13).** Blush cream `#f9e9e4` paper with plum `#8a2f7a`; Monolith dark with lilac `#c9a0dc` for accent and hard shadow. White panels, 3 px black borders and hard shadows as the C drill. Plum text on white reads 7.59:1; plum on paper 6.43:1; plum on `--accent-soft` `#f2d9ef` 5.76:1; ink on paper 16.01:1; muted `#4a3d3d` on paper 8.79:1. Dark: black on lilac 9.55:1; lilac on panel `#0e1218` 8.53:1; lilac on `--accent-soft` `#2a1f33` 7.11:1; muted on black 7.24:1. All pass 4.5:1. C is yellow cream with blue, Java blue-grey with rust, Linux mint with teal; plum on blush is free. Files: `build/drill-ds/palette-ds.css`, `palette-ds-dark.css`. | `memory.md`: one pick, a lead. Say so if you want a new look instead. **Replaced 2026-12-25 (W21)** by the C drill's Docket look: your words were "make all csd101 and 102 related files in this new theme". |

## Rounds — D2

Order of build is lecture order, so a round is ready before its lecture (D5). The goal's "half" is r01–r07.

| Round | Lecture | Teaches |
|---|---|---|
| r01 | 4 | Time complexity: counting steps, big-O, best/worst case, loops and recursion |
| r02 | 5 | Singly linked list: node, head, traversal, memory picture |
| r03 | 6 | Singly list operations: insert at head/tail/position, delete, reverse, cycle check |
| r04 | 7 | Circular and doubly linked lists |
| r05 | 8 | Stack and queue: array and list forms, overflow, circular queue |
| r06 | 9–10 | Trees, binary trees, the four traversals, height, counts |
| r07 | 11 | Binary search trees: insert, search, delete, the skewed case |
| r08 | 12 | Graphs: matrix and list, BFS, DFS |
| r09 | 13 | Greedy: Kruskal, Prim, Dijkstra, with the trace table the papers ask for |
| r10 | 14 | Sorting basics: bubble, selection, insertion, stability, cost |
| r11 | 15 | Merge sort, quick sort, partition, the recurrence |
| r12 | 17 | Hashing: hash functions, chaining, open addressing, load factor |
| r13 | outline wk 8, no lecture | AVL trees: balance factor, the four rotation cases, insert, the height bound (added 2026-12-14, W1) |
| r14 | outline wk 13, no lecture | Heaps from index 0, sift up and down, bottom-up build, heap sort, priority queues (W1) |
| r15 | outline, no lecture | Dynamic programming: memo, table, fewest coins, LCS, 0/1 knapsack (W1) |

Lec 1–3 (overview, ADTs, C revision) carry no round: they are the C drill. Lec 3's
pointer and `malloc` content is the prerequisite the outline names, so r02's lesson
opens with a line and a link to r08 and r13.

---

## Global constraints

- One HTML file. Opens from `file://`. 0 network requests. Fonts as `data:` URIs.
- `localStorage` under `studyTools.dsdrill.v1`; `v` is an integer; unknown keys survive.
- Item ids are `dNN.slug`, never renamed after shipping (`build_drill.py` refuses
  the rest).
- No `alert()` or `confirm()`. No emoji. Both themes: Light, Dark, System. Dark is
  Monolith, as the C drill (`palette-c-dark.css`), unless D7 says otherwise.
- Every `out`, `fixline` and `multi` answer is run under gcc and clang and must agree.
- Python 3, `.venv` not needed (stdlib only); node for `sched.test.js` and `cc.test.js`.

---

## Part B — the build

### File map

| File | Change |
|---|---|
| `build/build_drill.py` | add `"ds"` to `COURSES`; accept `--course ds`; load the three new kinds |
| `build/drill/shell.html` | render `multi`, `fixline`, error-outcome `out`; keep every existing path |
| `build/drill-ds/content.py` | done 2026-12-13: `ROUNDS`, 12 rounds, loads `rounds/rNN.py` |
| `build/drill-ds/learn/dNN.html`, `why/dNN.html` | new: lessons and explanations |
| `build/drill-ds/mocks.py` | new: M1 and M2 over the DS cards |
| `build/drill/palette-ds.css`, `palette-ds-dark.css` | new: cream skeleton, one accent (D7) |
| `build/drill_ds.py` | new, like `drill_linux.py`: content proof for ds (gcc and clang agree; `multi`, `fixline`, error outcomes; the A3 shingle check). `verify_drill.py` is C-hardcoded in about 40 places (`B.content("c")`), so it only dispatches `--course ds` to this module |
| `build/drill-ds/rounds/rNN.py` | new: one `ITEMS` list per round, so parallel sessions never edit one file |
| `build/build_index.py`, `README.md`, `md/STATE-projects.md` | index card; docs |
| `.gitignore` | `/academics/CS/CSD102/` |

### Item schema — what is new

**Settled by B1 on 2026-12-13, as built and run; it replaces the draft that stood here.**
Two changes from the draft: an error outcome is two fields, not a string to parse, and a
`fixline` needs no `test`, because the fixed program is the shown program with one line
swapped. The build refuses `multi`, `fixline` and `fails` in any course but `ds`.

```
t = "multi"    q; code (optional, shown above the options); opts: 4 or 5 distinct options;
               a: list of right indices, 1 or more, distinct;
               proofs: one per option, in the C drill's proof format (stdout, error, ub,
                       warns). A right option's proof is a stdout proof.
               Marked right only when the boxes ticked are exactly a. No part marks.
t = "fixline"  code: a whole program (it has main), so its line numbers are the ones shown;
               bad: the wrong line's number (a non-blank line); fix: the line corrected;
               alt: other accepted lines (optional); expect: the fixed program's output;
               broken: what the program does as shown, one C-format proof run on code
                       (stdout that differs from expect, error, or ub).
               Right when the line picked is bad and the typed line equals fix or an alt
               token by token (spacing never counts). Right line, other text: the card
               says so and offers "Mine does the same", as an output card offers
               "spacing only". Wrong line: a miss, no override.
t = "out"      as before, plus on a whole program:
               fails: "compile" or "runtime" (absent: it runs and prints a);
               line: the line the error is on;
               a: "" for compile; for runtime, what prints before the crash, every line
                  ending in a newline, so a terminal shows the same.
               When any card in the page has fails, every output card asks which of the
               three happens, so a card never gives its outcome away.
```

**What the verifier must prove, per kind** (rules the B1 scratch prover ran; `drill_ds.py`
takes them over):

| Kind | Proof |
|---|---|
| `multi` | every option's proof passes `check_proof`; a right option's proof is `stdout` |
| `fixline` | the fixed program and each `alt` print `expect` under gcc, clang and gcc with sanitizers; the shown program passes its `broken` proof; a `broken` stdout that equals `expect` is refused |
| `out`, compile | gcc and clang both refuse it, and the first `error` of each is on `line` |
| `out`, runtime | gcc and clang builds both die on a signal; with stdout unbuffered (`-include` of a header whose constructor calls `setvbuf`, so no line moves) each prints `a`; gcc with sanitizers exits 86 and UBSan or ASan names `p.c:line`. UBSan names a member read through NULL before ASan sees the SEGV, so either counts |

### B1 · Spike: the three kinds, on one round — the least certain part, first

- [x] Backup: none taken. Nothing in `build/drill/` or `c-drill.html` was edited; the
  04:47 backup `c-drill-build.backup-20261213-044755.tar.gz` covers both. One slip:
  a stray `python3 build/build_drill.py --help` in the real folder rebuilt
  `c-drill.html` at 05:02. Its sha256 (`455eec5f…d51e`) equals the 04:47 backup's copy,
  so only the timestamp changed.
- [x] Copied `build/` to the scratchpad (`w1/build/`). Added `multi`, `fixline` and the
  error-outcome `out` to the scratch `shell.html` and `build_drill.py`; wrote 6 r02
  cards (two of each), a five-idea r02 lesson and its explanations.
- [x] Proved each by running, with a scratch prover (`w1/prove_b1.py`), not
  `verify_drill.py --course ds`: `drill_ds.py` is the DS verifier (File map) and is
  Batch 1's other lane. It printed `PASS: 0 failures` for the 6 cards and the lesson's
  one IN/OUT cell.
- [x] Opened the page at 1920 and 390 px, OS light and OS dark, and clicked through the
  six cards and their repeats with the real controls (`w1/click_b1.py`): `PASS: 0 failures`.

**B1 result, 2026-12-13: GO.** The renderer took all three kinds with no schedule change:
`Sched`, `record()` and the storage shape are untouched, so D1 stands.

| What was checked | Result |
|---|---|
| Marking | a full right set, a set one box short (miss), a right line with a respaced fix (right), a wrong line (miss, no override), a right line with an unproved fix (override offered; Next counts a miss), COMPILE ERROR 11, RUNTIME ERROR 11 plus `5`, `6` — each as expected at all four width and theme pairs |
| Storage | 6 cards scheduled; the log's first answers 1, 0, 1, 0, 1, 1; score 4 / 6 |
| Keys | on a `multi`, keys 1–5 toggle by on-screen position and Enter checks |
| Today | one accuracy row per kind present: Choose all that apply, Output or error, Fix one line |
| Layout | no sideways overflow, no box that scrolls on its own, every new control at least 44 px tall; 0 console errors, 0 network requests |
| C drill | __C_PAGE__ |

**Delivered:** `build/drill-ds/PATCH-shell.diff` (7 hunks) and
`build/drill-ds/PATCH-build.diff` (5 hunks), both against the real files as of
2026-12-13 05:05; `git apply --check` is clean for both. Merge them after C B7 ships (A5).
The six cards, the lesson and the two scripts are in the session scratchpad
(`/tmp/claude-1000/s/975669571307/scratchpad/w1/`), which a reboot clears; B4's r02
session rewrites them from this schema.

**Found on the way, for later steps:**

1. **BUG (high), fixed in `PATCH-build.diff`:** `assemble()` checks `CC_SELF` and
   `CC_BLIND` for every course with `cc`, and they name C-drill ids, so
   `build_drill.py --course ds` always stops with "CC_SELF or CC_BLIND names
   r11.fact-rec, which is not a code card". A DS card named `r11.fact-rec` would also
   inherit the C card's self-mark note. The patch limits both to course `c`.
2. **B2:** the DS page's header reads "C drill" and "C from zero": `shell.html` builds
   the `<h1>` and eyebrow from `lang` ("C"), and `banner` ("DS DRILL") appears only in
   the title. B2 needs a header field, or `lang` changed for ds.
3. **B5:** the mock engine (`rightPart`, `box`) knows `out`, `blank` and `code` only. A
   mock that uses `multi`, `fixline` or an error outcome needs those first.
4. **Lesson fact for B4:** gcc 16.2.1 and clang 23.1.5 both warn `-Walloc-size` on
   `malloc(sizeof(struct node *))` for a 16-byte node, and both still print the right
   numbers without a sanitizer.
5. Global constraints say item ids are `dNN.slug`; `content.py` and the build use
   `rNN.slug`. One of the two is wrong.

### B2 · Skeleton — ds-drill.html builds, runs, stores

- [ ] Add the `COURSES["ds"]` row, the palette files (copy the C light and Monolith
  dark tokens, change the paper hue and one accent, state the contrast ratio in the
  README), an empty `drill-ds/content.py` with r02 only.
- [ ] Run `python3 build/build_drill.py --course ds`; open `ds-drill.html` fresh, then
  with `c-drill.html`'s state seeded in the same origin: **`studyTools.cdrill.v1` is
  byte-identical afterwards.**

### B3 · The guards, test first

- [ ] `build/drill-ds/guard.test.js` (node): a full sitting of M1 and an opened idea
  leave `cards` and `log` byte-identical; a wrong `multi` is never marked right when one
  box differs.
- [ ] The A3 shingle check in `verify_drill.py`: a card sharing 3 non-keyword tokens in
  a row with the extracted lecture text fails the build. Seed one copied snippet and
  see it fail first.

**W6 result, 2026-12-13 (Batch 3 merge, run before C B7 shipped, on your word).** Backup
`c-drill-build.backup-20261213-061740.tar.gz` and `c-drill.backup-20261213-061740.html`.
Both patches applied clean. The C page rebuilt to the scratchpad differs from
`c-drill.html` only in the shell patch's lines (7 out, 135 in, 0 others), so its data is
byte-identical; `sched.test.js` passed; `verify_drill.py --course c --content` printed
`PASS: 0 failures`, with cc.test.js inside it at 91 of 91 match, 84 of 84 miss.
`content.py` now drops rounds with no `rounds/rNN.py` (the build still refuses a gap);
`gen_fonts.py` was re-run for 11 new characters (Θ, Ω, ∈, super- and subscripts), so the
next C rebuild embeds about 7 KB more font. `ds-drill.html`: 7 rounds, 131 cards.
`guard.test.js` passes, and fails on two seeded faults (a subset marked right; an idea
sheet that writes the log). Open, not W6's files: `drill_ds.py` reads the draft schema
(`proof`, `COMPILE ERROR <n>` in `a`), not the B1 one (`proofs`, `fails`, `line`), so
`--content` prints 31 failures; `verify_drill.py` has no `SENTINELS["ds"]`, so `--page`
stops with `KeyError: 'ds'`; the header still reads "C drill" (B1 finding 2); the DS
palettes equal the C ones (D7); `.btn` is 43 px with no hit slop (shell-wide); a numbered
code block shows an empty last line.

**W12 result, 2026-12-13.** Backup `c-drill-build.backup-20261213-123743.tar.gz` (of `build/`) and `ds-drill.backup-*.html`. `drill_ds.py` now reads the B1 schema (`proofs`, `fails`, `line`, `alt`, `broken`; no `test`, no `COMPILE ERROR <n>` in `a`). `test_drill_ds.py` was rewritten first: 19 of 49 failed against the old module, 49 of 49 pass after. A run-time error is now a plain build that dies on a signal under gcc and clang, so signed overflow or a leak is refused. `verify_drill.py --course ds --content` prints `content: 131 items; out 35/35 (10 compile error, 11 run-time error), multi 16/16, fixline 21/21, code 28/28, mcq 31/31` and `PASS: 0 failures`; no card was changed. `SENTINELS["ds"]` added; `answer()` and the volume check know `multi`, `fixline` and error outcomes; the `r03.divide` plate step runs for `c` only. Header: `COURSES` takes an `eyebrow`, `ds` has `lang="DS"`, so the page reads "DS Drill" and "CSD102 data structures, in C"; the empty last line of a numbered block is gone (8 blocks checked, 0 empty). C, Java and Linux pages differ from before only in that `numbered` line. `--ideas`, `--see` and `--mocks` print `PASS: 0 failures`. **Open:** full `--page` stops in `cc_checks`: `FAIL cc: r01.pair-sum~flip` and `r05.eval~swap` gave "match" where a miss is right (their tests cannot see the mutant; the C drill names such cards in `CC_BLIND`), then `seed()` fails because `cc_checks` picks C card ids. Rounds files and palettes were not touched. The rounds' 16 `multi` cards still carry a duplicate `proof` list beside `proofs`; nothing reads it.

### B4 · Rounds, in batches in lecture order — one session per one to three rounds

Each session writes only `build/drill-ds/rounds/rNN.py`, `learn/rNN.html` and
`why/rNN.html` for its own rounds, so parallel sessions cannot collide.

| Batch | Rounds | Needs first |
|---|---|---|
| 1 | B1 spike (the three item kinds, in a scratch copy of `shell.html`) and `drill_ds.py` (the verifier) | nothing; Codex's papers and claims files if they have arrived |
| 2 | r01–r03, r04–r05, r06–r07: three sessions, the goal's "half" | Batch 1 done; Codex's `papers.md` (the exam's question shapes) |
| 3 | Merge the shell patch after C B7 ships; build and read `ds-drill.html`; mocks M1 | Batch 2 done; `PLAN-c-drill-exam.md` B7 shipped |
| 4 | r08–r09, r10–r11, r12: three sessions | Batch 3 done |
| 5 | M2, README, STATE row, Gate 2 | Batch 4 done |

Each round: lesson (a short lesson, then a drill; theory, not backstory, per
`memory.md`), about 18 cards with `see`, `why` and proofs; run the verifier and the page
run; read the page at 1920 and 390 px in both themes.

### B5 · Mocks, M1 and M2

- [x] `build/drill-ds/mocks.py`: M1 and M2 built from existing card ids only, marking
  as in D4. Verify the A2 marking on a seeded paper: 1.5 marks only when every box is
  exact.

**W10 and W14 result, B5, 2026-12-13.** W10 left no report in this file; what it left is read from disk. `build/drill-ds/mocks.py` (5,242 bytes) lists M1 and M2 as card ids by section. `python3 build/drill-ds/mocks.py` prints `mocks: 54 cards, none asked twice`. `guard.test.js` (13,654 bytes) sits both papers. W14 ran it on `ds-drill.html` (sha256 `ba50feb5…e04f88`, the file backed up as `ds-drill.backup-20261213-160543.html`) and it printed:

```
storage: 12 Learn tabs, 103 of 103 idea sheets opened; cards, log and studyTools.cdrill.v1 byte-identical: true
mocks m1: 22 of 22 boxes answered; scored 27 / 30, expected 27 (two choose-all boxes one box off, 0 each); boxes marked 0: 2
mocks m2: 39 of 39 boxes answered; scored 45 / 45, expected 45; boxes marked 0: 0
mocks: cards, log and studyTools.cdrill.v1 byte-identical after both sittings: true
multi: 32 of 32 cards one box off, all misses, 32 logged 0; 32 repeats with the exact set marked right
guard: all checks passed
```

So the A2 marking holds: one box off scores 0 of 1.5, an exact set scores 1.5, and a full sitting of either paper moves no card and no log entry. One departure from D4 stands, stated in `mocks.py`: the papers' fill-the-blank boxes become short code cards at 1 mark each. `verify_drill.py --course ds --mocks` printed `mocks: v1 profile and backup migrate; 5 sittings: all right 30, empty 0, an override, undo held and expired, time-up on a tick and on load; cards and log untouched` and `PASS: 0 failures`. In the full `--page` run the same check failed once with `mocks: the clock starts at '59:59 left', not 60:00`, while three other verifier runs and the guard shared the machine; a rerun alone passed. That is one failure and one pass, so the cause (a slow start under load, or a real off-by-one second) is not known.

### B6 · Docs and Gate 2

- [x] README section for the DS drill (the bolded-claims section: a multi-answer
  question is marked all-or-nothing, as the exam marks it; the outline lists three topics
  the lectures do not carry). `md/STATE-projects.md` row; index card; the status
  line of this plan. Re-read the C drill's README line that says "the course" so it
  does not claim CSD102.
- [x] AVL, heap sort and dynamic programming: r13 to r15, from the outline and the textbook, with no slide (W1, 2026-12-14; § W1 result). If a Lec 16 arrives, check r13 to r15 against it.

**W14 result, B6 and Gate 2, 2026-12-13.** Backups first: `ds-drill.backup-20261213-160543.html` and `c-drill-build.backup-20261213-160543.tar.gz` (of `build/`, 269 entries), plus `md/STATE-projects.backup-20261213-160543.md`. Docs: the README section was already in place before W14 (the DS paragraph, the mock-paper paragraph, and the bolded claims on all-or-nothing marking, the outline's three missing topics, gcc and clang proof, and the lecturer's material); W14 added the `CS/ds-drill` row to `md/STATE-projects.md` and replaced this file's status line. The index card is in `index.html` (`dsdrill`, 231 cards) and `build_index.py`. The C drill's README says "the course" only on lines 83 and 310, both under CSD101; none claims CSD102. Not done: no Lec 16 and no AVL, heap sort or dynamic-programming slide has arrived, so there is no r13.

**Gate 2 runs, as printed** (logs in the session scratchpad):

| Run | Printed | Verdict |
|---|---|---|
| `verify_drill.py --course ds --content` | `content: 231 items; out 64/64 (15 compile error, 21 run-time error), multi 32/32, fixline 38/38, code 48/48, mcq 49/49; every answer on gcc + clang; copy check against 99353 token runs of 3` then `PASS: 0 failures` | pass |
| `verify_drill.py --course c --page` | `page: 0 console errors, 0 network requests` then `PASS: 0 failures` (about 19 min) | pass |
| `verify_drill.py --course ds --page` | 3 FAIL lines before a traceback (below) | **fail** |
| `verify_drill.py --course ds --cc` | the same 13 `cc` FAIL lines, then the same traceback | **fail** |
| `guard.test.js` | see B5 | pass |
| `read_ds.py`, fresh and seeded profile (256 views, 4 widths, 4 theme states) | `views measured: 256; console errors: 0; network requests: 0` | pass |
| `read_ds.py`, layout | 0 sideways overflow, 0 self-scrolling boxes, body background right in every theme state; 512 hit-area flags (below) | **fail** |

**Failures, each with its id or file** (W14 edited none of them):

1. `--page`, `ideas`: `1920px r14 learn: 'M2End-semesterto do', hit area 280 x 46.2px: covered by nothing`. The label "r14" is C-drill text in `verify_drill.py`; the DS page has 12 rounds. The cause is the sidebar below.
2. `--page`, `mocks`: `the clock starts at '59:59 left', not 60:00` (`verify_drill.py:1907`). Passes alone with `--mocks`; see B5.
3. `--page` and `--cc`, in the page's xcc check, 13 cards graded the wrong way. Mutants graded `match` where a miss is right: `r01.pair-sum~flip`, `r05.eval~swap`, `r08.code-parts~flip`, `r09.code-pick-min~flip`, `r10.code-select-count~flip`, `r10.code-select-count~swap`, `r11.code-median~flip`, `r12.code-put-lin~flip`, `r12.code-find-lin~flip`, `r12.code-find-lin~swap`. The model answers of `r09.code-kruskal`, `r09.code-prim` and `r09.code-dijkstra` graded `mismatch` where a match is right. The first ten look like W12's open item (C names such cards in `CC_BLIND`; `SENTINELS` has no DS list); the last three are model answers the in-page compiler rejects, so a right answer is marked wrong on those cards. Not confirmed beyond that.
4. `--page` and `--cc` then stop in `cc_checks()` at `verify_drill.py:2213`, `seed()` waiting for `#ans`: `cc_checks` seeds C card ids that do not exist in the DS page. Every check after it, on the DS page, did not run.
5. Hit areas, `build/drill/shell.html` (shared with the C page): `.btn` is 43.4 px tall (under 44) with no hit slop. On ds-drill: Today's "Round 1: Time complexity", "Sit M1", "Sit M2"; Review's "Back to Today" and "Show model answer"; every Learn tab's "I've read it. Start the quiz". The C page has the same 43.4 px on its Today buttons (measured). The verifier's `CONTROLS` list leaves `.btn` out, so its own run does not see it.
6. Sidebar, `shell.html`: the `nav` is sticky at `top: 16px` and 1231 px tall (1237 on C). At 1920x1080 and 1366x768 its last items (Hashing, M1, M2, the System / Light / Dark switch, Back up, Restore, Export CSV, Reset) lie below the screen until the page is scrolled to its end; a Playwright click on `[data-view="r12"]` from the top of an r03 page timed out with "element is outside of the viewport". Already listed in `STATE-projects.md` as "a sidebar taller than the screen". It reaches the theme switch.

**Not a defect, found while measuring:** the Check button of an output card is `disabled` until one of the three outcomes is picked, so a hit test lands on its `div.row`. That is the intended state.

**Gate 2 boxes W14 did not run:** `sched.test.js`, `cc.test.js`, `--course c --content`, the check that every number the page prints about itself matches the build (`--page` printed `231 cards carry a see` before it stopped), and the grep for three distinctive lecture snippets. The text below ticks only what ran and passed.

**W19 result, Gate 2 re-run, 2026-12-13, 18:15.** Backups first: `ds-drill.backup-20261213-173012.html` and `c-drill-build.backup-20261213-173012.tar.gz` (of `build/`). W15 to W18 left no result in this file, in `PLAN-c-drill-exam.md`, the README or `STATE-projects.md`; the pages changed after W14 (`ds-drill.html` is now sha256 `fd630dcf…`, 1,278,128 bytes; `shell.html`, `verify_drill.py`, `r08`, `r09` and `r12` changed), so every W14 failure was measured again. One run at a time, logs in the session scratchpad. Another window ran `verify_drill.py --course c --page` from 17:25, so the machine was shared; the `mocks` clock check did not fail this time.

| Run | Printed | Verdict |
|---|---|---|
| `TZ=Asia/Kolkata node build/drill/sched.test.js` | `sched: all checks passed` | pass |
| `node build/drill-ds/guard.test.js` | `guard: all checks passed` (103 of 103 idea sheets; 32 of 32 `multi` cards one box off, all misses; both papers sat, storage byte-identical) | pass |
| `python3 build/test_drill_ds.py` | `OK` | pass |
| `verify_drill.py --course ds --content` | `content: 231 items; out 64/64 (15 compile error, 21 run-time error), multi 32/32, fixline 38/38, code 48/48, mcq 49/49; every answer on gcc + clang; copy check against 99353 token runs of 3`, `PASS: 0 failures` | pass |
| `--course ds --mocks` | `page: 0 console errors, 0 network requests`, `PASS: 0 failures` | pass |
| `--course ds --ideas` | `page: 0 console errors, 0 network requests`, `PASS: 0 failures` | pass |
| `--course ds --cc` | `FAIL: 12 failures` | **fail** |
| `--course ds --page` | the same 12 `FAIL cc` lines, `page: 0 console errors, 0 network requests`, `FAIL: 12 failures` | **fail** |
| `--course c --page` | `page: 0 console errors, 0 network requests`, `PASS: 0 failures` (8,776 plate states) | pass |
| `--course c --content` | `TypeError: mocks() missing 1 required positional argument: 'items'` | **fail** |
| `node build/drill/cc.test.js` alone | `SyntaxError: Unexpected end of JSON input`; it reads a cases file that `--content` or `--cc` writes, so it has no pass line of its own | not run on its own |

W14's items 4 and 6 are gone: `--page` now reaches its console line and the `ideas`, `mocks` and `see` checks pass, and the sidebar is `position: static`, so it scrolls with the page. W14's item 1 (`r14` label) and item 2 (clock) did not recur.

**Failures, each with its id or file:**

1. **12 `cc` cards graded the wrong way** (`--page`, `--cc`; W14 had 13, and `r12.code-find-lin~swap` now passes). Mutants graded `match` where a miss is right: `r01.pair-sum~flip`, `r05.eval~swap`, `r08.code-parts~flip`, `r09.code-pick-min~flip`, `r10.code-select-count~flip`, `r10.code-select-count~swap`, `r11.code-median~flip`, `r12.code-put-lin~flip`, `r12.code-find-lin~flip`. Model answers graded `mismatch` where a match is right: `r09.code-kruskal`, `r09.code-prim`, `r09.code-dijkstra`. The first nine look like W12's open item (the C drill lists such cards in `CC_BLIND`; `SENTINELS` has no DS list). The last three are real: the in-page compiler rejects the model answer, so a right answer on those three cards is marked wrong. Not confirmed beyond that.
2. **`verify_drill.py:463`**, `mock_refusals()` calls `B.mocks("c", index)` and `build_drill.py:446` is `mocks(course, index, items)`. `--course c --content` therefore stops after about two minutes, before it checks the C page's storage. A verifier fault, not a C-page fault; W19 does not edit verifiers.
3. **Hit area under 44 px, DS page only**, measured by `elementFromPoint` from each control's centre, so the `::after` slop counts: the `<a href="c-drill.html">` links in the `lesson-map` paragraph of `build/drill-ds/learn/r01`, `r02`, `r03` ("C drill round N", about 101 x 20 px), `r04`, `r05` ("round 13, dynamic…", 192 x 20 px) and `r06`, `r10`, `r11`, `r12` ("C drill", 42 x 20 px). 288 of 640 views list one or more. They are inline links in running text, which WCAG 2.2 exempts; `ui.md` states no exemption and `verify_drill.py` does not measure links. Your call whether the exemption holds. Every button, tab, nav item and select passes on both pages, and the C page has none of these links.
4. **`.btn` 43.4 px** (W14 item 5) is fixed: `shell.html:133` sets `min-height: 44px`. `.navbtn`, `.tab` and the footer links draw under 44 px but carry `::after` slop (`shell.html:241-243`) and measure 44 px or more by `elementFromPoint`.

**Layout read, by script, not by eye** (`ds-drill.html` 640 views, `c-drill.html` 736: every nav view and every tab, 4 widths, Light, Dark, System with the OS on light and on dark): 0 console errors, 0 network requests, 0 sideways overflow, 0 self-scrolling boxes. The body background is right in all four theme states (DS Light `rgb(249, 233, 228)`, C Light `rgb(247, 240, 214)`, both Dark `rgb(0, 0, 0)`). I did not look at screenshots.

**Numbers the page prints about itself**, compared with the build: 12 rounds; quiz counts 19, 19, 19, 18, 18, 19, 19, 19, 19, 20, 20, 22 (sum 231); M1 "30 marks in 60 minutes: 19 questions from rounds 1–7" (sections sum to 30 marks, 19 cards); M2 "45 marks in 120 minutes: 35 questions from rounds 1–12" (45 marks, 35 cards); the index card total 231; the README's 12 rounds, 231 cards and 49/32/64/15/21/38/48; the STATE row. All match. The one wrong number was this file's status line, `1,277,816 bytes`, now `1,278,128`.

**W19 addendum, 2026-12-13, 18:34.** The three model answers (`r09.code-kruskal`, `r09.code-prim`, `r09.code-dijkstra`) were never wrong. `ds-drill.html` was built at 17:02 and `r09.py` changed at 17:03: the old page tests read edges with `sscanf(text, " %1d%1d:%d%n")`, which the in-page compiler does not read as gcc does (kruskal printed `0`, prim `5000 5000`, dijkstra an empty graph), and the 17:03 source uses `load("1 4 1 …")` with plain `%d`. A rebuild (`python3 build/build_drill.py --course ds`, backup `ds-drill.backup-20261213-183322.html`) fixes them: in the page all three print `match` (`17`, `20 20`, `0 3 2 7 10 -1 / 77`). `verify_drill.py --course ds --cc` now prints `FAIL: 9 failures`, all mutants graded `match` where a miss is right: `r01.pair-sum~flip`, `r05.eval~swap`, `r09.code-kruskal~flip`, `r09.code-kruskal~swap`, `r10.code-select-count~flip`, `r10.code-select-count~swap`, `r11.code-median~flip`, `r12.code-put-lin~flip`, `r12.code-find-lin~flip`. Two are new on `r09.code-kruskal`: its mutants graded `miss` only because the model answer itself failed. `--page` was not re-run after the rebuild.

**W19 addendum 2, 2026-12-13, 18:50.** The nine `cc` mutants are equivalent wrong answers, not test gaps, so no card changed. Eight print `expect` under gcc with the sanitizers and under clang: `r01.pair-sum~flip` (inner loop runs 0 times), `r05.eval~swap` (stack starts two slots up), `r09.code-kruskal~swap`, `r10.code-select-count~flip` and `~swap`, `r11.code-median~flip` (a tie), `r12.code-put-lin~flip` and `r12.code-find-lin~flip` (one more probe on the first slot). One, `r09.code-kruskal~flip` (`at <= VERTS`), writes `team[VERTS]`, one past the array, and only a sanitizer sees it. The C drill's two lists were keyed to C ids, so `verify_drill.py` gained `CC_SURVIVORS_DS` (proved under gcc with sanitizers and clang by `--course ds --cc`; seeding `r09.code-kruskal~flip` as `same` printed `FAIL: 2 failures`) and `build_drill.py` gained `CC_BLIND_DS`, so the kruskal card now says beside a match that no output shows that fault. Backups: `verify_drill.backup-*.py` and `build_drill.backup-*.py` in `build/`. After the rebuild: `--course ds --cc`, `--content` and `--page` print `PASS: 0 failures`; the C page rebuilds byte-identical to `c-drill.html`.

**W19 addendum 3, 2026-12-13.** Failure 2 above is fixed: `mock_refusals(index)` called `B.mocks("c", index)`, and `build_drill.mocks` also takes `items` (added with the DS drill). `verify_drill.py` now passes `data["items"]` to both; `--course c --content` prints `PASS: 0 failures`. Backup: `build/verify_drill.backup-*.py`.

**W20 result, 2026-12-13, 19:35.** Backups first: `c-drill-build.backup-20261213-185058.tar.gz` (of `build/`), `c-drill.backup-20261213-185058.html`, `ds-drill.backup-20261213-185058.html`. **Item 1:** the verifier fix (W19 addendum 3) was already in `verify_drill.py` at lines 463 and 729 when W20 began, so W20 made no edit there. Before, the 18:38 copy (run in a scratch folder) printed `TypeError: mocks() missing 1 required positional argument: 'items'`; after, `--course c --content` printed `PASS: 0 failures`. **Item 2:** the lesson-map links had a 20 px hit area. `shell.html` now holds `.lesson-map a { position: relative; display: inline-block; max-width: 100% }` and `.lesson-map a::after { content: ""; position: absolute; inset: -12px -4px }`, the slop of `.navbtn` (`inset` on lines 241 to 243). The `::after` alone fixed only links on one line: on a link that wraps, an `::after` does not take its lines, and fragments stayed at 20 px (8 of 14 at 390 px). `inline-block` keeps each link one box, so the slop takes. Measured by `elementFromPoint` from each link's centre, outward until a point is not the link: 9 links (4 `C drill`, 1 `C drill round 5`, 2 `C drill round 8`, 2 `round 13, dynamic memory…`) at 1920, 1366, 390 and 360 px, Light and Dark: 0 under 44 px, 0 console errors. A scratch rebuild of the C page differs from `c-drill.html` by exactly those 3 CSS lines and nothing else; the C page has no `<a>` in any lesson map, so no element takes the rule. W20 did not write the rebuilt C page over `c-drill.html`: it stays byte-identical to its 17:02 build and gets the 3 lines at its next rebuild. `ds-drill.html` was rebuilt (`python3 build/build_drill.py --course ds`).

**Gate 2 runs, W20** (logs in the session scratchpad, one at a time, `TZ=Asia/Kolkata`):

| Run | Printed | Verdict |
|---|---|---|
| `node build/drill/sched.test.js` | `sched: all checks passed` | pass |
| `--course ds --content` | `content: 231 items; out 64/64 …; copy check against 99353 token runs of 3`, `PASS: 0 failures` | pass |
| `--course ds --cc` | `cc: 91 of 91 that should match do; 84 of 84 that should miss do`, `PASS: 0 failures` | pass |
| `--course ds --mocks` | `page: 0 console errors, 0 network requests`, `PASS: 0 failures` | pass |
| `--course ds --ideas` | `page: 0 console errors, 0 network requests`, `PASS: 0 failures` | pass |
| `--course ds --page` | `page: 0 console errors, 0 network requests`, `PASS: 0 failures` | pass |
| `--course c --page` | `page: 0 console errors, 0 network requests`, `PASS: 0 failures` | pass |
| `--course c --content`, first run | `FAIL plate r13.where: the program now runs differently from what the plate shows`, `FAIL: 1 failure` | fail once |
| `--course c --content`, rerun alone | `plates: 125 placed, 125 proofs agree on gcc + clang`, `PASS: 0 failures` | pass |

The `r13.where` failure did not recur: the rerun passed, and 10 solo runs of that plate's proof all matched `runs.json`. It ran while another window held the machine (load average 4.3 at the rerun). The likely cause is in the README: the plate for `r13.where` prints a stack address, and that address moves with the working directory's path length and the size of the environment; the failed run came from a background script with a different environment, and the README says to run `--content` from `build/`. W20 did not reproduce the failure, so this is a likely cause, not a proven one. `cc.test.js` has no pass line alone (it reads a cases file); its line is the `cc: 91 of 91 …` line inside `--cc`.

**Layout read, W20, by script, not by eye** (`ds-drill.html` 640 views, `c-drill.html` 736: every nav view and every tab at 1920, 1366, 390 and 360 px; Light, Dark, and System with the OS on light and on dark): 0 console errors, 0 network requests, 0 sideways overflow, 0 self-scrolling boxes, 0 hit areas under 44 px or overlapping (the verifier's `HIT_AREAS` on its controls plus every link in `#main`). Body backgrounds: DS Light and System-on-light `rgb(249, 233, 228)`, C `rgb(247, 240, 214)`, both Dark and System-on-dark `rgb(0, 0, 0)`. I did not look at screenshots.

**W1 result, 2026-12-14, 01:20: r13 to r15 added, Gate 2 passed.** Backups first, stamp `20261214-004306`: `ds-drill.backup-….html` (the old page, sha256 `47cbabd3…`), `ds-drill-build.backup-….tar.gz` (`build/drill-ds`, `build_drill.py`, `verify_drill.py`, `drill_ds.py`, `index.html`, README, this file, `md/STATE-projects.md`) and `md/STATE-projects.backup-….md`. `shell.html` was not edited; Gate 2 did not need it. The C, Java and Linux pages were not rebuilt, and their sha256 did not change.

**The three rounds are appended, not placed in outline order.** A round id comes from its position, and a shipped id is never renamed, so AVL (outline week 8) is r13, heaps (week 13) r14 and DP (design strategies) r15. `content.py` says so in a comment. No lecture on disk teaches any of them, so each lesson-map says the round is taught from the textbook and that the course's drawing wins where it differs. `learn/r07.html` and `learn/r11.html` now point to Round 13 and Round 14 where they said the drill asks nothing about AVL and heaps.

| Round | Cards | Ideas | Covers |
|---|---|---|---|
| r13 AVL trees | 17: 4 mcq, 3 multi, 4 out, 2 fixline, 4 code | 8 | balance factor, single and double turns, insert and repair, which of the four cases, height bound, cost |
| r14 Heaps | 17 | 7 | array shape, sift up, sift down, build from n/2, heap sort, priority queue, cost; stability proved by a second kit |
| r15 DP | 16: 4 mcq, 3 multi, 4 out, 2 fixline, 3 code | 8 | overlap, memo, table, the recipe, coins (greedy fails on 1, 13, 14, 20 for 27), LCS, 0/1 knapsack |

Every answer was proved by `build/drill_ds.py` on gcc 16.2.1 and clang 23.1.5 with `-Werror`, plus gcc with sanitizers; the A3 copy check needed renamed variables and changed values on many cards. Each code card's model answer was written so its first comparison and first `+`/`-` matter, so the in-page flip and swap mutants miss. The lesson code cells were compiled and run by a scratch generator, because `verify_drill.py` does not check DS lesson cells; the lesson prose was corrected to the printed values (N(10) = 232, 17 grid paths, LCS of STONE and NOTES = 2).

**Gate 2 runs, W1** (logs in the session scratchpad, one at a time, `TZ=Asia/Kolkata`, against the 01:08 build):

| Run | Printed | Verdict |
|---|---|---|
| `node build/drill/sched.test.js` | `sched: all checks passed` | pass |
| `python3 build/test_drill_ds.py` | `Ran 49 tests`, `OK` | pass |
| `python3 build/drill-ds/mocks.py` | `mocks: 54 cards, none asked twice` | pass |
| `node build/drill-ds/guard.test.js` | `storage: 15 Learn tabs, 126 of 126 idea sheets opened; cards, log and studyTools.cdrill.v1 byte-identical: true`, `guard: all checks passed` | pass |
| `--course ds --content` | `content: 281 items; out 76/76 (18 compile error, 24 run-time error), multi 41/41, fixline 44/44, code 59/59, mcq 61/61; every answer on gcc + clang; copy check against 99353 token runs of 3`, `PASS: 0 failures` | pass |
| `--course ds --cc` | `cc: in Chrome, 202 programs graded as they should be (94 match, the rest miss)`, `PASS: 0 failures` | pass |
| `--course ds --page` | `page: all 281 cards answered through the controls across 15 rounds`, `page: 0 console errors, 0 network requests`, `PASS: 0 failures` | pass |
| scratch schedule guard | old and new page, a seeded profile of 231 cards: cards byte-identical, 0 cards created, unknown key kept, `old and new store the same bytes: True`, Today `78 DUE NOW` on both | pass |
| scratch layout, r13 to r15 Learn and Quiz | `views 48; console errors 0; faults 0` at 1920, 1366, 390 and 360 px, Light and Dark | pass |

**Not done after W1.** The mocks do not ask r13 to r15; M1 and M2 are unchanged. AVL deletion is not drilled. `site/ds-drill.html` is still the old page (sha256 `47cbabd3…`, 231 cards) until a rebuild and a deploy, each needing a yes. `--course c --content` and `--course c --page` were not re-run, because no shared file changed. Nothing is committed.

---

## Gate 2 checklist

- [x] Backup of `build/` and both pages before each replacement. (W20: `*.backup-20261213-185058.*`.)
- [x] `sched.test.js`, `cc.test.js` print their pass lines; `verify_drill.py --course ds`
  `--content`, `--page`, `--cc` each print `PASS: 0 failures`. (W20, after the 18:57 rebuild: `sched.test.js` printed `sched: all checks passed`; `--content`, `--cc`, `--page`, `--mocks` and `--ideas` print `PASS: 0 failures`; `cc.test.js` takes a cases file and prints nothing alone, so its pass line is the `cc: 91 of 91 …` line inside `--cc`. The `--page` run includes the `mocks`, `ideas` and `see` checks.)
- [x] `c-drill.html`'s own `--content` run still passes and its storage is byte-identical. (W20: the first `--course c --content` run printed `FAIL: 1 failure` (`r13.where`, not reproduced); the rerun printed `PASS: 0 failures`. Earlier: `--course c --content` printed `PASS: 0 failures` after `mock_refusals` was given the `items` that `build_drill.mocks` takes; `--course c --page` prints `PASS: 0 failures`, storage unchanged.)
- [x] 0 console errors, fresh profile and seeded profile. (W19: `--course ds --page` printed `page: 0 console errors, 0 network requests`; `--course c --page` the same with `PASS: 0 failures`; 640 DS and 736 C views by hand, 0 errors, 0 requests.)
- [x] Light, Dark, System at 1920, 1366, 390 and 360 px: no box scrolls on its own, no
  sideways overflow, every hit area at least 44 px. (W19: both pages pass overflow and
  self-scroll; the C page passes hit areas; W20 fixed the DS lesson links and measured both pages again: 0 under 44 px, § W20 result.)
- [x] Every card has `see`, `why`, and a proof; every number the page prints about
  itself (cards, rounds) matches the build. (W19: `see` 231 of 231; `why` is a per-round sheet, 12 of 12 files; every answer proved by `--content`; page, README, STATE row and index card agree with the build.)
- [x] No lecture or paper text in the page (A3's check, plus one grep for three
  distinctive snippets). (W19: `--content` copy check against 99,353 token runs of 3, 0 hits; six snippets from Lec 15 and Lec 17, 0 hits in `ds-drill.html`, 1 hit in the source.)

## W21 · The C drill's lessons and look, 2026-12-25

**`teach=True` in `COURSES["ds"]` is the whole switch.** Lesson text, cards, card ids and the key
`studyTools.dsdrill.v1` did not change. Your place in a lesson is one added field, `read`, so schema 2 stands.
The two palettes hold the C drill's values. A DS lesson has no parts, machines or rule boxes, so the colour key
drops its "rule" line where a lesson has none.

**Found and fixed on the way:** at 360 and 390 px the End-semester cover and both marked papers ran up to 60 px
sideways in the new font. Answer code now wraps and the marks table is tighter (`build/drill/teach.css`, so the C drill
has it too).

**Checked in Chrome on the build:** `--teach` (15 rounds, 233 stops, 285 cards scheduled once each, no word lost),
`--theme`, `--ideas`, `--see`, `--mocks`, `--cc` and `--content`: 0 failures. `--core` counts only Chrome's message about
reloading a `file:` page, as the C drill does. `check_teach.py`, `test_drill_ds.py` and `guard.test.js` pass. Java and
Linux build byte-identical. Not checked: Firefox, Safari, a real phone, a screen reader.

**Found, older than this:** the paper covers named the wrong rounds. Fixed in W23.

## W23 · Choose-all answers and the paper covers, 2026-12-25

**Right answers per choose-all card now vary: 4 cards have one, 6 have two, 24 three, 6 four and 2 five** (before: 4 had
two and 38 three; `AUDIT-c-ds-drills.md` A2). An exact set is what the end-semester papers pay for, and a habit of
ticking three scores 0 on the rest. The 14 cards: `r01.exactly-n`, `r05.stack-state`, `r06.vocab`, `r07.walk-claims`,
`r08.terms-true`, `r09.mst-facts`, `r09.mixed-claims`, `r10.cost-claims`, `r11.merge-claims`, `r12.chain-claims`,
`r12.delete-claims`, `r13.avl-claims`, `r13.rotate-claims`, `r13.height-claims`. One or two options per card changed from
true to false or back, each with its proof and its line in the explanation. Ids, marks and schedules did not change; an
unfinished sitting of a mock marks its saved ticks against the new options of `r01.exactly-n` and `r07.walk-claims`.

**The covers print the rounds as ranges.** They used the first and last entry of a list that is not in order, so
End-semester said 1-12 where it covers 1-15, and Quiz said 1-15 where it covers 1-7 and 13-15 (`spanOf` in `shell.html`).

**Checked in Chrome on the 297-card page:** `--content` (every proof on gcc and clang), `--teach`, `--mocks`, `--cc`,
`--ideas` and `--see` print `PASS: 0 failures`; `--core` counts only Chrome's message about reloading a `file:` page.
`guard.test.js`, `test_drill_ds.py` and `check_teach.py` pass. `--teach` failed once on its own step for a wrong answer,
which unticked the only right box of a one-answer card; the page takes no empty answer, so the step now ticks a wrong
box. Not checked: Firefox, Safari, a real phone, a screen reader.

## Out of scope

- **A sync between `c-drill.html` and `ds-drill.html`.** Two schedules, linked
  lessons (A4).
- **The Java and Linux drills.** Untouched.
- **Rewriting the C drill's rounds.** r08–r13 are only linked.
- **A DS lab page for the graded lab.** The lab questions are `.c` files with a test
  harness; B1's `fixline` harness is the nearest thing, and the lab is a follow-up.
