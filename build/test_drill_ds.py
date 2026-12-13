"""
TEST · DS DRILL CONTENT PROOF
Tests for drill_ds.py, written before it (PLAN-ds-drill.md B3).

  · copy      a card that shares 3 non-keyword tokens in a row with any file in
              CSD102/text fails; two shared tokens, or a keyword between them, pass
  · out       a plain answer, `fails: compile` + `line`, `fails: runtime` + `line` +
              `a` (what printed first): gcc and clang must both give it, and agree
  · multi     `proofs`, one per option: a missing proof, a proof that does not hold,
              or a right option proven by anything but what it prints, fails
  · fixline   the fix and every `alt` must give `expect`; `broken` must hold for the
              program as shown, and must not equal `expect`

The schema is the one PLAN-ds-drill.md B1 settled (proofs, fails, line, broken, alt);
an earlier draft (proof, COMPILE ERROR <n> in the answer, a `test` harness) is gone.

Run: python3 build/test_drill_ds.py (stdlib unittest; needs gcc and clang).
The seeded-copy tests read the real CSD102/text and skip when it is not on disk;
`drill_ds.check_all` does not skip, it fails (a check that cannot run is not a pass).
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drill_ds as D  # noqa: E402

REAL_TEXT = Path(__file__).resolve().parent.parent / "CSD102" / "text"

OK_PROG = """#include <stdio.h>
int main(void) {
    int s = 0;
    for (int i = 1; i <= 4; i++) s += i;
    printf("%d\\n", s);
    return 0;
}
"""
UNDECLARED = """#include <stdio.h>
int main(void) {
    int s = 3;
    printf("%d\\n", total);
    return 0;
}
"""
NULL_READ = """#include <stdio.h>
int main(void) {
    int *p = NULL;
    printf("start\\n");
    printf("%d\\n", *p);
    return 0;
}
"""
# Argument evaluation order is unspecified: gcc and clang print different lines,
# and neither compiler warns, so the build's -Werror does not hide the disagreement.
ORDER = """#include <stdio.h>
static int c;
static int f(void) { return ++c; }
int main(void) {
    printf("%d %d\\n", f(), f());
    return 0;
}
"""


class Copy(unittest.TestCase):
    LECTURE = {"lec.txt": "p = h;\n while (p != NULL) { cnt++; p = p->nxt; }\n return cnt;"}

    def faults(self, code: str) -> list[str]:
        return D.copy_faults("r00.x", dict(t="out", code=code, a=""), D.index_of(self.LECTURE))

    def test_three_shared_tokens_fail_and_name_the_file(self):
        msgs = self.faults("int g(void) { cnt++; p = p->nxt; }")
        self.assertEqual(len(msgs), 1, msgs)
        self.assertIn("lec.txt", msgs[0])
        self.assertIn("cnt p p", msgs[0])

    def test_two_shared_tokens_pass(self):
        self.assertEqual(self.faults("x = p->nxt;"), [])

    def test_a_keyword_in_the_run_breaks_it(self):
        # The lecture reads `p NULL cnt` across a brace, and `return cnt` ends in a keyword.
        self.assertEqual(self.faults("p != NULL; int cnt;"), [])

    def test_spacing_and_punctuation_do_not_hide_a_copy(self):
        self.assertTrue(self.faults("cnt ++ ;\n p   =  p -> nxt ;"))

    def test_only_code_fields_are_read(self):
        item = dict(t="mcq", q="p h while p NULL cnt", opts=["p h while", "a", "b", "c"], a=0)
        self.assertEqual(D.copy_faults("r00.x", item, D.index_of(self.LECTURE)), [])

    def test_include_lines_are_not_content(self):
        # Every C file opens with them; a card cannot be written without them.
        idx = D.index_of({"lec.c": "#include <stdio.h>\n#include <stdlib.h>\n# include <string.h>\n"})
        self.assertEqual(idx, {})
        self.assertEqual(D.copy_faults("r00.x", dict(t="out", code="#include <stdio.h>\nint a;"), idx), [])

    def test_copy_is_found_in_proofs_fix_and_alt(self):
        idx = D.index_of(self.LECTURE)
        copied = "cnt++; p = p->nxt;"
        for item in (dict(t="multi", proofs=[dict(code=copied, stdout="")]),
                     dict(t="fixline", fix=copied), dict(t="fixline", fix="x = 1;", alt=[copied]),
                     dict(t="mcq", proof=dict(code=copied, stdout=""))):
            self.assertEqual(len(D.copy_faults("r00.x", item, idx)), 1, item)

    def test_keywords_are_not_tokens(self):
        self.assertEqual(D.windows("int while return a b"), [])
        self.assertEqual(D.windows("a b c d"), [("a", "b", "c"), ("b", "c", "d")])


@unittest.skipUnless(REAL_TEXT.is_dir(), "CSD102/text is not on this machine")
class SeededCopy(unittest.TestCase):
    """One snippet taken from the real lecture text. It fails first; the same
    card with its names changed passes."""
    COPIED = """#include <stdio.h>
#include <stdlib.h>
struct Node { int data; struct Node* next; };
int main(void) {
    struct Node* n = (struct Node*) malloc(sizeof(struct Node));
    n->data = 7;
    n->next = NULL;
    printf("%d\\n", n->data);
    free(n);
    return 0;
}
"""
    REWORKED = """#include <stdio.h>
#include <stdlib.h>
struct Cell { int key; struct Cell *link; };
int main(void) {
    struct Cell *c = malloc(sizeof *c);
    c->key = 7;
    c->link = 0;
    printf("%d\\n", c->key);
    free(c);
    return 0;
}
"""

    def items(self, code: str) -> list[dict]:
        return [dict(id="r00.seed", t="out", code=code, a="7\n")]

    def test_the_copied_card_fails_the_copy_check(self):
        msgs = D.check_items(self.items(self.COPIED), D.corpus_index())
        self.assertEqual(len(msgs), 1, msgs)
        self.assertRegex(msgs[0], r"code shares '[^']+' with \S+;")
        self.assertNotIn("include", msgs[0])

    def test_the_reworked_card_passes_everything(self):
        self.assertEqual(D.check_items(self.items(self.REWORKED), D.corpus_index()), [])

    def test_the_real_corpus_is_indexed(self):
        self.assertGreater(len(D.corpus_index()), 50000)


PLAIN_OVERFLOW = """#include <stdio.h>
#include <limits.h>
static int add(int a, int b) { return a + b; }
int main(void) {
    printf("go\\n");
    printf("%d\\n", add(INT_MAX, 1));
    return 0;
}
"""


class Out(unittest.TestCase):
    def check(self, code: str, a: str, fails: str | None = None, line: int | None = None) -> list[str]:
        item = dict(t="out", code=code, a=a)
        if fails:
            item.update(fails=fails, line=line)
        return D.check_out("r00.t", item)

    def test_right_output_passes(self):
        self.assertEqual(self.check(OK_PROG, "10\n"), [])

    def test_wrong_output_fails(self):
        self.assertTrue(self.check(OK_PROG, "11\n"))

    def test_a_fragment_runs_in_the_prelude(self):
        self.assertEqual(self.check('int s = 2; printf("%d\\n", s * 3);', "6\n"), [])

    def test_gcc_and_clang_must_agree(self):
        # Whichever order the page claims, one compiler prints the other.
        self.assertTrue(self.check(ORDER, "1 2\n"))
        self.assertTrue(self.check(ORDER, "2 1\n"))

    def test_compile_error_on_the_named_line_passes(self):
        self.assertEqual(self.check(UNDECLARED, "", "compile", 4), [])

    def test_compile_error_on_another_line_fails(self):
        msgs = self.check(UNDECLARED, "", "compile", 3)
        self.assertTrue(any("line 4" in m for m in msgs), msgs)

    def test_a_program_that_compiles_is_not_a_compile_error(self):
        self.assertTrue(self.check(OK_PROG, "", "compile", 4))

    def test_a_compile_error_prints_nothing(self):
        self.assertTrue(self.check(UNDECLARED, "x\n", "compile", 4))

    def test_an_error_outcome_is_a_whole_program(self):
        # Line numbers are the ones shown; a fragment's would move into the prelude.
        self.assertTrue(self.check("int b = nope;", "", "compile", 1))
        self.assertTrue(self.check("int *p = NULL; printf(\"%d\", *p);", "", "runtime", 1))

    def test_an_outcome_is_compile_or_runtime(self):
        self.assertTrue(self.check(UNDECLARED, "", "link", 4))
        self.assertTrue(self.check(UNDECLARED, "", "compile", None))

    def test_runtime_error_with_the_output_before_it_passes(self):
        self.assertEqual(self.check(NULL_READ, "start\n", "runtime", 5), [])

    def test_runtime_error_before_any_output_has_an_empty_answer(self):
        code = NULL_READ.replace('    printf("start\\n");\n', "")
        self.assertEqual(self.check(code, "", "runtime", 4), [])

    def test_runtime_error_on_the_wrong_line_fails(self):
        msgs = self.check(NULL_READ, "start\n", "runtime", 4)
        self.assertTrue(any("line 5" in m for m in msgs), msgs)

    def test_runtime_error_with_the_wrong_output_fails(self):
        self.assertTrue(self.check(NULL_READ, "", "runtime", 5))

    def test_runtime_output_ends_in_a_newline(self):
        # A terminal shows every finished line; an answer with a bare tail is not what it shows.
        self.assertTrue(self.check(NULL_READ, "start", "runtime", 5))

    def test_a_clean_program_is_not_a_runtime_error(self):
        self.assertTrue(self.check(OK_PROG, "10\n", "runtime", 4))

    def test_a_fault_only_the_sanitizer_sees_is_not_a_runtime_error(self):
        # Signed overflow wraps in a plain build: the exam's machine prints, it does not die.
        msgs = self.check(PLAIN_OVERFLOW, "go\n", "runtime", 6)
        self.assertTrue(any("did not die" in m or "ran to the end" in m for m in msgs), msgs)


class Multi(unittest.TestCase):
    def item(self, **over) -> dict:
        ok, bad = dict(code=OK_PROG, stdout="10\n"), dict(code=UNDECLARED, error="total")
        base = dict(t="multi", q="Which hold?", opts=["a", "b", "c", "d"], a=[0, 2], proofs=[ok, bad, ok, bad])
        return dict(base, **over)

    def check(self, **over) -> list[str]:
        return D.check_multi("r00.m", self.item(**over))

    def test_every_option_proved_passes(self):
        self.assertEqual(self.check(), [])

    def test_a_proof_that_does_not_hold_names_its_option(self):
        proofs = self.item()["proofs"]
        proofs[3] = dict(code=OK_PROG, stdout="11\n")
        msgs = self.check(proofs=proofs)
        self.assertTrue(any("option 3" in m for m in msgs), msgs)

    def test_a_right_option_is_proved_by_what_it_prints(self):
        proofs = self.item()["proofs"]
        proofs[0] = dict(code=UNDECLARED, error="total")
        msgs = self.check(proofs=proofs)
        self.assertTrue(any("option 0" in m and "prints" in m for m in msgs), msgs)

    def test_a_wrong_option_may_be_proved_by_an_error_or_a_crash(self):
        proofs = self.item()["proofs"]
        proofs[3] = dict(code=NULL_READ, ub="null pointer")
        self.assertEqual(self.check(proofs=proofs), [])

    def test_one_proof_per_option(self):
        self.assertTrue(self.check(proofs=self.item()["proofs"][:3]))
        self.assertTrue(self.check(proofs=None))

    def test_the_old_key_is_not_read(self):
        old = self.item()
        old["proof"] = old.pop("proofs")
        self.assertTrue(D.check_multi("r00.m", old))

    def test_answer_is_a_list_of_valid_unique_indices(self):
        for a in ([], [4], [0, 0], 0, [-1]):
            self.assertTrue(self.check(a=a), a)

    def test_four_or_five_distinct_options(self):
        self.assertTrue(self.check(opts=["a", "b", "c"], proofs=self.item()["proofs"][:3]))
        self.assertTrue(self.check(opts=["a", "a", "c", "d"]))
        five = self.item()["proofs"] + [dict(code=OK_PROG, stdout="10\n")]
        self.assertEqual(self.check(opts=["a", "b", "c", "d", "e"], proofs=five), [])


class FixLine(unittest.TestCase):
    CODE = OK_PROG.replace("i <= 4", "i < 4")        # prints 6; line 4 is wrong
    FIX = "for (int i = 1; i <= 4; i++) s += i;"

    def item(self, **over) -> dict:
        return dict(dict(t="fixline", q="One line is wrong.", code=self.CODE, bad=4, fix=self.FIX,
                         expect="10\n", broken=dict(stdout="6\n")), **over)

    def check(self, **over) -> list[str]:
        item = self.item(**over)
        for k in [k for k, v in over.items() if v is None]:
            item.pop(k)
        return D.check_fixline("r00.f", item)

    def test_a_fix_that_gives_the_expected_output_passes(self):
        self.assertEqual(self.check(), [])

    def test_an_alt_that_gives_the_expected_output_passes(self):
        self.assertEqual(self.check(alt=["for (int i = 1; i < 5; i++) s += i;", "for (int i = 4; i > 0; i--) s += i;"]), [])

    def test_an_alt_that_does_not_is_named(self):
        msgs = self.check(alt=["for (int i = 1; i < 6; i++) s += i;"])
        self.assertTrue(any("alt" in m for m in msgs), msgs)

    def test_a_fix_that_still_gives_the_wrong_output_fails(self):
        msgs = self.check(fix="for (int i = 1; i <= 3; i++) s += i;")
        self.assertTrue(any("fix" in m for m in msgs), msgs)

    def test_broken_is_required(self):
        msgs = self.check(broken=None)
        self.assertTrue(any("broken" in m for m in msgs), msgs)

    def test_a_broken_proof_that_does_not_hold_fails(self):
        msgs = self.check(broken=dict(stdout="7\n"))
        self.assertTrue(any("as shown" in m for m in msgs), msgs)

    def test_a_program_that_already_works_has_no_bad_line(self):
        msgs = self.check(code=OK_PROG, fix="for (int i = 1; i < 5; i++) s += i;", broken=dict(stdout="10\n"))
        self.assertTrue(any("as shown" in m or "changes nothing" in m for m in msgs), msgs)

    def test_a_fix_equal_to_the_line_is_refused(self):
        self.assertTrue(self.check(fix=self.CODE.split("\n")[3].strip()))

    def test_bad_must_be_a_non_blank_line_of_the_code(self):
        for bad in (0, 99):
            self.assertTrue(self.check(bad=bad), bad)
        self.assertTrue(self.check(code=self.CODE.replace("int s = 0;", "int s = 0;\n"), bad=4))  # line 4 is now blank

    def test_the_code_is_a_whole_program(self):
        self.assertTrue(self.check(code="int s = 0;\nfor (int i = 1; i < 4; i++) s += i;\nprintf(\"%d\\n\", s);", bad=2))

    def test_a_fix_is_one_line(self):
        self.assertTrue(self.check(fix=self.FIX + "\n" + self.FIX))

    def test_a_bad_line_may_be_a_compile_error(self):
        code = OK_PROG.replace("s += i;", "s += k;")
        self.assertEqual(self.check(code=code, broken=dict(error="undeclared")), [])

    def test_a_compile_error_broken_proof_must_really_fail_to_compile(self):
        self.assertTrue(self.check(broken=dict(error="undeclared")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
