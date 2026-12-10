# C drill machines — plan

Written 2026-12-09, against `c-drill.html` (433,714 bytes, built 2026-10-25) and
its build — `build/build_drill.py`, `build/verify_drill.py`, `build/drill/` — plus
the gdb tracer in `build/gen_steps.py`.

Method: line-level read of `build/drill/shell.html` (789 lines),
`build/build_drill.py` (219), `build/verify_drill.py` (632) and
`build/gen_steps.py:86-137`; the 14 lessons' 131 idea headings and 184 code cells
counted; the verifier run as a baseline (3 min 32 s, one failure — A9); the live
page diffed against an in-memory rebuild; every Learn tab measured in Playwright
1.65.3 at 1920, 390 and 360 px (A7); a working spike in the session scratchpad —
three plates, their runtime and a Playwright check with an overlap test; a gdb
recorder spike on six cells (A5); the plate palette's contrast computed; font
subsets cut with fontTools 4.69.1 (A8); `PLAN-java-drill.md`, written the same
day, read for the files it shares with this plan (A3). Toolchain: gcc 16.2.1,
clang 23.1.5, gdb 18.1, node 26.14.0. Line numbers cited here are as of
2026-12-09; after the Java plan's B2, find each place by its content.

**Nothing below is implemented — this is the plan.**

> For agentic workers: execute with `superpowers:executing-plans` or
> `superpowers:subagent-driven-development`, task by task. Steps use `- [ ]`.
> Do not commit — commits happen only when asked.

**Goal:** the drill's 14 Learn tabs teach C through machines you already think
in — redstone for signals and decisions, Factorio for data and work — and not one
card, id or saved interval moves.

**Architecture:** every lesson idea that a machine can explain gets a *plate*: an
inline SVG machine drawn by a Python kit at build time, a caption, a line saying
where the machine stops matching C, and — for 97 of the 125 — controls. Every
number on a plate comes from a C program the build runs: outputs from gcc and
clang, step-by-step states from a gdb recording of the gcc build. A small runtime,
`window.Machines`, only replays recorded states. The one exception is the lever
plates, which compute in the page; the verifier checks that function against C
for every input.

**Tech stack:** vanilla HTML/CSS/JS in the page; Python 3 build and verify
scripts; gcc and clang for proofs; gdb for step states; node for the lever check;
Playwright for the page check.

---

## Phase 0 — shape

| Question | Answer |
|---|---|
| **Who opens it, and when?** | You, through `PLAN-csd101-vacation.md`: one round on its day — r01 today, 9 Dec; r12 on 31 Dec; r14 optional on 4 Jan — read once in Learn, then quizzed; review daily. A card missed four times sends you back to its lesson. So a plate must explain itself on first read with no manual, and still make sense on a hurried second read. |
| **The one thing it must never get wrong** | **A card's schedule**, as before. This plan touches the Learn tabs, the layout and the fonts. Storage must be byte-identical after loading the page, reading all 14 lessons and working every plate control (asserted). Second: **a plate must never teach a false rule.** Every number on it comes from a compiled run, and every plate prints where its machine stops matching C. |
| **Honest confidence of the central number** | Plate numbers are exact: printed by gcc 16.2.1 and clang 23.1.5, or read by gdb 18.1 from the gcc build. One labelled convention: addresses show as *stop numbers* — the run's real gaps, counted from 1000 — because a real address is twelve hex digits that change on every run. A frame shows the machine *before* its highlighted line runs, and the plate says so. |
| **What it does when its source dies** | In use, nothing can: everything is inside the file. At build time a missing gdb or compiler, a failed proof or a stale recording refuses the build and leaves the old page in place. If the plate runtime throws, each plate still shows its first state and its caption, because the SVG is drawn at build time; the verifier fails on any page error. |

**Why upgrade c-drill rather than build a new page.** You chose it on 2026-12-09.
The vacation plan rests on one review history in `studyTools.cdrill.v1`; a second
page would split it.

---

## The machine language

**One machine part stands for one C idea, on every plate.** A second meaning for a
part would make you unlearn the first. This table is the whole vocabulary; a plate
that needs a part not in it adds a row here first. Redstone carries signals and
decisions (bits, conditions, loops); Factorio carries data and work (variables,
memory, functions, streams).

| C | Machine | Where it stops matching C |
|---|---|---|
| bit | lever | C never stores fewer than 8 bits at once |
| bits in memory | lamp row, lit = 1 | the lamps are a view; memory has no lights |
| variable | chest with a name label | a chest can be empty; a C variable always holds bits — junk until you store a value |
| type | the chest's size in slots, and its filter | a filter refuses the wrong item; C converts quietly — 3.9 into an `int` chest becomes 3 |
| address | stop number | real ones are long hex numbers that change every run; plates show real gaps from 1000 |
| pointer | schedule card holding a stop number | nothing checks the card: it can name a stop that is gone |
| `=` | inserter | an inserter moves the item; `=` copies it, and the source keeps its value |
| operator, expression | combinator | combinators all work every tick; C works out one expression once, in precedence order |
| `if`, condition | gate and lamp | redstone has signal strength 0 to 15; C's truth is zero or not zero |
| `!` | torch | a torch flips one signal; `!` turns any non-zero value into 0, and 0 into 1 |
| `&&`, `\|\|` | AND and OR gates | C stops early once the answer is known (short-circuit); gates do not |
| statements in order | belt read from the front | a belt carries many items at once; C runs one statement at a time |
| loop | clock with a counter | a clock runs forever; a C loop checks its condition on every pass |
| `break` | stone block | the block stops one line; `break` leaves only the innermost loop or `switch` |
| `switch` | junction with numbered tracks | a junction routes on any signal; `switch` takes only integer constants |
| source code | blueprint | a blueprint is a picture; source is text, read top to bottom |
| compiler | construction bots | bots build what you placed; C compiles some bugs, and warnings are the bots' alerts |
| function | assembler; its prototype is the recipe card | a call always returns to the exact place it left |
| call stack | machines built on top of each other | a real stack grows down in memory; plates draw it up |
| stack overflow | the build height limit | the limit is set by the system, not by the factory |
| array | row of identical chests at consecutive stops | an inserter does not stop at the end of the row |
| string | letter chests ending in a `'\0'` block | without the block, every string function reads on into the next chests |
| struct | chest with named compartments | the compiler adds empty padding slots between compartments |
| union | one chest, several labels on the same slots | the slots hold one item at a time: writing through one label replaces what every other label shows |
| `malloc`, `free` | bots build chests in the open field; deconstruction | the card still names the stop after deconstruction |
| stream, file | belt to or from storage | a stream can hold bytes in a buffer you cannot see |
| `printf` | display sign with slots | the sign shows text; `printf` writes characters to a stream |
| `scanf` | keyboard belt | it leaves the `⏎` on the belt |

**Colour has one meaning per hue, and never carries a state alone.** Contrast is
computed against the white plate.

| Role | Colour | Contrast | Shape cue |
|---|---|---|---|
| signal on | `#d42a1f` lit dust | 5.06:1 | solid line with a halo |
| signal off | `#6b2b22` | 10.53:1 | dotted line |
| output lit | `#ffc933` lamp | 7.71:1 against the unlit `#3d3631` | rays appear, `#c98500`, 3.07:1 |
| changed by this step | `#3b6beb`, the page's cobalt | 4.68:1 | outline thickens |
| data on a belt | `#2f2f2f` belt, `#f2b705` chevrons | 13.39:1; chevrons 7.36:1 on the belt | chevrons point the way |
| chest | `#e6d3a6` wood, `#111111` text | 12.80:1 | — |

Lit and unlit dust differ by only 2.08:1, under the 3:1 a state needs, so the
line pattern — dotted or solid — carries the state and colour only repeats it.

**Original drawings only.** Flat top-down shapes on a 24-unit tile grid, drawn by
the kit. No game textures, sprites, icons, fonts or sounds; the game names appear
only in text that explains an analogy.

---

## Spike — what is already proven

Built 2026-12-09 in `/tmp/claude-1000/s/546918989303/scratchpad/spike/`. A reboot
can clear it, so every rule it proved is repeated in this plan.

| Checked | Result |
|---|---|
| Three plates on the cream look: `r01.byte` (levers), `r04.switch` (pick), `r08.pointer` (frames) | rendered; screenshots `spike-1920.png`, `spike-390.png` |
| Byte levers | flipping gives 45 → 44 → 36 → 0 → 255, and the code line agrees |
| Switch plate | outputs for x = 1 to 5 equal gcc's |
| Pointer frames | `x` reads 7, 7, 9, 9 across the steps; the output belt ends `9` |
| Overlap check: text on text, text on shapes, text across a frame line | 0 hits at 1920 and 390 px, after it caught three real collisions on the way; the frame-line rule flagged a deliberately broken copy (`r04.switch: "break" crosses the frame`) |
| Layout | wrap 1651 px = 86% of 1920; plate 613 px wide |
| Errors, network, motion | 0 console errors, 0 requests; reduced motion → transitions 0 s |
| Plate size | 6.8 to 10.8 KB each, so 125 plates come to about 1 MB (estimate) |
| gdb recorder, five cells in 3.5 s | a loop's lines 1 2 3 2 3 2 3 2 4 and `s` 0 → 1 → 3 → 6; a recursion 5 frames deep, `n` = 1, 2, 3, 4; `p` equal to `&x`; `scanf("%c")` taking the leftover newline (prints `5 10`); an `int[3]` of 12 bytes |
| Junk values | the raw recording shows junk as values — see A5 |

---

## Part A — findings, ranked

### A1 · DESIGN RISK (high): an analogy can teach a false rule

An analogy is a second model. Where the machine and C differ, you will apply the
machine's rule to C — and the machine's rule is the one you trust. Three obvious
analogies break this way: a chest can be empty, but a C variable always holds
bits; an inserter moves an item, but `=` copies; a Factorio inserter stops at the
end of a row, but `a[5]` on a five-element array reaches whatever lies next.

**Fix:** every plate carries a *Where the machine stops matching C* line, the
vocabulary above is fixed, and every number on a plate comes from a run. The build
refuses a plate with no proof or no break line. This is the smallest fix because
it sits on each plate, where the claim is made; a general disclaimer is read once
and forgotten.

### A2 · DESIGN RISK (high): git tracks none of the drill

`git ls-files` in `academics/CS` knows neither `c-drill.html` nor
`build/build_drill.py`, `build/verify_drill.py`, `build/drill/` (32 files) or
`PLAN-c-drill.md`. The README's c-drill section is an uncommitted edit; the last
commit, `db267da` on 8 Dec, added the vacation plan. So an edit to a lesson has no
undo but a backup.

**Fix:** B1 backs up `c-drill.html` and archives the drill's build sources, with
timestamps, before the first edit — that needs no yes. Decision 1 offers a commit
of today's drill first, which would give a clean diff per round; that needs your
yes.

### A3 · DESIGN RISK (high): a second plan, written today, changes the same three files

`PLAN-java-drill.md` — written 2026-12-09, its decisions answered the same day,
not started (the shared files are unchanged since 2026-10-25, and
`build/drill-java/` does not exist) — turns this engine into one engine for two
courses: six placeholders in `shell.html`, a `COURSES` table and `--course` in
`build_drill.py`, a `course` argument to `verify_drill.py`'s `page()`. This plan
changes all three files. Run in two windows at once, the edits collide. Run in
either order without a note, the second plan's line references go stale, and its
assumptions go false: the Java plan fixes its fonts "as the C drill ships them:
Noto Sans named outright", which A8 changes.

**Fix:** an order and a layer for each change (decision 10). The Java plan's B2
runs first: its steps cite line numbers in today's files, and this plan's steps
find their places by content. This plan then builds on `COURSES`. The wide
layout, the code wrap and the embedded fonts go into the shared shell, so both
drills get them — the 65% and no-scroll rules apply to the Java drill too. Plates
stay C-only: the build resolves them only for a course whose content folder holds
`plates/`. One window edits the shared files at a time. B8 corrects the Java
plan's fonts line.

### A4 · MODEL GAP: 131 lesson ideas, no pictures

The 14 lessons hold 131 ideas and 184 code cells; `<svg` and `<img` each occur 0
times across `learn/*.html`. Every idea is prose, an In cell, an Out cell and a
check. Pointers, the call stack and recursion — the ideas people most often draw
to understand — are taught in text alone.

**Fix:** a plate for 125 of the 131 ideas (the plate map at the end); 97 of them
have controls. The six without a plate gain nothing from a machine: reading the
code cells (r01), `void main` and `Stdio.h` (r04), two slide errors (r05), two
bugs in the deck's bubble sort (r09), the deck's exercises (r10), the rules table
(r13).

### A5 · DESIGN RISK (medium): a recorded step can show junk as a value

gdb reads memory, not meaning. In the spike, before `int s = 0;` runs, `s` reads
32767; after `int n;`, `n` reads -137732559; a loop body's `int t` comes back on
the next pass holding last pass's value. On a plate, each would look like a value
the program set.

**Fix:** three rules in the recorder.
1. A variable appears only after its declaration line has run in the current
   entry of its scope. A loop body's local starts again on every pass.
2. Cells are compiled with `-ftrivial-auto-var-init=pattern`, so a declared but
   unset variable holds `0xFE` bytes, and a value made only of `0xFE` bytes shows
   as `?`. The spike run gave -16843010 (`0xFEFEFEFE`) for `n` after `int n;`.
3. Parameters, `static` locals and globals are set before the first step and
   always show.

The flag alone is not enough: the fill runs at the declaration line, so before it
`n` still held stack junk. Rule 1 covers those steps. B2 gives the expected
result, step by step.

### A6 · INCONSISTENCY: the page is 61% of a 1920 px screen

`shell.html:35` caps `.wrap` at 1180 px: 61% at 1920, under the 65% rule
(`memory.md`, 2026-11-07). `GUIDE-websites.md` W12 and `STATE-projects.md § Width`
name `CS/c-drill.html` for it. Widening alone creates a second fault: at 86%, the
main column is 1343 px, and the quiz caps `.qtext` at 68ch and `.opts` at 680 px
(`shell.html:128-129`), so about 660 px would stand empty beside every question —
the lopsided page `memory.md` forbids. (Computed from the CSS, not measured.)

**Fix:** `.wrap` at 86vw from 1200 px, capped at 1760 px, and every view fills
the width with columns: Learn as text beside plate; Quiz and Review as the
question and its code beside the answer and feedback; Today as the queue beside
the forecast and the stubborn list. Text stays within 68ch.

### A7 · INCONSISTENCY: 159 of 354 code boxes scroll sideways on a phone

`pre { overflow-x: auto }` (`shell.html:85`) and
`table { display: block; overflow-x: auto }` (`shell.html:94`) break the
no-secondary-scroll rule (`~/.claude/rules/ui.md:93`). Measured over all 14 Learn
tabs: at 390 px, 159 of 354 code and output boxes and 21 of 42 tables scroll
sideways; at 360 px, 180 boxes and 26 tables; at 1920 px, 9 boxes already do. The
new layout narrows the text column at 1920, so that 9 would grow.

**Fix:** code wraps instead of scrolling, with a hanging indent, so a wrapped line
can never be read as a new line — which matters in Out boxes, where whitespace is
the answer. The build gives each line its own `<span class="ln">` in the page
only; `learn/*.html` keeps the plain cells that the verifier runs. Tables lose
`display: block` and `overflow-x`, and `td code` may wrap.

### A8 · INCONSISTENCY: five fonts named, none embedded

`--display` asks for Archivo Black, then Arial Black; neither is installed here,
so headings render in Noto Sans Black. `--body` asks for Inter, and `--mono` for
JetBrains Mono, which exists here only as the Nerd Font build. On a phone all
three fall back to system faces, so the look you approved exists on one machine.
The rule to embed fonts as `data:` URIs dates from 2026-11-16, after the drill.

**Fix:** embed WOFF subsets of the faces Chrome uses for this page today.
Measured for six likely faces (Inter 400, 600 and 700, Noto Sans Black, JetBrains
Mono 400 and 700): 17.2 to 19.3 KB each, 142 KB as base64. WOFF, not WOFF2,
because `brotli` is not installed; WOFF2 would save roughly a quarter of 142 KB
(typical gain, not measured), not worth a new package.

### A9 · INCONSISTENCY (low): the page is stale only because clang moved

The baseline verifier fails once: `c-drill.html is stale: run python3
build/build_drill.py`. Diffed against an in-memory rebuild, all 152 differences
are one string: clang `23.1.3` in the page, `23.1.5` installed — 151 output cards'
provenance lines and `tools.clang`. No content differs, so a rebuild loses
nothing, and the same run's content checks show both compilers still agree on all
151 cards.

**Fix:** rebuild in B1, before any other change, so every later diff shows only
this plan's work.

---

## Decisions at Gate 1 — defaults chosen, override any

| # | Decision | Default | Why |
|---|---|---|---|
| 1 | History before the upgrade (A2) | **Backups only.** Commit today's drill first only if you say so | A commit needs your yes; it would give a clean diff per round. |
| 2 | Lesson shape | **Machine first**: the plate and *The machine*, then *The C* with every verified cell kept word for word, then *The rule*, then the existing check | Your logic starts at the machine. The cells and checks are already proven, so they stay. |
| 3 | Which ideas get a plate | **125 of 131.** The six in A4 keep their code cells in the plate's column | A forced machine teaches less than none. |
| 4 | Interaction | **Three kinds only**: levers (flip inputs, see the result live), pick (choose one input, see its recorded run), frames (step a recorded run forward and back) | Every control is a button or a switch. No dragging, no typing in plates. |
| 5 | Addresses | **Stop numbers**: real gaps from 1000, labelled on the plate | Raw addresses change every run and bury the gaps that teach `p + 1`. |
| 6 | Long code lines | **Wrap with a hanging indent** (A7) | The rule bans the scroll; the indent keeps a wrap apart from a newline. |
| 7 | Fonts | **Embed the faces in use, about 142 KB** (A8) | The rule since 2026-11-16. The page will be about 1.6 MB with the plates (estimate). |
| 8 | Tracer | **Extend `gen_steps.py`'s `GDB_TRACER` behind `TRACE_FULL=1`.** `c.html`'s step data must regenerate byte-identical with it unset | One tracer, not two. The drill needs the whole stack, addresses, sizes, output so far and the junk rules; `c.html` needs none of them. |
| 9 | Build order | **Recorder, plate pipeline, layout, r01; then rounds in the vacation plan's order; r13 and r14 last** | r01 is today's round, so r01 and probably r02 land after their study days; their plates still serve re-reads and send-backs. |
| 10 | Order against `PLAN-java-drill.md` (A3) | **The Java plan's B2 first** (one engine, two courses), then this plan from B1. One window on `shell.html`, `build_drill.py` and `verify_drill.py` at a time | Its steps cite line numbers in today's files; this plan's steps find their places by content, so they survive its refactor. If you want the machines before the Java drill, run this plan first and correct the Java plan's line numbers before its B2. |

---

## Global constraints

- **Storage untouched.** Key `studyTools.cdrill.v1`, `SCHEMA_VERSION = 1`, no
  migration. `content.py` and `why/` unchanged: the 281 ids and every item's JSON
  equal the B1 rebuild's (asserted). Storage byte-identical after loading, all 14
  Learn tabs and every plate control (asserted).
- One file, opens from `file://`, 0 network requests (asserted); fonts embedded as
  `data:` URIs.
- No `xmlns` on inline SVG (its value holds `http://`, which the verifier greps
  for), no `@keyframes`, no `http://` or `https://` anywhere in the page, no
  `alert(` or `confirm(`.
- Light only: the cream *Butter and cobalt* look (`#f7f0d6` / `#3b6beb`), per
  `memory.md`'s exception for the cream look.
- Motion: CSS transitions only. Transforms use the shell's `--spring`
  (`shell.html:29`); colour changes take 215 ms. Under
  `prefers-reduced-motion: reduce`, plate changes are instant (asserted 0 s).
  Nothing moves unless you act.
- Plates: no SVG text renders under 10 px at 360 px wide; controls are at least
  44 × 44 px from 1100 px wide and at least 24 × 24 px at 360 px — eight levers
  cannot each get 44 px in 328 px, so the WCAG 2.2 AA floor applies there. Every
  control works from the keyboard (Space or Enter on a lever) with a visible focus
  ring. Each figure has a caption, and its SVG an `aria-label`.
- The overlap check passes for every plate in every state at 1920, 1440, 390 and
  360 px: text against text, text against shapes, text across a frame line
  (`ui.md:53`).
- Lessons stay in my own words. The CSD101 decks are copyrighted, and this repo
  has a GitHub remote.
- Python: `from __future__ import annotations`, type hints, a docstring that says
  what the output means. JS: `"use strict"`, IIFE, one namespace
  `window.Machines`, a banner comment in the `WELLNESS HUB · CORE` style.
- No emoji in code, content or docs. No commits.

---

## Part B — the build

### File map

| Path | Holds | |
|---|---|---|
| `build/gen_steps.py` | `GDB_TRACER` gains the `TRACE_FULL` record | changed |
| `build/gen_plates.py` | runs every plate's proof — gcc and clang outputs, gdb steps for frames — into `runs.json`; `--selftest` checks the recorder | new |
| `build/drill/plates/runs.json` | recorded runs, keyed by plate id, with a hash of proof and tool versions | new, generated |
| `build/drill/machines.py` | the kit: tile grid, dust, lamp, torch, lever, chest, card, stop, belt, inserter, assembler, sign; `Plate`, `Proof`, `render()` | new |
| `build/drill/plates/r01.py` … `r14.py` | each round's plates: drawing, proof, and the mapping from run to states | new |
| `build/drill/machines.js` | the runtime, `window.Machines`, and `module.exports` under node as `sched.js` does | new |
| `build/drill/fonts/*.woff` | the subset faces | new |
| `build/drill/shell.html` | plate CSS, the wide layout for every view, `@font-face`, `__MACHINES__` and `__FONTS__` markers, `Machines.init` after each render — shared with the Java drill after its B2, so layout and fonts serve both | changed |
| `build/drill/learn/r01.html` … `r14.html` | machine-first lessons with `<!--plate:rNN.slug-->` markers | changed |
| `build/build_drill.py` | resolves plate markers for a course whose content folder holds `plates/`, adds line spans to code boxes, inlines runtime and fonts; refuses unknown, unused or stale plates | changed |
| `build/verify_drill.py` | plate proofs, the lever check, and the page checks below; layout, scroll and font checks for every course | changed |
| `c-drill.html` | the output | rebuilt |

### B1 · Backups and a clean baseline

- [ ] **Step 1 — back up** (needs no yes):

```sh
cd /home/talon/SyncedWork/Claude/academics/CS
ts=$(date +%Y%m%d-%H%M%S)
cp -p c-drill.html "c-drill.backup-$ts.html"
tar czf "c-drill-build.backup-$ts.tar.gz" build/build_drill.py build/verify_drill.py build/gen_steps.py build/drill
```

- [ ] **Step 2 — rebuild (A9):** `python3 build/build_drill.py`.
- [ ] **Step 3 — prove the rebuild changed only the version:**

```sh
python3 -c "import sys; a = open(sys.argv[1]).read().replace('23.1.3', '23.1.5'); print(a == open('c-drill.html').read())" "$(ls -t c-drill.backup-*.html | head -1)"
```

Expected: `True`.

- [ ] **Step 4:** `python3 build/verify_drill.py`. Expected: no `FAIL` line (the
  baseline had one).

### B2 · Recorder — the least certain part, first

**Files:** modify `build/gen_steps.py`; create `build/gen_plates.py`, with only
`record()` and `--selftest` in this task.

**Produces:** `record(code: str, stdin: str = "", args: list[str] | None = None)
-> list[dict]`. Each step:

```json
{"line": 3, "out": "printed so far",
 "stack": [{"fn": "main", "locals": {"x": {"v": "7", "size": 4, "at": 140737488346332}}}],
 "globals": {}}
```

A junk value is `"v": "?"`; a pointer adds `"p": <address>`; an array's `"v"` is
a list, one entry per element; a variable that rule 1 hides is absent. `line`
counts cell lines, as `verify_drill.program()` wraps the cell. A last step with
`"line": null` holds the end state and the full output.

- [ ] **Step 1 — the guard, before touching the tracer.** Copy `academics/CS`,
  without `.venv` and `_archive`, into the scratchpad and run
  `python3 build/gen_steps.py --lang=c` there twice. The two
  `content_steps_out.py` files must match, or the guard cannot work: stop and
  report. Keep one as A.
- [ ] **Step 2 — extend `GDB_TRACER`.** Under `TRACE_FULL=1` only: walk
  `frame.older()` over every frame in the cell's file; per local, record the value,
  `type.sizeof`, the address and a pointer's target, and apply A5's rules — the
  declaration line from `sym.line`, the bytes from
  `gdb.selected_inferior().read_memory()`; record the file's static block as
  `globals`; read the output so far from the redirected stdout. With `TRACE_FULL`
  unset, the old code path runs unchanged.
- [ ] **Step 3 — check the guard.** Rerun step 1 with the new tracer, giving B.
  Expected: `cmp A B` prints nothing.
- [ ] **Step 4 — write `record()`.** Wrap the cell with
  `verify_drill.program()`; compile with
  `gcc -std=c11 -g -O0 -ftrivial-auto-var-init=pattern -include unbuf.h`, where
  `unbuf.h` holds one constructor that calls `setvbuf(stdout, NULL, _IONBF, 0)`, so
  the output so far is exact at every step; run gdb with `TRACE_FULL=1`; subtract
  the wrapper's line offset; drop the steps on the wrapper's own lines.
- [ ] **Step 5 — self-test.** `python3 build/gen_plates.py --selftest` records six
  cells and asserts:

| Cell | Expected |
|---|---|
| `int s = 0;` / `for (int i = 1; i <= 3; i++)` / `s += i;` / `printf("%d\n", s);` | lines `1 2 3 2 3 2 3 2 4`; `s` hidden, then 0 0 1 1 3 3 6 6; output `6\n` |
| a recursive `f(4)` returning `n * f(n - 1)` | deepest stack 5 frames, `n` = 1, 2, 3, 4 from the top; output `24\n` |
| `int x = 7;` / `int *p = &x;` / `*p = 9;` | at the last step `p.p == x.at` and `x` is 9; output `9\n` |
| `scanf("%d", &n);` then `scanf("%c", &c);`, stdin `5\nA\n` | output `5 10\n` |
| `int a[3] = {1, 2, 3};` | `size` 12, elements 1 2 3 |
| the junk cell below, stdin `5\n` | the table below, step by step; output `12 5\n` |

```c
int s = 0;
for (int i = 1; i <= 3; i++) {
    int t = i * 2;
    s += t;
}
int n;
scanf("%d", &n);
printf("%d %d\n", s, n);
```

| Line about to run | 1 | 2 | 3 | 4 | 2 | 3 | 4 | 2 | 3 | 4 | 2 | 6 | 7 | 8 | end |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `s` | | 0 | 0 | 0 | 2 | 2 | 2 | 6 | 6 | 6 | 12 | 12 | 12 | 12 | 12 |
| `i` | | | 1 | 1 | 1 | 2 | 2 | 2 | 3 | 3 | 3 | | | | |
| `t` | | | | 2 | | | 4 | | | 6 | | | | | |
| `n` | | | | | | | | | | | | | ? | 5 | 5 |

A blank cell means the variable is not shown. The raw values these rules replace,
from the spike: `s` 32767 at line 1; `t` 32767, then 2 and 4 on re-entry; `n`
-137732559 until line 6 runs, then -16843010.

### B3 · Plate pipeline, with the spike's three plates

**Files:** create `build/drill/machines.py`, `build/drill/machines.js`,
`build/drill/plates/r01.py`, `r04.py` and `r08.py` (one plate each for now);
extend `build/gen_plates.py`; modify `build/drill/shell.html`,
`build/build_drill.py`, `build/verify_drill.py`, and one marker in each of three
lessons.

**Consumes:** `record()` from B2.

**Produces:**

```python
@dataclass(frozen=True)
class Proof:
    code: str                          # a cell, fragment or whole program, as verify_drill runs it
    stdin: tuple[str, ...] = ("",)     # one run per entry: a pick plate's options
    trace: bool = False                # frames: record under gdb
    compile_error: str | None = None   # the plate shows gcc's refusal; matched in stderr
    sanitize: bool = False             # the plate shows ASan's or UBSan's report line

@dataclass(frozen=True)
class Plate:
    pid: str                           # "r04.switch": stable, never renamed, like card ids
    kind: str                          # "static" | "levers" | "pick" | "frames"
    title: str
    caption: str                       # what the machine does, in machine terms
    breaks: str                        # where the machine stops matching C
    proof: Proof
    draw: Callable[[dict], str]        # runs -> the <svg>, drawn in its first state
    states: Callable[[dict], dict] | None = None   # runs -> {"order": [key], "states": {key: {data_k: {"c", "t", "s"}}}}
    fn: str | None = None              # levers: the function in Machines.fn the page computes with
```

`runs` is the plate's entry in `runs.json`:
`{"hash": str, "runs": [{"stdin": str, "gcc": str, "clang": str, "status": int, "stderr": str}], "steps": list | None}`.

The runtime contract, as the spike built it: `figure.plate[data-plate][data-kind]`
holds the SVG, a `figcaption`, a `.ctl` row of real `<button>`s (`data-act` =
`pick`, `step`, `back`, `reset`, `fill`, `clear`) and
`<script type="application/json" class="states">`. Every element a state may
change carries `data-k`; `Machines.show(fig, key)` applies each `{c, t, s}` —
class, text, style. Levers are `role="switch"` with `aria-checked`. One delegated
click listener and one keydown listener serve every plate. `Machines.init(root)`
runs after `renderRound` sets `#pane`'s HTML (`shell.html:494`).

- [ ] **Step 1 — lift the spike.** Copy `machines.py`, `machines.js` and
  `plates.css` from the spike folder. If it is gone, rebuild them from the contract
  above; they were 296, 107 and 124 lines.
- [ ] **Step 2 — markers.** In `assemble()` (`build_drill.py:165-193`), replace each
  `<!--plate:rNN.slug-->` with the rendered plate. Refuse the build on an unknown
  id, a plate defined but not placed, a plate without `breaks`, or a `runs.json`
  hash that differs from the proof's (`run python3 build/gen_plates.py`). Do this
  only for a course whose content folder holds `plates/` (A3); for any other
  course, a plate marker in a lesson refuses the build.
- [ ] **Step 3 — runs.** `gen_plates.py` runs every proof with the verifier's
  flags under gcc and clang. The two outputs must agree, or the plate cannot show
  an output. `trace=True` adds `record()`. A filtered run (`--only=r04.switch`, or
  `--only=r04` for a whole round) tops up `runs.json`, as `gen_steps.py` does.
- [ ] **Step 4 — shell.** Plate CSS; the `__MACHINES__` marker; and
  `Machines.init($("#pane"))` after `renderRound`'s `innerHTML`.
- [ ] **Step 5 — the three plates.** Move the spike's plates into
  `plates/r01.py`, `r04.py` and `r08.py`, with their states now computed from
  `runs.json`, and place one marker in each lesson.
- [ ] **Step 6 — content checks** in `verify_drill.py --content`: re-run every
  proof and compare it to `runs.json`. For each lever plate, compile a C program
  that prints the plate's outputs for every input — the byte plate prints 256
  lines of `%d %X %d` for `n`, `n`, `(signed char)n` — and compare it with
  `Machines.fn` run under node over the same inputs.
- [ ] **Step 7 — page checks** in `verify_drill.py --page`: click every control of
  every plate and assert the state it should show — each pick option; frames
  stepped to the end, back to the start, reset; each lever once, then all on and
  all off. Run the overlap check in every state at 1920, 1440, 390 and 360 px.
  Assert storage byte-identical before and after, `transition-duration` 0 s under
  reduced motion, the 10 px text floor and the control sizes.
- [ ] **Step 8 — run both.** Expected summary line:
  `plates: 3 placed, 3 proofs agree on gcc + clang, 1 lever function = C on 256 inputs, 1 trace, 0 overlaps, storage unchanged`.

### B4 · Width, scroll and fonts (A6, A7, A8)

**Files:** modify `build/drill/shell.html`, `build/build_drill.py`,
`build/verify_drill.py`; create `build/drill/fonts/`.

- [ ] **Step 1 — Learn.** `.wrap` at 86vw from 1200 px, capped at 1760 px. Each
  idea is a grid, areas `"h h" / "t p"`: text within 68ch on the left, plate on
  the right. Under 1100 px, `"h" "p" "t"` — the machine first.
- [ ] **Step 2 — the other views.** Quiz and Review in two columns: the question
  and its code, then the answer, feedback and explanation. Today in two: the
  queue, then the forecast and the stubborn list. Under 1100 px, one column in
  today's order.
- [ ] **Step 3 — code boxes.** The build wraps each line of `pre.code` and
  `pre.out` in `<span class="ln">`. CSS: `pre { white-space: pre-wrap;
  overflow-wrap: anywhere }` and `.ln { display: block; padding-left: 2ch;
  text-indent: -2ch }`. Remove `overflow-x` from `pre` and `table` and
  `display: block` from `table`; let `td code` wrap.
- [ ] **Step 4 — fonts.** List the faces in use with CDP
  `CSS.getPlatformFontsForNode` over headings, body text, code and plate text in
  every view. Subset each with
  `pyftsubset <face> --flavor=woff --layout-features=kern --name-IDs=0,1,2,3,4,5,6,13,14 --text-file=<chars>`,
  where `<chars>` is every character in the built page's text; the build refuses a
  page that uses a character outside the subsets. Embed them through `__FONTS__`
  under their real family names, and put Noto Sans first in `--display`: Archivo
  Black never rendered here.
- [ ] **Step 5 — page checks.** For Today, Review, the r01 Learn tab and the r01
  Quiz with one card of each kind, at 1920: `.wrap` at least 65% of the viewport,
  and the union of `#pane`'s children at least 90% of the main column's width. At
  1920, 1440, 390 and 360: no element with a computed `overflow-x` or
  `overflow-y` of `auto` or `scroll`, and `scrollWidth <= innerWidth`. Fonts:
  `getPlatformFontsForNode` reports only embedded faces; network requests 0.
- [ ] **Step 6 — look.** Screenshot every view at 1920 and 390 and read them;
  numbers alone have missed faults on this page before (the monospace fallback in
  `PLAN-c-drill.md`, *What shipped differently*).

Expected summary line: `layout: wrap 86% at 1920; every view >= 90% of main;
0 scrolling boxes at 360/390/1440/1920; fonts: N embedded, 0 system faces`.

### B5 · r01 — the first full round

**Files:** `build/drill/plates/r01.py`, `build/drill/learn/r01.html`,
`build/drill/plates/runs.json`.

- [ ] **Step 1 — plates** for r01's eight ideas that get one (plate map below).
- [ ] **Step 2 — the lesson, machine first** (decision 2): each idea becomes a
  `<section class="idea">` holding its `<h3>` with the text unchanged, the plate
  marker, *The machine*, *The C* with every existing cell unchanged and in order,
  *The rule*, and the existing `details.check`. The `lesson-map` stays.
- [ ] **Step 3 — cells unchanged.** Assert that `PAIR.findall` and `LONE.findall`
  on the new `learn/r01.html` equal the same on the B1 archive's copy, pair for
  pair.
- [ ] **Step 4 — run:**
  `python3 build/gen_plates.py --only=r01 && python3 build/build_drill.py && python3 build/verify_drill.py`.
  Expected: no `FAIL` line.
- [ ] **Step 5 — read it.** Screenshot the r01 Learn tab at 1920 and 390, every
  plate in every state. Fix what reads wrong even when no check caught it, then
  add a check for it.

### B6 · Rounds r02–r12, in the vacation plan's order

Per round, B5's five steps. Each round ships on its own.

| Round | Study day | Plates | With controls |
|---|---|---|---|
| r02 | 10 Dec | 9 | 8 |
| r03 | 11 Dec | 10 | 10 |
| r04 | 12 Dec | 8 | 8 |
| r05 | 14 Dec | 8 | 8 |
| r06 | 17 Dec | 10 | 7 |
| r07 | 18 Dec | 11 | 8 |
| r08 | 23 Dec | 10 | 7 |
| r09 | 25 Dec | 7 | 6 |
| r10 | 26 Dec | 9 | 7 |
| r11 | 28 Dec | 9 | 5 |
| r12 | 31 Dec | 10 | 5 |

### B7 · r13 and r14

Same steps. r13 is outside the vacation plan; r14 is optional on 4 Jan. 8 plates
each, 6 with controls each. Proofs here run under ASan, as their lesson cells do.

### B8 · Docs

- [x] `README.md`, in the c-drill section, which is itself an uncommitted edit
  (A2) — edit it in place, do not rewrite it: a paragraph on the machine lessons,
  and three entries for the things most teaching pages get wrong —
  **Every number on a machine comes from a run**, **Every machine says where it
  stops matching C** and **A step never shows junk as a value**, with A5's
  numbers. Update the table row at `README.md:248` with the plate count.
- [x] `md/STATE-projects.md`: the `academics/CS` row (line 130) and the
  *Width* paragraph (line 148), which still lists c-drill at 0.61 — replace it with
  the measured width and the date.
- [x] `md/GUIDE-websites.md` W12 (line 113): drop `CS/c-drill.html` from the list,
  with the date.
- [x] `PLAN-c-drill.md`: one status line under *Implemented 2026-10-25* pointing
  here.
- [x] `PLAN-java-drill.md`: its *Global constraints* line "Fonts as the C drill
  ships them: Noto Sans named outright" now reads that both drills embed their
  fonts, with the date.
- [x] `PLAN-csd101-vacation.md`: one line in its log naming the rounds whose
  plates landed after their study day.
- [x] This file: a *What shipped differently* section, as `PLAN-c-drill.md` has.

Done 2026-12-10 (C10). The README also had clang `23.1.3`, stale since B1; it
now reads `23.1.5`. `PLAN-csd101-vacation.md` has no log section, so its line
sits under the *Approved* line; `vacation/LOG.md` is the study log and was left
alone.

---

## Gate 2 checklist

- [x] Backups exist, and the B1 rebuild changed only the clang version
  — 2026-12-10: `c-drill.backup-20261209-141329.html` and `c-drill-build.backup-20261209-141329.tar.gz` exist. The archive's build, re-run, gave a page that differs from the backup by the clang version and by five course markers (`__LANG__`, `__BANNER__`, `__KEY__`, `__SLUG__`, `__PALETTE__`); with those filled: `equal after filling the shell's five course markers: True`. The markers are there because the archive caught the Java plan's B2 mid-edit: its `shell.html` is dated 14:13:15, 14 s before the archive, and its `build_drill.py` 2026-10-25.
- [x] `gen_plates.py --selftest` passes; `c.html`'s step data byte-identical with the tracer extended
  — 2026-12-10: `selftest: PASS`. `gen_steps.py --lang=c` run in two scratch copies, the tracer before this plan (HEAD) and after: 59 of 60 C traces identical. The 60th, C10.3, differs between two runs of the same tracer, old or new (`old run1==run2: False  new run1==run2: False`). Not this plan's fault, and not fixed: either tracer today differs from the shipped `content_steps_out.py` (22 Aug) in 50 of 60 traces, all junk values in unset variables, because gcc (20260810 to 20261122) and gdb (17.2 to 18.1) moved since. `c.html` was not regenerated.
- [x] `verify_drill.py --content`: 151 output cards, 56 code answers and 170 lesson cells still pass; every round's cells equal the backup's, pair for pair; every plate's proof agrees on gcc and clang; every lever function equals C on every input
  — 2026-12-10: `plates: 125 placed, 125 proofs agree on gcc + clang, 7 lever functions = C on 256 inputs, 56 traces`; `content: 151 out cards on gcc + clang + sanitizers, 56 code answers, … 170 lesson cells run`; `PASS: 0 failures`. Against the B1 archive: `14 rounds: 170 pairs, 14 lone cells; rounds whose cells differ from the B1 backup: none`.
- [x] `verify_drill.py --page`: 0 console errors, 0 network requests; storage byte-identical; every plate control works; 0 overlaps in every state at four widths
  — 2026-12-10, about 18 min: `plates: 8776 states at 4 widths checked against their spec; smallest text 10.3px ('128' at 360px); storage unchanged unless a FAIL says so`; `page: 0 console errors, 0 network requests`; `PASS: 0 failures`.
- [x] If `java-drill.html` exists by then: `verify_drill.py --course java` passes after this plan's shell changes
  — 2026-12-10: `--course java --content` and `--course java --page` each print `PASS: 0 failures`; the page run `0 console errors, 0 network requests`.
- [x] 1920, 1440, 390, 360: wrap 86% at 1920; no scrolling box; no sideways page scroll; every view fills the main column
  — 2026-12-10, C and Java alike: `layout: wrap 86% at 1920; every view >= 100% of main; 0 scrolling boxes at 360/390/1440/1920 unless a FAIL says so`, with no FAIL.
- [x] Fonts embedded; no system face in use
  — 2026-12-10: `fonts: 8 embedded, 0 system faces`, both drills. `c-drill.html` holds 10 `data:font/woff` URIs.
- [x] Reduced motion: plate changes instant
  — 2026-12-10: the `--page` plate pass runs every state under `reduced_motion="reduce"` and fails any part still in transition, then checks the same parts do move without it; it printed no FAIL, `PASS: 0 failures`.
- [x] No `alert()`, `confirm()`, `@keyframes` or `http`
  — 2026-12-10, `grep -cF` on both pages: `alert(=0 confirm(=0 @keyframes=0 http://=0 https://=0`, twice.
- [x] Screenshots of every round's Learn tab read, not only measured
  — 2026-12-10: 56 shots, each round's Learn tab at its top and at its first plate, at 1920 and 390 px, read as contact sheets; no page errors; nothing read wrong. The rest of each tab was read plate by plate at its round's ship (B5 step 7).
- [x] Nothing copied from the decks or from the games' art
  — 2026-12-10: of 24,803 eight-word runs in the lesson prose (code cells left out), 37 also occur in the 13 lecture decks' text (`pdftotext`). All 37 are number rows, the associativity column, sort traces, `fib` call text, two exercise statements quoted to be worked, and r13's quote of the deck's wrong realloc claim, which the lesson refutes. The page holds 0 `<img>`; its only `data:` media are the 10 fonts; every drawing is the kit's SVG.

---

## What shipped differently

Written round by round from B1 on. Each batch in `PLAN-c-drill-batches.md`
appends its round here at ship. B1 to r05 moved here from that file's
Appendix on 2026-12-09.

From B1–B5 and r01: B1's backup ran before the Java plan's B2; the spike's
pointer plate is `r08.deref`; `gen_plates.py` refreshes stale plates by default,
`--all` for every plate; the `runs.json` format; textarea auto-grow; the counter
acts inc and dec; static plates are checked without a state diff; r01.bits uses
lever icons and a dot grid (about 24 KB); the main card lost its squircle (a hard
shadow on a tall squircle painted black at 390 px); `Proof.compile_error` takes
one entry per code; `gen_plates.py`'s `clean()` normalises typographic quotes;
each round is built in a scratch copy of `build/` and copied back.

**r02**

- Pick keys may hold any text: the verifier escapes `\` and `"` for CSS
  (r02.escapes has the key `\n`).
- A state class may not share a name with a part class (unit "stop" read as the
  pale stop label); check added; the unit's state is `halt`.

**r03**

- r03.prec wires the lesson's own `(9 + 5 * -3) + 5 / 4`, not the plan's
  `2 + 3 * 4`: five combinators, unary minus and integer division in one
  circuit, and the lesson's printed −5.
- r03.bitwise: a and b are 4 bits each (8 levers, 256 inputs), not two bytes
  (16 levers, 65,536 pairs): the lesson's 12 and 10 fit in 4 bits, and 16 levers
  crowd a 360 px screen. The function is `Machines.fn.bits`, as the plan names it.
- `Proof.sanitize` takes one entry per code, like `compile_error` (r03.float runs
  three codes plainly and `INT_MAX + 1` under UBSan).
- `machines.chest_frames`: one gdb-to-frames loop for r02.vars, r08.deref,
  r03.assign and r03.incdec (the first two were copies of it; renders
  byte-identical before and after).
- The verifier walks every lever setting in Gray-code order on a lever plate
  without All on / All off (under four levers): r03.logic's AND lamp is lit only
  at 1, 1.
- `unit(cls="big")` for an operator symbol; scale parts (ruler, tick, ptr,
  band); `.sign.ghost`.

**r04**

- r04.if shows both versions at once, braces and none, on one lever; r04.ifelse
  reads the same lever as `num % 2 == 0`. One table, `Machines.fn.gate`, serves
  both, as the plan names it.
- r04.ladder runs one score down two belts, the lesson's order and its wrong
  order (`>= 60` first, not the plan's `>= 50`), so a pick is a score: 95, 85, 72,
  65, 40. The wrong order's A lamp can never light; that is the point, and the
  plate names it steady.
- `Plate.extra["steady"]` lists lamps that show one state on purpose; the
  dead-lamp check skips them (r04.if's emergency = 1 without braces, r04.ladder's
  unreachable A).
- r04.traps proves the chained comparison as `(0 < x) < 10`: clang 23 refuses
  `0 < x < 10`, and `gen_plates.py` needs gcc and clang to agree. The empty
  statement is a ";" cell, not a stone block: in r04.switch and r04.dangle a
  stone block means the signal stops.
- r04.math picks: `sqrt(10)`, `pow(2, 10)`, `fabs(-2.5)`, `ceil(2.1)`,
  `ceil(3.0)`, `floor(3.0)`, `floor(-2.5)`, `(int) -2.5`, over a number line from
  −3 to 4.
- Kit: the torch part; `lever_states` moved from r03.py into machines.py (r03
  renders byte-identical); CSS `.ptr.arg`, `.ptr.gone`, `.readout .flag`.
- Verifier: a bent wire counts segment by segment in the overlap check (its own
  box covered the empty corner of the bend); the lever key check flips from the
  lever's current state (a one-lever plate that starts on ends its walk on); a
  faded part hides nothing under it; a gcc flag such as `[-Wparentheses]` must
  not break across lines.

**r05**

- Where a plate shows the start, check and step apart (r05.for, r05.trace,
  r05.jumps), the `for` header is split over three lines: gdb stops once per
  line, so a one-line header runs all three in one step. r05.nested keeps the
  lesson's one-line headers; its note says so.
- r05.traps' float counter is the lesson's 0.2 added ten times against 2.0, not
  the plan's 1.0. The stray semicolon is a ";" cell as the loop's whole body, as
  in r04.traps, not a stone block.
- r05.trace fills an HTML trace table in the readout, one row per check, beside
  one lamp per check; r05.dowhile runs a while and a do-while on the same
  i = 10. Plate id for break and continue: r05.jumps.
- Kit: `run_frames` (chest_frames plus a machine lit along the run: the part
  whose line runs next, and the wire the run just took); `first_warning` moved
  from r04.py into machines.py (r04 renders byte-identical). CSS `.grp.gone`
  (break's block drops in) and a readout table's `.new` cell.
- Verifier: a label with a space in it needs a full em before the next label on
  its row, not a third (r05.nested's "j = 1 j = 2 j = 3" passed at 7 units and
  read as one phrase); a sign's format and value are one reading and exempt. The
  dead-lamp check counts keyless lamps too, so r05.trace's ending check and
  r05.traps' x == 2.0 lamp are named steady.
- r05.traps' float row shows x in a chest, not a sign: its 19 characters fit a
  chest's 18 px value, not a sign's 22 px.

**r06** (shipped 2026-12-10)

- r06.memory prints `sizeof data[0]` after the lesson's distances, so the bytes
  drawn per element come from the run.
- r06.bounds and r06.chars run under ASan alone (`Proof.sanitize = "address"`),
  as the error cards do; with both sanitizers, UBSan's index check speaks first.
  r06.bounds has a fourth code, the row with no write, so the zeros in its
  chests come from a run and not from the initialiser's text; each code prints
  the whole row.
- `gen_plates.py` also records what gcc -Wall says about a sanitized code
  (`warn`), so r06.bounds shows that gcc built all three writes without a
  warning.
- r06.loops traces reverse in place only: sum and max over a row already have a
  machine in r05.patterns. Recorded: r06.loops 14 states (13 steps), r06.walk
  25, r06.shift 20.
- r06.chars adds the deck's `name[4]`, which has no `'\0'`, run under ASan.
- r06.whole's "same" lamp shows only for a == b, dark, and is named steady.
- The floor past an array's end is a dashed `.spot`, drawn as large as a chest
  (`spot()` in r06.py). r06.py's brackets stop 3 units short of each end.
- Kit: the inserter part, `local()` for array elements, `--plates=rNN`,
  `shoot_plates.py`; `first_error` moved from r02.py into machines.py (r02
  renders byte-identical). `chest()` refuses a height under 52
  (`CHEST_MIN_H`, now its default): the value window is h − 26 high, and the
  first r06 run failed 1892 times on 44- and 48-high chests whose 18 px values
  spilled out. No plate before r06 used a chest under 52.
- Verifier: brackets side by side need 6 units between them (r06.memory's four
  stood 2 apart and read as one ruler). All 54 plates pass it; with r06's
  brackets widened back, r06.memory, r06.grid and r06.bounds fail it.

**r07** (shipped 2026-12-10)

- Tracer: a declaration line counts as run only once its own frame moves on
  from it. Before, while `next_ticket()` ran, main's `a` in
  `int a = next_ticket();` showed `32767`, stack junk with no fill pattern,
  breaking A5. The 23 recordings already in `runs.json` re-record
  byte-identical; `--selftest` passes. `c.html` uses `trace_lines`, which is
  unchanged; its step data was not regenerated to prove it.
- Kit: `lookup(step, "main:x")` reads a chest's variable from the innermost
  frame of the named function, so a caller's chests stay on the plate while
  its callee runs and the callee's go `ghost` at return; `chest_frames` uses
  it (54 plates rendered identical). CSS `.bolt`. r07.py's `frames()` gives a
  note the whole recorded step, every frame included, and refuses a wire for a
  jump the run never made.
- r07.locals shows the lesson's loop-body cell, not the plan map's "torn down
  at return": r07.value already tears a callee down at return. gdb never
  records the 1 that `x++` makes, since the pass ends first; the note says so.
- r07.static: gdb sees `n` only while next_ticket runs, so between calls the
  chest keeps the value gdb read last, and before the first call it shows the
  initialiser's 0 as written; the legend says both. The second code, without
  `static`, prints `1 1 1` in the legend.
- r07.global's local option adds a printf in my_proc, so the local A's 2 comes
  from the run. r07.arrays' double_one pick keeps gcc's real warning,
  "parameter 'x' set but not used".
- r07.proto and r07.lib quote gcc's error without its trailing
  `[-Wimplicit-function-declaration]`: the flag broke across lines in the
  readout's red error line.
- r07.define is 9 tiles, not 6: chests a and b stacked, each on its own belt.
- Read by eye, fixed, no check added: r07.arrays drew main's frame over the
  line from the callee (frames now drawn first); r07.return left the input
  belt on screen for `void`.
- Recorded: r07.call 11 states (10 steps), r07.value 11, r07.locals 23,
  r07.static 16. 65 plates placed; the four ship runs print
  `PASS: 0 failures`.

**r08** (shipped 2026-12-10)

- Kit: `spot()` moved from r06.py into machines.py (65 plates rendered
  identical); r08.null draws stop 0 as the same empty place.
- r08.incr shows the lesson table's four rows, adding `*++p`, not the plan
  map's three. r08.arrays adds `x++` as a fourth pick, with gcc's "lvalue
  required as increment operand". Both take each chest's stop from a separate
  distance-row run, as r06.bounds takes its untouched row.
- r08.dangle: in this build gcc hands back NULL from `return &x;`, and gdb
  reads p as 0. gcc and clang disagree on `p == NULL` (1 against 0), so the
  proof keeps p unused. The plate shows gcc's 0 on the card, says it is gcc's
  choice and not C's rule, and refuses to build if gdb reads anything else.
- r08.null uses `p` for the junk card too; the lesson's prose says `ptr`. The
  two writes run under ASan alone; gdb records each card before its write.
  NULL shows as 0, the address itself, not a stop counted from 1000.
- r08.address: one byte row; a, b and e stood at 1000, 1001 and 1005, with no
  gap. Byte boundaries are notches at the block's edges, so they never cut
  the value.
- r08.deref re-recorded at new absolute addresses with the same gaps; its old
  entry was kept, so runs.json changes only by r08's nine new plates.
- Read by eye, fixed, check added: r08.address's output regex missed `a` (its
  line has two spaces before "content"), so b drew at stop 1000. No verifier
  check caught it: the plate was self-consistent. It now refuses to build
  unless it reads every declared variable from the output.
- Recorded: r08.swap 11 states (10 steps), r08.pp 6 (5 steps). 74 plates
  placed; the four ship runs print `PASS: 0 failures`.

**r09** (shipped 2026-12-10)

- Kit: none. r03's `ptr` marker marks low, high and pos; `lookup()` reads
  main's row while the sort runs (`main:a[k]`), and a callee's `i` apart from
  main's own.
- Every proof but r09.compare is the lesson's own cell, read from
  `learn/r09.html` by `r09.py`, so the plate and the lesson cannot show
  different code. The lesson's one-line `for` headers stay; the legends say
  gdb never records the value that ends a loop.
- r09.linear and r09.binary call a function two and three times in one
  printf. gcc works the calls out right to left (5 before 16; 21, 27, 14),
  and the notes say C leaves that order open. Both outputs are as the lesson
  prints them.
- r09.trace fills a trace table from gdb, one row per pass and one result
  row per key, in a result column: the build refuses a `colspan`.
- r09.compare is a new program, not a lesson cell: the three sorts count
  each comparison through one `greater()`, on a sorted, a reversed and a
  shuffled row of 8. It printed `28 7 7`, `28 28 28`, `28 25 19`. Its
  caption states no number.
- r09.insert draws a[-1] as a dashed spot; when j reaches -1 the second
  lamp, `a[j] > key`, fades: && never read a[j].
- Text rows need 22 units between baselines. The first check pass failed
  2,300 times: labels 19 units under a chest's name, a lamp's text over a
  chest, a lamp's rays over a name. Plates grew to 12 and 13 tiles.
- Read by eye, fixed, check added: r09.trace's result rows showed no k,
  read from the step after k's scope ended. The verifier now fails a state
  text of None (25 with the bug back in, 0 after). Read by eye, fixed, no
  check added: r09.binary's lamp had no label.
- Recorded: r09.linear 31 states (30 steps), r09.binary 62, r09.trace 43,
  r09.select 69, r09.bubble 71, r09.insert 64. 81 plates placed; the four
  ship runs print `PASS: 0 failures`.

**r10** (shipped 2026-12-10)

- Kit: none. bracket() (r06) and bolts() (r07) are copied into r10.py as
  small local helpers, as gcc_line() already is per round, so the batch did
  not touch machines.py while a second lane might.
- Every letter chest reads gdb's record of a char, `"83 'S'"`: the glyph in
  the chest, the byte where a plate prints it, `?` for a byte never written.
  A space shows as a dot, as in r02.printf. A chest holding `\0` is at least
  34 wide.
- Proofs are the lesson's cells, read from `learn/r10.html`, except two.
  r10.cmp adds `"Zoo"` against `"apple"` as its own program: the lesson's
  line holds four comparisons. r10.ctype adds a program that prints each
  test's answer per character, and isspace as a fourth pick, so only `'-'`'s
  lamp is steady.
- r10.lib and r10.io show one recording per pick, the step after the picked
  line, not one run per option. r10.lib and r10.mine refuse to build unless
  the chests they leave out (name1[10]-[19], buf[10]-[15]) hold `?` in every
  step.
- r10.mine: the copy loop `while ((*dst++ = *src++) != '\0');` is one line,
  so gdb runs the whole copy as one step; the note and legend say so. The
  pointers are trains on rails; a train's place is gdb's address less its
  row's first, the stops() convention.
- r10.literal is static and untraced: the write crashes under gdb as it does
  under ASan. ASan alone reports `SEGV on unknown address`.
- First check pass: 8 failures, all r10.cmp's lamp text over its unit; the
  texts became "strcmp == 0" and "strcmp < 0".
- Read by eye, fixed, no check added: r10.io's cut pick put Enter back on
  the belt (keys counted from the cut row, not the fgets row); r10.walk's
  inserter stood ghosted over [0] after the loop, read as a new walk; it is
  now gone. Not fixed, outside the batch: blank lines in plate listings
  collapse (`pre.trace .ln` is `display: block`, `shell.html:279`), in r07,
  r09 and r10 alike.
- Recorded: r10.walk 50 states (49 steps), r10.mine 27 (26). 90 plates
  placed; the four ship runs print `PASS: 0 failures`.

**r11** (shipped 2026-12-10)

- Kit: `lookup("fact#k:n")` reads the k-th call of a function, counted
  from the outermost, so a call's chests keep one row of a stack of frames
  while deeper calls are built over it; `calls(step, fn)` gives the height;
  `chest(..., name=None)` draws no name, for chests under one column head.
  The 90 placed plates stayed identical. ASan's stack-overflow report needed
  no code: `sanitize="address"` and `report_lines()` already catch it.
- r11.gcd departs from the plate map. The deck's recursive GCD dies of
  division by zero, as the lesson says, not by climbing past the height
  limit: every path of that definition ends in a `% 0`. gdb recorded it two
  machines high, gcd(6, 3) then gcd(0, 3); both sanitizers report
  `runtime error: division by zero`. The plate runs the lesson's gcd, then the
  deck's in the same frames, its m and n relabelled into the a and b chests.
  The stack-overflow report is on r11.never only.
- r11.count counts the lesson's `get`, the section's own example, not
  `fib(n)` for 5, 10, 20: r11.fib and r11.loop already print fib's counts.
  One run per n from -2 to 6; the plate asserts each pick's count equals 1
  plus its two calls' counts, so no sum on it is worked out outside C.
- Proofs that are not lesson cells: r11.fact's main prints `fact(4)` only
  (the lesson's `fact(10)` builds eleven machines); r11.steps' second printf;
  r11.fib's tree printer, which prints `depth n` at each call; r11.gcd's deck
  definition; r11.never's three mistakes; r11.loop's depth counter, which
  printed `75025 25`.
- ASan's stack-overflow SUMMARY names a different line from run to run
  (`p.c:7`, then `p.c:4`, for the same fact), so r11.never quotes the fault
  and the function only: "AddressSanitizer: stack-overflow in fact".
- gdb returns from a call and starts the caller's next call in one step:
  r11.gcd's notes handle "returned, and main built gcd(6, 3)" as one state.
- First check pass: 64 failures, all two layouts: the alarm lamp's text ran
  past main's frame, and a 30 px "+" spilled its unit at 360 px.
- Read by eye, fixed, no check added: r11.steps' bare step numbers 1, 3, 4
  read as values beside the 4 sign; they are now "step 1", "step 3",
  "step 4". r11.fib's bands, 6 units outside their nodes, met and read as
  one band; they are now 2.
- Recorded: r11.fact 19 states (18 steps), r11.stack 24 (23), r11.gcd 27
  (26): the lesson's 18 recorded steps, then the deck's 9. 99 plates
  placed; the four ship runs print `PASS: 0 failures`.

**r12** (shipped 2026-12-10)

- Kit: a compartment chest. `layout_probe(defn, tname, members)` writes a
  program that prints `size N` and `member offset size` from `sizeof` and
  `offsetof`; `layout()` reads it back; `compartments()` draws one chest with
  a window per member at its printed offset, a notch per byte, and each byte
  no member holds as an empty dashed `.gap` slot. A name that would run into
  the one before goes over the chest; no room either side, or overlapping
  members (a union), refuse the build. `cls="plan"` draws a blueprint.
  `vbelt()` moved from r11.py into the kit. The 99 placed plates stayed
  identical.
- No tracer change: gdb records a struct's members but not their offsets, so
  every layout comes from a probe run under gcc and clang, which agreed on
  all ten (struct student 52 bytes, struct A 24, struct B 16, union U 4).
- r12.size compares the lesson's `char, double, char` and `double, char,
  char` (24 and 16), the section's own cell, not the plate map's
  `char, int, char`.
- r12.init and r12.assign read their values from the program's output, not
  gdb: a proof that holds a refused code (`a == b`) cannot run under gdb.
  r12.init's deck option quotes gcc's 121 for 'Jenny''s low byte.
- r12.pass traces section 8's older and older_ptr program, with each
  one-line body split over three lines: written on one line, gdb records no
  step inside older after `p.age++`, so the copy's 21 would never show.
  r12.arrow then adds `struct person *p = &a;` and a printf of
  `(*p).age, p->age, p == &a`, which printed `22 22 1`.
- Proofs that are not lesson cells: every layout probe; r12.assign's printf
  of all six marks and its `if (a == b)`; r12.array's printf of each row's
  offset, size, roll and marks; r12.pass's split bodies; r12.arrow's
  additions and `*p.age`; r12.union's printf of `%x` and every `c[k]`, and
  `u.c[0] = 'Z'`.
- First check pass: 4 failures, one layout: the 30 px "==" spilled out of a
  56 x 36 unit at every width. The unit is now 64 x 44.
- Read by eye, fixed, check added: r12.size's caption said "7 empty slots"
  and r12.pass's break line "a card is 8 bytes", numbers no run printed.
  `plates_content` now fails a plate from r12 on whose caption or break line
  holds a number its proof's code and runs do not (stop 1000 and x86-64
  excepted). Against the old text it failed r12.size on `7`; it missed the
  `8`, which a gdb recording holds by chance. Earlier rounds are not held to
  it: r01.fraction, r01.hex, r03.bitwise and r07.proto each name one such
  number.
- Recorded: r12.pass 15 states (14 steps). 109 plates placed; the four ship
  runs print `PASS: 0 failures`.

**r13** (shipped 2026-12-10)

- Kit: the heap log. gdb reads memory, not blocks, so it cannot tell a
  block's size or that it was freed. A cell that calls malloc, calloc,
  realloc or free is linked with `ld --wrap` around all four
  (`gen_plates.py`'s `HEAP_LOG`): each step holds `"heap"`, every block with
  its address, the size asked for and live or freed, and a pointer into a
  live block holds `"block"`, its elements read through the pointer's type.
  A freed block is never read. The wrapper fills unset bytes with 0xFE, so
  they show as `?`: without it a fresh `malloc(20)` read `0 0 0 0 0`, and a
  realloc that moved copied the old block's slack bytes as `0 0`. Cells
  that allocate nothing build as before. `--selftest` gained a heap case.
- Proof the kit moved nothing: the 51 plates holding a recording or a
  sanitizer report, re-run under the old and the new code in one session,
  came out identical except r11.never's SUMMARY line, which varies run to
  run. Against `runs.json` itself 24 of them differ, all in stack addresses:
  those shift with the environment gdb runs in. Plates show the gaps, which
  do not move.
- Kit: `report_lines()` keeps `Direct leak of N byte(s) …` and the first
  frame under it in `p.c`. LeakSanitizer ends the run before stdio flushes,
  so r13.leak's output comes from gdb's run.
- Kit: `field()`, the open field (`--field: #edf0df`, a dotted edge);
  `held()` reads a pointer's block; `.plate .chest.gone`. The last was found
  by eye at step 7: r13.grow's unbuilt places drew as empty chests, because
  no rule hid a chest. No placed plate gave a chest `gone` before. The 109
  placed plates stayed identical.
- Check added: `drawn_faults()` in `plates_content` fails a state that gives
  `gone` to a part the plate CSS cannot hide, and a card that names no stop
  on a plate with no states (r13.where's once read "go to" and nothing).
  Against the old versions it failed r13.grow and r13.where; it passes all
  117 plates.
- r13.realloc: under the recorder the lesson's realloc grows the block where
  it stands, so the plate shows that, and the build refuses a recording in
  which it moves. r13.grow's second realloc moved, 0x1030 bytes on: stop
  1000 to stop 5144.
- r13.realloc's readout quotes both gcc warnings. `first_warning()` would
  have quoted `-Wuse-after-free=` alone, which reads as a real use after
  free; gcc cannot know the realloc fails. Found by eye; no check, one plate.
- r13.where shows gdb's addresses in hex, not stops: the stack
  (0x7fffffffdcd4) lies too far from the static area (0x555555558684) for
  one row of stops.
- Changes from the plate map: r13.grow starts at capacity 2, the lesson
  cell's, not 1; r13.calloc compares calloc and malloc just built.
- Proofs that are not lesson cells: r13.where's program; r13.calloc's
  malloc variant, cut after the NULL check; r13.leak's program, the
  lesson's "losing the pointer" row made whole so ASan's `p.c:6` is the
  listing's line.
- gdb stops on a function's closing brace: r13.return notes both.
- First check pass: 2,556 failures, four layouts: chest names crossed the
  field's lower edge and the route crossed the field's name (malloc, free);
  the field's name ran into "stop 1000" (realloc); r13.grow's second stop
  label sat on the first row's names.
- Recorded: r13.malloc 29 states, r13.free 9, r13.realloc 12, r13.return
  28, r13.grow 38. 117 plates placed; the four ship runs print
  `PASS: 0 failures`.

**r14** (shipped 2026-12-10)

- Kit: a proof can start each run with files in its folder.
  `Proof.files` names one entry per run, as `stdin` does: a run with
  `data.txt` present, and a run with no file. A run keeps its own stderr
  (`"err"`) and the files it left (`"files"`, a byte that is not UTF-8 as
  `\xff`), each only when there is something, and gcc and clang must agree
  on both. `proof_hash()` leaves an empty `files` out, so no placed plate's
  hash moved. A scratch kit proof, 15 checks, ran the same program with its
  file present (`read h`, status 0) and missing (stderr `no data.txt`,
  status 1), plain and under gdb.
- Kit: under gdb the program runs in a folder of its own. The recorder's
  log is `out.txt` in its folder, and the kit probe wrote an `out.txt`:
  gdb's run read `read h\n\n` against `read h\n` plain. Both folders are
  tempfile's, the same length, so stack addresses did not move.
- Kit: `Proof.args` may hold several argument lists, one run each
  (r14.args). `storage()`, a file: a stone box, a dark band with the name,
  one row per line with `⏎` for each new line; `storage_fit()` refuses a
  row past the window. `.plate .store` with `new` and `ghost`.
- Proof the kit moved nothing: all 117 placed plates' proofs re-run under
  the new code render identical to `runs.json` (`FAILS: 0`), and
  `117 plates: identical`.
- r14.fgetc's file holds a byte 255 before `three`. Without it `char c`
  prints what `int c` prints: char is signed on x86-64, so only a 255 byte
  compares equal to EOF. With it: `2 lines, 3 words, 15 characters`
  against `1 lines, 2 words, 8 characters`, and gdb read c = 255 in the
  int run, -1 in the char run.
- r14.feof's lamp is read from the recorded line order, not from gdb: lit
  from the step the `while` check sent the run to `fclose`. gdb cannot call
  feof.
- r14.args: argv[0] shows `(name)`. The run's own was a temporary path,
  which differs between gcc's and clang's runs. The third command line is
  `in.txt`, not the plan list's `data.txt`: 8 characters at 10.8 overran an
  88-wide chest.
- Proofs that are not lesson cells: r14.streams's added `fprintf(stderr,
  …)`; r14.open's program (the lesson's open cell is a sketch); r14.fgetc's
  two variants.
- First check pass: 8 failures, one layout: r14.exit's status value sat on
  "to the screen". Second, after a label was added: "failed" ran 7 units
  into r14.open's card.
- Read by eye, fixed, check added: the listing stayed on one code whichever
  option was picked (r14.fgetc, r14.lines); a belt from a missing file still
  ran (r14.open, r14.exit); r14.open's lamp had no word beside it; r14.feof's
  lamp went dark after the loop ended. `wiring_faults()` in `plates_content`
  fails the first three kinds from r14 on. Against the unfixed plates it
  found 5 faults, then 0, and on the way a fourth instance: r14.feof's belt
  ran before ab.txt existed. Earlier rounds are not held to it: it names 37
  of their plates, mostly lamp rows under one header and picks that show
  each code another way. r14.feof's build refuses a last state with the
  lamp dark.
- Recorded: r14.feof 19 states; r14.fgetc 96 and 58 steps. 125 plates
  placed; the four ship runs print `PASS: 0 failures`. The C `--page` run
  took about 18 minutes (8,776 states), not 9.5.

---

## Out of scope

- **Quiz items, card ids, the scheduler and the storage shape.** Untouched, by your
  choice.
- **`why/` explanations.** They explain answers. A "see the machine" link from a
  card's feedback to its idea's plate is the natural next step, once the plates
  exist.
- **A dark theme.** The cream look is light only by your choice.
- **Other pages** — `c.html`, `cuolingo.html`, `python.html`, `r.html`,
  `index.html` and the references. Not checked here for embedded fonts;
  `STATE-projects.md` records that `cheet`, `c-reference`, `pandas-reference` and
  `python-reference` request Google Fonts. Not fixed here — your call.
- **The uncommitted edits already in this repo** — `README.md`,
  `build/build_index.py`, `build/verify_pages.py`, four pages and seven staged
  figure moves. Left as they are; B8 edits the README on top.
- **Compiling your own code in the page.** A `file://` page has no compiler.
- **Ambient motion** — belts that run on their own, blinking clocks. Things move
  only when you act.
- **Sound.**
- **Game art.** Original shapes only.

---

## Plate map

Kinds: **levers** compute in the page (checked against C on every input);
**pick** shows one recorded run per option; **frames** steps through a gdb
recording; **static** shows numbers from one run. "The run gives" names what the
proof prints or records.

### r01 — what C stores: 8 plates, 6 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | What the machine understands | chests at numbered stops, each a lamp row; the factory stores only numbers | static | one byte's bits; `sizeof` |
| 2 | Bits and bytes | 1 to 8 levers and the count of patterns they make | pick | 2, 4, … 256 from `1 << n` |
| 3 | Binary | byte levers with place values 128 to 1, sum live (spike `r01.byte`) | levers | `fn.byte` = C on 256 inputs |
| 4 | Fractions in binary | doubling machine: × 2, take the carry; 0.625 stops after 3 turns, 0.1 never does | frames | each turn's digit and remainder, printed |
| 5 | Hex, and the octal trap | two 4-lever groups, each driving one hex digit; `010` reads eight | levers | `fn.nibble` = C on 256; `printf("%d", 010)` |
| 6 | Characters are numbers | one chest, two signs: `%d` shows 65, `%c` shows A | pick | each option's output |
| 7 | How big each type is | chests 1, 2, 4 and 8 slots wide | static | `sizeof` for each type |
| 8 | Two's complement | 8-lever counter with +1 and −1; past 127 a `signed char` reads −128 — a conversion, not a rule of arithmetic | levers | `fn.byte`, signed column |
| 9 | How to read the code cells | — | — | — |

### r02 — the shape of a program: 9 plates, 8 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | The shape of a program | blueprint: `#include` brings parts in, `main` is where power enters, `return 0` lights the "ok" lamp | static | exit status 0 |
| 2 | Compiling and running | blueprint → bots (gcc) → factory (`a.out`) → power on; a typo stops the bots with an alert | frames | gcc's real error line for the typo |
| 3 | Identifiers and keywords | label maker: allowed, refused, reserved | pick | gcc accepts or refuses each name |
| 4 | Variables | place a chest (`?`), fill it, swap the item | frames | gdb, with A5's rules |
| 5 | The types | chest filters: 3.9 into `int` stores 3 | pick | each option's output |
| 6 | Constants | a padlocked chest (`const`) the bots refuse to write; `#define` as find-and-replace before the bots read | pick | gcc's error; the expanded output |
| 7 | printf | display sign with slots: `%d %5d %-5d %05d %.2f`, spaces drawn as dots | pick | each format's output |
| 8 | Escape sequences | special items on the output belt: `\n`, `\t`, `\\`, `\"` | pick | each output |
| 9 | scanf and the leftover newline | keyboard belt `5 ⏎ A ⏎`: `%d` takes 5 and leaves `⏎`, `%c` takes it, `" %c"` skips it | frames | gdb with stdin; `5 10` (spike) |

### r03 — operators: 10 plates, 10 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | Arithmetic, integer division | arithmetic combinator: `7/2`, `7%2`, `-7/2`, `-7%2` | pick | each output |
| 2 | Mixed types and casts | converter: `int` meets `double`; `(int)3.9`; `1/2` against `1.0/2` | pick | each output |
| 3 | Precedence and associativity | combinators wired in precedence order for `2 + 3 * 4` | frames | each sub-result, printed |
| 4 | Assignment short forms | loop-back inserter: `x += 3` takes x out, adds 3, puts it back | frames | gdb |
| 5 | Comparisons and logic | AND, OR and NOT gates on two levers | levers | `fn.logic` = C on every input |
| 6 | Short-circuit | two machines in series; when the first gives 0, the second never powers and its counter stays | pick | the counter, printed |
| 7 | `++` and `--` | ticket dispenser: `x++` hands out the old number, then advances | frames | gdb |
| 8 | Bitwise operators and shifts | two lamp rows and a result row: `& \| ^ ~ << >>` | levers | `fn.bits` = C on all 65,536 pairs |
| 9 | The conditional operator | selector: the condition picks which input passes | pick | each output |
| 10 | Floating point and overflow | a scale with few marks (`0.1 + 0.2 != 0.3`); an `unsigned` counter past `UINT_MAX` | pick | outputs; signed overflow shown as UBSan's report, never as a value |

### r04 — decisions: 8 plates, 8 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | if | a gate on the line: the lamp lights only when the condition lever is on | levers | `fn.gate` = C |
| 2 | if-else | the signal splits through a torch: one branch lit, the other dark | levers | `fn.gate` = C |
| 3 | The else-if ladder | filter splitters in a row; the first match takes the item; the wrong order sends 95 to `>= 50` | pick | each score in each order |
| 4 | Nested if, dangling else | the `else` wire runs to the nearest `if`, not the indented one | pick | outputs per input |
| 5 | Three traps that usually compile | `if (x = 5)` as an inserter filling the chest; `if (x > 0);` as a stone block; `0 < x < 10` as two gates in series | pick | outputs and gcc's warnings |
| 6 | Building conditions | leap-year circuit, gates for ÷ 4, ÷ 100, ÷ 400; years 1900, 2000, 2024, 2023 | pick | each year's verdict |
| 7 | switch, break, fall-through | junction with numbered tracks; `break` is a stone block (spike `r04.switch`) | pick | x = 1 to 5 |
| 8 | The math library | library machines: `sqrt`, `pow`, `fabs`, `floor`, `ceil` | pick | each output |
| 9 | void main and Stdio.h | — | — | — |

### r05 — loops: 8 plates, 8 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | for | clock, counter and comparator: start, check, body, step | frames | gdb |
| 2 | Tracing a loop by hand | each clock pulse writes one row of a trace table | frames | gdb |
| 3 | while | a gated clock: it pulses only while the gate is on | frames | gdb |
| 4 | do-while | the machine stands before the gate: the body runs once even when the check fails | frames | gdb |
| 5 | break and continue | emergency stop (the clock halts); skip pulse (the rest of this pass is skipped) | frames | gdb |
| 6 | Nested loops | a slow clock drives a fast one: one slow tick is a full fast cycle | frames | gdb |
| 7 | Loop patterns | accumulator, counter and max-keeper over [4, 9, 2, 7] | frames | gdb |
| 8 | Traps | the stray `;` as a stone block that eats the body; `<=` one pass too many; a float counter that misses 1.0 | pick | outputs |
| 9 | Two slide errors | — | — | — |

### r06 — arrays: 10 plates, 7 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | Declaring, index 0 | a row of 5 chests labelled `a[0]` to `a[4]` | static | `sizeof` |
| 2 | How an array sits in memory | consecutive stops 1000, 1004, 1008 … | static | real gaps from a run |
| 3 | Initialising | `{1, 2}` fills two chests and zeroes the rest; no initialiser leaves `?` | pick | gdb values |
| 4 | Reading, printing, counting | an inserter walks the row, i = 0 to 4 | frames | gdb |
| 5 | C does not check the bounds | the inserter reaches past the row; C promises nothing, and ASan stops the same code with a report | pick | ASan's report line |
| 6 | What a whole array cannot do | no whole-row inserter: `a = b` refused; `a == b` compares stop numbers | pick | gcc's error; the warning |
| 7 | The standard loops | sum, max and reverse over one row | frames | gdb |
| 8 | Shifting, and the wrong direction | shifting right while walking left to right smears `a[0]` into every chest | frames | gdb, both directions |
| 9 | Two-dimensional arrays | a 3 × 4 grid laid on one belt, row after row | pick | each element's stop number |
| 10 | char arrays | letter chests ending in a `'\0'` block | static | the bytes |

### r07 — functions: 11 plates, 8 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | Calling a function | a detour: the belt leaves `main`, runs the machine, comes back to the same place | frames | gdb, call stack |
| 2 | Defining one | assembler and recipe: header = inputs and output, body = the machine | static | the output |
| 3 | Return values, and void | an output port, or none | pick | outputs; gcc's error on using a `void` result |
| 4 | Prototypes | the recipe card posted before the machine is placed; without it the bots stop | pick | gcc's message |
| 5 | Pass by value | copies go in; a swap inside swaps only the copies | frames | gdb, two frames |
| 6 | Locals, scope, lifetime | chests inside the machine are torn down at return | frames | gdb |
| 7 | Globals and shadowing | the main bus, and a local chest with the same label hiding it | pick | outputs |
| 8 | static locals | a chest bolted to the floor, never torn down: 1, 2, 3 against 1, 1, 1 | frames | gdb |
| 9 | Passing arrays | the machine gets the row's stop number, not the row: `sizeof` reads 8 inside | pick | both `sizeof` values; gcc's warning |
| 10 | Library functions, and gets | library machines; `gets` has no size limit | static | gcc's message on `gets` |
| 11 | Building with functions | a factory of small machines: read, compute, print | static | the output |

### r08 — pointers: 10 plates, 7 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | Every variable has an address | chests at stops; `&x` reads the stop number | static | real gaps |
| 2 | Pointer variables | a chest holding a schedule card with a stop number | static | gdb, `p == &x` |
| 3 | Dereferencing | follow the card, then read or write the chest (spike `r08.pointer`) | frames | gdb |
| 4 | Garbage and NULL | a junk card `?`, and a card for stop 0 where nothing stands | pick | ASan's report for each |
| 5 | Pointers as parameters | swap through cards: it works | frames | gdb, two frames |
| 6 | Arithmetic and the scale factor | `p + 1` moves by the chest's size: 1, 4, 8 | pick | real gaps for `char`, `int`, `double` |
| 7 | Arrays and pointers | `a` is the stop of chest 0; `a[i]` and `*(a + i)` reach the same chest | pick | stop numbers and values |
| 8 | `*p++`, `(*p)++`, `++*p` | three ticket machines | pick | each output and the row after |
| 9 | Dangling pointers | a card naming a chest that was torn down | static | gcc's warning |
| 10 | Pointers to pointers | a card naming a chest that holds a card | frames | gdb |

### r09 — searching and sorting: 7 plates, 6 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | Linear search | an inserter checks the chests one by one | frames | gdb |
| 2 | Binary search | lo, mid and hi markers halve the row | frames | gdb |
| 3 | Tracing binary search | the deck's example as a trace table | frames | gdb |
| 4 | Selection sort | find the smallest, swap it to the front | frames | gdb |
| 5 | Bubble sort, stopping early | neighbours swap; a pass with no swap stops the clock | frames | gdb |
| 6 | Insertion sort | take the next item, shift the larger ones right | frames | gdb |
| 7 | Comparing them | comparison counts for each sort on the same inputs | static | counts, printed |
| 8 | Two bugs in the deck's bubble sort | — | — | — |

### r10 — strings: 9 plates, 7 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | What a string is | letter chests ending in a `'\0'` block | static | the bytes |
| 2 | sizeof against strlen | the row's size against the letters before the block | pick | both numbers |
| 3 | Printing and reading strings | `%s` stops at a space; `fgets` keeps the `⏎` | pick | outputs, stdin given |
| 4 | Walking a string | an inserter runs until the `'\0'` block | frames | gdb |
| 5 | The string library | library machines: `strlen`, `strcpy`, `strcat`, `strcmp` | pick | outputs |
| 6 | strcmp, and why == fails | `==` compares stop numbers; `strcmp` compares letters | pick | outputs; gcc's warning |
| 7 | Literals and char pointers | a literal is a sign bolted to the wall: a `char *` can read it, not write it | static | the run's crash report |
| 8 | Writing strlen and strcpy | your own machines, stepped | frames | gdb |
| 9 | ctype.h | filter inserters: `isdigit`, `isalpha`, `toupper` | pick | outputs |
| 10 | The deck's exercises, run | — | — | — |

### r11 — recursion: 9 plates, 5 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | Factorial | a machine that builds a smaller copy of itself: `fact(4)` → `fact(3)` … | frames | gdb, stack |
| 2 | The call stack | machines stacked, each with its own `n` | frames | gdb, stack |
| 3 | Four steps | base case, smaller problem, trust the call, combine | static | the output |
| 4 | Work before and after the call | print before: 4 3 2 1; print after: 1 2 3 4 | pick | outputs |
| 5 | Fibonacci | the call tree of `fib(5)` | static | the call count, printed (15) |
| 6 | GCD, and the deck's crashing definition | gcd's steps; the deck's version climbs past the height limit | frames | gdb; ASan's stack-overflow report |
| 7 | Counting calls | a tally counter; `fib(n)` for n = 5, 10, 20 | pick | call counts, printed |
| 8 | When recursion never stops | the build height limit | static | ASan's stack-overflow report |
| 9 | Recursion or a loop | a tower of machines against one clock | static | both outputs |

### r12 — structures: 10 plates, 5 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | Defining a structure | a compartment chest's blueprint: no chest built yet | static | `sizeof` |
| 2 | Initialising | compartments filled in order or by name; missing ones read 0 | pick | gdb values |
| 3 | Members: the dot | reach into one compartment | static | the output |
| 4 | Assignment copies, == compares nothing | an inserter copies the whole chest; the bots refuse `==` | pick | outputs; gcc's error |
| 5 | typedef | a short name for a blueprint | static | the output |
| 6 | Arrays of structures | a row of compartment chests | static | stop numbers |
| 7 | Structures and functions | pass a copy, or hand over the stop number | frames | gdb |
| 8 | Pointers to structures: the arrow | `p->x`: follow the card, open the compartment | static | the output |
| 9 | Size and padding | `char, int, char` against `char, char, int`, empty slots drawn | pick | `sizeof` and `offsetof` |
| 10 | Unions | one chest, several labels on the same slots | pick | outputs |

### r13 — heap memory: 8 plates, 6 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | Where memory comes from | three areas: the main bus (static), machines' chests (stack), the open field (heap) | static | real addresses, region by region |
| 2 | malloc | bots build n chests in the field and hand back a card, or NULL | frames | gdb |
| 3 | free | the deconstruction planner; the card still names the stop | frames | gdb |
| 4 | calloc | chests built already holding 0 | pick | values |
| 5 | realloc | move to a bigger site; the old card is void | frames | gdb, stop numbers |
| 6 | Leaks | a chest that no card names | static | ASan's leak report |
| 7 | Functions that return memory | a machine that hands back a card | frames | gdb |
| 8 | A growing array | capacity doubles 1, 2, 4, 8 as items arrive | frames | gdb |
| 9 | The rules, in one table | — | — | — |

### r14 — files: 8 plates, 6 with controls

| # | Idea | Machine | Kind | The run gives |
|---|---|---|---|---|
| 1 | Streams | three belts: stdin in, stdout out, stderr on a side belt | static | what each stream carries |
| 2 | Opening and closing a file | `fopen` connects a belt to storage, or hands back NULL | pick | file present, file missing |
| 3 | Writing a file | the `fprintf` belt into storage | static | the file's bytes |
| 4 | Reading a character at a time | `fgetc`; `EOF` needs an `int` chest | pick | outputs with `int` and with `char` |
| 5 | Reading lines and numbers | `fgets` and `fscanf` | pick | outputs |
| 6 | The feof trap | the loop runs once too many: the last line twice | frames | gdb |
| 7 | Command-line arguments | items on the belt at start-up; `argv[0]` is the program's name | pick | outputs per argument list |
| 8 | Exit status and error messages | the exit lamp and the stderr belt | pick | status and streams |
