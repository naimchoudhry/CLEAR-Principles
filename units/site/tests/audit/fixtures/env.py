"""Where things are: repository root, published folder, sync command, seed."""
import os
import random


def repo_root():
    root = os.environ.get("CLEAR_ROOT")
    if root:
        return os.path.realpath(root)
    here = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isfile(os.path.join(here, "clear", "VERSION")):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            raise RuntimeError("cannot find the repository root: set CLEAR_ROOT")
        here = parent


def published_dir():
    return os.path.join(repo_root(), "units", "site", "src", "public")


def sync_path():
    return os.path.join(repo_root(), "units", "site", "src", "sync.py")


def seed():
    raw = os.environ.get("CLEAR_SEED", "")
    if raw.isdigit():
        return int(raw)
    return random.SystemRandom().randrange(2 ** 32)
