"""
MOCKS · DS DRILL
Two timed papers for CSD102, built only from the drill's own cards (PLAN-ds-drill.md
B5, D4). A paper here lists card ids by section; build_drill.py turns each card into
a question with its text, code, explanation and answer, so a paper asks nothing that
drill_ds.py has not proved under gcc and clang.

  · M1   60 minutes, 30 marks, rounds 1-7 and 13-15 (one AVL, one heap and one
         dynamic-programming question): the Quiz 3 practice papers' shape
         (CSD102/digest/papers-quiz.md, section 1). Quiz 1 and 2 ask one option
         plus a sentence of reason; a reason cannot be marked by the page, so M1
         takes Quiz 3's choose-all section A instead.
  · M2   120 minutes, 45 marks, rounds 1-15: the end-semester practice papers'
         shape (papers-endsem.md), with a code bank: the programs sit before the
         questions under four-digit snippet numbers.

Marking, as the papers print it:
  · mcq     one option, its marks or 0
  · multi   1.5 marks only when the ticked boxes are exactly the right set; one box
            off is 0 (MR-B)
  · fixline two boxes: the wrong line (1) and the line corrected (1); a corrected
            line counts only under the right line (MR-C)
  · out     one box: the exact output, or COMPILE ERROR and the line, or RUNTIME
            ERROR, the line and what printed before the crash; no part marks (MR-D)
  · code    one box per card, marked by running it against the card's test

Where a section differs from the paper it models, the section says so:
  · The papers' fill-the-blank boxes (Quiz C, End-sem E) are single expressions.
    This drill has no blank cards, so those sections ask short code cards, two to
    eight lines each, 1 mark a card. That is more writing per mark than the exam.
  · Quiz E asks field values on a drawn state. M1's E asks a two-line output, one
    box per line.

A section is (letter, its marking rule, marks per question, card ids[, "split"]).
"split" gives an out card one 1-mark box per output line. Question ids are derived
from the card ids (m1.r03-drop-head), so a sitting's saved answers survive a rebuild.
A card asked in M1 is not asked in M2.

What a score means: a self-test on the drill's own cards, many of which you have
seen in Review. It is the exam's shape and marking, not a prediction of your mark.
"""

from __future__ import annotations

_M1_ROUNDS = ["r01", "r02", "r03", "r04", "r05", "r06", "r07", "r13", "r14", "r15"]

MOCKS = [
    {
        "id": "m1", "title": "Quiz", "mins": 60, "marks": 30, "rounds": _M1_ROUNDS,
        "model": "a paper in the shape of the CSD102 Quiz 3 practice papers, on rounds 1-7 and 13-15",
        "sections": [
            ("A", "choose all that apply, 1.5 marks each, all boxes exact or 0", 1.5,
             ["r01.exactly-n", "r02.walks", "r03.pop-bodies", "r04.unlink-half",
              "r05.cq-facts", "r06.orders-true", "r07.rule-true", "r13.del-claims"]),
            ("B", "the output, or the error and its line, 2 marks each", 2,
             ["r03.drop-head", "r14.sort-passes", "r02.dot-on-pointer", "r04.pop-to-empty"]),
            ("C", "short code, 1 mark each, marked by running it", 1,
             ["r02.count-cells", "r15.code-ways", "r01.halvings", "r04.unlink"]),
            ("D", "one wrong line: 1 mark for the line, 1 for the line corrected", 2,
             ["r03.fix-put-at", "r07.fix-find-side"]),
            ("E", "one box per output line, 1 mark each", 2,
             ["r07.add-trace"], "split"),
        ],
    },
    {
        "id": "m2", "title": "End-semester", "mins": 120, "marks": 45, "bank": True,
        "rounds": _M1_ROUNDS + ["r08", "r09", "r10", "r11", "r12"],
        "model": "a paper in the shape of the three CSD102 end-semester practice papers, on rounds 1-15",
        "sections": [
            ("A", "choose one, 1 mark each", 1,
             ["r04.walk-count", "r05.postfix-val", "r06.rebuild-post", "r07.preorder-valid",
              "r08.degree-list", "r09.prim-third", "r10.flag-passes", "r11.pivot-median",
              "r12.slot-linear", "r13.del-flat"]),
            ("B", "choose all that apply, 1.5 marks each, all boxes exact or 0", 1.5,
             ["r04.ring-facts", "r06.shape", "r07.walk-claims", "r08.dfs-claims",
              "r09.dijkstra-claims", "r14.heap-facts", "r11.partition-trace", "r12.probe-claims"]),
            ("C", "one wrong line: 1 mark for the line, 1 for the line corrected", 2,
             ["r05.cq-wrap", "r07.fix-range-count", "r09.fix-relax", "r15.fix-memo-store"]),
            ("D", "the output, or the error and its line, 2 marks each", 2,
             ["r06.pre-guard", "r08.bfs-levels"]),
            ("E", "short code, 1 mark each, marked by running it", 1,
             ["r01.powers", "r02.last-val", "r03.write-push", "r04.add-back", "r05.enqueue",
              "r06.code-height", "r08.code-degree", "r09.code-pick-min", "r11.code-merge-sort",
              "r12.code-slot-of", "r12.code-put-front"]),
        ],
    },
]

if __name__ == "__main__":
    # The one rule the build cannot see: no card is asked in both papers.
    asked = [c for p in MOCKS for s in p["sections"] for c in s[3]]
    dup = sorted({c for c in asked if asked.count(c) > 1})
    assert not dup, f"asked twice: {dup}"
    print(f"mocks: {len(asked)} cards, none asked twice")
