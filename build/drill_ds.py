"""
VERIFY · DS DRILL CONTENT
Content proof for ds-drill.html, called by verify_drill.py --course ds.

  · out       a plain answer, or an error outcome: `fails` "compile" or "runtime",
              `line`, and `a` (what printed before a crash, every line ending in a
              newline; "" for a compile error). The outcome must come from gcc AND clang
  · multi     4-5 options, `a` a list of right indices, `proofs` one per option; a
              right option is proven by what it prints
  · fixline   a whole program `code`, `bad` the wrong line's number, `fix` and `alt`
              its corrections, `expect` the fixed output, `broken` a proof of what the
              program does as shown. The fixed program is the shown one with one line swapped
  · copy      a card whose code shares 3 or more non-keyword tokens in a row with
              any file in CSD102/text fails the build (PLAN-ds-drill.md A3)

Item schema, as PLAN-ds-drill.md B1 settled it on 2026-12-13. This module reads the
raw round items, as build_drill.assemble() does for the page, so what it proves is
what ships.

What a pass means. Every plain, compile-error and run-time-error answer is what the
compilers printed, not what the author believes. A run-time error is a plain build
that dies on a signal under gcc and clang, so a fault only the sanitizers see (signed
overflow, a leak) is refused: the exam's machine would print, not die. Two limits: a
`multi` proof shows what a program does, and which option that makes true or false is
the author's reading (nothing here parses an option's sentence); the copy check reads
tokens, so a snippet re-typed with other names passes it. A tool that says "no copy
found" has not shown there is none.

The copy check's tokens. A token is an identifier, a number or a string or char
literal. Punctuation is ignored (it neither counts nor breaks a run) and a C keyword
breaks a run. Measured 2026-12-13 on a 13-line list-push card written fresh:
counting punctuation as tokens, 52 of its 80 3-token windows were in the lectures
(`p -> next`, `) ; }`); ignoring it, 7 of 27. The first reading cannot be written
around; the second can, by renaming.
"""
from __future__ import annotations

import concurrent.futures as cf
import os
import re
from pathlib import Path

import verify_drill as V

HERE = Path(__file__).resolve().parent
TEXT = HERE.parent / "CSD102" / "text"      # the lecturer's material, kept out of the repo
RUN_LEN = 3                                 # PLAN-ds-drill.md A3: three tokens in a row
KEYWORDS = frozenset(
    "auto break case char const continue default do double else enum extern float for goto if inline int "
    "long register restrict return short signed sizeof static struct switch typedef union unsigned void "
    "volatile while _Bool _Complex _Imaginary _Alignas _Alignof _Atomic _Generic _Noreturn _Static_assert "
    "_Thread_local".split())
# One-line literals only: an apostrophe in a slide's prose must not swallow the code after it.
TOKEN = re.compile(r"""[A-Za-z_]\w*|\d+|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])'|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||\S""")
# Every C file opens with them, and a card cannot be written without them.
INCLUDE = re.compile(r"^[ \t]*#[ \t]*include\b.*$", re.M)
WORD = re.compile(r"""[A-Za-z_0-9"']""")
# A crash's stdout is lost in a pipe when the sanitizer ends the run, so the program
# turns buffering off first. Appended after the last line: no line number moves.
UNBUFFER = ("\n#include <stdio.h>\n"
            "__attribute__((constructor)) static void drill_unbuffered(void) { setvbuf(stdout, NULL, _IONBF, 0); }\n")
COMPILE_ERR = re.compile(r"p\.c:(\d+):\d+: (?:fatal )?error")
# Where a sanitizer says the fault is. UBSan names the line itself; for AddressSanitizer
# it is the first stack frame in the card's own file (a fault inside libc is reported at
# the call that reached it, which is the line the exam asks for).
UB_LINE = re.compile(r"p\.c:(\d+):\d+: runtime error")
ASAN_LINE = re.compile(r"#\d+ .*?p\.c:(\d+)")
PROOF_KEYS = ("stdout", "warns", "error", "ub")
MAIN = re.compile(r"\bint\s+main\s*\(")        # the verifier's own test for a whole program
KINDS = ("out", "multi", "fixline", "mcq", "code")


# ---- the copy check --------------------------------------------------------

def windows(text: str) -> list[tuple[str, ...]]:
    """Every RUN_LEN tokens in a row, with no keyword among them."""
    out, run = [], []
    for t in TOKEN.findall(INCLUDE.sub("", text)):
        if t in KEYWORDS:
            run = []
        elif WORD.match(t):
            run.append(t)
            if len(run) >= RUN_LEN:
                out.append(tuple(run[-RUN_LEN:]))
    return out


def index_of(texts: dict[str, str]) -> dict[tuple, str]:
    """Each window, with the first file that holds it."""
    idx: dict[tuple, str] = {}
    for name, text in texts.items():
        for w in windows(text):
            idx.setdefault(w, name)
    return idx


_INDEX: dict[tuple, str] | None = None


def corpus_index() -> dict[tuple, str]:
    """The index of every file in CSD102/text. Raises OSError when the folder is
    missing or empty: a copy check with nothing to compare against is not a pass."""
    global _INDEX
    if _INDEX is None:
        files = sorted(p for p in TEXT.iterdir() if p.is_file()) if TEXT.is_dir() else []
        if not files:
            raise FileNotFoundError(f"{TEXT} is missing or empty")
        _INDEX = index_of({p.name: p.read_text(encoding="utf-8", errors="replace") for p in files})
    return _INDEX


def _code_fields(item: dict) -> list[tuple[str, str]]:
    """The text of an item that is code. Prose (the question, the options) is
    not read: three words in a row of an exam's wording match by accident."""
    out = [(k, item[k]) for k in ("code", "test", "fix") if isinstance(item.get(k), str)]
    if item.get("t") == "code" and isinstance(item.get("a"), str):
        out.append(("a", item["a"]))
    if isinstance(item.get("alt"), list):
        out += [(f"alt {n}", f) for n, f in enumerate(item["alt"]) if isinstance(f, str)]
    for key in ("proof", "proofs"):
        proofs = item.get(key)
        many = isinstance(proofs, list)
        for n, p in enumerate(proofs if many else [proofs]):
            if isinstance(p, dict) and isinstance(p.get("code"), str):
                out.append((f"{key} {n}" if many else key, p["code"]))
    return out


def copy_faults(label: str, item: dict, index: dict[tuple, str]) -> list[str]:
    out = []
    for field, text in _code_fields(item):
        hit = next((w for w in windows(text) if w in index), None)
        if hit:
            out.append(f"{label}: {field} shares {' '.join(hit)!r} with {index[hit]}; "
                       f"write the card fresh (A3)")
    return out


# ---- out: the three outcomes ------------------------------------------------

def _whole(code: str) -> bool:
    return bool(MAIN.search(code))


def _check_compile_error(label: str, code: str, want: int) -> list[str]:
    src = V.program(code)
    lines = {}
    for cc in ("gcc", "clang"):
        st, err, _, _ = V.build_run(cc, src, werror=False, run=False)
        if st == 0:
            return [f"{label}: {cc} compiled it, so the answer is not a compile error"]
        m = COMPILE_ERR.search(err)
        if not m:
            return [f"{label}: {cc} failed without a source line:\n{err.strip()[:300]}"]
        lines[cc] = int(m.group(1))
    if lines["gcc"] != lines["clang"]:
        return [f"{label}: gcc puts the first error on line {lines['gcc']}, clang on line {lines['clang']}"]
    if lines["gcc"] != want:
        return [f"{label}: the compilers put the first error on line {lines['gcc']}, the page says line {want}"]
    return []


def _crash_line(report: str) -> int | None:
    m = UB_LINE.search(report) or ASAN_LINE.search(report)
    return int(m.group(1)) if m else None


def _check_runtime_error(label: str, code: str, want: int, stdout: str) -> list[str]:
    """Plain gcc and clang builds both die on a signal and print `stdout` first; gcc
    with the sanitizers stops there, and names the line. No -Werror: a warning does not
    change what the program does (gcc warns `infinite-recursion` on a stack-overflow card)."""
    src = V.program(code) + UNBUFFER
    for cc in ("gcc", "clang"):
        st, err, out, rc = V.build_run(cc, src, werror=False)
        if st:
            return [f"{label}: {cc} did not compile:\n{err.strip()[:400]}"]
        if out == "<timeout>":
            return [f"{label}: {cc} build ran past the time limit"]
        if rc >= 0:
            return [f"{label}: the {cc} build did not die on a signal (exit {rc}); a fault only "
                    f"the sanitizers see is not a run-time error"]
        if out != stdout:
            return [f"{label}: {cc} printed {out!r} before the crash, the page says {stdout!r}"]
    seen: dict = {}
    st, err, _, rc = V.build_run("gcc", src, werror=False, sanitize=True, seen=seen)
    if st:
        return [f"{label}: gcc with the sanitizers did not compile:\n{err.strip()[:400]}"]
    report = seen.get("err", "")
    if rc != V.SAN_EXIT:
        return [f"{label}: gcc with the sanitizers ran it to the end (exit {rc})"]
    line = _crash_line(report)
    if line != want:
        return [f"{label}: the sanitizers put the fault on line {line}, the page says line {want}:\n{report.strip()[:300]}"]
    return []


def check_out(label: str, item: dict) -> list[str]:
    fails = item.get("fails")
    if fails is None:
        msg = V.check_output(label, item["code"], item["a"], item.get("stdin", ""), item.get("warn"),
                             False, item.get("args"))
        return [msg] if msg else []
    code, line, a = item["code"], item.get("line"), item["a"]
    if fails not in ("compile", "runtime"):
        return [f"{label}: fails is 'compile' or 'runtime', not {fails!r}"]
    if type(line) is not int or line < 1:
        return [f"{label}: an error outcome names its line, a number from 1"]
    if not _whole(code):
        # A fragment runs inside the prelude, so the line a compiler names is not a line the card shows.
        return [f"{label}: an error outcome is a whole program, so its line numbers are the ones shown"]
    if fails == "compile":
        if a != "":
            return [f"{label}: a program that does not compile prints nothing, so a is empty"]
        return _check_compile_error(label, code, line)
    if a and not a.endswith("\n"):
        return [f"{label}: what printed before the crash ends every line with a newline, as a terminal shows it"]
    return _check_runtime_error(label, code, line, a)


# ---- proofs, multi and fixline ---------------------------------------------

def _sanitized(cc: str, src: str) -> tuple[int, str, str, str]:
    """Build with the sanitizers and run. Returns (compile status, compiler
    stderr, stdout, the run's stderr)."""
    seen: dict = {}
    st, err, out, _ = V.build_run(cc, src + UNBUFFER, werror=False, sanitize=True, seen=seen)
    return st, err, out, seen.get("err", "")


def check_proof(label: str, p) -> list[str]:
    """The verifier's proof kinds, with the two it checks under gcc alone checked
    under clang too: `error` (clang must also refuse) and `ub` (clang's sanitizer
    must name it too)."""
    if not isinstance(p, dict) or not isinstance(p.get("code"), str) or not any(k in p for k in PROOF_KEYS):
        return [f"{label}: no proof: it needs code and one of {', '.join(PROOF_KEYS)}"]
    if "error" in p:
        src = V.program(p["code"])
        st, err, _, _ = V.build_run("gcc", src, werror=False, run=False)
        if st == 0:
            return [f"{label}: the proof was meant to fail to compile, and compiled under gcc"]
        if p["error"] not in err:
            return [f"{label}: gcc failed, but without {p['error']!r}:\n{err.strip()[:300]}"]
        if V.build_run("clang", src, werror=False, run=False)[0] == 0:
            return [f"{label}: gcc refuses it and clang compiles it"]
        return []
    if "ub" in p:
        src = V.program(p["code"])
        for cc in ("gcc", "clang"):
            st, err, _, report = _sanitized(cc, src)
            if st:
                return [f"{label}: {cc} did not compile:\n{err.strip()[:300]}"]
            if p["ub"] not in report:
                return [f"{label}: expected {cc}'s sanitizers to report {p['ub']!r}; got {report.strip()[:200]!r}"]
        return []
    msg = V.check_proof(label, p)
    return [msg] if msg else []


def check_multi(label: str, item: dict) -> list[str]:
    opts, a, proofs = item.get("opts"), item.get("a"), item.get("proofs")
    if not isinstance(opts, list) or not 4 <= len(opts) <= 5:
        return [f"{label}: a multi card needs 4 or 5 options"]
    if len(set(map(str, opts))) != len(opts):
        return [f"{label}: two options are identical"]
    if (not isinstance(a, list) or not a or len(set(a)) != len(a)
            or not all(type(i) is int and 0 <= i < len(opts) for i in a)):
        return [f"{label}: the answer is a list of distinct option indices, 0-{len(opts) - 1}"]
    if not isinstance(proofs, list) or len(proofs) != len(opts):
        return [f"{label}: a multi card carries one proof per option ({len(opts)}) in `proofs`, in the options' order"]
    out = []
    for n, p in enumerate(proofs):
        if n in a and not (isinstance(p, dict) and "stdout" in p):
            out.append(f"{label} option {n}: a right option is proven by what it prints")
        out += check_proof(f"{label} option {n}", p)
    return out


def check_fixline(label: str, item: dict) -> list[str]:
    code, bad, fix, expect = item.get("code"), item.get("bad"), item.get("fix"), item.get("expect")
    alt, broken = item.get("alt") or [], item.get("broken")
    if not (isinstance(code, str) and isinstance(fix, str) and fix.strip() and isinstance(expect, str)):
        return [f"{label}: a fixline card needs code, bad, fix and expect"]
    if not _whole(code):
        return [f"{label}: a fixline shows a whole program, so its line numbers are the ones shown"]
    lines = code.rstrip("\n").split("\n")
    if type(bad) is not int or not 1 <= bad <= len(lines) or not lines[bad - 1].strip():
        return [f"{label}: bad is the number of a non-blank line, 1 to {len(lines)}"]
    fixes = [fix, *alt]
    if not all(isinstance(f, str) and f.strip() and "\n" not in f for f in fixes):
        return [f"{label}: the fix and each alt are one line"]
    shown = lines[bad - 1].strip()
    if any(f.strip() == shown for f in fixes):
        return [f"{label}: a fix is the line as shown"]
    if not isinstance(broken, dict) or not any(k in broken for k in PROOF_KEYS):
        return [f"{label}: broken, a proof of what the program does as shown, is required"]
    indent = re.match(r"\s*", lines[bad - 1]).group()
    out = []
    for name, f in [("fix", fix), *[(f"alt {n}", f) for n, f in enumerate(alt)]]:
        fixed = "\n".join(lines[:bad - 1] + [indent + f.strip()] + lines[bad:]) + "\n"
        msg = V.check_output(f"{label} {name} {f.strip()!r}", fixed, expect, "", None)
        if msg:
            out.append(msg)
    out += check_proof(f"{label} as shown", dict(broken, code=code))
    if "stdout" in broken and V.norm(broken["stdout"]) == V.norm(expect):
        out.append(f"{label}: as shown it prints the fixed output, so line {bad} changes nothing")
    return out


# ---- one item, one build ---------------------------------------------------

def check_item(item: dict, index: dict[tuple, str]) -> list[str]:
    iid, t = item.get("id", "?"), item.get("t")
    try:
        out = copy_faults(iid, item, index)
        if t == "out":
            out += check_out(iid, item)
        elif t == "multi":
            out += check_multi(iid, item)
        elif t == "fixline":
            out += check_fixline(iid, item)
        elif t == "code":
            msg = V.check_code(iid, item)
            out += [msg] if msg else []
        elif t == "mcq" and "proof" in item:
            proof = item["proof"]
            for n, p in enumerate(proof if isinstance(proof, list) else [proof]):
                out += check_proof(f"{iid} proof {n}" if isinstance(proof, list) else iid, p)
        elif t not in KINDS:
            out.append(f"{iid}: unknown kind {t!r}")
        return out
    except Exception as e:  # a bad item names itself, not a traceback
        return [f"{iid}: {type(e).__name__}: {e}"]


def check_items(items: list[dict], index: dict[tuple, str]) -> list[str]:
    return [m for item in items for m in check_item(item, index)]


def check_all(rounds: list | None = None) -> tuple[list[str], str]:
    """Prove every item of the ds rounds. Returns (failure messages, summary line)."""
    if rounds is None:
        rounds = V.B.content("ds").ROUNDS
    try:
        index = corpus_index()
    except OSError as e:
        return [f"the copy check cannot run: {e}"], "content: not run"
    items = [i for r in rounds for i in (r.get("items") or [])]
    fails, passed, total = [], dict.fromkeys(KINDS, 0), dict.fromkeys(KINDS, 0)
    errs = dict(compile=0, runtime=0)
    for i in items:
        if i.get("t") in total:
            total[i["t"]] += 1
        if i.get("t") == "out" and i.get("fails") in errs:
            errs[i["fails"]] += 1
    with cf.ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
        futs = {pool.submit(check_item, i, index): i for i in items}
        for f in cf.as_completed(futs):
            msgs = f.result()
            fails += msgs
            if not msgs and futs[f].get("t") in passed:
                passed[futs[f]["t"]] += 1
    summary = (f"content: {len(items)} items; out {passed['out']}/{total['out']} "
               f"({errs['compile']} compile error, {errs['runtime']} run-time error), "
               f"multi {passed['multi']}/{total['multi']}, fixline {passed['fixline']}/{total['fixline']}, "
               f"code {passed['code']}/{total['code']}, mcq {passed['mcq']}/{total['mcq']}; "
               f"every answer on gcc + clang; copy check against {len(index)} token runs of {RUN_LEN}")
    return fails, summary
