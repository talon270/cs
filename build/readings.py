"""
READINGS · DRILLS
Which code lines in a lesson need a reading, and where the readings live
(PLAN-teach-everything.md, A1, D2, D3). Shared by build_drill.py, which shows
the readings under each code cell, and check_teach.py, which refuses a ready
round with a line that has none.

  · cell_lines   per code cell, the lines that need a reading: not blank, not a
                 lone brace, and not already read earlier in the same lesson
  · load         a round's LINES dict from <course dir>/lines/rNN.py, or None
  · ready_ids    the rounds that have a lines file; a round is ready once its
                 file exists, as content.py treats a round's file

A reading is keyed by the stripped line, so one reading serves every copy of
that line in a lesson. What this file means: a line listed by cell_lines and
missing from LINES is a line the lesson shows and never explains.
"""

from __future__ import annotations

import html
import importlib.util
import re
from pathlib import Path

CELL = re.compile(r'<pre class="code"><code>(.*?)</code></pre>', re.S)

# Blank lines and lone braces say nothing a reader must be told. Everything else,
# #include and int main(void) { included, is read the first time (D3): a reader who
# opens the DS drill first has never been told what they are.
TRIVIAL = re.compile(r"^\s*(?:\{|\}|\};)?\s*$")


def cell_text(raw: str) -> str:
    """A code cell's HTML as the plain code it shows."""
    return html.unescape(re.sub(r"<[^>]+>", "", raw))


def cell_lines(notes: str) -> list[list[str]]:
    """For each code cell in order, the stripped lines that need a reading.
    A line read in an earlier cell of the same lesson is left out (D2)."""
    seen: set[str] = set()
    out: list[list[str]] = []
    for m in CELL.finditer(notes):
        lines = []
        for line in cell_text(m.group(1)).split("\n"):
            key = line.strip()
            if TRIVIAL.match(line) or key in seen:
                continue
            seen.add(key)
            lines.append(key)
        out.append(lines)
    return out


def load(course_dir: Path, rid: str) -> dict[str, str] | None:
    """The round's LINES, or None when it has no lines file yet."""
    path = course_dir / "lines" / f"{rid}.py"
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location(f"lines_{course_dir.name}_{rid}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.LINES


def ready_ids(course_dir: Path) -> list[str]:
    """Round ids that have a lines file, in order."""
    d = course_dir / "lines"
    return sorted(p.stem for p in d.glob("r[0-9][0-9].py")) if d.exists() else []


if __name__ == "__main__":
    notes = ('<pre class="code"><code>int a = 1;\n{\n}\n\nprintf("%d\\n", a);</code></pre>'
             '<pre class="code"><code>int a = 1;\nreturn 0;</code></pre>')
    got = cell_lines(notes)
    assert got == [["int a = 1;", 'printf("%d\\n", a);'], ["return 0;"]], got
    assert cell_lines('<pre class="code"><code>x &lt; 3;</code></pre>') == [["x < 3;"]]
    print("readings: self-check passed")
