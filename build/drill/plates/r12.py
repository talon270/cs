"""
PLATES · r12 · structures
Each plate's numbers come from its proof's run in runs.json (build/gen_plates.py):
gdb's values, the program's output, or gcc's own message. A structure is a
chest with named compartments, one per member. Where each compartment sits,
how wide it is, and which slots are padding, is printed by a layout probe
(machines.layout_probe): a second program that prints sizeof and offsetof as
compiled, so no plate adds up member sizes itself.

  · r12.define   the definition is a blueprint: compartments, padding, sizeof, no chest built
  · r12.init     items go in by order or by name; the deck's 'Jenny' lands in name's bytes
  · r12.dot      s1.roll += 5 reaches one compartment; s1.name[2] reads one byte of another
  · r12.assign   b = a copies the whole chest; a == b is refused by gcc
  · r12.typedef  Frac, a short name for the blueprint, and two chests built from it
  · r12.array    a row of compartment chests at consecutive stops
  · r12.pass     older gets a copy of the chest; older_ptr gets a card naming its stop (gdb)
  · r12.arrow    p->age: follow the card, open the compartment; *p.age is refused
  · r12.size     the same three members in two orders: 24 bytes against 16
  · r12.union    one chest, two labels: i over all four slots, c[0] to c[3] one each

Every proof is the lesson's own cell, read from learn/r12.html, plus a layout
probe for each chest, except: r12.assign's printf of all six marks and its
a == b; r12.array's printf of each row's offset; r12.pass's three-line
function bodies; r12.arrow's p and its printf, and *p.age; r12.union's
printf of each byte, and u.c[0] = 'Z'.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

from machines import (START_NOTE, STOP_BASE, T, Plate, Proof, belt, card, cell, compartments, el, first_error,
                      first_warning, frame, group, inserter, lamp, layout, layout_probe, listing, lookup, out_box,
                      sign, stops, svg, txt, unit, vbelt)

LESSON = Path(__file__).resolve().parent.parent / "learn" / "r12.html"
CELLS = [html.unescape(c) for c in re.findall(r'<pre class="code"><code>(.*?)</code></pre>',
                                               LESSON.read_text(encoding="utf-8"), re.S)]
if len(CELLS) != 14:
    raise ValueError(f"learn/r12.html holds {len(CELLS)} code cells, not the 14 these plates read")

NEXT = "The highlighted line runs next."
CELL_W = 13.2      # one character of a cell's 22 px text, in SVG units


def defn_of(code: str, head: str) -> str:
    """The lines of a cell from the first one holding head to the first "}"
    after it: one structure's definition, as written."""
    lines = code.split("\n")
    i = next(i for i, l in enumerate(lines) if head in l)
    j = next(j for j in range(i, len(lines)) if "}" in lines[j])
    return "\n".join(lines[i:j + 1])


def members_of(defn: str) -> list[str]:
    """Member names in declaration order, read from the definition's text."""
    body = defn[defn.index("{") + 1:defn.rindex("}")]
    names = []
    for decl in (d.strip() for d in body.split(";")):
        for part in filter(None, (p.strip() for p in decl.split(","))):
            names.append(re.search(r"(\w+)\s*(?:\[[^\]]*\])?$", part).group(1))
    return names


def tname_of(defn: str) -> str:
    if defn.lstrip().startswith("typedef"):
        return re.search(r"\}\s*(\w+)\s*;", defn).group(1)
    return re.match(r"\s*((?:struct|union) \w+)", defn).group(1)


def probe(defn: str) -> str:
    return layout_probe(defn, tname_of(defn), members_of(defn))


def ckey(lay: dict, k: str, member: str) -> str:
    """The key compartments() gives a member's compartment: k-c<i>, i in offset order."""
    order = [m[0] for m in sorted(lay["members"], key=lambda m: m[1])]
    return f"{k}-c{order.index(member)}"


def center(lay: dict, member: str, x: float, bw: float) -> float:
    """A member's compartment's middle, for a part drawn over it."""
    _, off, n = next(m for m in lay["members"] if m[0] == member)
    return x + 6 + bw * off + bw * n / 2


def gstr(chars: list[str]) -> str:
    """A char array as gdb recorded it ("82 'R'", ...), read up to its '\\0'."""
    out = ""
    for c in chars:
        found = re.fullmatch(r"(\d+) '(.*)'", c)
        if not found:
            raise ValueError(f"not a char as gdb prints one: {c!r}")
        if found.group(1) == "0":
            return out
        out += found.group(2)
    raise ValueError(f"no '\\0' in {chars!r}")


def match(pattern: str, text: str, pid: str) -> re.Match:
    found = re.fullmatch(pattern, text)
    if not found:
        raise ValueError(f"{pid}: the run printed {text!r}, not the shape the plate reads")
    return found


def legend_probe(run: dict, what: str) -> str:
    lines = run["out"].strip().split("\n")
    return (f'<p class="legend">{what} printed <code>{html.escape(lines[0])}</code>, then each member\'s offset '
            f"and size: <code>{html.escape('; '.join(lines[1:]))}</code>.</p>")


# --- 1 · defining a structure: a blueprint ---------------------------------------------------

DEF = defn_of(CELLS[0], "struct student")
DEFINE = Proof((CELLS[0], probe(DEF)))


def define_draw(runs: list) -> str:
    lay = layout(runs[1]["out"])
    body = [frame(4, 4, 400, 164, "blueprint: struct student"),
            compartments(16, 64, None, lay, bw=7, cls="plan"),
            sign(16, 176, 376, 36, None, str(lay["size"]), "sizeof(struct student)")]
    return svg(17 * T, 9 * T, "A blueprint of a chest with four compartments, name, roll_number, total_marks and "
               "dob, with empty padding slots after name and dob, and a sign giving its size", "".join(body))


DEFINE_PLATE = Plate(
    "r12.define", "static", "A structure's definition is a blueprint.",
    "The blueprint names each compartment and its size. The compiler sets each one's place in the chest, and "
    "leaves empty slots where the next one could not start: padding. No chest is built yet.",
    "A blueprint is a drawing on paper. A definition takes no memory at all: <code>struct student s1;</code> "
    "builds the first chest. The sizes and places are this machine's (x86-64 Linux).",
    DEFINE, define_draw, None,
    lambda runs: (listing(CELLS[0].split("\n")) + legend_probe(runs[1], "A second program, built from the same "
                  "definition,")
                  + '<p class="legend">The dashed slots are padding: bytes in the chest that no member uses.</p>'))


# --- 2 · initialising: in order, by name, and the deck's 'Jenny' --------------------------------

INIT_DEF = defn_of(CELLS[2], "struct student")
INIT = Proof((CELLS[2], CELLS[3], probe(INIT_DEF)))
INIT_X, INIT_BW = 16, 13


def items(line: str) -> list[str]:
    """An initialiser's items, as written: the text between its braces."""
    return [s.strip() for s in re.search(r"= \{(.*)\};", line).group(1).split(",")]


def init_picks(runs: list) -> list[dict]:
    """Each option: its declaration, its items with the member each lands in
    and the label over it, and the values the program printed."""
    lay = layout(runs[2]["out"])
    order = members_of(INIT_DEF)
    s1, s2 = (next(l for l in CELLS[2].split("\n") if l.startswith(f"struct student {v} =")) for v in ("s1", "s2"))
    deck = next(l for l in CELLS[3].split("\n") if l.startswith("struct student s2 ="))
    m = match(r"(\d+) (\S*) (\S+) \| (\d+) \[(.*)\] (\S+)\n", runs[0]["out"], "r12.init")
    d = match(r"roll=(\d+) name=\[(.*)\] marks=(\S+)\n", runs[1]["out"], "r12.init")
    ordinal = ["1st", "2nd", "3rd"]
    named = [re.fullmatch(r"\.(\w+) = (.+)", i).groups() for i in items(s2)]
    deck_items = items(deck)
    # The deck's brace list fills name element by element: the second and third items land in name's bytes.
    deck_into = [order[0]] + [order[1]] * (len(deck_items) - 1)
    return [
        {"key": "in order", "line": s1, "lay": lay, "out": runs[0]["out"],
         "items": [(ordinal[i], it, order[i]) for i, it in enumerate(items(s1))],
         "vals": dict(zip(order, (m[1], f'"{m[2]}"', m[3])))},
        {"key": "by name", "line": s2, "lay": lay, "out": runs[0]["out"],
         "items": [(f".{n}", v, n) for n, v in named],
         "vals": dict(zip(order, (m[4], f'"{m[5]}"', m[6])))},
        {"key": "the deck's", "line": deck, "lay": lay, "out": runs[1]["out"],
         "items": [(ordinal[i], it, deck_into[i]) for i, it in enumerate(deck_items)],
         "vals": dict(zip(order, (d[1], f'"{d[2]}"', d[3])))},
    ]


def init_cells(pick: dict) -> list[tuple[str, str, str, float, float]]:
    """(label, item, member, centre, width) for each item cell: over its
    member's compartment, or spread across it when two land in one."""
    lay, out = pick["lay"], []
    for label, item, member in pick["items"]:
        same = [i for _, i, mm in pick["items"] if mm == member]
        _, off, n = next(mm for mm in lay["members"] if mm[0] == member)
        left, cw = INIT_X + 6 + INIT_BW * off, INIT_BW * n
        cx = left + cw * (2 * same.index(item) + 1) / (2 * len(same))
        out.append((label, item, member, cx, max(36, round(CELL_W * len(item) + 14))))
    return out


def init_states(runs: list) -> dict:
    picks = init_picks(runs)
    warn, flag = first_warning(runs[1]["warn"])
    value = re.search(r"to '(\d+)'", warn).group(1)
    notes = {
        "in order": "Each item goes into the next compartment in the blueprint's order: roll, then name, then marks.",
        "by name": (".marks and .roll name their compartments, so the order they are written in does not matter. "
                    "name gets no item, and its bytes are all 0: the empty string."),
        "the deck's": (f"'Jenny' is one int, not a string, and the braces fill name one byte at a time: gcc puts "
                       f"{value} into name[0], and 80.42 goes into name[1]. printf showed those two bytes as "
                       "yP. marks gets no item, so it reads 0."),
    }
    states = {}
    for i, pick in enumerate(picks):
        lay = pick["lay"]
        st: dict = {f"g{j}": {"c": "gone"} for j in range(len(picks)) if j != i}
        landed = {mm for _, _, mm in pick["items"]}
        for member, v in pick["vals"].items():
            st[ckey(lay, "s", member) + "-v"] = {"t": v}
            if member in landed:
                st[ckey(lay, "s", member)] = {"c": "new"}
        st["decl"] = {"t": pick["line"]}
        st["out"] = {"t": pick["out"]}
        st["note"] = {"t": notes[pick["key"]]}
        st["wn"] = {"t": f"gcc -Wall: {warn}" if pick["key"] == "the deck's" else "gcc -Wall: no warning"}
        st["wf"] = {"t": flag if pick["key"] == "the deck's" else ""}
        st["var"] = {"t": "struct student " + re.search(r"struct student (\w+)", pick["line"]).group(1)}
        states[pick["key"]] = st
    keys = [p["key"] for p in picks]
    return {"order": keys, "start": keys[0], "states": states}


def init_draw(runs: list) -> str:
    picks = init_picks(runs)
    body = []
    for j, pick in enumerate(picks):
        inner = []
        for label, item, _, cx, w in init_cells(pick):
            inner += [txt(cx, 16, label, "entry"), cell(cx - w / 2, 24, w, 36, None, item), vbelt(cx, 60, 96)]
        body.append(group(f"g{j}", "".join(inner)))
    body += [compartments(INIT_X, 96, "s", picks[0]["lay"], {}, bw=INIT_BW),
             txt(16, 190, "", "entry", "var", anchor="start")]
    return svg(17 * T, 9 * T, "Initialiser items on cells above a student chest, each on a belt down into the "
               "compartment it fills: roll, name or marks", "".join(body))


INIT_PLATE = Plate(
    "r12.init", "pick", "Initialising fills the compartments, in order or by name.",
    "Pick an initialiser. Items without names go into the compartments in the blueprint's order; a designated "
    "item names its compartment. A compartment that gets no item reads 0.",
    "Items in a factory go where you carry them. A brace list only counts: the deck's 'Jenny', an int, still "
    "goes in second, into the first byte of name, and gcc only warns.",
    INIT, init_draw, init_states,
    lambda runs: ('<pre class="code">' + el("code", "decl", "") + "</pre>" + out_box() + el("p", "note", "", "note")
                  + '<p class="legend">' + el("i", "wn", "") + " " + el("span", "wf", "", "flag") + "</p>"
                  + legend_probe(runs[2], "The layout probe")))


# --- 3 · members: the dot -------------------------------------------------------------------

DOT_DEF = defn_of(CELLS[4], "struct student")
DOT_IN = re.search(r"// input: (.*)", CELLS[4]).group(1) + "\n"
DOT = Proof((CELLS[4], probe(DOT_DEF)), stdin=(DOT_IN,))
DOT_X, DOT_BW = 18, 15


def dot_draw(runs: list) -> str:
    lay = layout(runs[1]["out"])
    m = match(r"Name: (\w+), roll: (\d+), third letter: (.)\n", runs[0]["out"], "r12.dot")
    roll = center(lay, "roll", DOT_X, DOT_BW)
    body = [sign(60, 24, 150, 40, None, m[3], "s1.name[2]"), vbelt(135, 96, 64),
            inserter(roll, 60, "ins"), txt(roll - 20, 66, "s1.roll += 5", anchor="end"),
            compartments(DOT_X, 96, None, lay, {"name": f'"{m[1]}"', "roll": m[2]}, bw=DOT_BW),
            txt(DOT_X, 196, "s1: struct student", "entry", anchor="start")]
    return svg(17 * T, 9 * T, "A student chest s1; an inserter reaches into its roll compartment, and a belt carries "
               "one letter out of its name compartment to a sign", "".join(body))


DOT_PLATE = Plate(
    "r12.dot", "static", "The dot opens one compartment.",
    "<code>s1.roll</code> is the roll compartment of chest s1: an ordinary int, which an inserter can add to. "
    "<code>s1.name[2]</code> opens the name compartment and takes one letter from it.",
    "An arm in a factory reaches into a chest. The dot is worked out by the compiler: s1.roll is a fixed place in "
    "s1, so the program goes straight to it.",
    DOT, dot_draw, None,
    lambda runs: (listing(CELLS[4].split("\n")) + out_box(None, runs[0]["out"])
                  + legend_probe(runs[1], "The layout probe")))


# --- 4 · assignment copies the whole chest; == is refused -----------------------------------------

MARKS_DEF = defn_of(CELLS[5], "struct marks")
PRINT_TWO = 'printf("%s %d | %s %d\\n", a.who, a.m[0], b.who, b.m[0]);'
FULL = CELLS[5].replace(PRINT_TWO, 'printf("%s %d %d %d | %s %d %d %d\\n", a.who, a.m[0], a.m[1], a.m[2], '
                                   'b.who, b.m[0], b.m[1], b.m[2]);')
EQ = CELLS[5].replace("b = a;\n", 'b = a;\nif (a == b)\n    printf("same\\n");\n')
if FULL == CELLS[5] or EQ == CELLS[5]:
    raise ValueError("r12.assign: the lesson's copy cell changed; the plate's variants no longer apply")
ASSIGN = Proof((CELLS[5], FULL, EQ, probe(MARKS_DEF)), compile_error=(None, None, "invalid operands to binary ==", None))
AS_X, AS_BW = 38, 16


def assign_states(runs: list) -> dict:
    lay = layout(runs[3]["out"])
    f = (None,) + match(r"(\w+) (\d+) (\d+) (\d+) \| (\w+) (\d+) (\d+) (\d+)\n", runs[1]["out"], "r12.assign").groups()
    if runs[0]["out"] != f"{f[1]} {f[2]} | {f[5]} {f[6]}\n":
        raise ValueError(f"r12.assign: the two runs disagree: {runs[0]['out']!r} and {runs[1]['out']!r}")
    msg = first_error(runs[2]["error"])[2]
    copy: dict = {"ge": {"c": "gone"}, "out": {"t": runs[0]["out"]}, "decl": {"t": "b = a;"},
                  ckey(lay, "a", "who") + "-v": {"t": f'"{f[1]}"'}, ckey(lay, "a", "m") + "-v": {"t": " ".join(f[2:5])},
                  ckey(lay, "b", "who") + "-v": {"t": f'"{f[5]}"'}, ckey(lay, "b", "m") + "-v": {"t": " ".join(f[6:9])},
                  ckey(lay, "b", "who"): {"c": "new"}, ckey(lay, "b", "m"): {"c": "new"},
                  "note": {"t": (f"The inserter lifts every compartment of a into b at once, the array m with it. Then "
                                 f"b.m[0] = 0 and b.who[0] = 'E' change b alone (the blue compartments): a still holds "
                                 f"{f[1]} {' '.join(f[2:5])}.")}}
    refused: dict = {"gi": {"c": "gone"}, "eq": {"c": "halt"}, "a": {"c": "ghost"}, "b": {"c": "ghost"},
                     "out": {"t": ""}, "decl": {"t": "if (a == b)"},
                     "note": {"t": (f"The bots refuse a == b: {msg}. Nothing is built, so no chest exists. Compare "
                                    "the members you care about, one at a time.")}}
    return {"order": ["b = a", "a == b"], "start": "b = a", "states": {"b = a": copy, "a == b": refused}}


def assign_draw(runs: list) -> str:
    lay = layout(runs[3]["out"])
    body = [txt(16, 64, "a", "boxname", anchor="start"), compartments(AS_X, 30, "a", lay, {}, bw=AS_BW),
            group("gi", inserter(204, 130, "ins") + txt(228, 135, "b = a", anchor="start")),
            group("ge", unit(172, 108, 64, 44, "eq", "==", cls="big")),
            txt(16, 202, "b", "boxname", anchor="start"), compartments(AS_X, 168, "b", lay, {}, bw=AS_BW)]
    return svg(17 * T, 11 * T, "Two chests of type struct marks, a above b, each with compartments who and m; "
               "between them an inserter, or a comparison unit that gcc refuses", "".join(body))


ASSIGN_PLATE = Plate(
    "r12.assign", "pick", "b = a copies the whole chest; a == b is refused.",
    "Pick an operation. = moves every compartment at once, arrays included. == has no meaning for two chests, and "
    "gcc's bots refuse to build it.",
    "An inserter moves the item and leaves the source empty. = copies: a keeps all its values, and b is a "
    "separate chest afterwards.",
    ASSIGN, assign_draw, assign_states,
    lambda runs: ('<pre class="code">' + el("code", "decl", "") + "</pre>" + out_box() + el("p", "note", "", "note")
                  + f'<p class="legend">The values come from the same program with its printf changed to print all '
                    f"three marks of each: <code>{html.escape(runs[1]['out'].strip())}</code>.</p>"))


# --- 5 · typedef: a short name for a blueprint ------------------------------------------------------

FRAC_DEF = defn_of(CELLS[6], "typedef")
TYPEDEF = Proof((CELLS[6], probe(FRAC_DEF)))


def typedef_draw(runs: list) -> str:
    lay = layout(runs[1]["out"])
    m = match(r"(\d+)/(\d+) (\d+)/(\d+)\n", runs[0]["out"], "r12.typedef")
    body = [txt(16, 28, "struct { int num, den; }", "entry", anchor="start"),
            compartments(16, 40, None, lay, bw=10, cls="plan"),
            sign(140, 48, 172, 36, None, tname_of(FRAC_DEF), "typedef"),
            txt(16, 132, "Frac half", "entry", anchor="start"), txt(216, 132, "Frac f", "entry", anchor="start"),
            compartments(16, 140, None, lay, {"num": m[1], "den": m[2]}, bw=10),
            belt(108, 216, 166), txt(162, 154, "f = half"),
            compartments(216, 140, None, lay, {"num": m[3], "den": m[4]}, bw=10)]
    return svg(17 * T, 9 * T, "A blueprint for a struct with num and den, labelled Frac, and two chests built from "
               "it, half and f, with a belt from half to f", "".join(body))


TYPEDEF_PLATE = Plate(
    "r12.typedef", "static", "typedef gives the blueprint a short name.",
    "Frac is a label stuck on the blueprint. Chests built from it are the same chests as before; only the name you "
    "write is shorter.",
    "A label adds nothing to a blueprint. typedef does not make a new type either: Frac and the struct it names "
    "are one type.",
    TYPEDEF, typedef_draw, None,
    lambda runs: (listing(CELLS[6].split("\n")) + out_box(None, runs[0]["out"])
                  + legend_probe(runs[1], "The layout probe")))


# --- 6 · arrays of structures: a row of compartment chests --------------------------------------------

ST_DEF = defn_of(CELLS[7], "struct st")
ROWS = int(re.search(r"struct st s\[(\d+)\]", CELLS[7]).group(1))
ROW_PRINT = (f"\nfor (int i = 0; i < {ROWS}; i++)\n"
             '    printf("%td %zu %d %.1f\\n", (char *)&s[i] - (char *)s, sizeof s[i], s[i].roll, s[i].marks);')
ARRAY = Proof((CELLS[7], CELLS[7] + ROW_PRINT, probe(ST_DEF)))


def array_rows(runs: list) -> tuple[list[tuple[str, ...]], str]:
    lines = runs[1]["out"].split("\n")
    if lines[0] + "\n" != runs[0]["out"]:
        raise ValueError(f"r12.array: the two runs disagree: {runs[0]['out']!r} and {runs[1]['out']!r}")
    rows = [match(r"(\d+) (\d+) (\d+) (\S+)", l, "r12.array").groups() for l in lines[1:] if l]
    if len(rows) != ROWS:
        raise ValueError(f"r12.array: {len(rows)} rows printed, the plate draws {ROWS}")
    top = match(r"top roll (\d+) with .*\n", runs[0]["out"], "r12.array")[1]
    return rows, top


def array_draw(runs: list) -> str:
    lay = layout(runs[2]["out"])
    rows, top = array_rows(runs)
    num = stops({i: int(r[0]) for i, r in enumerate(rows)})
    body = [txt(16, 20, "stop", "name", anchor="start"), txt(center(lay, "roll", 96, 24), 20, "roll", "name"),
            txt(center(lay, "marks", 96, 24), 20, "marks", "name")]
    for i, (_, _, roll, marks) in enumerate(rows):
        y = 32 + 62 * i
        body += [txt(16, y + 39, str(num[i]), "entry", anchor="start"),
                 compartments(96, y, None, lay, {"roll": roll, "marks": marks}, bw=24, names=False),
                 txt(316, y + 39, f"s[{i}]", "boxname", anchor="start")]
        if roll == top:
            body.append(lamp(388, y + 26, None, s=24, on=True))
    return svg(17 * T, 12 * T, "Four struct st chests in a column, each with roll and marks, at stops 8 apart; a "
               "lit lamp beside the one with the top marks", "".join(body))


ARRAY_PLATE = Plate(
    "r12.array", "static", "An array of structures is a row of compartment chests.",
    "s[i] is chest i, standing right after chest i − 1; s[i].marks opens one compartment of it. The lamp marks the "
    "row the loop found top.",
    "Stops start at 1000 here: the gaps are the run's, the start is a convention. A real row also runs straight "
    "on past s[3], as r06's arrays do.",
    ARRAY, array_draw, None,
    lambda runs: (listing(CELLS[7].split("\n")) + out_box(None, runs[0]["out"])
                  + f'<p class="legend">The stops and values come from the same program printing each row\'s distance '
                    f"from s in bytes, its size, roll and marks: <code>{html.escape('; '.join(runs[1]['out'].strip().split(chr(10))[1:]))}"
                    "</code>.</p>"))


# --- 7 · structures and functions: a copy, or a card naming the stop ------------------------------------

PERSON_DEF = defn_of(CELLS[11], "struct person")
SPLIT = {
    "void older(struct person p)      { p.age++; }      /* a copy */":
        "void older(struct person p)          /* a copy */\n{\n    p.age++;\n}",
    "void older_ptr(struct person *p) { p->age++; }     /* the caller's struct */":
        "void older_ptr(struct person *p)     /* the caller's struct */\n{\n    p->age++;\n}",
}
PASS_SRC = CELLS[11]
for one, three in SPLIT.items():
    if one not in PASS_SRC:
        raise ValueError(f"r12.pass: the lesson's line {one!r} changed")
    PASS_SRC = PASS_SRC.replace(one, three)
PASS_LINES = PASS_SRC.split("\n")
PASS = Proof((PASS_SRC, probe(PERSON_DEF)), trace=True)


def line_of(text: str, nth: int = 0) -> int:
    """The number of the nth line of PASS_LINES that starts with text."""
    return [i for i, l in enumerate(PASS_LINES, 1) if l.strip().startswith(text)][nth]


L_COPY, L_CARD, L_DECL, L_OLDER, L_PRINT, L_RET = (line_of(t) for t in (
    "p.age++;", "p->age++;", "struct person a", "older(a);", "printf(", "return 0;"))
L_PTR1, L_PTR2 = line_of("older_ptr(&a);"), line_of("older_ptr(&a);", 1)
PASS_BW = 16


def person(rec: dict | None) -> dict[str, str]:
    return {} if rec is None else {"name": f'"{gstr(rec["v"]["name"])}"', "age": rec["v"]["age"]}


def pass_states(runs: list) -> dict:
    steps, lay = runs[0]["steps"], layout(runs[1]["out"])
    states, prev = {}, {}
    for i, step in enumerate(steps):
        before = steps[i - 1] if i else None
        ran, now = before and before["line"], step["line"]
        a, copy, ptr = lookup(step, "main:a"), lookup(step, "older:p"), lookup(step, "older_ptr:p")
        shown = {("a", m): v for m, v in person(a).items()} | {("o", m): v for m, v in person(copy).items()}
        st: dict = {"out": {"t": step["out"]}}
        for k in ("a", "o"):
            for member in ("name", "age"):
                v = shown.get((k, member), "")
                st[ckey(lay, k, member) + "-v"] = {"t": v}
                if v and prev.get((k, member)) != v:
                    st[ckey(lay, k, member)] = {"c": "new"}
        if a is None:
            st["a"] = {"c": "ghost"}
        if copy is None:
            st["fo"] = {"c": "ghost"}
        stop = None
        if ptr is None:
            st["fp"] = {"c": "ghost"}
            st["c-v"] = {"t": ""}
        else:
            stop = stops({"a": a["at"], "p": ptr["p"]})["p"]
            st["c-v"] = {"t": str(stop)}
            st["rt"] = {"c": "on"}
        if now is not None:
            st[f"L{now}"] = {"c": "now"}
        age = shown.get(("a", "age"))
        if before is None:
            t = START_NOTE
        elif now == L_DECL:
            t = "main starts. Its chest a is not built until its line has run."
        elif ran == L_DECL:
            t = (f"main's chest a is built and filled: name {shown[('a', 'name')]}, age {age}. Two slots between "
                 "them stay empty: padding.")
        elif ran == L_OLDER and now == L_COPY:
            t = ("older(a) builds older's machine and copies every compartment of a into its own chest p: a second "
                 "chest with the same bytes.")
        elif ran == L_COPY and copy is not None:
            t = f"p.age++ changed the copy: p.age is now {shown[('o', 'age')]}. main's a.age still holds {age}."
        elif copy is None and before is not None and lookup(before, "older:p") is not None:
            t = f"older returns, and its machine is torn down with the copy in it. a.age is still {age}: the change is lost."
        elif now == L_CARD and ran in (L_PTR1, L_PTR2):
            t = (f"older_ptr(&a) gets a card naming stop {stop}, where main's a stands. No chest is copied: the "
                 "card is the only new thing.")
        elif ran == L_CARD and ptr is not None:
            t = f"p->age++ followed the card to stop {stop} and changed main's a: a.age is now {age}."
        elif ptr is None and before is not None and lookup(before, "older_ptr:p") is not None:
            t = f"older_ptr returns, and its card is torn down. The change it made stays in a: a.age is {age}."
        elif ran == L_PRINT:
            t = "printf printed a's name and age."
        elif ran == L_RET:
            t = "return 0 ends main."
        elif now is None:
            t = "The program has ended."
        else:
            raise ValueError(f"r12.pass: no note for line {ran} running before line {now}")
        st["note"] = {"t": t}
        states[str(i)], prev = st, shown
    return {"order": list(states), "start": "0", "states": states}


def pass_draw(runs: list) -> str:
    lay = layout(runs[1]["out"])
    a0 = runs[0]["steps"][-1]["stack"][-1]["locals"]["a"]
    body = [group("fo", frame(4, 8, 400, 108) + txt(16, 40, "older", "boxname", anchor="start")
                  + txt(16, 64, "p, a copy", "entry", anchor="start")
                  + compartments(124, 36, "o", lay, {}, bw=PASS_BW)),
            group("fp", frame(4, 124, 400, 100) + txt(16, 156, "older_ptr", "boxname", anchor="start")
                  + txt(16, 180, "p, a card", "entry", anchor="start") + card(124, 132, "c", "", "p")),
            '<polyline class="route" data-k="rt" data-base="route" points="184,165 300,165 300,244"/>',
            frame(4, 236, 400, 96), txt(16, 262, "main", "boxname", anchor="start"),
            txt(16, 286, "a", "entry", anchor="start"),
            txt(16, 310, f"stop {stops({'a': a0['at']})['a']}", "entry", anchor="start"),
            compartments(124, 244, "a", lay, {}, bw=PASS_BW)]
    return svg(17 * T, 14 * T, "Three frames: older with a copy of the person chest, older_ptr with a card, and "
               "main with the chest a", "".join(body))


PASS_PLATE = Plate(
    "r12.pass", "frames", "A function gets a copy of the chest, or a card naming its stop.",
    "Step through it. older(a) gets a whole second chest, and its change is torn down with it. older_ptr(&a) gets "
    "only a card, and its change lands in main's a.",
    "A real copy is a byte-for-byte copy, padding included, and costs time for a big struct. A card is the same "
    "small size whatever it names, and nothing checks that the chest is still there.",
    PASS, pass_draw, pass_states,
    lambda runs: (listing(PASS_LINES) + el("p", "note", "", "note") + out_box()
                  + f'<p class="legend">{NEXT} The lesson writes each function on one line; here each body is split '
                    "over three, so gdb stops inside it. A dashed frame is not on the stack.</p>"))


# --- 8 · pointers to structures: the arrow -------------------------------------------------------------

ARROW_ADD = '    struct person *p = &a;\n    printf("%d %d %d\\n", (*p).age, p->age, p == &a);'
PRINT_A = '    printf("%s %d\\n", a.name, a.age);'
ARROW_SRC = CELLS[11].replace(PRINT_A, PRINT_A + "\n" + ARROW_ADD)
ARROW_BAD = ARROW_SRC.replace("(*p).age, p->age", "*p.age, p->age")
if ARROW_SRC == CELLS[11] or ARROW_BAD == ARROW_SRC:
    raise ValueError("r12.arrow: the lesson's printf changed; the plate's additions no longer apply")
ARROW = Proof((ARROW_SRC, ARROW_BAD, probe(PERSON_DEF)), compile_error=(None, "did you mean to use '->'", None))


def arrow_draw(runs: list) -> str:
    lay = layout(runs[2]["out"])
    m = match(r"(\w+) (\d+)\n(\d+) (\d+) (\d+)\n", runs[0]["out"], "r12.arrow")
    if m[5] != "1" or not m[2] == m[3] == m[4]:
        raise ValueError(f"r12.arrow: p does not name a, or the three ages differ: {runs[0]['out']!r}")
    age = center(lay, "age", 124, 16)
    body = [card(16, 40, None, str(STOP_BASE), "p"),
            f'<polyline class="route on" points="76,73 {age:g},73 {age:g},160"/>',
            txt(215, 62, "1. follow the card"), txt(age - 10, 125, "2. open age", anchor="end"),
            txt(16, 192, f"stop {STOP_BASE}", "entry", anchor="start"),
            compartments(124, 160, None, lay, {"name": f'"{m[1]}"', "age": m[2]}, bw=16)]
    return svg(17 * T, 10 * T, "A card p naming stop 1000; a route from it to chest a at stop 1000, down into its "
               "age compartment", "".join(body))


def arrow_readout(runs: list) -> str:
    msg = first_error(runs[1]["error"])[2]
    return (listing(ARROW_ADD.replace("    ", "", 1).replace("\n    ", "\n").split("\n"))
            + out_box(None, runs[0]["out"].split("\n", 1)[1])
            + f"<p><code>(*p).age</code> and <code>p-&gt;age</code> both printed the same age, and <code>p == &amp;a"
              f"</code> printed 1. With <code>*p.age</code>, gcc refuses: <i>{html.escape(msg)}</i></p>"
            + '<p class="legend">These two lines are added after the lesson program\'s printf, which printed '
              f"<code>{html.escape(runs[0]['out'].split(chr(10))[0])}</code> first. a is the only chest, so it is "
              "stop 1000 by the plates' convention.</p>")


ARROW_PLATE = Plate(
    "r12.arrow", "static", "p->age: follow the card, then open the compartment.",
    "<code>(*p).age</code> says it in two moves: go to the stop on p's card, then open age. <code>p-&gt;age</code> "
    "is the short way to write the same two moves.",
    "The route is drawn for you here. In C the dot binds first: <code>*p.age</code> means <code>*(p.age)</code>, "
    "and a card has no compartments, so gcc refuses it.",
    ARROW, arrow_draw, None, arrow_readout)


# --- 9 · size and padding: two orders, two sizes -------------------------------------------------------

SIZE_DEFS = [defn_of(CELLS[12], f"struct {t}") for t in ("A", "B")]
SIZE = Proof((CELLS[12], *(probe(d) for d in SIZE_DEFS)))
SIZE_LINES = CELLS[12].split("\n")


def size_states(runs: list) -> dict:
    printed = runs[0]["out"].split()
    states = {}
    for i, d in enumerate(SIZE_DEFS):
        lay, key = layout(runs[1 + i]["out"]), tname_of(d)
        if str(lay["size"]) != printed[i]:
            raise ValueError(f"r12.size: the lesson printed {printed[i]}, the probe {lay['size']}")
        at = ", ".join(f"{n} at {o}" for n, o, _ in sorted(lay["members"], key=lambda m: m[1]))
        states[key] = {f"g{1 - i}": {"c": "gone"}, "sz": {"t": printed[i]}, f"L{i + 1}": {"c": "now"},
                      "note": {"t": f"{key}: {at}. sizeof printed {printed[i]}. The dashed slots hold nothing: "
                                    "padding, so that each member starts where the processor reads it fastest."}}
    keys = [tname_of(d) for d in SIZE_DEFS]
    return {"order": keys, "start": keys[0], "states": states}


def size_draw(runs: list) -> str:
    body = [txt(6, 28, "offsetof each member, as printed", "entry", anchor="start")]
    for i in range(len(SIZE_DEFS)):
        lay = layout(runs[1 + i]["out"])
        inner = [txt(12 + 16 * o, 52, str(o), "entry", anchor="start") for _, o, _ in lay["members"]]
        body.append(group(f"g{i}", "".join(inner) + compartments(6, 60, None, lay, bw=16)))
    body.append(sign(6, 136, 396, 36, "sz", "", "sizeof"))
    return svg(17 * T, 8 * T, "A chest for struct A or struct B, its three compartments at their printed offsets, "
               "padding drawn as empty dashed slots, and a sign with its size", "".join(body))


SIZE_PLATE = Plate(
    "r12.size", "pick", "Padding: the same three members, two sizes.",
    "Pick an order. A double must start at a multiple of 8, so a char before it leaves empty slots up to the next "
    "one. Putting the chars together leaves fewer.",
    "The empty slots are real bytes in the chest, copied with it. Their number is this machine's (x86-64 Linux): "
    "use sizeof, never your own sum.",
    SIZE, size_draw, size_states,
    lambda runs: (listing(SIZE_LINES) + out_box(None, runs[0]["out"]) + el("p", "note", "", "note")
                  + legend_probe(runs[1], "The probe for struct A") + legend_probe(runs[2], "The probe for struct B")))


# --- 10 · unions: one chest, several labels on the same slots ---------------------------------------

U_DEF = defn_of(CELLS[13], "union U")
U_N = int(re.search(r"c\[(\d+)\]", U_DEF).group(1))
U_PRINT = '\nprintf("%x' + " %c" * U_N + '\\n", u.i' + "".join(f", u.c[{k}]" for k in range(U_N)) + ");"
U_WRITE = "\nu.c[0] = 'Z';"
UNION = Proof((CELLS[13], CELLS[13] + U_PRINT, CELLS[13] + U_WRITE + U_PRINT,
               layout_probe(U_DEF, "union U", ["i", "c"] + [f"c[{k}]" for k in range(U_N)])))
U_BW = 64


def union_bytes(lay: dict) -> dict:
    """The union's c[k] alone: one compartment a byte, at the probe's offsets."""
    return {"size": lay["size"], "members": [m for m in lay["members"] if m[0].startswith("c[")]}


def union_states(runs: list) -> dict:
    lay = union_bytes(layout(runs[3]["out"]))
    states, before = {}, None
    picks = [("u.i = 0x41424344", runs[1]), ("u.c[0] = 'Z'", runs[2])]
    for key, run in picks:
        last = run["out"].strip().split("\n")[-1].split()
        hexed, chars = last[0], last[1:]
        st: dict = {"ui": {"t": hexed}, "out": {"t": run["out"]}}
        for k, ch in enumerate(chars):
            st[ckey(lay, "u", f"c[{k}]") + "-v"] = {"t": f"'{ch}'"}
            if before is None or before[k] != ch:
                st[ckey(lay, "u", f"c[{k}]")] = {"c": "new"}
        if before is None:
            st["note"] = {"t": (f"u.i = 0x41424344 fills all {U_N} slots. Read through c, they hold "
                                f"{' '.join(chars)}: c[0] is the int's lowest byte, because this processor stores "
                                "that byte first.")}
        else:
            st["ui-s"] = {"c": "new"}
            st["note"] = {"t": (f"u.c[0] = 'Z' replaces one slot. Read through i, the same slots now print {hexed}: "
                                "writing through one label changed what the other label shows.")}
        states[key], before = st, chars
    return {"order": [k for k, _ in picks], "start": picks[0][0], "states": states}


def union_draw(runs: list) -> str:
    lay = union_bytes(layout(runs[3]["out"]))
    body = [sign(64, 8, 268, 36, "ui", "", "u.i"), vbelt(198, 70, 44),
            compartments(64, 70, "u", lay, {}, bw=U_BW)]
    return svg(17 * T, 7 * T, f"One union chest of {lay['size']} byte slots named c[0] to c[{U_N - 1}], and a sign "
               "above reading the same slots as the int i", "".join(body))


UNION_PLATE = Plate(
    "r12.union", "pick", "A union: one chest, several labels on the same slots.",
    "Pick a write. i is a label over all four slots, c[0] to c[3] a label on each. There is only one set of slots, "
    "so writing through one label changes what every other label reads.",
    "A chest with two labels sounds like two ways to store things. A union holds one item at a time: the slots "
    "hold the last thing written, whatever label you read it through.",
    UNION, union_draw, union_states,
    lambda runs: (listing(CELLS[13].split("\n")) + out_box() + el("p", "note", "", "note")
                  + f'<p class="legend">The lesson\'s cell printed <code>{html.escape(runs[0]["out"].strip())}</code>: '
                    "sizeof u, c[0] and c[3]. Each pick runs it again with a printf of u.i in hex and every c[k] "
                    "added.</p>"))


PLATES = [DEFINE_PLATE, INIT_PLATE, DOT_PLATE, ASSIGN_PLATE, TYPEDEF_PLATE, ARRAY_PLATE, PASS_PLATE, ARROW_PLATE,
          SIZE_PLATE, UNION_PLATE]
