/* ==========================================================================
   C DRILL · MACHINES
   · apply    a state onto a plate: every [data-k] part back to its neutral
              class, text and style, then what the state names
   · pick     one recorded run per option button
   · frames   a recorded run, walked with Step, Back and Reset
   · levers   switches the reader flips; Machines.fn computes what the lamps
              show. verify_drill.py runs each function under node over every
              input and compares it with the plate's C proof. A counter plate
              adds +1 and -1, which set the levers to the function's own
              `up` and `down`: numbers that are part of the checked line
   Every other number on a plate was recorded at build time from a real run
   (build/gen_plates.py); this file only replays it. One delegated click
   listener and one keydown listener serve every plate, so a lesson rendered
   with innerHTML needs only Machines.init(root).
   Namespace: window.Machines, and module.exports under node.
   ========================================================================== */
(function (root) {
  "use strict";

  // A lever function takes the levers' bits, first lever first, and returns
  // {line, st}: `line` is what the plate's C proof prints for the same input,
  // `st` is the state to show. Inputs run 0 .. 2^n - 1, first lever highest.
  function levers(n, f) { f.n = n; return f; }
  function hex(n) { return n.toString(16).toUpperCase(); }
  function bitsOf(v, n) { var b = []; for (var i = n - 1; i >= 0; i--) b.push((v >> i) & 1); return b; }
  // Lamp i, its dust and its bit digit follow lever i.
  function lamps(b, st) {
    for (var i = 0; i < b.length; i++) {
      st["l" + i] = { c: b[i] ? "on" : "" };
      st["d" + i] = { c: b[i] ? "on" : "" };
      st["b" + i] = { t: b[i] ? "1" : "0" };
    }
    return st;
  }

  var fn = {
    // One byte: eight levers worth 128 down to 1. C prints n as %d, as %X,
    // and as a signed char, which reads past 127 as n - 256.
    byte: levers(8, function (b) {
      var n = 0, terms = [], st = {};
      for (var i = 0; i < 8; i++) {
        var v = 1 << (7 - i);
        if (b[i]) { n += v; terms.push(v); }
        st["l" + i] = { c: b[i] ? "on" : "" };
        st["d" + i] = { c: b[i] ? "on" : "" };
        st["b" + i] = { t: b[i] ? "1" : "0" };
      }
      var signed = n > 127 ? n - 256 : n;
      st.sum = { t: (terms.length ? terms.join(" + ") : "no lamp lit") + " = " + n };
      st.decl = { t: "unsigned char n = " + n + ";" };
      st.dec = { t: String(n) };
      st.hex = { t: hex(n) };
      st.signed = { t: String(signed) };
      return { line: n + " " + hex(n) + " " + signed, st: st };
    }),

    // Two groups of four levers, one hex digit each: the first group counts
    // sixteens, the second ones, and each is worth 8, 4, 2, 1 inside itself.
    // C prints n, then n >> 4 and n & 15 with %X.
    nibble: levers(8, function (b) {
      var hi = 8 * b[0] + 4 * b[1] + 2 * b[2] + b[3], lo = 8 * b[4] + 4 * b[5] + 2 * b[6] + b[7], n = hi * 16 + lo;
      var st = lamps(b, {});
      st.hi = { t: hex(hi) + " = " + hi };
      st.lo = { t: hex(lo) + " = " + lo };
      st.sum = { t: "0x" + hex(hi) + hex(lo) + " = " + hi + " \u00d7 16 + " + lo + " = " + n };
      return { line: n + " " + hex(hi) + " " + hex(lo), st: st };
    }),

    // Eight lamps read two ways. An unsigned char reads them as 0 to 255; a
    // signed char reads the first lamp as -128, so from 128 up the same bits
    // read n - 256. +1 and -1 store back into an unsigned char, which wraps.
    count: levers(8, function (b) {
      var n = 0;
      for (var i = 0; i < 8; i++) n = n * 2 + b[i];
      var s = n > 127 ? n - 256 : n, up = (n + 1) % 256, down = (n + 255) % 256, st = lamps(b, {});
      st.u = { t: String(n) };
      st.s = { t: String(s) };
      st.up = { t: String(up) };
      st.down = { t: String(down) };
      return { line: n + " " + s + " " + up + " " + down, st: st, up: bitsOf(up, 8), down: bitsOf(down, 8) };
    }),

    // Two levers, A and B, into three gates. C's &&, || and ! give exactly 1
    // or 0. C prints a, b, a && b, a || b and !a.
    logic: levers(2, function (b) {
      var a = b[0], c = b[1], out = { and: a && c ? 1 : 0, or: a || c ? 1 : 0, not: a ? 0 : 1 }, st = {};
      st.va = { t: String(a) };
      st.vb = { t: String(c) };
      for (var g in out) {
        st[g] = { c: out[g] ? "on" : "" };
        st["d" + g] = { c: out[g] ? "on" : "" };
        st["r" + g] = { t: String(out[g]) };
      }
      return { line: a + " " + c + " " + out.and + " " + out.or + " " + out.not, st: st };
    }),

    // Two 4-bit numbers: a on the first four levers, b on the last four, each
    // worth 8, 4, 2, 1. Three rows of lamps show a & b, a | b and a ^ b bit by
    // bit. C prints a, b, a & b, a | b, a ^ b, ~a, a << 1 and a >> 1.
    // One lever, two lessons. r04.if reads it as temp > 100: C sets temp to 104
    // or 96 and runs the lesson's if with braces and without. r04.ifelse reads it
    // as num % 2 == 0: num is 4 or 5, and an if-else picks a branch. The table
    // line: temp, temp > 100, then for each if whether its printf ran and
    // emergency's value, then num, num % 2 == 0, and which branch ran.
    gate: levers(1, function (b) {
      var c = b[0], temp = c ? 104 : 96, hot = c, said1 = hot, e1 = hot, said2 = hot, e2 = 1;
      var num = c ? 4 : 5, isEven = c, even = isEven, odd = 1 - isEven;
      var on = function (v) { return { c: v ? "on" : "" }; };
      var printed = function (s, e) { return { t: (s ? "Emergency\n" : "") + "emergency=" + e + "\n" }; };
      var st = {
        tv: { t: "temp = " + temp }, cl: on(hot), cr: on(hot),
        p1: on(hot), q1: on(!hot), a1: on(said1), b1: on(e1), o1: printed(said1, e1),
        p2: on(hot), q2: on(!hot), a2: on(said2), b2: on(e2), o2: printed(said2, e2),
        nv: { t: "num = " + num }, de: on(isEven), dt: on(isEven), tq: on(!isEven), dq: on(!isEven),
        le: on(even), ln: on(odd), L2: { c: even ? "now" : "" }, L4: { c: odd ? "now" : "" },
        out: { t: num + (even ? " is even\n" : " is odd\n") }
      };
      return { line: [temp, hot, said1, e1, said2, e2, num, isEven, even, odd].join(" "), st: st };
    }),

    bits: levers(8, function (b) {
      var a = 8 * b[0] + 4 * b[1] + 2 * b[2] + b[3], c = 8 * b[4] + 4 * b[5] + 2 * b[6] + b[7];
      var rows = { n: a & c, o: a | c, x: a ^ c }, st = {};
      for (var r in rows) {
        var bits = bitsOf(rows[r], 4);
        for (var i = 0; i < 4; i++) st[r + i] = { c: bits[i] ? "on" : "" };
        st[r + "v"] = { t: "= " + rows[r] };
      }
      st.av = { t: "= " + a };
      st.bv = { t: "= " + c };
      st.na = { t: String(~a) };
      st.sl = { t: String(a << 1) };
      st.sr = { t: String(a >> 1) };
      return { line: [a, c, rows.n, rows.o, rows.x, ~a, a << 1, a >> 1].join(" "), st: st };
    })
  };

  function apply(fig, st) {
    fig.querySelectorAll("[data-k]").forEach(function (e) {
      var s = st[e.getAttribute("data-k")] || {};
      e.setAttribute("class", ((e.getAttribute("data-base") || "") + " " + (s.c || "")).trim());
      if (e.hasAttribute("data-text")) e.textContent = s.t != null ? s.t : e.getAttribute("data-text");
      if (e.hasAttribute("data-style")) {
        var css = s.s != null ? s.s : e.getAttribute("data-style");
        if (css) e.setAttribute("style", css); else e.removeAttribute("style");
      }
      if (e.getAttribute("role") === "switch") e.setAttribute("aria-checked", /\bon\b/.test(s.c || "") ? "true" : "false");
    });
  }

  function spec(fig) { return JSON.parse(fig.querySelector("script.states").textContent); }

  function show(fig, key) {
    var sp = spec(fig);
    apply(fig, sp.states[key] || {});
    fig.setAttribute("data-at", key);
    fig.querySelectorAll('[data-act="pick"]').forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-v") === key ? "true" : "false");
    });
    var i = sp.order.indexOf(key), n = sp.order.length - 1, pos = fig.querySelector(".pos");
    if (pos) pos.textContent = "Step " + i + " of " + n;
    var back = fig.querySelector('[data-act="back"]'), step = fig.querySelector('[data-act="step"]');
    if (back) back.disabled = i <= 0;
    if (step) step.disabled = i >= n;
  }

  function walk(fig, d) {
    var sp = spec(fig), i = sp.order.indexOf(fig.getAttribute("data-at"));
    show(fig, sp.order[Math.max(0, Math.min(sp.order.length - 1, i + d))]);
  }

  // The levers are the input: their aria-checked, in document order.
  function leversOf(fig) { return Array.prototype.slice.call(fig.querySelectorAll(".lever")); }
  function bits(fig) { return leversOf(fig).map(function (l) { return l.getAttribute("aria-checked") === "true" ? 1 : 0; }); }
  function set(fig, b) { leversOf(fig).forEach(function (l, i) { l.setAttribute("aria-checked", b[i] ? "true" : "false"); }); }

  function compute(fig) {
    var b = bits(fig), st = fn[fig.getAttribute("data-fn")](b).st;
    leversOf(fig).forEach(function (l, i) { st[l.getAttribute("data-k")] = { c: b[i] ? "on" : "" }; });
    apply(fig, st);
  }

  function flip(lv) {
    lv.setAttribute("aria-checked", lv.getAttribute("aria-checked") === "true" ? "false" : "true");
    compute(lv.closest(".plate"));
  }

  function init(scope) {
    (scope || document).querySelectorAll("figure.plate").forEach(function (fig) {
      var kind = fig.getAttribute("data-kind");
      if (kind === "levers") compute(fig);
      else if (kind === "pick" || kind === "frames") show(fig, spec(fig).start);
    });
  }

  var api = { init: init, show: show, apply: apply, fn: fn };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }
  root.Machines = api;

  document.addEventListener("click", function (ev) {
    var lv = ev.target.closest(".plate .lever");
    if (lv) { flip(lv); return; }
    var b = ev.target.closest(".plate [data-act]");
    if (!b) return;
    var fig = b.closest(".plate"), act = b.getAttribute("data-act");
    if (act === "pick") show(fig, b.getAttribute("data-v"));
    else if (act === "step") walk(fig, 1);
    else if (act === "back") walk(fig, -1);
    else if (act === "reset") show(fig, spec(fig).start);
    else if (act === "clear" || act === "fill") {
      set(fig, leversOf(fig).map(function () { return act === "fill" ? 1 : 0; }));
      compute(fig);
    } else if (act === "inc" || act === "dec") {
      set(fig, fn[fig.getAttribute("data-fn")](bits(fig))[act === "inc" ? "up" : "down"]);
      compute(fig);
    }
  });
  document.addEventListener("keydown", function (ev) {
    var lv = ev.target.closest && ev.target.closest(".plate .lever");
    if (lv && (ev.key === " " || ev.key === "Enter")) { ev.preventDefault(); flip(lv); }
  });
})(this);
