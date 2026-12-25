# C drill — mock papers, idea links and code checks — plan

Written 2026-12-11, against `c-drill.html` (2,371,678 bytes, built 2026-12-11
01:14; commit `316a9c2` on `main` of `talon270/cs`) and its build:
`build/drill/`, `build/build_drill.py`, `build/verify_drill.py`.

Method: read `PLAN-c-drill.md`, the Phase 0 and Out of scope of
`PLAN-c-drill-machines.md`, the status of `PLAN-c-drill-batches.md`, *What
shipped* in `PLAN-c-drill-dark.md`, `PLAN-csd101-vacation.md`, and A6 of
`PLAN-java-drill.md`. Read `shell.html` lines 520–1075 (storage, Today, rounds,
review, the session engine, backup) and `build_drill.py` lines 1–60 and
212–420. Counted the items in `content.py`: 281, and all 56 code cards carry a
`test` harness and an `expect` output. Extracted three past midsems with
`pdftotext` and read them for their shape only. Ran the page in Playwright 1.65
under a fake clock (Fri 11 Dec 2026, 10:30 IST) with a seeded day-3 profile:
rounds 1 and 2 learned, 35 cards, 25 due. Four set-ups, 1920 and 390 px in both
themes: 0 page errors, 0 boxes that scroll on their own, no sideways overflow;
32 screenshots read; target sizes, the code card's buttons and Today's empty
area measured. Toolchain: gcc 16.2.1, clang 23.1.5 with a `wasm32` target,
`wasm-ld` 23.1.5, `wasm-opt` (binaryen 134), node 26.14.0; no WASI sysroot, no
emcc, no wasmtime. Looked up xcc on GitHub (MIT, last push 2026-12-10, no
release builds) and measured its online demo in Chromium. The two example
questions in B3 were compiled and run under gcc and clang. Baseline on
`316a9c2`, git clean before and after: `sched.test.js` printed `sched: all
checks passed`; `verify_drill.py --content` printed `PASS: 0 failures` in
113 s, and `--page` printed `PASS: 0 failures` in 889 s. The two Java runs were
not repeated; B0 runs them.

**Approved 2026-12-11, with D1 (download and build xcc). Status: B0 done;
B1 done, a go; B2 done and shipped 2026-12-11; B3 done and shipped 2026-12-11; B4 done and shipped 2026-12-11; B5 done and shipped 2026-12-12; B6 done and shipped 2026-12-12; B7 done 2026-12-13 (docs written; Gate 2 passed except one open box, the sixth, see B7). Nothing in this plan is committed.**

> For agentic workers: execute with `superpowers:executing-plans` or
> `superpowers:subagent-driven-development`, step by step. Steps use `- [ ]`.
> Do not commit — commits happen only when asked.

**Goal:** three additions to `c-drill.html` for the CSD101 exam — timed mock
papers that the page marks, a link from every card to the idea and machine
plate that teach it, and code cards checked by compiling your answer in the
page.

**Architecture:** all three live in the shared engine (`shell.html`,
`build_drill.py`, `verify_drill.py`) and are switched on per course in
`COURSES`, so the Java drill builds as it does today. Mock papers are Python
data like the cards, proven by the same gcc and clang runs. The compiler is
xcc, built to WebAssembly and embedded in the page, run in a worker. Idea links
are an authored `see` field that the build resolves and refuses when broken.

**Tech stack:** vanilla HTML, CSS and JS in the page; Python 3 build and
verify scripts; gcc and clang for every answer; xcc (MIT) built to WebAssembly
for the in-page check; node and Playwright for the checks.

---

## Phase 0 — shape

| Question | Answer |
|---|---|
| **Who opens it, and when?** | You. Review and one round daily through `PLAN-csd101-vacation.md` (to Tue 5 Jan), then through Spring 2027 until CSD101's exams. A mock is a 90- or 120-minute sitting at a desk, a few times a term. |
| **The one thing it must never get wrong** | **A card's schedule**, as in every drill plan. No mock sitting, code check, idea sheet or migration may create, move or reset a card. Asserted: `cards` and `log` are byte-identical after a full sitting and after opening every idea. Second: **never mark a wrong answer right.** Every output answer comes from gcc and clang; a code check reports what it ran — "matched on 3 inputs" — and never says "correct". |
| **Honest confidence of the central number** | A mock score is marks on a paper modelled on three past midsems, from one sitting. The result says so in the same sentence, and says how many marks you marked yourself. The 60% line is `PLAN-csd101-vacation.md`'s own choice, not a grade boundary. A code check is exact for its inputs and says nothing beyond them. |
| **What it does when its source dies** | Everything is inside the file. If the compiler cannot start — no WebAssembly, a refused worker, too little memory — code cards fall back to self-marking with a line that says why. A sitting survives a reload, a crash and a flat battery: answers and the start time are saved as you type. |

**Why inside the drill, not a new page.** One review history in
`studyTools.cdrill.v1`, one look, one verifier — and a missed mock question can
open the idea that teaches it only if the ideas are in the same file.

---

## Part A — findings, ranked

### A1 · MODEL GAP (high): no timed paper, and the vacation plan's mocks are marked by hand

The three midsems on disk, read for their shape:

| Paper | Marks, time | What it asks |
|---|---|---|
| Set A, Spring 2026 | 40, 90 min | 15 questions: 11 predict the output, 4 fill in one expression so a function works; 2–3 marks each |
| Spring 2024 | 30, 45 min | the output for three typed inputs (1+1+1), rewrite a loop without `break` (4), a conditional-operator expression (2), one array element (1) |
| A third midsem, `PAPERS/CSD101_midsem_qp_*.pdf` | 40 | Section A, 24 marks: a definition with an example, evaluate by hand, outputs with reasoning, fill blanks to get a given output, a flowchart. Section B, 16 marks: whole programs |

The drill trains the first type hard — 151 output cards — but nothing in it is
timed and nothing adds marks up. `PLAN-c-drill.md` deferred mocks: "No CSD101
exam this term… Add them if you take the course." You take it in Spring 2027,
and `PLAN-csd101-vacation.md` already sets two mocks, 22 Dec and 5 Jan, on paper,
marked by hand against the solutions. No paper on disk covers rounds 8–12, so
day 28's paper is stitched from three sources.

**Fix:** a mock-paper view in the drill — the engine and M1 in B3, M2 in B6.

### A2 · DESIGN RISK (high): a fifth of the cards are graded by you, though the build can prove them

56 of 281 cards are code cards. `shell.html:949-967` shows the model answer and
asks *I got it* or *I missed parts*. The accuracy row says "self-marked", which
is honest, and it is the one figure on Today you cannot lean on. Yet each code
card already has a harness with an `{a}` slot and the output gcc printed for the
model answer, and `verify_drill.py` runs it under AddressSanitizer.
`build_drill.py:336` drops both from the page:
`keep = ("t", "q", "code", "opts", "a", "stdin", "warn", "args")`. The harness
is the fill-in shape A1's papers ask for: the program is given, `{a}` is the
blank.

**Fix:** a C compiler inside the page, if one fits (B1), then the checks (B5).
The same check marks mock blanks (B6).

### A3 · INCONSISTENCY (medium): nothing can point into the middle of a lesson

`ideas()` (`build_drill.py:216-233`) wraps each idea in `<section
class="idea">` with no id, and each lesson's map lists its ideas as plain
`<li>` text (`learn/r03.html:2`). Round 3's Learn tab is 10,813 px tall at 1920
and 26,334 px at 390 — 31 phone screens (measured, seeded profile). So the
three places that send you back to a lesson cannot say where. The stubborn
list's *Round N lesson* (`shell.html:766`) and a session's *Back to the lesson*
(`shell.html:996`) both open the top of the tab, and a miss's feedback
(`shell.html:897-905`) links nowhere. `PLAN-c-drill-machines.md` named a link
from a card to its plate as "the natural next step, once the plates exist";
125 now exist.

**Fix:** ids on ideas and a sheet that opens one (B2); a `see` on every card,
and links from the session (B4).

### A4 · DESIGN RISK (medium): a mock built from the papers would publish them

`CS/.gitignore` keeps `CSD 101 /` out of `talon270/cs`, a public repo served on
GitHub Pages. `PLAN-java-drill.md` A6 set the rule that a past question is "a
model for the trap it sets, not text to copy". `md/START-HERE.md` says to ask
before printing the university's name.

**Fix:** every mock question is a new program of mine, modelled on a paper's
question type and trap, its answer printed by gcc and clang. The verifier fails
the build if a mock program shares 3 consecutive normalised lines with any paper
on disk or with any card (D3).

### A5 · DESIGN RISK (medium): storage has no room for a sitting

`SCHEMA_VERSION` is 1 (`shell.html:523`), and `blank()` holds `cards`, `rounds`,
`log`, `streak` and `theme`. A sitting needs its answers and start time saved as
you type; a code check needs to record that it ran. The guards already exist: a
newer schema is never written over (`shell.html:600-602`), and a newer backup is
refused (`shell.html:1044`).

**Fix:** schema 2 in B3, in the same change as its migration. A v1 state gains
`mocks: {}`. A log entry may carry a fifth field, `"r"` (ran) or `"s"`
(self-marked), and an entry without one reads as self-marked. Tested by seeding
a v1 profile and loading a v1 backup.

### A6 · DESIGN RISK (medium): your own code can hang the page

A typed `while (1);` run on the page's thread freezes the tab, and the review
you are in with it.

**Fix:** compile and run in a worker started from a Blob URL, and terminate it
after 3 s with "Stopped after 3 s — an endless loop?". B1 proves that a Blob
worker starts from `file://` in Chromium; xcc's own demo uses one on https.

### A7 · INCONSISTENCY (low): a code card's marking buttons open below the screen

After *Show model answer*, *I got it* sits 122 px below a 1920×1080 screen and
529 px below 1366×768 (measured, `#gotIt`). `shell.html:962` focuses it with
`preventScroll: true`, so it stays there. G and M work; a mouse scrolls on every
code card. At 390 px the page brings it into view.

**Fix:** the verdict line and its buttons go above the model answer. B5
rewrites this flow, so the fix lands there; on a B1 no-go it is a two-line move
in B7.

### A8 · INCONSISTENCY (low): targets under the house 44 px rule

`~/.claude/rules/ui.md` asks for a 44×44 px hit area. Measured at 390 px: *Back
up* 50×21, *Restore* 49×21, *Export CSV* 71×21 and *Reset* 36×21 — under
WCAG 2.2's 24 px floor too — the nav rows 43 px tall, the Learn and Quiz tabs
38 px.

**Fix:** extend each hit area with an `::after` inset to 44 px, so the drawing
does not change and no two areas overlap. One CSS block, in B2.

### A9 · COSMETIC (low): at 1920 px, Today's right column is mostly empty

The right column holds only the 7-day forecast; under it, 546 × 613 px of the
panel is blank (measured). At 1440 the columns stack and there is no gap.
`md/memory.md § Layout`: fill room with a real module, not a wider cap.

**Fix:** the mock-papers module goes there (B3).

---

## Decisions at Gate 1 — defaults chosen, override any

| # | Decision | Default | Why |
|---|---|---|---|
| D1 | The compiler | **xcc**, built here from source at a commit pinned in B1. Approving this plan approves downloading and building it | MIT; compiles C to WebAssembly; its online demo compiles in the browser from a 166,884-byte zip of compiler files and a 185,708-byte worker script (measured 2026-12-11). Clang built for WebAssembly is tens of MB. picoc, an interpreter last changed in 2022, is no fallback: a check is only worth having if it agrees with gcc |
| D2 | How a check grades a code card | As an output card is graded. A match on every input records *right*. A mismatch shows the first line that differs and offers *Mine is right — the check is wrong*, once. A compile error is a miss. After the verdict, *Run again* is practice and moves nothing | One rule for two kinds of card. The override covers a gap in xcc's C |
| D3 | Mock content | New programs, modelled on the papers' types and traps. No paper text, no institution or lecturer name | A4 |
| D4 | The papers | **M1 Midsem:** rounds 1–7, 40 marks, 90 min, Set A's mix (11 output, 4 blanks). **M2 Full syllabus:** rounds 1–12, 60 marks, 120 min, about two-thirds of the marks on rounds 8–12 | The vacation plan's two mock days. M2's format is an assumption: no end-sem paper is on disk |
| D5 | The vacation plan | Day 14 keeps the real Set A on paper, the truest test of the real style; M1 is ready by Mon 21 Dec if you would rather sit it. Day 28 sits M2 in place of the stitched paper | A real paper beats my model of one; only M2 covers rounds 8–12 |
| D6 | Marks | Per answer box: a question has one or more boxes, each with its own marks (Set A's first question is 1+2). No partial credit inside one box | Matches the papers' totals without judging half-right text |
| D7 | A sitting and the cards | A sitting never creates or moves a card. A missed question links to its idea; it does not become a card | Phase 0 |
| D8 | Submitting early | *Submit* acts at once and shows *Submitted · Undo* for 6 s; the clock keeps running during the undo | Reversibility over confirmation (`md/skills.md`) |
| D9 | Where idea links go | One line on every card's feedback, the stubborn list, the end-of-session missed list and the mock result. Each opens the idea in a sheet over what you were doing | Leaving a review drops its in-session repeats, and a 26,334 px lesson loses your place |

---

## Global constraints

- One HTML file; it opens from `file://`; 0 network requests
  (`verify_drill.py --page` asserts it).
- The storage key stays `studyTools.cdrill.v1`. `SCHEMA_VERSION` goes from 1 to 2
  in the change that first stores something new, with its migration.
- Card ids, item ids and `sched.js` do not change; `sched.test.js` passes as it
  is.
- The Java drill builds and passes both of its verifier runs after every step.
  Each new feature is switched on per course in `COURSES`; Java switches none
  on.
- Both themes, Butter and cobalt and Monolith: `verify_drill.py --theme` passes
  with every contrast floor as it is now.
- Every target has a 44×44 px hit area; no box scrolls on its own;
  `scrollWidth <= innerWidth` at 360 px.
- No `alert()` or `confirm()`; an action you might regret gets an undo.
- Every output in a mock, as on every card, is printed by gcc 16.2.1 and clang
  23.1.5, and the two must agree. Nothing is typed from memory.
- No paper text, institution name or lecturer name in the page, the README or
  the build files.
- Each step builds and verifies in a scratch copy of `CS/` first, as
  `PLAN-c-drill-batches.md` did. `c-drill.html` is replaced only when all four
  runs pass, so the page you study from is never half-built. A timestamped
  backup of the page and of `build/drill/` comes before each replacement.
- No commit or push without your yes.

---

## Part B — the build

**Order and pace.** B1 is first because it is the least certain: if it fails,
B5 goes and the rest stands. B3 is due Mon 21 Dec, so day 14 can use M1 if you
choose it (D5); B6 is due Mon 4 Jan, the day before day 28. Estimated hours,
not measured: B0 0.5, B1 4 at most (a timebox), B2 3, B3 10, B4 5, B5 6, B6 6,
B7 2 — about 36 in all. A full `--page` run took 889 s in the baseline, so
while building, each step reruns only its own sections (`--mocks`, `--theme`,
`--plates=rNN`), and runs everything once before the page is replaced.

### File map

| File | What changes |
|---|---|
| `build/drill/shell.html` | the idea sheet; idea links; the mock view and Today's mock module; the code check; schema 2; the hit-area CSS |
| `build/build_drill.py` | idea ids; `see` resolution; mocks assembled and refused like cards; `test` and `expect` kept for checkable code cards; the compiler bundle embedded. `COURSES` gains `mocks` and `cc` |
| `build/verify_drill.py` | new sections: idea links, mock proofs and the overlap check, the mock in a browser, code checks, the migration from 1 to 2. A `--mocks` flag runs the mock sections alone, as `--theme` does for § 11 and § 12 |
| `build/drill/content.py` | a `see` on each of the 281 items |
| `build/drill/learn/r01.html`, `r04`, `r05`, `r09`, `r10`, `r13` | a `data-id` on the one `<h3>` in each that has no plate |
| `build/drill/mocks.py` | new: M1 and M2 |
| `build/drill/why/m1.html`, `why/m2.html` | new: one explanation per mock question, as `why/rNN.html` holds one per card |
| `build/drill/cc/` | new: the pinned xcc build (compiler, headers and libc as one bundle), `cc.js` (the worker and its WASI shim), `SOURCE.md` (commit, licence, build command) |
| `build/drill/cc.test.js` | new: every checkable code card through the bundled compiler, under node |
| `README.md`, `PLAN-c-drill.md`, `PLAN-csd101-vacation.md`, `md/STATE-projects.md` | docs and status lines |

### B0 · Baseline and backups — no change to the page — done 2026-12-11

- [x] Backups: `c-drill.backup-<stamp>.html`, and `c-drill-build.backup-<stamp>.tar.gz`
  of `build/drill/`, `build/build_drill.py` and `build/verify_drill.py`.
- [x] Run and quote: `TZ=Asia/Kolkata node build/drill/sched.test.js`, then
  `python3 build/verify_drill.py --content`, `--page`,
  `--course java --content` and `--course java --page`.

Done when the five results and their times are pasted under this step.

Backups: `c-drill.backup-20261211-120312.html` (2,371,678 B; `cmp` finds it
identical to the page) and `c-drill-build.backup-20261211-120312.tar.gz`
(938,516 B).

| Run | Printed | Time |
|---|---|---|
| `sched.test.js` | `sched: all checks passed` | 0.08 s |
| `--content` | `PASS: 0 failures` | 113 s |
| `--page` | `PASS: 0 failures` | 889 s |
| `--course java --content` | `PASS: 0 failures`; all 501 javac checks read from the cache in `~/.cache/java-drill` | about 2 s |
| `--course java --page` | `PASS: 0 failures` | about 120 s |

The two C runs ran while this plan was written, on the same tree; nothing they
read has changed since. `git status` showed only this plan before and after the
Java runs.

### B1 · Spike: a C compiler in the page — the least certain part, first — done 2026-12-11, a go

Timebox 4 h. The output is a go or a no-go, with its numbers, written here.
Nothing from it ships as it is.

- [x] Clone `tyfkda/xcc` into a new, empty folder in the session scratchpad and
  record the commit. Build the native compiler with `make wcc`, then the
  compiler itself as WebAssembly, by the route the online demo uses.
- [x] A WASI shim for node and the browser: `fd_write` into a buffer, `fd_read`
  from a stdin string, `args_get`, the clock, `proc_exit`, and a memory file
  system that holds the headers and libc, plus a scratch file for round 14.
  Start from xcc's `tool/runwasi` and the demo's worker if their licence allows
  it; otherwise write the shim, about 150 lines.
- [x] Census, under node: every code card's model answer in its harness against
  `expect` (56), and every output card's program against its answer (151). Each
  divergence is listed with both outputs.
- [x] Mutants: two wrong versions of each code card's model answer by a fixed
  rule — flip the first comparison (`<` and `<=`, `>` and `>=`, `==` and `!=`),
  and swap the first `+` and `-` — must not print `expect`. A card with no such
  operator gets no mutant. A survivor is a weak test, listed for B5.
- [x] In Chromium, from `file://`: the bundle as base64 in a scratch page,
  started in a Blob-URL worker; one card compiled and run; `while (1);` stopped
  at 3 s while a click handler on the page still fires.
- [x] Measure: the bytes added to the page; the first check's time, start-up
  included; later checks' median and worst over the 56 cards.

**Go** when all four hold: at least 50 of the 56 model answers print `expect`
(a card that does not stays self-marked, by name); the Blob worker starts from
`file://`; at most 1.0 MB is added to the page; a later check takes at most 1 s,
median, on this machine. **No-go** on any one: B5 is dropped, code cards stay
self-marked, mock blanks keep B3's accepted forms, and this step records why.

**Result: go.** The spike took about 25 minutes of the 4 h. The pinned build,
the patch and xcc's limits are in `build/drill/cc/SOURCE.md` and
`build/drill/cc/xcc-libc.patch`. The spike's own scripts and page stayed in
the session scratchpad; nothing from them ships.

| Criterion | Needed | Measured in Chrome 152, from `file://` |
|---|---|---|
| Model answers that print `expect` | at least 50 of 56 | 55 of 56. `r11.fact-rec` stays self-marked: xcc's `long` is 32 bits, so 15! prints 2004310016 |
| The Blob worker starts | yes | yes, with 0 page errors and 0 network requests. Firefox 159 gives the same results |
| Bytes added to the page | at most 1.0 MB | 219,874 B: the bundle 209,248, its manifest 1,233, the worker 9,393 |
| A later check, median | at most 1 s | 7 ms, worst 37 ms. The first check, start-up included, took 66 ms |

- **`while (1);` stops at 3 s and the page keeps answering.** The run ended
  3,002 ms after the program started. All 5 real clicks made during it ran
  their handler, and the next check, in a new worker, took 32 ms. The 3 s
  clock starts when the program starts, not when the worker does, so a slow
  start-up is never reported as an endless loop.
- **xcc's C library needed two patches, now pinned.** Its `scanf` had no
  `%c`, stored `0xFF` bytes for `%s` at end of input and never returned
  `EOF`. Of 14 `scanf` programs, 5 printed what gcc prints before the patch
  and 14 after. Its `brk` ignored a failed grow and had no ceiling, so a
  `malloc` loop grew the program's memory to 4,080 MB. It now gets `NULL`
  after 63 MB.
- **Census: 146 of 151 output cards and 55 of 56 code cards print what gcc
  printed.** The six that differ come from three causes. WebAssembly here is
  32-bit, so `long` and pointers are 4 bytes (4 cards). `sizeof('A')` is 1.
  `0.1 == 0.1f` is 1. The page's own WASI shim and node's agree on all 123
  programs, the 56 cards and the 67 mutants.
- **Mutants: 53 of 67 are caught, and the 14 survivors fall into two
  groups.** Nine are clean under gcc with AddressSanitizer and print
  `expect`, so they are equivalent answers or weak tests: `r04.max3~flip`,
  `r06.reverse~flip`, `r08.reverse-ptr~flip`, `r09.bubble-sort~flip` and
  `~swap`, `r09.selection-sort~flip`, `r12.sort-marks~flip` and `~swap`,
  and `r14.args-max~flip`. Five are off-by-one bugs that only a sanitizer
  sees, and xcc has none. `r06.above-avg~flip`, `r09.find~flip`,
  `r12.find-roll~flip` and `r09.selection-sort~swap` read one element past
  the array; `r13.my-strdup~swap` allocates `strlen(s) - 1` bytes. Under gcc
  without sanitizers, `r06.above-avg~flip` printed 2, 0 and 0 on three runs.
  xcc printed 2, the expected answer.
- **Playwright's own Chromium crashes on every WebAssembly out-of-bounds
  trap.** Its build 159.0.8154.6 kills the renderer even for 46 bytes of
  hand-written wasm on the main thread. Chrome 152, the system Chromium
  159.0.8154.58 and Firefox 159 raise a `RuntimeError` instead. An
  off-by-one write in a student's answer is such a trap. The page is safe in
  your browsers, but the verifier's compiler sections must launch Chrome.

**What this changes in B5.** Written as a proposal; B5 shipped it on 2026-12-12 (see B5).

1. The build embeds the bundle from the pinned commit with
   `cc/xcc-libc.patch`, and carries xcc's MIT notice beside it.
2. The five sanitizer-only survivors get harder tests. Each array gets one
   value past its end that changes the output if it is read (r06, r09,
   r12). The patched libc puts guard bytes after each `malloc` block and
   checks them at `free` and at exit (r13). `cc.test.js` then proves under
   xcc that each of the five mutants fails. Until a card's test is hardened,
   its "matched" line says that xcc cannot see a read past an array.
3. A compile error that names one of xcc's 11 missing functions (`rewind`,
   `ferror`, `abort` and 8 more, none in the course) shows "xcc lacks
   `rewind()` — mark yourself", not a miss.
4. `verify_drill.py`'s compiler sections launch Chrome
   (`channel="chrome"`), not Playwright's Chromium.

### B2 · Ideas get addresses, and a sheet that opens one (A3, A8) — done 2026-12-11

- [x] `ideas()` (`build_drill.py:216`) gives each `<section class="idea">` a
  `data-idea`: the `data-plate` of the plate placed in it (`machines.py:747`
  writes that attribute), or the `data-id` on its `<h3>` for the six ideas with
  no plate. It refuses an idea with neither, and a duplicate. `assemble()`
  (`build_drill.py:406` calls `ideas()`) collects one index for the page and
  for later checks, `D.ideas = {id: {round, n, title}}` — B4's link text,
  "Idea 3.1 · Arithmetic, and integer division", is read from it.
- [x] The lesson map's `<li>`s become buttons that scroll to their idea and
  leave the address alone; the build refuses a map whose item count differs
  from its idea count. The hash names views — `#r03`, `#r03/quiz`, read at
  `shell.html:1077` — and an idea in it would open Today on reload.
- [x] `openIdea(id)` in `shell.html`: finds the idea in its round's `notes`,
  clones it into a new `<dialog id="ideaDlg">` styled as `#resetDlg` is, runs
  `Machines.init(dialog)`, then `showModal()`. Esc, the Android back gesture (a
  modal dialog's close request) and a *Close* button shut it. It saves nothing.
- [x] Hit areas (A8): one CSS block of `::after` insets on the footer buttons,
  the nav rows and the tabs.
- [x] Verify, a new § 13 in `--page`: open all 131 ideas through `openIdea`;
  each sheet shows its plate's first state, or for the six its code cells. In
  the sheet for `r03.divide`, a click on `17 % 5` gives the same readout as in
  the Learn tab. `cards` and `log` are byte-identical after all 131. Esc closes
  the sheet. The dark scrim's contrast is at least 2.5:1, measured as § 11
  measures the reset dialog. At 390 px the sheet fits the width. The extended
  control-size check passes with no overlap.

Done when the four runs pass and the sheet has been read by eye at 1920 and 390
px in both themes.

**Result: done.** Built and verified in a scratch copy, then shipped: nine
files copied into `build/`, both pages rebuilt and byte-identical to the
verified scratch pages. `c-drill.html` grew from 2,371,678 to 2,400,889 B,
`java-drill.html` from 845,066 to 849,987 B. Backups:
`c-drill.backup-20261211-175837.html`, `java-drill.backup-20261211-175837.html`.

| Run | Printed | Time |
|---|---|---|
| C `--content` | `PASS: 0 failures`, with one session variable unset (see the last bullet) | 126 s |
| C `--page` | `PASS: 0 failures` | 820 s |
| Java `--content` | `PASS: 0 failures` | 1 s |
| Java `--page` | `PASS: 0 failures` | 101 s |

- **131 ideas have addresses.** 125 take their plate's id; six take a
  `data-id` on their `<h3>`: `r01.read-cells`, `r04.void-main`,
  `r05.slide-errors`, `r09.bubble-bugs`, `r10.deck-exercises` and
  `r13.rules-table`. The build also refuses a map item worded unlike its
  heading, a heading numbered out of order, an address outside its round, and
  a `data-id` on an idea a plate names; `--content` feeds it one broken lesson
  of each of the seven kinds. The Java build keeps the feature off.
- **§ 13 printed:** 131 map buttons scroll to their idea and leave the
  address; 131 sheets match their Learn tab's first drawing at 1920 and fit
  390 and 360; storage byte-identical after all of it; scrim 5.40:1 light,
  2.57:1 dark; 0 dark texts under their floor; 70 hit areas in C and 42 in
  Java of 44 px or more, none overlapping. Six mutants of the shell, each one
  fault (tab area gone, nav areas overlapping, no `Machines.init`, a sheet
  that scrolls by itself, a close that keeps the scroll, a map button that
  sets the hash), each fail § 13.
- **The sheet grows the page; it does not scroll inside itself.** A modal
  dialog gets `position: absolute` at the reader's scroll position. In
  Chromium and Firefox 159 the page's scroll height grows to the sheet's end
  plus 21 px, and Esc puts the page back where it stood.
- **Two insets did less than A8 assumed.** An `::after` inset counts from the
  padding box: the nav rows' 2 px border used up a `-2px` inset, so the rows
  stayed 43 px, and the tabs' 3 px top border cut them to 42.8 px. A first
  check that sampled points 21 px from the centre passed both; § 13 now
  measures each area from layout. The sheet's Close is 44 px; **every other
  `.btn` draws 43.4 px tall and `.btn.small` about 27 px**, outside A8 and not
  changed.
- **Found, not fixed — DESIGN RISK: the plate check depends on the shell's
  environment.** `gen_plates.py:131` hands gdb `os.environ`, and the stack
  starts below the environment strings. This session gained a 61-byte
  variable, and `r13.where`'s `n` moved from 140737488346324 to
  140737488346244, so `--content` failed on it. The untouched base copy fails
  the same way; unsetting any one ~62-byte variable restores the address.
  Smallest fix: give gdb a fixed environment, then re-record `runs.json` once.
  The plates' printed addresses would change, so this waits for your yes.

### B3 · Mock papers: the engine, M1 and schema 2 (A1, A4, A5, A9) — done 2026-12-11

- [x] Data, `build/drill/mocks.py`. Ids are `mN.slug` and are never renamed,
  for the reason card ids are not. Each part is one answer box with its marks
  (D6). The two questions below are examples of the shape, not M1's content;
  both answers were printed by gcc 16.2.1 and clang 23.1.5 on 2026-12-11.

```python
MOCKS = [
    {"id": "m1", "title": "Midsem", "mins": 90, "marks": 40,
     "rounds": ["r01", "r02", "r03", "r04", "r05", "r06", "r07"],
     "questions": [
         {"id": "m1.divmod", "see": "r03.divide", "q": "What does this print?",
          "code": "int a = -7, b = 2;\n"
                  "printf(\"%d %d %d\\n\", a / b, a % b, a / b * b + a % b);",
          "parts": [{"t": "out", "marks": 2, "a": "-3 -1 -7"}]},
         {"id": "m1.leap", "see": "r03.logic",
          "q": "Fill the blank so <code>leap</code> returns 1 for a leap year and 0 otherwise.",
          "code": "int leap(int y) {\n    return ____;\n}",
          "parts": [{"t": "blank", "marks": 3,
                     "a": "y % 4 == 0 && (y % 100 != 0 || y % 400 == 0)",
                     "alt": [],
                     "test": "#include <stdio.h>\n"
                             "int leap(int y) { return {a}; }\n"
                             "int main(void) {\n"
                             "    int ys[] = {2024, 1900, 2000, 2026};\n"
                             "    for (int i = 0; i < 4; i++) printf(\"%d\", leap(ys[i]));\n"
                             "    putchar('\\n');\n"
                             "    return 0;\n"
                             "}\n",
                     "expect": "1010"}]},
     ]},
]
```

- [x] Build: `assemble()` reads `MOCKS` when `COURSES[c]["mocks"]` is set. It
  refuses an id that is not `mN.slug`, a duplicate, a `see` that names no idea
  from B2's list, a paper whose parts do not sum to its `marks`, and a question
  with no section in `why/mN.html`.
- [x] Verify, `--content`: every `out` part compiled and run under gcc, clang
  and the sanitizers — the card machinery, reused — must print its `a`. Every
  `blank` and `code` part: the model spliced into `test` must print `expect`,
  and B1's two mutants must not. The overlap check (A4): no mock program shares
  3 consecutive normalised lines with the `pdftotext` of any PDF in `CSD 101 /`
  (skipped with a notice when that folder is absent) or with any card's code.
- [x] The paper: a cover (marks, time, rounds, the rules in four lines), then
  *Start*, then every question on one page, as a printed paper is. A clock chip
  in `tabular-nums` counts from the saved start time, so a reload keeps time.
  Answers save on every input. *Submit* acts at once, with *Submitted · Undo*
  for 6 s (D8). Time-up submits what was saved, checked on every tick and on
  load.
- [x] Marking: an `out` box by `normOut` (`shell.html:832`), with *Mine was
  right (spacing only)*. A `blank` box by accepted forms — `a` and `alt`, with
  spaces removed — and *Mine is right*, until B6 checks blanks by running. A
  `code` box self-marked against the model answer and its marking points.
- [x] The result, in one sentence with its limit: "31 of 40 on M1, a paper
  modelled on three past CSD101 midsems — one sitting; 3 of those marks are
  yours to mark." Then the marks lost by round, then each question: your answer,
  the answer, the explanation, and *See it* for its idea (B2's sheet). A second
  sitting of the same paper says "sitting 2: you have seen these questions".
- [x] Today's right column (A9): each paper's best and last score, *Sit M1 ·
  90 min*, and "Covers rounds 1–7; you have learned 2 of them" — a suggestion,
  not a lock. The nav gains a *Mock papers* group, each paper with its best
  score as its chip.
- [x] Schema 2 (A5): `blank()` gains `mocks: {}`; `migrate()` adds it to a v1
  state; `SCHEMA_VERSION = 2`. One paper's record is
  `{open: {started, answers}, sittings: [{started, submitted, answers, marks, self}]}`,
  with each answer keyed by part, as in `m1.leap#0`.
- [x] M1's content: 15 questions, 40 marks, in Set A's proportions, from rounds
  1–7, each with its `see` and its explanation.
- [x] Verify, a new § 14 in `--page`: a seeded v1 profile and a v1 backup both
  load into v2 with `cards` and `log` byte-identical. The B0 backup of the page
  — the v1 page — shows its "Saved by a newer version" banner on a v2 state and
  writes nothing. A whole sitting — start, answer, reload at minute 40 on the
  fake clock, answers and clock intact, submit — leaves `cards` and `log`
  byte-identical. All-right answers score 40, empty answers score 0, and a
  spacing-only miss scores its marks after its override. Time-up at 90:00
  submits what was saved; *Undo* within 6 s reopens the paper with the clock
  still running. Both themes, at 1920, 1366, 390 and 360 px; 0 network
  requests.

Done when the four runs pass and M1 has been read through by eye at 1920 and
390 px in both themes.

**Result: done.** Built and verified in a scratch copy, then shipped: three
files changed (`build_drill.py`, `verify_drill.py`, `drill/shell.html`) and two
new (`drill/mocks.py`, `drill/why/m1.html`), both pages rebuilt and
byte-identical to the verified scratch pages. `c-drill.html` grew from
2,400,889 to 2,433,908 B, `java-drill.html` from 849,987 to 870,676 B. Backups:
`c-drill.backup-20261211-223203.html`, `java-drill.backup-20261211-223203.html`.

| Run | Printed | Time |
|---|---|---|
| C `--content` | `PASS: 0 failures`, with the session variable unset as in B2 | 141 s |
| C `--page` | `PASS: 0 failures` | 1158 s |
| Java `--content` | `PASS: 0 failures` | 1 s |
| Java `--page` | `PASS: 0 failures` | 128 s |

- **M1 is 15 questions, 40 marks, 90 minutes, rounds 1–7:** 11 output
  questions (one with two boxes) and 4 blanks. Every question's `see` lands
  in rounds 3–7; the cover's table says so, round by round. `--content`
  printed: 11 output questions right on gcc, clang and the sanitizers; each
  blank's key and its 8 other accepted forms pass the blank's test, and every
  listed wrong answer and B1 mutant fails it; 0 runs of 3 lines shared with 39
  PDFs or 281 cards. Three broken keys (a wrong output, a wrong `alt`, a right
  form taken out of `alt`) each fail, and a run of 3 lines spliced in from a
  paper, then from a card, each fail the overlap check.
- **Read by eye at 1920 and 390 px in both themes, and every answer worked
  by hand.** Two fixes came from it: Q9 said `power(b, e)` over code that names
  `base` and `exp`, and Q14 gave 20 as a wrong answer that matched no likely slip;
  it now gives 17, which gcc prints when `j` starts at 1.
- **Where the build differs from the text above.** A blank also carries
  `wrong`, at least one answer its test must refuse, and a flip or swap of its
  key that prints `expect` must be listed in `alt`, so the test cannot pass a
  second right answer by accident. A two-box output question prints one line
  per box. The build also refuses a `see` outside the paper's rounds, a part
  that is not an output or blank box worth 1 mark or more, and a `why` section
  for a question that does not exist; `--content` feeds it six broken papers.
  The `code` box moved to B6, with M2, the first paper that has one. Schema 2
  is in the shared shell, so a Java state also moves to schema 2, with an empty
  `mocks` and no Mock papers group. The cover has a *What it asks* table, so it
  does not leave half the slab empty at 1920.
- **§ 14 printed:** a v1 profile and a v1 backup both load as v2 with `cards`
  and `log` byte-identical; `c-drill.backup-20261211-175837.html`, the v1
  page, shows its banner on a v2 state and writes nothing; 5 sittings: every
  box right scores 40 (blanks typed as an `alt`, spaced oddly), empty scores 0,
  a spacing-only miss scores 2 after its override and 0 when it is taken back;
  the clock keeps its time over a reload at minute 40 and stays in view down
  the paper; *Undo* holds while hovered, reopens the paper with the clock still
  running, and expires at 6 s; time-up submits what was saved at 90:00 on a
  tick and on load; `cards` and `log` untouched throughout; cover, paper and
  marking fit 1920, 1366, 390 and 360 px in both themes with every text over
  its contrast floor and 168 buttons of 44 px, none overlapping. Eight shell
  mutants each fail § 14. Two failed only after the test was fixed: the sticky
  check passed a clock scrolled off the top, and the on-load check was met by
  the paper's own first tick, so it now reloads on Today with the clock paused.
- **The Java run caught a real fault.** `.navgroup { display: grid }` beat the
  `hidden` attribute, so the Java drill showed an empty *Mock papers*
  heading. `.navgroup[hidden]` fixes it.
- **Found, not fixed.** The quiz's answer boxes lack `autocapitalize="off"`,
  so a phone keyboard may capitalise an output's first letter and the quiz
  would mark it wrong. This is a guess: no phone was tried. The paper's boxes
  set it. Sittings go into the backup, but the CSV export still lists cards
  only. NOISE (low): `build_drill.py:540` prints `len(page)` as bytes, a count
  of characters: 2,432,186 printed for a 2,433,908 B page.


### B4 · A `see` on every card, and links from the session (A3) — done 2026-12-11

- [x] `content.py`: a `see` on each of the 281 items — the idea that teaches it,
  in its own round or an earlier one — written round by round from the item
  and its `why/` section.
- [x] Build: refuses a missing `see`, one that names no idea, and one that
  points forward to an idea in a later round than its card.
- [x] Page: every feedback gets one line — "Idea 3.1 · Arithmetic, and integer
  division — *See it*" — that opens B2's sheet. The stubborn list's *Round N
  lesson* (`shell.html:766`) becomes *Idea N.K*. The end of a session lists each
  missed card with its *See it*.
- [x] Verify: every item's `see` resolves (`--content`). In the page, a miss in
  review, then *See it*, shows that idea; Esc returns to the same feedback, and
  *Next question* goes on with the session (`--page`). The build prints, round
  by round, each idea that no card points at — a lesson with no card behind it
  — as a list for you, not as a failure.

Done when the four runs pass.

**Result: done.** Built and verified in a scratch copy, then shipped: four
files changed (`build_drill.py`, `verify_drill.py`, `drill/shell.html`,
`drill/content.py`), both pages rebuilt and byte-identical to the verified
scratch pages. `c-drill.html` grew from 2,433,908 to 2,439,637 B,
`java-drill.html` from 870,676 to 871,307 B. Backups:
`c-drill.backup-20261211-230641.html`, `java-drill.backup-20261211-230641.html`,
`c-drill-build.backup-20261211-230641.tar.gz`.

| Run | Printed | Time |
|---|---|---|
| `sched.test.js` | `sched: all checks passed` | under 1 s |
| C `--content` | `PASS: 0 failures`, run from `CS/build/` with nothing unset (see the last bullet) | 126 s |
| C `--page` | `PASS: 0 failures` | 1,151 s |
| Java `--content` | `PASS: 0 failures` | 1 s |
| Java `--page` | `PASS: 0 failures` | 116 s |

- **281 cards name their idea.** 279 point into their own round; two point
  back, `r02.t30` to `r01.char` and `r03.swap` to `r02.vars`. Each was matched
  by reading the card, its `why/` section and the idea's text. `see_links()`
  in `build_drill.py` refuses a missing `see`, one that names no idea, one in a
  later round than its card, and any `see` in a course with no ideas;
  `--content` feeds it one broken card of each kind.
- **One link shape everywhere.** `seeBtn` and `seeRow` in `shell.html` draw
  *See idea 3.1* with the idea's title beside it. A card's feedback, the
  stubborn list, a session's missed list and a paper's marking (B3's line,
  now drawn by the same helper) all use it. The plan's "Idea 3.1 · … — *See
  it*" wording became B3's *See idea 3.1*, so there is one label, not two.
- **Keys in the sheet answer nothing under it.** A sheet opened from a review
  would have passed Enter, G and M to the session underneath: Enter on *Close*
  also pressed *Next question*, and G marked a code card right (the first
  mutant below shows it). The session's key handler skips while `#ideaDlg`
  is open.
- **§ 15 printed:** 3 misses in review (one each of mcq, out and code) each
  link their own idea with its title, open it, take 6 key presses in the
  sheet with the card and log unchanged, and return on Esc to the same
  feedback with focus on *See*; Enter then goes on. The stubborn list and the
  session's missed list link the same 3 ideas, opening one writes nothing,
  and a miss's feedback fits 390 px. `--see` runs it alone in about 5 s.
  Four shell mutants (no key guard, no feedback line, the old stubborn
  button, no *See* on the missed list) each fail § 15. Java: Today keeps
  *Round N lesson* and feedback shows no link.
- **14 of 131 ideas have no card behind them**, printed by every C build:
  `r01.memory`, `r01.read-cells`, `r04.if`, `r06.memory`, `r06.chars`,
  `r08.address`, `r09.compare`, `r09.bubble-bugs`, `r10.what`, `r10.ctype`,
  `r11.stack`, `r11.loop`, `r13.where`, `r13.rules-table`. A list for you, not
  a fault.
- **The plate trap is `PWD`, not one variable.** The first C `--content` run,
  started in `CS/`, failed `r13.where` as in B2 and B3.
  `CLAUDE_CODE_MESSAGING_TOKEN` is not set in this session. Run from
  `CS/build/`, a path 6 bytes longer, it passed with nothing unset. The
  stack address moves with the environment's total size, so the working
  directory counts too. The fix proposed in B2 still waits for your yes.

### B5 · Code cards checked by running — only on a B1 go (A2, A6, A7) — done 2026-12-12

- [x] Build: when `COURSES[c]["cc"]` is set, the code cards that passed B1's
  census keep `test` and `expect`. The compiler bundle is embedded once, as
  base64 in `<script type="application/octet-stream" id="cc">`, and decoded on
  the first check, not at load.
- [x] `build/drill/cc/cc.js` exposes
  `Drill.cc.run({src, stdin = "", args = [], ms = 3000})`, which resolves to
  `{phase, out, err, ms}` with `phase` one of `"ok"`, `"compile"`, `"run"`,
  `"timeout"` or `"unavailable"`. It compiles and runs in a Blob-URL worker and
  terminates the worker at `ms`.
- [x] Page: a code card shows *Run my code* (Ctrl+Enter) and *Show model
  answer*. On a match: "Compiled here with xcc and run on 3 inputs: output
  matched", recorded right (D2). On a mismatch: the first line that differs,
  expected and got, then the model answer, the explanation, *Mine is right — the
  check is wrong*, and *Next*, which records a miss. A compile error shows xcc's
  first lines; a timeout shows "Stopped after 3 s — an endless loop?"; both are
  misses. The verdict and its buttons come before the model answer (A7). *Run
  again* after the verdict is practice.
- [x] Log: a code card's entry carries `"r"` or `"s"`. Today's row reads, for
  example, "Write code — 12 / 15 checked by running · 3 / 4 self-marked".
- [x] If the bundle cannot start: today's self-mark flow, under "The page could
  not start its C compiler here: <reason>. Mark yourself."
- [x] Verify: `node build/drill/cc.test.js` — every checkable card's model
  answer matches, and its mutants do not. In the page: a right answer records
  right; a mutant records a miss, and the override flips it once; `while (1);`
  stops at 3 s while the page still answers clicks; a forced start failure shows
  the fallback line; `cards` change only through the review path. Both themes,
  four widths, 0 network requests.


**What shipped differently, B5 (2026-12-12).**

- **Built in one session's scratch, shipped from the next.** The build was
  finished in a scratch copy of `build/`, but its C `--page` run was killed
  when the machine ran out of memory (5.7 GiB), so nothing reached `CS/`.
  Meanwhile the Linux drill's W3 session changed `build_drill.py` and
  `verify_drill.py`. B5 shipped by `git merge-file` of each engine file
  against the copy it started from: 3 conflicts, both sides kept in each. It
  was written under `flock /tmp/linux-drill.lock`, the lock the Linux lanes
  take, and the rebuilt `c-drill.html` was byte-identical to the scratch
  build. Backups: `*.backup-20261212-190415.*`.
- **The first full page run after the ship caught a phone bug: 266 FAILs, one
  cause.** The code row on Today reads "12 / 15 checked by running · 3 / 4
  self-marked", and `.stats td:nth-child(2)` is `nowrap`, so the page
  scrolled 136 px sideways at 390 px and 166 px at 360 px, on Today and
  behind all 131 idea sheets. The scratch build never reached that check.
  **Fix:** that one cell gets `class="mixed"`, which wraps between words; each
  fraction is a `<b>` that never breaks. Scroll width at 390 px: 526 px
  before, 390 after.
- **xcc's libc gains a malloc guard** (`cc/xcc-libc.patch`, `cc/SOURCE.md`):
  guard bytes after each block, checked at `free` and at exit, so the heap
  overrun probe is a miss under xcc as under ASan.
- **Mutants that survive are listed, not hidden.** `verify_drill.py`
  `CC_SURVIVORS` names 10: 8 give the same output for every input (a `<=` that
  swaps an element with itself, an extra pass whose inner loop runs 0 times),
  and 2 the test is blind to. Those 2 cards (`r09.selection-sort`,
  `r14.args-max`) are in `build_drill.py` `CC_BLIND` and say why beside every
  match. One card, `r11.fact-rec`, is `CC_SELF`: xcc's `long` is 32 bits, so
  the model answer prints `2004310016` for 15!. You mark that one yourself.
- **Runs, 2026-12-12, after the fix:** `sched.test.js` → `sched: all checks
  passed`; `--cc` → `PASS: 0 failures` in 42 s; C `--content` (from
  `CS/build/`) → `PASS: 0 failures` in 145 s; C `--page` → `PASS: 0 failures`
  in 1032 s, with "cc: in Chrome, 123 programs graded as they should be (65
  match, the rest miss); a check took 6 ms median, 45 ms worst" and "an endless
  loop stopped 3598 ms after Run with all 5 clicks made meanwhile answered".
  Java `--content` and `--page`, and Linux `--content` and `--page` → `PASS: 0
  failures` each. The first Java and Linux page runs hit a 30 s click timeout
  while memory was short. Each passed on its own rerun, so this is a guess
  that memory caused it, not a proof.

### B6 · M2, and blanks checked by running (A1) — done 2026-12-12

- [x] M2: 60 marks, 120 min, rounds 1–12, about two-thirds of the marks on
  rounds 8–12, and one 8-mark program to write — checked by running if B5
  shipped, self-marked if not.
- [x] The `code` box, moved from B3: the paper shows it like a blank, and the
  marking shows the model answer and its marking points, self-marked until B5
  checks it by running. M1 shipped with no `code` part, and without the
  `m1.leap` example below; take the verify example from M1's four blanks.
- [x] With B5: `blank` and `code` parts in M1 and M2 are checked by running,
  with the same override. Accepted forms stay as the fallback when the compiler
  cannot start.
- [x] Verify: as B3, for M2. A blank answered with an equivalent form that is in
  no `alt` scores its marks when run: for `m1.leap`,
  `!(y % 4) && (y % 100 || !(y % 400))` printed `1010` under gcc and clang on
  2026-12-11, and the mutant `y % 4 == 0 || …` printed `1111`.

**Result: done.** Built and verified in a scratch copy, then shipped under
`flock /tmp/linux-drill.lock`: four files changed (`build_drill.py`,
`verify_drill.py`, `drill/shell.html`, `drill/cc/cc.js`), `drill/mocks.py`
gained M2, and `drill/why/m2.html` is new. No other session had touched the
engine files since the scratch copy, so they were copied, not merged. All
three pages rebuilt byte-identical to the verified scratch pages.
`c-drill.html` grew from 2,690,323 to 2,717,408 B. Backups:
`*.backup-20261212-235340.html` (C, Java, Linux) and
`c-drill-build.backup-20261212-235340.tar.gz`.

| Run | Printed | Time |
|---|---|---|
| `sched.test.js` | `sched: all checks passed` | under 1 s |
| `--cc` | `PASS: 0 failures`; `cc: 91 of 91 that should match do; 84 of 84 that should miss do` | 38 s |
| C `--content` | `PASS: 0 failures`, from `CS/build/` with `CLAUDE_CODE_MESSAGING_TOKEN` unset (the B2 plate trap; with it set, `r13.where` fails) | 102 s |
| C `--page` | `PASS: 0 failures` | 883 s |
| Java `--content`, `--page` | `PASS: 0 failures` each | 2 s, 97 s |
| Linux `--page` | `PASS: 0 failures` | 65 s |
| Linux `--content` | `FAIL r08 idea 6: two runs printed different things`. It fails the same way in `CS/` before B6 shipped, so it predates this step (the Linux lanes edited `drill-linux/learn/` at 22:22) | 26 s |

- **M2 is 20 questions, 60 marks, 120 minutes, rounds 1–12:** 40 marks on
  rounds 8–12 and 20 on rounds 1–7. It has 15 output questions, 4 blanks
  and one 8-mark program, `squeeze` (round 10). gcc, clang and the
  sanitizers print every output answer as written. Each wrong answer in a
  `why/m2.html` explanation was worked by hand, and 6 of them were
  corrected before the ship. The overlap check finds 0 runs of 3 lines
  shared with 39 papers or 281 cards.
- **A `code` box** is a textarea of at least 8 rows on the paper. Its
  marking shows the model answer and five marking points. It scores only
  when its run matches, or when you mark it yourself. The build refuses a
  code box with no points, and a blank or code box with no test or
  `expect`; `--content` now feeds it 8 broken papers, not 6.
- **How a box is run.** When the paper is submitted, each answered blank
  or program that is not already right by an accepted form is run through
  the code card's own `checkCode`, one at a time. What the run found is
  kept on the sitting as `ran`, so a mark never rests on running again.
  `migrate()` gives a B3 sitting an empty `ran`; its boxes run the next
  time its marking opens, so an old M1 score can only rise. `Drill.cc.run`
  now queues, because a paper's runs and a review's run share one worker.
  The page's `splice` takes a blank's `{a}` inside a line as well as a
  program's `{a}` alone on one.
- **The override follows D2:** *Mine is right — the check is wrong* on a
  mismatch only, not on a compile error, a crash or an endless loop. With
  no compiler, a blank is marked by its forms and a program gets *Mine
  meets the marking points*. The result sentence counts the boxes "marked
  by running them here, exact for each test's inputs only".
- **One wrong answer xcc cannot see.** For `m2.isort`,
  `a[j] > key && j >= 0` reads `a[-1]` and then stops, so its output is
  right whatever `a[-1]` holds. gcc's sanitizer refuses it; xcc, which has
  none, matches it. It is `blind` in `CC_SURVIVORS`, and the box's `blind`
  note is printed beside every match. The test was also changed so that a
  loop that copies from `a[-1]` pulls a 99 into the output; before that,
  `a[j] > key` alone also matched under xcc.
- **§ 14 printed:** "run marking: m1 40/40, m2 60/60 with every box right;
  'exp - i > 0' scores by running, 'n / 100' shows its line and takes the
  override once; a program that does not compile gets none; with no
  compiler, forms and your own mark". Cover, paper and marking of both
  papers fit 1920, 1366, 390 and 360 px in both themes, with 408 buttons
  measured. Five shell mutants each fail § 14: runs ignored, an override
  on any run, the marking never runs, no fallback line, and a broken
  blank splice. A sixth, no `break` after the compiler fails to start,
  passes because it behaves the same: every later run is also
  unavailable at once.
- **Read by eye** at 1920 light and 390 dark: Today's two-paper module,
  the cover, the paper with the program box, and the marking with a
  mismatch, the blind note and the marking points.

### B7 · Docs and Gate 2

- [x] On a B1 no-go, A7's fix: the self-mark buttons move above the model
  answer. Not applicable: B1 was a go.
- [x] README: three bolded claims in *The things most drill apps get wrong* — a
  mock score says what it is, a code check says what it ran, a miss opens the
  idea that teaches it — and the new commands.
- [x] `PLAN-csd101-vacation.md`: day 28 sits M2, and day 14's row names M1 as
  the alternative (D5). The status line of `PLAN-c-drill.md`, and the `CS` row
  of `md/STATE-projects.md`.
- [x] The Gate 2 checklist below, each box run and its output quoted. One box
  stays open.

**Result: done, docs and Gate 2 only. No code, content or page changed.**
Backups before the step: `c-drill.backup-20261213-063118.html` (`cmp` finds it
identical to `c-drill.html`, 2,719,159 B) and
`c-drill-build.backup-20261213-063118.tar.gz` (1,183,250 B, `build/drill/`,
`build_drill.py`, `verify_drill.py`). Files written: `README.md` (an intro
paragraph, the commands, three claims, a table cell, the file listing),
`PLAN-csd101-vacation.md` (days 14 and 28, A3, a log line), `PLAN-c-drill.md`
(a status line), this plan, and the `CS` row of `md/STATE-projects.md`.

| Run, from `CS/build/` | Printed | Time |
|---|---|---|
| `TZ=Asia/Kolkata node drill/sched.test.js` | `sched: all checks passed` | under 1 s |
| `verify_drill.py --cc` (runs `cc.test.js`) | `cc: 91 of 91 that should match do; 84 of 84 that should miss do`; `PASS: 0 failures` | 45 s |
| C `--content`, first run | `FAIL plate r13.where: the program now runs differently from what the plate shows`; `FAIL: 1 failure` | 162 s |
| C `--content`, rerun from another shell | `PASS: 0 failures` | not timed |
| Java `--content` | `PASS: 0 failures` | 2 s |
| Java `--page` | `PASS: 0 failures` | 123 s |
| C `--page` | `PASS: 0 failures` | 1,275 s |

- **`cc.test.js` alone cannot run.** It reads a list of cases from a file or
  stdin, and `--cc` writes that list. Started bare, it printed `SyntaxError:
  Unexpected end of JSON input`. Its result is the `cc:` line above.
- **The first C `--content` failed on the B2 plate trap, not on this step.**
  `r13.where` prints a stack address, and the address moves with the
  environment's size. The same code passed in a second shell. A scratch script
  that ran the one plate passed it in that shell, and still passed with any one
  of `PWD`, `HOME`, `USER`, `LANG` or `DISPLAY` unset, so the pass is a band
  of environment sizes, and the first run fell outside it. The fix proposed in B2, a fixed
  environment for gdb, still waits for your yes.
- **The page checked is the one on disk.** `c-drill.html` was built at 05:02;
  at 06:17 another session changed `drill/shell.html` and `build_drill.py`
  for the `ds` course (multi-answer and fix-a-line cards). A fresh C build now
  differs from the page: 142 changed lines besides the fonts, which were
  regenerated. I did not rebuild, so the C page does not carry that work.
  When the `ds` plan ships, rebuild and verify the C page again, because the
  shared shell changed under it.

**Gate 2 — what each box printed.** Page runs are `--page` lines from the C
log; the four widths and the backup round trip are scratch scripts, not in
`verify_drill.py`.

- 0 console errors: `page: 0 console errors, 0 network requests`, in both C
  and Java. A scratch run of 168 views, fresh and seeded day-3 (rounds 1 and 2
  learned, 35 cards, 25 due), at 1920, 1366, 390 and 360 px in both themes:
  `views measured: 168; console errors: 0; network requests: 0`.
- v1 profile and backup: `mocks: v1 profile and backup migrate; 5 sittings: all
  right 40, empty 0, an override, undo held and expired, time-up on a tick and
  on load; cards and log untouched`. The v1 page shows its banner and writes
  nothing.
- A full sitting of M1 and of M2: the same line; a scratch sitting of M1
  through the controls left `cards` and `log` equal to the seed.
- No `alert(` or `confirm(`: `grep -c` printed 0 on both pages, and the
  verifier fails a page that holds either.
- Limits in the sentence: the result line `31 of 40 on M1, a paper modelled on
  three past CSD101 midsems, from one sitting; … yours to mark` is built in
  `shell.html`; a match prints "That holds for the test's inputs and says
  nothing beyond them"; a run box adds "exact for each test's inputs only".
  Both strings are in the built page.
- Backup and restore with `mocks`: not in `verify_drill.py`, whose § 5 holds
  `mocks` empty. A scratch run sat M1 through the controls, then: the backup
  carries `mocks`, `cards` and `log` as saved; the CSV has 35 rows of 9 cells
  for 35 cards; reset empties them; Undo brings them back; Restore brings
  them back, byte-identical to the seed.
- 0 network requests: the line above; `grep -c 'https\?://'` printed 0 on both
  pages.
- Overlap and names: `mocks: overlap, 0 runs of 3 lines shared with 39 papers
  or 281 cards`. A grep for `Tapadar`, `Karnish`, `Shiv Nadar`, `Ashoka`,
  `Eminen` and `AdyS` found none in either page, `build/drill/`,
  `build_drill.py` or `verify_drill.py`. `README.md` holds `Ashoka` once, in
  *Layout of this folder*; it is in the committed README and is not from this
  step.
- The Java drill: `mocks: no papers; schema 2, no group, no Today block`,
  `cc: off in this course`, `theme: no dark palette, no control`, `see: none in
  this course`.

**Found, not fixed — DESIGN RISK (medium), older than this plan and made
worse by it: the sidebar is taller than the screen, and it sticks.** `nav` is
`position: sticky` and 1,237 px tall at 1920 px (1,104 px before B3 added the
Mock papers group). On a Learn tab the page is 10,581 px tall at 1920×1080, so
the sidebar sticks at the top and its lowest 173 px, which hold M2, the theme
switch, Back up, Restore, Export CSV and Reset, sit below the screen. At 1366×
768 its bottom edge sits 485 px below the screen, and only the end of a 16,937
px page brings it back. A scratch run listed the nav controls that no scroll
position brought into view, at 1920 and at 1366 px (height 900): rounds 13 and
14, M1, M2, the three theme buttons, Back up, Restore, Export CSV and Reset. It
listed none at 390 and 360 px, where the nav is static under the page. Smallest
fix: cap the sidebar at the screen's height and let it scroll by itself, which
breaks "no box scrolls on its own", so that call is yours; or make `nav`
`position: static`, so it scrolls with the page.

**Resolved 2026-12-14:** `build/drill/shell.html` already has `nav { display: grid; gap: 20px }` with no `position: sticky`, so the sidebar scrolls with the page. The C page was rebuilt 2026-12-14 (14 rounds, 281 cards; `--content` and `--page` PASS). Not checked by hand at a short viewport. The sixth Gate 2 box stays open for `.btn` 43.4 px and `.btn.small` 27 px.

**Gate 2, sixth box left open.** At 1920, 1366, 390 and 360 px in both themes,
0 pixels of sideways overflow and 0 boxes that scroll on their own, and no text
under its contrast floor in 168 views. Every nav row, tab, theme and footer
button that can be reached measures 44 px or more, and so do the 408 buttons on
the papers; the verifier's 74 idea-sheet and nav areas are 44 px or more,
none overlapping. `.btn` still draws 43.4 px tall and
`.btn.small` about 27 px (B2, not changed), and the sidebar finding above is
open, so I did not tick "every hit area at least 44 px".

**Closed 2026-12-14 (W5).** `build/drill/shell.html` line 133 is now `.btn { box-sizing: border-box; min-height: 44px }`, so `.btn.small` also draws 44 px (it grew from about 27 px). c, ds and linux pages rebuilt. Scratch measure at 1920, 1366, 390 and 360 px in both themes, first screen of each page: every `.btn` 44 px or more, 0 px sideways overflow. `--page` for c still prints one FAIL, `mocks: no schema-1 backup of c-drill.html`: no backup in the folder carries `SCHEMA_VERSION = 1;` any more. It does not concern hit areas; open.

---

## Gate 2 checklist

- [x] A backup of the page and of `build/drill/` before each replacement of
  `c-drill.html`.
- [x] `sched.test.js`, `cc.test.js` (with B5) and the four verifier runs print
  their pass lines.
- [x] 0 console errors on a fresh profile and on the seeded day-3 profile.
- [x] A v1 profile and a v1 backup load into v2 with `cards` and `log`
  byte-identical.
- [x] A full sitting of M1, and of M2, leaves `cards` and `log` byte-identical.
- [x] Both themes, at 1920, 1366, 390 and 360 px: no box scrolls on its own, no
  sideways overflow, every hit area at least 44 px (closed 2026-12-14).
- [x] No `alert()` or `confirm()`.
- [x] The mock result and the code check each state their limit in the
  sentence that gives the number.
- [x] Backup and restore round-trip with `mocks`; the CSV still parses.
- [x] 0 network requests.
- [x] The overlap check finds no paper text, and a grep of the built page finds
  no institution or lecturer name.
- [x] The Java drill: both runs pass; it shows no mock, no check and no theme
  switch.

---

## Out of scope

- **The Java drill's papers, links and checks.** It has no plates, no paper on
  disk (`PLAN-java-drill.md` A5), and a Java compiler does not fit in a page. It
  builds and verifies as it does today.
- **The papers' own text in the page** (A4). They stay on disk, for sittings on
  paper.
- **A missed mock question becoming a card** (D7), **cram mode** and **FSRS**.
  `PLAN-c-drill.md` waits for about three months of review log before FSRS.
- **A code editor with colours.** The demo's editor, Monaco, is 3,469,378 bytes
  of script; a textarea stays.
- **Partial credit inside one answer box** (D6).
- **Sync between devices.** `academics/hub/PLAN-hub.md` connects Bob and atten
  only.
- **Faults in other pages, older than this plan:** `c.html` shows T7 without its
  warning (`PLAN-c-drill.md`, *What shipped differently*), and four reference
  pages request Google Fonts (`md/STATE-projects.md`).
- **A dark palette for the Java drill** (`PLAN-c-drill-dark.md`).

---

## What shipped differently

Written after the build.
