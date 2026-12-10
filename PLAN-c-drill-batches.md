# C drill machines, the rest in batches — plan

Written 2026-12-09, 22:40, against `PLAN-c-drill-machines.md` (approved
2026-12-09; B1–B5 and r02–r05 of B6 done) and `c-drill.html` as built at 21:53
(1,144,121 bytes, 44 plates).

Method: file times for the pace so far (the B1 archive
`c-drill-build.backup-20261209-141329.tar.gz` at 14:13, the r05 build at 21:53);
the outputs of r05's three check passes and its four ship runs; the plate map's
counts; a diff of the session scratch build against the project (143 lines over
4 files); and r06's ten proofs, run once in the scratch build to see what each
plate will show.

**Nothing below is implemented — this is the plan.**

> For agentic workers: one batch per session, with `superpowers:executing-plans`.
> Steps use `- [ ]`. Do not commit — commits happen only when asked.

**Goal:** finish the machine plates for r06–r14 and B8's docs in batches of one
round each, so that each batch fits one session and ships on its own.

**Spec:** `PLAN-c-drill-machines.md` — its machine language, global constraints,
B5's five steps, plate map and Gate 2. This file changes none of them; it orders
the remaining work and says how to run it faster.

---

## Where it stands

| Part | State |
|---|---|
| B1–B5, r01 | Shipped |
| r02–r05, and r08.deref from the spike | Shipped. 44 plates placed. After r05, all four verifier runs print `PASS: 0 failures` (C content, C page, Java content, Java page) |
| r06 | Shipped 2026-12-10 (C1). 54 plates placed. After r06, all four verifier runs print `PASS: 0 failures`. Scratch copy (22:26) to ship (02:40): 4 h 14 min, kit work included |
| r07 | Shipped 2026-12-10 (C2). 65 plates placed. After r07, all four verifier runs print `PASS: 0 failures` |
| r08 | Shipped 2026-12-10 (C3). 74 plates placed. After r08, all four verifier runs print `PASS: 0 failures` |
| r09 | Shipped 2026-12-10 (C4). 81 plates placed. After r09, all four verifier runs print `PASS: 0 failures` |
| r10 | Shipped 2026-12-10 (C5). 90 plates placed. After r10, all four verifier runs print `PASS: 0 failures` |
| r11 | Shipped 2026-12-10 (C6). 99 plates placed. After r11, all four verifier runs print `PASS: 0 failures` |
| r12 | Shipped 2026-12-10 (C7). 109 plates placed. After r12, all four verifier runs print `PASS: 0 failures` |
| r13 | Shipped 2026-12-10 (C8). 117 plates placed. After r13, all four verifier runs print `PASS: 0 failures` |
| r14 | Shipped 2026-12-10 (C9). 125 plates placed. After r14, all four verifier runs print `PASS: 0 failures` |
| B8, Gate 2 | Done 2026-12-10 (C10). Every Gate 2 box ticked, its output quoted in `PLAN-c-drill-machines.md`; all four verifier runs print `PASS: 0 failures` |

**Pace so far.** B1 to r05 took 7 h 40 min (14:13 to 21:53): the recorder, the
kit, the page work and 44 plates. At that pace the remaining 81 plates take about
14 hours. That is an upper estimate — the kit is mostly built — not a
measurement.

---

## Part A — why it has been slow, ranked

### A1 · DESIGN RISK (high): every check pass checks all 44 plates

`plates_page` in `verify_drill.py` walks every plate in every state at 1920,
1440, 390 and 360 px: 2,136 states after r05. r05 took three passes — 1,612,
then 20, then 0 failures — and r05 owns 8 of the 44 plates, so most of each pass
re-checked plates that had not changed. The four full runs at ship took 9 min
4 s together.

**Fix:** a `--plates=rNN` mode that runs only that round's plate checks, content
and page (C1, step 2). The four full runs stay, once per batch, at ship. This is
the smallest fix: one module variable, one filter line in each of the two plate
functions, and an early branch in `page()`. The scratch wrapper that did this
job, `plates_scratch.py`, is lost with its session.

### A2 · DESIGN RISK (high): one session ran the kit and four rounds, and its context was compacted twice

Each compaction drops the working detail — coordinates, recorded values, which
check failed — and the next turns re-read files to get it back.

**Fix:** one batch per session. A batch starts from this file, its round's
table in `PLAN-c-drill-machines.md` § Plate map, and `build/drill/plates/r05.py`
as the pattern.

### A3 · DESIGN RISK (medium): finished work sits only in the session scratchpad

r06's kit edits and the r02–r05 notes for B8's *What shipped differently* are
under `/tmp`. A reboot clears them.

**Fix:** C1 holds the r06 kit edits as a diff. The Appendix holds the notes;
C1 moves them into `PLAN-c-drill-machines.md`, and each later batch appends its
own there at ship.

### A4 · MODEL GAP (medium): layouts are drawn by hand, then fixed against the overlap check

r05's first pass failed 1,612 times, and 1,611 of those came from one layout:
28 × 28 cells holding 22 px text. The rule that would have prevented it was only
in the verifier.

**Fix:** the layout rules under *Global constraints*. Check a plate's
coordinates against them before its first build.

---

## Decisions — defaults chosen, override any

- **D1 · One batch at a time, in study-day order.** Every round edits the kit
  (`machines.py`), the stylesheet (`shell.html`) and `runs.json`, and every ship
  rebuilds the one shared page, so two windows would need hand merges. The study
  days allow it: r06's is 17 Dec, 8 days from now, and each later round's is
  later.
  *Override — two lanes:* lane A runs C1, C3, C5, C7, C9; lane B runs C2, C4, C6,
  C8. C4 starts after C1 ships (it needs the inserter); C6 starts after C1 and C2
  ship (it needs ASan alone and two-frame chests). Each lane works in its own
  scratch copy and keeps the project's `build/` from its start as `$S/base`.
  Lanes ship one at a time, when the other lane says it is not shipping. At ship,
  merge each shared file into the project's current copy:
  `cp build/F $S/merged/F && git merge-file $S/merged/F $S/base/F $S/cs/build/F`.
  For `runs.json`, take the project's copy and run `gen_plates.py --only=rNN`.
- **D2 · Each batch is a fresh session on Opus at high effort.** Plate design is
  judgement — which machine, which states, where the analogy breaks — and
  model-router puts new builds on Opus. The four verifier runs go to the
  `test-runner` agent (Haiku).
- **D3 · Iterate on the round's plates only** (A1). The four full runs happen
  once, at ship.
- **D4 · r06 is built as C1 designs it.**

---

## Global constraints

All of `PLAN-c-drill-machines.md` § Global constraints, unchanged. Also:

- Commit, push, deploy, delete or move a file: each needs your yes in that
  session. A backup needs no yes. Before each ship, back up both pages:
  `c-drill.backup-<stamp>.html` and `java-drill.backup-<stamp>.html`.
- Work in a scratch copy of `build/` in the session scratchpad. The project
  changes only at ship.
- Never run `build_drill.py` in `CS/` while another window edits `shell.html`.
  Do not rebuild a page while a verifier run reads it. A Bash call stops at
  10 minutes: run `--content` and `--page` as separate calls.
- **Every number on a plate comes from a recorded run:** gdb's values, the
  program's output, or gcc's message. No Python arithmetic on a C result. Write
  "j++, and then j <= 3 failed" when gdb never recorded 4. Code text — an
  initialiser's items, stdin — may be shown as written.
- **Text widths, in SVG units:** 15 px text is about 9 per character, a chest's
  18 px value 10.8, a cell's 22 px text 13.2. A chest's value window is its width
  less 12 and its height less 26, so a chest is at least 52 high; `chest()`
  refuses less (C1). A cell that holds 22 px text needs at least 36 × 36.
- A label with a space in it needs 15 units to the next label on its row; other
  labels need 5.
- Every lamp on a plate with controls changes in some state, or is named in
  `Plate.extra["steady"]` with a comment. Lamps without a key count.
- A state class never equals a part class. r02's halted unit is `halt`, not
  `stop`, because `.stop text` is the pale stop label.
- Parts of unpicked options that share one place get `gone` (opacity 0).
  `ghost` (0.28) is still drawn, so it still counts for overlaps.
- gdb stops once per line, so a one-line `for` header runs its start, check and
  step in one step. Split the header over three lines when a plate shows them
  apart, and say so in the legend.
- Lessons: each `h3` text unchanged; every existing cell unchanged and in order
  (asserted against the B1 archive); the machine and rule paragraphs in my own
  words.

---

## Part B — the batches

### Each batch: the same nine steps

Run from `/home/talon/SyncedWork/Claude/academics/CS`. `$S` is the session
scratchpad; `rNN` is the batch's round.

- [ ] **1 · Scratch copy.** `mkdir -p $S/cs && cp -r build $S/cs/`. Work in
  `$S/cs` until step 8.
- [ ] **2 · Kit first**, the least certain part: the batch's own list in the
  table below. Before the edit, `python3 build/build_drill.py && cp c-drill.html
  before.html`. After it, build again and prove the old plates did not move:

  ```bash
  python3 - <<'EOF'
  import re
  # The lessons sit in the page's JSON, so quotes and slashes may be escaped.
  figs = lambda p: re.findall(r'<figure class=\\?"plate.*?<\\?/figure>', open(p, encoding="utf-8").read(), re.S)
  a, b = figs("before.html"), figs("c-drill.html")
  print(len(a), "plates:", "identical" if a == b else "CHANGED")
  EOF
  ```

  Expected: `44 plates: identical` (more as rounds land).
- [ ] **3 · Plates.** Write `build/drill/plates/rNN.py` from the round's plate
  map, with `build/drill/plates/r05.py` as the pattern: a module docstring,
  `PLATES` in lesson order.
- [ ] **4 · Record.** `python3 build/gen_plates.py --only=rNN`.
- [ ] **5 · Lesson, machine first** (B5 step 2), then prove the cells unchanged:

  ```bash
  python3 - <<'EOF'
  import sys, tarfile
  sys.path.insert(0, "build")
  import verify_drill as V
  rid = "rNN"
  new = open(f"build/drill/learn/{rid}.html", encoding="utf-8").read()
  with tarfile.open("/home/talon/SyncedWork/Claude/academics/CS/c-drill-build.backup-20261209-141329.tar.gz") as t:
      old = t.extractfile(f"build/drill/learn/{rid}.html").read().decode("utf-8")
  assert V.PAIR.findall(new) == V.PAIR.findall(old), "a code/output pair changed"
  assert V.LONE.findall(new) == V.LONE.findall(old), "a lone code cell changed"
  print(rid, "cells unchanged:", len(V.PAIR.findall(new)), "pairs,", len(V.LONE.findall(new)), "lone")
  EOF
  ```

- [ ] **6 · Build and check the round.**
  `python3 build/build_drill.py && python3 build/verify_drill.py --plates=rNN`.
  Expected: `PASS: 0 failures`.
- [ ] **7 · Read it.** `python3 build/shoot_plates.py c-drill.html rNN 1920
  $S/shots && python3 build/shoot_plates.py c-drill.html rNN 390 $S/shots`.
  Open every image. Fix what reads wrong even when no check caught it, add a
  check for each fault, and go back to step 6.
- [ ] **8 · Ship**, when no other window is building in `CS/`:
  1. `stamp=$(date +%Y%m%d-%H%M%S); cp -p c-drill.html c-drill.backup-$stamp.html; cp -p java-drill.html java-drill.backup-$stamp.html`
  2. `diff -rq --exclude=__pycache__ $S/cs/build build | grep -v backup-`, then
     copy each file it lists into `build/`.
  3. `python3 build/build_drill.py && cmp c-drill.html $S/cs/c-drill.html && python3 build/build_drill.py --course java`
  4. On the `test-runner` agent, one Bash call each, in order:
     `verify_drill.py --content`, `--page`, `--course java --content`,
     `--course java --page`. Expected: `PASS: 0 failures`, four times.
- [ ] **9 · Record.** Append the round's lines to `PLAN-c-drill-machines.md`
  § What shipped differently. Write the date in this file's *Done* column.

**Done when** step 8 prints `PASS: 0 failures` four times and step 9 is written.

### The batches

| Batch | Round | New plates (with controls) | Study day | Kit work first | Done |
|---|---|---|---|---|---|
| C1 | r06 arrays | 10 (7) | 17 Dec | the r06 kit diff, `--plates`, `shoot_plates.py`, the notes move: all below | 10 Dec |
| C2 | r07 functions | 11 (8) | 18 Dec | chests from two stack frames: `main`'s locals and the callee's, the callee's torn down at return | 10 Dec |
| C3 | r08 pointers | 9, plus r08.deref already placed | 23 Dec | none expected: card, stop, train and ptr exist | 10 Dec |
| C4 | r09 searching and sorting | 7 (6) | 25 Dec | none expected: the inserter (C1), the trace table (r05.trace) | 10 Dec |
| C5 | r10 strings | 9 (7) | 26 Dec | none expected: letter chests (r06.chars), the inserter | 10 Dec |
| C6 | r11 recursion | 9 (5) | 28 Dec | a stack of frames, from C2's two-frame chests; ASan's stack-overflow report, from C1's `"address"` | 10 Dec |
| C7 | r12 structures | 10 (5) | 31 Dec | a compartment chest: one chest, named slots, padding drawn empty | 10 Dec |
| C8 | r13 heap memory | 8 (6) | outside the vacation plan | the open field (heap) beside the stack; ASan's leak report | 10 Dec |
| C9 | r14 files | 8 (6) | 4 Jan, optional | a storage part for a file; a proof that runs with a file present and missing | 10 Dec |
| C10 | B8 docs and Gate 2 | — | — | — | 10 Dec |

"None expected" means the plate map needs no new part. A batch that finds it
does need one puts that part first, as step 2 says.

### C1 · r06 — arrays

**Kit, in this order.**

1. **Apply the r06 kit diff** (end of this section): the inserter part,
   `local()` so a chest can show one array element, `Proof.sanitize = "address"`,
   and CSS for `.ins` and `.spot`. Why ASan alone: built with both sanitizers,
   UBSan's index check stops `marks[5] = 75` first, with "index 5 out of bounds
   for type 'int [5]'". The lesson and the round's error card
   (`r06.err-asan-stack`) both name ASan's `stack-buffer-overflow`.
2. **`--plates=rNN` in `build/verify_drill.py`:**

   ```python
   # near PLATE_WIDTHS:
   ONLY: str | None = None   # --plates=rNN: one round's plates only, to iterate fast; a ship runs every check

   # in plates_content() and in plates_page(), directly after `kit, plates = B.plate_kit("c")`:
   plates = {pid: p for pid, p in plates.items() if ONLY is None or pid.split(".")[0] == ONLY}

   # a helper, used by page() twice:
   def page_report(errs: list[str], net: list[str]) -> None:
       for e in errs:
           fail(e)
       if net:
           fail(f"{len(net)} network requests: {net[:3]}")
       print(f"page: {len(errs)} console errors, {len(net)} network requests")

   # in page(): after the last helper it defines, before its first numbered check section:
           if ONLY:
               plates_page(new_page, keys, rounds)
               browser.close()
               page_report(errs, net)
               return
   # ... and page()'s last five lines become page_report(errs, net).

   # in main(), before `args = ...`:
       global ONLY
       ONLY = next((a.split("=", 1)[1] for a in argv if a.startswith("--plates=")), None)
       if ONLY:
           plates_content()
           page(course)
       else:
           ...   # the existing --content / --page dispatch, unchanged
   ```

   Add `[--plates=rNN]` to the docstring's usage line. Check: on the current
   page, `--plates=r05` prints `PASS: 0 failures` and counts only r05's states.
3. **`build/shoot_plates.py`**, new:

   ```python
   """
   DRILL · PLATE SCREENSHOTS
   Screenshots every plate of one round from a built page, for B5 step 5: what
   the overlap check cannot see is read by eye. A static plate once, a pick
   plate once per option, a frames plate at its first, middle and last step,
   under reduced motion so each state is final when it is shot.

   Usage:  python3 build/shoot_plates.py PAGE ROUND WIDTH OUTDIR
   """
   from __future__ import annotations

   import pathlib
   import re
   import sys

   from playwright.sync_api import sync_playwright


   def main() -> int:
       page, rid, width, out = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), pathlib.Path(sys.argv[4])
       out.mkdir(parents=True, exist_ok=True)
       shots = 0
       with sync_playwright() as pw:
           browser = pw.chromium.launch()
           pg = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
           pg.goto(page.resolve().as_uri())
           pg.wait_for_selector("#main h2")
           pg.click(f'button.navbtn[data-view="{rid}"]')
           pg.click(f'button.tab[data-view="{rid}"][data-tab="learn"]')
           figs = pg.locator(f'figure.plate[data-plate^="{rid}."]')
           for n in range(figs.count()):
               fig = figs.nth(n)
               pid = fig.get_attribute("data-plate")
               picks, step = fig.locator('[data-act="pick"]'), fig.locator('[data-act="step"]')
               if picks.count():
                   for i in range(picks.count()):
                       picks.nth(i).click()
                       fig.screenshot(path=str(out / f"{pid}-pick{i}-{width}.png"))
                       shots += 1
               elif step.count():
                   last = int(re.search(r"of (\d+)", fig.locator(".pos").inner_text()).group(1))
                   for at in sorted({0, last // 2, last}):
                       fig.locator('[data-act="reset"]').click()
                       for _ in range(at):
                           step.click()
                       fig.screenshot(path=str(out / f"{pid}-step{at}-{width}.png"))
                       shots += 1
               else:
                   fig.screenshot(path=str(out / f"{pid}-{width}.png"))
                   shots += 1
           browser.close()
       print(f"{shots} screenshots of {rid} at {width}px in {out}")
       return 0


   if __name__ == "__main__":
       sys.exit(main())
   ```

4. **Move the Appendix** into `PLAN-c-drill-machines.md` as § What shipped
   differently, after § Gate 2 checklist, and delete it here.

**Plates.** One per lesson section, in order. Sizes in tiles of 24 units; every
plate is 17 tiles wide. The numbers in the last column were recorded in the
scratch build on 2026-12-09; step 4 records them again.

| Section | Plate | Kind, size | Proof | Recorded |
|---|---|---|---|---|
| 1 | r06.declare | static, 6 | `int marks[5];` and `printf` of `sizeof marks`, `sizeof marks[0]`, their quotient; traced, for the `?` values | `20 4 5` |
| 2 | r06.memory | static, 6 | the lesson's distance cell, plus `printf("%zu\n", sizeof data[0]);` so the bytes per element come from the run | `0 4 8 12` (the `4` line: expected) |
| 3 | r06.init | pick, 9 | five codes, the lesson table's rows, each with `printf("%zu\n", sizeof a / sizeof a[0]);`; traced | 72 83 65 80 76 · 24 −12 35 0 0 · 0 0 0 0 0 · 1 1 1 0 (count 4) · ? ? ? ? ? |
| 4 | r06.walk | frames, 8 | the lesson's read-and-print cell, both `for` headers split over three lines, stdin `2.5 4 1.25` | 25 steps; j = 3 recorded at each exit; `2.50 4.00 1.25` |
| 5 | r06.bounds | pick, 9 | `int marks[5] = {0}; marks[I] = 75; printf(...)` for I = 4, 5, 8; `sanitize=(False, "address", "address")` | `marks[4] = 75`; ASan `stack-buffer-overflow` twice; gcc -Wall silent on all three |
| 6 | r06.whole | pick, 9 | `b = a;` · `a == b` · a copy loop | gcc: "assignment to expression with array type"; `different` with [-Warray-compare]; `1 2 3` |
| 7 | r06.loops | frames, 7 | `int a[] = {1, 2, 3, 4, 5}, n = 5;` and the lesson's reverse loop, header split, no print | 13 steps; a ends 5 4 3 2 1 |
| 8 | r06.shift | frames, 13 | `a` and `b` both `{1, 2, 3, 4, 5}`; `a` shifted right walking right to left, `b` walking left to right | a ends 1 1 2 3 4; b ends 1 1 1 1 1 |
| 9 | r06.grid | pick, 11 | `int m[3][4];` printing `i j offset` for every element | offsets 0, 4 … 44, row by row |
| 10 | r06.chars | static, 11 | `char c2[8] = "abhijit";` printing its 8 bytes; and the deck's `char name[4] = {'A', 'm', 'i', 't'}; printf("%s\n", name);` under ASan | `97 98 104 105 106 105 116 0`; ASan `stack-buffer-overflow` |

The machines, with coordinates in SVG units:

- **r06.declare** — "marks" at (8, 69). Chests `[0]`–`[4]` at x = 72 + 56i,
  y 40, 48 × 48, showing gdb's `?`. A dashed `.spot` at x 352 holding "none",
  labelled `[5]`. A bracket over the row (y 28–36) under the label
  "sizeof marks: 20 bytes" (y 18). At y 134: "each chest 4 bytes: 20 / 4 = 5
  chests". Readout: the output and a legend.
- **r06.memory** — a rail at y 60, x 8–400. Stops at x = 28 + 96i, numbered 1000
  plus the printed distance (`stops()` convention: the gaps are the run's, 1000
  is not). 16 byte slots, 22 × 22, at x = 17 + 24b, y 76. A bracket under each
  element's slots (y 104–110), "data[i]" at y 128.
- **r06.init** — options "{72, 83, 65, 80, 76}", "{24, -12, 35}", "{0}",
  "a[] = {1, 1, 1, 0}", "no list". List cells l0–l4 at x = 56 + 64i, y 24,
  48 × 36, holding the initialiser's items. Dust from each cell down to its chest,
  lit when the list has that item. Chests a0–a4 at x = 56 + 64i, y 96, 48 × 48,
  showing gdb's values. The fifth cell, dust and chest form group `x4`, `gone`
  for `a[] = {1, 1, 1, 0}`. A keyed line at (204, 196) says what the declaration
  did, such as "the list ran out: the rest became 0".
- **r06.walk** — "input" at (8, 31); input cells "2.5", "4", "1.25" at
  x = 64 + 66i, y 8, 60 × 36, `gone` once scanf has taken them. Chest j at
  (8, 104), 56 × 56. Chests a[0]–a[2] at x = 96 + 80i, y 104, 64 × 56. A dashed
  spot at x 336 holding "none", labelled "a[3]". An inserter at cx 128, cy 72,
  moved by translate(80j px): `ghost` while no j exists, `on` when the next line
  uses a[j]. At each exit it stands over the spot, and the note says the check
  failed before the arm reached in.
- **r06.bounds** — options "marks[4]", "marks[5]", "marks[8]". Nine places at
  x = 8 + 44p, y 72, 40 × 44: chests 0–4 showing "0" from the initialiser (and
  "75" from the output for marks[4]), dashed spots 5–8, all labelled `[p]`. An
  inserter at cx = 28 + 44p, cy 40. Brackets under (y 142–148), labelled
  "int marks[5]" and "past the end" (y 166). An alarm lamp at (24, 196), s 24,
  with "ASan stopped the run". Readout: the gcc line, the output, the report's
  "AddressSanitizer: stack-buffer-overflow", the note.
- **r06.whole** — options "b = a;", "a == b", "copy loop". Rows a (y 16) and b
  (y 128) of 3 chests at x = 48 + 64i, 48 × 48. Dust from a[i] down to b[i],
  lit for the copy loop. One unit at (256, 72), 136 × 40, labelled with the
  option's code ("b = a", "a == b", "b[i] = a[i]"): `halt` for b = a, `on` for
  the loop. A keyed line under it at (324, 136): "gcc refuses it",
  "compares stops", "one chest a pass". A lamp "same" at (324, 176), only for
  a == b, dark because the run printed `different`: named steady. b's chests
  `ghost` for b = a, since nothing ran.
- **r06.loops** — reverse in place only. Sum and max already have a machine in
  r05.patterns; the swap through t is the new idea, and the lesson warns about
  it. Chests a[0]–a[4] at x = 8 + 64k, y 72, 56 × 56; chest t at (344, 72).
  Inserters i and j on one rail at cy 44, labelled "i" and "j", 15 units left
  and right of a chest's centre, so both fit over one chest when i == j. Each
  moves 64 units per index.
- **r06.shift** — two rows, 160 units apart, each headed "a: walks right to
  left" and "b: walks left to right". Each row: chest "int i" at (8, 80),
  chests at x = 88 + 64k, y 80, 48 × 48, and a mover — an inserter whose `extra`
  is a belt from chest i−1's centre to chest i's — at cx = 80 + 64i, cy 46,
  moved 64 units per index. Each loop's i shows in its own row's chest: the two
  i's are different variables. With one-line headers, gdb never records i = 0
  or i = 5, so the exit notes say "i--, and then i > 0 failed".
- **r06.grid** — options "m[0][3]", "m[1][0]", "m[2][1]". A 3 × 4 grid of cells
  at x = 72 + 56c, y = 28 + 40r, 48 × 32, under column labels `[c]` and beside
  row labels `[r]`. A belt at y 182 with 12 slots, 28 × 28, at x = 12 + 32n,
  ordered by the printed offset, each offset under its slot. Brackets "row 0",
  "row 1", "row 2" under each row's slots; assert each row's slots are
  contiguous. The picked cell and slot are `new`. m[1][0] sits right after
  m[0][3]: the point of the plate.
- **r06.chars** — the c2 row: 8 chests at x = 12 + 48k, y 28, 44 × 44, holding
  a b h i j i t and `\0`, each labelled `[k]` with its printed byte under. The
  name row at y 152: chests A m i t, three dashed spots, a lit dust line through
  them to an alarm lamp at (372, 174), and "AddressSanitizer:
  stack-buffer-overflow" at y 240.

Lesson: section 7's four `h4` become `h5`. Notes to append at step 9:

- r06.memory prints `sizeof data[0]` after the lesson's distances, so the bytes
  drawn per element come from the run.
- r06.bounds and r06.chars run under ASan alone (`Proof.sanitize = "address"`),
  as the error cards do; with both sanitizers, UBSan's index check speaks first.
- r06.loops traces reverse in place only: sum and max over a row already have a
  machine in r05.patterns.
- r06.chars adds the deck's `name[4]`, which has no `'\0'`, run under ASan.
- Kit: the inserter part, `local()` for array elements, `--plates=rNN`,
  `shoot_plates.py`.

**The r06 kit diff**, against the project as of 21:53 (paths under `build/`):

```diff
--- drill/machines.py
+++ drill/machines.py
@@ -8,10 +8,12 @@
 
   · Proof, Plate   what a plate claims, and the C program that proves it
   · parts          floor, dust, lamp, lever, lever icon, chest, card, stop, rail, train,
-                   belt, sign, unit, cell, doc, torch, group, block, frame, label, code listing
+                   inserter, belt, sign, unit, cell, doc, torch, group, block, frame, label,
+                   code listing
   · render()       a plate as a <figure>: caption, the SVG drawn in its first
                    state, controls, readout, the break line, its states
   · chest_frames(), run_frames()   a gdb recording as frames: chests, and a machine lit along the run
+  · local()                        gdb's record of a variable, or of one array element ("a[2]")
   · first_warning()                gcc's first -Wall warning, for a plate's readout
   · stops()        real addresses as stop numbers: the run's gaps, from 1000
   · proof_hash()   what runs.json is keyed against, so a stale run is refused
@@ -51,15 +53,18 @@
     # entry per code, None for a code that compiles and runs: a plate that shows a
     # program built and the same program with a typo needs both kinds of run.
     compile_error: str | tuple[str | None, ...] | None = None
-    sanitize: bool | tuple[bool, ...] = False   # run under ASan and UBSan; the plate shows the report line.
-                                                # A tuple names one entry per code, as compile_error does.
+    # Run under ASan and UBSan; the plate shows the report line. "address" runs
+    # under ASan alone, as the error cards do. A tuple names one entry per code,
+    # as compile_error does.
+    sanitize: bool | str | tuple[bool | str, ...] = False
     args: tuple[str, ...] = ()           # command-line arguments for every run
 
     def codes(self) -> tuple[str, ...]:
         return self.code if isinstance(self.code, tuple) else (self.code,)
 
-    def sanitized(self, i: int) -> bool:
-        """Whether code i runs under the sanitizers, its report being the result."""
+    def sanitized(self, i: int) -> bool | str:
+        """Whether code i runs under the sanitizers, its report being the result:
+        True for both, or the one sanitizer's name."""
         s = self.sanitize
         if isinstance(s, tuple):
             if len(s) != len(self.codes()):
@@ -263,6 +268,19 @@
             + txt(x, y + 5, label) + "</g>")
 
 
+def inserter(cx: float, cy: float, k: str, label: str | None = None, extra: str = "") -> str:
+    """An inserter: a stone base with an arm reaching down to the chest under
+    it, the part that moves one item (=). It moves only by the transform a
+    state gives it, as the train does, so reduced motion makes the move
+    instant. label, above the base, names the index it follows; extra is
+    drawn inside it and moves with it, such as a belt to the next chest."""
+    a, _ = stateful(k, "ins", style="transform:translate(0px,0px)")
+    return (f'<g {a}>{extra}<rect class="arm" x="{cx - 3:g}" y="{cy:g}" width="6" height="24"/>'
+            f'<rect class="hand" x="{cx - 10:g}" y="{cy + 22:g}" width="20" height="6"/>'
+            f'<rect class="base" x="{cx - 14:g}" y="{cy - 14:g}" width="28" height="28"/>'
+            + (txt(cx, cy - 22, label) if label is not None else "") + "</g>")
+
+
 def belt(x0: float, x1: float, y: float) -> str:
     """A belt: data on its way from x0 to x1 (either way round). The chevrons
     point the way it runs, so direction never rests on colour."""
@@ -374,10 +392,24 @@
 
 # --- frames from a gdb recording -----------------------------------------------
 
+ELEMENT = re.compile(r"(\w+)\[(\d+)\]$")
+
+
+def local(loc: dict, name: str) -> dict | None:
+    """gdb's record of a variable, or {"v": ...} for one element when name reads
+    "a[2]": an array's chests are its elements. None when it does not exist yet."""
+    found = ELEMENT.match(name)
+    if not found:
+        return loc.get(name)
+    arr, i = loc.get(found.group(1)), int(found.group(2))
+    return {"v": arr["v"][i]} if arr and i < len(arr["v"]) else None
+
+
 def chest_frames(steps: list, chests: list[tuple[str, str]], extra: Callable[[int | None, dict, dict], dict],
                  value: Callable[[str, dict], str] | None = None) -> dict:
     """A gdb recording as frames over chests. Each chest shows its variable's
-    value, ghost before the variable exists and new (a blue outline) where the
+    value, or one element's for a chest named "a[2]",
+    ghost before the variable exists and new (a blue outline) where the
     last line changed it; the line about to run is highlighted. extra(ran,
     before, after) adds the rest of a state, such as its note: ran is the line
     that just ran, None at the start, and before and after map each chest's
@@ -386,7 +418,8 @@
     states, prev, ran = {}, {}, None
     for i, step in enumerate(steps):
         loc = step["stack"][0]["locals"] if step["stack"] else {}
-        shown = {name: value(name, loc[name]) if value else loc[name]["v"] for name, _ in chests if name in loc}
+        found = {name: rec for name, _ in chests if (rec := local(loc, name)) is not None}
+        shown = {name: value(name, rec) if value else rec["v"] for name, rec in found.items()}
         st: dict = {"out": {"t": step["out"]}}
         for name, key in chests:
             if name not in shown:
--- drill/shell.html
+++ drill/shell.html
@@ -343,6 +343,12 @@
 .plate .train.ghost { opacity: 0 }
 .plate .route { fill: none; stroke: var(--accent); stroke-width: 3; stroke-dasharray: 6 6; opacity: 0; transition: opacity var(--quick) }
 .plate .route.on { opacity: 1 }
+.plate .ins { transition: transform .7s var(--spring), opacity var(--quick) }
+.plate .ins .base { fill: var(--stone); stroke: var(--ink); stroke-width: 2.5; transition: stroke var(--quick), stroke-width var(--quick) }
+.plate .ins .arm, .plate .ins .hand { fill: var(--ink) }
+.plate .ins.on .base { stroke: var(--accent); stroke-width: 5 }
+.plate .ins.ghost { opacity: .28 }
+.plate .spot { fill: none; stroke: var(--muted); stroke-width: 2; stroke-dasharray: 5 5 }   /* floor past an array's end */
 .plate .lamp.ghost { opacity: .2 }
 .plate .lamp { transition: opacity var(--quick) }
 .plate .dot { fill: var(--lamp-off); transition: fill var(--quick) }
--- gen_plates.py
+++ gen_plates.py
@@ -228,7 +228,8 @@
                     raise ProofError(f"code {ci}: gcc refused it without {refusal!r}:\n{clean(err)[:400]}")
                 rec["error"] = clean(err)
             elif proof.sanitized(ci):
-                rec["report"] = report_lines(VD.sanitizer_report(src, stdin))
+                only = proof.sanitized(ci)
+                rec["report"] = report_lines(VD.sanitizer_report(src, stdin, only if isinstance(only, str) else None))
                 if not rec["report"]:
                     raise ProofError(f"code {ci}: the sanitizers reported nothing")
             else:
--- verify_drill.py
+++ verify_drill.py
@@ -170,12 +170,15 @@
     return None
 
 
-def sanitizer_report(src: str, stdin: str = "") -> str:
-    """Build with gcc and both sanitizers, run, and return what the run wrote to stderr."""
+def sanitizer_report(src: str, stdin: str = "", only: str | None = None) -> str:
+    """Build with gcc and both sanitizers, run, and return what the run wrote to stderr.
+    only names one sanitizer instead, "address" as the error cards build: with
+    both, UBSan's index check stops an out-of-bounds write before ASan sees it."""
+    san = [f"-fsanitize={only}", *SAN[1:]] if only else SAN
     with tempfile.TemporaryDirectory() as tmp:
         c, exe = Path(tmp) / "p.c", Path(tmp) / "p"
         c.write_text(src)
-        b = subprocess.run(["gcc", *FLAGS, *SAN, str(c), "-o", str(exe), "-lm"], capture_output=True, text=True, timeout=60)
+        b = subprocess.run(["gcc", *FLAGS, *san, str(c), "-o", str(exe), "-lm"], capture_output=True, text=True, timeout=60)
         if b.returncode:
             return "<did not compile> " + b.stderr
         try:
```

### C2–C9

Each follows the nine steps, with its round's table in
`PLAN-c-drill-machines.md` § Plate map as the spec and its kit work from the
table above as step 2. Before step 3, the session writes the round's plate list
in this file, as C1's is written: section, plate id, kind, size, proof, and
coordinates checked against the layout rules. That list is the batch's first
deliverable; plates are coded from it.

### C2 · r07 — functions

Written 2026-12-10, 03:20, from recordings run in the scratch build.

**Kit, in this order.**

1. **A declaration line counts as run only when its frame moves on from it.**
   `gen_steps.py`'s `trace_full` marked a line as run when the step on it was
   recorded, so while `next_ticket()` ran, main's `a` in
   `int a = next_ticket();` showed `32767`: stack junk with no fill pattern, a
   value on a plate that no run produced (A5). The line is now held as pending
   and added when its own frame is next on top. Check: `--selftest` passes, and
   all 23 recordings in `runs.json` re-record byte-identical.
2. **`lookup(step, "main:x")`** in `machines.py`: a chest reads its variable
   from the innermost frame of the named function, so main's chests stay on the
   plate while a callee runs, and the callee's are `ghost` once it returns.
   `chest_frames` uses it; a name with no `fn:` reads the innermost frame, as
   before. Check: `54 plates: identical`.

**Plates.** 17 tiles wide; sizes in tiles.

| Section | Plate | Kind, size | Proof | Recorded |
|---|---|---|---|---|
| 1 | r07.call | frames, 9 | the lesson's banner program | 10 steps; main → print_banner → main twice |
| 2 | r07.define | static, 9 | `add` and `printf("%d\n", add(5, 3));` | `8` |
| 3 | r07.return | pick, 7 | the lesson's factorial and half programs; `int r = print_banner();` | `5! = 120`; `3.0 4.0`; gcc: "void value not ignored as it ought to be" |
| 4 | r07.proto | pick, 8 | the lesson's sum program; the same without the prototype; `sum` defined above main | `Sum = 13`; gcc: "implicit declaration of function 'sum'"; `Sum = 13` |
| 5 | r07.value | frames, 10 | the lesson's interchange program | 10 steps; interchange's x, y swap, main's stay 10 and 5 |
| 6 | r07.locals | frames, 6 | the lesson's loop-body cell | 22 steps; x torn down at every pass's end; `0000` |
| 7 | r07.global | pick, 10 | the lesson's my_proc program; the same with `int A = 2;` local in my_proc | `A = 0 A = 2`; `A = 0 A = 1` |
| 8 | r07.static | frames, 10 | the lesson's next_ticket program; the same without `static` | 15 steps; `1 2 3`; `1 1 1` |
| 9 | r07.arrays | pick, 11 | the lesson's double_all program; `sizeof` in main and inside; `double_one(v[2])` | `2 4 6 8`; `16` and `8` with [-Wsizeof-array-argument]; `1 2 3 4` |
| 10 | r07.lib | static, 9 | the lesson's getchar cell, stdin `Hi!`; a program calling `gets` | `Ij"`; gcc: "implicit declaration of function 'gets'" |
| 11 | r07.build | static, 9 | the lesson's gcd program; the same printing the two inner calls | `5`; `10 5` |

The machines, with coordinates in SVG units:

- **r07.call** — frame "main" at (4, 4), 184 × 208, holding five units
  x 12–176, y = 36 + 34i, 28 high, one per statement of main. Frame
  "print_banner" at (236, 36), 168 × 176, holding one tall unit x 244–396,
  y 68–204, labelled with its printf. Four straight dust lines from main's
  units to the callee, at y 84 and 152 (calls, from lines 11 and 13) and
  y 118 and 186 (returns, to the statement after each call), lit on that jump.
  The callee frame is `ghost` while print_banner is not on gdb's stack. The
  readout prints the stack, innermost first.
- **r07.define** — chests a and b at (8, 40) and (8, 124), 56 × 52, holding
  the call's 5 and 3 as written, each on its own belt into the unit "a + b" at
  x 160–280, y 40–176, and on to a sign at x 316–400 holding the printed 8. The
  header as a recipe card over the unit, at y 4–34. Labels "body" and "returns"
  under the unit and the sign. (Drawn 6 tiles high first: two chests side by
  side read as if only b fed the unit.)
- **r07.return** — an input chest at (8, 60), a unit 200 wide at x 104
  labelled with the picked header, a belt out to a sign at x 340–400. The port's
  type over the belt. For void: the chest and its belt `gone`, the port `ghost`, a stone
  block at the port, the unit `halt`.
- **r07.proto** — the file as three rows, x 8–280, y 24 + 52r, 44 high, read
  top to bottom: the rows' texts change with the pick; an absent row is
  `ghost`; main's row is `halt` when gcc refuses it. gcc's bots (a funnel unit)
  at x 300–400 and an alarm lamp under them.
- **r07.value** — frame "interchange" on top, (4, 4), 400 × 108: chests x, y,
  temp at x 48, 168, 288, y 32. Frame "main" under it, (4, 124), 400 × 108:
  chests x, y at x 48, 168, y 150. Dust from each of main's chests up to the
  callee's of the same name, lit on the call step. Names prefixed `main:` and
  `interchange:`.
- **r07.locals** — chest i at (24, 60). Frame "loop body" at (120, 8),
  280 × 128, with chest x at (232, 48): `ghost` at the end of each pass.
  gdb never records the 1 that `x++` makes: the pass ends before the next step,
  and the note says so.
- **r07.global** — the global chest A at (176, 8). Frames "main" at
  (8, 96) and "my_proc" at (212, 96), each 188 × 136. Dust from each frame up to
  A, my_proc's lit only when it writes the global. In the local option, a chest
  A inside my_proc at y 152, holding the initialiser's 2 as written. A shows the
  value the last printf printed.
- **r07.static** — frame "next_ticket" at (8, 8), 272 × 92, `ghost` between
  calls, with one unit inside. The static chest n outside it at (312, 28),
  bolted down by four bolts beside its sides: it shows gdb's value while next_ticket runs and keeps the last
  one between calls; before the first call, the initialiser's 0 as written.
  Frame "main" at (8, 116), 392 × 116, with chests a, b, c at x 24, 132, 240,
  y 148. Dust from the callee down to a, b and c, lit on each return.
- **r07.arrays** — the callee's frame on top, (8, 8), 392 × 116, its name
  picked: a card "int a[]" naming v's first stop (asserted equal to the
  callee's `a`), and chest n; or, for `double_one`, a chest x holding the copy.
  Frame "main" under it, (8, 136), 392 × 112, named at (356, 158), right of
  centre, clear of the line from v[2]; chests v[0]–v[3] at x = 24 + 64k, y 168.
  Both frames are drawn first, so the lines run over them. `sizeof` labels at the right of each frame for the
  sizeof pick.
- **r07.lib** — keys H, i, ! on a belt into units getchar, "c + 1",
  putchar, and a sign holding the printed `Ij"`. Under them, a halted unit
  "gets" and an alarm lamp.
- **r07.build** — chests n1–n4 at x 24 + 96k, y 8, holding the initialisers
  as written. Two gcd units under the pairs, each with the value the second
  code printed; one gcd unit under both, and a sign holding the printed 5.

Layout rules: every chest is 52 high or more, every frame holds its chests'
names, and each label with a space in it has 15 units to the next.

### C3 · r08 — pointers

Written 2026-12-10, from probe runs in the scratch build.

**Kit, in this order.**

1. **`spot()` moves from `r06.py` into `machines.py`.** r08.null draws stop 0
   as the same dashed place where no chest stands. Check: `65 plates: identical`.

**Plates.** 17 tiles wide; sizes in tiles. r08.deref is already placed.

| Section | Plate | Kind, size | Proof | Probe recorded |
|---|---|---|---|---|
| 1 | r08.address | static, 8 | the lesson's first cell, traced | `1 4 8` bytes; gdb: a, b, e at stops 1000, 1001, 1005, one row of 13 bytes |
| 2 | r08.vars | static, 10 | the lesson's `xyz` cell, traced; `int* p, q;` printing both sizes, traced | p's card names xyz's stop (1000); p at 1004; `8 4` |
| 3 | r08.deref | frames, 9 | placed | — |
| 4 | r08.null | pick, 9 | `int *p; *p = 5;` · `int *p = NULL; *p = 5;` under ASan alone · the lesson's NULL test; all traced | ASan `SEGV on unknown address` twice; gdb: p `?`, then `0`; gcc: "'p' is used uninitialized"; `nothing to point at yet` |
| 5 | r08.swap | frames, 11 | the lesson's swap program | 11 steps; cards x, y name a's and b's stops; `5 10` |
| 6 | r08.scale | pick, 9 | `T a[3]` and `T *p = a` for char, int, double, printing the byte distance to `p + 1` and `p + 2` | `1 2`, `4 8`, `8 16` |
| 7 | r08.arrays | pick, 9 | the distance row of `x[5]`; the lesson's `x[i]` line for i = 0, 2, 4, plus the byte distance to `x + i`; `x++` | `0 4 8 12 16`; `1 1 1 1` · `3 3 3 3` · `5 5 5 5`; gcc: "lvalue required as increment operand" |
| 8 | r08.incr | pick, 10 | the distance row of `a[3]`; `int v = E;` for the lesson table's four rows, printing v, p's distance and the row | `5 4 \| 5 10 15` · `5 0 \| 6 10 15` · `6 0 \| 6 10 15` · `10 4 \| 5 10 15` |
| 9 | r08.dangle | static, 10 | the lesson's `bad()`, called from a main that keeps p, traced | gcc: "function returns address of local variable"; gdb: x = 5 in bad; p = 0 after the call |
| 10 | r08.pp | frames, 9 | the lesson's pointer-to-pointer cell | 6 steps; x, p, pp at 1000, 1004, 1012; `9 9 9` |

The machines, with coordinates in SVG units:

- **r08.address** — one row of byte slots, 24 wide, from x 72, y 40, 32 high:
  each variable one wood block over its bytes, a notch at each byte boundary,
  its printed content inside. Under each block, centred: its name (y 96), its
  type (y 120), its stop (y 144), its size from the output (y 168), with row
  heads at x 8. A byte no variable holds is a dashed slot; refused past 13.
- **r08.vars** — frame "p = &xyz;" (8, 8, 236, 224): chest xyz at (24, 44)
  and card p at (156, 44), both 60 × 66; a rail at y 210 with each one's stop.
  Frame "int* p, q;" (256, 8, 144, 224): card p at (264, 44) and chest q at
  (332, 44), gdb's `?` in each, the sizes "8 bytes" (y 160) and "4 bytes"
  (y 184) on rows of their own.
- **r08.null** — options "int *p;", "p = NULL", "test p"; the lesson's prose
  says `ptr`, the plate says `p` throughout. Card p at (8, 20). A rail at
  y 150; stop 0 at x 150 over a dashed spot, and a stop "?" at x 330 over
  another. A train under the card, moved to the stop the card names; for the
  test, it stays. At y 186, an alarm lamp "ASan stopped the run" (x 24) and a
  lamp "p == NULL" (x 252), lit only for the test.
- **r08.swap** — frame "swap" (4, 4, 400, 124): cards x and y at (48, 32) and
  (168, 32), chest t at (288, 32). Frame "main" (4, 140, 400, 112): chests a
  and b at (48, 168) and (168, 168), "a: stop 1000" and "b: stop 1004" at
  x 248. Dust from each card's left side down to its chest, lit on the call
  and on each line that goes through that card.
- **r08.scale** — options "char", "int", "double". Cards "p", "p + 1",
  "p + 2" at x 40, 172, 304, y 28, labels above. Byte row at y 150, byte b at
  x 12 + 16b; each type's three elements one group, `gone` when not picked.
  Dust from card k down to its element's first byte, bending at y 108, 120,
  132, so no two cross. Ticks under every byte, "1 tick = 1 byte" at y 212.
- **r08.arrays** — options "x[0]", "x[2]", "x[4]", "x++". A unit "x + i" at
  (8, 8), a belt to a sign holding the stop. Chests x[0]–x[4] at
  x 56 + 70k, y 56; stops at y 184, rail at y 198, a train from x[0]'s stop to
  x[i]'s. For x++ the unit is `halt` and gcc's line shows.
- **r08.incr** — options the four expressions. Card p at (8, 24); chests
  a[0]–a[2] at x 122 + 96k, y 24, 60 × 66; stops at y 166, rail at y 180, a
  train at the chest p names after the line. A sign "v =" at (120, 196) holds
  what the expression handed out.
- **r08.dangle** — frame "bad" (8, 8, 392, 104), ghost: chest x holding 5,
  "stood at stop 1000". Frame "main" (8, 124, 392, 112): card p holding gdb's
  0, and "gcc wrote 0 on the card:" / "NULL, not the dead stop 1000".
- **r08.pp** — r08.deref's layout: chest x, cards p and pp at stops in
  address order (asserted: p between). Routes pp to p and p to x, lit on
  `**pp = 9`, and the train "**pp" moving from pp's stop to x's.

Changes from the plate map: r08.incr shows the lesson table's four rows, not
three; r08.arrays adds `x++`, the lesson's first exam difference; r08.dangle
shows gcc's real behaviour, NULL on the card, recorded by gdb.

### C4 · r09 — searching and sorting

Written 2026-12-10, 17:20, from probe recordings run in the scratch build.

**Kit.** None. The parts exist: chest, inserter, spot, lamp, sign, and r03's
`ptr` marker for low and high; `lookup()` reads main's array while a callee
runs.

**Plates.** 17 tiles wide; sizes in tiles.

| Section | Plate | Kind, size | Proof | Probe recorded |
|---|---|---|---|---|
| 1 | r09.linear | frames, 9 | the lesson's find program, traced | 30 steps; gcc runs `find(a, 6, 5)` first, 6 looks, then `find(a, 6, 16)`, 4 looks; `3 -1` |
| 2 | r09.binary | frames, 12 | the lesson's bin_search program, traced | 61 steps; gcc runs the calls right to left: 21, 27, 14; `2 7 -1` |
| 3 | r09.trace | frames, 8 | the lesson's tracing cell, traced | 42 steps; the lesson's eight lines |
| 4 | r09.select | frames, 13 | the lesson's selection_sort program, traced | 68 steps; `11 12 22 25 64` |
| 5 | r09.bubble | frames, 12 | the lesson's bubble_sort program, traced | 70 steps; `1 2 4 5 8 \| 3 passes` |
| 6 | r09.insert | frames, 12 | the lesson's insertion-sort cell, traced | 63 steps; `1 2 3 4 5 6` |
| 7 | r09.compare | static, 9 | the three sorts, each counting its comparisons through one `greater()`, on three 8-item rows: sorted, reversed, shuffled | `28 7 7`, `28 28 28`, `28 25 19` |

Section 8, the deck's two bugs, gets no plate, as the plate map says.

The machines, with coordinates in SVG units:

- **r09.linear** — chest key at (8, 24) and chest i at (8, 120), 64 × 56,
  read from find's frame, `ghost` while find is not running. Chests
  a[0]–a[5] at x = 96 + 52k, y 104, 48 × 56, read as `main:a[k]`. An
  inserter at cx = 120 + 52i, cy 72, no label, `on` when the next line reads
  a[i]. A lamp "a[i] == key" at (384, 28), s 24, its text end-anchored at
  x 364, lit when the if was true. The note names gcc's order: C leaves the
  order of a call's arguments open.
- **r09.binary** — top row: chests key, low, mid, high at x 8, 68, 128, 188,
  y 4, 52 × 52, from bin_search's frame, ending at 240, clear of the lamp's
  label. A lamp "a[mid] == key" at (384, 28), its text end-anchored at x 364.
  Row: chests a[0]–a[7] at x = 12 + 49k, y 128, 44 × 56, `ghost` outside
  low..high. An inserter at mid, cx = 34 + 49·mid, cy 96, no label. Under
  the names (y 201), two `ptr` arrows pointing up at y 210–226: low 9 units
  left of a chest's centre, high 9 right, labels moving with them on two rows
  (y 244 and 266), so both fit when low == high.
- **r09.trace** — top row: chests k, low, high, mid, found at x = 8 + 80c,
  y 8, 72 × 52. Row: cells A[0]–A[7] at x = 12 + 49k, y 112, 44 × 36,
  `ghost` outside low..high, `new` at mid; "[k]" under each at y 168.
  Readout: the listing, a trace table with one row per printf of the loop,
  filled from gdb's low, high, mid and A[mid], and one row per result line in
  a result column (the build refuses a `colspan`).
- **r09.select** — top row: chests i, j, pos, t at x 8, 88, 168, 248, y 4,
  64 × 52, from selection_sort's frame (main has an `i` of its own). Row:
  chests a[0]–a[4] at x = 24 + 76k, y 152, 56 × 56, `main:a[k]`. Inserters
  i and j on one rail at cy 122, 15 units left and right of a chest's
  centre, labels at y 100. A `ptr` arrow under a[pos] (y 234–250), "pos" to
  its right. A lamp "a[j] < a[pos]" at (24, 284), its text at x 44.
- **r09.bubble** — top row: chests i, j, t, swapped, passes at
  x = 8 + 80c, y 4, 64 × 52. Row: chests a[0]–a[4] at x = 40 + 72k, y 152,
  56 × 56. Inserters "j" and "j + 1" at cx = 68 + 72j and 72 further, cy
  122, moving together. A lamp "a[j] > a[j + 1]" at (24, 264) with its text
  at x 44, lit when the swap runs next.
- **r09.insert** — top row: chests i, key, j at x 8, 88, 168, y 4, 64 × 52.
  Row: a dashed spot "a[-1]" at x 16, then chests a[0]–a[5] at
  x = 72 + 56k, y 152, 48 × 56. An inserter "j" at cx = 96 + 56j, cy 122:
  over the spot when j is −1. Two lamps at y 264: "j >= 0" (x 24) and
  "a[j] > key" (x 200), the second `ghost` when j >= 0 failed, so a[j] was
  never read.
- **r09.compare** — a 3 × 3 grid of signs, 80 × 40, at x = 136 + 92c,
  y = 40 + 52r. Column heads "sorted", "reversed", "shuffled" at y 28; row
  heads "selection", "bubble", "insertion" end-anchored at x 124, and
  "comparisons between two elements" at y 208. Readout: the three input rows
  as written, the output, a legend. No count is typed in the caption.

Lamps: every lamp above changes in some step. A ptr arrow, a marker and a
lamp's text are checked against the 15-unit rule like any label. Text rows
need 22 units between baselines, not 19: the first check pass failed 2,300
times, nearly all on labels 19 units under a chest's name, on a lamp's text
laid over a chest, and on a lamp's rays over a chest's name.

### C5 · r10 — strings

Written 2026-12-10, from probe recordings run in the scratch build.

**Kit.** None. The parts exist: chest, cell, card, sign, unit, inserter, lamp,
spot, group, bolts (r07). gdb records a char array as `"83 'S'"` per byte and
`?` for a byte never written, so every letter chest reads gdb's glyph and byte;
a space shows as `·`, as in r02.printf.

**Plates.** 17 tiles wide; sizes in tiles. Proofs are the lesson's own cells,
read from `learn/r10.html` as r09's are, except where the column says not.

| Section | Plate | Kind, size | Proof | Probe recorded |
|---|---|---|---|---|
| 1 | r10.what | static, 11 | the lesson's `city` cell, plus `char dob[] = "12-10-1975";` and its `sizeof`; traced | city: C a l c u t t a, then `\0` in [8]–[14]; `11` |
| 2 | r10.size | pick, 11 | the lesson's two cells as three codes, `a[20]`, `b[]`, `"ab\0cd"`, each printing `sizeof` and `strlen`; traced | `20 5`, `6 5`, `6 2` |
| 3 | r10.io | pick, 12 | the lesson's `scanf` and `fgets` cells, stdin `Ada Lovelace`; traced | first: A d a `\0`, then `?`; line after fgets: 12 letters, `\n`, `\0`; after the cut, `\0` in [12] |
| 4 | r10.walk | frames, 14 | the lesson's Satyanarayana cell | 50 steps; `Length = 13, a's = 6` |
| 5 | r10.lib | pick, 11 | the lesson's name1 and name2 cell, one recording; each pick is the state after one line | name1 `Amit ·`, name2 `Roy`, name1 `Amit Roy`, `8`; name1[10]–[19] `?` throughout |
| 6 | r10.cmp | pick, 12 | the lesson's `str1 == str2` cell, traced; `char w1[] = "Zoo", w2[] = "apple";` and `strcmp(w1, w2) < 0`, traced (not a lesson cell: the lesson's line holds four comparisons) | str1 and str2 at stops 1000 and 1006; `Unequal Equal` with [-Warray-compare]; `1` |
| 7 | r10.literal | static, 10 | the lesson's `char *p` cell; `s[] = "abc"` and `*p = "abc"` with `s[0] = 'x'` and both `sizeof`s, traced; `p[0] = 'x'` under ASan alone | `abc bc c`; `xbc 4 8`; ASan `SEGV on unknown address` |
| 8 | r10.mine | frames, 13 | the lesson's my_strlen and my_strcpy program | 27 steps; the copy loop is one line, so gdb runs it in one step; my_strlen steps 6 and 7 eight times; `pointer 7` |
| 9 | r10.ctype | pick, 10 | the lesson's ctype program; and a program that prints, for `"R2-D2 says hi"`, one digit per letter for `isalpha`, `isdigit`, `isspace`, then the `toupper` of each letter (not a lesson cell: the lesson prints counts only) | `8 2 Q`; one line per test |

Section 10, the deck's exercises, gets no plate, as the plate map says.

The machines, with coordinates in SVG units:

- **r10.what** — the code line at (12, 18), start-anchored. Chests city[0]–[7]
  at x = 12 + 48k, y 28, 44 × 52; city[8]–[14] at the same x, y 150. Each
  chest's name `[k]` under it (y 97 and 219), its byte from gdb under that
  (y 119 and 241). Readout: the listing, the output, a legend.
- **r10.size** — options `a[20]`, `b[]`, `"ab\0cd"`. Chests [0]–[9] at
  x = 12 + 39k, y 36, 36 × 52, and [10]–[19] at the same x, y 128; each in a
  group, `gone` past the array's size. Indexes under them (y 105, 197). Per
  option, a bracket over the letters strlen counted (bar y 24, tips 30), with
  "strlen counts these" at y 16, `gone` for the other options. Signs at y 214,
  40 high: "sizeof" (8–200) and "strlen" (208–400), from the output.
- **r10.io** — options `scanf %19s`, `fgets`, `cut at \n`. Keys A d a · L o v
  e l a c e ⏎ at x = 9 + 30k, y 8, 28 × 36; a key is `gone` once the read has
  taken it. A unit at (8, 60), 392 × 36, labelled with the picked call. Chests
  [0]–[6] at x = 12 + 56k, y 116, 48 × 52, and [7]–[13] at the same x, y 200,
  holding gdb's bytes after the call, `new` where the call changed them.
- **r10.walk** — top row: chests i, length, count at x 8, 80, 152, y 4,
  64 × 52. Lamps "name[i] != '\0'" at (384, 20) and "name[i] == 'a'" at
  (384, 52), s 24, text end-anchored at x 364, y 25 and 57. Chests name[0]–[6]
  at x = 12 + 56k, y 126, 48 × 52; name[7]–[13] at the same x, y 246. An
  inserter at cx = 36 + 56(i mod 7), cy 96, and 120 lower for the second row,
  `on` when the next line reads name[i]. The `'\0'` lamp is lit when the check
  was true; the `'a'` lamp when the if was.
- **r10.lib** — options the four lines: `strcpy(name1, "Amit ")`,
  `strcpy(name2, "Roy")`, `strcat(name1, name2)`, `strlen(name1)`. "name1, the
  first 10 of its 20 chests" at (12, 18); chests name1[0]–[9] at x = 12 + 39k,
  y 26, 36 × 52. A unit at (8, 112), 392 × 40, labelled with the picked line.
  "name2" at (12, 180); chests name2[0]–[9] at y 188. Values from gdb in the
  step after the picked line, `new` where that line changed them. The build
  refuses a run in which name1[10]–[19] are not `?` in every step.
- **r10.cmp** — options `str1 == str2`, `strcmp(str1, str2)`,
  `strcmp("Zoo", "apple")`. Row heads at x 8, start-anchored: the name at
  y + 22 and "stop N" at y + 44. Rows of 6 chests at x = 104 + 48k, 44 × 52, at
  y 32 and 150; past a word's end, `gone`. Dust from each top chest down to
  the one under it (y 108–146), lit for every pair strcmp compared, up to the
  first difference or the `'\0'`. A unit at (152, 236), 248 × 36: "compares
  1000 and 1006" or "compares letters". A lamp at (24, 254) with the result's
  name at x 44.
- **r10.literal** — frame "char s[] = "abc";" (8, 8, 192, 224): chests s[0]–[3]
  at x = 16 + 44k, y 52, 40 × 52, holding gdb's x b c `\0`; "sizeof s: 4" at
  y 160; "s[0] = 'x': fine" at y 196. Frame "char *p = "abc";" (208, 8, 192,
  224): card p at (216, 44) holding gdb's `"abc"`; a sign at (292, 52), 100 × 40,
  "abc", bolted by four bolts; "sizeof p: 8" at y 160; an alarm lamp at
  (226, 196), lit, with "p[0] = 'x' fails" at x 244.
- **r10.mine** — the literal "pointer" as eight cells at x = 12 + 39k, y 24,
  36 × 36, letters as written and `\0`; a rail at y 84, the train "src" on it.
  Chests buf[0]–[9] at x = 12 + 39k, y 120, 36 × 52; a rail at y 214, the
  trains "dst" and "s" on it. A train stands under the byte its pointer names:
  gdb's address, less the row's first. Chest n at (8, 248), 64 × 52, from
  my_strlen's frame. The build refuses a run in which buf[10]–[15] are not `?`
  at the end.
- **r10.ctype** — options `isalpha`, `isdigit`, `isspace`, `toupper`. A unit at
  (8, 8), 392 × 36, labelled with the test. Chests at x = 9 + 30k, y 60,
  28 × 52, holding the string's 13 letters. A lamp under each at y 132, s 20, no
  rays, lit where the test printed 1. For toupper the lamps are `gone`, and a
  second row of chests at y 160 holds what toupper handed back, `new` where it
  differs. `'-'` passes no test: its lamp is named steady.

Layout rules: every chest is 52 high or more and every chest holding `\0` is
34 wide or more; text rows sit 22 units apart; each label with a space in it
has 15 units to the next.

### C6 · r11 — recursion

Written 2026-12-10, 18:40, from probe recordings run in the scratch build.

**Kit, in this order.**

1. **A stack of frames.** `lookup("fact#k:n")` in `machines.py` reads the
   k-th call of `fact` counted from the outermost, so each call's chests keep
   one row while deeper calls are built over it; `calls(step, "fact")` gives
   the stack's height. `chest(..., name=None)` draws no name: chests in a
   stack row sit under one column head, and a name under each would cross its
   row's frame line. Check: `90 plates: identical`, and a four-frame test
   stack reads `fact#0:n` 4, `fact#2:n` 2, `fact#3:n` absent.
2. **ASan's stack-overflow report** needs no code. Probe: the deck's three
   never-ending recursions under `sanitize="address"` each print
   `ERROR: AddressSanitizer: stack-overflow` and a `SUMMARY:` line in 0.11 s,
   and `report_lines()` keeps both. gcc -Wall warns on the first only:
   "infinite recursion detected [-Winfinite-recursion]".

**Plates.** 17 tiles wide; sizes in tiles. Proofs are the lesson's cells,
read from `learn/r11.html`, except where the column says not.

| Section | Plate | Kind, size | Proof | Probe recorded |
|---|---|---|---|---|
| 1 | r11.fact | frames, 10 | the lesson's `fact`, with main printing `fact(4)` only (not the lesson's main: its `fact(10)` builds eleven machines) | 19 steps; five calls, n = 4 down to 0; `24` |
| 2 | r11.stack | frames, 14 | the lesson's `fact(n, depth)` cell | 24 steps; each call's n, depth and r; the eight lines |
| 3 | r11.steps | static, 11 | the lesson's digit_sum cell; the same printing `digit_sum(573254)`, `573254 / 10`, `573254 % 10`, `digit_sum(573254 / 10)` | `26 14`; `26 57325 4 22` |
| 4 | r11.order | pick, 10 | the lesson's down and up cell; each pick reads its half of the one output | `4 3 2 1 \| 1 2 3 4` |
| 5 | r11.fib | static, 10 | the lesson's fib cell; the same fib printing `depth n` at each call (not a lesson cell: the tree is drawn from it) | `fib(5) = 5 in 15 calls`; 15 lines, preorder |
| 6 | r11.gcd | frames, 14 | the lesson's gcd cell, traced; the deck's definition calling `gcd(6, 3)`, traced and under both sanitizers | 18 steps, gcc runs the calls right to left: `3 3 7`; 9 steps, gcd(6, 3), gcd(0, 3), then `runtime error: division by zero` |
| 7 | r11.count | pick, 9 | the lesson's `get` cell with `get(n)` read from stdin, n = −2 to 6 | `1 1 1 3 5 7 11 17 25` |
| 8 | r11.never | static, 11 | the deck's three: no base case, `badFactorial(4)`; a step of 2 past `x == 0`, `count_down(5)`; a base case at 1, `fact(0)`; ASan alone | three `stack-overflow` reports; gcc warns on the first |
| 9 | r11.loop | static, 10 | the lesson's fib cell and its loop cell; fib(25) printing its deepest stack (not a lesson cell) | `242785 calls`; `75025`; `75025 25` |

The machines, with coordinates in SVG units:

- **r11.fact** — main's unit at (8, 196), 392 × 32, labelled with its call.
  Call k of fact (k = 0 outermost) a unit at x 8 + 40k, y 158 − 38k,
  392 − 80k wide, 32 high: each copy smaller and built on top of its caller.
  Its label reads `fact(n)` with gdb's n; `ghost` before it is built and
  after it returns; `on` while it runs. The note names the base case's
  `return 1` as written and no value gdb did not record.
- **r11.stack** — column heads n, depth, r at y 20. Rows, bottom up: main
  (4, 288, 400, 40); call k at (4, 220 − 64k, 400, 60), each a frame named at
  x 16 with chests n, depth, r at x 96, 176, 256, y + 4, 64 × 52, no names,
  and a status text end-anchored at x 392: "running" or "waiting". A row is
  `ghost` until its call is built and after it returns.
- **r11.steps** — chest n at (8, 24), 80 × 52. Belts along y 50 into a unit
  "n / 10" at (112, 32, 80, 36), then a sealed unit "digit_sum" at
  (216, 24, 100, 52), then a sign (340, 32, 60, 36) holding the second run's
  `22`. Under the chest, an L belt into a unit "n % 10" at (112, 148, 80, 36),
  then a sign holding `4`, into a unit "+" at (340, 148, 60, 36), which also
  takes a belt down from the 22 sign; a belt down to a sign (340, 212) holding
  `26`. Labels "step 1", "step 3", "step 4" by their units (bare digits read
  as values beside the 4 sign); step 2, the base case, in the readout.
- **r11.order** — options "before the call" and "after the call". Rows, bottom
  up, n = 4 to 1 at y 196 − 44i, frames 300 × 40, labelled `down(4)` or
  `up(4)`; the call with n = 0 at y 20, "returns at once". A sign at
  (320, y + 2), 80 × 36, holding the number that call printed, and "printed
  1st" … "4th" left of it, read from the output's order.
- **r11.fib** — fib(5)'s call tree from the preorder lines: 15 units,
  44 × 28, at y 8 + 48d for depth d; leaves 51 apart, a parent over its
  children's middle; each labelled with its n. Unlit dust from parent to
  child. A band behind each subtree whose call already ran earlier, outer
  repeats only.
- **r11.gcd** — r11.stack's rows with chests a and b, up to four calls. The
  deck's run follows the lesson's in the same frames: its m and n shown in the
  a and b chests, the column heads renamed, its own listing lit. An alarm lamp
  in main's row at (200, 308), lit at the crash, "division by zero" at x 218.
- **r11.count** — a tally counter: "calls" at y 28, the printed count in
  40 px text at y 84. Signs (8, 140), (148, 140), (288, 140), 112 × 40:
  "1" (the `calls++` of this call, as written), get(n − 1)'s printed count,
  get(n − 3)'s printed count; "+" between them; under each, at y 204, "this
  call", `get(5)`, `get(3)`. The build asserts the three signs and the count
  agree, so the plate shows no sum that C did not print.
- **r11.never** — a dashed limit line at y 48, "height limit" at y 36. Three
  towers at x 8, 140, 272, each 128 wide, of slabs 14 high from y 212 up to
  the line. "no base case", "skips it", "too high" under them at y 236.
  Readout: each mistake's lines, gcc's warning, ASan's summary.
- **r11.loop** — left: a tower of as many slabs as the run's deepest stack
  printed, with "deepest" and "calls" signs from the runs; right: one clock
  unit and a sign holding the loop's printed `75025`.

Changes from the plate map: r11.gcd shows the deck's definition dying of
division by zero, as the lesson says and the probe recorded, not climbing past
the height limit: every path of that definition ends with a `% 0`, so it never
recurses deep. ASan's stack-overflow report is on r11.never only. r11.count
counts the lesson's `get`, the section's own example, not `fib`: r11.fib and
r11.loop already print fib's counts.

Layout rules: every chest is 52 high or more; text rows sit 22 units apart;
each label with a space in it has 15 units to the next; rows in a stack of
frames name their chests in one head row.

### C7 · r12 — structures

Written 2026-12-10, 19:00, from probe runs in the scratch build.

**Kit, in this order.**

1. **A compartment chest.** `layout_probe(defn, tname, members)` in
   `machines.py` writes a whole program that prints `size N`, then
   `member offset size` per member, from `sizeof` and `offsetof`;
   `layout(out)` reads that output back. `compartments(x, y, k, lay, values,
   bw, h, names, cls)` draws one chest with a window per member at its offset,
   `bw` units a byte, a notch per byte, and each byte no member holds as an
   empty dashed slot (`.gap`). Member names go under the chest, or over it
   when a name would run into the one before; no room either side refuses
   the build. Overlapping members are a union and are refused. `cls="plan"`
   draws a blueprint in outline. Check: `99 plates: identical`; struct A's
   chest draws 14 gap slots and struct B's 6; a union's layout is refused.

**Plates.** 17 tiles wide; sizes in tiles. Proofs are the lesson's cells,
read from `learn/r12.html`, plus a layout probe wherever a chest is drawn.

| Section | Plate | Kind, size | Proof | Probe recorded |
|---|---|---|---|---|
| 1 | r12.define | static, 9 | the lesson's `struct student`; its layout probe | `size 52; name 0 30; roll_number 32 4; total_marks 36 4; dob 40 11` |
| 2 | r12.init | pick, 9 | the lesson's s1 and s2 cell; the deck's Jenny cell; the probe | `1 Kar 90.5 \| 2 [] 72.0`; `roll=2 name=[yP] marks=0.00`, gcc: "overflow in conversion from 'int' to 'char' changes value from '1701736057' to '121' [-Woverflow]"; `size 28; roll 0 4; name 4 20; marks 24 4` |
| 3 | r12.dot | static, 9 | the lesson's scanf cell, input `Rahul 101`; the probe | `Name: Rahul, roll: 106, third letter: h`; `size 24; name 0 20; roll 20 4` |
| 4 | r12.assign | pick, 11 | the lesson's copy cell; the same printing all three marks of each; the same with `if (a == b)`; the probe | `Ana 70 80 90 \| Ena 0 80 90`; gcc: "invalid operands to binary == (have 'struct marks' and 'struct marks')"; `size 20; who 0 8; m 8 12` |
| 5 | r12.typedef | static, 9 | the lesson's Frac cell; the probe | `1/2 3/2`; `size 8; num 0 4; den 4 4` |
| 6 | r12.array | static, 12 | the lesson's table cell; the same printing each row's offset from `s`, size, roll and marks; the probe | `top roll 2 with 88.0, average 78.25`; `0 8 1 72.5`, `8 8 2 88.0`, `16 8 3 64.5`, `24 8 4 88.0` |
| 7 | r12.pass | frames, 14 | the lesson's older and older_ptr program, each one-line body split over three lines (not the lesson's layout: gdb would record no step inside the copy); the probe | 15 states (14 steps); the copy's age 20 then 21, main's a 20 → 21 → 22; `Ravi 22`; `size 16; name 0 10; age 12 4` |
| 8 | r12.arrow | static, 10 | the same program with `struct person *p = &a;` and a printf of `(*p).age, p->age, p == &a` added; the same with `*p.age`; the probe | `22 22 1`; gcc: "'p' is a pointer; did you mean to use '->'?" |
| 9 | r12.size | pick, 8 | the lesson's A and B cell; a probe for each | `24 16`; `a 0 1; b 8 8; c 16 1`; `b 0 8; a 8 1; c 9 1` |
| 10 | r12.union | pick, 7 | the lesson's union cell; the same printing `%x` of `u.i` and each `c[k]`; the same after `u.c[0] = 'Z'`; the probe | `4 D A`; `41424344 D C B A`; `4142435a Z C B A`; `size 4; i 0 4; c 0 4; c[k] k 1` |

The machines, with coordinates in SVG units:

- **r12.define** — a frame (4, 4, 400, 164) named "blueprint: struct
  student". In it, a `plan` compartment chest at (16, 64), bw 7, 376 wide:
  `total_marks` goes over the chest, the other names under it. A sign
  (16, 176, 376, 36) "sizeof(struct student)" holding `52`.
- **r12.init** — options "in order", "by name", "the deck's". A chest at
  (16, 96), bw 13, 376 wide, its compartments showing the pick's printed
  values. Per option, a group of item cells at y 24, 36 high, over the
  compartment each item lands in, a belt down to the lid, and a label over
  each cell ("1st" … or ".marks", ".roll"); the unpicked groups are `gone`.
  A compartment an item landed in is `new`. The deck's two items both land in
  `name`; the note names `name[0]` and `name[1]`.
- **r12.dot** — a chest s1 at (18, 96), bw 15, 372 wide. An inserter over
  the roll compartment, cx 354, cy 60, with "s1.roll += 5" end-anchored at
  x 334. A belt up from the name compartment at x 135 to a sign (60, 24,
  150, 40) "s1.name[2]" holding `h`. "s1: struct student" at (18, 196).
- **r12.assign** — options "b = a" and "a == b". Chest a at (38, 30), chest
  b at (38, 168), bw 16, 332 wide; "a" and "b" at x 16. Between them, an
  inserter at (204, 130) labelled "b = a", and in its place a unit "==" that
  the "a == b" pick halts while the inserter is `gone` and both chests are
  `ghost`: gcc built nothing.
- **r12.typedef** — row 1: "struct { int num, den; }" at (16, 28); a `plan`
  chest at (16, 40), bw 10; a sign (140, 48, 172, 36) "typedef" holding
  `Frac`. Row 2: chests "Frac half" at (16, 140) and "Frac f" at (216, 140),
  bw 10, holding the printed values.
- **r12.array** — heads "stop", "roll", "marks" at y 20. Four chests at
  (96, 32 + 62i), bw 24, names in the head row only. Each row's stop at x 16
  (1000 plus the printed offset, through `stops()`), "s[i]" at x 316, and a
  lit lamp (388, y + 26, s 24) on the row whose roll the output names top.
- **r12.pass** — three frames: older (4, 8, 400, 108) with its copy p, a
  compartment chest at (124, 36); older_ptr (4, 124, 400, 100) with a card p
  at (124, 132); main (4, 236, 400, 96) with chest a at (124, 244) and
  "stop 1000" at (16, 292). A frame is `ghost` while its function is not on
  the stack. The card's stop comes from gdb's `p` and a's address, through
  `stops()`.
- **r12.arrow** — a card p at (16, 40) "go to 1000"; a lit route from the
  card along y 73 to x 354 and down to the age compartment of chest a at
  (124, 160), bw 16. "1. follow the card" over the route, "2. open age"
  beside its drop. "stop 1000" at (16, 192).
- **r12.size** — options "struct A", "struct B". Both chests at (6, 60),
  bw 16, the unpicked one `gone`. Each member's printed offset over its
  first byte at y 52. A sign (6, 136, 396, 36) "sizeof" holding the pick's
  printed size.
- **r12.union** — options "u.i = 0x41424344" and "u.c[0] = 'Z'". A chest at
  (64, 70) with four byte windows 64 wide, at the probe's offsets, named
  `c[0]` … `c[3]` under it, holding the printed characters. A sign
  (64, 8, 268, 36) "u.i" holding the printed `%x`, and a belt up to it from
  the chest: the same four slots read through the second label.

Changes from the plate map: r12.size compares the lesson's `char, double,
char` against `double, char, char` (24 and 16 bytes), the section's own
cell, not `char, int, char`. r12.init and r12.assign read their values from
the program's output, not from gdb: an option that gcc refuses cannot run
under gdb. r12.pass traces section 8's older and older_ptr program, the one
that passes both a copy and a stop number; r12.arrow then shows `->` on the
same struct.

Layout rules: every chest is 52 high or more; text rows sit 22 units apart;
each label with a space in it has 15 units to the next; a compartment holding
18 px text is at least 11 units a character wide.

### C8 · r13 — heap memory

Written 2026-12-10, 20:10, from probe recordings run in the scratch build.

**Kit, in this order.**

1. **The heap log.** gdb reads memory, not blocks: it cannot tell a block's
   size, or that it was freed. A cell that calls malloc, calloc, realloc or
   free is now linked with `ld --wrap` around those four (`gen_plates.py`'s
   `HEAP_LOG`). The wrapper notes each block's address, the size asked for and
   whether it is live, in a table the tracer reads at every step
   (`step["heap"]`). A pointer into a live block gets `"block"`: the block's
   elements from the pointer on, read through the pointer's type. A freed
   block is never read. The wrapper fills each byte the program has not set
   with 0xFE, so rule 2 shows it as `?`. Without the fill, the probe read a
   fresh `malloc(20)` as `0 0 0 0 0`, and a realloc that moved copied the old
   block's slack bytes as `0 0`: junk that passes for values. Calls inside
   the C library (scanf's buffer) are not wrapped. Cells that allocate
   nothing build as before. Check: `--selftest` passes with a new heap case;
   the 51 plates holding a recording or a sanitizer report re-run identical
   under the old and the new code, except r11.never's SUMMARY line, which
   names a different line from run to run (r11's note).
2. **ASan's leak report.** `report_lines()` keeps each `Direct leak of N
   byte(s) in K object(s) allocated from:` line and the first frame under it
   in `p.c`: the line that allocated. Probe, the lesson's "losing the
   pointer" row under `sanitize="address"`: `Direct leak of 16 byte(s) in 1
   object(s) allocated from:`, `#1 0x... in main p.c:7`, `SUMMARY:
   AddressSanitizer: 16 byte(s) leaked in 1 allocation(s).` LeakSanitizer
   ends the run before stdio flushes, so the output comes from gdb's run.
3. **The open field.** `field(x, y, w, h, name)` in `machines.py`: a frame
   with a dotted edge on its own pale ground, `--field: #edf0df`. `held(step,
   "main:a")` reads a pointer's block. Check: `109 plates: identical`.

**Plates.** 17 tiles wide; sizes in tiles. Proofs are the lesson's cells,
read from `learn/r13.html`, except where the column says not. Every heap
address and size on a plate comes from the heap log or from ASan.

| Section | Plate | Kind, size | Proof | Probe recorded |
|---|---|---|---|---|
| 1 | r13.where | static, 14 | a global `total`, main's `n` and `a`, and a 3-int block (not a lesson cell: the lesson's table has no program); traced | static `0x555555558684`, heap `0x555555559010` (`7 ? ?`), stack `0x7fffffffdcd4`; `10`. Stack addresses shift with the environment gdb runs in |
| 2 | r13.malloc | frames, 11 | the lesson's malloc cell, stdin `5` | 29 states; a block of 20 bytes; `? ? ? ? ?`, then `0 1 4 9 16`; freed at the end |
| 3 | r13.free | frames, 11 | the lesson's free cell | 9 states; 24 bytes, `1.5 ? ?`; d still names the block after free, then 0 |
| 4 | r13.calloc | pick, 8 | the lesson's calloc cell; the same with `malloc(10 * sizeof *counts)`, cut after the NULL check and a free (not a lesson cell) | ten `0`; `0 2 1 2 1 3 1 0 0 1`; ten `?` |
| 5 | r13.realloc | frames, 11 | the lesson's realloc cell | 12 states; the failed realloc leaves 16 bytes holding `7 ? ? ?`, q 0; the second grows the block where it stands to 32 bytes |
| 6 | r13.leak | static, 9 | the lesson's "losing the pointer" row as a cell (not a lesson cell); ASan alone, and traced | blocks of 16 and 32 bytes; the 16 live with no pointer; `Direct leak of 16 byte(s)`; `2` |
| 7 | r13.return | frames, 15 | the lesson's my_strdup and range program | 28 states; 4 bytes `A d a \0`, then `E`; 16 bytes `0 1 2 3`; `Eda 3 3` |
| 8 | r13.grow | frames, 16 | the lesson's growing array, stdin `4 8 15 16 23 42 7` | 38 states; 8 bytes grow in place to 16, then move to a 32-byte block 0x1030 bytes on; `7 items, capacity 8, last 7` |

The machines, with coordinates in SVG units:

- **r13.where** — three rows, one per region, 100 high at y 4, 112 and
  220, ordered by gdb's addresses, highest at the top; the build refuses
  another order. Each: the region's name at (16, y + 24), gdb's address of
  its first item under it at y + 48 (14 hex digits, 126 units); its chests
  from x 160. The heap row is a `field`. Card a, "go to a[0]", with a lit
  route down to the block. Readout: the program, the output, and a table of
  each region's address and lifetime.
- **r13.malloc** — frame "main" (4, 4, 400, 112): card a (116, 20), chests
  n (240, 24) and i (304, 24). Field (4, 128, 400, 124), named end-anchored
  at (392, 152): chests a[0]–a[4] at x 116 + 56k, y 164, 48 x 52, and
  "stop 1000" at (16, 196). A route from the card straight down x 158 to
  a[0]. Places are `gone` before malloc runs and `ghost` after free; the card
  keeps its stop after free, and its route stays lit.
- **r13.free** — r13.malloc's layout with card d and chests d[0]–d[2]. After
  `d = NULL` the card reads NULL and the route goes dark.
- **r13.calloc** — options "calloc, just built", "calloc, after counting",
  "malloc, just built". A unit (16, 16, 120, 40) labelled calloc or malloc;
  "block: 40 bytes" from the heap log. Field (4, 72, 400, 116): chests
  [0]–[9] at x 16 + 38k, y 112, 34 x 52.
- **r13.realloc** — frame "main" with cards p (96, 20) and q (200, 20).
  Field (4, 128, 400, 124) with eight places at x 16 + 48k, y 168, 44 x 52:
  as many chests as the live block holds, the rest `gone`. The build refuses
  a recording in which this realloc moves the block: r13.grow draws the
  move. The readout quotes both of gcc's warnings: the size, and
  `-Wuse-after-free=` on the lines that read p after the failing realloc.
- **r13.leak** — a whole program, so ASan's `p.c` line is the listing's.
  Frame "main" (4, 4, 96, 228) with card p. Field (108, 4, 296, 228): the
  16-byte block at y 60, 4 chests 30 wide, and a lit alarm lamp beside it,
  "no card"; the 32-byte block at y 160, 8 chests, with a lit route from p. Both from the step before `free(p)`. The build asserts that
  ASan's byte count equals the heap log's size for the lost block.
- **r13.return** — frames my_strdup (4, 4, 192, 104), range (4, 116, 192,
  104) and main (4, 228, 192, 116), each `ghost` while its function is not
  on the stack; cards copy, a, name and r; chests n and i. Field (204, 4,
  200, 344): the string block at y 60, the range block at y 200, each 4
  chests 40 wide under its stop. Cards and blocks match by stop number, no
  routes.
- **r13.grow** — frame "main" (4, 4, 400, 124): chests cap, n, x at x 64,
  120, 176, y 40; cards a (240, 34) and bigger (320, 34). Field (4, 136,
  400, 236): one row per address in the heap log, at y 190 and 296, each
  under its stop label, eight places 36 wide at x 88 + 39k. A row whose
  block was freed by the move is `ghost`.

Changes from the plate map: r13.grow starts at capacity 2, the lesson
cell's, not 1. r13.realloc shows the block growing where it stands, which is
what this run did; the move is on r13.grow, whose second realloc moved.
r13.calloc compares calloc with malloc, just built, by gdb's values.

Layout rules: every chest is 52 high or more; a chest holding two digits is
at least 34 wide; text rows sit 22 units apart; each label with a space in
it has 15 units to the next.

### C9 · r14 — files

Written 2026-12-10, 21:20, from probe recordings run in the scratch build.

**Kit, in this order.** Each was proven before any plate: `kitproof.py` in
the session scratchpad, 15 checks, `kit proof: PASS`.

1. **A proof can start each run with files in its folder.**
   `Proof.files` names one entry per run, as `stdin` does: `(("data.txt",
   "hi\n"),)` is a run with that file present, `()` a run with no file. A run
   keeps the run's own stderr (`"err"`) and every file in its folder after
   it ends (`"files"`, a byte that is not UTF-8 as `\xff`), each only when
   there is something, and gcc and clang must agree on both, as on the
   output. `build_run()` takes `files` and `seen`; `record()` takes `files`.
   `proof_hash()` leaves `files` out when it is empty, so no placed plate's
   hash moves. Check: the probe program read `h` with `data.txt` present
   (status 0) and wrote `no data.txt` to stderr with it missing (status 1),
   plain and under gdb.
2. **The program runs in a folder of its own under gdb.** The recorder's
   log is `out.txt` in its folder, and the kit probe's program wrote an
   `out.txt` of its own: gdb's output read `read h\n\n` against `read h\n`
   plain. Both folders are tempfile's, the same length, so gdb's stack
   addresses do not move.
3. **One run per argument list.** `Proof.args` may be a tuple of lists
   (r14.args); a run then records `"args"`. No placed plate uses `args`.
4. **`storage()`**, a file: a stone box, a dark band with the file's name,
   a window with one row per line, each new line drawn `⏎` (`file_rows()`).
   States: `new`, `ghost` (no such file). The build refuses a row wider than
   the window, or more rows than it holds.

Check: all 117 placed plates' proofs re-run under the new code render
identical to `runs.json` (`FAILS: 0`), and `117 plates: identical`.

**Plates.** 17 tiles wide; sizes in tiles. Proofs are the lesson's cells,
read from `learn/r14.html`, except where the column says not. Every file's
text on a plate comes from the run's `"files"` or from the proof's seed.

| Section | Plate | Kind, size | Proof | Probe recorded |
|---|---|---|---|---|
| 1 | r14.streams | static, 9 | the lesson's word-count cell, stdin `the quick brown ⏎ fox`, with `fprintf(stderr, "counted %d words\n", words);` added (not a lesson cell) | out `4 words, last: fox`; err `counted 4 words` |
| 2 | r14.open | pick, 8 | a program that opens `data.txt` for reading, prints NULL's message and returns 1, or prints the first line (not a lesson cell: the lesson's is a sketch); seeds `data.txt` = `Asha 81⏎Bo 67⏎`, and no file | present: `first line: Asha 81`, status 0; missing: `fopen gave NULL`, status 1 |
| 3 | r14.write | static, 9 | the lesson's marks cell | `marks.txt` = `Asha 81⏎Bo 67⏎Cyd 90⏎Dev 74⏎`; `4 students, average 78.00` |
| 4 | r14.fgetc | pick, 8 | the lesson's wc cell with a byte 255 written before `three`, as `int c` and as `char c` (not lesson cells); traced | int: `2 lines, 3 words, 15 characters`, 96 steps; char: `1 lines, 2 words, 8 characters`, 59 steps; `t.txt` = `one two⏎\xffthree⏎` |
| 5 | r14.lines | pick, 5 | the lesson's fgets cell and its fscanf cell | `1: roses are red (13)`, `2: violets are blue (16)`; `2 numbers, sum 30` from `10 20 x 30⏎` |
| 6 | r14.feof | frames, 5 | the lesson's feof cell | 19 states; buf `a⏎`, then `b⏎` twice; out `a b b` |
| 7 | r14.args | pick, 9 | the lesson's argv cell, with `in.txt 5 -v`, with none, and with `in.txt` | `argc = 4` … `as a number: 10`; `argc = 1`; `argc = 2`, `argv[1] = in.txt` |
| 8 | r14.exit | pick, 10 | the lesson's exit cell, with `no-such-file.txt` missing and present (empty) | missing: err `cannot open no-such-file.txt`, out `reason: No such file or directory`, status 1; present: nothing, status 0 |

The machines, with coordinates in SVG units:

- **r14.streams** — unit "main" (4, 8, 88, 200). Three lanes, belts at y
  44, 112, 180 from x 96 to 404: stdin runs into main, stdout and stderr
  out of it. Each lane: its stream's name at (112, y − 14), where it goes,
  end-anchored at (396, y − 14) ("from the keyboard", "to the screen",
  "screen, kept apart"), and what the run carried at (112, y + 26), start
  anchored. Widest: `the quick brown⏎fox⏎`, 20 characters, 180 units.
- **r14.open** — storage data.txt (4, 24, 120 wide, 2 rows: 112 high);
  belt x 124 to 176 at y 68, in a group; unit fopen (176, 44, 88, 48), on
  when it connects, halt when it gives NULL; card f (280, 30) reading `belt`
  or `NULL`; an alarm lamp (376, 62), lit on NULL, "failed" under it at y
  104; sign (4, 140, 400, 40) with the output. Missing: the storage and the
  belt are `ghost`, the rows blank.
- **r14.write** — units `mode "w"` (4, 20, 100, 44) and `mode "a"` (4, 92,
  100, 44), belts into storage marks.txt (150, 12, 120 wide, 4 rows: 132
  high); belt out to unit `mode "r"` (300, 56, 104, 44); sign (4, 164, 400,
  40) with the output, 25 characters at 13.2: 330 units.
- **r14.fgetc** — storage t.txt (4, 12, 132 wide, 2 rows); belt x 136 to
  172 at y 56; unit (172, 36, 64, 40) reading `int` or `char`, the filter;
  chest c (248, 30, 64 wide). The char variant keeps its declaration on one
  line, `char c; int chars = 0, …`, so the listing changes that line alone. Chests chars, lines, words at x 16, 96, 176,
  y 112, 64 wide. Values are gdb's at `fclose(f)` after the loop. The
  output, 31 characters, is too wide for a sign at 22 px (409 units), so it
  goes in the readout.
- **r14.lines** — storage (4, 12, 180 wide, 2 rows), named for the option's
  file; belt x 184 to 224 at y 56; unit (224, 36, 88, 40) reading fgets or
  fscanf. Widest row: `violets are blue⏎`, 17 characters, 153 units in a
  156 window. The listing is the picked cell's, the shorter padded with
  blank lines.
- **r14.feof** — storage ab.txt (4, 12, 96 wide, 2 rows), `ghost` with its
  belt until the first fclose has run; belt x 100 to 140 at y 56; unit fgets (140, 36, 72, 40), on when line 10 runs next;
  chest buf (236, 30, 72 wide), the string up to its `\0`; lamp (340, 52),
  "feof(f)" under it at y 100. The lamp shows what the `while` check last
  found: lit from the step after the check sent the run to `fclose` to the
  end. The build refuses a recording whose last state leaves it dark.
  That is read from the recorded line order, not from gdb's values.
- **r14.args** — a belt across the top at y 16; chests argv[0] to argv[3]
  at x 16, 112, 208, 304, y 40, 88 wide; argv[0] reads `(name)`, since
  the run's own was a temporary path; an argument past argc is `gone`.
  Chest argc (16, 128, 56 wide) and unit atoi (112, 132, 72, 44) into
  chest "number" (208, 128, 72 wide), both `ghost` when argc ≤ 2. argc
  and the number come from the output.
- **r14.exit** — storage no-such-file.txt (4, 12, 160 wide, 1 row; the
  name is 144 units, the band's room exactly); belt x 164 to 200 at y 44, in
  a group, `ghost` with the storage; unit main (200, 20, 80, 48); alarm lamp
  (352, 40), "exit status" at y 84 and the status at y 106. Lanes as r14.streams: stdout at y 140, stderr
  at y 208, each label at y − 14 and its text at y + 26.

Changes from the plate map: none in kind or count. r14.fgetc's file holds
a byte 255, since without it `char c` prints the same as `int c` here:
char is signed on x86-64, so only a 255 byte compares equal to EOF.

Layout rules: every chest is 52 high or more; text rows sit 22 units apart;
each label with a space in it has 15 units to the next; a storage row is
refused past its window.

### C10 · Docs and Gate 2

- [x] B8's seven items, as `PLAN-c-drill-machines.md` § B8 lists them. Its
  *What shipped differently* item is already written, round by round; read it
  through once.
- [x] `PLAN-csd101-vacation.md`: the log line names each round whose plates
  landed after its study day, from this file's *Done* column.
- [x] The Gate 2 checklist in `PLAN-c-drill-machines.md`, each box run and its
  output quoted.

---

## Out of scope

- **Any decision in `PLAN-c-drill-machines.md`** — its machine language, plate
  map, constraints and Gate 2 stand as approved.
- **Two windows at once**, unless you override D1.
- **The Java drill's content.** It is rebuilt and verified at each ship only
  because it shares `shell.html`.
- **Commits and publishing.**
