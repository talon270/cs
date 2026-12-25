"""
BUILD · DRILLS
Assembles c-drill.html from build/drill/, java-drill.html from
build/drill-java/ and linux-drill.html from build/drill-linux/: the questions
in content.py, the lessons in learn/, the explanations in why/. All three pages
share the scheduler in drill/sched.js and the page in drill/shell.html; COURSES
holds everything that differs.

  · readings_html  the line-by-line reading under each code cell of a round that
              has a lines file, and a refusal of a line with none
  · reminder_strip  the "C you will see in this round" strip at the top of each C and
              DS lesson, from drill/glossary.py (PLAN-teach-everything.md, A5, B3)
  · resolve   `src` items from the CSD101 traces, `err` items from the error
              transcripts, both already proven by running them
  · merge     each round's lesson, and one explanation section per item
  · flow      a <!--flow:id--> in a lesson or a question, drawn by drill/flow.py
  · refuse    a duplicate or malformed id, an item with no explanation, an
              explanation with no item, a trace whose gcc and clang answers
              differ, an mcq whose answer index is out of range
  · embed     for a course with cc, xcc's compiler bundle (drill/cc/), and each
              checkable code card's test and expected output
  · write     c-drill.html, with the data as one JSON block

An id is a card's identity in your saved schedule. Renaming one orphans its
history, so the build refuses anything that is not `rNN.slug` and never
derives an id from position or text — the DOM207 drill keyed by position, and
deleting one question there blanks the Missed pile (PLAN-c-drill.md, A1).

    python3 build/build_drill.py [--course c|java|linux|ds]    (default c)

The output means: every question the page asks, with the answer it will accept.
Whether those answers are true is build/verify_drill.py's job, not this one's.
"""

from __future__ import annotations

import base64
import functools
import hashlib
import html
import importlib.util
import json
import random
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CS = HERE.parent
sys.path.insert(0, str(HERE))

import content_csd101 as T  # noqa: E402
import content_csd101_out as TO  # noqa: E402
import content_errors as E  # noqa: E402
import readings  # noqa: E402
from drill import flow  # noqa: E402

# One engine, one table. Everything that differs between the drills is here;
# shell.html and sched.js are shared, so a fix to one drill fixes both.
COURSES = {
    "c": dict(dir=HERE / "drill", out=CS / "c-drill.html", lang="C", banner="C DRILL",
              key="studyTools.cdrill.v1", slug="c-drill", ideas=True, mocks=True, cc=True, teach=True,
              palette=(HERE / "drill" / "palette-c.css"), palette_dark=(HERE / "drill" / "palette-c-dark.css")),
    "java": dict(dir=HERE / "drill-java", out=CS / "java-drill.html", lang="Java", banner="JAVA DRILL",
                 key="studyTools.jdrill.v1", slug="java-drill",
                 palette=(HERE / "drill" / "palette-java.css"), palette_dark=None),
    "linux": dict(dir=HERE / "drill-linux", out=CS / "linux-drill.html", lang="Linux", banner="LINUX DRILL",
                  key="studyTools.ldrill.v1", slug="linux-drill",
                  palette=(HERE / "drill" / "palette-linux.css"), palette_dark=(HERE / "drill" / "palette-linux-dark.css")),
    # CSD102 Data Structures, in C (PLAN-ds-drill.md). Rounds are r01-r12 inside its own page and its
    # own storage key, so an id never meets one of the C drill's. Its mocks are built from its cards (B5).
    "ds": dict(dir=HERE / "drill-ds", out=CS / "ds-drill.html", lang="DS", banner="DS DRILL",
               eyebrow="CSD102 data structures, in C",
               key="studyTools.dsdrill.v1", slug="ds-drill", ideas=True, mocks=True, cc=True, teach=True,
               palette=(HERE / "drill-ds" / "palette-ds.css"), palette_dark=(HERE / "drill-ds" / "palette-ds-dark.css")),
}

# The in-page C check (PLAN-c-drill-exam.md B5): xcc, built as drill/cc/SOURCE.md says.
# A code card keeps its test only if xcc prints the model answer's expected output;
# verify_drill.py --cc proves that for every card not named here, and that each one
# named here still fails, so neither list can go stale.
CC_SELF = {
    "r11.fact-rec": "xcc's long is 32 bits, so 15! does not fit: the model answer prints 2004310016 there",
}
# Checkable cards whose test cannot see one kind of wrong answer. The page prints the
# reason beside every match, in the sentence that says the output matched.
CC_BLIND = {
    "r09.selection-sort": "A loop that runs one pass too far reads the element past the array and writes it back unchanged; "
                          "no output shows that, and xcc has no sanitizer to see it.",
    "r14.args-max": "The test runs the program once, with 7 -3 12 5, so it cannot see a program that refuses a single number.",
}

# The DS drill's own, for the same reason and with the same wording: its ids are not the C drill's.
CC_BLIND_DS = {
    "r09.code-kruskal": "A loop that runs one slot too far writes team[VERTS], one past the array; "
                        "no output shows that, and xcc has no sanitizer to see it.",
}

ID = re.compile(r"^r\d\d\.[a-z0-9-]+$")
# A card moved to a later round keeps its id, because the saved schedule hangs on it.
# Both moved on 2026-12-15: their answers use loops and arrays, which round 1 had not
# taught yet (PLAN-teach-everything.md, B7).
MOVED = {"r01.print-bits": "r05", "r01.to-binary": "r06"}
OPT_CODE_TAG = re.compile(r"<code>(.*?)</code>", re.S)
SECTION = re.compile(r'<section data-id="([^"]+)">(.*?)</section>', re.S)
KINDS = {"mcq", "multi", "out", "fixline", "code"}
# The kinds only a course with error outcomes and the exam's shapes asks (PLAN-ds-drill.md B1).
DS_KINDS = {"multi", "fixline"}
MAIN = re.compile(r"\bint\s+main\s*\(")

# Two trace answers are undefined behaviour, so neither can be an output card:
# T2 passes an int to %f, T3 modifies i twice unsequenced. Round 3 asks about
# the rule instead.
UB_TRACES = {"T2", "T3"}


class BuildError(Exception):
    pass


@functools.lru_cache(maxsize=None)
def content(course: str, name: str = "content"):
    """A course's content.py (or mocks.py), loaded under its own module name so
    the two drills' modules never shadow each other on sys.path."""
    spec = importlib.util.spec_from_file_location(f"{name}_{course}", COURSES[course]["dir"] / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# The box's tools (PLAN-linux-drill.md B1 step 3): the command that prints the
# version, and the pattern that picks the number out of its first line.
LINUX_TOOLS = (("bash", ["bash", "--version"], r"version (\S+?)(?:\(|\s|$)"),
               ("coreutils", ["ls", "--version"], r"(\d+(?:\.\d+)+)"),
               ("util-linux", ["unshare", "--version"], r"(\d+(?:\.\d+)+)"),
               ("iproute2", ["ip", "-V"], r"(\d+(?:\.\d+)+)"),
               ("procps-ng", ["ps", "--version"], r"(\d+(?:\.\d+)+)"),
               ("bubblewrap", ["bwrap", "--version"], r"(\d+(?:\.\d+)+)"))


def tool_versions(course: str) -> dict[str, str]:
    """The compilers, or for Linux the sandbox's tools, the verifier proves
    answers with, named on the page."""
    if course == "linux":
        out = {}
        for name, cmd, pat in LINUX_TOOLS:
            try:
                line = (subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout.splitlines() or [""])[0]
            except OSError:
                line = ""
            m = re.search(pat, line)
            out[name] = next((g for g in m.groups() if g), "unknown") if m else "unknown"
        return out
    if course == "java":
        try:
            v = subprocess.run(["javac", "-version"], capture_output=True, text=True, timeout=10)
            return {"javac": (v.stdout + v.stderr).strip().removeprefix("javac ") or "unknown"}
        except OSError:
            return {"javac": "unknown"}
    out = {}
    for cc, arg in (("gcc", "-dumpfullversion"), ("clang", "-dumpversion")):
        try:
            out[cc] = subprocess.run([cc, arg], capture_output=True, text=True, timeout=10).stdout.strip() or "unknown"
        except OSError:
            out[cc] = "unknown"
    return out


# The faces Chrome renders the drills in (CDP getPlatformFontsForNode over every
# view, 2026-12-09), embedded as WOFF subsets: until then the look existed only
# on a machine with these fonts installed. build/gen_fonts.py cuts them.
FONT_DIR = HERE / "drill" / "fonts"
FONT_FACES = [("Inter", 400), ("Inter", 500), ("Inter", 600), ("Inter", 700),
              ("JetBrains Mono", 400), ("JetBrains Mono", 500), ("JetBrains Mono", 600),
              ("JetBrains Mono", 700), ("JetBrains Mono", 800), ("Noto Sans", 900)]


def font_file(family: str, weight: int) -> Path:
    return FONT_DIR / f"{family.lower().replace(' ', '-')}-{weight}.woff"


def font_css() -> str:
    """One @font-face per subset, its file as a data: URI, so no font is ever
    fetched and none is borrowed from the machine."""
    rules = []
    for family, weight in FONT_FACES:
        f = font_file(family, weight)
        if not f.exists():
            raise BuildError(f"font subset {f.name} is missing: run python3 build/gen_fonts.py")
        data = base64.b64encode(f.read_bytes()).decode("ascii")
        rules.append(f'@font-face {{ font-family: "{family}"; font-weight: {weight}; font-style: normal; '
                     f'font-display: block; src: url(data:font/woff;base64,{data}) format("woff") }}')
    return "\n".join(rules)


def uncovered(page: str) -> list[str]:
    """Characters in the page that no embedded subset draws: each would
    render in whatever face the reader's machine happens to have."""
    cov = FONT_DIR / "covered.txt"
    have = set(cov.read_text(encoding="utf-8")) if cov.exists() else set()
    return sorted({c for c in page if c not in have and c not in "\n\r\t"})


PLATE_MARK = re.compile(r"<!--plate:([a-z0-9.-]+)-->")


@functools.lru_cache(maxsize=None)
def plate_kit(course: str):
    """A course's plate kit (drill/machines.py) and its plates, by id, or
    (None, {}) for a course whose content folder holds no plates/ (A3: plates
    stay C-only). Each plates/rNN.py defines PLATES."""
    d = COURSES[course]["dir"]
    if not (d / "plates").is_dir():
        return None, {}
    if "machines" not in sys.modules:
        spec = importlib.util.spec_from_file_location("machines", d / "machines.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["machines"] = mod
        spec.loader.exec_module(mod)
    kit = sys.modules["machines"]
    found = {}
    for path in sorted((d / "plates").glob("r[0-9][0-9].py")):
        spec = importlib.util.spec_from_file_location(f"plates_{course}_{path.stem}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for p in mod.PLATES:
            if not p.pid.startswith(path.stem + "."):
                raise BuildError(f"plates/{path.name}: plate {p.pid} belongs to another round")
            if p.pid in found:
                raise BuildError(f"plate {p.pid} is defined twice")
            if not p.breaks.strip():
                raise BuildError(f"plate {p.pid} has no line saying where the machine stops matching C")
            found[p.pid] = p
    return kit, found


@functools.lru_cache(maxsize=None)
def plate_tools(trace: bool) -> dict[str, str]:
    """The tools a plate's runs depend on: the two compilers, and gdb for a
    recording. A change in any of them makes the recorded runs stale."""
    tools = dict(tool_versions("c"))
    if trace:
        try:
            line = subprocess.run(["gdb", "--version"], capture_output=True, text=True, timeout=10).stdout.splitlines()[0]
            tools["gdb"] = line.split()[-1]
        except (OSError, IndexError):
            tools["gdb"] = "unknown"
    return tools


def resolve_plates(course: str, rid: str, notes: str, placed: set[str]) -> str:
    """Each <!--plate:rNN.slug--> in a lesson becomes the rendered plate. A
    marker with no plate, a plate run that is missing or stale, or a marker in
    a course with no plates refuses the build."""
    marks = PLATE_MARK.findall(notes)
    if not marks:
        return notes
    kit, plates = plate_kit(course)
    if kit is None:
        raise BuildError(f"{rid}: plate markers in a course with no plates/: {marks}")
    runs = json.loads((COURSES[course]["dir"] / "plates" / "runs.json").read_text(encoding="utf-8"))
    tools = {True: plate_tools(True), False: plate_tools(False)}

    def one(m: re.Match) -> str:
        pid = m.group(1)
        if pid not in plates:
            raise BuildError(f"{rid}: marker for plate {pid}, which no plates/*.py defines")
        if not pid.startswith(rid + "."):
            raise BuildError(f"{rid}: plate {pid} belongs to another round's lesson")
        if pid in placed:
            raise BuildError(f"plate {pid} is placed twice")
        p, rec = plates[pid], runs.get(pid)
        if rec is None or rec["hash"] != kit.proof_hash(p.proof, tools[p.proof.trace]):
            raise BuildError(f"plate {pid}: its recorded run is missing or stale: run python3 build/gen_plates.py")
        placed.add(pid)
        return kit.render(p, rec["runs"])

    return PLATE_MARK.sub(one, notes)


IDEA = re.compile(r"(?=<h3[ >])")
PLATE_FIG = re.compile(r'<figure class="plate".*?</figure>', re.S)
PLATE_ID = re.compile(r'<figure class="plate" data-plate="([^"]+)"')
HEAD_ID = re.compile(r'^<h3 data-id="([^"]+)">')
HEADING = re.compile(r"(\d+)\. (.+)", re.S)
LESSON_MAP = re.compile(r'<div class="lesson-map">.*?</div>', re.S)
MAP_ITEM = re.compile(r"<li>(.*?)</li>", re.S)


def ideas(notes: str, rid: str = "", index: dict | None = None) -> str:
    """Each idea, an <h3> and everything up to the next, becomes a
    <section class="idea">, so the page can lay it out as one unit: an idea
    with a plate as text beside its machine, any other idea as two columns of
    its own blocks in their written order. learn/*.html stays flat; the
    verifier reads the cells from there.

    With index (a course whose COURSES entry sets ideas), each section gets an
    address, data-idea: the id of the plate placed in it, or, for an idea with
    no plate, the data-id on its <h3>. index gains {id: {round, n, title}} for
    the page's links, and the lesson map's items become buttons to their idea."""
    head, *chunks = IDEA.split(notes)
    out, order = [], []
    for n, chunk in enumerate(chunks, 1):
        h, _, body = chunk.partition("</h3>")
        figs = PLATE_FIG.findall(body)
        attr = ""
        if index is not None:
            own = HEAD_ID.match(h)
            h = HEAD_ID.sub("<h3>", h)
            if own and figs:
                raise BuildError(f"{rid} idea {n}: a plate names it already; drop the data-id on its <h3>")
            iid = own.group(1) if own else (PLATE_ID.findall("".join(figs)) or [None])[0]
            if iid is None:
                raise BuildError(f"{rid} idea {n}: no plate and no data-id on its <h3>, so nothing can link to it")
            if not ID.match(iid) or not iid.startswith(rid + "."):
                raise BuildError(f"{rid} idea {n}: its id {iid!r} is not {rid}.slug")
            if iid in index:
                raise BuildError(f"idea {iid} is the address of two ideas")
            m = HEADING.fullmatch(h[len("<h3>"):].strip())
            if not m or int(m.group(1)) != n:
                raise BuildError(f"{rid} idea {n}: its heading is not numbered {n}")
            index[iid] = {"round": rid, "n": n, "title": m.group(2)}
            order.append(iid)
            attr = f' data-idea="{iid}" tabindex="-1"'
        if figs:
            text = PLATE_FIG.sub("", body).strip()
            out.append(f'<section class="idea plated"{attr}>{h}</h3><div class="t">{text}</div>'
                       f'<div class="p">{"".join(figs)}</div></section>\n')
        else:
            out.append(f'<section class="idea"{attr}>{h}</h3>{body.strip()}</section>\n')
    if index is not None:
        head = lesson_map(head, rid, order, index)
    return head + "".join(out)


def lesson_map(head: str, rid: str, order: list[str], index: dict) -> str:
    """The lesson map's items become buttons that scroll to their idea. The
    build refuses a map that lists a different number of ideas, or words one
    differently from its heading, so a button never lands on the wrong idea."""
    m = LESSON_MAP.search(head)
    if not m:
        raise BuildError(f"{rid}: no lesson map before the first idea")
    items = MAP_ITEM.findall(m.group(0))
    if len(items) != len(order):
        raise BuildError(f"{rid}: the lesson map lists {len(items)} ideas; the lesson has {len(order)}")
    for text, iid in zip(items, order):
        if text != index[iid]["title"]:
            raise BuildError(f"{rid}: map item {text!r} is not idea {iid}'s heading {index[iid]['title']!r}")
    ids = iter(order)
    new = MAP_ITEM.sub(lambda i: f'<li><button class="goto" type="button" data-goto="{next(ids)}">{i.group(1)}</button></li>',
                       m.group(0))
    return head[:m.start()] + new + head[m.end():]


TABLE = re.compile(r"<table\b.*?</table>", re.S)
ROW = re.compile(r"<tr>(.*?)</tr>", re.S)


def readings_html(course: str, rid: str, notes: str) -> str:
    """Put a "Line by line" reading under each code cell, from lines/<rid>.py.
    A round with no lines file is returned as it is (PLAN-teach-everything.md, A1)."""
    lines = readings.load(COURSES[course]["dir"], rid)
    if lines is None:
        return notes
    per_cell, used = iter(readings.cell_lines(notes)), set()

    def show(m: re.Match) -> str:
        rows = []
        for line in next(per_cell):
            if line not in lines:
                raise BuildError(f"{rid}: no reading for {line!r}")
            used.add(line)
            if "\\'" in lines[line]:
                # r'...\'s...' keeps the backslash, and the page then shows it (W13, 2026-12-14).
                raise BuildError(f"{rid}: the reading for {line!r} shows a backslash before a quote; write ’")
            say = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(lines[line], quote=False))
            rows.append(f"<dt><code>{html.escape(line, quote=False)}</code></dt><dd>{say}</dd>")
        if not rows:
            return m.group(0)
        return m.group(0) + '<details class="read" open><summary>Line by line</summary><dl>' + "".join(rows) + "</dl></details>"

    out = readings.CELL.sub(show, notes)
    for key in lines:
        if key not in used:
            raise BuildError(f"{rid}: reading for a line the lesson does not show: {key!r}")
    return out


def table_labels(notes: str) -> str:
    """Each body cell of a lesson table gets data-th, its column's name from
    the header row, so on a phone the row can stack as name: value pairs.
    Every lesson table has one header row of <th> and no spans (checked here)."""
    def one(m: re.Match) -> str:
        t = m.group(0)
        rows = ROW.findall(t)
        names = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<th\b[^>]*>(.*?)</th>", rows[0], re.S)]
        if not names or "span=" in t or len(re.findall(r"<t[hd]\b", rows[0])) != len(names):
            raise BuildError(f"a lesson table needs one header row of <th> and no spans: {t[:80]!r}")
        col = iter([])

        # The cell's content goes in one span: stacked, the cell is a two-column grid,
        # and loose text and <code> would each become a grid item of their own.
        def cell(c: re.Match) -> str:
            name = next(col, "")
            return f'<td data-th="{html.escape(name)}"{c.group(1)}><span class="v">{c.group(2)}</span></td>'

        def row(r: re.Match) -> str:
            nonlocal col
            col = iter(names)
            return "<tr>" + re.sub(r"<td\b([^>]*)>(.*?)</td>", cell, r.group(1), flags=re.S) + "</tr>"
        return ROW.sub(row, t)
    return TABLE.sub(one, notes)


MOCK_ID = re.compile(r"^m\d+$")
MOCK_Q = re.compile(r"^(m\d+)\.[a-z0-9-]+$")
MOCK_KEYS = ("id", "title", "mins", "marks", "rounds", "model")
PART_KEYS = ("t", "marks", "label", "a", "alt", "points", "blind")   # what the page marks with; wrong is the verifier's
# With the in-page compiler (B6), a blank or code box keeps its test, so your answer is
# marked by running it; without one, blanks fall back to their accepted forms.
PART_RUN_KEYS = ("test", "expect")


# A card asked on a paper (PLAN-ds-drill.md B5) keeps its own words; these stand in where
# the card leaves its question to the page.
CARD_Q = {"out": "What happens when this is compiled and run?",
          "fixline": "One line is wrong. Name it, and write it corrected."}


def card_questions(pid: str, sections: list, items: dict) -> list[dict]:
    """A paper written as sections of card ids, expanded into questions. The question is
    the card: its text, code, explanation, idea and answer, so a mock asks nothing the
    verifier has not proved. Options are shuffled per question with a fixed seed: a paper
    prints letters, and every multi card lists a right option first. A fixline is two
    boxes, the line (1) and the line corrected (1), as the papers mark it. An out card in
    a split section gives one 1-mark box per output line."""
    out = []
    for sec, rule, marks, ids, *opt in sections:
        split = bool(opt and opt[0] == "split")
        for cid in ids:
            it = items.get(cid)
            if it is None:
                raise BuildError(f"{pid}: {cid} is not a card")
            t = it["t"]
            q = {"id": f"{pid}.{cid.replace('.', '-')}", "see": it["see"], "sec": f"Section {sec} · {rule}",
                 "q": it.get("q") or CARD_Q[t], "code": it.get("code", ""), "ex": it["ex"], "card": cid}
            if t in ("mcq", "multi"):
                order = list(range(len(it["opts"])))
                random.Random(f"{pid}:{cid}").shuffle(order)
                a = sorted(order.index(j) for j in ([it["a"]] if t == "mcq" else it["a"]))
                q["parts"] = [{"t": t, "marks": marks, "opts": [it["opts"][j] for j in order], "a": a[0] if t == "mcq" else a}]
            elif t == "fixline":
                if marks != 2:
                    raise BuildError(f"{pid}: {cid} is a fixline, 1 mark for the line and 1 for the fix")
                q["parts"] = [{"t": "line", "marks": 1, "a": it["bad"]},
                              {"t": "fix", "marks": 1, "a": it["fix"], "alt": it.get("alt", []), "bad": it["bad"]}]
            elif t == "out":
                # The exam's written form: COMPILE ERROR and the line; RUNTIME ERROR and the
                # line, then what printed before the crash.
                fails = it.get("fails")
                a = (f"COMPILE ERROR {it['line']}" if fails == "compile" else
                     f"RUNTIME ERROR {it['line']}\n{it['a']}".rstrip("\n") if fails == "runtime" else it["a"].rstrip("\n"))
                lines = a.split("\n")
                if split:
                    if fails or len(lines) * 1 != marks:
                        raise BuildError(f"{pid}: {cid} splits into {len(lines)} one-mark boxes, not {marks} marks")
                    q["parts"] = [{"t": "out", "marks": 1, "label": f"Line {n}", "a": x} for n, x in enumerate(lines, 1)]
                else:
                    q["parts"] = [{"t": "out", "marks": marks, "a": a}]
            elif t == "code":
                q["parts"] = [{"t": "code", "marks": marks, "a": it["a"], "test": it["test"], "expect": it["expect"]}]
            else:
                raise BuildError(f"{pid}: {cid} is a {t} card, which a paper cannot ask")
            out.append(q)
    return out


def bank_ids(questions: list[dict]) -> None:
    """Four-digit snippet numbers for a paper with a code bank, fixed by the card id, so the
    bank's order is not the questions' order, as on the printed paper."""
    used = set()
    for q in questions:
        if not q["code"]:
            continue
        n = int(hashlib.sha256(q["card"].encode()).hexdigest(), 16) % 9000 + 1000
        while n in used:
            n += 1
        used.add(n)
        q["bank"] = str(n)


def mocks(course: str, index: dict | None, items: dict) -> list[dict]:
    """The mock papers (PLAN-c-drill-exam.md B3), refused when a sitting could
    store answers under a bad id, a missed question could link nowhere, or the
    marks could not add up to the paper's."""
    if index is None:
        raise BuildError(f"{course}: mock papers link to ideas, so the course needs ideas=True")
    drill, papers, seen = COURSES[course]["dir"], [], set()
    for p in content(course, "mocks").MOCKS:
        pid = p["id"]
        if not MOCK_ID.match(pid) or pid in seen:
            raise BuildError(f"mock {pid!r}: a paper's id is mN, used once")
        seen.add(pid)
        if "sections" in p:
            questions = card_questions(pid, p["sections"], items)
            if p.get("bank"):
                bank_ids(questions)
            for q in questions:
                if q["id"] in seen:
                    raise BuildError(f"{q['id']}: asked twice")
                seen.add(q["id"])
                if index[q["see"]]["round"] not in p["rounds"]:
                    raise BuildError(f"{q['id']}: its card is in {index[q['see']]['round']}, outside the paper's rounds")
            total = sum(x["marks"] for q in questions for x in q["parts"])
            if total != p["marks"]:
                raise BuildError(f"{pid}: its parts add up to {total} marks; the paper says {p['marks']}")
            papers.append({**{k: p[k] for k in MOCK_KEYS}, "bank": bool(p.get("bank")), "questions": questions})
            continue
        why = sections(drill / "why" / f"{pid}.html")
        questions, total = [], 0
        for q in p["questions"]:
            qid, see = q["id"], q["see"]
            m = MOCK_Q.match(qid)
            if not m or m.group(1) != pid or qid in seen:
                raise BuildError(f"{qid}: a question's id is {pid}.slug, used once")
            seen.add(qid)
            if see not in index:
                raise BuildError(f"{qid}: see {see!r} names no idea")
            if index[see]["round"] not in p["rounds"]:
                raise BuildError(f"{qid}: see {see} is in {index[see]['round']}, outside the paper's rounds")
            if qid not in why:
                raise BuildError(f"{qid}: no explanation in why/{pid}.html")
            for part in q["parts"]:
                if part["t"] not in ("out", "blank", "code") or not isinstance(part["marks"], int) or part["marks"] < 1:
                    raise BuildError(f"{qid}: a part is an out, blank or code box worth 1 mark or more")
                if part["t"] != "out" and ("{a}" not in part.get("test", "") or not part.get("expect")):
                    raise BuildError(f"{qid}: a blank or code box needs a test with {{a}} and the output it expects")
                if part["t"] == "code" and not part.get("points"):
                    raise BuildError(f"{qid}: a code box needs its marking points, for when you mark it yourself")
                total += part["marks"]
            keys = PART_KEYS + (PART_RUN_KEYS if COURSES[course].get("cc") else ())
            questions.append({"id": qid, "see": see, "q": q["q"], "code": q["code"], "ex": why.pop(qid),
                              "parts": [{k: part[k] for k in keys if k in part and (k in PART_KEYS or part["t"] != "out")}
                                        for part in q["parts"]]})
        if total != p["marks"]:
            raise BuildError(f"{pid}: its parts add up to {total} marks; the paper says {p['marks']}")
        if why:
            raise BuildError(f"why/{pid}.html explains questions that do not exist: {sorted(why)}")
        papers.append({**{k: p[k] for k in MOCK_KEYS}, "questions": questions})
    return papers


def sections(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    found: dict[str, str] = {}
    for sid, body in SECTION.findall(path.read_text(encoding="utf-8")):
        if sid in found:
            raise BuildError(f"{path.name}: explanation {sid} appears twice")
        found[sid] = body.strip()
    return found


def from_trace(item: dict, tools: dict[str, str]) -> dict:
    tid = item["src"]
    trace = next((t for t in T.TRACE if t["id"] == tid), None)
    if trace is None:
        raise BuildError(f"{item['id']}: no trace {tid}")
    ans = TO.ANSWERS[tid]
    if tid in UB_TRACES or not ans["stable"] or ans["gcc"] != ans["clang"]:
        raise BuildError(f"{item['id']}: trace {tid} has no single answer, so it cannot be an output card")
    out = {
        "t": "out", "code": trace["code"], "a": ans["gcc"],
        "ex": f"<p>{trace['why']}</p>",
        "from": f"CSD101 trace {tid} · compiled and run under gcc {tools['gcc']} and clang {tools['clang']}: both print this",
    }
    if ans["warns"]:
        out["warn"] = ", ".join(w.strip("[]") for w in ans["warns"])
    # gen_trace.py's warning pattern misses flags ending in "=", such as
    # [-Wimplicit-fallthrough=], so T7 records no warning though gcc gives one.
    if "warn" in item:
        out["warn"] = item["warn"]
    return out


def from_error(item: dict) -> dict:
    """The message is the question; four real snippets are the options.
    Two entries that share a snippet are never offered against each other:
    a distractor that also produces the message is not a wrong answer."""
    eid = item["err"]
    err = next((e for e in E.C_ERRORS if e["id"] == eid), None)
    if err is None:
        raise BuildError(f"{item['id']}: no error transcript {eid}")
    others = sorted((e for e in E.C_ERRORS if e["id"] != eid and e["snippet"] != err["snippet"]),
                    key=lambda e: (e["stage"] != err["stage"], e["id"]))
    picked, seen = [], {err["snippet"]}
    for e in others:
        if e["snippet"] not in seen:
            picked.append(e["snippet"]); seen.add(e["snippet"])
        if len(picked) == 3:
            break
    # Where the right answer sits is fixed per id, so it is not always first.
    pos = int(hashlib.sha1(eid.encode()).hexdigest(), 16) % 4
    opts = picked[:pos] + [err["snippet"]] + picked[pos:]
    return {
        "t": "mcq", "q": "Which program produces this message?", "msg": err["msg"],
        "opts": opts, "a": pos,
        "ex": f"<p><b>What it means.</b> {err['cause']}</p><p><b>What to do.</b> {err['fix']}</p>",
        "from": "Message reproduced on this machine by build/verify_errors.py",
    }


def javafx(item: dict) -> bool:
    """An item whose code, model answer, test or proof touches JavaFX."""
    return "javafx" in " ".join(str(item.get(k, "")) for k in ("code", "a", "test", "proof"))


def authored(item: dict, tools: dict[str, str], course: str) -> dict:
    t = item.get("t")
    if t not in KINDS:
        raise BuildError(f"{item['id']}: kind {t!r} is not one of {sorted(KINDS)}")
    if (t in DS_KINDS or item.get("fails")) and course != "ds":
        raise BuildError(f"{item['id']}: {t} cards and error outcomes are the DS drill's alone")
    keep = ("t", "q", "code", "opts", "a", "stdin", "warn", "args", "fails", "line", "bad", "fix", "alt")
    out = {k: item[k] for k in keep if k in item}
    if "q" in out:
        out["q"] = flow.place(out["q"])
    if "opts" in out:
        # An option is plain text with backticks for code (content.py docstring); the page escapes
        # every tag, so a <code> an author typed would show as the literal word. 74 options in
        # three courses did, and verify_drill.py could not see it. Rewrite it here, once, for
        # every course and for the mock papers, which copy options from these items.
        out["opts"] = [OPT_CODE_TAG.sub(lambda m: f"`{m.group(1)}`", o) for o in out["opts"]]
    if course == "linux" and item.get("unproven"):
        # A6: what the box cannot run makes no output claim, so it is never an
        # output card, and the card says why it was not run.
        if t == "out":
            raise BuildError(f"{item['id']}: an unproven item cannot be an output card")
        if "proof" in item:
            raise BuildError(f"{item['id']}: an unproven item has nothing the box ran, so no proof")
    if t == "mcq":
        if len(item.get("opts", [])) != 4 or not isinstance(item.get("a"), int) or not 0 <= item["a"] < 4:
            raise BuildError(f"{item['id']}: an mcq needs four options and an answer index 0-3")
        if len(set(item["opts"])) != 4:
            raise BuildError(f"{item['id']}: two options are identical")
        if "proof" in item:
            out["from"] = ("The claim was checked by running it in the sandbox" if course == "linux"
                           else "The claim was checked by compiling and running it")
    elif t == "multi":
        n = len(item.get("opts", []))
        a = item.get("a")
        if n not in (4, 5) or len(set(item["opts"])) != n:
            raise BuildError(f"{item['id']}: a multi needs four or five distinct options")
        if not isinstance(a, list) or not a or len(set(a)) != len(a) or not all(isinstance(j, int) and 0 <= j < n for j in a):
            raise BuildError(f"{item['id']}: a multi's answer is a list of one or more distinct option indices")
        if len(item.get("proofs", [])) != n:
            raise BuildError(f"{item['id']}: a multi needs one proof per option, right or wrong")
        out["from"] = "Every option was checked by compiling and running it"
    elif t == "fixline":
        lines = item.get("code", "").split("\n")
        if not MAIN.search(item.get("code", "")):
            raise BuildError(f"{item['id']}: a fixline shows a whole program, so its line numbers are the ones you see")
        if not isinstance(item.get("bad"), int) or not 1 <= item["bad"] <= len(lines) or not lines[item["bad"] - 1].strip():
            raise BuildError(f"{item['id']}: bad must name a non-blank line of the code")
        if not isinstance(item.get("fix"), str) or "\n" in item["fix"] or not isinstance(item.get("expect"), str):
            raise BuildError(f"{item['id']}: a fixline needs a one-line fix and the fixed program's output")
        # broken: what the program does as printed, in the C drill's proof format, run on the code as shown.
        br = item.get("broken") or {}
        said = ("AddressSanitizer reports " + br["ub"] if "ub" in br else "it does not compile" if "error" in br
                else "it prints something else" if "stdout" in br else None)
        if not said:
            raise BuildError(f"{item['id']}: broken, a proof of what the program does as shown, is required")
        out["from"] = (f"Under gcc {tools['gcc']} and clang {tools['clang']}: with the fix the program prints its output; "
                       f"as shown, {said}")
    elif t == "out":
        if not isinstance(item.get("a"), str) or "code" not in item:
            raise BuildError(f"{item['id']}: an output card needs code and a string answer")
        if item.get("fails"):
            if item["fails"] not in ("compile", "runtime") or not isinstance(item.get("line"), int) or not MAIN.search(item["code"]):
                raise BuildError(f"{item['id']}: fails is compile or runtime, with the line, on a whole program")
            if item["fails"] == "compile" and item["a"]:
                raise BuildError(f"{item['id']}: a program that does not compile prints nothing")
        out["from"] = (f"Compiled at Java 8 level and run under OpenJDK {tools['javac']}: prints this" if course == "java"
                       else f"Run in a sandbox under bash {tools['bash']}, coreutils {tools['coreutils']}: prints this"
                       if course == "linux"
                       else f"Compiled under gcc {tools['gcc']} and clang {tools['clang']}: both stop at line {item['line']}"
                       if item.get("fails") == "compile"
                       else f"Compiled and run under gcc {tools['gcc']} and clang {tools['clang']}: both crash at line {item['line']}, "
                            f"and the sanitizers name the fault there"
                       if item.get("fails") == "runtime"
                       else f"Compiled and run under gcc {tools['gcc']} and clang {tools['clang']}: both print this")
    else:
        if not isinstance(item.get("a"), str) or "test" not in item or "expect" not in item:
            raise BuildError(f"{item['id']}: a code card needs a model answer, a test and its expected output")
        out["from"] = ("Model answer compiled at Java 8 level with -Werror and run against a test" if course == "java"
                       else "Model answer run in the sandbox against a test" if course == "linux"
                       else "Model answer compiled with -Werror and run against a test under AddressSanitizer")
        if COURSES[course].get("cc"):
            # CC_SELF and CC_BLIND name the C drill's cards; another course's r11.fact-rec is not that card.
            if course == "c" and item["id"] in CC_SELF:
                out["ccSelf"] = CC_SELF[item["id"]]
            else:
                out["test"], out["expect"] = item["test"], item["expect"]
                blind = CC_BLIND if course == "c" else CC_BLIND_DS if course == "ds" else {}
                if item["id"] in blind:
                    out["ccBlind"] = blind[item["id"]]
    if course == "linux" and item.get("unproven"):
        out["from"] = f"Not run here: {item['unproven']}"
        out["unproven"] = True
    if course == "java" and javafx(item):
        # JavaFX needs Java 11 or later, so these compile at the JDK's own level
        # against the OpenJFX SDK (PLAN-java-drill.md A3, A4). With no SDK on the
        # build machine the card says so instead of claiming a proof.
        import drill_java as J
        out["from"] = (out["from"].replace("at Java 8 level", f"at Java 17 level against OpenJFX {J.FX_VERSION}")
                       if J.FX_LIB.is_dir() else "Not compiled here: no JavaFX SDK on the build machine")
        if not J.FX_LIB.is_dir():
            out["unproven"] = True
    return out


# How a normalised format token reads in the strip; every other token shows as it is.
STRIP_LABEL = {"width": "width, as in %5d", "precision": "precision, as in %.2f",
               "left-align": "left-align, as in %-5d", "zero-pad": "zero-pad, as in %05d",
               "(cast)": "(type) cast"}
_C_IDEAS: dict = {}


def reminder_strip(course: str, rid: str, notes: str, c_ideas: dict) -> str:
    """The strip "C you will see in this round": one row per C construct the round's code uses, its
    lesson does not teach, and the glossary covers: what it does, and a link to the C-drill idea that
    teaches it. `notes` is the lesson as it ships; c_ideas is the C drill's idea index. "" for no rows."""
    import check_teach     # lazy: check_teach imports this module, so a top-level import is circular
    rows = []
    for tok, say, iid in check_teach.strip_for(course, rid, notes):
        if iid not in c_ideas:
            raise BuildError(f"glossary: {tok!r} names idea {iid!r}, which the C drill does not have")
        label = f"idea {int(iid[1:3])}.{c_ideas[iid]['n']}"
        href = f"#{iid[:3]}/learn/{iid}"
        if course == "ds":
            href, label = "c-drill.html" + href, "C drill, " + label
        text = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(say, quote=False))
        rows.append(f'<dt><code>{html.escape(STRIP_LABEL.get(tok, tok), quote=False)}</code></dt>'
                    f'<dd>{text} <a href="{href}">{label}</a></dd>')
    return (f'<details class="cstrip" open><summary>C you will see in this round ({len(rows)})</summary>'
            f'<dl>{"".join(rows)}</dl></details>') if rows else ""


def put_strips(course: str, rounds: list[dict], index: dict | None) -> None:
    """Add each round's strip right after its lesson map (at the top if it has none). A glossary
    id the C drill lacks stops the build, for the DS drill too: it reads the C drill's own index,
    and assemble("c") never builds the DS drill, so the two cannot recurse."""
    if course not in ("c", "ds"):
        return
    if index is None:
        raise BuildError(f"{course}: the reminder strips need the C drill's idea index")
    if course == "ds":
        if not _C_IDEAS:
            _C_IDEAS.update(assemble("c")["ideas"])
        index = _C_IDEAS
    import check_teach     # lazy, as in reminder_strip
    for tok, (_, iid) in check_teach.GLOSSARY.items():
        if iid not in index:
            raise BuildError(f"glossary: {tok!r} names idea {iid!r}, which the C drill does not have")
    for r in rounds:
        # The lesson as written, before its readings: a reading explains each line, so on the
        # finished notes every construct counts as explained and the strip would always be empty.
        strip = reminder_strip(course, r["id"], r["bare"], index)
        m = LESSON_MAP.search(r["notes"])
        at = m.end() if m else 0
        r["notes"] = r["notes"][:at] + strip + r["notes"][at:]


def assemble(course: str) -> dict:
    """Everything the page receives, validated. verify_drill.py calls this too,
    so what it proves is what ships."""
    tools = tool_versions(course)
    drill = COURSES[course]["dir"]
    index = {} if COURSES[course].get("ideas") else None
    rounds, items, ids, placed, raw = [], {}, set(), set(), {}
    for n, r in enumerate(content(course).ROUNDS, 1):
        rid = f"r{n:02d}"
        if r["id"] != rid:
            raise BuildError(f"round {n} has id {r['id']!r}; expected {rid}")
        learn = drill / "learn" / f"{rid}.html"
        if not learn.exists():
            raise BuildError(f"{rid}: no lesson at {learn.relative_to(CS)}")
        why = sections(drill / "why" / f"{rid}.html")
        order = []
        for item in r["items"]:
            iid = item["id"]
            if not ID.match(iid) or not (iid.startswith(rid + ".") or MOVED.get(iid) == rid):
                raise BuildError(f"{iid}: ids are {rid}.slug, lower case, digits and hyphens")
            if iid in ids:
                raise BuildError(f"{iid}: duplicate id")
            ids.add(iid)
            if course != "c" and ("src" in item or "err" in item):
                raise BuildError(f"{iid}: src and err reuse C traces and transcripts; a {COURSES[course]['lang']} item cannot")
            if "src" in item:
                rec = from_trace(item, tools)
            elif "err" in item:
                rec = from_error(item)
            else:
                rec = authored(item, tools, course)
            if iid in why:
                rec["ex"] = why.pop(iid)
            if not rec.get("ex"):
                raise BuildError(f"{iid}: no explanation in why/{rid}.html")
            rec["round"] = rid
            items[iid] = rec
            raw[iid] = item
            order.append(iid)
        if why:
            raise BuildError(f"why/{rid}.html explains items that do not exist: {sorted(why)}")
        plated = resolve_plates(course, rid, flow.place(learn.read_text(encoding="utf-8").strip()), placed)
        notes = table_labels(ideas(readings_html(course, rid, plated), rid, index))
        rounds.append({"id": rid, "title": r["title"], "src": r["src"], "mins": r["mins"],
                       "notes": notes, "items": order, "bare": plated})
    if course in ("c", "ds"):
        put_strips(course, rounds, index)
    for r in rounds:
        del r["bare"]
    for iid, see in see_links(raw, index).items():
        items[iid]["see"] = see
    unplaced = sorted(set(plate_kit(course)[1]) - placed)
    if unplaced:
        raise BuildError(f"plates defined but placed in no lesson: {unplaced}")
    if course in ("c", "ds"):
        for iid in ([*CC_SELF, *CC_BLIND] if course == "c" else [*CC_BLIND_DS]):
            if items.get(iid, {}).get("t") != "code":
                raise BuildError(f"CC_SELF, CC_BLIND or CC_BLIND_DS names {iid}, which is not a code card")
    data = {"rounds": rounds, "items": items, "tools": tools}
    if index is not None:
        data["ideas"] = index      # the idea sheet's links: {id: {round, n, title}}
    if COURSES[course].get("mocks"):
        data["mocks"] = mocks(course, index, items)
    return data


def see_links(raw: dict[str, dict], index: dict | None) -> dict[str, str]:
    """Each card's see, the idea that teaches it (PLAN-c-drill-exam.md B4). A course
    with ideas needs one on every card, naming an idea in the card's own round or an
    earlier one: a miss in round 3 never sends you to a lesson you have not reached.
    A course with no ideas takes none, so a see there is a mistake, not a no-op."""
    out = {}
    for iid, item in raw.items():
        see = item.get("see")
        if index is None:
            if see is not None:
                raise BuildError(f"{iid}: see {see!r}, but this course has no idea addresses")
            continue
        if see is None:
            raise BuildError(f"{iid}: no see; every card names the idea that teaches it")
        if see not in index:
            raise BuildError(f"{iid}: see {see!r} names no idea")
        if index[see]["round"] > MOVED.get(iid, iid[:3]):
            raise BuildError(f"{iid}: see {see} is in a later round than the card")
        out[iid] = see
    return out


def unlinked(data: dict) -> dict[str, list[str]]:
    """Ideas no card points at, by round: a lesson with no card behind it. A list
    for the author to read, not a fault: some ideas (how to read the cells, a
    rules table) teach nothing a card should ask."""
    used = {i["see"] for i in data["items"].values() if "see" in i}
    out: dict[str, list[str]] = {}
    for iid, meta in data.get("ideas", {}).items():
        if iid not in used:
            out.setdefault(meta["round"], []).append(f"{iid} ({meta['title']})")
    return out


def page_json(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# Applies a saved Light or Dark before the first paint, so a dark choice never flashes cream.
# System sets nothing: the CSS follows prefers-color-scheme on its own. Any failure is System.
THEME_HEAD = ('<script>try{var t=JSON.parse(localStorage.getItem("__KEY__")).theme;'
              'if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}catch(e){}</script>')
THEME_UI = """        <div class="theme" role="group" aria-label="Theme">
          <button type="button" data-theme-pick="system" aria-pressed="true">System</button>
          <button type="button" data-theme-pick="light" aria-pressed="false">Light</button>
          <button type="button" data-theme-pick="dark" aria-pressed="false">Dark</button>
        </div>"""


def theme_css(cfg: dict) -> str:
    """The dark palette twice: chosen (data-theme="dark"), and System under a dark preference.
    A course with no dark palette gets nothing, so its page is the same as before dark existed."""
    if not cfg.get("palette_dark"):
        return ""
    d = cfg["palette_dark"].read_text(encoding="utf-8").rstrip("\n")
    return (f':root[data-theme="dark"] {{\n{d}\n}}\n'
            f'@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{\n{d}\n}} }}')


def cc_scripts() -> str:
    """The compiler for the in-page check: xcc's bundle (base64, decoded on the first
    check), its manifest, the worker as text for a Blob URL, and the page side. xcc's
    MIT notice travels with it, as its licence asks."""
    cc = HERE / "drill" / "cc"
    bundle = json.loads((cc / "bundle.json").read_text(encoding="utf-8"))
    worker = (cc / "worker.js").read_text(encoding="utf-8")
    side = (cc / "cc.js").read_text(encoding="utf-8")
    notice = (cc / "LICENSE-xcc").read_text(encoding="utf-8").strip()
    for name, text in (("worker.js", worker), ("cc.js", side), ("LICENSE-xcc", notice)):
        if "</script" in text.lower() or "-->" in text:
            raise BuildError(f"drill/cc/{name} would end its script block early")
    return (f"<!-- The C compiler below is xcc (tyfkda/xcc), compiled to WebAssembly; see build/drill/cc/SOURCE.md.\n{notice}\n-->\n"
            f'<script type="application/json" id="cc-manifest">{json.dumps(bundle["manifest"], separators=(",", ":"))}</script>\n'
            f'<script type="application/octet-stream" id="cc">{bundle["b64"]}</script>\n'
            f'<script type="text/plain" id="cc-worker">{worker}</script>\n'
            f"<script>{side}</script>\n")


def teach_marks(cfg: dict) -> tuple:
    """The Learn tab as one tall page that stops at each output (PLAN-c-teacher.md): a
    stylesheet, a script and two calls into it. A course without teach gets none of them,
    so its page is the same as before the teacher existed."""
    if not cfg.get("teach"):
        return tuple((f"__TEACH{m}__\n", "") for m in ("CSS", "ROUND", "DONE", "JS"))
    font = base64.b64encode((FONT_DIR / "archivo-black-400.woff2").read_bytes()).decode("ascii")
    face = ('@font-face { font-family: "Archivo Black"; font-weight: 400; font-style: normal; font-display: block; '
            f'src: url(data:font/woff2;base64,{font}) format("woff2") }}\n')
    css = (HERE / "drill" / "teach.css").read_text(encoding="utf-8")
    return (("__TEACHCSS__\n", face + css),
            ("__TEACHROUND__\n", '      teach(r, $("#pane"));\n'),
            ("__TEACHDONE__\n", "      if (round && round.after) { round.after(st); return; }\n"),
            ("__TEACHJS__\n", (HERE / "drill" / "teach.js").read_text(encoding="utf-8")))


def page_html(course: str, embed_fonts: bool = True) -> tuple[str, dict]:
    """The finished page and its data. Without embed_fonts, the font rules are
    left out and not checked: gen_fonts.py reads the characters from that one."""
    cfg = COURSES[course]
    data = assemble(course)
    shell = (HERE / "drill" / "shell.html").read_text(encoding="utf-8")
    dark = theme_css(cfg)
    for mark, value in (*teach_marks(cfg), ("__THEMECSS__\n", dark + "\n" if dark else ""),
                        ("__THEMEHEAD__\n", THEME_HEAD + "\n" if dark else ""),
                        ("__THEMEUI__\n", THEME_UI + "\n" if dark else ""), ("__EYEBROW__", cfg.get("eyebrow", f"{cfg['lang']} from zero")), ("__LANG__", cfg["lang"]), ("__BANNER__", cfg["banner"]), ("__KEY__", cfg["key"]),
                        ("__SLUG__", cfg["slug"]), ("__PALETTE__", cfg["palette"].read_text(encoding="utf-8").rstrip("\n")),
                        # The plate runtime is shared: inert on a page with no plates.
                        ("__MACHINES__", (HERE / "drill" / "machines.js").read_text(encoding="utf-8"))):
        shell = shell.replace(mark, value)
    # Checked before the scheduler and the data go in: content may quote C's
    # __LINE__ and the like, and that is not a missed placeholder.
    left = sorted(set(re.findall(r"__[A-Z]+__", shell)) - {"__SCHED__", "__DATA__", "__FONTS__", "__CC__"})
    if left:
        raise BuildError(f"shell.html placeholders with no value: {left}")
    sched = (HERE / "drill" / "sched.js").read_text(encoding="utf-8")
    page = shell.replace("__SCHED__", sched).replace("__CC__\n", cc_scripts() if cfg.get("cc") else "").replace("__DATA__", page_json(data))
    if not embed_fonts:
        return page.replace("__FONTS__", ""), data
    gaps = uncovered(page)
    if gaps:
        raise BuildError(f"characters no embedded font draws: {' '.join(f'U+{ord(c):04X}' for c in gaps)}; "
                         f"run python3 build/gen_fonts.py")
    return page.replace("__FONTS__", font_css(), 1), data


def main() -> int:
    args = sys.argv[1:]
    course = args[args.index("--course") + 1] if "--course" in args[:-1] else "c"
    if course not in COURSES:
        print(f"unknown course {course!r}; one of {sorted(COURSES)}")
        return 2
    cfg = COURSES[course]
    try:
        page, data = page_html(course)
    except BuildError as e:
        print(f"build refused: {e}")
        return 1
    cfg["out"].write_text(page, encoding="utf-8")
    kinds = {k: sum(1 for i in data["items"].values() if i["t"] == k) for k in sorted(KINDS)}
    reused = sum(1 for r in content(course).ROUNDS for i in r["items"] if "src" in i or "err" in i)
    print(f"wrote {cfg['out'].name}: {len(data['rounds'])} rounds, {len(data['items'])} cards "
          f"({', '.join(f'{v} {k}' for k, v in kinds.items())}; {reused} reused), {len(page):,} bytes")
    if "ideas" in data:
        bare = unlinked(data)
        print(f"ideas no card points at: {sum(map(len, bare.values()))} of {len(data['ideas'])}")
        for rid in sorted(bare):
            print(f"  {rid}: {', '.join(bare[rid])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
