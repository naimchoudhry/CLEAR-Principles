"""Requirement 4.3: where Sync writes."""
import os
import random
import unittest

from fixtures import env
from fixtures.cli import OUT_OVERVIEW, OUT_REFERENCE, SyncCase, read_bytes, snapshot, write_bytes


class SyncDestination(SyncCase):
    def _pages_ok(self, dest, o=b"<p>o</p>\n", r=b"<p>r</p>\n"):
        self.eq("4.3", read_bytes(os.path.join(dest, OUT_OVERVIEW)), o, "index.html: ")
        self.eq("4.3", read_bytes(os.path.join(dest, OUT_REFERENCE)), r, "CLEAR-Code-Principles.html: ")

    # clear-clause: site#4.3
    def test_default_destination_is_public_beside_the_command(self):
        """site#4.3: without a destination Sync writes to the folder public beside the sync command, not the working directory"""
        tool = self.install_sync("tool")
        os.mkdir(self.path("tool", "public"))
        decoy = self.path("cwd", "public")
        write_bytes(os.path.join(decoy, "marker.txt"), b"decoy")
        s = self.make_source()
        res = self.sync(s, sync=tool)
        self.assert_ok(res, "4.3")
        self._pages_ok(self.path("tool", "public"))
        self.eq("4.3", snapshot(decoy), {".": None, "marker.txt": b"decoy"}, "the working directory's public folder: ")
        self.eq("4.3", sorted(os.listdir(self.cwd)), ["public"], "the working directory: ")

    # clear-clause: site#4.3
    def test_default_destination_is_created_when_missing(self):
        """site#4.3: without a destination Sync creates public beside the sync command when it doesn't exist"""
        tool = self.install_sync("tool")
        s = self.make_source()
        res = self.sync(s, sync=tool)
        self.assert_ok(res, "4.3")
        self._pages_ok(self.path("tool", "public"))
        self.eq("4.3", sorted(os.listdir(self.cwd)), [], "the working directory: ")

    # clear-clause: site#4.3
    def test_default_destination_follows_the_command_not_the_working_directory(self):
        """site#4.3: the default folder is found from the command's own location, whatever the working directory"""
        tool = self.install_sync(os.path.join("a b", "tool"))
        elsewhere = self.path("elsewhere")
        os.mkdir(elsewhere)
        s = self.make_source()
        res = self.sync(s, sync=tool, cwd=elsewhere)
        self.assert_ok(res, "4.3")
        self._pages_ok(self.path("a b", "tool", "public"))
        self.eq("4.3", os.listdir(elsewhere), [], "the working directory: ")

    # clear-clause: site#4.3
    def test_example_other_files_in_the_destination_are_unchanged(self):
        """site#4.3: a destination holding notes.txt and other files keeps them unchanged, and the old pages are replaced"""
        s = self.make_source(b"new o", b"new r")
        d = self.path("D")
        extra = {"notes.txt": b"my notes\r\n", ".hidden": b"h", os.path.join("sub", "deep", "f.bin"): b"\x00\xff",
                 "other.html": b"<p>other</p>", "CLEAR-Overview.html": b"old name"}
        for n, data in extra.items():
            write_bytes(os.path.join(d, n), data)
        write_bytes(os.path.join(d, OUT_OVERVIEW), b"old index")
        before = snapshot(d)
        self.assert_ok(self.sync(s, d), "4.3")
        after = snapshot(d)
        expected = dict(before)
        expected[OUT_OVERVIEW] = b"new o"
        expected[OUT_REFERENCE] = b"new r"
        self.eq("4.3", after, expected, "destination: ")

    # clear-clause: site#4.3
    def test_example_missing_destination_is_created(self):
        """site#4.3: with the destination D/new/site, which doesn't exist, Sync creates it and writes both pages there"""
        s = self.make_source()
        d = self.path("D", "new", "site")
        res = self.sync(s, d)
        self.assert_ok(res, "4.3")
        self.assertTrue(os.path.isdir(d), "clause 4.3: expected the folder %s to exist, got none" % d)
        self.eq("4.3", sorted(os.listdir(d)), [OUT_REFERENCE, OUT_OVERVIEW], "destination listing: ")
        self._pages_ok(d)

    # clear-clause: site#4.3
    def test_existing_empty_destination_is_used(self):
        """site#4.3: an existing empty destination folder is used as it is"""
        s = self.make_source()
        d = self.path("empty")
        os.mkdir(d)
        self.assert_ok(self.sync(s, d), "4.3")
        self._pages_ok(d)

    # clear-clause: site#4.3
    def test_fuzz_generated_destinations(self):
        """site#4.3: over 40 generated destination paths Sync writes both pages there and nothing elsewhere"""
        seed = env.seed()
        rng = random.Random(seed)
        names = ["a", "b c", "café", "x-1", ".dot", "CLEAR", "index.html", "public", "new site"]
        for i in range(40):
            depth = rng.randrange(1, 5)
            parts = ["root%d" % i] + [rng.choice(names) for _ in range(depth)]
            d = self.path(*parts)
            pre = rng.random() < 0.3
            if pre:
                os.makedirs(d)
                write_bytes(os.path.join(d, "keep.txt"), b"keep")
            s = self.make_source(b"o%d" % i, b"r%d" % i, name="s%d" % i)
            others = snapshot(self.path("cwd"))
            res = self.sync(s, d)
            self.assertEqual(res.status, 0, "clause 4.3: seed %d case %d: expected exit status 0 for %r, got %r (%r)" % (seed, i, d, res.status, res.err))
            want = [OUT_REFERENCE, OUT_OVERVIEW] + (["keep.txt"] if pre else [])
            self.assertEqual(sorted(os.listdir(d)), sorted(want), "clause 4.3: seed %d case %d: expected %r in %r, got %r" % (seed, i, want, d, sorted(os.listdir(d))))
            self.assertEqual(read_bytes(os.path.join(d, OUT_OVERVIEW)), b"o%d" % i, "clause 4.3: seed %d case %d: wrong index.html" % (seed, i))
            self.assertEqual(snapshot(self.path("cwd")), others, "clause 4.3: seed %d case %d: expected the working directory unchanged" % (seed, i))


if __name__ == "__main__":
    unittest.main()
