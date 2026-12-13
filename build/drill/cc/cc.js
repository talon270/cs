/* ==========================================================================
   C CHECK · PAGE SIDE (PLAN-c-drill-exam.md B5)
   · run      Drill.cc.run({src, stdin, args, ms}) resolves to
              {phase, out, err, code, ms}; phase is "ok", "compile", "run",
              "timeout" or "unavailable"
   · worker   xcc compiles and runs in a Web Worker started from a Blob URL,
              so a program that never ends cannot freeze the page: the worker
              is ended at ms, counted from the program's start
   · bundle   the compiler is base64 in #cc, decoded on the first check, not
              at load; one worker is kept and reused until a run is cut off
   · queue    runs wait their turn: one program at a time
   · broken   the first reason the compiler could not start; later checks
              resolve "unavailable" at once, with that reason
   Namespace: window.Drill.cc
   ========================================================================== */
(function () {
  "use strict";
  // A worker that has not loaded the compiler by then is reported as unavailable.
  // Start-up took 66 ms in B1; 20 s leaves room for a slow phone without hanging a review.
  const START_MS = 20000;
  // A compile that takes longer is the compiler stuck on one program, not a broken
  // compiler: that check fails, and the next one gets a new worker. B1's worst was 37 ms.
  const COMPILE_MS = 10000;
  let gz = null, live = null, broken = null;

  function bundle() {
    if (!gz) {
      const s = atob(document.getElementById("cc").textContent.trim());
      gz = new Uint8Array(s.length);
      for (let i = 0; i < s.length; i++) gz[i] = s.charCodeAt(i);
    }
    return gz;
  }
  function spawn() {
    if (typeof Worker !== "function") throw new Error("this browser has no Web Workers");
    if (typeof WebAssembly !== "object") throw new Error("this browser has no WebAssembly");
    const url = URL.createObjectURL(new Blob([document.getElementById("cc-worker").textContent], { type: "text/javascript" }));
    const w = new Worker(url);
    const copy = bundle().slice().buffer;
    w.postMessage({ type: "load", manifest: JSON.parse(document.getElementById("cc-manifest").textContent), gz: copy }, [copy]);
    return { w, url, ready: false };
  }
  function end() {
    if (live) { live.w.terminate(); URL.revokeObjectURL(live.url); live = null; }
  }

  // One worker runs one program at a time, so checks queue: a paper's marking checks its
  // boxes in the background while a review may run a card (B6).
  let queue = Promise.resolve();
  function run(opts) {
    const p = queue.then(() => runOne(opts));
    queue = p.catch(() => {});
    return p;
  }
  function runOne({ src, stdin = "", args = [], ms = 3000 }) {
    const t0 = performance.now();
    const done = r => Object.assign({ out: "", err: "", code: null }, r, { ms: Math.round(performance.now() - t0) });
    if (broken) return Promise.resolve(done({ phase: "unavailable", err: broken }));
    try { if (!live) live = spawn(); } catch (e) { broken = e.message || String(e); return Promise.resolve(done({ phase: "unavailable", err: broken })); }
    const cur = live, w = cur.w;
    return new Promise(resolve => {
      let timer = cur.ready ? setTimeout(stuck, COMPILE_MS) : setTimeout(() => fail("the compiler did not start in 20 s"), START_MS);
      function finish(r) {
        clearTimeout(timer);
        w.onmessage = w.onerror = null;
        resolve(done(r));
      }
      function fail(why) { broken = why; end(); finish({ phase: "unavailable", err: why }); }
      function stuck() { end(); finish({ phase: "compile", err: `The compiler gave up on this program after ${COMPILE_MS / 1000} s.` }); }
      w.onmessage = ({ data: d }) => {
        if (d.type === "loaded") {
          cur.ready = true;
          clearTimeout(timer);
          timer = setTimeout(stuck, COMPILE_MS);
        } else if (d.type === "started") {
          clearTimeout(timer);
          timer = setTimeout(() => { end(); finish({ phase: "timeout", err: `Stopped after ${ms / 1000} s` }); }, ms);
        } else if (d.type === "done") finish(d);
        else if (d.type === "failed") fail(d.err);
      };
      w.onerror = e => fail(e.message || "the compiler's worker failed");
      w.postMessage({ type: "run", src, stdin, args });
    });
  }

  window.Drill.cc = { run, get broken() { return broken; } };
})();
