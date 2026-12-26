# CS — study tools for C, Python and R

Four single-file study apps: three per language, each holding a roadmap, a
reference and a set of challenges, and each remembering what you have covered.
C runs from the floor to a Linux kernel contribution, and also carries a
**CSD101 · Introduction to Computing and Programming** track for when you are
following that course rather than the long road. Python and R track
**DOM207 · Introduction to Data Science** (Monsoon 2026) module
for module, because that course teaches and examines both languages on the same
topic in the same week. The fourth, `bridge.html`, goes the other way round: an
English sentence on the left and what all three languages say on the right, plus
a drill and a catalogue of problem-to-approach patterns taken from CSD101's own
worksheets and papers.

`bridge.html` also carries **Approach**, which starts one step earlier than any
other index here: you paste the problem — the whole worksheet question, in its
own words — and it returns the numbered steps. No model is involved and nothing
leaves the page; it matches your words against trigger vocabulary authored for
all 115 phrasebook entries and all 28 patterns, and when nothing clears the bar
it says the problem is outside what these files cover instead of answering
anyway.

Every solution in the three language files also carries **the run itself** —
every executed line and every variable at every step, recorded under gdb and
`sys.settrace` before the page was built, and replayable a step at a time.

The C reference is the existing `cheet.html` — 14 sections, unchanged — plus
eight new sections covering the roadmap.sh topics it omitted and the kernel's own
dialect of C. The Python and R roadmaps come from the DOM207 outline; the Python
one is extended with roadmap.sh's *Python for Data Analysis* path. There is no
roadmap.sh R roadmap, and the R file says so rather than pretending otherwise.

## The three drills

`cheet.html`, `c.html`, `python.html`, `r.html` and `bridge.html` are references —
you go to them with a question. The three drills go the other way: they ask you.

**`cuolingo.html` drills recognition.** 173 items derived from the 115 phrasebook
entries, 57 "this language has no equivalent" items and 22 error-message items,
four options each, a unit tree over the 17 sections and SM-2 spacing on top. It
teaches an item once before it ever asks, then never shows the answer first
again. Answer with the digits `1`-`4` and advance with Enter; a session never
needs the mouse. Open it and it runs; it works on a phone.

**A missed item comes back before the session ends, once.** SM-2 alone defers a
lapse to tomorrow, which drops the item at the one moment you are certainly
attending to it. The repeat is scored separately, so the headline figure stays
first-attempt accuracy: *5 of 20 right first time* and *3 of 15 missed items were
right the second time* are two different claims and the end screen makes both.

**The error items are transcripts.** 13 C and 9 Python messages that
`content_errors.py` reproduced on this machine — the message is the question and
four real snippets are the options. `py-cow` is excluded because its "message" is
that there isn't one, and the two segfault items share a snippet, so neither is
ever offered against the other: a distractor that also produces the error is not
a wrong answer.

**One language at a time.** It asks which on the first run rather than choosing
for you, and the bar in the header switches whenever you want. Each language
keeps its own schedule, so switching resets nothing. The other language still
supplies wrong answers — that is the point of them.

**Every line breaks down character by character.** 2,502 spans across the 173
answers, 14.5 per line: the quotes, the escape, the format placeholder, the
semicolon, each with what it does. Click any piece of the line. The spans always
reconstruct the line exactly, which the verifier checks, because a breakdown with
a gap in it shows you a character that is not there.

**`duolingcc.py` drills production.** The 60 C problems and 39 Python problems,
with their tiers and their three-rung hints. You write the code, `gcc` or
`python3` runs it, and the output is compared against a transcript recorded from
the verified solution. It never says "correct" — it says `ok compiled  ok ran
ok output matched`, because a passing diff is three facts and not a verdict.

```sh
xdg-open cuolingo.html            # recognition, browser
python3 duolingcc.py              # production, terminal, needs $EDITOR
python3 duolingcc.py --selftest   # 10 checks including a real compile
python3 duolingcc.py --stats
```

**`c-drill.html` teaches C from zero and then keeps it.** Fourteen rounds — CSD101's
twelve lecture units in the course's order, then `malloc`/`free` and files with
`argv` — each a lesson followed by a quiz. Every question becomes a card on an SM-2
schedule, so what you learned in round 2 is still being asked in round 12. 300
cards: 154 *write the output*, 61 *write the code*, 85 *choose one*. Open it and
it runs; it works on a phone, where the day's review comes before the round list.

**Each lesson starts at a machine, then shows the C.** 125 of the 136 lesson ideas
carry a *plate*: an inline SVG machine built from parts you already think in —
redstone for signals and decisions, Factorio for data and work. A lever is a bit, a
chest is a variable, an inserter is `=`, a schedule card holding a stop number is a
pointer, and one part never stands for two ideas. 97 plates have controls of three
kinds only: flip levers and see the result live, pick one input and see its
recorded run, or step a recorded run forward and back. The other 28 are static. The
six ideas a machine would explain worse keep their code cells alone, and so do five added
on 2026-12-25 from the course outline: flowcharts, loops in a flowchart, top-down design,
testing and debugging, and binary files. `build/drill/flow.py` draws the flowcharts. The machine
language, the plate map and every departure from it are in
`PLAN-c-drill-machines.md`.

**Light, Dark or System, set at the foot of every page.** The look is
Docket's, from `life/Docket`: cream paper or near-black, a faint grid, Archivo Black
against JetBrains Mono, thin lines and one red. System follows the device and is the default. The
choice is saved with your cards, survives a reset and travels in a backup. The Java
drill has no dark palette yet, so it shows no switch. `PLAN-c-drill-dark.md` has
the plan and what shipped.

**Two timed mock papers, a link from every card to its idea, and code cards checked by
compiling your answer.** *M1 Midsem* is 15 questions, 40 marks, 90 minutes, rounds
1–7; *M2 Full syllabus* is 20 questions, 60 marks, 120 minutes, rounds 1–12, with one
8-mark program to write. Each question carries a `see`: all 300 cards and every
mock question name the one of the 136 lesson ideas that teaches it, and a miss offers
*See idea 3.1* beside the feedback. A code card has *Run my code*: the page compiles
your answer with xcc built to WebAssembly (MIT, embedded, run in a worker) and
compares what it prints. `PLAN-c-drill-exam.md` has the plan and what shipped.

**Every output answer was printed by two compilers, never typed.** The 154 output
cards and 188 lesson cells are compiled and run under gcc 16.2.1 and clang 23.1.5,
and again under gcc with AddressSanitizer and UndefinedBehaviorSanitizer, and both
compilers must print exactly the page's answer. Writing them by hand would have
shipped wrong: three of my own expected outputs failed this check before release —
`20067.68` for a value that prints `20067.63`, a CGPA of `8.85` that is `8.77`, and
a palindrome test that expected `abc` to read the same backwards.

**Undefined behaviour is never an output card.** CSD101 trace T2 prints `2 0.00`
under both compilers, and T3 prints `6 7` under gcc and `5 7` under clang. Neither
has an answer to learn, so both are rule questions instead, and their proofs assert
that both compilers warn rather than what they print.

```sh
xdg-open c-drill.html                          # learn, quiz, review
TZ=Asia/Kolkata node build/drill/sched.test.js # the scheduler, as shipped
python3 build/build_drill.py                   # -> c-drill.html
python3 build/verify_drill.py                  # content under gcc + clang + sanitizers, then the browser
python3 build/verify_drill.py --theme          # the Theme switch, and every text's contrast in both themes
python3 build/verify_drill.py --mocks          # the two papers in a browser: sittings, marking, schema 2, four widths
python3 build/verify_drill.py --ideas          # all 136 idea sheets open, and writing nothing
python3 build/verify_drill.py --see            # a miss opens its idea and returns to the same feedback
python3 build/verify_drill.py --teach          # every lesson read to its end: 199 stops, 300 cards, both themes, four widths
python3 build/verify_drill.py --cc             # the code check: 91 model answers match, 84 mutants miss, then its page section
node build/drill/cc.test.js cases.json         # the compiler alone; --cc writes the cases file and runs this
python3 build/verify_drill.py --course java    # the Java drill: no papers, no links, no checks, no switch
```

`--core`, `--teach`, `--ideas`, `--see`, `--theme`, `--mocks`, `--cc` and `--plates=rNN` split `--page` into parts; run two at a time at most.
`--content` and `--page` alone split the full run in two: `--content` takes about 2
minutes, `--page` 15 to 20. Run `--content` from `build/`, not from the folder above:
the plate for `r13.where` prints a stack address, and the stack address moves with the
length of the working directory's path and with the size of the environment.

**`linux-drill.html` teaches Linux on Arch, from the first prompt to a Samba share.**
The same engine as the C drill, a third course: 18 rounds (`PLAN-linux-drill.md`), a
lesson then a quiz per round, every question a card on an SM-2 schedule, light and
dark. The rounds run from the shell and the file tree through users, modes, `sudo`,
processes, `pacman`, services, logs, networking and the firewall to two Samba rounds,
troubleshooting and an Arch install. 266 cards: 129 *write the output*, 59 *write the
command*, 78 *choose one*. **30 of the 266 are unproven**: 26 *choose one* and 4 *write
the command* cards that name a thing the box cannot run, tagged "not run here" on the
card. None is a *write the output* card.

**Every output answer was printed by a command in a sandbox, never typed.** Each output
card and lesson cell runs twice, a second apart, in a bubblewrap box with fixed users
(`ada`, `lin`, group `share`), host name `drillbox`, no network and a fixed clock, and
both runs must print the page's answer. Tools: bash 5.3.20, coreutils 9.12, util-linux
2.42.4, iproute2 7.3.0, procps-ng 4.0.7, bubblewrap 0.13.1. Where the box differs from
your machine — the disk is tmpfs, not btrfs — the lesson says so beside the output.

**The box cannot run systemd, `smbd` or a real disk.** There is no systemd as PID 1, so
`systemctl` cards are unproven (r11) and `systemd-analyze verify` runs only as root;
`journalctl` reads a real binary journal built with `systemd-journal-remote`, but a
relative `--since` and `-f` cannot repeat, so they are unproven (r12). There is no
`smbd`, `testparm` or `smbpasswd`: the two Samba rounds parse `smb.conf` with
`smbclient -s`, which reads `[global]` only, and the kernel refuses a CIFS mount. The
install round (r18) partitions sparse image files with `sfdisk`, `mkfs` and `blkid`,
never a real device. A fixed shell session, a net namespace (r13, r14) and `setpriv`
(r17) cover the rest. Page check last run 2026-12-13: 0 console errors, 0 network
requests.

```sh
xdg-open linux-drill.html                          # learn, quiz, review
python3 build/build_drill.py --course linux        # -> linux-drill.html
python3 build/verify_drill.py --course linux --content            # every answer run in the box, twice
python3 build/verify_drill.py --course linux --content --round=r05 # one round, no page
python3 build/verify_drill.py --course linux --page               # the browser
```

**`ds-drill.html` drills CSD102 Data Structures, in C.** Fifteen rounds. Twelve are
one per lecture from Lec 4 to Lec 17 — lists, stacks and queues, trees and binary
search trees, graphs, Kruskal, Prim and Dijkstra, sorting, hashing. Three more, r13 to
r15, teach the outline topics no lecture on disk carries: AVL trees, heaps with heap
sort and priority queues, and dynamic programming. Each round is a lesson then a
quiz, every question a card on an SM-2 schedule under its own key,
`studyTools.dsdrill.v1`, so nothing it does touches the C drill's cards. Lec 1–3 have
no round: they are C revision, and the C drill teaches them. 297 cards in the exam's
own five shapes: 63 *choose one*, 42 *choose all that apply*, 81 *output or error* (18
of them compile errors, 24 run-time errors), 47 *fix one line*, 64 *write the code*.
Four ideas added on 2026-12-25 teach what the practice end-semester papers ask and no
slide shows in code: the Josephus game on a ring, pre-order, in-order and post-order
with your own stack, and Kruskal with `find`.
Its lessons work and look as the C drill's do (since 2026-12-25): one scrolling page, each
output hidden until you predict it, 245 stops over 15 rounds, and each idea's cards at its
end. The two pages share the look, so the name at the top tells them apart, not a colour.
`PLAN-ds-drill.md` has the plan and what shipped.

**Two timed mock papers, built only from the drill's own cards.** *M1 Quiz* is 19
questions, 30 marks, 60 minutes, rounds 1–7 and 13–15, in the shape of the Quiz 3 practice
papers. *M2 End-semester* is 35 questions, 45 marks, 120 minutes, rounds 1–15, in the
five sections of the three end-semester practice papers (10 × 1, 8 × 1.5, 4 × 2,
2 × 2, 11 × 1), with the programs printed once in a code bank under four-digit
snippet numbers, as the printed paper does. 54 cards, none asked in both papers, so
a mock asks nothing the verifier has not proved. Two departures, stated on the
papers' own definition in `build/drill-ds/mocks.py`: M1 follows Quiz 3 rather than
Quiz 1 or 2, because those ask one option plus a sentence of reason and the page
cannot mark a reason; and the papers' fill-the-blank boxes are single expressions,
which this drill has none of, so those sections ask short code cards of two to
eight lines at 1 mark each — more writing per mark than the exam. A score is a
self-test on cards you have mostly seen in Review, not a forecast of your mark, and
a sitting moves no card.

**A multi-answer question is marked all or nothing, as the exam marks it.** The
end-semester papers give 1.5 marks "only if the crossed boxes are exactly the correct
set, otherwise 0", and Quiz 3's section A says the same. A card counts one box off as
a miss; a paper scores it 0, with no override, and a corrected line earns its mark
only under the right line number. `guard.test.js` sits M1 with two of its eight
choose-all boxes one box off — one right option left out, one wrong option ticked —
and the page must mark 27 of 30. A copy of the page seeded to pay for any right box
marked 30, and the guard failed it.

**AVL trees, heap sort and dynamic programming are taught from the textbook, because
no lecture carries them.** The 16 lectures on disk are Lec 1–15 and Lec 17; there is
no Lec 16. "AVL" appears once in Lec 11, as a line saying AVL and red-black trees
exist, once in Lec 17, and in 0 of the 8 practice papers; "dynamic programming" is in
0 lectures. The outline still lists all three, so r13 to r15 (54 cards) teach the
standard algorithms: AVL insertion with its four rotation cases, a max-heap from
index 0 with heap sort, and memoization, tabulation, fewest coins, LCS and 0/1
knapsack. Every answer is proved by gcc and clang like any other card; what is not
proved is that the course teaches them the same way, and each round's source line and
lesson say so. AVL deletion has its own lesson idea and four cards in r13 (the heavy child at
factor 0 takes one rotation; one delete can repair at several levels). Each mock
asks one card from each of the three rounds, in place of one older card of the same
shape and marks, so the paper totals do not move. The practice papers never test these rounds; the swap is for your revision. The three rounds sit after
r12, not in outline order, because a round's id is its position and a shipped id is
never renamed.

**Every answer was run on gcc and clang, never typed.** An output answer is what gcc
16.2.1 and clang 23.1.5 both print. A compile error counts only when both compilers
refuse the program and the first error of each is on the card's line. A run-time
error counts only when both builds die on a signal, both print the card's output
before they die, and gcc with AddressSanitizer and UBSan names the card's line — so
signed overflow or a leak, which the exam's machine would print through, is refused.
A fixed line counts when the program with that one line swapped prints the expected
output under gcc, clang and the sanitizers, and the program as shown does not. Each
choose-all option carries its own proof. The limit is the reading: a proof shows what
a program does, and whether that makes an option's sentence true is the author's
judgement, not the compiler's.

**The lecturer's material stays out of the page.** The slides and papers sit in
`CSD102/`, which `.gitignore` names. Every card is written fresh on the same idea, and
`drill_ds.py` fails the build when a card's code shares three non-keyword tokens in a
row with any extracted lecture or paper. It reads tokens, so a snippet re-typed with
other names would pass: "no copy found" is not proof that none exists.

```sh
xdg-open ds-drill.html                             # learn, quiz, review, two papers
python3 build/build_drill.py --course ds           # -> ds-drill.html
python3 build/verify_drill.py --course ds --content  # every answer under gcc, clang and sanitizers; the copy check
python3 build/verify_drill.py --course ds --page     # the browser, the papers at four widths in both themes
python3 build/test_drill_ds.py                     # the DS verifier's own rules, against seeded faults
node build/drill-ds/guard.test.js                  # storage untouched by lessons and papers; all-or-nothing marking
python3 build/drill-ds/mocks.py                    # no card asked in both papers
```

Building and verifying them:

```sh
python3 build/build_cuolingo.py   # -> cuolingo.html
python3 build/verify_cuolingo.py  # 72 checks, including a real browser
```

### The things most drill apps get wrong

**A wrong answer has to be a mistake you would actually make.** Generated
distractors are usually character noise, which teaches you to spot the odd one
out rather than to know the answer. Here the first source is the same English
sentence in another language — `len(x)` as a wrong answer to a C question,
because you are learning both languages this term and that is the error you will
make. Of 519 distractors, 275 come from that source, 155 from a different line in
the same topic, and 88 from a mechanical mutation. **No item rests on mutation
alone.**

**Two numbers, never one.** Picking the right line from four is not producing it,
so recognition and recall are counted separately and never added. `cuolingo`
prints both in the rail on every screen.

**A truncated transcript is a weaker claim, and says so.** `gen_expected.py` caps
a recorded run at 14 lines. Three of the 60 C problems overflow it, so for those
`duolingcc` compares the first 14 lines only — and prints that it did, instead of
implying a full match.

**Nothing pretends to be graded when it is not.** 35 of the 39 Python problems
need the packages in `requirements.txt`, and the `.venv` interpreter is currently
missing. Those problems say a package is not installed rather than passing you.

**Editing a phrasebook line does not delete your history.** An item's id is its
authored key — `print-1/c` — never a hash of its text. A content hash sits beside
it, and a mismatch raises a banner saying the item changed; it resets nothing.

**Cram writes nothing at all.** The night before an exam you want to run the
whole set, and doing that through the scheduler would reset every interval it
took months to earn. Cram picks the 20 items you hold least well, ignores what is
due, and writes no card, no log entry and no streak — a banner on every item says
so. It is rehearsal, not review.

**The DOM207 tail is a setting that starts off.** Three phrasebook sections —
cleaning a table, making a chart, the modelling workflow — are data-science
material rather than language syntax: 46 entries, 23 in each language. The
language chooser always said you could leave them alone; now a checkbox in Your
data actually does. Switching it off defers those items and keeps every card
already earned on them.

**A card's identity is an authored name, never its position.** The DOM207 drill
this one is modelled on keys its missed pile by index: `r1:3` is "round 1, question
4". Delete a question and every later key points at a different one; in Playwright,
a key past the end throws `Cannot read properties of undefined (reading 't')` and
blanks the pile. Months of SM-2 intervals cannot sit on that, so every card here is
`rNN.slug`, the build refuses anything else, and a card whose question is deleted
stays in storage untouched and is simply never asked.

**Spaces inside an output count.** The DOM207 drill collapses runs of spaces and
swaps `"` for `'` before comparing, which suits a Python repr. In C, `printf("%5d",
42)` printing three spaces and `42` *is* the answer, so `c-drill` ignores only
trailing spaces and trailing blank lines — and keeps the "mine was right, spacing
only" override for when it is still too strict.

**A lesson asks before it shows.** The old Learn tab put every output directly under its
code, so "say what you think it prints" had its answer already on screen, and round 1
asked nothing until its end. Now a code cell holds its output, and the rest of its idea,
until you write a prediction or press *I don't know*: 199 such stops in 14 rounds. An
idea's cards follow it, marked by the same code as the Quiz tab. A prediction is practice:
it is not in the accuracy table and moves no card. `PLAN-c-teacher.md` has the plan.

**A re-taken quiz writes nothing.** A card's first answer schedules it; after that
only Review moves it. Rehearsing round 8 the night before something cannot reset
an interval, and `verify_drill.py` re-takes a round and asserts the saved state is
byte-identical.

**The course deck is wrong in places, and the lesson says so beside the claim,
with the run.** Three of them: the deck says realloc "frees the original block"
when it fails — it does not, and a cell proves it under AddressSanitizer by reading
and freeing the old block afterwards. Its recursive GCD divides by zero whenever one
number divides the other: gcd(6, 3) reaches `3 % 0`. And its `{2, 'Jenny', 80.42}`
initialiser stores `name = "yP"` and `marks = 0.00` under both compilers, because a
single-quoted multi-character constant is an int and the brace list fills the array
byte by byte.

**Every number on a machine comes from a run.** Each of the 125 plates has a proof:
a C program the build compiles under gcc 16.2.1 and clang 23.1.5, and both must
print the same thing. Step-by-step states come from a gdb 18.1 recording of the gcc
build; the page only replays them. The one exception is the seven lever plates,
which compute in the page, and `verify_drill.py` checks that function against C for
every input: 256 settings for r03.bitwise's two 4-bit numbers. A stale recording,
a missing compiler or a failed proof refuses the build and leaves the old page in
place. The check is not vacuous: r08.address once drew `b` at stop 1000, because
its output pattern missed `a`. The plate was self-consistent, so no layout check
caught it; it now refuses to build unless it reads every declared variable.

**Every machine says where it stops matching C.** An analogy that runs one step
too far teaches a false rule. An inserter moves an item, but `=` copies it and the
source keeps its value; a redstone signal has strength 0 to 15, but C's truth is
zero or not zero. So each plate prints its break line under the caption, and the
machine language gives each part its own. Where this build's behaviour is a
compiler's choice and not C's rule, the plate says so: in r08.dangle, gcc hands
back `NULL` from `return &x;`, and the plate names that as gcc's choice.

**A step never shows junk as a value.** gdb reads memory, not meaning. Before
`int s = 0;` runs, `s` reads `32767`; after `int n;`, `n` reads `-137732559`; a loop
body's `int t` comes back on the next pass holding last pass's value. On a plate,
each would look like a value the program set. Three rules in the recorder stop it.
A variable appears only after its declaration line has run, in the current entry of
its scope. Cells are compiled with `-ftrivial-auto-var-init=pattern`, so a declared
but unset variable holds `0xFE` bytes — `-16843010` for an `int` — and shows as `?`.
Parameters, `static` locals and globals show from the first step. The first rule
needed one fix: while a callee ran, `int a = next_ticket();` showed `a` as `32767`
until the tracer counted a declaration as run only once its own frame moved on.

**Dark is a second palette, never a filter.** An `invert()` filter would turn the
plates' red signals cyan and their yellow lamps blue, so every colour in the dark
look is a token of its own in `build/drill/palette-c-dark.css`, plates included.
Each token pair is held to a floor, and `verify_drill.py` fails the build under it:
19 pairs, the nearest being error text on a panel at 5.33:1. Two plate faults
surfaced only in dark and had to be fixed first: a sign's board, drawn in the ink
colour, turned pale, and its yellow `%d` text read 1.33:1; and the wood behind
a muted padding dot read 3.77:1. A pass over every text on every Learn tab, in both themes, now finds 0
under its floor. It also found one fault older than dark: `code` in a table's dark
head row read 1.1:1 in light too, in 10 cells.

**A mock score says what it is.** "31 of 40 on M1, a paper modelled on three past
midsems, from one sitting; 3 marks of those are yours to mark" is the sentence the
page prints, not a bare 31. M1 has Set A's mix of 11 output questions and 4 blanks,
and three real midsems were read for shape only; M2's format is an assumption,
because no end-sem paper is on disk, and its result line says so. A box that the page runs
says "exact for each test's inputs only", and the 60% line in
`PLAN-csd101-vacation.md` is that plan's own choice, not a grade boundary. A sitting
never touches the schedule: `verify_drill.py` runs a whole sitting of each paper and
asserts `cards` and `log` are byte-identical, and a sitting that was open when time ran
out is submitted from what was saved.

**A code check says what it ran, and never says "correct".** On a match the page
prints "Compiled here with xcc and run against this card's test: the output matched,
line for line. That holds for the test's inputs and says nothing beyond them." xcc is
a small compiler with no sanitizer, so it passes one answer that gcc refuses:
`a[j] > key && j >= 0` reads `a[-1]` in `m2.isort` and prints the right output anyway.
That box is marked `blind`, and its note prints beside every match. Two more limits
are in the build and not hidden: xcc's `long` is 32 bits, so `r11.fact-rec` prints
`2004310016` for 15! and you mark that card yourself; and 10 mutants survive, 8 of them
because they print the same for every input. A match is recorded as right and a
mismatch carries *Mine is right — the check is wrong* once, never on a compile error
or an endless loop, which stops after 3 s while the page keeps answering clicks. If
the compiler cannot start, the card says so and you mark it yourself.

**A miss opens the idea that teaches it, and opening it writes nothing.** Each of the
300 cards names one of the 136 lesson ideas as its `see`, written by reading the card
and its explanation: 298 point into their own round and 2 point back. The build refuses
a missing `see`, one that names no idea, and one that points forward to a later round,
and `--content` feeds it one broken card of each kind. The sheet opens over the
feedback and puts you back on it: Esc returns to the same card with focus on the
link. 13 of the 136 ideas have no card behind them; the build prints that list and
does not call it a fault. After opening all 136 sheets the verifier asserts that `cards`
and `log` are byte-identical, so reading about a mistake cannot reschedule it.

**`cuolingo` reads the study files and never writes them.** All `file://` pages
in one Chromium profile share a single `localStorage` partition, so a stray
`setItem` would corrupt months of ticks in `c.html`. The browser does not prevent
that. `verify_cuolingo.py` greps the built page for it and fails the build.

**A command that prints a time is not an answer.** The first draft of the Linux drill
recorded `drwxr-xr-x 2 root root 40 23:33 proj`: the box's clock leaked into `ls -l`, so
the second verifier run, a minute later, would fail — or both runs would land in one
minute and a stale time would ship. Before each command the box now sets every file
newer than its own start to `2026-01-01 09:00`, and the checker refuses any output that
holds today's date (local or UTC), the current minute, or today's day number. A side
effect: plain `ls -l` shows `Jan  1  2026`, because the pinned date is over six months
old, and the lesson says which form the drill uses.

**A pipe is not a terminal.** `ls` prints columns on a terminal and one name per line into
a pipe, so a drill that captured output through a pipe would teach the wrong screen. Every
command runs under `script -qec` with an 80-column pty; the checker turns `\r\n` into `\n`
and strips colour codes, because iproute2 7.3.0 colours `ip -br addr` on a pty. Your own
shell is fish, and fish's `ls` prints `d/  f*` where bash prints `d  f`: the drill teaches
bash and adds an **In your fish** box wherever fish differs.

**A sandbox cannot run a third of the source.** No systemd as PID 1, no network, no setuid
and no real package database: `systemctl status` prints `System has not been booted with
systemd as init system`. About 5,200 of the guide's 12,200 words are that kind of work —
installing, packages, services and hardening. A card about one shows no output and says
"not run here: <reason>", and the build refuses to make it an output card. What the box
can run is used: `pacman -Q` on a fake database, `systemd-analyze verify`, `visudo -c`,
`smbclient -s` as the `smb.conf` parser, `bash -n`. Rounds r08 and r10 to r12 are
therefore mostly *choose one* and *write the command*, not *write the output*. None of
those rounds is shipped yet, so no card carries the tag today.

## Running it

Nothing to install, nothing to build.

```sh
xdg-open index.html          # or double-click it
```

`file://` is a first-class target. No network call, no account, no CDN, no
service worker, no build step — open the file and it runs.

Rebuilding after a content edit needs Python only:

```sh
python3 build/gen_expected.py  # -> content_c_out.py, after any solution change
python3 build/gen_trace.py     # -> content_csd101_out.py, gcc + clang
python3 build/gen_steps.py     # -> content_steps_out.py, the recorded runs (~10 min)
python3 build/gen_bridge.py    # -> content_bridge_out.py, phrasebook lines from source
python3 build/build_c.py       # -> c.html
python3 build/build_ds.py      # -> python.html, r.html
python3 build/build_bridge.py  # -> bridge.html
python3 build/build_index.py   # -> index.html
```

`gen_steps.py` is the slow one: it runs all 130 solutions under a debugger. A
filtered run (`--lang=c`, `--only=D6.1`) merges into the existing table rather
than replacing it.

Verifying is the four commands that gate a release:

```sh
python3 build/verify_c.py       # compiles and runs all 60 C solutions
python3 build/verify_ds.py      # runs all 78 solutions, then the Rosetta table
python3 build/verify_errors.py  # reproduces all 33 quoted error messages
python3 build/verify_bridge.py  # phrasebook, drill checker, prerequisite graph
python3 build/verify_authored.py # compiles or runs every authored phrasebook line
python3 build/verify_approach.py # the matcher, against real course questions
python3 build/verify_pages.py   # drives all five pages in a browser
python3 build/verify_drill.py   # the C drill: every answer compiled, then the page
python3 build/verify_drill.py --course linux   # the Linux drill: every answer run in the sandbox, then the page
```

The first three need only `.venv`, which they find themselves.
`verify_approach.py` also needs `node`, because it runs `build/solve_engine.js`
— the same file the page inlines — rather than a Python copy of it.
`verify_pages.py` needs Playwright, which lives outside that venv — run it with
the `python3` that has it. Last full run, 2026-08-23: **60/60, 39/39 and 39/39
plus 28+28 Rosetta fragments, 33/33, all four bridge checks, 104/104 authored
lines, 65/66 course questions matched with 21/21 out-of-scope problems refused,
and 429/429**.

## What's in each file

| File | Roadmap | Reference | Challenges | Extras |
|---|---|---|---|---|
| `c.html` | 5 stages, 124 topics, floor to a kernel patch, plus a CSD101 map | 24 sections + decoder + glossary | 60, all compiled, each with a real transcript | 32 trace questions, 38 glossary entries, 13 decoded errors, 8 diagrams |
| `python.html` | 10 stages, 138 topics, DOM207 modules 1–13 | 12 sections + decoder + glossary + Rosetta + test chooser | 39, all executed | 17 recall questions, project scaffolding |
| `r.html` | 10 stages, 138 topics, the same modules | 10 sections + the same four | the same 39, in R | 17 recall questions, project scaffolding |
| `bridge.html` | — | 115 English intents × 3 languages | drill, one language per session | 28 problem-to-approach patterns, 69 written reasons a language has no equivalent, and Approach — a problem in English, steps out |
| `c-drill.html` | 14 rounds, CSD101 order then heap and files | 14 from-zero lessons, 188 run cells, 125 machine plates (97 with controls), each from a compiled run | 300 cards under SM-2 | 43 reused proven items: 30 traces, 13 error transcripts; 2 mock papers (35 questions, 100 marks); code cards checked by compiling in the page |
| `linux-drill.html` | 18 rounds: the shell to a Samba share and an Arch install | 18 from-zero lessons, 419 run cells, each from a sandbox run (30 skipped, 2 step cells) | 266 cards under SM-2: 129 out, 59 code, 78 mcq | 46 of 78 *choose one* cards have a proof run in the box; 30 cards are unproven and tagged |
| `index.html` | launcher with per-file coverage | — | — | a from-zero primer, a whole-tool re-entry screen, honest degradation when storage is unreadable |

Every file has three modes in one rail — Roadmap, Reference, Challenges — with
search scoped to the active mode, scroll-spy, copy buttons on every code block,
a light/dark toggle, and JSON backup, restore and CSV export. Each opens on a
**Start here** route: ten ordered steps through material already in the file,
built entirely from links so it mints no checkbox of its own.

Colour is one identity per language — `c.html` the C and DS drills' look since
2026-12-25 (cream or near-black, one red, square corners: `build/skin_docket.css`),
`python.html` a yellow accent on a blue-tinted black, `r.html` red on black — light
and dark both defined for all three. In `c.html` long lines of code wrap, so nothing
is cut off, and below 880 px the bar at the top scrolls away with the page.

## The beginner layer

Added 2026-08-20, and additive by construction: it sits *above* prose that was
already there and rewrites none of it.

| Layer | What it is | Count |
|---|---|---|
| Plain-terms openers | One per reference section and per roadmap stage, above the existing blurb | 69 |
| Glossary | Definition plus why-it-matters, first use in the file links to the entry | 103 entries, 69 linked |
| Error decoders | The message, what it means, what to do — every one reproduced by running it | 33 |
| Approach rung | The middle rung between Hint and Solution: the shape of the answer, no code | 89 written, 128 on-page |
| Rosetta table | The same operation in Python and R, side by side | 28 rows, in both files |
| Which-test chooser | Keyed on what you have, not on what the test is called | 14 rows |
| Start-here route | Ten ordered steps, all links to existing material | 3 routes |
| Shared primer | The six ideas none of the three files can assume, in `index.html` | 1 |

**The material was never missing — the way in was.** `py-1-2-a int, float, str,
bool, None` was already a tickable topic with a real reference card behind it.
That card opened *"Python's types are dynamic but not weak"* — a distinction you
must already understand to hear. So there is no from-scratch chapter here and no
Stage 00; there are 69 openers that make the existing sentence readable, and the
existing sentence keeps its wording and its place.

**The beginner layer adds zero tickable items, on purpose.** Coverage is
`done / total` against constants in `index.html` — 174, 177, 177. A primer with
30 checkboxes of its own would re-render a saved 120/174 (69%) as 120/204 (56%):
nothing lost, no tick dropped, and ten points of progress apparently gone. So the
start-here route links to existing `data-id`s instead of minting parallel ones,
and `verify_pages.py` gates on those three numbers.

**A decoder that quotes a message the compiler no longer emits is worse than no
decoder**, because you search for a string that cannot occur. Every one of the 33
entries stores the broken snippet beside it, and `build/verify_errors.py` compiles
or runs all 33 and fails if the quoted text stops matching. Three are marked
**silent** — they produce no message at all, which is the expensive category —
and those carry their own assertion, so "no message" is proven rather than
claimed. `as.numeric(factor(c("10","20","30")))` really does return `1 2 3`.

**The Rosetta table is hand-authored and executed, not generated.** The plan said
generated, from the paired solutions. Extracting "the group-by line" from a
39-line solution needs a rule about which line, and every such rule was worse than
writing the row. The guard is stronger anyway: `verify_ds.py` runs the preamble
plus all 28 fragments as one script per language, and it caught two rows on its
first run — `np.std(x)` and `x[-1]` referenced a vector the preamble never
defined.

## The bridge, the stepper and the re-entry screen

Added 2026-08-22. Four features, one delivery, and the plan that produced them is
`PLAN-bridge.md`.

| Piece | What it is | Count |
|---|---|---|
| Phrasebook | English intent → the C, Python and R line | 115 entries, 172 mined, 104 authored |
| Absence cells | A written reason a language has no equivalent | 69 |
| Drill | Type the line; text-compared, one language per session | 276 drillable cells |
| Patterns | "The problem says X, the shape is Y", from CSD101's own papers | 28 |
| Stepper | Every executed line and variable of every solution, replayable | 138 runs, 307,611 steps |
| Invariants | What stays true, why it finishes, what it costs | 99 written, 138 on-page |
| Prerequisite graph | Which topic holds up which | 400 topics, 2,471 edges |

**One solution is 82× the size of the other 129 combined, and nothing was cut.**
`D6.1 Loop versus vectorised` is a deliberate 100,000-iteration Python loop whose
whole point is that looping is slow. Recorded as a full snapshot per step it is
200,014 steps and **44,781,739 bytes** — every other Python solution together
comes to 543,777. The answer was to change the encoding rather than the
recording: store only the variables that changed at each step, intern every name
and value into one string table, deflate, base64. Same 200,014 steps,
**633,868 bytes** — 1.4% of the naive size, and losslessly so. The page replays
deltas from the start and checkpoints every 2,000 steps, so scrubbing to the end
of that trace and back is instant.

**The three languages do not trace alike, and the page says so.** C has gdb and
Python has `sys.settrace`; R has neither. `build/rstep.R` walks the parse tree
itself — into `{`, `for`, `while`, `repeat` and `if` — which gives real
per-statement stepping and makes a call into a function you defined one step
rather than several. Thirteen of the 39 R solutions define a function, so the
limit is not hypothetical, and the stepper prints it above the variable panel
instead of letting you assume parity.

**The stepper is a recording, and pretending otherwise would be the one lie this
project is against.** A `file://` page has no compiler and no interpreter. You
cannot edit a program and re-step it, and the panel says that in as many words.
What you get instead is that every value on screen came from the program actually
running: gcc 16.2.1 under gdb 17.2, Python 3.13.13, R 4.6.1, all named in
`content_steps_out.TOOLS`.

**Authored no longer means unverified.** 104 of the phrasebook's 276 drillable
cells are lines I wrote, because no solution happens to contain the idiom —
`calloc`, `INT_MAX`, `switch` in R, a threading call. `build/verify_authored.py`
assembles each one with the setup it needs and **compiles or runs it**: gcc with
`-Wall -Wextra -Werror` for C, the project venv for Python, `Rscript` for R. It
found three defects on its first run, two of them already shipped: `df[cond, ]`
on a one-column R frame drops to a vector so `nrow()` returned `NULL`, and
`readline()` under `Rscript` reads nothing and returned `""` rather than the
line. Both are now corrected, and both notes say what the harness caught. One
cell is a build command rather than a statement — `gcc -c util.c -o util.o` —
and the harness runs it as one, with the files it names, and checks `util.o`
appears.

**172 of the 276 phrasebook cells were lifted out of code that compiles and runs,
and they carry the receipt.** Each cell prints the solution id and line number it
came from — `from C4.2 line 9 — compiled and run` — and `verify_bridge.py` checks
that the line at that number in that solution is still exactly that text. Change a
solution and the phrasebook fails the build rather than quietly describing code
that no longer exists. The other 104 cells are authored, marked **authored** on the page, and capped at
120 by decision so the cap is a number rather than an intention.

**A dash in the C column would throw away the most useful thing a three-column
table can teach.** So there are 69 absence cells with a written reason instead:
*"C has no missing value. A sentinel like -1 or a separate is_set flag is the
usual answer, and choosing a sentinel that is also a legal value is a classic
bug."* The contrast is the lesson — it is why `func-4 Change the caller's
variable from inside` has a C line and two paragraphs explaining why the question
does not arise in the other two.

**The drill checks text, not behaviour, and refuses to imply otherwise.** It
ignores whitespace, quote style, trailing comments and your choice of variable
names; it insists on the name of anything you call, on anything after a `.` or
`$`, and on every keyword, operator and number. When it says no and you are sure,
there is a *Mark it correct anyway* button, because you are the better judge and
the tick is yours either way. The rule is not eyeballed: `verify_bridge.py`
generates legitimately-different forms of all 276 cells and asserts each is
accepted — 1,156 of them — then generates a wrong form and asserts it is
rejected, 252 times. Twenty-four cells have neither a call to rename nor a number
to change, so no mechanical wrong form exists for them; that count is printed
rather than skipped. The generator has been wrong twice and the checker never
was: it spaced out the exponent in `1e-9` into three tokens, and it renamed
variables inside string literals. Both were found by this check failing.

**Approach refuses more often than it answers, and that is the feature.** Scope
was set to general programming, not to the course — which is a licence to bluff
unless something holds the floor. It does three things instead. A plan is only
built when the evidence clears a stated threshold, and the plan prints the score
and the threshold next to each other. A candidate scores nothing on word overlap
alone: it has to be named by an authored trigger first, because *"Robin decides
between two dining halls"* shares the word *two* with *"Protect a shared value
from two writers"*, and that alone once made a mutex a step in a lunch problem.
And `verify_approach.py` runs 21 problems that must **not** match — a web server,
a Kubernetes ingress, a Terraform module, an index-tuning question that shares
the words *index* and *table* with the corpus — and fails the build if any of
them produces a plan. Last run: 21 of 21 refused, and 65 of 66 real worksheet
questions matched exactly, with the 66th landing on a second defensible pattern
that is named in the output rather than hidden.

**A composed plan says which half of it is verified and which half is inferred.**
When no pattern matches, Approach builds the plan out of individual phrasebook
entries. Each of those steps is a line that was compiled or executed — that half
is proven. The *order* is not: it comes from a stage tag (input · validate ·
transform · compute · present · cleanup) authored onto all 115 entries, which is
right for most problems and is not a law. The plan is banded and labelled
accordingly, and the ordering rule exists because the two cheaper rules are both
wrong on the same sentence: *"print the average of the numbers in the file"*
names printing first and reading last, and phrasebook order puts printing first
because printing is section 01.

**The matcher is written once and run twice.** `build/solve_engine.js` is inlined
verbatim into `bridge.html` and executed by `verify_approach.py` under `node`, so
the ranking that is proved is the ranking that ships. The older pairing in this
repo — `bridge_check.py` and the drill's JavaScript `check()` — is the same rule
written twice, which is survivable for a whitespace comparison and would not be
for a function with five weights and four thresholds in it.

**A typed problem is not coverage, so it goes in its own key.** Approach writes
`studyTools.approach.v1` and never touches the three study keys the drill merges
into; `verify_pages.py` types four problems and asserts all three remain unset.
It stores the text you typed, never the plan it rendered: re-opening an old
problem runs today's matcher, so a renamed entry id can never leave a stored plan
pointing at nothing.

**A second program now writes your progress, so it can undo itself.** A
phrasebook entry drilled in C is C coverage, so `bridge.html` writes into
`studyTools.c.v1` beside your topics and challenges. Every such write re-reads the
key, merges only its own `bridge` object, refuses outright if the file was written
by a newer schema, and snapshots the whole key the first time it touches it — with
a button in the phrasebook that puts it back. `verify_pages.py` ticks a topic in
`c.html`, ticks an entry in `bridge.html`, asserts the topic is untouched, then
restores and asserts the key is byte-identical to what it was.

**A coverage number that drops overnight is the destructive-by-surprise class,
even when nothing was lost.** Folding the phrasebook in takes `c.html` from 176
items to 206, so a saved 41/176 re-renders as a smaller percentage without you
doing anything wrong. Schema v2 therefore ships a one-time banner that states the
old total, the new total, why it grew, and that the same ticks are being measured
against a bigger denominator. It is shown only to a profile that already had ticks
and never again after it is dismissed.

**The re-entry screen ranks your memory on an opinion, and prints whose.** After
ten days away, `index.html` and each file surface the topics you covered longest
ago that the most unfinished work still depends on. That weighting comes from 2,471
dependency edges: **243 from CSD101's own lecture order** — a real document — and
**2,228 authored**, which is me deciding that indexing gates vectorisation. The
panel says exactly that, with both counts, under the heading *"This is an estimate,
not a measurement."* Ticks made before v2 have no date at all; they sort last and
are labelled undated rather than being given an invented one.

**Every solution carries what stays true while it runs.** 91 paragraphs — 52 in C,
39 shared by the Python and R halves of each DOM207 problem, because the two solve
the same problem with the same argument. The claim is about the algorithm, not the
syntax: *"Capacity is doubled rather than incremented, so n appends cost O(n) in
total rather than O(n²)"*; *"The one-sample t-test assumes the sample mean is
approximately normal… The p-value is a statement about data given the null, never
about the null given the data."* Where a solution has no loop, the paragraph says
what is true of the pipeline instead of inventing an invariant to fill the slot.

## The things most study tools get wrong

**Reading code and writing it are different skills, and the exam grades the
first.** `c.html` had 50 write-a-program challenges and zero read-a-program
questions. CSD101's midsem asks output prediction more than any other kind of
question, so there are now 32 **trace questions** — complete programs across all
twelve lecture units, closed-book, answer collapsed.

Every answer is produced by compiling and running the program, with **both gcc
and clang**. That second compiler is not thoroughness for its own sake: three of
the questions turn on behaviour the standard does not pin down, and asserting an
answer would be the exact dishonesty this whole project is against. Question T3,
`printf("%d %d", i++, ++i)`, really does print `6 7` under gcc and `5 7` under
clang here. The page shows both and says the markable answer is the rule, not
either number. Six others compile with a warning, and the warning is quoted
beside the answer because in all six the warning *is* the lesson.

**The trace questions deliberately do not count toward coverage.** They use the
same store as the data files' recall layer, so `c.html`'s denominator is still
174 and no saved percentage moved. That is the right answer on the merits and
not just the convenient one: a trace question measures whether you can read C
from memory, and letting it inflate "curriculum covered" would spoil the one
number meant to mean something in an exam Gen AI is banned from.

**A challenge with no expected output forces you to the answer.** Every one of
the 52 C challenges shows what a correct run prints — and the transcript is
captured by `build/gen_expected.py`, which compiles and runs each verified
solution **twice** and records what it actually printed. Twice, because two of
the fifty cannot be deterministic: `C4.1` prints a stack address, and `C10.2` is
the unlocked race whose total is different every run. Both say so beside their
own number, because a beginner comparing their address against a fixed one in a
sheet would reasonably conclude they had got it wrong.

**The debugger gets a transcript, not a command list.** `gdb` appeared five
times in this file and `(gdb)` appeared zero — the commands were listed and no
session was ever shown, while Stage 4's deliverable is *"a failing test located
with gdb's backtrace alone"*. Section 0x17 is two real sessions. The first is
the one worth reading: a program with `i <= n` where it should be `i < n`
compiles without a warning and prints `avg = 25.00`, the correct answer. The
same binary under gdb prints `avg = -33628135.00`, because the byte past the
array happened to be zero one time and not the other. That is what "works on my
machine" means, shown rather than claimed.

**A challenge with an unverified solution is a lie about confidence.** Every
solution in these files was executed before shipping. The 52 C solutions compile
under `gcc -std=c11 -Wall -Wextra -Werror` and run under
`-fsanitize=address,undefined`; the 78 Python and R solutions run against the
exact versions named in each file. That is 130 programs, and the harnesses that
prove it are `build/verify_c.py` and `build/verify_ds.py`. Two solutions failed
the first run and both were real: C3.5 called `atoi` with `<stdlib.h>` included
*after* `main`, and C5.5 hit `-Wformat-truncation` because gcc could prove at
compile time that 17 bytes would not fit in 16. The second became a teaching
note rather than being quietly deleted.

**Progress tracking that duplicates another app makes both untrustworthy.**
`Study/` already owns hours, sessions, streaks, a heatmap and XP under
`studyTracker.v1`. These files therefore track *curriculum coverage only* — topic
done or not done — and say so in a panel in every file. Two apps answering "how
am I doing" would eventually disagree, and then neither could be trusted.

**Recall and coverage are different measurements and are never mixed.** DOM207's
End Sem is 35% and explicitly prohibits Gen AI; the quizzes are surprise
concept-checks. So closed-book recall is what that component actually grades. The
recall questions are tracked in a separate store and reported as a separate
figure — *"1 of 17 recall answered closed-book"* — and deliberately excluded from
the coverage percentage. Letting a lookup-assisted tick inflate the exam-relevant
number would defeat the point of having it. This was a bug first: the recall
checkboxes reused `class="topic"`, so they were filed under `done`, vanished on
reload, and inflated the topic count from 138 to 155.

**The largest graded component gets a stage, not a footnote.** DOM207 grades
Project 45%, Quiz 20%, End Sem 35% — and permits AI assistance on the project and
quizzes while banning it on the exam. A recall layer alone would serve only the
35% where this tool is not allowed to help. Stage 10 of both data-science
roadmaps is therefore the project itself: purpose statement, central and
sub-questions, method per sub-question, reproducibility, and how to report it.

**The same problem in both languages beats two unrelated problem sets.** DOM207
teaches Python and R in lockstep and examines both. The 39 problems are identical
across `python.html` and `r.html` — same statement, two solutions — so solving
each twice rehearses exactly the comparison the exam asks for. It also surfaces
the differences that actually bite: R's `t.test` defaults to Welch and SciPy's
defaults to Student; `x[-1]` drops the first element in R and returns the last in
Python; `sd()` is always n−1 while `np.std()` defaults to n.

**A number that is estimated says so where it appears.** Every hour figure in
every roadmap is derived from topic count, not measured, and is tagged as an
estimate in the UI and restated in the roadmap blurb. Modules are numbered rather
than dated because a real course drifts from its outline, and a roadmap that
insists on "Week 5" while the class is two weeks behind is arguing with reality.

**Layout is checked at the width the screen actually is.** `cheet.html` shipped
`main{max-width:1060px}` with no centering. Next to a 268px rail on a 1920px
display that stranded **592px** of bare background down the right edge — invisible
at 1440px, where it is only 112px. Widening the cap alone would still leave it
lopsided, so the cap went to 1240px *and* the content centres: 206px each side,
asserted by `build/verify_pages.py` at both 1920px and 1440px rather than
eyeballed.

**Degrade visibly.** `index.html` reads each file's progress key directly, and
browsers differ on whether `file://` pages share a storage partition. When it
cannot read one it prints a dash and explains why, never a fabricated 0%.

**A lesson that skips a step teaches only the student who already knew it.** The C
and DS drills assume no prior knowledge. Under each code cell, a "Line by line" list
reads every line in words and says why it is there: 1,067 lines in the C drill and
1,759 in the DS drill. A lesson that uses C taught somewhere else opens with a "C you will see in this round"
strip: all 15 DS rounds and 9 of the 14 C rounds. The strip gives a one-line reminder
for each such construct, with a link to the C drill idea that teaches it. `build/check_teach.py`
runs inside `verify_drill.py --content`. It fails the build when a code line has no
reading, or when a lesson, a card question or a code card's model answer uses a construct
that no lesson up to that round names. Its limit: it proves only that every line has a
reading, not that the reading is true or clear. Five cold readers checked that on
2026-12-14. They rewrote 178 of the 2,616 readings and found five false claims in the
DS lessons. One example: "`lft` has run one past `rgt`", where gcc prints two past.
gcc caught each claim that the readers could not settle by reading.

## Solid vs. assumed

| Solid — verified | Assumed — a choice made |
|---|---|
| 60 of 60 C solutions compile `-Werror` and run ASan-clean | That 1.5 × IQR is a reasonable default outlier rule |
| 39 of 39 Python solutions run on pandas 3.0.5, sklearn 1.9.0 | That the analyst/ML seam belongs after module 10 |
| 39 of 39 R solutions run on R 4.6.1, ggplot2 4.0.3 | That ~52 C and ~39 DS challenges is the right budget |
| DOM207's 13 modules and grading weights, from the outline PDF | That C deserves the largest file, from your stated priority |
| 429 of 429 page checks: 0 console errors, 0 network calls, both themes, 1920px and 1440px | Every hour estimate — derived from topic count, not measured |
| Coverage totals, counted from the DOM by `verify_pages.py` | That drive-by checkpatch patches are now poor first targets |
| 33 of 33 quoted error messages reproduce on this machine | That ten days is the right shape for the start-here routes |
| 28 of 28 Rosetta fragments execute in both languages | Which 103 terms a beginner needs defined |
| 50 of 50 challenge transcripts captured from a real run | That 8 diagrams cover the concepts that need one |
| 355 of 355 of `cheet.html`'s blocks still present in `c.html` | Which reference section each challenge set belongs to |
| 32 of 32 trace answers captured from gcc **and** clang | That 32 questions is the right budget for 12 lecture units |
| CSD101's 12 units and exam shape, from the course's own papers | Which of this file's sections each lecture maps to |
| 130 of 130 recorded runs, every value produced by gdb, `sys.settrace` or `rstep.R` | That per-statement granularity is enough for the 13 R solutions that define functions |
| 172 of 172 phrasebook lines still verbatim in the solution they name | That the English sentence beside a line is the sentence you would have said |
| 243 prerequisite edges taken from CSD101's lecture order | 2,228 prerequisite edges — my judgement, and the re-entry screen says so |
| 1,156 correct drill forms accepted, 252 wrong forms rejected | That text comparison is a good enough proxy for a line being right |
| 65 of 66 real course questions match the pattern or the entries they should | The trigger vocabulary itself — 115 authored lists, and a miss is a missing word |
| 21 of 21 out-of-scope problems refused, with the closest non-matches printed | Where the four thresholds sit; they were moved until the fixtures passed and are printed on the page |
| The engine `verify_approach.py` runs is the file `bridge.html` inlines | That the stage of an entry is where that step usually goes |

The kernel roadmap sits between the columns: the process steps are documented
fact from `submitting-patches.rst`, while the judgement that a checkpatch sweep
reads as noise is a reading of current maintainer practice, not a citation.

## Data and privacy

Each file stores its own progress under one key — `studyTools.c.v1`,
`studyTools.python.v1`, `studyTools.r.v1` — with an integer `SCHEMA_VERSION` and
a migration that runs on every load rather than only on a version bump. **v2**
added three fields and removed none: `bridge` for phrasebook entries, `ticked`
for the date of every tick, and `seen` for one-time notices. `bridge.html` keeps
only its own preferences and its restore snapshot, under
`studyTools.bridge.v1`. `c-drill.html` keeps its cards, review log and streak under
`studyTools.cdrill.v1`, and writes no other key except its own `.before-reset`,
`.before-restore` and `.unreadable-…` copies — `verify_drill.py` seeds `c.html`'s and
`cuolingo`'s keys with sentinels and asserts both survive a full session.
`linux-drill.html` does the same under `studyTools.ldrill.v1`, with the C and Java
drills' keys as its sentinels. A profile
saved in the old shape keeps its ticks; corrupt JSON resets silently rather than
breaking the page. Both are asserted in `build/verify_pages.py`, which seeds a
profile holding nothing but ticks — no version field, no `solved`, no `recall` —
reloads, and checks the ticks are still there.

Nothing is transmitted anywhere: no analytics, no font CDN, no fetch to any
origin. If `localStorage` is refused — private browsing, or a `file://`
restriction — a banner says progress is not being saved rather than pretending it
is. Settings → Your data gives a full JSON backup that restores exactly, plus a
CSV of every topic and challenge.

**Nothing here touches `Study/`.** That folder is a separate deployed git repo
(`talon270.github.io/study-tracker`); a first draft of this plan would have
written into it and shipped these files to a live site on the next push.

## Layout of this folder

```
index.html          launcher, and the whole-tool re-entry screen
c.html              C: roadmap + reference + challenges + steppers
python.html         Python, DOM207 modules 1-13
r.html              R, the same modules and problems
bridge.html         English -> C, Python and R: phrasebook, drill, patterns, approach
c-drill.html        C from zero: 14 rounds of lesson + quiz, then SM-2 review
linux-drill.html    Linux on Arch, to a Samba share: 18 rounds, 266 cards, then SM-2 review
ds-drill.html       CSD102 Data Structures in C: 15 rounds, then SM-2 review, and two mock papers
cheet.html          the original C reference — c.html supersedes it
PLAN-study-tools.md   the original plan, with the findings that shaped it
PLAN-beginner-layer.md the beginner layer, and what shipped differently
PLAN-c-depth.md       the depth pass on c.html: transcripts, gdb, diagrams
PLAN-csd101.md        what was taken from the course folder, and what was not
PLAN-bridge.md        the bridge, the stepper, the invariants and the graph
PLAN-approach.md      the English-in, steps-out mode: findings, build, out of scope
PLAN-c-drill.md       the C drill: findings in the DOM207 drill, the build, what shipped differently
PLAN-c-teacher.md     the C drill's lessons as one scrolling page that asks first, and its look
PLAN-c-drill-exam.md  the C drill's mock papers, idea links and code checks, B0 to B7
PLAN-linux-drill.md   the Linux drill: the sandbox, 11 findings, 18 rounds, what shipped differently
PLAN-ds-drill.md      the DS drill: three new question kinds, 15 rounds, two papers, what shipped
build/              authoring tooling; not needed to use the files
```

Three directories are deliberately **not** in this repository. `CSD102/` holds the
CSD102 slides, quiz keys and practice papers, read to build the DS drill under the
same rule as the next one. `CSD 101/` holds the
course's own material — three copyrighted textbooks, Ashoka's lecture decks, the
quiz answer keys and the past papers. They were read to build this and are not
mine to redistribute, so what was taken from them lives in `build/` as data and
the sources stay on my disk. Where a pattern names a worksheet, it describes the
question rather than reproducing it. `.venv/` is a local Python stack; recreate
it with `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` if
you want to run the verifiers.


`cheet.html` is left untouched. `c.html` contains all 14 of its sections — no
longer byte-identical, because 53 of its cards gained a takeaway line and the
glossary links terms inside its prose, but **nothing was removed or reworded**.
That is asserted rather than promised: `verify_pages.py` pulls every heading,
paragraph and code block out of `cheet.html` and checks all **355** still appear
in `c.html` word for word. So it can still be deleted once you are satisfied
nothing was lost.

`build/` regenerates the HTML from content held as Python data, which is how the
same 39 problem statements produce both a Python and an R file, and how the
verifiers run the exact code the pages ship — `verify_pages.py` proves that last
part rather than assuming it, by looking for each verified solution, escaped
exactly as the build writes it, inside the HTML you actually open. The published
artifacts remain three self-contained files with no build step to *use*.
