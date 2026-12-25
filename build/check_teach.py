"""
CHECK TEACH · DRILLS
Refuses a drill lesson that uses a C construct no prose explains, a card that
asks one that no lesson up to its round explains, and a code line with no
reading (PLAN-teach-everything.md, A3, A4, A7, B2). Run by verify_drill.py
--content for the c and ds courses; run by hand as
    python3 check_teach.py --course c|ds [--round rNN] [--all]

  · constructs   the C constructs a piece of code uses: keywords, library calls,
                 headers, operators, "(cast)" and printf formats normalised
                 (%-6s -> %s + width + left-align; %.1f -> %f + precision)
  · check_notes  one lesson: each construct needs prose in its own idea or
                 earlier in the lesson, a reading of its line, or a glossary
                 entry (the round's reminder strip); each line needs a reading
  · check_card   one card: code, <code> spans and backtick spans in q and opts
                 count; option prose does not
  · strip_for    the rows of a round's "C you will see" strip
  · ready        rounds with a lines/rNN.py file: only these are enforced

A glossary entry covers a construct for the C drill only when the C idea that
teaches it sits in an earlier C round; for the DS drill any C round will do,
because the DS drill assumes the whole C drill. What the output means: a
problem is a place where a reader with no prior knowledge meets a term that
nothing has told them; zero problems says the rule holds for the ready rounds,
not that the explanations are good. Run from build/.
"""

from __future__ import annotations

import argparse
import html
import re
import sys

sys.path.insert(0, ".")
import build_drill as B  # noqa: E402
import readings as R  # noqa: E402
from drill.glossary import GLOSSARY  # noqa: E402,F401  (tests replace this name)

KEYWORDS = """auto break case char const continue default do double else enum extern float for goto if
inline int long register return short signed sizeof static struct switch typedef union unsigned void
volatile while bool NULL size_t""".split()
LIB = """printf scanf malloc calloc realloc free strlen strcpy strncpy strcmp strncmp strcat strchr strstr
strdup fgets fopen fclose fprintf fscanf fgetc fputc fputs feof ferror puts putchar getchar abs labs
sqrt pow ceil floor fabs exit memcpy memmove memset qsort rand srand time assert isdigit isalpha isspace
isupper islower toupper tolower atoi atof strtol snprintf sprintf perror sscanf""".split()
WORDS = set(KEYWORDS) | set(LIB)
FMT = re.compile(r"%([-+ #0]*)(\d*)(?:\.(\d+))?(hh|h|ll|l|z|t|L)?([diouxXfeEgGcsp])")
CAST = re.compile(r"\(\s*(?:const\s+|unsigned\s+|signed\s+)?(?:int|char|double|float|long|short|void|size_t|struct\s+\w+)\s*\**\s*\)\s*[\w(&*]")
OPS = ["->", "<<", ">>", "?", "&&", "||", "~", "^", "+=", "-=", "*=", "/=", "%=", "++", "--"]
# A string or char literal, else a comment: whichever starts first wins, so "//" in a string stays.
LEX = re.compile(r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|//[^\n]*|/\*.*?\*/', re.S)
# Prose that names a format idea without showing a format (the plan's "width, decimal places, precision").
IDEA_WORDS = {
    "width": r"\bwidth\b",
    "precision": r"\bprecision\b|\bdecimal places?\b|\bdecimals\b",
    "left-align": r"\bleft[- ]?(?:align|justif)|\bjustif",
    "zero-pad": r"\bzero[- ]?pad|\bpad\w* (?:it )?(?:with )?zeros?\b|\bleading zeros?\b",
}


def constructs(code: str) -> set[str]:
    """C constructs a cell uses. Text inside comments is not code; strings count only for their formats."""
    out: set[str] = set()
    strings: list[str] = []

    def keep(m: re.Match) -> str:
        if m.group(1) is None:
            return " "
        strings.append(m.group(1))
        return '""'

    bare = LEX.sub(keep, code)
    for s in strings:
        for flags, width, prec, length, conv in FMT.findall(s.replace("%%", "")):
            out.add(f"%{length}{conv}")
            if width:
                out.add("width")
            if "-" in flags:
                out.add("left-align")
            if "0" in flags and width:
                out.add("zero-pad")
            if prec:
                out.add("precision")
    out |= set(re.findall(r"[A-Za-z_]\w*", bare)) & WORDS
    if CAST.search(re.sub(r"sizeof\s*\([^)]*\)", "sizeof", bare)):
        out.add("(cast)")
    out |= {op for op in OPS if op in bare}
    if re.search(r"[^%]%[^%=]", bare):
        out.add("%")
    out |= {f"<{h}>" for h in re.findall(r"#include\s*<([\w./]+)>", bare)}
    return out


def prose(notes: str) -> str:
    """Lesson text without code blocks, outputs, SVG and the lesson map (which names constructs
    to read first and teaches none); <code> spans become `backtick` spans."""
    t = re.sub(r'<div class="lesson-map">.*?</div>|<pre class="(?:code|out)">.*?</pre>|<svg.*?</svg>', " ", notes, flags=re.S)
    t = re.sub(r"<code>(.*?)</code>", r"`\1`", t, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", t))


def spans(text: str) -> str:
    return "\n".join(re.findall(r"`([^`]*)`", text))


def explained(tok: str, text: str) -> bool:
    """Does `text` (prose with `code` spans) name the construct, in words or as the same code?"""
    sp = spans(text)
    # A bare `%-6s` span holds a format outside any string, so read each span as code and as a string.
    if tok in constructs(sp) or tok in constructs("\n".join(f'"{x}"' for x in sp.split("\n") if '"' not in x)):
        return True
    if tok in IDEA_WORDS:
        return re.search(IDEA_WORDS[tok], text, re.I) is not None
    if tok == "(cast)":
        return re.search(r"\bcast", text, re.I) is not None
    if tok.startswith("<"):
        return tok in text or tok[1:-1] in text
    if re.match(r"\w", tok):
        return re.search(rf"\b{re.escape(tok)}\b", text) is not None
    return tok in text


def sections(notes: str):
    """(id, start, end) per idea section, split at <h3 data-id=...>."""
    marks = [(m.start(), m.group(1)) for m in re.finditer(r'<h3[^>]*data-id="([^"]+)"', notes)]
    marks.append((len(notes), None))
    for (s, i), (e, _) in zip(marks, marks[1:]):
        yield i, s, e


def _n(rid: str) -> int:
    return int(rid[1:])


def covered(course: str, rid: str, tok: str) -> bool:
    """A glossary entry covers `tok` when its C idea sits in an earlier C round (any C round for DS)."""
    entry = GLOSSARY.get(tok)
    return entry is not None and (course == "ds" or _n(entry[1].split(".")[0]) < _n(rid))


def _first_uses(notes: str):
    """(idea id, construct, [code lines using it]) for the first use of each construct that
    the lesson's own prose, up to the end of its idea, does not explain."""
    secs = list(sections(notes))
    seen: set[str] = set()
    for m in R.CELL.finditer(notes):
        sid, end = next(((i, e) for i, s, e in secs if s <= m.start() < e), ("intro", len(notes)))
        here = prose(notes[:end])
        code = R.cell_text(m.group(1))
        for tok in sorted(constructs(code)):
            if tok not in seen and not explained(tok, here):
                seen.add(tok)
                yield sid, tok, [ln.strip() for ln in code.split("\n") if tok in constructs(ln)]


def check_notes(course: str, rid: str, notes: str, readings: dict[str, str] | None) -> list[str]:
    """Problems in one lesson. `readings` None skips the reading check (a round not yet ready)."""
    out = []
    for sid, tok, lines in _first_uses(notes):
        if covered(course, rid, tok) or any(explained(tok, readings.get(ln, "")) for ln in lines if readings):
            continue
        out.append(f"{course} {rid} {sid}: {tok} is used in code and no prose explains it")
    if readings is not None:
        for cell in R.cell_lines(notes):
            out += [f"{course} {rid}: no reading for line {ln!r}" for ln in cell if ln not in readings]
    return out


def card_code(item: dict) -> str:
    """The code a card shows: its code, a code card's model answer, plus <code> and backtick spans in q and opts."""
    parts = [str(item.get("code") or "")]
    if item.get("t") == "code":  # a code card's model answer is code the student writes after the lesson
        parts.append(str(item.get("a") or ""))
    for text in [str(item.get("q") or ""), *map(str, item.get("opts") or [])]:
        parts += [html.unescape(s) for s in re.findall(r"<code>(.*?)</code>|`([^`]*)`", text, re.S) for s in s if s]
    return "\n".join(parts)


def check_card(course: str, rid: str, item: dict, taught: str) -> list[str]:
    """Problems in one card. `taught` is the prose of the lessons up to its round."""
    return [f"{course} {rid} {item.get('id', '?')}: card code uses {tok}, which no lesson up to {rid} explains"
            for tok in sorted(constructs(card_code(item)))
            if not explained(tok, taught) and not covered(course, rid, tok)]


def strip_for(course: str, rid: str, notes: str) -> list[tuple[str, str, str]]:
    """(construct, reading, idea id) for each construct the round uses, does not teach, and the glossary covers."""
    return [(tok, GLOSSARY[tok][0], GLOSSARY[tok][1])
            for _, tok, _ in _first_uses(notes) if covered(course, rid, tok)]


_DATA: dict[str, dict] = {}


def _assemble(course: str) -> dict:
    if course not in _DATA:
        _DATA[course] = B.assemble(course)
    return _DATA[course]


def ready(course: str) -> list[str]:
    """Round ids with a lines/rNN.py file. A round is ready once its file exists."""
    return R.ready_ids(B.COURSES[course]["dir"])


def check_course(course: str, rounds: list[str] | None = None, everything: bool = False) -> list[str]:
    """check_notes and check_card over every ready round (or `rounds`; `everything` takes all
    rounds and skips the reading check on those not ready). [] means the rule holds."""
    data, ok = _assemble(course), ready(course)
    taught = prose(" ".join(r["notes"] for r in _assemble("c")["rounds"])) if course == "ds" else ""
    out = []
    for r in data["rounds"]:
        taught += " " + prose(r["notes"])
        if r["id"] not in (rounds or (ok if not everything else [r["id"]])):
            continue
        lines = R.load(B.COURSES[course]["dir"], r["id"])
        out += check_notes(course, r["id"], r["notes"], lines)
        out += [p for iid in r["items"] for p in check_card(course, r["id"], {"id": iid, **data["items"][iid]}, taught)]
    return out


def summary(course: str, problems: list[str]) -> str:
    n = len(ready(course))
    return f"teach: {n} rounds ready, {len(_assemble(course)['rounds']) - n} not yet; {len(problems)} problems"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--course", choices=["c", "ds"], required=True)
    ap.add_argument("--round")
    ap.add_argument("--all", action="store_true", help="check rounds that are not ready too; a report, exit 0")
    a = ap.parse_args()
    probs = check_course(a.course, [a.round] if a.round else None, a.all)
    print(*probs, sep="\n") if probs else None
    print(summary(a.course, probs))
    return 0 if a.all or not probs else 1


if __name__ == "__main__":
    sys.exit(main())
