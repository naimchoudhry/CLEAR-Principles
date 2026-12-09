"""Checks over a published page, written from the clauses of the spec `site` alone (a small, slow reference)."""
import os
import re
from html.parser import HTMLParser
from urllib.parse import unquote

from fixtures import env

OVERVIEW = "index.html"
REFERENCE = "CLEAR-Code-Principles.html"
PAGES = (OVERVIEW, REFERENCE)
OVERVIEW_SOURCE_NAME = "CLEAR-Overview.html"

SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:")
_VERSION = re.compile(r"CLEAR[ \xa0](\d+)\.(\d+)")
BAD_ATTRS = ("src", "srcset", "poster", "data")
BAD_TAGS = ("link", "base", "iframe", "object", "embed")
# Not named in the Must not, but each loads a file or address, which the Must forbids.
LEGACY_TAGS = ("frame", "applet", "bgsound")
LEGACY_ATTRS = ("background", "lowsrc", "dynsrc", "manifest")
SVG_REF_TAGS = ("image", "use", "feimage", "script")


class _Parser(HTMLParser):
    def __init__(self, doc):
        HTMLParser.__init__(self)
        self.doc = doc
        self.in_head = True
        self.collect = None

    def handle_starttag(self, tag, attrs):
        attrs = [(n, v if v is not None else "") for n, v in attrs]
        if tag == "body":
            self.in_head = False
        self.doc.elements.append((tag, attrs, self.in_head))
        if tag in ("title", "style", "script"):
            self.collect = tag
            if tag == "title" and self.doc.title is None:
                self.doc.title = ""
            if tag == "style":
                self.doc.style_texts.append("")
            if tag == "script":
                self.doc.script_texts.append("")

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
        if tag == "title":
            self.doc.title_done = True
        if tag == self.collect:
            self.collect = None

    def handle_data(self, data):
        if self.collect == "title" and self.doc.title is not None and not self.doc.title_done:
            self.doc.title += data
        elif self.collect == "script":
            self.doc.script_texts[-1] += data
        elif self.collect == "style":
            self.doc.style_texts[-1] += data


class Doc(object):
    def __init__(self, raw):
        self.raw = raw
        self.elements = []  # (tag, [(name, value)], in_head)
        self.title = None
        self.title_done = False
        self.style_texts = []
        self.script_texts = []
        parser = _Parser(self)
        parser.feed(raw)
        parser.close()

    def attr_values(self, tag, name):
        return [v for t, attrs, _ in self.elements if t == tag for n, v in attrs if n == name]

    def ids(self):
        return [v for _, attrs, _h in self.elements for n, v in attrs if n == "id" and v != ""]

    def anchor_hrefs(self):
        return self.attr_values("a", "href")

    def meta_content(self, name):
        for t, attrs, _ in self.elements:
            d = dict(attrs)
            if t == "meta" and d.get("name", "").lower() == name:
                return d.get("content", "")
        return None


def load_page(name, clause):
    """Return (Doc, utf8_ok) for a published page; raise AssertionError when the file isn't there."""
    path = os.path.join(env.published_dir(), name)
    if not os.path.isfile(path):
        raise AssertionError("clause %s: expected the published page %s to exist, got no such file in %s"
                             % (clause, name, env.published_dir()))
    with open(path, "rb") as f:
        data = f.read()
    try:
        return Doc(data.decode("utf-8")), True
    except UnicodeDecodeError:
        return Doc(data.decode("utf-8", "replace")), False


def load_docs(clause):
    docs = {}
    for name in PAGES:
        docs[name] = load_page(name, clause)[0]
    return docs


# ---- 1.2

def complete_problems(raw):
    """Why `raw` (page text) isn't a complete HTML document under clause 1.2."""
    probs = []
    doc = Doc(raw)
    if raw[:15].lower() != "<!doctype html>":
        probs.append("does not start with <!doctype html> (starts %r)" % raw[:15])
    html = [attrs for t, attrs, _ in doc.elements if t == "html"]
    if not html or not dict(html[0]).get("lang", "").strip():
        probs.append("html element has no lang")
    charset = [dict(a).get("charset") for t, a, h in doc.elements if t == "meta" and h and "charset" in dict(a)]
    if not any(c is not None and c.strip().lower() == "utf-8" for c in charset):
        probs.append("head has no meta charset utf-8 (charsets %r)" % (charset,))
    if not any(t == "meta" and h and dict(a).get("name", "").lower() == "viewport" for t, a, h in doc.elements):
        probs.append("head has no meta named viewport")
    if not any(t == "title" and h for t, a, h in doc.elements) or not (doc.title or "").strip():
        probs.append("head has no non-empty title")
    return probs


# ---- 1.3

def description_version(doc):
    d = doc.meta_content("description")
    if d is None:
        return None
    m = _VERSION.search(d)
    return (int(m.group(1)), int(m.group(2))) if m else None


def version_problems(docs):
    """Problems with clause 1.3 over the pages in `docs` (name -> Doc): a page naming no version, or a mismatch."""
    v = dict((name, description_version(docs[name])) for name in docs)
    probs = ["%s: description names no CLEAR version" % name for name in sorted(v) if v[name] is None]
    named = sorted(set(x for x in v.values() if x is not None))
    if len(named) > 1:
        probs.append("pages name different versions: %s" % ", ".join(
            "%s names %d.%d" % ((name,) + v[name]) for name in sorted(v) if v[name] is not None))
    return probs


# ---- 2.x

def link_problems(docs):
    """(path problems, fragment problems) over the relative links of the pages in `docs` (name -> Doc)."""
    path_p, frag_p = [], []
    for name in sorted(docs):
        for href in docs[name].anchor_hrefs():
            h = href.strip()
            if SCHEME.match(h):
                continue
            rest, hash_, frag = h.partition("#")
            path = rest.split("?", 1)[0]
            if path == "":
                target = name
            elif path in docs:
                target = path
            else:
                path_p.append("%s: link %r names no published page" % (name, href))
                continue
            if hash_ and frag != "" and unquote(frag) not in docs[target].ids():
                frag_p.append("%s: link %r: %s has no element with id %r" % (name, href, target, unquote(frag)))
    return path_p, frag_p


def duplicate_ids(doc):
    seen, dups = set(), set()
    for i in doc.ids():
        (dups if i in seen else seen).add(i)
    return sorted(dups)


# ---- 3.1

def css_urls(text):
    """The argument of every url( in `text`, an unterminated one included."""
    out = []
    low = text.lower()
    pos = low.find("url(")
    while pos != -1:
        rest = text[pos + 4:].lstrip()
        if rest[:1] in ("'", '"'):
            q = rest[0]
            end = rest.find(q, 1)
            arg = rest[1:end] if end != -1 else rest[1:]
        else:
            end = rest.find(")")
            arg = rest[:end] if end != -1 else rest
        out.append(arg.strip())
        pos = low.find("url(", pos + 4)
    return out


def external_problems(doc):
    """Every way `doc` loads something that isn't itself (clause 3.1)."""
    probs = []
    for tag, attrs, _ in doc.elements:
        if tag in BAD_TAGS:
            probs.append("element <%s>" % tag)
        if tag in LEGACY_TAGS:
            probs.append("element <%s> loads a file" % tag)
        for n, v in attrs:
            if n in BAD_ATTRS:
                probs.append("<%s> has attribute %s" % (tag, n))
            if n in LEGACY_ATTRS and v.strip() != "":
                probs.append("<%s> has attribute %s=%r" % (tag, n, v))
            if tag in SVG_REF_TAGS and n in ("href", "xlink:href") and not v.strip().startswith("#"):
                probs.append("<%s> loads %s=%r" % (tag, n, v))
    css = list(doc.style_texts) + [v for _, attrs, _h in doc.elements for n, v in attrs if n == "style"]
    for text in css:
        if "@import" in text.lower():
            probs.append("@import in a style")
        if "image-set(" in text.lower():
            probs.append("image-set( in a style")
    for text in css + [v for _, attrs, _h in doc.elements for n, v in attrs]:
        for arg in css_urls(text):
            if not arg.startswith("#"):
                probs.append("url(%s) is not a fragment of the page" % arg)
    return probs


def missing_url_fragments(doc):
    """url(#x) references whose x isn't an id of the page."""
    ids = set(doc.ids())
    texts = list(doc.style_texts) + [v for _, attrs, _h in doc.elements for n, v in attrs]
    return sorted(set(a[1:] for t in texts for a in css_urls(t) if a.startswith("#") and a[1:] not in ids))


# ---- 3.1, scripts: the list of names is checked as text, comments included
SCRIPT_NAMES = ("fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "sendBeacon", "import(", "importScripts",
                "new Image")
_SRC_ASSIGN = re.compile(r"\.src\s*=(?!=)")
_IMPORT_STATEMENT = re.compile(r"\bimport(?:\s+[\w$*{\"']|\s*[{*\"'])")


def script_problems(doc):
    """Every listed name or import statement in the text of the page's scripts (clause 3.1)."""
    probs = []
    for text in doc.script_texts:
        for name in SCRIPT_NAMES:
            if name in text:
                probs.append("script mentions %s" % name)
        if _SRC_ASSIGN.search(text):
            probs.append("script has .src =")
        if _IMPORT_STATEMENT.search(text):
            probs.append("script has an import statement")
    return probs
