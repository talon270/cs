# C drill — plan

Written 2026-10-24, against `soomaries/exam/dom207-python-drill.html` (301,956
bytes, 22 Oct 2026) as the template, and this folder as of commit `1d97b5a` plus
the uncommitted 7-line edits to `c.html`, `cuolingo.html`, `python.html`, `r.html`.

Method: line-level read of the template's shell (lines 1–211 and 213–501) and of its
two build scripts (`soomaries/study/_context/build/dom207/drill/apply.py`,
`check.py`); a decode of its `DATA` blob (9 rounds, 122 quiz items, 2 mocks);
the template run in Playwright 1.64.1 with seeded storage (A1); `build/build_index.py`
run against a scratch copy of this folder and its links diffed against `index.html`
(A4); `content_csd101.TRACE`, `content_csd101_out.ANSWERS` and
`content_errors.C_ERRORS` loaded and counted; `build_cuolingo.py:330-447` read for
the scheduler. Toolchain present: gcc 16.2.1, clang 23.1.3, node 26.11.1,
`pdftotext`.

**Implemented 2026-10-25.** The plan below is kept as written; what changed in the build is under *What shipped differently* at the end.

**Status 2026-12-10:** the Learn tabs now teach through 125 machine plates, the page is 86% wide at 1920 px and embeds its fonts; see `PLAN-c-drill-machines.md`.

**Status 2026-12-25:** the Learn tabs are one scrolling page that hides each output until you predict it, in a new look; see `PLAN-c-teacher.md`.

**Status 2026-12-14 (teach everything):** every code line in the lessons has a "Line by line" reading, rounds that use C from another round open with a reminder strip, and `check_teach.py` runs in `--content`; see `PLAN-teach-everything.md`. Cards `r01.print-bits` and `r01.to-binary` moved to r05 and r06 on 2026-12-15, ids kept.

**Status 2026-12-13:** the drill also has a Light, Dark and System switch (`PLAN-c-drill-dark.md`), two timed mock papers (M1 Midsem, 40 marks; M2 Full syllabus, 60 marks), a link from each of the 281 cards to the idea that teaches it, and code cards checked by compiling your answer in the page with xcc. Storage is schema 2 (`mocks` added). All of it is in `PLAN-c-drill-exam.md`, B0 to B7.

> For agentic workers: execute with `superpowers:executing-plans` or
> `superpowers:subagent-driven-development`, task by task. Steps use `- [ ]`.
> Do not commit — commits happen only when asked.

**Goal:** one offline file, `c-drill.html`, that teaches C from zero in 14 rounds
(Learn, then Quiz) and then keeps every question alive with SM-2 spaced review.

**Architecture:** the DOM207 drill's shape — lessons and explanations authored as
HTML fragments, questions as Python data, merged by a build script into one page
— with its missed pile replaced by a per-question SM-2 card. The scheduler is one
JS file inlined into the page and run under node by the verifier, so the rule
that is tested is the rule that ships (`solve_engine.js` precedent). Every output
answer is produced by gcc **and** clang, never typed by hand.

**Tech stack:** vanilla HTML/CSS/JS in the page; Python 3 build and verify
scripts; gcc + clang for content proof; node for the scheduler check; Playwright
for the page check.

---

## Phase 0 — shape

| Question | Answer |
|---|---|
| **Who opens it, and when?** | You, daily, for about 20 minutes of review — and every 2–3 days for one new round (35–45 min). It opens on what is due today with one button to start. No onboarding screen. |
| **The one thing it must never get wrong** | **A card's schedule.** No content edit, practice re-take, reload, corrupt key or restore may reset or re-point an interval you earned. Second, it must never mark a wrong output right: every `out` answer comes from running the program. |
| **Honest confidence of the central number** | "Due today" is exact. Accuracy is first-attempt only and measured. Code cards are **self-marked** and say so beside the figure. No predicted-retention percentage: binary SM-2 does not produce a calibrated one, so the page does not print one. |
| **What it does when its source dies** | There is no source: content is baked in. The only failure is storage — refused storage raises a persistent banner, an unreadable key is copied aside before anything overwrites it. |

**CSD101 is not on your Monsoon 2026 list** (`soomaries/study/_context/courses/`
holds DOM207, FAC102, INT301, INT354, INT365). So there is no exam date. The
template's one-night schedule and its mock papers answer a test tomorrow; this
drill answers *retain it for months*, and its home screen is today's review.

**Why not extend `cuolingo.html`.** cuolingo drills recognition — pick the right
line from four — and has no lessons, no write-the-output and no write-the-code
items. Adding a second item model to its 996-line build and 72-check verifier is
more code than a separate page. What transfers is its scheduler rule, which this
plan reuses verbatim.

---

## Part A — findings, ranked

### A1 · BUG (medium), pre-existing in the template: progress is keyed by position

`dom207-python-drill.html:223` resolves a key as
`roundById(rid).quiz[+i]`, and keys are minted as `r.id + ":" + i`. Run in
Playwright with `missed: ["r1:3"]` the Missed pile works; with `["r1:99"]` —
what a key becomes after a question is deleted — it throws
`Cannot read properties of undefined (reading 't')` and the pane stays blank.
Inserting a question is quieter and worse: every later key now points at a
different question, with no error at all. For a one-night cram the cost is small.
For SM-2 intervals earned over months it is the destructive-by-surprise class.

**Fix in the C drill:** authored ids, `rNN.slug`, never renamed after release,
checked unique by the verifier. A stored card whose id no longer exists is kept
in storage and skipped by the queue. **The template itself is not changed** — it
is a separate tool in a separate folder; that is your call.

### A2 · MODEL GAP: the template has no spacing

`mark` at `dom207-python-drill.html:376-380` is the whole memory model: a
miss joins the pile, one right answer removes it, and a question answered right
is never asked again. That is correct for a test the next morning and the
opposite of what you asked for.

**Fix:** a binary SM-2 card per question — the exact rule at
`build_cuolingo.py:406-415` (1 day, 6 days, then × ease; a miss resets to 1 day
and drops ease 0.2, floor 1.3) — plus a same-session repeat for misses.

### A3 · INCONSISTENCY (low): the template breaks two house rules

It loads three families from `fonts.googleapis.com` (line 10) and declares
`color-scheme: light` with zero `prefers-color-scheme` rules. House rules are no
CDN and both themes. **Fix in the C drill only:** system font stacks, both themes
defined as tokens. The template stays as it is.

### A4 · INCONSISTENCY (medium), pre-existing here: `build/build_index.py` no longer reproduces `index.html`

Commit `9ea3441` added the field-manual row by editing `index.html` directly.
Run against a scratch copy, `build_index.py` writes an `index.html` with **no**
`c-reference.html`, `python-reference.html` or `pandas-reference.html` link — so
running the README's own rebuild command deletes that row.

**Fix:** port the field-manual row into `build_index.py`, rebuild, and assert the
only difference from today's `index.html` is the new drill card. That is the
smallest fix that makes the README's command safe again; hand-editing
`index.html` a second time widens the drift. Pre-existing, so it is decision 4
below.

---

## Decisions at Gate 1 — defaults chosen, override any

| # | Decision | Default | Why |
|---|---|---|---|
| 1 | Rounds 13–14, beyond CSD101: `malloc`/`free`, then files and `argv` | **Include** | Without heap memory you cannot write a program whose size you do not know in advance. Cut them and the drill is about 184 cards and stops where CSD101 stops. |
| 2 | Where the file lives | **`CS/c-drill.html`** | The C sources, the gcc pipeline and the 32 verified trace answers live here, not in `soomaries/exam/`. |
| 3 | Daily cap and day boundary | **25 cards, day starts 04:00** | 25 × ~45 s ≈ 19 min (estimate, not measured). A 01:00 session belongs to the evening before. |
| 4 | Launcher card | **Port the field-manual row into `build_index.py` (fixes A4), add the card there** | Alternative: hand-edit `index.html` and leave A4 open. |
| 5 | Look | **The template's neobrutalist shell, red swapped for `c.html`'s blue** | `#1F5FB5` light / `#4D9BFF` dark, from `shell.py` `cirrus`/`abyss`. Dark theme added. No web fonts. |

---

## Global constraints

- One file, `c-drill.html`, opens from `file://`. Zero network requests (asserted). No build step to *use* it.
- Storage: one key, `studyTools.cdrill.v1`, `SCHEMA_VERSION = 1`, `migrate()` runs on every load. The page reads and writes only keys starting `studyTools.cdrill.v1`. It never touches `studyTools.c.v1` or `studyTools.cuolingo.v1` (asserted).
- Both themes: tokens on `:root`, redefined under `@media (prefers-color-scheme: dark)` guarded by `:root:not([data-theme="light"])`, and under `:root[data-theme="dark"]`.
- No `alert()` / `confirm()` (grepped). Reset and restore use `<dialog>` plus an undo snapshot.
- Motion: CSS transitions with a `linear()` spring easing, never `@keyframes` for state; `prefers-reduced-motion: reduce` → opacity only; squircles inside `@supports (corner-shape: squircle)`; dialog surface ≥ 2.5:1 against the dimmed backdrop in both themes.
- JS: `"use strict"`, IIFE, one namespace `window.Drill`. File-header banner comment in the `WELLNESS HUB · CORE` style.
- C: `-std=c11 -Wall -Wextra`. gcc 16.2.1 and clang 23.1.3 must print the same thing for every `out` answer, or the item cannot be an `out` item.
- Python: `from __future__ import annotations`, type hints, a docstring that says what the output means.
- Lessons are written in my own words. The CSD101 decks are copyrighted, and this repo has a GitHub remote (`talon270/cs`).
- No emoji in code, content or docs. No commits.

---

## Part B — the build

### File map

| Path | Holds |
|---|---|
| `build/drill/sched.js` | The scheduler: day index, SM-2 review, due queue, forecast. Inlined into the page. |
| `build/drill/sched.test.js` | node `assert` check of the scheduler — the one runnable check for that logic. |
| `build/drill/shell.html` | Page template: CSS, markup, page JS. Markers `__SCHED__` and `__DATA__`. |
| `build/drill/content.py` | `ROUNDS`: round metadata and every item's id, kind, question, answer, proof. |
| `build/drill/learn/r01.html` … `r14.html` | From-zero lessons, one per round. |
| `build/drill/why/r01.html` … `r14.html` | Explanations, one `<section data-id="rNN.slug">` per item. |
| `build/build_drill.py` | Resolves reused items, merges lessons and explanations, validates, writes `c-drill.html`. |
| `build/verify_drill.py` | `--content`: compile and run every answer and lesson cell. `--page`: Playwright. No flag: both. |
| `c-drill.html` | The output. |

### Reused, already verified

| Source | Count | Becomes |
|---|---|---|
| `content_csd101.TRACE` + `ANSWERS` | 31 of 32 — gcc and clang agree | `out` cards, code and answer copied at build time |
| `T3` — `printf("%d %d", i++, ++i)`, gcc `6 7`, clang `5 7` | 1 | an authored `mcq` on the rule; it can never be an `out` card |
| Six traces that warn (`T1 T2 T3 T5 T6 T10`) | 6 | carry the gcc warning, because the warning is the lesson |
| `content_errors.C_ERRORS` | 13 | `mcq`: the message is the question, four real snippets the options; `c-segv` and `c-asan-segv` share a snippet and are never offered against each other |

### Rounds

| Round | Title | Source | Authored | Reused |
|---|---|---|---|---|
| r01 | How a computer stores numbers | Lec 1–2 | 12 | — |
| r02 | First program, types, `printf` and `scanf` | Lec 3–4 | 12 | 3 traces, `c-format`, `c-implicit` |
| r03 | Operators and expressions | Lec 5 | 12 (incl. T3 as mcq) | 2 traces |
| r04 | Decisions: `if`, `else`, `switch` | Lec 6 | 12 | 2 traces, `c-assign` |
| r05 | Loops | Lec 7–8 | 12 | 2 traces |
| r06 | Arrays | Lec 9–10 | 12 | 3 traces, `c-bounds`, `c-asan-stack` |
| r07 | Functions and scope | Lec 11–12 | 12 | 3 traces, `c-undefref` |
| r08 | Pointers | Lec 13–14 | 12 | 5 traces, `c-intconv`, `c-incompat`, `c-segv`, `c-asan-segv` |
| r09 | Searching and sorting | Lec 15–16 | 10 | 2 traces |
| r10 | Strings | Lec 17 | 12 | 3 traces |
| r11 | Recursion | Lec 19–20 | 10 | 3 traces |
| r12 | Structures | Lec 21–22 | 12 | 3 traces, `c-nomember` |
| r13 | Memory you ask for: `malloc`, `free` | K&R ch. 5–7, beyond CSD101 | 12 | `c-asan-uaf`, `c-leak` |
| r14 | Files and the command line | K&R ch. 5, 7, beyond CSD101 | 10 | — |

About **206 cards**: 162 authored, 44 reused. Mix target per round — about 3
`mcq`, 6 `out`, 3 `code` — because CSD101's papers ask output prediction more
than anything else, and writing code is the skill recognition never builds.

### How the drill behaves

**A card's first answer creates it; after that, only Review moves it.** The first
pass through a round's quiz schedules each item it answers. Re-taking a round is
practice and writes nothing — a banner on every practice question says so. This
is cuolingo's Cram rule, decided once: rehearsal must never reset an interval.

**A miss comes back in the same session, up to twice.** It is reinserted three
cards later. Only the first answer reaches the scheduler; repeats are scored
separately, so the end screen makes two claims: *18 of 25 right first time* and
*5 of 7 missed cards right on the repeat*.

**Due cards are interleaved, not blocked by round.** Cards learned on the same day
fall due on the same day. A per-day hash orders them, so round 5's cards do not
arrive as one block — stable across reloads on the same day.

**Output answers compare exactly, except trailing whitespace.** The template's
`norm()` (line 346) collapses runs of spaces and swaps `"` for `'`. That suits a
Python repr. In C, `printf("%5d", 42)` printing `   42` *is* the answer, so the
C drill strips only trailing whitespace and trailing blank lines. The template's
"Mine was right (spacing only)" override stays.

**A card missed four times is sent back to its lesson.** Repetition alone is
judged not to be working, so Today lists it with a link to the round's Learn tab.

**Today** shows: due now (exact) and backlog past 25; the next round not yet
learned, as a suggestion and never a lock; a 7-day forecast; first-attempt
accuracy over 30 days split by kind — `mcq`, `out`, and `code (self-marked)`;
cards introduced and cards mature (interval ≥ 21 days, defined inline); a streak
with 2 grace days (cuolingo's rule); the stubborn list.

### B1 · Scheduler, test first

**Files:** create `build/drill/sched.js`, `build/drill/sched.test.js`.

**Produces:** `window.Drill.sched` (and `module.exports` under node):
`dayIndex(nowMs) → int`, `card() → Card`, `review(card, ok: bool, today: int) → Card`,
`queue(cards, ids, today) → {list: string[], backlog: int}`,
`forecast(cards, ids, today, n) → int[n]`, `stubborn(cards, ids) → string[]`,
constants `CAP`, `STUBBORN`. `Card = {reps, ease, interval, due, lapses, last}`.

- [ ] **Step 1 — write the failing check.**

```js
// build/drill/sched.test.js · run: TZ=Asia/Kolkata node build/drill/sched.test.js
"use strict";
const assert = require("node:assert/strict");
const S = require("./sched.js");
const T = 20000;

// The day starts at 04:00 local: 03:59 still belongs to the day before.
const d = s => S.dayIndex(new Date(s).getTime());
assert.equal(d("2026-10-24T03:59:00"), d("2026-10-23T12:00:00"));
assert.equal(d("2026-10-24T04:00:00"), d("2026-10-23T12:00:00") + 1);

// The SM-2 ladder cuolingo uses: 1, 6, then x ease; a miss resets to 1 day.
const c = S.card(), seen = [];
for (const ok of [true, true, true, false, true]) { S.review(c, ok, T); seen.push([c.interval, c.ease]); }
assert.deepEqual(seen, [[1, 2.6], [6, 2.7], [16, 2.8], [1, 2.6], [1, 2.7]]);
assert.equal(c.lapses, 1);
assert.equal(c.due, T + 1);

// Ease never drops below 1.3, and has no float drift.
const f = S.card();
for (let i = 0; i < 10; i++) S.review(f, false, T);
assert.equal(f.ease, 1.3);

// Queue: capped at 25, backlog counted, not-due skipped, removed ids ignored.
const cards = {}, ids = [];
for (let i = 0; i < 30; i++) { ids.push("r01.q" + i); cards["r01.q" + i] = Object.assign(S.card(), { due: T }); }
cards["r01.later"] = Object.assign(S.card(), { due: T + 3 });
cards["r99.gone"] = Object.assign(S.card(), { due: T - 9 });   // in storage, no longer in content
ids.push("r01.later", "r01.unseen");                            // unseen: no card yet
const q = S.queue(cards, ids, T);
assert.equal(q.list.length, 25);
assert.equal(q.backlog, 5);
assert.ok(!q.list.includes("r01.later") && !q.list.includes("r99.gone"));
assert.deepEqual(S.queue(cards, ids, T).list, q.list);          // same order on reload
assert.deepEqual(S.forecast(cards, ids, T, 7), [30, 0, 0, 1, 0, 0, 0]);

// Four misses sends a card back to its lesson.
const s = S.card();
for (let i = 0; i < 4; i++) S.review(s, false, T);
assert.deepEqual(S.stubborn({ "r02.x": s, "r02.y": S.card() }, ["r02.x", "r02.y"]), ["r02.x"]);
console.log("sched: all checks passed");
```

- [ ] **Step 2 — run it.** `TZ=Asia/Kolkata node build/drill/sched.test.js` → fails, `Cannot find module './sched.js'`.
- [ ] **Step 3 — write the scheduler.**

```js
/* ==========================================================================
   C DRILL · SCHEDULER
   · dayIndex   local day number; a day starts at DAY_START_HOUR, never UTC
   · card       a fresh card
   · review     binary SM-2, the same rule cuolingo.html uses
   · queue      due today, interleaved, capped, backlog counted
   · forecast   due counts for the next n days
   · stubborn   cards repetition alone is not fixing
   Namespace: window.Drill.sched — and module.exports under node, because
   sched.test.js runs this exact file. The rule that is tested is the rule
   that ships.
   ========================================================================== */
(function (root) {
  "use strict";
  var EASE_START = 2.5, EASE_FLOOR = 1.3, EASE_CAP = 3.0;
  // A review at 01:00 belongs to the evening before it, not to tomorrow.
  var DAY_START_HOUR = 4;
  // About 19 minutes at ~45 s a card. An estimate: out and code cards take
  // 30-90 s, mcq about 15 s. Not measured.
  var CAP = 25;
  // Misses after which the card points back at its lesson.
  var STUBBORN = 4;

  function dayIndex(now) {
    var d = new Date(now - DAY_START_HOUR * 3600000);
    return Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
  }
  function card() { return { reps: 0, ease: EASE_START, interval: 0, due: 0, lapses: 0, last: null }; }

  // Binary, not the 0-5 grade: one honest decision per card, no guess at
  // "how hard was it". toFixed stops 2.5 + 0.1 drifting to 2.6000000000000001.
  function review(c, ok, today) {
    if (ok) {
      c.interval = c.reps === 0 ? 1 : c.reps === 1 ? 6 : Math.max(1, Math.round(c.interval * c.ease));
      c.reps += 1;
      c.ease = Math.min(EASE_CAP, +(c.ease + 0.1).toFixed(2));
    } else {
      c.reps = 0; c.interval = 1; c.lapses += 1;
      c.ease = Math.max(EASE_FLOOR, +(c.ease - 0.2).toFixed(2));
    }
    c.due = today + c.interval;
    c.last = today;
    return c;
  }

  // Cards learned together fall due together. A per-day hash spreads them,
  // so one round's cards do not arrive as a block. Same day, same order.
  function mix(id, today) {
    var h = today | 0;
    for (var i = 0; i < id.length; i++) h = (h * 31 + id.charCodeAt(i)) | 0;
    return h;
  }
  function queue(cards, ids, today) {
    var due = ids.filter(function (id) { return cards[id] && cards[id].due <= today; });
    due.sort(function (a, b) { return (cards[a].due - cards[b].due) || (mix(a, today) - mix(b, today)); });
    return { list: due.slice(0, CAP), backlog: Math.max(0, due.length - CAP) };
  }
  function forecast(cards, ids, today, n) {
    var out = [];
    for (var i = 0; i < n; i++) out.push(0);
    ids.forEach(function (id) {
      var c = cards[id];
      if (!c) return;
      var k = Math.max(0, c.due - today);   // overdue counts as today
      if (k < n) out[k] += 1;
    });
    return out;
  }
  function stubborn(cards, ids) {
    return ids.filter(function (id) { return cards[id] && cards[id].lapses >= STUBBORN; });
  }

  var api = { dayIndex: dayIndex, card: card, review: review, queue: queue,
              forecast: forecast, stubborn: stubborn, CAP: CAP, STUBBORN: STUBBORN };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else { root.Drill = root.Drill || {}; root.Drill.sched = api; }
})(this);
```

- [ ] **Step 4 — run it.** Same command → `sched: all checks passed`. Also run with `TZ=UTC` and `TZ=America/New_York`: the boundary assertions must hold in every zone.

### B2 · Skeleton — runs end to end, nearly empty

**Files:** create `build/drill/shell.html`, `build/drill/content.py` (r01 only, three stub items, one per kind), `build/drill/learn/r01.html`, `build/drill/why/r01.html`, `build/build_drill.py`, `build/verify_drill.py` (page part, minimal).

**Consumes:** `build/drill/sched.js` (B1).
**Produces:** `c-drill.html`; inside it, `#data` JSON of shape
`{rounds:[{id,title,src,mins,notes,items:[id]}], items:{id:{t,round,q,code,opts,a,ex,stdin,warn,from}}, built, tools:{gcc,clang}}`;
page functions `load()`, `save()`, `migrate(s)`, `go(view)`, `renderToday()`,
`renderRound(r, tab)`, `runSession(mode, ids, host)` with `mode` one of
`"round" | "review"`.

Item schema in `content.py`:

```python
dict(id="r01.bin-13", t="mcq", q="What is 13 in binary?",
     opts=["1101", "1011", "1110", "0111"], a=0),
dict(id="r01.sizeof-int", t="out", code='printf("%zu\\n", sizeof(int));', a="4"),
dict(id="r01.print-bits", t="code",
     q="Print the 8 bits of <code>unsigned char x</code>, high bit first.",
     a="for (int i = 7; i >= 0; i--)\n    putchar((x >> i) & 1 ? '1' : '0');",
     test="unsigned char x = 13;\n{a}\nputchar('\\n');", expect="00001101"),
dict(id="r05.T7", src="T7"),          # reused trace: code, answer and why copied at build
dict(id="r02.err-format", err="c-format"),  # reused error transcript, built into an mcq
```

| Field | Kinds | Meaning |
|---|---|---|
| `id` | all | `rNN.slug`, unique, never renamed after release — the card's history hangs on it |
| `t` | all | `mcq`, `out` or `code` |
| `q` | all, optional on `out` | question HTML; `out` defaults to "What does this print?" |
| `code` | `out`, optional on `mcq` | the code shown; a fragment with no `main` runs inside the standard prelude |
| `opts`, `a: int` | `mcq` | four options, index of the right one |
| `a: str` | `out` | exact stdout |
| `a: str` | `code` | the model answer |
| `stdin` | `out` | what `scanf` reads |
| `warn` | `out` | text gcc's warning must contain; the warning is part of the lesson |
| `test`, `expect` | `code` | a program with `{a}` where the model answer goes, and its exact output |
| `proof` | `mcq`, optional | `dict(code=..., stdout=...)` or `dict(code=..., error=...)` — required whenever an option is a claim about what a program does |
| `src` / `err` | reuse | a `TRACE` id or a `C_ERRORS` id |

The prelude, stated once in r02's lesson and applied everywhere:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <stdbool.h>
int main(void) {
    /* the fragment */
    return 0;
}
```

- [ ] **Step 1** — `shell.html`: lift the template's CSS (lines 12–183) and swap `--accent` to `#1F5FB5` (light) / `#4D9BFF` (dark); add the dark token block; replace the three web-font families with system stacks (`"Arial Black", Impact, sans-serif` / `system-ui` / `ui-monospace`); add a theme button in the footer that cycles system → light → dark and stores `theme` in state.
- [ ] **Step 2** — page JS: storage with `migrate()` on every load, the cuolingo unreadable-key copy (`build_cuolingo.py:363-378`), a persistent banner when `setItem` throws. Views: Today (count only), Round with Learn / Quiz tabs (lift `renderRound`, line 324), and `runSession` lifted from `startQuiz` (lines 349–455) with `qByKey` replaced by `DATA.items[id]` and `mark()` replaced by the card rule above.
- [ ] **Step 3** — `build_drill.py`: load `ROUNDS`; resolve `src` from `content_csd101` (refuse any `src` whose gcc and clang answers differ) and `err` from `content_errors`; read `learn/rNN.html` into `notes` and `why/rNN.html` sections into `ex`; **fail** on a duplicate id, an id not matching `^r\d\d\.[a-z0-9-]+$`, an item with no explanation, or an explanation with no item; escape `</` as `<\/`; substitute `__SCHED__` and `__DATA__`; write `c-drill.html`; print rounds, items per kind, bytes.
- [ ] **Step 4** — `verify_drill.py --page`, minimal: load from `file://` with every non-`file:` request aborted and counted; assert 0 page errors, 0 console errors, 0 network requests; click Round 1 → "I've read it" → answer the three items with real clicks and typing; assert three cards in storage, each `due == today + 1`; reload; assert they survive. Both themes via `emulate_media(color_scheme=...)`: assert `body` background differs.
- [ ] **Step 5 — run.** `python3 build/build_drill.py && python3 build/verify_drill.py --page` → all checks pass, numbers printed.

### B3 · Content verifier — every answer is a run, not a claim

**Files:** extend `build/verify_drill.py` with `--content`.
**Consumes:** `content.py` items and `learn/*.html` cells.

```python
FLAGS = ["-std=c11", "-Wall", "-Wextra"]
SAN = ["-fsanitize=address,undefined", "-g"]

def program(code: str) -> str:
    """A fragment runs inside the prelude; a whole program runs as written."""
    if re.search(r"\bint\s+main\s*\(", code):
        return code
    body = textwrap.indent(code.rstrip(), "    ")
    return PRELUDE + "int main(void) {\n" + body + "\n    return 0;\n}\n"

def build_run(cc: str, src: str, *, stdin: str = "", werror: bool = True,
              sanitize: bool = False) -> tuple[int, str, str]:
    """Compile with cc, run once. Returns (exit code, stdout, compiler stderr)."""
```

| Check | Rule |
|---|---|
| `out` | gcc and clang, `-Werror` unless `warn` is set; stdout under both equals `a` after stripping trailing whitespace. With `warn`: gcc's stderr contains it, and clang warns too. |
| `code` | `test` with `{a}` substituted, gcc with `-Werror` and the sanitizers; stdout equals `expect`. |
| `mcq` with `proof` | stdout equals `proof.stdout`, or the compile fails with `proof.error` in stderr. Prints how many `mcq` carry a proof. |
| lesson cells | every `<pre class="code">` followed by `<pre class="out">`, run like `out`; `// no-check` skips it and the skip count prints. |
| page is current | the `#data` JSON inside `c-drill.html` matches what `build_drill.py` would write now. |

- [ ] **Step 1** — break one stub answer on purpose (`a="5"` for `sizeof(int)`); run `python3 build/verify_drill.py --content`; expect it to fail naming `r01.sizeof-int` with both compilers' output.
- [ ] **Step 2** — restore it; expect a pass with counts: `out N/N on gcc and clang, code N/N, proofs k of m mcq, lesson cells N ok, K skipped`.

### B4 · Review and Today

**Files:** modify `build/drill/shell.html`, `build/verify_drill.py`.

- [ ] **Step 1** — Review view: `Drill.sched.queue(...)` over every item id; header `Review · 7 / 25 · from round 5`; misses reinserted three cards later, at most twice; only the first answer calls `review()`; log entry `[day, id, ok, kind]` per first answer, log capped at 10,000 entries (about 400 days at 25 a day).
- [ ] **Step 2** — keyboard: `1`–`4` answer an `mcq`, Enter checks and advances, `g` / `m` mark a code card got-it / missed. A session never needs the mouse.
- [ ] **Step 3** — end screen with both claims, and "Next due: tomorrow N · this week M".
- [ ] **Step 4** — Today with every figure listed under *How the drill behaves*, and a closed `<details>` explaining the intervals in three sentences.
- [ ] **Step 5** — practice banner on round re-takes.
- [ ] **Step 6 — page checks.** Install `page.clock` at 2026-10-24 10:00 IST before load. Learn and quiz r01, one item deliberately wrong; assert its repeat appears three cards later. Re-take r01: storage **byte-identical** before and after. Fast-forward 24 h, reload: Today shows the due count; review all; assert intervals 6 for the right ones and 1 for the miss. Fast-forward 1 h past 03:00 the next night: due count unchanged until 04:00. Run: `python3 build/verify_drill.py --page`.

### B5 · Data safety

**Files:** modify `build/drill/shell.html`, `build/verify_drill.py`.

- [ ] **Step 1** — footer: Export backup (JSON), Restore, Export CSV (`id,round,kind,reps,ease,interval,due_date,lapses,last_date`, dates as local `YYYY-MM-DD`).
- [ ] **Step 2** — Restore and Reset both take a snapshot to `studyTools.cdrill.v1.before-<label>` first and show an inline Undo. Reset sits in a `<dialog>` with "Download a backup first" as its first button. Restore refuses a file whose `v` is newer than `SCHEMA_VERSION`, with an inline message.
- [ ] **Step 3 — page checks.** Corrupt JSON in the key: copied aside, banner shown, page works. A card whose id no longer exists: no error, still in storage after a session. `studyTools.c.v1` seeded with a sentinel: unchanged after a full run, and every key in storage starts `studyTools.cdrill.v1`. Backup → reset → restore: state byte-identical. CSV parses with Python's `csv`. Widths 1920, 1440, 390: no horizontal scroll; at 1920 the content is centred, left and right gaps within 2 px. Dialog surface vs dimmed backdrop ≥ 2.5:1, both themes, computed from real colours. Grep: no `alert(`, `confirm(`, `@keyframes`, `http://` or `https://` in the built page.

### B6 · Rounds r01–r12, one at a time

**Files:** per round, `learn/rNN.html`, `why/rNN.html`, the round's entry in `content.py`.

Each round is independently shippable. Per round:

- [ ] Read the CSD101 deck (`pdftotext "CSD 101 /LECTURES/<deck>.pdf" -`) for what the course covers, its order and its examples. Write in my own words.
- [ ] Lesson from zero, the template's conventions: a `lesson-map`, `<h3>` per idea, an In cell and an Out cell for every claim about output, a `details.check` question after each idea, a `.warn` box wherever the deck says something gcc disproves — quoted only after running it.
- [ ] Items to the round's target; reused traces and errors added by id.
- [ ] One explanation per item, the template's shape: **The idea**, **Step by step**, **Common wrong answer**.
- [ ] `python3 build/build_drill.py && python3 build/verify_drill.py` → pass. Then the next round.

### B7 · Rounds r13–r14, beyond CSD101 — only if decision 1 stands

Same steps as B6, sourced from K&R (`CSD 101 /BOOKS/`). `code` items here run under ASan, so a leak or a use-after-free in a model answer fails the build.

### B8 · Launcher card and README

**Files:** `build/build_index.py`, `index.html`, `README.md`.

- [ ] Per decision 4: port the field-manual row into `build_index.py`, add a `c-drill` card, rebuild, and assert that the only difference from today's `index.html` is the new card.
- [ ] README: add `c-drill.html` to "The two drills" (making it three), the build and verify commands, a "things most drill apps get wrong" entry for each of A1, A2 and the exact-whitespace rule, and the last-run numbers.

---

## Gate 2 checklist

- [ ] `sched.test.js` passes in three time zones
- [ ] `verify_drill.py --content`: every `out` answer identical under gcc and clang; every `code` answer passes its test under ASan
- [ ] `verify_drill.py --page`: 0 console errors, 0 network requests, fresh and seeded profiles
- [ ] Old-shape and corrupt storage reload without loss
- [ ] Both themes; 1920 / 1440 / 390 widths
- [ ] Empty state (fresh), one card, and the full 206-card set with a 60-day simulated history
- [ ] No `alert()` / `confirm()`
- [ ] Every estimated number marked as one: the 19-minute figure, the round minutes
- [ ] Backup / restore round-trips; CSV parses
- [ ] Nothing personal and no copied deck text in the repo

---

## Out of scope

- **Mock papers.** No CSD101 exam this term. Review already does what a mock does — retrieval after a gap. Add them if you take the course.
- **Compiling your own code in the page.** A `file://` page has no compiler. `duolingcc.py` already compiles and diffs your code for the 60 C challenges. Code cards are self-marked and labelled so.
- **Changes to `dom207-python-drill.html`.** A1 and A3 are recorded for you to decide.
- **Changes to `cuolingo.html`, and any shared state with it or `c.html`.** Separate key; no coverage number anywhere moves.
- **Cram mode.** No exam pending. `buildCram` in `build_cuolingo.py:450-465` lifts in when one is.
- **A "this question changed" note.** Add when an answer is corrected after release.
- **Graded SM-2 or FSRS.** Binary keeps one honest decision per card. FSRS needs review history the drill does not have yet — revisit after about three months of log.
- **Python and R items.** This drill is C only.

---

## What shipped differently

Written 2026-10-25, after the build. Each line says what changed and why.

| Plan said | Shipped | Why |
|---|---|---|
| Dark theme added (decision 5) | **Cream only**, "Butter and cobalt" (`#f7f0d6` / `#3b6beb`) | `md/designs.md` records that the dark version of this look was seen and turned down, and lists cobalt as the blue variant of the cream family. |
| System font stacks | **Noto Sans named outright** for body and display | This machine's fontconfig maps `sans-serif`, `serif` and `system-ui` to JetBrains Mono; with generic fallbacks the whole page rendered monospace. Found in a screenshot, not by a check. |
| About 206 cards, 162 authored | **281 cards, 238 authored** | Rounds ran 14–27 cards instead of 10–12. Pointers (27) and arrays (22) carry the most. Daily load is still capped at 25. |
| 31 traces reused as output cards | **30**, and T2 joins T3 as a rule question | T2 prints `2 0.00` under both compilers but passes an int to `%f`: undefined behaviour, so no answer to learn. |
| T7 reused as-is | T7 carries an explicit `warn` | `build/gen_trace.py:42` matches warnings with `\[-W[a-z0-9-]+\]`, which misses `[-Wimplicit-fallthrough=]`, so `content_csd101_out` records no warning for T7 though gcc 16 gives one. **Pre-existing; `c.html` shows T7 without its warning. Not fixed — your call.** |
| `0 < x < 10` as an output card | A rule question with `clang_rejects` | clang 23 refuses chained comparisons outright (`error: chained comparison 'X < Y < Z'…`); gcc compiles them. The check proves both halves. |
| Proofs: stdout or compile error | Also **`warns`** (both compilers flag it), **`ub`** (the sanitizer names a run-time failure) and **`clang_rejects`** | Undefined behaviour has no output to compare; what can be proven is that the tools catch it. |
| Sanitizer failure = any non-zero exit | Sanitizers exit **86**; a program's own `return 1` is allowed | The missing-file cell in round 14 returns `EXIT_FAILURE` on purpose. Checked: an `INT_MAX + 1` and a leak still fail. |
| Test harness pasted `{a}` as written | Answers are **indented to the placeholder** | A multi-line answer at column 0 tripped `-Wmisleading-indentation` under `-Werror`. |
| — | `allocator_may_return_null=1` under ASan | So a failed `realloc` returns NULL, as glibc's does, and round 13 can prove the old block survives. |
| Nav beside main at every width | **Main first under 860px** | On a phone the 14-round list pushed Today below the fold. |
| Every stubborn card listed | **Worst 8, then a count by round** | A seeded 60-day profile listed 97; that is not a reading list. |
| Launcher slug `c-drill` | **`cdrill`**, linking to `c-drill.html` | `verify_pages.py` reads launcher totals with `slug:"(\w+)"`; a hyphen would have left the drill's total unchecked. That check now expects six totals and asserts the drill's equals its card count. |

**A4 is fixed as decided.** `build/build_index.py` now carries the field-manual row
verbatim. Rebuilt on a scratch copy before the drill card was added, it reproduced
the hand-edited `index.html` byte for byte. The drill card is the only change on top.

**What is not as strong as it looks.** Code cards are self-marked: the page cannot
compile your answer, and the accuracy row says "self-marked" beside it.
`duolingcc.py` still does real compilation for the 60 C challenges. The lessons quote
about a dozen short code lines from the CSD101 deck verbatim, to correct them;
everything else is in my own words.
