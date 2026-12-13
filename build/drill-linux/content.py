"""
CONTENT · LINUX DRILL
The loader. Each round lives in rounds/rNN.py, written by one lane, so two
lanes never edit the same file (PLAN-linux-drill.md A9).

  · ROUNDS     every round from r01 on, in order, up to the first missing file
  · HELD       round files after that gap: written, but not on the page yet
  · FIXTURES   each round's fixtures, {rid: {name: shell text}}: run as root
               in the box before an item, to build its files and users. Kept
               per round, so two lanes can both name one "base"

What the content means: each round's answers are claims. build/drill_linux.py
runs every one in the sandbox, twice; an answer that has not passed it is not
shipped as true.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

DIR = Path(__file__).resolve().parent / "rounds"


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(f"linux_round_{path.stem}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load(rid: str):
    """One round's module, for checking a round alone (--round=rNN)."""
    return _load(DIR / f"{rid}.py")


ROUNDS: list[dict] = []
FIXTURES: dict[str, dict[str, str]] = {}
_n = 1
while (DIR / f"r{_n:02d}.py").exists():
    _m = _load(DIR / f"r{_n:02d}.py")
    ROUNDS.append(_m.ROUND)
    FIXTURES[_m.ROUND["id"]] = dict(getattr(_m, "FIXTURES", {}))
    _n += 1
HELD: list[str] = sorted(p.stem for p in DIR.glob("r[0-9][0-9].py") if int(p.stem[1:]) > _n)
