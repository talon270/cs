"""
DRILL · MACHINE PLATES · KIT
Draws the machine plates in c-drill.html's lessons: original top-down shapes on
a 24-unit tile grid, one machine part per C idea, the same part for the same
idea on every plate (PLAN-c-drill-machines.md, "The machine language"). Every
number a plate shows comes from a run recorded in plates/runs.json by
build/gen_plates.py. Nothing here computes a C result.

  · Proof, Plate   what a plate claims, and the C program that proves it
  · parts          floor, dust, lamp, lever, lever icon, chest, card, stop, rail, train,
                   inserter, belt, sign, unit, cell, doc, torch, group, block, frame, field, storage,
                   label,
                   spot, code listing
  · render()       a plate as a <figure>: caption, the SVG drawn in its first
                   state, controls, readout, the break line, its states
  · chest_frames(), run_frames()   a gdb recording as frames: chests, and a machine lit along the run
  · local()                        gdb's record of a variable, or of one array element ("a[2]")
  · lookup()                       local() in a named frame ("main:x"): a caller's chests while its callee runs,
                                   or in one call of a recursion ("fact#0:n", the outermost)
  · calls()                        how many calls of one function are on the stack: a recursion's height
  · held()                         a pointer's heap block as gdb read it through the pointer, or None
  · first_warning(), first_error() gcc's first -Wall warning, or its first error, for a plate's readout
  · layout_probe(), layout()       a structure's sizeof and each member's offset and size, printed by a
                                   run, for compartments(): one chest, a compartment per member, padding empty
  · stops()        real addresses as stop numbers: the run's gaps, from 1000
  · proof_hash()   what runs.json is keyed against, so a stale run is refused

A state names only what differs from the neutral drawing: {data-k: {"c": class,
"t": text, "s": style}}. Every element a state may change carries data-k plus
its neutral class, text and style, so window.Machines can return it to neutral.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
from dataclasses import asdict, dataclass, field
from typing import Callable

T = 24          # one floor tile, in SVG user units
KINDS = ("static", "levers", "pick", "frames")
STOP_BASE = 1000   # the first stop number: the lowest address a plate shows
START_NOTE = "Nothing has run yet. The highlighted line runs first."   # a frames plate's first note


def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


@dataclass(frozen=True)
class Proof:
    """The C program a plate's numbers come from. Every (code, stdin) pair is
    one run, compiled with the verifier's flags under gcc and clang."""
    code: str | tuple[str, ...]          # a cell, fragment or whole program, as verify_drill runs it
    stdin: tuple[str, ...] = ("",)       # one run per entry: a pick plate's options
    trace: bool = False                  # frames: each run also recorded step by step under gdb
    # gcc must refuse every code with this text in its message. A tuple names one
    # entry per code, None for a code that compiles and runs: a plate that shows a
    # program built and the same program with a typo needs both kinds of run.
    compile_error: str | tuple[str | None, ...] | None = None
    # Run under ASan and UBSan; the plate shows the report line. "address" runs
    # under ASan alone, as the error cards do. A tuple names one entry per code,
    # as compile_error does.
    sanitize: bool | str | tuple[bool | str, ...] = False
    # Command-line arguments for every run; or a tuple of argument lists, one run
    # each, as stdin: one program started several ways (r14.args).
    args: tuple[str, ...] | tuple[tuple[str, ...], ...] = ()
    # One run per entry, as stdin: the files in the run's folder before it starts,
    # as (name, text) pairs. () in an entry is a run with no file there, so a
    # plate can show one program with its file present and with it missing (r14).
    files: tuple[tuple[tuple[str, str], ...], ...] = ()

    def codes(self) -> tuple[str, ...]:
        return self.code if isinstance(self.code, tuple) else (self.code,)

    def arglists(self) -> tuple[tuple[str, ...], ...]:
        """Each run's argument list: the one list, or each of several."""
        return self.args if self.args and isinstance(self.args[0], tuple) else (self.args,)

    def seeds(self) -> tuple[dict[str, str] | None, ...]:
        """Each run's starting files: None alone when the proof names none."""
        return tuple(dict(f) for f in self.files) if self.files else (None,)

    def sanitized(self, i: int) -> bool | str:
        """Whether code i runs under the sanitizers, its report being the result:
        True for both, or the one sanitizer's name."""
        s = self.sanitize
        if isinstance(s, tuple):
            if len(s) != len(self.codes()):
                raise ValueError(f"sanitize names {len(s)} entries for {len(self.codes())} codes")
            return s[i]
        return s

    def refusal(self, i: int) -> str | None:
        """The text gcc's refusal of code i must hold, or None when code i runs."""
        e = self.compile_error
        if isinstance(e, tuple):
            if len(e) != len(self.codes()):
                raise ValueError(f"compile_error names {len(e)} refusals for {len(self.codes())} codes")
            return e[i]
        return e


@dataclass(frozen=True)
class Plate:
    pid: str                             # "r04.switch": stable, never renamed, like a card id
    kind: str                            # "static" | "levers" | "pick" | "frames"
    title: str
    caption: str                         # what the machine does, in machine terms
    breaks: str                          # where the machine stops matching C
    proof: Proof
    draw: Callable[[list], str]          # runs -> the <svg>, drawn in the current state
    states: Callable[[list], dict] | None = None   # runs -> {"order", "start", "states", "labels"?}
    readout: Callable[[list], str] | None = None   # runs -> HTML under the controls
    fn: str | None = None                # levers: the function in Machines.fn the page computes with
    label: str = ""                      # the SVG's aria-label
    extra: dict = field(default_factory=dict)      # data a plate's own drawing code shares


def proof_hash(proof: Proof, tools: dict[str, str]) -> str:
    """A run is current only for the same proof under the same compilers."""
    shape = asdict(proof)
    if not shape["files"]:
        del shape["files"]   # added in r14: a proof without files keeps the hash it had before
    blob = json.dumps({"proof": shape, "tools": tools}, sort_keys=True)
    return hashlib.sha1(blob.encode("utf-8")).hexdigest()[:16]


def stops(addrs: dict[str, int]) -> dict[str, int]:
    """Addresses as stop numbers: the lowest becomes 1000 and every other keeps
    its real distance from it in bytes. The gaps are the run's; only the
    starting number is a convention, and each plate's caption says so."""
    base = min(addrs.values())
    return {k: STOP_BASE + (a - base) for k, a in addrs.items()}


# --- the state a plate is drawn in -------------------------------------------

_S: dict[str, dict] = {}


def stateful(k: str | None, base: str, style: str = "", text: str | None = None) -> tuple[str, str | None]:
    """Attributes for an element a state may change, drawn in the current state,
    and the text it shows. With no key, the element never changes."""
    if not k:
        return f'class="{base}"' + (f' style="{esc(style)}"' if style else ""), text
    s = _S.get(k, {})
    cls = " ".join(x for x in (base, s.get("c", "")) if x)
    out = f'class="{cls}" data-k="{k}" data-base="{base}"'
    if style or "s" in s:
        out += f' data-style="{esc(style)}"'
        shown = s.get("s", style)
        if shown:
            out += f' style="{esc(shown)}"'
    if text is not None:
        out += f' data-text="{esc(text)}"'
        text = s.get("t", text)
    return out, text


def lever_states(bits: list[int], st: dict) -> dict:
    """Each lever's own on or off, as Machines' compute() sets it: lever i has key v<i>."""
    for i, b in enumerate(bits):
        st[f"v{i}"] = {"c": "on" if b else ""}
    return st


def el(tag: str, k: str | None, text: str, base: str = "") -> str:
    """An HTML element in a plate's readout whose text a state may change."""
    a, shown = stateful(k, base, text=text)
    return f"<{tag} {a}>{esc(shown)}</{tag}>"


def txt(x: float, y: float, text: str, base: str = "", k: str | None = None, anchor: str | None = None) -> str:
    """SVG text, centred on x unless anchor is "start" or "end" (a class, so the
    plate CSS, which centres all text, does not override it)."""
    a, shown = stateful(k, " ".join(c for c in (base, anchor) if c), text=text)
    return f'<text {a} x="{x:g}" y="{y:g}">{esc(shown)}</text>'


# --- parts --------------------------------------------------------------------

def grid(w: int, h: int) -> str:
    """The floor: faint tile lines, so a plate reads as a build seen from above."""
    lines = [f'<line class="tile" x1="{x}" y1="0" x2="{x}" y2="{h}"/>' for x in range(T, w, T)]
    lines += [f'<line class="tile" x1="0" y1="{y}" x2="{w}" y2="{y}"/>' for y in range(T, h, T)]
    return f'<rect class="floor" width="{w}" height="{h}"/>' + "".join(lines)


def dust(pts: list[tuple[float, float]], k: str | None = None, on: bool = False) -> str:
    """Redstone dust. Lit: solid, with a glow. Unlit: dotted. Two cues, so the
    state never rests on colour alone (lit and unlit differ by only 2.08:1).
    on draws it lit for good: a static plate has no states."""
    d = " ".join(f"{x:g},{y:g}" for x, y in pts)
    a, _ = stateful(k, "dust on" if on else "dust")
    return f'<g {a}><polyline class="halo" points="{d}"/><polyline class="core" points="{d}"/></g>'


def lamp(cx: float, cy: float, k: str | None = None, s: int = 32, on: bool = False, rays: bool = True,
         cls: str = "") -> str:
    """A lamp tile. Lit: warm glass, and rays outside the frame. Lamps packed
    closer than their rays reach (a byte's eight in a memory row) go without
    rays: lit #ffc933 against unlit #3d3631 is 7.71:1, a light-dark cue, and
    those plates print each byte's value beside its lamps. on: lit for good.
    cls "alarm": a lamp that lights red, for a refusal; yellow means a 1 or "on"."""
    x, y, r = cx - s / 2, cy - s / 2, s / 2 + 7
    beams = "".join(
        f'<line x1="{cx + dx * (s / 2 + 3):g}" y1="{cy + dy * (s / 2 + 3):g}" x2="{cx + dx * r:g}" y2="{cy + dy * r:g}"/>'
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1))) if rays else ""
    a, _ = stateful(k, " ".join(c for c in ("lamp", cls, "on" if on else "") if c))
    return (f'<g {a}>{f"""<g class="rays">{beams}</g>""" if rays else ""}'
            f'<rect class="glass" x="{x:g}" y="{y:g}" width="{s}" height="{s}"/>'
            f'<rect class="pane" x="{x + 5:g}" y="{y + 5:g}" width="{s - 10}" height="{s - 10}"/></g>')


def lever(cx: float, cy: float, k: str, label: str) -> str:
    """A lever on a stone base: a switch the reader flips. The handle swings on
    the page's spring; the knob lights when on. The hit area is a full 2 x 3.4
    tiles, so the target stays at least 44 px wide wherever the plate does."""
    a, _ = stateful(k, "lever")
    on = "on" in _S.get(k, {}).get("c", "")
    return (f'<g {a} role="switch" tabindex="0" aria-checked="{"true" if on else "false"}" aria-label="{esc(label)}">'
            f'<rect class="hit" x="{cx - T:g}" y="{cy - 2.2 * T:g}" width="{2 * T}" height="{3.4 * T:g}"/>'
            f'<rect class="base" x="{cx - 12:g}" y="{cy - 10:g}" width="24" height="22"/>'
            f'<g class="handle" style="transform-origin:{cx:g}px {cy + 1:g}px">'
            f'<line x1="{cx:g}" y1="{cy + 1:g}" x2="{cx:g}" y2="{cy - 22:g}"/>'
            f'<circle class="knob" cx="{cx:g}" cy="{cy - 22:g}" r="5.5"/></g>'
            f'<rect class="focus" x="{cx - 21:g}" y="{cy - 33:g}" width="42" height="50"/></g>')


def lever_icon(cx: float, cy: float, k: str | None = None) -> str:
    """A lever drawn, not worked: a plate that counts levers shows them without
    making them switches. Only a lever plate has switches, and the runtime
    computes a lever plate's function whenever one is flipped."""
    a, _ = stateful(k, "lever-icon")
    return (f'<g {a}><rect class="base" x="{cx - 12:g}" y="{cy - 10:g}" width="24" height="22"/>'
            f'<g class="handle" style="transform-origin:{cx:g}px {cy + 1:g}px">'
            f'<line x1="{cx:g}" y1="{cy + 1:g}" x2="{cx:g}" y2="{cy - 22:g}"/>'
            f'<circle class="knob" cx="{cx:g}" cy="{cy - 22:g}" r="5.5"/></g></g>')


CHEST_MIN_H = 52   # the value window is h - 26 high; 18 px value text needs 26 (r06's 48-high chests spilled)


def chest(x: float, y: float, k: str | None, value: str, name: str | None, w: float = 2 * T,
          h: float = CHEST_MIN_H) -> str:
    """A chest: lid band, latch, a value window, and its variable's name under it.
    name None draws no name: chests in a stack of frames sit under one column
    head, and a name under each would cross its frame's line. The value text's
    key is k + "-v". A chest under CHEST_MIN_H is refused: its value would spill
    out of the window at every width."""
    if h < CHEST_MIN_H:
        raise ValueError(f"chest {k or name}: h {h:g} leaves a value window {h - 26:g} high; "
                         f"18 px value text needs h >= {CHEST_MIN_H}")
    a, _ = stateful(k, "chest")
    return (f'<g {a}>'
            f'<rect class="body" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>'
            f'<rect class="lid" x="{x:g}" y="{y:g}" width="{w:g}" height="12"/>'
            f'<rect class="latch" x="{x + w / 2 - 4:g}" y="{y + 8:g}" width="8" height="9"/>'
            f'<rect class="win" x="{x + 6:g}" y="{y + 20:g}" width="{w - 12:g}" height="{h - 26:g}"/>'
            + txt(x + w / 2, y + h / 2 + 13, value, "val", f"{k}-v" if k else None)
            + (txt(x + w / 2, y + h + 17, name, "name") if name is not None else "") + "</g>")


def layout_probe(defn: str, tname: str, members: list[str]) -> str:
    """A whole program that prints a structure's layout as compiled: "size N",
    then "member offset size", one line per member. A compartment chest is
    drawn from these printed numbers and never from a sum of member sizes:
    the compiler decides where the padding goes (r12.size)."""
    lines = ["#include <stdio.h>", "#include <stddef.h>", "", defn, "", "int main(void)", "{",
             f'    printf("size %zu\\n", sizeof({tname}));']
    lines += [f'    printf("{m} %zu %zu\\n", offsetof({tname}, {m}), sizeof((({tname} *)0)->{m}));' for m in members]
    return "\n".join(lines + ["    return 0;", "}"])


def layout(out: str) -> dict:
    """layout_probe's output read back: {"size": n, "members": [(name, offset,
    size), ...]}, in the order the probe printed them."""
    lines = out.strip().split("\n")
    found = re.fullmatch(r"size (\d+)", lines[0])
    if not found:
        raise ValueError(f"not a layout probe's output: {out[:80]!r}")
    members = []
    for line in lines[1:]:
        name, off, size = line.rsplit(" ", 2)
        members.append((name, int(off), int(size)))
    return {"size": int(found.group(1)), "members": members}


NAME_W = 9        # one character of 15-unit name text, in SVG units (PLAN-c-drill-batches.md, layout rules)
NAME_GAP = 6      # two labels on one row need 5 units between them (the overlap check), plus one for rounding


def compartments(x: float, y: float, k: str | None, lay: dict, values: dict[str, str] | None = None,
                 bw: float = 12, h: float = CHEST_MIN_H, names: bool = True, cls: str = "") -> str:
    """A structure: one chest whose window is split into a compartment per
    member, each at its offset and as wide as its bytes, bw units a byte, both
    read from a recorded run (layout()). A byte no member holds is padding: an
    empty dashed slot with no window. A notch at the top and bottom edge marks
    each byte inside a compartment, so it never cuts the value.
    Compartment i (in offset order) has key k-c<i>, its value text k-c<i>-v;
    a state may mark one new or ghost. names: each member's name under its
    compartment, or over the chest when it would run into the name before it.
    cls "plan": a blueprint, drawn in outline, with no chest built yet.
    Members that overlap are a union, not a structure, and are refused."""
    if h < CHEST_MIN_H:
        raise ValueError(f"compartments {k}: h {h:g} is under {CHEST_MIN_H}")
    size, members = lay["size"], sorted(lay["members"], key=lambda m: m[1])
    held: set[int] = set()
    for name, off, n in members:
        mine = set(range(off, off + n))
        if mine & held or off + n > size:
            raise ValueError(f"compartments {k}: member {name} at {off}, {n} bytes, overlaps another or runs "
                             f"past size {size}: a union is one chest with several labels, not compartments")
        held |= mine
    w, x0, y0, y1 = size * bw + 12, x + 6, y + 20, y + h - 6
    a, _ = stateful(k, " ".join(c for c in ("chest", cls) if c))
    out = [f'<g {a}>',
           f'<rect class="body" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>',
           f'<rect class="lid" x="{x:g}" y="{y:g}" width="{w:g}" height="12"/>',
           f'<rect class="latch" x="{x + w / 2 - 4:g}" y="{y + 8:g}" width="8" height="9"/>']
    out += [f'<rect class="gap" x="{x0 + bw * b + 1:g}" y="{y0 + 1:g}" width="{bw - 2:g}" height="{y1 - y0 - 2:g}"/>'
            for b in range(size) if b not in held]
    below_end = above_end = float("-inf")
    labels = []
    for i, (name, off, n) in enumerate(members):
        ck = f"{k}-c{i}" if k else None
        left, cw = x0 + bw * off, bw * n
        notches = "".join(f'<line class="slot" x1="{left + bw * b:g}" y1="{t:g}" x2="{left + bw * b:g}" y2="{t + d:g}"/>'
                          for b in range(1, n) for t, d in ((y0, 5), (y1, -5)))
        ca, _ = stateful(ck, "comp")
        out.append(f'<g {ca}><rect class="win" x="{left:g}" y="{y0:g}" width="{cw:g}" height="{y1 - y0:g}"/>'
                   + notches + txt(left + cw / 2, y + h / 2 + 13, (values or {}).get(name, ""), "val",
                                   f"{ck}-v" if ck else None) + "</g>")
        if names:
            cx, half = left + cw / 2, NAME_W * len(name) / 2
            if cx - half >= below_end + NAME_GAP:
                labels.append(txt(cx, y + h + 17, name, "name"))
                below_end = cx + half
            elif cx - half >= above_end + NAME_GAP:
                labels.append(txt(cx, y - 8, name, "name"))
                above_end = cx + half
            else:
                raise ValueError(f"compartments {k}: no room for the name {name!r} under or over its "
                                 f"compartment; widen bw")
    return "".join(out) + "".join(labels) + "</g>"


def card(x: float, y: float, k: str | None, target: str, name: str, h: float = 2.75 * T) -> str:
    """A chest that holds a schedule card instead of an item: a pointer. The
    card names a stop; nothing checks that a chest still stands there. It is
    larger than a 2-tile chest: "go to" in 15-unit text is 45 units wide, and
    two lines of it must fit the card."""
    w = 2.5 * T
    a, _ = stateful(k, "chest card")
    return (f'<g {a}>'
            f'<rect class="body" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>'
            f'<rect class="lid" x="{x:g}" y="{y:g}" width="{w:g}" height="12"/>'
            f'<rect class="paper" x="{x + 5:g}" y="{y + 16:g}" width="{w - 10:g}" height="{h - 19:g}"/>'
            + txt(x + w / 2, y + 33, "go to", "val small")
            + txt(x + w / 2, y + h - 10, target, "val addr", f"{k}-v" if k else None)
            + txt(x + w / 2, y + h + 17, name, "name") + "</g>")


def spot(x: float, y: float, w: float, h: float, text: str = "", name: str = "") -> str:
    """A place where no chest stands: the floor past an array's end (r06), or
    stop 0, where NULL points (r08). A dashed outline the size of a chest, and
    no chest in it. text sits inside it; name under it, where a chest's name goes."""
    return (f'<g><rect class="spot" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>'
            + (txt(x + w / 2, y + h / 2 + 5, text, "entry") if text else "")
            + (txt(x + w / 2, y + h + 17, name, "name") if name else "") + "</g>")


def rail(x0: float, x1: float, y: float) -> str:
    ties = "".join(f'<line class="tie" x1="{x}" y1="{y - 9:g}" x2="{x}" y2="{y + 9:g}"/>'
                   for x in range(int(x0), int(x1) + 1, 12))
    return (f'<g class="rail">{ties}<line class="bar" x1="{x0:g}" y1="{y - 5:g}" x2="{x1:g}" y2="{y - 5:g}"/>'
            f'<line class="bar" x1="{x0:g}" y1="{y + 5:g}" x2="{x1:g}" y2="{y + 5:g}"/></g>')


def stop(x: float, y: float, number: str, k: str | None = None) -> str:
    """A numbered train stop: the post, and a sign with its stop number."""
    return (f'<g class="stop"><line x1="{x:g}" y1="{y:g}" x2="{x:g}" y2="{y - 30:g}"/>'
            f'<rect x="{x - 28:g}" y="{y - 50:g}" width="56" height="24"/>'
            + txt(x, y - 32, number, "", k) + "</g>")


def train(x: float, y: float, k: str, label: str) -> str:
    """The train that follows a schedule card. It moves only by the transform a
    state gives it, so reduced motion makes the move instant."""
    a, _ = stateful(k, "train", style="transform:translate(0px,0px)")
    return (f'<g {a}><rect x="{x - 26:g}" y="{y - 11:g}" width="52" height="22"/>'
            + txt(x, y + 5, label) + "</g>")


def inserter(cx: float, cy: float, k: str, label: str | None = None, extra: str = "") -> str:
    """An inserter: a stone base with an arm reaching down to the chest under
    it, the part that moves one item (=). It moves only by the transform a
    state gives it, as the train does, so reduced motion makes the move
    instant. label, above the base, names the index it follows; extra is
    drawn inside it and moves with it, such as a belt to the next chest."""
    a, _ = stateful(k, "ins", style="transform:translate(0px,0px)")
    return (f'<g {a}>{extra}<rect class="arm" x="{cx - 3:g}" y="{cy:g}" width="6" height="24"/>'
            f'<rect class="hand" x="{cx - 10:g}" y="{cy + 22:g}" width="20" height="6"/>'
            f'<rect class="base" x="{cx - 14:g}" y="{cy - 14:g}" width="28" height="28"/>'
            + (txt(cx, cy - 22, label) if label is not None else "") + "</g>")


def belt(x0: float, x1: float, y: float) -> str:
    """A belt: data on its way from x0 to x1 (either way round). The chevrons
    point the way it runs, so direction never rests on colour."""
    lo, hi, d = min(x0, x1), max(x0, x1), 1 if x1 >= x0 else -1
    chev = "".join(f'<polyline points="{c - 3 * d:g},{y - 4:g} {c + 2 * d:g},{y:g} {c - 3 * d:g},{y + 4:g}"/>'
                   for c in range(int(lo) + 8, int(hi) - 4, 12))
    return f'<g class="belt"><rect x="{lo:g}" y="{y - 7:g}" width="{hi - lo:g}" height="14"/>{chev}</g>'


def vbelt(x: float, y0: float, y1: float) -> str:
    """A belt running down the plate, from y0 to y1: belt() turned upright (r11, r12)."""
    lo, hi, d = min(y0, y1), max(y0, y1), 1 if y1 >= y0 else -1
    chev = "".join(f'<polyline points="{x - 4:g},{c - 3 * d:g} {x:g},{c + 2 * d:g} {x + 4:g},{c - 3 * d:g}"/>'
                   for c in range(int(lo) + 8, int(hi) - 4, 12))
    return f'<g class="belt"><rect x="{x - 7:g}" y="{lo:g}" width="14" height="{hi - lo:g}"/>{chev}</g>'


def sign(x: float, y: float, w: float, h: float, k: str | None, text: str, label: str = "") -> str:
    """A display sign: what printf writes, shown in its slot. label is the
    format the sign is set to, at its left."""
    a, _ = stateful(k and k + "-s", "sign")
    out = f'<g {a}><rect class="board" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>'
    if label:
        out += txt(x + 12, y + h / 2 + 5, label, "fmt", anchor="start")
    return out + txt(x + w - 14 if label else x + w / 2, y + h / 2 + 8, text, "shown", k, "end" if label else None) + "</g>"


def unit(x: float, y: float, w: float, h: float, k: str | None, label: str, funnel: bool = False,
         cls: str = "") -> str:
    """A machine that works on what passes through it: gcc's bots, a type's
    filter, a built program. A funnel narrows at the bottom. The label's key is
    k + "-t". A state may mark it on (working now), halt (refused) or ghost
    (not there yet). cls "big" sets the label as a large symbol: an operator."""
    a, _ = stateful(k, " ".join(c for c in ("unit", cls) if c))
    shape = (f'<polygon points="{x:g},{y:g} {x + w:g},{y:g} {x + w - 14:g},{y + h:g} {x + 14:g},{y + h:g}"/>' if funnel
             else f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>')
    return f'<g {a}>{shape}' + txt(x + w / 2, y + h / 2 + (10 if cls == "big" else 5), label, "",
                                   f"{k}-t" if k else None) + "</g>"


def cell(x: float, y: float, w: float, h: float, k: str | None, text: str = "") -> str:
    """One character's place: a printf slot, a key typed on the keyboard belt.
    The text's key is k + "-t". A state may mark it pad (a space, drawn as a
    dot), ghost (unused) or gone (taken by a read)."""
    a, _ = stateful(k, "cell")
    return (f'<g {a}><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>'
            + txt(x + w / 2, y + h / 2 + 8, text, "", f"{k}-t" if k else None) + "</g>")


def doc(x: float, y: float, w: float, h: float, k: str | None, name: str, rules: int = 4, bad: int | None = None) -> str:
    """A source file: a sheet of ruled lines, its file name under it. A state
    may mark it typo, which reddens rule bad."""
    a, _ = stateful(k, "doc")
    gap = (h - 20) / max(rules - 1, 1)
    lines = "".join(f'<line class="{"bad" if i == bad else "rule"}" x1="{x + 10:g}" y1="{y + 10 + i * gap:g}" '
                    f'x2="{x + w - (10 if i % 2 == 0 else 24):g}" y2="{y + 10 + i * gap:g}"/>' for i in range(rules))
    return (f'<g {a}><rect class="sheet" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>{lines}</g>'
            + txt(x + w / 2, y + h + 17, name, "name"))


def torch(cx: float, cy: float, k: str | None = None) -> str:
    """A redstone torch: a stick and its head. Fed power it goes dark, unfed it
    lights: an inverter, standing where C says else or !. on: the head lit."""
    a, _ = stateful(k, "torch")
    return (f'<g {a}><rect class="stick" x="{cx - 3:g}" y="{cy - 2:g}" width="6" height="20"/>'
            f'<rect class="head" x="{cx - 8:g}" y="{cy - 18:g}" width="16" height="16"/></g>')


def group(k: str, inner: str) -> str:
    """Parts a state can dim together: one machine of two on a plate."""
    a, _ = stateful(k, "grp")
    return f"<g {a}>{inner}</g>"


def block(x: float, y: float, w: float, h: float) -> str:
    """A stone block across a line: the signal stops here (break)."""
    return (f'<g class="block"><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>'
            f'<line x1="{x:g}" y1="{y:g}" x2="{x + w:g}" y2="{y + h:g}"/>'
            f'<line x1="{x + w:g}" y1="{y:g}" x2="{x:g}" y2="{y + h:g}"/></g>')


def frame(x: float, y: float, w: float, h: float, name: str = "") -> str:
    """A labelled outline around a group of parts; labels inside it may sit on
    it, labels may not cross it (the overlap check)."""
    out = f'<rect class="box frame" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>'
    return out + (txt(x + w / 2, y + 20, name, "boxname") if name else "")


def field(x: float, y: float, w: float, h: float, name: str = "heap: the open field") -> str:
    """The open field: the heap, where bots build chests on request (malloc)
    and take them down again (free). A frame with a dotted edge, since nothing
    fences it, on its own pale ground, so it reads apart from the machines'
    frames (the stack) beside it. Labels inside it may sit on it, as in a frame."""
    out = f'<rect class="box frame field" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>'
    return out + (txt(x + w / 2, y + 20, name, "boxname") if name else "")


NL = "\u23ce"     # a new line as a file or a belt holds it: the same mark the keyboard belt shows
ROW = 22          # one row of 15-unit text in a window; rows sit 22 apart (the layout rules)


def file_rows(text: str) -> list[str]:
    """A file's text as storage shows it: one row per line, each line's new
    line drawn as the mark it is, so a missing last new line shows too."""
    return [l + NL for l in text.split("\n")[:-1]] + ([text.rsplit("\n", 1)[-1]] if not text.endswith("\n") else [])


def storage_fit(w: float, rows: int, lines: list[str], what: str) -> list[str]:
    """lines, refused when a row would run past a storage window w wide or
    there are more lines than rows: storage() checks its own lines with it,
    and a plate checks every state's lines before a state shows them."""
    for i, l in enumerate(lines):
        if NAME_W * len(l) > w - 24:
            raise ValueError(f"storage {what}: row {i} {l!r} is {NAME_W * len(l)} units, the window {w - 24:g}")
    if len(lines) > rows:
        raise ValueError(f"storage {what}: {len(lines)} lines in a window of {rows} rows")
    return lines


def storage(x: float, y: float, w: float, k: str | None, name: str, rows: int, lines: list[str] = ()) -> str:
    """A file: storage at the end of a belt, which keeps what the program wrote
    after it ends. A dark band with the file's name, then a window with the
    file's text, one row per line (file_rows()). Row i's text has key k-l<i>,
    the name k-n. A state may mark it new (written by the last step) or ghost
    (no such file: fopen gave NULL). The window holds rows rows, so the height
    is 44 + 22 a row; a row past the window's width is refused (storage_fit())."""
    h = 44 + ROW * rows
    storage_fit(w, rows, list(lines), k or name)
    if NAME_W * len(name) > w - 16:
        raise ValueError(f"storage {k or name}: the name {name!r} does not fit its band")
    a, _ = stateful(k, "store")
    out = [f'<g {a}><rect class="body" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>',
           f'<rect class="band" x="{x:g}" y="{y:g}" width="{w:g}" height="28"/>',
           txt(x + w / 2, y + 19, name, "fname", f"{k}-n" if k else None),
           f'<rect class="win" x="{x + 6:g}" y="{y + 34:g}" width="{w - 12:g}" height="{ROW * rows + 4:g}"/>']
    out += [txt(x + 12, y + 34 + ROW * i + 17, lines[i] if i < len(lines) else "", "line",
                f"{k}-l{i}" if k else None, "start") for i in range(rows)]
    return "".join(out) + "</g>"


def svg(w: int, h: int, label: str, body: str) -> str:
    # No xmlns: inline SVG does not need it, and the verifier fails a page holding "http://".
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{grid(w, h)}{body}</svg>'


def listing(lines: list[str], prefix: str = "L", vary: frozenset[int] = frozenset()) -> str:
    """A code listing whose lines a frame can highlight: line n has key L<n>.
    A state may also change the text of the lines in vary: one listing for
    two versions of a program."""
    spans = "".join(stateful_span(f"{prefix}{i}", s, i in vary) for i, s in enumerate(lines, 1))
    return f'<pre class="code trace"><code>{spans}</code></pre>'


def stateful_span(k: str, text: str, vary: bool = False) -> str:
    a, shown = stateful(k, "ln", text=text if vary else None)
    return f"<span {a}>{esc(shown if vary else text)}</span>"


def out_box(k: str = "out", text: str = "") -> str:
    """The plate's output belt: what the program has printed so far."""
    a, shown = stateful(k, "", text=text)
    return f'<pre class="out live"><code {a}>{esc(shown)}</code></pre>'


def note(k: str = "note", text: str = "") -> str:
    a, shown = stateful(k, "note", text=text)
    return f'<p {a}>{esc(shown)}</p>'


# --- frames from a gdb recording -----------------------------------------------

ELEMENT = re.compile(r"(\w+)\[(\d+)\]$")


def local(loc: dict, name: str) -> dict | None:
    """gdb's record of a variable, or {"v": ...} for one element when name reads
    "a[2]": an array's chests are its elements. None when it does not exist yet."""
    found = ELEMENT.match(name)
    if not found:
        return loc.get(name)
    arr, i = loc.get(found.group(1)), int(found.group(2))
    return {"v": arr["v"][i]} if arr and i < len(arr["v"]) else None


def lookup(step: dict, name: str) -> dict | None:
    """local() in one step's stack: "x" in the innermost frame, "main:x" in the
    innermost frame of main, so a caller's chests stay on the plate while its
    callee runs. None when that frame or variable does not exist: a callee's
    chests are torn down at return. "fact#k:n" reads the k-th call of fact
    counted from the outermost, k = 0 being the first: a stack of frames keeps
    each call's chests in one place while deeper calls are built over it."""
    fn, _, var = name.rpartition(":")
    if "#" in fn:
        fn, _, k = fn.partition("#")
        mine = [f for f in reversed(step["stack"]) if f["fn"] == fn]
        return local(mine[int(k)]["locals"], var) if int(k) < len(mine) else None
    for f in step["stack"]:
        if not fn or f["fn"] == fn:
            return local(f["locals"], var)
    return None


def held(step: dict, name: str) -> list | None:
    """The heap block a pointer names, as gdb read it through the pointer: its
    elements from the pointer on, "?" for a byte the program never set. None
    when the pointer does not exist, names no live block, or the block was
    freed: the recorder never reads a freed block (gen_steps.trace_full)."""
    rec = lookup(step, name)
    return rec.get("block") if rec else None


def calls(step: dict, fn: str) -> int:
    """How many calls of fn are on one step's stack: a recursion's height."""
    return sum(1 for f in step["stack"] if f["fn"] == fn)


def chest_frames(steps: list, chests: list[tuple[str, str]], extra: Callable[[int | None, dict, dict], dict],
                 value: Callable[[str, dict], str] | None = None) -> dict:
    """A gdb recording as frames over chests. Each chest shows its variable's
    value, or one element's for a chest named "a[2]", or a caller's for a
    chest named "main:x" (lookup()); ghost before the variable exists and new (a blue outline) where the
    last line changed it; the line about to run is highlighted. extra(ran,
    before, after) adds the rest of a state, such as its note: ran is the line
    that just ran, None at the start, and before and after map each chest's
    name to its value around that line. value(name, local) gives the text a
    chest shows for gdb's record of its variable; by default gdb's own value."""
    states, prev, ran = {}, {}, None
    for i, step in enumerate(steps):
        found = {name: rec for name, _ in chests if (rec := lookup(step, name)) is not None}
        shown = {name: value(name, rec) if value else rec["v"] for name, rec in found.items()}
        st: dict = {"out": {"t": step["out"]}}
        for name, key in chests:
            if name not in shown:
                st[key] = {"c": "ghost"}
            else:
                st[f"{key}-v"] = {"t": shown[name]}
                if prev.get(name) != shown[name]:
                    st[key] = {"c": "new"}
        if step["line"] is not None:
            st[f"L{step['line']}"] = {"c": "now"}
        st.update(extra(ran, prev, shown))
        states[str(i)], prev, ran = st, shown, step["line"]
    return {"order": list(states), "start": "0", "states": states}


def run_frames(steps: list, chests: list[tuple[str, str]], stations: dict[int, str],
               wires: dict[tuple[int | None, int | None], str],
               say: Callable[[int | None, int | None, dict, dict], dict]) -> dict:
    """chest_frames with the machine lit along the run: the part whose line runs
    next is on, as the listing highlights that line, and the wire from the line
    that just ran to it is lit. stations maps a line to its part's key, several
    lines to one part where they are one machine; wires maps (line that ran,
    line next) to a wire's key. say(ran, now, before, after) adds the rest of
    a state, such as its note: before and after map every local, chest or not,
    to its value around the line that ran, which is None at the start."""
    spec = chest_frames(steps, chests, lambda *_: {})
    ran, before = None, {}
    for i, step in enumerate(steps):
        loc = step["stack"][0]["locals"] if step["stack"] else {}
        after = {name: v["v"] for name, v in loc.items()}
        st, now = spec["states"][str(i)], step["line"]
        if now in stations:
            st[stations[now]] = {"c": "on"}
        if (ran, now) in wires:
            st[wires[(ran, now)]] = {"c": "on"}
        st.update(say(ran, now, before, after))
        ran, before = now, after
    return spec


def first_warning(warn: str) -> tuple[str, str]:
    """gcc's first warning under -Wall, with plain quotes, as (message, flag):
    a plate sets the flag in a span of its own, which never breaks."""
    found = re.search(r"warning: (.+) (\[-W[\w=-]+\])$", warn or "", re.M)
    if not found:
        raise ValueError(f"gcc gave no warning with a flag: {warn!r}")
    return found.group(1).replace("‘", "'").replace("’", "'"), found.group(2)


def first_error(report: str) -> tuple[str, str, str]:
    """gcc's first error: its line, its column and its message."""
    m = re.search(r"p\.c:(\d+):(\d+): error: (.*)", report)
    if not m:
        raise ValueError(f"no error line in {report[:200]!r}")
    return m.group(1), m.group(2), m.group(3).strip()


# --- a whole plate ------------------------------------------------------------

def render(p: Plate, runs: list) -> str:
    """A plate as a <figure>, drawn in its first state. The figure holds every
    state as JSON, so the runtime replays recorded runs and never computes a C
    result, except a lever plate's function, which the verifier checks against
    C on every input."""
    global _S
    if p.kind not in KINDS:
        raise ValueError(f"{p.pid}: kind {p.kind!r} is not one of {KINDS}")
    spec = p.states(runs) if p.states else None
    if p.kind in ("pick", "frames") and not spec:
        raise ValueError(f"{p.pid}: a {p.kind} plate needs states")
    if p.kind == "levers" and not p.fn:
        raise ValueError(f"{p.pid}: a lever plate needs fn")
    _S = spec["states"][spec["start"]] if spec else {}
    try:
        body = p.draw(runs)
        read = p.readout(runs) if p.readout else ""
        controls = ""
        if p.kind == "pick":
            labels = spec.get("labels", {})
            controls = "".join(
                f'<button class="btn small ghost" type="button" data-act="pick" data-v="{esc(key)}" '
                f'aria-pressed="{"true" if key == spec["start"] else "false"}">{esc(labels.get(key, key))}</button>'
                for key in spec["order"])
        elif p.kind == "frames":
            i, n = spec["order"].index(spec["start"]), len(spec["order"]) - 1
            controls = (f'<button class="btn small ghost" type="button" data-act="back"{" disabled" if i <= 0 else ""}>Back</button>'
                        f'<button class="btn small" type="button" data-act="step"{" disabled" if i >= n else ""}>Step</button>'
                        '<button class="btn small ghost" type="button" data-act="reset">Reset</button>'
                        f'<span class="pos">Step {i} of {n}</span>')
        elif p.kind == "levers":
            if p.extra.get("count"):
                # A counter: Machines.fn gives the next and the previous lever settings,
                # and the verifier checks both numbers against C on every input.
                controls += ('<button class="btn small ghost" type="button" data-act="dec">\u22121</button>'
                             '<button class="btn small ghost" type="button" data-act="inc">+1</button>')
            if body.count('role="switch"') >= 4:
                controls += ('<button class="btn small ghost" type="button" data-act="clear">All off</button>'
                             '<button class="btn small ghost" type="button" data-act="fill">All on</button>')
    finally:
        _S = {}
    data = ""
    if spec and p.kind in ("pick", "frames"):
        # "</" escaped as the page's own JSON is: a recorded output holding "</script>" cannot end the tag.
        blob = json.dumps(spec, separators=(",", ":")).replace("</", "<\\/")
        data = f'<script type="application/json" class="states">{blob}</script>'
    fn = f' data-fn="{esc(p.fn)}"' if p.fn else ""
    return (f'<figure class="plate" data-plate="{p.pid}" data-kind="{p.kind}"{fn}>'
            f'<figcaption><b>{esc(p.title)}</b> {p.caption}</figcaption>{body}'
            f'{f"""<div class="ctl">{controls}</div>""" if controls else ""}'
            f'{f"""<div class="readout" aria-live="polite">{read}</div>""" if read else ""}'
            f'<p class="breaks"><b>Where the machine stops matching C.</b> {p.breaks}</p>{data}</figure>')
