"""
CONTENT · DS DRILL
Every question the DS drill asks, round by round, in CSD102's lecture order.
CSD102 / CSD1002 / CSD2001, Data Structures, in C (PLAN-ds-drill.md).

  · ROUNDS   fifteen rounds: id, title, src, mins, items. r13-r15 (AVL trees, heaps
             and heap sort, dynamic programming) come from the course outline, not a
             lecture: no lecture on disk teaches them (PLAN-ds-drill.md A1), so their
             src says so
  · items    one dict per card, in the schema of build/drill/content.py, plus the
             three kinds PLAN-ds-drill.md B1 adds: `multi`, `fixline`, and an
             `out` whose answer is COMPILE ERROR or RUNTIME ERROR

Round ids are rNN here too: build_drill.py derives them from position, and this
page has its own storage key, so r05 in this drill never meets r05 in the C drill.
An item id is rNN.slug and is never renamed after it ships.

What this file means: every answer is a claim that build/drill_ds.py proves by
running it under gcc and clang. Every item is written fresh, on the idea and the
shape of the course's material, never copied from it (PLAN-ds-drill.md A3).

One file per round, rounds/rNN.py, holds that round's `ITEMS` list. Parallel
sessions each write their own round and never touch this file (PLAN-ds-drill.md
Batches); a round with no file has no items.

Status 2026-12-14: r01-r15 written. A round with no rounds/rNN.py is left out of
the page until its file lands.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

_ROUNDS_DIR = Path(__file__).resolve().parent / "rounds"


def _items(rid: str) -> list[dict]:
    path = _ROUNDS_DIR / f"{rid}.py"
    if not path.exists():
        return []
    spec = importlib.util.spec_from_file_location(f"ds_{rid}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.ITEMS


ROUNDS = [
    dict(id="r01", title="Time complexity", src="CSD102 Lec 4", mins="30 + 10", items=None),
    dict(id="r02", title="Singly linked lists: the node and the walk", src="CSD102 Lec 5", mins="30 + 10", items=None),
    dict(id="r03", title="Singly linked list operations", src="CSD102 Lec 6", mins="30 + 10", items=None),
    dict(id="r04", title="Circular and doubly linked lists", src="CSD102 Lec 7", mins="34 + 12", items=None),
    dict(id="r05", title="Stacks and queues", src="CSD102 Lec 8", mins="30 + 10", items=None),
    dict(id="r06", title="Trees and binary trees", src="CSD102 Lec 9-10", mins="45 + 15", items=None),
    dict(id="r07", title="Binary search trees", src="CSD102 Lec 11", mins="30 + 10", items=None),
    dict(id="r08", title="Graphs: representation, BFS and DFS", src="CSD102 Lec 12", mins="30 + 10", items=None),
    dict(id="r09", title="Greedy graph algorithms: Kruskal, Prim, Dijkstra", src="CSD102 Lec 13", mins="41 + 13", items=None),
    dict(id="r10", title="Sorting basics: bubble, selection, insertion", src="CSD102 Lec 14", mins="30 + 10", items=None),
    dict(id="r11", title="Merge sort and quick sort", src="CSD102 Lec 15", mins="30 + 10", items=None),
    dict(id="r12", title="Hashing", src="CSD102 Lec 17", mins="30 + 10", items=None),
    # Appended, not placed in outline order: a round id comes from its position and is never
    # renamed, so AVL (outline week 8) cannot sit after r07 without renumbering r08-r12.
    dict(id="r13", title="AVL trees", src="CSD102 outline, week 8 (no lecture on disk)", mins="30 + 10", items=None),
    dict(id="r14", title="Heaps, heap sort and priority queues", src="CSD102 outline, week 13 (no lecture on disk)", mins="30 + 10", items=None),
    dict(id="r15", title="Dynamic programming", src="CSD102 outline, design strategies (no lecture on disk)", mins="35 + 10", items=None),
]

# A round ships once its file exists. The build checks each id against its position,
# so a missing round in the middle still stops the build; only the unwritten tail drops.
ROUNDS = [r for r in ROUNDS if (_ROUNDS_DIR / f"{r['id']}.py").exists()]
for _r in ROUNDS:
    _r["items"] = _items(_r["id"])
