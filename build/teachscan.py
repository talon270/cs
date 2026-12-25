"""Scan the C and DS drills for code constructs used before any prose explains them.

A rough scan, not a proof: "explained" means the token appears in lesson prose
(outside code blocks) in the same idea section, earlier in the lesson, or in an
earlier lesson. Run from build/.
"""
from __future__ import annotations

import html
import json
import re
import sys
from collections import defaultdict

sys.path.insert(0, ".")
import build_drill as B  # noqa: E402

KEYWORDS = """auto break case char const continue default do double else enum extern float for goto if
inline int long register return short signed sizeof static struct switch typedef union unsigned void
volatile while bool NULL size_t""".split()
LIB = """printf scanf malloc calloc realloc free strlen strcpy strncpy strcmp strncmp strcat strchr strstr
strdup fgets fopen fclose fprintf fscanf fgetc fputc fputs feof ferror puts putchar getchar abs labs
sqrt pow ceil floor fabs exit memcpy memmove memset qsort rand srand time assert isdigit isalpha isspace
isupper islower toupper tolower atoi atof strtol snprintf sprintf perror sscanf""".split()
FMT = re.compile(r"%[-+ #0]*\d*(?:\.\d+)?(?:hh|h|ll|l|z|t|L)?[diouxXfeEgGcsp]")
CAST = re.compile(r"\(\s*(?:const\s+|unsigned\s+|signed\s+)?(?:int|char|double|float|long|short|void|size_t|struct\s+\w+)\s*\**\s*\)\s*[\w(&*]")
OPS = ["->", "<<", ">>", "?", "&&", "||", "~", "^", "+=", "-=", "*=", "/=", "%=", "++", "--", "::"]


def code_blocks(notes: str):
    """(start, end, code) for each code block, in order."""
    for m in re.finditer(r'<pre class="code"><code>(.*?)</code></pre>', notes, re.S):
        yield m.start(), m.end(), html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))


def tokens(code: str) -> set[str]:
    out = set()
    strings = re.findall(r'"(?:\\.|[^"\\])*"', code)
    bare = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', " ", code)
    bare = re.sub(r"//.*", " ", bare)
    for s in strings:
        out |= {f for f in FMT.findall(s)}
    words = set(re.findall(r"[A-Za-z_]\w*", bare))
    out |= words & (set(KEYWORDS) | set(LIB))
    if CAST.search(bare):
        out.add("(cast)")
    for op in OPS:
        if op in bare:
            out.add(op)
    if re.search(r"[^%]%[^%=]", bare):
        out.add("%")
    for h in re.findall(r"#include\s*<([\w./]+)>", code):
        out.add(f"<{h}>")
    return out


def prose(notes: str) -> str:
    """Lesson text with code blocks, outputs and SVG removed, entities decoded."""
    t = re.sub(r'<pre class="(?:code|out)">.*?</pre>', " ", notes, flags=re.S)
    t = re.sub(r"<svg.*?</svg>", " ", t, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", t))


def explained(tok: str, text: str) -> bool:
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


def scan(course: str, before_text: str = ""):
    data = B.assemble(course)
    seen_text = before_text          # prose of earlier lessons (and, for DS, the C drill)
    gaps, reminds = defaultdict(list), defaultdict(list)
    for r in data["rounds"]:
        notes = r["notes"]
        secs = list(sections(notes))
        flagged = set()
        for start, end, code in code_blocks(notes):
            sid, s0, s1 = next(((i, s, e) for i, s, e in secs if s <= start < e), (r["id"], 0, len(notes)))
            here = prose(notes[:s1])              # this lesson, up to the end of this idea
            for tok in sorted(tokens(code)):
                if tok in flagged:
                    continue
                if explained(tok, here):
                    continue
                flagged.add(tok)
                (reminds if explained(tok, seen_text) else gaps)[r["id"]].append((sid, tok))
        seen_text += prose(notes)
    # cards: tokens in a card that no lesson up to its round explains
    lesson_upto, acc = {}, before_text
    for r in data["rounds"]:
        acc += prose(r["notes"])
        lesson_upto[r["id"]] = acc
    card_gaps = defaultdict(list)
    for iid, it in data["items"].items():
        blob = " ".join(str(it.get(k, "")) for k in ("q", "code", "src"))
        blob += " " + " ".join(map(str, it.get("opts", []) or []))
        code_like = html.unescape(re.sub(r"<[^>]+>", " ", blob))
        for tok in sorted(tokens(code_like)):
            if not explained(tok, lesson_upto[it["round"]]):
                card_gaps[it["round"]].append((iid, tok))
    return data, gaps, reminds, card_gaps, seen_text


def main() -> None:
    out = {}
    c_data, g, rm, cg, c_text = scan("c")
    out["c"] = dict(gaps=g, reminds=rm, cards=cg)
    d_data, g2, rm2, cg2, _ = scan("ds", c_text)
    out["ds"] = dict(gaps=g2, reminds=rm2, cards=cg2)
    for course, res in out.items():
        print(f"== {course}")
        for kind in ("gaps", "reminds", "cards"):
            n = sum(len(v) for v in res[kind].values())
            print(f"  {kind}: {n}")
        for rid in sorted(set(res["gaps"]) | set(res["cards"]) | set(res["reminds"])):
            print(f"  {rid} gap: {[t for _, t in res['gaps'].get(rid, [])]}")
            print(f"  {rid} remind: {[t for _, t in res['reminds'].get(rid, [])]}")
            print(f"  {rid} cards: {sorted({t for _, t in res['cards'].get(rid, [])})}")
    json.dump({k: {kk: {r: v for r, v in vv.items()} for kk, vv in res.items()} for k, res in out.items()},
              open(sys.argv[1] if len(sys.argv) > 1 else "/dev/null", "w"), indent=1)


if __name__ == "__main__":
    main()
