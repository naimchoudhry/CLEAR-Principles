"""The rewrite rule of clause 4.2, byte by byte and slow on purpose."""

NAME = b"CLEAR-Overview.html"
TARGET = b"index.html"


def expected_page(data):
    rules = []
    for q in (b'"', b"'"):
        head = b"href=" + q + NAME
        rules.append((head + q, b"href=" + q + TARGET + q))
        rules.append((head + b"#", b"href=" + q + TARGET + b"#"))
    out = bytearray()
    i = 0
    while i < len(data):
        for old, new in rules:
            if data.startswith(old, i):
                out += new
                i += len(old)
                break
        else:
            out.append(data[i])
            i += 1
    return bytes(out)
