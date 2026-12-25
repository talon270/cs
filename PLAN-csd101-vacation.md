# CSD101 by 10 January — vacation plan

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

**Rescheduled 2026-12-25.** The 28-day plan (9 Dec to 5 Jan) was not started: on 25 Dec no
round was done, `vacation/LOG.md` had no rows and the four project folders were empty. This
version covers the same 12 units in 17 days. It drops P1, P3 and P4, makes P2 optional, has
no rest days, and doubles the review time (A5). Day numbers in the two older log lines below
are the old plan's.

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
| Dates | Fri 2026-12-25 to Sun 2027-01-10 — 17 days: 14 round days, 2 mock days, 1 catch-up day, no rest days |
| Time | About 2.5 h a day, about 40 h in all (an estimate, see Part E) |
| Start state | Never studied CSD101, no drill round done; the course is next semester |
| End state | All 12 lecture units learned and quizzed once, both mock papers sat and marked. Not the end state: every card remembered. Some reviews will still be overdue on 10 Jan (A5) |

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
**Fix:** the first mock (day 9) comes right after functions. Units 8–12 have
no past end-sem paper here, so the final mock (day 17) is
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

### A5 · DESIGN RISK (high): a round a day brings more reviews than one session holds

Review serves 25 cards a session (`CAP` in `build/drill/sched.js`). Rounds 1–12 hold 250
cards, and each comes back after 1 day, then after 6. Simulated on 2026-12-25 with that
scheduler and the dates below, no reviews on the two mock days, 200 runs a row. The 25% miss
rate is a guess, and repeats of a missed card inside a session are not counted.

| Sessions a day | Answers missed | Cards overdue at the start of 10 Jan |
|---|---|---|
| 1 | none | 92 |
| 1 | 25% | about 167 |
| 2 | none | 17 |
| 2 | 25% | about 89 |

**Fix:** two review sessions a day once more than 25 cards are due, from about day 4. The extra
20 minutes comes out of the code block. The cards still overdue on 10 Jan are not lost; they
wait in Review, and the first weeks of the semester clear them.

---

## Part B — the 17 days

### The shape of one study day (about 2.5 h)

| Block | Min | What you do |
|---|---|---|
| Review | 20–40 | `c-drill.html` → Today. One session of up to 25 cards, a second if more are due |
| Learn | 40 | The day's round, Learn tab. Open the lecture deck only where the lesson is not clear |
| Quiz | 20 | The round's Quiz tab. Wrong answers come back through Review on their own |
| Code | 45 | The worksheet: pick 2 or 3 tasks, not all of them. Predict, compile, run, compare |
| Log | 5 | One line in `vacation/LOG.md`: what broke, why, what fixed it |

### Day by day

| Day | Date | Unit (`c-drill` round, lectures) | Code block |
|---|---|---|---|
| 1 | Fri 25 Dec | r01 — how a computer stores numbers (Lec 1–2) | Worksheet 1 (Linux command line). Write, compile and run `hello.c` with the A4 flags |
| 2 | Sat 26 Dec | r02 — first program, types, `printf`, `scanf` (Lec 3–4) | Worksheet 2 |
| 3 | Sun 27 Dec | r03 — operators and expressions (Lec 5) | Worksheet 3. Evaluate 5 mixed expressions by hand, then check with `printf` |
| 4 | Mon 28 Dec | r04 — `if`, `else`, `switch` (Lec 6) | Worksheet 4 |
| 5 | Tue 29 Dec | r05 — loops (Lec 7–8) | Worksheet 5 (patterns) |
| 6 | Wed 30 Dec | r05 again, Quiz tab only | `c.html` traces for units 1–5; finish worksheet 5 |
| 7 | Thu 31 Dec | r06 — arrays (Lec 9–10) | Worksheet 6 |
| 8 | Fri 01 Jan | r07 — functions and scope (Lec 11–12) | Worksheet 7 |
| 9 | Sat 02 Jan | **Mock midsem** — **M1** in `c-drill.html`, 40 marks, 90 min, rounds 1–7, closed book | The page marks it. Each lost mark becomes one line in `LOG.md` |
| 10 | Sun 03 Jan | r08 — pointers (Lec 13–14) | Worksheet 8, pointer tasks |
| 11 | Mon 04 Jan | r08 again, Quiz tab; `c.html` pointer traces | Draw memory boxes for 3 pointer programs before you run them |
| 12 | Tue 05 Jan | r09 — searching and sorting (Lec 15–16) | Worksheet 8, search tasks |
| 13 | Wed 06 Jan | r10 — strings (Lec 17) | Worksheet 9 |
| 14 | Thu 07 Jan | r11 — recursion (Lec 19–20) | Trace `fact(4)` and `fib(5)` as call trees on paper, then run them |
| 15 | Fri 08 Jan | r12 — structures (Lec 21–22) | Struct tasks from `Question_Bank.pdf` |
| 16 | Sat 09 Jan | Catch-up: a missed day first, then overdue reviews, then the rounds where M1 lost marks | If nothing is behind: `MID TERM EXAM SOLUTION - Set A.pdf` on paper, questions only |
| 17 | Sun 10 Jan | **Final mock** — **M2 Full syllabus** in `c-drill.html`, 60 marks, 120 min, rounds 1–12, closed book | The page marks it and lists the marks lost by round. Write `vacation/WEAK.md`: the 5 weakest topics, for week 1 of the semester |

**There is one spare day, day 16.** To make a second, do r03 and r04 on one day; they are the
two easiest to join, because `if` conditions are r03's expressions.

**Keep the order.** The units build on each other, so a missed day moves every later round
one day on and uses up day 16. If a day runs long, drop its worksheet tasks before you drop
its Review block.

**Solve worksheets yourself, without looking for solutions.** They were graded
lab work in an earlier term. Most of their value is in getting stuck and
getting out.

---

## Part C — the projects

**Only P2 stays, and only if you are ahead of the dates.** P1, P3 and P4 are out of this
schedule since 2026-12-25; their specs stay here for the semester. The day numbers in the
headings are the old plan's.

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
| 6 | r01–r05 done | 5 rounds, today's reviews at 0 | Join r06 and r07 in the Learn block and skip their worksheets |
| 9 | M1 | 60% (24 of 40) | Spend day 16 on the lost rounds. Pointers still start on day 10 |
| 15 | r12 done | 12 rounds | Day 16 takes the missing round |
| 17 | M2 | 60% (36 of 60) | `WEAK.md` holds the topics; week 1 of the semester repeats them |

The 60% pass mark is a choice, not a grade boundary from the course.

---

## Part E — assumed and solid

| Solid | Assumed |
|---|---|
| `c-drill` rounds r01–r12 match lectures 1–22 in order (`PLAN-c-drill.md`) | 2.5 h a day is enough for one round, two review sessions and a short code block. A lesson is about 3,500 to 4,300 words with its line readings (counted 2026-12-25), so 40 min is tight |
| The 3 midsem papers in the folder contain no pointer questions (word count) | Next semester's midsem cuts at the same unit |
| The worksheets are numbered 1–9 and cover command line to strings | Next semester uses the same lecture order and worksheets |
| gcc 16.2.1 is installed, and the A4 flags caught `a[3]` on an `int a[3]` on 2026-12-08: `runtime error: index 3 out of bounds for type 'int [3]'` | — |

---

## Out of scope

- **No new study app.** `c-drill.html`, `c.html` and `cuolingo.html` already
  hold the lessons, questions and review schedule (A1).
- **No solutions written for you.** Not for worksheets, not for projects.
- **`malloc` and linked lists** (`c-drill` r13 and the next course). Open r13
  only after 10 January.
- **No IDE or editor setup** beyond what worksheet 1 and 2 teach (gedit, vi).
- **Python and R.** They belong to DOM207, not CSD101.
