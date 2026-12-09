"""Requirement 1: what is published (clauses 1.1, 1.2, 1.3)."""
import os
import random
import unittest

from fixtures import env, gen
from fixtures.pagecheck import (OVERVIEW, PAGES, REFERENCE, Doc, complete_problems, description_version,
                                load_page, version_problems)


def _listing():
    d = env.published_dir()
    if not os.path.isdir(d):
        raise AssertionError("clause 1.1: expected the published folder %s to exist, got none" % d)
    return sorted(os.listdir(d))


class PublishedFiles(unittest.TestCase):
    # clear-clause: site#1.1
    def test_two_pages_at_the_top(self):
        """site#1.1: the published folder holds the overview as index.html and the reference as CLEAR-Code-Principles.html"""
        d = env.published_dir()
        for name in PAGES:
            p = os.path.join(d, name)
            self.assertTrue(os.path.isfile(p) and not os.path.islink(p),
                            "clause 1.1: expected %s to be a regular file at the top of %s, got none" % (name, d))
        self.assertEqual(load_page(OVERVIEW, "1.1")[0].title, "From SOLID to CLEAR",
                         "clause 1.1: expected index.html to be the overview")
        self.assertEqual(load_page(REFERENCE, "1.1")[0].title, "CLEAR Code Principles",
                         "clause 1.1: expected CLEAR-Code-Principles.html to be the reference")

    # clear-clause: site#1.1
    def test_nothing_else_is_published(self):
        """site#1.1: no other file or folder is published, at any depth"""
        d = env.published_dir()
        found = []
        for root, dirs, files in os.walk(d):
            for n in dirs + files:
                found.append(os.path.relpath(os.path.join(root, n), d))
        extra = sorted(set(found) - set(PAGES))
        self.assertEqual(extra, [], "clause 1.1: expected no entry besides %r, got extra %r" % (list(PAGES), extra))

    # clear-clause: site#1.1
    def test_no_hidden_file(self):
        """site#1.1: no hidden file is published"""
        hidden = [n for n in _listing() if n.startswith(".")]
        self.assertEqual(hidden, [], "clause 1.1: expected no hidden file, got %r" % hidden)

    # clear-clause: site#1.1
    def test_no_page_named_clear_overview(self):
        """site#1.1: no page named CLEAR-Overview.html is published"""
        self.assertNotIn("CLEAR-Overview.html", _listing(), "clause 1.1: expected no CLEAR-Overview.html, got one")

    # clear-clause: site#1.1
    def test_example_listing(self):
        """site#1.1: listing the published folder gives CLEAR-Code-Principles.html and index.html"""
        self.assertEqual(_listing(), ["CLEAR-Code-Principles.html", "index.html"],
                         "clause 1.1: expected ['CLEAR-Code-Principles.html', 'index.html'], got %r" % _listing())

    # clear-clause: site#1.1
    def test_example_titles(self):
        """site#1.1: the titles are From SOLID to CLEAR and CLEAR Code Principles"""
        t1 = (load_page(OVERVIEW, "1.1")[0].title or "").strip()
        t2 = (load_page(REFERENCE, "1.1")[0].title or "").strip()
        self.assertEqual(t1, "From SOLID to CLEAR", "clause 1.1: expected the title of index.html 'From SOLID to CLEAR', got %r" % t1)
        self.assertEqual(t2, "CLEAR Code Principles", "clause 1.1: expected the title of CLEAR-Code-Principles.html 'CLEAR Code Principles', got %r" % t2)


class CompletePages(unittest.TestCase):
    # clear-clause: site#1.2
    def test_pages_are_complete_documents(self):
        """site#1.2: each page is a complete HTML document with doctype, lang, charset utf-8, viewport and a title"""
        problems = []
        for name in PAGES:
            doc, utf8 = load_page(name, "1.2")
            if not utf8:
                problems.append("%s: not valid UTF-8" % name)
            problems += ["%s: %s" % (name, p) for p in complete_problems(doc.raw)]
        self.assertEqual(problems, [], "clause 1.2: expected no problem, got %r" % problems)

    # clear-clause: site#1.2
    def test_example_overview_doctype_and_lang(self):
        """site#1.2: index.html starts with <!doctype html> and has <html lang=en-GB>"""
        doc = load_page(OVERVIEW, "1.2")[0]
        self.assertEqual(doc.raw[:15].lower(), "<!doctype html>", "clause 1.2: expected the start '<!doctype html>', got %r" % doc.raw[:15])
        langs = doc.attr_values("html", "lang")
        self.assertEqual(langs, ["en-GB"], "clause 1.2: expected the html lang ['en-GB'], got %r" % langs)

    # clear-clause: site#1.2
    def test_checker_flags_each_missing_part(self):
        """site#1.2: the checker flags a page that lacks the doctype, lang, charset, viewport or title"""
        good = ('<!DOCTYPE HTML><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="x">'
                '<title>T</title></head><body></body></html>')
        self.assertEqual(complete_problems(good), [], "clause 1.2: expected the good page to pass, got problems")
        bad = [good.replace("<!DOCTYPE HTML>", ""), good.replace(' lang="en"', ""),
               good.replace('<meta charset="UTF-8">', ""), good.replace('charset="UTF-8"', 'charset="latin1"'),
               good.replace('name="viewport"', 'name="vp"'), good.replace("<title>T</title>", "<title> </title>"),
               good.replace("<title>T</title>", ""), good.replace("<head>", "<head></head><body>").replace("</head>", "")]
        passed = [b for b in bad if complete_problems(b) == []]
        self.assertEqual(passed, [], "clause 1.2: expected every defective page flagged, got passes %r" % passed)

    # clear-clause: site#1.2
    def test_checker_property_over_generated_pages(self):
        """site#1.2: over 150 generated pages the checker flags exactly the defective ones"""
        seed = env.seed()
        rng = random.Random(seed)
        for i in range(150):
            doctype = rng.choice(["<!doctype html>", "<!DOCTYPE html>", "<!DocType HTML>", ""])
            lang = rng.choice([' lang="en"', ' lang="en-GB"', ""])
            charset = rng.choice(['<meta charset="utf-8">', '<meta charset="UTF-8"/>', '<meta charset="iso-8859-1">', ""])
            vp = rng.choice(['<meta name="viewport" content="width=device-width">', '<meta name="Viewport" content="x">', ""])
            title = rng.choice(["<title>A title</title>", "<title></title>", ""])
            page = "%s<html%s><head>%s%s%s</head><body>%s</body></html>" % (
                doctype, lang, charset, vp, title, gen.words(rng, 3))
            defective = (doctype == "" or lang == "" or "iso" in charset or charset == "" or vp == ""
                         or title in ("", "<title></title>"))
            flagged = complete_problems(page) != []
            self.assertEqual(flagged, defective, "clause 1.2: seed %d case %d: expected flagged=%r, got %r for %r"
                             % (seed, i, defective, flagged, page))


def _described(text):
    return Doc('<meta name="description" content="%s">' % text)


class SameVersion(unittest.TestCase):
    # clear-clause: site#1.3
    def test_pages_name_the_same_version(self):
        """site#1.3: the first CLEAR version in the two descriptions is the same"""
        v = dict((n, description_version(load_page(n, "1.3")[0])) for n in PAGES)
        self.assertIsNotNone(v[OVERVIEW], "clause 1.3: expected index.html to name a CLEAR version, got %r" % (v,))
        self.assertEqual(v[OVERVIEW], v[REFERENCE], "clause 1.3: expected the same version in both pages, got %r" % (v,))
        probs = version_problems(dict((n, load_page(n, "1.3")[0]) for n in PAGES))
        self.assertEqual(probs, [], "clause 1.3: expected no problem, got %r" % probs)

    # clear-clause: site#1.3
    def test_no_page_without_a_version(self):
        """site#1.3: no page has a description that names no CLEAR version"""
        missing = [n for n in PAGES if description_version(load_page(n, "1.3")[0]) is None]
        self.assertEqual(missing, [], "clause 1.3: expected every page to name a CLEAR version, got none in %r" % missing)

    # clear-clause: site#1.3
    def test_example_matching_descriptions_agree(self):
        """site#1.3: descriptions that both name CLEAR 0.4 agree"""
        docs = {OVERVIEW: _described("A short overview of CLEAR 0.4, the agent-era successor…"),
                REFERENCE: _described("CLEAR 0.4: experimental code principles…")}
        v = dict((n, description_version(docs[n])) for n in PAGES)
        self.assertEqual(v, {OVERVIEW: (0, 4), REFERENCE: (0, 4)}, "clause 1.3: expected both descriptions to name 0.4, got %r" % (v,))
        probs = version_problems(docs)
        self.assertEqual(probs, [], "clause 1.3: expected the pages to agree with no problem, got %r" % probs)

    # clear-clause: site#1.3
    def test_example_mismatched_descriptions_fail(self):
        """site#1.3: one description naming CLEAR 0.4 and the other CLEAR 0.3 is a failure, whichever names which"""
        newer = "A short overview of CLEAR 0.4, the agent-era successor…"
        older = "CLEAR 0.3: experimental code principles…"
        for first, second in ((newer, older), (older, newer)):
            docs = {OVERVIEW: _described(first), REFERENCE: _described(second)}
            v = sorted(description_version(docs[n]) for n in PAGES)
            self.assertEqual(v, [(0, 3), (0, 4)], "clause 1.3: expected the descriptions to name 0.3 and 0.4, got %r" % (v,))
            probs = version_problems(docs)
            self.assertNotEqual(probs, [], "clause 1.3: expected a failure for %r and %r, got no problem" % (first, second))

    # clear-clause: site#1.3
    def test_checker_fails_a_description_without_a_version(self):
        """site#1.3: the checker fails a page whose description names no CLEAR version, even when neither page names one"""
        named = _described("CLEAR 0.4: experimental code principles")
        unnamed = _described("no version here, CLEAR is a name")
        absent = Doc('<meta name="keywords" content="CLEAR 0.4">')
        cases = [{OVERVIEW: named, REFERENCE: unnamed}, {OVERVIEW: unnamed, REFERENCE: named},
                 {OVERVIEW: unnamed, REFERENCE: unnamed}, {OVERVIEW: absent, REFERENCE: named},
                 {OVERVIEW: absent, REFERENCE: absent}]
        passed = [i for i, docs in enumerate(cases) if version_problems(docs) == []]
        self.assertEqual(passed, [], "clause 1.3: expected every case flagged, got passes for cases %r" % passed)

    # clear-clause: site#1.3
    def test_checker_reads_the_first_version_of_the_description(self):
        """site#1.3: the checker takes the first CLEAR version in the description, as in the Example"""
        a = Doc('<meta name="description" content="A short overview of CLEAR 0.4, the agent-era successor of CLEAR 0.3">')
        b = Doc('<meta name="description" content="CLEAR 0.4: experimental code principles">')
        c = Doc('<meta name="description" content="no version here, CLEAR is a name">')
        d = Doc('<meta name="keywords" content="CLEAR 0.4">')
        got = [description_version(x) for x in (a, b, c, d)]
        self.assertEqual(got, [(0, 4), (0, 4), None, None], "clause 1.3: expected [(0, 4), (0, 4), None, None], got %r" % got)

    # clear-clause: site#1.3
    def test_checker_property_over_generated_pairs(self):
        """site#1.3: over 150 generated pairs of descriptions the checker passes exactly the pairs naming one version"""
        seed = env.seed()
        rng = random.Random(seed)

        def one():
            if rng.random() < 0.15:
                return None, gen.words(rng, 4) + " CLEAR is a name"
            ver = (rng.randrange(0, 3), rng.randrange(0, 6))
            later = " CLEAR %d.%d" % (rng.randrange(0, 3), rng.randrange(0, 6)) if rng.random() < 0.4 else ""
            return ver, "%s CLEAR %d.%d %s%s" % ((gen.words(rng, rng.randrange(0, 3)),) + ver + (gen.words(rng, 2), later))

        for i in range(150):
            (v1, t1), (v2, t2) = one(), one()
            if rng.random() < 0.4:
                v2, t2 = v1, t1 if rng.random() < 0.5 else t1 + " " + gen.words(rng, 1)
            expected = v1 is not None and v1 == v2
            got = version_problems({OVERVIEW: _described(t1), REFERENCE: _described(t2)}) == []
            self.assertEqual(got, expected, "clause 1.3: seed %d case %d: expected agree=%r, got %r for %r and %r"
                             % (seed, i, expected, got, t1, t2))

    # clear-clause: site#1.3
    def test_checker_property_over_generated_descriptions(self):
        """site#1.3: over 150 generated descriptions the checker finds the first version, or none"""
        seed = env.seed()
        rng = random.Random(seed)
        for i in range(150):
            first = (rng.randrange(0, 4), rng.randrange(0, 20))
            parts = [gen.words(rng, rng.randrange(0, 4)), "CLEAR %d.%d" % first, gen.words(rng, 2)]
            for _ in range(rng.randrange(0, 3)):
                parts.append("CLEAR %d.%d" % (rng.randrange(0, 4), rng.randrange(0, 20)))
            versioned = rng.random() < 0.8
            text = " ".join(parts) if versioned else gen.words(rng, 5) + " CLEAR is a name 1.3"
            doc = Doc('<meta name="description" content="%s">' % text)
            expected = first if versioned else None
            got = description_version(doc)
            self.assertEqual(got, expected, "clause 1.3: seed %d case %d: expected %r, got %r for %r" % (seed, i, expected, got, text))


if __name__ == "__main__":
    unittest.main()
