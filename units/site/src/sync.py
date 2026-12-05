#!/usr/bin/env python3
"""Copies the owner's working copies of the two pages into the published folder.

    sync.py <source-folder> [<destination-folder>]

The contract is units/site/contract/site.md.
"""
# clear-implements: site#4.1
# clear-implements: site#4.2
# clear-implements: site#4.3
# clear-implements: site#4.4
import sys
from pathlib import Path

# Source name -> published name.
PAGES = {"CLEAR-Overview.html": "index.html", "CLEAR-Code-Principles.html": "CLEAR-Code-Principles.html"}
OLD, NEW = b"CLEAR-Overview.html", b"index.html"


def published(page):
    """The page with every link to the overview's source name leading to index.html (site#4.2).

    A rule about bytes: href=, a quote, the old name, then the same quote or a #.
    """
    for quote in (b'"', b"'"):
        for end in (quote, b"#"):
            page = page.replace(b"href=" + quote + OLD + end, b"href=" + quote + NEW + end)
    return page


def main(arguments):
    if not 1 <= len(arguments) <= 2:
        sys.exit("sync: usage: sync.py <source-folder> [<destination-folder>]")
    source = Path(arguments[0])
    destination = Path(arguments[1]) if len(arguments) == 2 else Path(__file__).resolve().parent / "public"
    if not source.is_dir():
        sys.exit(f"sync: the source folder {source} is missing or isn't a folder")
    missing = [name for name in PAGES if not (source / name).is_file()]
    if missing:
        sys.exit(f"sync: {source} has no {' or '.join(missing)}")
    # Read both pages before writing either, so a failure leaves the destination as it was.
    pages = {target: published((source / name).read_bytes()) for name, target in PAGES.items()}
    destination.mkdir(parents=True, exist_ok=True)
    for target, page in pages.items():
        (destination / target).write_bytes(page)
    print(f"sync: wrote {', '.join(pages)} to {destination}")


if __name__ == "__main__":
    main(sys.argv[1:])
