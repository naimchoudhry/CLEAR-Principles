"""Running the sync command against temporary folders."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixtures import env

SRC_OVERVIEW = "CLEAR-Overview.html"
SRC_REFERENCE = "CLEAR-Code-Principles.html"
OUT_OVERVIEW = "index.html"
OUT_REFERENCE = "CLEAR-Code-Principles.html"


class Result(object):
    def __init__(self, status, out, err):
        self.status = status
        self.out = out
        self.err = err


def run_sync(args, cwd, sync=None):
    cmd = [sys.executable, sync or env.sync_path()] + list(args)
    try:
        p = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=10)
    except subprocess.TimeoutExpired:
        raise AssertionError("sync timed out after 10 s: %r" % (cmd,))
    return Result(p.returncode, p.stdout, p.stderr.decode("utf-8", "replace"))


def snapshot(path):
    """Every entry under `path` (hidden ones too), relative: file -> bytes, folder -> None. None if absent."""
    if not os.path.lexists(path):
        return None
    if not os.path.isdir(path) or os.path.islink(path):
        with open(path, "rb") as f:
            return {".": f.read()}
    snap = {".": None}
    for root, dirs, files in os.walk(path):
        for n in dirs:
            snap[os.path.relpath(os.path.join(root, n), path)] = None
        for n in files:
            full = os.path.join(root, n)
            rel = os.path.relpath(full, path)
            if os.path.islink(full):
                snap[rel] = b"symlink:" + os.readlink(full).encode()
            else:
                with open(full, "rb") as f:
                    snap[rel] = f.read()
    snap = dict((k, v) for k, v in snap.items() if not k.startswith("__pycache__"))
    return snap


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def write_bytes(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


class SyncCase(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.tmp = os.path.realpath(td.name)
        self.cwd = self.path("cwd")
        os.mkdir(self.cwd)

    def path(self, *parts):
        return os.path.join(self.tmp, *parts)

    def make_source(self, overview=b"<p>o</p>\n", reference=b"<p>r</p>\n", name="src"):
        d = self.path(name)
        os.makedirs(d, exist_ok=True)
        if overview is not None:
            write_bytes(os.path.join(d, SRC_OVERVIEW), overview)
        if reference is not None:
            write_bytes(os.path.join(d, SRC_REFERENCE), reference)
        return d

    def sync(self, *args, **kw):
        return run_sync(args, kw.get("cwd", self.cwd), kw.get("sync"))

    def install_sync(self, name="tool"):
        """Copy the sync command alone to <tmp>/<name>/sync.py; return its path."""
        src = env.sync_path()
        if not os.path.isfile(src):
            raise AssertionError("the sync command %s does not exist" % src)
        d = self.path(name)
        os.makedirs(d, exist_ok=True)
        dst = os.path.join(d, "sync.py")
        shutil.copyfile(src, dst)
        shutil.copymode(src, dst)
        return dst

    def eq(self, clause, actual, expected, what=""):
        self.assertEqual(actual, expected, "clause %s: %sexpected %r, got %r" % (clause, what, expected, actual))

    def assert_ok(self, res, clause):
        self.assertEqual(res.status, 0, "clause %s: expected exit status 0, got %r (stderr %r)"
                         % (clause, res.status, res.err))

    def assert_refused(self, res, clause, names=()):
        self.assertNotEqual(res.status, 0, "clause %s: expected an exit status other than 0, got 0" % clause)
        self.assertTrue(res.err.strip(), "clause %s: expected a message on standard error, got %r" % (clause, res.err))
        for n in names:
            self.assertIn(n, res.err, "clause %s: expected standard error to name %r, got %r" % (clause, n, res.err))
