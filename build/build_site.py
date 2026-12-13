"""
BUILD · SITE
Assembles site/ for Vercel: a dashboard at index.html and the four drill pages
beside it, the C, DS, Java and Linux drills, byte for byte as the repo holds them.

  · dashboard   one card per drill: cards due today, scheduled of total, rounds
                learned, streak and a 7-day forecast, all read from this browser's
                saved progress with the drills' own scheduler (drill/sched.js,
                inlined), so the dashboard and the drill cannot count differently
  · copy        c-drill.html, ds-drill.html, java-drill.html, linux-drill.html

    python3 build/build_site.py            -> site/
    cd site && vercel deploy --prod        (needs your yes; see README.md)

The output means: a page that shows what each drill's saved progress says. It is
not a second copy of that progress. Progress is saved per site address, so the
copy on this site starts empty; each drill's Back up and Restore carry it over.
Nothing is sent anywhere: 0 network requests, the fonts are data: URIs.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CS = HERE.parent
sys.path.insert(0, str(HERE))

import build_drill as B  # noqa: E402

OUT = CS / "site"

# slug, shown name, what it teaches, course key in build_drill.COURSES.
# Order is the order of the cards: the course being taken first, then the rest.
DRILLS = (
    ("c", "C drill", "C from zero, for CSD101", "c"),
    ("ds", "DS drill", "Data structures in C, for CSD102", "ds"),
    ("java", "Java drill", "Java from the basics", "java"),
    ("linux", "Linux drill", "Linux on Arch, to a Samba share", "linux"),
)


def drill_data() -> list[dict]:
    """Each drill's rounds and card ids, read from the same assemble() the page is
    built from, so a card the drill asks is a card the dashboard counts."""
    out = []
    for slug, name, sub, course in DRILLS:
        cfg = B.COURSES[course]
        rounds = [dict(id=r["id"], title=r["title"], ids=r["items"]) for r in B.assemble(course)["rounds"]]
        out.append(dict(slug=slug, name=name, sub=sub, key=cfg["key"], href=cfg["out"].name,
                        rounds=rounds, total=sum(len(r["ids"]) for r in rounds)))
    return out


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>CS drills</title>
<style>
__FONTS__
:root {
__PALETTE__
  --sans: "Inter", "Noto Sans", sans-serif; --mono: "JetBrains Mono", monospace;
  --warn: #b3261e;
}
__DARK__
* { box-sizing: border-box }
html { background: var(--bg); color: var(--ink) }
body { margin: 0; font: 400 16px/1.5 var(--sans); min-height: 100vh }
main { width: min(86vw, 1500px); margin: 0 auto; padding: 36px 0 56px }
@media (max-width: 700px) { main { width: calc(100vw - 28px); padding-top: 22px } }
h1 { font: 800 clamp(28px, 4vw, 44px)/1.1 var(--mono); margin: 0 0 8px; letter-spacing: -.02em }
.lede { max-width: 70ch; margin: 0 0 28px; color: var(--muted) }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px }
@media (max-width: 960px) { .grid { grid-template-columns: minmax(0, 1fr) } }
.card { background: var(--surface); border: 3px solid var(--line); box-shadow: 5px 5px 0 var(--shadow); padding: 20px 22px 22px; display: flex; flex-direction: column; gap: 14px }
.card h2 { font: 800 22px/1.2 var(--mono); margin: 0 }
.card .sub { margin: 2px 0 0; color: var(--muted); font-size: 15px }
.nums { display: flex; flex-wrap: wrap; gap: 8px 28px; align-items: flex-end }
.big { font: 800 48px/1 var(--mono) }
.big small { display: block; font: 600 13px/1.3 var(--sans); color: var(--muted); letter-spacing: .02em; margin-top: 4px }
.stat { font: 700 20px/1.2 var(--mono) }
.stat small { display: block; font: 600 13px/1.3 var(--sans); color: var(--muted); margin-top: 3px }
.bar { height: 14px; border: 3px solid var(--line); background: var(--surface-2) }
.bar i { display: block; height: 100%; background: var(--accent); width: 0 }
.fc { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; align-items: end; height: 64px }
.fc div { background: var(--accent-soft); border: 2px solid var(--line); min-height: 4px }
.fcl { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; font: 600 12px/1 var(--mono); color: var(--muted); margin-top: -8px }
.fcl span { text-align: center }
.chips { display: flex; flex-wrap: wrap; gap: 6px }
.chip { font: 700 12px/1 var(--mono); padding: 5px 7px; border: 2px solid var(--line); background: var(--surface-2); color: var(--muted) }
.chip.part { background: var(--accent-soft); color: var(--ink) }
.chip.full { background: var(--accent); color: var(--accent-ink) }
.note { margin: 0; font-size: 14px; color: var(--muted) }
.note.bad { color: var(--warn); font-weight: 700 }
.go { display: inline-flex; align-items: center; justify-content: center; min-height: 48px; padding: 0 22px; font: 800 16px/1 var(--mono); color: var(--accent-ink); background: var(--accent); border: 3px solid var(--line); box-shadow: 5px 5px 0 var(--shadow); text-decoration: none; align-self: flex-start; transition: transform .2s cubic-bezier(.3, 1.6, .5, 1), box-shadow .2s }
.go:hover { transform: translate(-1px, -1px); box-shadow: 6px 6px 0 var(--shadow) }
.go:active { transform: translate(4px, 4px); box-shadow: 1px 1px 0 var(--shadow) }
.go:focus-visible { outline: 3px solid var(--ink); outline-offset: 3px }
@media (prefers-reduced-motion: reduce) { .go { transition: none } }
footer { margin-top: 28px; color: var(--muted); font-size: 14px; max-width: 80ch }
</style>
</head>
<body>
<main>
  <h1>CS drills</h1>
  <p class="lede">Four drills, each with its own spaced-repetition schedule. This page only reads what each drill has saved in this browser; it changes nothing and sends nothing.</p>
  <div class="grid" id="grid"></div>
  <footer>Progress is saved per site address. A drill you used from a file on your disk has its progress there, not here: open that drill, press Back up, then Restore on this site's copy. Due counts use the drills' own rule, 25 cards a day with the backlog counted beside them, and a day starts at 4 a.m.</footer>
</main>
<script>
__SCHED__
</script>
<script>
(function () {
  "use strict";
  var S = window.Drill.sched, D = __DATA__;
  var today = S.dayIndex(Date.now());
  var DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

  function load(key) {
    var raw;
    try { raw = localStorage.getItem(key); } catch (e) { return { bad: "This browser would not let the page read saved progress." }; }
    if (raw === null) return { none: true };
    try {
      var s = JSON.parse(raw);
      if (!s || typeof s !== "object" || Array.isArray(s)) throw 0;
      return { s: s };
    } catch (e) { return { bad: "Saved progress exists but could not be read, so no number is shown. Open the drill; it keeps a copy before it starts over." }; }
  }
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  D.forEach(function (d) {
    var card = el("section", "card");
    card.setAttribute("aria-labelledby", "h-" + d.slug);
    card.innerHTML = '<div><h2 id="h-' + d.slug + '">' + esc(d.name) + '</h2><p class="sub">' + esc(d.sub) + '</p></div>';
    var r = load(d.key);
    var ids = [];
    d.rounds.forEach(function (x) { ids = ids.concat(x.ids); });
    if (r.bad) {
      card.appendChild(el("p", "note bad", esc(r.bad)));
    } else if (r.none) {
      card.appendChild(el("p", "note", "No progress in this browser yet. " + d.total + " cards across " + d.rounds.length + " rounds are waiting."));
    } else {
      var cards = r.s.cards && typeof r.s.cards === "object" ? r.s.cards : {};
      var q = S.queue(cards, ids, today);
      var sched = ids.filter(function (id) { return cards[id]; }).length;
      var learned = d.rounds.filter(function (x) { return x.ids.every(function (id) { return cards[id]; }); }).length;
      var st = r.s.streak || {}, streak = typeof st.last === "number" && today - st.last - 1 <= (st.grace || 0) ? (st.count || 0) : 0;
      var nums = el("div", "nums");
      nums.innerHTML =
        '<div class="big">' + q.list.length + '<small>due today' + (q.backlog ? ', ' + q.backlog + ' more waiting' : '') + '</small></div>' +
        '<div class="stat">' + sched + ' of ' + d.total + '<small>cards scheduled</small></div>' +
        '<div class="stat">' + learned + ' of ' + d.rounds.length + '<small>rounds learned</small></div>' +
        '<div class="stat">' + streak + (streak === 1 ? ' day' : ' days') + '<small>streak</small></div>';
      card.appendChild(nums);
      var bar = el("div", "bar"); bar.setAttribute("role", "img");
      var pct = d.total ? Math.round(sched / d.total * 100) : 0;
      bar.setAttribute("aria-label", pct + " percent of cards scheduled");
      bar.innerHTML = '<i style="width:' + pct + '%"></i>';
      card.appendChild(bar);
      var fc = S.forecast(cards, ids, today, 7), mx = Math.max.apply(null, fc.concat([1]));
      var f = el("div", "fc"), fl = el("div", "fcl");
      f.setAttribute("role", "img");
      f.setAttribute("aria-label", "Cards due over the next 7 days: " + fc.join(", "));
      fc.forEach(function (n, i) {
        var b = el("div"); b.style.height = Math.max(4, Math.round(n / mx * 64)) + "px"; b.title = n + " due";
        f.appendChild(b);
        fl.appendChild(el("span", "", i === 0 ? "now" : DAYS[(new Date(Date.now() - 4 * 3600000 + i * 86400000)).getDay()]));
      });
      card.appendChild(f); card.appendChild(fl);
      var chips = el("div", "chips");
      d.rounds.forEach(function (x) {
        var n = x.ids.filter(function (id) { return cards[id]; }).length;
        var c = el("span", "chip " + (n === x.ids.length ? "full" : n ? "part" : ""), esc(x.id));
        c.title = x.title + ": " + n + " of " + x.ids.length + " cards scheduled";
        chips.appendChild(c);
      });
      card.appendChild(chips);
      if (q.backlog) card.appendChild(el("p", "note", "The backlog is counted, not hidden: the drill serves 25 cards a day, oldest first."));
    }
    var go = el("a", "go", "Open the " + esc(d.name));
    go.href = d.href;
    card.appendChild(go);
    document.getElementById("grid").appendChild(card);
  });
})();
</script>
</body>
</html>
"""


def build() -> dict:
    data = drill_data()
    cfg = B.COURSES["c"]
    page = (PAGE.replace("__FONTS__", B.font_css())
            .replace("__PALETTE__", cfg["palette"].read_text(encoding="utf-8").rstrip("\n"))
            .replace("__DARK__", B.theme_css(cfg))
            .replace("__SCHED__", (HERE / "drill" / "sched.js").read_text(encoding="utf-8"))
            .replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")))
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(page, encoding="utf-8")
    for d in data:
        shutil.copyfile(CS / d["href"], OUT / d["href"])
    return dict(drills=len(data), cards=sum(d["total"] for d in data), bytes=len(page.encode("utf-8")))


if __name__ == "__main__":
    r = build()
    print(f"wrote site/: dashboard + {r['drills']} drills, {r['cards']} cards, index.html {r['bytes']:,} bytes")
