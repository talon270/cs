"""
DRILL · PLATE SCREENSHOTS
Screenshots every plate of one round from a built page, for B5 step 5: what
the overlap check cannot see is read by eye. A static plate once, a pick
plate once per option, a frames plate at its first, middle and last step,
under reduced motion so each state is final when it is shot.

Usage:  python3 build/shoot_plates.py PAGE ROUND WIDTH OUTDIR [light|dark]
The last argument is the colour-scheme preference; the page follows it on System.
"""
from __future__ import annotations

import pathlib
import re
import sys

from playwright.sync_api import sync_playwright


def main() -> int:
    page, rid, width, out = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), pathlib.Path(sys.argv[4])
    scheme = sys.argv[5] if len(sys.argv) > 5 else "light"
    out.mkdir(parents=True, exist_ok=True)
    shots = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        pg = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce", color_scheme=scheme)
        pg.goto(page.resolve().as_uri())
        pg.wait_for_selector("#main h2")
        pg.click(f'button.navbtn[data-view="{rid}"]')
        pg.click(f'button.tab[data-view="{rid}"][data-tab="learn"]')
        figs = pg.locator(f'figure.plate[data-plate^="{rid}."]')
        for n in range(figs.count()):
            fig = figs.nth(n)
            pid = fig.get_attribute("data-plate")
            picks, step = fig.locator('[data-act="pick"]'), fig.locator('[data-act="step"]')
            if picks.count():
                for i in range(picks.count()):
                    picks.nth(i).click()
                    fig.screenshot(path=str(out / f"{pid}-pick{i}-{width}.png"))
                    shots += 1
            elif step.count():
                last = int(re.search(r"of (\d+)", fig.locator(".pos").inner_text()).group(1))
                for at in sorted({0, last // 2, last}):
                    fig.locator('[data-act="reset"]').click()
                    for _ in range(at):
                        step.click()
                    fig.screenshot(path=str(out / f"{pid}-step{at}-{width}.png"))
                    shots += 1
            else:
                fig.screenshot(path=str(out / f"{pid}-{width}.png"))
                shots += 1
        browser.close()
    print(f"{shots} screenshots of {rid} at {width}px, {scheme}, in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
