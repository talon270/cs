// build/drill/sched.test.js · run: TZ=Asia/Kolkata node build/drill/sched.test.js
"use strict";
const assert = require("node:assert/strict");
const S = require("./sched.js");
const T = 20000;

// The day starts at 04:00 local: 03:59 still belongs to the day before.
const d = s => S.dayIndex(new Date(s).getTime());
assert.equal(d("2026-10-24T03:59:00"), d("2026-10-23T12:00:00"));
assert.equal(d("2026-10-24T04:00:00"), d("2026-10-23T12:00:00") + 1);

// The SM-2 ladder cuolingo uses: 1, 6, then x ease; a miss resets to 1 day.
const c = S.card(), seen = [];
for (const ok of [true, true, true, false, true]) { S.review(c, ok, T); seen.push([c.interval, c.ease]); }
assert.deepEqual(seen, [[1, 2.6], [6, 2.7], [16, 2.8], [1, 2.6], [1, 2.7]]);
assert.equal(c.lapses, 1);
assert.equal(c.due, T + 1);

// Ease never drops below 1.3, and has no float drift.
const f = S.card();
for (let i = 0; i < 10; i++) S.review(f, false, T);
assert.equal(f.ease, 1.3);

// Queue: capped at 25, backlog counted, not-due skipped, removed ids ignored.
const cards = {}, ids = [];
for (let i = 0; i < 30; i++) { ids.push("r01.q" + i); cards["r01.q" + i] = Object.assign(S.card(), { due: T }); }
cards["r01.later"] = Object.assign(S.card(), { due: T + 3 });
cards["r99.gone"] = Object.assign(S.card(), { due: T - 9 });   // in storage, no longer in content
ids.push("r01.later", "r01.unseen");                            // unseen: no card yet
const q = S.queue(cards, ids, T);
assert.equal(q.list.length, 25);
assert.equal(q.backlog, 5);
assert.ok(!q.list.includes("r01.later") && !q.list.includes("r99.gone"));
assert.deepEqual(S.queue(cards, ids, T).list, q.list);          // same order on reload
assert.deepEqual(S.forecast(cards, ids, T, 7), [30, 0, 0, 1, 0, 0, 0]);

// Four misses sends a card back to its lesson.
const s = S.card();
for (let i = 0; i < 4; i++) S.review(s, false, T);
assert.deepEqual(S.stubborn({ "r02.x": s, "r02.y": S.card() }, ["r02.x", "r02.y"]), ["r02.x"]);
console.log("sched: all checks passed");
