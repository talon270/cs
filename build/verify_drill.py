"""
VERIFY · DRILLS
Proves what c-drill.html, java-drill.html and linux-drill.html claim, by running them.

  --content   every `out` answer compiled and run under gcc and clang, and
              again under gcc's address and undefined-behaviour sanitizers;
              every `code` model answer run against its test; every mcq
              proof; every IN/OUT pair in the lessons; the 13 error
              transcripts; every machine plate's proof run again and the
              plate it draws compared with the one the build places, each
              lever function under node against its C table on every input;
              and that the page holds what the build would write now
  --page      the built page in Chromium: real clicks and keys, a fake clock
              moved across days and across the 04:00 boundary, seeded and
              corrupt storage, backup, restore, reset and undo, CSV, layout
              at three widths, the dialog's contrast, zero network requests;
              every plate control clicked and every state compared with its
              spec at four widths, with the overlap check, the 10 px text
              floor, control sizes, keyboard levers and reduced motion;
              code checks in Chrome: every model answer and wrong answer
              graded in the page, a review through the real controls, an
              endless loop stopped, the fallback when no worker starts
  --cc        the xcc check alone: every checkable code card's model answer
              and its wrong answers by rule through the page's compiler
              under node (cc.test.js), then section 16 of --page
  (neither)   both
  --course    c (default), java or linux; Java content is proven by
              drill_java.py, Linux content in a sandbox by drill_linux.py
  --round=rNN with --course linux --content: that one round's file alone, no
              page needed, so a lane can check its round before the round
              before it ships (PLAN-linux-drill.md A9)

A pass means: every answer the page will accept is what the program printed
on this machine, and the page behaved as specified in a real browser. It does
not mean an explanation is well written.

    python3 build/verify_drill.py [--course c|java|linux] [--content | --page] [--plates=rNN | --theme | --cc | --round=rNN]
"""

from __future__ import annotations

import concurrent.futures as cf
import contextlib
import csv
import html
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CS = HERE.parent
sys.path.insert(0, str(HERE))

import build_drill as B  # noqa: E402

FLAGS = ["-std=c11", "-Wall", "-Wextra"]
SAN = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-g"]
# A sanitizer failure exits with this status, so a program's own deliberate
# EXIT_FAILURE is not mistaken for one.
SAN_EXIT = 86
SAN_ENV = {"ASAN_OPTIONS": f"detect_leaks=1:allocator_may_return_null=1:exitcode={SAN_EXIT}",
           "UBSAN_OPTIONS": f"halt_on_error=1:exitcode={SAN_EXIT}"}
PRELUDE = ("#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
           "#include <limits.h>\n#include <stdbool.h>\n")
BODY = r"((?:(?!</code>).)*)"   # one cell's text: never runs on into the next cell
PAIR = re.compile(rf'<pre class="code"><code>{BODY}</code></pre>\s*<pre class="out"><code>{BODY}</code></pre>', re.S)
LONE = re.compile(rf'<pre class="code"><code>{BODY}</code></pre>(?!\s*<pre class="out">)', re.S)

fails: list[str] = []


def fail(msg: str) -> None:
    fails.append(msg)
    print("FAIL " + msg)


def norm(s: str) -> str:
    """The page's own comparison: trailing spaces per line and trailing blank
    lines do not count; everything else does."""
    return "\n".join(l.rstrip() for l in s.replace("\r", "").split("\n")).rstrip("\n")


def program(code: str) -> str:
    """A fragment runs inside the prelude; a whole program runs as written."""
    if re.search(r"\bint\s+main\s*\(", code):
        return code if code.endswith("\n") else code + "\n"
    return PRELUDE + "int main(void) {\n" + textwrap.indent(code.rstrip(), "    ") + "\n    return 0;\n}\n"


def build_run(cc: str, src: str, *, stdin: str = "", werror: bool = True,
              sanitize: bool = False, run: bool = True, args: list[str] | None = None,
              files: dict[str, str] | None = None, seen: dict | None = None) -> tuple[int, str, str, int]:
    """Compile and run once. Returns (compile status, compiler stderr, stdout, run status).
    files are written into the run's folder before it starts: a file the
    program opens. seen, when given, gets the run's own stderr ("err") and
    every file in its folder after it ends ("files", name to text, a byte
    that is not UTF-8 as \\xNN), the program and its source left out (r14)."""
    with tempfile.TemporaryDirectory() as tmp:
        c, exe = Path(tmp) / "p.c", Path(tmp) / "p"
        c.write_text(src)
        for name, text in (files or {}).items():
            (Path(tmp) / name).write_text(text, encoding="utf-8")
        cmd = [cc, *FLAGS, *(["-Werror"] if werror else []), *(SAN if sanitize else []), str(c), "-o", str(exe), "-lm"]
        b = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if b.returncode or not run:
            return b.returncode, b.stderr, "", -1
        # allocator_may_return_null: a failed malloc returns NULL, as the real
        # library's does, instead of ASan aborting the run.
        env = dict(os.environ, **SAN_ENV)
        try:
            r = subprocess.run([str(exe), *(args or [])], input=stdin, capture_output=True, text=True, timeout=10, cwd=tmp, env=env)
        except subprocess.TimeoutExpired:
            return 0, b.stderr, "<timeout>", -9
        if seen is not None:
            seen["err"] = r.stderr
            seen["files"] = {f.name: f.read_bytes().decode("utf-8", errors="backslashreplace")
                             for f in sorted(Path(tmp).iterdir()) if f.name not in ("p.c", "p")}
        return 0, b.stderr, r.stdout, r.returncode


def stdin_marker(code: str) -> str:
    m = re.search(r"^\s*// input: (.*)$", code, re.M)
    return (m.group(1).replace(" ⏎ ", "\n") + "\n") if m else ""


def args_marker(code: str) -> list[str] | None:
    """`// args: a b c` on a lesson cell: the command-line arguments it ran with."""
    m = re.search(r"^\s*// args: (.*)$", code, re.M)
    return m.group(1).split() if m else None


def rejects_marker(code: str) -> bool:
    """`// clang rejects` on a lesson cell: gcc prints the output, clang 23 refuses to build it."""
    return bool(re.search(r"^\s*// clang rejects", code, re.M))


def warn_marker(code: str) -> str | None:
    """A lesson cell whose warning is the lesson says so on its first line,
    `// warns: -Wflag`, and is built without -Werror."""
    m = re.search(r"^\s*// warns: (.*)$", code, re.M)
    return m.group(1).strip() if m else None


def check_output(label: str, code: str, want: str, stdin: str, warn: str | None,
                 clang_rejects: bool = False, args: list[str] | None = None) -> str | None:
    """gcc and clang must both print `want`; gcc must also print it with the
    sanitizers on, so an answer that leans on undefined behaviour fails.
    With clang_rejects, the claim is instead that gcc prints `want` and clang
    refuses to compile it at all — and that is checked, not assumed."""
    src = program(code)
    errs = ""
    if clang_rejects:
        st, err, _, _ = build_run("clang", src, werror=False, run=False)
        if st == 0:
            return f"{label}: said clang rejects this, but clang compiled it"
        errs += err
    runs = (("gcc", False), ("gcc", True)) if clang_rejects else (("gcc", False), ("clang", False), ("gcc", True))
    for cc, san in runs:
        st, err, out, rc = build_run(cc, src, stdin=stdin, werror=warn is None, sanitize=san, args=args)
        errs += err
        tag = f"{cc}{' +sanitizers' if san else ''}"
        if st:
            return f"{label}: {tag} did not compile:\n{err.strip()[:600]}"
        if san and rc == SAN_EXIT:
            return f"{label}: {tag} reports a runtime error"
        if norm(out) != norm(want):
            return f"{label}: {tag} printed\n{out!r}\n  the page says\n{want!r}"
    if warn and not any(f in errs for f in (w.strip() for w in warn.split(","))):
        return f"{label}: expected a warning under {warn}; neither compiler gave one"
    return None


def check_code(label: str, item: dict) -> str | None:
    # Indent the model answer to the placeholder's column, so a multi-line
    # answer does not trip -Wmisleading-indentation inside the harness.
    src = re.sub(r"^([ \t]*)\{a\}", lambda m: textwrap.indent(item["a"], m.group(1)), item["test"], flags=re.M)
    for cc, san in (("gcc", True), ("clang", False)):
        st, err, out, rc = build_run(cc, src, stdin=item.get("stdin", ""), sanitize=san, args=item.get("args"))
        if st:
            return f"{label}: model answer does not compile under {cc} -Werror:\n{err.strip()[:600]}"
        if rc != 0:
            return f"{label}: model answer exits {rc} under {cc}{' +sanitizers' if san else ''}"
        if norm(out) != norm(item["expect"]):
            return f"{label}: {cc} printed {out!r}, expected {item['expect']!r}"
    return None


def sanitizer_report(src: str, stdin: str = "", only: str | None = None) -> str:
    """Build with gcc and both sanitizers, run, and return what the run wrote to stderr.
    only names one sanitizer instead, "address" as the error cards build: with
    both, UBSan's index check stops an out-of-bounds write before ASan sees it."""
    san = [f"-fsanitize={only}", *SAN[1:]] if only else SAN
    with tempfile.TemporaryDirectory() as tmp:
        c, exe = Path(tmp) / "p.c", Path(tmp) / "p"
        c.write_text(src)
        b = subprocess.run(["gcc", *FLAGS, *san, str(c), "-o", str(exe), "-lm"], capture_output=True, text=True, timeout=60)
        if b.returncode:
            return "<did not compile> " + b.stderr
        try:
            r = subprocess.run([str(exe)], input=stdin, capture_output=True, text=True, timeout=20, cwd=tmp)
        except subprocess.TimeoutExpired:
            return "<timeout>"
        return r.stderr


def check_proof(label: str, proof: dict) -> str | None:
    src = program(proof["code"])
    if "ub" in proof:
        # A claim that a program fails at run time is proven by the sanitizer
        # naming the failure, not by the program merely misbehaving.
        report = sanitizer_report(src, proof.get("stdin", ""))
        if proof["ub"] not in report:
            return f"{label}: expected the sanitizers to report {proof['ub']!r}; got {report.strip()[:300]!r}"
        return None
    if "warns" in proof:
        # Undefined behaviour has no output to check. What can be proven is
        # that the compiler flags the line, under both gcc and clang.
        for cc in ("gcc", "clang"):
            st, err, _, _ = build_run(cc, src, werror=False, run=False)
            if st:
                return f"{label}: proof does not compile under {cc}:\n{err.strip()[:400]}"
            if not any(f.strip() in err for f in proof["warns"].split(",")):
                return f"{label}: {cc} gave no warning under {proof['warns']}:\n{err.strip()[:300]}"
        return None
    if "error" in proof:
        st, err, _, _ = build_run("gcc", src, werror=False, run=False)
        if st == 0:
            return f"{label}: proof was meant to fail to compile, and compiled"
        if proof["error"] not in err:
            return f"{label}: gcc failed, but without {proof['error']!r}:\n{err.strip()[:400]}"
        return None
    return check_output(label + " (proof)", proof["code"], proof["stdout"], proof.get("stdin", ""), proof.get("warn"),
                        proof.get("clang_rejects", False), proof.get("args"))


def lesson_text(course: str) -> list[tuple[str, str]]:
    return [(p.stem, p.read_text(encoding="utf-8"))
            for p in sorted((B.COURSES[course]["dir"] / "learn").glob("r*.html"))]


def stale(course: str, data: dict) -> None:
    """The page must hold exactly what the build would write now."""
    page = B.COURSES[course]["out"]
    if page.exists():
        m = re.search(r'<script type="application/json" id="data">(.*?)</script>', page.read_text(encoding="utf-8"), re.S)
        if not m or m.group(1) != B.page_json(data):
            fail(f"{page.name} is stale: run python3 build/build_drill.py --course {course}")
    else:
        fail(f"{page.name} does not exist: run python3 build/build_drill.py --course {course}")


def content_java() -> None:
    import drill_java as J
    try:
        data = B.assemble("java")
    except B.BuildError as e:
        fail(f"build refuses the content: {e}")
        return
    cells, lone = [], 0
    for stem, text in lesson_text("java"):
        lone += len(LONE.findall(text))
        for n, (code, out) in enumerate(PAIR.findall(text), 1):
            code, out = html.unescape(code), html.unescape(out)
            cells.append(None if "// no-check" in code else
                         (f"{stem} cell {n}", code, out, stdin_marker(code), warn_marker(code)))
    msgs, summary = J.check(data, B.content("java").ROUNDS, cells)
    for m in sorted(msgs):
        fail(m)
    stale("java", data)
    print(summary + f"; {lone} lesson code blocks shown without an output (not run)")


# The dark palette's pairs that matter, with their floors: 4.5 for text, 3 for a frame or a
# part, 2.5 for the dialog against its dimmed page. Checked from the token file, so a token
# edit that breaks one fails before a browser starts (PLAN-c-drill-dark.md B3 step 4).
DARK_PAIRS = [
    ("text on page", "ink", "bg", 4.5), ("text on panel", "ink", "surface", 4.5),
    ("labels on panel", "muted", "surface", 4.5), ("labels on code cell", "muted", "surface-2", 4.5),
    ("text on the action", "accent-ink", "accent", 4.5), ("action as text on panel", "accent", "surface", 4.5),
    ("text on a warning", "ink", "accent-soft", 4.5), ("output text", "term-ink", "term", 4.5),
    ("frame on page", "line", "bg", 3), ("frame on panel", "line", "surface", 3), ("shadow on page", "shadow", "bg", 3),
    ("plate text on wood", "ink", "wood", 4.5), ("plate labels on wood", "muted", "wood", 4.5),
    ("plate text on stone", "ink", "stone", 4.5), ("red signal on plate floor", "rs-on", "surface", 3),
    ("error text on panel", "rs-on", "surface", 4.5), ("lit lamp on plate floor", "lamp-on", "surface", 3),
    ("sign text on its board", "sign-ink", "sign", 4.5), ("sign format text on its board", "lamp-on", "sign", 4.5),
]


def palette_pairs(path: Path, pairs: list | None = None) -> None:
    pairs = DARK_PAIRS if pairs is None else pairs
    tok = dict(re.findall(r"--([a-z0-9-]+): (#[0-9a-f]{6})", path.read_text(encoding="utf-8")))
    def lum(h: str) -> float:
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    low = []
    for what, a, b, floor in pairs:
        if a not in tok or b not in tok:
            fail(f"{path.name}: --{a} or --{b} missing")
            continue
        hi, lo = sorted((lum(tok[a]), lum(tok[b])), reverse=True)
        k = (hi + 0.05) / (lo + 0.05)
        low.append((k / floor, what, k))
        if k < floor:
            fail(f"{path.name}: {what} is {k:.2f}:1, under {floor}:1")
    _, what, k = min(low)
    print(f"dark palette: {len(pairs)} pairs at their floors; nearest is {what}, {k:.2f}:1")


# A course with no plates has no plate tokens: its dark palette is held to the page's pairs only.
PAGE_PAIRS = [p for p in DARK_PAIRS if not p[0].startswith(("plate", "red signal", "error text", "lit lamp", "sign"))]


def content_linux(rid: str | None = None) -> None:
    """Every Linux item and lesson cell run in the sandbox, twice
    (PLAN-linux-drill.md B2). With rid, that one round's file alone."""
    import drill_linux as L
    if rid:
        msgs, summary = L.check_round(rid)
        for m in sorted(msgs):
            fail(m)
        print(summary)
        return
    palette_pairs(B.COURSES["linux"]["palette_dark"], PAGE_PAIRS)
    try:
        data = B.assemble("linux")
    except B.BuildError as e:
        fail(f"build refuses the content: {e}")
        return
    mod = B.content("linux")
    msgs, summary = L.check(data, mod.ROUNDS, mod.FIXTURES)
    for m in sorted(msgs):
        fail(m)
    stale("linux", data)
    if mod.HELD:
        print(f"held back, a round before them is missing: {', '.join(mod.HELD)}")
    print(summary)


def teach_rule(course: str) -> None:
    """Every ready lesson explains what it uses (PLAN-teach-everything.md, B2)."""
    import check_teach as T
    probs = T.check_course(course)
    for p in probs:
        fail(p)
    print(T.summary(course, probs))


def content_ds() -> None:
    """Every DS answer run under gcc and clang, and the copy check (PLAN-ds-drill.md B3)."""
    import drill_ds as D
    msgs, summary = D.check_all()
    for m in sorted(msgs):
        fail(m)
    print(summary)
    teach_rule("ds")


# ---- mock papers (PLAN-c-drill-exam.md B3) ------------------------------------
# B1's mutants, a fixed rule with no judgement: the first comparison flipped, or
# the first + or - swapped, outside string and char literals.
OPS = re.compile(r"<<=|>>=|<<|>>|->|\+\+|--|\+=|-=|<=|>=|==|!=|<|>|\+|-")
FLIP = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "=="}
SWAP = {"+": "-", "-": "+"}


def mutant(text: str, table: dict) -> str | None:
    off = 0
    for line in text.split("\n"):
        if not line.lstrip().startswith("#"):
            bare = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', lambda m: " " * len(m.group(0)), line)
            for m in OPS.finditer(bare):
                if m.group(0) in table:
                    i = off + m.start()
                    return text[:i] + table[m.group(0)] + text[i + len(m.group(0)):]
        off += len(line) + 1
    return None


def check_blank(label: str, part: dict) -> str | None:
    """A blank box's test proves its key: the model and every accepted form
    print `expect` under gcc with the sanitizers and under clang; every wrong
    answer, and a flip or swap of the model that `alt` does not list, does not.
    A test that cannot tell any wrong answer from the right one proves nothing."""
    def passes(ans: str) -> tuple[bool, str]:
        src = part["test"].replace("{a}", ans)
        for cc, san in (("gcc", True), ("clang", False)):
            st, err, out, rc = build_run(cc, src, sanitize=san)
            if st or rc or norm(out) != norm(part["expect"]):
                return False, f"{cc}: " + (f"did not compile: {err.strip()[:300]}" if st else f"exit {rc}, printed {out!r}")
        return True, ""
    accepted = [part["a"], *part.get("alt", [])]
    for ans in accepted:
        ok, why = passes(ans)
        if not ok:
            return f"{label}: the accepted answer {ans!r} fails its test, {why}"
    squash = lambda t: re.sub(r"\s+", "", t)
    keys = {squash(a) for a in accepted}
    tried = [a for a in [*part.get("wrong", []), mutant(part["a"], FLIP), mutant(part["a"], SWAP)] if a and squash(a) not in keys]
    if not tried:
        return f"{label}: no wrong answer to test against; add one to wrong"
    for ans in tried:
        if passes(ans)[0]:
            return f"{label}: {ans!r} also prints {part['expect']!r}; list it in alt if it is right, else make the test tell them apart"
    return None


QUOTES = str.maketrans({"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2217": "*", "\u2013": "-", "\u2212": "-"})


def code_runs(text: str) -> set:
    """Every 3 consecutive lines, spaces removed; a line under 9 characters
    (a brace, return 0;) is skipped, since every program shares those."""
    lines = [n for n in (re.sub(r"\s+", "", l) for l in text.translate(QUOTES).split("\n")) if len(n) >= 9]
    return {tuple(lines[i:i + 3]) for i in range(len(lines) - 2)}


def mock_overlap(papers: list, raw: dict, items: dict) -> None:
    """A4: no mock program shares 3 consecutive lines with any paper on disk,
    or with any card. The papers are course material that never leaves this
    machine, so a mock built from one would publish it."""
    seen: dict = {}
    for iid, it in raw.items():
        for k in ("code", "test", *(("a",) if items[iid]["t"] == "code" else ())):
            if isinstance(it.get(k), str):
                for run in code_runs(it[k]):
                    seen.setdefault(run, f"card {iid}")
    folder = B.CS / "CSD 101 "
    pdfs = sorted(folder.rglob("*.pdf")) if folder.is_dir() else []
    if not pdfs:
        print(f"mocks: NOTICE no papers at {folder}; the overlap check covers the cards only")
    for pdf in pdfs:
        r = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True)
        for run in code_runs(r.stdout):
            seen.setdefault(run, pdf.name)
    shared = 0
    for p in papers:
        for q in p["questions"]:
            text = "\n".join([q["code"], *(x["a"] for x in q["parts"] if x["t"] == "code")])
            for run in code_runs(text) & set(seen):
                shared += 1
                fail(f"mocks: {q['id']} shares 3 lines with {seen[run]}: {' / '.join(run)}")
    print(f"mocks: overlap, {shared} runs of 3 lines shared with {len(pdfs)} papers or {len(raw)} cards")


def mock_refusals(index: dict, items: dict) -> None:
    """The build refuses a paper a sitting could not store or mark (B3): one
    fault each, on a copy of the real papers, so the why file still matches."""
    import copy
    import types
    real, load = B.content("c", "mocks").MOCKS, B.content
    cases = {"a question id outside mN.slug": lambda m: m[0]["questions"][0].update(id="m1.Bad id"),
             "two questions with one id": lambda m: m[0]["questions"].append(copy.deepcopy(m[0]["questions"][0])),
             "a see that names no idea": lambda m: m[0]["questions"][0].update(see="r03.nothing"),
             "a see outside the paper's rounds": lambda m: m[0]["questions"][0].update(see="r08.swap"),
             "parts that do not add up to the paper's marks": lambda m: m[0]["questions"][0]["parts"][0].update(marks=2),
             "a question with no explanation": lambda m: m[0]["questions"][0].update(id="m1.unexplained"),
             "a blank with no test": lambda m: next(x for q in m[0]["questions"] for x in q["parts"] if x["t"] == "blank").pop("test"),
             "a code box with no marking points": lambda m: next(x for p in m for q in p["questions"] for x in q["parts"] if x["t"] == "code").pop("points")}
    try:
        for what, hurt in cases.items():
            broken = copy.deepcopy(real)
            hurt(broken)
            B.content = lambda course, name="content", m=broken: types.SimpleNamespace(MOCKS=m) if name == "mocks" else load(course, name)
            try:
                B.mocks("c", index, items)
                fail(f"mocks: the build accepts {what}")
            except B.BuildError:
                pass
    finally:
        B.content = load
    print(f"mocks: the build refuses all {len(cases)} broken papers")


def idea_refusals(index: dict) -> None:
    """The build refuses a lesson whose ideas cannot all be linked to (PLAN-c-drill-exam.md B2):
    seven broken lessons, each one fault away from a good one."""
    fig = '<figure class="plate" data-plate="r03.{}" data-kind="static"></figure>'
    lesson = lambda items, *ideas: ('<div class="lesson-map"><ol>' + "".join(f"<li>{t}</li>" for t in items)
                                    + "</ol></div>" + "".join(ideas))
    a, b = f"<h3>1. A</h3>{fig.format('a')}", '<h3 data-id="r03.b">2. B</h3>'
    got: dict = {}
    B.ideas(lesson(["A", "B"], a, b), "r03", got)
    if sorted(got) != ["r03.a", "r03.b"]:
        fail(f"ideas: a good lesson indexed {sorted(got)}")
    bad = {"an idea with no plate and no data-id": lesson(["A", "B"], a, "<h3>2. B</h3>"),
           "two ideas at one address": lesson(["A", "B"], a, '<h3 data-id="r03.a">2. B</h3>'),
           "a map that lists one idea of two": lesson(["A"], a, b),
           "a map item worded unlike its heading": lesson(["A", "Bee"], a, b),
           "a data-id on an idea that a plate names": lesson(["A", "B"], f'<h3 data-id="r03.z">1. A</h3>{fig.format("a")}', b),
           "a heading numbered out of order": lesson(["A", "B"], a, '<h3 data-id="r03.b">3. B</h3>'),
           "an address in another round": lesson(["A", "B"], a, '<h3 data-id="r04.b">2. B</h3>')}
    for what, notes in bad.items():
        try:
            B.ideas(notes, "r03", {})
            fail(f"ideas: the build accepts {what}")
        except B.BuildError:
            pass
    print(f"ideas: {len(index)} addresses; the build refuses all {len(bad)} broken lessons")


def see_refusals(raw: dict, index: dict) -> None:
    """The build refuses a card it cannot link to its idea (PLAN-c-drill-exam.md B4):
    four faults, each on a copy of the real cards."""
    import copy
    links = B.see_links(raw, index)
    early = sum(1 for i, s in links.items() if index[s]["round"] < B.MOVED.get(i, i[:3]))
    card = next(i for i in raw if i.startswith("r03."))
    cases = {"a card with no see": lambda r: r[card].pop("see"),
             "a see that names no idea": lambda r: r[card].update(see="r03.nothing"),
             "a see in a later round than its card": lambda r: r[card].update(see="r08.swap")}
    for what, hurt in cases.items():
        broken = copy.deepcopy(raw)
        hurt(broken)
        try:
            B.see_links(broken, index)
            fail(f"see: the build accepts {what}")
        except B.BuildError:
            pass
    try:
        B.see_links(raw, None)
        fail("see: the build accepts a see in a course with no ideas")
    except B.BuildError:
        pass
    print(f"see: {len(links)} cards name an idea, {early} of them in an earlier round; "
          f"the build refuses all {len(cases) + 1} broken links")


# ---- code checks under xcc (PLAN-c-drill-exam.md B5) ---------------------------
# A wrong answer by B1's rule that still prints `expect` under xcc, and why the test
# is not made to catch it. "same": an equivalent answer, proved by gcc with the
# sanitizers and by clang printing `expect` too. "blind": a wrong answer no output
# can show; its card is in build_drill.CC_BLIND, so the page says so beside a match.
# Every entry must still print `expect`, so the list cannot go stale.
CC_SURVIVORS = {
    "r04.max3~flip": "same",               # a > b instead of a >= b: a tie goes to b, which is equal
    "r06.reverse~flip": "same",            # i <= j swaps the middle element with itself
    "r08.reverse-ptr~flip": "same",        # lo <= hi, as above
    "r09.bubble-sort~flip": "same",        # one more pass, whose inner loop runs 0 times
    "r09.bubble-sort~swap": "same",        # two more passes; the first finds no swap and breaks
    "r09.selection-sort~flip": "same",     # a last pass that swaps a[n-1] with itself
    "r12.sort-marks~flip": "same",         # one more pass, whose inner loop runs 0 times
    "r12.sort-marks~swap": "same",         # two more passes, whose inner loops run 0 times
    "r09.selection-sort~swap": "blind",    # reads a[n] and writes it back unchanged
    "r14.args-max~flip": "blind",          # argc <= 2 refuses one number; the test passes four
    "m2.isort#0~0": "blind",               # a[j] > key && j >= 0 reads a[-1], then stops as the key's order does
}
# The DS drill's own: its ids are not the C drill's, and the C run must not see them. Each is
# a wrong answer by B1's rule that prints `expect`; --course ds --cc proves each one as the
# C list is proved, and a "blind" one is named in build_drill.CC_BLIND_DS.
CC_SURVIVORS_DS = {
    "r01.pair-sum~flip": "same",           # row <= n: the inner loop starts at n + 1 and runs 0 times
    "r05.eval~swap": "same",               # the stack starts two slots up; box[16] has room, the pops mirror the pushes
    "r09.code-kruskal~swap": "same",       # taken < VERTS + 1: once the tree is full every later edge joins two equal labels
    "r10.code-select-count~flip": "same",  # a last pass that swaps a[n-1] with itself
    "r10.code-select-count~swap": "same",  # a pass at step n whose inner loop runs 0 times
    "r11.code-median~flip": "same",        # va <= vb picks the middle of a tie; the tied values are equal
    "r12.code-put-lin~flip": "same",       # one more probe lands on the first slot again, which was tried
    "r12.code-find-lin~flip": "same",      # as above
    "r09.code-kruskal~flip": "blind",      # at <= VERTS writes team[VERTS], one past the array
}
CC_ALL = {**CC_SURVIVORS, **CC_SURVIVORS_DS}
# Programs the guard and the clock must stop, whatever the card: xcc's patched
# malloc (drill/cc/SOURCE.md) and the 3 s limit.
CC_PROBES = {
    "probe.heap-overrun": ("#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
                           "int main(void) {\n    char *d = malloc(5);\n    strcpy(d, \"hello\");\n"
                           "    printf(\"%s\\n\", d);\n    free(d);\n    return 0;\n}\n", "hello"),
    "probe.double-free": ("#include <stdlib.h>\n#include <stdio.h>\n"
                          "int main(void) {\n    int *p = malloc(8);\n    free(p);\n    free(p);\n"
                          "    puts(\"done\");\n    return 0;\n}\n", "done"),
    "probe.endless": ("int main(void) {\n    while (1)\n        ;\n}\n", ""),
}


def cc_cases(data: dict, raw: dict) -> list[dict]:
    """Every program the in-page check must grade, with the verdict it must give:
    each checkable card's model answer (match), each card the page leaves
    self-marked (miss: xcc cannot print it), each mutant (miss, unless listed in
    CC_SURVIVORS), and the probes (miss). The page's sweep (section 16) and
    cc.test.js run the same list."""
    cases = []
    for iid, it in data["items"].items():
        if it["t"] != "code":
            continue
        r = raw[iid]
        base = {"stdin": r.get("stdin", ""), "args": r.get("args") or [], "expect": r["expect"]}
        splice = lambda a: re.sub(r"^([ \t]*)\{a\}", lambda m: textwrap.indent(a, m.group(1)), r["test"], flags=re.M)
        cases.append({"id": iid, "answer": r["a"], "src": splice(r["a"]), "want": "miss" if "ccSelf" in it else "match", **base})
        if "ccSelf" in it:
            continue
        for tag, table in (("flip", FLIP), ("swap", SWAP)):
            m = mutant(r["a"], table)
            if m is not None:
                k = f"{iid}~{tag}"
                cases.append({"id": k, "answer": m, "src": splice(m), "want": "match" if k in CC_ALL else "miss", **base})
    # A paper's blanks and programs (B6): each accepted form must match, each wrong answer
    # and mutant must miss, as gcc and clang already showed (check_blank). These carry their
    # test, since a part is not a card.
    for p in B.content("c", "mocks").MOCKS:
        for q in p["questions"]:
            for n, part in enumerate(q["parts"]):
                if part["t"] == "out":
                    continue
                k = f"{q['id']}#{n}"
                base = {"stdin": "", "args": [], "expect": part["expect"], "test": part["test"]}
                splice = lambda a: re.sub(r"^([ \t]*)\{a\}|\{a\}", lambda m: a if m.group(1) is None else textwrap.indent(a, m.group(1)),
                                          part["test"], flags=re.M)
                squash = lambda t: re.sub(r"\s+", "", t)
                accepted = [part["a"], *part.get("alt", [])]
                for i, a in enumerate(accepted):
                    cases.append({"id": f"{k}={i}", "answer": a, "src": splice(a), "want": "match", **base})
                wrong = [*part.get("wrong", []), mutant(part["a"], FLIP), mutant(part["a"], SWAP)]
                for i, a in enumerate(w for w in wrong if w and squash(w) not in {squash(x) for x in accepted}):
                    kk = f"{k}~{i}"
                    cases.append({"id": kk, "answer": a, "src": splice(a), "want": "match" if kk in CC_ALL else "miss", **base})
    for k, (src, expect) in CC_PROBES.items():
        cases.append({"id": k, "answer": None, "src": src, "want": "miss", "stdin": "", "args": [], "expect": expect})
    return cases


def cc_content() -> None:
    """The compiler the page embeds grades every case as it should (cc.test.js under
    node, through the page's own worker and WASI shim), and every survivor is what
    CC_SURVIVORS says it is, proved by gcc and clang."""
    data = B.assemble("c")
    raw = {i["id"]: i for r in B.content("c").ROUNDS for i in r["items"]}
    cases = cc_cases(data, raw)
    if any(k not in {c["id"] for c in cases} for k in CC_SURVIVORS):
        fail(f"cc: CC_SURVIVORS names a program that is not a case: {sorted(set(CC_SURVIVORS) - {c['id'] for c in cases})}")
    for k, kind in CC_SURVIVORS.items():
        c = next((c for c in cases if c["id"] == k), None)
        if c is None:
            continue
        if kind == "blind":
            if "#" in k:
                qid, n = k.split("~")[0].split("#")
                if not next(x for p in B.content("c", "mocks").MOCKS for q in p["questions"] if q["id"] == qid for x in q["parts"][int(n):int(n) + 1]).get("blind"):
                    fail(f"cc: {k} is blind, but its box has no blind note, so the page does not say so")
                continue
            if k.split("~")[0] not in B.CC_BLIND:
                fail(f"cc: {k} is blind, but its card is not in build_drill.CC_BLIND, so the page does not say so")
            continue
        for cc, san in (("gcc", True), ("clang", False)):
            st, err, out, rc = build_run(cc, c["src"], stdin=c["stdin"], sanitize=san, args=c["args"])
            if st or rc or norm(out) != norm(c["expect"]):
                fail(f"cc: {k} is listed as an equivalent answer, but {cc}{' +sanitizers' if san else ''} "
                     + (f"does not compile it: {err.strip()[:200]}" if st else f"exits {rc}, printing {out!r}"))
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cases, f)
    try:
        r = subprocess.run(["node", str(HERE / "drill" / "cc.test.js"), f.name], capture_output=True, text=True, timeout=600)
    finally:
        os.unlink(f.name)
    for line in r.stdout.splitlines():
        if line.startswith("FAIL"):
            fail("cc.test.js: " + line)
    if r.returncode and "FAIL" not in r.stdout:
        fail(f"cc.test.js exited {r.returncode}: {r.stderr.strip()[:400]}")
    last = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
    same = sum(1 for v in CC_SURVIVORS.values() if v == "same")
    print(f"{last}\ncc: {len(CC_SURVIVORS)} wrong answers by rule print expect: {same} equivalent, proved by gcc and clang; "
          f"{len(CC_SURVIVORS) - same} that no output can show, named on their cards")


def content() -> None:
    palette_pairs(B.COURSES["c"]["palette_dark"])
    try:
        data = B.assemble("c")
    except B.BuildError as e:
        fail(f"build refuses the content: {e}")
        return
    idea_refusals(data["ideas"])
    src_items = {i["id"]: i for r in B.content("c").ROUNDS for i in r["items"]}
    see_refusals(src_items, data["ideas"])
    jobs: dict[str, tuple] = {}
    # Mock questions, proved as the cards are: an out question's whole output is
    # its boxes' answers, one line each; a blank by check_blank.
    raw_mocks = {q["id"]: q for p in B.content("c", "mocks").MOCKS for q in p["questions"]}
    for qid, q in raw_mocks.items():
        if q["parts"][0]["t"] == "out":
            jobs[qid] = (check_output, qid, q["code"], "\n".join(p["a"] for p in q["parts"]), "", q.get("warn"))
        else:
            for n, part in enumerate(q["parts"]):
                jobs[f"{qid}#{n}"] = (check_blank, f"{qid}#{n}", part)
    for iid, it in data["items"].items():
        raw = src_items[iid]
        if it["t"] == "out":
            jobs[iid] = (check_output, iid, it["code"], it["a"], it.get("stdin", ""), it.get("warn"), False, raw.get("args"))
        elif it["t"] == "code":
            jobs[iid] = (check_code, iid, raw)
        elif "proof" in raw:
            jobs[iid] = (check_proof, iid, raw["proof"])
    cells, lone = [], 0
    for stem, text in lesson_text("c"):
        lone += len(LONE.findall(text))
        for n, (code, out) in enumerate(PAIR.findall(text), 1):
            code, out = html.unescape(code), html.unescape(out)
            if "// no-check" in code:
                cells.append(None)
                continue
            label = f"{stem} cell {n}"
            cells.append(label)
            jobs[label] = (check_output, label, code, out, stdin_marker(code), warn_marker(code), rejects_marker(code), args_marker(code))
    with cf.ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
        futs = {pool.submit(j[0], *j[1:]): k for k, j in jobs.items()}
        for f in cf.as_completed(futs):
            msg = f.result()
            if msg:
                fail(msg)

    # The 13 error cards stand on build/verify_errors.py; run it rather than trust it.
    used = {src_items[i]["err"] for i in src_items if "err" in src_items[i]}
    if used:
        import verify_errors as VE
        buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(buf):
            VE.check_c(Path(tmp))
        for ok, msg in VE.results:
            if msg.split(" ")[0] in used and not ok:
                fail("error transcript " + msg)

    stale("c", data)
    plates_content()
    blanks = [p for q in raw_mocks.values() for p in q["parts"] if p["t"] == "blank"]
    progs = sum(1 for q in raw_mocks.values() for p in q["parts"] if p["t"] == "code")
    print(f"mocks: {sum(1 for q in raw_mocks.values() if q['parts'][0]['t'] == 'out')} out questions on gcc + clang + "
          f"sanitizers; {len(blanks)} blanks, each key and its {sum(len(p.get('alt', [])) for p in blanks)} other "
          f"accepted forms proved by its test, and {progs} program{'s' if progs != 1 else ''} by its model answer; "
          f"every wrong answer or mutant refused by its test")
    mock_overlap(data["mocks"], src_items, data["items"])
    mock_refusals(data["ideas"], data["items"])

    kinds = {k: sum(1 for i in data["items"].values() if i["t"] == k) for k in ("mcq", "out", "code")}
    proofs = sum(1 for i in src_items.values() if "proof" in i)
    errs = sum(1 for i in src_items.values() if "err" in i)
    checked = [c for c in cells if c]
    print(f"content: {kinds['out']} out cards on gcc + clang + sanitizers, {kinds['code']} code answers, "
          f"{proofs} of {kinds['mcq'] - errs} authored mcq carry a proof, {errs} error transcripts, "
          f"{len(checked)} lesson cells run, {len(cells) - len(checked)} marked no-check, "
          f"{lone} lesson code blocks shown without an output (not run)")
    teach_rule("c")
    if B.COURSES["c"].get("cc"):
        cc_content()


# ---------------------------------------------------------------------------
# Machine plates
# ---------------------------------------------------------------------------

# Every input of a lever function, first lever highest, one output line each:
# the same table the plate's C proof prints.
LEVER_TABLE = r"""
const M = require(process.argv[1]), f = M.fn[process.argv[2]], out = [];
for (let i = 0; i < 1 << f.n; i++) {
  const bits = [];
  for (let j = f.n - 1; j >= 0; j--) bits.push((i >> j) & 1);
  out.push(f(bits).line);
}
process.stdout.write(out.join("\n") + "\n");
"""


def drawn_faults(p, runs: list, kit, shell: str) -> list[str]:
    """Two faults r13 showed only on screen. A state may give "gone" only to a
    part the plate CSS can hide: r13.grow's unbuilt chest places once stayed
    drawn, empty, because .chest had no .gone rule. And a card on a plate with
    no states names a stop: r13.where's once read "go to" and nothing. (A
    blank compartment is a blueprint's, r12.define's, and stays allowed.)"""
    out = []
    fig = kit.render(p, runs)
    if p.states:
        hideable = set(re.findall(r"^\.plate \.([a-z][\w-]*)\.gone\b", shell, re.M))
        bases = dict(re.findall(r'data-k="([^"]+)" data-base="([^"]*)"', fig))
        gone = {k for st in p.states(runs)["states"].values() for k, v in st.items() if "gone" in v.get("c", "").split()}
        for k in sorted(gone):
            if not hideable & set(bases.get(k, "").split()):
                out.append(f'a state gives {k!r} the class "gone", which the plate CSS does not hide on '
                           f'{bases.get(k, "an unknown part")!r}')
    else:
        blank = len(re.findall(r'<text class="val addr" x="[^"]*" y="[^"]*"></text>', fig))
        if blank:
            out.append(f"{blank} cards name no stop, on a plate with no state to fill them")
    return out


def wiring_faults(p, runs: list, kit) -> list[str]:
    """Three faults r14 showed only on screen, held from r14 on. A pick plate
    whose proof holds several codes listed only the first, whichever was
    picked (r14.fgetc, r14.lines): each code must be the listing in some
    state. A belt from a file that a state marks missing (a ghost storage)
    still ran (r14.open, r14.exit): a belt touching that storage must be
    ghost or gone in the same state. A lamp stood with no word beside it
    (r14.open): each lamp needs a label, a text on the floor and not in a
    part, within 64 units of its centre."""
    import xml.etree.ElementTree as ET
    out = []
    fig = kit.render(p, runs)
    spec = p.states(runs) if p.states else None
    if spec and p.kind == "pick" and len(p.proof.codes()) > 1:
        lines = [(k, html.unescape(t or inner)) for k, t, inner in re.findall(
            r'<span class="ln[^"]*" data-k="(L\d+)" data-base="ln"(?: data-text="([^"]*)")?>(.*?)</span>', fig)]
        shown = {"\n".join(st.get(k, {}).get("t", t) for k, t in lines).rstrip("\n") for st in spec["states"].values()}
        for ci, code in enumerate(p.proof.codes()):
            if code.rstrip("\n") not in shown:
                out.append(f"no state lists code {ci}: the listing stays on another code whichever is picked")
    svg_src = re.search(r"<svg.*?</svg>", fig, re.S).group(0)
    root = ET.fromstring(svg_src)
    parent = {c: e for e in root.iter() for c in e}

    def keys_up(e) -> list[str]:
        found = []
        while e is not None:
            if e.get("data-k"):
                found.append(e.get("data-k"))
            e = parent.get(e)
        return found

    def box(r) -> tuple[float, float, float, float]:
        x, y = float(r.get("x")), float(r.get("y"))
        return x, y, x + float(r.get("width")), y + float(r.get("height"))

    stores = [(g.get("data-k"), box(g.find("rect"))) for g in root.iter("g") if "store" in (g.get("class") or "").split()]
    belts = [(b, box(b.find("rect"))) for b in root.iter("g") if b.get("class") == "belt"]
    for name, st in (spec["states"].items() if spec else []):
        for k, (sx0, sy0, sx1, sy1) in stores:
            if not k or "ghost" not in st.get(k, {}).get("c", "").split():
                continue
            for b, (bx0, by0, bx1, by1) in belts:
                touches = (abs(bx0 - sx1) <= 6 or abs(bx1 - sx0) <= 6) and by0 < sy1 and by1 > sy0
                if touches and not any(c in st.get(g, {}).get("c", "").split() for g in keys_up(b) for c in ("ghost", "gone")):
                    out.append(f"state {name!r}: storage {k} is missing, and the belt touching it still runs")
    # A label stands on the floor, not inside a part: a card's own "go to" once passed for the lamp's word.
    texts = [(float(t.get("x")), float(t.get("y"))) for t in root.findall("text")]
    for g in root.iter("g"):
        if "lamp" in (g.get("class") or "").split():
            x0, y0, x1, y1 = box(g.find("rect[@class='glass']"))
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if not any(((tx - cx) ** 2 + (ty - cy) ** 2) ** .5 <= 64 for tx, ty in texts):
                out.append(f"the lamp at ({cx:g}, {cy:g}) has no word within 64 units saying what it shows")
    return out


def plates_content() -> None:
    """Run every plate's proof again and draw the plate from the new runs: it
    must equal the plate drawn from runs.json, which is the one the build
    places. Then run each lever function under node over every input and
    compare it, line by line, with the table its C proof printed."""
    import gen_plates as GP
    kit, plates = B.plate_kit("c")
    plates = {pid: p for pid, p in plates.items() if ONLY is None or pid.split(".")[0] == ONLY}
    if not plates:
        return
    have = GP.load_runs()
    agree, traces, levers = 0, 0, []
    # A state's class must not be a part's own class: r02's halted gcc unit once
    # took the class "stop", and the train stop's rule .plate .stop text painted
    # its label cream on stone.
    shell = (HERE / "drill" / "shell.html").read_text(encoding="utf-8")
    parts = set(re.findall(r"^\.plate \.([a-z][\w-]*)", shell, re.M))
    with cf.ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
        futs = {pool.submit(GP.run_proof, p.proof): pid for pid, p in plates.items()}
        for f in cf.as_completed(futs):
            pid = futs[f]
            p = plates[pid]
            try:
                fresh = f.result()
            except (GP.ProofError, GP.RecordError) as e:
                fail(f"plate {pid}: {e}")
                continue
            if pid not in have:
                fail(f"plate {pid}: runs.json has no entry; run python3 build/gen_plates.py")
                continue
            if kit.render(p, fresh) != kit.render(p, have[pid]["runs"]):
                fail(f"plate {pid}: the program now runs differently from what the plate shows; "
                     f"run python3 build/gen_plates.py --only={pid}")
                continue
            agree += 1
            traces += any("steps" in r for r in fresh)
            # A number in the caption or the break line is a claim too: r12.size's caption once said "7 empty
            # slots", a count no run printed. From r12 on, each must be a number the proof's code or its runs
            # hold; stop 1000 is the plates' convention, and x86-64 a name. Earlier rounds are not held to it.
            if int(pid[1:3]) >= 12:
                num = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])")
                said = re.sub(r"<[^>]+>|x86-64", " ", p.caption + " " + p.breaks)
                held = set(num.findall(" ".join(p.proof.codes()) + " " + json.dumps(fresh)))
                loose = sorted(set(num.findall(said)) - held - {str(kit.STOP_BASE)})
                if loose:
                    fail(f"plate {pid}: its caption or break line says {loose}, which no run printed")
            if p.states:
                used = {c for st in p.states(fresh)["states"].values() for v in st.values() for c in v.get("c", "").split()}
                for c in sorted(used & parts):
                    fail(f"plate {pid}: a state gives the class {c!r}, which is also a part's class in the plate CSS")
                # A text of None is a value read after its variable's scope ended: r09.trace's
                # result rows once showed no k, because k was read from the step after line 12.
                nulls = sorted({f"{s}:{k}" for s, st in p.states(fresh)["states"].items()
                                for k, v in st.items() if "t" in v and v["t"] is None})
                if nulls:
                    fail(f"plate {pid}: {len(nulls)} state texts are None, first {nulls[0]}")
            for msg in drawn_faults(p, fresh, kit, shell) + (wiring_faults(p, fresh, kit) if int(pid[1:3]) >= 14 else []):
                fail(f"plate {pid}: {msg}")
            if p.kind == "levers":
                levers.append((pid, p, fresh[0]["out"].splitlines()))
    inputs = 0
    for pid, p, want in levers:
        js = subprocess.run(["node", "-e", LEVER_TABLE, str(HERE / "drill" / "machines.js"), p.fn],
                            capture_output=True, text=True, timeout=60)
        got = js.stdout.splitlines()
        bad = [i for i in range(max(len(got), len(want))) if got[i:i + 1] != want[i:i + 1]]
        if js.returncode or bad:
            i = bad[0] if bad else 0
            fail(f"plate {pid}: Machines.fn.{p.fn} differs from C on {len(bad)} of {len(want)} inputs; "
                 f"input {i}: {got[i:i + 1]} against {want[i:i + 1]} {js.stderr.strip()[-200:]}")
        else:
            inputs = max(inputs, len(want))
    print(f"plates: {len(plates)} placed, {agree} proofs agree on gcc + clang, "
          f"{len(levers)} lever function{'s' if len(levers) != 1 else ''} = C on {inputs} inputs, "
          f"{traces} trace{'s' if traces != 1 else ''}")


# Installed on the page once; the page checks call it per state.
PLATE_JS = r"""
window.__plates = (() => {
  // Shown: no box from the part up to its figure is hidden or fully transparent.
  const shown = e => {
    for (; e && !e.matches('figure.plate'); e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false;
    }
    return true;
  };
  const cross = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 &&
                          Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1;
  // Half a pixel of slack: anti-aliased edges round either way.
  const within = (a, b) => a.left >= b.left - .5 && a.right <= b.right + .5 && a.top >= b.top - .5 && a.bottom <= b.bottom + .5;
  const fig = pid => document.querySelector(`figure.plate[data-plate="${pid}"]`);
  const texts = f => [...f.querySelectorAll('svg text')].filter(t => shown(t) && t.textContent.trim());
  // A text's size as rendered: its font size times the drawing's scale.
  const px = t => parseFloat(getComputedStyle(t).fontSize) * t.getScreenCTM().a;
  return {
    // Each part against the state it should show: its neutral class, text
    // and style, plus what the state names.
    diff(pid, st) {
      const bad = [];
      fig(pid).querySelectorAll('[data-k]').forEach(e => {
        const k = e.dataset.k, s = st[k] || {};
        const c = ((e.dataset.base || '') + ' ' + (s.c || '')).trim();
        if ((e.getAttribute('class') || '') !== c) bad.push(`${k}: class "${e.getAttribute('class')}", want "${c}"`);
        if (e.hasAttribute('data-text')) {
          const t = s.t != null ? s.t : e.dataset.text;
          if (e.textContent !== t) bad.push(`${k}: text "${e.textContent}", want "${t}"`);
        }
        if (e.hasAttribute('data-style')) {
          const y = s.s != null ? s.s : e.dataset.style;
          if ((e.getAttribute('style') || '') !== y) bad.push(`${k}: style "${e.getAttribute('style')}", want "${y}"`);
        }
      });
      return bad;
    },
    // A lever plate's expected state, from the levers the check believes are
    // set: the function's state plus each lever's own on or off.
    levers(pid, bits) {
      const f = fig(pid), st = Machines.fn[f.dataset.fn](bits).st;
      f.querySelectorAll('.lever').forEach((l, i) => { st[l.dataset.k] = { c: bits[i] ? 'on' : '' }; });
      return st;
    },
    bits(pid) { return [...fig(pid).querySelectorAll('.lever')].map(l => l.getAttribute('aria-checked') === 'true' ? 1 : 0); },
    // A counter plate's next lever setting: the function's own up or down.
    next(pid, bits, dir) { const f = fig(pid); return Machines.fn[f.dataset.fn](bits)[dir]; },
    // ui.md: text on text, text on a shape of another part, text across a
    // frame's border. A label may sit on the shapes of its own part (a value
    // in its chest window) and inside the frame it names.
    // A gcc flag is one word: a browser may break a line after any hyphen, and
    // r04.traps's readout once ended a line with "[-".
    flags(pid) {
      const bad = [], walk = document.createTreeWalker(fig(pid), NodeFilter.SHOW_TEXT);
      for (let n; (n = walk.nextNode());)
        for (const m of n.data.matchAll(/\[-W[\w=-]+\]/g)) {
          const r = document.createRange();
          r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length);
          if (new Set([...r.getClientRects()].map(b => Math.round(b.top))).size > 1) bad.push(`"${m[0]}" breaks across lines`);
        }
      return bad;
    },
    overlaps(pid) {
      const f = fig(pid), hits = [], boxes = texts(f).map(t => [t, t.getBoundingClientRect()]);
      for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++)
        if (cross(boxes[i][1], boxes[j][1])) hits.push(`"${boxes[i][0].textContent}" on "${boxes[j][0].textContent}"`);
      // Two labels on one row read as one word when under a third of an em
      // parts them: r01's place row once set "128" 1.5 units from "64" at
      // 15, and it read "12864". A label with a space in it needs a full em,
      // or the gap reads as one more space: r05.nested once set "j = 1" 7
      // units from "j = 2", and the row read as one phrase. A sign's format
      // and its value are one reading on purpose ("x = 1.99...").
      for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
        const [[ta, a], [tb, b]] = [boxes[i], boxes[j]];
        const row = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > Math.min(a.height, b.height) / 2;
        const gap = Math.max(a.left, b.left) - Math.min(a.right, b.right);
        const spaced = [ta, tb].some(t => /\S\s+\S/.test(t.textContent));
        const sign = ta.closest('.sign');
        if (row && !cross(a, b) && gap < Math.min(px(ta), px(tb)) * (spaced ? 1 : 1 / 3) && !(sign && sign === tb.closest('.sign')))
          hits.push(`"${ta.textContent}" runs into "${tb.textContent}" (${gap.toFixed(1)}px apart)`);
      }
      // Brackets side by side need a gap a reader can see: r06.memory's four
      // once stood 2 units apart and read as one ruler.
      const unit = f.querySelector('svg').getScreenCTM().a;
      const spans = [...f.querySelectorAll('svg path.span')].filter(shown).map(s => s.getBoundingClientRect());
      for (let i = 0; i < spans.length; i++) for (let j = i + 1; j < spans.length; j++) {
        const [a, b] = [spans[i], spans[j]];
        const row = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > Math.min(a.height, b.height) / 2;
        const gap = Math.max(a.left, b.left) - Math.min(a.right, b.right);
        if (row && gap < 6 * unit) hits.push(`two brackets ${(gap / unit).toFixed(1)} units apart read as one`);
      }
      // A shape's box grows by half its stroke: a straight line's own box has
      // no thickness, so text lying on a wire would never register. A bent wire
      // counts segment by segment: its own box would also cover the empty corner
      // inside the bend, where r03.prec once had to move a label off no wire.
      const shapes = [...f.querySelectorAll('svg rect, svg circle, svg line, svg polyline, svg polygon, svg path')]
        .filter(s => !s.matches('.floor, .hit, .focus, .frame, .tile, .halo') && shown(s))
        .flatMap(s => {
          const r = s.getBoundingClientRect(), cs = getComputedStyle(s), m = s.getScreenCTM();
          const h = cs.stroke === 'none' ? 0 : (parseFloat(cs.strokeWidth) || 0) * m.a / 2;
          const n = s.tagName === 'polyline' ? s.points.numberOfItems : 0;
          if (n < 3) return [[s, { left: r.left - h, right: r.right + h, top: r.top - h, bottom: r.bottom + h }]];
          const pts = Array.from({ length: n }, (_, i) => s.points.getItem(i)).map(q => new DOMPoint(q.x, q.y).matrixTransform(m));
          return pts.slice(1).map((q, i) => [s, { left: Math.min(q.x, pts[i].x) - h, right: Math.max(q.x, pts[i].x) + h,
                                                  top: Math.min(q.y, pts[i].y) - h, bottom: Math.max(q.y, pts[i].y) + h }]);
        });
      // A label on its own part's opaque body (the train's name on the train)
      // hides whatever that body is drawn over: the rail under the train.
      // A faded part hides nothing: r04.ladder's ghosted splitters once showed
      // the belt's chevrons through their labels.
      const opaque = r => { const cs = getComputedStyle(r);
        if (cs.fill === 'none' || cs.fill === 'transparent' || /,\s*0\)$/.test(cs.fill) || +cs.fillOpacity !== 1) return false;
        for (let e = r; e && !e.matches('figure.plate'); e = e.parentElement) if (+getComputedStyle(e).opacity < 1) return false;
        return true; };
      boxes.forEach(([t, rt]) => {
        const g = t.closest('g');
        const body = g && [...g.querySelectorAll('rect')].find(r => opaque(r) && within(rt, r.getBoundingClientRect()));
        shapes.forEach(([s, rs]) => {
          if (g && g.contains(s)) return;
          if (body && s.compareDocumentPosition(body) & Node.DOCUMENT_POSITION_FOLLOWING) return;
          if (cross(rt, rs))
            hits.push(`"${t.textContent}" on ${s.tagName}.${s.getAttribute('class') || s.parentNode.getAttribute('class') || ''}`);
        });
      });
      // A label is on a part or off it, never half on: one whose centre lies on
      // a rect of its own group ("go to" on the card) must stay inside it.
      boxes.forEach(([t, rt]) => {
        const g = t.closest('g'), cx = (rt.left + rt.right) / 2, cy = (rt.top + rt.bottom) / 2;
        if (g) g.querySelectorAll('rect:not(.hit):not(.focus)').forEach(r => {
          const rr = r.getBoundingClientRect();
          if (cx > rr.left && cx < rr.right && cy > rr.top && cy < rr.bottom && !within(rt, rr))
            hits.push(`"${t.textContent}" spills out of its ${r.getAttribute('class') || 'rect'}`);
        });
      });
      f.querySelectorAll('svg rect.frame').forEach(fr => {
        const rf = fr.getBoundingClientRect();
        boxes.forEach(([t, rt]) => { if (cross(rt, rf) && !within(rt, rf)) hits.push(`"${t.textContent}" crosses the frame`); });
      });
      return hits;
    },
    // The smallest text as rendered: its font size times the drawing's scale.
    smallest(pid) {
      let size = Infinity, which = '';
      texts(fig(pid)).forEach(t => { if (px(t) < size) { size = px(t); which = t.textContent; } });
      return [size, which];
    },
    // Each lamp, by its key or its place, and whether it is lit now.
    lamps(pid) { return [...fig(pid).querySelectorAll('g.lamp')].map((l, i) => [l.dataset.k || `#${i + 1}`, l.classList.contains('on')]); },
    // Every control's target: a button's box, a lever's hit area.
    controls(pid) {
      return [...fig(pid).querySelectorAll('.ctl button, .lever')].map(c => {
        const r = (c.querySelector('.hit') || c).getBoundingClientRect();
        return [c.textContent.trim() || c.dataset.k, r.width, r.height];
      });
    },
    moving(pid) {
      return [...fig(pid).querySelectorAll('*')]
        .filter(e => getComputedStyle(e).transitionDuration.split(',').some(d => parseFloat(d) > 0))
        .map(e => e.tagName.toLowerCase() + '.' + (e.getAttribute('class') || ''));
    },
    labelled(pid) {
      const f = fig(pid), cap = f.querySelector('figcaption'), svg = f.querySelector('svg');
      return !!(cap && cap.textContent.trim() && svg && (svg.getAttribute('aria-label') || '').trim());
    },
  };
})();
"""

PLATE_WIDTHS = (1920, 1440, 390, 360)
TEXT_FLOOR = 10      # px, at every width; the binding case is 360
TARGET_WIDE = 44     # px, a control's target from 1100 px wide
TARGET_NARROW = 24   # px, below 1100: the WCAG 2.2 AA floor (eight levers share 280 px at 360)
# A dialog (the reset dialog unless named) against the page dimmed by its backdrop: the
# dialog rule asks 2.5:1.
DIALOG_CONTRAST = """(id) => {
          const lum = c => { const v = c.match(/[\\d.]+/g).map(Number); const f = x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); };
            return [.2126 * f(v[0]) + .7152 * f(v[1]) + .0722 * f(v[2]), v[3] === undefined ? 1 : v[3], v]; };
          const dlg = document.getElementById(id || 'resetDlg');   // Playwright sends null, not undefined, for no argument
          const page = lum(getComputedStyle(document.body).backgroundColor)[2];
          const sc = lum(getComputedStyle(dlg, '::backdrop').backgroundColor);
          const a = sc[1], mix = page.map((p, i) => p * (1 - a) + sc[2][i] * a);
          const L1 = lum(getComputedStyle(dlg).backgroundColor)[0], L2 = lum('rgb(' + mix.join(',') + ')')[0];
          return (Math.max(L1, L2) + .05) / (Math.min(L1, L2) + .05);
        }"""
# Every text with its own words in it, against what paints under it. HTML text: the first
# ancestor with an opaque background (a box's own background counts). SVG text: the first
# filled shape under its centre, so the plate is scrolled into view first. Large HTML text
# (24 px, or 18.66 px bold) needs 3:1, all else 4.5:1. Ghost and gone parts are meant to fade.
CONTRAST = """(root) => {
  const lum = c => { const v = c.match(/[\\d.]+/g).slice(0, 3).map(x => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; });
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  const ratio = (a, b) => { const [h, l] = [lum(a), lum(b)].sort((x, y) => y - x); return (h + .05) / (l + .05); };
  const opaque = c => c && c !== "none" && c !== "transparent" && !/rgba\\(.*, 0\\)$/.test(c);
  const SHAPES = new Set(["rect", "polygon", "circle", "ellipse", "path"]);
  const walk = n => { for (; n; n = n.parentElement) { const b = getComputedStyle(n).backgroundColor; if (opaque(b)) return b; } return getComputedStyle(document.body).backgroundColor; };
  const out = [];
  for (const el of root.querySelectorAll("text, tspan, p, li, td, th, code, button, span, a, b, h2, h3, h4, label, summary, pre, div")) {
    if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    if (el.closest(".ghost, .gone")) continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === "hidden") continue;
    let fg, under, floor = 4.5;
    if (el instanceof SVGElement) {
      fg = cs.fill;
      el.closest("figure").scrollIntoView({ block: "center" });
      const q = el.getBoundingClientRect();
      under = document.elementsFromPoint(q.left + q.width / 2, q.top + q.height / 2)
        .filter(n => n instanceof SVGElement && SHAPES.has(n.tagName) && !n.closest(".ghost, .gone"))
        .map(n => getComputedStyle(n).fill).find(opaque) || walk(el.closest("svg"));
    } else {
      fg = cs.color; under = walk(el);
      const px = parseFloat(cs.fontSize), w = parseInt(cs.fontWeight, 10);
      if (px >= 24 || (px >= 18.66 && w >= 700)) floor = 3;
    }
    if (!opaque(fg)) continue;
    const k = ratio(fg, under);
    if (k < floor) out.push([el.closest("figure")?.dataset.plate || "page", el.textContent.trim().slice(0, 24), +k.toFixed(2), floor]);
  }
  return out;
}"""
THEME_ONLY = False   # --theme: § 11 only, to iterate fast; a ship runs every check
IDEAS_ONLY = False   # --ideas: § 13 only, to iterate fast; a ship runs every check
MOCKS_ONLY = False   # --mocks: § 14 only, to iterate fast; a ship runs every check
SEE_ONLY = False     # --see: § 15 only, to iterate fast; a ship runs every check
CORE_ONLY = False    # --core: § 1 to 9 and the contrast pass; with the other flags and --plates=, all of --page in parts
TEACH_ONLY = False   # --teach: § 17 only, to iterate fast; a ship runs every check
CC_ONLY = False      # --cc: the xcc content check and § 16 only, to iterate fast; a ship runs every check
# Each control's hit area (ui.md: 44 x 44 px, drawn small, none overlapping), measured from
# layout: its border box, grown by an absolute ::after, whose insets count from the padding box.
# Size and overlap are exact; then the centre and each edge's midpoint, 1 px inside, must land on
# the control, so nothing covers it (hit testing snaps boxes by up to 1 px, which a closer point
# would trip on; corners are left out, since a rounded corner rightly does not take the click).
HIT_AREAS = r"""(sel) => {
  const px = v => parseFloat(v) || 0;
  const name = el => el.textContent.trim().replace(/\s+/g, " ").slice(0, 28);
  const tag = el => el ? el.tagName.toLowerCase() + (typeof el.className === "string" && el.className ? "." + el.className.split(" ")[0] : "") : "nothing";
  const area = el => {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el), a = getComputedStyle(el, "::after");
    const box = { t: r.top, b: r.bottom, l: r.left, r: r.right };
    if (a.content !== "none" && a.position === "absolute") {
      box.t = Math.min(box.t, r.top + px(cs.borderTopWidth) + px(a.top));
      box.b = Math.max(box.b, r.bottom - px(cs.borderBottomWidth) - px(a.bottom));
      box.l = Math.min(box.l, r.left + px(cs.borderLeftWidth) + px(a.left));
      box.r = Math.max(box.r, r.right - px(cs.borderRightWidth) - px(a.right));
    }
    return box;
  };
  const els = [...document.querySelectorAll(sel)].filter(el => { const r = el.getBoundingClientRect(); return r.width && r.height && getComputedStyle(el).visibility !== "hidden"; });
  const boxes = els.map(area), out = [];
  els.forEach((el, i) => {
    const x = boxes[i], w = x.r - x.l, h = x.b - x.t;
    if (w < 43.99 || h < 43.99) out.push([name(el), +w.toFixed(1), +h.toFixed(1), "under 44 px"]);
    boxes.forEach((y, j) => { if (j > i && x.l < y.r - .01 && y.l < x.r - .01 && x.t < y.b - .01 && y.t < x.b - .01) out.push([name(el), +w.toFixed(1), +h.toFixed(1), "overlaps " + name(els[j])]); });
    el.scrollIntoView({ block: "center", inline: "center" });
    const z = area(el);
    for (const [fx, fy] of [[.5, .5], [.5, 0], [.5, 1], [0, .5], [1, .5]]) {
      const hit = document.elementFromPoint(z.l + 1 + fx * (z.r - z.l - 2), z.t + 1 + fy * (z.b - z.t - 2));
      if (!hit || !el.contains(hit)) { out.push([name(el), +w.toFixed(1), +h.toFixed(1), "covered by " + tag(hit)]); return; }
    }
  });
  return [out, els.length];
}"""
CONTROLS = ".foot .links button, button.navbtn, button.tab, [data-theme-pick], button.goto"
ONLY: str | None = None   # --plates=rNN: one round's plates only, to iterate fast; a ship runs every check


def plates_page(new_page, keys, rounds: list) -> None:
    """Every plate in every state, at four widths, under reduced motion so each
    state is final at once: the parts against the state's spec, the overlap
    check, the text floor and the control sizes. Then the keyboard path, and
    storage byte-identical after all 14 Learn tabs and every control."""
    kit, plates = B.plate_kit("c")
    plates = {pid: p for pid, p in plates.items() if ONLY is None or pid.split(".")[0] == ONLY}
    if not plates:
        return
    count = {"states": 0}
    smallest = [float("inf"), ""]
    lit: dict[str, dict[str, set]] = {}     # plate, lamp -> the lit values seen at 1920

    def learn(pg, rid: str) -> None:
        pg.click(f'button.navbtn[data-view="{rid}"]')
        pg.click(f'button.tab[data-view="{rid}"][data-tab="learn"]')

    for w in PLATE_WIDTHS:
        ctx, pg = new_page(width=w, height=900, motion="reduce")
        pg.evaluate(PLATE_JS)
        before = keys(pg)
        if w == PLATE_WIDTHS[0]:
            for r in rounds:
                learn(pg, r["id"])
        for pid, p in plates.items():
            learn(pg, pid.split(".")[0])
            fig = pg.locator(f'figure.plate[data-plate="{pid}"]')

            def check(label: str, st: dict | None) -> None:
                """One state: its parts against st (a static plate has none to
                replay), then the overlap check and the text floor."""
                count["states"] += 1
                where = f"plate {pid} at {w}px, {label}"
                for d in (pg.evaluate("([p, s]) => __plates.diff(p, s)", [pid, st]) if st is not None else [])[:3]:
                    fail(f"{where}: {d}")
                for h in pg.evaluate("p => __plates.overlaps(p)", pid):
                    fail(f"{where}: overlap {h}")
                for h in pg.evaluate("p => __plates.flags(p)", pid):
                    fail(f"{where}: {h}")
                px, which = pg.evaluate("p => __plates.smallest(p)", pid)
                if px < TEXT_FLOOR:
                    fail(f"{where}: text {which!r} renders at {px:.1f}px, under {TEXT_FLOOR}")
                if px < smallest[0]:
                    smallest[:] = [px, f"{which!r} at {w}px"]
                if w == PLATE_WIDTHS[0]:
                    for k, on in pg.evaluate("p => __plates.lamps(p)", pid):
                        lit.setdefault(pid, {}).setdefault(k, set()).add(on)

            if w == PLATE_WIDTHS[0] and not pg.evaluate("p => __plates.labelled(p)", pid):
                fail(f"plate {pid}: no caption, or its SVG has no aria-label")
            floor = TARGET_WIDE if w >= 1100 else TARGET_NARROW
            for name, cw, ch in pg.evaluate("p => __plates.controls(p)", pid):
                if cw < floor or ch < floor:
                    fail(f"plate {pid} at {w}px: control {name!r} is {cw:.0f} x {ch:.0f}px, under {floor}")
            for m in pg.evaluate("p => __plates.moving(p)", pid)[:3]:
                fail(f"plate {pid} at {w}px: {m} still has a transition under reduced motion")

            if p.kind in ("pick", "frames"):
                sp = json.loads(fig.locator("script.states").text_content())
                order, states = sp["order"], sp["states"]
                if p.kind == "pick":
                    for key in order:
                        # A key is any text (r02.escapes has the key \n): quoted for CSS, where \ and " are special.
                        v = key.replace("\\", "\\\\").replace('"', '\\"')
                        fig.locator(f'[data-act="pick"][data-v="{v}"]').click()
                        check(f"pick {key}", states[key])
                        pressed = fig.locator('[data-act="pick"][aria-pressed="true"]').get_attribute("data-v")
                        if pressed != key:
                            fail(f"plate {pid}: after picking {key}, the pressed button is {pressed}")
                else:
                    check("start", states[order[0]])
                    for i, key in enumerate(order[1:], 1):
                        fig.locator('[data-act="step"]').click()
                        check(f"step {i}", states[key])
                    if not fig.locator('[data-act="step"]').is_disabled():
                        fail(f"plate {pid}: Step is still enabled at the last step")
                    for i in range(len(order) - 2, -1, -1):
                        fig.locator('[data-act="back"]').click()
                        check(f"back to {i}", states[order[i]])
                    if not fig.locator('[data-act="back"]').is_disabled():
                        fail(f"plate {pid}: Back is still enabled at the start")
                    fig.locator('[data-act="step"]').click()
                    fig.locator('[data-act="step"]').click()
                    fig.locator('[data-act="reset"]').click()
                    check("reset", states[sp["start"]])
            elif p.kind == "levers":
                bits = pg.evaluate("p => __plates.bits(p)", pid)
                check("start", pg.evaluate("([p, b]) => __plates.levers(p, b)", [pid, bits]))
                for i in range(len(bits)):
                    fig.locator(f".lever >> nth={i}").locator(".hit").click()
                    bits[i] ^= 1
                    check(f"lever {i + 1} flipped", pg.evaluate("([p, b]) => __plates.levers(p, b)", [pid, bits]))
                if fig.locator('[data-act="fill"]').count():
                    for act, v in (("fill", 1), ("clear", 0)):
                        fig.locator(f'[data-act="{act}"]').click()
                        bits = [v] * len(bits)
                        check(f"all {'on' if v else 'off'}", pg.evaluate("([p, b]) => __plates.levers(p, b)", [pid, bits]))
                else:
                    # Under four levers there is no All on or All off (r03.logic has two):
                    # walk every setting instead, one flip at a time in Gray-code order,
                    # so each lamp meets every input.
                    for n in range(1, 2 ** len(bits)):
                        i = (n & -n).bit_length() - 1
                        fig.locator(f".lever >> nth={i}").locator(".hit").click()
                        bits[i] ^= 1
                        check(f"levers {''.join(map(str, bits))}", pg.evaluate("([p, b]) => __plates.levers(p, b)", [pid, bits]))
                if fig.locator('[data-act="inc"]').count():
                    # From all off: -1 wraps to all on, +1 wraps back, +1 again.
                    for act in ("dec", "inc", "inc"):
                        bits = pg.evaluate("([p, b, d]) => __plates.next(p, b, d)", [pid, bits, "up" if act == "inc" else "down"])
                        fig.locator(f'[data-act="{act}"]').click()
                        check(act, pg.evaluate("([p, b]) => __plates.levers(p, b)", [pid, bits]))
                if w == PLATE_WIDTHS[0]:
                    lever = fig.locator(".lever").first
                    lever.focus()
                    # Each key flips the lever from wherever the walk left it: a one-lever
                    # plate that starts on (r04.if) ends its walk on.
                    for key in ("Space", "Enter"):
                        want = "false" if lever.get_attribute("aria-checked") == "true" else "true"
                        pg.keyboard.press(key)
                        if lever.get_attribute("aria-checked") != want:
                            fail(f"plate {pid}: {key} on the first lever left aria-checked "
                                 f"{lever.get_attribute('aria-checked')}, want {want}")
                    ring = lever.locator(".focus").evaluate("e => getComputedStyle(e).opacity")
                    if ring != "1":
                        fail(f"plate {pid}: a keyboard-focused lever shows no focus ring (opacity {ring})")
            else:
                check("static", None)
            # A lamp on a working plate that never changes reads as broken: r01.bits
            # once drew eight lamps that stayed dark in all eight states.
            if w == PLATE_WIDTHS[0] and p.kind != "static":
                # A lamp the plate names steady shows one state on purpose: in r04.if,
                # emergency = 1 without braces runs whichever way the lever is set.
                steady = p.extra.get("steady", ())
                for k, seen in lit.get(pid, {}).items():
                    if len(seen) < 2 and k not in steady:
                        fail(f"plate {pid}: lamp {k} is {'lit' if True in seen else 'dark'} in every state")
        if keys(pg) != before:
            fail(f"plates at {w}px: storage changed after the Learn tabs and the plate controls")
        ctx.close()

    # Without reduced motion the same parts do move: the check above is not vacuous.
    ctx, pg = new_page(width=1440, height=900)
    pg.evaluate(PLATE_JS)
    pid = next(iter(plates))
    learn(pg, pid.split(".")[0])
    if not pg.evaluate("p => __plates.moving(p)", pid):
        fail(f"plate {pid}: no transition even without reduced motion")
    ctx.close()
    print(f"plates: {count['states']} states at {len(PLATE_WIDTHS)} widths checked against their spec; "
          f"smallest text {smallest[0]:.1f}px ({smallest[1]}); storage unchanged unless a FAIL says so")


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

DAY0 = "2026-10-24T10:00:00+05:30"
# Other study files' keys, seeded with sentinels: the drill must leave them alone.
SENTINELS = {"c": ("studyTools.c.v1", "studyTools.cuolingo.v1"),
             "java": ("studyTools.cdrill.v1", "studyTools.c.v1"),
             "linux": ("studyTools.cdrill.v1", "studyTools.jdrill.v1"),
             "ds": ("studyTools.cdrill.v1", "studyTools.ldrill.v1")}
# The code cards section 16 drives through the real controls, by course: one a right answer
# marks (and that the no-Worker fallback self-marks), one whose flipped mutant is a mismatch
# (read at four widths), one more mismatch to override, one answer that never ends. Each id
# must be a code card the course has, whose flipped answer the page grades 'mismatch' (not 'timeout' or
# a run error, which show no Override button); the C ids are the C drill's.
CC_PICKS = {"c": {"right": "r06.above-avg", "next": "r09.find", "override": "r12.find-roll", "endless": "r04.max3"},
            "ds": {"right": "r06.code-height", "next": "r05.reverse", "override": "r05.balanced", "endless": "r04.palin"}}
# One view's layout: wrap = the page's share of the screen; fill = the share of main's
# content box that the view's columns span (idea text and plate, question and answer,
# Today's blocks, else the pane's children); over = sideways page scroll; scrollers =
# every box whose computed overflow lets it scroll by itself (ui.md: only the page scrolls).
LAYOUT = r"""() => {
  const m = document.querySelector('main'), cs = getComputedStyle(m), mr = m.getBoundingClientRect();
  const left = mr.left + parseFloat(cs.borderLeftWidth) + parseFloat(cs.paddingLeft);
  const right = mr.right - parseFloat(cs.borderRightWidth) - parseFloat(cs.paddingRight);
  const pane = document.querySelector('#pane') || m;
  const parts = [...pane.querySelectorAll('section.idea > *, .qa > *, .today > *')];
  let lo = Infinity, hi = -Infinity;
  (parts.length ? parts : [...pane.children]).forEach(c => {
    const r = c.getBoundingClientRect();
    if (r.width && r.height) { lo = Math.min(lo, r.left); hi = Math.max(hi, r.right); }
  });
  const scrollers = [...document.querySelectorAll('*')]
    .filter(e => /(auto|scroll)/.test(getComputedStyle(e).overflowX + getComputedStyle(e).overflowY))
    .map(e => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.split(' ')[0] : ''));
  return { wrap: document.querySelector('.wrap').getBoundingClientRect().width / innerWidth,
           fill: (hi - lo) / (right - left), over: document.documentElement.scrollWidth - innerWidth,
           scrollers: [...new Set(scrollers)] };
}"""


def page_report(errs: list[str], net: list[str]) -> None:
    for e in errs:
        fail(e)
    if net:
        fail(f"{len(net)} network requests: {net[:3]}")
    print(f"page: {len(errs)} console errors, {len(net)} network requests")


def page(course: str) -> None:
    from datetime import datetime, timedelta
    from playwright.sync_api import sync_playwright

    cfg = B.COURSES[course]
    PAGE, KEY = cfg["out"], cfg["key"]
    s1, s2 = SENTINELS[course]
    bg_hex = re.search(r"--bg: #([0-9a-f]{6})", cfg["palette"].read_text()).group(1)
    paper = "rgb({}, {}, {})".format(*(int(bg_hex[i:i + 2], 16) for i in (0, 2, 4)))
    dark_hex = re.search(r"--bg: #([0-9a-f]{6})", cfg["palette_dark"].read_text()).group(1) if cfg["palette_dark"] else None
    dark_paper = "rgb({}, {}, {})".format(*(int(dark_hex[i:i + 2], 16) for i in (0, 2, 4))) if dark_hex else paper

    data = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>',
                                PAGE.read_text(encoding="utf-8"), re.S).group(1))
    items, rounds = data["items"], data["rounds"]
    r1 = rounds[0]
    t0 = datetime.fromisoformat(DAY0)
    text = PAGE.read_text(encoding="utf-8")
    ver = int(re.search(r"SCHEMA_VERSION = (\d+)", text).group(1))
    for bad in ("alert(", "confirm(", "@keyframes", "http://", "https://"):
        if bad in text:
            fail(f"page contains {bad!r}")
    if "prefers-reduced-motion" not in text:
        fail("page has no reduced-motion rule")

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        net: list[str] = []
        errs: list[str] = []

        def new_page(width: int = 1500, height: int = 950, when: datetime = t0, scheme: str = "light",
                     motion: str = "no-preference", on=None, init: str | None = None):
            """on: another browser (section 16 runs in Chrome). init: a script run before the page's own."""
            ctx = (on or browser).new_context(viewport={"width": width, "height": height}, timezone_id="Asia/Kolkata",
                                              color_scheme=scheme, reduced_motion=motion, accept_downloads=True)
            if init:
                ctx.add_init_script(init)
            pg = ctx.new_page()
            pg.clock.install(time=when)

            def route(r):
                if r.request.url.startswith("file:"):
                    r.continue_()
                else:
                    net.append(r.request.url)
                    r.abort()
            pg.route("**/*", route)
            pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
            pg.on("console", lambda m: m.type == "error" and errs.append("console: " + m.text))
            pg.goto(PAGE.as_uri())
            pg.wait_for_selector("#main h2")
            return ctx, pg

        def store(pg) -> dict:
            return json.loads(pg.evaluate(f"localStorage.getItem('{KEY}')") or "null")

        def keys(pg) -> dict:
            return pg.evaluate("Object.fromEntries(Object.keys(localStorage).map(k => [k, localStorage.getItem(k)]))")

        def day(pg) -> int:
            return pg.evaluate("Drill.sched.dayIndex(Date.now())")

        def answer(pg, right: bool, peek=None) -> str:
            """Answer the question on screen through the real controls. peek, if
            given, is called with the card's kind while its feedback is on screen."""
            ans = pg.locator("#ans")
            iid, it = ans.get_attribute("data-item"), None
            it = items[iid]
            if it["t"] == "mcq":
                opts = pg.locator(".opt")
                js = [int(opts.nth(k).get_attribute("data-j")) for k in range(opts.count())]
                pos = js.index(it["a"]) if right else next(k for k, j in enumerate(js) if j != it["a"])
                pg.keyboard.press(str(pos + 1))          # the keyboard path
                pg.wait_for_selector("#nextQ")
                peek and peek("mcq")
                pg.keyboard.press("Enter")
            elif it["t"] == "multi":
                # Keys 1-5 toggle by on-screen position. A miss is the right set with one box flipped.
                opts = pg.locator(".opt")
                js = [int(opts.nth(k).get_attribute("data-j")) for k in range(opts.count())]
                # A card with one right box gets a wrong one ticked too: the page takes no empty answer.
                spare = next((n for n in range(len(it["opts"])) if n not in it["a"]), None)
                pick = set(it["a"]) if right else set(it["a"]) ^ {it["a"][0] if len(it["a"]) > 1 else spare}
                for j in sorted(pick):
                    pg.keyboard.press(str(js.index(j) + 1))
                pg.keyboard.press("Enter")
                pg.wait_for_selector("#nextQ")
                peek and peek("multi")
                pg.keyboard.press("Enter")
            elif it["t"] == "fixline":
                # A miss names a different line, so no override button stands in the way.
                lines = it["code"].split("\n")
                other = next(n for n, l in enumerate(lines, 1) if l.strip() and n != it["bad"])
                pg.select_option("#lineIn", str(it["bad"] if right else other))
                pg.fill("#fixIn", it["fix"] if right else "nothing")
                pg.click("#chk")
                pg.wait_for_selector("#nextQ")
                peek and peek("fixline")
                pg.click("#nextQ")
            elif it["t"] == "out" and pg.locator(".outcome").count():
                # A page with error outcomes asks every output card which of three happens.
                want = it.get("fails", "")
                pick = want if right else ("compile" if want != "compile" else "")
                pg.click(f'.outcome .opt[data-o="{pick}"]')
                if pick:     # a plain card has no line: any line does for a miss
                    pg.select_option("#lineIn", str(it.get("line") or next(n for n, l in enumerate(it["code"].split("\n"), 1) if l.strip())))
                if pick != "compile":
                    pg.fill("#outIn", it["a"] if right else "definitely wrong")
                pg.click("#chk")
                pg.wait_for_selector("#nextQ")
                peek and peek("out")
                pg.click("#nextQ")
            elif it["t"] == "out":
                box = pg.locator("#outIn")
                box.fill(it["a"] if right else "definitely wrong")
                pg.click("#chk")
                pg.wait_for_selector("#nextQ")
                peek and peek("out")
                pg.click("#nextQ")
            else:
                pg.fill("#codeIn", "my attempt")
                pg.click("#reveal")
                peek and peek("code")
                pg.click("#gotIt" if right else "#missIt")
            pg.wait_for_timeout(30)
            return iid

        def run_through(pg, wrong: set[str]) -> list[str]:
            seen = []
            while pg.locator("#ans").count():
                iid = pg.locator("#ans").get_attribute("data-item")
                rep = int(pg.locator("#ans").get_attribute("data-rep"))
                seen.append(iid)
                answer(pg, right=not (iid in wrong and rep == 0))
            return seen

        # 11 · theme (PLAN-c-drill-dark.md B3): System follows the preference, a choice
        #      overrides it, survives a reload and a reset, and is applied before <body> exists.
        def theme_checks() -> None:
            picks = lambda pg: pg.locator("[data-theme-pick]").count()
            bg = lambda pg: pg.evaluate("getComputedStyle(document.body).backgroundColor")
            pressed = lambda pg: pg.evaluate("[...document.querySelectorAll('[data-theme-pick][aria-pressed=true]')].map(b => b.dataset.themePick)")
            if not cfg["palette_dark"]:
                ctx, pg = new_page()
                if picks(pg):
                    fail("theme: a page with no dark palette shows a theme control")
                ctx.close()
                print("theme: no dark palette, no control")
                return
            for scheme, want in (("light", paper), ("dark", dark_paper)):
                ctx, pg = new_page(scheme=scheme)
                if bg(pg) != want or pressed(pg) != ["system"]:
                    fail(f"theme: System under a {scheme} preference shows {bg(pg)} with {pressed(pg)} pressed, not {want}")
                ctx.close()
            seen = []
            for scheme, pick, want in (("light", "dark", dark_paper), ("dark", "light", paper)):
                ctx, pg = new_page(scheme=scheme)
                # What <html> says at the moment <body> is created: the head script's work only.
                pg.add_init_script("""new MutationObserver((m, o) => { if (document.body) { window.__atBody = document.documentElement.dataset.theme || 'system'; o.disconnect(); } })
                  .observe(document, { childList: true, subtree: true });""")
                pg.click(f'[data-theme-pick="{pick}"]')
                got = [bg(pg), (store(pg) or {}).get("theme")]
                pg.reload(); pg.wait_for_selector("#main h2")
                got += [bg(pg), pg.evaluate("window.__atBody"), pressed(pg)]
                if got != [want, pick, want, pick, [pick]]:
                    fail(f"theme: {pick} under a {scheme} preference gave [bg, saved, bg after reload, at <body>, pressed] = {got}")
                if pick == "dark":
                    pg.click("#resetBtn")
                    contrast = pg.evaluate(DIALOG_CONTRAST)
                    if contrast < 2.5:
                        fail(f"theme: dark dialog against its dimmed backdrop is {contrast:.2f}:1, below 2.5:1")
                    pg.click("#resetYes")
                    if (store(pg) or {}).get("theme") != "dark" or bg(pg) != dark_paper:
                        fail(f"theme: a reset dropped the dark choice: saved {(store(pg) or {}).get('theme')}, bg {bg(pg)}")
                    with pg.expect_download() as dl:
                        pg.click("#backupBtn")
                    if json.loads(Path(dl.value.path()).read_text()).get("state", {}).get("theme") != "dark":
                        fail("theme: the backup does not carry the choice")
                    seen.append(f"dialog {contrast:.2f}:1")
                ctx.close()
            # A schema-1 state from before this setting: its cards stay, and it reads as System.
            ctx, pg = new_page(scheme="dark")
            cid = r1["items"][0]
            old = {"v": 1, "cards": {cid: {"reps": 2, "ease": 2.5, "interval": 6}}, "rounds": {}, "log": [], "streak": {"count": 0, "last": None, "grace": 2}}
            pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(old))})")
            pg.reload(); pg.wait_for_selector("#main h2")
            kept = (store(pg) or {}).get("cards", {}).get(cid, {}).get("interval")
            if kept != 6 or pressed(pg) != ["system"] or bg(pg) != dark_paper:
                fail(f"theme: an old state gave interval {kept}, pressed {pressed(pg)}, bg {bg(pg)}")
            ctx.close()
            print(f"theme: System follows both preferences; Light and Dark persist and apply before <body>; "
                  f"a reset keeps the choice; the backup carries it; {', '.join(seen)}")

        # 12 · contrast (PLAN-c-drill-dark.md A3): Today and every Learn tab, plates in their
        #      first state. Light is the baseline: a light fault is printed as pre-existing and
        #      left (the plan's out of scope); a dark fault fails.
        def contrast_checks() -> None:
            schemes = ("light", "dark") if cfg["palette_dark"] else ("light",)
            for scheme in schemes:
                ctx, pg = new_page(width=1440, height=1400, scheme=scheme, motion="reduce")
                low = [("today", *row) for row in pg.evaluate(CONTRAST, pg.locator("main").element_handle())]
                for r in rounds:
                    pg.click(f'button.navbtn[data-view="{r["id"]}"]')
                    pg.click(f'button.tab[data-view="{r["id"]}"][data-tab="learn"]')
                    low += [(r["id"], *row) for row in pg.evaluate(CONTRAST, pg.locator("main").element_handle())]
                ctx.close()
                for where, plate, words, k, floor in low:
                    msg = f"contrast {scheme}: {where} {plate} {words!r} is {k}:1, under {floor}:1"
                    fail(msg) if scheme == "dark" else print("pre-existing, " + msg)
                print(f"contrast {scheme}: {len(low)} texts under their floor, Today and {len(rounds)} Learn tabs")

        # 13 · idea addresses and the idea sheet (PLAN-c-drill-exam.md B2). Each map button
        #      scrolls to its idea and leaves the address; each idea opens in a sheet that shows
        #      what its Learn tab first shows and writes nothing; Esc closes it; the scrim, the
        #      sheet's text in dark, the fit at 390 and 360, and the 44 px hit areas.
        def ideas_checks() -> None:
            def learn(pg, rid: str) -> None:
                pg.click(f'button.navbtn[data-view="{rid}"]')
                pg.click(f'button.tab[data-view="{rid}"][data-tab="learn"]')

            def hits(pg, sel: str, where: str) -> int:
                bad, n = pg.evaluate(HIT_AREAS, sel)
                for name, w, h, what in bad:
                    fail(f"ideas: {where}: {name!r}, hit area {w} x {h}px: {what}")
                return n

            index = data.get("ideas")
            if not index:
                # A course without idea addresses shares the shell, and so its hit areas.
                areas = 0
                for w, h in ((1920, 1080), (390, 844)):
                    ctx, pg = new_page(width=w, height=h, motion="reduce")
                    learn(pg, r1["id"])
                    areas += hits(pg, CONTROLS, f"{w}px {r1['id']} learn")
                    ctx.close()
                print(f"ideas: none in this course; {areas} hit areas of 44px or more, none overlapping")
                return
            n_of = {r["id"]: i for i, r in enumerate(rounds, 1)}

            # A profile with cards and a log, so "writes nothing" is a claim about real data.
            ctx, pg = new_page(width=1920, height=1080, motion="reduce")
            cid, today = r1["items"][0], day(pg)
            seeded = {"v": 1, "cards": {cid: {"reps": 2, "ease": 2.5, "interval": 6, "due": today + 3, "lapses": 0, "last": today - 3}},
                      "rounds": {}, "log": [[today - 3, cid, 1, 1]], "streak": {"count": 1, "last": today - 3, "grace": 2}}
            pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(seeded))})")
            pg.reload(); pg.wait_for_selector("#main h2")
            before = keys(pg)
            first, moved = {}, 0
            for r in rounds:
                learn(pg, r["id"])
                first.update(pg.evaluate("() => Object.fromEntries([...document.querySelectorAll('#pane section.idea[data-idea]')]"
                                         ".map(s => [s.dataset.idea, s.innerHTML]))"))
                hash0 = pg.evaluate("location.hash")
                for b in pg.locator("#pane button.goto").all():
                    iid = b.get_attribute("data-goto")
                    b.click()
                    top, at_end, focus, hash1 = pg.evaluate("""id => [document.querySelector(`#pane section[data-idea="${id}"]`).getBoundingClientRect().top,
                        scrollY >= document.documentElement.scrollHeight - innerHeight - 1, document.activeElement.dataset.idea, location.hash]""", iid)
                    if not (abs(top - 16) <= 1 or (at_end and 0 <= top < 1080)) or focus != iid or hash1 != hash0:
                        fail(f"ideas: map button {iid}: idea top {top:.0f}px, focus {focus}, address {hash0} -> {hash1}")
                    moved += 1
            if set(first) != set(index):
                fail(f"ideas: the Learn tabs hold {len(first)} ideas, the index {len(index)}")
            areas = hits(pg, CONTROLS, f"1920px {rounds[-1]['id']} learn")   # the last round: r14 in C, r12 in DS

            # r03.divide: a pick in the sheet reads as the same pick in the Learn tab.
            if course == "c":     # the machine plates are the C drill's; the DS page has none
                learn(pg, "r03")
                fig = pg.locator('#pane figure.plate[data-plate="r03.divide"]')
                fig.locator('[data-act="pick"][data-v="17 % 5"]').click()
                in_learn = fig.locator(".readout").inner_text()
                pg.evaluate("Drill.openIdea('r03.divide')")
                sheet = pg.locator('#ideaDlg figure.plate[data-plate="r03.divide"]')
                sheet.locator('[data-act="pick"][data-v="17 % 5"]').click()
                if sheet.locator(".readout").inner_text() != in_learn:
                    fail(f"ideas: r03.divide's 17 % 5 reads {sheet.locator('.readout').inner_text()!r} in the sheet, {in_learn!r} in the Learn tab")
                areas += hits(pg, "#ideaClose", "1920px sheet")
                pg.keyboard.press("Escape")

            # Every idea, opened from Today over a scrolled page: the sheet shows the idea as its
            # Learn tab first drew it, names it, takes focus; Esc shuts it and puts the page back.
            pg.click('button.navbtn[data-view="today"]')
            pg.evaluate("window.scrollTo(0, 200)")
            y0 = pg.evaluate("scrollY")
            for iid, meta in index.items():
                ok, open_, where, body, focus = pg.evaluate("""id => { const ok = Drill.openIdea(id), s = document.querySelector('#ideaBody section.idea');
                    return [ok, ideaDlg.open, ideaWhere.textContent, s && s.innerHTML, document.activeElement.id]; }""", iid)
                r = rounds[n_of[meta["round"]] - 1]
                want_where = f"Idea {n_of[meta['round']]}.{meta['n']} · Round {n_of[meta['round']]}, {r['title']}"
                if cfg.get("teach"):     # the Learn tab rearranges an idea, so the sheet is held to the lesson's source
                    body, first[iid] = pg.evaluate("""id => { const t = document.createElement('template');
                        t.innerHTML = JSON.parse(document.getElementById('data').textContent).rounds.map(r => r.notes).join('');
                        const say = n => { const c = n.cloneNode(true); c.querySelectorAll('figure').forEach(f => f.replaceWith(' [' + f.dataset.plate + '] ')); return c.textContent.replace(/\\s+/g, ' '); };
                        return [say(document.querySelector('#ideaBody section.idea')), say(t.content.querySelector(`section.idea[data-idea="${id}"]`))]; }""", iid)
                if not (ok and open_) or body != first.get(iid) or where != want_where or focus != "ideaClose":
                    fail(f"ideas: sheet {iid}: opened {ok}/{open_}, header {where!r}, focus {focus!r}, "
                         f"{'same as' if body == first.get(iid) else 'NOT the same as'} its Learn tab")
                pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")   # read to the sheet's end
                pg.keyboard.press("Escape")
                # A close request fires "close" a task later: wait for it, up to a second.
                try:
                    pg.wait_for_function("!ideaDlg.open && ideaBody.children.length === 0", timeout=1000)
                except Exception:
                    pass
                left = pg.evaluate("[ideaDlg.open, ideaBody.children.length, scrollY]")
                if left != [False, 0, y0]:
                    fail(f"ideas: Esc on {iid} left [open, children, scrollY] = {left}, want [False, 0, {y0}]")
            if keys(pg) != before:
                fail("ideas: storage changed after the map buttons and every sheet")
            ctx.close()

            # The scrim in both themes, and every sheet's text in dark, where the sheet's
            # surface (--dialog) is not the Learn tab's: a dark fault fails, as in § 12.
            scrims, low = [], []
            for scheme in ("light", "dark"):
                ctx, pg = new_page(width=1440, height=1400, scheme=scheme, motion="reduce")
                pg.evaluate("Drill.openIdea('r03.divide')")
                k = pg.evaluate(DIALOG_CONTRAST, "ideaDlg")
                scrims.append(f"{scheme} {k:.2f}:1")
                if k < 2.5:
                    fail(f"ideas: the {scheme} sheet against its dimmed backdrop is {k:.2f}:1, under 2.5:1")
                pg.keyboard.press("Escape")
                if scheme == "dark":
                    for iid in index:
                        pg.evaluate("id => Drill.openIdea(id)", iid)
                        low += [(iid, *row) for row in pg.evaluate(CONTRAST, pg.locator("#ideaDlg").element_handle())]
                        pg.keyboard.press("Escape")
                ctx.close()
            for iid, plate, words, k, floor in low:
                fail(f"ideas: dark sheet {iid} {plate} {words!r} is {k}:1, under {floor}:1")

            # Narrow screens: each sheet inside the screen, nothing poking out of it, nothing
            # scrolling by itself, no sideways page scroll; then the hit areas at 390.
            for w in (390, 360):
                ctx, pg = new_page(width=w, height=844, motion="reduce")
                for iid in index:
                    pg.evaluate("id => Drill.openIdea(id)", iid)
                    m = pg.evaluate("""() => { const d = ideaDlg.getBoundingClientRect(), all = [...ideaDlg.querySelectorAll('*')];
                        return { left: d.left, right: d.right, over: document.documentElement.scrollWidth - innerWidth,
                                 out: all.filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.left < d.left - .5 || r.right > d.right + .5); })
                                         .map(e => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.split(' ')[0] : '')).slice(0, 3),
                                 scrollers: [ideaDlg, ...all].filter(e => /(auto|scroll)/.test(getComputedStyle(e).overflowX + getComputedStyle(e).overflowY)).length }; }""")
                    if m["left"] < 0 or m["right"] > w or m["over"] > 0 or m["out"] or m["scrollers"]:
                        fail(f"ideas: {w}px sheet {iid}: box {m['left']:.0f}..{m['right']:.0f}, sideways scroll {m['over']}px, "
                             f"poking out {m['out']}, {m['scrollers']} boxes scrolling by themselves")
                    pg.keyboard.press("Escape")
                if w == 390:
                    learn(pg, "r03")
                    areas += hits(pg, CONTROLS, "390px r03 learn")
                    pg.evaluate("Drill.openIdea('r03.divide')")
                    areas += hits(pg, "#ideaClose", "390px sheet")
                ctx.close()
            print(f"ideas: {moved} map buttons scroll to their idea and leave the address; {len(index)} sheets match "
                  f"their Learn tab at 1920 and fit 390 and 360; storage unchanged; scrim {', '.join(scrims)}; "
                  f"{len(low)} dark texts under their floor; {areas} hit areas of 44px or more, none overlapping")

        # 14 · mock papers (PLAN-c-drill-exam.md B3). Schema 2 takes a v1 profile and a v1
        #      backup with cards and log untouched, and the v1 page refuses to write over a v2
        #      state. A sitting keeps its answers and clock over a reload, never moves a card,
        #      scores right, empty and overruled boxes, submits at time-up on a tick and on
        #      load, and undoes within 6 s. Cover, paper and marking fit at four widths in both
        #      themes, with 44 px buttons and every text over its contrast floor.
        # 14b · blanks and programs marked by running them (PLAN-c-drill-exam.md B6). M2 whole,
        #      its program run; an equivalent form no list foresaw scores by running, a wrong one
        #      misses with its line and takes the override once; a program that does not compile
        #      gets no override; with the compiler stopped, blanks fall back to their forms and the
        #      program to your mark. Cards and log untouched throughout.
        def run_marking(papers: list) -> None:
            by = {p["id"]: p for p in papers}
            flat = lambda x: json.dumps(x, separators=(",", ":"))
            settle = lambda pg: pg.wait_for_function("!document.querySelector('[data-checking]')", timeout=60000)

            def sit(pg, pid: str, answers: dict) -> dict:
                pg.click(f'button.navbtn[data-view="{pid}"]')
                pg.click("#mockStart")
                for k, v in answers.items():
                    pg.fill(f'[data-part="{k}"]', v)
                pg.click("#mockSubmit"); settle(pg)
                return store(pg)["mocks"][pid]["sittings"][-1]

            def ran_text(pg, k: str) -> str:
                return pg.evaluate("k => { const b = [...document.querySelectorAll('.mp')].find(m => m.dataset.k === k); return b ? (b.querySelector('.ran') || {}).textContent || '' : null; }", k)

            ctx, pg = new_page()
            card, d = pg.evaluate("Drill.sched.card()"), day(pg)
            v1 = {"v": 1, "cards": {iid: {**card, "reps": 2, "interval": 6, "due": d + 2, "last": d - 4} for iid in r1["items"]},
                  "rounds": {}, "log": [[d - 4, iid, 1, 0] for iid in r1["items"]], "streak": {"count": 3, "last": d - 1, "grace": 2}}
            pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(v1))})")
            pg.reload(); pg.wait_for_selector("#main h2")
            done = []
            for p in papers:
                parts = [(f'{q["id"]}#{n}', x) for q in p["questions"] for n, x in enumerate(q["parts"])]
                last = sit(pg, p["id"], {k: x["a"] for k, x in parts})
                runs = {k for k, x in parts if x["t"] == "code"}
                if last["marks"] != p["marks"] or not pg.inner_text(".score").startswith(str(p["marks"])) \
                        or any(last["ran"].get(k, {}).get("v") != "match" for k in runs):
                    fail(f"run marking: {p['id']} with every box right scores {last['marks']}, ran {last['ran']}")
                done.append(f"{p['id']} {last['marks']}/{p['marks']}")
            st = store(pg)
            if flat(st["cards"]) != flat(v1["cards"]) or flat(st["log"]) != flat(v1["log"]):
                fail("run marking: a sitting moved a card or wrote to the log")

            # M1's blanks: an equivalent form no list foresaw, and a wrong one.
            m1 = by["m1"]
            eq, wrong = ("m1.power#0", "exp - i > 0"), ("m1.digits#0", "n / 100")
            last = sit(pg, "m1", dict([eq, wrong]))
            if last["ran"].get(eq[0], {}).get("v") != "match" or last["marks"] != 3 or "output matched" not in (ran_text(pg, eq[0]) or ""):
                fail(f"run marking: {eq[1]!r} for {eq[0]} is not marked right by running: {last['ran']}, {last['marks']} marks")
            r = last["ran"].get(wrong[0], {})
            if r.get("v") != "mismatch" or "line 1 expected 1 1 5 3, got 1 1 3 2" not in (ran_text(pg, wrong[0]) or ""):
                fail(f"run marking: {wrong[1]!r} for {wrong[0]} does not show its first wrong line: {r}, {ran_text(pg, wrong[0])!r}")
            ov = pg.locator(f'[data-self="{wrong[0]}"]')
            if ov.inner_text().strip().lower() != "mine is right — the check is wrong":
                fail(f"run marking: a mismatch offers {ov.inner_text()!r}")
            ov.click()
            if store(pg)["mocks"]["m1"]["sittings"][-1]["marks"] != 6:
                fail("run marking: the override on a mismatch does not give its marks")
            pg.click(f'[data-self="{wrong[0]}"]')
            if store(pg)["mocks"]["m1"]["sittings"][-1]["marks"] != 3:
                fail("run marking: taking the override back leaves its marks")

            # A program that does not compile: a miss, xcc's lines shown, no override.
            m2 = by["m2"]
            ck, cx = next((f'{q["id"]}#{n}', x) for q in m2["questions"] for n, x in enumerate(q["parts"]) if x["t"] == "code")
            last = sit(pg, "m2", {ck: "void squeeze(char *s, char c) {\n    s[0] = c\n}"})
            if last["ran"].get(ck, {}).get("v") != "compile" or last["marks"] != 0 or pg.locator(f'[data-self="{ck}"]').count() \
                    or "did not compile" not in (ran_text(pg, ck) or ""):
                fail(f"run marking: a program that does not compile gives {last['ran']}, {last['marks']} marks, or an override")
            st = store(pg)
            if flat(st["cards"]) != flat(v1["cards"]) or flat(st["log"]) != flat(v1["log"]):
                fail("run marking: a sitting moved a card or wrote to the log")
            ctx.close()

            # No compiler: Worker removed before the page loads.
            ctx, pg = new_page(init="delete window.Worker;")
            last = sit(pg, "m1", {eq[0]: eq[1], "m1.biggest#0": "v[big] < v[i]"})
            if last["marks"] != 3 or last["ran"] or "could not start its C compiler" not in (ran_text(pg, eq[0]) or "") \
                    or "accepted forms" not in (ran_text(pg, eq[0]) or ""):
                fail(f"run marking: with no compiler, M1 gives {last['marks']} marks (want 3, by forms), ran {last['ran']}, line {ran_text(pg, eq[0])!r}")
            last = sit(pg, "m2", {ck: cx["a"]})
            ov = pg.locator(f'[data-self="{ck}"]')
            if last["marks"] != 0 or ov.count() != 1 or "Mark it yourself" not in (ran_text(pg, ck) or "") or not pg.locator(".points li").count():
                fail(f"run marking: with no compiler, M2's program is not left to you with its points: {last['marks']} marks")
            else:
                ov.click()
                if store(pg)["mocks"]["m2"]["sittings"][-1]["marks"] != cx["marks"] or f"{cx['marks']} marks of those are yours to mark" not in pg.inner_text("main"):
                    fail("run marking: marking the program yourself does not give its marks, or the score does not say so")
            ctx.close()
            print(f"run marking: {', '.join(done)} with every box right; {eq[1]!r} scores by running, {wrong[1]!r} shows its line and "
                  f"takes the override once; a program that does not compile gets none; with no compiler, forms and your own mark")

        def mocks_checks() -> None:
            papers = data.get("mocks") or []
            if not papers:
                ctx, pg = new_page()
                if pg.evaluate("Drill.version") != ver or pg.is_visible("#navg-mocks") or pg.locator(".t-mock").count():
                    fail("mocks: a drill with no papers shows a Mock papers group or block")
                else:
                    print(f"mocks: no papers; schema {ver}, no group, no Today block")
                ctx.close()
                return
            p = papers[0]
            pid, P = p["id"], p["id"].upper()
            parts = [(f'{q["id"]}#{n}', part) for q in p["questions"] for n, part in enumerate(q["parts"])]
            kinds = {f'{q["id"]}#{n}': part["t"] for pp in papers for q in pp["questions"] for n, part in enumerate(q["parts"])}
            flat = lambda x: json.dumps(x, separators=(",", ":"))

            # A box by its kind (PLAN-ds-drill.md B5): a choice is ticked, a line picked, the
            # rest typed. Every value is the form the page stores: "1,3" for a choice.
            def put(pg, k: str, t: str, v: str) -> None:
                sel = f'[data-part="{k}"]'
                if t in ("mcq", "multi"):
                    for j in filter(None, v.split(",")):
                        pg.check(f'{sel}[value="{j}"]')
                elif t == "line":
                    pg.select_option(sel, v)
                else:
                    pg.fill(sel, v)

            def got(pg, k: str, t: str) -> str:
                if t in ("mcq", "multi"):
                    return pg.evaluate("k => [...document.querySelectorAll(`[data-part=\"${k}\"]:checked`)].map(x => x.value).join(',')", k)
                return pg.input_value(f'[data-part="{k}"]')

            def key(x: dict) -> str:
                return ",".join(map(str, x["a"])) if x["t"] == "multi" else str(x["a"])

            def clock(pg) -> int:
                m, sec = pg.inner_text("#mockClock").split(" ")[0].split(":")
                return int(m) * 60 + int(sec)

            def sit(pg, answers: dict) -> float:
                """Start the paper and fill the boxes. Returns the wall time of the start click:
                Playwright's installed clock keeps running in real time, so a paper's clock has
                lost as many seconds as the filling took (DS M1: 22 boxes, 3.5 s for half of them
                on a busy machine)."""
                pg.click(f'button.navbtn[data-view="{pid}"]')
                pg.click("#mockStart")
                t = time.monotonic()
                for k, v in answers.items():
                    put(pg, k, kinds[k], v)
                return t

            def v1_state(pg) -> dict:
                card, d = pg.evaluate("Drill.sched.card()"), day(pg)
                return {"v": 1, "cards": {iid: {**card, "reps": 2, "interval": 6, "due": d + 2, "last": d - 4} for iid in r1["items"]},
                        "rounds": {}, "log": [[d - 4, iid, 1, 0] for iid in r1["items"]], "streak": {"count": 3, "last": d - 1, "grace": 2}}

            # A v1 profile loads as v2; a v1 backup restores as v2; cards and log byte-identical.
            ctx, pg = new_page()
            v1 = v1_state(pg)
            pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(v1))})")
            pg.reload(); pg.wait_for_selector("#main h2")
            sit(pg, {})
            st = store(pg)
            if st["v"] != ver or flat(st["cards"]) != flat(v1["cards"]) or flat(st["log"]) != flat(v1["log"]) or list(st["mocks"]) != [pid]:
                fail(f"mocks: a v1 profile did not load as v{ver} with cards and log untouched: {flat(st)[:160]}")
            with tempfile.TemporaryDirectory() as tmp:
                bfile = Path(tmp) / "v1-backup.json"
                bfile.write_text(json.dumps({"app": cfg["slug"], "exported": "2026-12-01T00:00:00.000Z", "state": v1}))
                pg.set_input_files("#restoreFile", str(bfile))
                pg.wait_for_timeout(200)
            st = store(pg)
            if st["v"] != ver or flat(st["cards"]) != flat(v1["cards"]) or flat(st["log"]) != flat(v1["log"]) or st["mocks"] != {}:
                fail(f"mocks: a v1 backup did not restore as v{ver} with cards and log untouched: {flat(st)[:160]}")

            # The v1 page, the newest backup of this page that reads schema 1, on a v2 state.
            sit(pg, {parts[0][0]: "0" if kinds[parts[0][0]] in ("mcq", "multi") else "x"})
            v2raw = pg.evaluate(f"localStorage.getItem('{KEY}')")
            out = cfg["out"]
            old = next((b for b in sorted(out.parent.glob(f"{out.stem}.backup-*.html"), reverse=True)
                        if "SCHEMA_VERSION = 1;" in b.read_text(encoding="utf-8")), None)
            if not old and course != "c":
                # Only the C drill shipped a schema-1 page; another drill was born at schema 2.
                print(f"mocks: {out.name} never shipped at schema 1, so there is no v1 page to run against it")
            elif not old:
                fail(f"mocks: no schema-1 backup of {out.name} to test against")
            else:
                pg.goto(old.as_uri()); pg.wait_for_selector("#main h2")
                pg.click(f'button.navbtn[data-view="{r1["id"]}"]'); pg.click("#toQuiz"); run_through(pg, set())
                if "newer version" not in pg.text_content("#notice") or pg.evaluate(f"localStorage.getItem('{KEY}')") != v2raw:
                    fail(f"mocks: the v1 page {old.name} wrote over a v{ver} state, or showed no banner")
                else:
                    print(f"mocks: the v1 page {old.name} shows its banner and writes nothing")
            ctx.close()

            # A whole sitting: half the boxes, a reload at minute 40, the rest, submit. Blanks
            # take an alternative form with odd spacing, so both rules of their marking run.
            ctx, pg = new_page()
            v1 = v1_state(pg)
            pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(v1))})")
            pg.reload(); pg.wait_for_selector("#main h2")
            right = {k: (x["alt"][-1].replace(" ", "  ") if x["t"] in ("blank", "fix") and x.get("alt") else key(x)) for k, x in parts}
            half = dict(list(right.items())[:len(right) // 2])
            t_start = sit(pg, half)
            # Real seconds since Start, rounded up and one more for the read itself; a clock
            # that starts wrong by more than that still fails.
            lost = lambda: int(time.monotonic() - t_start) + 2
            if not p["mins"] * 60 - lost() <= clock(pg) <= p["mins"] * 60:
                fail(f"mocks: the clock starts at {pg.inner_text('#mockClock')!r}, not {p['mins']}:00")
            pg.clock.fast_forward(40 * 60 * 1000)
            pg.reload(); pg.wait_for_selector("#mockClock")
            kept = {k: got(pg, k, kinds[k]) for k in right}
            if any(kept[k] != half.get(k, "") for k in right):
                fail(f"mocks: answers after a reload are not the saved ones: {[k for k in right if kept[k] != half.get(k, '')][:3]}")
            if not (p["mins"] - 40) * 60 - 2 - lost() <= clock(pg) <= (p["mins"] - 40) * 60:
                fail(f"mocks: after 40 minutes and a reload the clock shows {pg.inner_text('#mockClock')!r}")
            if not 0 <= pg.evaluate("(() => { window.scrollTo(0, document.body.scrollHeight / 2); return document.querySelector('#mockClock').getBoundingClientRect().top; })()") <= 80:
                fail("mocks: the clock does not stay in view down the paper")
            for k, v in right.items():
                if k not in half:
                    put(pg, k, kinds[k], v)
            pg.click("#mockSubmit")
            pg.wait_for_function("!document.querySelector('[data-checking]')", timeout=60000)
            if not pg.inner_text(".score").startswith(str(p["marks"])):
                fail(f"mocks: every box right scores {pg.inner_text('.score')!r}, not {p['marks']}")
            st = store(pg)
            if flat(st["cards"]) != flat(v1["cards"]) or flat(st["log"]) != flat(v1["log"]):
                fail("mocks: a sitting moved a card or wrote to the log")

            # Undo: held while hovered, then it reopens the paper with its clock still running.
            pg.hover("#mockUndo"); pg.clock.run_for(8000)
            if not pg.is_visible("#mockUndo") or "paused" not in pg.inner_text("#mockUndo"):
                fail("mocks: the undo toast does not pause while hovered")
            pg.click("#undoBtn")
            if not pg.is_visible("#mockSubmit") or len(store(pg)["mocks"][pid]["sittings"]) != 0 or clock(pg) > (p["mins"] - 40) * 60:
                fail("mocks: Undo did not reopen the paper with its clock still running")
            pg.click("#mockSubmit"); pg.mouse.move(1, 1); pg.clock.run_for(6500)
            if pg.locator("#mockUndo").count() or len(store(pg)["mocks"][pid]["sittings"]) != 1:
                fail("mocks: the undo toast outlives 6 s, or the sitting did not stand")

            # Empty scores 0 and says sitting 2; a spacing-only miss scores after its override.
            sit(pg, {}); pg.click("#mockSubmit")
            if not pg.inner_text(".score").startswith("0") or "Sitting 2: you have seen these questions" not in pg.inner_text("main"):
                fail(f"mocks: an empty paper scores {pg.inner_text('.score')!r}, or sitting 2 is not named")
            k, x = next((k, x) for k, x in parts if x["t"] == "out" and " " in x["a"])
            sit(pg, {k: x["a"].replace(" ", "  ", 1)}); pg.click("#mockSubmit")
            pg.click(f'[data-self="{k}"]')
            last = store(pg)["mocks"][pid]["sittings"][-1]
            if last["marks"] != x["marks"] or last["self"] != [k] or not pg.inner_text(".score").startswith(str(x["marks"])) \
                    or f"of those {'is' if x['marks'] == 1 else 'are'} yours to mark" not in pg.inner_text("main"):
                fail(f"mocks: overruling {k} gives {last['marks']} marks and self {last['self']}, not {x['marks']} and [{k}]")
            pg.click(f'[data-self="{k}"]')
            if store(pg)["mocks"][pid]["sittings"][-1]["marks"] != 0:
                fail("mocks: taking an override back leaves its marks")

            # See it opens the question's idea in B2's sheet, over the marking.
            q0 = p["questions"][0]
            pg.click(f'[data-see="{q0["see"]}"]')
            if not pg.evaluate("document.getElementById('ideaDlg').open") or q0["see"] != pg.get_attribute("#ideaBody section.idea", "data-idea"):
                fail(f"mocks: See it does not open {q0['see']} in the idea sheet")
            pg.keyboard.press("Escape")

            # Time-up on a tick: the clock turns at 10 minutes left, and 0:00 submits what was saved.
            sit(pg, {k: x["a"]})
            pg.clock.fast_forward((p["mins"] - 9) * 60 * 1000)
            if "low" not in (pg.get_attribute("#mockClock", "class") or ""):
                fail("mocks: the clock does not turn with 10 minutes left")
            pg.clock.fast_forward(10 * 60 * 1000)
            pg.wait_for_selector(".score")
            last = store(pg)["mocks"][pid]
            if last["open"] is not None or last["sittings"][-1]["answers"] != {k: x["a"]} or f"Time ran out at {p['mins']}:00" not in pg.inner_text("main") \
                    or last["sittings"][-1]["submitted"] - last["sittings"][-1]["started"] != p["mins"] * 60000:
                fail("mocks: time-up on a tick did not submit what was saved, at the deadline")
            # Time-up on load: a paper opened 91 minutes ago and never closed. The clock is
            # paused and the page reloads on Today, so neither an interval nor the paper's own
            # first tick can submit it: only the check made on load can.
            pg.clock.pause_at(pg.evaluate("Date.now()"))
            pg.click('button.navbtn[data-view="today"]')
            pg.evaluate(f"""(() => {{ const s = JSON.parse(localStorage.getItem('{KEY}'));
                s.mocks['{pid}'].open = {{ started: Date.now() - {(p['mins'] + 1) * 60000}, answers: {{ '{k}': 'late' }} }};
                localStorage.setItem('{KEY}', JSON.stringify(s)); }})()""")
            pg.reload(); pg.wait_for_selector("#main h2")
            last = store(pg)["mocks"][pid]
            if last["open"] is not None or last["sittings"][-1]["answers"] != {k: "late"} or f"Time is up on {P}" not in pg.text_content("#notice"):
                fail("mocks: time-up on load did not submit what was saved, with a banner")
            n_sat = len(last["sittings"])
            if f"{max(x['marks'] for x in last['sittings'])}/{p['marks']}" not in pg.inner_text(f'button.navbtn[data-view="{pid}"]'):
                fail("mocks: the nav chip does not show the best score")
            ctx.close()
            print(f"mocks: v1 profile and backup migrate; {n_sat} sittings: all right {p['marks']}, empty 0, an override, "
                  f"undo held and expired, time-up on a tick and on load; cards and log untouched")
            # run_marking names the C papers' own boxes; guard.test.js runs a DS sitting's code boxes.
            if cfg.get("cc") and course == "c":
                run_marking(papers)

            # Cover, paper and marking at four widths in both themes, for every paper. A paper
            # with a program gets a wrong blank and a program that does not compile, so the
            # run lines and xcc's error block are on the marking that is measured.
            schemes = ("light", "dark") if cfg["palette_dark"] else ("light",)
            seen = 0
            for p in papers:
              pid = p["id"]
              parts = [(f'{q["id"]}#{n}', part) for q in p["questions"] for n, part in enumerate(q["parts"])]
              odd = {k: ("void squeeze(char *s, char c) {\n    s[0] = c\n}" if x["t"] == "code" else "0")
                     for k, x in parts if x["t"] in ("blank", "code", "fix", "mcq", "multi")} if any(x["t"] == "code" for _, x in parts) else {}
              for scheme in schemes:
                for width in (1920, 1366, 390, 360):
                      ctx, pg = new_page(width=width, height=1000, scheme=scheme, motion="reduce")
                      views, lay, low = [], [], []

                      def look(view: str) -> None:
                          views.append(view)
                          lay.append(pg.evaluate(LAYOUT))
                          low.extend((view, *row) for row in pg.evaluate(CONTRAST, pg.locator("main").element_handle()))
                      pg.click(f'button.navbtn[data-view="{pid}"]'); look("cover")
                      pg.click("#mockStart"); look("paper")
                      for kk, xx in parts[:4]:
                          put(pg, kk, xx["t"], "1")
                      for kk, v in odd.items():
                          put(pg, kk, kinds[kk], v)
                      pg.click("#mockSubmit")
                      pg.wait_for_function("!document.querySelector('[data-checking]')", timeout=60000)
                      look("marking")
                      for view, l in zip(views, lay):
                          if l["over"] > 0 or l["scrollers"]:
                              fail(f"mocks {scheme} {width}: {view} scrolls sideways by {l['over']}px or has scrolling boxes {l['scrollers']}")
                          if width == 1920 and l["fill"] < .9:
                              fail(f"mocks {scheme} 1920: {view} fills {l['fill']:.0%} of main")
                      bad, n = pg.evaluate(HIT_AREAS, ".paper button")
                      for name, w, h, what in bad:
                          fail(f"mocks {scheme} {width}: {name!r}, hit area {w} x {h}px: {what}")
                      for view, plate, words, kk, floor in low:
                          fail(f"mocks {scheme} {width}: {view} {words!r} is {kk}:1, under {floor}:1")
                      seen += n
                      ctx.close()
            print(f"mocks: cover, paper and marking of {len(papers)} papers at 1920, 1366, 390 and 360 in {len(schemes)} themes; {seen} buttons measured")


        # 15 · idea links from the cards (PLAN-c-drill-exam.md B4). A miss in review shows one
        #      line naming the card's idea; See opens that idea in the sheet; keys pressed in
        #      the sheet answer nothing under it; Esc gives back the same feedback with focus
        #      on See, and Enter goes on with the session. The stubborn list and the session's
        #      missed list open each card's idea too. Java has no ideas and keeps its lesson buttons.
        def see_checks() -> None:
            index = data.get("ideas")
            # One card of each kind, from round 3 on, where ideas and cards are many; a
            # course with fewer rounds (the Linux skeleton) takes its first of each kind.
            picks = [next((i for i, it in items.items() if it["t"] == k and it["round"] >= "r03"), None)
                     or next(i for i, it in items.items() if it["t"] == k)
                     for k in sorted({it["t"] for it in items.values()})]
            ctx, pg = new_page(width=1920, height=1080, motion="reduce")
            today = day(pg)
            seeded = {"v": 1, "rounds": {}, "log": [], "streak": {"count": 0, "last": None, "grace": 2},
                      "cards": {i: {"reps": 3, "ease": 1.3, "interval": 1, "due": today, "lapses": 4, "last": today - 1} for i in picks}}
            pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(seeded))})")
            pg.reload(); pg.wait_for_selector("#main h2")
            stub = pg.locator(".t-stub .missed li")
            if not index:
                if pg.locator("#main [data-see]").count() or "lesson" not in stub.first.text_content():
                    fail("see: a course with no ideas shows an idea link, or lost its lesson button, on Today")
                pg.click('button[data-view="review"]')
                pg.wait_for_selector("#ans")
                answer(pg, right=False, peek=lambda k: pg.locator("#fbHost [data-see]").count() and fail("see: Java feedback shows an idea link"))
                ctx.close()
                print("see: none in this course; Today keeps its lesson buttons and feedback shows no idea link")
                return
            # Today's stubborn list: one See per card, naming the card's own idea.
            on_today = [(b.get_attribute("data-see"), b.text_content()) for b in pg.locator(".t-stub .missed [data-see]").all()]
            want = sorted(items[i]["see"] for i in picks)
            if sorted(s for s, _ in on_today) != want or not all(t.startswith("See idea ") for _, t in on_today):
                fail(f"see: the stubborn list links {on_today}, want {want}")
            before = keys(pg)
            pg.locator(".t-stub .missed [data-see]").first.click()
            shown = pg.evaluate("[ideaDlg.open, ideaBody.querySelector('section.idea')?.dataset.idea]")
            if shown != [True, on_today[0][0]]:
                fail(f"see: the stubborn list's first See opened {shown}")
            pg.keyboard.press("Escape")
            pg.wait_for_function("!ideaDlg.open")
            if keys(pg) != before:
                fail("see: opening an idea from the stubborn list changed storage")

            checked = []
            def peek(kind: str) -> None:
                iid = pg.locator("#ans").get_attribute("data-item")
                if pg.locator("#ans").get_attribute("data-rep") != "0":
                    return
                b = pg.locator("#fbHost [data-see]")
                meta = index[items[iid]["see"]]
                if b.count() != 1 or b.get_attribute("data-see") != items[iid]["see"] or meta["title"] not in pg.locator("#fbHost").inner_text():
                    fail(f"see: {iid} feedback links {[x.get_attribute('data-see') for x in b.all()]}, want {items[iid]['see']} with its title")
                    return
                n_log = len(store(pg)["log"])
                b.click()
                shown = pg.evaluate("[ideaDlg.open, ideaBody.querySelector('section.idea')?.dataset.idea, document.activeElement.id]")
                if shown != [True, items[iid]["see"], "ideaClose"]:
                    fail(f"see: {iid}: See opened {shown}")
                # Keys that would answer, mark or move on under the sheet. Enter last: it presses Close.
                for k in ("1", "g", "G", "m", "M", "Enter"):
                    pg.keyboard.press(k)
                try:
                    pg.wait_for_function("!ideaDlg.open", timeout=1000)
                except Exception:
                    fail(f"see: {iid}: Enter in the sheet did not press its Close")
                    pg.keyboard.press("Escape")
                moved = pg.evaluate("[document.querySelector('#ans')?.dataset.item, !!document.querySelector('#fbHost [data-see]')]")
                if moved != [iid, True] or len(store(pg)["log"]) != n_log:
                    fail(f"see: {iid}: keys pressed in the sheet reached the card under it: "
                         f"[card, feedback] = {moved}, log {n_log} -> {len(store(pg)['log'])}")
                    return
                b.click()
                pg.keyboard.press("Escape")
                pg.wait_for_function("!ideaDlg.open && ideaBody.children.length === 0", timeout=1000)
                after = pg.evaluate("[document.querySelector('#ans')?.dataset.item, document.activeElement.dataset.see, !!document.querySelector('#nextQ, #gotIt')]")
                if after != [iid, items[iid]["see"], True] or len(store(pg)["log"]) != n_log:
                    fail(f"see: {iid}: after the sheet [card, focus, buttons] = {after}, log {n_log} -> {len(store(pg)['log'])}")
                checked.append(kind)
            pg.click('button[data-view="review"]')
            pg.wait_for_selector("#ans")
            while pg.locator("#ans").count():
                rep0 = pg.locator("#ans").get_attribute("data-rep") == "0"
                answer(pg, right=not rep0, peek=peek)
            # The end of the session: each card missed, with its idea.
            end = sorted(b.get_attribute("data-see") for b in pg.locator(".missed [data-see]").all())
            if end != want:
                fail(f"see: the session's missed list links {end}, want {want}")
            if len(pg.locator(".missed li").all()) != len(picks):
                fail("see: the session's missed list does not hold one line per missed card")
            pg.locator(".missed [data-see]").last.click()
            if pg.evaluate("ideaBody.querySelector('section.idea')?.dataset.idea") != pg.locator(".missed [data-see]").last.get_attribute("data-see"):
                fail("see: the missed list's See opened another idea")
            pg.keyboard.press("Escape")
            ctx.close()
            # At 390 px the feedback with its link stays inside the screen.
            ctx, pg = new_page(width=390, height=844, motion="reduce")
            pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(seeded))})")
            pg.reload(); pg.wait_for_selector("#main h2")
            pg.click('button[data-view="review"]')
            pg.wait_for_selector("#ans")
            over = []
            answer(pg, right=False, peek=lambda k: over.append(pg.evaluate("document.documentElement.scrollWidth - innerWidth")))
            if over != [0]:
                fail(f"see: at 390 px a miss's feedback scrolls sideways by {over}px")
            ctx.close()
            print(f"see: {len(items)} cards carry a see; {len(picks)} misses in review ({', '.join(sorted(checked))}) each "
                  f"open their idea, answer nothing from the sheet, and return to the same feedback; "
                  f"the stubborn and missed lists link the same {len(want)} ideas; 390 px holds")

        # 17 · the teacher (PLAN-c-teacher.md): every round read as a learner reads it. A stop holds
        #      the rest of its idea; an answer opens the next part and is kept over a reload; an
        #      idea's cards schedule exactly as the Quiz tab schedules them; no word of a lesson is
        #      lost; each round, fully open, holds its contrast, its fit and its 44 px targets.
        def teach_checks() -> None:
            if not cfg.get("teach"):
                if "quizhost" in PAGE.read_text(encoding="utf-8"):
                    fail("teach: a course without the teacher ships its code")
                return
            index = data["ideas"]
            learn = lambda pg, rid: (pg.click(f'button.navbtn[data-view="{rid}"]'), pg.click(f'button.tab[data-view="{rid}"][data-tab="learn"]'))
            LOST = """rid => { const src = document.createElement('template'), D = JSON.parse(document.getElementById('data').textContent);
              src.innerHTML = D.rounds.find(r => r.id === rid).notes; const bad = [];
              const words = n => { const c = n.cloneNode(true); c.querySelectorAll('figure').forEach(f => f.remove());
                const w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT), out = []; while (w.nextNode()) out.push(...w.currentNode.data.split(/\\s+/).filter(Boolean)); return out; };
              for (const s of src.content.querySelectorAll('section.idea')) {
                const now = document.querySelector(`#pane section[data-idea="${s.dataset.idea}"]`), have = {};
                words(now).forEach(x => { have[x] = (have[x] || 0) + 1; });
                const gone = words(s).filter(x => !/^\\d+\\.$/.test(x) && !(have[x]-- > 0));
                if (gone.length || s.querySelectorAll('figure').length !== now.querySelectorAll('figure').length) bad.push([s.dataset.idea, gone.slice(0, 6)]);
              }
              return bad; }"""
            # (a) every round, every stop, every card, through the real controls, on one profile
            ctx, pg = new_page(width=1366, height=768, motion="reduce")
            t = day(pg)
            stops = right = 0
            for r in rounds:
                learn(pg, r["id"])
                for sec in pg.locator("#pane section.idea").all():
                    iid = sec.get_attribute("data-idea")
                    n = sec.locator(".turn").count()
                    mine = [c for c in r["items"] if items[c]["see"] == iid]
                    for k in range(n):
                        box = sec.locator(".turn").nth(k)
                        shown = sec.locator(".turn:not([hidden])").count()
                        if shown != k + 1 or not sec.locator(".held").is_visible() or box.locator(".ans").is_visible():
                            fail(f"teach: {iid} stop {k + 1}: {shown} stops showing, or its answer shows before you give one")
                        if sec.locator(".quizhost").count() and sec.locator(".quizhost").is_visible():
                            fail(f"teach: {iid}: the quiz shows before stop {k + 1} is answered")
                        outs = "\n".join(o.text_content().rstrip("\n") for o in box.locator("pre.out").all())
                        how = stops % 3 if outs else 1 + stops % 2
                        y0 = pg.evaluate("scrollY")
                        if how == 2:
                            box.locator("[data-t=skip]").click()
                        else:
                            box.locator("textarea").fill(outs if how == 0 else "not this")
                            box.locator("[data-t=check]").click()
                        want = "seen" if how == 2 or not outs else "ok" if how == 0 else "no"
                        if want not in box.get_attribute("class").split() or not box.locator(".ans").is_visible():
                            fail(f"teach: {iid} stop {k + 1}: answered {['right', 'wrong', 'skip'][how]}, box reads {box.get_attribute('class')!r}")
                        stops += 1; right += how == 0
                        if store(pg)["read"].get(iid) != k + 1:
                            fail(f"teach: {iid}: {k + 1} stops open, {store(pg)['read'].get(iid)} saved")
                    if sec.locator(".held").is_visible():
                        fail(f"teach: {iid}: still held after its last stop")
                    if n and mine and "on" not in sec.locator(".quizhost").get_attribute("class").split():
                        fail(f"teach: {iid}: its last stop did not open its quiz")
                    if sec.locator(".quizhost").count() and "on" not in sec.locator(".quizhost").get_attribute("class").split():
                        sec.locator(".quizhost .btn").first.click()
                    run_through(pg, set(mine[:1]))
                    if [c for c in mine if c not in store(pg)["cards"]]:
                        fail(f"teach: {iid}: its quiz left {[c for c in mine if c not in store(pg)['cards']]} unscheduled")
                s = store(pg)
                if [c for c in r["items"] if c not in s["cards"]] or not s["rounds"].get(r["id"], {}).get("learned"):
                    fail(f"teach: {r['id']}: read to the end, but a card is unscheduled or the round is not marked learned")
                for i, d in pg.evaluate(LOST, r["id"]):
                    fail(f"teach: {i} lost {d}")
                left = pg.evaluate("[...document.querySelectorAll('#pane button.goto small')].map(x => x.textContent).filter(x => x !== 'Done' && x !== 'Read only')")
                if left:
                    fail(f"teach: {r['id']}: the list still says {left} at the end")
            s = store(pg)
            if len(s["cards"]) != len(items) or len(s["log"]) != len(items) or any(c["due"] != t + 1 for c in s["cards"].values()) or any(e[3] for e in s["log"]):
                fail(f"teach: {len(s['cards'])} cards and {len(s['log'])} log entries after every lesson, want {len(items)} of each, all due tomorrow")
            # (b) a reload keeps the place, and going again moves nothing
            before = keys(pg)
            learn(pg, "r01")
            pg.reload(); pg.wait_for_selector("#pane section.idea")
            if pg.locator("#pane .held:visible").count() or pg.locator("#pane .turn .said:visible").count():
                fail("teach: a reload closed an opened idea, or repeats its verdicts")
            pg.locator("#pane .quizhost .btn").first.click()
            run_through(pg, set(items))
            if keys(pg) != before:
                fail("teach: practising a scheduled idea changed saved state")
            ctx.close()
            print(f"teach: {len(rounds)} rounds, {stops} stops ({right} answered right), {len(items)} cards scheduled once each, no word lost")

            # A lever pressed by key moves its machine and leaves the open card alone. Only the C course has machines.
            if course == "c":
                ctx, pg = new_page(width=1366, height=768, motion="reduce")
                learn(pg, "r01")
                sec = pg.locator('#pane section[data-idea="r01.byte"]')
                while sec.locator(".turn:visible [data-t=skip]:visible").count():
                    sec.locator(".turn:visible [data-t=skip]:visible").first.click()
                lever = sec.locator(".lever").first
                was = lever.get_attribute("aria-checked")
                lever.focus()
                pg.keyboard.press("Enter")
                if lever.get_attribute("aria-checked") == was or sec.locator("#nextQ").count() or store(pg)["cards"]:
                    fail("teach: Enter on a lever did not move it, or reached the open card")
                ctx.close()

            # (c) a profile from before the teacher, and one with a broken read record
            r1_ideas = [i for i in index if i.startswith(r1["id"] + ".")]
            for label, extra in (("no read", {}), ("a list", {"read": [1]}), ("junk", {"read": dict(zip(r1_ideas, ("x", 99, -4)))})):
                ctx, pg = new_page(width=1366, height=768, motion="reduce")
                cid = r1["items"][0]
                old = {"v": 2, "cards": {cid: {"reps": 2, "ease": 2.5, "interval": 6, "due": t + 3, "lapses": 1, "last": t - 3}}, "rounds": {},
                       "log": [[t - 3, cid, 1, 1]], "streak": {"count": 1, "last": t - 3, "grace": 2}, "mocks": {}, **extra}
                pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(old))})")
                pg.goto(PAGE.as_uri() + "#r01"); pg.reload(); pg.wait_for_selector("#pane section.idea")
                pg.locator("#pane .turn:visible [data-t=skip]").first.click()
                s = store(pg)
                if s["cards"] != old["cards"] or s["log"] != old["log"] or s["streak"] != old["streak"] or not isinstance(s.get("read"), dict):
                    fail(f"teach: a state with {label} lost history when a stop was answered")
                ctx.close()

            # (d) every round fully open: contrast, fit, targets
            full = {"v": 2, "cards": {}, "rounds": {}, "log": [], "streak": {"count": 0, "last": None, "grace": 2}, "mocks": {}, "read": {i: 99 for i in index}}
            for w, h, scheme in ((1920, 1400, "light"), (1366, 1400, "dark"), (390, 2600, "light"), (360, 2600, "dark")):
                for opened in (True, False):
                    ctx, pg = new_page(width=w, height=h, scheme=scheme, motion="reduce")
                    if opened:
                        pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(full))})")
                        pg.reload(); pg.wait_for_selector("#main h2")
                    for r in rounds:
                        learn(pg, r["id"])
                        where = f"teach: {w}px {scheme} {r['id']}{' open' if opened else ''}"
                        for plate, words, k, floor in pg.evaluate(CONTRAST, pg.locator("main").element_handle()):
                            if plate == "page" or scheme == "dark":
                                fail(f"{where}: {words!r} is {k}:1, under {floor}:1")
                        m = pg.evaluate(LAYOUT)
                        if m["over"] > 0 or m["scrollers"]:
                            fail(f"{where}: {m['over']}px sideways, scrolling boxes {m['scrollers'][:3]}")
                        cut = pg.evaluate("""() => [...document.querySelectorAll('#pane section.idea *:not(svg *)')].filter(e => { const s = e.closest('section').getBoundingClientRect(), b = e.getBoundingClientRect();
                            return b.width && (b.right > s.right + .5 || b.left < s.left - .5 || (e.tagName === 'TEXTAREA' && e.scrollHeight > e.clientHeight + 2)); }).slice(0, 3).map(e => e.outerHTML.slice(0, 80))""")
                        if cut:
                            fail(f"{where}: poking out of its idea, or cut: {cut}")
                        if not opened or r is r1:
                            for name, bw, bh, what in pg.evaluate(HIT_AREAS, "#pane .btn:not([disabled]), #pane button.goto, #pane textarea, #toRounds")[0]:
                                fail(f"{where}: {name!r} {bw} x {bh}px: {what}")
                    ctx.close()
            print(f"teach: {len(rounds)} rounds closed and fully open at 1920, 1366, 390 and 360px: contrast, fit and targets checked")

        # 16 · code checks (PLAN-c-drill-exam.md B5). In Chrome: Playwright's own Chromium
        #      kills the tab on any WebAssembly trap, and a wrong answer can trap (B1).
        def cc_checks() -> None:
            raw = {i["id"]: i for r in B.content(course).ROUNDS for i in r["items"]}

            def seed(pg, ids: list[str], log: list | None = None) -> int:
                today = day(pg)
                st = {"v": ver, "rounds": {}, "log": log or [], "streak": {"count": 0, "last": None, "grace": 2}, "mocks": {},
                      "cards": {i: {"reps": 2, "ease": 2.5, "interval": 3, "due": today - k, "lapses": 0, "last": today - 3}
                                for k, i in enumerate(ids)}}
                pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(st))})")
                pg.reload(); pg.wait_for_selector("#main h2")
                pg.click('button[data-view="review"]'); pg.wait_for_selector("#ans")
                return today

            code = [i for i, it in items.items() if it["t"] == "code"]
            if not cfg.get("cc"):
                ctx, pg = new_page()
                seed(pg, code[:1])
                shown = pg.evaluate("[!!document.getElementById('cc'), !!window.Drill.cc, !!document.querySelector('#runIt'), !!document.querySelector('#reveal')]")
                if shown != [False, False, False, True] or any("test" in items[i] for i in code):
                    fail(f"cc: a course with no compiler shows [bundle, Drill.cc, Run, Show model answer] = {shown}")
                ctx.close()
                print("cc: off in this course; no bundle, and a code card shows only Show model answer")
                return

            chrome = pw.chromium.launch(channel="chrome")
            # (a) every case through the page's own splice, worker and grading, as cc.test.js runs them under node
            # A self-marked card (CC_SELF) carries no test in the page; cc.test.js proves xcc still fails it.
            cases = [c for c in cc_cases(data, raw) if c["answer"] is None or c.get("test") or "test" in items[c["id"].split("~")[0]]]
            if course == "ds":
                # The DS list is proved here as cc_content proves the C list: each "same" prints
                # `expect` under gcc with the sanitizers and under clang; each "blind" card is named.
                for k, kind in CC_SURVIVORS_DS.items():
                    c = next((c for c in cases if c["id"] == k), None)
                    if c is None:
                        fail(f"cc: CC_SURVIVORS_DS names {k}, which is not a case")
                    elif kind == "blind":
                        if k.split("~")[0] not in B.CC_BLIND_DS:
                            fail(f"cc: {k} is blind, but its card is not in build_drill.CC_BLIND_DS, so the page does not say so")
                    else:
                        for cc, san in (("gcc", True), ("clang", False)):
                            st, err, out, rc = build_run(cc, c["src"], stdin=c["stdin"], sanitize=san, args=c["args"])
                            if st or rc or norm(out) != norm(c["expect"]):
                                fail(f"cc: {k} is listed as an equivalent answer, but {cc}{' +sanitizers' if san else ''} "
                                     + (f"does not compile it: {err.strip()[:200]}" if st else f"exits {rc}, printing {out!r}"))
            ctx, pg = new_page(on=chrome)
            before = keys(pg)
            got = pg.evaluate("""async cases => {
              const items = JSON.parse(document.getElementById('data').textContent).items, out = [];
              // A check that never answers is a fault to report, not a run to wait on for ever.
              const guard = p => Promise.race([p, new Promise(ok => setTimeout(() => ok({ verdict: 'hung', phase: 'hung', code: null, err: '', out: '', ms: 10000 }), 10000))]);
              for (const c of cases) {
                if (c.answer === null) {
                  const r = await guard(Drill.cc.run({ src: c.src }));
                  out.push([c.id, r.phase === 'ok' && r.code === 0 && r.out.trim() === c.expect ? 'match' : r.phase + ' ' + r.code + ' ' + r.err.trim().split('\\n')[0], r.ms]);
                } else {
                  const r = await guard(Drill.checkCode(c.test ? { test: c.test, expect: c.expect } : items[c.id.split('~')[0]], c.answer));
                  out.push([c.id, r.verdict, r.ms]);
                }
              }
              return out;
            }""", cases)
            want = {c["id"]: c["want"] for c in cases}
            bad = [(k, v) for k, v, _ in got if (v == "match") != (want[k] == "match")]
            for k, v in bad:
                fail(f"cc: in the page, {k} gave {v!r}; it should {want[k]}")
            probe = {k: v for k, v, _ in got if k.startswith("probe.")}
            if not probe.get("probe.heap-overrun", "").startswith("ok 134 heap check: a write past the end") \
                    or not probe.get("probe.double-free", "").startswith("ok 134 heap check: free()") \
                    or not probe.get("probe.endless", "").startswith("timeout"):
                fail(f"cc: the probes gave {probe}")
            if keys(pg) != before:
                fail("cc: checking answers outside a review changed storage")
            ms = sorted(m for _, v, m in got if not v.startswith("timeout"))
            ctx.close()
            print(f"cc: in Chrome, {len(cases)} programs graded as they should be ({sum(v == 'match' for v in want.values())} match, "
                  f"the rest miss); a check took {ms[len(ms) // 2]} ms median, {ms[-1]} ms worst, the first one's start-up included, "
                  f"the {sum(v.startswith('timeout') for _, v, _ in got)} stopped at 3 s left out; storage untouched")

            # (b) a review through the real controls: a right answer, a wrong one, one overridden, one endless
            cp = CC_PICKS[course]
            picks = {cp["right"]: "right", cp["next"]: "next", cp["override"]: "override", cp["endless"]: "endless"}
            ctx, pg = new_page(on=chrome)
            today = seed(pg, list(picks))
            cards0 = store(pg)["cards"]
            pg.evaluate("window.__pings = 0; const b = document.createElement('button'); b.id = 'ping'; b.textContent = 'ping';"
                        "b.style.cssText = 'position:fixed;left:0;bottom:0;width:60px;height:44px;z-index:9';"
                        "b.onclick = () => window.__pings++; document.body.appendChild(b);")
            done, stop_ms = [], None
            while pg.locator("#ans").count():
                iid = pg.get_attribute("#ans", "data-item")
                first = pg.get_attribute("#ans", "data-rep") == "0"
                how = picks[iid] if first else "right"
                it = raw[iid]
                text = {"right": it["a"], "endless": "while (1)\n    ;"}.get(how) or mutant(it["a"], FLIP)
                n_log = len(store(pg)["log"])
                pg.fill("#codeIn", text)
                t1 = __import__("time").monotonic()
                pg.click("#runIt")
                if how == "endless":
                    for _ in range(5):
                        pg.wait_for_timeout(300)
                        pg.click("#ping")
                pg.wait_for_selector("#fbHost .fb", timeout=10000)
                if how == "endless":
                    stop_ms = round((__import__("time").monotonic() - t1) * 1000)
                    if pg.evaluate("window.__pings") != 5 or "Stopped after 3 s" not in pg.inner_text("#fbHost"):
                        fail(f"cc: an endless loop: {pg.evaluate('window.__pings')} of 5 clicks answered, feedback {pg.inner_text('#fbHost')[:120]!r}")
                fb = pg.inner_text("#fbHost .fb")
                if pg.is_visible("#reveal"):
                    fail(f"cc: {iid}: Show model answer is still on screen after the verdict, with the model answer under it")
                if first:
                    expect_title = {"right": "OUTPUT MATCHED", "next": "DOES NOT MATCH", "override": "DOES NOT MATCH", "endless": "DID NOT FINISH"}[how]
                    if expect_title not in fb.upper():
                        fail(f"cc: {iid} ({how}) shows {fb[:160]!r}")
                    # Every verdict opens the program that ran, with the answer in it: the card's text
                    # may describe data that only the test holds.
                    folds = pg.locator("#fbHost details.check")
                    if folds.count() != 1 or text.split("\n")[0].strip() not in folds.first.text_content():
                        fail(f"cc: {iid} ({how}) shows {folds.count()} test programs, want 1 with the answer in it")
                    if how == "right":
                        # Run again after the verdict is practice: it reports and records nothing.
                        pg.fill("#codeIn", "count = 99;")
                        pg.click("#runIt")
                        pg.wait_for_function("document.getElementById('ccStatus').textContent.startsWith('Practice run')", timeout=10000)
                    if how == "override":
                        pg.click("#override")
                    else:
                        pg.click("#nextQ")
                    log = store(pg)["log"]
                    ok = 1 if how in ("right", "override") else 0
                    if len(log) != n_log + 1 or log[-1] != [today, iid, ok, 1, "r"]:
                        fail(f"cc: {iid} ({how}) logged {log[n_log:]}, want [[{today}, {iid!r}, {ok}, 1, 'r']]")
                    done.append(iid)
                else:
                    pg.click("#nextQ")
                    if len(store(pg)["log"]) != n_log:
                        fail(f"cc: a repeat of {iid} wrote to the log")
                pg.wait_for_timeout(50)
            cards1 = store(pg)["cards"]
            for iid, how in picks.items():
                c0, c1, ok = cards0[iid], cards1[iid], how in ("right", "override")
                if c1["reps"] != (c0["reps"] + 1 if ok else 0) or c1["lapses"] != c0["lapses"] + (0 if ok else 1) or c1["last"] != today:
                    fail(f"cc: {iid} ({how}) card went {c0} -> {c1}")
            if sorted(done) != sorted(picks) or set(cards1) != set(picks):
                fail(f"cc: the review answered {done}; cards {sorted(cards1)}")
            pg.click('button[data-view="today"]'); pg.wait_for_selector(".stats")
            row = pg.locator(".stats tr", has_text="Write code").inner_text()
            if "2 / 4 checked by running · — self-marked" not in row:
                fail(f"cc: Today's code row reads {row!r}")
            ctx.close()
            # At least 3 s proves the limit waited; 10 s is loose on purpose: four verifier runs at
            # once on this machine took 16 s, and the page's own "Stopped after 3 s" is checked above.
            if stop_ms is None or not 3000 <= stop_ms <= 10000:
                fail(f"cc: the endless loop stopped after {stop_ms} ms")
            print(f"cc: a review of 4 code cards: a match, a miss, a mismatch overridden once and an endless loop stopped "
                  f"{stop_ms} ms after Run with all 5 clicks made meanwhile answered; each logged once with 'r', "
                  f"repeats and a practice run logged nothing; Today reads {row.split(chr(9))[1]!r}")

            # (c) the compiler cannot start: the card falls back to marking yourself, and says why
            ctx, pg = new_page(on=chrome, init="delete window.Worker")
            today = seed(pg, [cp["right"]])
            pg.fill("#codeIn", raw[cp["right"]]["a"])
            pg.click("#runIt")
            pg.wait_for_selector("#gotIt")
            said = pg.inner_text("#fbHost .fb")
            folds = pg.locator("#fbHost details.check")
            if folds.count() != 1 or "The program the model answer ran in" not in folds.first.text_content() \
                    or raw[cp["right"]]["a"].split("\n")[0].strip() not in folds.first.text_content():
                fail(f"cc: a self-marked card shows {folds.count()} test programs under the model answer, want 1")
            pg.keyboard.press("g")
            log = store(pg)["log"]
            if "could not start its C compiler here: this browser has no Web Workers. Mark yourself." not in said or log != [[today, cp["right"], 1, 1, "s"]]:
                fail(f"cc: with no Worker the card said {said[:160]!r} and logged {log}")
            pg.click('button[data-view="today"]'); pg.wait_for_selector(".stats")
            row = pg.locator(".stats tr", has_text="Write code").inner_text()
            if "— checked by running · 1 / 1 self-marked" not in row:
                fail(f"cc: after a self-marked card Today's code row reads {row!r}")
            ctx.close()
            print("cc: with no Web Worker, a code card says the compiler could not start, offers G and M, and logs 's'")

            # (d) a mismatch's verdict and buttons are on screen, at four widths in both themes
            seen = []
            for scheme in ("light", "dark"):
                for w, h in ((1920, 1080), (1366, 768), (390, 844), (360, 740)):
                    ctx, pg = new_page(width=w, height=h, scheme=scheme, on=chrome)
                    seed(pg, [cp["next"]])
                    pg.fill("#codeIn", mutant(raw[cp["next"]]["a"], FLIP))
                    pg.click("#runIt")
                    pg.wait_for_selector("#fbHost .fb")
                    pg.wait_for_timeout(250)
                    geo = pg.evaluate("""() => { const f = document.querySelector('#fbHost .fb').getBoundingClientRect(),
                        n = document.querySelector('#nextQ').getBoundingClientRect(), o = document.querySelector('#override').getBoundingClientRect();
                        return [f.top, Math.max(n.bottom, o.bottom), innerHeight, document.documentElement.scrollWidth - innerWidth]; }""")
                    pg.click("#fbHost details.check summary")
                    hid = pg.evaluate("""() => { const p = document.querySelector('#fbHost details.check pre');
                        return parseFloat(getComputedStyle(p, '::before').width) - parseFloat(getComputedStyle(p).paddingLeft); }""")
                    if hid > 0:
                        fail(f"cc: {scheme} {w}x{h}: the IN strip hides {hid:.0f} px of the test program's lines")
                    low = pg.evaluate(CONTRAST, pg.query_selector("#main"))
                    if geo[0] < 0 or geo[1] > geo[2] or geo[3] > 0 or low:
                        fail(f"cc: {scheme} {w}x{h}: verdict top {geo[0]:.0f}, buttons end {geo[1]:.0f} of {geo[2]}, "
                             f"sideways {geo[3]} px, texts under their floor {low[:3]}")
                    seen.append(f"{w}")
                    ctx.close()
            chrome.close()
            print(f"cc: a mismatch's verdict and its two buttons are in view, nothing scrolls sideways and every text "
                  f"meets its floor at {', '.join(dict.fromkeys(seen))} px in both themes")

        if TEACH_ONLY:
            teach_checks()
            browser.close()
            page_report(errs, net)
            return
        if THEME_ONLY:
            theme_checks()
            contrast_checks()
            browser.close()
            page_report(errs, net)
            return

        if IDEAS_ONLY:
            ideas_checks()
            browser.close()
            page_report(errs, net)
            return

        if MOCKS_ONLY:
            mocks_checks()
            browser.close()
            page_report(errs, net)
            return

        if SEE_ONLY:
            see_checks()
            browser.close()
            page_report(errs, net)
            return

        if CC_ONLY:
            cc_checks()
            browser.close()
            page_report(errs, net)
            return

        if ONLY:
            plates_page(new_page, keys, rounds)
            browser.close()
            page_report(errs, net)
            return

        # 1 · fresh profile, learn and quiz round 1 with one deliberate miss
        ctx, pg = new_page()
        if "Start with round 1" not in pg.text_content("#main"):
            fail("fresh profile does not open on 'Start with round 1'")
        d0 = day(pg)
        pg.click(f'button.navbtn[data-view="{r1["id"]}"]')
        pg.click("#toQuiz")
        miss = r1["items"][0]
        seen = run_through(pg, {miss})
        if seen.count(miss) != 2:
            fail(f"a missed card should come back once when answered right the second time; saw it {seen.count(miss)} times")
        elif len(r1["items"]) > 4 and seen.index(miss, 1) != 4:
            fail(f"the repeat should come three cards later; it came at position {seen.index(miss, 1)}")
        if "right first time" not in pg.text_content("#main"):
            fail("no score screen after the round quiz")
        s = store(pg)
        if set(s["cards"]) != set(r1["items"]):
            fail(f"round quiz scheduled {sorted(s['cards'])}, expected every round 1 card")
        if any(c["due"] != d0 + 1 for c in s["cards"].values()):
            fail("every first answer should be due tomorrow")
        if s["cards"][miss]["lapses"] != 1 or s["cards"][r1["items"][1]]["reps"] != 1:
            fail("the miss should record a lapse; a right answer should record one rep")
        if len(s["log"]) != len(r1["items"]) or any(e[3] != 0 for e in s["log"]):
            fail("the log should hold one non-review entry per first answer")

        # 2 · a re-take is practice and writes nothing
        before = pg.evaluate(f"localStorage.getItem('{KEY}')")
        pg.goto(PAGE.as_uri() + f"#{r1['id']}/quiz")
        pg.reload()
        pg.wait_for_selector("#ans")
        if "Practice." not in pg.text_content("#pane"):
            fail("a fully scheduled round's quiz should say it is practice")
        run_through(pg, set(r1["items"]))
        if pg.evaluate(f"localStorage.getItem('{KEY}')") != before:
            fail("a practice re-take changed saved state")
        ctx.close()

        # 3 · tomorrow: review moves the cards; the day turns at 04:00, not midnight
        ctx, pg = new_page(when=t0 + timedelta(days=1))
        pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(before)})")
        pg.reload(); pg.wait_for_selector("#main h2")
        due_text = pg.inner_text(".big")
        if not due_text.startswith(str(len(r1["items"]))):
            fail(f"next day should show {len(r1['items'])} due; shows {due_text!r}")
        pg.click('button.navbtn[data-view="review"]')
        run_through(pg, set())
        s = store(pg)
        for iid in r1["items"]:
            c = s["cards"][iid]
            want = (1, 1) if iid == miss else (2, 6)
            if (c["reps"], c["interval"]) != want:
                fail(f"{iid}: after one review expected reps/interval {want}, got {(c['reps'], c['interval'])}")
        if sum(1 for e in s["log"] if e[3] == 1) != len(r1["items"]):
            fail("each review answer should be logged as a review")
        after_review = pg.evaluate(f"localStorage.getItem('{KEY}')")
        ctx.close()

        late = (t0 + timedelta(days=2)).replace(hour=3, minute=30)
        for when, want in ((late, 0), (late.replace(hour=4, minute=0), 1)):
            ctx, pg = new_page(when=when)
            pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(after_review)})")
            pg.reload(); pg.wait_for_selector("#main h2")
            got = int(pg.inner_text(".big").split()[0])
            if got != want:
                fail(f"at {when:%H:%M} two days on, expected {want} due, got {got}")
            ctx.close()

        # 4 · storage that is corrupt, newer, orphaned, or someone else's
        ctx, pg = new_page()
        pg.evaluate(f"localStorage.setItem('{KEY}', '{{not json'); localStorage.setItem('{s1}', 'SENTINEL-1'); localStorage.setItem('{s2}', 'SENTINEL-2')")
        pg.reload(); pg.wait_for_selector("#main h2")
        k = keys(pg)
        aside = [x for x in k if x.startswith(KEY + ".unreadable-")]
        if not aside or k[aside[0]] != "{not json":
            fail("an unreadable key should be copied aside unchanged")
        if "could not be read" not in pg.text_content("#notice"):
            fail("no banner for unreadable progress")
        pg.click(f'button.navbtn[data-view="{r1["id"]}"]'); pg.click("#toQuiz"); run_through(pg, set())
        k = keys(pg)
        if k.get(s1) != "SENTINEL-1" or k.get(s2) != "SENTINEL-2":
            fail("the drill touched another study file's key")
        strays = [x for x in k if not x.startswith(KEY) and x not in (s1, s2)]
        if strays:
            fail(f"the drill wrote keys outside its namespace: {strays}")
        ctx.close()

        ctx, pg = new_page(when=t0 + timedelta(days=1))
        orphan = json.loads(before)
        orphan["cards"]["r99.gone"] = {"reps": 3, "ease": 2.2, "interval": 9, "due": d0 - 3, "lapses": 0, "last": d0 - 12}
        pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(orphan))})")
        pg.reload(); pg.wait_for_selector("#main h2")
        pg.click('button.navbtn[data-view="review"]'); run_through(pg, set())
        if "r99.gone" not in store(pg)["cards"]:
            fail("a card whose question no longer exists must stay in storage")
        ctx.close()

        ctx, pg = new_page()
        newer = json.dumps({"v": 99, "cards": {}, "future": True})
        pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(newer)})")
        pg.reload(); pg.wait_for_selector("#main h2")
        pg.click(f'button.navbtn[data-view="{r1["id"]}"]'); pg.click("#toQuiz"); run_through(pg, set())
        if pg.evaluate(f"localStorage.getItem('{KEY}')") != newer or "newer version" not in pg.text_content("#notice"):
            fail("data from a newer schema must be left untouched, with a banner")
        ctx.close()

        # 5 · backup, reset, undo, restore, CSV
        ctx, pg = new_page(when=t0 + timedelta(days=1))
        pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(after_review)})")
        pg.reload(); pg.wait_for_selector("#main h2")
        with pg.expect_download() as dl:
            pg.click("#backupBtn")
        bpath = dl.value.path()
        backed = json.loads(Path(bpath).read_text())
        if backed.get("state", {}).get("cards") != json.loads(after_review)["cards"]:
            fail("backup does not hold the saved cards")
        with pg.expect_download() as dl:
            pg.click("#csvBtn")
        rows = list(csv.reader(io.StringIO(Path(dl.value.path()).read_text())))
        if rows[0] != ["id", "round", "kind", "reps", "ease", "interval", "due_date", "lapses", "last_date"] or len(rows) - 1 != len(r1["items"]):
            fail(f"CSV header or row count wrong: {rows[:2]} ... {len(rows) - 1} rows")
        pg.click("#resetBtn")
        contrast = pg.evaluate(DIALOG_CONTRAST)
        if contrast < 2.5:
            fail(f"dialog against its dimmed backdrop is {contrast:.2f}:1, below 2.5:1")
        pg.click("#resetYes")
        if store(pg)["cards"]:
            fail("reset left cards behind")
        pg.click("#notice .banner .btn >> text=Undo")
        if store(pg)["cards"] != json.loads(after_review)["cards"]:
            fail("undo after reset did not bring the cards back")
        pg.click("#resetBtn"); pg.click("#resetYes")
        pg.set_input_files("#restoreFile", bpath)
        pg.wait_for_timeout(200)
        if store(pg)["cards"] != json.loads(after_review)["cards"]:
            fail("restore from the backup file did not bring the cards back")
        print(f"page: dialog contrast {contrast:.2f}:1")
        ctx.close()

        # 6 · every card in every round renders and accepts its own answer
        ctx, pg = new_page()
        wrong_answers = 0
        for r in rounds:
            pg.click(f'button.navbtn[data-view="{r["id"]}"]')
            pg.click("#toQuiz")
            seen = run_through(pg, set())
            if sorted(set(seen)) != sorted(r["items"]):
                fail(f"{r['id']}: the quiz showed {len(set(seen))} of {len(r['items'])} cards")
            score = pg.text_content(".score") or ""
            if not score.startswith(f"{len(r['items'])} / {len(r['items'])}"):
                wrong_answers += 1
                fail(f"{r['id']}: answering every card with its own answer scored {score.strip()!r}")
        if len(store(pg)["cards"]) != len(items):
            fail(f"after every round, {len(store(pg)['cards'])} of {len(items)} cards are scheduled")
        print(f"page: all {len(items)} cards answered through the controls across {len(rounds)} rounds")
        ctx.close()

        # 7 · an old-shape profile: only cards, no version, no log, no streak
        ctx, pg = new_page(when=t0 + timedelta(days=1))
        first = r1["items"][0]
        legacy = {"cards": {first: {"reps": 1, "ease": 2.6, "interval": 1, "due": d0}}}
        pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(legacy))})")
        pg.reload(); pg.wait_for_selector("#main h2")
        if not pg.inner_text(".big").startswith("1"):
            fail("an old-shape profile's due card is not shown as due")
        pg.click('button.navbtn[data-view="review"]'); run_through(pg, set())
        s = store(pg)
        if s.get("v") != ver or s.get("mocks") != {} or not isinstance(s.get("log"), list) or s["cards"][first]["reps"] != 2 or s["cards"][first]["lapses"] != 0:
            fail(f"old-shape profile was not migrated in place: {json.dumps(s)[:200]}")
        ctx.close()

        # 8 · realistic volume: every card, 60 days of history, a backlog
        import random
        rng = random.Random(207)
        ids = [i for r in rounds for i in r["items"]]
        cards = {}
        for i in ids:
            iv = rng.choice([1, 1, 3, 6, 15, 30, 60])
            cards[i] = {"reps": rng.randint(1, 6), "ease": round(rng.uniform(1.3, 3.0), 2), "interval": iv,
                        "due": d0 + rng.randint(-5, 30), "lapses": rng.randint(0, 5), "last": d0 - rng.randint(0, 20)}
        log = []
        for back in range(60):
            for _ in range(25):
                i = rng.choice(ids)
                log.append([d0 - back, i, rng.random() < 0.8, 1 if back % 3 else 0])
        log = [[d, i, 1 if ok else 0, rv] for d, i, ok, rv in log]
        heavy = {"v": 1, "cards": cards, "rounds": {}, "log": log, "streak": {"count": 40, "last": d0 - 1, "grace": 2}}
        due = sum(1 for c in cards.values() if c["due"] <= d0)
        want = {}
        for d, i, ok, rv in log:
            if rv and d >= d0 - 29:
                k = items[i]["t"]
                a, b = want.get(k, (0, 0))
                want[k] = (a + ok, b + 1)
        ctx, pg = new_page()
        pg.evaluate(f"localStorage.setItem('{KEY}', {json.dumps(json.dumps(heavy))})")
        pg.reload(); pg.wait_for_selector("#main h2")
        if not pg.inner_text(".big").startswith(str(due)):
            fail(f"volume: expected {due} due, page shows {pg.inner_text('.big')!r}")
        table = pg.inner_text("table.stats")
        # One row per kind the page asks. A page with error outcomes words its output row differently.
        labels = {"mcq": "Choose one", "multi": "Choose all that apply", "fixline": "Fix one line", "code": "self-marked",
                  "out": "Output or error" if any(i.get("fails") for i in items.values()) else "Write the output"}
        for k, label in ((k, l) for k, l in labels.items() if any(i["t"] == k for i in items.values())):
            a, b = want.get(k, (0, 0))
            row = next((l for l in table.split("\n") if label in l), "")
            if f"{a} / {b}" not in row:
                fail(f"volume: accuracy row for {k} should read {a} / {b}; got {row!r}")
        stub = sum(1 for c in cards.values() if c["lapses"] >= 4)
        shown = pg.locator("ul.missed li").count()
        if stub and (shown != min(stub, 8) or (stub > 8 and f"{stub - 8} more" not in pg.text_content("#main"))):
            fail(f"volume: {stub} stubborn cards should show 8 and count the rest; {shown} listed")
        if due > 25 and "wait for the next session" not in pg.text_content("#main"):
            fail("volume: a backlog over 25 is not explained")
        pg.click('button.navbtn[data-view="review"]')
        seen = run_through(pg, set())
        if len(set(seen)) != min(25, due):
            fail(f"volume: a review session should hold {min(25, due)} cards, held {len(set(seen))}")
        print(f"page: volume run with {len(ids)} cards, {len(log)} log entries, {due} due, {stub} stubborn")
        ctx.close()

        # 9 · layout (PLAN-c-drill-machines.md B4) at four widths, cream in both colour-scheme
        #     preferences: only the page scrolls, nothing runs past the screen, and at 1920 the
        #     page takes at least 65% of the width and every view fills its main column (90%).
        #     Last, the faces Chrome renders: every one must be an embedded subset.
        fills, wraps, faces = [], [], {}
        for w in (1920, 1440, 390, 360):
            for scheme in ("light", "dark"):
                ctx, pg = new_page(width=w, height=900, scheme=scheme)

                def look(label: str) -> None:
                    m = pg.evaluate(LAYOUT)
                    if m["over"] > 0:
                        fail(f"{w}px {scheme} {label}: {m['over']}px of horizontal scroll")
                    if m["scrollers"]:
                        fail(f"{w}px {scheme} {label}: boxes that scroll by themselves: {m['scrollers'][:4]}")
                    if w == 1920:
                        wraps.append(m["wrap"]); fills.append(m["fill"])
                        # The user picked a portrait sheet for the teacher (2026-12-25): 1100 px, not 65%.
                        if m["wrap"] < (0.55 if cfg.get("teach") else 0.65):
                            fail(f"1920px {label}: the page takes {m['wrap']:.0%} of the width, too little")
                        if m["fill"] < 0.90:
                            fail(f"1920px {label}: the view fills {m['fill']:.0%} of its main column, under 90%")

                for view in ("today", "review", r1["id"]):
                    pg.click(f'button.navbtn[data-view="{view}"]')
                    if view == r1["id"]:
                        pg.click(f'button.tab[data-view="{view}"][data-tab="learn"]')
                    look(view)
                bg = pg.evaluate("getComputedStyle(document.body).backgroundColor")
                want = dark_paper if scheme == "dark" else paper
                if bg != want:
                    fail(f"{w}px {scheme}: page background is {bg}, not {want}")
                if w == 1920:
                    gaps = pg.evaluate("(() => { const r = document.querySelector('.wrap').getBoundingClientRect(); return [r.left, document.documentElement.clientWidth - r.right]; })()")
                    if abs(gaps[0] - gaps[1]) > 2:
                        fail(f"1920px: content is off-centre, gaps {gaps}")
                if scheme == "light":
                    # one card of each kind, on its question and on its feedback
                    cdp = ctx.new_cdp_session(pg) if w == 1920 else None
                    if cdp:
                        # CSS.enable makes Chrome fetch the page's own file again, which it refuses
                        # for a file: URL and logs as an error. This check causes that line, not the page.
                        ours = f"console: Unsafe attempt to load URL {pg.url} from frame with URL {pg.url}."
                        since = len(errs)
                        cdp.send("DOM.enable"); cdp.send("CSS.enable")

                    def survey(label: str) -> None:
                        if not cdp:
                            return
                        root = cdp.send("DOM.getDocument", {"depth": -1})["root"]["nodeId"]
                        for nid in cdp.send("DOM.querySelectorAll", {"nodeId": root, "selector": "body *"})["nodeIds"]:
                            try:
                                got = cdp.send("CSS.getPlatformFontsForNode", {"nodeId": nid})["fonts"]
                            except Exception:          # a node the last render removed
                                continue
                            for f in got:
                                faces.setdefault((f["familyName"], f["isCustomFont"]), label)
                    survey("today")
                    # the plates, and code with every weight; a course with fewer rounds (the
                    # Linux skeleton) surveys the ones it has
                    for rid in [r for r in ("r04", "r08") if any(x["id"] == r for x in rounds)]:
                        pg.click(f'button.navbtn[data-view="{rid}"]')
                        pg.click(f'button.tab[data-view="{rid}"][data-tab="learn"]')
                        survey(f"{rid} learn")
                    pg.click(f'button.navbtn[data-view="{r1["id"]}"]')
                    pg.click("#toQuiz")
                    kinds: set[str] = set()

                    def peek(kind: str) -> None:
                        if kind not in kinds:
                            look(f"{r1['id']} quiz, {kind} feedback"); survey(f"{kind} feedback")
                            kinds.add(kind)
                    while pg.locator("#ans").count() and len(kinds) < 3:
                        kind = items[pg.locator("#ans").get_attribute("data-item")]["t"]
                        if kind not in kinds:
                            look(f"{r1['id']} quiz, {kind} question"); survey(f"{kind} question")
                        answer(pg, True, peek)
                    if len(kinds) < 3:
                        fail(f"{w}px: round 1's quiz showed card kinds {sorted(kinds)}, not all three")
                    if cdp:      # drop that one line; a second one, or any other error, still fails
                        at = next((i for i in range(since, len(errs)) if errs[i].startswith(ours)), None)
                        if at is not None:
                            del errs[at]
                ctx.close()
        # The card must paint as its computed colour: at 390 px Chromium once painted a 23,080 px
        # squircle card with a hard shadow solid black while getComputedStyle still said white.
        # Every Learn tab at 360 px, the tallest layout: one pixel of main's padding, mid-screen.
        from io import BytesIO
        from PIL import Image
        ctx, pg = new_page(width=360, height=800)
        # The teacher frames each idea, not the lesson: its tallest idea is the box to sample.
        tall = "[...document.querySelectorAll('section.idea')].sort((a, b) => b.offsetHeight - a.offsetHeight)[0]" if cfg.get("teach") else "document.querySelector('main')"
        card = tuple(int(v) for v in re.findall(r"\d+", pg.evaluate("getComputedStyle(document.querySelector('main')).backgroundColor"))[:3])
        painted = 0
        for r in rounds:
            pg.click(f'button.navbtn[data-view="{r["id"]}"]')
            pg.click(f'button.tab[data-view="{r["id"]}"][data-tab="learn"]')
            x, mid = pg.evaluate("() => { const m = " + tall + """, cs = getComputedStyle(m), b = m.getBoundingClientRect();
              window.scrollTo(0, scrollY + b.top + b.height / 2 - innerHeight / 2);
              return [m.getBoundingClientRect().left + parseFloat(cs.borderLeftWidth) + 2, innerHeight / 2]; }""")
            px = Image.open(BytesIO(pg.screenshot(clip={"x": x, "y": mid, "width": 1, "height": 1}))).convert("RGB").getpixel((0, 0))
            if max(abs(a - b) for a, b in zip(px, card)) > 8:
                fail(f"360px {r['id']} learn: the card paints {px} mid-lesson, not its colour {card}")
            else:
                painted += 1
        ctx.close()
        print(f"layout: the lesson card paints {card} mid-lesson in {painted} of {len(rounds)} Learn tabs at 360px")
        system = sorted(f"{fam} (first in {at})" for (fam, custom), at in faces.items() if not custom)
        if system:
            fail(f"system faces render: {system}")
        print(f"layout: wrap {min(wraps):.0%} at 1920; every view >= {min(fills):.0%} of main; "
              f"0 scrolling boxes at 360/390/1440/1920 unless a FAIL says so; "
              f"fonts: {sum(1 for _, c in faces if c)} embedded, {len(system)} system faces")

        if CORE_ONLY:
            contrast_checks()
            browser.close()
            page_report(errs, net)
            return

        # 10 · machine plates
        if course == "c":
            plates_page(new_page, keys, rounds)
        theme_checks()
        contrast_checks()
        ideas_checks()
        mocks_checks()
        see_checks()
        teach_checks()
        cc_checks()
        browser.close()

    page_report(errs, net)


def main() -> int:
    argv = sys.argv[1:]
    course = argv[argv.index("--course") + 1] if "--course" in argv[:-1] else "c"
    if course not in B.COURSES:
        print(f"unknown course {course!r}; one of {sorted(B.COURSES)}")
        return 2
    global ONLY, THEME_ONLY, IDEAS_ONLY, MOCKS_ONLY, SEE_ONLY, CC_ONLY, TEACH_ONLY, CORE_ONLY
    ONLY = next((a.split("=", 1)[1] for a in argv if a.startswith("--plates=")), None)
    THEME_ONLY = "--theme" in argv
    IDEAS_ONLY = "--ideas" in argv
    MOCKS_ONLY = "--mocks" in argv
    SEE_ONLY = "--see" in argv
    ROUND = next((a.split("=", 1)[1] for a in argv if a.startswith("--round=")), None)
    if ROUND and course != "linux":
        print("--round=rNN is for --course linux")
        return 2
    CC_ONLY = "--cc" in argv
    TEACH_ONLY = "--teach" in argv
    CORE_ONLY = "--core" in argv
    if CC_ONLY:
        if B.COURSES[course].get("cc"):
            cc_content()
        page(course)
    elif THEME_ONLY or IDEAS_ONLY or MOCKS_ONLY or SEE_ONLY or TEACH_ONLY or CORE_ONLY:
        page(course)
    elif ONLY:
        plates_content()
        page(course)
    else:
        args = set(argv) & {"--content", "--page"}
        if not args or "--content" in args:
            content_java() if course == "java" else content_linux(ROUND) if course == "linux" \
                else content_ds() if course == "ds" else content()
        if (not args and not ROUND) or "--page" in args:
            page(course)
    print(f"{'PASS' if not fails else 'FAIL'}: {len(fails)} failure{'s' if len(fails) != 1 else ''}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
