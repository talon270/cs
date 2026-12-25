"""Tests for check_teach.py: each seeds one fault and expects one problem."""
from __future__ import annotations

import unittest

import check_teach as T

CELL = '<pre class="code"><code>{}</code></pre>'


def lesson(prose_before: str, code: str, prose_after: str = "") -> str:
    return f'<h3 data-id="r01.a">1. A</h3><p>{prose_before}</p>' + CELL.format(code) + f"<p>{prose_after}</p>"


class Constructs(unittest.TestCase):
    def test_formats_normalise(self):
        want = {"%s", "%d", "width", "left-align", "zero-pad"}
        self.assertEqual(T.constructs('printf("%-6s|%02d", s, n);') & want, want)
        self.assertNotIn("%-6s", T.constructs('printf("%-6s", s);'))

    def test_precision_and_length_formats(self):
        got = T.constructs('printf("%.1f %llu %zu", x, a, b);')
        self.assertTrue({"%f", "precision", "%llu", "%zu"} <= got)
        self.assertNotIn("width", got)

    def test_comment_words_are_not_code(self):
        self.assertNotIn("free", T.constructs("x = 1; // free the node later"))
        self.assertNotIn("free", T.constructs("x = 1; /* free the\nnode */"))

    def test_slashes_inside_a_string_are_not_a_comment(self):
        self.assertIn("free", T.constructs('puts("http://x"); free(p);'))

    def test_cast_found_and_sizeof_is_not_a_cast(self):
        self.assertIn("(cast)", T.constructs("int k = (int)d;"))
        self.assertNotIn("(cast)", T.constructs("n = sizeof(int) * 2;"))


class Lessons(unittest.TestCase):
    def setUp(self):
        T.GLOSSARY = {}

    def test_unexplained_construct_fails(self):
        probs = T.check_notes("c", "r01", lesson("Nothing here.", "int k = (int)d;"), readings={"int k = (int)d;": "r"})
        self.assertTrue(any("(cast)" in p for p in probs))

    def test_explained_after_the_cell_in_the_same_idea_passes(self):
        probs = T.check_notes("c", "r01", lesson("", "int k = (int)d;", "A cast converts d to int."), readings={"int k = (int)d;": "r"})
        self.assertEqual(probs, [])

    def test_explained_in_a_later_idea_fails(self):
        notes = lesson("", "int k = (int)d;") + '<h3 data-id="r01.b">2. B</h3><p>A cast converts.</p>'
        probs = T.check_notes("c", "r01", notes, readings={"int k = (int)d;": "r"})
        self.assertTrue(any("(cast)" in p for p in probs))

    def test_a_reading_that_names_it_counts_as_prose(self):
        probs = T.check_notes("c", "r01", lesson("", "int k = (int)d;"), readings={"int k = (int)d;": "A cast turns d into an int."})
        self.assertEqual(probs, [])

    def test_missing_reading_fails(self):
        probs = T.check_notes("c", "r01", lesson("A cast converts.", "int k = (int)d;"), readings={})
        self.assertTrue(any("no reading" in p for p in probs))

    def test_format_width_passes_by_word_or_by_same_format_in_prose(self):
        code = 'printf("%-6s", s);'
        r = {code: "x"}
        base = "printf prints. The %s slot prints a string."
        bad = T.check_notes("c", "r01", lesson(base, code), r)
        self.assertTrue(any("width" in p for p in bad) and any("left-align" in p for p in bad))
        by_word = T.check_notes("c", "r01", lesson(base + " A width pads it; a minus sign left-aligns it.", code), r)
        self.assertEqual(by_word, [])
        by_code = T.check_notes("c", "r01", lesson("printf prints. <code>%-6s</code> pads a string to six columns.", code), r)
        self.assertEqual(by_code, [])

    def test_glossary_entry_puts_it_in_the_strip(self):
        T.GLOSSARY = {"->": ("p->val reads a field", "r12.arrow")}
        notes = lesson("", "p->val = 1;")
        self.assertEqual(T.check_notes("ds", "r01", notes, readings={"p->val = 1;": "r"}), [])
        self.assertIn("->", [c for c, _, _ in T.strip_for("ds", "r01", notes)])

    def test_without_a_glossary_entry_the_strip_is_empty_and_it_fails(self):
        notes = lesson("", "p->val = 1;")
        self.assertTrue(T.check_notes("ds", "r01", notes, readings={"p->val = 1;": "r"}))
        self.assertEqual(T.strip_for("ds", "r01", notes), [])

    def test_c_glossary_entry_from_a_later_round_does_not_cover_an_earlier_c_round(self):
        T.GLOSSARY = {"->": ("reads a field", "r12.arrow")}
        notes = lesson("", "p->val = 1;")
        self.assertTrue(T.check_notes("c", "r05", notes, readings={"p->val = 1;": "r"}))
        self.assertEqual(T.strip_for("c", "r05", notes), [])
        self.assertEqual(T.check_notes("c", "r13", notes, readings={"p->val = 1;": "r"}), [])
        self.assertEqual(T.check_notes("c", "r12", notes, readings={"p->val = 1;": "r"}) != [], True)

    def test_prose_that_teaches_it_keeps_it_out_of_the_strip(self):
        T.GLOSSARY = {"->": ("reads a field", "r01.arrow")}
        notes = lesson("The -> operator reads a field.", "p->val = 1;")
        self.assertEqual(T.strip_for("ds", "r02", notes), [])


class Cards(unittest.TestCase):
    def setUp(self):
        T.GLOSSARY = {}

    def test_card_beyond_its_round_fails(self):
        probs = T.check_card("ds", "r05", {"id": "r05.x", "code": "enum { MAX = 5 };"}, taught="")
        self.assertTrue(any("enum" in p for p in probs))

    def test_taught_earlier_passes(self):
        self.assertEqual(T.check_card("ds", "r05", {"id": "r05.x", "code": "enum { MAX = 5 };"}, taught="An enum names constants."), [])

    def test_option_prose_is_not_code(self):
        probs = T.check_card("c", "r09", {"id": "r09.x", "opts": ["free of repeated values"], "q": "Is it free of repeats?"}, taught="")
        self.assertEqual(probs, [])

    def test_code_spans_and_backticks_in_q_and_opts_count(self):
        probs = T.check_card("c", "r09", {"id": "r09.x", "q": "What does <code>free(p)</code> do?", "opts": ["`malloc(4)` frees it"]}, taught="")
        self.assertTrue(any("free" in p for p in probs) and any("malloc" in p for p in probs))

    def test_code_card_model_answer_is_scanned(self):
        card = {"id": "r01.x", "t": "code", "a": "putchar(c);"}
        self.assertTrue(any("putchar" in p for p in T.check_card("c", "r01", card, taught="")))
        self.assertEqual(T.check_card("c", "r01", {**card, "t": "mcq"}, taught=""), [])

    def test_glossary_covers_a_card_only_from_an_earlier_c_round(self):
        T.GLOSSARY = {"free": ("releases a block", "r13.free")}
        card = {"id": "r06.x", "code": "free(p);"}
        self.assertTrue(T.check_card("c", "r06", card, taught=""))
        self.assertEqual(T.check_card("ds", "r06", card, taught=""), [])


if __name__ == "__main__":
    unittest.main()
