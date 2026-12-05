"""Generators of synthetic input (all from a random.Random the test seeds)."""

PLAIN = [b"<p>Hello</p>", b"<h1>Title</h1>", "café über".encode("utf-8"), b"\xff\xfe\x00 odd bytes",
         b"\x00", b"\xef\xbb\xbf", b"<a href=\"index.html\">home</a>", b"<a href=\"https://example.com/\">x</a>",
         b"<img alt=\"CLEAR-Overview\">", b"clear-overview.html", b"CLEAR", b"href=", b"<!-- c -->", b"\t  "]
CANDIDATES = [b'<a href="CLEAR-Overview.html">Start</a>', b'<a href="CLEAR-Overview.html#why">Why</a>',
              b"<a href='CLEAR-Overview.html'>Start</a>", b"<a href='CLEAR-Overview.html#x'>X</a>",
              b'href="CLEAR-Overview.html#"', b"href='CLEAR-Overview.html#'",
              b'<link href="CLEAR-Overview.html">', b'<a data-href="CLEAR-Overview.html">', b"<a data-href='CLEAR-Overview.html#x'>",
              b'<a xhref="CLEAR-Overview.html#y">', b'<use xlink:href="CLEAR-Overview.html">']
NEAR_MISSES = [b"See CLEAR-Overview.html", b'href="CLEAR-Overview.html.bak"', b'href="docs/CLEAR-Overview.html"',
               b'href="clear-overview.html"', b'href="CLEAR-Overview.html?x=1"', b'src="CLEAR-Overview.html"',
               b'title="CLEAR-Overview.html"', b"CLEAR-Overview.html", b'href="./CLEAR-Overview.html"',
               b'href="CLEAR-Overview.html/"', b"href='CLEAR-Overview.html.html'",
               b'href=" CLEAR-Overview.html"']
SEPARATORS = [b" ", b"\n", b"\r\n", b"\r", b"\t", b"  "]


def page_bytes(rng, with_candidates=True):
    items = PLAIN + NEAR_MISSES + (CANDIDATES if with_candidates else [])
    out = b""
    for _ in range(rng.randrange(0, 12)):
        if rng.random() < 0.15:
            item = bytes(rng.randrange(256) for _ in range(rng.randrange(1, 6)))
        else:
            item = rng.choice(items)
        out += item + rng.choice(SEPARATORS)
    if out and rng.random() < 0.5:
        out = out.rstrip(b" \t\r\n") if rng.random() < 0.5 else out
    return out


WORDS = ["alpha", "beta", "gamma", "delta", "x", "café", "a b", "n1"]


def words(rng, n):
    return " ".join(rng.choice(WORDS) for _ in range(n))
