# C drill dark mode (Monolith) — plan

Written 2026-12-11, against `c-drill.html` as committed in `b37c748` (2,367,182
bytes, 125 plates) and `build/drill/shell.html` at the same commit.

Method: the drill was loaded in Playwright with four dark token sets injected,
and its Learn page, `r08.swap` and `r13.where` were shot at 1440 px (proposal
page: claude.ai/artifact/J2Y9tMUGjmkkBwTzzb7trc; script and shots in the
session scratchpad, `dark/`). The page printed no errors. Every contrast pair
below was computed with the WCAG 2 formula from the tokens shown. The shell's
token rules, the nav markup, the storage code and `verify_drill.py` § 9 were
read line by line.

**Status, 2026-12-11: B1 to B5 built and verified, not committed.** The plan
below is as approved; "What shipped" at the end lists where the build departed
from it.

> For agentic workers: use superpowers:executing-plans. Steps use `- [ ]`.
> Do not commit or push — each needs the user's yes in that session.

**Goal:** a Light / Dark / System setting in the C drill, with dark drawn in
Monolith, and every plate as readable at night as it is today.

**Architecture:** the dark tokens live in one file, `drill/palette-c-dark.css`.
The build writes that block twice into the C page: under
`:root[data-theme="dark"]`, and under `prefers-color-scheme: dark` for
`:root:not([data-theme="light"])`. So System needs no script. A short script in
`<head>` sets `data-theme` from the saved choice before the body paints. The
Java drill has no dark palette, so its build writes neither the block nor the
switch, and its page comes out byte-identical.

**Tech stack:** the existing build (`build_drill.py`), vanilla JS in
`shell.html`, Playwright in `verify_drill.py`. Nothing new to install.

**Spec:** the user's pick on 2026-12-11 (Monolith, from the proposal page
above) and `md/memory.md § Visual taste`.

## Global constraints

- Light mode does not change by one pixel. Light is Butter and cobalt as built.
- Every Monolith value is verbatim from `life/Themes/monolith.txt`, except the
  ones this file marks as derived, each with its reason.
- Every HTML file still opens from `file://` with 0 network requests.
- `localStorage` key and `SCHEMA_VERSION` stay as they are (A4).
- No `alert()`, `confirm()`, `@keyframes` or `http`. 44 px targets.
- Back up `c-drill.html` and `java-drill.html` before each rebuild.
  Work in a scratch copy of `build/`; the project changes only at ship.
- Never rebuild in `CS/` while another window edits `shell.html`.

---

## The tokens

| Role | Token | Monolith | From |
|---|---|---|---|
| page | `--bg` | `#000000` | `background` |
| panel | `--surface` | `#0e1218` | `surfaceVariant` |
| code cell, input | `--surface-2` | `#151a22` | derived: one step above the panel, so cells read as cells |
| text, frames | `--ink`, `--line` | `#eceff1` | `onBackground` |
| labels | `--muted` | `#9098a8` | `onSurfaceVariant` |
| action, hard shadow | `--accent`, `--shadow` | `#9fa8da` | `primary` |
| text on the action | `--accent-ink` | `#000000` | derived: the theme's `#ECEFF1` reads 2.0:1 on periwinkle |
| warning ground, trace line | `--accent-soft` | `#263238` | `term3` |
| output cell | `--term`, `--term-ink` | `#0a0e14`, `#eceff1` | `term4`, `onBackground` |
| dialog | `--dialog` | `#151a22` | as `--surface-2` |
| signal on / off | `--rs-on`, `--rs-off` | `#ff5a4a`, `#4d1a17` | derived: monolith.txt has no red (its `error` is the periwinkle) |
| lamp lit / pane | `--lamp-on`, `--lamp-pane` | `#ffc933`, `#fff1b0` | unchanged from light |
| lamp dark / pane | `--lamp-off`, `--lamp-pane-off` | `#2b2b2b`, `#1e1e1e` | derived |
| stone, wood, lid, field | `--stone` … | `#3a3a3a`, `#4a3a24`, `#6b4e2a`, `#16241a` | derived: the same materials, dark enough for pale text |
| floor grid, belt, chevron, ray | `--tile` … | `rgba(255,255,255,.07)`, `#3d3d3d`, `#f2b705`, `#c98500` | derived; chevron and ray unchanged |
| sign board, sign text | `--sign`, `--sign-ink` (new) | `#0a0e14`, `#eceff1` | as `--term` (A1) |

**Contrast, measured:** text on page 18.18; text on panel 16.26; labels on
panel 6.48 and on a code cell 6.02; text on the action 9.09; action as text on
the panel 8.13; frame on page 18.18; shadow on page 9.09; plate text on wood
9.46 and on stone 9.85; red signal on the plate floor 6.09; error text on the
panel 6.09; lit lamp on the floor 12.21; a sign's yellow format text on its
board 12.58. Floors: 4.5 for text, 3 for a frame or part.

---

## Part A — findings, ranked

### A1 · BUG (high): a sign's yellow format text vanishes on dark

`.plate .sign .board { fill: var(--ink) }` with `.sign text { fill: var(--bg) }`
and `.sign text.fmt { fill: var(--lamp-on) }`. In dark, `--ink` is pale, so the
board turns pale and the yellow `%d` text on it reads **1.33:1**.

**Fix:** two new tokens, `--sign: var(--ink)` and `--sign-ink: var(--bg)` in the
shell's machine block, used by those two rules. Light resolves to the same
colours as today; dark sets them to the output cell's colours. This is the
smallest fix: two rules change, and no plate markup changes.

### A2 · INCONSISTENCY (high): § 9 of the verifier asserts cream under a dark preference

`verify_drill.py` § 9 loops `scheme in ("light", "dark")` and fails unless the
body is the paper colour. After this plan, a dark preference on System shows
Monolith, so the check fails by design.

**Fix:** expect `paper` for light and for the Java page, and Monolith's `#000000`
for the C page under a dark preference.

### A3 · MODEL GAP (medium): no check measures contrast on a plate

The plate pass checks overlaps, text sizes and lamps, all colour-blind. A1 was
found by a person reading a screenshot.

**Fix:** a contrast pass (B3): for every text in every Learn tab, HTML and SVG,
compare its colour with the first opaque thing under its centre. It runs in
both themes; the light run is the baseline.

### A4 · DESIGN RISK (medium): where the choice is saved

The state object is schema 1. **Fix:** an optional field, `state.theme`, one of
`"system"`, `"light"`, `"dark"`, read as `"system"` when missing or unknown. No
schema bump: a field that an older reader ignores and a newer reader defaults
needs no migration. A backup carries the choice; a restore of an older backup
reads as System.

### A5 · DESIGN RISK (medium): a cream flash before dark

The state is read by the script at the end of `<body>`. Set from there, a dark
choice would paint cream first. **Fix:** a short script in `<head>`, before any
CSS paints, reads the key and sets `data-theme`. Any failure leaves System.

---

## Part B — the build

Run from `/home/talon/SyncedWork/Claude/academics/CS`. `$S` is the session
scratchpad. Step 0 for every task: `mkdir -p $S/cs && cp -r build $S/cs/` if it
does not exist yet, and work there.

### B1 · Tokens and the build (A1)

**Files:** create `build/drill/palette-c-dark.css`; modify
`build/drill/shell.html` (machine block, sign rules, a `__THEME_CSS__` slot) and
`build/build_drill.py` (the C config gains `palette_dark`).

- [ ] **1 · Baselines.** Build, then keep both pages and a light screenshot:

  ```bash
  python3 build/build_drill.py && python3 build/build_drill.py --course java
  cp c-drill.html $S/c-before.html; cp java-drill.html $S/java-before.html
  python3 build/shoot_plates.py c-drill.html r10 1440 $S/light-before
  ```

- [ ] **2 · `palette-c-dark.css`**, every value from the table above:

  ```css
    color-scheme: dark;
    --bg: #000000; --surface: #0e1218; --surface-2: #151a22; --ink: #eceff1; --muted: #9098a8;
    --line: #eceff1; --shadow: #9fa8da; --accent: #9fa8da; --accent-ink: #000000; --accent-soft: #263238;
    --term: #0a0e14; --term-ink: #eceff1; --scrim: rgba(0, 0, 0, .7); --dialog: #151a22;
    --rs-on: #ff5a4a; --rs-off: #4d1a17; --lamp-on: #ffc933; --lamp-pane: #fff1b0; --lamp-off: #2b2b2b;
    --lamp-pane-off: #1e1e1e; --ray: #c98500; --stone: #3a3a3a; --wood: #4a3a24; --field: #16241a;
    --lid: #6b4e2a; --tile: rgba(255, 255, 255, .07); --belt: #3d3d3d; --chevron: #f2b705;
    --sign: #0a0e14; --sign-ink: #eceff1;
  ```

- [ ] **3 · Shell.** In the machine `:root` block add
  `--sign: var(--ink); --sign-ink: var(--bg);`. Change the two sign rules:

  ```css
  .plate .sign .board { fill: var(--sign); stroke: var(--ink); stroke-width: 2.5; transition: stroke var(--quick), stroke-width var(--quick) }
  .plate .sign text { fill: var(--sign-ink) }
  ```

  After the machine block, add the line `__THEME_CSS__`.

- [ ] **4 · Build.** In `build_drill.py`, the C config gains
  `palette_dark=(HERE / "drill" / "palette-c-dark.css")`, the Java config
  `palette_dark=None`, and the replacement list gains:

  ```python
  def theme_css(cfg: dict) -> str:
      """Dark twice: chosen, and System under a dark preference. None: the page has no dark."""
      if not cfg.get("palette_dark"):
          return ""
      d = cfg["palette_dark"].read_text(encoding="utf-8").rstrip("\n")
      return (f':root[data-theme="dark"] {{\n{d}\n}}\n'
              f'@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{\n{d}\n}} }}')
  ```

  with `("__THEME_CSS__", theme_css(cfg))`.

- [ ] **5 · Check.** Rebuild both. Expected:
  `cmp java-drill.html $S/java-before.html` silent; the plate-figure check from
  `PLAN-c-drill-batches.md` step 2 prints `125 plates: identical`; and the r10
  light shots match pixel for pixel:

  ```bash
  python3 build/shoot_plates.py c-drill.html r10 1440 $S/light-after
  python3 - <<'EOF'
  import pathlib, os
  from PIL import Image, ImageChops
  S = pathlib.Path(os.environ["S"])
  diff = [p.name for p in (S / "light-before").glob("*.png")
          if ImageChops.difference(Image.open(p).convert("RGB"), Image.open(S / "light-after" / p.name).convert("RGB")).getbbox()]
  print("light shots that changed:", diff or "none")
  EOF
  ```

  Expected: `light shots that changed: none`.

### B2 · The setting (A4, A5)

**Files:** modify `build/drill/shell.html` (head script, nav-foot control,
state field, `applyTheme`); `build/build_drill.py` (`__THEME_UI__` and
`__THEME_HEAD__` slots, empty for Java).

- [ ] **1 · Head script**, as the first thing in `<head>` after `<meta charset>`,
  written by the build only for a page with a dark palette:

  ```html
  <script>try{var t=JSON.parse(localStorage.getItem("__KEY__")).theme;if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}catch(e){}</script>
  ```

- [ ] **2 · The control**, at the top of `.foot` in the nav, again only for a
  page with a dark palette:

  ```html
  <div class="theme" role="group" aria-label="Theme">
    <button type="button" data-theme-pick="system">System</button>
    <button type="button" data-theme-pick="light">Light</button>
    <button type="button" data-theme-pick="dark">Dark</button>
  </div>
  ```

  Styled as the plate controls: 44 px high, `aria-pressed` on the current one
  drawn as `.plate .ctl .btn[aria-pressed="true"]` is.

- [ ] **3 · State and apply.** In the main script:

  ```js
  const THEMES = ["system", "light", "dark"];
  function themeOf(s) { return THEMES.includes(s && s.theme) ? s.theme : "system"; }
  function applyTheme() {
    const t = themeOf(state);
    if (t === "system") delete document.documentElement.dataset.theme;
    else document.documentElement.dataset.theme = t;
    document.querySelectorAll("[data-theme-pick]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.themePick === t)));
  }
  document.addEventListener("click", e => {
    const b = e.target.closest("[data-theme-pick]");
    if (!b) return;
    state.theme = b.dataset.themePick; save(); applyTheme();
  });
  ```

  Call `applyTheme()` after load and after a restore. `blank()` is unchanged:
  no `theme` field means System.

- [ ] **4 · Check by hand in Playwright** (the same steps become B3's test):
  Dark under a light preference gives `rgb(0, 0, 0)`, and so does a reload;
  System under a dark preference gives black, under light the paper; Light
  under a dark preference gives the paper; a seeded schema-1 state with no
  `theme` keeps its cards and shows System; a backup's JSON holds `"theme"`.

### B3 · The verifier (A2, A3)

**Files:** modify `build/verify_drill.py`.

- [ ] **1 · § 9 expectation (A2).** Replace the paper check with:

  ```python
  want = dark_paper if (scheme == "dark" and course == "c") else paper
  if bg != want:
      fail(f"{w}px {scheme}: page background is {bg}, not {want}")
  ```

  with `dark_paper = "rgb(0, 0, 0)"`, read from `palette-c-dark.css`'s `--bg`
  the way `paper` is read from the light palette.

- [ ] **2 · Theme test**, a new § 11 for the C page: the six cases of B2 step 4,
  each a `fail(...)` with the colour it saw. Click the buttons; do not set
  `dataset` from `evaluate`.

- [ ] **3 · Contrast pass (A3)**, at 1440 px, in light then dark, every
  round's Learn tab with each plate in its first state:

  ```js
  () => {
    const lum = c => { const v = c.match(/[\d.]+/g).slice(0, 3).map(x => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; });
      return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
    const ratio = (a, b) => { const [h, l] = [lum(a), lum(b)].sort((x, y) => y - x); return (h + .05) / (l + .05); };
    const opaque = c => c && c !== "none" && c !== "transparent" && !/rgba\(.*, 0\)$/.test(c);
    const SHAPES = new Set(["rect", "polygon", "circle", "ellipse", "path"]);
    // What paints under a point: an SVG shape's fill, or an HTML box's background. Groups,
    // text and lines paint no ground, so they are skipped.
    const ground = n => n instanceof SVGElement
      ? (SHAPES.has(n.tagName) && !n.closest(".ghost,.gone") ? getComputedStyle(n).fill : null)
      : getComputedStyle(n).backgroundColor;
    const out = [];
    for (const el of document.querySelectorAll("main text, main p, main li, main td, main th, main code, main button, main span")) {
      const r = el.getBoundingClientRect();
      if (!r.width || !el.textContent.trim() || el.closest(".ghost,.gone")) continue;
      const fg = el instanceof SVGElement ? getComputedStyle(el).fill : getComputedStyle(el).color;
      const under = document.elementsFromPoint(r.left + r.width / 2, r.top + r.height / 2)
        .filter(n => n !== el && !el.contains(n))
        .map(ground)
        .find(opaque);
      if (under && ratio(fg, under) < 4.5) out.push([el.closest("figure")?.dataset.plate || "page", el.textContent.trim().slice(0, 20), +ratio(fg, under).toFixed(2)]);
    }
    return out;
  }
  ```

  `elementsFromPoint` sees only the viewport, so the test scrolls the page one
  screen at a time and runs the snippet on each, counting a text once. Text
  inside `.ghost` or `.gone` parts is skipped: a ghost is meant to fade.
  Each row under 4.5 is a `fail`, named by plate and text. **Run it on the
  light page first.** A light failure is a pre-existing fault: list it in this
  file and leave it, out of scope; only dark failures block the ship.

- [ ] **4 · Static pairs** in `--content`: parse `palette-c-dark.css` and assert
  the fourteen pairs of § The tokens at their floors, so a token edit that
  breaks one fails before any browser starts.

### B4 · Read it

- [ ] `shoot_plates.py` gains an optional fifth argument, `light` or `dark`,
  passed to `new_page(color_scheme=...)`. Shoot every round in dark at 1920 and
  at 390, and open every image. Fix what reads wrong even when no check caught
  it, add a check for each fault, and go back to B3.

### B5 · Docs and ship

- [ ] `README.md`: the setting, and under "the things most X get wrong": **Dark
  is a second palette, never a filter** — every plate colour has a dark value
  with its contrast, and A1 is the example.
- [ ] The shell's header comment: replace "Cream only, by choice" with the
  Light / Dark / System sentence and this plan's name.
- [ ] `md/designs.md`: a new entry, "Monolith dark (C drill, 2026-12-11)", with
  the token table and the measured pairs above.
- [ ] `md/STATE-projects.md`: the `academics/CS` row names the dark mode.
- [ ] Ship as `PLAN-c-drill-batches.md` step 8: backups, copy `build/`, rebuild
  both, then on the `test-runner` agent `verify_drill.py --content`, `--page`,
  `--course java --content`, `--course java --page`. Expected:
  `PASS: 0 failures`, four times.
- [ ] Commit and push to `main` (GitHub Pages) only on the user's yes.

**Done when** the four runs print `PASS: 0 failures`, the dark screenshots are
read, and the docs above are written.

---

## Out of scope

- **A dark mode for the Java drill.** Its rust accent needs its own pick; the
  build is ready for one (`palette_dark`), and nothing else needs to change.
- **The other `CS/` pages** (`c.html`, `python.html`, `cuolingo.html`,
  `index.html`): each has its own look.
- **Light-mode contrast faults that B3 finds.** They are listed here and fixed
  only if you say so.
- **The cream-only decision for other cream drills.** This overrides it for
  the C drill alone.

## What shipped (2026-12-11)

**Verified.** Four runs, each ending `PASS: 0 failures`: `--content` (it printed
`dark palette: 19 pairs at their floors; nearest is plate labels on wood,
4.86:1`), `--page` (`contrast light: 0 texts under their floor, Today and 14
Learn tabs`, the same line for dark, and the theme line: System follows both
preferences, Light and Dark persist and apply before `<body>`, a reset keeps
the choice, the backup carries it, dialog 2.57:1), and both Java runs. Every
dark shot was read: 340 at 1920 px on 38 contact sheets, and a sample at 390
px. No fault was found by eye that the checks had missed.

| Planned | Shipped, and why |
|---|---|
| Java page byte-identical | It is not. Java shares the shell, so it gains the sign tokens, the `th code` rule, the theme CSS and the theme JS. With no dark palette its build writes no switch and no head script, so that code never acts; § 11 asserts the Java page shows no control |
| B1 step 5: light pixel compare | Replaced. The unchanged baseline differed from its own reshoot in 11 of 197 shots, so pixels proved nothing. Instead, computed fills of 161 sign parts and 125 plate figures are identical in light before and after |
| `--scrim: rgba(0,0,0,.7)` | `rgba(144, 152, 168, .6)`. The black scrim left the dialog at 1.20:1 against the page; grey gives 2.57:1. A paler dialog would put its labels under 4.5:1 |
| `--wood: #4a3a24` | `#36291a`. The contrast pass found r10.io's muted padding dot at 3.77:1; now muted on wood 4.86, ink on wood 12.21 |
| Light faults listed, fixed only on your word | One was fixed without asking: `code` in a table's dark head row read 1.1:1 in light (1.2:1 dark), 10 cells in r02, r03, r08 and r10, plus 1 Java cell. The fix is one rule, `th code { background: transparent; color: inherit; border-color: currentColor }`, the pattern answers already use. Light changes only in those cells |
| State swap in undo, restore, reset | Done through one `replaceState()`, so a restore or reset keeps the current theme unless the new state carries one |
| Slot names | `__THEMECSS__`, `__THEMEHEAD__`, `__THEMEUI__`: the leftover check matches `__[A-Z]+__`, so names have no inner underscore |
| B3 | `verify_drill.py --theme` runs § 11 and § 12 alone, for quick reruns |

**Open:** commit and push to `main` waits for your yes. A Java dark palette is
still out of scope; the build takes one through `palette_dark`.

