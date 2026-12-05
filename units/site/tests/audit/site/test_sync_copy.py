"""Requirement 4.1: Sync copies the two pages."""
import os
import random
import unittest

from fixtures import env, gen
from fixtures.cli import (OUT_OVERVIEW, OUT_REFERENCE, SRC_OVERVIEW, SRC_REFERENCE, SyncCase, read_bytes,
                          snapshot, write_bytes)


class SyncCopy(SyncCase):
    def _dest(self, name="dest"):
        d = self.path(name)
        os.makedirs(d, exist_ok=True)
        return d

    def _run_plain(self, overview, reference):
        """Sync pages that hold no overview link; return the two output byte strings."""
        s = self.make_source(overview, reference)
        d = self._dest()
        res = self.sync(s, d)
        self.assert_ok(res, "4.1")
        return read_bytes(os.path.join(d, OUT_OVERVIEW)), read_bytes(os.path.join(d, OUT_REFERENCE))

    # clear-clause: site#4.1
    def test_writes_both_pages_and_exits_zero(self):
        """site#4.1: Sync writes the overview to index.html and the reference to CLEAR-Code-Principles.html and exits 0"""
        o, r = self._run_plain(b"<h1>Overview</h1>\n", b"<h1>Reference</h1>\n")
        self.eq("4.1", o, b"<h1>Overview</h1>\n", "index.html: ")
        self.eq("4.1", r, b"<h1>Reference</h1>\n", "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.1, site#1.1
    def test_destination_holds_only_the_two_pages_afterwards(self):
        """site#4.1: after a run the destination holds only the two pages, even if the source holds more"""
        s = self.make_source(b"o", b"r")
        write_bytes(os.path.join(s, "CLEAR-Article.html"), b"article")
        write_bytes(os.path.join(s, "notes.txt"), b"notes")
        d = self._dest()
        self.assert_ok(self.sync(s, d), "4.1")
        self.eq("4.1", sorted(os.listdir(d)), [OUT_REFERENCE, OUT_OVERVIEW], "destination listing: ")

    # clear-clause: site#4.1
    def test_line_endings_are_kept(self):
        """site#4.1: line endings are not changed (CRLF, lone CR, mixed)"""
        o, r = self._run_plain(b"a\r\nb\r\nc\r\n", b"a\rb\rc\n\r\nd\r")
        self.eq("4.1", o, b"a\r\nb\r\nc\r\n", "index.html: ")
        self.eq("4.1", r, b"a\rb\rc\n\r\nd\r", "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.1
    def test_final_newline_is_neither_added_nor_removed(self):
        """site#4.1: a final newline is neither added nor removed"""
        o, r = self._run_plain(b"<p>no final newline</p>", b"<p>one</p>\n")
        self.eq("4.1", o, b"<p>no final newline</p>", "index.html: ")
        self.eq("4.1", r, b"<p>one</p>\n", "CLEAR-Code-Principles.html: ")
        o, r = self._run_plain(b"<p>two</p>\n\n", b"\n")
        self.eq("4.1", o, b"<p>two</p>\n\n", "index.html: ")
        self.eq("4.1", r, b"\n", "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.1
    def test_other_bytes_are_untouched(self):
        """site#4.1: other bytes (a BOM, NUL, bytes that aren't UTF-8, tabs, trailing spaces) are untouched"""
        a = b"\xef\xbb\xbf<p>caf\xc3\xa9\t \x00\xff\xfe</p>   \n\t\n"
        b = bytes(range(256)) + b"\n"
        o, r = self._run_plain(a, b)
        self.eq("4.1", o, a, "index.html: ")
        self.eq("4.1", r, b, "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.1
    def test_source_files_are_not_changed(self):
        """site#4.1: neither source file is changed, even when the overview holds links that are rewritten"""
        s = self.make_source(b'<a href="CLEAR-Overview.html#x">x</a>\r\n', b'<a href="CLEAR-Overview.html">top</a>')
        before = snapshot(s)
        mtimes = dict((n, os.stat(os.path.join(s, n)).st_mtime_ns) for n in os.listdir(s))
        self.assert_ok(self.sync(s, self._dest()), "4.1")
        self.eq("4.1", snapshot(s), before, "source folder: ")
        after = dict((n, os.stat(os.path.join(s, n)).st_mtime_ns) for n in os.listdir(s))
        self.eq("4.1", after, mtimes, "source modification times: ")

    # clear-clause: site#4.1
    def test_example_hello_is_twelve_bytes(self):
        """site#4.1: an overview holding <p>Hello</p> with no final newline gives an index.html of exactly those 12 bytes"""
        s = self.make_source(b"<p>Hello</p>", b"<p>ref</p>")
        d = self._dest()
        self.assert_ok(self.sync(s, d), "4.1")
        got = read_bytes(os.path.join(d, OUT_OVERVIEW))
        self.eq("4.1", got, b"<p>Hello</p>", "index.html: ")
        self.eq("4.1", len(got), 12, "length of index.html: ")

    # clear-clause: site#4.1
    def test_example_source_path_with_spaces(self):
        """site#4.1: a source folder whose path has spaces, such as .../From SOLID to CLEAR, works the same"""
        s = self.make_source(b"<p>Hello</p>", b"<p>ref</p>\n", name=os.path.join("x", "From SOLID to CLEAR"))
        d = self._dest()
        res = self.sync(s, d)
        self.assert_ok(res, "4.1")
        self.eq("4.1", read_bytes(os.path.join(d, OUT_OVERVIEW)), b"<p>Hello</p>", "index.html: ")
        self.eq("4.1", read_bytes(os.path.join(d, OUT_REFERENCE)), b"<p>ref</p>\n", "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.1
    def test_existing_pages_in_the_destination_are_replaced_and_a_second_run_agrees(self):
        """site#4.1: pages already in the destination are replaced, and running Sync twice gives the same result"""
        s = self.make_source(b"new overview", b"new reference")
        d = self._dest()
        write_bytes(os.path.join(d, OUT_OVERVIEW), b"old overview that is much longer than the new one" * 3)
        write_bytes(os.path.join(d, OUT_REFERENCE), b"old")
        self.assert_ok(self.sync(s, d), "4.1")
        first = snapshot(d)
        self.eq("4.1", first.get(OUT_OVERVIEW), b"new overview", "index.html after the first run: ")
        self.eq("4.1", first.get(OUT_REFERENCE), b"new reference", "CLEAR-Code-Principles.html after the first run: ")
        self.assert_ok(self.sync(s, d), "4.1")
        self.eq("4.1", snapshot(d), first, "destination after the second run: ")

    # clear-clause: site#4.1
    def test_empty_pages_are_copied(self):
        """site#4.1: pages of zero bytes are written as zero bytes"""
        o, r = self._run_plain(b"", b"")
        self.eq("4.1", (o, r), (b"", b""), "outputs: ")

    # clear-clause: site#4.1
    def test_relative_paths_are_taken_from_the_working_directory(self):
        """site#4.1: relative source and destination paths are taken from the working directory"""
        self.make_source(b"rel o", b"rel r", name=os.path.join("cwd", "s"))
        res = self.sync("s", "out")
        self.assert_ok(res, "4.1")
        self.eq("4.1", read_bytes(self.path("cwd", "out", OUT_OVERVIEW)), b"rel o", "index.html: ")
        self.eq("4.1", read_bytes(self.path("cwd", "out", OUT_REFERENCE)), b"rel r", "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.1
    def test_property_pages_without_overview_links_are_copied_byte_for_byte(self):
        """site#4.1: over 120 generated pages without an overview link, both outputs equal the sources byte for byte"""
        seed = env.seed()
        rng = random.Random(seed)
        for i in range(120):
            o = gen.page_bytes(rng, with_candidates=False)
            r = gen.page_bytes(rng, with_candidates=False)
            s = self.make_source(o, r, name="s%d" % i)
            d = self.path("d%d" % i)
            res = self.sync(s, d)
            self.assertEqual(res.status, 0, "clause 4.1: seed %d case %d: expected exit status 0, got %r (%r)" % (seed, i, res.status, res.err))
            got = (read_bytes(os.path.join(d, OUT_OVERVIEW)), read_bytes(os.path.join(d, OUT_REFERENCE)))
            self.assertEqual(got, (o, r), "clause 4.1: seed %d case %d: expected %r, got %r" % (seed, i, (o, r), got))


if __name__ == "__main__":
    unittest.main()
