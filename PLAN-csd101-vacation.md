# CSD101 in four weeks — vacation plan

Written 2026-12-08, against this folder as of that date: `c-drill.html`
(14 rounds, built 2026-10-25), `c.html` (CSD101 track and 32 trace questions),
`cuolingo.html`, and `CSD 101 /` (13 lecture decks, 9 lab worksheets, 4 midsem
papers, 4 practice sets, 6 quiz keys, 3 textbooks).

Method: read `PLAN-csd101.md` and `PLAN-c-drill.md` for what the tools already
cover; extracted the first lines of all 9 worksheets with `pdftotext`; counted
topic words in the 3 midsem papers and the practice set; checked the dates with
`date`; `gcc --version` printed `gcc (GCC) 16.2.1 20261122`.

**Approved 2026-12-08.** The `vacation/` folder in Part C was built the same
day; the study itself starts on day 1.

**Log 2026-12-13: the two mock days can be sat in the drill.** M1 (day 14's alternative, 40 marks) and M2
(day 28, 60 marks) are in `c-drill.html`, with a link from each question to the idea that
teaches it and code answers checked by compiling them in the page (`PLAN-c-drill-exam.md`
B7). Day 14's default is still the real Set A on paper, the truest test of the real style.

**Log 2026-12-10: no round's machine plates landed after its study day.** r01
shipped on its study day, 9 Dec; r02–r05 the same evening, before theirs (10–14
Dec); r06–r14 on 10 Dec, a week or more before theirs (`PLAN-c-drill-batches.md`,
*Done* column).

| | |
|---|---|
| Dates | Wed 2026-12-09 to Tue 2027-01-05 — 28 days, 24 study days, 4 rest days |
| Time | 2–3 h a study day, about 60 h in all (an estimate, see Part E) |
| Start state | Never studied CSD101; the course is next semester |
| End state | All 12 lecture units learned and drilled, 4 terminal tools written in C, 2 timed mock papers marked |

---

## Part A — findings that shape the plan

### A1 · The teaching material already exists, so this plan builds no new tool

`c-drill.html` rounds r01–r12 follow the 12 lecture units in lecture order
(`PLAN-c-drill.md § Rounds`), each a from-zero lesson plus about 12 questions,
with SM-2 review on top. `c.html` adds 32 trace questions and links each unit to
its reference sections. A fifth study app would split your review history across
two places. **The plan schedules the existing tools; it does not add one.**

### A2 · The exam grades reading code more than writing it

`PLAN-csd101.md` A2, from the real papers: three of the five question types are
output prediction. **Fix:** predict the output on paper before every run, every
day. The worksheets and projects train writing; the prediction habit trains
the skill the paper marks.

### A3 · The midsem papers stop before pointers

Topic-word counts across the 3 midsem papers: `array` 5, `function` 9, `while`
9, `switch` 2, `string` 2, `pointer` 0. So the midsem covers about units 1–7.
**Fix:** the first mock (day 14) comes right after functions. Units 8–12 have
no past end-sem paper here, so the final mock (day 28) draws on the quiz keys,
`Question_Bank.pdf` and the `c.html` traces. Since 2026-12-13 that final mock is
**M2** in `c-drill.html`, whose questions were written for rounds 1–12 and run under
gcc and clang; M2's format is an assumption, as no end-sem paper is on disk. This count is a lead, not a
syllabus: next semester's offering may cut the midsem elsewhere.

### A4 · The lab compiles with plain `gcc`; you should not, yet

Worksheet 3 uses `gcc filename.c -o filename`. That flag set hides most beginner
bugs: an out-of-bounds write often runs and prints a plausible number.
**Fix:** while learning, compile every program with

```sh
gcc -Wall -Wextra -std=c11 -g -fsanitize=address,undefined prog.c -o prog -lm
```

and read every warning before you run. Use the plain command once a week, so
the lab's toolchain is not a surprise.

---

## Part B — the four weeks

### The shape of one study day (about 2.5 h)

| Block | Min | What you do |
|---|---|---|
| Review | 20 | `c-drill.html` → Today: answer every due card |
| Learn | 40 | The day's round, Learn tab; then skim the matching lecture deck in `CSD 101 /LECTURES/` |
| Quiz | 20 | The round's Quiz tab. Wrong answers come back through Review on their own |
| Code | 60–75 | The day's worksheet tasks or project work. Predict, compile, run, compare |
| Log | 5 | One line in `vacation/LOG.md`: what broke, why, what fixed it |

On a rest day, do only the 20-minute Review block, or nothing. Skipping review
for a day costs little; SM-2 holds the cards until you return.

### Day by day

| Day | Date | Unit (`c-drill` round, lectures) | Code block |
|---|---|---|---|
| 1 | Wed 09 Dec | Setup; r01 — how a computer stores numbers (Lec 1–2) | Worksheet 1 (Linux command line). Write, compile and run `hello.c` with the A4 flags |
| 2 | Thu 10 Dec | r02 — first program, types, `printf`, `scanf` (Lec 3–4) | Worksheet 2 |
| 3 | Fri 11 Dec | r03 — operators and expressions (Lec 5) | Worksheet 3. Evaluate 5 mixed expressions by hand, then check with `printf` |
| 4 | Sat 12 Dec | r04 — `if`, `else`, `switch` (Lec 6) | Worksheet 4 |
| 5 | Sun 13 Dec | Rest | — |
| 6 | Mon 14 Dec | r05 — loops (Lec 7–8) | Worksheet 5 (patterns) |
| 7 | Tue 15 Dec | r05 again, Quiz tab only; `c.html` traces for units 1–5 | **P1** start |
| 8 | Wed 16 Dec | Review only | **P1** finish and test |
| 9 | Thu 17 Dec | r06 — arrays (Lec 9–10) | Worksheet 6 |
| 10 | Fri 18 Dec | r07 — functions and scope (Lec 11–12) | Worksheet 7 |
| 11 | Sat 19 Dec | Review only | **P2** start |
| 12 | Sun 20 Dec | Rest | — |
| 13 | Mon 21 Dec | Review only | **P2** finish and test |
| 14 | Tue 22 Dec | **Mock midsem 1** — `MID TERM EXAM SOLUTION - Set A.pdf`, questions only, 90 min, closed book. Alternative, from 21 Dec: **M1 Midsem** in `c-drill.html`, 40 marks, 90 min, rounds 1–7 (`PLAN-c-drill-exam.md` D5) | Mark it against the solution; the page marks M1 itself. Each lost mark becomes one line in `LOG.md` |
| 15 | Wed 23 Dec | r08 — pointers, part 1 (Lec 13–14) | Worksheet 8, pointer tasks |
| 16 | Thu 24 Dec | r08 again, Quiz tab; `c.html` pointer traces | Draw memory boxes for 3 pointer programs before you run them |
| 17 | Fri 25 Dec | r09 — searching and sorting (Lec 15–16) | Worksheet 8, search tasks. Add sort and search to **P2** |
| 18 | Sat 26 Dec | r10 — strings (Lec 17) | Worksheet 9 |
| 19 | Sun 27 Dec | Rest | — |
| 20 | Mon 28 Dec | r11 — recursion (Lec 19–20) | Trace `fact(4)` and `fib(5)` as call trees on paper, then run them |
| 21 | Tue 29 Dec | Review only | **P3** start |
| 22 | Wed 30 Dec | Review only | **P3** finish and test |
| 23 | Thu 31 Dec | r12 — structures (Lec 21–22) | Worksheet tasks on structs from `Question_Bank.pdf` |
| 24 | Fri 01 Jan | Review only | **P4** day 1 |
| 25 | Sat 02 Jan | Review only | **P4** day 2 |
| 26 | Sun 03 Jan | Rest | — |
| 27 | Mon 04 Jan | Optional r14 — files (beyond CSD101) | **P4** day 3, then the stretch goal |
| 28 | Tue 05 Jan | **Final mock** — **M2 Full syllabus** in `c-drill.html`, 60 marks, 120 min, rounds 1–12, closed book. It replaces the stitched paper (`Midsem_Spring_24_Solution.pdf` plus 15 unit 8–12 questions from the quiz keys and `Question_Bank.pdf`); `PLAN-c-drill-exam.md` D4, D5 | The page marks it and lists the marks lost by round. Write `vacation/WEAK.md`: the 5 weakest topics, to revisit in week 1 of the semester |

**Swap days freely; keep the order.** The units build on each other, so move a
rest day before you move a unit. If a day runs long, drop its worksheet tasks
before you drop its Review block.

**Solve worksheets yourself, without looking for solutions.** They were graded
lab work in an earlier term. Most of their value is in getting stuck and
getting out.

---

## Part C — the four projects

Each project is a terminal tool in one `.c` file, under
`vacation/p<N>-<name>/`. Each uses only units already learned. Each has a
**done test** you run, not a feeling that it works.

**Write your test files by hand, before the code.** For each project, write
`in.txt` (an input) and `expected.txt` (the exact output you predict). Then:

```sh
./prog < in.txt | diff - expected.txt
```

Empty output from `diff` means pass. Writing `expected.txt` first is the same
skill as the exam's output prediction.

### P1 · Grade calculator — days 7–8, units 1–5

Read a count `n`, then `n` lines of `marks credits`. Print each subject's letter
grade (a `switch` or an `if` ladder over a scale you define as named constants)
and the credit-weighted grade point average.

- **Done when:** `diff` passes on a 5-subject input; a mark of `101`, `-3` or
  `abc` prints an error line and the program does not crash or loop forever
  (check the return value of `scanf`).

### P2 · Marks analyser — days 11–13, then day 17, units 6–7 and 9

Read up to 100 marks until `-1`. One function each for mean, minimum, maximum,
standard deviation (`math.h`, link with `-lm`) and the count above the mean. Print
a histogram of 10-mark bands as rows of `*`. On day 17, add bubble sort,
selection sort and binary search, each a function that takes the array and `n`.

- **Done when:** `diff` passes; input that is only `-1` prints `no data`, not a
  division by zero; a 101st mark is refused; the sanitizer run prints nothing.

### P3 · Text toolkit — days 21–22, units 8–11

Read text from standard input. Commands: count characters, words and lines;
reverse a line; check for a palindrome **recursively**; Caesar-shift a line by
`k`; print a frequency table of letters. Write your own `my_strlen` and
`my_strcpy` with pointers first; then compare their results with `string.h`.

- **Done when:** `diff` passes; the palindrome check is correct on an empty
  string, one character, `"Madam"` (decide on case and say so in a comment);
  Caesar shift by 26 returns the input unchanged.

### P4 · Student record manager — days 24, 25, 27, all units

An array of up to 100 `struct Student` (roll number, name up to 49 characters,
5 marks, average). A menu loop with `switch`: add, list, search by roll number,
search by name, sort by average (adapt the P2 sort to structs), show top N,
delete.

- **Done when:** a scripted session (`in.txt` of menu choices) passes `diff`;
  the 101st add is refused; a 60-character name is cut at 49 by `fgets`, not
  written past the array (the sanitizer run proves it).
- **Stretch, beyond CSD101:** save to and load from a text file with `fopen`,
  `fprintf`, `fscanf` (`c-drill` r14). A missing file on load prints a message
  and starts empty.

### What approval builds

```
vacation/
  LOG.md          one line a day
  p1-grades/      empty
  p2-marks/       empty
  p3-text/        empty
  p4-records/     empty
```

Nothing else. You write every `.c` file and every test file.

---

## Part D — checkpoints

| Day | Check | Pass mark | If you miss it |
|---|---|---|---|
| 8 | P1 done test | `diff` empty, no crash on bad input | Repeat r04–r05 Quiz tabs before day 9 |
| 14 | Mock midsem 1 | 60% of the paper's marks | Spend day 15 on the lost topics; pointers start day 16 and the schedule shifts by 1 |
| 22 | P3 done test | `diff` empty, sanitizer clean | Cut the frequency table; keep recursion |
| 28 | Final mock | 60% | `WEAK.md` holds the topics; week 1 of the semester repeats them |

The 60% pass mark is a choice, not a grade boundary from the course.

---

## Part E — assumed and solid

| Solid | Assumed |
|---|---|
| `c-drill` rounds r01–r12 match lectures 1–22 in order (`PLAN-c-drill.md`) | 2.5 h a day is enough for one round plus code. If a round takes over 1 h, split it over 2 days |
| The 3 midsem papers in the folder contain no pointer questions (word count) | Next semester's midsem cuts at the same unit |
| The worksheets are numbered 1–9 and cover command line to strings | Next semester uses the same lecture order and worksheets |
| gcc 16.2.1 is installed, and the A4 flags caught `a[3]` on an `int a[3]` on 2026-12-08: `runtime error: index 3 out of bounds for type 'int [3]'` | — |

---

## Out of scope

- **No new study app.** `c-drill.html`, `c.html` and `cuolingo.html` already
  hold the lessons, questions and review schedule (A1).
- **No solutions written for you.** Not for worksheets, not for projects.
- **`malloc` and linked lists** (`c-drill` r13 and the next course). Open r13
  only if you finish P4 early.
- **No IDE or editor setup** beyond what worksheet 1 and 2 teach (gedit, vi).
- **Python and R.** They belong to DOM207, not CSD101.
