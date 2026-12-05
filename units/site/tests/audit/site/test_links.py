"""Requirement 2: links (clauses 2.1, 2.2, 2.3)."""
import random
import unittest

from fixtures import env, gen
from fixtures.pagecheck import (OVERVIEW, PAGES, REFERENCE, SCHEME, Doc, duplicate_ids, link_problems, load_docs)


def _page(ids=(), links=()):
    return Doc("<!doctype html><html lang=en><head><title>t</title></head><body>%s%s</body></html>" % (
        "".join('<h2 id="%s">x</h2>' % i for i in ids), "".join('<a href="%s">l</a>' % h for h in links)))


class RelativeLinks(unittest.TestCase):
    # clear-clause: site#2.1
    def test_every_relative_link_names_a_published_page(self):
        """site#2.1: the path of every relative link names a published page or is empty"""
        path_p, _ = link_problems(load_docs("2.1"))
        self.assertEqual(path_p, [], "clause 2.1: expected every relative link to name a published page, got %r" % path_p)

    # clear-clause: site#2.1
    def test_every_fragment_leads_to_an_id_of_the_page_it_names(self):
        """site#2.1: a link with a fragment leads to an element with that id in the page it names"""
        _, frag_p = link_problems(load_docs("2.1"))
        self.assertEqual(frag_p, [], "clause 2.1: expected every fragment to lead to an id, got %r" % frag_p)

    # clear-clause: site#2.1
    def test_no_link_to_unpublished_file_or_clear_overview(self):
        """site#2.1: no link leads to a file that isn't published or to CLEAR-Overview.html"""
        docs = load_docs("2.1")
        bad = []
        for name, doc in docs.items():
            for href in doc.anchor_hrefs():
                h = href.strip()
                if SCHEME.match(h) or h.startswith("#"):
                    continue
                path = h.split("#", 1)[0].split("?", 1)[0]
                if path != "" and path not in PAGES:
                    bad.append((name, href))
                if "CLEAR-Overview.html" in h:
                    bad.append((name, href))
        self.assertEqual(bad, [], "clause 2.1: expected no link to an unpublished file, got %r" % bad)

    # clear-clause: site#2.1
    def test_example_index_links_to_adopt_h(self):
        """site#2.1: the link CLEAR-Code-Principles.html#adopt-h in index.html leads to an element with id adopt-h"""
        docs = load_docs("2.1")
        self.assertIn("CLEAR-Code-Principles.html#adopt-h", docs[OVERVIEW].anchor_hrefs(),
                      "clause 2.1: expected index.html to hold the link CLEAR-Code-Principles.html#adopt-h, got none")
        self.assertIn("adopt-h", docs[REFERENCE].ids(),
                      "clause 2.1: expected CLEAR-Code-Principles.html to have an element with id adopt-h, got none")

    # clear-clause: site#2.1
    def test_example_reference_links_to_zones_h(self):
        """site#2.1: the link #zones-h in CLEAR-Code-Principles.html leads to an element with id zones-h"""
        docs = load_docs("2.1")
        self.assertIn("#zones-h", docs[REFERENCE].anchor_hrefs(),
                      "clause 2.1: expected CLEAR-Code-Principles.html to hold the link #zones-h, got none")
        self.assertIn("zones-h", docs[REFERENCE].ids(),
                      "clause 2.1: expected CLEAR-Code-Principles.html to have an element with id zones-h, got none")

    # clear-clause: site#2.1
    def test_checker_flags_each_kind_of_broken_link(self):
        """site#2.1: the checker flags links to unpublished files, to CLEAR-Overview.html and to missing ids"""
        docs = {OVERVIEW: _page(ids=["a"], links=["CLEAR-Code-Principles.html#b", "#a", "", "#", "https://x.org/y.html",
                                                  "mailto:me@example.com", "CLEAR-Code-Principles.html"]),
                REFERENCE: _page(ids=["b"], links=["index.html#a", "#b", "?x=1"])}
        self.assertEqual(link_problems(docs), ([], []), "clause 2.1: expected the good links to pass, got problems")
        bad = {OVERVIEW: _page(ids=["a"], links=["CLEAR-Overview.html", "notes.html", "#nope", "CLEAR-Code-Principles.html#nope",
                                                 "docs/index.html", "INDEX.html"]),
               REFERENCE: _page(ids=["b"])}
        path_p, frag_p = link_problems(bad)
        self.assertEqual((len(path_p), len(frag_p)), (4, 2), "clause 2.1: expected 4 path and 2 fragment problems, got %r %r" % (path_p, frag_p))

    # clear-clause: site#2.1
    def test_checker_property_over_generated_pages(self):
        """site#2.1: over 150 generated page pairs the checker flags exactly the broken links"""
        seed = env.seed()
        rng = random.Random(seed)
        for i in range(150):
            ids = {OVERVIEW: ["o%d" % k for k in range(rng.randrange(0, 4))], REFERENCE: ["r%d" % k for k in range(rng.randrange(0, 4))]}
            links = {OVERVIEW: [], REFERENCE: []}
            broken = 0
            for name in PAGES:
                other = REFERENCE if name == OVERVIEW else OVERVIEW
                for _ in range(rng.randrange(0, 6)):
                    kind = rng.randrange(9)
                    if kind == 0:
                        links[name].append("https://example.com/p%d.html#zz" % rng.randrange(9))
                    elif kind == 1 and ids[name]:
                        links[name].append("#" + rng.choice(ids[name]))
                    elif kind == 2 and ids[other]:
                        links[name].append(other + "#" + rng.choice(ids[other]))
                    elif kind == 3:
                        links[name].append(other)
                    elif kind == 4:
                        links[name].append("file%d.html" % rng.randrange(9))
                        broken += 1
                    elif kind == 5:
                        links[name].append("CLEAR-Overview.html")
                        broken += 1
                    elif kind == 6:
                        links[name].append("#missing%d" % rng.randrange(9))
                        broken += 1
                    elif kind == 7:
                        links[name].append(other + "#missing%d" % rng.randrange(9))
                        broken += 1
                    else:
                        links[name].append("mailto:a@b.c")
            docs = dict((n, _page(ids[n], links[n])) for n in PAGES)
            path_p, frag_p = link_problems(docs)
            self.assertEqual(len(path_p) + len(frag_p), broken, "clause 2.1: seed %d case %d: expected %d broken links, got %r %r from %r"
                             % (seed, i, broken, path_p, frag_p, links))


class PagesLinkToEachOther(unittest.TestCase):
    # clear-clause: site#2.2
    def test_overview_links_to_reference_and_back(self):
        """site#2.2: index.html links to CLEAR-Code-Principles.html and CLEAR-Code-Principles.html links to index.html"""
        docs = load_docs("2.2")

        def paths(doc):
            return [h.strip().split("#", 1)[0].split("?", 1)[0] for h in doc.anchor_hrefs()]

        self.assertIn(REFERENCE, paths(docs[OVERVIEW]), "clause 2.2: expected index.html to link to %s, got links %r" % (REFERENCE, docs[OVERVIEW].anchor_hrefs()))
        self.assertIn(OVERVIEW, paths(docs[REFERENCE]), "clause 2.2: expected %s to link to index.html, got links %r" % (REFERENCE, docs[REFERENCE].anchor_hrefs()))

    # clear-clause: site#2.2
    def test_example_reference_holds_href_index_html(self):
        """site#2.2: CLEAR-Code-Principles.html holds a link whose href is index.html"""
        hrefs = load_docs("2.2")[REFERENCE].anchor_hrefs()
        self.assertIn("index.html", hrefs, "clause 2.2: expected a link whose href is 'index.html', got %r" % hrefs)


class UniqueIds(unittest.TestCase):
    # clear-clause: site#2.3
    def test_each_id_on_one_element_only(self):
        """site#2.3: in each page no id value is given to more than one element"""
        docs = load_docs("2.3")
        dups = dict((n, duplicate_ids(d)) for n, d in docs.items())
        self.assertEqual(dups, {OVERVIEW: [], REFERENCE: []}, "clause 2.3: expected no repeated id, got %r" % dups)

    # clear-clause: site#2.3
    def test_example_no_id_twice_in_reference(self):
        """site#2.3: no id value appears twice in CLEAR-Code-Principles.html"""
        d = duplicate_ids(load_docs("2.3")[REFERENCE])
        self.assertEqual(d, [], "clause 2.3: expected no id twice in %s, got %r" % (REFERENCE, d))

    # clear-clause: site#2.3
    def test_checker_property_over_generated_pages(self):
        """site#2.3: over 150 generated pages the checker finds exactly the repeated ids"""
        seed = env.seed()
        rng = random.Random(seed)
        for i in range(150):
            ids = [rng.choice(["a", "b", "c", "d", "e", "A", "a-1", "x y"]) for _ in range(rng.randrange(0, 9))]
            expected = sorted(set(v for v in ids if ids.count(v) > 1))
            doc = Doc("<body>" + "".join('<%s id="%s">x</%s>' % (t, v, t) for v, t in zip(ids, ["p", "svg", "div"] * 3 + ["p"] * 9)) + "</body>")
            self.assertEqual(duplicate_ids(doc), expected, "clause 2.3: seed %d case %d: expected repeated %r, got %r for ids %r"
                             % (seed, i, expected, duplicate_ids(doc), ids))


if __name__ == "__main__":
    unittest.main()
