"""
PLATES · r14 · files
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
the program's output, what it wrote to stderr, its exit status, the files it
left in its folder, or gdb's values. A stream is a belt; a file is storage at
the end of one, which keeps what the program wrote after it ends. A file's
text on a plate is the text the run left in its folder, read back after the
program ended, or the file the proof put there before it started (a seed).
A new line in a file is drawn as the mark the keyboard belt uses.

  · r14.streams  three belts: stdin in, stdout out, stderr on a side belt
  · r14.open     fopen connects a belt to storage, or hands back NULL (file present, missing)
  · r14.write    the fprintf belt into storage: the file the run left
  · r14.fgetc    EOF needs an int chest: with a char, one byte reads as EOF (gdb)
  · r14.lines    fgets takes a line per pull, fscanf a number, until a read fails
  · r14.feof     the loop on feof runs once too many: the last line twice (gdb)
  · r14.args     the words on the command line, on the belt at start-up
  · r14.exit     the exit lamp and the stderr belt (file missing, present)

Every proof is the lesson's own cell, read from learn/r14.html, except:
r14.streams's added fprintf to stderr; r14.open's program, since the lesson's
open cell is a sketch with no output; r14.fgetc's two variants, which write a
byte 255 before "three".
"""

from __future__ import annotations

import html
import re
from pathlib import Path

from machines import (NL, START_NOTE, T, Plate, Proof, belt, card, chest, chest_frames, el, file_rows, lamp,
                      group, listing, out_box, sign, storage, storage_fit, svg, txt, unit)

LESSON = Path(__file__).resolve().parent.parent / "learn" / "r14.html"
CELLS = [html.unescape(c) for c in re.findall(r'<pre class="code"><code>(.*?)</code></pre>',
                                               # Idea 9, binary files, has no plate: its cells come after these ten.
                                               LESSON.read_text(encoding="utf-8").split('<h3 data-id="r14.binary">')[0], re.S)]
if len(CELLS) != 10:
    raise ValueError(f"learn/r14.html holds {len(CELLS)} code cells, not the 10 these plates read")

NEXT = "The highlighted line runs next."


def line_of(lines: list[str], text: str, nth: int = 0) -> int:
    """The number of the nth line of a listing that starts with text, counted from 1."""
    found = [i for i, l in enumerate(lines, 1) if l.strip().startswith(text)]
    if len(found) <= nth:
        raise ValueError(f"no line starting {text!r}: the lesson's cell changed")
    return found[nth]


def marked(text: str) -> str:
    """Text as a belt or a file holds it: each new line drawn as its mark."""
    return text.replace("\n", NL)


def stdin_of(cell: str) -> str:
    """A cell's typed input, from its `// input:` line, as the verifier reads it."""
    return re.search(r"// input: (.*)", cell).group(1).replace(" ⏎ ", "\n") + "\n"


def one_file(run: dict, name: str) -> str:
    """The text of the one file a run left, by name: refused when it left another."""
    files = run.get("files", {})
    if set(files) != {name}:
        raise ValueError(f"the run left {sorted(files)}, not {name!r} alone")
    return files[name]


def lane(y: float, name: str, where: str, text: str, k: str | None, x0: float = 96, into: bool = False) -> str:
    """One stream as a belt across the plate at y, from x0: its name over it at
    the left, where it goes over it at the right, and what the run carried
    under it. into: the belt runs right to left, into the program."""
    return (belt(404, x0, y) if into else belt(x0, 404, y)) + txt(x0 + 16, y - 14, name, "boxname", anchor="start") \
        + txt(396, y - 14, where, "entry", anchor="end") + txt(x0 + 16, y + 26, text, "", k, "start")


# --- 1 · streams: three belts -----------------------------------------------------------------------

STREAMS_SRC = CELLS[0] + '\nfprintf(stderr, "counted %d words\\n", words);'
STREAMS_LINES = STREAMS_SRC.split("\n")
STREAMS = Proof(STREAMS_SRC, stdin=(stdin_of(CELLS[0]),))


def streams_draw(runs: list) -> str:
    r = runs[0]
    body = [unit(4, 8, 88, 200, None, "main"),
            lane(44, "stdin", "from the keyboard", marked(r["stdin"]), None, into=True),
            lane(112, "stdout", "to the screen", marked(r["out"]), None),
            lane(180, "stderr", "screen, kept apart", marked(r["err"]), None)]
    return svg(17 * T, 9 * T, "The program main with three belts: stdin coming in from the keyboard, stdout going "
               "out to the screen, and stderr on a belt of its own, each with what this run carried",
               "".join(body))


def streams_readout(runs: list) -> str:
    r = runs[0]
    return (listing(STREAMS_LINES) + out_box(None, r["out"]) + f'<p class="err">{html.escape(r["err"])}</p>'
            + '<p class="legend">The run\'s input was typed as the first line shows. The black box is what it '
              "printed on stdout, the red line what it wrote on stderr. The last line of the listing is not in the "
              "lesson: it adds a message on stderr.</p>")


STREAMS_PLATE = Plate(
    "r14.streams", "static", "Three belts are running before main starts.",
    "stdin brings in what was typed; scanf takes from it until it runs dry. stdout carries what printf writes. "
    "stderr is a second belt to the screen, kept apart, for error messages.",
    "A belt shows its items. A stream can hold bytes in a buffer you cannot see, and the shell can point any of "
    "the three belts at a file without the program knowing.",
    STREAMS, streams_draw, None, streams_readout)


# --- 2 · fopen: a belt to storage, or NULL -------------------------------------------------------------

OPEN_SRC = """FILE *f = fopen("data.txt", "r");
if (f == NULL) {
    printf("fopen gave NULL\\n");
    return 1;
}
char line[32];
fgets(line, sizeof line, f);
printf("first line: %s", line);
fclose(f);"""
OPEN_LINES = OPEN_SRC.split("\n")
OPEN_FILE = "Asha 81\nBo 67\n"
OPEN = Proof(OPEN_SRC, files=((("data.txt", OPEN_FILE),), ()))
OPEN_ROWS = 2


def open_states(runs: list) -> dict:
    present, missing = runs
    if present.get("seed") != 0 or missing.get("seed") != 1:
        raise ValueError("r14.open: the runs are not file present, then file missing")
    rows = storage_fit(120, OPEN_ROWS, file_rows(one_file(present, "data.txt")), "r14.open")
    if "files" in missing:
        raise ValueError("r14.open: the missing run left a file")
    states = {
        "file present": {
            **{f"st-l{i}": {"t": l} for i, l in enumerate(rows)},
            "fo": {"c": "on"}, "f-v": {"t": "belt"}, "o": {"t": present["out"].rstrip("\n")},
            "note": {"t": "data.txt is there. fopen connected a belt from it and handed back f, the card for that "
                          "belt. fgets took the first line down the belt; the program printed it and ended with "
                          f"exit status {present['status']}."}},
        "file missing": {
            "st": {"c": "ghost"}, "bl": {"c": "ghost"}, "fo": {"c": "halt"}, "f-v": {"t": "NULL"}, "al": {"c": "on"},
            "o": {"t": missing["out"].rstrip("\n")},
            "note": {"t": "No data.txt in the folder. fopen connected nothing and handed back NULL. The check "
                          "caught it before any read, and the program ended with exit status "
                          f"{missing['status']}."}},
    }
    return {"order": list(states), "start": "file present", "states": states}


def open_draw(runs: list) -> str:
    body = [storage(4, 24, 120, "st", "data.txt", OPEN_ROWS), group("bl", belt(124, 176, 68)),
            unit(176, 44, 88, 48, "fo", "fopen"), card(280, 30, "f", "", "f"),
            lamp(376, 62, "al", s=24, cls="alarm"), txt(376, 104, "failed"), sign(4, 140, 400, 40, "o", "")]
    return svg(17 * T, 8 * T, "Storage data.txt, a belt from it into an fopen unit, the card f, an alarm lamp that "
               "lights when fopen fails, and a sign with what the program printed", "".join(body))


OPEN_PLATE = Plate(
    "r14.open", "pick", "fopen connects a belt to storage, or hands back NULL.",
    "Pick a run. The same program runs twice: once with data.txt in its folder, once without. With the file, f is "
    "a card for a belt out of it. Without, f reads NULL, and the program must check before it reads.",
    "A missing chest in a factory is plain to see. fopen fails for reasons you cannot see from the program: a "
    "typo in the name, the wrong folder, no permission. Only the NULL tells you.",
    OPEN, open_draw, open_states,
    lambda runs: (listing(OPEN_LINES) + el("p", "note", "", "note")
                  + '<p class="legend">"file present" starts with data.txt in the folder, holding the two lines '
                    'shown; "file missing" starts with no file there. The program is not a lesson cell: the '
                    "lesson's is a sketch with no output.</p>"))


# --- 3 · writing a file ------------------------------------------------------------------------------

WRITE_LINES = CELLS[2].split("\n")
WRITE = Proof(CELLS[2])
WRITE_ROWS = 4


def write_draw(runs: list) -> str:
    r = runs[0]
    rows = file_rows(one_file(r, "marks.txt"))
    body = [unit(4, 20, 100, 44, None, 'mode "w"'), belt(104, 150, 42),
            unit(4, 92, 100, 44, None, 'mode "a"'), belt(104, 150, 114),
            storage(150, 12, 120, None, "marks.txt", WRITE_ROWS, rows), belt(270, 300, 78),
            unit(300, 56, 104, 44, None, 'mode "r"'), sign(4, 164, 400, 40, None, r["out"].rstrip("\n"))]
    return svg(17 * T, 9 * T, "Two writers, mode w and mode a, on belts into storage marks.txt, which holds four "
               "lines; a belt out of it into a reader in mode r; a sign with what the program printed",
               "".join(body))


def write_readout(runs: list) -> str:
    return (listing(WRITE_LINES)
            + '<p class="legend">marks.txt is drawn as the run left it, read from the folder after the program '
              'ended. "w" created it and wrote the first three lines; "a" added the last at the end; "r" read all '
              "of them back with fscanf for the average on the sign.</p>")


WRITE_PLATE = Plate(
    "r14.write", "static", "fprintf runs a belt into storage.",
    "fprintf, fputs and fputc are printf, puts and putchar with a belt named: the items go into storage instead "
    "of onto the screen, and stay there after the program ends.",
    "Storage fills as items arrive. A stream holds what you write in a buffer and sends it to the file later: "
    "fclose sends the rest, and a program that ends without it can lose the last lines.",
    WRITE, write_draw, None, write_readout)


# --- 4 · fgetc: EOF needs an int chest ----------------------------------------------------------------

FG_FILL = 'fputs("one two\\nthree\\n", f);'
if FG_FILL not in CELLS[4] or "int c, chars = 0" not in CELLS[4]:
    raise ValueError("r14.fgetc: the lesson's wc cell changed")
FG_INT = CELLS[4].replace(FG_FILL, 'fputs("one two\\n", f);\nfputc(255, f);\nfputs("three\\n", f);')
FG_CHAR = FG_INT.replace("int c, chars = 0", "char c; int chars = 0")   # one line: the listing varies only it
FG_DECL = line_of(FG_INT.split("\n"), "int c, chars = 0")
FG = Proof((FG_INT, FG_CHAR), trace=True)
FG_ROWS = 2


def number(v: str) -> str:
    """A char's value as gdb prints it, "-1 '\\377'", as its number alone."""
    return re.match(r"-?\d+", v).group(0)


def fg_end(run: dict, code: str) -> dict:
    """gdb's values at the second fclose, after the loop: c, chars, lines, words."""
    lines = code.split("\n")
    step = next(s for s in run["steps"] if s["line"] == line_of(lines, "fclose(f);", 1))
    loc = step["stack"][0]["locals"]
    return {k: number(loc[k]["v"]) for k in ("c", "chars", "lines", "words")}


def fg_states(runs: list) -> dict:
    if one_file(runs[0], "t.txt") != one_file(runs[1], "t.txt"):
        raise ValueError("r14.fgetc: the two runs wrote different files")
    a, b = fg_end(runs[0], FG_INT), fg_end(runs[1], FG_CHAR)
    seen255 = any((s["stack"][0]["locals"].get("c") or {}).get("v") == "255" for s in runs[0]["steps"])
    if not seen255:
        raise ValueError("r14.fgetc: gdb never read 255 in the int run's c")
    states = {}
    for label, ty, end, run in (("int c", "int", a, runs[0]), ("char c", "char", b, runs[1])):
        st: dict = {"ty-t": {"t": ty}, "out": {"t": run["out"]},
                    f"L{FG_DECL}": {"t": (FG_INT if ty == "int" else FG_CHAR).split("\n")[FG_DECL - 1]}}
        for key, name in (("c", "c"), ("ch", "chars"), ("ln", "lines"), ("wd", "words")):
            st[f"{key}-v"] = {"t": end[name]}
            if ty == "char" and end[name] != a[name]:
                st[key] = {"c": "new"}
        states[label] = st
    states["int c"]["note"] = {"t": (
        "c is an int. The byte \\xff came off the belt as 255, a value gdb read in c, and EOF came only at the end "
        f"of the file: {a['chars']} characters counted, c then {a['c']}.")}
    states["char c"]["note"] = {"t": (
        f"c is a char, which here cannot hold 255: the byte \\xff became {b['c']} in c, equal to EOF. The loop "
        f"stopped after {b['chars']} characters, and \"three\" was never read.")}
    return {"order": list(states), "start": "int c", "states": states}


def fg_draw(runs: list) -> str:
    rows = file_rows(one_file(runs[0], "t.txt"))
    body = [storage(4, 12, 132, None, "t.txt", FG_ROWS, rows), belt(136, 172, 56),
            unit(172, 36, 64, 40, "ty", ""), chest(248, 30, "c", "", "c", w=64),
            chest(16, 112, "ch", "", "chars", w=64), chest(96, 112, "ln", "", "lines", w=64),
            chest(176, 112, "wd", "", "words", w=64)]
    return svg(17 * T, 8 * T, "Storage t.txt, a belt from it through a type filter, int or char, into the chest c; "
               "under them the chests chars, lines and words", "".join(body))


FG_PLATE = Plate(
    "r14.fgetc", "pick", "fgetc: EOF needs an int chest.",
    "Pick the chest's type. fgetc takes one byte off the belt per call and hands it over as a number, or hands "
    "over EOF when the file is finished. An int chest holds every byte and EOF apart; a char chest cannot.",
    "A belt that runs dry simply stops. fgetc signals the end with a value, EOF, so the value must be one no byte "
    "can be: that is why fgetc returns an int.",
    FG, fg_draw, fg_states,
    lambda runs: (listing(FG_INT.split("\n"), vary=frozenset({FG_DECL})) + out_box() + el("p", "note", "", "note")
                  + '<p class="legend">Both runs write the lesson\'s file with one byte more, 255, before "three", '
                    "and differ only in c's type, on the declaration's line. Values are gdb's at the fclose after "
                    "the loop. t.txt is drawn as the run left it; \\xff is that byte.</p>"))


# --- 5 · fgets and fscanf -----------------------------------------------------------------------------

LN = Proof((CELLS[5], CELLS[6]))
LN_ROWS = 2
LN_LINES = max(len(c.split("\n")) for c in LN.codes())


def ln_lines(ci: int) -> list[str]:
    """Cell ci's lines, padded with blank ones to the longer cell's count: one
    listing shows either cell."""
    lines = LN.codes()[ci].split("\n")
    return lines + [""] * (LN_LINES - len(lines))


def ln_states(runs: list) -> dict:
    states = {}
    for label, run, name, fn, note in (
            ("fgets, poem.txt", runs[0], "poem.txt", "fgets",
             "fgets takes a whole line per pull, its new line included, and the loop removes that before printing. "
             "When nothing is left, fgets hands back NULL and the loop ends."),
            ("fscanf, nums.txt", runs[1], "nums.txt", "fscanf",
             "fscanf takes one number per pull and hands back 1. At x it stores nothing and hands back 0, so the "
             "loop stops there, and the number after x is never read.")):
        rows = storage_fit(180, LN_ROWS, file_rows(one_file(run, name)), "r14.lines")
        st: dict = {"st-n": {"t": name}, "rd-t": {"t": fn}, "out": {"t": run["out"]}, "note": {"t": note}}
        st.update({f"L{i}": {"t": l} for i, l in enumerate(ln_lines(run["code"]), 1)})
        for i in range(LN_ROWS):
            st[f"st-l{i}"] = {"t": rows[i] if i < len(rows) else ""}
        states[label] = st
    return {"order": list(states), "start": "fgets, poem.txt", "states": states}


def ln_draw(runs: list) -> str:
    body = [storage(4, 12, 180, "st", "", LN_ROWS), belt(184, 224, 56), unit(224, 36, 88, 40, "rd", "")]
    return svg(17 * T, 5 * T, "Storage holding a file, a belt from it into a reader, fgets or fscanf",
               "".join(body))


LN_PLATE = Plate(
    "r14.lines", "pick", "fgets pulls a line, fscanf a number, until a pull fails.",
    "Pick a reader. Each pull takes the next piece off the belt, and each reader's answer says whether it got "
    "one: the loop runs on that answer, and ends on the first pull that fails.",
    "A belt carries items, not lines or numbers. A file is one run of characters: a line is wherever the new "
    "line falls, and a number is wherever fscanf finds digits.",
    LN, ln_draw, ln_states,
    lambda runs: (listing(ln_lines(0), vary=frozenset(range(1, LN_LINES + 1)))
                  + out_box() + el("p", "note", "", "note")
                  + '<p class="legend">The listing is the picked reader\'s cell. Each file is drawn as the run left '
                    "it.</p>"))


# --- 6 · the feof trap ------------------------------------------------------------------------------------

EOF_LINES = CELLS[7].split("\n")
EOF_P = Proof(CELLS[7], trace=True)
E = {t: line_of(EOF_LINES, t) for t in ('FILE *f = fopen("ab.txt", "w")', 'fputs(', 'f = fopen("ab.txt", "r")',
                                          "char buf[16];", "while (!feof(f))", "fgets(", 'printf("%s"')}
E_IF1, E_IF2 = line_of(EOF_LINES, "if (f == NULL)"), line_of(EOF_LINES, "if (f == NULL)", 1)
E_CLOSE1, E_CLOSE2 = line_of(EOF_LINES, "fclose(f);"), line_of(EOF_LINES, "fclose(f);", 1)


def text_of(buf: list | None) -> str:
    """A char array as gdb read it, as the string up to its '\\0', new lines
    marked; "?" when its first byte was never set."""
    if not buf:
        return ""
    if buf[0] == "?":
        return "?"
    out = []
    for v in buf:
        code = int(re.match(r"-?\d+", v).group(0))
        if code == 0:
            break
        out.append(NL if code == 10 else chr(code))
    return "".join(out)


def eof_states(runs: list) -> dict:
    """chest_frames over buf, shown as its string, with fgets on while its line runs next; then each
    step's file, lamp and note. The file shows once its first fclose has run;
    the lamp lights on the one step the while check sent the run to fclose."""
    run = runs[0]
    steps = run["steps"]
    rows = file_rows(one_file(run, "ab.txt"))
    spec = chest_frames(steps, [("buf", "buf")], lambda *_: {}, value=lambda _, rec: text_of(rec["v"]))
    reads, printed, written, out_of_loop, ran, before = 0, None, False, False, None, {}
    for i, step in enumerate(steps):
        now = step["line"]
        after = {n: v["v"] for n, v in (step["stack"][0]["locals"] if step["stack"] else {}).items()}
        st = spec["states"][str(i)]
        written = written or ran == E_CLOSE1
        if not written:
            st["st"] = st["bl"] = {"c": "ghost"}
        else:
            st.update({f"st-l{k}": {"t": l} for k, l in enumerate(rows)})
            if ran == E_CLOSE1:
                st["st"] = {"c": "new"}
        if now == E["fgets("]:
            st["fg"] = {"c": "on"}
        out_of_loop = out_of_loop or (ran == E["while (!feof(f))"] and now == E_CLOSE2)
        if out_of_loop:
            st["eof"] = {"c": "on"}
        buf_was, buf_now = text_of(before.get("buf")), text_of(after.get("buf"))
        if ran is None:
            note = START_NOTE
        elif ran == E['FILE *f = fopen("ab.txt", "w")']:
            note = 'fopen with "w" made ab.txt and connected a belt into it.'
        elif ran in (E_IF1, E_IF2):
            note = "f is not NULL: the file is open."
        elif ran == E["fputs("]:
            note = "fputs put the two lines on the belt into ab.txt."
        elif ran == E_CLOSE1:
            note = "fclose sent everything on the belt into ab.txt and closed it: the file holds the two lines."
        elif ran == E['f = fopen("ab.txt", "r")']:
            note = 'fopen with "r" connected a belt out of ab.txt, from its start.'
        elif ran == E["char buf[16];"]:
            note = "buf is 16 chars of junk, shown ?."
        elif ran == E["while (!feof(f))"] and now == E["fgets("]:
            note = ("feof(f) was 0, so the body runs. feof reports only a read that has already failed, and none "
                    "has." if reads < len(rows) else
                    "feof(f) was still 0: fgets took the last line without reading past it. So the body runs "
                    "once more.")
        elif ran == E["while (!feof(f))"]:
            note = "feof(f) was not 0 at last: the last fgets tried to read past the end. Only now does the loop end."
        elif ran == E["fgets("]:
            reads += 1
            note = (f"fgets took a line off the belt into buf: {buf_now}." if buf_now != buf_was else
                    f"fgets found the belt empty. It failed, and left buf as it was: {buf_now}.")
        elif ran == E['printf("%s"']:
            note = f"printf printed buf, {buf_now}{', again' if buf_now == printed else ''}."
            printed = buf_now
        elif ran == E_CLOSE2:
            note = "fclose closed ab.txt. The run has ended, with the last line printed twice."
        else:
            raise ValueError(f"r14.feof: no note for line {ran} running before line {now}")
        st["note"] = {"t": note}
        ran, before = now, after
    if "eof" not in spec["states"][spec["order"][-1]]:
        raise ValueError("r14.feof: the run never left the loop through its check; the lamp would never light")
    return spec


def eof_draw(runs: list) -> str:
    body = [storage(4, 12, 96, "st", "ab.txt", 2), group("bl", belt(100, 140, 56)), unit(140, 36, 72, 40, "fg", "fgets"),
            chest(236, 30, "buf", "", "buf", w=72), lamp(340, 52, "eof", s=28), txt(340, 100, "feof(f)")]
    return svg(17 * T, 5 * T, "Storage ab.txt, a belt from it into an fgets unit, the chest buf, and a lamp that "
               "shows what feof(f) last reported", "".join(body))


EOF_PLATE = Plate(
    "r14.feof", "frames", "The feof trap: the last line, twice.",
    "Step through it. The lamp is feof: it lights only after a pull has already failed. So the loop checks the "
    "lamp, pulls nothing, and prints the old line again before the lamp comes on.",
    "A belt sensor sees the belt is empty before you pull. feof sees nothing ahead: it reports a read that has "
    "already failed. Loop on the read's own answer instead.",
    EOF_P, eof_draw, eof_states,
    lambda runs: (listing(EOF_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} The lamp shows what the while check last found: it is read from the '
                    "order of the lines the run took, not from gdb's values. ab.txt is drawn as the run left it, "
                    "once its first fclose has run.</p>"))


# --- 7 · command-line arguments ----------------------------------------------------------------------

ARG_LISTS = (tuple(re.search(r"// args: (.*)", CELLS[8]).group(1).split()), (), ("in.txt",))
ARGS = Proof(CELLS[8], args=ARG_LISTS)
ARG_PLACES = 4
ARG_LABELS = ("in.txt 5 -v", "no arguments", "in.txt")


def args_states(runs: list) -> dict:
    states = {}
    for label, run in zip(ARG_LABELS, runs):
        out = run["out"]
        argc = re.search(r"argc = (\d+)", out).group(1)
        if int(argc) != len(run["args"]) + 1:
            raise ValueError(f"r14.args: argc {argc} for {len(run['args'])} arguments")
        printed = dict(re.findall(r"argv\[(\d+)\] = (.*)", out))
        st: dict = {"ac-v": {"t": argc}, "out": {"t": out}}
        for k in range(1, ARG_PLACES):
            if k < int(argc):
                if printed.get(str(k)) != run["args"][k - 1]:
                    raise ValueError(f"r14.args: argv[{k}] printed {printed.get(str(k))!r}")
                st[f"a{k}-v"] = {"t": printed[str(k)]}
            else:
                st[f"a{k}"] = {"c": "gone"}
                st[f"a{k}-v"] = {"t": ""}
        num = re.search(r"as a number: (-?\d+)", out)
        if num:
            st["nb-v"] = {"t": num.group(1)}
            st["at"] = {"c": "on"}
            note = (f"argc is {argc}. Every word arrived as a string: argv[2] holds the text {printed['2']}, and "
                    f"atoi turned it into a number, doubled to {num.group(1)}.")
        else:
            st["nb"] = {"c": "ghost"}
            st["nb-v"] = {"t": ""}
            st["at"] = {"c": "ghost"}
            note = (f"argc is {argc}: argv[0], the program's own name, is always on the belt. "
                    + ("No more words, so the loop body never runs." if argc == "1" else
                       "There is no argv[2], so the program checks argc before reading it, and prints no number."))
        st["note"] = {"t": note}
        states[label] = st
    return {"order": list(states), "start": ARG_LABELS[0], "states": states}


def args_draw(runs: list) -> str:
    body = [belt(4, 404, 16)]
    body += [chest(16 + 96 * k, 40, f"a{k}", "(name)" if k == 0 else "", f"argv[{k}]", w=88) for k in range(ARG_PLACES)]
    body += [chest(16, 128, "ac", "", "argc", w=56), unit(112, 132, 72, 44, "at", "atoi"), belt(184, 208, 154),
             chest(208, 128, "nb", "", "number", w=72)]
    return svg(17 * T, 9 * T, "A belt at start-up delivering the command line's words into chests argv[0] to "
               "argv[3]; the chest argc; an atoi unit turning argv[2] into the chest number", "".join(body))


ARGS_PLATE = Plate(
    "r14.args", "pick", "Command-line arguments arrive on a belt at start-up.",
    "Pick a command line. Before main runs, each word is put in a chest of argv, the program's own name first, "
    "and argc counts the chests. Every item is text: a number has to be converted.",
    "Items on a belt keep their kind. Every argument is a string, even 5, and argv[0] is the name the program "
    "was started by, so argc counts it.",
    ARGS, args_draw, args_states,
    lambda runs: (listing(CELLS[8].split("\n")) + out_box() + el("p", "note", "", "note")
                  + '<p class="legend">Each button is the words after the program\'s name. argv[0] shows (name): '
                    "this run's was a temporary path, so the plate does not print it. A chest that is not drawn "
                    "does not exist on that command line.</p>"))


# --- 8 · exit status and error messages ----------------------------------------------------------------

EXIT_LINES = CELLS[9].split("\n")
EXIT = Proof(CELLS[9], files=((), (("no-such-file.txt", ""),)))


def exit_states(runs: list) -> dict:
    missing, present = runs
    if missing.get("seed") != 0 or present.get("seed") != 1 or "files" in missing:
        raise ValueError("r14.exit: the runs are not file missing, then file present")
    states = {
        "file missing": {
            "st": {"c": "ghost"}, "bl": {"c": "ghost"}, "ex": {"c": "on"}, "sv": {"t": str(missing["status"])},
            "so": {"t": marked(missing["out"])}, "se": {"t": marked(missing.get("err", ""))},
            "note": {"t": "No file: fopen gave NULL. The message went down the stderr belt, the reason down "
                          "stdout, and main returned EXIT_FAILURE: the exit lamp lights, exit status "
                          f"{missing['status']}."}},
        "file there": {
            "sv": {"t": str(present["status"])},
            "so": {"t": marked(present["out"])}, "se": {"t": marked(present.get("err", ""))},
            "note": {"t": "The file is there, empty, so fopen worked. Nothing went down either belt, and main "
                          f"returned EXIT_SUCCESS: exit status {present['status']}."}},
    }
    return {"order": list(states), "start": "file missing", "states": states}


def exit_draw(runs: list) -> str:
    body = [storage(4, 12, 160, "st", "no-such-file.txt", 1), group("bl", belt(164, 200, 44)),
            unit(200, 20, 80, 48, None, "main"),
            lamp(352, 40, "ex", s=32, cls="alarm"), txt(352, 84, "exit status"), txt(352, 106, "", "boxname", "sv"),
            lane(140, "stdout", "to the screen", "", "so", x0=4), lane(208, "stderr", "screen, kept apart", "", "se", x0=4)]
    return svg(17 * T, 10 * T, "Storage no-such-file.txt, a belt into main, the exit lamp with the exit status, and "
               "two belts out: stdout and stderr, with what each carried", "".join(body))


EXIT_PLATE = Plate(
    "r14.exit", "pick", "The exit lamp, and the stderr belt.",
    "Pick a run. main's return value lights the exit lamp for whatever started the program. The message about "
    "the failure goes down stderr, so it still reaches the screen when stdout is sent to a file.",
    "A lamp shows on or off. The exit status is a number: zero for success, anything else a failure, and a "
    "script can act on which.",
    EXIT, exit_draw, exit_states,
    lambda runs: (listing(EXIT_LINES) + el("p", "note", "", "note")
                  + '<p class="legend">"file missing" runs the lesson\'s program as it is; "file there" starts '
                    "with an empty no-such-file.txt in its folder. The belts show what each stream carried.</p>"))


PLATES = [STREAMS_PLATE, OPEN_PLATE, WRITE_PLATE, FG_PLATE, LN_PLATE, EOF_PLATE, ARGS_PLATE, EXIT_PLATE]
