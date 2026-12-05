"""Requirement 4.4: Sync refuses wrong input and writes nothing."""
import os
import random
import unittest

from fixtures import env
from fixtures.cli import OUT_OVERVIEW, OUT_REFERENCE, SRC_OVERVIEW, SRC_REFERENCE, SyncCase, snapshot, write_bytes


class SyncErrors(SyncCase):
    def _dest_with_notes(self, name="D"):
        d = self.path(name)
        write_bytes(os.path.join(d, "notes.txt"), b"notes")
        return d

    def _refused_and_untouched(self, args, names=(), cwd=None, sync=None):
        """Run Sync with `args`; it must refuse and leave the whole temporary tree as it was."""
        before = snapshot(self.tmp)
        res = self.sync(*args, cwd=cwd or self.cwd, sync=sync)
        self.assert_refused(res, "4.4", names)
        self.eq("4.4", snapshot(self.tmp), before, "everything under the temporary folder: ")
        return res

    # clear-clause: site#4.4
    def test_example_source_with_only_the_overview(self):
        """site#4.4: a source with only CLEAR-Overview.html is refused, standard error names CLEAR-Code-Principles.html, D as it was"""
        s = self.make_source(b"o", None)
        d = self._dest_with_notes()
        self._refused_and_untouched([s, d], names=[SRC_REFERENCE])

    # clear-clause: site#4.4
    def test_example_no_arguments(self):
        """site#4.4: Sync with no arguments exits with a status other than 0 and prints on standard error"""
        tool = self.install_sync("tool")
        res = self._refused_and_untouched([], sync=tool)
        self.assertNotEqual(res.err.strip(), "", "clause 4.4: expected a message on standard error, got none")

    # clear-clause: site#4.4
    def test_source_with_only_the_reference(self):
        """site#4.4: a source lacking CLEAR-Overview.html is refused and the message names it"""
        s = self.make_source(None, b"r")
        d = self._dest_with_notes()
        self._refused_and_untouched([s, d], names=[SRC_OVERVIEW])

    # clear-clause: site#4.4
    def test_source_with_neither_page(self):
        """site#4.4: an empty source folder is refused and the message names a missing page"""
        s = self.make_source(None, None)
        write_bytes(os.path.join(s, "other.html"), b"x")
        d = self._dest_with_notes()
        res = self._refused_and_untouched([s, d])
        self.assertTrue(SRC_OVERVIEW in res.err or SRC_REFERENCE in res.err,
                        "clause 4.4: expected standard error to name a missing page, got %r" % res.err)

    # clear-clause: site#4.4
    def test_source_folder_is_missing(self):
        """site#4.4: a source folder that doesn't exist is refused and the message names it"""
        d = self._dest_with_notes()
        self._refused_and_untouched([self.path("no-such-source-folder"), d], names=["no-such-source-folder"])

    # clear-clause: site#4.4
    def test_source_is_not_a_folder(self):
        """site#4.4: a source that is a file, not a folder, is refused and the message names it"""
        f = self.path("a-plain-file.txt")
        write_bytes(f, b"x")
        d = self._dest_with_notes()
        self._refused_and_untouched([f, d], names=["a-plain-file.txt"])

    # clear-clause: site#4.4
    def test_more_than_two_arguments(self):
        """site#4.4: three or four arguments are refused, even when the source and destination are valid"""
        s = self.make_source()
        d = self._dest_with_notes()
        self._refused_and_untouched([s, d, self.path("third")])
        self._refused_and_untouched([s, d, "a", "b"])

    # clear-clause: site#4.4
    def test_missing_page_writes_neither_page(self):
        """site#4.4: with one page missing, the other page is not written to an empty destination either"""
        d = self.path("D")
        os.makedirs(d)
        s1 = self.make_source(b"o", None, name="s1")
        self._refused_and_untouched([s1, d])
        self.eq("4.4", os.listdir(d), [], "destination after a missing reference: ")
        s2 = self.make_source(None, b"r", name="s2")
        self._refused_and_untouched([s2, d])
        self.eq("4.4", os.listdir(d), [], "destination after a missing overview: ")

    # clear-clause: site#4.4
    def test_missing_page_leaves_existing_pages_alone(self):
        """site#4.4: with a page missing, pages already in the destination keep their bytes"""
        d = self.path("D")
        write_bytes(os.path.join(d, OUT_OVERVIEW), b"old index")
        write_bytes(os.path.join(d, OUT_REFERENCE), b"old reference")
        s = self.make_source(b"new o", None)
        self._refused_and_untouched([s, d])

    # clear-clause: site#4.4
    def test_missing_page_does_not_create_the_destination(self):
        """site#4.4: with a page missing, a destination that doesn't exist is not created, nor is the default public"""
        s = self.make_source(None, b"r")
        d = self.path("D", "new", "site")
        self._refused_and_untouched([s, d])
        self.assertFalse(os.path.exists(self.path("D")), "clause 4.4: expected no folder D, got one")
        tool = self.install_sync("tool")
        self._refused_and_untouched([s], sync=tool)
        self.assertFalse(os.path.exists(self.path("tool", "public")), "clause 4.4: expected no default public folder, got one")

    # clear-clause: site#4.4
    def test_missing_source_does_not_create_the_destination(self):
        """site#4.4: with the source folder missing, the destination is not created"""
        d = self.path("D", "new")
        self._refused_and_untouched([self.path("gone"), d])
        self.assertFalse(os.path.exists(self.path("D")), "clause 4.4: expected no folder D, got one")

    # clear-clause: site#4.4
    def test_destination_that_is_a_file_is_refused(self):
        """site#4.4: a destination that is an existing file can't take the pages, so Sync refuses and changes nothing (contract)"""
        s = self.make_source()
        f = self.path("dest-is-a-file")
        write_bytes(f, b"I am a file")
        self._refused_and_untouched([s, f])

    # clear-clause: site#4.4
    def test_fuzz_generated_arguments(self):
        """site#4.4: over 60 generated argument lists Sync never crashes, and refuses and writes nothing when they are wrong"""
        seed = env.seed()
        rng = random.Random(seed)
        tool = self.install_sync("tool")
        good = self.make_source(b"o", b"r", name="good")
        only_o = self.make_source(b"o", None, name="only_o")
        only_r = self.make_source(None, b"r", name="only_r")
        empty = self.make_source(None, None, name="empty")
        plain = self.path("plain.txt")
        write_bytes(plain, b"x")
        for i in range(60):
            k = rng.choice([0, 1, 1, 2, 2, 3, 4, 5])
            if k > 2:
                args = [good] + [self.path("out%d_%d" % (i, j)) for j in range(k - 1)]
            elif k == 0:
                args = []
            else:
                first = rng.choice([only_o, only_r, empty, plain, self.path("nope%d" % i), "rel-nope%d" % i, "", " "])
                args = [first] + ([self.path("out%d" % i)] if k == 2 else [])
            before = snapshot(self.tmp)
            res = self.sync(*args, sync=tool)
            self.assertNotEqual(res.status, 0, "clause 4.4: seed %d case %d: expected status other than 0 for %r, got 0" % (seed, i, args))
            self.assertTrue(res.err.strip(), "clause 4.4: seed %d case %d: expected a message on standard error for %r, got none" % (seed, i, args))
            self.assertNotIn("Traceback", res.err, "clause 4.4: seed %d case %d: expected a message, not a crash, for %r, got %r" % (seed, i, args, res.err))
            self.assertEqual(snapshot(self.tmp), before, "clause 4.4: seed %d case %d: expected nothing written for %r" % (seed, i, args))


if __name__ == "__main__":
    unittest.main()
