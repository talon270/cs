# Java drill — plan

Written 2026-12-09, against `c-drill.html` (432,175 bytes, built 2026-10-25),
its build in `build/drill/`, `build/build_drill.py` and `build/verify_drill.py`,
and `~/Downloads/CSD213.zip` (36,754,762 bytes, 8 Dec 2026).

Method: read `PLAN-c-drill.md` in full, including *What shipped differently*;
mapped every C-specific line in `build/drill/shell.html`, `build_drill.py` and
`verify_drill.py` with `grep`; unpacked the zip into the session scratchpad and
ran `pdfinfo` and `pdftotext` over all 26 PDFs (page and word counts, the
course-content deck in full, a sample of the question bank, both assignment
briefs); counted questions per question-bank file with `grep '^Q[0-9]'`.
Probes, all run on 2026-12-09: rebuilt `c-drill.html` in a scratch copy and
compared it byte for byte with the shipped file (A1); ran a two-thread counter
five times (A2); searched the package repos for JavaFX (A3); compiled a lambda
and a `var` at `--release 8` (A4); compiled the question bank's catch-order
trap under javac 17 (B2). Toolchain present: OpenJDK 17.0.21.1 (`javac`,
`java`, `jshell`), node 26.14.0, Playwright 1.65.3, `pdftotext`.

**Nothing below is implemented — this is the plan.**

> For agentic workers: execute with `superpowers:executing-plans` or
> `superpowers:subagent-driven-development`, task by task. Steps use `- [ ]`.
> Do not commit — commits happen only when asked.

**Goal:** one offline file, `java-drill.html`, that teaches CSD213's Java from
zero in 17 rounds (Learn, then Quiz) and keeps every question alive with SM-2
review — the same tool as `c-drill.html`, for the next course.

**Architecture:** the C drill's engine, shared rather than copied. `sched.js`
and `shell.html` serve both drills; a course table in `build_drill.py` picks the
content folder, the page title, the storage key and the palette. Content for
Java lives in `build/drill-java/`. Every Java answer is compiled with `javac`
at the Java 8 level and run with `java`, never typed by hand.

**Tech stack:** vanilla HTML/CSS/JS in the page; Python 3 build and verify
scripts; OpenJDK 17 for content proof; node for the scheduler check;
Playwright for the page check.

---

## Phase 0 — shape

| Question | Answer |
|---|---|
| **Who opens it, and when?** | You, daily, for about 20 minutes of review, and every 2–3 days for one new round. The same rhythm as `c-drill.html`. It opens on what is due today. |
| **The one thing it must never get wrong** | **A card's schedule**, as in the C drill: no content edit, re-take, reload, corrupt key or restore may reset an interval you earned. Second: it must never mark a wrong output right. Every `out` answer comes from running the program, and a threaded program must print the same thing 20 runs in a row (A2). |
| **Honest confidence of the central number** | "Due today" is exact. Accuracy is first-attempt only. Code cards are self-marked and say so. JavaFX cards that were never compiled carry a "not compiled here" tag on the card itself (A3). |
| **What it does when its source dies** | Content is baked in. The only failure is storage, handled as the C drill handles it: a persistent banner, and an unreadable key copied aside before anything overwrites it. |

**CSD213 is not on your Monsoon 2026 list** (`soomaries/study/_context/courses/`
holds DOM207, FAC102, INT301, INT354, INT365), though it is in the Monsoon 2026
timetable as `CSD213/CSD2004` — one course, two cross-listed codes. No exam date
is known, so this drill answers *retain it for months*, like the C drill. If you
are taking it soon, say so at Gate 1: a cram mode changes the home screen.

---

## Part A — findings that shape the build

### A1 · DESIGN RISK (medium): copying the C drill makes two engines

The engine is C-shaped in only a few places. In `build/drill/shell.html`: the
title (line 6), the banner comments (lines 9 and 254), the heading
`<h1><span>C</span> drill</h1>` (line 215), the storage key (lines 255 and
267), the backup and CSV file names (lines 721 and 730), and the palette
(lines 19–21). In `build_drill.py`: the paths (lines 36–38), the compiler
names (`tool_versions`, line 61) and the proof strings in `authored` (lines
132–154). Copying `shell.html` and the build for Java would fork 789 + 219
lines, and every later fix to one drill would be owed to the other.

**Fix:** a course table at the top of `build_drill.py` and six placeholders in
`shell.html`. `sched.js` is shared as it is. That is the smallest fix that
keeps one engine.

**Guard, already probed:** rebuilt today in a scratch copy, `c-drill.html`
differs from the shipped file in one way only — the recorded clang version,
`23.1.3` then, `23.1.5` now. After the refactor, the rebuilt C page must differ
from today's rebuild in no byte at all.

### A2 · DESIGN RISK (medium): threaded output has no single right answer

Two threads each running `n++` 100,000 times on a shared `static int n`,
started and joined, printed five different totals in five runs: 112,256 to
143,892. A round on multithreading that used such a program as an `out` card
would mark you wrong for a correct answer about half the time — or every time.

**Fix:** the verifier runs every `out` item whose code mentions `Thread`,
`Runnable`, `Executor`, `synchronized` or `parallel` 20 times, and refuses the
item unless all 20 outputs match. A race is taught as an `mcq` ("which totals
can this print?") whose proof is the `varies` kind below: 20 runs, at least 2
distinct outputs. Twenty is a choice, not a proof of determinism; a race that
shows in fewer than 1 run in 20 can pass. The `join` and `synchronized`
versions are the ones made into `out` cards, and those are deterministic by the
Java memory model, not by luck.

### A3 · DESIGN RISK (medium): JavaFX cannot be compiled on this machine

`pacman -Ss openjfx` returns nothing, and JDK 17 ships no `javafx` modules.
Rounds r15 and r16 (JavaFX basics, event-driven programming) teach code that
`javac` here cannot check. The question bank asks 50 questions on them.

**Fix (default):** every item whose code imports `javafx` carries
`unproven=True`; the page prints "not compiled here" on it; the verifier counts
these items and refuses any `javafx` item without the flag. `out` cards in
r15–r16 use plain-Java handler logic only — a lambda called directly, not a
button pressed. **Option:** download the OpenJFX 17 SDK (Gluon) to
`~/.local/share/openjfx-17` and compile those items against it. That is a
network download and your call: decision 2.

**Probed after decision 2, 2026-12-09.** OpenJFX 17.0.21 SDK downloaded from Gluon, SHA-256 `282f5d5e379ff8449ac2409d5032536253d894474f40e23112012adc5fd71305` matched the published file, unpacked to `~/.local/share/openjfx-17/javafx-sdk-17.0.21/lib`. A one-button JavaFX program compiles clean under `javac --release 17 -Xlint:all -Werror --module-path <lib> --add-modules javafx.controls`. At `--release 8` on the classpath it does not: the JavaFX jars draw `warning: Cannot find annotation method 'forRemoval()' in type 'Deprecated'`, so `-Werror` fails. A handler written as `setOnAction(System.out.println("clicked"))` is refused with `error: 'void' type not allowed here` — the compile check catches the handler mistakes r16 teaches.

### A4 · DESIGN RISK (low): JDK 17 accepts code the course never teaches

The course's textbook is Liang, *Introduction to Java Programming*, 10th
edition, which is Java 8. JDK 17 compiles `var`, records, switch expressions
and text blocks; a model answer that used one would teach a dialect the exam
does not mark.

**Fix:** compile everything at `javac --release 8 -Xlint:all -Werror`. Probed:
a lambda with `List.sort` compiles clean and prints `[1, 2, 3]`; `var x = 1`
is refused (`as of release 10, 'var' is a restricted type name`). One JDK
proves the answers, not two compilers as for C. For a single-threaded program
Java's output is fixed by the language specification, so a second JDK would
prove much less than clang did for C. JavaFX items, if decision 2 adds the SDK,
compile at the JDK's own level, because OpenJFX 17 needs Java 11 or later.

### A5 · MODEL GAP: no past exam papers, and no questions for the first eight units

The zip holds 17 lecture decks (955 pages), a question bank of 265 questions in
7 files, the brief for an individual mid-semester programming assignment (a
banking system, arrays of objects and inheritance, no interfaces or
exceptions), the brief for a JavaFX group project, and two student projects.
It holds **no midsem or end-sem paper**. The question bank starts at classes
and objects; units 1–8 (basics to 2-D arrays) have no questions at all.

The course-content deck sets the weights: end-sem 35%, midsem 25%, graded labs
12%, quizzes 12%, lab assignments 8%, project 8%.

**Fix:** the question bank sets the item mix for r09–r16. A rough count of
lines that say "output" (154) against lines that say "compile" (40) across the
7 files says output prediction leads and "does it compile?" comes second. That
count is a lead, not a tally of question types. r01–r08 use the C drill's mix.
**No mock papers** — there is no paper to model one on.

### A6 · DESIGN RISK (low): what may go into a repo with a remote

`CS/` has a GitHub remote (`talon270/cs`). The decks and the question bank are
course material, and the decks name an institution and a lecturer.

**Fix:** lessons and items are written in my own words and my own code; a
question-bank question is a model for the trap it sets, not text to copy
(decision 3). The page and README print neither the institution nor the
lecturer. The course files go to `CS/CSD213/`, ignored by git like
`CSD 101 /`. The two student projects are someone's coursework: they stay in
`~/Downloads`, are not copied into `CS/`, and no line of them enters the drill.

---

## Decisions at Gate 1

Answered 2026-12-09: retain over months (no cram mode), the OpenJFX SDK downloaded, r17 included, my own versions of question-bank traps. Decisions 4–6 keep their defaults.

| # | Decision | Default | Why |
|---|---|---|---|
| 1 | r17, ArrayList and the Collections Framework | **Include** | The course outline lists the Collections Framework, but no deck covers it. The project brief needs `ArrayList` of objects. Cut it and the drill stops where the decks stop, about 280 cards. |
| 2 | JavaFX proof | **Download the OpenJFX 17 SDK** (chosen 2026-12-09; default was unproven) | Every `javafx` item compiles at `--release 17` against `~/.local/share/openjfx-17/javafx-sdk-17.0.21/lib` (probe under A3). The `unproven` flag stays in the schema for the case where the SDK is missing on a later machine: the verifier then skips and counts those items instead of failing. |
| 3 | Question-bank code | **My own versions of each trap** | The repo has a remote. Verbatim copies would match the exam more closely; the PDFs stay one click away in `CSD213/Question Bank/`, and each round's lesson names its file for a last pass. |
| 4 | Look | **Ice and rust: paper `#edf3fa`, accent `#a64027`, soft `#f3ded4`** | A cream-family sibling from `md/designs.md` (twelve proposed with colour roles). Cool paper and a warm accent, the reverse of the C drill's butter and cobalt, so the two tabs are told apart at a glance. White on `#a64027` is 4.70:1 or more (`designs.md`). Light only, like the C drill. |
| 5 | Where the file lives | **`CS/java-drill.html`** | Beside `c-drill.html`, built by the same script. |
| 6 | "Coming from C" boxes | **Include, in lessons only** | You will reach CSD213 after CSD101. Where Java breaks a C habit — `if (x = 5)` does not compile, `==` on strings compares references, an out-of-bounds index throws instead of corrupting memory — a `.tip` box says so and names the `c-drill` round. No new CSS: `.tip` exists at `shell.html:99`. |

---

## Global constraints

- One file, `java-drill.html`, opens from `file://`. Zero network requests (asserted). No build step to *use* it.
- Storage: one key, `studyTools.jdrill.v1`, `SCHEMA_VERSION = 1`. The page reads and writes only keys starting `studyTools.jdrill.v1`. It never touches `studyTools.cdrill.v1` (asserted with a sentinel).
- `c-drill.html` rebuilt after the refactor is byte-identical to its rebuild before the refactor (A1).
- Light only, cream-family sibling (decision 4). Fonts as the C drill ships them: both drills embed their faces as `data:` URIs, because this machine maps `sans-serif` to JetBrains Mono (corrected 2026-12-10: until then this line read "Noto Sans named outright").
- No `alert()` / `confirm()`. Reset and restore use the C drill's `<dialog>` and undo snapshot, unchanged.
- Java: `javac --release 8 -Xlint:all -Werror` unless an item sets `warn`; JavaFX items excepted per A3/A4.
- Python: `from __future__ import annotations`, type hints, a docstring that says what the output means.
- Lessons in my own words. No institution name, no lecturer name, no student-project code (A6).
- No emoji in code, content or docs. No commits.

---

## Part B — the build

### File map

| Path | Holds |
|---|---|
| `build/drill/sched.js` | Unchanged. Inlined into both pages. |
| `build/drill/shell.html` | Gains six placeholders; otherwise unchanged. |
| `build/drill/palette-c.css`, `palette-java.css` | The three token lines of each drill's palette. |
| `build/build_drill.py` | Gains `COURSES` and `--course c\|java` (default `c`, so the README command still builds the C drill). |
| `build/verify_drill.py` | Gains `--course`; page checks take the page, key and sentinel keys from the table; content checks dispatch to the C code (unchanged) or to `drill_java.py`. |
| `build/drill_java.py` | New. Java content checks: wrap, compile, run, repeat-run, proofs. |
| `build/drill-java/content.py` | `ROUNDS` for Java, same schema as the C drill's `content.py`. |
| `build/drill-java/learn/r01.html` … `r17.html` | From-zero lessons. |
| `build/drill-java/why/r01.html` … `r17.html` | One `<section data-id="rNN.slug">` per item. |
| `CSD213/` | Copied course files, git-ignored. |
| `java-drill.html` | The output. |

### Rounds

| Round | Title | Deck, `CSD213/Lecture slides/` | Question bank | Cards, estimate |
|---|---|---|---|---|
| r01 | Programs, the JDK and the JVM | `02_` (60 pp) | — | 12 |
| r02 | Types, operators and `Scanner` | `03_` (53 pp) | — | 18 |
| r03 | Selections | `04_` (55 pp) | — | 16 |
| r04 | Loops | `05_…Loops` (42 pp) | — | 16 |
| r05 | `Math`, `char` and `String` | `05_…Mathematical` (37 pp) | — | 18 |
| r06 | Methods | `06_…Methods` (44 pp) | — | 16 |
| r07 | Arrays | `06_…Arrays` (98 pp) | — | 20 |
| r08 | Two-dimensional arrays | `06_…MultiDArrays` (23 pp) | — | 12 |
| r09 | Objects and classes | `07_08_` (71 pp) | Classes, Objects, Constructors (40 Q) | 22 |
| r10 | Inheritance and polymorphism | `09_10_` (85 pp) | Abstraction … Polymorphism (50 Q) | 24 |
| r11 | Exceptions and text I/O | `011_12_` (84 pp) | Exception Handling (40 Q) | 22 |
| r12 | Abstract classes and interfaces | `013_` (75 pp) | Abstract Classes and Interfaces (50 Q) | 22 |
| r13 | Multithreading | `015_016_` (59 pp) | Multithreading (35 Q) | 18 |
| r14 | Inner classes and lambdas | `017_` (33 pp) | — | 14 |
| r15 | JavaFX basics | `018_019_` (67 pp) | JavaFX Basics (25 Q) | 14 |
| r16 | Event-driven programming | `020_` (59 pp) | Event-Driven Programming (25 Q) | 14 |
| r17 | `ArrayList` and the Collections Framework | course outline only; beyond the decks | — | 14 |

About **290 cards**, an estimate. The C drill planned 206 and shipped 281, so
expect the count to move. Mix per round: about half `out`, a quarter `mcq`
(including "does it compile?" with a compiler proof), a quarter `code`. r15–r16
lean to `mcq` and `code` (A3). The daily cap stays 25 cards.

### Item schema — what changes from the C drill

Fields are the C drill's (`PLAN-c-drill.md § B2`). Java adds one field and two
proof kinds, and drops the reuse fields:

| Field | Meaning |
|---|---|
| `unproven` | `True` on an item that imports `javafx` while no SDK is present. The page tags the card "not compiled here". |
| `proof.kind = "throws"` | The run exits 1 and stderr contains `Exception in thread "main" <class>`. Java's counterpart of the C drill's `ub` proof. |
| `proof.kind = "varies"` | 20 runs give at least 2 distinct outputs. Proves a race exists (A2). |
| `src`, `err` | Refused for Java: there are no proven traces or error transcripts to reuse. |

A fragment runs inside this prelude, stated once in r01's lesson:

```java
import java.util.*;

public class Main {
    public static void main(String[] args) throws Exception {
        // the fragment
    }
}
```

Code that declares its own `main` runs as written. It is saved as
`<Name>.java` when it has a `public class Name`, otherwise as `Main.java`, and
the class to run is the one `javap` shows declaring
`public static void main(java.lang.String[])`. Two such classes and no `main_class`
field is a build error.

### B1 · Course files

**Files:** create `CSD213/`; modify `.gitignore`.

- [ ] **Step 1** — copy from the unpacked zip: `Lecture slides/`, `Question Bank/`, `Mini_Banking_Management_System.pdf`, `Project_Statement.pdf`. Leave out `__MACOSX/`, `.DS_Store`, both student projects and `SportsLeagueManager.zip`. The zip in `~/Downloads` stays where it is.
- [ ] **Step 2** — add `CSD213/` to `CS/.gitignore` beside `CSD 101\ /`.
- [ ] **Step 3 — run.** `git -C CS status --short | grep CSD213` prints nothing; `ls CSD213/"Lecture slides" | wc -l` prints `17`.

### B2 · One engine, two courses — guarded by the C drill

**Files:** modify `build/drill/shell.html`, `build/build_drill.py`.

**Produces:** `COURSES: dict[str, dict]`; `assemble(course: str) -> dict`;
`main()` reading `--course`.

- [ ] **Step 1 — record the guard.** In a scratch copy of `CS/build` and `c-drill.html`: `python3 build/build_drill.py && cp c-drill.html before.html`.
- [ ] **Step 2 — placeholders in `shell.html`.** Line 6 `<title>C Drill</title>` → `<title>__LANG__ Drill</title>`. Lines 9 and 254: `C DRILL` → `__BANNER__`. Line 215: `<span>C</span>` → `<span>__LANG__</span>`. Lines 255 and 267: `studyTools.cdrill.v1` → `__KEY__`. Lines 721 and 730: `c-drill` → `__SLUG__` (both the file names and `app: "c-drill"`). Lines 19–21, the three token lines, → `__PALETTE__`.
- [ ] **Step 3 — the course table in `build_drill.py`.** Replace lines 36–38 and the `import content as C` line:

```python
# One engine, one table. Everything that differs between the drills is here;
# shell.html and sched.js are shared, so a fix to one drill fixes both.
COURSES = {
    "c": dict(dir=HERE / "drill", out=CS / "c-drill.html", lang="C", banner="C DRILL",
              key="studyTools.cdrill.v1", slug="c-drill",
              palette=(HERE / "drill" / "palette-c.css")),
    "java": dict(dir=HERE / "drill-java", out=CS / "java-drill.html", lang="Java", banner="JAVA DRILL",
                 key="studyTools.jdrill.v1", slug="java-drill",
                 palette=(HERE / "drill" / "palette-java.css")),
}
```

`palette-c.css` holds lines 19–21 of today's `shell.html` verbatim.
`palette-java.css` is the same three lines with `--bg: #edf3fa`,
`--accent: #a64027`, `--accent-soft: #f3ded4`, `--surface-2: #f7fafd` and
`--term-ink: #edf3fa`; every other token unchanged.

- [ ] **Step 4 — load content per course.** `content.py` is loaded with `importlib.util.spec_from_file_location(f"content_{course}", cfg["dir"] / "content.py")`, so the two `content` modules never shadow each other on `sys.path`. `assemble(course)` reads `cfg["dir"]` where it read `DRILL`. `tool_versions(course)` returns `{"gcc": …, "clang": …}` for C (unchanged) and `{"javac": <javac -version, without "javac ">}` for Java. In `authored`, the three `from` strings for Java read: `"Compiled at Java 8 level and run under OpenJDK {javac}: prints this"` (`out`), `"Model answer compiled at Java 8 level with -Werror and run against a test"` (`code`), `"The claim was checked by compiling and running it"` (`mcq` with proof). An item with `unproven` gets `"Not compiled here: no JavaFX SDK on the build machine"`. `src` or `err` in a Java item raises `BuildError`.
- [ ] **Step 5 — `main()`.** `--course` from `sys.argv`, default `c`. Substitute `__SCHED__`, `__DATA__`, `__LANG__`, `__BANNER__`, `__KEY__`, `__SLUG__`, `__PALETTE__`. Refuse to write if any `__[A-Z]+__` survives.
- [ ] **Step 6 — run the guard.** In the scratch copy: `python3 build/build_drill.py && cmp c-drill.html before.html` → no output. Then in `CS/`: `python3 build/verify_drill.py` → the same counts and `PASS` it printed before the change.

### B3 · Java content checks, test first

**Files:** create `build/drill_java.py`; modify `build/verify_drill.py` (`main`, `content`, `page`).

**Consumes:** `COURSES`, `assemble(course)` (B2).
**Produces:** `drill_java.check(data: dict, rounds: list) -> list[str]` (failure messages), `drill_java.REPEAT = 20`.

- [ ] **Step 1 — the runner.**

```python
"""
Java content proof for java-drill.html.

Every `out` answer, `code` model answer, `mcq` proof and lesson cell is
compiled at the Java 8 level and run. A pass means the page states exactly
what OpenJDK prints; it says nothing about whether a question is well chosen.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

JAVAC = ["javac", "--release", "8", "-Xlint:all", "-encoding", "UTF-8"]
# Twenty runs is a choice: a race that shows in under 1 run in 20 can pass (A2).
REPEAT = 20
THREADED = re.compile(r"\b(Thread|Runnable|Executor\w*|synchronized|parallel\w*)\b")
PUBLIC = re.compile(r"\bpublic\s+(?:final\s+|abstract\s+)*class\s+(\w+)")
PRELUDE = "import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) throws Exception {\n"


def program(code: str) -> str:
    """A fragment runs inside Main.main; code with its own main runs as written."""
    if re.search(r"\bstatic\s+void\s+main\s*\(", code):
        return code
    body = "\n".join("        " + ln if ln else "" for ln in code.rstrip().splitlines())
    return PRELUDE + body + "\n    }\n}\n"


def compile_run(code: str, *, stdin: str = "", werror: bool = True,
                main_class: str | None = None, runs: int = 1) -> tuple[int, list[str], str, int, str]:
    """Compile once, run `runs` times. Returns (javac exit, stdouts, javac stderr,
    last run's exit, last run's stderr). A javac failure returns no stdouts."""
    src = program(code)
    m = PUBLIC.search(src)
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / f"{m.group(1) if m else 'Main'}.java"
        f.write_text(src, encoding="utf-8")
        c = subprocess.run(JAVAC + (["-Werror"] if werror else []) + ["-d", d, str(f)],
                           capture_output=True, text=True, timeout=60)
        if c.returncode:
            return c.returncode, [], c.stderr, 0, ""
        cls = main_class or main_of(d)
        outs = []
        for _ in range(runs):
            r = subprocess.run(["java", "-cp", d, cls], input=stdin, capture_output=True,
                               text=True, timeout=30)
            outs.append(r.stdout)
        return 0, outs, c.stderr, r.returncode, r.stderr


def main_of(d: str) -> str:
    """The one compiled class that declares main, found with javap."""
    names = [p.stem for p in Path(d).glob("*.class") if "$" not in p.stem]
    hits = [n for n in names
            if "public static void main(java.lang.String[])" in
            subprocess.run(["javap", "-cp", d, n], capture_output=True, text=True).stdout]
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} classes declare main: {hits}; set main_class")
    return hits[0]
```

`check()` applies the C drill's rules (`PLAN-c-drill.md § B3`) through this
runner: `out` compares stdout after stripping trailing whitespace, with
`runs=REPEAT` when `THREADED` matches and every run equal; `code` substitutes
`{a}` into `test`, indented to the placeholder; `mcq` proofs `stdout`,
`error` (javac fails and stderr contains the text), `warns` (javac with
`werror=False` succeeds and stderr contains the text), `throws` and `varies`;
lesson cells by the C verifier's `PAIR` regex, with `// no-check` skipping a
cell and the skip count printed; every item whose code contains `javafx` must
have `unproven`, and is skipped and counted.

- [ ] **Step 2 — the failing check.** `build/drill-java/content.py` with r01 and three stub items, one per kind; one deliberately wrong:

```python
ROUNDS = [
    dict(id="r01", title="Programs, the JDK and the JVM", src="CSD213 deck 02", mins="25 + 10", items=[
        dict(id="r01.int-div", t="out", code='System.out.println(7 / 2 + " " + 7 % 2);', a="3 2 WRONG"),
        dict(id="r01.catch-order", t="mcq",
             q="Does this compile?", code='try { int x = 10 / 0; }\ncatch (Exception e) { }\ncatch (ArithmeticException e) { }',
             opts=["No: the second catch can never be reached", "Yes, and it prints nothing",
                   "Yes, but it throws at run time", "No: 10 / 0 is a compile error"], a=0,
             proof=dict(kind="error", text="exception ArithmeticException has already been caught")),
        dict(id="r01.sum-to", t="code", q="Print the sum of 1 to <code>n</code>.",
             a="int s = 0;\nfor (int i = 1; i <= n; i++) s += i;\nSystem.out.println(s);",
             test="int n = 10;\n{a}", expect="55"),
    ]),
]
```

Run: `python3 build/verify_drill.py --course java --content` → FAIL naming
`r01.int-div`, expected `3 2 WRONG`, printed `3 2`. (The `catch-order` message
is the one javac 17 printed in today's probe.)

- [ ] **Step 3** — fix the stub answer to `"3 2"`; the same command → PASS with counts: `out N/N, code N/N, proofs k of m mcq, lesson cells N ok, K skipped, unproven U`.
- [ ] **Step 4 — prove the repeat rule.** Add a temporary `out` item with the A2 race program and any answer. Expect FAIL: `r01.race: 20 runs gave N different outputs`. Remove it.

### B4 · Skeleton — the Java page runs end to end

**Files:** `build/drill-java/learn/r01.html`, `build/drill-java/why/r01.html`; modify `build/verify_drill.py` (`page`).

- [ ] **Step 1** — a stub lesson and three explanations, one per B3 stub item.
- [ ] **Step 2** — `page()` takes `course`: the page path, `KEY` and the sentinel keys come from the table. For Java the sentinels are `studyTools.cdrill.v1` and `studyTools.c.v1`; the stray-key check allows only keys starting `studyTools.jdrill.v1`. The C call keeps its current sentinels.
- [ ] **Step 3 — run.** `python3 build/build_drill.py --course java && python3 build/verify_drill.py --course java` → PASS: 0 console errors, 0 network requests, three cards in storage each due tomorrow, the C drill's key unchanged. Then `python3 build/build_drill.py && python3 build/verify_drill.py` → the C drill still passes.
- [ ] **Step 4 — look at it.** Screenshot at 1920 and 390 px. The heading reads "Java drill", the paper is `#edf3fa`. `grep -cE "gcc|clang|printf|cdrill|c-drill" java-drill.html` prints `0`.

### B5 · Rounds r01–r08, the language — one at a time

Per round, in order:

- [ ] Read the deck: `pdftotext -layout "CSD213/Lecture slides/<deck>.pdf" -` — for what it covers, its order and its examples. Write in my own words.
- [ ] Lesson from zero in the C drill's conventions: a `lesson-map`, an `<h3>` per idea, a code cell and an output cell for every claim about output, a `details.check` question after each idea, a `.warn` box where the deck says something `javac` disproves, quoted only after running it. A `.tip` box headed **Coming from C** where Java breaks a C rule, naming the `c-drill` round (decision 6).
- [ ] Items to the round's estimate, the C drill's mix.
- [ ] One explanation per item: **The idea**, **Step by step**, **Common wrong answer**.
- [ ] `python3 build/build_drill.py --course java && python3 build/verify_drill.py --course java --content` → PASS. Then the next round.

### B6 · Rounds r09–r14, the question-bank rounds

Same steps as B5, plus: read the round's question-bank file and list its traps
(`pdftotext -layout "CSD213/Question Bank/<file>.pdf" -`); write one item of my
own for each trap the deck teaches; end the lesson with a line naming the
question-bank file for a last pass. r13 uses `join`/`synchronized` programs for
`out` cards and `varies` proofs for races (A2).

### B7 · Rounds r15–r17

Same steps as B6. r15–r16 per A3 and decision 2. r17 (decision 1) has no deck and
no textbook on disk: it is written from the course outline and the Java 8 API,
and its lesson map says "beyond the decks".

### B8 · Launcher card, README, state

**Files:** `build/build_index.py`, `index.html`, `README.md`, `../../md/STATE-projects.md`.

- [ ] Add a `jdrill` entry beside `cdrill` at `build_index.py:55`, and the same per-slug handling at lines 314, 330, 444 and 450; rebuild; the only difference in `index.html` is the new card.
- [ ] README: "The three drills" becomes four; add the build and verify commands with `--course java`; a "things most drill apps get wrong" entry for A2 (threaded output) and A4 (`--release 8`); the storage key under *Data and privacy*; the last-run numbers.
- [ ] `STATE-projects.md`: the `academics/CS` rows name `java-drill`.

---

## Gate 2 checklist

- [ ] `c-drill.html` rebuilt after B2 is byte-identical to its rebuild before B2
- [ ] `verify_drill.py` passes for both courses, `--content` and `--page`
- [ ] Every `out` answer printed by OpenJDK 17 at `--release 8`; every threaded one identical over 20 runs
- [ ] Every `javafx` item flagged `unproven` and tagged on its card (or compiled, if decision 2 adds the SDK)
- [ ] 0 console errors, 0 network requests, fresh and seeded profiles
- [ ] `studyTools.cdrill.v1` unchanged after a full Java run
- [ ] 1920 / 1440 / 390 widths; light theme only, by decision 4
- [ ] Empty state, one card, and the full set with a 60-day simulated history
- [ ] Backup / restore round-trip; CSV parses
- [ ] No `alert()` / `confirm()`; no institution or lecturer name; no student-project code

---

## Out of scope

- **Mock papers.** There is no CSD213 paper in the zip to model one on (A5). Add them when a paper exists.
- **Compiling your own code in the page.** A `file://` page has no compiler. Code cards are self-marked and say so.
- **A Java `cuolingo`, `bridge` or reference sheet.** One drill first; a phrasebook can follow if you want one.
- **A four-week study schedule for CSD213.** `PLAN-csd101-vacation.md` is the C one; ask if you want a Java one.
- **Running JavaFX windows in tests.** Even with the SDK, no headless display is set up; only compilation is proven.
- **Packages, JDBC and file NIO.** The outline lists packages; no deck teaches them. Add a round when one does.
- **A dark theme.** The cream family is light by your choice (`memory.md`).
- **Moving the C drill's content to `build/drill-c/`.** The path would read better; it is a move, and it buys nothing the course table does not.
