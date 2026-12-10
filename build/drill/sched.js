/* ==========================================================================
   C DRILL · SCHEDULER
   · dayIndex   local day number; a day starts at DAY_START_HOUR, never UTC
   · card       a fresh card
   · review     binary SM-2, the same rule cuolingo.html uses
   · queue      due today, interleaved, capped, backlog counted
   · forecast   due counts for the next n days
   · stubborn   cards repetition alone is not fixing
   Namespace: window.Drill.sched — and module.exports under node, because
   sched.test.js runs this exact file. The rule that is tested is the rule
   that ships.
   ========================================================================== */
(function (root) {
  "use strict";
  var EASE_START = 2.5, EASE_FLOOR = 1.3, EASE_CAP = 3.0;
  // A review at 01:00 belongs to the evening before it, not to tomorrow.
  var DAY_START_HOUR = 4;
  // About 19 minutes at ~45 s a card. An estimate: out and code cards take
  // 30-90 s, mcq about 15 s. Not measured.
  var CAP = 25;
  // Misses after which the card points back at its lesson.
  var STUBBORN = 4;

  function dayIndex(now) {
    var d = new Date(now - DAY_START_HOUR * 3600000);
    return Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
  }
  function card() { return { reps: 0, ease: EASE_START, interval: 0, due: 0, lapses: 0, last: null }; }

  // Binary, not the 0-5 grade: one honest decision per card, no guess at
  // "how hard was it". toFixed stops 2.5 + 0.1 drifting to 2.6000000000000001.
  function review(c, ok, today) {
    if (ok) {
      c.interval = c.reps === 0 ? 1 : c.reps === 1 ? 6 : Math.max(1, Math.round(c.interval * c.ease));
      c.reps += 1;
      c.ease = Math.min(EASE_CAP, +(c.ease + 0.1).toFixed(2));
    } else {
      c.reps = 0; c.interval = 1; c.lapses += 1;
      c.ease = Math.max(EASE_FLOOR, +(c.ease - 0.2).toFixed(2));
    }
    c.due = today + c.interval;
    c.last = today;
    return c;
  }

  // Cards learned together fall due together. A per-day hash spreads them,
  // so one round's cards do not arrive as a block. Same day, same order.
  function mix(id, today) {
    var h = today | 0;
    for (var i = 0; i < id.length; i++) h = (h * 31 + id.charCodeAt(i)) | 0;
    return h;
  }
  function queue(cards, ids, today) {
    var due = ids.filter(function (id) { return cards[id] && cards[id].due <= today; });
    due.sort(function (a, b) { return (cards[a].due - cards[b].due) || (mix(a, today) - mix(b, today)); });
    return { list: due.slice(0, CAP), backlog: Math.max(0, due.length - CAP) };
  }
  function forecast(cards, ids, today, n) {
    var out = [];
    for (var i = 0; i < n; i++) out.push(0);
    ids.forEach(function (id) {
      var c = cards[id];
      if (!c) return;
      var k = Math.max(0, c.due - today);   // overdue counts as today
      if (k < n) out[k] += 1;
    });
    return out;
  }
  function stubborn(cards, ids) {
    return ids.filter(function (id) { return cards[id] && cards[id].lapses >= STUBBORN; });
  }

  var api = { dayIndex: dayIndex, card: card, review: review, queue: queue,
              forecast: forecast, stubborn: stubborn, CAP: CAP, STUBBORN: STUBBORN };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else { root.Drill = root.Drill || {}; root.Drill.sched = api; }
})(this);
