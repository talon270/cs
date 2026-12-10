"""
GENERATE · FONT SUBSETS
Cuts the ten faces the drill pages render in down to the characters the pages
hold, and writes them to build/drill/fonts/ as WOFF files, which the build
embeds as data: URIs. Before this, the page showed its designed type only on a
machine with Inter, JetBrains Mono and Noto Sans installed; on a phone all
three fell back to system faces (PLAN-c-drill-machines.md, A8).

  · faces     the ones Chrome rendered c-drill.html in, by CDP
              getPlatformFontsForNode over every view on 2026-12-09. The
              JetBrains Mono files are the Nerd Font build, the only one
              installed here; its letters are JetBrains Mono's own
  · chars     printable ASCII, every character in each drill page the build
              can make now (or, for a course that does not build yet, its
              last written page), and the two triangles Chrome draws a
              <details> marker with
  · kept      kern, and tnum for the tabular digits the counters and plates
              ask for. Not liga or calt: code shows != and <= as typed
  · covered   drill/fonts/covered.txt, every character some subset draws.
              The build refuses a page that holds a character outside it

The output means: these subsets draw every character either page holds today.
A lesson that adds a new character needs this script run again.

    python3 build/gen_fonts.py
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_drill as B  # noqa: E402

# Where each face is cut from on this machine, and the PostScript name the file
# must carry, so a renamed or replaced file cannot slip in a different face.
SOURCES = {
    ("Inter", 400): ("~/.local/share/fonts/frame/Inter-Regular.otf", "Inter-Regular"),
    ("Inter", 500): ("~/.local/share/fonts/frame/Inter-Medium.otf", "Inter-Medium"),
    ("Inter", 600): ("~/.local/share/fonts/frame/Inter-SemiBold.otf", "Inter-SemiBold"),
    ("Inter", 700): ("~/.local/share/fonts/frame/Inter-Bold.otf", "Inter-Bold"),
    ("JetBrains Mono", 400): ("/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf", "JetBrainsMonoNF-Regular"),
    ("JetBrains Mono", 500): ("/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Medium.ttf", "JetBrainsMonoNF-Medium"),
    ("JetBrains Mono", 600): ("/usr/share/fonts/TTF/JetBrainsMonoNerdFont-SemiBold.ttf", "JetBrainsMonoNF-SemiBold"),
    ("JetBrains Mono", 700): ("/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf", "JetBrainsMonoNF-Bold"),
    ("JetBrains Mono", 800): ("/usr/share/fonts/TTF/JetBrainsMonoNerdFont-ExtraBold.ttf", "JetBrainsMonoNF-ExtraBold"),
    ("Noto Sans", 900): ("/usr/share/fonts/noto/NotoSans-Black.ttf", "NotoSans-Black"),
}

# Chrome draws a <details> marker as text: disclosure-closed and disclosure-open.
MARKERS = "▸▾"


def page_chars() -> tuple[set[str], list[str]]:
    chars = {chr(c) for c in range(0x20, 0x7F)} | set(MARKERS)
    notes = []
    for course, cfg in B.COURSES.items():
        try:
            chars |= set(B.page_html(course, embed_fonts=False)[0])
            notes.append(f"{course}: built")
        except B.BuildError as e:
            if cfg["out"].exists():
                chars |= set(cfg["out"].read_text(encoding="utf-8"))
                notes.append(f"{course}: does not build ({e}); took {cfg['out'].name} as last written")
            else:
                notes.append(f"{course}: does not build and has no page; skipped")
    return chars - set("\n\r\t"), notes


def main() -> int:
    if set(SOURCES) != set(B.FONT_FACES):
        print(f"SOURCES and build_drill.FONT_FACES name different faces: {sorted(set(SOURCES) ^ set(B.FONT_FACES))}")
        return 1
    chars, notes = page_chars()
    B.FONT_DIR.mkdir(exist_ok=True)
    covered: set[str] = set()
    total = 0
    with tempfile.TemporaryDirectory() as tmp:
        text = Path(tmp) / "chars.txt"
        text.write_text("".join(sorted(chars)), encoding="utf-8")
        for family, weight in B.FONT_FACES:
            src, ps = SOURCES[(family, weight)]
            src = Path(src).expanduser()
            if not src.exists():
                print(f"missing {src}: install the font or edit SOURCES")
                return 1
            found = TTFont(src)["name"].getDebugName(6)
            if found != ps:
                print(f"{src} is {found}, not {ps}")
                return 1
            out = B.font_file(family, weight)
            r = subprocess.run(["pyftsubset", str(src), "--flavor=woff", "--layout-features=kern,tnum",
                                "--name-IDs=0,1,2,3,4,5,6,13,14", f"--text-file={text}", f"--output-file={out}"],
                               capture_output=True, text=True)
            if r.returncode:
                print(f"pyftsubset failed on {src}: {r.stderr.strip()[-300:]}")
                return 1
            covered |= {chr(c) for c in TTFont(out).getBestCmap()}
            total += out.stat().st_size
            print(f"  {out.name:26s} {out.stat().st_size:7,d} bytes")
    (B.FONT_DIR / "covered.txt").write_text("".join(sorted(covered & chars)) + "\n", encoding="utf-8")
    gaps = sorted(c for c in chars if c not in covered and c.isprintable() and c != " ")
    for n in notes:
        print("  " + n)
    print(f"fonts: {len(B.FONT_FACES)} faces, {total:,d} bytes of WOFF, {len(chars)} characters asked, "
          f"{len(gaps)} no face draws{': ' + ' '.join(f'U+{ord(c):04X}' for c in gaps) if gaps else ''}")
    return 1 if gaps else 0


if __name__ == "__main__":
    raise SystemExit(main())
