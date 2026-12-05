"""Requirement 4.2: Sync points links to the overview at index.html."""
import os
import random
import unittest

from fixtures import env, gen
from fixtures.cli import OUT_OVERVIEW, OUT_REFERENCE, SyncCase, read_bytes
from oracles.rewrite import expected_page

FORMS_IN = (b'<a href="CLEAR-Overview.html">A</a>\n<a href="CLEAR-Overview.html#why">B</a>\n'
            b"<a href='CLEAR-Overview.html'>C</a>\n<a href='CLEAR-Overview.html#why'>D</a>\n")
FORMS_OUT = (b'<a href="index.html">A</a>\n<a href="index.html#why">B</a>\n'
             b"<a href='index.html'>C</a>\n<a href='index.html#why'>D</a>\n")
STAY = [b"See CLEAR-Overview.html", b'<a href="CLEAR-Overview.html.bak">', b'<a href="docs/CLEAR-Overview.html">',
        b'<a href="clear-overview.html">', b'<a href="CLEAR-Overview.html?x=1">']
STAY_MORE = [b'<img src="CLEAR-Overview.html">', b'<p title="CLEAR-Overview.html">', b'<a href="../CLEAR-Overview.html">',
             b'<a href="./CLEAR-Overview.html">', b'<a href="https://example.com/CLEAR-Overview.html">',
             b'<a href="CLEAR-Overview.htm">', b'<a href="CLEAR-Overview.HTML">', b'<a href="CLEAR-Overview.html/">',
             b'<a href="xCLEAR-Overview.html">', b'<a href="CLEAR-Overview.html.html#a">', b"<a href='CLEAR-Overview.html?x=1#a'>",
             b'<a href=" CLEAR-Overview.html">', b"CLEAR-Overview.html is the owner's file", b'<a href="Clear-Overview.html">']


class SyncRewrite(SyncCase):
    def _out(self, overview, reference):
        s = self.make_source(overview, reference)
        d = self.path("dest")
        self.assert_ok(self.sync(s, d), "4.2")
        return read_bytes(os.path.join(d, OUT_OVERVIEW)), read_bytes(os.path.join(d, OUT_REFERENCE))

    # clear-clause: site#4.2
    def test_links_in_the_overview_are_rewritten(self):
        """site#4.2: in the overview every href to CLEAR-Overview.html, with or without a fragment, in either quote, becomes index.html"""
        o, _ = self._out(FORMS_IN, b"-")
        self.eq("4.2", o, FORMS_OUT, "index.html: ")

    # clear-clause: site#4.2
    def test_links_in_the_reference_are_rewritten(self):
        """site#4.2: in the reference every href to CLEAR-Overview.html, with or without a fragment, in either quote, becomes index.html"""
        _, r = self._out(b"-", FORMS_IN)
        self.eq("4.2", r, FORMS_OUT, "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.2
    def test_both_pages_get_the_same_change(self):
        """site#4.2: both pages get the same change, so identical sources give identical outputs"""
        o, r = self._out(FORMS_IN + b"tail", FORMS_IN + b"tail")
        self.eq("4.2", (o, r), (FORMS_OUT + b"tail", FORMS_OUT + b"tail"), "outputs: ")

    # clear-clause: site#4.2
    def test_every_occurrence_is_rewritten(self):
        """site#4.2: every occurrence is rewritten: several on a line, adjacent, at both ends, with an empty fragment"""
        src = (b'href="CLEAR-Overview.html"href="CLEAR-Overview.html#a"href=\'CLEAR-Overview.html\' '
               b'<a href="CLEAR-Overview.html#">x</a><a href=\'CLEAR-Overview.html#\'>y</a> href="CLEAR-Overview.html"')
        want = (b'href="index.html"href="index.html#a"href=\'index.html\' '
                b'<a href="index.html#">x</a><a href=\'index.html#\'>y</a> href="index.html"')
        o, r = self._out(src, src)
        self.eq("4.2", o, want, "index.html: ")
        self.eq("4.2", r, want, "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.2
    def test_example_double_quoted_link(self):
        """site#4.2: <a href="CLEAR-Overview.html">Start</a> becomes <a href="index.html">Start</a>"""
        o, _ = self._out(b'<a href="CLEAR-Overview.html">Start</a>', b"-")
        self.eq("4.2", o, b'<a href="index.html">Start</a>', "index.html: ")

    # clear-clause: site#4.2
    def test_example_single_quoted_link_with_fragment(self):
        """site#4.2: <a href='CLEAR-Overview.html#why'> becomes <a href='index.html#why'>"""
        o, _ = self._out(b"<a href='CLEAR-Overview.html#why'>", b"-")
        self.eq("4.2", o, b"<a href='index.html#why'>", "index.html: ")

    # clear-clause: site#4.2
    def test_example_five_forms_stay_as_they_are(self):
        """site#4.2: text, a .bak name, a docs/ path, a lower-case name and a ?x=1 query stay as they are"""
        src = b"\n".join(STAY) + b"\n"
        o, r = self._out(src, src)
        self.eq("4.2", o, src, "index.html: ")
        self.eq("4.2", r, src, "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.2
    def test_name_elsewhere_is_not_changed(self):
        """site#4.2: the name is not changed in text, in another attribute's value or inside a longer name or path"""
        src = b"\n".join(STAY_MORE) + b"\n"
        o, r = self._out(src, src)
        self.eq("4.2", o, src, "index.html: ")
        self.eq("4.2", r, src, "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.2
    def test_text_rule_also_changes_data_href_and_prefixed_names(self):
        """site#4.2: the rule is about text, so data-href, xhref and xlink:href values are rewritten too"""
        src = (b'<a data-href="CLEAR-Overview.html">a</a><a data-href=\'CLEAR-Overview.html#x\'>b</a>'
               b'<a xhref="CLEAR-Overview.html#y">c</a><use xlink:href="CLEAR-Overview.html"/>')
        want = (b'<a data-href="index.html">a</a><a data-href=\'index.html#x\'>b</a>'
                b'<a xhref="index.html#y">c</a><use xlink:href="index.html"/>')
        o, r = self._out(src, src)
        self.eq("4.2", o, want, "index.html: ")
        self.eq("4.2", r, want, "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.2
    def test_rewrite_changes_nothing_but_the_links(self):
        """site#4.2: a page mixing links and near misses changes only at the links"""
        src = b"head\r\n" + b'<a href="CLEAR-Overview.html">go</a> See CLEAR-Overview.html \xff\r\n' + b'<a href="CLEAR-Overview.html?x=1">q</a>'
        want = b"head\r\n" + b'<a href="index.html">go</a> See CLEAR-Overview.html \xff\r\n' + b'<a href="CLEAR-Overview.html?x=1">q</a>'
        o, r = self._out(src, src)
        self.eq("4.2", o, want, "index.html: ")
        self.eq("4.2", r, want, "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.2
    def test_oracle_gives_the_stated_result_for_every_example(self):
        """site#4.2: the reference rewrite gives the stated result for every Example (checks the oracle itself)"""
        self.eq("4.2", expected_page(b'<a href="CLEAR-Overview.html">Start</a>'), b'<a href="index.html">Start</a>')
        self.eq("4.2", expected_page(b"<a href='CLEAR-Overview.html#why'>"), b"<a href='index.html#why'>")
        self.eq("4.2", expected_page(b'<a data-href="CLEAR-Overview.html">'), b'<a data-href="index.html">')
        for s in STAY + STAY_MORE:
            self.eq("4.2", expected_page(s), s)

    # clear-clause: site#4.2, site#4.1
    def test_property_generated_pages_are_rewritten_as_the_rule_says(self):
        """site#4.2: over 120 generated pages both outputs equal the reference rewrite of the sources"""
        seed = env.seed()
        rng = random.Random(seed)
        for i in range(120):
            o = gen.page_bytes(rng)
            r = gen.page_bytes(rng)
            s = self.make_source(o, r, name="s%d" % i)
            d = self.path("d%d" % i)
            res = self.sync(s, d)
            self.assertEqual(res.status, 0, "clause 4.2: seed %d case %d: expected exit status 0, got %r (%r)" % (seed, i, res.status, res.err))
            got = (read_bytes(os.path.join(d, OUT_OVERVIEW)), read_bytes(os.path.join(d, OUT_REFERENCE)))
            want = (expected_page(o), expected_page(r))
            self.assertEqual(got, want, "clause 4.2: seed %d case %d: for sources %r expected %r, got %r" % (seed, i, (o, r), want, got))


if __name__ == "__main__":
    unittest.main()
