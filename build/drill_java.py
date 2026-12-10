"""
VERIFY · JAVA DRILL CONTENT
Java content proof for java-drill.html, called by verify_drill.py --course java.

  · program   a fragment runs inside Main.main; code with its own main runs
              as written, saved under its public class's name
  · compile   javac --release 8 -Xlint:all,-serial -Werror; JavaFX code at the
              JDK's own level against the OpenJFX SDK
  · repeat    code that starts threads runs 20 times and must print the same
              thing every time (PLAN-java-drill.md A2)
  · proofs    stdout, error, warns, throws, varies
  · cache     one result per (source, flags, input, JDK) in ~/.cache/java-drill,
              so a re-run compiles only what changed

Every `out` answer, `code` model answer, `mcq` proof and lesson cell is
compiled and run. A pass means the page states exactly what OpenJDK prints; it
says nothing about whether a question is well chosen.
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import re
import subprocess
import tempfile
import textwrap
from pathlib import Path

# -serial: a custom exception with no serialVersionUID is how the textbook
# writes one, and the warning would teach serialization the course never covers.
JAVAC = ["javac", "-J-XX:TieredStopAtLevel=1", "-encoding", "UTF-8"]
LINT = ["-Xlint:all,-serial"]
JAVA = ["java", "-XX:TieredStopAtLevel=1"]
# Twenty runs is a choice: a race that shows in under 1 run in 20 can pass (A2).
REPEAT = 20
THREADED = re.compile(r"\b(Thread|Runnable|Executor\w*|synchronized|parallel\w*)\b")
PUBLIC = re.compile(r"\bpublic\s+(?:final\s+|abstract\s+)*class\s+(\w+)")
# java.io.* takes the place of a blank line, so a fragment's line numbers in
# javac messages stay the same as they were with java.util.* alone.
PRELUDE = "import java.util.*;\nimport java.io.*;\npublic class Main {\n    public static void main(String[] args) throws Exception {\n"
FX_VERSION = "17.0.21"
FX_LIB = Path.home() / ".local/share/openjfx-17" / f"javafx-sdk-{FX_VERSION}" / "lib"
FX = ["--module-path", str(FX_LIB), "--add-modules", "javafx.controls"]
CACHE = Path.home() / ".cache" / "java-drill"
# Four cores and about 1 GB free on the build machine: each javac is a JVM.
WORKERS = 4
PROOF_KINDS = {"stdout", "error", "warns", "throws", "varies"}

_jdk = ""
HITS: list[int] = []   # one entry per result read from the cache this run


def jdk() -> str:
    global _jdk
    if not _jdk:
        _jdk = subprocess.run(["javac", "-version"], capture_output=True, text=True).stdout.strip()
    return _jdk


def norm(s: str) -> str:
    """The page's comparison, the same as verify_drill.norm: trailing spaces
    per line and trailing blank lines do not count; everything else does."""
    return "\n".join(l.rstrip() for l in s.replace("\r", "").split("\n")).rstrip("\n")


# A type declared at column 0 means the code is a whole file. Fragments never
# declare classes, so a class the deck shows broken (no main) still compiles
# as the file it is, not as a local class inside Main.main.
WHOLE = re.compile(r"\bstatic\s+void\s+main\s*\(|^(?:public\s+|abstract\s+|final\s+)*(?:class|interface|enum)\s", re.M)


def program(code: str) -> str:
    """A fragment runs inside Main.main; a whole file runs as written."""
    if WHOLE.search(code):
        return code if code.endswith("\n") else code + "\n"
    return PRELUDE + textwrap.indent(code.rstrip(), " " * 8) + "\n    }\n}\n"


def main_of(d: str, public: str) -> str:
    """The class to run: the one that declares main, found with javap. When
    several do (a launcher class calling another's main), the public one."""
    names = [p.stem for p in Path(d).glob("*.class") if "$" not in p.stem]
    hits = [n for n in names
            if "public static void main(java.lang.String[])" in
            subprocess.run(["javap", "-cp", d, n], capture_output=True, text=True).stdout]
    if len(hits) > 1 and public in hits:
        return public
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} classes declare main: {sorted(hits)}; set main_class")
    return hits[0]


def compile_run(code: str, *, stdin: str = "", werror: bool = True, main_class: str | None = None,
                run: bool = True) -> dict:
    """Compile once and run: 20 times if the code starts threads, else once.
    Returns {"cc": javac exit, "cerr": javac stderr, "outs": stdouts,
    "rc": last exit, "err": last stderr, "cached": bool}. No runs if javac fails."""
    src = program(code)
    fx = "javafx" in src
    flags = (["--release", "17"] + FX if fx else ["--release", "8"]) + LINT + (["-Werror"] if werror else [])
    runs = (REPEAT if THREADED.search(src) else 1) if run else 0
    key = hashlib.sha256(json.dumps([jdk(), src, flags, stdin, main_class, runs]).encode()).hexdigest()
    hit = CACHE / f"{key}.json"
    if hit.exists():
        HITS.append(1)
        return dict(json.loads(hit.read_text()), cached=True)
    m = PUBLIC.search(src)
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / f"{m.group(1) if m else 'Main'}.java"
        f.write_text(src, encoding="utf-8")
        c = subprocess.run(JAVAC + flags + ["-d", d, str(f)], capture_output=True, text=True, timeout=120)
        res = {"cc": c.returncode, "cerr": c.stderr, "outs": [], "rc": 0, "err": ""}
        if c.returncode == 0 and runs:
            cls = main_class or main_of(d, f.stem)
            for _ in range(runs):
                try:
                    # cwd=d: a program that writes a file writes it in the throwaway
                    # folder, never in the build folder.
                    r = subprocess.run(JAVA + (FX if fx else []) + ["-cp", d, cls], input=stdin,
                                       capture_output=True, text=True, timeout=30, cwd=d)
                    res["outs"].append(r.stdout)
                    res["rc"], res["err"] = r.returncode, r.stderr
                except subprocess.TimeoutExpired:
                    res["outs"].append("<timeout>")
                    res["rc"], res["err"] = -9, "<timeout>"
    CACHE.mkdir(parents=True, exist_ok=True)
    hit.write_text(json.dumps(res))
    return dict(res, cached=False)


def fxless(code: str) -> bool:
    """False when the code needs JavaFX and the SDK is not on this machine."""
    return "javafx" not in code or FX_LIB.is_dir()


def ran(label: str, r: dict) -> str | None:
    """The shared failures: did not compile, runs disagree."""
    if r["cc"]:
        return f"{label}: does not compile:\n{r['cerr'].strip()[:600]}"
    if len(set(r["outs"])) > 1:
        return f"{label}: {len(r['outs'])} runs gave {len(set(r['outs']))} different outputs"
    return None


def shown(r: dict) -> str:
    """What a lesson's OUT cell shows: stdout, then the first stderr line if the run threw."""
    out = r["outs"][0] if r["outs"] else ""
    if r["rc"]:
        out = out + (r["err"].splitlines() or [""])[0] + "\n"
    return out


def check_out(label: str, code: str, want: str, stdin: str, warn: str | None, main_class: str | None,
              lesson: bool = False) -> str | None:
    if lesson and ": error: " in want:
        # A lesson cell can show what javac says instead of what the program prints.
        r = compile_run(code, werror=False, run=False)
        if r["cc"] == 0:
            return f"{label}: the OUT cell shows a compile error, but it compiled"
        missing = [l for l in want.splitlines() if l.strip() and l.strip() not in r["cerr"]]
        return f"{label}: javac did not say {missing[0]!r}:\n{r['cerr'].strip()[:400]}" if missing else None
    r = compile_run(code, stdin=stdin, werror=warn is None, main_class=main_class)
    msg = ran(label, r)
    if msg:
        return msg
    got = shown(r) if lesson else r["outs"][0]
    if r["rc"] and not lesson:
        return f"{label}: exits {r['rc']}; an output card must run to the end:\n{r['err'].strip()[:400]}"
    if norm(got) != norm(want):
        return f"{label}: printed\n{got!r}\n  the page says\n{want!r}"
    if warn and warn not in r["cerr"]:
        return f"{label}: expected a warning containing {warn!r}; javac said {r['cerr'].strip()[:300]!r}"
    return None


def check_code(label: str, item: dict) -> str | None:
    # Indent the model answer to the placeholder's column, as the C verifier does.
    src = re.sub(r"^([ \t]*)\{a\}", lambda m: textwrap.indent(item["a"], m.group(1)), item["test"], flags=re.M)
    r = compile_run(src, stdin=item.get("stdin", ""), main_class=item.get("main_class"))
    msg = ran(label, r)
    if msg:
        return msg.replace("does not compile", "model answer does not compile with -Werror")
    if r["rc"]:
        return f"{label}: model answer exits {r['rc']}:\n{r['err'].strip()[:400]}"
    if norm(r["outs"][0]) != norm(item["expect"]):
        return f"{label}: printed {r['outs'][0]!r}, expected {item['expect']!r}"
    return None


def check_proof(label: str, item: dict) -> str | None:
    p = item["proof"]
    kind, text = p.get("kind"), p.get("text", "")
    code, stdin = p.get("code", item.get("code", "")), p.get("stdin", "")
    if not code.strip():
        return f"{label}: the proof has no code to run, and the item has none either"
    if kind not in PROOF_KINDS:
        return f"{label}: proof kind {kind!r} is not one of {sorted(PROOF_KINDS)}"
    if kind == "error":
        r = compile_run(code, werror=False, run=False)
        if r["cc"] == 0:
            return f"{label}: proof was meant to fail to compile, and compiled"
        if text not in r["cerr"]:
            return f"{label}: javac failed, but without {text!r}:\n{r['cerr'].strip()[:400]}"
        return None
    if kind == "warns":
        r = compile_run(code, werror=False, run=False)
        if r["cc"]:
            return f"{label}: proof does not compile:\n{r['cerr'].strip()[:400]}"
        if text not in r["cerr"]:
            return f"{label}: javac gave no warning containing {text!r}:\n{r['cerr'].strip()[:300]}"
        return None
    r = compile_run(code, stdin=stdin, werror="warn" not in p, main_class=p.get("main_class"))
    if r["cc"]:
        return f"{label}: proof does not compile:\n{r['cerr'].strip()[:600]}"
    if kind == "varies":
        if len(r["outs"]) < REPEAT:
            return f"{label}: a varies proof needs code that starts a thread, so it runs {REPEAT} times"
        if len(set(r["outs"])) < 2:
            return f"{label}: {REPEAT} runs all printed {r['outs'][0]!r}; the race did not show"
        return None
    if len(set(r["outs"])) > 1:
        return f"{label}: {len(r['outs'])} runs gave {len(set(r['outs']))} different outputs"
    if kind == "throws":
        want = f'Exception in thread "main" {text}'
        if r["rc"] != 1 or want not in r["err"]:
            return f"{label}: expected exit 1 and {want!r}; got exit {r['rc']}, {r['err'].strip()[:300]!r}"
        return None
    if norm(r["outs"][0]) != norm(text):
        return f"{label}: proof printed {r['outs'][0]!r}, expected {text!r}"
    return None


# Every tag the lessons, explanations and questions may use. Anything else is
# code text the browser would swallow as a tag: `List<String>` written without
# &lt; renders as `List`. The checker runs on unescaped text, so only this
# catches it.
TAGS = {"b", "i", "code", "pre", "p", "ol", "ul", "li", "h3", "h4", "table", "tr", "th", "td", "div",
        "details", "summary", "section", "sup", "sub", "br", "span"}


def stray_tags(name: str, text: str) -> list[str]:
    from html.parser import HTMLParser

    found: list[str] = []

    class P(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag not in TAGS:
                found.append(f"{name}: <{tag}> is not markup; escape the < in code as &lt;")
    P().feed(text)
    return found


def check(data: dict, rounds: list, cells: list) -> tuple[list[str], str]:
    """Prove every item and lesson cell. `cells` holds (label, code, out, stdin,
    warn) per lesson IN/OUT pair, or None for one marked `// no-check`.
    Returns (failure messages, summary line)."""
    raw = {i["id"]: i for r in rounds for i in r["items"]}
    jobs: dict[str, tuple] = {}
    unproven = 0
    for iid, it in data["items"].items():
        item = raw[iid]
        if not fxless(json.dumps(item)):
            unproven += 1
            continue
        if it["t"] == "out":
            jobs[iid] = (check_out, iid, item["code"], item["a"], item.get("stdin", ""), item.get("warn"),
                         item.get("main_class"))
        elif it["t"] == "code":
            jobs[iid] = (check_code, iid, item)
        elif "proof" in item:
            jobs[iid] = (check_proof, iid, item)
    skipped = sum(1 for c in cells if c is None)
    for c in cells:
        if c is None:
            continue
        label, code, out, stdin, warn = c
        if not fxless(code):
            unproven += 1
            continue
        jobs[label] = (check_out, label, code, out, stdin, warn, None, True)
    fails: list[str] = []
    drill = Path(__file__).resolve().parent / "drill-java"
    for f in sorted(drill.glob("learn/r*.html")) + sorted(drill.glob("why/r*.html")):
        fails += stray_tags(f"{f.parent.name}/{f.name}", f.read_text(encoding="utf-8"))
    for iid, item in raw.items():
        fails += stray_tags(f"{iid} question", item.get("q", ""))
    with cf.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futs = {pool.submit(j[0], *j[1:]): k for k, j in jobs.items()}
        for f in cf.as_completed(futs):
            try:
                msg = f.result()
            except Exception as e:  # a harness failure names its item, not a traceback
                msg = f"{futs[f]}: {type(e).__name__}: {e}"
            if msg:
                fails.append(msg)
    kinds = {k: sum(1 for i in data["items"].values() if i["t"] == k) for k in ("out", "code", "mcq")}
    proofs = sum(1 for i in raw.values() if "proof" in i)
    lessons = sum(1 for c in cells if c)
    summary = (f"content: out {kinds['out']}, code {kinds['code']}, proofs {proofs} of {kinds['mcq']} mcq, "
               f"lesson cells {lessons} run, {skipped} skipped (no-check), unproven {unproven} (no JavaFX SDK); "
               f"{len(jobs)} checks under {jdk()}, {len(HITS)} of them read from {CACHE}")
    return fails, summary
