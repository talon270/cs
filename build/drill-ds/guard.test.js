"use strict";
/* ==========================================================================
   DS DRILL · GUARD TEST (PLAN-ds-drill.md B3)
   Drives ds-drill.html in headless Chromium over the DevTools protocol, with
   node's own WebSocket, so it needs no npm package.
   · storage   with a seeded DS profile and a C-drill profile in the same
               origin, every Learn tab and every idea sheet is opened; the DS
               key's cards and log, and the whole C-drill key, must be
               byte-identical afterwards
   · multi     every `multi` card is answered in Review with one box wrong:
               one right box left off, or one wrong box ticked. Each must be
               a miss, logged 0. Its repeat is answered with the exact set and
               must be right, so a page that marks everything wrong fails too
   · mocks     a full sitting of M1 and of M2, every box answered through the
               page's own inputs and submitted; cards, log and the C-drill key
               must be byte-identical afterwards. In M1 two choose-all boxes are
               one box off (one short, one extra) and must score 0, so M1 must
               mark 30 - 2 x 1.5 = 27; every other box is right and must score.
               A code box is marked by running it with xcc here, so a box xcc
               cannot match is named, not hidden
   What a pass means: these two guards hold in this build of the page, in
   Chromium. It says nothing about the cards' content; drill_ds.py proves that.
       node build/drill-ds/guard.test.js [path/to/ds-drill.html]
   Set CHROME to pick the browser binary (default /usr/bin/chromium).
   ========================================================================== */
const { spawn } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

const PAGE = path.resolve(process.argv[2] || path.join(__dirname, "..", "..", "ds-drill.html"));
const KEY = "studyTools.dsdrill.v1";
const C_KEY = "studyTools.cdrill.v1";
// A C-drill profile as that page writes it; only its bytes matter here.
const C_PROFILE = JSON.stringify({ v: 2, cards: { "r01.hello": { reps: 3, ease: 2.6, interval: 16, due: 20400, lapses: 0, last: 20384 } },
  rounds: {}, log: [[20384, "r01.hello", 1, 1]], streak: { count: 4, last: 20384, grace: 2 }, mocks: {} });

const fails = [];
const fail = m => { fails.push(m); console.log("FAIL " + m); };

async function browser() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "ds-guard-"));
  const proc = spawn(process.env.CHROME || "/usr/bin/chromium", ["--headless=new", "--remote-debugging-port=0",
    `--user-data-dir=${dir}`, "--no-first-run", "--no-default-browser-check", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  const ws = await new Promise((ok, no) => {
    let err = "";
    proc.stderr.on("data", d => { err += d; const m = err.match(/DevTools listening on (ws:\S+)/); if (m) ok(m[1]); });
    proc.on("exit", c => no(new Error(`browser exited ${c}: ${err.slice(-300)}`)));
  });
  const port = new URL(ws).port;
  const tabs = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const sock = new WebSocket(tabs.find(t => t.type === "page").webSocketDebuggerUrl);
  await new Promise(ok => sock.addEventListener("open", ok, { once: true }));
  let seq = 0;
  const wait = new Map(), errors = [];
  sock.addEventListener("message", e => {
    const m = JSON.parse(e.data);
    if (m.id && wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); }
    if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
  });
  const send = (method, params = {}) => new Promise(ok => { const id = ++seq; wait.set(id, ok); sock.send(JSON.stringify({ id, method, params })); });
  const run = async expr => {
    const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result?.exceptionDetails) throw new Error(`${expr.slice(0, 80)}: ${r.result.exceptionDetails.exception?.description}`);
    return r.result.result.value;
  };
  const open = async hash => {
    // A new hash on the same URL is not a load, so the page would keep its old state: leave it first.
    await send("Page.navigate", { url: "about:blank" });
    await send("Page.navigate", { url: pathToFileURL(PAGE).href + (hash || "") });
    for (let i = 0; i < 100; i++) {
      if (await run("!!document.querySelector('#main h2')").catch(() => false)) return;
      await new Promise(r => setTimeout(r, 50));
    }
    throw new Error("the page did not render a view");
  };
  await send("Page.enable");
  await send("Runtime.enable");
  const close = () => { sock.close(); proc.kill(); fs.rmSync(dir, { recursive: true, force: true }); };
  return { run, open, errors, close };
}

(async () => {
  if (!fs.existsSync(PAGE)) { console.log(`no page at ${PAGE}: run python3 build/build_drill.py --course ds`); process.exit(1); }
  const b = await browser();
  try {
    await b.open();
    const D = await b.run("JSON.parse(document.getElementById('data').textContent)");
    const multis = Object.entries(D.items).filter(([, it]) => it.t === "multi").map(([id]) => id);
    const ideas = Object.keys(D.ideas || {});

    // ---- storage: Learn tabs and idea sheets write nothing ----------------
    const first = D.rounds[0].items[0];
    await b.run(`(() => { const t = Drill.sched.dayIndex(Date.now());
      localStorage.setItem(${JSON.stringify(KEY)}, JSON.stringify({ v: Drill.version, rounds: {}, mocks: {},
        cards: { ${JSON.stringify(first)}: Object.assign(Drill.sched.card(), { reps: 2, interval: 6, due: t + 3, last: t - 3 }) },
        log: [[t - 3, ${JSON.stringify(first)}, 1, 1]], streak: { count: 1, last: t - 3, grace: 2 } }));
      localStorage.setItem(${JSON.stringify(C_KEY)}, ${JSON.stringify(C_PROFILE)}); })()`);
    await b.open();
    const snap = `(() => { const s = JSON.parse(localStorage.getItem(${JSON.stringify(KEY)}));
      return [JSON.stringify(s.cards), JSON.stringify(s.log), localStorage.getItem(${JSON.stringify(C_KEY)})]; })()`;
    const before = await b.run(snap);
    let tabs = 0, sheets = 0;
    for (const r of D.rounds) {
      await b.run(`document.querySelector('nav [data-view="${r.id}"]').click()`);
      tabs += await b.run("document.querySelectorAll('#pane section.idea').length > 0 ? 1 : 0");
    }
    for (const id of ideas) {
      if (await b.run(`Drill.openIdea(${JSON.stringify(id)})`)) sheets += 1;
      else fail(`idea ${id} did not open`);
      await b.run("document.getElementById('ideaClose').click()");
    }
    const after = await b.run(snap);
    ["cards", "log", C_KEY].forEach((what, i) => { if (before[i] !== after[i]) fail(`storage: ${what} changed after Learn tabs and idea sheets`); });
    if (tabs !== D.rounds.length) fail(`storage: ${tabs} of ${D.rounds.length} Learn tabs showed their ideas`);
    console.log(`storage: ${tabs} Learn tabs, ${sheets} of ${ideas.length} idea sheets opened; cards, log and ${C_KEY} byte-identical: ${before.every((v, i) => v === after[i])}`);

    // ---- mocks: a full sitting of each paper moves no card -------------------
    if (!D.mocks || D.mocks.length < 2) fail(`mocks: the page has ${(D.mocks || []).length} papers, not M1 and M2`);
    const before2 = await b.run(snap);
    for (const p of D.mocks || []) {
      await b.run(`document.querySelector('nav [data-view="${p.id}"]').click()`);
      await b.run("document.getElementById('mockStart').click()");
      let off = 0, want = 0;
      const set = (id, v) => b.run(`(() => { const e = document.getElementById(${JSON.stringify(id)}); e.value = ${JSON.stringify(v)};
        e.dispatchEvent(new Event("input", { bubbles: true })); })()`);
      for (const q of p.questions) for (const [n, part] of q.parts.entries()) {
        const id = `a-${q.id}-${n}`;
        let right = true;
        if (part.t === "mcq") await b.run(`document.querySelector('input[name="${id}"][value="${part.a}"]').click()`);
        else if (part.t === "multi") {
          let tick = part.a.slice();
          // In M1, the first choose-all box drops a right option and the second adds a wrong one.
          if (p.id === "m1" && off < 2) {
            const extra = part.opts.map((_, j) => j).find(j => !part.a.includes(j));
            tick = off === 0 ? tick.slice(1) : tick.concat(extra);
            off += 1; right = false;
          }
          for (const j of tick) await b.run(`document.querySelector('input[name="${id}"][value="${j}"]').click()`);
        } else if (part.t === "line") await set(id, String(part.a));
        else if (part.t === "fix") await set(id, "  " + part.a.replace(/ /g, "   "));      // spacing never counts
        else await set(id, part.a);
        if (right) want += part.marks;
      }
      const count = await b.run("document.getElementById('mockCount').textContent");
      await b.run("document.getElementById('mockSubmit').click()");
      for (let i = 0; i < 600 && await b.run("!!document.querySelector('[data-checking]')"); i++) await new Promise(r => setTimeout(r, 100));
      const res = await b.run(`(() => { const s = JSON.parse(localStorage.getItem(${JSON.stringify(KEY)})).mocks[${JSON.stringify(p.id)}];
        return [s.sittings.length, s.sittings[0].marks, s.open, [...document.querySelectorAll('.mp.miss')].map(x => x.dataset.k)]; })()`);
      const [n, marks, open, misses] = res;
      if (n !== 1 || open) fail(`mocks ${p.id}: ${n} sittings, open ${!!open} after one submit`);
      if (marks !== want) fail(`mocks ${p.id}: scored ${marks} of ${p.marks}; expected ${want}. Boxes marked 0: ${misses.join(", ")}`);
      console.log(`mocks ${p.id}: ${count}; scored ${marks} / ${p.marks}, expected ${want}${p.id === "m1" ? " (two choose-all boxes one box off, 0 each)" : ""}; boxes marked 0: ${misses.length}`);
      await b.run("document.querySelector('nav [data-view=\"today\"]').click()");
    }
    const after2 = await b.run(snap);
    ["cards", "log", C_KEY].forEach((what, i) => { if (before2[i] !== after2[i]) fail(`mocks: ${what} changed after sitting the papers`); });
    console.log(`mocks: cards, log and ${C_KEY} byte-identical after both sittings: ${before2.every((v, i) => v === after2[i])}`);

    // ---- multi: one box off is a miss ----------------------------------------
    await b.run(`(() => { const t = Drill.sched.dayIndex(Date.now()), cards = {};
      ${JSON.stringify(multis)}.forEach(id => cards[id] = Object.assign(Drill.sched.card(), { reps: 1, interval: 1, due: t, last: t - 1 }));
      localStorage.setItem(${JSON.stringify(KEY)}, JSON.stringify({ v: Drill.version, rounds: {}, mocks: {}, cards, log: [], streak: { count: 0, last: null, grace: 2 } })); })()`);
    await b.open("#review");
    const missed = new Set(), rightOnRepeat = new Set();
    // Review serves Sched.CAP cards a session, so more multi cards than that take a second one.
    for (let n = 0, sessions = 1; n < 4 * multis.length; n++) {
      let cur = await b.run("(() => { const a = document.getElementById('ans'); return a && [a.dataset.item, +a.dataset.rep]; })()");
      if (!cur && missed.size < multis.length && sessions++ < 4) {
        await b.open("#review");
        cur = await b.run("(() => { const a = document.getElementById('ans'); return a && [a.dataset.item, +a.dataset.rep]; })()");
      }
      if (!cur) break;
      const [id, rep] = cur, it = D.items[id];
      if (it.t !== "multi") { fail(`review served ${id}, a ${it.t}, with only multi cards due`); break; }
      const want = new Set(it.a);
      let tick = [...want];
      if (rep === 0) {
        const wrong = it.opts.map((_, j) => j).filter(j => !want.has(j));
        // Alternate the two ways to be one box off; a card with every option right can only drop one.
        tick = missed.size % 2 && wrong.length ? [...want, wrong[0]] : [...want].slice(1);
      }
      for (const j of tick) await b.run(`document.querySelector('#ans .opt[data-j="${j}"]').click()`);
      await b.run("document.getElementById('chk').click()");
      const cls = await b.run("document.querySelector('#fbHost .fb').className");
      if (rep === 0) {
        if (!cls.includes("bad")) fail(`multi ${id}: ticked [${tick}] against [${it.a}] and was marked right`);
        missed.add(id);
      } else {
        if (!cls.includes("good")) fail(`multi ${id}: the exact set [${it.a}] was marked wrong on its repeat`);
        rightOnRepeat.add(id);
      }
      await b.run("document.getElementById('nextQ').click()");
    }
    const log = await b.run(`JSON.parse(localStorage.getItem(${JSON.stringify(KEY)})).log`);
    const logged = log.filter(([, id, ok, review]) => multis.includes(id) && ok === 0 && review === 1).length;
    if (missed.size !== multis.length) fail(`multi: ${missed.size} of ${multis.length} cards answered one box off`);
    if (logged !== multis.length || log.length !== multis.length) fail(`multi: log holds ${log.length} entries, ${logged} of them misses`);
    console.log(`multi: ${missed.size} of ${multis.length} cards one box off, all misses, ${logged} logged 0; ${rightOnRepeat.size} repeats with the exact set marked right`);
    if (b.errors.length) b.errors.forEach(e => fail("page error: " + e));
  } finally {
    b.close();
  }
  console.log(fails.length ? `FAIL: ${fails.length} failure${fails.length === 1 ? "" : "s"}` : "guard: all checks passed");
  process.exit(fails.length ? 1 : 0);
})().catch(e => { console.log("FAIL " + e.message); process.exit(1); });
