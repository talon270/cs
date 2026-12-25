# Teach everything — plan for the C and DS drills

Written 2026-12-14, against `build/drill/learn/r01–r14.html`, `build/drill-ds/learn/r01–r15.html`,
`build/build_drill.py` (`assemble`), `build/drill/shell.html` and both `content.py` files, as built
on 2026-12-14 02:32 (DS 285 cards, C 281 cards).

Method: read four lessons end to end as plain text (C r01; DS r02, the first half of r09, and
the parts of r12 and r14 that the audit touched). Ran a scan script
(`build/teachscan.py`) over every lesson and card. It lists the C constructs each code cell
uses — keywords, library functions, `printf` formats, operators, casts, headers — and checks
whether lesson prose names each one in the same idea, earlier in the lesson, or in an earlier
lesson. A second scan looked for terms used before their bold definition. It is too noisy to
quote, because bold is used for emphasis as well as for definitions. Counted the code lines that need a
reading. **Nothing below is implemented — this is the plan.**

**Status 2026-12-15, 00:30: built and checked; no step open.** Every one of the 945 C and 1,671 DS code lines has a reading; the reminder strip ships (15 DS rounds, 9 C rounds); W11 to W15 ran the cold review and W16 and W17 fixed what it found (B5 to B7 results below). Passing: `--content` for ds, `--page` for c and ds (0 failures, 0 console errors), `--ideas`, `--see`, `--mocks`, `guard.test.js`, `sched.test.js`, `test_drill_ds.py`, `test_check_teach.py`. **Card move, 2026-12-15:** cards `r01.print-bits` and `r01.to-binary` ask for loops and arrays, so they moved to r05 and r06 with their ids kept; `MOVED` in `build_drill.py` lets the two ids sit outside round 1, and the CSV export now reads a card's round from the page, not the id. C `--content` then printed `teach: 14 rounds ready, 0 not yet; 0 problems` and `PASS: 0 failures`, and C `--page` `PASS: 0 failures`. Plates were re-recorded first (`125 refreshed, 0 failed`) because clang moved 23.1.5 → 23.1.7 that day; `r13.where` passes again on the new recording, but audit A5 still stands. Nothing is committed.

**The rule this plan serves** is in `md/memory.md § Education / study tools` (2026-12-14):
drill lessons assume no prior knowledge; every term, symbol and step is explained where it first
appears; each line of example code says why it is there; a card never asks about anything its
round's lesson did not teach; a term from an earlier round or another drill gets a one-line
reminder and a link.

## Phase 0 — shape

1. **Who opens this and when?** You do, from January, one round at a time, often on a phone, with
   no lecture behind you yet for most DS rounds. The lesson is read once closely and revisited from
   *See idea* links after a miss.
2. **What must it never get wrong?** A lesson edit must never touch a saved card, a card id or the
   schedule. Readings are display text: no storage key, no schema change, no card id changes.
   The guard is `guard.test.js` and the existing `--page` storage checks, run after every batch.
3. **Honest confidence of its central claim?** The compilers prove what code prints, not what a
   reading says about it. A reading is the author's prose. The checker can prove that every line has
   one and every construct is named before use; it cannot prove a reading is right. Each batch's
   review pass (B7) is the only check on that, and the plan records who did it and when.
4. **When its data source dies?** There is none; the page is offline. A round with no readings yet
   shows its code as today, and the checker reports it as "not ready", never as passing.

## Part A — findings, ranked

### A1 · MODEL GAP (high): code cells carry no line-by-line reading

The lessons explain each idea and its trace in full: DS r09 prints Kruskal's labels after every
edge and puts the same steps in a table. The C inside a cell is not read
out. Examples:

- DS r09 idea 1: `#define VERTS 6`, `cost[lines++] = c;`, and why `tie` writes both `price[p][q]` and `price[q][p]`.
- DS r02 idea 2: `(int)((char *)&a[4] - (char *)&a[0])`, a cast and a pointer subtraction in one line.
- DS r02 idea 5: `static struct cell *make(int v)`. Nothing says what `static` means here.

Counted over the built lessons: the C drill has 184 code cells (1,379 lines), the DS drill 123
cells (3,664 lines). After dropping blank lines, lone braces, `#include`, `int main(void) {`,
`return 0;` and lines repeated in the same lesson, **2,537 lines need a reading**: 910 in the C
drill (21 in r01 to 85 in r05) and 1,627 in the DS drill (46 in r02 to 177 in r11).
**Fix:** a reading for each of those lines, kept beside the lesson and shown under the cell (B1, B5, B6).
It is the smallest fix that meets "each line says why it is there". It leaves the code cells and
their proofs untouched, so no compiler result moves.

### A2 · MODEL GAP (high): C round 1 runs code before it says what code is

`drill/learn/r01.html` says "What you need first: nothing". Idea 3 then shows
`printf("%d %d\n", n % 2, n / 2);`, and ideas 4, 5, 7 and 8 use `%.20f`, `%x`, `%zu`, `INT_MIN`
and a `(signed char)` cast. "How to read the code cells", which says each cell sits inside
`main` and that round 2 explains it, is idea 9, the last one. A reader with nothing behind them meets `printf`,
`%d`, `\n` and the semicolon four ideas before being told what a cell is. The scan also flags
`float`, `void`, `return`, the cast and four headers in r01 with no prose naming them.
**Fix:** move idea 9 to the front as idea 0. Give it one short reading of a `printf` line:
`printf` prints, `%d` is a slot for a whole number, `\n` ends the line, and `;` ends the statement. Say
that rounds 2 and 3 teach the rest. Moving an idea changes no idea id (ids are `data-id`, not numbers),
so no *See idea* link breaks; B4 checks that.

### A3 · INCONSISTENCY (medium): 29 constructs appear in lesson code that no lesson explains

The scan's "never explained anywhere before or here" list:

| Drill | Round | Constructs |
|---|---|---|
| C | r01 | `float`, a cast, `<stdbool.h>` `<stdio.h>` `<stdlib.h>` `<string.h>`, `return`, `void` (A2) |
| C | r02–r07, r12 | `%.4f`, `%.1f`, `%s`, `%.17f`, `%.0f`, `%3d`, `%02d` |
| DS | r01, r09, r12–r15 | `%llu`, `%.0f`, `%4d`, `%-6s`, `%2u`, `%-11s`, `%3d`, `%3ld` |
| DS | r10 | `memcpy` |

**Corrected 2026-12-14 (W4):** C r02 idea 7 (`r02.printf`) already teaches width, precision, `-`
and `0` in a table with two proved cells. The scan matched each format string whole, so `%.1f` looked
untaught. The real gaps were `%s` before r10, `memcpy`, `sscanf` and `enum`. What follows is the original
claim, kept so the correction is visible. Most are `printf` width and precision. The C drill teaches `%d`, `%f`, `%.2f` and `%zu`, but never says
that the digits between `%` and the letter set a width or a number of decimals, or what a `-` or a
`0` there does. **Fix:** one idea in C r02 on width, precision, `-` and `0`, which teaches all of them at once.
Add one line for `memcpy` where DS r10 first uses it. The checker (B2) normalises `%-6s` to
`%s` + width + left-align, so the one idea covers every case.

### A4 · INCONSISTENCY (medium): cards ask constructs their round has not taught

The scan matched constructs in card code against the lessons up to the card's round. Each one below was checked by hand;
one false lead was dropped (`r09.binary-needs` says "free of repeated values", which is English, not `free`).

| Card(s) | Construct | First taught |
|---|---|---|
| DS `r09.kruskal-trace`, `r09.prim-trace`, `r09.mean-refused`, `r09.fix-accept`, `r09.fix-prim-update`, `r09.fix-relax` | `sscanf` with `%1d` | nowhere |
| DS `r05.cq-trace`, `r05.push-index`, `r05.cq-wrap` | `enum { MAX = 5, NONE = -1 };` | nowhere in either drill's prose |
| C `r06.err-asan-stack`, `r07.err-undefref`, `r08.err-segv`, `r08.err-asan-segv` | `malloc`, `free` | C r13 |
| C `r01.upper` | `toupper` | C r10 |
| C `r04.grade` | `putchar` | C r11 |
| C `r12.nested` | `%02d` | nowhere (A3) |
| C `r02.precision`, `r03.mixed`, `r03.cast-place`, `r07.half` | `%.1f` | nowhere (A3) |
| C `r02.percent-escape`, `r03.ternary` | `% o`, `%s` in a card before r10 | to confirm in B4 |

**Fix, per card, the smaller of two:** teach the construct in that round's lesson (`enum` in DS
r05, `sscanf` in DS r09, the format idea from A3), or change the card to stop using it (the C error
cards can show the crash without `malloc` where the lesson has not reached it). Ids and answers
stay unless a card is rewritten, and then the content check re-proves it.

### A5 · MODEL GAP (medium): the DS drill leans on the C drill with no reminder at the point of use

Each DS lesson opens with "What you need first: pointers (C drill round 8), structures and the
arrow (round 12)…". It names rounds, not constructs. The scan finds 227 first uses (per
lesson) of C constructs that only the C drill explains: `->`, `malloc`, `sizeof`, `?:`, `%c`,
`&&`, `static`, `const`, `break`, casts. The C drill has 14 of its own, where a later round reuses an
earlier round's construct with no reminder: `%zu` in r02, `&&` in r10, a cast in r14.
**Fix:** a generated strip at the top of each lesson, *C you will see in this round*. It gives one line
per construct the round's code uses and the round does not teach itself: what it does, and a link
to the C-drill round that teaches it. It is built from one glossary file
(B3), so it cannot drift from the code it describes. One line per construct per round meets the
rule; a reminder at every use would bury the lesson.

### A6 · BUG (low): DS r02 idea 4 contradicts itself

`build/drill-ds/learn/r02.html:55` reads "The pointer is to `struct cell`, not `struct cell`." The
two names are the same, so the sentence says nothing. The intended contrast is that the field is a pointer, `struct cell *link`, and not a
whole node, `struct cell link`, which the compiler refuses as `incomplete type`.
**Fix:** "The field is a pointer, `struct cell *link`, not a whole node, `struct cell link`."

### A7 · DESIGN RISK (medium): nothing stops the next round from breaking the rule

Every guard in the build proves outputs, ids and layout. None of them checks that a lesson explains
what it uses. A1 to A5 grew one round at a time for that reason. **Fix:** `build/check_teach.py`, run by
`verify_drill.py --content` for `c` and `ds`, test first (B2).

## Decisions at Gate 1 — defaults chosen, override any

| # | Decision | Default |
|---|---|---|
| D1 | How readings show | Under each cell, as a list of *line, then what it does*, open by default, with a per-cell toggle that stores nothing. Code cells are unchanged, so every proof, plate and copy check still reads the same code |
| D2 | Repeated lines | A line gets its reading the first time it appears in a lesson. Later identical lines in that lesson are left out of the list, and the list says "lines shown earlier are read above" |
| D3 | Lines with no reading | Blank lines and lone braces only. `#include`, `int main(void) {` and `return 0;` get a reading the first time in each lesson, because a reader who opens the DS drill first has never been told |
| D4 | Reminders for constructs taught elsewhere | One generated strip per lesson (A5), not inline notes |
| D5 | Order of work | C drill before DS. The DS strip links into C-drill rounds, which must already meet the rule |
| D6 | Linux and Java drills | Not in this plan (see Out of scope) |

## Global constraints

- One HTML file per drill. Opens from `file://`. 0 network requests. Fonts stay embedded.
- No storage change: no new key, no schema bump, no card id renamed, no answer changed unless a
  card is rewritten under A4, and then `--content` proves the new answer.
- Both themes, 360 to 1920 px, no sideways scroll, no self-scrolling box (the `--page` rules).
- Backup before each batch: `c-drill.backup-<ts>.html`, `ds-drill.backup-<ts>.html` and a
  `tar.gz` of the `build/` folders the batch touches.
- No commit, deploy, delete or move without a yes in that session.
- Readings follow `Agents.md § How I sound` and ASD-STE100: one claim per sentence, at most 20 words,
  active voice. A reading says why the line is there, not only what it does:
  `cost[lines++] = c;` reads "Store the weight in the next free slot. `lines++` gives the old value
  to the index, then adds 1, so the next edge goes one slot on."

## Windows — how the batches run

Approved 2026-12-14. Each window is an agent run from the main session, named W1 to W11 and given
this file. Agents write lesson and build files only. The main session runs every page build, every `--page` run
and the backups, so two windows never write `c-drill.html` or `ds-drill.html` at once.

```
 START NOW                     W1 GO                        W3 + W4 DONE
+------------------------+    +------------------------+   +--------------------------------------+
| Batch 1                |    | Batch 2                |   | Batch 3: readings                    |
| W1 B1 spike (DS r02)   | -> | W3 B3 glossary + strip | ->| W5 C r01-r07   W6 C r08-r14          |
| W2 B2 checker + tests  |    | W4 B4 content fixes    |   | W7 DS r01,r03-r05  W8 DS r06-r09     |
+------------------------+    +------------------------+   | W9 DS r10-r12  W10 DS r13-r15        |
                                                            +--------------------------------------+
                                                                         | all six done
                                                            +--------------------------------------+
                                                            | Batch 4: W11 B7 review, both drills  |
                                                            | then main: B8 docs + Gate 2          |
                                                            +--------------------------------------+
```

## Part B — the build

### File map

| File | Change |
|---|---|
| `build/check_teach.py` | new: the checker (A7) |
| `build/test_check_teach.py` | new: its tests, written first, against seeded faults |
| `build/drill/glossary.py` | new: one entry per C construct, a plain one-line reading and the C-drill idea that teaches it |
| `build/drill/lines/rNN.py`, `build/drill-ds/lines/rNN.py` | new: `LINES = {"stripped line": "reading"}`, one file per round |
| `build/build_drill.py` | adds the readings list under each cell and the reminder strip to each lesson |
| `build/drill/shell.html` | styles for the readings list and the strip, both themes; the toggle |
| `build/verify_drill.py` | `--content` calls `check_teach.check_course`; `--page` checks the list and strip render |
| `build/drill/learn/r01.html`, `r02.html` | A2 and the format idea (A3) |
| `build/drill-ds/learn/r02.html`, `r05.html`, `r09.html`, `r10.html` | A6, `enum`, `sscanf`, `memcpy` |
| the cards named in A4 | taught or changed, one by one |
| `README.md`, `PLAN-c-drill.md`, `PLAN-ds-drill.md`, `md/STATE-projects.md` | status lines and the README claim, last |

### B0 · Baseline — no change to the pages

- [ ] Back up `c-drill.html`, `ds-drill.html`, `build/drill`, `build/drill-ds`, `build/build_drill.py`,
  `build/verify_drill.py`.
- [ ] Run and keep the last lines: `cd build; python3 verify_drill.py --content` (expect the known
  `r13.where` plate failure, audit A5), `python3 verify_drill.py --course ds --content`,
  `node drill-ds/guard.test.js`.
- [ ] Run `cd build; python3 teachscan.py` (copied into `build/` on 2026-12-14), the starting point for
  `check_teach.py`. Its output today is Part A's numbers.

### B1 · Spike: readings in one lesson, end to end — the least certain part, first

Done when DS r02 shows a reading under every non-trivial line, and `--course ds --page` passes at
360, 390, 1440 and 1920 px in both themes, with 0 console errors and no sideways scroll.

- [ ] Write `build/drill-ds/lines/r02.py` with a reading for each of r02's 46 unique lines.
- [ ] In `build_drill.py`, after `resolve_plates`, add `readings(course, rid, notes) -> str`. It finds
  each `<pre class="code"><code>…</code></pre>`. It takes the cell's lines in order, drops blanks,
  lone braces and lines already read in this lesson (D2), and inserts after the `</pre>`:
  `<details class="read" open><summary>Line by line</summary><dl><dt><code>…</code></dt><dd>…</dd>…</dl></details>`.
  A line with no entry in `LINES` raises `BuildError(f"{rid}: no reading for {line!r}")`, but only for
  rounds that have a `lines/rNN.py` file. A round with no file builds as today (decided 2026-12-14 at
  launch: readiness is the file's presence, as `content.py` does with rounds, so W1 and W2 share no set).
- [ ] Style `.read` in `shell.html`: `dt` code wraps (`white-space: pre-wrap`), `dd` sits under it in
  the body font. Use the palette's muted text token in both themes.
- [ ] Run `python3 build/build_drill.py --course ds`, then `cd build; python3 verify_drill.py --course ds --page`.
  Look at r02 at 390 px and 1920 px in both themes with a Playwright screenshot.
- [ ] Check that a *See idea* link still lands on its idea: `verify_drill.py --course ds --ideas`
  and `--see`.
- [ ] Check the cross-page link the strip needs: open `c-drill.html#r12/learn` in Playwright and
  confirm it opens round 12's lesson (`shell.html:1876` reads `#id/tab`). If it cannot open a lesson,
  the strip links to the round and names the idea in text. Record which.
- [ ] **Go/no-go**, written here: page size added by r02's readings, and whether 2,537 lines at that
  rate keep `ds-drill.html` under 2 MB. If the list makes a lesson unreadable on a phone, stop and
  bring screenshots before B5.

**B1 result, 2026-12-14 (W1): GO.** `build/drill-ds/lines/r02.py` holds 50 readings, and
`build_drill.readings_html` shows them under each cell as `details.read` (open). The build refuses a
missing reading, and also a reading for a line the lesson no longer shows. `ds-drill.html` went from 1,432,512 to 1,444,327
bytes, about 236 bytes per line with the CSS. 1,627 DS lines project to about 1.8 MB, under the
2 MB ceiling. `--ideas` and `--see` pass. Playwright at 390 and 1920 px in both themes: 0 errors, no
sideways scroll, a 44 px summary. The main session looked at all four shots. Deep link:
`c-drill.html#r12/learn` opens round 12's lesson. No hash form opens one idea;
`window.Drill.openIdea("r12.arrow")` does it inside the page. Readiness is the presence of a
`lines/rNN.py` file, not a `READY` set (Windows section).

### B2 · The checker, test first (A7)

`build/check_teach.py` keeps the scan's lexer and adds three things: normalised `printf` formats
(`%-6s` becomes `%s`, `width`, `left-align`), the glossary, and `ready(course)`: the rounds that have a `lines/rNN.py` file, which must pass.

Interface, used by B3 to B6:

```python
def ready(course: str) -> list[str]:
    """Round ids with a lines/rNN.py file. A round is ready once its file exists."""

def constructs(code: str) -> set[str]:
    """C constructs a cell uses: keywords, library calls, normalised formats, operators,
    casts, headers. Text inside comments and in option prose is not code."""

def check_notes(course: str, rid: str, notes: str, readings: dict[str, str]) -> list[str]:
    """Problems in one lesson. A construct passes when lesson prose names it in the same
    idea or earlier in the lesson, or when it is in the round's reminder strip (a glossary
    entry whose C-drill idea comes earlier: an earlier C round for the C drill, any C round
    for the DS drill). Every non-trivial code line needs an entry in readings."""

def check_card(course: str, rid: str, item: dict, taught: str) -> list[str]:
    """Problems in one card: a construct in its code that neither `taught` (the prose of
    lessons up to its round) nor the glossary covers. Option prose is not code."""

def strip_for(course: str, rid: str, notes: str) -> list[tuple[str, str, str]]:
    """(construct, one-line reading, link) rows for the round's reminder strip."""

def check_course(course: str) -> list[str]:
    """check_notes and check_card over every round in ready(course); [] means the rule holds."""
```

- [ ] Write `build/test_check_teach.py` first. Each test builds a tiny fake round
  (notes HTML plus items), so no test depends on real content:

```python
"""Tests for check_teach.py: each seeds one fault and expects one problem."""
from __future__ import annotations
import unittest
import check_teach as T

CELL = '<pre class="code"><code>{}</code></pre>'

def lesson(prose_before: str, code: str, prose_after: str = "") -> str:
    return f'<h3 data-id="r01.a">1. A</h3><p>{prose_before}</p>' + CELL.format(code) + f"<p>{prose_after}</p>"

class Constructs(unittest.TestCase):
    def test_formats_normalise(self):
        self.assertEqual(T.constructs('printf("%-6s|%02d", s, n);') & {"%s", "%d", "width", "left-align", "zero-pad"},
                         {"%s", "%d", "width", "left-align", "zero-pad"})
    def test_comment_words_are_not_code(self):
        self.assertNotIn("free", T.constructs("x = 1; // free the node later"))
    def test_cast_found(self):
        self.assertIn("(cast)", T.constructs("int k = (int)d;"))

class Lessons(unittest.TestCase):
    def test_unexplained_construct_fails(self):
        probs = T.check_notes("c", "r01", lesson("Nothing here.", "int k = (int)d;"), readings={"int k = (int)d;": "r"})
        self.assertTrue(any("(cast)" in p for p in probs))
    def test_explained_after_the_cell_in_the_same_idea_passes(self):
        probs = T.check_notes("c", "r01", lesson("", "int k = (int)d;", "A cast converts d to int."), readings={"int k = (int)d;": "r"})
        self.assertEqual(probs, [])
    def test_missing_reading_fails(self):
        probs = T.check_notes("c", "r01", lesson("A cast converts.", "int k = (int)d;"), readings={})
        self.assertTrue(any("no reading" in p for p in probs))
    def test_glossary_entry_puts_it_in_the_strip(self):
        probs = T.check_notes("ds", "r01", lesson("", "p->val = 1;"), readings={"p->val = 1;": "r"})
        self.assertEqual(probs, [])
        self.assertIn("->", [c for c, _, _ in T.strip_for("ds", "r01", lesson("", "p->val = 1;"))])

class Cards(unittest.TestCase):
    def test_card_beyond_its_round_fails(self):
        probs = T.check_card("ds", "r05", {"id": "r05.x", "code": "enum { MAX = 5 };"}, taught="")
        self.assertTrue(any("enum" in p for p in probs))
    def test_option_prose_is_not_code(self):
        probs = T.check_card("c", "r09", {"id": "r09.x", "opts": ["free of repeated values"]}, taught="")
        self.assertEqual(probs, [])

if __name__ == "__main__":
    unittest.main()
```

- [ ] Run `cd build; python3 test_check_teach.py`. Expect it to fail on import, because `check_teach`
  does not exist yet.
- [ ] Write `check_teach.py`: `constructs`, `check_notes`, `check_card`, `strip_for`, `check_course`
  and `ready`. `check_course` gets the real rounds from `build_drill.assemble` and the readings from `lines/rNN.py`.
- [ ] Run the tests until all pass. Then seed one real fault (delete one reading from
  `lines/r02.py`), run `verify_drill.py --course ds --content`, expect the failure to name the line,
  and restore the reading.
- [ ] Wire `check_course` into `verify_drill.py --content` for `c` and `ds`. It prints
  `teach: <n> rounds ready, <m> not yet; <k> problems`.

### B3 · The glossary and the reminder strip (A5)

- [ ] Write `build/drill/glossary.py`: `GLOSSARY = {construct: (reading, c_drill_idea_id)}`. It needs one entry
  for each construct in the scan's union, about 70 entries. Readings are one line each:
  `"->": ("p->val reads the field val of the struct p points to; the same as (*p).val", "r12.arrow")`.
- [ ] In `build_drill.py`, prepend the strip to each lesson after the lesson map:
  `<div class="cstrip"><b>C you will see in this round</b><dl>…</dl></div>`. Rows come from
  `check_teach.strip_for`. Links use the form B1 settled.
- [ ] Run `--content` and `--page` for both drills. Check the strip renders in both themes at 360 px,
  and that its links open the right C-drill round.

### B4 · C round 1 order, the format idea, the cards and A6 (A2, A3, A4, A6)

- [ ] C r01: move idea 9 (`r01.cells`) to the front, and add the reading of one `printf` line (A2).
  Run `--ideas` and `--see` for `c`; every link must still land on its idea.
- [ ] C r02: add the idea on width, precision, `-` and `0`, with one proved cell:
  `printf("[%5d][%-5d][%05d][%.2f][%8.3f]\n", 42, 42, 42, 3.14159, 3.14159);`. `--content` must print it
  under gcc and clang.
- [ ] DS r05: one bullet on `enum { MAX = 5, NONE = -1 };`: it names whole-number constants, like
  `#define`, but the compiler checks them.
- [ ] DS r09: one bullet on the `sscanf` and `%1d` the six cards use, or change the cards to build the
  graph with `tie` calls, as the lesson does. Take whichever changes fewer cards. Changed cards are
  re-proved by `--content`, and mocks are re-checked by `python3 build/drill-ds/mocks.py`.
- [ ] DS r10: one line on `memcpy` where it first appears.
- [ ] C error cards that use `malloc` before r13: rewrite each crash to use a pointer the round has
  taught, keeping the id and the error kind.
- [ ] C `r01.upper` (`toupper`) and `r04.grade` (`putchar`): one line in the round's lesson, or drop the
  call from the card.
- [ ] DS r02 line 55: the A6 sentence.
- [ ] Write no `lines/` file here: B5 and B6 do, after these prose changes.

**B4 result, 2026-12-14 (W4).** These changed:
- C r01: `r01.read-cells` is now idea 1, with its data-id kept and a 4-bullet reading of the first `printf` line.
- C r02 idea 7: gained `%s`, `%8s` and `%-8s`, with a proved cell, `[hi][      hi][hi      ][q]` under gcc and clang. There is no new idea, because idea 7 already taught width and precision.
- C r04: one line on `putchar`.
- DS r02: the A6 sentence.
- DS r05: `enum`.
- DS r09: `sscanf`, `%1d` and `%n`, as prose with no proved cell.
- DS r10: `memcpy`.

No card changed. The C error cards and `r01.upper` were false leads: the construct is in the transcript or the
question prose, not in the code the card shows. `r02.percent-escape` was `%% off` misread as `% o`.
DS `--content`, `--ideas` and `--see` passed. C `--ideas` and `--see` passed with 0 console errors.

### B5 · Readings for the C drill, r01 to r14 — about 910 lines, four sessions

One session per batch: r01–r03 (110 lines), r04–r06 (229), r07–r10 (294), r11–r14 (277). Per batch:

- [ ] Back up `c-drill.html` and `build/drill`.
- [ ] Write `build/drill/lines/rNN.py` for each round in the batch.
- [ ] Run `cd build; python3 verify_drill.py --content`. It must print `teach: … 0 problems` for the
  batch. The `r13.where` plate failure (audit A5) stays until that fix lands.
- [ ] Run B7's review for each round in the batch.
- [ ] Run `python3 verify_drill.py --page` (about 18 minutes; log it to a file and read the last line yourself).

### B6 · Readings for the DS drill, r01 to r15 — about 1,627 lines, six sessions

Batches: r01–r02 (108), r03–r04 (220), r05–r07 (305), r08–r09 (195), r10–r11 (343), r12–r15 (456).
Each batch follows B5's steps, with `--course ds` and `node build/drill-ds/guard.test.js` added.

### B7 · The review pass, per round

The checker proves coverage, not quality. Per round, someone other than the round's writer reads the lesson
cold. That can be a fresh session, or you. The reader answers each question with "yes", or with the exact line
that fails:

1. Is every word in bold, and every word a card uses, defined before or where it first appears?
2. Does every trace show every step, with no "and so on" and no "similarly"?
3. Does every reading say why the line is there, not only what it does?
4. Could someone who has opened only this drill's earlier rounds follow this one with no lecture?

The answers go in this file under the batch's result, with the date.

**B5 and B6 result, 2026-12-14 (W5 to W10).** The batches ran as six parallel windows, not ten
sessions. All 945 C lines and 1,671 DS lines have exactly one reading each, with none missing and
none extra (a count against `cell_lines`). `check_teach.py` reported `0 problems` on both drills.
One process fault: a half-written `lines/rNN.py` stops `assemble()` for the whole course, and the DS
build loads the C drill too. So while one window was writing, the checks of all the others broke.
From then on, each window drafted in its scratch folder and copied the file into `lines/` only when
it was complete.

**B7 result, 2026-12-14 (W11 to W15, one cold reader per block of rounds).** The answers below are
from before any fix. "No" names the reason. The readers ran gcc on every claim that was only reasoned.

| Round | Q1 terms | Q2 traces | Q3 why | Q4 alone | Main fault |
|---|---|---|---|---|---|
| C r01 | no | yes | fixed | no | cards `print-bits`, `to-binary` need loops and arrays |
| C r02 | no | yes | fixed | yes | "array" before r06; `sum-avg` needs `2.0` |
| C r03 | no | no | fixed | yes | "implementation-defined" undefined; "and so on" |
| C r04 | no | yes | fixed | yes | "link" undefined |
| C r05 | no | yes | fixed | yes | factorial and `n!` undefined |
| C r06 | no | no | fixed | yes | ASan undefined; "and so on" |
| C r07 | no | yes | fixed | no | card `err-undefref` needs the link step |
| C r08 | no | yes | fixed | yes | AddressSanitizer undefined |
| C r09 | yes | no | fixed | yes | bubble passes 2 and 3 skipped |
| C r10 | yes | yes | fixed | yes | — |
| C r11 | no | yes | fixed | no | fib(5) call tree named but not shown |
| C r12 | yes | yes | fixed | yes | — |
| C r13 | no | yes | fixed | yes | ASan; `realloc` cell writes past the block if the second call fails |
| C r14 | no | yes | fixed | yes | "buffered" undefined |
| DS r01 | no | yes | fixed | yes | "the deck" undefined |
| DS r02 | no | yes | fixed | yes | "contiguous", "sanitizers", `p` alone as a test |
| DS r03 | yes | no | fixed | yes | tortoise and hare steps missing; card uses the `**` walk |
| DS r04 | no | yes | yes | no | **wrong:** "point `rear` at the new node" (it is `rear->next`) |
| DS r05 | no | no | fixed | no | postfix rules with no stack trace; "free slots" prints `front` |
| DS r06 | no | fixed | yes | yes | **wrong:** "Recursion cannot do it" |
| DS r07 | no | yes | fixed | yes | **contradiction:** O(1) delete in a singly linked list |
| DS r08 | no | no | fixed | yes | "transpose"; DFS trace skips steps |
| DS r09 | no | yes | fixed | yes | **suspect:** "the sort costs more than the checks"; "forest" |
| DS r10 | no | no | fixed | yes | "half-open", "lg n"; "and so on" |
| DS r11 | no | no | fixed | yes | **wrong:** "`lft` has run one past `rgt`" (gcc: two past) |
| DS r12 | no | yes | fixed | yes | **wrong check answer:** an 11-cell table always places 6, not 5 |
| DS r13 | yes | no | yes | yes | second delete repair not named; duplicate rule differs between cells |
| DS r14 | yes | no | yes | yes | **wrong:** "as in selection sort"; lesson map names the wrong round |
| DS r15 | no | no | fixed | yes | "polynomial" undefined; m and n against `tall` and `wide` |

Readings the readers rewrote: C 90, DS 88. Among them were wrong claims: `long long` "bigger" (gcc
prints 8 and 8), "adding the gap", `'r'` for the mode `"r"`, "empty" arrays that hold garbage, and
"`long` because fib(40) is over 100 million" (it fits in an `int`; fib(47) does not).

Three faults in the build, found by the readers and fixed by the main session on 2026-12-14:
- **The reminder strip never shipped.** `put_strips` ran on notes that already held the readings,
  so every construct counted as explained and every strip was empty (0 in both built pages). The
  strip is now computed from the lesson as written.
- **31 DS readings showed a backslash.** A `\'` inside `r'...'` keeps the backslash. All 31 are
  fixed, and `readings_html` now stops the build on a reading with `\'`.
- **`check_teach.py` did not scan the model answer of a code card.** That missed the two C r01
  cards. W16 is adding the scan.

Lesson and card fixes, 2026-12-14: W16 made 12 of 13 C fixes (the card move followed on 2026-12-15, see the status line); W17 made all 33 DS fixes, compiling each changed cell with gcc and ASan. Pages rebuilt from backup `*.backup-20261214-080245.*`: C 2,942,411 bytes, DS 1,798,325 bytes; card counts unchanged (281, 285), so `index.html` needs no rebuild.

### B8 · Docs and Gate 2

- [x] README: one bolded claim under "The things most drill apps get wrong". Every code line in the C
  and DS drills is read out in words, and `check_teach.py` fails the build on a line with no reading
  or a construct no lesson names. State the limit in the same paragraph: the checker cannot judge a reading.
- [x] Status lines in `PLAN-c-drill.md`, `PLAN-ds-drill.md` and the `md/STATE-projects.md` rows.
- [x] Rebuild `index.html` if a card count changed. (2026-12-14: no count changed, so no rebuild.)

## Gate 2 checklist

- [ ] Backups taken before each batch.
- [ ] `test_check_teach.py` passes; `verify_drill.py --content` prints `teach: 29 rounds ready, 0 not yet; 0 problems` across both drills.
- [ ] `--content`, `--page`, `--ideas`, `--see`, `--mocks` pass for `c` and `ds`; `guard.test.js` and `sched.test.js` pass.
- [ ] 0 console errors, 0 network requests, no sideways scroll at 360 to 1920 px, both themes.
- [ ] A seeded v2 profile reloads with cards, log and mocks byte-identical (the existing `--page` check).
- [ ] B7's four answers recorded for all 29 rounds.
- [ ] `ds-drill.html` and `c-drill.html` sizes recorded against B1's estimate.

## Out of scope

- **The Linux and Java drills.** The rule covers them. They get their own plan once this one ships, reusing
  `check_teach.py` and the readings format. The C lexer does not read shell or Java, so they need their
  own construct lists.
- **The `why/` explanations.** They follow a miss, and they already walk the card's own steps.
  Bringing them under the rule is a second pass.
- **Audit A2, A3 and A5** (`AUDIT-c-ds-drills.md`): the choose-all answer counts, the longest-option
  cue and the plate environment. They concern cards and the build, not teaching. One line each in that
  file, unchanged.
- **Plates.** The machine pictures are not code and keep their own rules (`PLAN-c-drill-machines.md`).
- Commit, deploy and the stale files: each needs a yes.
