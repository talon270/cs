"use strict";
/* ==========================================================================
   CC · TEST (PLAN-c-drill-exam.md B5)
   Runs C programs through the page's own compiler bundle and WASI shim, under
   node, and checks each against what it should do.
   · cases   a JSON list on stdin or in the file named first:
             {id, src, stdin, args, expect, want: "match" | "miss"}
             verify_drill.py --content writes them: every checkable code
             card's model answer (want match) and its mutants (want miss)
   · match   as the page grades: the program compiled, exited 0, and printed
             expect, trailing spaces and blank lines aside
   · limit   each program gets 3 s, timed from its start, in a worker thread
             that is ended when it runs over
   Prints one line per case that does not do what it should, then a summary.
       python3 build/verify_drill.py --cc      (writes the cases, runs this)
       node build/drill/cc.test.js cases.json
   ========================================================================== */
const fs = require("node:fs");
const path = require("node:path");
const { Worker } = require("node:worker_threads");

const LIMIT_MS = 3000;
const norm = s => String(s).replace(/\r/g, "").split("\n").map(l => l.replace(/\s+$/, "")).join("\n").replace(/\n+$/, "");
const bundle = JSON.parse(fs.readFileSync(path.join(__dirname, "cc", "bundle.json"), "utf8"));
const gz = Buffer.from(bundle.b64, "base64");

// The worker thread loads worker.js as a module, as the page's worker runs it as a script.
const THREAD = `
const { parentPort } = require("node:worker_threads");
const W = require(${JSON.stringify(path.join(__dirname, "cc", "worker.js"))});
let ready = null;
parentPort.on("message", async m => {
  if (m.type === "load") { ready = W.load(m); return; }
  await ready;
  const r = await W.check(m, () => parentPort.postMessage({ type: "started" }));
  parentPort.postMessage({ type: "done", ...r });
});`;

let thread = null;
function spawn() {
  const t = new Worker(THREAD, { eval: true });
  const copy = new Uint8Array(gz);   // the bundle is moved into the thread, so each gets its own copy
  t.postMessage({ type: "load", manifest: bundle.manifest, gz: copy.buffer }, [copy.buffer]);
  return t;
}
function run(c) {
  return new Promise(resolve => {
    if (!thread) thread = spawn();
    const t = thread;
    let timer = null;
    const finish = r => { clearTimeout(timer); t.removeAllListeners("message"); t.removeAllListeners("error"); resolve(r); };
    t.on("message", d => {
      if (d.type === "started") timer = setTimeout(() => { thread = null; t.terminate(); finish({ phase: "timeout", out: "", err: "", code: null }); }, LIMIT_MS);
      else if (d.type === "done") finish(d);
    });
    t.on("error", e => { thread = null; finish({ phase: "unavailable", out: "", err: String(e), code: null }); });
    t.postMessage({ type: "run", src: c.src, stdin: c.stdin || "", args: c.args || [] });
  });
}

(async () => {
  const cases = JSON.parse(fs.readFileSync(process.argv[2] || 0, "utf8"));
  const tally = { match: [0, 0], miss: [0, 0] }, times = [];
  let bad = 0;
  for (const c of cases) {
    const r = await run(c);
    if (r.phase === "ok" || r.phase === "run") times.push(r.compileMs + r.runMs);
    const matched = r.phase === "ok" && r.code === 0 && norm(r.out) === norm(c.expect);
    const ok = (c.want === "match") === matched;
    tally[c.want][1] += 1; tally[c.want][0] += ok ? 1 : 0;
    if (!ok) {
      bad += 1;
      console.log(`FAIL ${c.id}: wanted a ${c.want}, got phase ${r.phase}, exit ${r.code}, printed ${JSON.stringify(r.out).slice(0, 200)}` +
        (r.err ? ` | ${JSON.stringify(r.err).slice(0, 300)}` : ""));
    }
  }
  if (thread) thread.terminate();
  times.sort((a, b) => a - b);
  console.log(`cc: ${tally.match[0]} of ${tally.match[1]} that should match do; ${tally.miss[0]} of ${tally.miss[1]} that should miss do` +
    (times.length ? `; compile and run, median ${times[times.length >> 1]} ms, worst ${times[times.length - 1]} ms` : ""));
  process.exitCode = bad ? 1 : 0;
})();
