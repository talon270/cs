"""
GENERATE · PLATE RUNS
Runs every machine plate's proof, so that no number on a plate in
c-drill.html is typed by hand, and writes build/drill/plates/runs.json.

  · outputs     each (code, stdin) pair compiled with the verifier's flags and
                run under gcc and clang; the two must print the same, or the
                plate cannot show the output
  · refusals    a proof that must not compile: gcc's message, which must hold
                the text the plate quotes
  · sanitizers  a proof that must fail at run time: the ASan or UBSan line
  · record()    a frames plate's run under gdb (gen_steps.py's tracer,
                TRACE_FULL=1): per step, the cell line about to run, every
                frame, each variable's value, size and address, and the
                output printed so far; for a cell that allocates, the heap
                log (HEAP_LOG): every block, its size, live or freed
  · files       a proof may start each run with files in its folder (present,
                or missing); a run keeps its own stderr ("err") and the files
                it leaves ("files"), when there are any
  · --selftest  seven cells whose every step is known in advance, and one run in two
                environments, whose stack address must not move

A step is the machine *before* its line runs; the last step, line None, is the
end state with the full output. A "?" is a variable declared but never set:
its bytes still hold the 0xFE fill of -ftrivial-auto-var-init=pattern. A
variable whose declaration has not run yet is absent, not zero. Each entry is
keyed by a hash of its proof and the tool versions, so the build refuses a
plate whose run is stale.

Usage:  python3 build/gen_plates.py              stale and new plates only
        python3 build/gen_plates.py --all        every plate
        python3 build/gen_plates.py --only=r04   one round, or --only=r04.switch
        python3 build/gen_plates.py --selftest
"""

from __future__ import annotations

import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_drill as B  # noqa: E402  the plate loader, so the build and this file see the same plates
import gen_steps as GS  # noqa: E402  one gdb tracer for c.html and the drill (decision 8)
import verify_drill as VD  # noqa: E402  the prelude and wrapper the lesson cells run in

# Unbuffered stdout: the output read at each step is exactly what has been
# printed so far. Buffered, every printf would surface only at exit.
UNBUF = ("#include <stdio.h>\n"
         "__attribute__((constructor)) static void drill_unbuffered(void) "
         "{ setvbuf(stdout, NULL, _IONBF, 0); }\n")

# The heap log, linked in only for a cell that allocates (r13): each malloc,
# calloc, realloc and free the cell itself makes goes through a wrapper
# (ld --wrap), which notes the block's address, the size asked for and whether
# it is still live, in a table the tracer reads at every step. gdb sees memory,
# not blocks: without the table it cannot tell a block's size or that it was
# freed. The wrapper also fills every byte the program has not set yet with
# 0xFE, as -ftrivial-auto-var-init=pattern fills the stack, so rule 2 shows
# them as "?": fresh heap memory reads 0 by chance, and a realloc that moves
# copies the old block's slack bytes, both junk that would pass for values.
# Calls made inside the C library (scanf's buffer) are not wrapped.
HEAP_LOG = ("#include <stddef.h>\n#include <string.h>\n"
            "void *__real_malloc(size_t); void *__real_calloc(size_t, size_t);\n"
            "void *__real_realloc(void *, size_t); void __real_free(void *);\n"
            "struct drill_block { void *at; size_t size; int live; };\n"
            "struct drill_block drill_heap[64]; int drill_heaps;\n"
            "static size_t drill_size(void *p) { for (int i = drill_heaps - 1; i >= 0; i--) "
            "if (drill_heap[i].live && drill_heap[i].at == p) return drill_heap[i].size; return 0; }\n"
            "static void drill_add(void *p, size_t n) { if (p && drill_heaps < 64) "
            "drill_heap[drill_heaps++] = (struct drill_block){p, n, 1}; }\n"
            "static void drill_drop(void *p) { for (int i = drill_heaps - 1; i >= 0; i--) "
            "if (drill_heap[i].live && drill_heap[i].at == p) { drill_heap[i].live = 0; return; } }\n"
            "void *__wrap_malloc(size_t n) { void *p = __real_malloc(n); if (p) memset(p, 0xFE, n); "
            "drill_add(p, n); return p; }\n"
            "void *__wrap_calloc(size_t c, size_t n) { void *p = __real_calloc(c, n); drill_add(p, c * n); return p; }\n"
            "void *__wrap_realloc(void *o, size_t n) { size_t was = drill_size(o); void *p = __real_realloc(o, n); "
            "if (p) { if (n > was) memset((char *)p + was, 0xFE, n - was); drill_drop(o); drill_add(p, n); } "
            "return p; }\n"
            "void __wrap_free(void *p) { drill_drop(p); __real_free(p); }\n")
ALLOCATES = re.compile(r"\b(?:malloc|calloc|realloc|free)\s*\(")
WRAP = "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=free"

# The traced program inherits gdb's environment, and the kernel puts that text above
# the stack: a longer PATH or one more variable moves every stack address, and
# r13.where shows one. So gdb gets only these, never the caller's. No SHELL either:
# gdb then starts the program through /bin/sh, whoever runs this.
GDB_ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8"}

# A plate is stepped by hand. A recording longer than this needs a smaller
# input, not a longer plate.
MAX_STEPS = 600


class RecordError(RuntimeError):
    """A cell that cannot be recorded: it does not compile, gdb wrote nothing,
    or it ran past MAX_STEPS."""


def record(code: str, stdin: str = "", args: list[str] | None = None,
           files: dict[str, str] | None = None) -> list[dict]:
    """Run one cell, fragment or whole program, under gdb, and return its steps.

    Each step: {"line", "out", "stack": [{"fn", "locals"}], "globals"}, the
    innermost frame first. A variable is {"v", "size", "at"}, plus "p" for a
    pointer; an array's "v" is a list, a struct's a dict of members. Line
    numbers count cell lines: the wrapper's own lines are dropped. files are
    written into the folder the program runs in, as build_run does.
    """
    src = VD.program(code)
    whole = bool(re.search(r"\bint\s+main\s*\(", code))
    offset = 0 if whole else src.split("\n").index("int main(void) {") + 1
    cell_lines = len(code.rstrip().split("\n"))
    heap = bool(ALLOCATES.search(code))
    # The program runs in a folder of its own: a file it writes can never
    # overwrite the recorder's (its log is out.txt). Both folder names are
    # tempfile's, in /tmp whatever TMPDIR says: always the same length, so the
    # stack addresses gdb reads do not move.
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp, tempfile.TemporaryDirectory(dir="/tmp") as home:
        t = Path(tmp)
        (t / "unbuf.h").write_text(UNBUF + (HEAP_LOG if heap else ""), encoding="utf-8")
        (t / "cell.c").write_text(src, encoding="utf-8")
        (t / "tracer.py").write_text(GS.GDB_TRACER, encoding="utf-8")
        for name, text in (files or {}).items():
            (Path(home) / name).write_text(text, encoding="utf-8")
        b = subprocess.run(["gcc", "-std=c11", "-g", "-O0", "-ftrivial-auto-var-init=pattern",
                            "-include", str(t / "unbuf.h"), str(t / "cell.c"), "-o", str(t / "cell"), "-lm",
                            *([WRAP] if heap else [])],
                           capture_output=True, text=True, timeout=60)
        if b.returncode:
            raise RecordError("compile: " + b.stderr.strip()[-400:])
        env = dict(GDB_ENV, TRACE_FULL="1", TRACE_SRC=str(t / "cell.c"), TRACE_OUT=str(t / "steps.json"),
                   TRACE_LOG=str(t / "out.txt"), TRACE_ARGS=json.dumps(args or []),
                   TRACE_LIMIT=str(MAX_STEPS + 50))
        r = subprocess.run(["gdb", "-batch", "-nx", "-x", str(t / "tracer.py"), str(t / "cell")],
                           input=stdin, capture_output=True, text=True, timeout=300, cwd=home, env=env)
        out = t / "steps.json"
        if not out.exists():
            tail = (r.stderr or r.stdout).strip().splitlines()
            raise RecordError("gdb: " + (tail[-1][:300] if tail else "no output"))
        data = json.loads(out.read_text(encoding="utf-8"))
    kept = []
    for s in data["steps"]:
        if s["line"] is not None:
            s["line"] -= offset
            if not whole and not 1 <= s["line"] <= cell_lines:
                continue
        kept.append(s)
    if data["over"] or len(kept) > MAX_STEPS:
        raise RecordError(f"more than {MAX_STEPS} steps: give the plate a smaller input")
    return kept


# ---------------------------------------------------------------------------
# Self-test: B2's table in PLAN-c-drill-machines.md, every value from a run

JUNK = """int s = 0;
for (int i = 1; i <= 3; i++) {
    int t = i * 2;
    s += t;
}
int n;
scanf("%d", &n);
printf("%d %d\\n", s, n);"""


def var(step: dict, name: str, frame: int = 0) -> str | list | dict | None:
    """A variable's shown value in one frame of one step, or None when hidden."""
    loc = step["stack"][frame]["locals"] if len(step["stack"]) > frame else {}
    return loc[name]["v"] if name in loc else None


def selftest() -> int:
    fails: list[str] = []

    def check(name: str, ok: bool, got: object) -> None:
        print(("ok   " if ok else "FAIL ") + name + ("" if ok else f"\n       got {got!r}"))
        if not ok:
            fails.append(name)

    st = record('int s = 0;\nfor (int i = 1; i <= 3; i++)\n    s += i;\nprintf("%d\\n", s);')
    got = [s["line"] for s in st[:-1]]
    check("loop: lines 1 2 3 2 3 2 3 2 4", got == [1, 2, 3, 2, 3, 2, 3, 2, 4], got)
    got = [var(s, "s") for s in st[:-1]]
    check("loop: s hidden, then 0 0 1 1 3 3 6 6", got == [None, "0", "0", "1", "1", "3", "3", "6", "6"], got)
    check("loop: output 6", st[-1]["out"] == "6\n", st[-1]["out"])

    st = record("#include <stdio.h>\nint f(int n) { return n <= 1 ? 1 : n * f(n - 1); }\n"
                "int main(void) { printf(\"%d\\n\", f(4)); return 0; }")
    deep = max(st, key=lambda s: len(s["stack"]))
    got = [(fr["fn"], fr["locals"].get("n", {}).get("v")) for fr in deep["stack"]]
    check("recursion: 5 frames, n = 1 2 3 4 from the top",
          got == [("f", "1"), ("f", "2"), ("f", "3"), ("f", "4"), ("main", None)], got)
    check("recursion: output 24", st[-1]["out"] == "24\n", st[-1]["out"])

    st = record('int x = 7;\nint *p = &x;\n*p = 9;\nprintf("%d\\n", x);')
    end = st[-1]["stack"][0]["locals"]
    check("pointer: the card names x's stop, and x is 9",
          end["p"].get("p") == end["x"]["at"] and end["x"]["v"] == "9", end)
    check("pointer: output 9", st[-1]["out"] == "9\n", st[-1]["out"])

    st = record('int n; char c;\nscanf("%d", &n);\nscanf("%c", &c);\nprintf("%d %d\\n", n, c);', stdin="5\nA\n")
    check("scanf: %c takes the leftover newline, output 5 10", st[-1]["out"] == "5 10\n", st[-1]["out"])

    st = record('int a[3] = {1, 2, 3};\nprintf("%d\\n", a[1]);')
    a = st[-1]["stack"][0]["locals"]["a"]
    check("array: 12 bytes, elements 1 2 3", a["size"] == 12 and a["v"] == ["1", "2", "3"], a)

    st = record(JUNK, stdin="5\n")
    got = [s["line"] for s in st]
    check("junk: lines 1 2 3 4 2 3 4 2 3 4 2 6 7 8 end",
          got == [1, 2, 3, 4, 2, 3, 4, 2, 3, 4, 2, 6, 7, 8, None], got)
    want = {
        "s": [None, "0", "0", "0", "2", "2", "2", "6", "6", "6", "12", "12", "12", "12", "12"],
        "i": [None, None, "1", "1", "1", "2", "2", "2", "3", "3", "3", None, None, None, None],
        "t": [None, None, None, "2", None, None, "4", None, None, "6", None, None, None, None, None],
        "n": [None] * 12 + ["?", "5", "5"],
    }
    for name, w in want.items():
        got = [var(s, name) for s in st]
        check(f"junk: {name} step by step", got == w, got)
    check("junk: output 12 5", st[-1]["out"] == "12 5\n", st[-1]["out"])

    code, was = "int n = 3;\nprintf(\"%d\\n\", n);", dict(os.environ)
    at = [record(code)[-1]["stack"][0]["locals"]["n"]["at"]]
    os.environ.update(DRILL_PAD="x" * 500, SHELL="/bin/false", LC_ALL="C")
    try:
        at.append(record(code)[-1]["stack"][0]["locals"]["n"]["at"])
    finally:
        os.environ.clear()
        os.environ.update(was)
    check("environment: 500 more bytes, another shell and locale do not move the stack", at[0] == at[1], at)

    st = record("int *p = malloc(3 * sizeof *p);\np[0] = 7;\nint *q = realloc(p, 5 * sizeof *p);\n"
                "if (q != NULL)\n    p = q;\np[4] = 9;\nfree(p);\nprintf(\"done\\n\");")
    got = [var(s, "p") is not None and s["stack"][0]["locals"]["p"].get("block") for s in st]
    # This realloc grows the block where it stands, so p sees five slots before p = q runs.
    check("heap: ? until set; realloc keeps 7 and adds ? slots; nothing read once freed",
          got == [False, ["?", "?", "?"], ["7", "?", "?"], ["7", "?", "?", "?", "?"], ["7", "?", "?", "?", "?"],
                  ["7", "?", "?", "?", "?"], ["7", "?", "?", "?", "9"], None, None], got)
    sizes = [[(b["size"], b["live"]) for b in s.get("heap", [])] for s in (st[1], st[5], st[-1])]
    check("heap: the log holds 12 bytes, then 12 freed and 20 live, then both freed",
          sizes == [[(12, True)], [(12, False), (20, True)], [(12, False), (20, False)]], sizes)

    print(f"\nselftest: {'PASS' if not fails else f'{len(fails)} FAILED'}")
    return 1 if fails else 0


# ---------------------------------------------------------------------------
# Plate runs

RUNS = B.COURSES["c"]["dir"] / "plates" / "runs.json"


class ProofError(RuntimeError):
    """A proof that does not prove what its plate shows."""


def clean(text: str) -> str:
    """Compiler and sanitizer text without what changes between runs: temp
    paths, process ids and raw addresses."""
    text = re.sub(r"\S*/p\.c\b", "p.c", text)
    text = re.sub(r"==\d+==", "==", text)
    # gcc quotes names with typographic quotes in a UTF-8 locale and with ' in
    # the C locale: one form, so a run reads the same in either.
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"0x[0-9a-f]{6,}", "0x...", text)


LEAK = re.compile(r"(?:Direct|Indirect) leak of \d+ byte")
FRAME_IN_CELL = re.compile(r"#\d+ \S+ in \w+ p\.c:\d+")


def report_lines(report: str) -> list[str]:
    """The lines of a sanitizer report a plate can quote: the error, any
    runtime-error line, and the summary. A leak report also keeps each leak's
    line ("Direct leak of 16 byte(s) in 1 object(s) allocated from:") and the
    first frame under it in the cell's own file: the line that allocated it."""
    keep, want_frame = [], False
    for l in (l.strip() for l in clean(report).splitlines()):
        if ("ERROR: AddressSanitizer" in l or "ERROR: LeakSanitizer" in l or "runtime error:" in l
                or l.startswith("SUMMARY:")):
            keep.append(l)
        elif LEAK.match(l):
            keep.append(l)
            want_frame = True
        elif want_frame and FRAME_IN_CELL.match(l):
            keep.append(l)
            want_frame = False
    return keep


def run_proof(proof) -> list[dict]:
    """Every (code, stdin) pair of one proof: what gcc and clang printed, or
    gcc's refusal, or the sanitizers' report, plus gdb's steps for a frames
    plate. Raises ProofError when the proof does not hold."""
    runs = []
    many = len(proof.arglists()) > 1
    for ci, code in enumerate(proof.codes()):
        src = VD.program(code)
        for stdin, (si, seed), args in ((i, f, list(a)) for i in proof.stdin for f in enumerate(proof.seeds())
                                        for a in proof.arglists()):
            rec: dict = {"code": ci, "stdin": stdin}
            if seed is not None:
                rec["seed"] = si
            if many:
                rec["args"] = args
            refusal = proof.refusal(ci)
            if refusal:
                st, err, _, _ = VD.build_run("gcc", src, werror=False, run=False)
                if st == 0:
                    raise ProofError(f"code {ci} compiled, but the plate says gcc refuses it")
                if refusal not in clean(err):
                    raise ProofError(f"code {ci}: gcc refused it without {refusal!r}:\n{clean(err)[:400]}")
                rec["error"] = clean(err)
            elif proof.sanitized(ci):
                if seed is not None:
                    raise ProofError("a sanitized run cannot start with files yet: sanitizer_report seeds none")
                only = proof.sanitized(ci)
                rec["report"] = report_lines(VD.sanitizer_report(src, stdin, only if isinstance(only, str) else None))
                if not rec["report"]:
                    raise ProofError(f"code {ci}: the sanitizers reported nothing")
                # What gcc -Wall said about the same code without the sanitizers: a
                # plate can show that the compiler let it through (r06.bounds).
                rec["warn"] = clean(VD.build_run("gcc", src, werror=False, run=False)[1])
            else:
                got = {}
                for cc in ("gcc", "clang"):
                    seen: dict = {}
                    st, err, out, status = VD.build_run(cc, src, stdin=stdin, werror=False, args=args,
                                                        files=seed, seen=seen)
                    if st:
                        raise ProofError(f"code {ci} does not compile under {cc}:\n{clean(err)[:400]}")
                    got[cc] = (out, status, seen.get("err", ""), seen.get("files", {}), clean(err))
                # What the run wrote to stderr and the files it left are results too (r14):
                # both compilers must agree on them, as on the output and the status.
                if got["gcc"][:4] != got["clang"][:4]:
                    raise ProofError(f"code {ci}, stdin {stdin!r}, files {seed!r}: gcc and clang disagree: "
                                     f"{got['gcc'][:4]!r} against {got['clang'][:4]!r}")
                rec.update(out=got["gcc"][0], status=got["gcc"][1], warn=got["gcc"][4])
                # Kept only when there is something, so a plate from before r14 records what it did.
                if got["gcc"][2]:
                    rec["err"] = got["gcc"][2]
                if got["gcc"][3]:
                    rec["files"] = got["gcc"][3]
            if proof.trace:
                rec["steps"] = record(code, stdin, args, seed)
                if "out" in rec and rec["steps"][-1]["out"] != rec["out"]:
                    raise ProofError(f"code {ci}: under gdb it printed {rec['steps'][-1]['out']!r}, "
                                     f"and {rec['out']!r} without")
            runs.append(rec)
    return runs


def load_runs() -> dict:
    return json.loads(RUNS.read_text(encoding="utf-8")) if RUNS.exists() else {}


def main() -> int:
    args = sys.argv[1:]
    if "--selftest" in args:
        return selftest()
    only = next((a.split("=", 1)[1].split(",") for a in args if a.startswith("--only=")), None)
    everything = "--all" in args
    kit, plates = B.plate_kit("c")
    have = load_runs()
    todo = []
    for pid, p in plates.items():
        h = kit.proof_hash(p.proof, B.plate_tools(p.proof.trace))
        picked = any(pid == o or pid.startswith(o + ".") for o in only) if only else (
            everything or pid not in have or have[pid]["hash"] != h)
        if picked:
            todo.append((pid, p, h))
    out = dict(have)
    if not only:
        for pid in set(out) - set(plates):
            del out[pid]          # a plate that no longer exists
    fails = []
    with cf.ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
        futs = {pool.submit(run_proof, p.proof): (pid, h) for pid, p, h in todo}
        for f in cf.as_completed(futs):
            pid, h = futs[f]
            try:
                out[pid] = {"hash": h, "runs": f.result()}
                print(f"  ok   {pid}")
            except (ProofError, RecordError) as e:
                fails.append(pid)
                print(f"  FAIL {pid}: {e}")
    RUNS.write_text(json.dumps(dict(sorted(out.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    traces = sum(1 for e in out.values() for r in e["runs"] if "steps" in r)
    print(f"runs.json: {len(out)} plates, {sum(len(e['runs']) for e in out.values())} runs, "
          f"{traces} recordings; {len(todo) - len(fails)} refreshed, {len(fails)} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
