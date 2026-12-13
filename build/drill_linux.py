"""
VERIFY · LINUX DRILL CONTENT
Linux content proof for linux-drill.html, called by verify_drill.py --course linux.

  · box       unshare --map-auto outside, bwrap inside: a minimal root with a
              fixed passwd and group (root, ada, lin, share), no network, host
              name drillbox, TZ=UTC, LC_ALL=C, an 80-column pty, commands as
              ada in /home/ada unless an item says as_root (PLAN-linux-drill.md
              A1, A4, A8). The box's files are in drill-linux/box/
  · pin       every file changed in the box is set to 2026-01-01 09:00 before
              each command, so no output carries the wall clock (A2)
  · repeat    every item and lesson idea runs twice, at least one second
              apart, and the two runs must print the same thing
  · guards    an output with today's date or time, this machine's host name,
              login, home path, kernel release or an address, a `total` line,
              a host mount in a listing; code that asks ps for a column a
              clock or a host daemon moves, or stat for a time
  · proofs    prints, exit, refuses

Every `out` answer, `code` model answer, `mcq` proof and lesson output cell is
run in the box. A pass means the page shows exactly what the box printed; where
the box differs from your machine (tmpfs, ada, no systemd), the lesson has to
say so, and nothing here checks that it does.
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import getpass
import html
import os
import re
import shlex
import shutil
import socket
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRILL = HERE / "drill-linux"
BOX = DRILL / "box"
BOX_FILES = ("passwd", "group", "shadow", "gshadow", "login.defs", "rec.sh", "init.sh")
HOME_BYTES = 8 * 1024 * 1024      # /home/ada's tmpfs: df answers stay the same size
TIMEOUT = 30                      # seconds per box run; a hang is a failure, not a wait
GAP = 1.0                         # seconds between an item's two runs (A2)
WORKERS = 8                       # a run is about 30 ms of work; most of an item is the gap
BOX_FAILED = 125                  # init.sh's exit when the box, not the card, failed
PROOF_KINDS = {"prints", "exit", "refuses"}
# A3: the columns that 30 of 30 runs printed the same. Everything else either is
# a clock or is moved by ananicy-cpp renicing by process name.
PS_OK = {"pid", "ppid", "user", "s", "comm", "args"}
PS_CLOCK = {"time": "TIME", "cputime": "TIME", "stime": "STIME", "start": "START", "start_time": "START",
            "lstart": "STARTED", "etime": "ELAPSED", "etimes": "ELAPSED", "bsdtime": "TIME"}
PS_ARG = {"-u", "-U", "-g", "-G", "-p", "-t", "-C", "-q", "--ppid", "--pid", "--user", "--group", "--sort",
          "-s", "--sid", "--tty", "--cols", "--columns", "--width", "--rows", "--lines"}
ANSI = re.compile(r"\x1b\[[0-9;]*m|\x1b\[\?25[lh]")  # colour, and pacman's cursor hide and show
MARK = re.compile(r"\x1e(\S+)\n")
CELL = re.compile(r'(<!-- no-check -->\s*)?<pre class="code"( data-steps)?><code>((?:(?!</code>).)*)</code></pre>'
                  r'(\s*<pre class="out"><code>((?:(?!</code>).)*)</code></pre>)?', re.S)
BOX_NOTE = re.compile(r"<!-- box:([^>]*)-->")
IDEA = re.compile(r"(?=<h3[ >])")


class BoxError(Exception):
    """The box could not run at all: a missing tool, no id range, a fixture that failed."""


@dataclass
class Run:
    out: str
    status: int


def norm(s: str) -> str:
    """The page's comparison, the same as verify_drill.norm: trailing spaces
    per line and trailing blank lines do not count; everything else does."""
    return "\n".join(l.rstrip() for l in s.replace("\r", "").split("\n")).rstrip("\n")


# ---- the box ---------------------------------------------------------------

def preflight() -> str | None:
    """Why the box cannot run on this machine, or None. Never falls back to a
    weaker box: one user would make every owner the same (A1)."""
    for tool in ("unshare", "bwrap", "newuidmap", "newgidmap", "script", "setpriv"):
        if not shutil.which(tool):
            return f"{tool} is not installed"
    me, uid = getpass.getuser(), str(os.getuid())
    for f in ("/etc/subuid", "/etc/subgid"):
        try:
            rows = [l.split(":") for l in Path(f).read_text().splitlines() if l.count(":") == 2]
        except OSError:
            rows = []
        if not any(r[0] in (me, uid) and int(r[2]) >= 65536 for r in rows):
            return f"no {f} range of 65536 ids for this user"
    return None


def _argv(d: str, *, net: bool) -> list[str]:
    return (["unshare", "--user", "--map-root-user", "--map-auto", "--",
             "bwrap", "--tmpfs", "/", "--ro-bind", "/usr", "/usr", "--symlink", "usr/bin", "/bin",
             "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib", "/lib64", "--symlink", "usr/bin", "/sbin",
             "--dir", "/etc", "--dir", "/home", "--dir", "/run", "--ro-bind", d, "/run/box",
             "--size", str(HOME_BYTES), "--tmpfs", "/home/ada",
             "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--chdir", "/home/ada",
             "--unshare-pid", "--unshare-uts", "--unshare-net", "--unshare-ipc", "--hostname", "drillbox",
             "--die-with-parent", "--clearenv", "--setenv", "PATH", "/usr/bin", "--setenv", "TZ", "UTC",
             "--setenv", "LC_ALL", "C"]
            + (["--cap-add", "CAP_NET_ADMIN"] if net else [])
            + ["/usr/bin/bash", "/run/box/init.sh"])


def _box(card: str, *, as_root: bool, net: bool, fx: str) -> Run:
    with tempfile.TemporaryDirectory(prefix="ldrill-") as d:
        os.chmod(d, 0o755)
        for name in BOX_FILES:
            shutil.copy(BOX / name, Path(d) / name)
        (Path(d) / "card.sh").write_text(card, encoding="utf-8")
        (Path(d) / "fx.sh").write_text(fx, encoding="utf-8")
        for f in Path(d).iterdir():
            os.chmod(f, 0o644)
        # ananicy-cpp renices by name; start from 0 so every run starts equal (A3).
        # In a shell, not preexec_fn, which is unsafe when the checker runs threads.
        argv = (["sh", "-c", 'renice -n 0 -p $$ >/dev/null 2>&1; exec "$@"', "sh"] + _argv(d, net=net)
                + ["root" if as_root else "user", "1" if net else "0"])
        try:
            p = subprocess.run(argv, capture_output=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            raise BoxError(f"no answer in {TIMEOUT} s: a command the box cannot finish (mark it unproven or no-check)")
    if p.returncode == BOX_FAILED:
        raise BoxError(p.stderr.decode("utf-8", "replace").strip()[-400:] or "the box failed")
    out = ANSI.sub("", p.stdout.decode("utf-8", "replace").replace("\r\n", "\n"))
    return Run(out, p.returncode)


def card(cells: list[tuple[str, bool]]) -> str:
    """One shell script from cells of (code, steps): each starts with a
    marker, so its output can be cut out again, and line numbers in its step
    frames count from its own first line."""
    lines: list[str] = []
    for n, (code, steps) in enumerate(cells, 1):
        flag = "1" if steps else '""'
        lines.append(f"__cell {n} {flag} {len(lines) + 1}")
        lines += code.rstrip("\n").split("\n")
    lines.append('__cell end "" 0')
    return "\n".join(lines) + "\n"


def run_cells(cells: list[tuple[str, bool]], *, as_root: bool = False, net: bool = False, fx: str = "") -> tuple[list[str], int]:
    """Run the cells in order in one box. Returns each cell's output and the
    last status. A cell that ends the shell leaves the cells after it empty."""
    r = _box(card(cells), as_root=as_root, net=net, fx=fx)
    parts = MARK.split(r.out)
    got = {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}
    return [got.get(str(n), "") for n in range(1, len(cells) + 1)], r.status


def run(script: str, *, as_root: bool = False, net: bool = False, fx: str = "", steps: bool = False) -> Run:
    """One script in a fresh box: what it printed on the pty, and its exit status."""
    outs, status = run_cells([(script, steps)], as_root=as_root, net=net, fx=fx)
    return Run(outs[0], status)


def twice(fn, *args, **kw):
    """Run twice, at least GAP seconds apart; refuse if the two differ (A2)."""
    t = time.monotonic()
    a = fn(*args, **kw)
    time.sleep(max(0.0, GAP - (time.monotonic() - t)))
    b = fn(*args, **kw)
    if a != b:
        raise BoxError("two runs printed different things")
    return a


# ---- guards ----------------------------------------------------------------

def _host_values() -> list[tuple[str, str]]:
    """This machine's identity, read at run time and never written anywhere (A8)."""
    vals = [("host name", socket.gethostname()), ("login name", getpass.getuser()),
            ("home path", str(Path.home())), ("kernel release", os.uname().release)]
    try:
        ips = subprocess.run(["ip", "-4", "-o", "addr"], capture_output=True, text=True, timeout=10).stdout
        vals += [("address", a) for a in re.findall(r"inet (\d+\.\d+\.\d+\.\d+)", ips) if not a.startswith("127.")]
    except OSError:
        pass
    return [(what, v) for what, v in vals if v]


HOST = _host_values()


def leaks(text: str) -> list[str]:
    out = []
    for what, v in HOST:
        pat = rf"(?<![\w.]){re.escape(v)}(?![\w])" if what in ("login name", "host name", "address") else re.escape(v)
        if re.search(pat, text):
            out.append(f"this machine's {what}")
    return out


def clock_faults(text: str) -> list[str]:
    """Today's date in either zone the box or the machine uses, in the forms
    ls, date, /etc/shadow and a person write it; the current minute, unless it is 09:00,
    the pinned time itself."""
    out = []
    now = dt.datetime.now().astimezone()
    # A list, not a set: the two are the same instant, so a set keeps one zone.
    for t in (now, now.astimezone(dt.timezone.utc)):
        mon, day = t.strftime("%b"), t.day
        forms = [rf"\b{mon} +{day}\b", rf"\b{mon} {day:02d}\b", re.escape(t.strftime("%Y-%m-%d")),
                 rf"\b{re.escape(t.strftime('%d/%m'))}\b"]
        # shadow's third field counts days since 1970: useradd writes today's.
        forms.append(rf"(?<![\d.]){(t.date() - dt.date(1970, 1, 1)).days}(?![\d.])")
        if any(re.search(f, text) for f in forms) and "today's date" not in out:
            out.append("today's date")
        for m in (t, t - dt.timedelta(minutes=1)):
            hm = m.strftime("%H:%M")
            if hm != "09:00" and re.search(rf"(?<!\d){hm}(?!\d)", text) and "the current time" not in out:
                out.append("the current time")
    return out


def _commands(code: str) -> list[list[str]]:
    """Each simple command's words, as near as a guard needs: split on the
    shell's separators, then on words; a sudo or env prefix is dropped."""
    found = []
    for seg in re.split(r"\|\|?|&&|;|\n|\$\(|`|\(|\)", code):
        try:
            words = shlex.split(seg, comments=True)
        except ValueError:
            words = seg.split()
        while words and (words[0] in ("sudo", "exec", "command", "time", "watch") or re.match(r"^\w+=", words[0])):
            words = words[1:]
        if words:
            found.append(words)
    return found


def code_faults(code: str) -> list[str]:
    out = []
    for w in _commands(code):
        if w[0] == "ps":
            out += _ps_faults(w[1:])
        elif w[0] == "stat":
            fmt = next((a.split("=", 1)[1] for a in w if a.startswith(("--format=", "--printf="))), None)
            if fmt is None:
                i = next((i for i, a in enumerate(w) if a in ("-c", "--format", "--printf")), None)
                fmt = w[i + 1] if i is not None and i + 1 < len(w) else next((a[2:] for a in w if a.startswith("-c") and len(a) > 2), None)
            if fmt is None:
                out.append("stat without -c prints the change time, which the box cannot pin (A2)")
            elif re.search(r"%[xyzwXYZW]", fmt):
                out.append("stat -c asks for a file time (%x %y %z %w), which the box cannot pin (A2)")
        for i, a in enumerate(w[1:], 1):
            # useradd and usermod only write their -s/--shell argument into the
            # box's /etc/passwd; they never read the host's /usr through it.
            if w[0] in ("useradd", "usermod") and w[i - 1] in ("-s", "--shell"):
                continue
            if re.match(r"^/(usr|proc)(/|$)", a) and not re.match(r"^/proc/(self|\$\$|\d+)(/|$)", a):
                out.append(f"{a} is a host directory (A8)")
    return out


def _ps_faults(args: list[str]) -> list[str]:
    cols, has_o, out, skip = [], False, [], False
    for i, a in enumerate(args):
        if skip:
            skip = False
            continue
        if a in ("-o", "o", "--format", "-O", "O"):
            cols += args[i + 1].split(",") if i + 1 < len(args) else []
            has_o, skip = True, True
        elif a.startswith("--format="):
            cols += a.split("=", 1)[1].split(",")
            has_o = True
        elif re.match(r"^-o.", a):
            cols += a[2:].split(",")
            has_o = True
        elif a in PS_ARG:
            skip = True
        elif a.startswith("-") and not a.startswith("--") and re.search(r"[fFlj]", a[1:]):
            out.append("ps column STIME is a clock (A3)" if re.search(r"[fF]", a) else
                       "ps column PRI is moved by a host daemon (A3)")
        elif not a.startswith("-") and re.fullmatch(r"[a-zA-Z]+", a) and re.search(r"[uvlj]", a):
            out.append("ps column START is a clock (A3)")
    for c in cols:
        c = c.split("=", 1)[0].strip().lower()
        if not c:
            continue
        if c in PS_CLOCK:
            out.append(f"ps column {PS_CLOCK[c]} is a clock (A3)")
        elif c not in PS_OK:
            out.append(f"ps column {c.upper()} is not one of {','.join(sorted(PS_OK))}: a host daemon can move it (A3)")
    if not has_o and not out:
        out.append("ps without -o prints TIME, a clock (A3)")
    return out


def output_faults(text: str) -> list[str]:
    out = [f"output holds {w}" for w in clock_faults(text)]
    out += [f"output holds {w}" for w in leaks(text)]
    if re.search(r"^total \d", text, re.M):
        out.append("a total line is tmpfs-only (A7)")
    if re.search(r"^[dl-][rwxsStT-]{9}\S*\s.*\s(usr|proc)$", text, re.M):
        out.append("the listing shows a host mount, usr or proc (A8)")
    return out


# ---- items and lessons -----------------------------------------------------

def _opts(item: dict, fixtures: dict[str, str], src: dict | None = None) -> dict:
    src = src or item
    name = src.get("fx", item.get("fx", ""))
    if name and name not in fixtures:
        raise BoxError(f"fixture {name!r} is not in this round's FIXTURES")
    return dict(as_root=bool(src.get("as_root", item.get("as_root"))), net=bool(src.get("net", item.get("net"))),
                fx=fixtures.get(name, "") if name else "")


def check_out(label: str, item: dict, fixtures: dict) -> list[str]:
    code = item["code"]
    bad = code_faults(code)
    if bad:
        return [f"{label}: {m}" for m in bad]
    r = twice(run, code, **_opts(item, fixtures))
    bad = output_faults(r.out)
    if bad:
        return [f"{label}: {m}" for m in bad]
    if norm(r.out) != norm(item["a"]):
        return [f"{label}: the box printed\n{r.out!r}\n  the page says\n{item['a']!r}"]
    return []


def check_code(label: str, item: dict, fixtures: dict) -> list[str]:
    src = re.sub(r"^([ \t]*)\{a\}", lambda m: "\n".join(m.group(1) + l if l else l for l in item["a"].split("\n")),
                 item["test"], flags=re.M)
    bad = code_faults(src)
    if bad:
        return [f"{label}: {m}" for m in bad]
    r = twice(run, src, **_opts(item, fixtures))
    bad = output_faults(r.out)
    if bad:
        return [f"{label}: {m}" for m in bad]
    if norm(r.out) != norm(item["expect"]):
        return [f"{label}: the model answer printed {r.out!r}, expected {item['expect']!r}"]
    return []


def check_proof(label: str, item: dict, fixtures: dict) -> list[str]:
    p = item["proof"]
    kind, code = p.get("kind"), p.get("code", item.get("code", ""))
    if kind not in PROOF_KINDS:
        return [f"{label}: proof kind {kind!r} is not one of {sorted(PROOF_KINDS)}"]
    if not code.strip():
        return [f"{label}: the proof has no code to run, and the item has none either"]
    bad = code_faults(code)
    if bad:
        return [f"{label}: {m}" for m in bad]
    r = twice(run, code, **_opts(item, fixtures, p))
    bad = output_faults(r.out)
    if bad:
        return [f"{label}: {m}" for m in bad]
    if kind == "exit":
        return [] if r.status == p.get("status") else [f"{label}: exited {r.status}, the proof says {p.get('status')}"]
    if p.get("text", "") not in r.out:
        return [f"{label}: the box did not print {p.get('text')!r}; it printed {r.out.strip()[:300]!r}"]
    return []


@dataclass
class Idea:
    label: str                 # "r01 idea 2"
    cells: list[tuple]         # (n, code, want or None, steps); want None = run for its effect only
    skipped: int               # cells marked <!-- no-check -->
    as_root: bool = False
    net: bool = False
    fx: str = ""


def lesson_ideas(rid: str, text: str) -> list[Idea]:
    """A lesson's cells, grouped by idea: everything from one <h3> to the next
    runs in one box, in order. A `<!-- box: root net fx=NAME -->` note in the
    idea sets how its box starts."""
    out = []
    for n, chunk in enumerate(IDEA.split(text)):
        note = BOX_NOTE.search(chunk)
        words = note.group(1).split() if note else []
        cells, skipped, k = [], 0, 0
        for m in CELL.finditer(chunk):
            k += 1
            if m.group(1):
                skipped += 1
                if m.group(4):
                    cells.append((k, None, "no-check", False))
                continue
            code = html.unescape(m.group(3))
            want = html.unescape(m.group(5)) if m.group(4) else None
            cells.append((k, code, want, bool(m.group(2))))
        fx = next((w.split("=", 1)[1] for w in words if w.startswith("fx=")), "")
        if cells or skipped:
            out.append(Idea(f"{rid} idea {n}", cells, skipped, "root" in words, "net" in words, fx))
    return out


def check_idea(idea: Idea, fixtures: dict) -> tuple[list[str], int, int]:
    """Returns failures, output cells that matched, step cells run."""
    fails = [f"{idea.label} cell {k}: a no-check cell shows an output the box did not print"
             for k, code, want, _ in idea.cells if code is None]
    cells = [(k, code, want, steps) for k, code, want, steps in idea.cells if code is not None]
    if not cells:
        return fails, 0, 0
    for k, code, _, _ in cells:
        fails += [f"{idea.label} cell {k}: {m}" for m in code_faults(code)]
    if fails:
        return fails, 0, 0
    if idea.fx and idea.fx not in fixtures:
        return [f"{idea.label}: fixture {idea.fx!r} is not in this round's FIXTURES"], 0, 0
    outs, _ = twice(run_cells, [(c, s) for _, c, _, s in cells], as_root=idea.as_root, net=idea.net,
                    fx=fixtures.get(idea.fx, ""))
    ok = 0
    for (k, code, want, steps), got in zip(cells, outs):
        if want is None:
            continue
        bad = output_faults(got)
        if bad:
            fails += [f"{idea.label} cell {k}: {m}" for m in bad]
        elif norm(got) != norm(want):
            fails.append(f"{idea.label} cell {k}: the box printed\n{got!r}\n  the lesson says\n{want!r}")
        else:
            ok += 1
    return fails, ok, sum(1 for c in cells if c[3])


def content_leaks(rids: list[str]) -> list[str]:
    """Every content file of the given rounds, scanned for this machine (A8)."""
    fails = []
    for rid in rids:
        for f in (DRILL / "rounds" / f"{rid}.py", DRILL / "learn" / f"{rid}.html", DRILL / "why" / f"{rid}.html"):
            if f.exists():
                fails += [f"{f.relative_to(DRILL)}: holds {w}" for w in leaks(f.read_text(encoding="utf-8"))]
    return fails


def check(data: dict, rounds: list, fixtures: dict[str, dict[str, str]]) -> tuple[list[str], str]:
    """Prove every item and every lesson cell of the given rounds in the box.
    `data` is what the build assembled; `rounds` the content's ROUNDS;
    `fixtures` {rid: {name: shell}}. Returns (failure messages, summary line)."""
    why = preflight()
    if why:
        return [f"the box cannot run here: {why}"], "content: not run"
    raw = {i["id"]: (r["id"], i) for r in rounds for i in r["items"]}
    jobs: dict[str, tuple] = {}
    unproven = 0
    for iid, it in data["items"].items():
        rid, item = raw[iid]
        fx = fixtures.get(rid, {})
        if "stdin" in item:
            jobs[iid] = (lambda l: [f"{l}: stdin is not supported in the box; use a here-document"], iid)
        elif item.get("unproven"):
            unproven += 1
        elif it["t"] == "out":
            jobs[iid] = (check_out, iid, item, fx)
        elif it["t"] == "code":
            jobs[iid] = (check_code, iid, item, fx)
        elif "proof" in item:
            jobs[iid] = (check_proof, iid, item, fx)
    ideas: list[Idea] = []
    for r in rounds:
        f = DRILL / "learn" / f"{r['id']}.html"
        if f.exists():
            for idea in lesson_ideas(r["id"], f.read_text(encoding="utf-8")):
                ideas.append(idea)
                jobs[idea.label] = (check_idea, idea, fixtures.get(r["id"], {}))
    fails = content_leaks([r["id"] for r in rounds])
    fails += tag_faults(rounds)
    ok_cells = step_cells = 0
    passed = {"out": 0, "code": 0}
    with cf.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futs = {pool.submit(j[0], *j[1:]): k for k, j in jobs.items()}
        for f in cf.as_completed(futs):
            key = futs[f]
            try:
                res = f.result()
            except BoxError as e:
                res = [f"{key}: {e}"]
            except Exception as e:  # a harness failure names its item, not a traceback
                res = [f"{key}: {type(e).__name__}: {e}"]
            if isinstance(res, tuple):
                msgs, ok, steps = res
                ok_cells += ok
                step_cells += steps
            else:
                msgs = res
                kind = data["items"].get(key, {}).get("t")
                if not msgs and kind in passed:
                    passed[kind] += 1
            fails += msgs
    kinds = {k: sum(1 for i in data["items"].values() if i["t"] == k) for k in ("out", "code", "mcq")}
    proofs = sum(1 for _, i in raw.values() if "proof" in i)
    skipped = sum(i.skipped for i in ideas)
    summary = (f"content: out {passed['out']}/{kinds['out']}, code {passed['code']}/{kinds['code']}, "
               f"proofs {proofs} of {kinds['mcq']} mcq, lesson cells {ok_cells} ok, {skipped} skipped, "
               f"unproven {unproven}, step cells {step_cells}; every run twice, {GAP:.0f} s apart")
    return fails, summary


def tag_faults(rounds: list) -> list[str]:
    """Code text the browser would swallow as a tag, such as `sort <file>`
    written without &lt;: the Java checker's list of allowed tags, reused."""
    import drill_java as J
    fails = []
    for r in rounds:
        for f in (DRILL / "learn" / f"{r['id']}.html", DRILL / "why" / f"{r['id']}.html"):
            if f.exists():
                fails += J.stray_tags(f"{f.parent.name}/{f.name}", f.read_text(encoding="utf-8"))
        for item in r["items"]:
            fails += J.stray_tags(f"{item['id']} question", item.get("q", ""))
    return fails


def round_module(rid: str):
    """One round's file, loaded alone: another lane's broken round never
    stops this one's check (A9)."""
    import importlib.util
    path = DRILL / "rounds" / f"{rid}.py"
    if not path.exists():
        raise BoxError(f"no round file rounds/{rid}.py")
    spec = importlib.util.spec_from_file_location(f"linux_round_{rid}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_round(rid: str) -> tuple[list[str], str]:
    """One round alone, with no page: the build's per-item rules, its
    explanations and lesson tables, then every item and cell in the box."""
    import build_drill as B
    try:
        mod = round_module(rid)
    except Exception as e:
        return [f"{rid}: the round file does not load: {type(e).__name__}: {e}"], "content: not run"
    r, fixtures = mod.ROUND, dict(getattr(mod, "FIXTURES", {}))
    fails: list[str] = []
    if r.get("id") != rid:
        fails.append(f"rounds/{rid}.py holds round {r.get('id')!r}")
    tools = B.tool_versions("linux")
    try:
        why = B.sections(DRILL / "why" / f"{rid}.html")
        learn = DRILL / "learn" / f"{rid}.html"
        if not learn.exists():
            fails.append(f"{rid}: no lesson at learn/{rid}.html")
        else:
            B.table_labels(B.ideas(learn.read_text(encoding="utf-8").strip(), rid, None))
    except B.BuildError as e:
        return fails + [f"build refuses the round: {e}"], "content: not run"
    items, seen = {}, set()
    for item in r["items"]:
        iid = item.get("id", "")
        explained = why.pop(iid, None) is not None
        try:
            if not B.ID.match(iid) or not iid.startswith(rid + "."):
                raise B.BuildError(f"{iid}: ids are {rid}.slug, lower case, digits and hyphens")
            if iid in seen:
                raise B.BuildError(f"{iid}: duplicate id")
            if "src" in item or "err" in item:
                raise B.BuildError(f"{iid}: src and err reuse C traces and transcripts; a Linux item cannot")
            seen.add(iid)
            items[iid] = B.authored(item, tools, "linux")
            if not explained:
                del items[iid]
                raise B.BuildError(f"{iid}: no explanation in why/{rid}.html")
        except B.BuildError as e:
            fails.append(f"build refuses the round: {e}")
    if why:
        fails.append(f"why/{rid}.html explains items that do not exist: {sorted(why)}")
    kept = dict(r, items=[i for i in r["items"] if i.get("id") in items])
    msgs, summary = check({"items": items}, [kept], {rid: fixtures})
    return fails + msgs, summary
