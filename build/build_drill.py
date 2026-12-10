"""
BUILD · DRILLS
Assembles c-drill.html from build/drill/ and java-drill.html from
build/drill-java/: the questions in content.py, the lessons in learn/, the
explanations in why/. Both pages share the scheduler in drill/sched.js and the
page in drill/shell.html; COURSES holds everything that differs.

  · resolve   `src` items from the CSD101 traces, `err` items from the error
              transcripts, both already proven by running them
  · merge     each round's lesson, and one explanation section per item
  · refuse    a duplicate or malformed id, an item with no explanation, an
              explanation with no item, a trace whose gcc and clang answers
              differ, an mcq whose answer index is out of range
  · write     c-drill.html, with the data as one JSON block

An id is a card's identity in your saved schedule. Renaming one orphans its
history, so the build refuses anything that is not `rNN.slug` and never
derives an id from position or text — the DOM207 drill keyed by position, and
deleting one question there blanks the Missed pile (PLAN-c-drill.md, A1).

    python3 build/build_drill.py [--course c|java]    (default c)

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

# One engine, one table. Everything that differs between the drills is here;
# shell.html and sched.js are shared, so a fix to one drill fixes both.
COURSES = {
    "c": dict(dir=HERE / "drill", out=CS / "c-drill.html", lang="C", banner="C DRILL",
              key="studyTools.cdrill.v1", slug="c-drill",
              palette=(HERE / "drill" / "palette-c.css"), palette_dark=(HERE / "drill" / "palette-c-dark.css")),
    "java": dict(dir=HERE / "drill-java", out=CS / "java-drill.html", lang="Java", banner="JAVA DRILL",
                 key="studyTools.jdrill.v1", slug="java-drill",
                 palette=(HERE / "drill" / "palette-java.css"), palette_dark=None),
}

ID = re.compile(r"^r\d\d\.[a-z0-9-]+$")
SECTION = re.compile(r'<section data-id="([^"]+)">(.*?)</section>', re.S)
KINDS = {"mcq", "out", "code"}

# Two trace answers are undefined behaviour, so neither can be an output card:
# T2 passes an int to %f, T3 modifies i twice unsequenced. Round 3 asks about
# the rule instead.
UB_TRACES = {"T2", "T3"}


class BuildError(Exception):
    pass


@functools.lru_cache(maxsize=None)
def content(course: str):
    """A course's content.py, loaded under its own module name so the two
    drills' content modules never shadow each other on sys.path."""
    spec = importlib.util.spec_from_file_location(f"content_{course}", COURSES[course]["dir"] / "content.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tool_versions(course: str) -> dict[str, str]:
    """The compilers the verifier proves answers with, named on the page."""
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


IDEA = re.compile(r"(?=<h3>)")
PLATE_FIG = re.compile(r'<figure class="plate".*?</figure>', re.S)


def ideas(notes: str) -> str:
    """Each idea, an <h3> and everything up to the next, becomes a
    <section class="idea">, so the page can lay it out as one unit: an idea
    with a plate as text beside its machine, any other idea as two columns of
    its own blocks in their written order. learn/*.html stays flat; the
    verifier reads the cells from there."""
    head, *chunks = IDEA.split(notes)
    out = [head]
    for chunk in chunks:
        h, _, body = chunk.partition("</h3>")
        figs = PLATE_FIG.findall(body)
        if figs:
            text = PLATE_FIG.sub("", body).strip()
            out.append(f'<section class="idea plated">{h}</h3><div class="t">{text}</div>'
                       f'<div class="p">{"".join(figs)}</div></section>\n')
        else:
            out.append(f'<section class="idea">{h}</h3>{body.strip()}</section>\n')
    return "".join(out)


TABLE = re.compile(r"<table\b.*?</table>", re.S)
ROW = re.compile(r"<tr>(.*?)</tr>", re.S)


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
    keep = ("t", "q", "code", "opts", "a", "stdin", "warn", "args")
    out = {k: item[k] for k in keep if k in item}
    if t == "mcq":
        if len(item.get("opts", [])) != 4 or not isinstance(item.get("a"), int) or not 0 <= item["a"] < 4:
            raise BuildError(f"{item['id']}: an mcq needs four options and an answer index 0-3")
        if len(set(item["opts"])) != 4:
            raise BuildError(f"{item['id']}: two options are identical")
        if "proof" in item:
            out["from"] = "The claim was checked by compiling and running it"
    elif t == "out":
        if not isinstance(item.get("a"), str) or "code" not in item:
            raise BuildError(f"{item['id']}: an output card needs code and a string answer")
        out["from"] = (f"Compiled at Java 8 level and run under OpenJDK {tools['javac']}: prints this" if course == "java"
                       else f"Compiled and run under gcc {tools['gcc']} and clang {tools['clang']}: both print this")
    else:
        if not isinstance(item.get("a"), str) or "test" not in item or "expect" not in item:
            raise BuildError(f"{item['id']}: a code card needs a model answer, a test and its expected output")
        out["from"] = ("Model answer compiled at Java 8 level with -Werror and run against a test" if course == "java"
                       else "Model answer compiled with -Werror and run against a test under AddressSanitizer")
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


def assemble(course: str) -> dict:
    """Everything the page receives, validated. verify_drill.py calls this too,
    so what it proves is what ships."""
    tools = tool_versions(course)
    drill = COURSES[course]["dir"]
    rounds, items, ids, placed = [], {}, set(), set()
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
            if not ID.match(iid) or not iid.startswith(rid + "."):
                raise BuildError(f"{iid}: ids are {rid}.slug, lower case, digits and hyphens")
            if iid in ids:
                raise BuildError(f"{iid}: duplicate id")
            ids.add(iid)
            if course == "java" and ("src" in item or "err" in item):
                raise BuildError(f"{iid}: src and err reuse C traces and transcripts; a Java item cannot")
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
            order.append(iid)
        if why:
            raise BuildError(f"why/{rid}.html explains items that do not exist: {sorted(why)}")
        notes = table_labels(ideas(resolve_plates(course, rid, learn.read_text(encoding="utf-8").strip(), placed)))
        rounds.append({"id": rid, "title": r["title"], "src": r["src"], "mins": r["mins"],
                       "notes": notes, "items": order})
    unplaced = sorted(set(plate_kit(course)[1]) - placed)
    if unplaced:
        raise BuildError(f"plates defined but placed in no lesson: {unplaced}")
    return {"rounds": rounds, "items": items, "tools": tools}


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


def page_html(course: str, embed_fonts: bool = True) -> tuple[str, dict]:
    """The finished page and its data. Without embed_fonts, the font rules are
    left out and not checked: gen_fonts.py reads the characters from that one."""
    cfg = COURSES[course]
    data = assemble(course)
    shell = (HERE / "drill" / "shell.html").read_text(encoding="utf-8")
    dark = theme_css(cfg)
    for mark, value in (("__THEMECSS__\n", dark + "\n" if dark else ""),
                        ("__THEMEHEAD__\n", THEME_HEAD + "\n" if dark else ""),
                        ("__THEMEUI__\n", THEME_UI + "\n" if dark else ""), ("__LANG__", cfg["lang"]), ("__BANNER__", cfg["banner"]), ("__KEY__", cfg["key"]),
                        ("__SLUG__", cfg["slug"]), ("__PALETTE__", cfg["palette"].read_text(encoding="utf-8").rstrip("\n")),
                        # The plate runtime is shared: inert on a page with no plates.
                        ("__MACHINES__", (HERE / "drill" / "machines.js").read_text(encoding="utf-8"))):
        shell = shell.replace(mark, value)
    # Checked before the scheduler and the data go in: content may quote C's
    # __LINE__ and the like, and that is not a missed placeholder.
    left = sorted(set(re.findall(r"__[A-Z]+__", shell)) - {"__SCHED__", "__DATA__", "__FONTS__"})
    if left:
        raise BuildError(f"shell.html placeholders with no value: {left}")
    sched = (HERE / "drill" / "sched.js").read_text(encoding="utf-8")
    page = shell.replace("__SCHED__", sched).replace("__DATA__", page_json(data))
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
