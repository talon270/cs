# C drill and DS drill — audit

Written 2026-12-14, against the working tree (uncommitted: r13–r15 of the DS drill,
W4's AVL-deletion cards, 14 modified files).
Method: ran the shipped checks (below); worked out by hand every DS *choose one* and
*choose all* card (62 + 42) and every C *choose one* card (61); counted answer cues
across both card sets with a script; compared `index.html`, `site/` and the build.
I did not re-read the *output*, *fix one line* or *write the code* cards: the compilers
already prove those. **Status 2026-12-25: A2 fixed, on 14 cards (`PLAN-ds-drill.md`, W23); A3, A5 and A8 are open.
Status 2026-12-14: A1, A4 and A9 fixed.** A1 also corrected the same
claim in two more places: the `r12.why` lesson ("the result takes the sign of the left
side") and the card's explanation. Its proof now prints `-17 % 6` and `-18 % 6` (`-5 0`).
A9 renamed the r14 proof counter from `moves` to `swaps`, the word the r14 lesson already uses.
Backups: `ds-drill.backup-20261214-023238.html`, `index.backup-20261214-023238.html`,
`ds-drill-build.backup-20261214-023238.tar.gz`.

## Runs

| Check | Result |
|---|---|
| `TZ=Asia/Kolkata node build/drill/sched.test.js` | `sched: all checks passed` |
| `node build/drill-ds/guard.test.js` | `guard: all checks passed` |
| `python3 build/test_drill_ds.py` | `Ran 49 tests` · `OK` |
| `python3 build/drill-ds/mocks.py` | `mocks: 54 cards, none asked twice` |
| `verify_drill.py --course ds --content` (from `build/`) | 285 items, `PASS: 0 failures` |
| `verify_drill.py --course ds --page` (from `build/`) | `0 console errors, 0 network requests` · `PASS: 0 failures` |
| `verify_drill.py --content` (C, from `build/`) | `FAIL plate r13.where` · `FAIL: 1 failure` (see A5) |

The C `--page` run (about 18 minutes) was not run.

## Part A — findings, ranked

### A1 · BUG (medium): `r12.hash-basics` marks a false statement as true

Option 4 reads "In C, `key % M` is negative when key is negative and M is positive", and
the card's answer counts it as true. It is false whenever key is a multiple of M: `-12 % 6`
prints `0` (run here with gcc; `-17 % 6` prints `-5`). The proof runs only `-17 % 6`, so
a single example "proved" a general statement. A student who ticks the exact correct set
for the exam's reason gets this card wrong.
**Fix:** change the option to "In C, `key % M` can be negative when key is negative and M
is positive". It is one string, the existing proof still proves it, and the answer set does not change.

### A2 · MODEL GAP (medium): every DS *choose all* card has two or three right answers

Of 42 *choose all* cards, 38 have exactly 3 right answers and 4 have 2; 35 are "3 of 5". No card
has 1, 4 or 5 right. The end-semester papers say "one or more correct options" and pay
1.5 marks only for the exact set (`CSD102/digest/papers-endsem.md` l43). After 42 cards
the drill has taught "tick three", and on the exam that habit scores 0 on any question
with one or four right options.
**Fix:** rework about 10 cards so the counts spread over 1 to 4 (or 5) correct. Flip the truth of
one or two options per card. Each option already has its own proof, so a flipped
option needs a new proof only for itself. Keep the mock cards' marks the same.

### A3 · DESIGN RISK (medium): in the C drill, the right option is usually the longest

In 28 of 61 C *choose one* cards (46%) the right option is strictly the longest. If the
cue did not exist, this would happen in about 25% of cards. The DS drill does it in 7 of 62 (11%). The pattern: the right option
carries its reason ("Nothing reliable: an int passed to `%f` is undefined behaviour",
"0, because neither side is stored exactly") and the distractors are bare ("2.50",
"1"). The runtime shuffle hides the position, not the length.
**Fix:** give the distractors a reason of the same weight, or move the reason out of the right option
into the feedback. Start with the 28 cards that the count names.

### A4 · INCONSISTENCY (low): the index counts 281 DS cards; the drill has 285

`index.html` has `dsdrill … total:281` because it was built after W1 and before W4. The coverage
figure on the index is out by 4 cards, and full coverage would read 101%.
`build_index.py` reads the total from the content, so the fix is a rebuild:
`python3 build/build_index.py`.

### A5 · DESIGN RISK (low): the `r13.where` plate check fails in some shells

`gen_plates.py:131` runs gdb with `env = dict(os.environ, …)`. The traced program's stack
addresses move with the environment size and with the temp folder's path length, so the
recorded plate is correct only for the shell that recorded it. The working tree already
shows this: the only change in `build/drill/plates/runs.json` is these addresses
(`140737488346324` → `…260`). In this session, `--content` from `build/` failed on it.
**Fix:** pass a fixed, minimal environment (`PATH`, `HOME`, the `TRACE_*` variables) and
a fixed temp root to both the recording and the check. Then the addresses are the same
in every shell, and the README's "run from `build/`" caveat can go.

### A6 · INCONSISTENCY (low): the published pages are older than the build

`site/ds-drill.html` is the 231-card page (sha256 `47cbabd3…`); `site/c-drill.html`
differs from `c-drill.html`. The DS plan records this. A deploy needs your yes.

### A7 · DESIGN RISK (low): three rounds of work exist only in the working tree

`build/drill-ds/rounds/r13.py`–`r15.py`, their `learn/` and `why/` pages, and 14 modified
files are not committed. The tar.gz backups cover them, but no commit does. A commit needs your yes.

### A8 · NOISE (low): stale files in `build/drill-ds/`

`PATCH-build.diff` and `PATCH-shell.diff` apply neither forward nor in reverse
(`git apply --check` and `--check -R` both fail), so they describe neither state.
`rounds/r09.backup-20261213-183322.py` sits among the source rounds; the loader ignores
it, but a glob over `rounds/*.py` would not. Deleting or moving them needs your yes.

### A9 · COSMETIC (low): `r14.sort-facts` option 4 says "moves" and means "swaps"

"Building the heap bottom up moves keys fewer than n times" is true for swaps (at most
n − popcount(n)), and `moves` in the kit counts swaps. But each swap moves two keys, so
the sentence can be read as false. Its proof also tries three arrays for a claim about
"every array".
**Fix:** "makes fewer than n swaps". The proof can stay as a spot check.

## What held up

- 103 of 104 DS choose cards and all 61 C choose cards give the right answer when
  worked by hand. A1 is the one exception.
- Option order is shuffled when a card is shown (`build/drill/shell.html:1114`, `:1131`), so the authored
  "answer is option 0" is no cue.
- The BST card on equal keys (`r07.rule-true`) follows the lecture's own rule
  (`CSD102/digest/lectures-audit.md`, s.10), not a textbook default.
- No check wrote to the project: `git status` was identical before and after the runs.

## Already known, not new

A sitting in progress loses the saved answers of the six questions W4 swapped
(`PLAN-ds-drill.md`, W4 status).
