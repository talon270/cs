"""
VERIFY · DRILLS
Proves what c-drill.html and java-drill.html claim, by running them.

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
              floor, control sizes, keyboard levers and reduced motion
  (neither)   both
  --course    c (default) or java; Java content is proven by drill_java.py

A pass means: every answer the page will accept is what the program printed
on this machine, and the page behaved as specified in a real browser. It does
not mean an explanation is well written.

    python3 build/verify_drill.py [--course c|java] [--content | --page] [--plates=rNN | --theme]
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


def palette_pairs(path: Path) -> None:
    tok = dict(re.findall(r"--([a-z0-9-]+): (#[0-9a-f]{6})", path.read_text(encoding="utf-8")))
    def lum(h: str) -> float:
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    low = []
    for what, a, b, floor in DARK_PAIRS:
        if a not in tok or b not in tok:
            fail(f"{path.name}: --{a} or --{b} missing")
            continue
        hi, lo = sorted((lum(tok[a]), lum(tok[b])), reverse=True)
        k = (hi + 0.05) / (lo + 0.05)
        low.append((k / floor, what, k))
        if k < floor:
            fail(f"{path.name}: {what} is {k:.2f}:1, under {floor}:1")
    _, what, k = min(low)
    print(f"dark palette: {len(DARK_PAIRS)} pairs at their floors; nearest is {what}, {k:.2f}:1")


def content() -> None:
    palette_pairs(B.COURSES["c"]["palette_dark"])
    try:
        data = B.assemble("c")
    except B.BuildError as e:
        fail(f"build refuses the content: {e}")
        return
    src_items = {i["id"]: i for r in B.content("c").ROUNDS for i in r["items"]}
    jobs: dict[str, tuple] = {}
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

    kinds = {k: sum(1 for i in data["items"].values() if i["t"] == k) for k in ("mcq", "out", "code")}
    proofs = sum(1 for i in src_items.values() if "proof" in i)
    errs = sum(1 for i in src_items.values() if "err" in i)
    checked = [c for c in cells if c]
    print(f"content: {kinds['out']} out cards on gcc + clang + sanitizers, {kinds['code']} code answers, "
          f"{proofs} of {kinds['mcq'] - errs} authored mcq carry a proof, {errs} error transcripts, "
          f"{len(checked)} lesson cells run, {len(cells) - len(checked)} marked no-check, "
          f"{lone} lesson code blocks shown without an output (not run)")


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
# The reset dialog against the page dimmed by its backdrop: the dialog rule asks 2.5:1.
DIALOG_CONTRAST = """() => {
          const lum = c => { const v = c.match(/[\\d.]+/g).map(Number); const f = x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); };
            return [.2126 * f(v[0]) + .7152 * f(v[1]) + .0722 * f(v[2]), v[3] === undefined ? 1 : v[3], v]; };
          const dlg = document.getElementById('resetDlg');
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
             "java": ("studyTools.cdrill.v1", "studyTools.c.v1")}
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
    for bad in ("alert(", "confirm(", "@keyframes", "http://", "https://"):
        if bad in text:
            fail(f"page contains {bad!r}")
    if "prefers-reduced-motion" not in text:
        fail("page has no reduced-motion rule")

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        net: list[str] = []
        errs: list[str] = []

        def new_page(width: int = 1500, height: int = 950, when: datetime = t0, scheme: str = "light",
                     motion: str = "no-preference"):
            ctx = browser.new_context(viewport={"width": width, "height": height}, timezone_id="Asia/Kolkata",
                                      color_scheme=scheme, reduced_motion=motion, accept_downloads=True)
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

        if THEME_ONLY:
            theme_checks()
            contrast_checks()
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
        if s.get("v") != 1 or not isinstance(s.get("log"), list) or s["cards"][first]["reps"] != 2 or s["cards"][first]["lapses"] != 0:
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
        for k, label in (("mcq", "Choose one"), ("out", "Write the output"), ("code", "self-marked")):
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
                        if m["wrap"] < 0.65:
                            fail(f"1920px {label}: the page takes {m['wrap']:.0%} of the width, under 65%")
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
                    for rid in ("r04", "r08"):           # the plates, and code with every weight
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
                ctx.close()
        # The card must paint as its computed colour: at 390 px Chromium once painted a 23,080 px
        # squircle card with a hard shadow solid black while getComputedStyle still said white.
        # Every Learn tab at 360 px, the tallest layout: one pixel of main's padding, mid-screen.
        from io import BytesIO
        from PIL import Image
        ctx, pg = new_page(width=360, height=800)
        card = tuple(int(v) for v in re.findall(r"\d+", pg.evaluate("getComputedStyle(document.querySelector('main')).backgroundColor"))[:3])
        painted = 0
        for r in rounds:
            pg.click(f'button.navbtn[data-view="{r["id"]}"]')
            pg.click(f'button.tab[data-view="{r["id"]}"][data-tab="learn"]')
            x, mid = pg.evaluate("""() => { const m = document.querySelector('main'), cs = getComputedStyle(m), b = m.getBoundingClientRect();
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

        # 10 · machine plates
        if course == "c":
            plates_page(new_page, keys, rounds)
        theme_checks()
        contrast_checks()
        browser.close()

    page_report(errs, net)


def main() -> int:
    argv = sys.argv[1:]
    course = argv[argv.index("--course") + 1] if "--course" in argv[:-1] else "c"
    if course not in B.COURSES:
        print(f"unknown course {course!r}; one of {sorted(B.COURSES)}")
        return 2
    global ONLY, THEME_ONLY
    ONLY = next((a.split("=", 1)[1] for a in argv if a.startswith("--plates=")), None)
    THEME_ONLY = "--theme" in argv
    if THEME_ONLY:
        page(course)
    elif ONLY:
        plates_content()
        page(course)
    else:
        args = set(argv) & {"--content", "--page"}
        if not args or "--content" in args:
            content_java() if course == "java" else content()
        if not args or "--page" in args:
            page(course)
    print(f"{'PASS' if not fails else 'FAIL'}: {len(fails)} failure{'s' if len(fails) != 1 else ''}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
