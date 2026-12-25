  /* ---- the teacher (PLAN-c-teacher.md) ----------------------------------
     The Learn tab as one tall page. The lesson's own HTML is the only source: this
     hides each printed output until you predict it, and holds the rest of that idea
     under it.
     · stop     a code cell with an output, or a "check yourself" question
     · opened   state.read = {idea id: how many of its stops are open}. A state without
                it reads as none opened, so it needs no migration, and an older copy of
                this page keeps it untouched
     · cards    an idea's cards run in the session engine at its end, so a first answer
                schedules a card exactly as the Quiz tab does, and a scheduled card is
                practice here too
     A prediction moves no schedule and is not in the accuracy table. */
  const TICK = { ok: "Right", no: "Not this time", seen: "Here is the answer", self: "Compare it with yours" };
  function readMap() {
    if (!state.read || typeof state.read !== "object" || Array.isArray(state.read)) state.read = {};
    return state.read;
  }
  function teach(r, pane) {
    const notes = $(".notes", pane), secs = [...notes.querySelectorAll("section.idea[data-idea]")];
    notes.classList.add("teach");
    const own = {}, list = secs.map(s => s.dataset.idea);
    r.items.forEach(id => { const k = D.items[id].see; (own[list.includes(k) ? k : list[list.length - 1]] ||= []).push(id); });
    const ideas = secs.map(sec => lesson(sec, own[sec.dataset.idea] || []));

    const map = $(".lesson-map", notes);
    map.insertAdjacentHTML("afterend", `<ul class="hues" aria-label="What each colour means"><li class="h-turn">Your turn</li><li class="h-code">C code</li>${$(".rule", notes) ? `<li class="h-rule">The rule to keep</li>` : ""}<li class="h-ok">Right, or done</li><li class="h-no">Missed</li></ul>`);
    map.querySelectorAll("button.goto").forEach((b, i) => { b.innerHTML = `<b>${i + 1}</b><span>${b.innerHTML}</span><small></small>`; });
    counts();

    function counts() {
      ideas.forEach((x, i) => {
        const n = x.open() + x.cards.filter(id => state.cards[id]).length, all = x.stops + x.cards.length;
        const cls = !all ? "" : n >= all ? "done" : n ? "part" : "", b = map.querySelectorAll("button.goto")[i];
        [b, x.sec].forEach(el => { el.classList.remove("done", "part"); if (cls) el.classList.add(cls); });
        $("small", b).textContent = !all ? "Read only" : n >= all ? "Done" : `${n} of ${all}`;
      });
    }

    function lesson(sec, cards) {
      const id = sec.dataset.idea, body = $(":scope > .t", sec) || sec, h3 = $(":scope > h3", sec), fig = $(":scope > .p", sec);
      const m = /^(\d+)\.\s*([\s\S]*)$/.exec(h3.innerHTML);
      if (m) h3.innerHTML = `<b${m[1].length < 2 ? ' class="z"' : ""}>${m[1]}</b><span>${m[2]}</span>`;
      const parts = [...body.querySelectorAll(":scope > h4.part")];
      parts.forEach(h => h.classList.add({ "The machine": "p-machine", "The C": "p-code", "The rule": "p-rule" }[h.textContent] || "p-code"));
      // The machine sits under the words that describe it, before the C.
      if (fig) { const c = parts.find(h => h.classList.contains("p-code")); c ? c.before(fig) : body.append(fig); }
      const rule = parts.find(h => h.classList.contains("p-rule"));
      if (rule) {
        const box = document.createElement("div"); box.className = "rule"; rule.before(box); box.append(rule);
        while (box.nextElementSibling && !box.nextElementSibling.matches("h4, h5, pre, details")) box.append(box.nextElementSibling);
      }
      const stops = [];
      [...body.children].forEach(el => {
        if (el.matches("pre.code")) {
          const hid = [];
          let n = el.nextElementSibling;
          while (n && n.matches("pre.out, details.read")) { hid.push(n); n = n.nextElementSibling; }
          const outs = hid.filter(x => x.matches("pre.out"));
          if (outs.length) stops.push(stop(el, hid, outs, outs.map(o => normOut(o.textContent)).join("\n")));
        } else if (el.matches("details.check")) stops.push(stop(el, null, null, null));
      });
      const more = document.createElement("p"); more.className = "held";
      body.append(more);
      const host = document.createElement("div"); host.className = "quizhost";
      if (cards.length) body.append(host);
      const flow = [...body.children].filter(x => x !== more);
      const open = () => Math.min(Math.max(0, Math.floor(+readMap()[id] || 0)), stops.length);
      const x = { sec, cards, stops: stops.length, open };
      stops.slice(0, open()).forEach(s => s.show("was"));
      hold();
      if (cards.length) offer();
      return x;

      function hold() {
        const at = stops.findIndex(s => !s.done), from = at < 0 ? flow.length : flow.indexOf(stops[at].box) + 1;
        flow.forEach((el, i) => { el.hidden = i >= from; });
        more.hidden = at < 0;
        const left = stops.length - at - 1;
        more.textContent = left ? `The rest of this idea opens when you answer. ${left} more question${left === 1 ? "" : "s"} after this one.`
          : cards.length ? `The rest of this idea opens when you answer, then its quiz.` : "The rest of this idea opens when you answer.";
      }

      function stop(el, hid, outs, want) {
        const box = document.createElement("div"), asks = want === null, me = { box, done: false };
        const rows = asks ? 2 : want.split("\n").length, q = asks ? $("summary", el).innerHTML : "What does this print, exactly?";
        box.className = "turn";
        el.before(box);
        box.innerHTML = `<p class="ask"><b>Your turn</b><span>${q}</span></p><div class="in"></div>`;
        const inn = $(".in", box);
        if (!asks) inn.append(el);
        inn.insertAdjacentHTML("beforeend", `<label class="fld"><span class="lbl">${asks ? "Your answer" : "Your prediction"}</span><textarea rows="${rows}" spellcheck="false" autocapitalize="off" autocomplete="off"></textarea></label>
          <div class="row"><button class="btn" type="button" data-t="check" disabled>${asks ? "Show the answer" : "Check"}</button><button class="btn ghost" type="button" data-t="skip">I don’t know</button></div>
          <p class="said" tabindex="-1" hidden></p><div class="ans" hidden></div>`);
        const ans = $(".ans", inn), box1 = $("textarea", inn), row = $(".row", inn), said = $(".said", inn);
        if (asks) { [...el.childNodes].forEach(n => { if (n.nodeName !== "SUMMARY") ans.append(n); }); el.remove(); }
        // What it printed comes first, then the reading of each line.
        else [...outs, ...hid.filter(n => !outs.includes(n))].forEach(n => { if (n.matches("details")) n.open = true; ans.append(n); });
        me.show = how => {
          me.done = true;
          box.classList.add(how === "ok" ? "ok" : how === "no" ? "no" : "seen");
          row.hidden = true; ans.hidden = false; box1.readOnly = true;
          if (!box1.value.trim()) $(".fld", inn).hidden = true;
          if (how !== "was") { said.hidden = false; said.textContent = (how === "ok" ? "✓ " : how === "no" ? "✗ " : "") + TICK[how]; }
          $(".ask b", box).textContent = how === "was" ? "Answered" : "Your turn";
        };
        const settle = how => {
          if (me.done) return;
          me.show(how);
          readMap()[id] = Math.max(open(), stops.filter(s => s.done).length); save();
          hold(); counts();
          said.focus({ preventScroll: true });
          // The idea's last question opens its quiz, unless you are in the middle of another one.
          if (cards.length && stops.every(s => s.done) && cards.some(c => !state.cards[c]) && !(session && session.key)) { start(); said.focus({ preventScroll: true }); }
        };
        const check = () => { if (box1.value.trim()) settle(asks ? "self" : normOut(box1.value) === want ? "ok" : "no"); };
        box1.addEventListener("input", () => { $("[data-t=check]", row).disabled = !box1.value.trim(); });
        box1.addEventListener("keydown", e => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey || (!asks && rows === 1))) { e.preventDefault(); check(); } });
        $("[data-t=check]", row).onclick = check;
        $("[data-t=skip]", row).onclick = () => settle("seen");
        return me;
      }

      // One session runs at a time, as everywhere in the drill: opening this one closes the other.
      function offer(note) {
        const left = cards.filter(c => !state.cards[c]), n = left.length || cards.length;
        host.innerHTML = `<p class="ask${left.length ? "" : " done"}"><b>Quiz</b><span>${left.length ? plural(n, "card") + " on this idea" : cards.length === 1 ? "This idea’s card is scheduled" : `All ${n} cards on this idea are scheduled`}</span></p>
          <div class="in">${note || ""}<p class="src">${left.length ? "Your first answer schedules each card for review tomorrow." : "Going again is practice. Only Review moves them now."}</p>
          <div class="row"><button class="btn${left.length ? "" : " ghost"}" type="button">${left.length ? "Start" : "Practise again"}</button></div></div>`;
        host.offer = offer;
        $(".btn", host).onclick = () => start(true);
      }
      // The session hears every key on the page. One pressed in the lesson is the lesson's own: an
      // Enter there must not answer the open card. A number is meant for the card, so it moves you
      // into the quiz and counts. The event itself goes on: the machines' levers listen for it too.
      function guard(ses, inn) {
        let key = ses.key;
        const mine = e => {
          const t = e.target;
          if (!notes.contains(t) || t.closest(".quizhost")) return key(e);
          if (!/^[1-9]$/.test(e.key) || t.closest("textarea, input, select, button, summary, a, svg")) return;
          inn.tabIndex = -1; inn.focus({ preventScroll: true }); key(e);
        };
        Object.defineProperty(ses, "key", { get: () => key && mine, set: k => { key = k; } });
      }
      function start(byHand) {
        notes.querySelectorAll(".quizhost.on").forEach(h => { if (h !== host) { h.classList.remove("on"); h.offer(); } });
        const left = cards.filter(c => !state.cards[c]), ids = left.length ? left : cards.slice();
        host.classList.add("on");
        host.innerHTML = `<p class="ask"><b>Quiz</b><span>${plural(ids.length, "card")} on this idea</span></p><div class="in"></div>`;
        runSession("round", ids, $(".in", host), Object.assign({}, r, { after: st => {
          host.classList.remove("on");
          if (r.items.every(c => state.cards[c])) { state.rounds[r.id] = Object.assign(state.rounds[r.id] || {}, { learned: true }); save(); renderNav(); }
          offer(`<p class="said">${st.firstOK} of ${st.first} right first time</p>`); counts();
          $(".said", host).tabIndex = -1; $(".said", host).focus({ preventScroll: true });
        } }));
        guard(session, $(".in", host));
        if (byHand) { const f = $("input, textarea, .opt", host); if (f) f.focus({ preventScroll: true }); }
      }
    }
    // A card's first answer is saved mid-session, so the list follows each answer, not each session.
    notes.addEventListener("click", e => { if (e.target.closest(".quizhost")) setTimeout(counts); });
    notes.addEventListener("keyup", e => { if (e.target.closest(".quizhost")) counts(); });
  }
  // The rounds sit under the page, so one button at the top goes to them.
  $("#nav-day").insertAdjacentHTML("afterend", `<button class="btn ghost" id="toRounds" type="button">All rounds</button>`);
  $("#toRounds").onclick = () => { const l = $("#nav-rounds"); l.scrollIntoView({ block: "start" }); const b = $(".navbtn", l); if (b) b.focus({ preventScroll: true }); };
