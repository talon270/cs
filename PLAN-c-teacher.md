# C teacher, one step at a time — plan

Written 2026-12-25, against `c-drill.html` as built 2026-12-15 00:02 and `build/drill/shell.html`.
Method: opened round 1 in Chrome and measured it; cut all 14 built lessons into steps with
`teacher-looks/split.py` and compared word counts; built round 1 as a working sample in three
looks and clicked through every step.

**Built 2026-12-25 into `c-drill.html`, all 14 rounds.** The plan below is kept as written; what
changed in the build is under *What shipped differently* at the end.

You chose on 2026-12-25: keep the proved lessons and cards, and see samples before picking the look.
You first chose one step a screen. After three rounds of samples you changed that the same day: a
portrait page that scrolls, no slide-style screens. Where this plan says "step", it now means a part
of that page.

## Phase 0 — shape

1. **Who opens this and when?** You, daily from 25 Dec to 10 Jan (`PLAN-csd101-vacation.md`), one
   round in about an hour, then in the semester for reviews.
2. **What must it never get wrong?** A card's schedule. No lesson step may reset or re-point it.
3. **Honest confidence of its central number?** "Step 12 of 58" is a count, not a measure of what
   you know. Only cards feed the accuracy table; lesson predictions do not.
4. **When its data source dies?** There is none. The page is offline.

## Part A — findings, ranked

### A1 · MODEL GAP (high): the lesson shows the answer beside the question
Idea 1 of round 1 says "Before you look at an OUT cell, say what you think it will print". The
OUT cell sits directly under the code, so the answer is already on screen. Output prediction is
three of the exam's five question types (`PLAN-csd101.md` A2).
**Fix:** a code cell becomes a step that holds Next until you write a prediction or press *I don't
know*. The output and the line readings appear after that.

### A2 · MODEL GAP (high): nothing asks you anything until the whole lesson is read
Round 1's Learn tab is 13,058 px tall at 1920 px and shows 4,489 words. Its 13 cards wait in another tab.
**Fix:** each idea's cards come straight after that idea. The link exists already: every card
names its idea in `see`.

### A3 · SOLID: the lessons can be cut without rewriting
`split.py` cuts the 14 rounds into 599 lesson steps, 30 to 51 a round, before cards. Words lost: 0 in every
round, headings and contents lists aside. So no output needs proving again.

### A4 · DESIGN RISK (high): a card answered in the lesson must count once
If the lesson and the Quiz tab both schedule a card, one evening can count as two reviews.
**Fix:** the lesson calls the drill's own marking code, and a card that already has a schedule is
shown as practice and changes nothing.

### A5 · DESIGN RISK (medium): your place needs saving
The saved state is schema 2 and has no field for a lesson step. **Fix:** schema 3 adds `place`, one
step per round, with a migration that fills it empty. Backup and restore carry it. The place is
stored as an idea id and a step within it, so an edit to one idea cannot move you in another.

### A6 · DESIGN RISK (medium): four drills share one shell
`shell.html` also builds the DS, Java and Linux drills. **Fix:** a `steps` switch in `COURSES`, on
for `c` only. The other three pages must build byte-identical before and after.

### A7 · INCONSISTENCY (medium): the page check may not start on this machine
On 2026-12-25 Playwright asked for browser build 1260; build 1259 is installed.
`verify_drill.py` line 1424 launches that bundled browser. I did not run it. **Fix:** use the installed Chrome there, as line 2215 already does.

## Part B — the build

1. **Backup** `c-drill.html` and `build/`, then fix A7 and record the checks as they stand now.
2. **Splitter:** move `split.py` into `build/`; the build refuses a round that loses a word.
3. **Player:** the scrolling lesson replaces the Learn tab. The Quiz tab, Review, mocks, backup and
   restore stay. Code cards keep their in-page compiler, which the samples leave out.
4. **Saved data:** schema 3 and A4's rule, tested with a schema-2 state and a corrupt one.
5. **The look you pick**, over the whole page: lesson, quiz, review, today and mocks, both themes.
6. **Verify:** every step of all 14 rounds clicked at 390, 1366 and 1920 px, split into parallel
   runs; `--content`, `--page`, `--mocks` and `sched.test.js`; the other three drills unchanged.
7. **Docs:** `README.md`, `PLAN-c-drill.md`, `md/STATE-projects.md`, `md/memory.md` for the pick.

All 14 rounds arrive together, because the splitter does not care which round it reads. Until
then, study in today's `c-drill.html`: its schedule carries over.

## The looks

**Round one (Roadbook, Lever Frame, Heft): you turned all three down on 2026-12-25.** Your reasons:
the visual style, too much on screen, and too empty or plain. The one-step format was not a reason.

**Round two (Breakpoint, Two Halves, Quiet, Factory Floor): not picked.** On 2026-12-25 you asked for
"some normal ones", like the difficulty page of the degree planner and its batch. Each has one thin top bar and one main button, and an open question
fills the full height of the page.

| Look | Its loudest mark means | Good at | Weak at |
|---|---|---|---|
| Breakpoint | Yellow is the line the program has stopped on | Looks like the debugger C is read in; the marked line says what to predict | The dark answer half is mostly empty on short answers |
| Two Halves | Teal is where you do something | Closest to the current drill's cream, black borders and hard shadows | The strongest colour, all session long |
| Quiet | Blue is the thing to press or fill in | Largest words, least on screen | The plainest of the four |
| Factory Floor | A lit lamp is a finished idea | The machine pictures become the place; progress is always in view | Busiest; its phone buttons are 42 px wide, under the 44 px target |

**Round three: turned down as "ppt style".** You want portrait pages that scroll. Ordinary pages with the fonts, colours and boxes of the degree-plan
pages (`Boli laga bc/degree-plans/`): a heading with the counts, the list of ideas, the lesson, one button.

| Look | Taken from | Ideas are | Weak at |
|---|---|---|---|
| **Course Log** (recommended) | `site-pair/difficulty.html` | A table on the left; the red bar is how much is done | On short quiz cards the lower half of the sheet is empty |
| Plan Cards | `site-pair/mine.html` | A stack: green done, yellow here, white to do | Next moves up or down with the length of the step |
| Plan Audit | `plan-audit-20261224.html`, without its levers | One row across the top | Titles in the row are the smallest text |

**Round four: you picked Plan Audit on 2026-12-25**, "a little more brutalist" and with "relevant
colours". The same three looks as one tall sheet, 1,100 px wide
(`teacher-looks/scroll-log.html`, `scroll-cards.html`, `scroll-audit.html`). The list of ideas is at the top as
links, and every idea is a section below it. An idea shows its parts as far as its first open question.
An answer, or *I don't know*, opens the next part under it, so A1's fix holds and nothing above moves.
At 1,100 px the sheet is 57% of a 1920 px screen. `md/memory.md` asks for 65%; your message wins.

**Round five: you picked Docket on 2026-12-25**, after seeing the built Plan Audit look and a grey, red, black and
white version of it. The page structure did not change; only `teach.css`, the two C palettes and one font did.
The samples are `teacher-looks/c-drill-grey.html` and `c-drill-docket.html`.

## Checked and not checked

Round four: each look clicked through all 27 questions of round 1 at 1920 px light, 1366 px dark and
390 px dark. 0 page errors, nothing saved, no part open before its question was answered, and the page
did not jump on any answer. Round 1 with everything open is about 37,000 px tall at 1920 px.

Round three: each look clicked through all 58 steps of round 1 at 1920 px light, 1366 px dark and 390 px
dark. 0 page errors, nothing saved, no hits for contrast, sideways scroll, cut text or small targets.

Round two: each look clicked through all 58 steps of round 1 at 1920 px light and 390 px dark, 0 page
errors, nothing saved. The only check hit left is Factory Floor's 42 px phone buttons. Four browsers at once
crashed on this machine (7 GB of memory, most of it in use); two at a time ran clean, so the
build's checks must run in pairs.

Round one:

The samples: 6 runs over the 3 looks, at 390, 1366 and 1920 px, both themes for each look. Each run
clicked all 58 steps of round 1 and answered its 27 questions right, wrong and skipped. The checks
were text contrast of 4.5:1 outside the drawings, sideways scroll, 44 px targets, overlapping
columns, network requests and console errors.

Not checked: Firefox, Safari, a real phone, a screen reader, contrast inside the plates, and rounds
2 to 14 on screen. An earlier batch of 6 browsers at once had 2 runs stall on a click; it has not
come back at 3 at once, so machine load is the likely cause, not a proven one.

## What shipped differently

- **No splitter in the build.** `split.py` cut lessons into steps for one-step screens. On a scrolling
  page `build/drill/teach.js` works on the lesson as it stands: it hides each output until you
  answer. The lesson files did not change, and the page test compares every idea word for word.
- **No schema 3.** Your place is `state.read`, `{idea id: how many of its stops are open}`. A state
  without it reads as nothing opened, so schema 2 stands and no migration was needed. The number 3
  would have made a kept older copy of the page refuse your progress.
- **The switch is called `teach`**, not `steps`. Java and Linux build byte-identical with it.
- **The colours, one job each (Docket look):** red is your turn or in progress, a red outline with a line through the
  answer is a miss, black (white in dark) is right or done, and a thick left bar marks a card. An idea's number is
  grey until you start it, then red, then black. Each state is also said in words. In the machine drawings, red
  still means a live signal; a lit lamp is now white with rays, not yellow.
- **Changed from Docket itself:** larger text, no scanlines in dark, and idea titles and code never in capitals,
  because C is case-sensitive.
- **Kept beside the lesson:** the Quiz tab, Review, the mock papers, backup and restore, the compiler.
- **Dark is Docket's near-black.** It replaces Monolith, which you chose on 2026-12-11 for the drill's earlier look.
- **Drawings are capped at 56% of the screen's height**, so a machine and its buttons fit one screen.

## Checked on the build, 2026-12-25

`--teach`, `--core`, `--ideas`, `--see`, `--theme`, `--mocks`, `--cc` and `--plates=` for each round, in Chrome: 0
failures of the page. Two marks are older than this build: `--content` fails `r13.where`, whose stack address moved by
16 bytes on this run (the README explains it), and `--core` counts one Chrome message about reloading a `file:` page, which the
old drill gives too. Not checked: Firefox, Safari, a real phone, a screen reader.

**The Docket look, same day:** all of the above run again in Chrome, 0 failures of the page, with the same two older marks
(`r13.where`, the `file:` message). Deployed to the `cs-drills` project on Vercel. `build/build_site.py` writes
a dashboard over `site/index.html`, but the home page live since 2026-12-14 is a copy of this folder's `index.html`:
after running the script, copy `index.html` into `site/` again, or the home page changes.

## Out of scope

- **New lesson text.** You chose to keep the lessons. Later the same day you asked for five new ideas from the
  course outline, each at the end of its round: `r04.flowchart`, `r05.flow-loop`, `r07.topdown`, `r09.testing` and
  `r14.binary`, with 19 cards (300 in all). The older lessons did not change. `build/drill/flow.py` draws the
  flowcharts. M2 still asks rounds 1 to 12 only.
- **The Java and Linux drills.** The switch in A6 lets them follow later. The DS drill followed on 2026-12-25
  (`PLAN-ds-drill.md`, W21), and `c.html` took the look, not the lesson format, the same day.
- **Commit and deploy** without your yes. Each needs one.
